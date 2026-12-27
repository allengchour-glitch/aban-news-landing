"""Öffentliche Buchanfrage und ihre Abgrenzung von anderen Kaufzielen."""
import json
from pathlib import Path
import re
import unittest
from urllib.parse import parse_qs, urlsplit

from tools.entwicklerbuero.verbund import Seite

ROOT = Path(__file__).resolve().parents[1]


class BuchanfrageTest(unittest.TestCase):
    def setUp(self):
        self.html = (ROOT / "ki-sichtbarkeit-buch.html").read_text(encoding="utf-8")
        self.seite = Seite(self.html)

    def test_anfrage_und_webmail_stimmen_ohne_javascript_ueberein(self):
        mail = urlsplit(self.seite.ziel("buybtn"))
        self.assertEqual((mail.scheme, mail.path), ("mailto", "hallo@abannews.com"))
        self.assertIn(f'id="empfaenger">{mail.path}</strong>', self.html)
        betreff = re.search(r'id="betreff">([^<]+)</strong>', self.html)[1]
        self.assertIn("Von KI gefunden werden", betreff)
        self.assertTrue(self.seite.hat("textarea", id="buchtext", readonly=""))
        text = re.search(r'<textarea id="buchtext"[^>]*>(.*?)</textarea>', self.html, re.S)[1]
        self.assertEqual(parse_qs(mail.query, keep_blank_values=True),
                         {"subject": [betreff], "body": [text.replace("\n", "\r\n")]})
        self.assertIn("9,99 €", text)
        self.assertIn("PDF und EPUB auf Deutsch und Englisch", text)
        self.assertNotRegex(self.seite.code, r"BUCH_BUY_URL|ABAN_BUCH|buybtn|\.href\s*=")

    def test_angebot_ohne_fremden_checkout(self):
        buch = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)[1])
        self.assertEqual(buch["name"], "Von KI gefunden werden")
        self.assertEqual(buch["inLanguage"], ["de", "en"])
        angebot = buch["offers"]
        self.assertEqual((angebot["price"], angebot["priceCurrency"]), ("9.99", "EUR"))
        self.assertNotIn("availability", angebot)
        self.assertIn('class="price">9,99 €', self.html)
        self.assertNotRegex(self.html, r'Sofort-Download|lemonsqueezy|buy\.stripe|/js/buch-config|href="#"')
        self.assertTrue(self.seite.hat("a", href="/ki-sichtbarkeit-audit.html"))
        for datei in ("shop-products.json", "shop-products-en.json"):
            katalog = json.loads((ROOT / "data" / datei).read_text(encoding="utf-8"))
            self.assertTrue({"ki-sichtbarkeit-buch", "en-ki-sichtbarkeit-buch"}.isdisjoint(
                p["slug"] for p in katalog))

    def test_beide_leseproben_ohne_vollversionen(self):
        for sprache, zusatz in (("de", ""), ("en", "-en")):
            probe = f"/downloads/ki-sichtbarkeit-buch{zusatz}-sample.pdf"
            self.assertTrue(self.seite.hat("a", href=probe, hreflang=sprache))
            with (ROOT / probe[1:]).open("rb") as f:
                self.assertEqual(f.read(5), b"%PDF-")
        self.assertNotRegex(self.html, r'ki-sichtbarkeit-buch(?:-en)?\.(?:pdf|epub|zip)')
