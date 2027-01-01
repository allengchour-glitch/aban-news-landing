from datetime import datetime, timezone
import json
from pathlib import Path
import re
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit
import verbund
import zentrale


class VerbundTest(unittest.TestCase):
    def test_alle_angebote_in_planung_und_obsidian(self):
        r=zentrale.planen({}, {}, datetime.now(timezone.utc))
        ids={p['id'] for p in verbund.katalog()}
        self.assertEqual(len(ids),14)
        self.assertTrue({'cockpit','studio','kits','monitor','buecher','luxestyle','automation'}.issubset(ids))
        jobs=[a for a in r['hirn_planung']['aufgaben'] if a['id'].startswith('verbund_')]
        self.assertEqual({a['id'][8:] for a in jobs},ids)
        self.assertTrue(all(a['experte'] and a['buero'] for a in jobs))
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'out';zentrale.exportieren(r,out)
            md=(out/'Obsidian-Buero/Projekte.md').read_text()
            self.assertTrue(all(p['name'] in md for p in verbund.katalog()))
            self.assertIn('[[Projekte]]',(out/'Obsidian-Buero/Start.md').read_text())

    def test_oberflaeche_nutzt_dasselbe_register_ohne_falsche_livewerte(self):
        html=(Path(__file__).resolve().parents[1]/'buero/seite.html').read_text()
        data=json.loads(re.search(r'id="kb-projektverbund">(.*?)</script>',html).group(1))
        self.assertEqual(data,verbund.katalog())
        self.assertTrue(all(re.fullmatch(r'/(?:[a-z0-9/-]*)',p['pfad']) for p in data))
        self.assertTrue(all('nicht' in p['messung'] for p in data))
        self.assertTrue(all('prozent' not in p and 'umsatz' not in p for p in data))

    def test_projektbuero_bleibt_unabhaengig_vom_fachteam(self):
        r = zentrale.planen({}, {}, datetime.now(timezone.utc))
        jobs = {j['id']: j for j in r['hirn_planung']['aufgaben']}
        for p in verbund.katalog():
            job = jobs['verbund_' + p['id']]
            self.assertEqual(job['buero'], p['buero'])
            self.assertEqual(job['rolle'], p['rolle'])
        self.assertEqual(jobs['verbund_notfall']['experte'], 'Checkout-Experte')
        self.assertEqual(jobs['verbund_notfall']['buero'], 'Shop')

    def test_beide_vorlagen_haben_dasselbe_register_ohne_pruefbehauptung(self):
        root = Path(__file__).resolve().parents[2]
        for name in ('ki-buero.html', 'tools/buero/seite.html'):
            html = (root / name).read_text()
            self.assertEqual(json.loads(re.search(r'id="kb-projektverbund">(.*?)</script>', html)[1]), verbund.katalog())
            self.assertIn('id="kb-wegpruefung">{}</script>', html)
        anfragen = {p['id'] for p in verbund.katalog() if p['gruppe'] == 'Anfrage'}
        self.assertEqual(anfragen, {'sichtbarkeit', 'notfall', 'automation', 'services'})
        audit = next(p for p in verbund.katalog() if p['id'] == 'audit')
        self.assertEqual(audit['gruppe'], 'Kauflink')
        self.assertEqual(audit['verkaufsweg'], 'Stripe · Workbook einmalig')


class EinstiegeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root/'data').mkdir()
        (self.root/'js').mkdir()
        self.audit = (Path(__file__).resolve().parents[2]/'ki-sichtbarkeit-audit.html').read_text(encoding='utf-8')
        self.paket = (Path(__file__).resolve().parents[2]/'ki-sichtbarkeit-paket.html').read_text(encoding='utf-8')
        self.workbook = {'slug':'ki-sichtbarkeit-audit', 'buy':'https://buy.stripe.com/Audit', 'price':'€29'}
        self.shop = [{'slug':'alle-kits', 'buy':'https://buy.stripe.com/Bundle'},
                     {'slug':'finanz-kompass', 'buy':'https://buy.stripe.com/Kompass'}, self.workbook]
        self.schreiben('data/shop-products.json', json.dumps(self.shop))
        self.schreiben('js/shop-config.js', 'window.ABAN_SHOP = ' + json.dumps(self.shop) + ';')
        self.shopseite = ('<div id="shop"></div><script id="shop-katalog">window.ABAN_SHOP = '
                          + json.dumps(self.shop) + ';</script><script>var ersatz=kaufkarten(window.ABAN_SHOP);'
                          'render(ersatz);fetch(\'/data/shop-products.json\');a.href=p.buy?p.buy:null</script>')
        self.schreiben('js/kit-preis.js', """document.querySelectorAll('a[data-rechner-kauf]');
fetch('/data/shop-products.json'); rechnerKauf(kasten, kurzname, liste); a.href = p.buy;""")
        self.schreiben('js/checkout-config.js', '''window.ABAN_CHECKOUT = {
  MONITOR_ABO_URL: "https://buy.stripe.com/Abo",
  AUDIT_BUY_URL: "",
  PAKET_BUY_URL: "",
  NOTFALL_BUY_URL: ""
};''')
        self.lemon = 'https://abannews.lemonsqueezy.com/checkout/buy/abcde123-abcd-1234-1234-12345678901'
        keys = ('PRO_MONTHLY_URL', 'PRO_YEARLY_URL', 'PREMIUM_MONTHLY_URL', 'PREMIUM_YEARLY_URL')
        self.schreiben('js/pay-config.js', 'window.ABAN_PAY = {\n' + ',\n'.join(
            f'{k}: "{self.lemon}{i}"' for i,k in enumerate(keys)) + '\n};')
        self.schreiben('js/ki-studio.js', """var pay = window.ABAN_PAY, m = pay.PRO_MONTHLY_URL, y = pay.PRO_YEARLY_URL;
[['proBuyMonthly2', m], ['proBuyYearly', y]].forEach(function(p){var el=document.getElementById(p[0]);el.href = p[1]});""")

    def schreiben(self, name, text):
        (self.root / name).write_text(text, encoding='utf-8')

    def stand(self):
        return {p['id']:p['pruefung'] for p in verbund.pruefen(self.root)}

    def test_jeder_einstieg_mit_und_ohne_erwartetes_element(self):
        seiten = {
            'kits': self.shopseite,
            'finanzen': """<a id="kompass-kauf" href="/shop.html#kit-finanz-kompass" data-rechner-kauf="Finanz-Kompass"></a><script defer src="/js/kit-preis.js"></script>""",
            'cockpit': f'<a id="buy" href="{self.lemon}9">Pro</a>',
            'studio': '<a id="proBuyMonthly2"></a><a id="proBuyYearly"></a><script src="/js/pay-config.js"></script><script src="/js/ki-studio.js"></script>',
            'monitor': '<a id="buybtn" href="#"></a><script src="/js/checkout-config.js"></script><script>var MONITOR_ABO_URL=ABAN_CHECKOUT.MONITOR_ABO_URL;b.href=MONITOR_ABO_URL</script>',
            'audit': self.audit,
            'sichtbarkeit': self.paket,
            'notfall': ('<a id="buybtn" href="mailto:hallo@abannews.com?subject=Der%20Notfall-Ordner&amp;body=Anfrage"></a>'
                        '<script src="/js/checkout-config.js"></script><script>ABAN_CHECKOUT.NOTFALL_BUY_URL</script>'),
            'automation': """<form id="f"><button type="submit" id="send"></button></form><script>f.addEventListener("submit",function(){var url="mailto:hallo@abannews.com?subject=Anfrage";window.location.href=url;})</script>""",
            'services': '<a href="mailto:hallo@abannews.com?subject=Anfrage%20Leistungen"></a>',
            'buecher': '<a href="/downloads/anti-hype-ebook.pdf"></a><a href="/downloads/anti-hype-ebook.epub"></a>',
            'newsletter': '<form id="signup" action="https://abannews.beehiiv.com/subscribe"><input type="email" name="email"><button type="submit"></button></form>',
            'luxestyle': '<a href="https://luxestyle.ch"></a>',
            'marktplatz': '<input type="search" id="q"><button id="go"></button><a href="/angebote-suche.html"></a>',
        }
        for p in verbund.katalog():
            datei = (p['pfad'][1:] or 'index') + '.html'
            with self.subTest(projekt=p['id']):
                self.schreiben(datei, seiten[p['id']])
                self.assertEqual(self.stand()[p['id']], 'gefunden')
                # Innere Kommentare wie Cloudflares email_off würden den Testkommentar vorzeitig beenden.
                inhalt = re.sub(r'<!--.*?-->', '', seiten[p['id']], flags=re.S)
                self.schreiben(datei, '<a href>Unvollständig</a><!--' + inhalt + '-->')
                self.assertEqual(self.stand()[p['id']], 'abweichung')
                self.schreiben(datei, seiten[p['id']])
        self.assertEqual(list(self.stand().values()), ['gefunden'] * 14)
        self.schreiben('data/shop-products.json', json.dumps(self.shop + self.shop))
        self.assertEqual(self.stand()['kits'], 'abweichung')
        self.schreiben('data/shop-products.json', json.dumps(self.shop[:-1] + [{'slug':'ki-sichtbarkeit-audit','buy':'https://buy.stripe.com/Audit'}]))
        self.assertEqual(self.stand()['audit'], 'abweichung')
        self.schreiben('data/shop-products.json', '{')
        self.assertEqual(self.stand()['finanzen'], 'unbekannt')
        self.assertEqual(self.stand()['newsletter'], 'gefunden')

    def test_paketanfrage_im_shop(self):
        root = Path(__file__).resolve().parents[2]
        projekt = next(p for p in verbund.katalog() if p['id'] == 'sichtbarkeit')
        self.assertTrue(verbund.einstieg(root, projekt))
        for datei in ('shop-products.json', 'shop-products-en.json'):
            produkte = json.loads((root / 'data' / datei).read_text(encoding='utf-8'))
            self.assertNotIn('ki-sichtbarkeit-paket', {p['slug'] for p in produkte})

    def test_paketanfrage_ohne_fremden_checkout(self):
        name = 'ki-sichtbarkeit-paket.html'
        self.schreiben(name, self.paket)
        self.assertEqual(self.stand()['sichtbarkeit'], 'gefunden')
        for a, b in [('mailto:', 'https://buy.stripe.com/'),
                     ('id="pakettext"', 'id="anderes"'),
                     ('</body>', '<script src="/js/checkout-config.js"></script></body>'),
                     ('</body>', '<script>b.href=window.ABAN_CHECKOUT.PAKET_BUY_URL</script></body>')]:
            with self.subTest(ersatz=b):
                self.schreiben(name, self.paket.replace(a, b))
                self.assertEqual(self.stand()['sichtbarkeit'], 'abweichung')
        self.schreiben(name, self.paket)
        datei = 'js/checkout-config.js'
        config = (self.root/datei).read_text()
        for ziel in (self.workbook['buy'], 'https://buy.stripe.com/Abo', '#', ' '):
            self.schreiben(datei, config.replace('PAKET_BUY_URL: ""', f'PAKET_BUY_URL: "{ziel}"'))
            self.assertEqual(self.stand()['sichtbarkeit'], 'abweichung')
        self.schreiben(datei, config)
        self.assertEqual(self.stand()['sichtbarkeit'], 'gefunden')

    def test_paketanfrage_webmail_preis_und_leseprobe(self):
        s = verbund.Seite(self.paket)
        mail = urlsplit(s.ziel('buybtn'))
        self.assertEqual((mail.scheme, mail.path), ('mailto', 'hallo@abannews.com'))
        text = re.search(r'<textarea id="pakettext"[^>]*>(.*?)</textarea>', self.paket, re.S)[1]
        self.assertEqual(parse_qs(mail.query), {'subject':['KI-Sichtbarkeit Komplett-Paket'],
                                               'body':[text.replace('\n', '\r\n')]})
        self.assertIn('>hallo@abannews.com<', self.paket)
        self.assertIn('einmalig 29 €', text)
        self.assertIn('drei Monate', text)
        self.assertTrue(s.hat('a', href='/downloads/ki-sichtbarkeit-buch-sample.pdf'))
        self.assertTrue(s.hat('a', href='/ki-sichtbarkeit-audit.html'))
        self.assertNotRegex(self.paket, r'Auto-Report|Sofort-Download|buy\.stripe\.com|ki-sichtbarkeit-buch(?:-en)?\.pdf')
        angebot = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', self.paket, re.S)[1])['offers']
        self.assertEqual((angebot['price'], angebot['priceCurrency']), ('29', 'EUR'))
        self.assertNotIn('availability', angebot)

    def test_shopkarte_braucht_eindeutigen_eingebetteten_katalog_vor_dem_abruf(self):
        self.schreiben('shop.html', self.shopseite)
        self.assertEqual(self.stand()['kits'], 'gefunden')
        for falsch in (
            self.shopseite.replace('stripe.com/Audit', 'stripe.com/Fremd'),
            self.shopseite.replace('<script id="shop-katalog">', '<script type="application/json" id="shop-katalog">'),
            self.shopseite.replace('kaufkarten(window.ABAN_SHOP)', 'kaufkarten([])'),
            self.shopseite.replace('render(ersatz);', '') + '<script>render(ersatz);</script>',
            self.shopseite + self.shopseite,
        ):
            self.schreiben('shop.html', falsch)
            self.assertEqual(self.stand()['kits'], 'abweichung')
        self.schreiben('shop.html', self.shopseite)
        self.schreiben('js/shop-config.js', 'window.ABAN_SHOP = [];')
        self.assertEqual(self.stand()['kits'], 'abweichung')

    def test_workbook_braucht_eigenes_ziel_und_passenden_preis(self):
        self.schreiben('ki-sichtbarkeit-audit.html', self.audit)
        for fall, eintraege in (
            ('kein Produkt', []),
            ('zurückgezogen', [dict(self.workbook, buy='')]),
            ('anderer Anbieter', [dict(self.workbook, buy='https://example.invalid/produkt')]),
            ('Abo', [dict(self.workbook, buy='https://buy.stripe.com/Abo')]),
            ('Kennung doppelt', [self.workbook, dict(self.workbook, buy='https://buy.stripe.com/Zwei')]),
            ('Kit-Ziel', [dict(self.workbook, buy=self.shop[0]['buy'])]),
            ('Kampagnenlink', [self.workbook, {'slug':'fremd', 'buy':self.workbook['buy']+'?utm_source=test'}]),
            ('Betrag', [dict(self.workbook, price='€19')]),
            ('Währung', [dict(self.workbook, price='CHF 29')]),
        ):
            with self.subTest(fall=fall):
                self.schreiben('data/shop-products.json', json.dumps(self.shop[:-1] + eintraege))
                self.assertEqual(self.stand()['audit'], 'abweichung')
        self.schreiben('data/shop-products.json', json.dumps(self.shop))
        self.assertEqual(self.stand()['audit'], 'gefunden')

    def test_workbook_aus_dem_seitenbau_nur_mit_aktueller_konfiguration(self):
        config = (self.root / 'js/checkout-config.js').read_text()
        tag = '<script src="/js/checkout-config.js"></script>'
        block = f'<script data-checkout-config>\n{config}</script>'
        gebaut = self.audit.replace(tag, block)
        self.schreiben('ki-sichtbarkeit-audit.html', gebaut)
        self.assertEqual(self.stand()['audit'], 'gefunden')
        for falsch in (gebaut.replace(block, block + block), self.audit.replace(tag, '') + block,
                       gebaut.replace(block, block.replace('AUDIT_BUY_URL', 'ALT_BUY_URL'))):
            self.schreiben('ki-sichtbarkeit-audit.html', falsch)
            self.assertEqual(self.stand()['audit'], 'abweichung')

    def test_workbook_braucht_verkaufsseite_mit_mailrueckfall_und_katalogzuweisung(self):
        for alt, neu in (
            ('mailto:hallo@abannews.com?subject=KI-Sichtbarkeits-Audit', 'mailto:hallo@abannews.com?subject=Monitor'),
            ('src="/js/checkout-config.js"', ''), ('ABAN_CHECKOUT.AUDIT_BUY_URL', 'ABAN_CHECKOUT.MONITOR_ABO_URL'),
            ('/shop#kit-ki-sichtbarkeit-audit', '/shop#kit-alle-kits'),
            ('id="erneut"', 'id="anderer-knopf"'),
            ("fetch('/data/shop-products.json'", "fetch('/data/falsch.json'"),
            ("x.slug==='ki-sichtbarkeit-audit'", "x.slug==='anderes'"),
            ('scharf(treffer[0].buy,treffer[0].price,l)', 'scharf(treffer[0].buy)'),
            ('b.href=u;', '/* b.href=u; */'),
            ('class="buybox"', ''), ('29 €<small>', '19 €<small>'),
            ('"priceCurrency":"EUR"', '"priceCurrency":"CHF"'),
        ):
            with self.subTest(merkmal=alt):
                self.assertIn(alt, self.audit)
                self.schreiben('ki-sichtbarkeit-audit.html', self.audit.replace(alt, neu))
                self.assertEqual(self.stand()['audit'], 'abweichung')
        self.schreiben('ki-sichtbarkeit-audit.html', self.audit)
        datei = 'js/checkout-config.js'
        config = (self.root/datei).read_text()
        self.schreiben(datei, config.replace('AUDIT_BUY_URL: ""', 'AUDIT_BUY_URL: "https://buy.stripe.com/Fremd"'))
        self.assertEqual(self.stand()['audit'], 'abweichung')
        self.schreiben(datei, config.replace('PAKET_BUY_URL: ""', 'PAKET_BUY_URL: "https://buy.stripe.com/Audit?utm_source=test"'))
        self.assertEqual(self.stand()['audit'], 'abweichung')
        self.schreiben(datei, config)
        self.assertEqual(self.stand()['audit'], 'gefunden')

    def test_kompass_braucht_karte_und_gemeinsamen_kaufweg(self):
        name = 'finanz-kompass-schweiz.html'
        seite = ('<a id="kompass-kauf" href="/shop.html#kit-finanz-kompass" data-rechner-kauf="Finanz-Kompass"></a>'
                 '<script defer src="/js/kit-preis.js"></script>')
        for alt in ('#kit-finanz-kompass', 'data-rechner-kauf', '/js/kit-preis.js'):
            self.schreiben(name, seite.replace(alt, ''))
            self.assertEqual(self.stand()['finanzen'], 'abweichung')
        self.schreiben(name, seite)
        client = self.root / 'js/kit-preis.js'
        self.schreiben('js/kit-preis.js', '/*' + client.read_text() + '*/')
        self.assertEqual(self.stand()['finanzen'], 'abweichung')
        client.unlink()
        self.assertEqual(self.stand()['finanzen'], 'unbekannt')

    def test_kommentar_und_metadaten_sind_keine_buttonzuweisung(self):
        name = 'ki-sichtbarkeit-monitor.html'
        anker = '<a id="buybtn" href="#"></a><script src="/js/checkout-config.js"></script>'
        code = 'var MONITOR_ABO_URL=ABAN_CHECKOUT.MONITOR_ABO_URL;b.href=MONITOR_ABO_URL'
        for inaktiv in ('<script>/*' + code + '*/</script>', '<script>//' + code + '</script>',
                        '<script type="application/ld+json">' + code + '</script>'):
            self.schreiben(name, anker + inaktiv)
            self.assertEqual(self.stand()['monitor'], 'abweichung')

    def test_fremde_kaeufe_und_fehlende_quellen_nie_bestaetigen(self):
        self.schreiben('business-cockpit.html', f'<a id="buy" href="{self.lemon}0?media=0"></a>')
        self.schreiben('ki-studio.html', '<a id="proBuyMonthly2"></a><a id="proBuyYearly"></a><script src="/js/pay-config.js"></script><script src="/js/ki-studio.js"></script>')
        self.schreiben('ki-sichtbarkeit-monitor.html', '<a id="buybtn" href="#"></a><script src="/js/checkout-config.js"></script><script>ABAN_CHECKOUT.MONITOR_ABO_URL;b.href=MONITOR_ABO_URL</script>')
        self.schreiben('data/shop-products.json', json.dumps([{'slug':'einmalig', 'buy':'https://buy.stripe.com/Abo'}]))
        stand = self.stand()
        for k in ('cockpit', 'studio', 'monitor'):
            self.assertEqual(stand[k], 'abweichung')
        self.schreiben('business-cockpit.html', '<a id="buy" href></a>')
        self.assertEqual(self.stand()['cockpit'], 'abweichung')
        self.schreiben('leistungen.html', '<a href>NICHT-EXPORTIEREN</a>')
        r = zentrale.planen({}, {}, datetime.now(timezone.utc), self.root)
        jobs = {j['id']:j for j in r['hirn_planung']['aufgaben']}
        self.assertLess(jobs['verbund_services']['prioritaet'], jobs['verbund_studio']['prioritaet'])
        self.assertNotIn('NICHT-EXPORTIEREN', json.dumps(r))
        zentrale.exportieren(r, self.root/'export')
        text = (self.root/'export/Obsidian-Buero/Projekte.md').read_text()
        for hinweis in verbund.BEFUNDE.values():
            self.assertIn(hinweis, text)
