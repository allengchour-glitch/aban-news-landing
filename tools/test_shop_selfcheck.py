"""Kaufziele und Lieferung nur mit erfundenen Katalog-, Export- und Paketdaten prüfen."""
from contextlib import redirect_stdout
import http.client
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import urllib.error
import zipfile
import shop_jsonld as anzeigen
import shop_selfcheck as check


class StripeLesetest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'data').mkdir()
        for rel in ('shop.html', 'danke-kit.html', 'en/danke-kit.html', 'functions/api/kit-download.js'):
            ziel = self.root / rel
            ziel.parent.mkdir(exist_ok=True, parents=True)
            ziel.write_text('Demo')
        for suffix, slug, ident in (('', 'demo', 'DE'), ('-en', 'en-demo', 'EN')):
            status = {'product': 'prod_Demo', 'price': 'price_Demo', 'currency': 'eur', 'cents': 900,
                      'link': 'https://buy.stripe.com/Demo' + ident}
            if not suffix:
                status['link_id'] = 'plink_DE'
            daten = {'stripe-state': {slug: status}, 'shop-products': [
                {'slug': slug, 'price': '€9', 'buy': status['link']}],
                'kit-catalog': [{'slug': slug, 'price_cents': 900, 'currency': 'eur'}]}
            for name, inhalt in daten.items():
                (self.root / f'data/{name}{suffix}.json').write_text(json.dumps(inhalt))

    def link(self, en=False):
        slug, pfad, ident = ('en-demo', '/en', 'EN') if en else ('demo', '', 'DE')
        return {'object': 'payment_link', 'id': 'plink_' + ident, 'url': 'https://buy.stripe.com/Demo' + ident,
                'active': True, 'livemode': True, 'metadata': {'slug': slug},
                'after_completion': {'type': 'redirect', 'redirect': {
                    'url': f'https://abannews.com{pfad}/danke-kit.html?slug={slug}&session_id={{CHECKOUT_SESSION_ID}}'}},
                'line_items': {'has_more': False, 'data': [{'quantity': 1, 'price': {
                    'id': 'price_Demo', 'product': 'prod_Demo', 'active': True, 'type': 'one_time',
                    'unit_amount': 900, 'currency': 'eur'}}]}}

    def lauf(self, slug, antworten, erwartet, key='nur-lesetest', *, alle=False):
        from automation import stripe_sync as sync
        def dateien():
            return {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        vorher = dateien()
        ausgabe = io.StringIO()
        with patch.object(check, 'REPO', self.root), patch.dict(os.environ, {'STRIPE_API_KEY': key}, clear=True), \
             patch.object(sync, 'stripe_get', side_effect=antworten) as lesen, \
             patch.object(sync, 'stripe', side_effect=AssertionError('Schreiben verboten')) as schreiben, \
             redirect_stdout(ausgabe):
            ergebnis = check.main(stripe_link=slug, stripe_kaufziele=alle)
            self.assertEqual(ergebnis, erwartet, ausgabe.getvalue())
            schreiben.assert_not_called()
        self.assertEqual(dateien(), vorher)
        for intern in ('nur-lesetest', 'plink_', 'https://', 'vertraulich'):
            self.assertNotIn(intern, ausgabe.getvalue())
        self.assertEqual('Stripe bestätigt aktives' in ausgabe.getvalue(), slug is not None and erwartet == 0)
        self.assertEqual('Stripe bestätigt alle' in ausgabe.getvalue(), alle and erwartet == 0)
        self.bericht = ausgabe.getvalue()
        return [aufruf.args[0] for aufruf in lesen.call_args_list]

    def seite(self, *links, mehr=False):
        return {'object':'list', 'data':list(links), 'has_more':mehr}

    def test_alle_kaufziele_ueber_sprachgrenzen_und_seiten_hinweg(self):
        de, en = self.link(), self.link(en=True)
        fremd = dict(de, id='plink_Extra', url='https://buy.stripe.com/Extra', metadata={'slug':'vertraulich'})
        seiten = [self.seite(fremd, en, mehr=True), self.seite(de)]
        pfad = '/payment_links?limit=100&expand[]=data.line_items'
        self.assertEqual(self.lauf(None, seiten, 0, alle=True), [pfad, pfad + '&starting_after=plink_EN'])
        self.assertIn('DE 1, EN 1', self.bericht)
        # Der Einzelcheck bleibt einzeln. Ein falscher EN-Rückweg fällt erst im Gesamtcheck auf.
        en['after_completion']['redirect']['url'] = de['after_completion']['redirect']['url']
        self.lauf('demo', [de], 0)
        self.lauf(None, seiten, 1, alle=True)
        self.assertIn('en-demo', self.bericht)
        self.assertIn('Rückkehrseite', self.bericht)

    def test_unvollstaendige_und_uneindeutige_zuordnung(self):
        de, en = self.link(), self.link(en=True)
        for inhalt in [[de], [en, dict(de, id='plink_Anders')], [de, en, dict(en, id='plink_Zwei')],
                       [de, dict(en, active=False)], [de, dict(en, livemode=False)],
                       [de, dict(en, metadata={'slug':'demo'})]]:
            with self.subTest(zeilen=len(inhalt)):
                self.lauf(None, [self.seite(*inhalt)], 1, alle=True)
        en['line_items']['data'][0]['price']['currency'] = 'chf'
        self.lauf(None, [self.seite(de, en)], 1, alle=True)
        self.lauf(None, [self.seite(de, self.link(en=True))], 0, alle=True)

    def test_keine_freigabe_bei_abbruch_auch_nach_beiden_treffern(self):
        de, en = self.link(), self.link(en=True)
        voll = self.seite(de, en, mehr=True)
        for defekt in [voll, {}, {'object':'list','data':[]}, self.seite(mehr=True), self.seite(),
                       self.seite(None), self.seite(dict(en, id='vertraulich')),
                       self.seite(dict(en, id='plink_Extra', url='')),
                       TimeoutError('vertraulich'), urllib.error.HTTPError('https://demo.invalid', 429, 'vertraulich', {}, None)]:
            with self.subTest(antwort=type(defekt).__name__):
                self.assertEqual(len(self.lauf(None, [voll, defekt], 2, alle=True)), 2)
        self.lauf(None, [self.seite(de, dict(en, line_items=None))], 2, alle=True)
        seiten = [self.seite(dict(en, id=f'plink_{i}', url=f'https://buy.stripe.com/Test{i}'), mehr=True)
                  for i in range(20)]
        self.assertEqual(len(self.lauf(None, seiten, 2, alle=True)), 20)
        self.assertEqual(self.lauf(None, [], 2, key='', alle=True), [])
        self.lauf(None, [self.seite(de, en)], 0, alle=True)

    def test_fehlende_sprache_und_absichtlich_gesperrte_karte(self):
        p = self.root / 'data/shop-products-en.json'
        artikel = json.loads(p.read_text())
        p.write_text(json.dumps(artikel + [{'slug':'gesperrt','buy':''}]))
        katalog = self.root / 'data/kit-catalog-en.json'
        katalog.write_text(json.dumps(json.loads(katalog.read_text()) + [{'slug':'gesperrt'}]))
        self.lauf(None, [self.seite(self.link(), self.link(en=True))], 0, alle=True)
        for daten in ([], [{'slug':'gesperrt','buy':''}]):
            p.write_text(json.dumps(daten))
            self.assertEqual(self.lauf(None, [], 1, alle=True), [])
        p.unlink()
        self.assertEqual(self.lauf(None, [], 1, alle=True), [])

    def test_nur_auf_ausdrueckliche_anforderung(self):
        self.assertEqual(self.lauf(None, [], 0), [])
        self.assertEqual(self.lauf('demo', [], 2, key=''), [])
        self.assertEqual(self.lauf('fehlt', [], 1), [])
        self.assertEqual(self.lauf('demo', [self.link()], 0), ['/payment_links/plink_DE?expand[]=line_items'])
        p = self.root / 'data/shop-products.json'
        zeilen = json.loads(p.read_text())
        zeilen[0]['price'] = '€8'
        p.write_text(json.dumps(zeilen))
        self.assertEqual(self.lauf('demo', [], 1), [])

    def test_url_suche_mit_folgeseite_und_altem_rueckweg(self):
        link = self.link(en=True)
        link['after_completion']['redirect']['url'] = 'https://abannews.com/en/danke-kit.html?session_id={CHECKOUT_SESSION_ID}'
        seiten = [{'data': [self.link()], 'has_more': True}, {'data': [link], 'has_more': False}]
        self.assertEqual(self.lauf('en-demo', seiten + [link], 0), [
            '/payment_links?limit=100', '/payment_links?limit=100&starting_after=plink_DE',
            '/payment_links/plink_EN?expand[]=line_items'])
        link['after_completion']['redirect']['url'] = 'https://abannews.com/danke-kit.html?session_id={CHECKOUT_SESSION_ID}'
        self.lauf('en-demo', seiten + [link], 1)
        self.lauf('en-demo', [{'data': [], 'has_more': False}], 2)

    def test_kein_ausweichen_bei_fremdem_oder_unbestaetigtem_ziel(self):
        for abweichung in ({'url': 'https://buy.stripe.com/Anderes'}, {'id': 'plink_EN'}, {'active': False},
                           {'metadata': {'slug': 'en-demo'}}, {'line_items': None}, {'after_completion': {}}):
            with self.subTest(feld=list(abweichung)):
                self.assertEqual(len(self.lauf('demo', [dict(self.link(), **abweichung)], 1)), 1)

    def test_quellenfehler_bleiben_offen_ohne_automatische_wiederholung(self):
        for slug in ('demo', 'en-demo'):
            for fehler in (urllib.error.HTTPError('https://demo.invalid', 429, 'vertraulich', {}, None),
                           http.client.IncompleteRead(b'', 15), TimeoutError('vertraulich'), ValueError('vertraulich')):
                self.assertEqual(len(self.lauf(slug, [fehler], 2)), 1)
            self.assertEqual(len(self.lauf('demo', [self.link()], 0)), 1)


class PreisabgleichTest(unittest.TestCase):
    def lauf(self, preis='CHF 12', lang='de', buy=None, fehler=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in ('shop.html', 'danke-kit.html', 'functions/api/kit-download.js'):
                p = root / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text('NUR-TESTDATEN')
            (root / 'data').mkdir()
            for suffix in ('', '-en'):
                catalog = [{'slug': 'demo' + suffix, 'price_cents': 1200, 'currency': 'chf'}]
                ziel = 'https://buy.stripe.com/' + ('DemoEN' if suffix else 'DemoDE')
                products = [{'slug': 'demo' + suffix, 'price': preis if (suffix == '-en') == (lang == 'en') else 'CHF 12',
                             'buy': ziel if buy is None else buy}]
                status = {'demo' + suffix: {'link': ziel, 'cents': 1200, 'currency': 'chf'}}
                if suffix and fehler:
                    fehler(catalog, products, status)
                (root / f'data/kit-catalog{suffix}.json').write_text(json.dumps(catalog))
                (root / f'data/shop-products{suffix}.json').write_text(json.dumps(products))
                (root / f'data/stripe-state{suffix}.json').write_text(json.dumps(status))
            with patch.object(check, 'REPO', root), patch.object(check, 'ok', []), patch.object(check, 'warn', []), patch.object(check, 'fail', []), patch.dict(os.environ, {}, clear=True), redirect_stdout(io.StringIO()):
                return check.main()

    def test_passende_preise_beider_sprachen(self):
        self.assertEqual(self.lauf(), 0)

    def test_kein_aktives_kaufziel_bei_gesperrter_oder_doppelter_quelle(self):
        for sperre in (False, None, 'true'):
            self.assertEqual(self.lauf(fehler=lambda c, p, s: c[0].update(available=sperre)), 1)
            self.assertEqual(self.lauf(fehler=lambda c, p, s: p[0].update(available=sperre)), 1)
        self.assertEqual(self.lauf(fehler=lambda c, p, s: c.append(dict(c[0]))), 1)
        self.assertEqual(self.lauf(buy='', fehler=lambda c, p, s: c[0].update(available=False)), 0)

    def test_ordner_auch_bei_passendem_stripe_status_mit_seite_vergleichen(self):
        kit = dict(slug='notfall-ordner', title='Der Notfall-Ordner', standalone=True, price_cents=1900, currency='eur')
        karte = dict(slug=kit['slug'], title=kit['title'], price='€19', buy='https://buy.stripe.com/Demo')
        self.assertFalse(check.preisfehler([kit], [karte]))
        self.assertTrue(check.preisfehler([dict(kit, price_cents=2900)], [dict(karte, price='€29')]))
        self.assertTrue(check.preisfehler([kit], [dict(karte, price='EUR 19')]))
        self.assertTrue(check.preisfehler([kit], [dict(karte, bundle=True)]))
        self.assertTrue(check.preisfehler([kit], [dict(karte, title='Anderes Produkt')]))
        self.assertTrue(check.preisfehler([kit], [karte], englisch=True))
        with tempfile.TemporaryDirectory() as tmp:
            seite = Path(tmp) / 'notfall-ordner.html'
            self.assertTrue(check.preisfehler([kit], [karte], site=seite.parent))
            shutil.copyfile(check.REPO / seite.name, seite)
            self.assertFalse(check.preisfehler([kit], [karte], site=seite.parent))

    def test_vertauschte_ziele_zum_selben_preis(self):
        def tauschen(catalog, products, status):
            catalog.append(dict(catalog[0], slug='zweites'))
            products.append(dict(products[0], slug='zweites'))
            status['zweites'] = dict(status['demo-en'], link='https://buy.stripe.com/DemoZwei')
            products[0]['buy'] = status['zweites']['link']
        self.assertEqual(self.lauf(fehler=tauschen), 1)

    def test_gemeinsames_ziel_auch_bei_passendem_status_erkennen(self):
        def deutsch(catalog, products, status):
            products[0]['buy'] = status['demo-en']['link'] = 'https://buy.stripe.com/DemoDE'
        self.assertEqual(self.lauf(fehler=deutsch), 1)

    def test_doppelte_kennung_mit_einem_leeren_ziel(self):
        def doppelt(catalog, products, status):
            products.append(dict(products[0], buy=''))
        self.assertEqual(self.lauf(fehler=doppelt), 1)

    def test_fehlender_status_und_unbrauchbare_ziele(self):
        self.assertEqual(self.lauf(fehler=lambda c, p, s: s.clear()), 1)
        for ziel in ('https://example.invalid/fremd', ' ', ['demo']):
            with self.subTest(ziel=ziel):
                def unbrauchbar(catalog, products, status):
                    products[0]['buy'] = status['demo-en']['link'] = ziel
                self.assertEqual(self.lauf(fehler=unbrauchbar), 1)

    def test_abweichender_preis_und_waehrung_blockieren(self):
        for lang in ('de', 'en'):
            for price in ('CHF 13', 'EUR 12', 'CHF 12.001', 'CHF 12 und mehr', ''):
                with self.subTest(lang=lang, price=price):
                    self.assertEqual(self.lauf(price, lang), 1)

    def test_nicht_kaufbares_angebot_bleibt_hinweis(self):
        self.assertEqual(self.lauf('', buy='', fehler=lambda c, p, s: s.clear()), 0)

    def test_status_braucht_exakten_betrag_und_waehrung_auch_ohne_paketbau(self):
        for feld, wert in [('cents', 1201), ('cents', 1200.0), ('cents', '1200'), ('cents', True),
                           ('currency', 'eur'), ('currency', 'CHF'), ('cents', None), ('currency', None)]:
            with self.subTest(feld=feld, wert=wert):
                def aendern(catalog, products, status):
                    if wert is None:
                        del status['demo-en'][feld]
                    else:
                        status['demo-en'][feld] = wert
                self.assertEqual(self.lauf(fehler=aendern), 1)

    def test_centpreise_im_status(self):
        for preis, waehrung in [('€12.95', 'eur'), ('$12.95', 'usd'), ('CHF 12.95', 'chf')]:
            with self.subTest(preis=preis):
                def anpassen(catalog, products, status):
                    catalog[0].update(price_cents=1295, currency=waehrung)
                    status['demo-en'].update(cents=1295, currency=waehrung)
                self.assertEqual(self.lauf(preis, 'en', fehler=anpassen), 0)

    def test_fehlende_katalogzuordnung_blockiert(self):
        self.assertTrue(check.preisfehler([], [{'slug': 'demo', 'buy': 'https://example.invalid', 'price': 'CHF 12'}]))

    def test_centbetrag_und_eurozeichen(self):
        c = [{'slug': 'demo', 'price_cents': 1295, 'currency': 'eur'}]
        self.assertEqual(check.preisfehler(c, [{'slug': 'demo', 'buy': 'https://example.invalid', 'price': '€ 12.95'}]), [])


class LieferTest(unittest.TestCase):
    seiten = ('danke-kit.html', 'en/danke-kit.html', 'ki-sichtbarkeit-audit.html')
    kaufweg_dateien = ('_headers', 'sw.js', 'js/kit-preis.js', 'js/kit-download.js', 'js/checkout-config.js',
                       'functions/api/kit-download.js')

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.site = self.root / '_site'
        (self.root / 'tools/entwicklerbuero').mkdir(parents=True)
        register = Path('tools/entwicklerbuero/verbund.py')
        shutil.copyfile(check.REPO / register, self.root / register)
        shutil.copyfile(check.__file__, self.root / 'tools/shop_selfcheck.py')
        shutil.copyfile(anzeigen.__file__, self.root / 'tools/shop_jsonld.py')
        for rel in self.seiten:
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(check.REPO / rel, self.root / rel)
        (self.site / 'en').mkdir(parents=True)
        for basis in (self.root, self.site):
            (basis / 'js').mkdir()
            (basis / 'functions/api').mkdir(parents=True)
            for rel in self.kaufweg_dateien:
                if rel in ('js/kit-download.js', 'js/checkout-config.js'):
                    shutil.copyfile(check.REPO / rel, basis / rel)
                else:
                    (basis / rel).write_text('aktuell')
            (basis / 'data').mkdir()
            (basis / 'downloads/kits').mkdir(parents=True)
        self.pakete = {}
        for suffix in ('', '-en'):
            slug = 'demo' + suffix
            ziel = 'https://buy.stripe.com/' + ('DemoEN' if suffix else 'DemoDE')
            katalog = [dict(slug=slug, price_cents=1200, currency='chf')]
            export = [dict(slug=slug, price='CHF 12', buy=ziel)]
            if suffix:
                katalog.append(dict(katalog[0], slug='gesperrt', available=False))
                export.append(dict(export[0], slug='gesperrt', buy=''))
            (self.root / f'data/kit-catalog{suffix}.json').write_text(json.dumps(katalog))
            status = {slug: dict(link=ziel, cents=1200, currency='chf')}
            (self.root / f'data/stripe-state{suffix}.json').write_text(json.dumps(status))
            (self.site / f'data/shop-products{suffix}.json').write_text(json.dumps(export))
            variable = 'ABAN_SHOP_EN' if suffix else 'ABAN_SHOP'
            shop = self.site / ('en/shop.html' if suffix else 'shop.html')
            shop.write_text(anzeigen.einbetten('<script id="shop-katalog"></script>', export, variable))
            (self.site / f'js/shop-config{suffix}.js').write_text(
                anzeigen.ersatzkatalog(export, f'data/shop-products{suffix}.json', variable))
            datei = 'downloads/kits/' + check.dl_hash(slug, 'nur-test') + '.zip'
            with zipfile.ZipFile(self.root / datei, 'w') as z:
                z.writestr('demo.txt', slug)
            self.pakete[slug] = self.site / datei
            shutil.copyfile(self.root / datei, self.site / datei)

    def pruefe(self, erwartet, salt=' nur-test '):
        # Wie beim Seitenbau mit frischen Rückkehrseiten beginnen.
        for rel in self.seiten:
            shutil.copyfile(self.root / rel, self.site / rel)
        # Den echten Build ab der letzten Bearbeitung von _site ausführen.
        build = (check.REPO / 'build-pages.sh').read_text()
        ende = build.split(' --bericht _site/buero-reparatur.json\n', 1)[1]
        lauf = subprocess.run(['bash', '-c', 'set -euo pipefail\n' + ende], cwd=self.root,
                              env={'PATH': os.environ['PATH'], 'DOWNLOAD_SALT': salt},
                              text=True, capture_output=True, timeout=10)
        self.assertNotRegex(lauf.stdout + lauf.stderr, r'[0-9a-f]{24}\.zip|nur-test')
        self.assertEqual(lauf.returncode, erwartet)
        self.assertEqual('Dateien im Deploy' in lauf.stdout, erwartet == 0)

    def test_nur_freigegebene_pakete_erforderlich(self):
        self.pruefe(0)

    def test_pruefung_startet_vor_support_ohne_externes_downloadskript(self):
        skript = (check.REPO / 'js/kit-download.js').read_text()
        self.pruefe(0)
        for rel in ('danke-kit.html', 'en/danke-kit.html'):
            html = (self.site / rel).read_text()
            self.assertNotIn('/js/kit-download.js', html)
            self.assertEqual(html.count(f'<script data-kit-download>\n{skript}</script>'), 1)
            self.assertLess(html.index('function kitDownload('), html.index('fetch(api,'))
            self.assertLess(html.index('pruefen();'), html.index('mailto:'))

    def test_workbook_laesst_den_katalog_nicht_auf_ein_externes_skript_warten(self):
        self.pruefe(0)
        config = (check.REPO / 'js/checkout-config.js').read_text()
        html = (self.site / 'ki-sichtbarkeit-audit.html').read_text()
        self.assertNotIn('/js/checkout-config.js', html)
        block = f'<script data-checkout-config>\n{config}</script>'
        self.assertEqual(html.count(block), 1)
        self.assertLess(html.index(block), html.index('window.ABAN_CHECKOUT.AUDIT_BUY_URL'))

    def test_workbook_stoppt_bei_falscher_konfiguration_bis_zur_korrektur(self):
        seite = self.root / 'ki-sichtbarkeit-audit.html'
        original = seite.read_text()
        tag = '<script src="/js/checkout-config.js"></script>'
        for ersatz in ('', tag + tag):
            seite.write_text(original.replace(tag, ersatz))
            self.pruefe(1)
        seite.write_text(original.replace(tag, '') + tag)
        self.pruefe(1)
        seite.write_text(original)
        config = (check.REPO / 'js/checkout-config.js').read_text()
        for defekt in ('', 'window.ABAN_CHECKOUT = {};', config + '/* </ScRiPt> */',
                       config.replace('AUDIT_BUY_URL:', 'AUDIT_BUY_URL: "",\n  AUDIT_BUY_URL:')):
            for basis in (self.root, self.site):
                (basis / 'js/checkout-config.js').write_text(defekt)
            self.pruefe(1)
        for basis in (self.root, self.site):
            shutil.copyfile(check.REPO / 'js/checkout-config.js', basis / 'js/checkout-config.js')
        self.pruefe(0)

    def test_fehlerhafte_einbettung_stoppt_die_lieferung_bis_zur_korrektur(self):
        seite = self.root / 'en/danke-kit.html'
        quelle = seite.read_text()
        tag = '<script src="/js/kit-download.js"></script>'
        for ersatz in ('', tag + tag):
            seite.write_text(quelle.replace(tag, ersatz))
            self.pruefe(1)
        seite.write_text(quelle)
        for defekt in ('', 'const ende = "</ScRiPt>";'):
            for basis in (self.root, self.site):
                (basis / 'js/kit-download.js').write_text(defekt)
            self.pruefe(1)
        for basis in (self.root, self.site):
            shutil.copyfile(check.REPO / 'js/kit-download.js', basis / 'js/kit-download.js')
        self.pruefe(0)

    def test_fehlende_oder_veraltete_datei_im_kaufweg(self):
        for rel in self.kaufweg_dateien:
            with self.subTest(datei=rel):
                kopie = self.site / rel
                kopie.unlink()
                self.pruefe(1)
                kopie.write_text('alt')
                self.pruefe(1)
                shutil.copyfile(self.root / rel, kopie)
                self.pruefe(0)

    def test_vorschau_ohne_pakete_prueft_trotzdem_die_kaufkarten(self):
        self.pruefe(1, salt='')  # Aus einer früheren Ausgabe übernommene Pakete.
        for paket in self.pakete.values():
            paket.unlink()
        self.pruefe(0, salt='')
        self.pruefe(1, salt='  ')  # Kein Rückfall auf die Vorschau bei fehlerhafter Konfiguration.
        (self.site / 'en/shop.html').write_text('<main>Kein eingebetteter Katalog</main>')
        self.pruefe(1, salt='')

    def test_vertauschter_link_in_der_kaufkarte_bei_gleichem_preis(self):
        pfad = self.site / 'shop.html'
        pfad.write_text(pfad.read_text().replace('DemoDE', 'DemoEN'))
        self.pruefe(1)

    def test_falscher_status_stoppt_bis_zur_korrektur(self):
        for suffix in ('', '-en'):
            pfad = self.root / f'data/stripe-state{suffix}.json'
            vorher = pfad.read_text()
            for feld, wert in [('cents', 1295), ('currency', 'eur')]:
                with self.subTest(sprache=suffix, feld=feld):
                    falsch = json.loads(vorher)
                    falsch['demo' + suffix][feld] = wert
                    pfad.write_text(json.dumps(falsch))
                    try:
                        self.pruefe(1)
                    finally:
                        pfad.write_text(vorher)
                    self.pruefe(0)

    def test_veralteter_preis_nur_in_fertiger_kaufkarte_oder_ersatzanzeige(self):
        for rel in ('shop.html', 'en/shop.html', 'js/shop-config.js', 'js/shop-config-en.js'):
            with self.subTest(datei=rel):
                pfad = self.site / rel
                vorher = pfad.read_text()
                pfad.write_text(vorher.replace('CHF 12', 'CHF 13', 1))
                try:
                    self.pruefe(1)
                finally:
                    pfad.write_text(vorher)
                self.pruefe(0)

    def test_fehlende_kopie_stoppt_bis_zur_reparatur(self):
        for slug, pfad in self.pakete.items():
            with self.subTest(slug=slug):
                pfad.unlink()
                self.pruefe(1)
                shutil.copyfile(self.root / pfad.relative_to(self.site), pfad)
                self.pruefe(0)

    def test_vertauschte_sprache_trotz_passendem_dateinamen(self):
        shutil.copyfile(self.pakete['demo'], self.pakete['demo-en'])
        self.pruefe(1)

    def test_fehlender_export_stoppt_auch_mit_vollstaendigen_paketen(self):
        (self.site / 'data/shop-products-en.json').unlink()
        self.pruefe(1)


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    unittest.main()
