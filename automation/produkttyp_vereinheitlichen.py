#!/usr/bin/env python3
"""produkttyp_vereinheitlichen.py — entdoppelt den Produkttyp, damit die Filter-Facette «Produkttyp» lesbar wird.

GEMESSEN 02.10.2026 (Betreiber «feinkategorie filter verbessern?»): 151 verschiedene Produkttypen bei 49'928 aktiven
Produkten. Die Facette auf /collections/gadgets zeigte 23 Werte, darunter «Gadget» UND «Gadgets», «Küche» UND «Küche &
Haushalt», «Gaming» UND «Gaming-Zubehör»; auf /collections/beauty-pflege «Beauty Tools», «Beauty-Tool», «Beauty-Tools»
und «Nageldesign» neben «Nägel & Maniküre». Eine Kundin sieht drei Häkchen für dieselbe Sache.

REGEL
  - Nur eindeutige Dubletten und Einzelstücke werden auf einen bestehenden Haupttyp gelegt (Tabelle KARTE).
  - Gemischte Sammeltypen («Haushalt & Wohnen», «Kinder») bleiben — ein geratener Typ ist schlimmer.
  - 04.10.2026 (Betreiber «kategorien und fein filter verbessern»): «Trend-Gadget» (808) und «Trend-Produkt» (291) sagen
    im Filter nichts. Sie werden NICHT geraten, sondern aus der Shopify-Produktkategorie abgeleitet (Taxonomie, für den
    Google-Kanal von zwei Modellen übereinstimmend gesetzt) — Tabelle TAX, längstes Präfix gewinnt; Kleidung/Schuhe nur mit
    Geschlechtswort im Titel, sonst bleibt der Typ. Gleiche Sperre wie oben.
  - SPERRE Kollektionsregeln: 17 Smart-Kollektionen hängen an TYPE-Bedingungen (live gelesen). Eine Abbildung alt→neu
    wird verweigert, wenn ein Produkt dadurch aus einer Kollektion fiele (ODER-Liste kennt alt, aber nicht neu;
    UND-Anker = alt; NOT_EQUALS = neu). Hinzukommen ist erlaubt.
  - Editor/POD ist heilig: Produkte mit Tag pod/printful/selbst-gestalten/editor werden nie angefasst.
  - Täglich im Aufseher (Importer erzeugen die Dubletten neu). DRY (Standard) zählt; SCHARF=1 schreibt + liest zurück.
  Ledger dropship/_produkttyp_ledger.tsv (datum, id, alt, neu, zeit, lauf) — Rückweg: --zurueck LAUF=<kennung> (SCHARF=1).
  05.10.2026 (Prüfer «kategorie», Plan 9): `--zurueck` las ALLE 3'900 Zeilen (02.10. + 04.10. + 152 Aroma-Zeilen im
  Fremdformat gid/alt/neu/grund/titel — dort wäre «Beauty-Tools» als Produkt-ID in die Mutation gegangen). Jetzt: jede Zeile
  trägt ISO-Zeit + Laufkennung (LAUF=… oder Startminute), der Rückweg verlangt LAUF=<kennung> und überspringt Zeilen, deren
  zweites Feld keine Produkt-ID ist. NOT_EQUALS-Sperre nur, wenn das Produkt wirklich in der Kollektion steht (inCollection).
"""
import datetime as dt, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from seo_autopilot import gql

REPO = os.path.dirname(HIER)
LEDGER = os.path.join(REPO, "dropship", "_produkttyp_ledger.tsv")
SCHARF = os.environ.get("SCHARF") == "1"
LAUF = os.environ.get("LAUF") or f"{dt.datetime.utcnow():%Y-%m-%dT%H%M}"
POD = re.compile(r"\bpod\b|printful|selbst-gestalten|editor", re.I)

KARTE = {
    "Gadgets": "Gadget",
    "Beauty Tools": "Beauty-Tools", "Beauty-Tool": "Beauty-Tools",
    "Nägel & Maniküre": "Nageldesign",
    "Gaming": "Gaming-Zubehör",
    "Küche": "Küche & Bar", "Küche & Haushalt": "Küche & Bar", "Küchenhelfer": "Küche & Bar", "Grill-Zubehör": "Küche & Bar",
    "Wohnen": "Wohnen & Deko", "Wohnen & Dekoration": "Wohnen & Deko", "Deko": "Wohnen & Deko",
    "Home & Living": "Wohnen & Deko", "Schlafen & Wohnen": "Wohnen & Deko",
    "Aufbewahrung & Ordnung": "Aufbewahrung & Organizer",
    "Damen-Mode": "Damenmode", "Kleid": "Damenmode", "Damen-Kleid": "Damenmode", "Tops & Blusen": "Damenmode",
    "Damen-Set": "Damenmode", "Damen-Bluse": "Damenmode", "Damen-Hose": "Damenmode", "Damen-Blazer": "Damenmode",
    "Damen-Jumpsuit": "Damenmode", "Damen-Top": "Damenmode", "Bluse": "Damenmode", "Rock": "Damenmode",
    "Herren-Mode": "Herrenmode", "Herren-Set": "Herrenmode", "Hemd": "Herrenmode", "Polo": "Herrenmode",
    "Pumps": "Damenschuhe", "Ballerina": "Damenschuhe", "Sandalette": "Damenschuhe",
    "Tasche": "Taschen", "Taschen & Reise": "Taschen", "Taschen & Accessoires": "Taschen",
    "Sonnenbrille": "Sonnenbrillen",
    "Hut": "Hüte & Caps", "Mütze": "Hüte & Caps",
    "Haustier": "Haustierbedarf", "Haustier & Sommer": "Haustierbedarf",
    "Wellness": "Wellness & Spa", "Bad & Wellness": "Wellness & Spa",
    "Garten & Beleuchtung": "Garten & Pflanzen", "Gartenwerkzeug": "Garten & Pflanzen",
    "Trinkflasche": "Trinkflaschen",
    "Geschenkbundle": "Geschenkset",
    "Audio": "Elektronik",
}

SAMMEL = ("Trend-Gadget", "Trend-Produkt")
# 10.10.2026 («weiter»): Kleidung/Schuhe mit FREMDEM Warentyp — gemessen 49 aktive mit Kategorie «Clothing», aber Typ
# «Haustierbedarf» (Damenpullover mit Katzenmotiv), «Partydeko & Ballone» (Weihnachts-Sweatshirt), «Spass-Elektronik»
# (Dessous-Set, Kinder-Pyjama), «Basteln & DIY» (Yoga-Hose, Cardigan), «Werkzeug & Heimwerken» (Jeansjacke),
# «Beauty-Tools» (Kinder-Socken) … Folge: falsche Filter-Facetten (die neue Kollektion «Weihnachtspullover» zeigte
# «Haustierbedarf») und Ware in typbasierten Menü-Kollektionen am falschen Ort. Nur bei Shopify-Kategorie aa-1/aa-8
# (Kleidung/Schuhe) und nur für Typen ohne Kleidungsbezug; Ziel über aus_kategorie() (VORRANG Tierwort → Haustierbedarf
# bleibt), dieselbe Kollektions-Sperre. Kostüme bewusst NICHT (Google-Kanal-Ausschluss hängt am Kostüm-Urteil).
FREMD = ("Haustierbedarf", "Spielzeug & Spiele", "Basteln & DIY", "Spass-Elektronik", "Wohnen & Deko",
         "Werkzeug & Heimwerken", "Partydeko & Ballone", "Beauty-Tools", "Aufbewahrung & Organizer", "Taschen",
         "Elektronik", "Küche & Bar", "Gadget", "Haushalt & Wohnen")
FREMD_KAT = ("aa-1", "aa-8")
# Titel sagt, dass der alte Typ stimmt und die KATEGORIE falsch ist (Trockenlauf 10.10.: «Denim-Tasche», «Henkeltasche»,
# «Coral Fleece Küchenmatte», «Schuh-Unterstuetzung» stehen unter Clothing/Shoes) → bleibt. «Weste mit Taschen» (Plural) zählt nicht.
FREMD_BLEIBT = re.compile(r"\w*tasche\b|\w*matte\b|teppich|unterst(ü|ue)tzung|einlage|sohle|kissen|\bdecke\b", re.I)

# 13.10.2026 (Messrunde Punkt 4): Forturas Gruppe «Kostüme» ist ein Sammeltopf. Der Importer sortiert seit 03.09. Spielzeug
# und Süsswaren aus (forturaType), ältere Importe tragen aber noch «Kostüme & Verkleidung». GEMESSEN 13.10.: 43 Bruder-Modelle
# (Tag `bruder`, Google-Kategorie stimmt schon: Toy Trucks …), 10× Toilettenpapier, 12 Fan-Caps, 5 Autoflaggen-«Radsocken»,
# American Football / Wurfball, 1 HARIBO. Folge: Im Filter «Produkttyp» steht ein Traktor unter «Kostüme & Verkleidung».
# Bewusst eng: nur eindeutige Warenwörter; Kostüm-Zubehör (Gehstock Totenkopf, Umhang, Perücke …) bleibt Kostüm.
# Titel mit Kostümwort (google_sperrliste.ist_kostuem oder «kostüm») werden NIE umgelegt.
KOSTUEM_TYP = "Kostüme & Verkleidung"
KOSTUEM_FREMD = [
    (lambda t, tags: "bruder" in tags, "Spielzeug & Spiele"),
    (lambda t, tags: re.search(r"toilettenpapier|\bwc[- ]?papier", t, re.I), "Haushalt & Wohnen"),
    (lambda t, tags: re.search(r"\b(flag-?)?caps?\b|baseballcaps?\b", t, re.I), "Hüte & Caps"),
    (lambda t, tags: re.search(r"radsocken", t, re.I), "Auto-Zubehör"),
    (lambda t, tags: re.search(r"american football(?!\s*helm)|\bwurfball", t, re.I), "Sport & Outdoor"),   # Helm = Kostüm-Helm
    (lambda t, tags: re.search(r"haribo|trolli|gummib(ä|a)r|fruchtgummi|lakritz", t, re.I), "Süsswaren & Esswaren"),
]
KOSTUEM_FREMD_KANARIEN = [   # (Titel, Tags, erwarteter neuer Typ oder None)
    ("Claas Disco 8550 C Plus Dreifach-Mähwerk", ["bruder"], "Spielzeug & Spiele"),
    ("Toilettenpapier 6 Rollen fuchsia", [], "Haushalt & Wohnen"),
    ("WC Papier rosa 4 Rollen Red Label 3 lagig", [], "Haushalt & Wohnen"),
    ("Cap Serbien", ["fanartikel"], "Hüte & Caps"), ("Baseballcaps Portugal", [], "Hüte & Caps"),
    ("Flag-Cap Frankreich", [], "Hüte & Caps"), ("Radsocken für Auto England", [], "Auto-Zubehör"),
    ("American Football 12x20 cm", [], "Sport & Outdoor"),
    ("HARIBO Riesenerdbeeren 9 g · 150 Stück in der Dose", [], "Süsswaren & Esswaren"),
    ("Cape mit Visier und Haare", [], None), ("Hemd und Mütze Captain Bier", [], None),
    ("Kostüm Cap'n Pirat mit Hut", [], None), ("Gehstock Totenkopf 88 cm", [], None),
    ("Kinderkostüm Traktorfahrer", ["bruder"], None), ("Perücke Ryan blond", [], None),
    ("American Football Helm", [], None),          # Kostüm-Helm (Fortura), kein Sportgerät
]


def kostuem_fremd_ziel(titel, tags):
    t = titel or ""
    if re.search(r"kost(ü|ue)m", t, re.I) or _ist_kostuem(t):
        return None
    tags = [x.lower() for x in (tags or [])]
    for regel, ziel in KOSTUEM_FREMD:
        if regel(t, tags):
            return ziel
    return None


def _ist_kostuem(t):
    try:
        from google_sperrliste import ist_kostuem
    except Exception:  # pragma: no cover
        return False
    return ist_kostuem(t)


def kostuem_fremd_kanarien():
    fehler = 0
    for titel, tags, soll in KOSTUEM_FREMD_KANARIEN:
        ist = kostuem_fremd_ziel(titel, tags)
        ok = ist == soll
        fehler += not ok
        print(f"  {'✓' if ok else '✗'} {titel[:50]:52} → {ist}")
    print(f"KANARIEN Kostüm-Fremdware {len(KOSTUEM_FREMD_KANARIEN) - fehler}/{len(KOSTUEM_FREMD_KANARIEN)}")
    return fehler == 0

# 16.12.2026 (Auftrag pcgaming-typen): Gaming-Ware mit Gruppenstempel-Typ. GEMESSEN 16.12.: die Filter von /collections/pc-gaming
# zeigten «Büro & Home Office» (20), «Gadget» (18), «Wohnen & Deko», «Haushalt & Wohnen» bei Gaming-Mäusen/-Tastaturen/-Headsets;
# shopweit ~50 aktive dieser Klasse (CJ-Gruppen «Büro»/«Gadget» stempeln beim Import). Regel eng: Gaming-Wort im Titel UND
# Shopify-Kategorie in einem Gaming-/Eingabegeräte-Zweig (oder nur «Electronics») → «Gaming-Zubehör» (384 aktive, der übliche Typ).
# «controller»/«rgb» allein zählen NICHT (LED-Controller, RGB-Streifen, Drohnen-Flugcontroller). Gleiche Kollektions-Sperre.
GAMING_WORT = re.compile(r"gaming|\bgamer|e-?sports?\b|gamepad", re.I)
GAMING_FREMD = ("Büro & Home Office", "Büro", "Gadget", "Wohnen & Deko", "Haushalt & Wohnen")
GAMING_KAT = ("el-7-9-12", "el-7-8-8", "el-18", "el-19", "el-2-2-7", "el-2-2-8", "el-2-1-2")


def gaming_fremd_ziel(titel, kat):
    k = (kat or "").split("/")[-1]
    if not GAMING_WORT.search(titel or ""):
        return None
    if k == "el" or any(k == g or k.startswith(g + "-") for g in GAMING_KAT):
        return "Gaming-Zubehör"
    return None


GAMING_KANARIEN = [   # (Titel, Kategorie, Soll) — echte Titel vom 16.12.
    ("Gaming-Maus mit Kabel und Lüfter", "el", "Gaming-Zubehör"),
    ("Kabellose Drei-Modi-Maus für Büro und E-Sport", "el", "Gaming-Zubehör"),
    ("Lichter Gaming-Tischunterlage", "el-7-8-8", "Gaming-Zubehör"),
    ("Wii Gamepad mit Motion Plus", "el-7-9-12-5-3", "Gaming-Zubehör"),
    ("Kabelloses Bluetooth Headset für Gaming & Anrufe", "el-2-2-7-2", "Gaming-Zubehör"),
    ("Gaming-Konsole Silikonhülle", "el-19", "Gaming-Zubehör"),
    ("Smarter Vorhang-Controller", "hg", None), ("Wi-Fi LED-Steuerung für RGB-LEDs", "hg-14", None),
    ("Wasserdichter RGB LED-Streifen, 12V", "hg-13-8", None), ("Bluetooth Lenkrad-Controller", "vp-1-3", None),
    ("Flugcontroller F7 für Drohnen", "tg-5-17", None), ("Kork-Mauspad 210×260 mm", "el-7-8-8", None),
    ("Ergonomische kabelgebundene Maus mit RGB", "el-7-9-12-11", None),
    ("RGB Flammen Aroma Diffusor 130ml", "hg-3-39", None),
]


def gaming_kanarien():
    f = 0
    for t, k, soll in GAMING_KANARIEN:
        ist = gaming_fremd_ziel(t, k)
        f += ist != soll
        if ist != soll:
            print(f"  ✗ {t} ({k}) → {ist}, soll {soll}")
    print(f"KANARIEN Gaming-Fremdtyp {len(GAMING_KANARIEN) - f}/{len(GAMING_KANARIEN)}")
    return f == 0


# 04.10.2026 (Verbesserungsrunde «kategorie-typ»): nach dem ersten Lauf blieben 84 Kleider + 35 Schuhe als «Trend-Gadget»,
# weil kein Geschlechtswort im Titel stand. Gemessen an den 119 Titeln: Warenwörter, die im Shop nur EIN Geschlecht
# tragen (Kleid, Rock, Bluse, Bikini, BH, Shapewear, Pumps, High Heels, Stiletto, Sandalette → Damen; Hemd → Herren,
# Bluse ist das Damenwort), und für den Rest der ehrliche Oberbegriff «Mode» / «Schuhe» (beide als Produkttyp vorhanden,
# in kategorie_wache.TABELLE auf aa-1 / aa-8). «Mode» sagt im Filter mehr als «Trend-Gadget» und behauptet nichts.
# Wortfallen (Kanarienvögel 04.10.): «Winterkleidung» ≠ Kleid, «Kleiderbügel» ≠ Kleid, «Barock» ≠ Rock.
_DAMEN_KLEID = re.compile(r"\b(?!kleider(bügel|sack|schrank|stange|haken|ständer))\w*kleid(?!ung)\w*|\b(?!barock\b)\w*rock\b|rockedress|\bbluse|bikini|\bbh\b|shapewear|\w*shaper\b|formschneider|caprihose|neckholder|rückenfrei|volant|spaghetti|\bdress\b|\blace\b|strumpfhose|leggings mit taillenformer|po-push-up", re.I)
_HERREN_KLEID = re.compile(r"\bhemd(en)?\b|\w*oberteile\b|maenner|männer", re.I)
_DAMEN_SCHUH = re.compile(r"pumps|high heels|stiletto|sandalette\w*|peep-toe|\bmules\b|absatz|plattform-?sandale|keil-?sandale", re.I)


def _kleid(t):
    if re.search(r"\b(baby|kinder|kids|mädchen|jungen|kleinkind)", t, re.I): return "Baby & Kinder"
    if re.search(r"\b(damen|frauen|women)", t, re.I): return "Damenmode"
    if re.search(r"\b(herren|männer|maenner|men)\b", t, re.I): return "Herrenmode"
    if _DAMEN_KLEID.search(t): return "Damenmode"
    if _HERREN_KLEID.search(t): return "Herrenmode"
    return "Mode"


def _schuh(t):
    if re.search(r"schnürsenkel|schuhspanner|einlegesohle", t, re.I): return None       # Schuhzubehör ist kein Schuh
    if re.search(r"\b(kinder|kids|baby|mädchen|jungen)", t, re.I): return "Kinderschuhe"
    if re.search(r"\b(damen|frauen|women)", t, re.I): return "Damenschuhe"
    if re.search(r"\b(herren|männer|men)\b", t, re.I): return "Herrenschuhe"
    if _DAMEN_SCHUH.search(t): return "Damenschuhe"
    return "Schuhe"


TAX = {
    "aa-1": _kleid, "aa-2": "Accessoires", "aa-8": _schuh,
    # 04.10.: längeres Präfix gewinnt — Kinderzweig, Lingerie (Damen), Kostüme, Party, Instrumente, Raucher, 3D-Druck
    "aa-1-25": "Baby & Kinder", "aa-1-6": "Damenmode", "aa-3": "Kostüme & Verkleidung", "aa-7": None,
    "ae-3": "Partydeko & Ballone", "ae-2-8": "Musikinstrumente", "ae-2-1": "Basteln & DIY", "hg-19": "Raucherzubehör",
    "el-13": "3D-Druck", "hg-16": "Accessoires",
    "aa-6": lambda t: "Uhren" if re.search(r"uhr\b|uhren|watch", t, re.I) else "Schmuck",
    "ap-2": "Haustierbedarf", "bt": "Baby & Kinder",
    "el-4": "Handy-Zubehör", "el-18": lambda t: "Gaming-Zubehör" if re.search(r"gaming", t, re.I) else "Elektronik",
    "el": "Elektronik", "hb-3": "Beauty & Pflege",
    "hg-1": "Haushalt & Wohnen", "hg-3": "Wohnen & Deko", "hg-9": "Haushalt & Wohnen", "hg-10": "Haushalt & Wohnen",
    "hg-11": "Küche & Bar", "hg-12": "Garten & Pflanzen", "hg-13": "Beleuchtung", "hg-15": "Heimtextilien",
    "lb": "Taschen", "sg": "Sport & Outdoor", "tg": "Spielzeug & Spiele", "vp": "Auto-Zubehör",
    "os": "Büro & Home Office", "ha": "Werkzeug & Heimwerken",
    # 28.12.2026: feinere Zweige, gemessen an 1'270 von Hand zugeordneten Titeln (dropship/warengruppen-2812/)
    "ha-10-2": "Haushalt & Wohnen", "ha-10-9": "Garten & Pflanzen", "ha-15-16": "Beleuchtung", "ha-15-30": "Raucherzubehör",
    "hb-3-11": "Wellness & Aromatherapie", "hb-3-15-1": "Wellness & Aromatherapie", "hb-3-9": "Wellness & Aromatherapie", "hg-3-39": "Wellness & Aromatherapie",
    "hb-3-15-3": "Wohnen & Deko", "hb-3-1-1": "Wohnen & Deko", "hb-3-2-5-1": "Beauty-Tools", "hb-3-2-5-3": "Beauty-Tools", "hb-3-2-5-1-8": "Make-up", "hb-3-2-9": "Hautpflege",
    "hg-10-11-4": "Garten & Pflanzen", "hg-12-2-3": "Sport & Outdoor", "hg-12-2-4": "Sport & Outdoor", "hg-12-2-5": "Sport & Outdoor", "hg-15-3-3": "Küche & Bar",
    "ap": "Haustierbedarf", "co-1": "Elektronik", "co-2": "Elektronik", "ae-2-7": "Musikinstrumente", "ae-2-6": "Basteln & DIY",
}

# 28.12.2026: Der Importer stempelt alles aus der Suchgruppe «organizer» als «Aufbewahrung & Organizer». GEMESSEN: 1'270 von 2'800 aktiven Artikeln mit diesem Typ
# haben nichts mit Aufbewahren zu tun (Wok, Duschkopf, Duvetbezug); auf der Produktseite stand «Kategorie: Aufbewahrung & Organizer», und sie füllten die Kollektion
# «Ordnung & Aufbewahrung». Regel: kein Ordnungswort im Titel UND eine genaue Shopify-Kategorie ausserhalb der Aufbewahrungs-Zweige → Typ aus der Kategorie.
# Die Kollektions-Sperre gilt hier bewusst NICHT: Diese Ware SOLL aus «Ordnung & Aufbewahrung» heraus.
ORDNUNG_TYP = "Aufbewahrung & Organizer"
ORDNUNG_WORT = re.compile(r"aufbewahr|organi[sz]er|\w*(?:kiste|box|korb|körbe|regal|halter|halterung|ständer|haken|schublade|schrank|etui|beutel|behälter|dose|dosen|truhe|koffer|ablage|mappe|hülle|tasche|taschen"
                          r"|kasten|kästchen|körbchen|garderobe|schatulle|rack|spender|sack|säcke|säckchen|netz|album|gläser|glas|streuer|wagen|trolley|holder|tray|display|bügel|block)\b|ordnung|sortier|verstau", re.I)
ORDNUNG_KAT = ("hg-10-16", "hb-2-3", "hb-1-19", "os-3", "hg-11-8-41", "hg-11-4", "lb", "bt-9-7", "ae-2-2", "fr", "tg-2-6")   # hier ist Aufbewahren richtig oder die Kategorie sagt es nicht sicher
ORDNUNG_KANARIEN = [   # (Titel, Kategorie, Soll)
    ("Bratpfanne mit Antihaftbeschichtung und Holzoptik-Griff", "hg-11-10-3", "Küche & Bar"), ("Duschkopf mit Filter", "ha-10-2-6-7", "Haushalt & Wohnen"), ("Turtle-Basking-Lampe", "hg-13-4", "Beleuchtung"),
    ("Kissenbezug aus reiner Baumwolle", "hg-3-64", "Wohnen & Deko"), ("Bauch-Massager", "hb-3-11-8", "Wellness & Aromatherapie"), ("Nordischer Leinen-Vorhang", "hg-3-74-1", "Wohnen & Deko"),
    ("Kurze Hängematte", "hg-12-2-4", "Sport & Outdoor"), ("Doppeltes Kosmetikspiegel", "hb-3-2-5-1-6", "Beauty-Tools"), ("Boho-Stuhl", "fr-7-1", None), ("Schmuck-Schatulle", "hb-2-3", None),
    ("Wandregal für Gewürze", "hg-11-8-41", None), ("Gewürzregal aus Metall", "hg-11", None), ("Faltbarer Einkaufstrolley", "lb-3", None), ("Ohne Kategorie", "", None), ("Nur Oberzweig", "hg", None),
    ("Kleider-Organizer aus Stoff", "hg-15-1", None), ("Wäschesack mit Kordelzug", "hg-9-1", None), ("Untersetzer aus Kork", "hg-10-16-2", None), ("Hocker mit Stauraum", "hg-10-16", None),
]


def ordnung_fremd_ziel(titel, kat):
    k = (kat or "").split("/")[-1]
    if "-" not in k or ORDNUNG_WORT.search(titel or "") or any(k == p or k.startswith(p + "-") for p in ORDNUNG_KAT):
        return None
    z = aus_kategorie(k, titel or "")
    return z if z != ORDNUNG_TYP else None


def ordnung_kanarien():
    f = [(t, ordnung_fremd_ziel(t, k), soll) for t, k, soll in ORDNUNG_KANARIEN if ordnung_fremd_ziel(t, k) != soll]
    for t, ist, soll in f:
        print(f"  ✗ {t} → {ist}, soll {soll}")
    print(f"KANARIEN Ordnungs-Fremdtyp {len(ORDNUNG_KANARIEN) - len(f)}/{len(ORDNUNG_KANARIEN)}")
    return not f


VORRANG = [(re.compile(r"headset|kopfhörer|ohrhörer|earbuds|lautsprecher", re.I), "Elektronik"),
           (re.compile(r"handyhülle|handy-hülle|hülle für (iphone|samsung)|phone case", re.I), "Handy-Zubehör"),
           # 05.10.: 152 Aroma-Diffuser/Luftbefeuchter standen als «Beauty-Tools» (Facette in «Aroma & Diffuser»)
           (re.compile(r"aroma-?diffus|duftdiffus|diffusor|luftbefeuchter|duftzerstäuber|aromatherapie-(gerät|luftbefeuchter|diffuser)", re.I), "Wellness & Aromatherapie"),
           # 04.10.: Tierbedarf stand als Clothing/Shoes/Costumes (Hunde-Outdoorschuhe, Pullover für Haustiere) — gleiche
           # enge Konstruktionen wie kategorie_wache (Tier als Motiv zählt nicht).
           (re.compile(r"für (deinen |deine |den |die )?(hunde?|katzen?|haustiere?|welpen?)\b|\bhunde-?(leine|geschirr|halsband|bett|napf|mantel|pullover|schuhe|jacke|kostüm|spielzeug|bürste|outdoorschuhe)|\bkatzen-?(bett|klo|streu|kratz|spielzeug|halsband|tunnel|haus)|kratzbaum|futternapf", re.I), "Haustierbedarf")]


def aus_kategorie(kat, titel):
    for rx, z in VORRANG:                       # eindeutiges Titelwort schlägt eine falsche Kategorie
        if rx.search(titel):
            return z
    k = (kat or "").split("/")[-1]
    for pre in sorted(TAX, key=len, reverse=True):
        if k == pre or k.startswith(pre + "-"):
            z = TAX[pre]
            return z(titel) if callable(z) else z      # None = bewusst offen (z. B. aa-7 Schuhzubehör)
    return None


QR = ("query($c:String){collections(first:250,after:$c){pageInfo{hasNextPage endCursor} "
      "nodes{id handle ruleSet{appliedDisjunctively rules{column relation condition}}}}}")
QP = ("query($q:String,$c:String){products(first:250,after:$c,query:$q){pageInfo{hasNextPage endCursor} "
      "nodes{id title productType tags category{id}}}}")


def typ_regeln():
    out, cur = [], None
    while True:
        r = gql(QR, {"c": cur})["collections"]
        for n in r["nodes"]:
            rs = n["ruleSet"]
            if rs and any(x["column"] == "TYPE" for x in rs["rules"]):
                out.append((n["handle"], rs["appliedDisjunctively"], [x for x in rs["rules"] if x["column"] == "TYPE"], n["id"]))
        if not r["pageInfo"]["hasNextPage"]:
            return out
        cur = r["pageInfo"]["endCursor"]


def in_kollektion(pid, cid):
    r = gql("query($p:ID!,$c:ID!){product(id:$p){inCollection(id:$c)}}", {"p": pid, "c": cid})
    return bool((r.get("product") or {}).get("inCollection"))


def sperrgrund(alt, neu, regeln, pid=None):
    """Grund, warum alt→neu verweigert wird, sonst None. 05.10.: die NOT_EQUALS-Sperre zählt nur, wenn das Produkt (pid) in der
    Kollektion steht — zwei Feuerzeuge blieben «Trend-Gadget», weil `gadgets` Raucherzubehör ausschliesst, obwohl sie nie in
    Gadgets waren. Ohne pid (Dubletten-Tabelle, ganze Klasse) bleibt die Sperre vorsichtig wie bisher."""
    a, n = alt.lower(), neu.lower()
    for h, oder, rs, cid in regeln:
        gleich = {x["condition"].lower() for x in rs if x["relation"] == "EQUALS"}
        nicht = {x["condition"].lower() for x in rs if x["relation"] == "NOT_EQUALS"}
        if oder and a in gleich and n not in gleich:
            return f"{h}: ODER-Liste kennt «{alt}», nicht «{neu}»"
        if not oder and a in gleich:
            return f"{h}: UND-Anker «{alt}»"
        if n in nicht and a not in nicht:
            if pid and not in_kollektion(pid, cid):
                continue                      # steht gar nicht drin → kann nicht herausfallen
            return f"{h}: schliesst «{neu}» aus"
    return None


def produkte(typ, nur_aktiv=False):
    cur, out = None, []
    q = f"product_type:'{typ}'" + (" AND status:active" if nur_aktiv else "")
    while True:
        r = gql(QP, {"q": q, "c": cur})["products"]
        out += [p for p in r["nodes"] if p["productType"] == typ]   # Suche ist unscharf → exakt nachfiltern
        if not r["pageInfo"]["hasNextPage"]:
            return out
        cur = r["pageInfo"]["endCursor"]


def schreiben(paare):
    """paare: [(id, neu)] — 10 je Anfrage (aliasiert); gibt Zahl der zurückgelesenen Treffer zurück."""
    ok = 0
    for i in range(0, len(paare), 10):
        teil = paare[i:i + 10]
        m = "mutation{" + " ".join(
            f'u{k}:productUpdate(product:{{id:"{pid}",productType:{neu!r}}}){{product{{productType}} userErrors{{message}}}}'
            .replace("'", '"') for k, (pid, neu) in enumerate(teil)) + "}"
        d = gql(m)
        for k, (pid, neu) in enumerate(teil):
            r = d[f"u{k}"]
            if not r["userErrors"] and (r["product"] or {}).get("productType") == neu:
                ok += 1
            else:
                print(f"  FEHLER {pid}: {r['userErrors']}")
    return ok


def zurueck():
    """--zurueck LAUF=<kennung>: nur die Zeilen dieses Laufs (Spalte 6) zurück auf `alt`; Fremdformat-Zeilen (zweites Feld keine
    Produkt-ID) werden gezählt und übersprungen. Ohne LAUF: Kennungen auflisten, nichts tun."""
    zeilen = [z.rstrip("\n").split("\t") for z in open(LEDGER, encoding="utf-8")] if os.path.exists(LEDGER) else []
    kennung = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("LAUF=")), None)
    fremd = [f for f in zeilen if len(f) >= 2 and not f[1].startswith("gid://shopify/Product/")]
    laeufe = {}
    for f in zeilen:
        if len(f) >= 6 and f[1].startswith("gid://shopify/Product/"):
            laeufe[f[5]] = laeufe.get(f[5], 0) + 1
    if not kennung:
        print(f"Rückweg braucht LAUF=<kennung>. Kennungen im Ledger ({len(fremd)} Fremdformat-Zeilen übersprungen):")
        for k, n in sorted(laeufe.items()):
            print(f"  {k}: {n} Zeilen")
        return
    paare = [(f[1], f[2]) for f in zeilen if len(f) >= 6 and f[5] == kennung and f[1].startswith("gid://shopify/Product/")]
    print(f"Rückweg LAUF={kennung}: {len(paare)} Produkte · {len(fremd)} Fremdformat-Zeilen übersprungen" + ("" if SCHARF else " (trocken)"))
    for pid, alt in paare[:15]:
        print(f"  {pid} → {alt}")
    if SCHARF and paare:
        print(f"  zurückgeschrieben {schreiben(paare)}")


def main():
    if "--zurueck" in sys.argv:
        return zurueck()
    if "--kanarien" in sys.argv:
        return 0 if (kostuem_fremd_kanarien() & gaming_kanarien() & ordnung_kanarien()) else 1
    if not kostuem_fremd_kanarien():
        print("ABBRUCH: Kanarien Kostüm-Fremdware rot"); return 1
    if not gaming_kanarien():
        print("ABBRUCH: Kanarien Gaming-Fremdtyp rot"); return 1
    if not ordnung_kanarien():
        print("ABBRUCH: Kanarien Ordnungs-Fremdtyp rot"); return 1
    print(f"START {dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}{'' if SCHARF else ' · TROCKEN'} · LAUF={LAUF}", flush=True)
    regeln = typ_regeln()
    print(f"  {len(regeln)} Kollektionen mit TYPE-Regel")
    paare, gesperrt, pod = [], 0, 0
    led = open(LEDGER, "a", encoding="utf-8") if SCHARF else None
    for alt, neu in KARTE.items():
        g = sperrgrund(alt, neu, regeln)
        ps = produkte(alt)
        if not ps:
            continue
        if g:
            gesperrt += len(ps)
            print(f"  ✗ {alt} → {neu}: {len(ps)} GESPERRT ({g})")
            continue
        frei = [p for p in ps if not POD.search(" ".join(p["tags"]))]
        pod += len(ps) - len(frei)
        print(f"  ✓ {alt} → {neu}: {len(frei)}" + (f" (+{len(ps) - len(frei)} Editor/POD bleiben)" if len(frei) < len(ps) else ""))
        for p in frei:
            paare.append((p["id"], neu))
            if led:
                led.write(f"{dt.date.today()}\t{p['id']}\t{alt}\t{neu}\t{dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}\t{LAUF}\n")
    # Sammeltypen über die Produktkategorie
    zahl = {}
    for alt in SAMMEL:                       # 04.10.: nur aktive — Entwürfe kosten Mutationen und sieht niemand im Filter
        for p in produkte(alt, nur_aktiv=True):
            if POD.search(" ".join(p["tags"])):
                continue
            neu = aus_kategorie((p.get("category") or {}).get("id"), p["title"])
            g = sperrgrund(alt, neu, regeln, pid=p["id"]) if neu and neu != alt else None
            if not neu or neu == alt or g:
                k = "bleibt" if not g else "gesperrt"
                zahl[k] = zahl.get(k, 0) + 1
                if g:
                    print(f"  ✗ {p['title'][:50]} → {neu}: {g}")
                continue
            zahl[neu] = zahl.get(neu, 0) + 1
            paare.append((p["id"], neu))
            if led:
                led.write(f"{dt.date.today()}\t{p['id']}\t{alt}\t{neu}\t{dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}\t{LAUF}\n")
    print("  Sammeltypen →", dict(sorted(zahl.items(), key=lambda x: -x[1])))
    # Kleidung/Schuhe mit fremdem Warentyp (10.10.2026)
    fz = {}
    for alt in FREMD:
        for p in produkte(alt, nur_aktiv=True):
            k = ((p.get("category") or {}).get("id") or "").split("/")[-1]
            if not any(k == f or k.startswith(f + "-") for f in FREMD_KAT) or POD.search(" ".join(p["tags"])) \
                    or FREMD_BLEIBT.search(p["title"]):
                continue
            neu = aus_kategorie(k, p["title"])
            g = sperrgrund(alt, neu, regeln, pid=p["id"]) if neu and neu != alt else None
            if not neu or neu == alt or g:
                fz["bleibt" if not g else "gesperrt"] = fz.get("bleibt" if not g else "gesperrt", 0) + 1
                if g:
                    print(f"  ✗ {p['title'][:50]} ({alt}) → {neu}: {g}")
                continue
            fz[f"{alt} → {neu}"] = fz.get(f"{alt} → {neu}", 0) + 1
            print(f"  ✓ {p['title'][:60]} · {alt} → {neu}")
            paare.append((p["id"], neu))
            if led:
                led.write(f"{dt.date.today()}\t{p['id']}\t{alt}\t{neu}\t{dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}\t{LAUF}\n")
    print("  Kleidung mit Fremdtyp →", dict(sorted(fz.items(), key=lambda x: -x[1])))
    # Fremdware im Kostümtyp (13.10.2026)
    kz = {}
    for p in produkte(KOSTUEM_TYP, nur_aktiv=True):
        if POD.search(" ".join(p["tags"])):
            continue
        neu = kostuem_fremd_ziel(p["title"], p["tags"])
        if not neu:
            continue
        g = sperrgrund(KOSTUEM_TYP, neu, regeln, pid=p["id"])
        if g:
            kz["gesperrt"] = kz.get("gesperrt", 0) + 1
            print(f"  ✗ {p['title'][:50]} → {neu}: {g}")
            continue
        kz[neu] = kz.get(neu, 0) + 1
        paare.append((p["id"], neu))
        if led:
            led.write(f"{dt.date.today()}\t{p['id']}\t{KOSTUEM_TYP}\t{neu}\t{dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}\t{LAUF}\n")
    print("  Fremdware im Kostümtyp →", dict(sorted(kz.items(), key=lambda x: -x[1])))
    # Gaming-Ware mit Gruppenstempel-Typ (16.12.2026)
    gz = {}
    for alt in GAMING_FREMD:
        for p in produkte(alt, nur_aktiv=True):
            if POD.search(" ".join(p["tags"])):
                continue
            neu = gaming_fremd_ziel(p["title"], (p.get("category") or {}).get("id"))
            if not neu:
                continue
            g = sperrgrund(alt, neu, regeln, pid=p["id"])
            if g:
                gz["gesperrt"] = gz.get("gesperrt", 0) + 1
                print(f"  ✗ {p['title'][:50]} → {neu}: {g}")
                continue
            gz[f"{alt} → {neu}"] = gz.get(f"{alt} → {neu}", 0) + 1
            paare.append((p["id"], neu))
            if led:
                led.write(f"{dt.date.today()}\t{p['id']}\t{alt}\t{neu}\t{dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}\t{LAUF}\n")
    print("  Gaming-Fremdtyp →", dict(sorted(gz.items(), key=lambda x: -x[1])))
    # Fremdware im Typ «Aufbewahrung & Organizer» (28.12.2026)
    oz, still = {}, 0
    for p in produkte(ORDNUNG_TYP, nur_aktiv=True):
        if POD.search(" ".join(p["tags"])):
            continue
        neu = ordnung_fremd_ziel(p["title"], (p.get("category") or {}).get("id"))
        if not neu:
            still += not ORDNUNG_WORT.search(p["title"])
            continue
        oz[neu] = oz.get(neu, 0) + 1
        paare.append((p["id"], neu))
        if led:
            led.write(f"{dt.date.today()}\t{p['id']}\t{ORDNUNG_TYP}\t{neu}\t{dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}\t{LAUF}\n")
    print("  Fremdware im Ordnungstyp →", dict(sorted(oz.items(), key=lambda x: -x[1])), f"· {still} ohne Ordnungswort und ohne genaue Kategorie")
    if led:
        led.flush()
    ok = schreiben(paare) if SCHARF else 0
    print(f"FERTIG: {len(paare)} umzulegen · {ok} geschrieben+zurückgelesen · {gesperrt} gesperrt · {pod} Editor/POD unberührt")


if __name__ == "__main__":
    main()
