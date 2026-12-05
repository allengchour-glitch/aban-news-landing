#!/usr/bin/env python3
"""Kandidatenpool + nummerierte Kontaktbögen für das Pinterest-Regal «Glamour & Glitzer» (05.12.2026, Betreiber «printerest sachen auch in unser shop» + «mach du alles»).

Quelle der Trends: Pinterest Predicts 2026 (Glamoratti = grober Goldschmuck, Brooched = Broschen, Extra Celestial = Stern/Mond, Vamp Romantic = Choker, Laced Up = Spitze/Schleifen),
gemessene Abdeckung: dropship/PINTEREST-TRENDS-0512.md. Auswahl bewusst nur Schmuck + Haar-/Taschen-Accessoires (gleichförmige Produktfotos, kaum Grössenfragen, Mitte Preisband der Verkäufe).

Pool = aktives Produkt mit Schmuck-/Accessoire-Wort UND Glamour-Wort im Titel; ohne Kinder/Haustier/Kostüm/Marken/Saison (Weihnacht, Halloween)/Edelmetall-Angaben (925, Sterling, Echtgold … = Edelmetallkontrolle)/Sperr-Tags;
CHF 12.90–59.90; ≥ 3 Bilder; eindeutige Titel. Bögen: 12 je Bogen (4 × 3, 450 px breit pro Bild), globale Nummer #n, Titelanfang + Preis darunter.

  python3 dropship/glamour-0512/pool_bauen.py     → pool.json + bogen_NN.png im Scratch-Verzeichnis (SCRATCH=…)
"""
import hashlib, io, json, os, re, sys, time, urllib.request, collections
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw

SP = os.environ.get("SCRATCH", "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad")
OUT = os.path.join(SP, "gl"); os.makedirs(OUT, exist_ok=True)
TOKEN = open("/tmp/cj_shop_token.txt").read().strip()
MAXN = int(os.environ.get("MAXN", "360"))
EXPORT = os.environ.get("EXPORT", "/tmp/export.jsonl")

SCHMUCK = re.compile(r'Ohrring|Ohrstecker|Creolen|Ohrhänger|Ohrh[äa]nger|Halskette|Kette\b|Ketten\b|Collier|Choker|Anh[äa]nger|Armband|Armreif|Armspange|Manschette|\bRing\b|\bRinge\b|Fingerring|Brosche|Anstecknadel|Haarspange|Haarklammer|Haarnadel|Haarreif|Haarband|Haarschmuck|Haarkamm|Haarclip|Haarklemme|Stirnband|Clutch|Abendtasche|Schmuckset|Schmuck-Set', re.I)
GLAMOUR = re.compile(r'Perle|Perlen|Strass|Kristall|Zirkonia|Glitzer|Glitter|vergoldet|goldfarben|gold-?farben|Goldton|\bGold\b|golden|Statement|Chunky|massiv|Stern|Mond|Sonne|Himmel|Schleife|Spitze|Samt|Satin|Pailletten|Vintage|Barock|Retro|Art Deco|Herz|Schmetterling|Blume|Rosen|Brosche|Choker|Kamelie|Opal|Emaille|Gliederkette|Kubanisch', re.I)
RAUS_T = re.compile(r'Kinder|Baby|Kleinkind|M[äa]dchen|Jungen|Teenager|f[üu]r (Hunde|Katzen)|Haustier|Hunde|Katzen|Welpe|Kost[üu]m|Weihnacht|Xmas|Christmas|Halloween|Nikolaus|Advent|Ostern|Valentin|'
                    r'Pandora|Swarovski|Cartier|Tiffany|Chanel|Dior|Gucci|Louis|Vuitton|Bulgari|Van Cleef|Herm[eè]s|Rolex|Disney|Hello Kitty|Harry Potter|Marvel|Pok[eé]mon|Naruto|Marken|'
                    r'925|Sterling|Echtsilber|Echtgold|Echtes? (Gold|Silber)|\b(9|10|14|18|22|24)\s?K\b|Karat|750er|585er|Platin|Diamant(?!-?Optik)|Edelmetall|'
                    r'Zigaretten|Waffe|Messer|Dolch|Sex|Erotik|Penis|Vagina|Magnet-?Armband|Heilung|Gesundheit|Energie-?Armband|Akupunktur|Therapie', re.I)
RAUS_TAG = re.compile(r'adult|18plus|nicht-bewerben|compliance|waffe|klinge|lizenz|kostuem|kostüm|halloween|duplikat|ausverkauft|nicht-lieferbar|stecker-nicht|sperr|google-policy-flag|nicht-live|marken-pruefen|heilversprechen|echtsilber|edelmetall', re.I)


def gql(q, v=None, tries=8):
    for i in range(tries):
        r = urllib.request.Request("https://au3j0y-hq.myshopify.com/admin/api/2025-10/graphql.json", data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                   headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOKEN})
        d = json.load(urllib.request.urlopen(r, timeout=90))
        if any((e.get("extensions") or {}).get("code") == "THROTTLED" for e in d.get("errors", [])):
            time.sleep(3 * (i + 1)); continue
        return d
    return d


def kandidat(d):
    """rein: dict einer Exportzeile → (ok, grund_oder_score). Testbar mit künstlichen Zeilen."""
    if d.get("status") != "ACTIVE": return False, "nicht aktiv"
    t, tags = d.get("title") or "", d.get("tags") or []
    if not SCHMUCK.search(t): return False, "kein Schmuckwort"
    if not GLAMOUR.search(t): return False, "kein Glamour-Wort"
    if RAUS_T.search(t): return False, "Ausschluss im Titel"
    if any(RAUS_TAG.search(x) for x in tags): return False, "Sperr-Tag"
    try: pr = float(d["priceRangeV2"]["minVariantPrice"]["amount"])
    except Exception: return False, "kein Preis"
    mc = (d.get("mediaCount") or {}).get("count", 0)
    if pr < 12.9 or pr > 59.9: return False, "Preis"
    if mc < 3: return False, "weniger als 3 Bilder"
    score = len(set(m.lower() for m in GLAMOUR.findall(t))) + (1 if mc >= 5 else 0) + (1 if d.get("g") else 0)
    return True, score


def selbsttest():
    ok = lambda n, b: print(("✅ " if b else "❌ ") + n) or b
    basis = {"status": "ACTIVE", "title": "Perlen-Ohrringe vergoldet", "tags": ["schmuck"], "priceRangeV2": {"minVariantPrice": {"amount": "19.9"}}, "mediaCount": {"count": 5}, "g": True}
    e = lambda **k: kandidat({**basis, **k})
    r = [ok("Gutfall: Perlen-Ohrringe", e()[0] is True),
         ok("Entwurf raus", e(status="DRAFT")[0] is False),
         ok("ohne Schmuckwort raus", e(title="Perlen Tischdecke")[0] is False),
         ok("ohne Glamourwort raus", e(title="Ohrringe schlicht")[0] is False),
         ok("Weihnachten raus", e(title="Perlen-Ohrringe Weihnachten")[0] is False),
         ok("Marke raus (Pandora)", e(title="Pandora Perlen-Ohrringe")[0] is False),
         ok("Echtsilber 925 raus", e(title="Perlen-Ohrringe 925 Silber")[0] is False),
         ok("Echtgold 18K raus", e(title="Perlen-Ohrringe 18K Gold")[0] is False),
         ok("Kinderschmuck raus", e(title="Perlen-Ohrringe für Kinder")[0] is False),
         ok("Magnet-Armband (Heilversprechen) raus", e(title="Magnet-Armband Perlen")[0] is False),
         ok("Sperr-Tag raus", e(tags=["marken-pruefen"])[0] is False),
         ok("Preis über 59.90 raus", e(priceRangeV2={"minVariantPrice": {"amount": "79.9"}})[0] is False),
         ok("unter 3 Bilder raus", e(mediaCount={"count": 2})[0] is False),
         ok("vergoldet zählt als Glamour, kein Echtgold-Verdacht", e(title="Ohrringe vergoldet")[0] is True)]
    print("selbsttest:", "ALLES OK" if all(r) else "FEHLER"); return 0 if all(r) else 1


def main():
    zaehler = collections.Counter()
    cand, titelschluessel = [], set()
    with open(EXPORT) as f:
        for line in f:
            d = json.loads(line)
            ok, x = kandidat(d)
            zaehler["ok" if ok else x] += 1
            if not ok: continue
            key = re.sub(r'\W+', '', d["title"].lower())[:28]
            if key in titelschluessel: zaehler["Doppelter Titel"] += 1; continue
            titelschluessel.add(key)
            pr = float(d["priceRangeV2"]["minVariantPrice"]["amount"])
            cand.append({"id": d["id"], "title": d["title"], "price": pr, "media": (d.get("mediaCount") or {}).get("count", 0), "g": bool(d.get("g")), "score": x,
                         "tags": [t for t in (d.get("tags") or []) if not t.startswith("sort-")][:5]})
    print(dict(zaehler), "· eindeutig:", len(cand))
    cand.sort(key=lambda c: (-c["score"], hashlib.md5(c["id"].encode()).hexdigest()))
    cand = cand[:MAXN]
    print("Pool:", len(cand), "· Punkte:", dict(sorted(collections.Counter(c['score'] for c in cand).items(), reverse=True)))
    for i in range(0, len(cand), 40):
        ids = [c["id"] for c in cand[i:i+40]]
        d = gql('query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product { id handle status featuredMedia{ preview{ image{ url(transform:{maxWidth:450}) } } } } } }', {"ids": ids})
        info = {n["id"]: n for n in d["data"]["nodes"] if n}
        for c in cand[i:i+40]:
            n = info.get(c["id"]) or {}
            c["handle"] = n.get("handle"); c["img"] = (((n.get("featuredMedia") or {}).get("preview") or {}).get("image") or {}).get("url")
    cand = [c for c in cand if c.get("img") and c.get("handle")]
    for i, c in enumerate(cand): c["idx"] = i
    json.dump(cand, open(f"{OUT}/pool.json", "w"), ensure_ascii=False)
    def lade(c):
        for _ in range(3):
            try: return Image.open(io.BytesIO(urllib.request.urlopen(c["img"], timeout=30).read())).convert("RGB")
            except Exception: time.sleep(1)
        return None
    with ThreadPoolExecutor(8) as ex: bilder = list(ex.map(lade, cand))
    W, H, cols, je = 330, 330, 4, 12          # 4 × 3 = 12 je Bogen, 330 px je Bild (Marken-/Etikettprüfung: nie unter ~330 px)
    for s in range((len(cand) + je - 1) // je):
        teil = list(range(s * je, min((s + 1) * je, len(cand))))
        rows = (len(teil) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * W, rows * (H + 20)), "white"); dr = ImageDraw.Draw(sheet)
        for j, i in enumerate(teil):
            c, im = cand[i], bilder[i]
            x, y = (j % cols) * W, (j // cols) * (H + 20)
            if im is None: dr.text((x + 8, y + 8), "kein Bild", fill="red")
            else:
                im.thumbnail((W - 6, H - 6)); sheet.paste(im, (x + 3, y + 3))
            dr.rectangle([x + 2, y + 2, x + 44, y + 17], fill="black"); dr.text((x + 5, y + 4), f"#{i}", fill="white")
            dr.text((x + 4, y + H + 4), f'{c["price"]:.0f} {c["title"][:44]}', fill="black")
        sheet.save(f"{OUT}/bogen_{s+1:02d}.png")
    print("Bögen:", (len(cand) + je - 1) // je, "→", OUT)


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else (main() or 0))
