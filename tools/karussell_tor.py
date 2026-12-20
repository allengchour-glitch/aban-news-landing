#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""karussell_tor.py — Messgerät für Karussell-Folien (Werbestil §4 Punkt 14, 20.12.2026).

Misst NICHT nach Gefühl, sondern an jedem Text, den der Bauer auf eine Folie zeichnet. Dazu wird
PIL.ImageDraw.ImageDraw.text während des Baus abgehört (Text, Schrift, Grösse, Farbe, Kasten); die
Folien selbst gehen als PNG nach --out, dazu ein Kontaktbogen mit der sicheren Zone.

Prüfungen je Set (alle müssen bestehen, sonst Exit 1):
  hook_vorhanden  Folie 1: der grösste Text ist ein Satz/Wort (Buchstaben, kein «CHF»-Preis)
  hook_laenge     Folie 1: grösster Text <= 40 Zeichen (Ziel 24 nur gemeldet)
  hook_kategorie  Hook nennt kein Tier/Raum/Thema, das der Titel nicht trägt (eigene Tabelle, unabhängig vom Bauer)
  zone            jeder Textkasten in der sicheren Zone (ig 4:5: x 60–1020, y 60–1290; tiktok 9:16: y 200–1470,
                  x 60–1020, unterhalb y 950 rechts nur bis x 940 = Knopfleiste)
  kaestchen       kein Zeichen, das die Schrift nur als leeres Kästchen (.notdef) zeichnet
  preis_letzte    letzte Folie trägt mind. einen «CHF x»-Preis, und JEDER «CHF x» auf JEDER Folie ist ein echter
                  Shopify-Variantenpreis des Sets (eigene Abfrage, nicht die Daten des Bauers) — ausgenommen
                  «Gratis ab CHF 50» und «unter CHF N» (dann muss N über dem höchsten Preis liegen)
  vertrauen       letzte Folie trägt «Gratis ab CHF 50» und «Klarna & TWINT»
  palette         Textfarben nur aus der Reel-Palette (overlay.py + WERBESTIL R10) — Schattenschwarz erlaubt
  kontrast        WCAG-Kontrast Text gegen Grund im Kasten >= 3,0 (>= 4,5 unter 30 px)
Gegenprobe: --selbsttest baut ein absichtlich kaputtes Set (jede Prüfung muss ausschlagen) und ein gutes (muss bestehen).

Korpus (20.12.2026, Prüfer-Befund «Hook kategoriegerecht»): --korpus DATEI läuft hook_fuer() des Bauers über ALLE Shoptitel
(JSONL mit titel/title, z. B. dropship/_auswahl_fehlt.jsonl), zählt Konflikte gegen die eigene Tabelle HOOK_BEDINGT (Wortgrenzen
+ Fehltreffer-Verbote; Hook-Kern = Wortlaut aus dem Titel zählt nicht) und schreibt eine Zufalls-Stichprobe der Regel-Treffer
zum LESEN (--stichprobe 200 --seed N → <out>/stichprobe_N.tsv, Spalte «urteil» von Hand). Exit 1 bei Konflikt oder Hook > 40.

Aufruf:
  python3 tools/karussell_tor.py --modul automation/tiktok_karussell.py --format ig --out /tmp/x \
      --set produkt:HANDLE --set top:H1,H2,H3,H4 [--karten sand] [--json]
  python3 tools/karussell_tor.py --selbsttest
  python3 tools/karussell_tor.py --modul automation/tiktok_karussell.py --korpus dropship/_auswahl_fehlt.jsonl --out /tmp/k --seed 7
"""
import argparse, hashlib, importlib.util, json, os, re, statistics, subprocess, sys

from PIL import Image, ImageDraw, ImageFont

SHOP = "au3j0y-hq.myshopify.com"
HOOK_HART, HOOK_ZIEL = 40, 24
ZONEN = {"ig": dict(x0=60, y0=60, x1=1020, y1=1290, knopf_y=None, knopf_x=None),
         "tiktok": dict(x0=60, y0=200, x1=1020, y1=1470, knopf_y=950, knopf_x=940)}
# Reel-Palette: overlay.py (GOLD, WHITE, Balken 20/20/20, Fusszeile 235) + WERBESTIL-1912 R10 (Sand, Bordeaux)
PALETTE = {(245, 214, 122), (255, 255, 255), (20, 20, 20), (239, 230, 216), (142, 27, 45), (235, 235, 235)}
SCHATTEN = {(0, 0, 0)}
# Hook-Wort -> (Titel muss, Titel darf nicht). Eigene Tabelle, bewusst NICHT aus dem Bauer importiert. 20.12.2026 (Pruefer-Befund):
# vorher nur Teilwoerter ohne Verbot (schal, anhänger, armband, licht) — dieselbe Blindheit wie der Bauer, 16/16 bewies nichts.
# Jetzt mit Wortgrenzen und Fehltreffer-Verboten aus dem Korpus (Obstschale, Smart-Armband, UV-Nagellampe …); Gegenprobe im --selbsttest.
HOOK_BEDINGT = [
    ("hund", r"\bhund", r"\bhund|hunde|welpe", r"hundert|hunde\w*motiv|motiv\w*hund|nagelsticker|nagellack|künstliche nägel|press[- ]?on"),
    ("katze", r"\bkatze", r"katze|kater|kitten", r"katzenauge|katz\w*motiv|motiv\w*katz|nagelsticker|nagellack|künstliche nägel|press[- ]?on"),
    ("hund_katze", r"hund und katze", r"(?=.*(hund|welpe))(?=.*katze)", None),
    ("kueche", r"küche|kueche", r"küche|koch|gewürz|mixer|smoothie|\bback|pfanne|topf|schneid|kaffee|\btee\b|schüssel|besteck|entsafter|schneebesen|presse|schäler|messbecher|nudelholz",
     r"n[aä]gel|kinderküche|spielküche|spielzeug|für (hunde?|katzen?)|futter|camping|make-?up"),
    ("kinder", r"\bkind|kleine entdecker", r"kind|baby|spielzeug|puzzle|montessori|lern|plüsch|kuschel|stofftier", r"haustier|\bhund|katze|erwachsen|\b1000\b|\bsex"),
    ("training", r"training|yoga|workout", r"yoga|faszien|matte|training|springseil|hantel|fitness|sport|pilates|kettlebell|bauchtrainer|klimmzug|widerstand", r"tasche|beutel"),
    ("licht", r"licht an|stimmung", r"lampe|leuchte|licht|\bled\b|projekt|kerze",
     r"n[aä]gel|\buv\b|uv-|insekt|mücke|pflanz|grow|ventilator|taschenlampe|stirnlampe|ring ?light|ringlicht|selfie|heiz|rotlicht|wecker"),
    ("aufwachen", r"aufwachen", r"wecklicht|lichtwecker|sonnenaufgang", r"lautsprecher"),
    ("nachttisch", r"nachttisch", r"wecker|nachttisch", None),
    ("mode", r"lieblingsteil|outfit|\blook\b",
     r"kleid\b|kleider\b|(?<!ba)rock\b|röcke|bluse|hosen?\b|jacke|mantel|mäntel|hoodie|shirt|hemd|pullover|pulli|cardigan|strick|beanie|mütze|schals?\b|halstuch|sneaker|schuh|stiefel|jumpsuit|blazer|leggings|kimono|poncho|handschuh",
     r"\bhund|katze|haustier|n[aä]gel|schale|schalter|organi|bügel|massage|puppe|kostüm|badetuch|reinig|charm"),
    ("smoothie", r"smoothie", r"mixer|smoothie|shaker", None),
    ("schmuck", r"schmuck", r"kette|kettchen|ohrring|ohrstecker|ohrhänger|ohrclip|creole|armband|armbänder|armreif|\bringe?\b|fingerring|schmuck|anhänger|brosche|collier",
     r"smart|fitness|tracker|herzfrequenz|watch|\buhr|tasche|koffer|gepäck|schneekette|\bauto\b|light|socken|n[aä]gel|lichterkette|schlüssel(?!bein)|pilates|ersatz|weihnachtsschmuck|baumschmuck|kissen"),
    ("uhr", r"\buhr", r"\buhr|uhr\b|uhren|smartwatch|watch", r"wanduhr|wecker-?uhr|^wecker|digitalwecker|uhrenarmband|armband für (apple|smart|samsung|xiaomi|garmin|huawei|fitbit)|ladekabel|uhrenbox|tablett|lautlos"),
    ("gemuetlich", r"gemütlich", r"kissen|decke|plaid", r"nacken|still|heiz|massage|\bauto|für (hunde?|katzen?)|hundebett|katzenbett|haustier|nadel|n[aä]gel|sitzkissen|bein-"),
    ("bausteine", r"\bbaust", r"baustein|bauklötze|klemmbau", None),
    ("naegel", r"nägel", r"n[aä]gel|nail|press[- ]?on|maniküre|pediküre|\bgel-?lack|gellack", r"für (hunde?|katzen?)|hammer|holz|siegellack"),
]


def hook_konflikt(hook, titel):
    """[name] der Tabellenzeilen, deren Hook-Wort im Hook steht, deren Titelbedingung aber verletzt ist."""
    t = (titel or "").lower()
    kern = re.split(r"\s(?:für|fürs|mit)\s", re.sub(r"\s+", " ", (hook or "").lower()).strip(" ?!."))[0]
    if kern and kern in re.sub(r"\s+", " ", t):
        return []   # Hook-Kern = Wortlaut aus dem Titel (Produktwort-Rueckfall) behauptet keine Kategorie
    aus = []
    for name, hw, muss, nicht in HOOK_BEDINGT:
        if re.search(hw, hook or "", re.I) and (not re.search(muss, t) or (nicht and re.search(nicht, t))):
            aus.append(name)
    return aus


# ---------------------------------------------------------------- Aufzeichnung
class Aufzeichner:
    def __init__(self):
        self.rec = {}          # id(core) -> [records]
        self.halte = []        # Kernobjekte am Leben halten (keine id-Wiederverwendung)

    def __enter__(self):
        self._orig = ImageDraw.ImageDraw.text
        auf = self

        def text(selbst, xy, text, fill=None, font=None, anchor=None, *a, **k):
            try:
                kasten = selbst.textbbox(xy, text, font=font, anchor=anchor)
            except Exception:
                kasten = None
            farbe = fill if isinstance(fill, tuple) else None
            auf.halte.append(selbst.im)
            auf.rec.setdefault(id(selbst.im), []).append(dict(
                text=str(text), kasten=kasten, farbe=tuple(farbe[:3]) if farbe else None, xy=tuple(xy), anker=anchor,
                schrift=getattr(font, "path", None), groesse=getattr(font, "size", None)))
            return auf._orig(selbst, xy, text, fill, font, anchor, *a, **k)
        ImageDraw.ImageDraw.text = text
        return self

    def __exit__(self, *e):
        ImageDraw.ImageDraw.text = self._orig

    def fuer(self, bild):
        return list(self.rec.get(id(bild.im), []))


# ---------------------------------------------------------------- Einzelprüfungen
_NOTDEF = {}


def kaestchen(rec):
    """Zeichen, die die Schrift als .notdef (leeres Kästchen) zeichnet."""
    if not rec["schrift"] or not rec["groesse"]:
        return []
    f = ImageFont.truetype(rec["schrift"], rec["groesse"])
    k = (rec["schrift"], rec["groesse"])
    if k not in _NOTDEF:
        _NOTDEF[k] = hashlib.md5(bytes(f.getmask("\uFFFF")) + str(f.getmask("\uFFFF").size).encode()).hexdigest()
    schlecht = []
    for ch in set(rec["text"]):
        if ch.isspace() or ch in "\u200d\ufe0f\ufe0e":
            if ch in "\u200d\ufe0f\ufe0e":
                schlecht.append(ch)
            continue
        m = f.getmask(ch)
        if hashlib.md5(bytes(m) + str(m.size).encode()).hexdigest() == _NOTDEF[k]:
            schlecht.append(ch)
    return schlecht


def in_zone(kasten, z):
    x0, y0, x1, y1 = kasten
    if x0 < z["x0"] or y0 < z["y0"] or x1 > z["x1"] or y1 > z["y1"]:
        return False
    if z["knopf_y"] and y1 > z["knopf_y"] and x1 > z["knopf_x"]:
        return False
    return True


def _lum(c):
    def k(v):
        v = v / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * k(c[0]) + 0.7152 * k(c[1]) + 0.0722 * k(c[2])


def kontrast(bild, rec):
    """Kontrast Schriftfarbe gegen den Grund UNTER dem Kasten: Glyphen-Maske aus Schrift/Lage nachzeichnen, um 6 px aufblähen
    (Schatten raus), Median der übrigen Pixel = Grund."""
    from PIL import ImageFilter
    if not rec["kasten"] or not rec["farbe"] or rec["farbe"] in SCHATTEN or not rec["schrift"]:
        return None
    x0, y0, x1, y1 = [int(v) for v in rec["kasten"]]
    x0, y0 = max(0, x0 - 8), max(0, y0 - 8)
    x1, y1 = min(bild.width, x1 + 8), min(bild.height, y1 + 8)
    if x1 <= x0 or y1 <= y0:
        return None
    maske = Image.new("L", bild.size, 0)
    ImageDraw.Draw(maske).text(rec["xy"], rec["text"], font=ImageFont.truetype(rec["schrift"], rec["groesse"]), anchor=rec["anker"], fill=255)
    maske = maske.crop((x0, y0, x1, y1)).filter(ImageFilter.MaxFilter(13))
    px = bild.convert("RGB").crop((x0, y0, x1, y1))
    grund = [p for p, mm in zip(px.getdata(), maske.getdata()) if mm == 0]
    if len(grund) < 20:
        return None
    g = tuple(statistics.median(p[i] for p in grund) for i in range(3))
    f = rec["farbe"]
    l1, l2 = sorted([_lum(f), _lum(g)], reverse=True)
    return round((l1 + 0.05) / (l2 + 0.05), 2)


PREIS_RX = re.compile(r"CHF\s*([0-9]+(?:[.,][0-9]{2}|\.–|\.-)?)(?:\s*[–-]\s*([0-9]+(?:[.,][0-9]{2}|\.–)?))?")


def _zahl(s):
    s = s.replace(",", ".").replace(".–", ".00").replace(".-", ".00")
    return round(float(s), 2)


def preise_im_text(t):
    """[(wert, art)] art: preis | gratis | unter"""
    aus = []
    for m in PREIS_RX.finditer(t):
        vor = t[max(0, m.start() - 12):m.start()].lower()
        art = "gratis" if "gratis" in vor or " ab " in (" " + vor) and "gratis" in t.lower() and _zahl(m.group(1)) == 50.0 else (
            "unter" if "unter" in vor else "preis")
        aus.append((_zahl(m.group(1)), art))
        if m.group(2):
            aus.append((_zahl(m.group(2)), art))
    return aus


def wahre_preise(handles):
    """Eigene Shopify-Abfrage (nur lesen): alle Variantenpreise in CHF je Handle."""
    tok = open("/tmp/cj_shop_token.txt").read().strip()
    q = 'query($h:String!){productByHandle(handle:$h){handle status priceRangeV2{minVariantPrice{amount currencyCode} maxVariantPrice{amount currencyCode}} variants(first:100){nodes{price}}}}'
    aus = {}
    import time
    for h in handles:
        for versuch in range(12):
            r = subprocess.run(["curl", "-s", "--max-time", "60", f"https://{SHOP}/admin/api/2026-01/graphql.json",
                                "-H", "X-Shopify-Access-Token: " + tok, "-H", "Content-Type: application/json",
                                "--data-binary", json.dumps({"query": q, "variables": {"h": h}})], capture_output=True, text=True)
            if "THROTTLED" not in r.stdout:
                break
            time.sleep(5)
        p = ((json.loads(r.stdout).get("data") or {}).get("productByHandle")) or {}
        if (((p.get("priceRangeV2") or {}).get("minVariantPrice") or {}).get("currencyCode")) != "CHF":
            raise SystemExit(f"Preis für {h} nicht lesbar: {r.stdout[:200]}")
        aus[h] = sorted({round(float(v["price"]), 2) for v in p["variants"]["nodes"]})
    return aus


def pruefe_set(folien, recs, format_, titel, wahr):
    """folien: [PIL.Image], recs: [[record]] je Folie, titel: Text, wahr: {handle: [preise]} -> dict"""
    z = ZONEN[format_]
    befund = {}
    alle_preise = sorted({x for v in wahr.values() for x in v})
    hoechst = max(alle_preise) if alle_preise else 0
    # Hook
    r1 = [r for r in recs[0] if r["groesse"]]
    gmax = max((r["groesse"] for r in r1), default=0)
    hook = " ".join(r["text"] for r in sorted([r for r in r1 if r["groesse"] == gmax and r["farbe"] not in SCHATTEN],
                                               key=lambda r: (r["kasten"] or (0, 0))[1])).strip()
    befund["hook"] = hook
    ohne_preis = PREIS_RX.sub(" ", hook)   # «4 Trend-Teile unter CHF 30» ist ein Zahl-Hook (R3), «CHF 24.90» allein kein Hook
    befund["hook_vorhanden"] = bool(re.search(r"[A-Za-zÄÖÜäöü]{3,}", re.sub(r"\b(unter|ab|nur|für|fuer)\b", " ", ohne_preis, flags=re.I)))
    befund["hook_laenge"] = len(hook) <= HOOK_HART
    befund["hook_ziel24"] = len(hook) <= HOOK_ZIEL
    konflikt = hook_konflikt(hook, titel)
    befund["hook_kategorie"] = not konflikt
    befund["hook_konflikt"] = konflikt
    # Zone, Kästchen, Palette, Kontrast über alle Folien
    raus, leer, farbe_fremd, kontr = [], [], [], []
    for i, (bild, rs) in enumerate(zip(folien, recs), 1):
        for r in rs:
            if not r["text"].strip():
                continue
            if r["kasten"] and not in_zone(r["kasten"], z):
                raus.append((i, r["text"][:30], [int(v) for v in r["kasten"]]))
            k = kaestchen(r)
            if k:
                leer.append((i, r["text"][:30], [hex(ord(c)) for c in k]))
            if r["farbe"] and r["farbe"] not in PALETTE and r["farbe"] not in SCHATTEN:
                farbe_fremd.append((i, r["text"][:20], r["farbe"]))
            c = kontrast(bild, r)
            if c is not None:
                grenze = 4.5 if (r["groesse"] or 99) < 30 else 3.0
                kontr.append((c, grenze, i, r["text"][:24]))
    befund["zone"] = not raus
    befund["zone_raus"] = raus[:8]
    befund["kaestchen"] = not leer
    befund["kaestchen_wo"] = leer[:8]
    befund["palette"] = not farbe_fremd
    befund["palette_fremd"] = farbe_fremd[:8]
    schwach = [k for k in kontr if k[0] < k[1]]
    befund["kontrast"] = not schwach
    befund["kontrast_min"] = min((k[0] for k in kontr), default=None)
    befund["kontrast_schwach"] = schwach[:8]
    # Preise
    falsch, letzte_preise = [], []
    for i, rs in enumerate(recs, 1):
        text = " ".join(r["text"] for r in rs if r["farbe"] not in SCHATTEN)
        for wert, art in preise_im_text(text):
            if art == "gratis":
                if wert != 50.0:
                    falsch.append((i, "gratis", wert))
                continue
            if art == "unter":
                if not wert > hoechst:
                    falsch.append((i, "unter", wert))
                continue
            if wert not in alle_preise:
                falsch.append((i, "preis", wert))
            elif i == len(recs):
                letzte_preise.append(wert)
    befund["preis_letzte"] = bool(letzte_preise) and not falsch
    befund["preise_letzte_folie"] = letzte_preise
    befund["preise_falsch"] = falsch
    letzt = " ".join(r["text"] for r in recs[-1])
    befund["vertrauen"] = ("Gratis ab CHF 50" in letzt) and ("Klarna & TWINT" in letzt)
    befund["folien"] = len(folien)
    pflicht = ["hook_vorhanden", "hook_laenge", "hook_kategorie", "zone", "kaestchen", "preis_letzte", "vertrauen", "palette", "kontrast"]
    befund["ok"] = all(befund[k] for k in pflicht)
    befund["bestanden"] = sum(1 for k in pflicht if befund[k])
    befund["von"] = len(pflicht)
    return befund


def kontaktbogen(folien, z, pfad, titel=""):
    w = 300
    skal = [f.resize((w, int(f.height * w / f.width))) for f in folien]
    h = max(s.height for s in skal)
    bogen = Image.new("RGB", (w * len(skal) + 10 * (len(skal) + 1), h + 50), (255, 255, 255))
    d = ImageDraw.Draw(bogen)
    d.text((10, 8), titel[:120], fill=(0, 0, 0))
    for i, s in enumerate(skal):
        x = 10 + i * (w + 10)
        bogen.paste(s, (x, 40))
        f = w / folien[i].width
        d.rectangle([x + z["x0"] * f, 40 + z["y0"] * f, x + z["x1"] * f, 40 + z["y1"] * f], outline=(255, 0, 0))
        if z["knopf_y"]:
            d.line([x + z["knopf_x"] * f, 40 + z["knopf_y"] * f, x + z["knopf_x"] * f, 40 + z["y1"] * f], fill=(255, 0, 0))
    bogen.save(pfad, quality=88)


# ---------------------------------------------------------------- Lauf gegen den Bauer
def lade_modul(pfad, format_, karten):
    os.environ["FORMAT"] = format_
    if karten:
        os.environ["KARTEN"] = karten
    else:
        os.environ.pop("KARTEN", None)
    sys.path.insert(0, os.path.dirname(os.path.abspath(pfad)))
    name = "kar_" + hashlib.md5((pfad + format_ + (karten or "")).encode()).hexdigest()[:8]
    spec = importlib.util.spec_from_file_location(name, pfad)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def hole_produkt(m, h):
    q = """query($h:String!){productByHandle(handle:$h){ id title handle status tags
        priceRangeV2{minVariantPrice{amount currencyCode} maxVariantPrice{amount currencyCode}}
        media(first:12){nodes{... on MediaImage{image{url width height}}}}}}"""
    return m.gql(q, {"h": h})["data"]["productByHandle"]


def lauf(a):
    m = lade_modul(a.modul, a.format, a.karten)
    os.makedirs(a.out, exist_ok=True)
    # OCR-Ergebnis (Fremdtext-Wache des Bauers) je Bildinhalt zwischenspeichern: gleiche Bildauswahl vorher/nachher, schneller
    cache_pfad = os.environ.get("KARUSSELL_OCR_CACHE", "/tmp/karussell_tor_ocr.json")
    try:
        cache = json.load(open(cache_pfad))
    except Exception:
        cache = {}
    if hasattr(m, "_fremdtext"):
        orig_ft = m._fremdtext

        def ft(pfad):
            k = hashlib.md5(open(pfad, "rb").read()).hexdigest()
            if k not in cache:
                cache[k] = orig_ft(pfad)
                json.dump(cache, open(cache_pfad, "w"))
            return cache[k]
        m._fremdtext = ft
    ergebnisse = []
    for s in a.set:
        modus, handles = s.split(":", 1)
        hs = handles.split(",")
        prod = [hole_produkt(m, h) for h in hs]
        if hasattr(m, "MODUS"):
            m.MODUS = modus
        with Aufzeichner() as auf:
            r = m.bau_produkt(prod[0], set()) if modus == "produkt" else m.bau_top(prod)
        if not r:
            ergebnisse.append(dict(set=s, ok=False, fehler="Bauer gab None"))
            continue
        slug, folien, cap, verwendet = r
        recs = [auf.fuer(f) for f in folien]
        wahr = wahre_preise(verwendet)
        titel = " ".join(p["title"] for p in prod if p["handle"] in verwendet)
        b = pruefe_set(folien, recs, a.format, titel, wahr)
        ordner = os.path.join(a.out, f"{a.format}-{a.karten or 'dunkel'}-{slug}"[:90])
        os.makedirs(ordner, exist_ok=True)
        for i, f in enumerate(folien, 1):
            f.save(os.path.join(ordner, f"{i:02d}.png"))
        open(os.path.join(ordner, "caption.txt"), "w").write(cap)
        kontaktbogen(folien, ZONEN[a.format], os.path.join(ordner, "bogen.jpg"), f"{slug} · {a.format} · {a.karten or 'dunkel'} · Hook «{b['hook']}»")
        b.update(set=s, slug=slug, ordner=ordner, wahre_preise=wahr)
        ergebnisse.append(b)
    alle = all(e.get("ok") for e in ergebnisse)
    if a.json:
        json.dump(ergebnisse, open(a.json, "w"), ensure_ascii=False, indent=1, default=str)
    if True:
        for e in ergebnisse:
            print(f"{'OK ' if e.get('ok') else 'XX '} {e.get('set')} {e.get('bestanden')}/{e.get('von')} hook=«{e.get('hook')}» "
                  f"zone={e.get('zone')} kaestchen={e.get('kaestchen')} preis_letzte={e.get('preis_letzte')} {e.get('preise_letzte_folie')} "
                  f"vertrauen={e.get('vertrauen')} palette={e.get('palette')} kontrast_min={e.get('kontrast_min')} → {e.get('ordner')}")
    return 0 if alle else 1


# ---------------------------------------------------------------- Korpus (Hook kategoriegerecht ueber ALLE Shoptitel)
def korpus_titel(pfad):
    """Titel aus JSONL (Feld titel|title) oder JSON-Liste, ohne Dubletten, Reihenfolge der Datei."""
    roh = open(pfad, encoding="utf-8").read()
    if roh.lstrip().startswith("["):
        liste = json.loads(roh)
    else:
        liste = []
        for z in roh.splitlines():
            try:
                d = json.loads(z)
            except Exception:
                continue
            liste.append(d.get("titel") or d.get("title") or "")
    gesehen, aus = set(), []
    for t in liste:
        if t and t not in gesehen:
            gesehen.add(t)
            aus.append(t)
    return aus


def lauf_korpus(a):
    """Hook des Bauers fuer jeden Titel; Konflikte gegen die eigene Tabelle (alle), dazu eine Zufalls-Stichprobe der Regel-Treffer
    zum LESEN (--stichprobe N, --seed). Ausgabe: Zusammenfassung + <out>/korpus_konflikte.tsv + <out>/stichprobe_<seed>.tsv."""
    import random
    from collections import Counter
    m = lade_modul(a.modul, a.format, a.karten)
    titel = korpus_titel(a.korpus)
    zeilen, quellen, konflikte = [], Counter(), []
    for t in titel:
        h, e, q = m.hook_fuer({"title": t})
        art = "regel" if str(q).startswith("regel") else q
        quellen[art] += 1
        k = hook_konflikt(h, t)
        zeilen.append((t, h, e, q))
        if k:
            konflikte.append((t, h, q, ",".join(k)))
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "korpus_konflikte.tsv"), "w") as f:
        for z in konflikte:
            f.write("\t".join(z) + "\n")
    regel = [z for z in zeilen if str(z[3]).startswith("regel")]
    rnd = random.Random(a.seed)
    probe = rnd.sample(regel, min(a.stichprobe, len(regel)))
    sp = os.path.join(a.out, f"stichprobe_{a.seed}.tsv")
    with open(sp, "w") as f:
        f.write("nr\turteil\thook\tregel\ttitel\n")
        for i, (t, h, e, q) in enumerate(probe, 1):
            f.write(f"{i}\t\t{h}\t{q}\t{t}\n")
    lang = [z for z in zeilen if len(z[1]) > HOOK_HART]
    befund = dict(titel=len(titel), quellen=dict(quellen), konflikte=len(konflikte),
                  konflikte_je_zeile=dict(Counter(k for *_, ks in konflikte for k in ks.split(","))),
                  ueber_hart=len(lang), stichprobe=sp, beispiele=konflikte[:25])
    print(json.dumps(befund, ensure_ascii=False, indent=1))
    if a.json:
        json.dump(befund, open(a.json, "w"), ensure_ascii=False, indent=1)
    return 0 if not konflikte and not lang else 1


# ---------------------------------------------------------------- Gegenprobe
def selbsttest():
    F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    W, H = 1080, 1350

    def baue(gut):
        folien = []
        with Aufzeichner() as auf:
            a = Image.new("RGB", (W, H), (20, 20, 20)); d = ImageDraw.Draw(a)
            d.text((80, 900), "Für deine Küche" if gut else "Für deinen Hund und noch viel mehr Freude im Alltag",
                   font=ImageFont.truetype(F, 80), fill=(255, 255, 255))
            d.text((80, 1100), "Tragbarer Mixer", font=ImageFont.truetype(F, 40), fill=(235, 235, 235))
            folien.append(a)
            b = Image.new("RGB", (W, H), (110, 110, 110)); d = ImageDraw.Draw(b)
            d.text((80, 1200 if gut else 1330), "Tragbarer Mixer" if gut else "Mixer 👀", font=ImageFont.truetype(F, 44),
                   fill=(255, 255, 255) if gut else (120, 120, 120))
            folien.append(b)
            c = Image.new("RGB", (W, H), (20, 20, 20)); d = ImageDraw.Draw(c)
            d.text((80, 400), "CHF 30.90" if gut else "CHF 99.90", font=ImageFont.truetype(F, 110), fill=(245, 214, 122) if gut else (193, 154, 91))
            d.text((80, 600), "Gratis ab CHF 50 · Klarna & TWINT" if gut else "unter CHF 20", font=ImageFont.truetype(F, 40), fill=(235, 235, 235))
            folien.append(c)
            recs = [auf.fuer(f) for f in folien]
        return pruefe_set(folien, recs, "ig", "Tragbarer Mixer · 300 ml", {"mixer": [30.9]})

    schlecht, gut = baue(False), baue(True)
    with Aufzeichner() as auf:   # alter Aufbau: Folie 1 = Preis gross statt Hook → hook_vorhanden muss ausschlagen
        a = Image.new("RGB", (W, H), (20, 20, 20)); d = ImageDraw.Draw(a)
        d.text((80, 900), "CHF 30.90", font=ImageFont.truetype(F, 110), fill=(255, 255, 255))
        preis_hook = pruefe_set([a, a], [auf.fuer(a), auf.fuer(a)], "ig", "Tragbarer Mixer", {"mixer": [30.9]})
    schlecht["hook_vorhanden"] = schlecht["hook_vorhanden"] and preis_hook["hook_vorhanden"]
    soll_aus = ["hook_vorhanden", "hook_laenge", "hook_kategorie", "zone", "kaestchen", "preis_letzte", "vertrauen", "palette", "kontrast"]
    fehler = [k for k in soll_aus if schlecht[k]]
    ok = not fehler and not schlecht["ok"] and gut["ok"]
    # Preis-Parser: Bereich, Schweizer Strich, Gratis-Ausnahme, unter-Grenze
    p = preise_im_text("CHF 34.90–36.90 · Gratis ab CHF 50 · alle unter CHF 40 · CHF 24.–")
    ok_parser = p == [(34.9, "preis"), (36.9, "preis"), (50.0, "gratis"), (40.0, "unter"), (24.0, "preis")]
    print(f"Gegenprobe kaputt: schlägt aus bei {len(soll_aus) - len(fehler)}/{len(soll_aus)} (fehlt: {fehler}) · gut besteht: {gut['ok']} "
          f"({gut['bestanden']}/{gut['von']}, {[k for k in soll_aus if not gut[k]]}) · Preis-Parser: {ok_parser} {p}")
    return 0 if (ok and ok_parser) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--modul"); ap.add_argument("--format", default="ig"); ap.add_argument("--karten")
    ap.add_argument("--out", default="/tmp/karussell_tor"); ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--json", help="Befund als JSON in diese Datei"); ap.add_argument("--selbsttest", action="store_true")
    ap.add_argument("--korpus", help="JSONL/JSON mit Shoptiteln: Hook fuer jeden Titel gegen die eigene Tabelle + Stichprobe")
    ap.add_argument("--stichprobe", type=int, default=200); ap.add_argument("--seed", type=int, default=20261220)
    a = ap.parse_args()
    sys.exit(selbsttest() if a.selbsttest else lauf_korpus(a) if a.korpus else lauf(a))
