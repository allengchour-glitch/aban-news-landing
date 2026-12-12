"""LuxeStyle, zwei DE-Kaufwege. --selbsttest offline, --oeffentlich höchstens vier GET.

0 = kein Signal, 1 = Abweichung prüfen, 2 = unbekannt oder unvollständig.
Vergleicht das ausgelieferte HTML. Keine Farberkennung, JS-, Rechte- oder Kauffreigabe.
"""
import argparse
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener


# Nur diese beiden Produkte. Gleiche Farbe darf das Leitbild teilen.
PROBEN = (
    ("sternenprojektor-fur-kinderzimmer-054208", "15449432621441",
     {"55881805201793": "Weiss", "55881805234561": "Schwarz", "55881805267329": "Weiss"}),
    ("samt-handtasche-schwarz-fgack14062", "15470011842945", {"55970876227969": None}),
)


class KeinUmweg(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def lesen(url):
    with build_opener(KeinUmweg()).open(url, timeout=12) as r:
        if r.status != 200 or r.headers.get_content_type() != "text/html":
            raise ValueError(f"Antwort {r.status}, {r.headers.get_content_type()}")
        return r.read(4_000_000).decode("utf-8")


def bild(src):
    u = urlsplit(src or "")
    if u.hostname != "luxestyle.ch" or not u.path.startswith("/cdn/shop/"):
        raise ValueError("Unbekannte Bildquelle")
    return u.path + "?v=" + parse_qs(u.query).get("v", [""])[0]


class Kaufweg(HTMLParser):
    def __init__(self):
        super().__init__()
        self.aktiv = set()
        self.felder = {k: set() for k in ("produkt", "leiste", "korb", "wahl", "foto", "mini")}
        self.vollstaendig = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "main":
            self.aktiv.add(tag)
        if "main" not in self.aktiv:
            return
        f = self.felder
        if tag == "sticky-add-to-cart":
            self.aktiv.add(tag)
            f["produkt"].add(a.get("data-product-id"))
            f["leiste"].add(a.get("data-current-variant-id"))
        elif tag == "media-gallery" or (tag == "form" and a.get("action") == "/cart/add"):
            self.aktiv.add(tag)
        elif tag == "input" and "form" in self.aktiv and a.get("name") == "id":
            f["korb"].add(a.get("value"))
        elif tag == "input" and a.get("type") == "radio" and "checked" in a and "data-variant-id" in a:
            f["wahl"].add((a["data-variant-id"], a.get("value") or ""))
        elif tag == "img" and "sticky-add-to-cart" in self.aktiv and a.get("data-testid") == "sticky-product-image":
            f["mini"].add(bild(a.get("src")))
        elif tag == "img" and "media-gallery" in self.aktiv and a.get("fetchpriority") == "high":
            if "product-media__image" in a.get("class", "").split():
                f["foto"].add(bild(a.get("src")))

    def handle_endtag(self, tag):
        if tag == "main" and tag in self.aktiv:
            self.vollstaendig = True
        self.aktiv.discard(tag)

    def wert(self, name):
        werte = self.felder[name]
        if not self.vollstaendig or len(werte) != 1 or not all(werte):
            raise ValueError(f"{name} fehlt, unvollständig oder mehrdeutig")
        return next(iter(werte))


def pruefen(abruf=lesen, melden=print):
    status = 0
    for handle, produkt, varianten in PROBEN:
        fotos = {}
        for variante, farbe in varianten.items():
            try:
                seite = Kaufweg()
                seite.feed(abruf(f"https://luxestyle.ch/products/{handle}?variant={variante}"))
                seite.close()
                if seite.wert("produkt") != produkt:
                    raise ValueError("Produktidentität abweichend")
                wahl, text = seite.wert("wahl") if farbe else (variante, "")
                foto, mini = seite.wert("foto"), seite.wert("mini")
                leiste, korb = seite.wert("leiste"), seite.wert("korb")
                if farbe and not text.startswith(farbe):
                    raise ValueError(f"Farbe der Auswahl neu prüfen ({text})")
                signale = []
                if not variante == leiste == korb == wahl:
                    signale.append(f"Auswahl {wahl}, Leiste {leiste}, Formular {korb}")
                if foto != mini:
                    signale.append(f"Leistenbild abweichend {mini}")
                andere = [v for f, v in fotos.get(foto, {}).items() if f != farbe]
                if andere:
                    signale.append(f"gleiches Leitbild trotz anderer Farbe wie {', '.join(andere)}")
                fotos.setdefault(foto, {})[farbe] = variante
                melden(variante, text, foto, " | ".join(signale) or "kein Signal im Einzelvergleich")
                status = max(status, int(bool(signale)))
            except (OSError, ValueError) as fehler:
                melden("UNBEKANNT", variante, str(fehler))
                return 2
    return status


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modus = parser.add_mutually_exclusive_group(required=True)
    modus.add_argument("--selbsttest", action="store_true")
    modus.add_argument("--oeffentlich", action="store_true")
    optionen = parser.parse_args()
    if optionen.selbsttest:
        from test_variantenbild_kaufweg import selbsttest
        selbsttest()
    else:
        raise SystemExit(pruefen())
