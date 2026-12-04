#!/usr/bin/env python3
"""Kandidatenpool + nummerierte Kontaktbögen für die zweite Streetwear-Runde (04.12.2026, Betreiber «und viele mehr»).

Pool = aktive Bekleidung mit Motiv-/Stilwort im Titel (breiter als Runde 1), ohne Kinder/Haustier-Kleidung/Kostüm/Marken/Sperr-Tags, CHF 14.90–79.90, ≥ 3 Bilder,
ohne die 120 in Runde 1 gesichteten und ohne die schon gewählten. Bögen: je 40 Stück (8 × 5), globale Nummer #n, Titelanfang + Preis darunter.

  python3 dropship/streetwear-0412/pool_bauen.py            schreibt pool.json und sw/bogen_NN.png ins Scratch-Verzeichnis
"""
import hashlib, io, json, os, re, sys, time, urllib.request, collections
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw

HIER = os.path.dirname(os.path.abspath(__file__))
SP = os.environ.get("SCRATCH", "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad")
OUT = os.path.join(SP, "sw"); os.makedirs(OUT, exist_ok=True)
TOKEN = open("/tmp/cj_shop_token.txt").read().strip()
MAXN = int(os.environ.get("MAXN", "900"))

KLEIDUNG = re.compile(r'Hoodie|Kapuzenpullover|Kapuzenjacke|Sweatjacke|Sweatshirt|Pullover|Strickjacke|Cardigan|Langarmshirt|Longsleeve|T-?Shirt|Kurzarmshirt|Oberteil|\bTop\b|Hemd|Jacke|Bomber|Varsity|Trucker|Weste|Cargohose|Baggy|Jogger|Jeans', re.I)
MOTIV = re.compile(r'Print|Druck|Grafik|Graffiti|Motiv|Muster|Engel|Fl[üu]gel|Totenkopf|Skelett|Sch[äa]del|Drache|Tiger|Wolf|L[öo]we|Adler|Panda|B[äa]r\b|Katze|Hund|Fuchs|Hase|Schmetterling|Koi|Fisch|Welle|Anime|Manga|Kawaii|Harajuku|Cartoon|Comic|Retro|Vintage|Y2K|Grunge|Streetwear|Street|Urban|Skater|Surf|Hip-?Hop|Punk|Gothic|Oversize|Boxy|Washed|Waschung|Acid|Batik|Tie-?Dye|Farbverlauf|Stickerei|bestickt|Applikation|Patchwork|Distressed|Destroyed|Buchstaben|Schriftzug|Slogan|Zahlen|Nummer|College|Baseball|Jersey|Western|Cowboy|Biker|Rennsport|Racing|Motorsport|Hawaii|Palmen|Tropical|Bambus|Blumen|Floral|Rose|Aquarell|Landschaft|Natur|Galaxie|Sternen|Mond\b|Sonne\b|Planet|Astronaut|Weltraum|Dino|Japan|Samurai|Tempel|Kunst|Illustration|Abstrakt|Leopard|Zebra|Animal|Flammen|Feuer', re.I)
RAUS_T = re.compile(r'Kinder|Baby|Kleinkind|M[äa]dchen|Jungen|Teenager|f[üu]r (Hunde|Katzen)|Haustier|Hunde-?(pullover|mantel|kleidung|shirt|hoodie|weste|jacke)|Katzen-?(pullover|kleidung)|Welpe|Kost[üu]m|Halloween|Cosplay|Weihnacht|Dessous|Reizw[äa]sche|Erotik|sexy|Bikini|Badeanzug|Unterw[äa]sche|Schlafanzug|Pyjama|Arbeits|Warnschutz|Uniform|Milit[äa]r|Tarn|Camouflage|Nike|Adidas|Puma|Gucci|Louis|Chanel|BMW|Porsche|Ferrari|Mercedes|Audi|Lamborghini|Disney|Marvel|Pok[ée]mon|Hello Kitty|Naruto|One Piece|Harry Potter|Star Wars|Nazi|Hakenkreuz|Schwangerschaft|Umstand|Stillen|Sport-?BH|Yoga|Fitness|Training|Laufen|Radfahr|Sauna|Bademantel|Poncho|Schal|M[üu]tze|Handschuh|Kleid|Rock\b|Stiefel|Schuh|Sneaker|Sandale|Reitstiefel|Maske|Schutz|Regenjacke|Winddicht|Angel|Jagd|Outdoor-Jacke|Thermounterw', re.I)
RAUS_TAG = re.compile(r'adult|18plus|nicht-bewerben|compliance|waffe|klinge|lizenz|kostuem|kostüm|halloween|duplikat|ausverkauft|nicht-lieferbar|stecker-nicht|sperr|google-policy-flag|nicht-live|marge-verlust|verlust-auto|geprueft-gesperrt|verdeckte-ueberwachung|medizinprodukt', re.I)


def gql(q, v=None, tries=8):
    for i in range(tries):
        r = urllib.request.Request("https://au3j0y-hq.myshopify.com/admin/api/2025-10/graphql.json", data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                   headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOKEN})
        d = json.load(urllib.request.urlopen(r, timeout=90))
        if any((e.get("extensions") or {}).get("code") == "THROTTLED" for e in d.get("errors", [])):
            time.sleep(3 * (i + 1)); continue
        return d
    return d


def main():
    gesehen = {c["id"] for c in json.load(open(f"{SP}/streetwear_kand120.json"))}
    gesehen |= {p["id"] for p in json.load(open(f"{HIER}/auswahl.json"))}
    cand, titelschluessel, zaehler = [], set(), collections.Counter()
    with open("/tmp/export.jsonl") as f:
        for line in f:
            d = json.loads(line)
            if d.get("status") != "ACTIVE" or d["id"] in gesehen: continue
            t, tags = d["title"], d.get("tags") or []
            zaehler["aktiv"] += 1
            if not KLEIDUNG.search(t) or not MOTIV.search(t): continue
            zaehler["kleidung+motiv"] += 1
            if RAUS_T.search(t) or any(RAUS_TAG.search(x) for x in tags): continue
            zaehler["ohne ausschluss"] += 1
            try: pr = float(d["priceRangeV2"]["minVariantPrice"]["amount"])
            except Exception: continue
            mc = (d.get("mediaCount") or {}).get("count", 0)
            if pr < 14.9 or pr > 79.9 or mc < 3: continue
            zaehler["preis+bilder"] += 1
            key = re.sub(r'\W+', '', t.lower())[:28]
            if key in titelschluessel: continue
            titelschluessel.add(key)
            score = len(set(m.lower() for m in MOTIV.findall(t))) + (1 if mc >= 5 else 0) + (1 if d.get("g") else 0)
            cand.append({"id": d["id"], "title": t, "price": pr, "media": mc, "g": bool(d.get("g")), "score": score, "tags": [x for x in tags if not x.startswith("sort-")][:5]})
    print(dict(zaehler), "· eindeutig:", len(cand))
    cand.sort(key=lambda c: (-c["score"], hashlib.md5(c["id"].encode()).hexdigest()))
    cand = cand[:MAXN]
    print("Pool:", len(cand), "· Punkte-Verteilung:", dict(sorted(collections.Counter(c['score'] for c in cand).items(), reverse=True)))
    # Handle + Bild-URL
    for i in range(0, len(cand), 40):
        ids = [c["id"] for c in cand[i:i+40]]
        d = gql('query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product { id handle status featuredMedia{ preview{ image{ url(transform:{maxWidth:300}) } } } } } }', {"ids": ids})
        info = {n["id"]: n for n in d["data"]["nodes"] if n}
        for c in cand[i:i+40]:
            n = info.get(c["id"]) or {}
            c["handle"] = n.get("handle"); c["img"] = (((n.get("featuredMedia") or {}).get("preview") or {}).get("image") or {}).get("url")
    cand = [c for c in cand if c.get("img") and c.get("handle")]
    for i, c in enumerate(cand): c["idx"] = i
    json.dump(cand, open(f"{OUT}/pool.json", "w"), ensure_ascii=False)
    # Bilder laden (8 Fäden)
    def lade(c):
        for _ in range(3):
            try: return Image.open(io.BytesIO(urllib.request.urlopen(c["img"], timeout=30).read())).convert("RGB")
            except Exception: time.sleep(1)
        return None
    with ThreadPoolExecutor(8) as ex: bilder = list(ex.map(lade, cand))
    W, H, cols = 236, 292, 8
    for s in range((len(cand) + 39) // 40):
        teil = list(range(s * 40, min((s + 1) * 40, len(cand))))
        rows = (len(teil) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * W, rows * (H + 18)), "white"); dr = ImageDraw.Draw(sheet)
        for j, i in enumerate(teil):
            c, im = cand[i], bilder[i]
            x, y = (j % cols) * W, (j // cols) * (H + 18)
            if im is None: dr.text((x + 8, y + 8), "kein Bild", fill="red")
            else:
                im.thumbnail((W - 6, H - 6)); sheet.paste(im, (x + 3, y + 3))
            dr.rectangle([x + 2, y + 2, x + 40, y + 16], fill="black"); dr.text((x + 5, y + 3), f"#{i}", fill="white")
            dr.text((x + 4, y + H + 3), f'{c["price"]:.0f} {c["title"][:34]}', fill="black")
        sheet.save(f"{OUT}/bogen_{s+1:02d}.png")
    print("Bögen:", (len(cand) + 39) // 40, "→", OUT)


if __name__ == "__main__":
    main()
