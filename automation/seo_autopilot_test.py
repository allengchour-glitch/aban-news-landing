"""Selbsttest seo_autopilot (23.11.2026): Produktblock nur bei Kopf-Treffer im Titel; Rücklesen ohne Leerraum. Aufruf aus Repo-Wurzel: python3 automation/seo_autopilot_test.py"""
import sys,os; sys.path.insert(0,'automation'); os.environ.pop('SCHARF',None)
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import importlib.util
spec=importlib.util.spec_from_file_location('sa','automation/seo_autopilot.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
F=[('Wickel','Rizinusöl-Wickel wiederverwendbar · Bauch & Nacken',True),('Wickel','Polka-Dot Wickel-Rock',False),('Wickel','Wickelbluse mit V-Ausschnitt',False),
   ('Wickel','7-Chakra Wickelarmband',False),('Wickel','Wickelkleid Midi',False),('Wickel','Bauchwickel für Rizinusöl',True),
   ('Kerzen','Duftkerze im Glas',True),('Kerzen','Kerzenhalter aus Messing',False),('Lampen','Himalaya Salzlampe 3 kg',True),('Lampen','Lampenschirm Leinen',False),
   ('Seidenkissenbezug','Seidenkissenbezug 100% Maulbeerseide',True),('Henkeltasche','Henkeltaschen-Set',False),('Henkeltasche','Damen Henkeltasche Leder',True),
   ('Gesichtsreiniger','Sanfter Gesichtsreiniger 150 ml',True),('Geschenkset','Geschenksets für Männer',True),('Chronograph','Chronograph Herrenuhr',True),
   ('Elektronik','Multifunktionales Reparatur-Set für Elektronik',False),('Elektronik','Reise-Organizer für Elektronik',False),
   ('Kerzen','Aromatherapie Kerzen- & Seifenform',False),('Kerzen','Silikonform Häschenohren – Backen & Kerzen giessen',False),('Kerzen','Schaumform für Kerzen',False),
   ('Kerzen','Silikonform Muschel-Kerzen',False),('Kerzen','Duftkerzen 3er-Set Vanille',True),('Kerzen','Set Duftkerzen Vanille',True),
   ('Gesichtspflege','LED-Farblicht-Pflaster für die Gesichtspflege',False),('Gesichtspflege','Kupfer Peptid Gesichtspflege Liquid',True),('Crossbody','Elegante Umhängetasche in Lack-Optik – Crossbody, kompakt (3 Farben)',True),('Seidenkissenbezug','Satin-Seidenkissenbezug 2er-Set – sanft zu Haut & Haar',True)]
bad=[(w,t,e) for w,t,e in F if m.titel_traegt(w,t)!=e]
print('titel_traegt: Fälle',len(F),'falsch',bad)
assert m.body_gleich('<ul><li>a</li></ul>','<ul>\n<li>a</li>\n</ul>') and not m.body_gleich('<p>a</p>','<p>b</p>')
assert m.ERWACHSENE.search(m.norm('Männer-Geschenke unter 50 CHF')) and m.KIND.search(m.norm('Winter-Geschenkset für Kinder'))



class RatgeberAuswahlTest(unittest.TestCase):
    def test_preisgrenzen_fuer_neue_produktkarten(self):
        grenze = m.unter_chf("Geschenke unter CHF 30")
        self.assertEqual(grenze, m.unter_chf("Cadeaux à moins de 30 francs"))
        self.assertEqual(grenze, m.unter_chf("Kleine Ideen", "geschenke-unter-30-franken-2026"))
        for bis, waehrung, ok in [("29.99","CHF",True),("30","CHF",False),("38.90","CHF",False),
                                  ("24","USD",False),("NaN","CHF",False)]:
            band={"minVariantPrice":{"amount":"16.90","currencyCode":waehrung},
                  "maxVariantPrice":{"amount":bis,"currencyCode":waehrung}}
            self.assertEqual(m.preis_passt(grenze,band),ok)
        self.assertFalse(m.preis_passt(grenze,None))

    def test_kein_abgeschnittener_suchtext(self):
        for text, ok in [("Tipp für jeden An…",False), ("A"*160,False), ("Ein kompletter Satz.",True)]:
            befunde=m.regeln(dict(html="",handle="test",seo_text=text),[])
            self.assertEqual(any("seo_text" in x for x in befunde),not ok)

    def test_keine_fremden_zielgruppen_im_damenratgeber(self):
        for slug in ('baby-waffel-overall-aus-baumwolle-617400', 'baby-jumpsuit-mit-leopardenmuster-610500',
                     'hunde-jumpsuit-atmungsaktiv-633000', 'baby-overall-mit-blumenmuster-608900',
                     'baby-einteiler-mit-barenmotiv-zweiteilig-624300', 'herren-jeanshemd', 'kinder-corduroy-set'):
            self.assertFalse(m.zielgruppe_passt('Jumpsuits Damen kaufen', 'Jumpsuit', slug), slug)
        for title in ('Damenparfum', 'Parfum für Damen', 'Jungen-Hose'):
            self.assertFalse(m.zielgruppe_passt('Parfum kaufen Herren', title, 'neutral'), title)

    def test_passende_und_neutrale_produkttitel(self):
        for thema, produkt in [('Jumpsuits Damen', 'Jumpsuit mit Bindedetail'), ('Damen', 'Hose für Damen'),
                                ('Hundebett kaufen', 'Hundebett XXL'), ('Für Damen', 'Hundert Stück'),
                                ('Jeans für Damen', 'Unisex Jeans für Herren und Damen'),
                                ('Für Damen und Herren', 'Herrenuhr'), ('Winterkleidung für Kleinkinder', 'Kinderjacke'),
                                ('Parfum für Männer', 'Unisex-Parfum')]:
            self.assertTrue(m.zielgruppe_passt(thema, produkt, 'artikel'), (thema, produkt))

    def test_auswahl_vor_acht_treffern(self):
        def prod(slug):
            return dict(status='ACTIVE', handle=slug, title='Jumpsuit', featuredMedia={'preview':{'image':{'url':'https://example.org/bild'}}},
                        variants={'nodes':[{'availableForSale':True}]},
                        priceRangeV2={'minVariantPrice':{'amount':'20.00','currencyCode':'CHF'},'maxVariantPrice':{'amount':'25.00','currencyCode':'CHF'}})
        nodes=[prod('baby-overall-'+str(i)) for i in range(8)] + [prod('damen-overall-'+str(i)) for i in range(6)]
        with patch.object(m,'gql',return_value={'collectionByHandle':{'title':'Jumpsuits','products':{'nodes':nodes}}}):
            _,auswahl=m.ware('jumpsuits-overalls','Jumpsuits für Damen')
        self.assertEqual([p['handle'] for p in auswahl], [n['handle'] for n in nodes[8:]])

    def test_aktualisierung_haelt_falsche_produkte_zurueck(self):
        from types import SimpleNamespace
        def prod(slug):
            return dict(status='ACTIVE', handle=slug, title='Jumpsuit', featuredMedia={'preview':{'image':{'url':'bild'}}},
                        variants={'nodes':[{'availableForSale':True}]},
                        priceRangeV2={'minVariantPrice':{'amount':'20.00','currencyCode':'CHF'},'maxVariantPrice':{'amount':'25.00','currencyCode':'CHF'}})
        nodes=[prod(s) for s in ('baby-overall', 'hunde-jumpsuit', 'herren-overall', 'overall-rot', 'damen-overall', 'jumpsuit-weiss')]
        with patch.dict(sys.modules, titel_kauderwelsch_wache=SimpleNamespace(gemini=lambda _: {'woerter':['Jumpsuit']})), \
             patch.object(m,'gql',return_value={'products':{'nodes':nodes}}):
            _,items=m.ware_zum_thema('Jumpsuits für Damen','ratgeber')
            self.assertEqual([p['handle'] for p in items],[n['handle'] for n in nodes[3:]])
            with self.assertRaises(RuntimeError):
                del nodes[-1]
                m.ware_zum_thema('Jumpsuits für Damen','ratgeber')

    def test_versandschwelle_ist_oeffentlich_50(self):
        produkte=[dict(handle='tasche',preis='45.00',titel='Tasche')]
        for zusatz,ok in [('Gratis Versand ab CHF 45.',False), ('Gratisversand ab CHF 45.00',False),
                           ('Kostenloser Versand ab CHF 45',False),('Versandkostenfrei ab CHF 50.',True),
                           ('Gratis Versand ab CHF 50.',True),('Die Tasche für CHF 45.00',True)]:
            artikel=dict(html='<p>Du suchst eine Tasche. '+zusatz+'</p>',handle='taschen',faq=[])
            befunde=m.regeln(artikel,produkte)
            self.assertEqual(any('Versandgrenze' in b or 'Preis nicht in' in b for b in befunde),not ok,zusatz)

    def test_preise_nicht_zwischen_produkten_tauschen(self):
        produkte = [dict(handle='p'+str(i), titel='Etui', preis=preis,
                    preisband={k:dict(currencyCode='CHF',amount=preis) for k in ('minVariantPrice','maxVariantPrice')})
                    for i, preis in enumerate(['19.90', '24.90', '38.90'])]
        for preis, ok in [('19.90',True),('24.90',False),('38.90',False),('60.00',False),('30.00',False),('19.90–38.90',False)]:
            art = dict(titel='Geschenke unter CHF 30',handle='ideen',
                       html=f'<p>Ideen unter CHF 30. <a href="/products/p0">A</a> (CHF {preis})</p>')
            fehler = [s for s in m.regeln(art, produkte) if 'Preis' in s]
            self.assertEqual(not fehler, ok, (preis, fehler))

    def test_kein_unbelegter_sechziger(self):
        self.assertTrue(any('Preis nicht in' in s for s in m.regeln(dict(html='Nur CHF 60.00',handle='ideen'), [])))

    def test_jeans_und_keine_jeanskleider(self):
        for name, passt in [('Jeanskleid',False), ('Damen-Jeanshemd',False),
                             ('Jeans-Jacke',False), ('Damenjeans mit weitem Bein',True),
                             ('Skinny-Jeans',True), ('Jeanshose mit hohem Bund',True),
                             ('Rock aus Jeansstoff',False), ('Damenkleid',False)]:
            self.assertEqual(m.zielgruppe_passt('Jeans kaufen Damen', name, 'stil'), passt, name)
        self.assertTrue(m.zielgruppe_passt('Jeansjacken für Damen', 'Jeansjacke', 'jacke'))
        self.assertTrue(m.zielgruppe_passt('Geschenke für Damen', 'Jeanskleid', 'jeanskleid'))

    def test_titelbild_nur_aus_passenden_verlinkten_produkten(self):
        produkte = [{"handle":h,"bild":"bild-"+h,"titel":name} for h,name in
                    [("fehlt","Overall"), ("baby","Baby-Overall"), ("modell","Jumpsuit für Damen")]]
        art = dict(titel="Jumpsuits Damen", html='<a href="/products/baby">A</a><a href="/products/modell">B</a>')
        self.assertEqual(m.titelbild(art, produkte), {"url":"bild-modell","altText":"Jumpsuit für Damen"})

    def test_keine_beliebige_abbildung_bei_unbelegter_variante(self):
        art = dict(titel="Mode", html='<a href="/products/x?variant=1234">A</a>')
        with patch.object(m, "gql") as aufruf, self.assertRaises(RuntimeError):
            m.titelbild(art, [{"handle":"x","bild":"bild-x","titel":"Beispiel"}])
        aufruf.assert_not_called()

    def test_regelpreis_bleibt_begrenzt(self):
        artikel=dict(html='<p>Du findest hier eine Tasche für CHF 50.</p>',handle='taschen',faq=[])
        self.assertTrue(any('Preis nicht in' in x for x in m.regeln(artikel,[])))


class AuffrischungTest(unittest.TestCase):
    variante = '<a href="/products/vintage?variant=55751175569793">Set mit Ring</a>'
    artikeltext = '<a href="/collections/geschenke">Geschenke</a>'
    karte = {"handle": "vintage", "titel": "Vintage-Schmuck", "preistext": "CHF 18.90"}

    def auffrischen(self, redaktion, karten, auswahl, geaendert=False):
        # Vorhandene strukturierte FAQ. Diese Tests betreffen nur den Produktblock.
        body = (self.artikeltext + redaktion + '<script type="application/ld+json">{"@type":"FAQPage"}</script>'
                + m.block_ersetzen("", m.MARKE_P, karten))
        artikel = {"id": "gid://shopify/Article/1", "handle": "schmuck", "title": "Schmuck",
                   "body": body, "isPublished": True}
        geschrieben = []

        def shopify(query, variables=None, versuche=8):
            if "articles(first:" in query:
                return {"articles": {"nodes": [artikel], "pageInfo": {"hasNextPage": False}}}
            if "node(id:$id)" in query:
                return {"node": dict(artikel, body=body + " später" if geaendert else body)}
            if "articleUpdate(" in query:
                self.assertEqual(versuche, 1)
                geschrieben.append(variables["a"]["body"])
                return {"articleUpdate": {"article": {"body": geschrieben[-1]}, "userErrors": []}}
            self.fail("Unerwarteter Shopify-Aufruf im Offline-Test")

        with TemporaryDirectory() as tmp, patch.dict(os.environ, {"NUR": ""}), redirect_stdout(StringIO()):
            with patch.multiple(m, gql=shopify, ware_zum_thema=auswahl, besuche_je_artikel=dict,
                                AUFFRISCH_LEDGER=Path(tmp) / "ledger.tsv", SCHARF=True):
                m.auffrischen(1)
        return geschrieben

    def test_ausgewaehlte_variante_im_haupttext(self):
        tasse = {"handle": "tasse", "titel": "Keramiktasse", "preistext": "CHF 19.90–20.90"}
        (body,) = self.auffrischen(self.variante, "alt", Mock(return_value=("Schmuck", [self.karte, tasse])))
        self.assertIn(self.variante, body)
        self.assertNotIn('href="/products/vintage"', body)
        self.assertIn('href="/products/tasse"', body)

    def test_preisband_an_der_karte(self):
        preise = {"minVariantPrice": {"amount": "19.90", "currencyCode": "CHF"},
                  "maxVariantPrice": {"amount": "20.90", "currencyCode": "CHF"}}
        karte = dict(self.karte, preistext=m.chf_preisspanne(preise))
        self.assertIn("CHF 19.90–20.90", m.produkt_block([karte], "geschenke", "Geschenke"))
        self.assertEqual(m.chf_preisspanne({"minVariantPrice": preise["minVariantPrice"]}), "")

    def test_unklare_auswahl_behaelt_karten(self):
        auswahl = Mock(side_effect=RuntimeError("Warenauskunft fehlt"))
        self.assertEqual(self.auffrischen("", "bestehende Karte", auswahl), [])
        auswahl.assert_called_once()

    def test_redaktionelle_variante_im_block(self):
        auswahl = Mock()
        self.assertEqual(self.auffrischen("", self.variante, auswahl), [])
        auswahl.assert_not_called()

    def test_spaetere_redaktionelle_aenderung(self):
        auswahl = Mock(return_value=("Schmuck", [self.karte]))
        self.assertEqual(self.auffrischen("", "bestehende Karte", auswahl, geaendert=True), [])



class UnklarerSchreibstandTest(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ledger = Path(self.tmp.name) / "auffrischen.tsv"
        self.alt = '<a href="/collections/geschenke">Geschenke</a>'
        self.neu = '<p>Vintage Schmuck</p>'
        self.artikel = {"id": "gid://shopify/Article/1", "handle": "schmuck", "title": "Schmuck",
                        "isPublished": True, "body": self.alt}

    def verloren(self, lesen):
        schreibaufruf = Mock(side_effect=RuntimeError("Verbindung unterbrochen"))
        with patch.multiple(m, gql=schreibaufruf, artikel_lesen=lesen, AUFFRISCH_LEDGER=self.ledger):
            with redirect_stdout(StringIO()):
                status = m.artikel_einmal_schreiben(self.artikel, self.neu, "produkte:schmuck")
            offen = m.auffrisch_ledger()["schmuck"]
        self.assertEqual(len(offen), 7)
        self.assertEqual(offen[4:], [self.artikel["id"], m.body_hash(self.alt), m.body_hash(self.neu, shopify=True)])
        schreibaufruf.assert_called_once()
        self.assertEqual(schreibaufruf.call_args.kwargs, {"versuche": 1})
        lesen.assert_called_once_with(self.artikel["id"])
        return status

    def test_ein_schreibversuch_am_transport(self):
        netz = Mock(side_effect=TimeoutError("offline"))
        with patch.object(m.urllib.request, "urlopen", netz), patch.object(m.time, "sleep") as pause:
            with patch.dict(os.environ, {"SHOPIFY_ADMIN_TOKEN": "offline-attrappe"}), redirect_stderr(StringIO()):
                with self.assertRaises(RuntimeError):
                    m.gql("mutation { beispiel }", {}, versuche=1)
        netz.assert_called_once()
        pause.assert_not_called()

    def test_verloren_nach_erfolg(self):
        self.assertEqual(self.verloren(Mock(return_value=dict(self.artikel, body=self.neu))), "ok")

    def test_verloren_und_fremdaenderung(self):
        self.assertEqual(self.verloren(Mock(return_value=dict(self.artikel, body="<p>VintageSchmuck</p>"))), "unklar")

    def test_verloren_und_lesefehler(self):
        self.assertEqual(self.verloren(Mock(side_effect=RuntimeError("Lesen nicht möglich"))), "unklar")

    def test_folgelauf_original_ziel_und_fremdfassung(self):
        karte = dict(AuffrischungTest.karte)
        for stand, erwartet in [(self.alt, 1), (self.neu, 0), ("<p>Fremdfassung</p>", 0)]:
            with self.subTest(stand=stand), patch.object(m, "AUFFRISCH_LEDGER", self.ledger):
                m.auffrisch_beleg("schmuck", "unklar", "produkte:schmuck", self.artikel["id"],
                                  m.body_hash(self.alt), m.body_hash(self.neu, shopify=True))
                artikel = dict(self.artikel, body=stand)
                def shopify(query, variables=None):
                    self.assertIn("articles(first:", query)
                    return {"articles": {"nodes": [artikel], "pageInfo": {"hasNextPage": False}}}
                auswahl = Mock(return_value=("Schmuck", [karte]))
                schreiben = Mock(return_value="ok")
                with patch.multiple(m, gql=shopify, ware_zum_thema=auswahl, besuche_je_artikel=dict,
                                    artikel_lesen=Mock(return_value=artikel), artikel_einmal_schreiben=schreiben, SCHARF=True):
                    with patch.dict(os.environ, {"NUR": "schmuck"}), redirect_stdout(StringIO()):
                        m.auffrischen(1)
                self.assertEqual(schreiben.call_count, erwartet)
                self.assertEqual(auswahl.call_count, erwartet)
                self.assertEqual(m.auffrisch_ledger()["schmuck"][2], "unklar" if stand not in (self.neu, self.alt) else "ok")

import time  # noqa: E402


class FaelligkeitTest(unittest.TestCase):
    """04.12.2026: «teil»/«fehler» waren bei JEDEM Lauf fällig → derselbe Artikel wurde 134× neu geschrieben (162 von 188 Überschreibungen auf zwei Artikel)."""
    jetzt = time.mktime(time.strptime("2026-12-04 08:00", "%Y-%m-%d %H:%M"))
    heute = "2026-12-04"

    def test_teil_und_fehler_heute_schon_versucht_nicht_noch_einmal(self):
        for status in ("teil", "fehler"):
            self.assertFalse(m.ist_faellig(("a", "2026-12-04", status, "produkte:Kaffee"), self.jetzt, self.heute), status)

    def test_teil_und_fehler_gestern_versucht_heute_wieder(self):
        for status in ("teil", "fehler"):
            self.assertTrue(m.ist_faellig(("a", "2026-12-03", status, "faq-später"), self.jetzt, self.heute), status)

    def test_ok_erst_nach_produkt_tagen(self):
        self.assertFalse(m.ist_faellig(("a", "2026-11-05", "ok", ""), self.jetzt, self.heute))   # 29 Tage
        self.assertTrue(m.ist_faellig(("a", "2026-11-04", "ok", ""), self.jetzt, self.heute))    # 30 Tage = PRODUKT_TAGE
        self.assertTrue(m.ist_faellig(("a", "2026-10-01", "ok", ""), self.jetzt, self.heute))

    def test_ohne_ledgereintrag_immer_faellig(self):
        self.assertTrue(m.ist_faellig(None, self.jetzt, self.heute))

    def test_heute_ohne_uebergabe_nimmt_das_tagesdatum(self):
        z = ("a", time.strftime("%Y-%m-%d"), "teil", "")
        self.assertFalse(m.ist_faellig(z, time.time()))

    def test_auffrischen_nutzt_ist_faellig(self):
        quelle = Path("automation/seo_autopilot.py").read_text(encoding="utf-8")
        self.assertIn("return ist_faellig(led.get(a[\"handle\"]), jetzt)", quelle)
        self.assertNotIn('z[2] in ("fehler", "teil") or', quelle)   # die alte Zeile darf nicht zurückkommen


class AufseherDrosselTest(unittest.TestCase):
    """Der Aufseher darf den Autopilot-Block nicht bei jedem Zyklus starten (344 Läufe am 03.12.)."""
    quelle = Path("automation/fixer_keepalive.sh").read_text(encoding="utf-8")

    def test_versuchsmarke_vorhanden_und_zwei_stunden(self):
        self.assertIn("SA_VERSUCH=/tmp/seo_autopilot_versuch.stamp", self.quelle)
        self.assertRegex(self.quelle, r'stat -c %Y "\$SA_VERSUCH"[^\n]*-gt 7200 \] && touch "\$SA_VERSUCH"; then')

    def test_tagesmarke_bleibt(self):
        self.assertIn("SCHARF=1 MAX=1 timeout 1800 python3 automation/seo_autopilot.py && touch '$SA_MARKE'", self.quelle)
        self.assertIn('[ ! -f "$SA_MARKE" ]', self.quelle)

    def test_shell_syntax(self):
        import subprocess
        r = subprocess.run(["bash", "-n", "automation/fixer_keepalive.sh"], capture_output=True, text=True, timeout=60)
        self.assertEqual((r.returncode, r.stderr.strip()), (0, ""))


ergebnis = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
sys.exit(1 if bad or not ergebnis.wasSuccessful() else 0)
