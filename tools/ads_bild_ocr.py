#!/usr/bin/env python3
"""ads_bild_ocr.py — liest die Schrift auf den Hauptbildern der Anzeigen-Kandidaten und sucht Fremdmarken und «Swiss»-Aufdrucke (05.12.2026).

ANLASS: Beim Kontaktbogen der ersten 200 Kandidaten zeigte ein Bild «CHANEL»-Schrift auf Apple-Watch-Zifferblättern, ein anderes «SWISS BRAND» auf
dem Zifferblatt (NIBOSI). Google sperrt Fälschungen (Marken-Aufdruck ohne Recht) auf Konto-Ebene; ein «Swiss»-Aufdruck auf einer Uhr aus China ist in der
Schweiz zusätzlich ein Swissness-/UWG-Problem (Uhrenverordnung: Schweizer Name nur bei Schweizer Werk und ≥ 60 % Schweizer Herstellungskosten).
Das Auge sieht grosse Schrift, nicht die kleine auf dem Zifferblatt — Tesseract liest beides, mit Fehlern. Ein Treffer = Kandidat raus + Handle in
`dropship/google-ads-0512/bild_sperre.txt` (liest `tools/ads_kandidaten.py`). KEIN Treffer heisst NICHT «sauber» (OCR übersieht Schrift) — nur «nichts gelesen».

    python3 tools/ads_bild_ocr.py --selbsttest
    python3 tools/ads_bild_ocr.py [--csv dropship/google-ads-0512/kandidaten.csv] [--schreiben]
"""
import csv, io, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(ROOT, "automation"))
SPERRE = os.path.join(ROOT, "dropship", "google-ads-0512", "bild_sperre.txt")
GEPRUEFT = os.path.join(ROOT, "dropship", "google-ads-0512", "bild_geprueft.txt")

MARKEN = ["rolex", "omega", "cartier", "patek", "audemars", "piguet", "hublot", "breitling", "panerai", "tag heuer", "heuer", "iwc", "longines", "tissot",
          "seiko", "citizen", "casio", "g-shock", "gshock", "swatch", "fossil", "michael kors", "armani", "diesel", "hugo boss", "gucci", "chanel", "dior",
          "louis vuitton", "prada", "hermes", "hermès", "versace", "burberry", "tommy", "calvin klein", "nike", "adidas", "puma", "apple", "samsung",
          "huawei", "xiaomi", "garmin", "fitbit", "richard mille", "vacheron", "jaeger", "lecoultre", "zenith", "tudor", "rado", "hamilton", "bulova",
          "orient", "timex", "daniel wellington", "skagen", "suunto", "polar", "amazfit", "mont blanc", "montblanc", "bvlgari", "bulgari", "boss", "guess",
          # Lizenz-/Figurenmarken (Lücke 05.12.2026: «Quarz-Armbanduhr mit Dual-Display, 56 mm» trug STAR WARS + DISNEY CUTIES auf dem Zifferblatt,
          # bestand die Prüfung und stand 20 Minuten in der Google-Shopping-Kampagne → draft + marke-faelschung)
          "star wars", "disney", "marvel", "pixar", "hello kitty", "pokemon", "pokémon", "nintendo", "harry potter", "minecraft", "spiderman", "spider-man",
          "batman", "avengers", "mickey", "minnie", "paw patrol", "lego", "ferrari", "porsche", "lamborghini", "mercedes", "playstation", "xbox", "fortnite"]
# «chanfl»/«chanel»-artige Fehllesungen: Unschärfe-Toleranz über zwei Zeichen Abstand beim Wort «chanel»
SWISS = re.compile(r"swiss|suisse|schweiz|switzerland|made in sw", re.I)


def lev(a, b):
    if abs(len(a) - len(b)) > 2:
        return 9
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        n = [i]
        for j, cb in enumerate(b, 1):
            n.append(min(d[j] + 1, n[j - 1] + 1, d[j - 1] + (ca != cb)))
        d = n
    return d[-1]


def _nahe(sq_text, b):
    """«exakt», «~» (höchstens 1 Fehler) oder None: steht b (nur a-z0-9) im OCR-Text ohne Trenner? Schnell über die Taubenschlag-Regel:
    mit höchstens einem Fehler muss eine der beiden Hälften von b unverändert im Text stehen."""
    if b in sq_text:
        return "exakt"
    n = len(b)
    h = n // 2
    for hälfte, versatz in ((b[:h], 0), (b[h:], h)):
        start = 0
        while True:
            p = sq_text.find(hälfte, start)
            if p < 0:
                break
            for d in (-1, 0, 1):
                a = p - versatz + d
                for w in (n - 1, n, n + 1):
                    if a >= 0 and a + w <= len(sq_text) and lev(b, sq_text[a:a + w]) <= 1:
                        return "~"
            start = p + 1
    return None


def treffer(text):
    """Rein: (marken, swiss) aus OCR-Text. Marken als ganzes Wort (≥ 4 Zeichen) oder mit Abstand ≤ 1 bei Wörtern ab 6 Zeichen.
    Mehrwort-Marken zusätzlich OHNE Trenner gelesen (05.12.2026, echter Fall «STAR.WARS», «STAR-WARS», «-starwars», «sranwars» auf dem Zifferblatt):
    Leerzeichen, Bindestrich und Punkt zählen nicht, ein Lesefehler ist erlaubt (nur bei ≥ 7 Zeichen, sonst Zufallstreffer im Rauschen)."""
    t = re.sub(r"[^a-zäöüéè0-9\- ]", " ", (text or "").lower())
    woerter = t.split()
    voll = " ".join(woerter)
    sq = re.sub(r"[^a-zäöüéè0-9]", "", t)
    out = []
    for m in MARKEN:
        if " " in m or "-" in m:
            if m in voll:
                out.append(m)
            else:
                b = re.sub(r"[^a-zäöüéè0-9]", "", m)
                r = _nahe(sq, b) if len(b) >= 7 else None
                if r:
                    out.append(m if r == "exakt" else m + "~")
        elif len(m) >= 4 and m in woerter:
            out.append(m)
        elif len(m) >= 6 and any(len(w) == len(m) and lev(m, w) <= 1 for w in woerter):   # nur Ersetzung desselben Wortes: «watch» (5) ist nicht «swatch», «heres» nicht «hermes» (Sweep 05.12.: 2 von 100 Uhren-Treffern waren so Fehlalarme)
            out.append(m + "~")
    return sorted(set(out)), bool(SWISS.search(t))


def ocr_bild(im):
    """Zwei Durchgänge: normal und 2× vergrössert (echter Fall 05.12.: «STAR WARS» auf 1000 px nur als «-sranwars» gelesen, vergrössert exakt)."""
    import pytesseract
    os.environ["OMP_THREAD_LIMIT"] = "1"   # 05.12.: ohne Grenze 4 Prozesse x 4 Threads auf 4 Kernen = bis zu 234 s je Bild bei Last 16
    from PIL import Image
    g = im.convert("L")
    t = pytesseract.image_to_string(g, config="--psm 11")
    t += "\n" + pytesseract.image_to_string(g.resize((g.width * 2, g.height * 2), Image.LANCZOS), config="--psm 11")
    return t


def ocr(url):
    from PIL import Image
    u = url + ("&" if "?" in url else "?") + "width=1000"
    raw = subprocess.run(["curl", "-s", "-m", "40", "-L", u], capture_output=True).stdout
    return ocr_bild(Image.open(io.BytesIO(raw)))


def selbsttest():
    fehler = 0

    def ok(n, b):
        nonlocal fehler
        if not b:
            fehler += 1
        print(("  ok     " if b else "  FEHLER ") + n)
    ok("harmlos", treffer("NIBOSI 1985 QUARTZ WATERPROOF") == ([], False))
    ok("SWISS BRAND erkannt", treffer("NIBOSI SWISS BRAND")[1] is True)
    ok("Marke ganzes Wort", treffer("ROLEX Oyster Perpetual")[0] == ["rolex"])
    ok("CHANFL (Fehllesung) trotzdem erkannt", "chanel~" in treffer("CHANFL PARIS")[0])
    ok("Teilwort ist kein Treffer ('boss' in 'bossy', 'polar' in 'polarized')", treffer("bossy polarized")[0] == [])
    ok("Mehrwort-Marke", treffer("TAG HEUER Carrera")[0].count("tag heuer") == 1)
    ok("Köder: das Wort «WATCH» ist nicht «swatch», «heres» nicht «hermes»", treffer("SMART SPORTS WATCH heres your watch")[0] == [])
    ok("Lizenz erkannt (echter Fall 05.12.: STAR WARS / DISNEY CUTIES)", treffer("STAR WARS  FP  DISNEY CUTIES  SPLIT")[0] == ["disney", "star wars"])
    ok("Lizenz: Teilwort ist kein Treffer ('marvelous', 'legoland')", treffer("marvelous legoland")[0] == [])
    # Echte OCR-Lesarten vom Zifferblatt der STAR-WARS-Uhr (05.12.2026): Trenner, fehlendes Leerzeichen, ein Lesefehler
    for lesart, soll in (("STAR.WARS << Cul", "star wars"), ("STAR-WARS rn UU", "star wars"), ("-starwars @ fog", "star wars"), ("B -starwar5 @ NCS", "star wars~")):
        ok(f"Lizenz ohne Trenner gelesen: {lesart!r} → {soll}", soll in treffer(lesart)[0])
    ok("Köder: «starters wars» (zwei Wörter, zwei Fehler) ist kein STAR WARS", "star wars" not in " ".join(treffer("starters wars")[0]) and "star wars~" not in treffer("starters wars")[0])
    ok("Köder: OCR-Rauschen ohne Marke", treffer("ae ia Se eS ir ay ss AS EE WL 34 55 sec RS")[0] == [])
    # Echter Fall: das Tesseract-Programm liest eine künstliche Schrift (Gegenprobe gegen eine Kopie, kein Netz nötig)
    try:
        from PIL import Image, ImageDraw, ImageFont
        import pytesseract
        im = Image.new("RGB", (900, 300), "white")
        d = ImageDraw.Draw(im)
        f = None
        for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
            if os.path.exists(p):
                f = ImageFont.truetype(p, 110)
                break
        d.text((30, 80), "ROLEX SWISS", fill="black", font=f)
        txt = pytesseract.image_to_string(im.convert("L"), config="--psm 11")
        m, s = treffer(txt)
        ok(f"Tesseract liest künstliches «ROLEX SWISS» → {txt.strip()!r}", "rolex" in m and s)
    except Exception as e:
        ok("Tesseract-Gegenprobe: " + str(e)[:80], False)
    print(f"ads_bild_ocr selbsttest: {'ALLES OK' if not fehler else str(fehler) + ' FEHLER'}")
    return 0 if not fehler else 1


def main(a):
    pfad = a[a.index("--csv") + 1] if "--csv" in a else os.path.join(ROOT, "dropship", "google-ads-0512", "kandidaten.csv")
    rows = list(csv.DictReader(open(pfad, encoding="utf-8"), delimiter=";"))
    from kaufwille_zeile import gql
    urls = {}
    for i in range(0, len(rows), 50):
        for n in gql("query($ids:[ID!]!){nodes(ids:$ids){... on Product{ id featuredImage{url} }}}", {"ids": [r["id"] for r in rows[i:i + 50]]})["nodes"]:
            if n and n.get("featuredImage"):
                urls[n["id"]] = n["featuredImage"]["url"]

    def eins(r):
        try:
            t = ocr(urls[r["id"]])
        except Exception as e:
            return r, None, str(e)[:60]
        return r, treffer(t), " ".join(t.split())[:90]
    gelesen = 0
    raus = []
    ok_handles = []
    arbeiter = int(os.environ.get("OCR_ARBEITER", "2"))
    with ThreadPoolExecutor(arbeiter) as ex:
        for i, (r, tr, txt) in enumerate(ex.map(eins, rows), 1):
            if tr is None:
                print(f"  [{i}/{len(rows)}] OCR-FEHLER", r["handle"][:40], txt, flush=True)
                continue
            ok_handles.append(r["handle"])
            if txt:
                gelesen += 1
            m, sw = tr
            print(f"  [{i}/{len(rows)}] #{r['rang']:>3} {r['handle'][:36]:36} {'TREFFER ' + str(m) + (' swiss' if sw else '') if (m or sw) else 'ok'} | {txt[:50]}", flush=True)
            if m or sw:
                raus.append((r, m, sw, txt))
    print(f"gelesen (≥ 1 Zeichen Text): {gelesen} von {len(rows)} · Treffer: {len(raus)}")
    for r, m, sw, txt in raus:
        print(f"  #{r['rang']:>3} {r['handle'][:40]:40} marken={m} swiss={sw} | {txt}")
    if "--schreiben" in a:
        alt = set(l.split("#")[0].strip() for l in open(SPERRE, encoding="utf-8")) if os.path.exists(SPERRE) else set()
        with open(SPERRE, "a", encoding="utf-8") as f:
            if not alt:
                f.write("# Handles, deren Hauptbild Fremdmarken- oder «Swiss»-Schrift trägt (tools/ads_bild_ocr.py, 05.12.2026) — nie in Anzeigen\n")
            for r, m, sw, txt in raus:
                if r["handle"] not in alt:
                    f.write(f"{r['handle']}  # {','.join(m)}{' swiss' if sw else ''} | {txt[:60]}\n")
        print("→", os.path.relpath(SPERRE, ROOT))
        alt_g = set(l.split("#")[0].strip() for l in open(GEPRUEFT, encoding="utf-8")) if os.path.exists(GEPRUEFT) else set()
        with open(GEPRUEFT, "a", encoding="utf-8") as f:
            if not alt_g:
                f.write("# Handles, deren Hauptbild gelesen wurde (tools/ads_bild_ocr.py, 05.12.2026). Nur diese kommen in die Artikel-ID-Liste. KEIN Treffer heisst «nichts gelesen», nicht «sauber».\n")
            for h in ok_handles:
                if h not in alt_g:
                    f.write(h + "\n")
        print("→", os.path.relpath(GEPRUEFT, ROOT), f"({len(ok_handles)} gelesen)")
    return 0


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main(sys.argv[1:]))
