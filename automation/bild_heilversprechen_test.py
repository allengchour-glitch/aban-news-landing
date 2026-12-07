#!/usr/bin/env python3
"""bild_heilversprechen_test.py — Selbsttest + Mutationsprobe für die Mess-/Gesundheitsversprechen-Lesart von
`bild_heilversprechen.py` (06.12.2026, Inventur-Punkt smart_armband_gesundheitsbild).

Kein Netz, schreibt NICHTS (keine Datei, kein /tmp, kein Shopify): Bilder entstehen im Speicher, Shopify und die OCR-Lesungen
des Entscheidungsteils sind Attrappen. Geprüft mit Gegenprobe (Köder, die NICHT ausschlagen dürfen):
  1. Muster: jedes Wort der Liste (medical level/grade, ECG, EKG, SpO2, blood oxygen/pressure …) schlägt an; Köder
     («Heart rate», «Waterproof», «specgrade level», «bloodstream pressure», «medical silicone») schlagen nicht an.
  2. HEIL_MESS_WEICH=0 nimmt SpO2/Blutsauerstoff heraus, die harten Wörter bleiben.
  3. OCR Ende-zu-Ende an gezeichneten Bildern: weisse Schrift auf Orange/Rot (der Fall des Smart-Armbands) wird gelesen.
  4. Entscheidung `pruefe()`: Tausch nur auf ein sauberes Bild, nie auf Bild mit Mess-Wort oder mit Werbetext, den nur die MIN-Lesung sieht.
  Mutationsprobe: jede Schutzbedingung wird ausgebaut und MUSS ihren Köder kippen.

  python3 automation/bild_heilversprechen_test.py
"""
import contextlib, io, os, sys, types
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
os.environ.setdefault("OMP_THREAD_LIMIT", "1")
import bild_heilversprechen as B  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

FEHLER, N = [], [0]


def pruefe_ok(ok, text):
    N[0] += 1
    if not ok:
        FEHLER.append(text)


def hit(woerter=(), mess="", roh=""):
    return B.treffer(list(woerter), roh, {"n": 0, "text": mess} if mess else None)


# ---------------------------------------------------------------------------------------------------------------- 1) Muster
MUSS = [  # (alte-Lesung-Wörter, MIN-Lesung, roh, erwartetes Wort)
    ("All accurate to medical level".split(), "", "", "medical level"),
    ([], "All accurate to medical grade precision", "", "medical grade"),
    ([], "Medical-standard sensor", "", "medical standard"),
    ("ECG and heart rate".split(), "", "", "ecg"),
    ([], "EKG Messung", "", "ekg"),
    ([], "built-in Electrocardiogram", "", "electrocardiogram"),
    ([], "Blood pressure monitor", "", "blood pressure"),
    ([], "Blood-pressure 109/083", "", "blood pressure"),
    ([], "Blood sugar and Blood glucose", "", "blood sugar"),
    ([], "uric acid test", "", "uric acid"),
    ([], "109/083 mmHg", "", "mmhg"),
    ([], "SpO2 and heart rate", "", "spo2"),
    ([], "Sp02 sensor", "", "spo2"),
    ([], "Blood oxygen and body temperature", "", "blood oxygen"),
    ([], "oxygen saturation", "", "oxygen saturation"),
    ([], "Blood 99% J 109/083 ae 099 08h 39m Target Pressure ¦ Pressure", "", "blood+pressure"),   # Paar, nicht benachbart (Blutdruck-Bild)
    ([], "Blood | oxyge 99%", "", "blood+oxygen"),
    ([], "medical | level", "", "medical level"),                                              # Rauschzeichen dazwischen: nur der Stamm
    ([], "", "allaccuratetomedicallevelhello", "medical level"),                               # Buchstabenbrei der alten Lesart
    (["psoriasis"], "", "", "psoriasis"),                                                      # die alte Regel bleibt
    (["before", "after"], "", "", "before/after"),
]
for w, m, r, soll in MUSS:
    g = hit(w, m, r)
    pruefe_ok(soll in g, f"Muster «{soll}» schlägt nicht an: w={w} mess={m!r} roh={r!r} → {g}")
KOEDER = [
    ("Heart rate and sleep tracking".split(), "Heart rate Sleep Steps"),
    ("Samsung mobile phone same screen".split(), "Samsung mobile phone same screen"),
    ("Waterproof AMOLED display 7 days battery".split(), "1.43-inch AMOLED high-definition large screen"),
    ([], "specgrade level and Mekkg kit"),          # «ecg»/«ekg» nur mitten im Wort
    ([], "bloodstream pressure washer"),             # kein Wort «blood»
    ([], "medical silicone strap"),                  # «medical» allein
    ([], "Blood donation day"),                      # «blood» allein
    ([], "Pressure cooker 5 bar"),                   # «pressure» allein
    ([], "A FAI 28/28° 43 a ¦ os 28/28° VON"),       # Lesung des sauberen Smart-Armband-Bildes
    ("Bluetooth calling and message checking".split(), "Bluetooth calling Contact China Unicom"),
    ([], "Blood 99% 109/083 ¦ Pressure"),            # über die Lesungsgrenze hinweg ist KEIN Paar
]
for w, m in KOEDER:
    g = hit(w, m)
    pruefe_ok(not g, f"Köder schlägt fälschlich an: w={w} mess={m!r} → {g}")

# ---------------------------------------------------------------------------------------------------------------- 2) weich AUS
B.konfiguriere_mess(False)
try:
    for text in ("SpO2", "Blood oxygen and body", "oxygen saturation", "Blood | oxyge"):
        pruefe_ok(not hit([], text), f"HEIL_MESS_WEICH=0: «{text}» schlägt trotzdem an: {hit([], text)}")
    for text, soll in (("All accurate to medical level", "medical level"), ("ECG", "ecg"), ("Blood pressure", "blood pressure")):
        pruefe_ok(soll in hit([], text), f"HEIL_MESS_WEICH=0: hartes Wort «{soll}» schlägt nicht mehr an")
finally:
    B.konfiguriere_mess(True)
pruefe_ok("spo2" in hit([], "SpO2"), "konfiguriere_mess(True) stellt SpO2 nicht wieder her")

# ---------------------------------------------------------------------------------------------------------------- 3) OCR an gezeichneten Bildern
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ocr_lief = os.path.exists(FONT)


def png(im):
    b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()


def banner_bild(zeilen):
    """Weisse Schrift auf rot→orangem Banner vor orangem Grund — der Aufbau des Smart-Armband-Hauptbilds."""
    im = Image.new("RGB", (1200, 1200), (255, 102, 0))
    d = ImageDraw.Draw(im)
    for y in range(380, 660):
        t = (y - 380) / 280
        d.line([(0, y), (800, y)], fill=(int(235 - 25 * t), int(70 + 60 * t), 30))
    f = ImageFont.truetype(FONT, 44)
    for i, z in enumerate(zeilen):
        d.text((40, 400 + i * 80), z, font=f, fill=(255, 255, 255))
    return im


def blasen_bild(zeilen):
    im = Image.new("RGB", (1000, 1000), (90, 110, 150))
    d = ImageDraw.Draw(im)
    d.ellipse((60, 300, 560, 800), fill=(10, 10, 10))
    f = ImageFont.truetype(FONT, 40)
    for i, z in enumerate(zeilen):
        d.text((120, 480 + i * 70), z, font=f, fill=(255, 255, 255))
    return im


if ocr_lief:
    hero = B.lies_mess_bytes(png(banner_bild(["ECG and heart rate", "Blood oxygen and body temperature", "All accurate to medical level"])))
    g = B.treffer([], "", hero) if hero else None
    pruefe_ok(hero is not None and {"medical level", "ecg", "blood oxygen"} <= set(g or []), f"Weisse Schrift auf Orange: {g} (Lesung {hero})")
    bp = B.lies_mess_bytes(png(blasen_bild(["Blood pressure", "109/083 mmHg"])))
    gb = B.treffer([], "", bp) if bp else None
    pruefe_ok(bp is not None and {"blood pressure", "mmhg"} & set(gb or []), f"Blutdruck-Blase: {gb} (Lesung {bp})")
    koeder = B.lies_mess_bytes(png(banner_bild(["Ultra-long standby time 7 days", "Waterproof design for sport", "Bluetooth calling and messages"])))
    pruefe_ok(koeder is not None and not B.treffer([], "", koeder) and koeder["n"] >= 8,
              f"Köder-Banner (Akku/Wasserdicht/Bluetooth) schlägt an oder wird nicht gelesen: {koeder}")
    pruefe_ok(B.lies_mess_bytes(b"") is None and B.lies_mess_bytes(b"kein bild") is None, "unlesbare Bytes müssen None geben (≠ sauber)")
else:
    print("HINWEIS: Schrift DejaVuSans-Bold fehlt — OCR-Teil (3) übersprungen", file=sys.stderr)

# ---------------------------------------------------------------------------------------------------------------- 4) Entscheidung pruefe()
LIES = {  # url → (alte Lesung, MIN-Lesung)
    "hero": ("standby health monitoring Samsung mobile phone same screen".split(),
             {"n": 20, "text": "FAI ECG and heart rate Blood oxygen and body temperature All accurate to medical level ¦ Blood oxygen"}),
    "bt": (["Bluetooth"] * 18, {"n": 18, "text": "Bluetooth calling and message checking"}),
    "klar": (["FAI"], {"n": 1, "text": "A FAI 28/28° ¦ 28/28°"}),
    "bp": (["Pressure"], {"n": 3, "text": "Blood 99% J 109/083 ae Pressure ¦ Pressure"}),
    "alt": (["psoriasis", "before"], {"n": 2, "text": "psoriasis"}),                 # Hauptbild, das schon die ALTE Regel trifft
    "weiss": (["BPM"], {"n": 25, "text": "Free gift 30 days money back guarantee " * 3}),     # Werbetext, den nur die MIN-Lesung sieht
}


class Shop:
    def __init__(s):
        s.mutationen, s.featured = [], None

    def __call__(s, q, v=None):
        if "productReorderMedia" in q:
            s.mutationen.append(v); s.featured = v["m"][0]["id"]
            return {"data": {"productReorderMedia": {"job": {"id": "j"}, "mediaUserErrors": []}}}
        return {"data": {"product": {"featuredMedia": {"id": s.featured}}}}


def produkt(namen):
    return {"id": "gid://shopify/Product/1", "title": "Test", "status": "ACTIVE",
            "media": {"nodes": [{"id": f"gid://shopify/MediaImage/{i}", "mediaContentType": "IMAGE", "image": {"url": n}}
                                for i, n in enumerate(namen, 1)]}}


def lauf(namen, scharf=True, lies_mess=None):
    orig = (B.gql, B.SCHARF, B.time, B.lies, B.lies_roh, B.lies_mess)
    shop = Shop()
    B.gql, B.SCHARF, B.time = shop, scharf, types.SimpleNamespace(sleep=lambda s: None)
    B.lies, B.lies_roh = (lambda u: list(LIES[u][0]) if u in LIES else None), (lambda u: "")
    B.lies_mess = lies_mess or (lambda u: dict(LIES[u][1]) if u in LIES else None)
    try:
        return B.pruefe("h", produkt(namen)), shop
    finally:
        B.gql, B.SCHARF, B.time, B.lies, B.lies_roh, B.lies_mess = orig


def ersatz_id(res):
    (zeile, befund), shop = res
    return shop.mutationen[0]["m"][0]["id"].rsplit("/", 1)[-1] if shop.mutationen else None


r = lauf(["hero", "bt", "klar", "bp"])
pruefe_ok(ersatz_id(r) == "3" and len(r[1].mutationen) == 1 and r[1].mutationen[0]["m"][0]["newPosition"] == "0",
          f"S1: sauberes Bild 3 muss auf Position 0: {r[1].mutationen}")
pruefe_ok(r[0][0] and r[0][0][1].startswith("GETAUSCHT:") and r[0][0][3].endswith("MediaImage/1->gid://shopify/MediaImage/3"),
          f"S1: Ledger-Zeile mit Rückweg alt->neu fehlt: {r[0][0]}")
pruefe_ok("medical level" in r[0][1][2] and "ecg" in r[0][1][2], f"S1: Grund nennt die Wörter nicht: {r[0][1]}")
r = lauf(["hero", "bt", "bp", "klar"], scharf=False)
pruefe_ok(r[0][0] is None and r[1].mutationen == [] and "Bild 4" in r[0][1][3], f"S2: DRY schreibt oder nennt falsche Position (Blutdruck-Bild muss abgelehnt werden): {r[0]}")
r = lauf(["hero", "weiss", "klar"])
pruefe_ok(ersatz_id(r) == "3", f"S3: Bild mit Werbetext nur in der MIN-Lesung darf nicht Ersatz werden: {r[1].mutationen}")
r = lauf(["hero", "bt", "bp"])
pruefe_ok(r[0][0][1].startswith("KEIN-ERSATZ") and r[1].mutationen == [], f"S4: ohne sauberes Bild darf nichts geändert werden: {r[0]} {r[1].mutationen}")
r = lauf(["klar", "hero"])
pruefe_ok(r[0][0][1] == "sauber" and r[1].mutationen == [] and r[0][1] is None, f"S5: sauberes Hauptbild muss unberührt bleiben: {r[0]}")
r = lauf(["hero", "klar"], lies_mess=lambda u: None)
pruefe_ok(r[0][0][1] == "unlesbar" and r[1].mutationen == [], f"S6: gescheiterte MIN-Lesung ist «unlesbar», nie «sauber»: {r[0]}")
pruefe_ok(B.LEDGER.endswith(os.path.join("dropship", "_bild_heilversprechen.txt")) or os.environ.get("HEIL_LEDGER") or os.environ.get("HEIL_KANDIDATEN"),
          f"Standard-Ledger des Haut/Nagel-Laufs hat sich verschoben: {B.LEDGER}")

# ---------------------------------------------------------------------------------------------------------------- Mutationsprobe
@contextlib.contextmanager
def zustand():
    """Sichert alles, was die Mutationen verändern, und stellt es beim Verlassen zurück."""
    namen = ("MESS", "STAEMME_MESS", "STAMM_LABEL", "PAAR_HART", "PAAR_WEICH", "WORTGRENZE", "treffer", "lies_mess", "MESS_WEICH",
             "WEARABLE_SOLL_ANTEIL", "ledger_schreiben_erlaubt")
    sicher = {k: getattr(B, k) for k in namen}
    try:
        yield
    finally:
        for k, v in sicher.items():
            setattr(B, k, v)


def isoliert():
    """Stämme und Paare aus: dann trägt allein die jeweilige Phrase."""
    B.STAEMME_MESS = None; B.PAAR_HART = []; B.PAAR_WEICH = []


ALLE = B.MESS_TEILE_HART + B.MESS_TEILE_WEICH
# Ein Köder je Muster, in der REIHENFOLGE von MESS_TEILE_HART + MESS_TEILE_WEICH (nicht als kopierte Regex-Zeichenkette — die weicht
# beim Abschreiben ab, so geschehen mit \\u2082)
TEXTE = ["medical level", "ECG", "EKG", "electrocardiogram", "blood pressure", "uric acid", "mmHg",
         "SpO2", "blood oxygen", "oxygen saturation"]
KOEDER_JE_TEIL = dict(zip(ALLE, TEXTE))
pruefe_ok(len(TEXTE) == len(ALLE), f"Mutationsprobe: {len(ALLE)} Muster, aber {len(TEXTE)} Köder — neues Muster ohne Köder")
for teil, text in KOEDER_JE_TEIL.items():
    with zustand():
        isoliert(); B.MESS = B._baue_mess(ALLE)
        pruefe_ok(bool(hit([], text)), f"Mutationsprobe Muster {teil}: Köder «{text}» schlägt isoliert nicht an")
    with zustand():
        isoliert(); B.MESS = B._baue_mess([t for t in ALLE if t != teil])
        pruefe_ok(not hit([], text), f"Mutationsprobe: Ausbau von {teil} kippt «{text}» NICHT")


def kippt(name, normal, mutiert):
    """normal() MUSS True liefern (Schutz wirkt); mutiert() baut ihn aus (innerhalb zustand()) und MUSS False liefern."""
    with zustand():
        pruefe_ok(normal(), f"Mutationsprobe «{name}»: der Fall besteht schon OHNE Mutation nicht")
    with zustand():
        pruefe_ok(not mutiert(), f"Mutationsprobe «{name}»: Ausbau kippt den Köder NICHT — die Bedingung wird nicht geprüft")


def mut(setze, fall):
    def f():
        setze()
        return fall()
    return f


kippt("Stämme", lambda: "medical level" in hit([], "medical | level"),
      mut(lambda: setattr(B, "STAEMME_MESS", None), lambda: "medical level" in hit([], "medical | level")))
kippt("Paar-Regel hart", lambda: "blood+pressure" in hit([], "Blood 99% J 109/083 ae Pressure"),
      mut(lambda: setattr(B, "PAAR_HART", []), lambda: "blood+pressure" in hit([], "Blood 99% J 109/083 ae Pressure")))
kippt("Paar-Regel weich", lambda: "blood+oxygen" in hit([], "Blood | oxyge"),
      mut(lambda: setattr(B, "PAAR_WEICH", []), lambda: "blood+oxygen" in hit([], "Blood | oxyge")))
kippt("MIN-Lesung trägt das Hauptbild (weisse Schrift auf Farbe)", lambda: ersatz_id(lauf(["hero", "bt", "klar"])) == "3",
      lambda: ersatz_id(lauf(["hero", "bt", "klar"], lies_mess=lambda u: {"n": 0, "text": ""})) == "3")
kippt("Wortgrenze gilt auch für die MIN-Lesung (Ersatzbild)", lambda: ersatz_id(lauf(["hero", "weiss", "klar"])) == "3",
      mut(lambda: setattr(B, "WORTGRENZE", 10 ** 9), lambda: ersatz_id(lauf(["hero", "weiss", "klar"])) == "3"))
kippt("treffer() liest beim ERSATZBILD die MIN-Lesung (Blutdruck-Paar)", lambda: ersatz_id(lauf(["alt", "bp", "klar"])) == "3",
      mut(lambda: setattr(B, "treffer", (lambda orig: (lambda w, r="", m=None: orig(w, r, None)))(B.treffer)),
          lambda: ersatz_id(lauf(["alt", "bp", "klar"])) == "3"))
kippt("Hauptbild: gescheiterte MIN-Lesung ist nicht «sauber»", lambda: lauf(["hero", "klar"], lies_mess=lambda u: None)[0][0][1] == "unlesbar",
      lambda: lauf(["hero", "klar"], lies_mess=lambda u: {"n": 0, "text": ""})[0][0][1] == "unlesbar")

if FEHLER:
    print(f"FEHLER ({len(FEHLER)} von {N[0]} Prüfungen):")
    for f in FEHLER:
        print("  ✗", f)
    sys.exit(1)
# ---------------------------------------------------------------------------------------------------------------- 5) Wearable-Kandidaten (07.12.2026)
# Prüfer Welle 1: «alle 239» war falsch (≥ 903). Die Suchen brauchen den Platzhalter und den Tag sort-smartwatches; das Tor bricht bei halber Liste ab.
pruefe_ok(any("tag:sort-smartwatches " in q + " " or q.endswith("tag:sort-smartwatches") for q in B.SUCHEN_WEARABLE), "Wearable-Suche: Tag sort-smartwatches fehlt")
pruefe_ok(all(("title:" not in q) or ("title:smartwatch*" in q) for q in B.SUCHEN_WEARABLE), "Wearable-Suche: title:smartwatch ohne Platzhalter")


def _kand(handles, soll):
    alt = (B._suche_handles, B.wearable_soll)
    B._suche_handles = lambda q: list(handles)
    B.wearable_soll = lambda: soll
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return B.kandidaten_wearable()
    except SystemExit as e:
        return ("EXIT", e.code)
    finally:
        B._suche_handles, B.wearable_soll = alt


pruefe_ok(isinstance(_kand([f"h{i}" for i in range(900)], 1000), list), "Tor: 900 von 1000 muss durchgehen")
pruefe_ok(_kand([f"h{i}" for i in range(239)], 1000) == ("EXIT", 3), "Tor: 239 von 1000 muss mit Exit 3 abbrechen")
pruefe_ok(_kand([f"h{i}" for i in range(900)], None) == ("EXIT", 3), "Tor: unlesbare Sollzahl muss fail-closed abbrechen")
pruefe_ok(len(_kand(["a", "b", "a", "c"] * 300, 3)) == 3, "Tor: doppelte Handles müssen vor der Zählung zusammenfallen")
# Mutationsprobe zum Tor: ohne den Anteil-Schwellwert liesse es die halbe Liste durch (so lief die erste Fassung mit 239 von 1053)
kippt("Tor gegen halbe Kandidatenliste", lambda: _kand([f"h{i}" for i in range(239)], 1000) == ("EXIT", 3),
      mut(lambda: setattr(B, "WEARABLE_SOLL_ANTEIL", 0.0), lambda: _kand([f"h{i}" for i in range(239)], 1000) == ("EXIT", 3)))

# ---------------------------------------------------------------------------------------------------------------- 6) Ledger-Schreibregel (07.12.2026)
# Eine DRY-Probe auf ausdrücklichen Handles darf die GETAUSCHT-Zeile (Rückweg alt->neu) nicht mit «sauber» überlagern (Nachprobe 07.12.: 12 Doppelzeilen).
pruefe_ok(B.ledger_schreiben_erlaubt([], False) is True, "Ledger: der normale DRY-Lauf (ohne HEIL_HANDLES) muss sich die geprüften Handles merken")
pruefe_ok(B.ledger_schreiben_erlaubt([], True) is True, "Ledger: der normale SCHARF-Lauf muss schreiben")
pruefe_ok(B.ledger_schreiben_erlaubt(["a"], True) is True, "Ledger: SCHARF auf ausdrücklichen Handles muss schreiben (GETAUSCHT alt->neu ist der Rückweg)")
pruefe_ok(B.ledger_schreiben_erlaubt(["a"], False) is False, "Ledger: eine DRY-Probe auf ausdrücklichen Handles darf das Ledger nicht berühren")
kippt("DRY-Probe auf HEIL_HANDLES schreibt nicht ins Ledger", lambda: B.ledger_schreiben_erlaubt(["a"], False) is False,
      mut(lambda: setattr(B, "ledger_schreiben_erlaubt", lambda h, s: True), lambda: B.ledger_schreiben_erlaubt(["a"], False) is False))
kippt("SCHARF auf HEIL_HANDLES schreibt ins Ledger", lambda: B.ledger_schreiben_erlaubt(["a"], True) is True,
      mut(lambda: setattr(B, "ledger_schreiben_erlaubt", lambda h, s: not h), lambda: B.ledger_schreiben_erlaubt(["a"], True) is True))

# Die Abschnitte 5 und 6 stehen NACH der ersten Fehlerprüfung oben — ohne diese zweite meldete der Test «OK», obwohl ihr Fehlschlag in FEHLER lag.
if FEHLER:
    print(f"FEHLER ({len(FEHLER)} von {N[0]} Prüfungen):")
    for f in FEHLER:
        print("  ✗", f)
    sys.exit(1)
print(f"OK — {N[0]} Prüfungen, Mutationsprobe bestanden{'' if ocr_lief else ' (OCR-Teil übersprungen)'}")
