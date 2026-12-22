#!/usr/bin/env python3
"""Daten für den Beschreibungs-Lauf (nur lesen).  python3 sammeln.py live|teile|bilder   (sicherung.jsonl wird nie überschrieben)"""
import concurrent.futures as cf, csv, datetime as dt, html, io, json, os, re, sys, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(H, "..", ".."))
os.chdir(REPO); sys.path.insert(0, os.path.join(REPO, "automation"))
P = lambda n: os.path.join(H, n)
E = os.path.join(REPO, "dropship", "einwort-titel-2212")
# aus BERICHT.md: Beschreibung passt nicht / Kompatibilität / Versprechen / Lieferumfang
BERICHT = {**{i: "passt nicht zur Ware" for i in "15469995557249 15469999718785 15500990415233 15500285378945 15501053624705 15496271495553 15497533653377 15466022371713 15477420851585".split()},
           "15500262867329": "Kompatibilität fehlt",
           **{i: "Versprechen in Text/Bild" for i in "15479320117633 15500351897985 15500192874881 15453531799937 15500194021761 15483935326593".split()},
           **{i: "Lieferumfang/Verkauf" for i in "15470375633281 15497567043969 15501848904065 16656662233479 15500897812865 15501845201281".split()}}


def lies(p):
    return [json.loads(z) for z in open(p, encoding="utf-8") if z.strip()] if os.path.exists(p) else []


def live():
    from seo_autopilot import gql
    ids = [r["id"] for r in csv.DictReader(open(os.path.join(E, "beschreibung_altes_wort.tsv"), encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)]
    ids = list(dict.fromkeys(ids + list(BERICHT))); out, weg = [], []
    for i in range(0, len(ids), 20):
        d = gql("""query($i:[ID!]!){nodes(ids:$i){... on Product{id handle title status productType tags descriptionHtml seo{title description}
          options{name values} media(first:4){nodes{... on MediaImage{alt image{url}}}}}}}""", {"i": ["gid://shopify/Product/" + x for x in ids[i:i+20]]})
        for x, n in zip(ids[i:i+20], d["nodes"]):
            (out if n and n["status"] == "ACTIVE" else weg).append(n or {"id": x, "status": "WEG", "title": ""})
    with open(P("roh.jsonl"), "w", encoding="utf-8") as f: f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in out)
    da = {s["id"] for s in lies(P("sicherung.jsonl"))}; t = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(P("sicherung.jsonl"), "a", encoding="utf-8") as f:
        for x in out:
            if x["id"] not in da: f.write(json.dumps({"zeit": t, "id": x["id"], "handle": x["handle"], "titel": x["title"], "seo": x["seo"], "descriptionHtml": x["descriptionHtml"]}, ensure_ascii=False) + "\n")
    print(len(ids), "IDs,", len(out), "aktiv, nicht aktiv:", [(w["id"].split("/")[-1], w["status"], w["title"][:40]) for w in weg])


def fakt_widerspruch(titel, fakt, alte, daten):
    """Grobe Hinweise: Faktenblock gegen geprüften Titel. Nur melden, nie ändern."""
    from einwort_titel import MATERIAL
    from beschreibung_ersetzen import altwort_rx
    out = [f"altes Wort «{w}» im Faktenblock" for w in alte if altwort_rx(w).search(fakt) and not altwort_rx(w).search(titel)]
    m = re.search(r"Material: ?(.*?)(?= [A-ZÄÖÜ][\wäöüß/ -]{2,25}: |$)", fakt)
    if m:
        for rx, b in MATERIAL:
            t = rx.search(titel)
            if t and not b.search(m.group(1)): out.append(f"Titel sagt «{t.group(0)}», Faktenblock Material «{m.group(1).strip()[:60]}»")
    return out


def teile():
    import beschreibung_ersetzen as B
    from einwort_titel import ohne_bausteine
    alt = B.alte_woerter(); D = {d["id"]: d for d in lies(os.path.join(E, "daten.jsonl"))}
    R = sorted(lies(P("roh.jsonl")), key=lambda r: (r["title"].split()[-1].lower(), r["id"]))
    R = sorted(R, key=lambda r: ((D[r["id"]].get("kategorie") or (D[r["id"]]["cj"] or {}).get("kat") or "~"), r["id"]))
    out = []
    for i, r in enumerate(R, 1):
        h = r["descriptionHtml"]; z = B.zerlege(h); d = D[r["id"]]; c = d["cj"] or {}
        assert "".join(t for _, t in z) == h
        fakt = ohne_bausteine(B.sichtbar(" ".join(t for a, t in z if a == "fest")))
        fakt = re.sub(r"(?:📖 )?Passend dazu im Ratgeber:.*$", "", fakt).strip()
        frei = B.frei_von(h); kurz = r["id"].split("/")[-1]
        aw = [w for w in alt.get(r["id"], []) if not B.altwort_rx(w).search(r["title"])]
        st = (r["seo"] or {}).get("description")
        out.append({"nr": i, "bogen": f"bogen_{(i - 1) // 20 + 1:02d}.jpg", "id": r["id"], "titel": r["title"], "altes_wort": aw, "bericht": BERICHT.get(kurz),
                    "frei_alt": frei, "frei_alt_sha": B.sha(frei), "faktenblock": fakt, "faktenblock_widerspruch": fakt_widerspruch(r["title"], fakt, alt.get(r["id"], []), d),
                    "optionen": [{"name": o["name"], "werte": o["values"]} for o in r["options"] if o["values"] != ["Default Title"]], "seo_titel": (r["seo"] or {}).get("title"), "seo_text": st,
                    "seo_hinweis": [f"altes Wort «{w}»" for w in aw if B.altwort_rx(w).search(st or "")] + ([] if st and r["title"][:20] in st else ["SEO-Text nennt den Titel nicht"]),
                    "cj": {k: c.get(k) for k in ("name", "kat", "material", "gewicht", "text", "varianten")} if c else None, "bilder": [m["image"]["url"] for m in r["media"]["nodes"] if m.get("image")]})
    n = len(out); g = [0, (n + 59) // 60 * 20, (2 * n + 59) // 60 * 20, n]      # Teilgrenzen auf ganzen Bögen
    for t in range(3):
        with open(P(f"teil_{t+1}.jsonl"), "w", encoding="utf-8") as f: f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in out[g[t]:g[t+1]])
    print([g[t+1] - g[t] for t in range(3)], "altes Wort:", sum(bool(x["altes_wort"]) for x in out), "ohne altes Wort:", [(x["id"][-14:], x["bericht"]) for x in out if not x["altes_wort"]])
    print("Faktenblock-Widerspruch:"); [print("  ", x["nr"], x["id"][-14:], x["titel"][:50], x["faktenblock_widerspruch"]) for x in out if x["faktenblock_widerspruch"]]
    print("SEO:"); [print("  ", x["nr"], x["id"][-14:], x["seo_hinweis"], x["seo_text"]) for x in out if x["seo_hinweis"]]
    print("ohne CJ:", [x["nr"] for x in out if not x["cj"]], "CJ-Text < 40 Zeichen:", sum(1 for x in out if x["cj"] and len(x["cj"]["text"] or "") < 40))


def bilder():
    from PIL import Image, ImageDraw, ImageFont
    T = [x for t in (1, 2, 3) for x in lies(P(f"teil_{t}.jsonl"))]
    def lade(a):
        x, k = a; ziel = P(f"bilder/{x['id'].split('/')[-1]}_{k}.jpg")
        if os.path.exists(ziel): return
        u = x["bilder"][k]; u += ("&" if "?" in u else "?") + "width=420"
        for v in range(3):
            try:
                im = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read())).convert("RGBA")
                w = Image.new("RGB", im.size, "white"); w.paste(im, mask=im.split()[3]); w.thumbnail((420, 420)); w.save(ziel, quality=85); return
            except Exception as e: fehl = type(e).__name__
        print("Bildfehler", x["nr"], k, fehl)
    with cf.ThreadPoolExecutor(12) as ex: list(ex.map(lade, [(x, k) for x in T for k in range(min(2, len(x["bilder"])))]))
    F = lambda g: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", g)
    B, HO, KO = 480, 372, 58                                            # 4 × 5 Zellen: Hauptbild 310, zweites 152
    for s in range(0, len(T), 20):
        blatt = Image.new("RGB", (B * 4, HO * 5), "white"); dr = ImageDraw.Draw(blatt)
        for j, x in enumerate(T[s:s+20]):
            X, Y = (j % 4) * B, (j // 4) * HO
            for k, (g, dx) in enumerate(((310, 4), (156, 320))):
                p = P(f"bilder/{x['id'].split('/')[-1]}_{k}.jpg")
                if os.path.exists(p): im = Image.open(p); im.thumbnail((g, g)); blatt.paste(im, (X + dx, Y + KO))
            dr.rectangle((X, Y, X + 74, Y + 40), fill="#c00000"); dr.text((X + 6, Y + 4), str(x["nr"]), fill="white", font=F(28))
            t = x["titel"]; k = t.rfind(" ", 0, 40) if len(t) > 40 else len(t)
            dr.text((X + 82, Y + 4), t[:k], fill="black", font=F(15)); dr.text((X + 82, Y + 24), t[k:].strip()[:42], fill="black", font=F(15))
            dr.rectangle((X, Y, X + B - 1, Y + HO - 1), outline="#888")
        blatt.save(P(f"bogen/{T[s]['bogen']}"), quality=84)
    print(len(T), "Produkte,", (len(T) + 19) // 20, "Bögen · ohne zweites Bild:", sum(len(x["bilder"]) < 2 for x in T))


if __name__ == "__main__":
    {"live": live, "teile": teile, "bilder": bilder}[sys.argv[1]]()
