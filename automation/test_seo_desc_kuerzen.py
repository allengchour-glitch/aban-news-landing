"""Ohne Shop-Zugriff. Testlauf mit python3 -m unittest test_seo_desc_kuerzen."""
import io
import json
import unittest
import urllib.error
from contextlib import redirect_stdout
from unittest.mock import patch, mock_open

if __package__:
    from . import seo_desc_kuerzen as seo
else:
    import seo_desc_kuerzen as seo

ID = "gid://shopify/Product/123"
ALT = "Camping " * 23
TITEL = "  Bisheriger Titel  "
SHOP = {"primaryDomain": {"host": "luxestyle.ch"}, "currencyCode": "CHF", "myshopifyDomain": seo.SHOP}


def produkt(text=ALT, title=TITEL):
    return {"id": ID, "status": "ACTIVE", "seo": {"title": title, "description": text}}


def lesen(p):
    return {"data": {"shop": SHOP, "product": p}}


def antwort(p):
    return {"data": {"productUpdate": {"userErrors": [], "product": p}}}


class Tests(unittest.TestCase):
    def test_kuerzung(self):
        for text in ["Wort " * 31 + "x Weiteres Ende", "A" * 74 + " " + "B" * 80 + ". Weitere Angaben"]:
            self.assertLessEqual(len(seo.kuerzen(text)), 155)
        self.assertEqual(seo.kuerzen("x" * 180), "x" * 180)

    def test_preis_und_code(self):
        text = "Reisetasche " * 8 + "CHF 16.90 " + "a" * 85
        self.assertIn("CHF 16.90", seo.kuerzen(text))
        text = "Camping " * 15 + "Jetzt –10% mit Code " + "W" * 23
        self.assertNotIn("Jetzt", seo.kuerzen(text))

    def test_keine_halbe_codezeile(self):
        for i in range(122, 155):
            text = "x" * i + " Jetzt –10% mit Code WELCOME10. Weitere Informationen im Shop."
            kurz = seo.kuerzen(text)
            self.assertLessEqual(len(kurz), 155)
            self.assertTrue("Jetzt" not in kurz or "Jetzt –10% mit Code WELCOME10." in kurz, kurz)

    def netz(self, operation, fehler):
        with patch("builtins.open", mock_open(read_data="TEST")), patch.object(seo.time, "sleep"), \
                patch.object(seo.urllib.request, "urlopen", side_effect=[fehler, io.BytesIO(b'{"data":{}}')]) as req:
            try:
                seo.gql(operation + " Test { shop { name } }")
            except (OSError, RuntimeError):
                pass
            return req.call_count

    def test_nur_leseanfrage_wiederholen(self):
        self.assertEqual(self.netz("query", urllib.error.URLError("test")), 2)
        self.assertEqual(self.netz("mutation", urllib.error.URLError("test")), 1)

    def test_quota_kein_zweiter_write(self):
        throttled = {"errors": [{"extensions": {"code": "THROTTLED"}}]}
        self.assertEqual(self.netz("mutation", io.BytesIO(json.dumps(throttled).encode())), 1)

    def lauf(self, folge, dry=False):
        with patch.object(seo, "gql", side_effect=folge) as api, patch.object(seo.time, "sleep"), \
                redirect_stdout(io.StringIO()):
            try:
                seo.lauf([ID, ID], dry)
                ok = True
            except (RuntimeError, OSError):
                ok = False
            return ok, api.call_args_list

    def test_erfolg(self):
        neu = produkt(seo.kuerzen(ALT))
        ok, calls = self.lauf([lesen(produkt()), lesen(produkt()), antwort(neu), lesen(neu)])
        self.assertTrue(ok)
        self.assertEqual(len(calls), 4)
        self.assertEqual(calls[2].args[1]["i"]["seo"], neu["seo"])
        self.assertTrue(calls[3].args[0].startswith("query"))

    def test_konflikt_vor_schreiben(self):
        for fremd in [produkt(title="Bearbeitet"), produkt("Bereits besserer Text")]:
            ok, calls = self.lauf([lesen(produkt()), lesen(fremd)])
            self.assertFalse(ok)
            self.assertEqual(len(calls), 2)
            self.assertTrue(all(c.args[0].startswith("query") for c in calls))

    def test_fehler_im_leseergebnis(self):
        p = produkt()
        del p["seo"]["title"]
        for fehler in [lesen(p), lesen(dict(produkt(), id="falsch")), lesen(dict(produkt(), status="DRAFT")),
                       {"data": {"product": produkt(), "shop": dict(SHOP, currencyCode="USD")}},
                       dict(lesen(produkt()), errors=[{"message": "Teilantwort"}])]:
            ok, calls = self.lauf([fehler])
            self.assertFalse(ok)
            self.assertEqual(len(calls), 1)

    def test_unbekannter_write_stoppt(self):
        neu = produkt(seo.kuerzen(ALT))
        for antwort1, rueck in [(antwort(neu), produkt(seo.kuerzen(ALT), None)),
                                (antwort(dict(neu, id="falsch")), neu), (TimeoutError(), neu),
                                (dict(antwort(neu), errors=[{"message": "Teilantwort"}]), neu)]:
            ok, calls = self.lauf([lesen(produkt()), lesen(produkt()), antwort1, lesen(rueck)])
            self.assertFalse(ok)
            self.assertEqual(sum(c.args[0].startswith("mutation") for c in calls), 1)

    def test_dry_und_untrennbar(self):
        for dry, text in [(True, ALT), (False, "x" * 180)]:
            ok, calls = self.lauf([lesen(produkt(text))], dry)
            self.assertTrue(ok)
            self.assertEqual(len(calls), 1)
