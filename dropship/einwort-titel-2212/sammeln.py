#!/usr/bin/env python3
"""Daten für den Einwort-Titel-Lauf sammeln (nur lesen, wiederaufnehmbar).
  python3 sammeln.py shopify   # live_titel.jsonl → Kandidaten → roh.jsonl (nicht im Git)
  python3 sammeln.py cj        # englischer CJ-Name/Material je SKU → cj.jsonl (Ledger; höchstens 500 Aufrufe gesamt, über cj_takt)
  python3 sammeln.py daten     # → daten.jsonl
  python3 sammeln.py bilder    # Hauptbilder laden + Kontaktbögen bogen/bogen_NN.jpg
"""
import concurrent.futures as cf, html, io, json, os, re, sys, urllib.parse, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.join(H, "..", "..")
os.chdir(REPO); sys.path.insert(0, os.path.join(REPO, "automation"))
P = lambda n: os.path.join(H, n)
MAXCJ = 500


def lies(n):
    return [json.loads(z) for z in open(P(n), encoding="utf-8")] if os.path.exists(P(n)) else []


def shopify():
    from einwort_titel import ist_einwort
    from seo_autopilot import gql
    ids = [r["id"] for r in lies("live_titel.jsonl") if ist_einwort(r["title"])]
    out = []
    for i in range(0, len(ids), 15):
        d = gql("""query($i:[ID!]!){nodes(ids:$i){... on Product{id handle title status createdAt productType tags descriptionHtml seo{title description}
          category{fullName} options{name values} priceRangeV2{minVariantPrice{amount} maxVariantPrice{amount}} onlineStoreUrl
          variants(first:3){nodes{sku barcode}} media(first:4){nodes{... on MediaImage{alt image{url}}}}}}}""", {"i": ids[i:i+15]})
        out += [n for n in d["nodes"] if n and n["status"] == "ACTIVE" and ist_einwort(n["title"])]
    with open(P("roh.jsonl"), "w", encoding="utf-8") as f:
        f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in out)
    print(len(ids), "Kandidaten,", len(out), "live aktiv")


def cj():
    # Zusatzkonto 2 (50'000 Punkte/Tag, frei) statt Hauptkonto: dessen Topf stand am 22.12. 04:40 UTC bei 7'000 und gehört Bestellungen und #1019-Prüfung.
    from cj_takt import takt
    from uhren_wasser_beleg import cj_konto2
    def ruf(pfad, params):
        takt(); d = cj_konto2("https://developers.cjdropshipping.com/api2.0/v1" + pfad + "?" + urllib.parse.urlencode(params)) or {}
        return d.get("code"), d.get("data"), str(d.get("message") or "")
    import cj_sku, threading
    led = lies("cj.jsonl"); fertig = {r["sku"] for r in led if r["code"] == 200 or r.get("rufe", 1) > 1}
    zaehler = [sum(r.get("rufe", 1) for r in led)]; schloss = threading.Lock(); ende = threading.Event()
    offen = [s for s in dict.fromkeys(((r["variants"]["nodes"] or [{}])[0].get("sku") or "").strip() for r in lies("roh.jsonl")) if s not in fertig and cj_sku.abfrage(s)]
    print(len(offen), "SKUs offen,", zaehler[0], "Aufrufe bisher", flush=True)

    def eins(sku):
        fragen = [cj_sku.abfrage(sku)] + ([("productSku", cj_sku.stamm(sku))] if cj_sku.stamm(sku) else [])
        rufe = 0
        for feld, wert in dict.fromkeys(fragen):
            with schloss:
                if ende.is_set() or zaehler[0] >= MAXCJ: return
                zaehler[0] += 1
            try: c, d, msg = ruf("/product/query", {feld: wert})
            except SystemExit: ende.set(); return
            rufe += 1
            if int(c or 0) == 200: break
        d = d if isinstance(d, dict) else {}
        z = json.dumps({"sku": sku, "code": int(c or 0), "msg": msg[:80], "rufe": max(rufe, 1) if int(c or 0) == 200 else 2, "name": d.get("productNameEn"), "kat": d.get("categoryName"),
            "material": d.get("materialNameEnSet") or d.get("materialNameEn"), "gewicht": d.get("productWeight"), "text": text(d.get("description"))[:700],
            "varianten": [x.get("variantKey") for x in (d.get("variants") or [])][:12]}, ensure_ascii=False)
        with schloss, open(P("cj.jsonl"), "a", encoding="utf-8") as f: f.write(z + "\n")
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(eins, offen))
    print("FERTIG CJ: Aufrufe gesamt", zaehler[0], "· Konto leer" if ende.is_set() else "", flush=True)


def text(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h or ""))).strip()


def daten():
    from einwort_titel import ohne_bausteine
    C = {r["sku"]: r for r in lies("cj.jsonl") if r.get("name")}
    with open(P("daten.jsonl"), "w", encoding="utf-8") as f:
        for i, r in enumerate(sorted(lies("roh.jsonl"), key=lambda x: (x["title"].lower(), x["id"])), 1):
            t = r["tags"]; sku = ((r["variants"]["nodes"] or [{}])[0].get("sku") or "")
            c = C.get(sku.strip())
            tl = " ".join(t).lower()
            z = {"nr": i, "bogen": (i - 1) // 20 + 1, "id": r["id"], "handle": r["handle"], "titel": r["title"], "text": ohne_bausteine(text(r["descriptionHtml"]))[:900],
                 "optionen": [{"name": o["name"], "werte": o["values"][:12], "n": len(o["values"])} for o in r["options"] if o["values"] != ["Default Title"]],
                 "productType": r["productType"], "kategorie": (r.get("category") or {}).get("fullName"), "tags": t,
                 "ch_lager": "ch-lager" in tl or "blitzversand" in tl, "fortura": "fortura" in tl, "kostuem": "kostüm" in tl or "kostuem" in tl or "fasnacht" in tl,
                 "preis": r["priceRangeV2"]["minVariantPrice"]["amount"], "preis_max": r["priceRangeV2"]["maxVariantPrice"]["amount"],
                 "seo_titel": r["seo"]["title"], "seo_text": r["seo"]["description"], "bilder": [m["image"]["url"] for m in r["media"]["nodes"] if m.get("image")][:3],
                 "alts": [m.get("alt") for m in r["media"]["nodes"] if m.get("image")][:3], "sku": sku, "erstellt": r["createdAt"],
                 "cj": {k: c[k] for k in ("name", "kat", "material", "gewicht", "text", "varianten")} if c else None}
            f.write(json.dumps(z, ensure_ascii=False) + "\n")
    d = lies("daten.jsonl"); print(len(d), "Zeilen, mit CJ-Namen", sum(bool(x["cj"]) for x in d), "· CH-Lager", sum(x["ch_lager"] for x in d), "· Fortura", sum(x["fortura"] for x in d), "· Kostüm", sum(x["kostuem"] for x in d), "· ohne Bild", sum(not x["bilder"] for x in d))


def bilder():
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(P("bilder"), exist_ok=True); os.makedirs(P("bogen"), exist_ok=True)
    D = lies("daten.jsonl")
    def lade(a):
        z, k = a; ziel = P(f"bilder/{z['id'].split('/')[-1]}_{k}.jpg")
        if os.path.exists(ziel): return
        u = z["bilder"][k]; u += ("&" if "?" in u else "?") + "width=360"
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
            im = Image.open(io.BytesIO(b)).convert("RGBA"); w = Image.new("RGB", im.size, "white"); w.paste(im, mask=im.split()[3]); w.thumbnail((360, 360)); w.save(ziel, quality=85)
        except Exception as e: print("Bildfehler", z["nr"], k, type(e).__name__)
    with cf.ThreadPoolExecutor(12) as ex: list(ex.map(lade, [(z, k) for z in D for k in range(min(2, len(z["bilder"])))]))
    fo = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
    # Zelle: Hauptbild gross (300), zweites Bild klein daneben (150) — das zweite klärt oft, was die Ware ist
    B, HOE = 460, 350
    for s in range(0, len(D), 20):
        blatt = Image.new("RGB", (B * 4, HOE * 5), "white"); dr = ImageDraw.Draw(blatt)
        for j, z in enumerate(D[s:s+20]):
            x, y = (j % 4) * B, (j // 4) * HOE
            for k, (g, dx) in enumerate(((300, 4), (146, 308))):
                p = P(f"bilder/{z['id'].split('/')[-1]}_{k}.jpg")
                if os.path.exists(p):
                    im = Image.open(p); im.thumbnail((g, g)); blatt.paste(im, (x + dx, y + 34))
            dr.text((x + 6, y + 6), f"{z['nr']}  {z['titel']}"[:42], fill="black", font=fo); dr.rectangle((x, y, x + B - 1, y + HOE - 1), outline="#999")
        blatt.save(P(f"bogen/bogen_{s//20+1:02d}.jpg"), quality=82)
    print(len(D), "Produkte,", (len(D) + 19) // 20, "Bögen")


if __name__ == "__main__":
    {"shopify": shopify, "cj": cj, "daten": daten, "bilder": bilder}[sys.argv[1]]()
