"""Prüft ausschliesslich lokale, frisch gelesene Shopify-Daten zum Preppy-Modell.
Aufruf: python setpreis.py set.json ratgeber.html de
0 = passende Preisangaben zum geprüften Produkt, 1 = Befund, 2 = unbekannt.
Keine Netzwerkaufrufe. Die Zuordnung beruht auf den am 12.12. geprüften Bildern.
"""
import json
import re
import sys
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

def check(data, body, lang, ref):
    from lxml import html
    p = data["product"]
    variants = p["variants"]["nodes"]
    if lang not in ("de", "fr") or p["id"] != ref["product"] or p["status"] != "ACTIVE":
        raise ValueError("Produkt, Status oder Sprache")
    path = "/products/" + p["handle"]
    online = "https://luxestyle.ch" + path
    if p["onlineStoreUrl"] != online or not variants or len(variants) != p["variantsCount"]["count"]:
        raise ValueError("Shop oder Varianten unvollständig")
    rows = {}
    for v in variants:
        vid = v["id"].split("/")[-1]
        pic = v["media"]["nodes"][0]["preview"]["image"]["url"]
        label = v["title"].rsplit(" / ", 1)[0]
        image = ref["photos"].get(pic)
        if not image or label not in image["options"] or vid in rows or not vid.isdigit():
            raise ValueError("Bild oder Variante neu zuordnen")
        if type(v["availableForSale"]) is not bool or not re.fullmatch(r"\d+\.\d{2}", v["price"]):
            raise ValueError("Kaufbarkeit oder Preis unbekannt")
        ex = ref["examples"].get(vid)
        if ex and (v["title"] != ex["title"] or pic != ex["photo"]):
            raise ValueError("Ausführung neu zuordnen")
        rows[vid] = (image["contents"], Decimal(v["price"]), v["availableForSale"])
    dom = html.fromstring(body)
    frames = dom.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," blog-post-content ")]')
    if len(frames) > 1 or (dom.tag == "html" and not frames):
        raise ValueError("Artikelbereich nicht eindeutig")
    root = frames[0] if frames else dom
    result = []
    for a in root.xpath('.//a[@href]'):
        url = urlsplit(a.get("href"))
        if url.path.rstrip("/").split("/")[-1] != p["handle"]:
            continue
        if url.path != ("/fr" if lang == "fr" else "") + path or url.netloc not in ("", "luxestyle.ch") or url.scheme not in ("", "https"):
            raise ValueError("Ziel oder Sprachpfad unklar")
        container = a.xpath('ancestor::*[self::p or self::li][1]')
        if not container or len(container[0].xpath('.//a[contains(@href,"/products/")]')) != 1:
            raise ValueError("Kein eindeutiger Preis je Absatz")
        name = " ".join(a.text_content().split()).lower()
        context = " ".join(container[0].text_content().split())
        prices = re.findall(r"\bCHF\s*(\d+[.,]\d{2})(?!\d)", context)
        if len(prices) != 1:
            raise ValueError("Kein eindeutiger CHF-Preis")
        price = Decimal(prices[0].replace(",", "."))
        top = bool(re.search(r"\b(hoodie|sweat)\b", name))
        trousers = bool(re.search(r"\b(hose|pantalon)\b", name))
        if re.search(r"\b(set|ensemble|zweiteiler)\b", name) or (top and trousers):
            kind = "Set"
        elif top or trousers:
            kind = "Oberteil" if top else "Hose"
        else:
            raise ValueError("Lieferumfang aus Linktext unklar")
        ids = parse_qs(url.query, keep_blank_values=True).get("variant", [])
        if len(ids) > 1 or (ids and ids[0] not in rows):
            raise ValueError("Variante fehlt oder ist nicht eindeutig")
        if ids:
            ex = ref["examples"].get(ids[0])
            if not ex:
                raise ValueError("Zusätzliche Variante einzeln bestätigen")
            ok = rows[ids[0]] == (kind, price, True) and name == ex[lang]
        else:
            # Nur als Hinweis ausgeben, ohne Variantenlink bleibt die Vorauswahl offen.
            evidence = {c for c, amount, buy in rows.values() if buy and amount == price}
            if kind in evidence:
                raise ValueError("Variantenlink und Vorauswahl prüfen")
            ok = False
        result.append({"name": name, "CHF": str(price), "expected": kind,
                       "contentsAtPrice": sorted({c for c, amt, buy in rows.values() if buy and amt == price}),
                       "id": ids[0] if ids else None, "ok": ok})
    if not result:
        raise ValueError("Kein Ziel zum geprüften Produkt")
    return result

def main():
    try:
        product, article, locale = sys.argv[1:]
        read = lambda p: Path(p).read_text(encoding="utf-8")
        ref = json.loads(read(Path(__file__).with_name("bildbeleg.json")))
        results = check(json.loads(read(product)), read(article), locale, ref)
        print(json.dumps(results, ensure_ascii=False))
        return 0 if all(r["ok"] for r in results) else 1
    except Exception as err:
        print("UNBEKANNT", type(err).__name__, str(err)[:120], file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
