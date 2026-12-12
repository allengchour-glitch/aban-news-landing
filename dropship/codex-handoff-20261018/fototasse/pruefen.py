"""Nur öffentliche GETs für die Fototasse. Ausführung der bekannten JS-Datei ausschliesslich offline."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

SHOP = "https://luxestyle.ch"
PFAD = "/products/tasse-zum-selbstgestalten"
JS = "https://cdn.shopify.com/s/files/1/0943/6856/3585/files/lspod-designer-v6-6.4.0-tasse1-8f061ce4cfe119ca.js?v=1797106175"
JS_SHA = "23fe4b1286ae35c6caf9f900859cfa6e0d337b48dedc818aebf5b1bc226680f7"
QUELLE = "https://abannews.com/pod/v6/maps/lspod-15427282633089."
DATEN = {"karte": "a6013ced2565bffb3b1a8132ccc96e4aa0020544d8749d85688730fcaccc8026",
         "vorschau": "5603c3ee74c4d8a975fd25a3dd4e0561682d41db8fbc963d21cd39e763500e7a"}
VARIANTEN = {"55792263233921": ("22.90", 1320, 43, 1050), "55792263266689": ("25.90", 4830, 44, 1140)}


class Abweichung(Exception):
    pass


def muss(ok, grund):
    if not ok:
        raise Abweichung(grund)


class OhneUmleitung(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def laden(url):
    request = Request(url, headers={"User-Agent": "LuxeStyle-Editor-QA/1.0", "Origin": SHOP,
                                    "Referer": SHOP + "/", "Cache-Control": "no-cache"})
    with build_opener(OhneUmleitung).open(request, timeout=15) as res:
        if res.status != 200:
            raise OSError(f"HTTP {res.status}")
        daten = res.read(4_000_001)
        if len(daten) > 4_000_000:
            raise OSError("Grössenlimit erreicht")
        if not url.startswith(SHOP + "/"):
            muss(res.headers.get("Access-Control-Allow-Origin") in ("*", SHOP), "CORS prüfen")
        if url == JS:
            muss(res.headers.get_content_type() in ("application/javascript", "text/javascript"), "Skripttyp")
        return daten


def adresse(art):
    return QUELLE + art + ".json?v=" + DATEN[art][:16]


def seite(daten, sprache, variante):
    from lxml import html
    doc = html.fromstring(daten.decode("utf-8"))
    def feld(pfad, soll, was):
        muss(doc.xpath(pfad) == [soll], f"{sprache} {variante} · {was}")
    produkt = SHOP + ("/fr" if sprache == "fr" else "") + PFAD
    feld('//link[@rel="canonical"]/@href', produkt, "kanonische URL")
    feld('//meta[@property="og:price:currency"]/@content', "CHF", "Währung")
    feld('//meta[@property="og:price:amount"]/@content', VARIANTEN[variante][0], "Preis")
    feld('//main//variant-picker[@data-product-id="15427282633089"]//input[@checked]/@data-variant-id',
         variante, "Auswahl")
    feld('//main//product-form-component[@data-product-id="15427282633089"]//form[contains(@action,"/cart/add")]//input[@name="id"]/@value',
         variante, "Warenkorbformular")
    skript = '//script[contains(@src,"lspod-designer-v6")]'
    feld(skript + "/@src", JS, "Editorversion")
    feld(skript + "/@integrity", "sha256-" + base64.b64encode(bytes.fromhex(JS_SHA)).decode(), "SRI")
    feld(skript + "/@crossorigin", "anonymous", "Skriptzugriff")
    editor = '//main//div[@class="lspod-designer-v6"]'
    feld(editor + "/@data-karte-pflicht", "1", "Pflichtkarte")
    for art in DATEN:
        feld(editor + "/@data-" + art + "-url", adresse(art), art)


def datei(daten, soll, name):
    muss(hashlib.sha256(daten).hexdigest() == soll, name + " · Inhalt geändert, vor Einsatz prüfen")


def zuordnung(karte, vorschau):
    muss(karte["printfulProductId"] == 19, "Printful-Modell")
    for vid, (_, pv, nr, hoehe) in VARIANTEN.items():
        muss(karte["shop"]["varianten"][vid] == pv, "Printful-Variante " + vid)
        gruppe = [v["druckdateiGruppe"] for v in karte["varianten"] if v["printfulVariantId"] == pv]
        muss(len(gruppe) == 1 and karte["druckdateiGruppen"][gruppe[0]]["platzierungen"]["default"] == nr,
             "Druckgruppe " + vid)
        druck = karte["druckdateien"][str(nr)]
        muss((druck["breitePx"], druck["hoehePx"]) == (2700, hoehe), "Druckformat " + vid)
        muss(vorschau["modelle"]["19"]["tasse"][str(pv)]["foto"].startswith("https://cdn.shopify.com/"),
             "Vorschaubild " + vid)


def lauf():
    with TemporaryDirectory(prefix="luxe-tasse-") as tmp:
        ziel = Path(tmp)
        for sprache in ("de", "fr"):
            for variante in VARIANTEN:
                url = SHOP + ("/fr" if sprache == "fr" else "") + PFAD + "?variant=" + variante
                body = laden(url)
                seite(body, sprache, variante)
                (ziel / f"public-std-{sprache}-{variante}.html").write_bytes(body)
        js = laden(JS)
        datei(js, JS_SHA, "Editor")
        (ziel / "cdn-qa.js").write_bytes(js)
        daten = {}
        for art, sha in DATEN.items():
            body = laden(adresse(art))
            datei(body, sha, art)
            daten[art] = json.loads(body)
        zuordnung(**daten)
        print("DE/FR · 4 Seiten, 2 Varianten, Druckformate, Vorschau und Skript geprüft.", flush=True)
        return subprocess.run([sys.executable, str(Path(__file__).with_name("formular.py")), tmp],
                              timeout=100, check=False).returncode


def main():
    try:
        code = lauf()
        if code == 0:
            print("TECHNIK OK · simuliert, kein Kauf oder Werbestart.")
            return 0
        if code == 1:
            print("FORMULAR PRÜFEN · Details im Testergebnis.")
            return 1
        print("UNBEKANNT · Browserprüfung nicht vollständig.")
    except Abweichung as fehler:
        print("ABWEICHUNG ·", fehler)
        return 1
    except HTTPError as fehler:
        print("UNBEKANNT · HTTP", fehler.code)
    except Exception as fehler:
        print("UNBEKANNT ·", type(fehler).__name__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
