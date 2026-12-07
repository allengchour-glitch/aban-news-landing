#!/usr/bin/env python3
"""bild_heilversprechen.py — Hauptbilder mit Krankheits- oder Heilversprechen ersetzen (23.09.2026).

ANLASS: Kontaktbogen der 445 Produkte, die Google als «Inappropriate image» aus den Gratis-Einträgen hält.
Darunter Hauptbilder wie «HELP YOU GET RID OF PSORIASIS» mit Vorher/Nachher-Händen (Hand- und Fusspflegespray)
und «TYPES OF FUNGAL INFECTIONS · Onychomycosis · Subungual hematoma» (Nagelpflege-Fluid). Der Text-Wächter
`heilversprechen_wache.py` liest nur Titel und Beschreibung — ein Heilversprechen IM BILD sah bisher niemand.
Für die Kundin ist es dasselbe Versprechen, für Google ein Ablehnungsgrund, für den Shop ein Scam-Signal.

REGEL: Tesseract liest das Hauptbild. Treffer = ein Medizinwort (Krankheit/Heilung) ODER «before» und «after»
zusammen. Dann werden die übrigen Bilder in ihrer Reihenfolge gelesen; das erste ohne Treffer und mit weniger
als WORTGRENZE Wörtern Werbetext wird per productReorderMedia nach vorne geholt (Rücklesen: featuredMedia).
Gibt es kein sauberes Bild, wird NUR gemeldet — kein Draft (Betreiber 14.09.: Katalog nicht verkleinern).

Kandidaten: Google-Liste (dropship/_google_feedback_stand.json, Klasse «Inappropriate image») + aktive Produkte
zu Haut/Nagel/Fuss-Themen (Shopify-Suche). Ledger dropship/_bild_heilversprechen.txt (handle, befund, zeit) —
geprüfte Handles werden übersprungen. DRY (Standard) misst nur, SCHARF=1 schreibt. Bericht
dropship/BILD-HEILVERSPRECHEN.md.

NEU 06.12.2026 (Inventur «smart_armband_gesundheitsbild») — MESS-/GESUNDHEITSVERSPRECHEN AUF WEARABLE-BILDERN:
Das Hauptbild des «Smart Armband mit Hauttemperaturmessung» trug «ECG and heart rate · Blood oxygen and body
temperature · All accurate to medical level» — der TEXT-Wächter (`wearable_messversprechen.py`) hatte EKG/Blutdruck/
Blutzucker aus Titel und Beschreibung längst gestrichen, das BILD sagte weiter das Gegenteil. Die Wörter standen nicht in
MEDIZIN (nur Krankheit/Heilung), und — der eigentliche Fund — die alte Lesart sah sie gar nicht: `lies()` wandelt in
Graustufen (`L`), und WEISSE Schrift auf orange-rotem Banner hat dort zu wenig Kontrast (gemessen: «standby health
monitoring Samsung mobile phone same screen», die drei Versprechen fehlten). Der MIN-Kanal (Minimum aus R/G/B) liest sie
vollständig. Darum jetzt: `lies_mess()` (MIN-Kanal, 1600 px, zwei Seitenlayouts) + Muster `MESS`:
  hart  = medical level/grade/standard · ECG · EKG · electrocardiogram · blood pressure · blood sugar/glucose · uric acid
          (dieselbe Liste wie KRITISCH im Text-Wächter: ein optischer Sensor am Handgelenk misst sie nicht)
  weich = SpO2 · blood oxygen · oxygen saturation (Wellness-Funktion, im TEXT erlaubt — im Bild nur mit Auftrag zählt sie
          mit; HEIL_MESS_WEICH=0 nimmt sie aus der Entscheidung, Standard = an wie beauftragt)
Beide Lesarten ersetzen die alte NICHT: MEDIZIN/STAEMME arbeiten weiter auf `lies()`/`lies_roh()`.
HEIL_KANDIDATEN=wearable → aktive Smartwatches/-bänder/Fitness-Tracker (Tags sort-fitness-tracker-smartbands, sort-smartwatches + Titelsuche mit *; 953 am 07.12.; Tor gegen die Kollektion smartwatches-wearables, Exit 3),
                       eigenes Ledger dropship/_bild_heilversprechen_wearable.txt und Bericht ...-WEARABLE.md
HEIL_HANDLES=h1,h2   → nur diese Produkte (kein Ledger-Skip) · HEIL_LEDGER=… / HEIL_BERICHT=… überschreiben die Pfade
                       (alle Namen mit Präfix HEIL_ — der Aufseher-Lauf teilt sich die Umgebung mit vielen Skripten)
Ledger-Zustände (eine Zeile je Handle): sauber · GETAUSCHT:<grund> (+ alt->neu für den Rückweg) · KEIN-ERSATZ:<grund> (nur gemeldet) ·
  BELASSEN:<grund> (von Hand gesichtet, kein Tausch nötig oder möglich) · unlesbar · nicht-aktiv · ohne-bild. Erster Wearable-Lauf 07.12.2026
  (953 geprüft, 15 Treffer): 9 per Werkzeug getauscht, 3 von Hand gewählt (Muster dropship/bild-heilversprechen-wearable-0712/manuell_tausch.py —
  die OCR liest kein Chinesisch und verwirft Ersatzbilder mit vielen Wörtern; ein Ersatzbild wird darum nie ungesichtet geschrieben), 3 belassen
  (eine Blutdruck-Uhr mit Aussage auf allen 15 Bildern → Tags medizinprodukt-pruefen + nicht-bewerben, Werbekanäle weg, Shop bleibt; zwei Haustier-Halsbänder
  mit «medical grade» als Materialangabe). Rückweg: Sicherung dropship/bild-heilversprechen-wearable-0712/sicherung_medienreihenfolge.json.
Selbsttest + Mutationsprobe: python3 automation/bild_heilversprechen_test.py (kein Netz, schreibt nichts).
"""
import datetime, io, json, os, re, subprocess, sys, time
# 23.09.: Tesseract startet je Aufruf eigene OpenMP-Threads — vier parallele Aufrufe trieben die Last auf 16.
os.environ.setdefault("OMP_THREAD_LIMIT", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eimer_etikette import nachlauf, bilanz
import pytesseract
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KANDIDATEN = os.environ.get("HEIL_KANDIDATEN", "").strip().lower()     # "" = Haut/Nagel + Google-Liste · "wearable"
HANDLES = [h.strip() for h in os.environ.get("HEIL_HANDLES", "").split(",") if h.strip()]
_WEAR = KANDIDATEN == "wearable"
# 06.12.2026: Wearable-Läufe haben ein EIGENES Ledger — die 2'677 «sauber»-Urteile des Haut/Nagel-Laufs wurden ohne
# Mess-Lesart gefällt und würden sonst jedes Wearable überspringen, das dort einmal stand.
LEDGER = os.environ.get("HEIL_LEDGER") or os.path.join(ROOT, "dropship", "_bild_heilversprechen_wearable.txt" if _WEAR else "_bild_heilversprechen.txt")
BERICHT = os.environ.get("HEIL_BERICHT") or os.path.join(ROOT, "dropship", "BILD-HEILVERSPRECHEN-WEARABLE.md" if _WEAR else "BILD-HEILVERSPRECHEN.md")
STAND_GOOGLE = os.path.join(ROOT, "dropship", "_google_feedback_stand.json")
SHOP = "au3j0y-hq.myshopify.com"
TOK = (os.environ.get("SHOPIFY_ADMIN_TOKEN") or (open("/tmp/cj_shop_token.txt").read() if os.path.exists("/tmp/cj_shop_token.txt") else "")).strip()
SCHARF = os.environ.get("SCHARF") == "1"
CAP = int(os.environ.get("CAP", "2500"))
ARBEITER = int(os.environ.get("ARBEITER", "4"))
WORTGRENZE = 10   # Ersatzbild: etwas Beschriftung ist erlaubt, kein Medizinwort
SUCHE = "status:active AND (Nagel OR Nagelpilz OR Fusspflege OR Warze OR Hornhaut OR Akne OR Ekzem OR Schuppenflechte OR Narbe OR Zehennagel OR Hautpflege OR Pilz)"
# Medizinwörter (englisch, wie sie in CJ-Bildern stehen). Wortgrenzen: «pain» allein ist KEIN Treffer
# («Remove Without Pain» an Wimpern ist Komfort, keine Heilung); «wart» nicht in «Stewart».
# 23.09. Trockenlauf über 2'145: «cure» (UV-Gel härtet aus), «antibacterial» (Pinsel, Duschkopf), «therapy»
# (Lichtmaske = Produktname), «treatment» (Haarkur), «acne»/«scar» (Kosmetik-Zweck) waren Fehlalarme → raus.
MEDIZIN = re.compile(r"\b(psoriasis|fungal|fungus|fungi|infections?|eczema|warts?|disease|onycho\w*|"
                     r"hematoma|syndrome|inflammation|itch(?:ing|y)?|dermatitis|rash|mycosis|"
                     r"athlete'?s|heal(?:s|ing)?|melasma|vitiligo|rosacea)\b", re.I)


def gql(q, v=None):
    for versuch in range(8):
        r = subprocess.run(["curl", "-s", "--max-time", "60", f"https://{SHOP}/admin/api/2026-01/graphql.json",
                            "-H", "X-Shopify-Access-Token: " + TOK, "-H", "Content-Type: application/json",
                            "--data-binary", json.dumps({"query": q, "variables": v or {}})], capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
        except Exception:
            time.sleep(5); continue
        if d.get("data") is not None:
            nachlauf(d); return d
        time.sleep(min(30, 5 * (versuch + 1)))
    raise RuntimeError("Shopify antwortet nicht mit Daten")


def kante(b, n):
    """Längste Kante auf n px. 23.09. gemessen: `width=` behält das Seitenverhältnis — ein CJ-Detailbild von
    1000×12000 px hielt einen Tesseract-Aufruf über vier Minuten fest."""
    if max(b.size) > n:
        f = n / max(b.size); b = b.resize((max(1, int(b.width * f)), max(1, int(b.height * f))))
    return b


def lies(url):
    """Sicher gelesene Wörter (≥3 Buchstaben, Konfidenz ≥60). None = Bild nicht lesbar (≠ sauber)."""
    raw = subprocess.run(["curl", "-sL", "--max-time", "30", url + ("&" if "?" in url else "?") + "width=1000"],
                         capture_output=True).stdout
    if not raw:
        return None
    try:
        b = kante(Image.open(io.BytesIO(raw)).convert("L"), 1000)
        if max(b.size) < 900:
            f = 900 / max(b.size); b = b.resize((int(b.width * f), int(b.height * f)))
        d = pytesseract.image_to_data(b, output_type=pytesseract.Output.DICT, timeout=40)
    except Exception:
        return None
    out = []
    for w, k in zip(d["text"], d["conf"]):
        try:
            if float(k) >= 60 and re.match(r"^[A-Za-zÄÖÜäöüß']{3,}$", (w or "").strip()):
                out.append(w.strip())
        except (TypeError, ValueError):
            pass
    return out


# Zweite Lesart (23.09., gemessen): Das Psoriasis-Bild in Konturschrift liest die Wort-Lesart als NICHTS. Mit
# 1600 px und --psm 11 (Streutext) kommt «HELPAYOU/GETIRID OF ESORIASIS … BEFORE» — verklebt und mit Fehlern.
# Darum hier nur lange, eindeutige Stämme ohne Wortgrenzen im Buchstabenbrei; kurze Wörter bleiben Pass 1.
STAEMME = re.compile(r"(soriasis|fungal|fungus|infection|eczema|onycho|hematoma|syndrome|inflammat|dermatit|mycosis|"
                     r"vitiligo|rosacea|melasma|getridof|ringworm|tinea|nailfungus|symptoms)", re.I)


def lies_roh(url):
    raw = subprocess.run(["curl", "-sL", "--max-time", "30", url + ("&" if "?" in url else "?") + "width=1600"],
                         capture_output=True).stdout
    if not raw:
        return ""
    try:
        t = pytesseract.image_to_string(kante(Image.open(io.BytesIO(raw)).convert("L"), 1600), config="--psm 11", timeout=40)
    except Exception:
        return ""
    return re.sub(r"[^a-z]", "", t.lower())


# ---------------------------------------------------------------------------------------------------------------
# 06.12.2026 — MESS-/GESUNDHEITSVERSPRECHEN (Anlass, Stufen hart/weich und Lesart: siehe Kopf des Moduls)
# ---------------------------------------------------------------------------------------------------------------
MESS_TEILE_HART = [r"medical[\s-]+(?:level|grade|standard)", r"ecg", r"ekg", r"electrocardiogram",
                   r"blood[\s-]+(?:pressure|sugar|glucose)", r"uric[\s-]+acid", r"mm[\s-]?hg"]   # mmHg = Blutdruck-Einheit
MESS_TEILE_WEICH = [r"sp[o0][2z₂]", r"blood[\s-]+oxygen", r"oxygen[\s-]+saturation"]
# Stämme für den Buchstabenbrei (zwischen den Wörtern steht ein Rauschzeichen oder gar nichts). Stamm → Anzeigename,
# damit «medical level» und «medicallevel» im Ledger EIN Wort ergeben.
STAMM_HART = {"medicallevel": "medical level", "medicalgrade": "medical grade", "medicalstandard": "medical standard",
              "bloodpressure": "blood pressure", "bloodsugar": "blood sugar", "bloodglucose": "blood glucose",
              "uricacid": "uric acid", "electrocardiogram": "electrocardiogram"}
STAMM_WEICH = {"bloodoxygen": "blood oxygen", "oxygensaturation": "oxygen saturation"}
# Paare: «Blood» steht in einer Blase, «pressure» in der Beschriftung daneben — die OCR liest kleine Blasen-Beschriftung oft
# zerrissen («Blood» … «109/083» … «Pressure»; gemessen am Blutdruck-Bild des Smart-Armbands: «Blood pressure» wird nie als
# Wortfolge gelesen). Beide Wörter in EINER Lesung = Treffer, aber unter eigenem Namen «blood+pressure», damit der Bericht
# zeigt, dass es ein Paar-Treffer ist. Fehlalarm kostet nur eine Umsortierung, ein übersehenes Versprechen bleibt im Hauptbild.
PAAR_HART = [("pressure", "blood+pressure"), ("sugar", "blood+sugar"), ("glucose", "blood+glucose")]
PAAR_WEICH = [("oxyge", "blood+oxygen")]        # «oxyge» fängt das abgeschnittene «oxyge!» der kleinen Beschriftung
# Weich = Wellness-Funktion (im TEXT erlaubt, `wearable_messversprechen.py`). Standard AN, wie beauftragt; =0 nimmt sie heraus.
MESS_WEICH = os.environ.get("HEIL_MESS_WEICH", "1") != "0"
WEICH_LABELS = {"spo2", "blood oxygen", "oxygen saturation", "blood+oxygen"}


def _baue_mess(teile):
    return re.compile(r"\b(?:" + "|".join(teile) + r")\b", re.I) if teile else None


def _baue_stamm(stamm_label):
    return re.compile("(" + "|".join(stamm_label) + ")", re.I) if stamm_label else None


def konfiguriere_mess(weich):
    """Baut die Mess-Muster neu (weich = SpO2/Blutsauerstoff zählen mit). Beim Import mit HEIL_MESS_WEICH; der Selbsttest ruft es auch."""
    global MESS_WEICH, MESS, STAMM_LABEL, STAEMME_MESS
    MESS_WEICH = bool(weich)
    MESS = _baue_mess(MESS_TEILE_HART + (MESS_TEILE_WEICH if MESS_WEICH else []))
    STAMM_LABEL = dict(STAMM_HART, **(STAMM_WEICH if MESS_WEICH else {}))
    STAEMME_MESS = _baue_stamm(STAMM_LABEL)


konfiguriere_mess(MESS_WEICH)


def _label(s):
    s = re.sub(r"[\s-]+", " ", s.lower()).strip()
    return "spo2" if re.fullmatch(r"sp[o0][2z₂]", s) else s


def minkanal(im):
    """Minimum aus R/G/B. Weisse Schrift auf Orange/Rot (Banner in CJ-Bildern) hat in Graustufen kaum Kontrast
    (255 gegen ~135), im MIN-Kanal 255 gegen 0–100; dunkle Schrift auf Hell bleibt dunkel. Transparenz kommt auf Weiss."""
    if im.mode in ("RGBA", "LA", "P"):
        rgba = im.convert("RGBA")
        bg = Image.new("RGB", rgba.size, (255, 255, 255))
        bg.paste(rgba, mask=rgba.split()[3])
        im = bg
    r, g, b = im.convert("RGB").split()
    return ImageChops.darker(ImageChops.darker(r, g), b)


def lies_mess_bytes(raw):
    """MIN-Kanal-Lesung. None = nicht lesbar (≠ sauber)."""
    if not raw:
        return None
    try:
        b = kante(minkanal(Image.open(io.BytesIO(raw))), 1600)
        lesungen = []
        for cfg in ("--psm 11", ""):            # Streutext (liest die Banner) und Standard-Layout (liest Fliesstext)
            d = pytesseract.image_to_data(b, output_type=pytesseract.Output.DICT, config=cfg, timeout=40)
            toks = []
            for w, k in zip(d["text"], d["conf"]):
                try:
                    if float(k) >= 60 and (w or "").strip():
                        toks.append(w.strip())
                except (TypeError, ValueError):
                    pass
            lesungen.append(toks)
    except Exception:
        return None
    n = sum(1 for t in lesungen[0] if re.match(r"^[A-Za-zÄÖÜäöüß']{3,}$", t))
    return {"n": n, "text": " ¦ ".join(" ".join(t) for t in lesungen)}


def lies_mess(url):
    """{"n": sicher gelesene Wörter (≥3 Buchstaben) der ersten Lesung, "text": alle Tokens beider Lesungen mit Konfidenz ≥60
    — auch «SpO2», «Blood-oxygen», «109/083» —, getrennt durch « ¦ »}. None = Bild nicht lesbar."""
    raw = subprocess.run(["curl", "-sL", "--max-time", "30", url + ("&" if "?" in url else "?") + "width=1600"],
                         capture_output=True).stdout
    return lies_mess_bytes(raw)


def treffer(woerter, roh="", mess=None):
    t = " ".join(woerter).lower()
    m = set(x.lower() for x in MEDIZIN.findall(t))
    m |= set(x.lower() for x in STAEMME.findall(roh or ""))
    if re.search(r"\bbefore\b", t) and re.search(r"\bafter\b", t):
        m.add("before/after")
    # 06.12.2026: Mess-/Gesundheitsversprechen — Wörter der alten Lesung UND Tokens der MIN-Kanal-Lesung (je Lesung getrennt,
    # damit keine Wortfolge über die Lesungsgrenze «¦» hinweg entsteht). MEDIZIN/STAEMME oben bleiben auf der alten Lesung.
    for teil in [t] + (((mess or {}).get("text") or "").lower().split(" ¦ ")):
        if MESS is not None:
            m |= {_label(x.group(0)) for x in MESS.finditer(teil)}
        if STAEMME_MESS is not None:
            m |= {STAMM_LABEL[x.lower()] for x in STAEMME_MESS.findall(re.sub(r"[^a-z]", "", teil))}
        woerter_teil = set(re.findall(r"[a-z]+", teil))
        if "blood" in woerter_teil:
            for stich, label in PAAR_HART + (PAAR_WEICH if MESS_WEICH else []):
                if any(x.startswith(stich) for x in woerter_teil):
                    m.add(label)
    if STAEMME_MESS is not None:
        m |= {STAMM_LABEL[x.lower()] for x in STAEMME_MESS.findall(roh or "")}
    for x in [x for x in m if x.startswith("blood+")]:        # Paar-Treffer nur, wenn die Wortfolge nicht ohnehin gefunden wurde
        if x.replace("+", " ") in m:
            m.discard(x)
    return sorted(m)


def pruefe(h, p):
    """Ein Produkt: (Ledger-Zeile oder None, Befund oder None). 23.09.: in Threads — ein Lauf mit einem Faden
    schaffte 13 Produkte/min (Latenz, nicht CPU: Last 0,6 bei 4 Kernen) und starb am stuendlichen Neustart."""
    zeit = f"{datetime.datetime.utcnow():%Y-%m-%dT%H:%MZ}"
    if not p or p["status"] != "ACTIVE":
        return (h, "nicht-aktiv", zeit), None
    bilder = [(m["id"], (m.get("image") or {}).get("url")) for m in p["media"]["nodes"]
              if m.get("mediaContentType") == "IMAGE" and (m.get("image") or {}).get("url")]
    if not bilder:
        return (h, "ohne-bild", zeit), None
    w0 = lies(bilder[0][1])
    if w0 is None:
        return (h, "unlesbar", zeit), None
    r0 = lies_roh(bilder[0][1])
    m0 = lies_mess(bilder[0][1])
    if m0 is None:                      # 06.12.: MIN-Lesung gescheitert — «nicht lesbar» ist nicht «sauber»
        return (h, "unlesbar", zeit), None
    gefunden = treffer(w0, r0, m0)
    if not gefunden:
        return (h, "sauber", zeit), None
    grund = ",".join(gefunden)
    info = f"Wörter {len(w0)}/{m0['n']} · Lesung: {m0['text'][:160]}"
    ersatz, pos = None, None
    for nr, (mid, u) in enumerate(bilder[1:], start=2):
        w = lies(u)
        if w is None or len(w) >= WORTGRENZE:
            continue
        m = lies_mess(u)                # 06.12.: auch die Wörter der MIN-Lesung zählen — weisse Schrift auf Farbe sieht `lies()` nicht
        if m is None or m["n"] >= WORTGRENZE:
            continue
        if not treffer(w, lies_roh(u), m):
            ersatz, pos = mid, nr
            break
    if ersatz is None:
        return (h, f"KEIN-ERSATZ:{grund}", zeit), (h, p["title"], grund, "KEIN-ERSATZ", info)
    if not SCHARF:
        return None, (h, p["title"], grund, f"DRY: würde Bild {pos} nach vorn holen", info)
    r = gql("mutation($id:ID!,$m:[MoveInput!]!){ productReorderMedia(id:$id, moves:$m){ job{id} mediaUserErrors{message} } }",
            {"id": p["id"], "m": [{"id": ersatz, "newPosition": "0"}]})
    ue = r["data"]["productReorderMedia"]["mediaUserErrors"]
    ist = None
    for _ in range(6):
        time.sleep(2)
        ist = ((gql("query($id:ID!){ product(id:$id){ featuredMedia{id} } }", {"id": p["id"]})
                ["data"]["product"] or {}).get("featuredMedia") or {}).get("id")
        if ist == ersatz:
            break
    ok = (not ue and ist == ersatz)
    z = f"GETAUSCHT:{grund}" if ok else f"FEHLER:{(ue or [{}])[0].get('message', 'rueckgelesen ' + str(ist))}"
    # 06.12.: Rückweg im Ledger (alt->neu): productReorderMedia(id=alt, newPosition 0) stellt den Zustand vor dem Tausch her
    zeile = (h, z, zeit, f"{bilder[0][0]}->{ersatz}") if ok else (h, z, zeit)
    return zeile, (h, p["title"], grund, z, info)


def _suche_handles(q):
    hs, cur = [], None
    while True:
        d = gql("query($c:String,$q:String){ products(first:250, after:$c, query:$q){ pageInfo{hasNextPage endCursor} nodes{handle} } }",
                {"c": cur, "q": q})
        pg = d["data"]["products"]
        hs += [n["handle"] for n in pg["nodes"]]
        if not pg["pageInfo"]["hasNextPage"]:
            return hs
        cur = pg["pageInfo"]["endCursor"]


def _eindeutig(hs):
    seen, out = set(), []
    for h in hs:
        if h not in seen:
            seen.add(h); out.append(h)
    return out


def kandidaten():
    hs = []
    try:
        s = json.load(open(STAND_GOOGLE, encoding="utf-8"))
        hs += s.get("handles", {}).get("Inappropriate image in", []) or s.get("handles", {}).get("Inappropriate image", [])
    except Exception:
        pass
    hs += _suche_handles(SUCHE)
    return _eindeutig(hs)


# 06.12.2026: «alle aktiven Smartwatches, Armbänder und Fitness-Tracker». Reine Armband-SCHMUCKstücke und Uhren ohne Smart-Funktion gehören nicht dazu.
# 07.12.2026 (Prüfer Welle 1): die erste Fassung meldete «alle 239» — falsch. `title:smartwatch` OHNE Platzhalter findet nur Titel mit dem Einzelwort
# (2 statt ~600), und der Tag sort-smartwatches (588) fehlte. Gemessen 07.12.: Tags + Titel mit `*` = 953 Kandidaten (vorher 239).
# TOR (Regel fertig-beweisen: Kandidatenzahl gegen eine unabhängige Zahl): die Liste muss mindestens WEARABLE_SOLL_ANTEIL der Titel-Kollektion
# «smartwatches-wearables» umfassen, sonst Exit 3 — nie «alle» sagen bei einer halben Liste.
SUCHEN_WEARABLE = [
    "status:active AND tag:sort-fitness-tracker-smartbands",
    "status:active AND tag:sort-smartwatches",
    "status:active AND tag:sort-smartwatches-kinder",
    "status:active AND (title:smartwatch* OR title:'smart watch*' OR title:smartband* OR title:'smart armband*' OR "
    "title:'smart ring*' OR title:wearable* OR title:tracker*)",
]
WEARABLE_SAMMLUNG = "smartwatches-wearables"
WEARABLE_SOLL_ANTEIL = 0.8


def wearable_soll():
    """productsCount der unabhängigen Titel-Kollektion; None = nicht lesbar (dann bricht das Tor ab, fail-closed)."""
    try:
        r = gql('query($h:String!){collectionByHandle(handle:$h){productsCount{count}}}', {"h": WEARABLE_SAMMLUNG})
        return int(r["data"]["collectionByHandle"]["productsCount"]["count"])
    except Exception:
        return None


def kandidaten_wearable():
    hs = []
    for q in SUCHEN_WEARABLE:
        hs += _suche_handles(q)
    hs = _eindeutig(hs)
    soll = wearable_soll()
    print(f"Wearable-Kandidaten: {len(hs)} · Sollzahl aus Kollektion {WEARABLE_SAMMLUNG}: {soll}", flush=True)
    if soll is None or len(hs) < WEARABLE_SOLL_ANTEIL * soll:
        print(f"⛔ Kandidatenliste unvollständig ({len(hs)} von {soll}) — Abbruch, nichts geprüft (Exit 3)", flush=True)
        sys.exit(3)
    return hs


def ledger_schreiben_erlaubt(handles, scharf):
    """Eine DRY-Probe auf ausdrücklich genannte Handles (HEIL_HANDLES) merkt sich nichts: sie würde sonst die GETAUSCHT-Zeile (Rückweg alt->neu)
    eines schon getauschten Handles mit «sauber» überlagern — so geschehen bei der Nachprobe am 07.12.2026 (12 Doppelzeilen, von Hand bereinigt)."""
    return bool(scharf) or not handles


def main():
    if not TOK:
        print("kein Shop-Token → No-op"); return
    erledigt = set()
    if os.path.exists(LEDGER) and not HANDLES:        # HEIL_HANDLES = ausdrücklicher Auftrag: kein Ledger-Skip
        erledigt = {l.split("\t")[0] for l in open(LEDGER, encoding="utf-8") if l.strip()}
    quelle = _eindeutig(HANDLES) if HANDLES else (kandidaten_wearable() if _WEAR else kandidaten())
    hs = [h for h in quelle if h not in erledigt][:CAP]
    print(f"Kandidaten offen: {len(hs)} (bereits geprüft {len(erledigt)})", flush=True)
    befunde = []
    for i in range(0, len(hs), 10):
        teil = hs[i:i + 10]
        q = "{" + " ".join(f'p{j}: productByHandle(handle:{json.dumps(h)}){{ id handle title status '
                           f'media(first:10){{ nodes{{ id mediaContentType ... on MediaImage {{ image{{url}} }} }} }} }}'
                           for j, h in enumerate(teil)) + "}"
        d = gql(q)["data"]
        with ThreadPoolExecutor(max_workers=ARBEITER) as pool:
            ergebnisse = list(pool.map(lambda jh: pruefe(jh[1], d.get(f"p{jh[0]}")), enumerate(teil)))
        befunde += [befund for _, befund in ergebnisse if befund]
        if ledger_schreiben_erlaubt(HANDLES, SCHARF):
            with open(LEDGER, "a", encoding="utf-8") as lf:
                for zeile, _ in ergebnisse:
                    if zeile:
                        lf.write("\t".join(zeile) + "\n")
        print(f"… {min(i + 10, len(hs))}/{len(hs)} · Befunde {len(befunde)}", flush=True)
    alle = [l.rstrip("\n").split("\t") for l in open(LEDGER, encoding="utf-8")] if os.path.exists(LEDGER) else []
    labels = {}
    for _, _, g, _, _ in befunde:
        for x in g.split(","):
            labels[x] = labels.get(x, 0) + 1
    with open(BERICHT, "w", encoding="utf-8") as f:
        f.write(f"# {'Mess-/Gesundheitsversprechen auf Wearable-Hauptbildern' if _WEAR else 'Hauptbilder mit Krankheits-/Heilversprechen'}"
                f" — Stand {datetime.datetime.utcnow():%Y-%m-%d %H:%M} UTC\n\n")
        f.write(f"Geprüft (Ledger): {len(alle)} · getauscht: {sum(1 for a in alle if a[1].startswith('GETAUSCHT'))} · "
                f"ohne sauberes Ersatzbild: {sum(1 for a in alle if a[1].startswith('KEIN-ERSATZ'))} · "
                f"belassen (von Hand gesichtet): {sum(1 for a in alle if a[1].startswith('BELASSEN'))} · unlesbar: {sum(1 for a in alle if a[1]=='unlesbar')}\n\n")
        f.write(f"Dieser Lauf: {len(hs)} geprüft · {len(befunde)} Befunde · {'SCHARF' if SCHARF else 'DRY (nichts geschrieben)'}"
                f" · Treffer je Wort: {json.dumps(labels, ensure_ascii=False, sort_keys=True)}\n\n")
        f.write("## Befunde dieses Laufs\n\n" + "\n".join(f"- {h} · {t} · Wörter: {g} → {z} · {info}" for h, t, g, z, info in befunde) + "\n\n")
        f.write("## Ohne sauberes Ersatzbild (Sitzung sichtet die Galerie am Kontaktbogen: Bild von Hand wählen — Muster "
                "dropship/bild-heilversprechen-wearable-0712/manuell_tausch.py — oder Werbekanäle sperren; kein Draft)\n\n" +
                "\n".join(f"- {a[0]} · {a[1]}" for a in alle if a[1].startswith("KEIN-ERSATZ")) + "\n")
    print(f"FERTIG: {len(hs)} geprüft · Befunde {len(befunde)} · {'SCHARF' if SCHARF else 'DRY'} · Wörter {json.dumps(labels, ensure_ascii=False, sort_keys=True)} · {bilanz()}")


if __name__ == "__main__":
    main()
