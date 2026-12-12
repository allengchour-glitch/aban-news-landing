"""Lokale HTML-Proben. Keine Netzaufrufe."""
import unittest
from urllib.error import HTTPError
from unittest.mock import Mock

if __package__:
    from .variantenbild_kaufweg import PROBEN, pruefen
else:
    from variantenbild_kaufweg import PROBEN, pruefen


def probe(url):
    variante = url.split("?variant=")[1]
    _, produkt, varianten = next(p for p in PROBEN if variante in p[2])
    farbe = varianten[variante]
    option = f'<input checked type="radio" data-variant-id="{variante}" value="{farbe}-USB">' if farbe else ""
    pfad = f"//luxestyle.ch/cdn/shop/files/{farbe or 'Tasche'}.jpg?v=42&amp;width="
    return f"""<main>
    <sticky-add-to-cart data-product-id="{produkt}" data-current-variant-id="{variante}">
      <img data-testid="sticky-product-image" src="{pfad}120">
    </sticky-add-to-cart>
    <media-gallery>
      <img src="{pfad}3840" class="product-media__image" fetchpriority="high">
      <img src="{pfad}720" class="product-media__image" fetchpriority="high">
    </media-gallery>
    {option}
    <form action="/cart/add"><input name="id" value="{variante}"></form>
    </main><form action="/cart/add"><input name="id" value="99"></form>"""


class KaufwegTest(unittest.TestCase):
    def test_breiten_gleiche_farbe_und_tasche_ohne_auswahl(self):
        abruf = Mock(side_effect=probe)
        self.assertEqual(pruefen(abruf, Mock()), 0)
        self.assertEqual(abruf.call_count, 4)

    def test_abweichungen(self):
        for alt, neu, erwartet in [
            ("Schwarz.jpg", "Weiss.jpg", 1),
            ('name="id" value="', 'name="id" value="0', 1),
            ('data-current-variant-id="', 'data-current-variant-id="0', 1),
            ('data-variant-id="', 'data-variant-id="0', 1),
            ("Weiss.jpg?v=42&amp;width=120", "Schwarz.jpg?v=42&amp;width=120", 1),
            ("</main>", "", 2),
            ('data-product-id="', 'data-product-id="0', 2),
            ('fetchpriority="high"', "", 2),
            ('</media-gallery>', '<img src="//luxestyle.ch/cdn/shop/x.jpg" class="product-media__image" fetchpriority="high"></media-gallery>', 2),
        ]:
            with self.subTest(feld=alt):
                self.assertEqual(pruefen(lambda url: probe(url).replace(alt, neu), Mock()), erwartet)

    def test_keine_wiederholung(self):
        for status in (401, 403, 404, 429, 500):
            abruf = Mock(side_effect=HTTPError("test", status, "Fehler", {}, None))
            self.assertEqual(pruefen(abruf, Mock()), 2)
            self.assertEqual(abruf.call_count, 1)


def selbsttest():
    unittest.main(module=__name__, argv=["selbsttest"])


if __name__ == "__main__":
    selbsttest()
