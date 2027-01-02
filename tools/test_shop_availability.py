"""Shop-Sperren nur mit erfundenem Katalog/Status prüfen; Stripe-Aufrufe sind verboten."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
import urllib.error
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('shop_verfuegbarkeit_test', ROOT / 'automation/stripe_sync.py')
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


def demo_link(slug, produkt, preis, cents, danke='/danke-kit.html'):
    return {
        'object': 'payment_link', 'id': 'plink_Demo', 'url': 'https://buy.stripe.com/Demo',
        'active': True, 'livemode': True, 'metadata': {'slug': slug},
        'after_completion': {'type': 'redirect', 'redirect': {
            'url': f'{sync.SITE}{danke}?slug={slug}&session_id={{CHECKOUT_SESSION_ID}}'}},
        'line_items': {'has_more': False, 'data': [{'quantity': 1, 'price': {
            'active': True, 'type': 'one_time', 'id': preis, 'product': produkt,
            'unit_amount': cents, 'currency': 'eur'}}]},
    }


class ShopVerfuegbarkeitTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.catalog = self.root / 'katalog.json'
        self.state = self.root / 'status.json'
        self.out = self.root / 'shop.json'
        self.products = [
            {'slug': 'en-demo-eigen', 'title': 'Own English demo pack',
             'desc': 'English source pack not ready. Currently unavailable to buy.',
             'price_cents': 1400, 'currency': 'eur', 'standalone': True, 'available': False},
            {'slug': 'en-demo-branche', 'title': 'Available industry demo',
             'desc': 'Existing demo description', 'price_cents': 1200, 'currency': 'eur'},
        ]
        self.old_state = {
            'en-demo-eigen': {'product': 'prod_demo_eigen', 'price': 'price_demo_eigen',
                              'link': 'https://example.invalid/own-old', 'link_id': 'plink_demo_eigen',
                              'cents': 1900, 'currency': 'eur', 'own_note': 'retain this existing field'},
            'en-demo-branche': {'product': 'prod_demo_branche', 'price': 'price_demo_branche',
                                'link': 'https://example.invalid/own-industry', 'link_id': 'plink_demo_branche',
                                'cents': 1200, 'currency': 'eur'},
        }

    def run_sync(self, key='sk_demo_not_real', api=None, danke='/danke-kit.html'):
        self.catalog.write_text(json.dumps(self.products))
        self.state.write_text(json.dumps(self.old_state))
        argv = ['stripe_sync.py', '--catalog', str(self.catalog), '--state', str(self.state), '--out', str(self.out),
                '--danke', danke]
        env = {'STRIPE_API_KEY': key, 'DOWNLOAD_SALT': 'nur-demo-salt'}
        with patch('sys.argv', argv), patch.dict(os.environ, env, clear=True), \
             patch.object(sync, 'stripe', side_effect=api or AssertionError('Kein Stripe-Schreibaufruf im Test')) as write_api, \
             patch.object(sync, 'stripe_get', side_effect=AssertionError('Kein Stripe-Leseaufruf im Test')) as read_api, \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(sync.main(), 0)
            if api is None:
                write_api.assert_not_called()
            read_api.assert_not_called()
        return {p['slug']: p for p in json.loads(self.out.read_text())}

    def notfall(self, **werte):
        self.products[0] = {'slug': 'notfall-ordner', 'title': 'Der Notfall-Ordner',
                            'standalone': True, 'price_cents': 1900, 'currency': 'eur', **werte}
        return self.products[0]['slug']

    def kein_ordner(self, **optionen):
        result = self.run_sync(**optionen)
        self.assertNotIn('notfall-ordner', result)
        self.assertEqual(result['en-demo-branche']['buy'], self.old_state['en-demo-branche']['link'])
        self.assertEqual(json.loads(self.state.read_text()), self.old_state)

    def test_notfall_vor_stripe_und_status_export_pruefen(self):
        for daten in ({'currency': 'chf'}, {'currency': None}, {'price_cents': 2900},
                      {'price_cents': 1900.5}, {'price_cents': '1900'}, {'price_cents': True},
                      {'title': '  '}, {'standalone': False}, {'standalone': 'true'}, {'bundle': True}):
            with self.subTest(daten=daten):
                self.notfall(**daten)
                self.kein_ordner()
                self.kein_ordner(key='')
        for feld in ('currency', 'price_cents', 'standalone', 'title'):
            self.notfall()
            del self.products[0][feld]
            self.kein_ordner()
        self.notfall()
        self.kein_ordner(danke='/en/danke-kit.html')
        self.products.append(dict(self.products[0]))
        self.kein_ordner()

    def test_notfall_seite_und_sichtbarer_einmalpreis_mussen_zum_knopf_passen(self):
        self.notfall()
        page = self.root / 'notfall-ordner.html'
        source = (ROOT / page.name).read_text()
        with patch.object(sync, 'REPO', self.root):
            self.kein_ordner()
            for alt, neu in (('19 €<small>', '19 EUR<small>'), ('19 €<small>', '29 €<small>'),
                             ('"price": "19"', '"price": "19.00"'), ('"priceCurrency": "EUR"', '"priceCurrency": "CHF"'),
                             ('id="ordner-produkt"', 'id="fremd"'), ('"@type": "Product"', '"@type": "Service"')):
                self.assertIn(alt, source)
                page.write_text(source.replace(alt, neu))
                self.kein_ordner()
            page.write_text(source + source)
            self.kein_ordner()

    def test_notfall_keine_umstellung_eines_abweichenden_altstatus(self):
        slug = self.notfall()
        for cents, waehrung in ((2900, 'eur'), (1900, 'chf'), ('1900', 'eur')):
            self.old_state[slug] = dict(self.old_state['en-demo-eigen'], cents=cents, currency=waehrung,
                                        link='https://buy.stripe.com/Demo')
            self.kein_ordner()
            self.kein_ordner(key='')

    def test_notfall_eigenes_kaufziel_erforderlich(self):
        slug = self.notfall()
        self.old_state['en-demo-branche']['link'] = 'https://buy.stripe.com/Branche'
        for link in ('', 'https://example.invalid/fremd', 'https://buy.stripe.com/Branche'):
            self.old_state[slug] = dict(self.old_state['en-demo-eigen'], link=link)
            self.kein_ordner()
            self.kein_ordner(key='')

    def test_notfall_freigabe_und_wiederanlauf_nur_mit_eigenem_rueckweg(self):
        slug = self.notfall(available=False)
        self.assertFalse(self.run_sync()[slug]['buy'])
        self.products[0]['available'] = True
        aufrufe = []

        def antwort(pfad, parameter, key):
            aufrufe.append((pfad, dict(parameter)))
            if pfad == '/payment_links':
                return demo_link(slug, 'prod_Demo', 'price_Demo', 1900)
            return {'id': 'prod_Demo' if pfad == '/products' else 'price_Demo'}

        produkt = self.run_sync(api=antwort)[slug]
        self.assertEqual([p for p, _ in aufrufe], ['/products', '/prices', '/payment_links'])
        self.assertEqual((aufrufe[1][1]['currency'], aufrufe[1][1]['unit_amount']), ('eur', '1900'))
        self.assertEqual(aufrufe[2][1]['metadata[slug]'], slug)
        self.assertEqual(aufrufe[2][1]['after_completion[redirect][url]'],
                         sync.SITE + '/danke-kit.html?slug=notfall-ordner&session_id={CHECKOUT_SESSION_ID}')
        self.assertEqual((produkt['price'], produkt['buy']), ('€19', 'https://buy.stripe.com/Demo'))
        self.old_state = json.loads(self.state.read_text())
        self.assertEqual(self.run_sync(key='')[slug], produkt)
        self.notfall(currency='chf')
        self.kein_ordner()
        self.notfall()
        self.assertEqual(self.run_sync()[slug], produkt)

    def workbook(self, **werte):
        self.products[0] = {'slug': 'ki-sichtbarkeit-audit', 'title': 'Test-Workbook',
                            'price_cents': 2900, 'currency': 'eur', **werte}
        return self.products[0]['slug']

    def test_workbook_zu_anderen_konditionen_nicht_anlegen_oder_exportieren(self):
        for daten in ({'currency': 'chf'}, {'price_cents': 1900}, {'price_cents': 2900.5},
                      {'currency': None}, {'currency': ''}, {'price_cents': '2900'}):
            with self.subTest(daten=daten):
                slug = self.workbook(**daten)
                result = self.run_sync()
                self.assertNotIn(slug, result)
                self.assertEqual(result['en-demo-branche']['buy'], self.old_state['en-demo-branche']['link'])
                self.assertEqual(json.loads(self.state.read_text()), self.old_state)

    def test_workbook_ohne_explizite_waehrung_nicht_als_euro_anlegen(self):
        slug = self.workbook()
        del self.products[0]['currency']
        self.assertNotIn(slug, self.run_sync())

    def test_workbook_abweichenden_status_unveraendert_lassen(self):
        slug = self.workbook(currency='chf')
        for cents in (2900, 1900):
            self.old_state[slug] = dict(self.old_state['en-demo-eigen'], cents=cents, currency='chf')
            for key in ('', 'demo'):
                with self.subTest(key=key, cents=cents):
                    self.assertNotIn(slug, self.run_sync(key))
                    self.assertEqual(json.loads(self.state.read_text()), self.old_state)

    def test_workbook_ohne_eindeutiges_seitenangebot_auslassen(self):
        slug = self.workbook()
        page = self.root / 'ki-sichtbarkeit-audit.html'
        source = (ROOT / page.name).read_text()
        with patch.object(sync, 'REPO', self.root):
            self.assertNotIn(slug, self.run_sync())
            for html in ('', source + source, source.replace('class="price">29 €', 'class="price">19 €'),
                         source.replace('class="price">29 €', 'class="price">29 CHF'),
                         source.replace('"price":"29"', '"price":"29.001"'),
                         source.replace('"priceCurrency":"EUR"', '"priceCurrency":"CHF"')):
                page.write_text(html)
                self.assertNotIn(slug, self.run_sync())
            self.workbook(currency='chf')
            self.assertNotIn(slug, self.run_sync())

    def test_passender_workbook_preis_behaelt_eigenen_rueckweg(self):
        slug = self.workbook()
        calls = []
        def antwort(path, params, key):
            calls.append((path, dict(params)))
            if path == '/payment_links':
                return demo_link(slug, 'demo', 'demo', 2900)
            return {'id': 'demo', 'url': 'https://example.invalid/workbook'}
        result = self.run_sync(api=antwort)
        self.assertEqual([x[0] for x in calls], ['/products', '/prices', '/payment_links'])
        self.assertEqual(calls[1][1]['currency'], 'eur')
        self.assertEqual(calls[1][1]['unit_amount'], '2900')
        self.assertEqual(calls[2][1]['metadata[slug]'], slug)
        self.assertTrue(calls[2][1]['after_completion[redirect][url]'].endswith(
            '/danke-kit.html?slug=ki-sichtbarkeit-audit&session_id={CHECKOUT_SESSION_ID}'))
        self.assertEqual(calls[2][1]['expand[]'], 'line_items')
        self.assertEqual(result[slug]['buy'], 'https://buy.stripe.com/Demo')
        self.assertEqual(result[slug]['price'], '€29')

    def test_unpassender_link_weder_exportiert_noch_im_status(self):
        slug = self.workbook()
        for feld, wert in (
            ('active', False), ('active', 1), ('livemode', False), ('metadata', {'slug': 'fremd'}),
            ('metadata', None), ('url', 'https://example.invalid/zahlweg'), ('id', ''),
            ('after_completion.type', 'hosted_confirmation'),
            ('after_completion.redirect.url', sync.SITE + '/danke-kit.html?slug=fremd&session_id={CHECKOUT_SESSION_ID}'),
            ('after_completion.redirect.url', sync.SITE + '/danke-kit.html?slug=' + slug),
            ('after_completion.redirect.url', sync.SITE + '/en/danke-kit.html?slug=' + slug + '&session_id={CHECKOUT_SESSION_ID}'),
            ('line_items', None), ('line_items.has_more', True), ('line_items.data', []),
            ('line_items.data.0.amount_subtotal', 3900), ('line_items.data.0.currency', 'chf'),
            ('line_items.data.0.quantity', 2), ('line_items.data.0.price.active', False),
            ('line_items.data.0.price.product', 'anderes'), ('line_items.data.0.price.id', 'anderer'),
            ('line_items.data.0.price.currency', 'chf'), ('line_items.data.0.price.unit_amount', 2901),
            ('line_items.data.0.price.type', 'recurring'),
        ):
            with self.subTest(feld=feld, wert=wert):
                link = demo_link(slug, 'demo', 'demo', 2900)
                teil = link
                *pfad, name = feld.split('.')
                for k in pfad:
                    teil = teil[int(k) if k.isdigit() else k]
                teil[name] = wert
                def antwort(path, params, key):
                    return link if path == '/payment_links' else {'id': 'demo'}
                self.assertEqual(self.run_sync(api=antwort)[slug]['buy'], '')
                self.assertEqual(json.loads(self.state.read_text()), self.old_state)

    def test_falsche_rueckkehr_erhaelt_altlink_und_preis(self):
        self.products[0]['available'] = True
        calls = []
        def antwort(path, params, key):
            calls.append(path)
            if path == '/payment_links':
                link = demo_link('en-demo-eigen', 'prod_demo_eigen', 'demo_neu', 1400)
                link['after_completion']['redirect']['url'] = 'https://example.invalid/falsch'
                return link
            return {'id': 'demo_neu'}
        result = self.run_sync(api=antwort)
        self.assertEqual(calls, ['/prices', '/payment_links'])
        self.assertEqual(result['en-demo-eigen']['buy'], '')
        self.assertEqual(json.loads(self.state.read_text()), self.old_state)

    def test_falsche_katalogsprache_stoppt_vor_anlage(self):
        self.catalog = self.root / 'kit-catalog-en.json'
        self.catalog.write_text(json.dumps(self.products))
        argv = ['stripe_sync.py', '--catalog', str(self.catalog), '--state', str(self.state), '--out', str(self.out)]
        with patch('sys.argv', argv), patch.dict(os.environ, {'STRIPE_API_KEY': 'demo'}, clear=True), \
             patch.object(sync, 'stripe') as schreiben, patch.object(sync, 'stripe_get') as lesen, \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(sync.main(), 1)
            schreiben.assert_not_called()
            lesen.assert_not_called()
        self.assertFalse(self.out.exists() or self.state.exists())

    def test_keine_abschaltung_bei_wiederverwendeter_link_id(self):
        self.products[0]['available'] = True
        self.old_state['en-demo-eigen']['link_id'] = 'plink_Demo'
        calls = []
        def antwort(path, params, key):
            calls.append(path)
            if path == '/payment_links':
                return demo_link('en-demo-eigen', 'prod_demo_eigen', 'demo_neu', 1400)
            return {'id': 'demo_neu'}
        self.assertEqual(self.run_sync(api=antwort)['en-demo-eigen']['buy'], '')
        self.assertEqual(calls, ['/prices', '/payment_links'])
        self.assertEqual(json.loads(self.state.read_text()), self.old_state)

    def test_abweichender_betrag_ohne_schluessel_ohne_kaufziel(self):
        self.products[0]['available'] = True
        result = self.run_sync('')
        self.assertEqual(result['en-demo-eigen']['buy'], '')
        self.assertEqual(result['en-demo-eigen']['price'], '€14')
        self.assertEqual(json.loads(self.state.read_text()), self.old_state)
        self.assertEqual(result['en-demo-branche']['buy'], self.old_state['en-demo-branche']['link'])

    def test_abweichende_waehrung_ohne_schluessel_ohne_kaufziel(self):
        for currency in ('chf', 'usd'):
            with self.subTest(currency=currency):
                self.products[0]['available'] = True
                self.products[0]['price_cents'] = 1900
                self.old_state['en-demo-eigen']['currency'] = currency
                result = self.run_sync('')
                self.assertEqual(result['en-demo-eigen']['buy'], '')
                self.assertEqual(result['en-demo-eigen']['price'], '€19')
                self.assertEqual(json.loads(self.state.read_text()), self.old_state)

    def test_fehlender_oder_ungueltiger_preisbeleg_bleibt_unbekannt(self):
        self.products[0]['available'] = True
        self.products[0]['price_cents'] = 1900
        for field, value in (('cents', None), ('cents', '1900'), ('cents', 1900.0),
                             ('cents', True), ('cents', 'kaputt'), ('currency', None),
                             ('link', None), ('link', False)):
            with self.subTest(field=field, value=value):
                old = dict(self.old_state['en-demo-eigen'])
                self.old_state['en-demo-eigen'][field] = value
                result = self.run_sync('')
                self.assertEqual(result['en-demo-eigen']['buy'], '')
                self.assertEqual(json.loads(self.state.read_text()), self.old_state)
                self.old_state['en-demo-eigen'] = old
        for field in ('cents', 'currency'):
            with self.subTest(fehlendes_feld=field):
                value = self.old_state['en-demo-eigen'].pop(field)
                result = self.run_sync('')
                self.assertEqual(result['en-demo-eigen']['buy'], '')
                self.assertEqual(json.loads(self.state.read_text()), self.old_state)
                self.old_state['en-demo-eigen'][field] = value

    def test_api_fehler_belassen_keinen_falschen_checkout(self):
        self.products[0]['available'] = True
        for currency, schritte in (('eur', ('/prices', '/payment_links',
                                           '/payment_links/plink_demo_eigen', '/prices/price_demo_eigen')),
                                   ('chf', ('/products', '/prices', '/payment_links'))):
            self.old_state['en-demo-eigen']['currency'] = currency
            for schritt in schritte:
                with self.subTest(currency=currency, schritt=schritt):
                    def antwort(path, params, key):
                        if path == schritt:
                            raise OSError('synthetischer Quellenfehler')
                        if path == '/payment_links':
                            return demo_link('en-demo-eigen', 'prod_demo_eigen', 'demo_neu', 1400)
                        return {'id': 'demo_neu', 'url': 'https://example.invalid/neu-14'}
                    result = self.run_sync(api=antwort)
                    self.assertEqual(result['en-demo-eigen']['buy'], '')
                    self.assertEqual(json.loads(self.state.read_text()), self.old_state)
                    self.assertEqual(result['en-demo-branche']['buy'], self.old_state['en-demo-branche']['link'])

    def test_passender_checkout_nach_erfolgreichem_demo_update(self):
        self.products[0]['available'] = True
        def antwort(path, params, key):
            if path == '/payment_links':
                return demo_link('en-demo-eigen', 'prod_demo_eigen', 'demo_neu', 1400)
            return {'id': 'demo_neu', 'url': 'https://example.invalid/neu-14'}
        result = self.run_sync(api=antwort)
        self.assertEqual(result['en-demo-eigen']['buy'], 'https://buy.stripe.com/Demo')
        self.assertEqual(result['en-demo-eigen']['price'], '€14')
        self.assertEqual(json.loads(self.state.read_text())['en-demo-eigen']['cents'], 1400)

    def test_http_fehler_haelt_alten_preislink_zurueck(self):
        self.products[0]['available'] = True
        for code in (401, 403, 429, 500):
            with self.subTest(http=code):
                def antwort(path, params, key):
                    raise urllib.error.HTTPError('https://example.invalid', code,
                                                 'Demo-Fehler', {}, io.BytesIO(b'Nur Testdaten'))
                result = self.run_sync(api=antwort)
                self.assertEqual(result['en-demo-eigen']['buy'], '')
                self.assertEqual(json.loads(self.state.read_text()), self.old_state)
                self.assertEqual(result['en-demo-branche']['buy'], self.old_state['en-demo-branche']['link'])

    def test_fehlende_cents_werden_auch_mit_key_nicht_angenommen(self):
        self.products[0]['available'] = True
        self.old_state['en-demo-eigen'].pop('cents')
        result = self.run_sync()
        self.assertEqual(result['en-demo-eigen']['buy'], '')
        self.assertEqual(json.loads(self.state.read_text()), self.old_state)

    def test_neues_verfuegbares_produkt_ohne_key_bleibt_ohne_kaufziel(self):
        self.products[0]['available'] = True
        self.old_state.pop('en-demo-eigen')
        result = self.run_sync('')
        self.assertEqual(len(result), len(self.products))
        self.assertEqual(result['en-demo-eigen']['buy'], '')
        self.assertEqual(result['en-demo-eigen']['price'], '€14')
        self.assertEqual(json.loads(self.state.read_text()), self.old_state)

    def test_centbetraege_werden_ohne_rundung_angezeigt(self):
        for currency, expected in (('eur', '€12.95'), ('chf', 'CHF 12.95'), ('usd', '$12.95')):
            with self.subTest(currency=currency):
                self.products[1]['price_cents'] = 1295
                self.products[1]['currency'] = currency
                self.old_state['en-demo-branche']['cents'] = 1295
                self.old_state['en-demo-branche']['currency'] = currency
                result = self.run_sync('')
                self.assertEqual(result['en-demo-branche']['price'], expected)
                self.assertEqual(result['en-demo-branche']['buy'], self.old_state['en-demo-branche']['link'])
                self.assertEqual(json.loads(self.state.read_text()), self.old_state)

    def test_gesperrtes_produkt_bleibt_trotz_key_ohne_kaufziel_und_api(self):
        for key in ('sk_demo_not_real', ''):
            with self.subTest(mit_key=bool(key)):
                result = self.run_sync(key)
                blocked = result['en-demo-eigen']
                self.assertEqual(blocked['buy'], '')
                self.assertEqual(blocked['price'], '€14')
                self.assertEqual(blocked['title'], self.products[0]['title'])
                self.assertEqual(blocked['desc'], self.products[0]['desc'])
                self.assertEqual(json.loads(self.state.read_text()), self.old_state)
                self.assertEqual(result['en-demo-branche']['buy'], self.old_state['en-demo-branche']['link'])
                self.assertEqual(result['en-demo-branche']['price'], '€12')

    def test_neues_gesperrtes_produkt_wird_ohne_api_angezeigt(self):
        self.old_state.pop('en-demo-eigen')
        result = self.run_sync()
        self.assertEqual(result['en-demo-eigen']['buy'], '')
        self.assertEqual(result['en-demo-eigen']['price'], '€14')
        self.assertEqual(json.loads(self.state.read_text()), self.old_state)
        self.assertEqual(result['en-demo-branche']['buy'], self.old_state['en-demo-branche']['link'])

    def test_ruecknahme_der_sperre_kann_bestehendes_eigenes_ziel_wiederverwenden(self):
        before = self.run_sync('')
        self.assertEqual(before['en-demo-eigen']['buy'], '')
        self.products[0]['available'] = True
        self.products[0]['price_cents'] = self.old_state['en-demo-eigen']['cents']
        after = self.run_sync('')
        self.assertEqual(after['en-demo-eigen']['buy'], self.old_state['en-demo-eigen']['link'])
        self.assertEqual(after['en-demo-eigen']['price'], '€19')
        self.assertEqual(json.loads(self.state.read_text()), self.old_state)
        self.assertEqual(after['en-demo-branche'], before['en-demo-branche'])


if __name__ == '__main__':
    unittest.main()
