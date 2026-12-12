"""Offline-Gegenprobe des Preiswächters mit simulierten Shopify-Antworten."""
import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

spec = spec_from_file_location("blog_preise", Path(__file__).with_name("blog_preise_aktualisieren.py"))
blog = module_from_spec(spec)
with patch.object(sys, "path", list(sys.path)):
    spec.loader.exec_module(blog)

SLUG = "geschenke-unter-30-franken-2026"
VAR = "gid://shopify/ProductVariant/321"
TASSE = '<a href="/products/tasse?variant=321#editor">Keramiktasse</a> kostet CHF 22.90.'
ROUGE = '<a href="/products/rouge">Rouge</a> (CHF 38.90)'
ETUI = '<a href="/products/etui">Etui</a> (CHF 16.90)'


class Preisgrenzen(unittest.TestCase):
    def lauf(self, html, live, *, variant=None, handle=SLUG, title="Geschenke unter CHF 30", scharf=True):
        article = {"id": "gid://shopify/Article/1", "title": title, "handle": handle, "body": html}
        writes, log = [], io.StringIO()

        def gql(query, variables, **kwargs):
            if query.startswith("mutation"):
                self.assertEqual(kwargs, {"versuche": 1})
                writes.append(variables["b"])
                article["body"] = variables["b"]
                return {"articleUpdate": {"userErrors": [], "article": {"id": article["id"]}}}
            if "node(id:" in query:
                return {"shop": {"primaryDomain":{"host":"luxestyle.ch"}, "currencyCode":"CHF"}, "node":dict(article)}
            if "nodes(ids:" in query:
                self.assertEqual(variables, {"ids": [VAR]})
                return {"nodes": [variant]}
            raise AssertionError(query)

        with TemporaryDirectory() as tmp, redirect_stdout(log), patch.object(blog.time, "sleep"), \
                patch.multiple(blog, lade_artikel=lambda: [article], preise_live=lambda hs: live, gql=gql,
                               SCHARF=scharf, LIMIT=10, AUSGABE=Path(tmp) / "bericht.json",
                               VORHER_DIR=tmp, LEDGER=Path(tmp) / "ledger.tsv"):
            blog.main()
            report = json.loads(blog.AUSGABE.read_text(encoding="utf-8"))
        return writes, report.get("preisgrenzen", []), log.getvalue()

    def test_bereits_zu_teuer_auch_ohne_preisaenderung(self):
        for scharf in (False, True):
            writes, warn, log = self.lauf(ROUGE, {"rouge": ("ACTIVE", 38.90, 38.90)}, scharf=scharf)
            self.assertFalse(writes)
            self.assertEqual([w["status"] for w in warn], ["Konflikt"])
            for text in (SLUG, "rouge", "Konflikt", "38.9"):
                self.assertIn(text, log)

    def test_grenze_ist_strikt_auch_fuer_ab_und_karten(self):
        for price in (30, 38.90):
            for html in [ETUI, ETUI.replace("CHF", "ab CHF"), ETUI.replace(" (CHF 16.90)", "</div><div>ab CHF 16.90</div>")]:
                writes, warn, _ = self.lauf(html, {"etui": ("ACTIVE", price, 45)})
                self.assertFalse(writes)
                self.assertEqual(warn[0]["status"], "Konflikt")

    def test_ueberteuerter_text_trotz_guenstiger_variante(self):
        writes, warn, _ = self.lauf(ROUGE.replace("CHF", "ab CHF"), {"rouge": ("ACTIVE", 18.90, 40)})
        self.assertFalse(writes)
        self.assertEqual(warn[0]["text_chf"], 38.9)

    def test_oberer_betrag_in_bestehender_karte(self):
        for band in ["19.90–38.90", "19,90 - CHF 38,90", "19.90 bis 38.90", "19.90 à CHF 38.90"]:
            html = f'<li><a href="/products/rouge">Rouge</a> – CHF {band}</li>'
            writes, warn, _ = self.lauf(html, {"rouge": ("ACTIVE", 19.90, 25.90)})
            self.assertFalse(writes)
            self.assertEqual((warn[0]["status"],warn[0]["text_chf"]),("Konflikt",38.9))

    def test_guenstiges_ziel_bleibt_bearbeitbar(self):
        writes, warn, _ = self.lauf(ETUI, {"etui": ("ACTIVE", 29.98, 29.99)})
        self.assertEqual(writes, [ETUI.replace("CHF 16.90", "ab CHF 29.98")])
        self.assertFalse(warn)

    def test_gemischtes_preisband_verlangt_variante(self):
        writes, warn, _ = self.lauf(ETUI, {"etui": ("ACTIVE", 29.99, 31)})
        self.assertFalse(writes)
        self.assertEqual(warn[0]["status"], "unklar")

    def test_gegenprobe_bei_aenderung_stoppt(self):
        a = dict(id="1", title="Auswahl", handle="shop", body=ETUI)
        shop = {"primaryDomain":{"host":"luxestyle.ch"}, "currencyCode":"CHF"}
        for s, z in [(dict(shop, currencyCode="USD"), a), (shop, dict(a, body="neu")), (shop,dict(a,id="2"))]:
            with patch.object(blog, "gql",return_value={"shop":s,"node":z}), self.assertRaises(RuntimeError):
                blog.gegenlesen(a, ETUI)

    def test_nur_genau_die_verlinkte_variante(self):
        live = {"tasse": ("ACTIVE", 15, 35), "etui": ("ACTIVE", 18.90, 18.90)}
        v = {"id": VAR, "product": {"handle": "tasse", "status": "ACTIVE"}, "price": "22.90", "availableForSale": True}
        writes, warn, _ = self.lauf(TASSE + ETUI, live, variant=v)
        self.assertEqual(writes, [TASSE + ETUI.replace("16.90", "18.90")])
        self.assertFalse(warn)
        for value, status in [(dict(v, price="30"), "Konflikt"), (None, "unklar"), (dict(v, availableForSale=False),"unklar"),
                              (dict(v, id=VAR + "9"), "unklar"), (dict(v, product={"handle": "falsch", "status": "ACTIVE"}), "unklar")]:
            writes, warn, _ = self.lauf(TASSE + ETUI, live, variant=value)
            self.assertFalse(writes)
            self.assertEqual((warn[0]["status"], warn[0]["variante"]), (status, "321"))

    def test_fr_sprache_und_mehrere_parameter(self):
        link = '<a class="prix" href="/fr/products/tasse?x=1&amp;variant=321">Tasse à CHF 30,00</a>'
        writes, warn, _ = self.lauf(link, {}, handle="idees", title="Cadeaux à moins de CHF 30")
        self.assertFalse(writes)
        self.assertEqual((warn[0]["status"], warn[0]["text_chf"], warn[0]["variante"]), ("Konflikt", 30, "321"))

    def test_leer_fehlend_draft_unbekannt(self):
        for html, live in [("", {}), (ETUI, {}), (ETUI, {"etui": ("DRAFT", 5, 5)}), (ETUI, {"etui": None}),
                           (TASSE.replace("321", ""), {}), (TASSE.replace("321", "321&amp;variant=322"), {})]:
            writes, warn, _ = self.lauf(html, live, title="")
            self.assertFalse(writes)
            self.assertEqual(warn[0]["status"], "unklar")
            self.assertIsNone(warn[0]["live_chf"])

    def test_ohne_grenze_unveraendert(self):
        writes, warn, _ = self.lauf(ETUI, {"etui": ("ACTIVE", 35, 35)}, title="Tipps für unterwegs", handle="tipps")
        self.assertFalse(warn)
        self.assertEqual(writes, [ETUI.replace("16.90", "35.00")])

    def test_fehlende_oder_ungueltige_preise_nicht_als_null(self):
        for x in [None, "", "NaN", "Infinity", False, "-1"]:
            v = {"id": VAR, "product": {"handle": "tasse", "status": "ACTIVE"}, "price": x, "availableForSale": True}
            writes, warn, _ = self.lauf(TASSE, {}, variant=v)
            self.assertFalse(writes)
            self.assertEqual(warn[0]["status"], "unklar")
            self.assertIsNone(warn[0]["live_chf"])
            p = {"status": "ACTIVE", "priceRangeV2": {"minVariantPrice": {"amount": x,"currencyCode":"CHF"}, "maxVariantPrice": {"amount": "35","currencyCode":"CHF"}}}
            with patch.object(blog, "gql", return_value={"p0": p}):
                self.assertIsNone(blog.preise_live({"etui"})["etui"])
