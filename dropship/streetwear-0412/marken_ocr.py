#!/usr/bin/env python3
"""marken_ocr.py — Sichtung der Regal-Bilder auf Markennamen per Texterkennung (04.12.2026).

ANLASS: Die Hochaufloesungs-Pruefung der 48 Pool-Stuecke fand drei Stuecke mit sichtbarer Fremdmarke (Supreme-Etikett im Kragen,
Louis-Vuitton-Tasche im Foto, Marken-Kappe) — beim 236-px-Kontaktbogen war keines aufgefallen. Die uebrigen ~270 Regal-Stuecke
waren nur klein gesichtet. Dieses Skript liest das Hauptbild jedes Mitglieds der Sammlung `streetwear-grafik` (Tesseract,
zwei Durchgaenge: normal + invertiert) und meldet Treffer gegen eine Markenliste. NUR TRIAGE: Texterkennung auf Grafik-Mode
ist laut; ein Treffer heisst «hinsehen», kein Treffer heisst NICHT «frei von Marken» (kleine Etiketten, Logos ohne Schrift).

  python3 dropship/streetwear-0412/marken_ocr.py            liest die Sammlung live, schreibt marken_ocr.json, druckt Treffer
  python3 dropship/streetwear-0412/marken_ocr.py --selbsttest   prueft die Trefferregel (Wortgrenzen) ohne Netz

Zugang: Shop-Token in /tmp/cj_shop_token.txt (nie ins Repo). Liest nur, schreibt nichts in den Shop.
"""
import concurrent.futures as cf, io, json, os, re, subprocess, sys, tempfile, time, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
URL = "https://au3j0y-hq.myshopify.com/admin/api/2025-10/graphql.json"
HANDLE = "streetwear-grafik"
BREITE = os.environ.get("OCR_BREITE", "800")
JSONL = os.path.join(HIER, "marken_ocr.jsonl")   # je Stueck eine Zeile, sofort geschrieben -> ein Neustart des Containers verliert nichts

# Markenliste: Wortgrenzen, kleingeschrieben. Mehrwort-Marken mit Leerzeichen; Kuerzel (lv, ck, ck) bewusst NUR als ganzes Wort.
MARKEN = [
    "supreme", "nike", "adidas", "puma", "gucci", "louis vuitton", "vuitton", "chanel", "dior", "prada", "balenciaga", "bape",
    "stussy", "stüssy", "off-white", "off white", "chrome hearts", "carhartt", "north face", "champion", "fear of god",
    "essentials", "stone island", "versace", "burberry", "fendi", "ralph lauren", "calvin klein", "tommy hilfiger", "lacoste",
    "under armour", "new balance", "jordan", "yeezy", "bmw", "porsche", "ferrari", "lamborghini", "mercedes", "audi", "harley",
    "marvel", "disney", "nasa", "playboy", "hello kitty", "pokemon", "pokémon", "naruto", "one piece", "dragon ball", "star wars",
    "batman", "superman", "spiderman", "spider-man", "coca-cola", "coca cola", "pepsi", "budweiser", "jack daniel", "levi's",
    "levis", "diesel", "guess", "fila", "kappa", "umbro", "reebok", "converse", "vans", "thrasher", "obey", "palace", "kith",
    "anti social", "trapstar", "hellstar", "sp5der", "corteiz", "gallery dept", "rhude", "amiri", "vlone", "denim tears",
    "ed hardy", "von dutch", "true religion", "affliction", "juicy couture", "paco rabanne", "givenchy", "moncler", "canada goose",
    "oakley", "monster energy", "red bull", "mickey", "minnie", "snoopy", "peanuts", "looney", "tom and jerry", "simpsons",
    "nirvana", "metallica", "rolling stones", "ramones", "tupac", "biggie", "bob marley", "scarface", "godfather", "harry potter",
    "hogwarts", "lord of the rings", "jurassic", "ghostbusters", "avengers", "hulk", "venom", "joker", "pink floyd", "acdc", "ac/dc",
]
_MUSTER = re.compile(r"(?<![a-z0-9])(" + "|".join(re.escape(m) for m in sorted(MARKEN, key=len, reverse=True)) + r")(?![a-z0-9])")


def treffer(text):
    """Markenwoerter in einem OCR-Text (Kleinschreibung, Wortgrenzen)."""
    t = re.sub(r"[^a-z0-9äöüé'&/.\- ]+", " ", (text or "").lower())
    return sorted(set(m.group(1) for m in _MUSTER.finditer(t)))


def selbsttest():
    fehler = 0
    faelle = [
        ("SUPREME Box Logo", ["supreme"]), ("supremely good", []), ("Nike Air", ["nike"]), ("bikes", []), ("BMW M4 GT4", ["bmw"]),
        ("Claudia Audio", []), ("AUDI RS", ["audi"]), ("Louis Vuitton Paris", ["louis vuitton"]), ("Vuitton", ["vuitton"]),
        ("rhudeness", []), ("Angel Vibes", []), ("WESTCOAST 77", []), ("NASA", ["nasa"]), ("Nike-Air", ["nike"]),
        ("kappa", ["kappa"]), ("", []),
    ]
    for text, soll in faelle:
        ist = treffer(text)
        if ist != soll:
            fehler += 1
            print("FEHLER", repr(text), "->", ist, "soll", soll)
    print("Selbsttest:", len(faelle) - fehler, "von", len(faelle), "ok")
    return fehler


def gql(tok, q, v=None):
    for i in range(6):
        r = urllib.request.Request(URL, data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                   headers={"Content-Type": "application/json", "X-Shopify-Access-Token": tok})
        d = json.load(urllib.request.urlopen(r, timeout=60))
        if "errors" in d and any("THROTTLED" in str(e) for e in d["errors"]):
            time.sleep(2 + i * 2)
            continue
        return d
    raise RuntimeError("THROTTLED")


def mitglieder(tok):
    out, after = [], None
    while True:
        d = gql(tok, """query($h:String!,$a:String){collectionByHandle(handle:$h){products(first:100,after:$a){
            pageInfo{hasNextPage endCursor} nodes{id title handle tags featuredMedia{preview{image{url}}}}}}}""",
                {"h": HANDLE, "a": after})["data"]["collectionByHandle"]["products"]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        after = d["pageInfo"]["endCursor"]


def lesen(png):
    """Tesseract auf Datei, zwei Durchgaenge (normal, invertiert). Liefert den zusammengesetzten Text."""
    texte = []
    for inv in (False, True):
        pfad = png
        if inv:
            from PIL import Image, ImageOps
            im = ImageOps.invert(Image.open(png).convert("L"))
            pfad = png + ".inv.png"
            im.save(pfad)
        r = subprocess.run(["tesseract", pfad, "stdout", "--psm", "11", "-l", "eng"], capture_output=True, text=True, timeout=120,
                           env={**os.environ, "OMP_THREAD_LIMIT": "1"})
        texte.append(r.stdout)
    return "\n".join(texte)


def pruefe(p):
    u = (((p.get("featuredMedia") or {}).get("preview") or {}).get("image") or {}).get("url")
    if not u:
        return {"id": p["id"], "title": p["title"], "fehler": "kein Bild"}
    try:
        roh = urllib.request.urlopen(u + ("&" if "?" in u else "?") + "width=" + BREITE, timeout=40).read()
        with tempfile.TemporaryDirectory() as td:
            f = os.path.join(td, "b.png")
            from PIL import Image
            Image.open(io.BytesIO(roh)).convert("RGB").save(f)
            text = lesen(f)
    except Exception as e:  # Netz/Tesseract: als Fehler melden, nie als «sauber»
        return {"id": p["id"], "title": p["title"], "fehler": str(e)[:120]}
    return {"id": p["id"], "title": p["title"], "tags": [t for t in p["tags"] if t.startswith(("look-", "start-", "marken"))],
            "treffer": treffer(text), "woerter": len(re.findall(r"[A-Za-z]{3,}", text))}


def main():
    if "--selbsttest" in sys.argv:
        sys.exit(1 if selbsttest() else 0)
    os.nice(5)
    tok = open("/tmp/cj_shop_token.txt").read().strip()
    ps = mitglieder(tok)
    fertig = {}
    if os.path.exists(JSONL):
        for z in open(JSONL, encoding="utf-8"):
            try:
                r = json.loads(z)
            except ValueError:
                continue
            if not r.get("fehler"):
                fertig[r["id"]] = r
    offen = [p for p in ps if p["id"] not in fertig]
    print(f"Mitglieder {len(ps)} · schon gelesen {len(fertig)} · offen {len(offen)}", flush=True)
    with cf.ThreadPoolExecutor(4) as ex, open(JSONL, "a", encoding="utf-8") as out:
        for i, r in enumerate(ex.map(pruefe, offen), 1):
            out.write(json.dumps(r, ensure_ascii=False) + "\n")
            out.flush()
            if not r.get("fehler"):
                fertig[r["id"]] = r
            if i % 25 == 0:
                print(f"  {i}/{len(offen)}", flush=True)
    imregal = {p["id"] for p in ps}
    res = [fertig[i] for i in fertig if i in imregal]
    json.dump(res, open(os.path.join(HIER, "marken_ocr.json"), "w"), ensure_ascii=False, indent=1)
    hits = [r for r in res if r.get("treffer")]
    print(f"gelesen {len(res)} von {len(ps)} · Treffer {len(hits)}", flush=True)
    for r in hits:
        print(" ·", r["id"].split("/")[-1], "|", r["title"][:60], "|", ", ".join(r["treffer"]), flush=True)


if __name__ == "__main__":
    main()
