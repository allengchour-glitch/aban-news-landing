#!/usr/bin/env python3
"""auswahl_werte.py — CJ-Variantenschlüssel → deutsche Shop-Optionen (08.10.2026).

ANLASS: Betreiber 08.10. «rot oder pink auswahl, checke das auch bei anderen produkten» — «ja fix das alles sehr sauber
ganze katalog». Gemessen: 5'511 aktive Produkte versprechen im Text eine Auswahl und haben EINE Shop-Variante; bei CJ
führen ~94 % davon mehrere Varianten. `auswahl_nachruesten.py` (24.09.) kannte nur EINE Option aus festem Wortschatz
(Farbe / Grösse / Code / Nagelform) — an 120 gecachten CJ-Antworten lösten sich damit 48 auf. Der Rest trägt
zwei Dimensionen im Schlüssel («White-70cm», «Green-L», «Red-EU»), Stecker-Varianten, Masse, Motivnamen.

Was hier entschieden wird (rein, ohne Netz — testbar mit `--selbsttest`):
  1. STECKER: Teil «EU/UK/US/Europlug/American Standard Plug …» → nur die EU-Varianten bleiben, die Dimension fällt weg
     (Schweizer Steckdosen nehmen den Eurostecker; Hausregel seit #1018). Kein EU-Teil → kein Umbau.
  2. ZERLEGEN am Bindestrich, wenn ALLE Schlüssel gleich viele Teile haben; konstante Teile fallen weg.
  3. JEDE Dimension wird übersetzt — nur wenn JEDER Wert belegt ist: Farben (Hauslexika farbe_deutsch, phrase_de,
     farblexikon), Buchstabengrössen, Masse/Mengen (Einheit bleibt, Zahl bleibt), Lieferantencodes und Zählwerte
     («Style 3», «No.1 color») → «Modell N» wie im Importer, Nagel-Wortschatz → «Ausführung».
     Ein-Teil-Werte mit Farbe UND Grössenwort («Black Large», «Small Pink») werden in zwei Dimensionen getrennt.
  4. Was danach offen ist, geht als EINE Anfrage an ein Sprachmodell (`uebersetze_ki`) — mit harter Prüfung:
     gleiche Anzahl, eindeutig, ≤ 32 Zeichen, jede Zahl bleibt, jede Farbe des Originals steht übersetzt drin,
     kein englisches Restwort. Ergebnisse liegen in `dropship/_auswahl_uebersetzt.jsonl` (nachlesbar, kein zweiter Aufruf).

plane_optionen(varianten, titel, ki=None) → (plan, None) | (None, grund)
  plan = {"optionen": [(name, [werte…]), …], "zeilen": [(variante, (wert1, …)), …], "stecker_gefiltert": n,
          "ki": bool}
"""
import json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from cj_stecker_eu_varianten import farbe_deutsch          # noqa: E402
import farblexikon                                          # noqa: E402
try:                                                        # öffnet beim Import /tmp/cj_shop_token.txt
    from farbwerte_zusammengesetzt import phrase_de         # noqa: E402
except Exception:                                           # pragma: no cover
    def phrase_de(_):
        return None

TOK = re.compile(r"[\s_\-]+")
GR = r"(?:X{0,3}S|M|X{0,3}L)"
GR_VOLL = re.compile(r"^(?:XXS|XS|S|M|L|XL|XXL|XXXL|XXXXL|[2-7]XL|0XL)$", re.I)
CODE = re.compile(r"^[A-Za-z]{0,5}\d{1,4}[A-Za-z]?$")
EINHEIT = re.compile(r"\d+(?:[.,]\d+)?\s*(?:g|kg|ml|l|cm|mm|m|pcs?|pack|stk|w|v)$", re.I)
NUR_MODIFIKATOR = {"dark", "light", "deep", "bright", "pale"}

# ── Farben ──────────────────────────────────────────────────────────────────────────────────────────────────────
FARBE_EXTRA = {"camouflage": "Tarnmuster", "camo": "Tarnmuster", "leopard": "Leopard", "rainbow": "Regenbogen",
               "colorful": "Bunt", "colourful": "Bunt", "multicolor": "Bunt", "multi color": "Bunt", "mixed color": "Bunt",
               "wood color": "Holzfarben", "wooden color": "Holzfarben", "log color": "Holzfarben", "natural": "Natur",
               "clear": "Transparent", "transparent": "Transparent", "military green": "Olivgrün", "royal blue": "Königsblau",
               "gun black": "Anthrazit", "gunmetal": "Anthrazit", "rose gold": "Roségold", "room gold": "Roségold",
               "rose golden": "Roségold", "golden": "Gold", "silvery": "Silber", "light coffee": "Hellbraun",
               "dark coffee": "Dunkelbraun", "wathet": "Hellblau", "wathet blue": "Hellblau", "sapphire blue": "Saphirblau", "fluorescent green": "Neongrün",
               "fluorescent yellow": "Neongelb", "fluorescent pink": "Neonpink", "army color": "Olivgrün"}
_STAMM = tuple(farblexikon.BASIS) + tuple(farblexikon.DE_SOLO) + ("tarnmuster", "leopard", "regenbogen", "holzfarben",
                                                                   "natur", "neon", "camel", "bunt")


def _ist_farbwort_de(x):
    xl = (x or "").lower()
    return any(xl.endswith(s) or xl == s for s in _STAMM) or "-" in xl and all(_ist_farbwort_de(t) for t in xl.split("-"))


def farbe(wert):
    """Deutsche Farbe für einen GANZEN Wert — sonst None. Ein reiner Modifikator («Dark») ist keine Farbe."""
    w = re.sub(r"\s+", " ", (wert or "").strip())
    toks = [t.lower() for t in TOK.split(w) if t]
    if not toks or all(t in NUR_MODIFIKATOR for t in toks):
        return None
    k = w.lower()
    if k in FARBE_EXTRA:
        return FARBE_EXTRA[k]
    if " " in k and k in farblexikon.EN2DE and "/" not in farblexikon.EN2DE[k]:
        return farblexikon.EN2DE[k]           # «Navy Blue» → «Marineblau» (farbe_deutsch: «Marine-Blau»)
    for f in (farbe_deutsch, phrase_de):
        try:
            r = f(w)
        except Exception:
            r = None
        if r and _ist_farbwort_de(r):          # phrase_de macht aus «Army Color» «Armee» — das ist keine Farbe
            return r
    r = farblexikon.farbe_von(w)
    if r:
        t = r.split("/")
        # «Saphirblau/Blau» = fein/grob (für Google) → fein; «Silber/Schwarz» = zwei Farben → «Silber-Schwarz»
        r = t[0] if len(t) == 2 and t[0].lower().endswith(t[1].lower()) else "-".join(t)
        # farbe_von trennt Grössen/Masse ab — hier unerwünscht («Black L» ist keine Farbe), also nur ohne solche Reste
        if not any(farblexikon.GROESSE.match(t) or farblexikon.MASS.match(t) for t in farblexikon.TRENNER.split(w) if t):
            return r
    return None


# ── Grössen (Buchstaben + Wörter) ───────────────────────────────────────────────────────────────────────────────
GROESSENWORT_DE = {"small": "Klein", "medium": "Mittel", "middle": "Mittel", "large": "Gross", "big": "Gross",
                   "mini": "Mini", "extra large": "Sehr gross", "extra small": "Sehr klein", "plus": "Übergrösse",
                   "one size": "Einheitsgrösse", "free size": "Einheitsgrösse", "average size": "Einheitsgrösse",
                   "onesize": "Einheitsgrösse", "freesize": "Einheitsgrösse"}
GROESSE_FUELL = {"size", "sized", "sizes", "code", "yards"}


def groesse(wert):
    """«XL»/«2xl» → «XL»/«2XL»; «Large Size»/«large size»/«Small» → «Gross»/«Klein»; sonst None."""
    w = (wert or "").strip()
    if GR_VOLL.match(w):
        u = w.upper()
        return {"XXXXL": "4XL", "0XL": "XL"}.get(u, u)
    toks = [t.lower() for t in TOK.split(w) if t]
    kern = [t for t in toks if t not in GROESSE_FUELL]
    if not kern:
        return None
    k = " ".join(kern)
    if k in GROESSENWORT_DE:
        return GROESSENWORT_DE[k]
    if len(kern) == 1 and GR_VOLL.match(kern[0]):
        return groesse(kern[0])
    return None


# ── Masse und Mengen ────────────────────────────────────────────────────────────────────────────────────────────
EINHEIT_DE = {"cm": ("cm", "Grösse"), "mm": ("mm", "Grösse"), "m": ("m", "Länge"), "inch": ("Zoll", "Grösse"),
              "inches": ("Zoll", "Grösse"), "in": ("Zoll", "Grösse"), "\"": ("Zoll", "Grösse"), "zoll": ("Zoll", "Grösse"),
              "l": ("L", "Volumen"), "ml": ("ml", "Volumen"), "g": ("g", "Gewicht"), "kg": ("kg", "Gewicht"),
              "w": ("W", "Leistung"), "mah": ("mAh", "Akku"), "v": ("V", "Spannung"), "gb": ("GB", "Speicher"),
              "tb": ("TB", "Speicher"), "pcs": ("Stück", "Menge"), "pc": ("Stück", "Menge"), "pieces": ("Stück", "Menge"),
              "piece": ("Stück", "Menge"), "stück": ("Stück", "Menge"), "sets": ("Sets", "Menge"), "set": ("Set", "Menge"),
              "pairs": ("Paar", "Menge"), "pair": ("Paar", "Menge"), "pack": ("er-Pack", "Menge"), "packs": ("er-Pack", "Menge"),
              "yards": ("", "Grösse"), "yard": ("", "Grösse"), "m²": ("m²", "Grösse"), "box": ("Box", "Menge"),
              "boxes": ("Boxen", "Menge"), "bottle": ("Flasche", "Menge"), "bottles": ("Flaschen", "Menge"),
              "roll": ("Rolle", "Menge"), "rolls": ("Rollen", "Menge"), "bag": ("Beutel", "Menge"), "bags": ("Beutel", "Menge"),
              "key": ("Tasten", "Tastenzahl"), "keys": ("Tasten", "Tastenzahl")}
_Z = r"\d+(?:[.,]\d+)?"
_E = r"(?:cm|mm|m|inch(?:es)?|in|\"|zoll|l|ml|g|kg|w|mah|v|gb|tb|pcs|pc|pieces?|stück|sets?|pairs?|packs?|yards?|m²|box(?:es)?|bottles?|rolls?|bags?|keys?)"
MASS_EINZEL = re.compile(rf"^({_Z})\s*({_E})?$", re.I)
MASS_SPANNE = re.compile(rf"^(?:below\s+|under\s+|up\s+to\s+)?({_Z})\s*(?:to|or|~|–|/)\s*({_Z})\s*({_E})$", re.I)
MASS_BIS = re.compile(rf"^(?:below|under|up\s+to|within)\s+({_Z})\s*({_E})$", re.I)
MASS_FLAECHE = re.compile(rf"^({_Z})\s*({_E})?\s*[x×*]\s*({_Z})\s*({_E})?(?:\s*[x×*]\s*({_Z})\s*({_E})?)?$", re.I)


def _zahl(z):
    return z.replace(",", ".")


def mass(wert):
    """→ (text, dimname) oder None. Die Zahl wird nie verändert, nur die Einheit eingedeutscht."""
    w = re.sub(r"\s+", " ", (wert or "").strip())
    m = MASS_FLAECHE.match(w)
    if m:
        einheiten = {x.lower() for x in (m.group(2), m.group(4), m.group(6)) if x}
        if len(einheiten) > 1:
            return None
        e = EINHEIT_DE.get(einheiten.pop(), ("", ""))[0] if einheiten else ""
        z = "×".join(_zahl(x) for x in (m.group(1), m.group(3), m.group(5)) if x)
        return (f"{z} {e}".strip(), "Grösse")
    m = MASS_SPANNE.match(w)
    if m:
        e, name = EINHEIT_DE[m.group(3).lower()]
        return (f"{_zahl(m.group(1))}–{_zahl(m.group(2))} {e}".strip(), name)
    m = MASS_BIS.match(w)
    if m:
        e, name = EINHEIT_DE[m.group(2).lower()]
        return (f"bis {_zahl(m.group(1))} {e}".strip(), name)
    m = MASS_EINZEL.match(w)
    if m and m.group(2):
        einheit = m.group(2).lower()
        e, name = EINHEIT_DE[einheit]
        if einheit in ("yards", "yard"):
            return (f"Gr. {_zahl(m.group(1))}", "Grösse")
        if e == "er-Pack":
            return (f"{_zahl(m.group(1))}er-Pack", name)
        if e in ("Box", "Flasche", "Rolle") and m.group(1) not in ("1", "1.0"):
            e = {"Box": "Boxen", "Flasche": "Flaschen", "Rolle": "Rollen"}[e]
        return (f"{_zahl(m.group(1))} {e}".strip(), name)
    return None


# ── Zählwerte und Lieferantencodes → «Modell N» (wie cj_category_fill.mjs, 14.08.) ─────────────────────────────────
ZAEHL = re.compile(r"^(?:(?:no\.?|nr\.?|number|colou?r|style|models?|figure|patterns?|design|type|set|option|version|picture|photo|#)"
                   r"\s*[-. ]?\s*(\d{1,6}|[A-H])|(\d{1,6}|[A-H])\s*[-. ]?\s*(?:style|models?|figure|colou?r|patterns?|design|type|sets?))"
                   r"(?:\s*colou?r)?$", re.I)
CODE_IMP = re.compile(r"^[A-Za-z][A-Za-z0-9]{2,17}$")


def ist_code(v):
    t = (v or "").strip()
    return (bool(CODE_IMP.match(t)) and len(re.findall(r"\d", t)) >= 2
            and not re.search(r"(gb|tb|mb|mah|ma|mm|cm|ml|kg|pcs|pc|pack|ports|inch|yards?|style|model|color|size|no)", t, re.I)
            and not re.search(r"(black|white|red|blue|green|yellow|grey|gray|pink|purple|brown|beige|gold|silver|orange|navy|khaki)", t, re.I))


# 28.12.2026: «Airpods 1 2» / «Airpods Pro 3» wurde zu «Modell 1» / «Modell 2», «MSATA 30/60/120» (Speicherplatz) zu «Modell 1–3». Steht im
# Etikett, wofür das Teil passt oder wie viel es kann, ist eine Nummer keine Auswahl → übersetzen lassen statt nummerieren.
BEDEUTUNG = re.compile(r"(?<![a-z])(?:air\s?pods?|iphone|ipad|macbook|i?watch|samsung|galaxy|xiaomi|redmi|huawei|honor|oppo|vivo|realme|pixel|oneplus|"
                       r"m?sata|nvme|m\.2|ngff|ssd|ddr\d?|ram|usb|type[\s-]?c|lightning|magsafe|hdmi|switch|ps[345]|xbox|steam|quest|gopro|dji|dyson|"
                       r"tesla|bmw|audi|benz|toyota|honda|mazda|volkswagen|golf|pro|max|ultra|plus|generation|gen)(?![a-z])", re.I)
# 31.12.2026: Hinter «Modell 1–5» steckten Volvo V60 bis XC90, die Speichergrösse einer Türklingel und der Code einer Fernbedienung → bei solcher Ware bleibt der Name stehen
BEDEUTUNG_TITEL = re.compile(r"\bssd\b|\bspeicher|\bram\b|festplatte|usb-stick|speicherkarte|\btesla\b|\bpowerbank\b"
                             r"|\b(?:volvo|mazda|bmw|audi|toyota|honda|vw|volkswagen|mercedes|ford|opel|skoda|hyundai|kia|nissan|renault|peugeot|citro[eë]n|fiat|jeep|subaru|suzuki|mitsubishi|lexus|porsche)\b"
                             r"|fernbedienung|t[üu]rklingel|überwachungskamera|e-?book-?reader|\btablet\b|tv-box|ersatzakku", re.I)
GEWINDE = re.compile(r"^m\s?((?:[3-9]|1[0-9]|2[0-4]))$", re.I)                      # M10/M14 am Winkelschleifer: das Gewinde entscheidet, ob es passt
GEWINDE_TITEL = re.compile(r"schleif|polier|schraub|bohr|gewinde|mutter|bolzen|flansch|adapter|fräs|trenn|werkzeug", re.I)
FORMAT = re.compile(r"^a[2-7]$", re.I)                                             # Papierformat; A1 ist fast immer eine Musternummer (Notizbuch «A1, A2, A3»)
FORMAT_TITEL = re.compile(r"puzzle|papier|poster|notizb|\bheft|block\b|mappe|schneid|leinwand|malbuch|zeichen|leuchttisch|laminier|bilderrahmen", re.I)


def nummer_verliert(werte, titel=""):
    """True, wenn «Modell 1, 2, 3» eine Angabe verschlucken würde, die die Kundin für die Wahl braucht."""
    return any(BEDEUTUNG.search(v or "") for v in werte) or bool(BEDEUTUNG_TITEL.search(titel or ""))


def ist_zaehl(v):
    return bool(ZAEHL.match((v or "").strip()))


# ── Nagel-/Formwortschatz (24.09.) ──────────────────────────────────────────────────────────────────────────────
FORM = {"short": "Kurz", "long": "Lang", "square": "Eckig", "almond": "Mandel", "oval": "Oval", "ellipse": "Oval",
        "prolate": "Länglich", "round": "Rund", "coffin": "Ballerina", "ballerina": "Ballerina", "stiletto": "Stiletto"}
OBERFL = {"frosted": "matt", "matte": "matt", "matt": "matt", "glossy": "glänzend", "shiny": "glänzend", "transparent": "transparent"}
FUELL_W = {"surface", "size", "and", "&"}
GROESSENWORT = {"small": "S", "medium": "M", "large": "L"}   # nur weg, wenn es den Buchstaben daneben bestätigt


def ausfuehrung(wert):
    """«Short Ellipse XS» → «Kurz Oval · XS»; None, sobald ein Token nicht im Wortschatz steht."""
    toks = [t for t in TOK.split((wert or "").strip()) if t]
    tl = [t.lower() for t in toks]
    groesse_ = [t.upper() for t in toks if re.fullmatch(GR, t.upper())]
    if len(groesse_) > 1:
        return None
    g = groesse_[0] if groesse_ else None
    teile, i = [], 0
    while i < len(tl):
        t = tl[i]
        if re.fullmatch(GR, t.upper()):
            i += 1; continue
        if t == "extra" and i + 1 < len(tl) and tl[i + 1] == "long":
            teile.append("Extralang"); i += 2; continue
        if t == "extra" and i + 1 < len(tl) and tl[i + 1] in ("small", "large") and g in ("XS", "XL"):
            i += 2; continue
        if t in GROESSENWORT:
            if g and GROESSENWORT[t] == g:
                i += 1; continue
            if t == "medium":
                teile.append("Mittel"); i += 1; continue
            return None
        if t in FUELL_W:
            i += 1; continue
        if re.fullmatch(r"\d{1,3}mm", t):
            teile.append(t[:-2] + " mm"); i += 1; continue
        if t in FORM:
            teile.append(FORM[t]); i += 1; continue
        if t in OBERFL:
            teile.append(OBERFL[t]); i += 1; continue
        if t in NUR_MODIFIKATOR and i + 1 < len(tl):
            f = farbe(f"{toks[i]} {toks[i + 1]}")
            if f:
                teile.append(f); i += 2; continue
        f = farbe(toks[i])
        if f:
            teile.append(f); i += 1; continue
        return None
    if not teile:
        return g
    return " ".join(teile) + (f" · {g}" if g else "")


# ── Stecker ─────────────────────────────────────────────────────────────────────────────────────────────────────
STECKER_TEIL = re.compile(r"^(?:(?:EU|US|UK|AU|JP|KR|CN|BR|IN|AR|ZA)(?:\s*-?\s*(?:plug|standard|regulation|regulatory|gauge))?"
                          r"|euro\s*plug|europlug|european(?:\s+standard)?(?:\s+plug)?|eu\s+standard(?:\s+plug)?"
                          r"|(?:american|british|australian|european|uk|us|au|eu|japanese|korean|chinese)\s+"
                          r"(?:standard|regulatory|regulation|gauge|regular|rule|specification)?\s*plug"
                          r"|(?:american|british|australian|european)\s+(?:standard|regulation|regulatory|gauge)"
                          r"|(?:us|uk|au|eu)\s*plug)$", re.I)
STECKER_EU = re.compile(r"^(?:eu|euro\s*plug|europlug|european.*|eu\s*(?:-?\s*)?(?:plug|standard|regulation|gauge).*)$", re.I)


STECKER_WORT = re.compile(r"(?<![\w])(?:(?:european|american|british|australian|japanese|korean)\s+(?:standard|regulatory|regulation"
                          r"|gauge|rule|specification)(?:\s+plug)?|(?:eu|us|uk|au)(?:\s*-?\s*(?:plug|standard|regulation|gauge))?"
                          r"|euro\s*plug|europlug)(?![\w])", re.I)


def stecker_im_wort(vs, keys):
    """Stecker als Wortgruppe INNERHALB eines Teils: jeder Schlüssel genau eine Fundstelle → EU-Varianten, Fundstelle weg."""
    treffer = [STECKER_WORT.findall(k) for k in keys]
    if not all(len(t) == 1 for t in treffer):
        return vs, keys, 0
    nv, nk = [], []
    for v, k, t in zip(vs, keys, treffer):
        if STECKER_EU.match(t[0].strip()):
            rest = re.sub(r"\s+", " ", STECKER_WORT.sub(" ", k, count=1)).strip(" -")
            nv.append(v); nk.append(rest or "EU")
    if not nv:
        return None, None, "kein EU-Stecker bei CJ"
    return nv, nk, len(vs) - len(nv)


def stecker_zwilling(vs, keys):
    """29.12.2026, Gesichtssauna 15449…: CJ beschriftet gemischt («Violet», «Violet US», «Violet EU»). Hat jeder Name ohne Stecker eine
    Ausführung mit EU-Stecker, bleiben nur die EU-Ausführungen; sonst stünde «Violett» ohne Stecker neben «Violett · EU» zur Wahl.
    → (vs, keys, n) | (None, None, grund) | unverändert, wenn es keinen EU-Schlüssel gibt oder jeder Schlüssel einen Stecker trägt."""
    def rest(k):
        return re.sub(r"[\s-]+", " ", STECKER_WORT.sub(" ", k)).strip().lower()
    t = [STECKER_WORT.findall(k) for k in keys]
    eu = {rest(k) for k, x in zip(keys, t) if len(x) == 1 and STECKER_EU.match(x[0].strip())}
    if not eu or all(t) or not all(re.search(r"[a-zäöü]{3}", e) for e in eu):      # «38» neben «EU 38» ist eine Grösse
        return vs, keys, 0
    if any(not x and rest(k) not in eu for k, x in zip(keys, t)):
        return None, None, "Stecker nur bei einem Teil der Ausführungen, EU-Ausführung fehlt"
    nv, nk = [], []
    for v, k, x in zip(vs, keys, t):
        if len(x) == 1 and STECKER_EU.match(x[0].strip()):
            nv.append(v); nk.append(re.sub(r"\s+", " ", STECKER_WORT.sub(" ", k)).strip(" -"))
    return nv, nk, len(vs) - len(nv)


def stecker_filtern(vs, keys):
    """Teilt jeden Schlüssel am Bindestrich; trägt JEDER genau einen Stecker-Teil, bleiben nur EU-Varianten.
    → (vs, keys, n_gefiltert) | (None, None, grund) | unverändert, wenn kein Stecker-Teil vorkommt."""
    teile = [[t.strip() for t in (k or "").split("-")] for k in keys]
    hat = [[i for i, t in enumerate(ts) if STECKER_TEIL.match(t)] for ts in teile]
    if not any(hat):
        return vs, keys, 0
    if not all(len(h) == 1 for h in hat):
        return None, None, "Stecker-Teil nicht in jedem Schlüssel genau einmal"
    nv, nk = [], []
    for v, ts, h in zip(vs, teile, hat):
        if STECKER_EU.match(ts[h[0]]):
            rest = [t for i, t in enumerate(ts) if i != h[0]]
            nv.append(v); nk.append("-".join(rest) if rest else "EU")
    if not nv:
        return None, None, "kein EU-Stecker bei CJ"
    return nv, nk, len(vs) - len(nv)


# ── Zerlegen + Dimensionen übersetzen ───────────────────────────────────────────────────────────────────────────
def zerlege(keys):
    """Liste von Teil-Tupeln. Gleich viele Bindestrich-Teile in ALLEN Schlüsseln → je Teil eine Dimension, sonst EINE.
    «Type-C»/«T-Shirt» in nur einem Schlüssel verschiebt die Zählung → dann ganzer Schlüssel = eine Dimension."""
    teile = [[t.strip() for t in (k or "").split("-")] for k in keys]
    n = {len(ts) for ts in teile}
    if len(n) == 1 and all(all(ts) for ts in teile):
        return [tuple(ts) for ts in teile]
    return [((k or "").strip(),) for k in keys]


def _gemeinsam_kuerzen(werte, vorne=True, hinten_=True):
    """Gleiche Vorder-/Hinterwörter aller Werte weg («Chenille No.1 color-…» → «No.1 color»). Wörter, nicht Zeichen.
    Drei Formen (beide Seiten / nur vorn / nur hinten): «8901 Dark Brown» / «8901 Light Brown» braucht NUR vorn —
    beidseitig blieben «Dark»/«Light» ohne Grundfarbe übrig."""
    toks = [[t for t in re.split(r"\s+", w.strip()) if t] for w in werte]
    vorn = 0
    while vorne and all(len(ts) > vorn + 1 for ts in toks) and len({ts[vorn].lower() for ts in toks}) == 1:
        vorn += 1
    hinten = 0
    while hinten_ and all(len(ts) > vorn + hinten + 1 for ts in toks) and len({ts[-1 - hinten].lower() for ts in toks}) == 1:
        hinten += 1
    return [" ".join(ts[vorn:len(ts) - hinten]) for ts in toks]


def _eindeutig(xs):
    return len({x.lower() for x in xs}) == len(xs) and all(xs)


# 28.12.2026: «yards» ist bei Kinderschuhen die Grösse (码), bei Bändern, Garn und Stoff die Länge («10yards» wurde «Gr. 10» bzw. «10 Stück»)
HAND_DATEI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "auswahl_hand.json")


def hand_filter(pid, vs, hand=None):
    """28.12.2026 Handentscheide (data/auswahl_hand.json): → (Varianten ohne die gesperrten, None) oder (None, Grund), wenn der Artikel keine Auswahl bekommen soll."""
    if hand is None:
        hand = json.load(open(HAND_DATEI, encoding="utf-8"))
    h = hand.get(str(pid).split("/")[-1])
    if not h:
        return vs, None
    if h.get("aus"):
        return None, "Handentscheid: " + h["aus"]
    r = re.compile(h["weg"], re.I); rest = [v for v in vs if not r.search(v.get("variantKey") or "")]
    return (rest, None) if rest else (None, "Handentscheid: keine Ausführung übrig")


def hand_auswahl(pid, vs, hand=None):
    """28.12.2026 fertige Handbezeichnungen: {"auswahl": [Name | [Namen], {variantKey: Wert | [Werte]}]} → op wie plane_optionen oder None. Nicht genannte Ausführungen entfallen."""
    if hand is None:
        hand = json.load(open(HAND_DATEI, encoding="utf-8"))
    h = (hand.get(str(pid).split("/")[-1]) or {}).get("auswahl")
    if not h:
        return None
    namen = h[0] if isinstance(h[0], list) else [h[0]]; W = {k: tuple(x if isinstance(x, list) else [x]) for k, x in h[1].items()}
    zeilen = [(v, W[v.get("variantKey")]) for v in vs if v.get("variantKey") in W]
    listen = [list(dict.fromkeys(z[1][i] for z in zeilen)) for i in range(len(namen))]
    if len({z[1] for z in zeilen}) != len(zeilen) or any(len(z[1]) != len(namen) for z in zeilen) or any(len(l) < 2 or not _eindeutig(l) or max(map(len, l)) > 32 for l in listen):
        raise ValueError(f"Handauswahl {pid} passt nicht: {len(zeilen)} Zeilen, {listen}")
    return {"optionen": list(zip(namen, listen)), "zeilen": zeilen, "stecker_gefiltert": 0, "ki": False}


def hand_einzel(pid, vs, hand=None):
    """28.12.2026 {"nur": variantKey}: Ohne verständliche Auswahl wird genau EINE Ausführung verkauft (die das Hauptbild zeigt) → deren CJ-Zeile oder None.
    Fehlt der Name bei CJ oder steht er doppelt da, ist das ein Fehler, kein Rückfall auf die erste Ausführung."""
    if hand is None:
        hand = json.load(open(HAND_DATEI, encoding="utf-8"))
    name = (hand.get(str(pid).split("/")[-1]) or {}).get("nur")
    if not name:
        return None
    z = [v for v in vs if (v.get("variantKey") or "").strip() == name.strip()]
    if len(z) != 1:
        raise ValueError(f"Einzelausführung {pid}: «{name}» steht {len(z)}× bei CJ")
    return z[0]


METERWARE = re.compile(r"(?<![a-zäöü])(?:band|bänder)(?![a-zäöü])|(?:rips|satin|schmuck|geschenk|zier|spitzen|gummi|klebe|webe|bastel|transfer|samt)-?b[aä]nd|garn|kordel|borte|schnur|meterware|stoffrolle", re.I)


def dim_de(werte, titel=""):
    """Distinkte Werte EINER Dimension → (name, [übersetzt]) | None. Reihenfolge bleibt."""
    y = [re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*yards?", (w or "").strip(), re.I) for w in werte]
    if all(y) and METERWARE.search(titel or ""):
        return "Länge", [f"{float(m[1].replace(',', '.')) * 0.9144:.0f} m ({m[1]} Yards)" for m in y]
    formen = []
    for k in (list(werte), _gemeinsam_kuerzen(werte), _gemeinsam_kuerzen(werte, hinten_=False),
              _gemeinsam_kuerzen(werte, vorne=False)):
        if k not in formen:
            formen.append(k)
    for nr, kandidat in enumerate(formen):
        # Nach dem Kürzen nur noch Zahlen («104 key» → «104»): das weggekürzte Wort trug die Bedeutung — keine «Modell N»
        nur_zahl_gekuerzt = nr > 0 and all(re.fullmatch(r"\d+(?:[.,]\d+)?", w) for w in kandidat)
        f = [farbe(w) for w in kandidat]
        if all(f) and _eindeutig(f):
            return "Farbe", f
        g = [groesse(w) for w in kandidat]
        if all(g) and _eindeutig(g):
            return "Grösse", g
        if GEWINDE_TITEL.search(titel or "") and all(GEWINDE.match(w.strip()) for w in kandidat) and _eindeutig([w.strip().upper() for w in kandidat]):
            return "Gewinde", ["M" + GEWINDE.match(w.strip()).group(1) for w in kandidat]
        if FORMAT_TITEL.search(titel or "") and all(FORMAT.match(w.strip()) for w in kandidat) and _eindeutig([w.strip().upper() for w in kandidat]):
            return "Format", [w.strip().upper() for w in kandidat]
        m = [mass(w) for w in kandidat]
        if all(m) and _eindeutig([x[0] for x in m]):
            namen = {x[1] for x in m}
            return (namen.pop() if len(namen) == 1 else "Grösse"), [x[0] for x in m]
        # reine Zahlen: Konfektions-/Schuhgrösse (EU 16–60) oder Körpergrösse (80–190), Ringgrösse bei «Ring»
        if all(re.fullmatch(r"\d{1,3}(?:[.,]5)?", w) for w in kandidat) and _eindeutig(kandidat) and not BEDEUTUNG_TITEL.search(titel or ""):
            zs = [float(w.replace(",", ".")) for w in kandidat]
            if all(16 <= z <= 60 for z in zs) or all(80 <= z <= 190 for z in zs) or (
                    re.search(r"\bring", titel, re.I) and all(3 <= z <= 14 for z in zs)):
                return "Grösse", [w.replace(",", ".") for w in kandidat]
        if nur_zahl_gekuerzt:
            continue
        nummern_ok = not nummer_verliert(werte, titel)
        if all(ist_zaehl(w) for w in kandidat) and _eindeutig(kandidat):
            buchst = [ZAEHL.match(w.strip()) for w in kandidat]
            if all(re.fullmatch(r"[A-H]", (b.group(1) or b.group(2) or "")) for b in buchst):
                return "Typ", [f"Typ {(b.group(1) or b.group(2)).upper()}" for b in buchst]
            if nummern_ok:
                return "Modell", [f"Modell {i + 1}" for i in range(len(kandidat))]
        if all(re.fullmatch(r"[A-Ha-h]", w) for w in kandidat) and _eindeutig(kandidat):
            return "Typ", [f"Typ {w.upper()}" for w in kandidat]
        if nummern_ok and sum(ist_code(w) for w in kandidat) >= 2 and all(ist_code(w) or groesse(w) for w in kandidat) and _eindeutig(kandidat):
            return "Modell", [f"Modell {i + 1}" for i in range(len(kandidat))]
        if nummern_ok and all(CODE.match(w.replace(" ", "")) and not EINHEIT.search(w) for w in kandidat) and _eindeutig(kandidat) \
                and any(re.search(r"\d", w) for w in kandidat):
            return "Modell", [f"Modell {i + 1}" for i in range(len(kandidat))]
        a = [ausfuehrung(w) for w in kandidat]
        if all(a) and _eindeutig(a):
            if all(GR_VOLL.match(x) for x in a):
                return "Grösse", a
            return "Ausführung", a
    return None


GROESSEN_TOKEN = {"small", "medium", "middle", "large", "big", "mini", "plus", "size", "sized", "extra"}


def farbe_groesse_trennen(werte):
    """Ein-Teil-Werte «Black Large», «Small Size Black», «Navy Blue Small», «Blue S», «Black 15inches», «Orange 56mm»
    → ([(Farbe, Grösse)], dimname) | None. Grösse = Grössenwort/-kürzel ODER genau ein Mass-Token."""
    out, namen = [], set()
    for w in werte:
        toks = [t for t in re.split(r"\s+", w.strip()) if t]
        gtoks = [t for t in toks if t.lower() in GROESSEN_TOKEN or GR_VOLL.match(t)]
        mtoks = [t for t in toks if mass(t)]
        if gtoks and not mtoks:
            ftoks = [t for t in toks if t not in gtoks]
            g, name = groesse(" ".join(gtoks)), "Grösse"
        elif len(mtoks) == 1 and not gtoks:
            ftoks = [t for t in toks if t not in mtoks]
            g, name = mass(mtoks[0])
        else:
            return None
        f = farbe(" ".join(ftoks)) if ftoks else None
        if not f or not g:
            return None
        out.append((f, g)); namen.add(name)
    # 28.12.2026: «Black Small» neben «Khaki S» ist dieselbe Grösse in zwei Schreibweisen — nur zusammenlegen, wenn keine Farbe beide führt
    gleich = {"S": "Klein", "M": "Mittel", "L": "Gross"}
    if {g for _, g in out} & set(gleich.values()):
        neu = [(f, gleich.get(g, g)) for f, g in out]
        if len(set(neu)) == len(set(out)):
            out = neu
    return (out, namen.pop() if len(namen) == 1 else "Grösse")


_GR_FOLGE = ["XXS", "XS", "S", "M", "L", "XL", "XXL", "2XL", "XXXL", "3XL", "4XL", "5XL", "6XL", "7XL"]
_WORT_FOLGE = ["Mini", "Sehr klein", "Klein", "Mittel", "Gross", "Sehr gross", "Übergrösse"]


def groessen_rang(w):
    """Sortierschlüssel: (Art, Wert). Art 9 = unbekannt (dann wird nicht umsortiert)."""
    t = (w or "").strip()
    if t.upper() in _GR_FOLGE:
        return (0, {"XXL": 6.5, "XXXL": 8.5}.get(t.upper(), _GR_FOLGE.index(t.upper())))
    if t in _WORT_FOLGE:
        return (1, _WORT_FOLGE.index(t))
    m = re.match(r"^(?:Gr\. )?(\d+(?:\.\d+)?)", t)
    if m:
        return (2, float(m.group(1)))
    return (9, 0)


OPTION_NAMEN = ("Farbe", "Grösse", "Ausführung", "Modell", "Typ", "Motiv", "Variante", "Volumen", "Länge", "Menge",
                "Gewicht", "Leistung", "Akku", "Spannung", "Speicher", "Material", "Muster", "Stil")
KI_NAMEN = {"Farbe", "Grösse", "Ausführung", "Modell", "Typ", "Motiv", "Variante", "Volumen", "Länge", "Menge", "Material",
            "Muster", "Stil", "Form", "Set"}


def plane_optionen(vs, titel="", ki=None):
    """vs = CJ-Varianten (dicts mit variantKey). ki(titel, [[werte…], …]) → [(name, [werte…]) | None, …] oder None."""
    keys = [(v.get("variantKey") or "").strip() for v in vs]
    if not all(keys):
        return None, "CJ-Variante ohne variantKey"
    vs2, keys2, n_st = stecker_zwilling(vs, keys)
    if vs2 is None:
        return None, n_st
    if not n_st:
        vs2, keys2, n_st = stecker_filtern(vs, keys)
        if vs2 is None:
            return None, n_st
    if not n_st:
        vs2, keys2, n_st = stecker_im_wort(vs2, keys2)
        if vs2 is None:
            return None, n_st
    if len(vs2) < 2:
        return {"optionen": [], "zeilen": [(vs2[0], ())], "stecker_gefiltert": n_st, "ki": False}, None
    tup = zerlege(keys2)
    ndim = len(tup[0])
    # 28.12.2026: «small» und «Small» sind derselbe Wert (erste Schreibweise gilt) — nur, wenn dadurch keine zwei Varianten zusammenfallen
    erst = [{} for _ in range(ndim)]
    for t in tup:
        for i, x in enumerate(t):
            erst[i].setdefault(x.lower(), x)
    eins = [tuple(erst[i][x.lower()] for i, x in enumerate(t)) for t in tup]
    if len(set(eins)) == len(set(tup)):
        tup = eins
    dims = [[t[i] for t in tup] for i in range(ndim)]
    dims = [d for d in dims if len({x.lower() for x in d}) > 1]              # konstante Teile weg
    if not dims:
        return None, f"Schlüssel nach dem Kürzen nicht unterscheidbar: {keys2[:4]}"
    # Ein-Teil-Mischwerte «Black Large» → Farbe + Grösse
    if len(dims) == 1:
        distinct = list(dict.fromkeys(dims[0]))
        fg = farbe_groesse_trennen(distinct)
        if fg and len({a for a, _ in fg[0]}) > 1 and len({b for _, b in fg[0]}) > 1:
            m = dict(zip(distinct, fg[0]))
            dims = [[m[x][0] for x in dims[0]], [m[x][1] for x in dims[0]]]
            # schon deutsch → als «fertige» Dimensionen markieren
            return _zusammensetzen(vs2, dims, [("Farbe", None), (fg[1], None)], n_st, titel, ki)
    return _zusammensetzen(vs2, dims, [None] * len(dims), n_st, titel, ki)


MASS_OHNE = re.compile(r"^\d+(?:[.,]\d+)?(?:\s*×\s*\d+(?:[.,]\d+)?){1,2}$")
MASS_MIT = re.compile(r"^\d+(?:[.,]\d+)?(?:\s*×\s*\d+(?:[.,]\d+)?){1,2}\s?(cm|mm|m)$")


def einheit_angleichen(werte):
    """{«51×66»: «51×66 cm»}, wenn die übrigen Masse der Liste genau EINE Einheit tragen; sonst {}."""
    einh = {MASS_MIT.match(w).group(1) for w in werte if MASS_MIT.match(w)}
    if len(einh) != 1:
        return {}
    u = einh.pop()
    return {w: f"{w} {u}" for w in werte if MASS_OHNE.match(w)}


def _zusammensetzen(vs, dims, fertig, n_st, titel, ki):
    if len(dims) > 3:
        return None, f"{len(dims)} Dimensionen — Shopify erlaubt drei"
    namen, abb, offen, ki_benutzt = [None] * len(dims), [None] * len(dims), [], False
    for i, d in enumerate(dims):
        distinct = list(dict.fromkeys(d))
        if fertig[i]:
            namen[i] = fertig[i][0]; abb[i] = {x: x for x in distinct}; continue
        r = dim_de(distinct, titel)
        if r:
            namen[i] = r[0]; abb[i] = dict(zip(distinct, r[1]))
        else:
            offen.append(i)
    if offen:
        if ki is None:
            return None, "Werte nicht im Wortschatz: " + " | ".join(str(list(dict.fromkeys(dims[i]))[:4]) for i in offen)
        antwort = ki(titel, [list(dict.fromkeys(dims[i])) for i in offen])
        if not antwort or len(antwort) != len(offen) or any(a is None for a in antwort):
            return None, "KI-Übersetzung fehlt/abgelehnt: " + " | ".join(str(list(dict.fromkeys(dims[i]))[:4]) for i in offen)
        for i, (name, werte) in zip(offen, antwort):
            distinct = list(dict.fromkeys(dims[i]))
            namen[i] = name; abb[i] = dict(zip(distinct, werte))
        ki_benutzt = True
    # 28.12.2026: übersetzt überall derselbe Wert («1and8G» / «1 8G» = 1 GB + 8 GB) → keine Auswahl, Dimension weg (Rest muss eindeutig bleiben)
    behalten = [i for i in range(len(dims)) if len({w.lower() for w in abb[i].values()}) > 1]
    if behalten and len(behalten) < len(dims):
        dims, namen, abb, fertig = [[x[i] for i in behalten] for x in (dims, namen, abb, fertig)]
    # 09.10.2026: CJ schreibt dieselbe Masszahl mal mit, mal ohne Einheit («51x66cm», «51x66» beim Himmelblau) → die
    # Auswahl zeigte «51×66 cm» UND «51×66». Masse ohne Einheit bekommen die EINE Einheit der Liste — nur, wenn dadurch
    # keine zwei CJ-Varianten zusammenfallen.
    for i in range(len(dims)):
        if fertig[i]:
            continue
        erg = einheit_angleichen(list(abb[i].values()))
        if erg:
            kand = {x: erg.get(w, w) for x, w in abb[i].items()}
            test = {tuple((kand if k == i else abb[k])[dims[k][j]] for k in range(len(dims))) for j in range(len(vs))}
            if len(test) == len({tuple(dims[k][j] for k in range(len(dims))) for j in range(len(vs))}):
                abb[i] = kand
    # Optionsnamen eindeutig machen (zwei «Farbe»-Dimensionen: die zweite heisst «Ausführung», dann «Variante»)
    gesehen = set()
    for i, n in enumerate(namen):
        if n in gesehen:
            for alt in ("Ausführung", "Variante", "Modell", "Typ"):
                if alt not in gesehen and alt not in namen[i + 1:]:
                    namen[i] = alt; break
            else:
                return None, f"Optionsnamen nicht eindeutig: {namen}"
        gesehen.add(namen[i])
    zeilen = []
    for j, v in enumerate(vs):
        zeilen.append((v, tuple(abb[i][dims[i][j]] for i in range(len(dims)))))
    if len({z[1] for z in zeilen}) != len(zeilen):
        return None, "zwei CJ-Varianten ergäben dieselbe Auswahl"
    optionen = [(namen[i], list(dict.fromkeys(abb[i][x] for x in dims[i]))) for i in range(len(dims))]
    # Grössen in Grössenfolge (S, M, L statt CJ-Reihenfolge «L, XL, M») — aber nur, wenn die erste Kombination aller
    # Optionen bei CJ existiert: productOptionsCreate hängt die Ursprungsvariante an die erste Kombination (08.10.2026).
    neu = [(n, sorted(ws, key=groessen_rang) if n == "Grösse" and all(groessen_rang(w)[0] < 9 for w in ws) else ws)
           for n, ws in optionen]
    if neu != optionen and tuple(ws[0] for _, ws in neu) in {z[1] for z in zeilen}:
        optionen = neu
    elif neu != optionen:
        # erste Kombination fehlt bei CJ → die Grösse der ersten CJ-Variante bleibt vorn, der Rest geordnet (die ersten
        # Werte der übrigen Optionen sind ohnehin die der ersten CJ-Variante — dict.fromkeys in Zeilenfolge)
        erste, alt = zeilen[0][1], optionen
        optionen = []
        for i, (n, ws) in enumerate(alt):
            if n == "Grösse" and all(groessen_rang(w)[0] < 9 for w in ws):
                ws = [erste[i]] + sorted([w for w in ws if w != erste[i]], key=groessen_rang)
            optionen.append((n, ws))
        if tuple(ws[0] for _, ws in optionen) not in {z[1] for z in zeilen}:
            optionen = alt
    for n, ws in optionen:
        if not _eindeutig(ws) or any(len(w) > 40 for w in ws):
            return None, f"Werte der Option {n} nicht eindeutig/zu lang: {ws[:4]}"
    return {"optionen": optionen, "zeilen": zeilen, "stecker_gefiltert": n_st, "ki": ki_benutzt}, None


# ── Sprachmodell (nur für Reste) ────────────────────────────────────────────────────────────────────────────────
KI_LEDGER = os.path.join(os.path.dirname(HIER), "dropship", "_auswahl_uebersetzt.jsonl")
EN_REST = re.compile(r"\b(?:with|without|and|or|size|sized|colou?r|style|pcs|pieces?|black|white|red|blue|green|yellow|grey|gray"
                     r"|purple|brown|silver|golden|light|dark|deep|small|large|big|single|double|package|bag|cover|edition"
                     r"|upgraded|classic|fashion|sports?|plug|cushion|seat|pillow|core|basket|pendant|no|type|set of)\b",
                     re.I)
CJK = re.compile(r"[぀-ヿ㐀-鿿가-힯]")


def _zahlen(s):
    return sorted(re.sub(r"[.,]0+$", "", z.replace(",", ".")) for z in re.findall(r"\d+(?:[.,]\d+)?", s or ""))


def _mal(s):
    return len(re.findall(r"\d\s*[x×*]\s*\d", s or "", re.I))


def _bereich(s):
    return bool(re.search(r"\d\s*(?:to|~|–|bis)\s*\d|\d\s*(?:to|~)\s*\d", s or "", re.I))


def normalisiere_ki(name, werte):
    """Sonderzeichen-Bindestriche (U+2010–2015) → «-», «Grosse» → «Grösse» (das Modell schreibt ss auch im Namen)."""
    name = {"Grosse": "Grösse", "Groesse": "Grösse", "Size": "Grösse", "Color": "Farbe"}.get(name, name)
    werte = [re.sub(r"[\u2010\u2011\u2012\u2013\u2014\u2015](?=\S)", "-", str(w)).strip() for w in werte]
    werte = [re.sub(r"(\d)-(\d)", r"\1–\2", w) for w in werte]          # Zahlenbereich mit Halbgeviertstrich
    werte = [w.replace("ß", "ss") for w in werte]                          # Schweizer Schreibweise
    # «Gruen»/«Matchagruen»/«Tuerkis» → ü: die Schweiz schreibt ss, aber ü bleibt (10.10.: 4 Listen «Farbe fehlt» abgelehnt)
    werte = [re.sub(r"(?i)(gr|t)ue(n|rkis)", lambda m: m.group(1) + ("Ü" if m.group(0)[len(m.group(1))].isupper() else "ü")
                    + m.group(2), w) for w in werte]
    werte = [re.sub(r"\s*·\s*", " · ", w) for w in werte]                   # «Hase·Lila» → «Hase · Lila»
    werte = [re.sub(r"(\d)\s*(cm|mm|ml|kg)\b", lambda m: f"{m.group(1)} {m.group(2).lower()}", w, flags=re.I) for w in werte]
    return name, werte


# Wörtlich übersetzte Farb- und Bauteilnamen (31.12.2026: «Reis» statt Beige bei 24 Artikeln, «Mitesser-Set» statt schwarzer Totenkopf).
# (englisches Muster, deutsches Unsinnswort, was es heisst); Kochsachen und Pflegegeräte behalten ihr Wort.
SINNFEHLER = [(re.compile(o, re.I), re.compile(w, re.I), g) for o, w, g in (
    (r"\brice\b(?!\s*(?:cook|spoon|bowl|ball|paddle|pot|cake|dumpling|mou?ld|bucket|box|washer|dispenser|shop|restaurant))", r"(?<![a-zäöü])reis(?![a-zäöü])", "«Rice» ist die Farbe Beige"),
    (r"\b(?:flesh|meat)\b(?!\s*(?:grinder|fork|tenderi|hammer|claw|knife|ball|shop|slicer))", r"fleisch", "«Flesh» ist ein Hautton"),
    (r"\bblack\s?heads?\b(?!\s*(?:remov|vacuum|suction|clean|extract|needle|tool|instrument|mask))", r"mitesser", "«Black head» ist ein schwarzes Kopfteil"),
    (r"\btablets?\b", r"tabletten", "«Tablet» ist ein Glas, eine Platte oder ein Gerät"),
    (r"\bleather\s?(?:pink|powder|red)\b|\bskin\s?red\b", r"leder|haut", "«Leather pink/red» ist Altrosa, kein Leder"),
    (r"\bpurple\s?cashmere\b|\braw\s?velvet\b", r"kaschmir|samt|velvet|lila", "«Purple cashmere» ist Taupe, «Raw velvet» ein Naturton"),
    (r"\bxingx\b", r"xingx", "«XINGX» heisst Sterne"),
    (r"\bnatural\s(?:black|white|blue|green|brown|gr[ae]y|red|gold(?:en)?|coffee|purple|pink)\b.*\b(?:surface|face|noodles?|(?:steel|leather)\s?(?:belt|strap|band))\b", r"holz|natur", "«Natural» ist bei Uhren die Stahlfarbe, also Silber; «surface/noodles» ist das Zifferblatt"),
    (r"^crack(?:ed)?\b", r"\briss", "«Crack» ist ein Muster, also Crackle-Optik"),
    (r"\b(?:hot\s?)?dr?ill\b(?!\s*(?:bit|press|chuck|hole|adapter|sleeve|machine|holder|brush|set))|\bdrill\s?buckle\b", r"bohr", "«Drill» bei Kleidung und Schmuck ist Strass"),
    (r"\b(?:jin|catt(?:y|ies))\b", r"(?<![a-zäöü])jin(?![a-zäöü])", "1 Jin = 0,5 kg, umrechnen"))]


def pruefe_ki(original, name, werte):
    """Harte Prüfung einer KI-Übersetzung → None (gut) oder Grund."""
    if name not in KI_NAMEN:
        return f"Optionsname {name!r} nicht erlaubt"
    if not isinstance(werte, list) or len(werte) != len(original):
        return "Anzahl stimmt nicht"
    if not _eindeutig([str(w).strip() for w in werte]):
        return "Werte nicht eindeutig"
    for o, w in zip(original, werte):
        w = str(w).strip()
        if not w or len(w) > 32 or CJK.search(w) or "ß" in w:
            return f"Wert ungültig: {w!r}"
        if _zahlen(o) != _zahlen(w):
            return f"Zahl verändert: {o!r} → {w!r}"
        # «Width 45cm Height 130cm» → «45×130 cm» ist richtig (Masse benannt statt mit x) — sonst bleibt «×» wie es war
        if _mal(o) != _mal(w) and not (_mal(w) > _mal(o) and re.search(r"\b(?:width|height|length|depth|wide|high|long|"
                                                                    r"diameter|thick(?:ness)?)\b", o, re.I)):
            return f"Mass-«×» verändert: {o!r} → {w!r}"
        if _bereich(o) and not _bereich(w):
            return f"Bereich ging verloren: {o!r} → {w!r}"
        for muster, unsinn, sinn in SINNFEHLER:
            if muster.search(o) and unsinn.search(w):
                return f"wörtlich übersetzt: {w!r}, {sinn}"
        if EN_REST.search(w):
            return f"englisches Restwort: {w!r}"
        # wörtlich übernommene Originalwörter sind unübersetzt — ausser Kürzel (USB, LED), Codes und gleich geschriebene
        orig_w = {t.lower() for t in re.findall(r"[A-Za-zÄÖÜäöü']+", o)}
        for t in re.findall(r"[A-Za-zÄÖÜäöü']+", w):
            if len(t) >= 3 and t.lower() in orig_w and not t.isupper() and t.lower() not in GLEICH_DE \
                    and not schon_deutsch(t):
                return f"englisches Restwort {t!r} in {w!r}"
        # jede Grundfarbe des Originals muss übersetzt drinstehen (Familie: «Purple» = Lila ODER Violett)
        for t in re.split(r"[\s\-/]+", o.lower()):
            fam = FAMILIE.get(t)
            if fam and not any(s in w.lower() for s in fam):
                return f"Farbe {t!r} fehlt in {w!r}"
    return None


# Wörter, die im Deutschen gleich geschrieben werden (dürfen aus dem Original übernommen werden)
GLEICH_DE = {"generation", "version", "edition", "khaki", "beige", "orange", "pink", "gold", "mini", "set", "oval", "transparent", "leopard", "camel", "nude",
             "bordeaux", "champagne", "lavendel", "magenta", "indigo", "taupe", "fuchsia", "bronze", "platin", "titan", "classic",
             "premium", "standard", "pro", "max", "plus", "basic", "deluxe", "sport", "auto", "baby", "kids", "cartoon",
             "panda", "koala", "dinosaur", "tiger", "zebra", "lama", "alpaka", "flamingo", "einhorn", "unicorn", "elefant",
             "rose", "lotus", "jasmin", "vanille", "kaktus", "kakadu", "pinguin", "delfin", "hamster", "film", "led", "usb",
             "hd", "rgb", "ring", "bluetooth", "wifi", "smart", "mix", "neon", "metall", "nylon", "polyester", "silikon",
             "upgrade", "highlight", "laser", "turbo", "mini", "power", "display", "touch", "spray", "gel",
             "velvet", "denim", "jeans", "leder", "holz", "bambus", "edelstahl", "kristall", "glitter", "satin", "rattan",
             "monster", "robot", "roboter", "astronaut", "safari", "comic", "emoji", "boho", "vintage", "retro",
             # 10.10.2026: im KI-Ledger zu Unrecht als «englisches Restwort» abgelehnt — im Deutschen gleich geschrieben (Duden)
             # oder feste Eigennamen, die die Kundin so kennt. NICHT hier: Body (Kleid ODER Gehäuse), Roland (罗兰 = Violett),
             # Pinyin-Reste (Xuan, Fanghua, Huayu, Penglai), Splicing, Crazy, Mason, Macron — die bleiben abgelehnt.
             "box", "pedal", "avocado", "wok", "taro", "wolf", "sakura", "digital", "polaroid", "osmanthus", "apricot",
             "jacquard", "sand", "futon", "elegant", "beagle", "neutral", "extra", "greige", "oolong", "hand",
             "morandi", "kanagawa", "tiangong",
             "giraffe", "gorilla", "lemur", "husky", "schnauzer", "massage", "taxi", "aloe", "vera", "opal", "amethyst"}   # 28.12.2026: von Hand gelesen, auf Deutsch gleich

# Schon deutsch im Original (CJ liefert manche Werte deutsch: «Schwarz», «Grün geblümt», «Dunkelkaffeebraun», «Gepunktet»)
# — exakter Treffer im eigenen Farbwortschatz oder ein Kompositum, das GANZ aus deutschen Teilen besteht und auf einen
# Farbstamm endet. Nie «endet auf» allein: Carrot endet auf «rot», Parrot auch («car»/«par» sind keine deutschen Teile).
_DE_STAMM = {w.lower() for w in farblexikon.BASIS} | {w.lower() for w in farblexikon.DE_SOLO}
_DE_FARBWORT = (_DE_STAMM | {v.lower() for v in FARBE_EXTRA.values()} | {v.lower() for v in farblexikon.EN2DE.values()})
_DE_TEIL = (_DE_FARBWORT | {v.lower() for v in farblexikon.MODIFIER.values()}
            | {"dunst", "nebel", "rauch", "himmel", "marine", "wein", "senf", "moos", "eis", "puder", "kaffee", "königs",
               "koenigs", "mitternachts", "zucker", "alt", "zart", "tief", "stein", "erd", "sand", "schoko", "kirsch", "pastell"})
_DE_MUSTER = {"gepunktet", "gestreift", "kariert", "einfarbig", "meliert", "bedruckt", "gemustert", "geblümt", "uni"}


def _de_kompositum(tl):
    """«dunkelkaffeebraun» = dunkel + kaffee + braun → True; «carrot» = car + rot → False."""
    geht = [False] * (len(tl) + 1)
    geht[0] = True
    for i in range(len(tl)):
        if geht[i]:
            for j in range(i + 2, len(tl) + 1):
                if tl[i:j] in _DE_TEIL:
                    geht[j] = True
    return geht[-1] and any(tl.endswith(s) for s in _DE_STAMM)


def schon_deutsch(t):
    tl = t.lower()
    return (bool(re.search(r"[äöü]", tl)) or tl in _DE_FARBWORT or tl in _DE_MUSTER
            or any(tl in fam for fam in FAMILIE.values()) or _de_kompositum(tl))

FAMILIE = {"black": ("schwarz", "anthrazit"), "white": ("weiss", "creme", "elfenbein"), "red": ("rot", "bordeaux"),
           "blue": ("blau", "marine", "türkis", "petrol"), "green": ("grün", "oliv", "mint", "petrol"), "yellow": ("gelb",),
           "grey": ("grau", "anthrazit", "silber"), "gray": ("grau", "anthrazit", "silber"), "pink": ("pink", "rosa"),
           "purple": ("lila", "violett", "purpur", "flieder"), "brown": ("braun", "kaffee", "camel", "mokka", "schoko"),
           "beige": ("beige", "creme", "sand"), "gold": ("gold",), "golden": ("gold",), "silver": ("silber",),
           "orange": ("orange",), "khaki": ("khaki",), "navy": ("marine", "blau")}


KI_VERSION = 3          # 08.10.2026 19:55: v1 liess «Bean paste → Bohnenpaste» und «90to140 → 90×140» durch → Zweitprüfer;
                        # v3 (20:15): ß → ss und «·»-Abstände normalisiert statt abgelehnt, «Upgrade»/«Pedal» sind deutsch


def _ki_ledger_lesen():
    d = {}
    try:
        for z in open(KI_LEDGER, encoding="utf-8"):
            r = json.loads(z)
            if r.get("v", 1) >= KI_VERSION:
                d[json.dumps(r["original"], ensure_ascii=False)] = r
    except FileNotFoundError:
        pass
    return d


PRUEFER_MODELL = os.environ.get("AUSWAHL_PRUEFER", "qwen/qwen3.8-27b")   # andere Modellfamilie als der Übersetzer


def _groq(modell, text):
    import time
    import urllib.request
    k = os.environ.get("GROQ_API_KEY", "")
    if not k:
        raise RuntimeError("GROQ_API_KEY fehlt")
    body = {"model": modell, "temperature": 0, "messages": [{"role": "user", "content": text}],
            "response_format": {"type": "json_object"}}
    letzter = ""
    for a in range(4):
        try:
            r = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=json.dumps(body).encode(),
                                       headers={"Content-Type": "application/json", "Authorization": "Bearer " + k,
                                                "User-Agent": "luxestyle-auswahl/1"})      # ohne User-Agent 403
            j = json.load(urllib.request.urlopen(r, timeout=120))
            inhalt = j["choices"][0]["message"]["content"]
            return json.loads(re.search(r"\{.*\}", inhalt, re.S).group(0))
        except Exception as e:
            letzter = f"{type(e).__name__}: {str(e)[:150]}"
            time.sleep(10 * (a + 1))
    raise RuntimeError("Groq ohne Antwort — " + letzter)


def _pruefer_mit_ausweich(uebersetzer_modelle, n_paare):
    """17.12.2026 (Groq-Gratis oft leer, text_ki_ausweich.py): Prüfer = Groq qwen wie bisher; ist qwen auf Schlüssel 1 leer
    gemerkt (/tmp/groq_leer_1) oder scheitert er am Kontingent → Ausweichweg. Gemini gratis NUR, wenn der Übersetzer nicht
    Gemini war (sonst prüfte dieselbe Familie ihre eigene Übersetzung); Kimi nur mit Guard (je Paar ein Urteil mit ok=bool)."""
    import text_ki_ausweich as tka
    ohne_gemini = any(str(m or "").startswith("gemini") for m in uebersetzer_modelle)
    guard = lambda o: isinstance(o.get("urteile"), list) and len(o["urteile"]) == n_paare and all(
        isinstance(x, dict) and isinstance(x.get("ok"), bool) for x in o["urteile"])

    def frage(t):
        global LETZTER_PRUEFER
        try:
            import zweitmodell
            if zweitmodell.groq_leer(1, [PRUEFER_MODELL]):
                raise zweitmodell.TagesKontingentLeer(f"Groq {PRUEFER_MODELL} auf Schlüssel 1 leer gemerkt")
            out = _groq(PRUEFER_MODELL, t)
            LETZTER_PRUEFER = PRUEFER_MODELL
            return out
        except Exception as e:  # noqa: BLE001 — nach_primaer reicht echte Programmfehler weiter
            out = tka.nach_primaer(t, e, wer="variantenwert_pruefer", ohne_gemini=ohne_gemini, kimi_guard=guard)
            LETZTER_PRUEFER = tka.LETZTES_MODELL
            return out
    return frage


LETZTER_PRUEFER = ""


def _uebersetzer_mit_ausweich(t):
    """Übersetzer = zweitmodell.chat_json (ChatGPT → Groq gpt-oss-120b) wie bisher; am Kontingent gescheitert → Gemini gratis
    (der Prüfer ist dann qwen oder Kimi, nie Gemini — siehe _pruefer_mit_ausweich). Kein Kimi: die Übersetzung ist eine
    mehrfeldige Liste (Kimi-Regel 25.07.)."""
    import zweitmodell
    import text_ki_ausweich as tka
    try:
        return zweitmodell.chat_json(t)
    except Exception as e:  # noqa: BLE001
        out = tka.nach_primaer(t, e, wer="variantenwert_uebersetzer", ohne_gemini=False)
        zweitmodell.LETZTES_MODELL = tka.LETZTES_MODELL
        return out


def zweitpruefung(titel, paare, frage=None):
    """paare = [(original, deutsch), …] → None (alle gut) | Grund. Anderes Modell, nur Urteil, keine eigene Übersetzung."""
    frage = frage or (lambda t: _groq(PRUEFER_MODELL, t))
    text = ("Du prüfst Übersetzungen von Lieferanten-Variantennamen (Englisch, oft holprig aus dem Chinesischen) in deutsche "
            f"Auswahlwerte eines Schweizer Onlineshops. Produkt: «{titel}».\n"
            "Für JEDES Paar: Ist der deutsche Wert eine richtige, für Kundinnen verständliche Wiedergabe dessen, was gemeint "
            "ist? Typische Fehler, die du ablehnen musst: chinesische Farbnamen wörtlich übersetzt (Bean paste → «Bohnenpaste» "
            "statt Altrosa; Lotus root → «Lotuswurzel» statt Altrosa), ein Bereich als Mass geschrieben (90to140 → «90×140» "
            "statt «90–140»), etwas hinzugefügt oder weggelassen, sinnlose Wortbildungen, englische Reste. Gleich geschriebene "
            "Wörter (Khaki, Beige, Pink, Upgrade, USB) sind richtig.\n"
            "Antworte NUR mit JSON: {\"urteile\": [{\"ok\": true|false, \"grund\": \"…\"}, …]} — ein Urteil je Paar, gleiche "
            "Reihenfolge.\nPaare:\n" + json.dumps([{"original": o, "deutsch": d} for o, d in paare], ensure_ascii=False))
    a = frage(text)
    u = (a or {}).get("urteile") or []
    if len(u) != len(paare):
        raise RuntimeError(f"Zweitprüfer-Antwort unvollständig ({len(u)} statt {len(paare)})")
    schlecht = [(paare[i], (x or {}).get("grund", "")) for i, x in enumerate(u) if not (x or {}).get("ok")]
    if schlecht:
        (o, d), g = schlecht[0]
        return f"Zweitprüfer: {o!r} → {d!r} abgelehnt ({str(g)[:120]})" + (f" +{len(schlecht) - 1}" if len(schlecht) > 1 else "")
    return None


def uebersetze_tabelle(titel, dims):
    """Nur gespeicherte, angenommene Übersetzungen — nie eine KI fragen (28.12.2026: KI-Guthaben leer, jede Anfrage lief in ihr Zeitlimit)."""
    led = _ki_ledger_lesen()
    treffer = [led.get(json.dumps(d, ensure_ascii=False)) for d in dims]
    return [normalisiere_ki(r["name"], r["werte"]) if r and r.get("ok") else None for r in treffer]


def uebersetze_ki(titel, dims, frage=None, pruefer=None):
    """dims = [[werte…], …] → [(name, [werte…]) | None, …]. Ein Übersetzer-Aufruf + ein Prüfer-Aufruf je Produkt;
    Ledger zuerst. Modell nicht erreichbar → RuntimeError (der Aufrufer zählt das als vorübergehend, kein Ledger)."""
    ledger = _ki_ledger_lesen()
    out, offen, nachpruefen = [None] * len(dims), [], []
    for i, d in enumerate(dims):
        r = ledger.get(json.dumps(d, ensure_ascii=False))
        # Abgelehnte Einträge zählen nur, wenn der ZWEITPRÜFER sie verworfen hat — eine harte Prüfregel kann sich ändern
        # (08.10. 20:50: «Standard»/«Version» galten als englisch), dann wird neu gefragt.
        if r and (r.get("ok") or "Zweitprüfer" in (r.get("grund") or "")):
            out[i] = normalisiere_ki(r["name"], r["werte"]) if r.get("ok") else None
        elif r and isinstance(r.get("werte"), list):
            # 10.10.: erst die gespeicherte Übersetzung gegen die HEUTIGE harte Regel prüfen — besteht sie, braucht es nur
            # noch den Zweitprüfer, keinen neuen Übersetzer-Aufruf (Groq/OpenAI waren am 09.10. leer).
            name, werte = normalisiere_ki(r.get("name") or "", r["werte"])
            if pruefe_ki(d, name, werte) is None:
                nachpruefen.append((i, name, werte, None, r.get("modell") or "?"))
            else:
                offen.append(i)
        else:
            offen.append(i)
    if not offen and not nachpruefen:
        return out
    ergebnisse = list(nachpruefen)
    if offen:
        ergebnisse += _uebersetzen(titel, dims, offen, frage)
    # Zweitprüfer nur über das, was die harte Prüfung bestanden hat (ein Aufruf je Produkt)
    paare = [(o, w) for i, _, werte, g, _m in ergebnisse if g is None for o, w in zip(dims[i], werte)]
    zweit = None
    if paare:
        if pruefer is None:
            pruefer = _pruefer_mit_ausweich([m for i, _, werte, g, m in ergebnisse if g is None], len(paare))
        try:
            zweit = zweitpruefung(titel, paare, pruefer)
        except Exception as e:
            raise RuntimeError(f"Zweitprüfer nicht erreichbar: {str(e)[:100]}")
    with open(KI_LEDGER, "a", encoding="utf-8") as fh:
        for i, name, werte, grund, wer in ergebnisse:
            if grund is None and zweit:
                grund = zweit                                 # das Produkt als Ganzes fällt (Werte hängen zusammen)
            fh.write(json.dumps({"v": KI_VERSION, "original": dims[i], "name": name, "werte": werte, "ok": grund is None,
                                 "grund": grund, "titel": titel, "modell": wer, "pruefer": LETZTER_PRUEFER or PRUEFER_MODELL},
                                ensure_ascii=False) + "\n")
            out[i] = (name, werte) if grund is None else None
    return out


def _uebersetzen(titel, dims, offen, frage=None):
    """Ein Übersetzer-Aufruf für die offenen Listen → [(i, name, werte, grund_harte_prüfung, modell), …]."""
    if frage is None:
        frage = _uebersetzer_mit_ausweich                   # OpenAI → Groq gpt-oss-120b → Gemini gratis (17.12.)
    text = ("Du übersetzt Lieferanten-Variantennamen (Englisch, oft holprig aus dem Chinesischen) in kurze deutsche "
            "Auswahlwerte für einen Schweizer Onlineshop (Schweizer Schreibweise: ss statt ß).\n"
            f"Produkt: «{titel}»\n"
            "Regeln:\n"
            "- Reihenfolge und Anzahl je Liste genau beibehalten; jeder Wert höchstens 32 Zeichen; Werte eindeutig.\n"
            "- Jede Zahl unverändert übernehmen. Masse mit ×: 37x26 → 37×26. Bereiche mit –: 90to140 → 90–140. inch → Zoll; "
            "L, ml, cm, mm, W, V bleiben.\n"
            "- Farben: den gemeinten Farbton nennen, NICHT wörtlich übersetzen (Bean paste → Altrosa, Lotus root → Altrosa, "
            "Wathet → Hellblau, Haze blue → Rauchblau, Army green → Armeegrün, Coffee → Kaffeebraun).\n"
            "- Enthält ein Wert ein Ding UND eine Farbe, schreibe «Ding · Farbe» (Purple Bunny → «Hase · Lila», Red Single Bag "
            "→ «Einzeltasche · Rot»). Motiv-/Figurnamen sinngemäss deutsch; Marken, Modellcodes, USB/LED bleiben.\n"
            "- Kein englisches Wort stehen lassen, keine Erklärungen, nichts hinzufügen, was nicht im Original steht.\n"
            "- Optionsname je Liste genau einer von: Farbe, Grösse, Ausführung, Modell, Typ, Motiv, Variante, Volumen, "
            "Länge, Menge, Material, Muster, Stil, Form, Set.\n"
            "Antworte NUR mit JSON: {\"listen\": [{\"name\": \"…\", \"werte\": [\"…\"]}, …]} — eine Liste je Eingabeliste.\n"
            "Eingabelisten:\n" + json.dumps([dims[i] for i in offen], ensure_ascii=False))
    try:
        a = frage(text)
        listen = (a or {}).get("listen") or []
    except Exception as e:                                   # Modell weg/gedrosselt: kein Ledger-Eintrag, später erneut —
        raise RuntimeError(f"KI nicht erreichbar: {str(e)[:100]}")   # der Aufrufer zählt das als vorübergehend
    if len(listen) != len(offen):
        raise RuntimeError(f"KI-Antwort unvollständig ({len(listen)} statt {len(offen)} Listen)")
    try:
        import zweitmodell
        wer = getattr(zweitmodell, "LETZTES_MODELL", "") or "?"
    except Exception:
        wer = "?"
    ergebnisse = []
    for i, l in zip(offen, listen):
        name, werte = normalisiere_ki(str((l or {}).get("name") or "").strip(), (l or {}).get("werte") or [])
        ergebnisse.append((i, name, werte, pruefe_ki(dims[i], name, werte), wer))
    return ergebnisse


# ── Selbsttest ──────────────────────────────────────────────────────────────────────────────────────────────────
def _v(*keys):
    return [{"variantKey": k} for k in keys]


KANARIEN = [
    (_v("Pink", "Red"), [("Farbe", ["Rosa", "Rot"])]),
    (_v("White-70cm", "Blue-90cm", "White-80cm", "Blue-70cm"), [("Farbe", ["Weiss", "Blau"]), ("Grösse", ["70 cm", "80 cm", "90 cm"])]),
    (_v("Green-L", "Green-S", "Sky Blue-L", "Sky Blue-S"), [("Farbe", ["Grün", "Himmelblau"]), ("Grösse", ["S", "L"])]),
    (_v("Red-EU", "Red-UK", "Blue-EU", "Blue-UK"), [("Farbe", ["Rot", "Blau"])]),
    (_v("Pink-Europlug", "Pink-American Standard Plug", "White-Europlug", "White-British Regulatory Plug"),
     [("Farbe", ["Rosa", "Weiss"])]),
    (_v("Orange-60L", "Sky Blue-60L", "Black-60L"), [("Farbe", ["Orange", "Himmelblau", "Schwarz"])]),
    (_v("Black-16inch", "Khaki-16inch", "Beige-16inch"), [("Farbe", ["Schwarz", "Khaki", "Beige"])]),
    (_v("Black-12 inch", "Black-13 inch", "Gray-12 inch", "Gray-13 inch"), [("Farbe", ["Schwarz", "Grau"]), ("Grösse", ["12 Zoll", "13 Zoll"])]),
    (_v("400ml", "800ml"), [("Volumen", ["400 ml", "800 ml"])]),
    # 09.10.2026: dieselbe Masszahl mal mit, mal ohne Einheit (Seiden-Kissenbezug «Sky blue-51x66») → eine Einheit;
    # gäbe es beide Schreibweisen bei derselben Farbe, bleibt es stehen (sonst fielen zwei CJ-Varianten zusammen)
    (_v("Pink-51x76cm", "Pink-51x66cm", "Blue-51x76cm", "Blue-51x66"), [("Farbe", ["Rosa", "Blau"]), ("Grösse", ["51×76 cm", "51×66 cm"])]),
    (_v("Pink-51x66cm", "Pink-51x66", "Blue-51x66cm"), [("Farbe", ["Rosa", "Blau"]), ("Grösse", ["51×66 cm", "51×66"])]),
    (_v("Red-40x40", "Red-45x45", "Blue-40x40"), [("Farbe", ["Rot", "Blau"]), ("Grösse", ["40×40", "45×45"])]),
    (_v("60x40x2.5cm", "45x30x2.5cm"), [("Grösse", ["45×30×2.5 cm", "60×40×2.5 cm"])]),
    (_v("Black Large", "Black Small", "Gray Large", "Gray Small Size"), [("Farbe", ["Schwarz", "Grau"]), ("Grösse", ["Klein", "Gross"])]),
    (_v("Large Blue", "Small Size Black"), [("Farbe", ["Blau", "Schwarz"]), ("Grösse", ["Gross", "Klein"])]),
    (_v("Black-A", "Black-B", "White-A", "White-B"), [("Farbe", ["Schwarz", "Weiss"]), ("Typ", ["Typ A", "Typ B"])]),
    (_v("99001Style", "99002Style", "99003Style"), [("Modell", ["Modell 1", "Modell 2", "Modell 3"])]),
    (_v("Chenille No.1 color-Ushaped seat cushion", "Chenille No.2 color-Ushaped seat cushion"), [("Modell", ["Modell 1", "Modell 2"])]),
    (_v("Q524204", "Q524201", "Q524202"), [("Modell", ["Modell 1", "Modell 2", "Modell 3"])]),
    (_v("Khaki-85L", "Black-85L"), [("Farbe", ["Khaki", "Schwarz"])]),
    (_v("Blue-Below 20L", "Black-Below 20L"), [("Farbe", ["Blau", "Schwarz"])]),
    (_v("Army Green-large size", "Army Green-Small", "Black-large size", "Black-Small"),
     [("Farbe", ["Armeegrün", "Schwarz"]), ("Grösse", ["Klein", "Gross"])]),
    (_v("Ti'an Green-L", "Ti'an Green-XL", "Ti'an Green-2XL"), [("Grösse", ["L", "XL", "2XL"])]),
    (_v("Red Single Bag-20to35L", "Blue Single Bag-20to35L"), [("Farbe", ["Rot", "Blau"])]),   # gemeinsames «Single Bag» weg
    (_v("Purple Bunny-38x31x16CM", "Pink Bunny-38x31x16CM"), [("Farbe", ["Violett", "Rosa"])]),
    (_v("Red Single Bag-20to35L", "Red Rain Cover-20to35L"), None),         # «Single Bag»/«Rain Cover» → KI oder MANUELL
    (_v("Blue Mind Machine", "Red Big Mouth Monster"), None),
    (_v("Black-EU", "Black-US"), [("__eine__", [])]),                       # nur EU übrig → eine Variante
    (_v("Black-US", "Black-UK"), "kein EU-Stecker bei CJ"),
    (_v("Violet", "Pink", "Pink EU", "Violet US", "Violet EU"), [("Farbe", ["Rosa", "Violett"])]),      # gemischt beschriftet: nur die EU-Zwillinge
    (_v("Black", "White", "White-EU"), "Stecker nur bei einem Teil der Ausführungen, EU-Ausführung fehlt"),
    (_v("Short Ellipse XS", "Long Almond M"), [("Ausführung", ["Kurz Oval · XS", "Lang Mandel · M"])]),
    (_v("Gold-17 Yards", "Gold-18 Yards"), [("Grösse", ["Gr. 17", "Gr. 18"])]),
    (_v("L", "XL", "M"), [("Grösse", ["M", "L", "XL"])]),
    (_v("Black-104 key", "Black-87 key", "White-104 key", "White-87 key"), [("Farbe", ["Schwarz", "Weiss"]), ("Tastenzahl", ["104 Tasten", "87 Tasten"])]),
    (_v("Red-L", "Red-M", "Blue-L", "Blue-M"), [("Farbe", ["Rot", "Blau"]), ("Grösse", ["M", "L"])]),
    (_v("Red-L", "Blue-M"), [("Farbe", ["Rot", "Blau"]), ("Grösse", ["L", "M"])]),     # Rot·M fehlt → L bleibt vorn
    (_v("Type A-Single basket", "Type B-Single basket"), [("Typ", ["Typ A", "Typ B"])]),
    (_v("Black-USB", "White-USB"), [("Farbe", ["Schwarz", "Weiss"])]),
    (_v("8901 Dark Brown", "8901 Light Brown"), [("Farbe", ["Dunkelbraun", "Hellbraun"])]),
    (_v("Black 15inches", "Black 17inches", "Blue 17inches"), [("Farbe", ["Schwarz", "Blau"]), ("Grösse", ["15 Zoll", "17 Zoll"])]),
    (_v("Light Pink-41x13cm", "Beige-35x10cm", "Beige-41x13cm"), [("Farbe", ["Rosa", "Beige"]), ("Grösse", ["41×13 cm", "35×10 cm"])]),
    (_v("European Standard Black", "European Standard White", "American Standard Black"), [("Farbe", ["Schwarz", "Weiss"])]),
    (_v("US White", "EU White", "EU Black", "UK White"), [("Farbe", ["Weiss", "Schwarz"])]),
    (_v("green-One size", "Wathet-One size", "black-One size"), [("Farbe", ["Grün", "Hellblau", "Schwarz"])]),
    (_v("Silver Black", "Gold", "Black Gray"), [("Farbe", ["Silber-Schwarz", "Gold", "Schwarz-Grau"])]),
    (_v("Navy Blue", "Sapphire Blue"), [("Farbe", ["Marineblau", "Saphirblau"])]),
    (_v("Pink Large Sized", "Small Pink", "Navy Blue Small", "Navy Blue Large Size"), [("Farbe", ["Rosa", "Marineblau"]), ("Grösse", ["Klein", "Gross"])]),
    # 28.12.2026: Nummern dürfen keine Angabe verschlucken
    (_v("Airpods 1 2", "Airpods Pro 3"), None),
    (_v("MSATA 60", "MSATA 30", "MSATA 120"), None),
    (_v("BZ 60-50X50CM", "BZ 67-50X50CM"), [("Modell", ["Modell 1", "Modell 2"])]),
    (_v("Style1", "Style2"), [("Modell", ["Modell 1", "Modell 2"])]),
    (_v("Black Large", "Black Small", "Khaki Large", "Khaki S"), [("Farbe", ["Schwarz", "Khaki"]), ("Grösse", ["Klein", "Gross"])]),
    (_v("Black S", "Black Small", "Khaki S"), [("Farbe", ["Schwarz", "Khaki"]), ("Grösse", ["S", "Klein"])]),   # beide bei Schwarz → bleibt getrennt
    (_v("14mm gold-26cm", "14mm Silver-31cm"), [("Ausführung", ["14 mm Gold", "14 mm Silber"]), ("Grösse", ["26 cm", "31 cm"])]),
    (_v("Red-small", "Red-Big", "Blue-Small", "Blue-big"), [("Farbe", ["Rot", "Blau"]), ("Grösse", ["Klein", "Gross"])]),
    (_v("Red-small", "Red-Small"), None),                                   # zwei Varianten, die sich nur in der Schreibweise unterscheiden
]


def selbsttest():
    fehler = 0
    for vs, soll in KANARIEN:
        plan, grund = plane_optionen(vs, "Testprodukt")
        if soll is None:
            ok = plan is None
            ist = grund
        elif isinstance(soll, str):
            ok = plan is None and grund == soll
            ist = grund
        elif soll == [("__eine__", [])]:
            ok = plan is not None and plan["optionen"] == [] and len(plan["zeilen"]) == 1
            ist = plan and plan["optionen"]
        else:
            ist = plan and plan["optionen"]
            ok = ist == soll
        if not ok:
            fehler += 1
            print(f"  ✗ {[v['variantKey'] for v in vs][:3]} → {ist!r} (soll {soll!r}; Grund {grund})")
    for vs, titel, soll in ((_v("M10", "M14"), "Schlitzkopf für Winkelschleifer", [("Gewinde", ["M10", "M14"])]), (_v("M10", "M14"), "Magnetwimpern", [("Modell", ["Modell 1", "Modell 2"])]),
                            (_v("LANG 40 A3", "LANG 40 A4", "LANG 40 A5"), "Holzpuzzle Wolf", [("Format", ["A3", "A4", "A5"])]), (_v("A1", "A2", "A3"), "Notizbuch", [("Modell", ["Modell 1", "Modell 2", "Modell 3"])]), (_v("A2", "A3", "A4"), "Stiftetui aus Canvas", [("Modell", ["Modell 1", "Modell 2", "Modell 3"])]),
                            (_v("V60", "S60", "Xc60"), "Ladeschale für die Volvo-Mittelkonsole", None), (_v("V60", "S60", "Xc60"), "Brosche", [("Modell", ["Modell 1", "Modell 2", "Modell 3"])]),
                            (_v("L1", "L1 32", "L1 64"), "WLAN-Türklingel", None), (_v("BN5901015A", "BN5901223A"), "TV-Fernbedienung", None)):
        plan, grund = plane_optionen(vs, titel); ist = plan and plan["optionen"]
        if ist != soll:
            fehler += 1; print(f"  ✗ mit Titel «{titel}»: {ist!r} (soll {soll!r}; {grund})")
    gleich_ki = lambda _t, listen: [("Speicher", ["1 GB + 8 GB"] * len(d)) for d in listen]
    plan, grund = plane_optionen(_v("Purple-1and8G", "Red-1 8G"), "Kinder Tablet", ki=gleich_ki)
    if not plan or plan["optionen"] != [("Farbe", ["Violett", "Rot"])]:
        fehler += 1; print("  ✗ gleiche Übersetzung ist keine Auswahl:", plan and plan["optionen"], grund)
    plan, grund = plane_optionen(_v("1and8G", "1 8G"), "Kinder Tablet", ki=gleich_ki)
    if plan:
        fehler += 1; print("  ✗ nur gleiche Übersetzung: darf nichts bauen", plan["optionen"])
    HV = [{"variantKey": "Chinese-A"}, {"variantKey": "English-A"}]
    for pid, soll in (("gid://shopify/Product/1", (["English-A"], None)), ("2", (None, "Handentscheid: doppelt")), ("3", (["Chinese-A", "English-A"], None)), ("4", (None, "Handentscheid: keine Ausführung übrig"))):
        r = hand_filter(pid, HV, {"1": {"weg": "^chinese"}, "2": {"aus": "doppelt"}, "4": {"weg": "-A"}}); r = ([v["variantKey"] for v in r[0]] if r[0] is not None else None, r[1])
        if r != soll:
            fehler += 1; print("  ✗ Handentscheid:", pid, r)
    for pid, h in json.load(open(HAND_DATEI, encoding="utf-8")).items():          # jede Zeile der Datei muss für sich gültig sein
        if pid.startswith("_"):
            continue
        try:
            assert len({"weg", "aus", "auswahl", "nur"} & set(h)) == 1 and pid.isdigit()
            assert "nur" not in h or hand_einzel(pid, [{"variantKey": h["nur"]}])
            re.compile(h.get("weg") or "")
            assert "auswahl" not in h or hand_auswahl(pid, [{"variantKey": k} for k in h["auswahl"][1]])
        except Exception as e:
            fehler += 1; print("  ✗ Handentscheid-Datei", pid, str(e)[:120])
    HA = {"1": {"auswahl": ["Farbe", {"Chinese-A": "Rot", "English-A": "Blau"}]}, "2": {"auswahl": [["Farbe", "Grösse"], {"Chinese-A": ["Rot", "S"], "English-A": ["Rot", "M"]}]}, "3": {"weg": "x"}}
    if hand_auswahl("1", HV, HA) != {"optionen": [("Farbe", ["Rot", "Blau"])], "zeilen": [(HV[0], ("Rot",)), (HV[1], ("Blau",))], "stecker_gefiltert": 0, "ki": False} or hand_auswahl("3", HV, HA) or hand_auswahl("9", HV, HA):
        fehler += 1; print("  ✗ Handauswahl")
    try:
        hand_auswahl("2", HV, HA); fehler += 1; print("  ✗ Handauswahl: Feld mit nur einem Wert angenommen")
    except ValueError:
        pass
    HV3 = HV + [{"variantKey": "Russian-A"}]
    HE = {"1": {"nur": "English-A"}, "2": {"nur": "fehlt"}, "3": {"weg": "x"}}
    if hand_einzel("gid://shopify/Product/1", HV, HE) is not HV[1] or hand_einzel("3", HV, HE) is not None or hand_einzel("9", HV, HE) is not None:
        fehler += 1; print("  ✗ Einzelausführung")
    for pid, liste in (("2", HV), ("1", HV + [{"variantKey": "English-A "}])):
        try:
            hand_einzel(pid, liste, HE); fehler += 1; print("  ✗ Einzelausführung angenommen:", pid)
        except ValueError:
            pass
    if [z[0]["variantKey"] for z in hand_auswahl("1", HV3, HA)["zeilen"]] != ["Chinese-A", "English-A"]:
        fehler += 1; print("  ✗ Handauswahl: nicht genannte Ausführung bleibt")
    A, B, C = "Chinese-A", "English-A", "Russian-A"
    for was, plan in (("doppelte Kombination", ["Farbe", {A: "Rot", B: "Blau", C: "Rot"}]), ("Name zu lang", ["Farbe", {A: "Rot", B: "B" * 33}]), ("nur eine Ausführung", ["Farbe", {A: "Rot", "fehlt bei CJ": "Blau"}]),
                      ("Wert fehlt für die zweite Auswahl", [["Farbe", "Grösse"], {A: ["Rot", "S"], B: ["Blau", "M"], C: ["Grün", "L", "x"]}])):
        try:
            hand_auswahl("5", HV3, {"5": {"auswahl": plan}}); fehler += 1; print("  ✗ Handauswahl angenommen:", was)
        except ValueError:
            pass
    for titel, soll in (("Ripsband mit Tiermotiven", ("Länge", ["9 m (10 Yards)", "91 m (100 Yards)"])), ("Kinderschuhe mit Klettband-Verschluss", ("Grösse", ["Gr. 10", "Gr. 100"])), ("Armband", ("Grösse", ["Gr. 10", "Gr. 100"]))):
        r = dim_de(["10yards", "100 yards"], titel)
        if r != soll:
            fehler += 1; print("  ✗ Yards:", titel, r)
    for titel, soll in (("SSD für Laptops", None), ("Deko-Kissen", "Modell")):
        r = dim_de(["K 60", "K 30"], titel)
        if (r and r[0]) != soll:
            fehler += 1; print("  ✗ Titelregel Nummern:", titel, r)
    # KI-Prüfung
    ki_faelle = [((["Purple Bunny", "Pink Bunny"], "Motiv", ["Lila Hase", "Rosa Hase"]), None),
                 ((["Purple Bunny", "Pink Bunny"], "Motiv", ["Lila Bunny", "Rosa Hase"]), "englisch"),
                 ((["38x31x16CM", "40x30CM"], "Grösse", ["38×31×16 cm", "40×31 cm"]), "Zahl"),
                 ((["Red Single Bag", "Blue Single Bag"], "Ausführung", ["Einzeltasche", "Blaue Einzeltasche"]), "Farbe"),
                 ((["Blue Mind Machine", "Red Big Mouth Monster"], "Motiv", ["Blaue Denkmaschine", "Rotes Grossmaul-Monster"]), None),
                 ((["A", "B"], "Wunschname", ["A", "B"]), "nicht erlaubt"),
                 # 10.10.2026: schon deutsche Originale und gleich geschriebene Wörter sind kein «englischer Rest» …
                 ((["Schwarz", "Weiss", "Angora Red"], "Farbe", ["Schwarz", "Weiss", "Rot"]), None),
                 ((["Grün geblümt", "Blue Dyed"], "Muster", ["Grün geblümt", "Blau gefärbt"]), None),
                 ((["Wok 22cm", "Deep Soup Pot 20cm"], "Ausführung", ["Wok 22 cm", "Tiefer Suppentopf 20 cm"]), None),
                 ((["Brown", "Beagle"], "Motiv", ["Braun", "Beagle"]), None),
                 ((["Morandi Pink", "Morandi Light Gray"], "Farbe", ["Morandi-Rosa", "Morandi-Hellgrau"]), None),
                 ((["Green", "Matcha Green"], "Farbe", ["Gruen", "Matchagruen"]), None),        # → Grün/Matchagrün
                 ((["Dunkelkaffeebraun", "Dunstblau", "Gepunktet"], "Farbe", ["Dunkelkaffeebraun", "Dunstblau", "Gepunktet"]), None),
                 # … echte Reste bleiben abgelehnt
                 ((["Black Leather", "White Leather"], "Material", ["Leather · Schwarz", "Leder · Weiss"]), "englisch"),
                 ((["30x50 splicing", "30x50 nonsplicing"], "Ausführung", ["30×50 mit Splicing", "30×50 ohne Splicing"]), "englisch"),
                 ((["Carrot", "Parrot"], "Motiv", ["Carrot", "Papagei"]), "englisch"),            # endet auf «rot» ≠ deutsch
                 ((["Roland Purple", "Navy Blue"], "Farbe", ["Roland-Lila", "Marineblau"]), "englisch"),   # 罗兰 = Violett
                 ((["Star Xuan", "Star Light"], "Motiv", ["Stern Xuan", "Sternenlicht"]), "englisch"),
                 ((["Red Body", "Green Body"], "Ausführung", ["Body · Rot", "Body · Grün"]), "englisch"),
                 # 31.12.2026: wörtlich übersetzte Farb- und Bauteilnamen (standen so im Shop) …
                 ((["Grey Rice", "Black"], "Farbe", ["Grau Reis", "Schwarz"]), "wörtlich"),
                 ((["Deep Flesh", "White"], "Farbe", ["Tiefes Fleisch", "Weiss"]), "wörtlich"),
                 ((["Black Head Set A", "Gold Head Set A"], "Farbe", ["Schwarz Mitesser-Set A", "Gold Kopfset A"]), "wörtlich"),
                 ((["Green Yellow Tablets", "Blue"], "Farbe", ["Grün-Gelb Tabletten", "Blau"]), "wörtlich"),
                 ((["S 1-4 Jin", "M 4-8 Jin"], "Grösse", ["S, 1–4 Jin", "M, 4–8 Jin"]), "wörtlich"),
                 # … Kochsachen und Pflegegeräte behalten ihr Wort
                 ((["Rice Bowl", "Plate"], "Ausführung", ["Reis-Schale", "Teller"]), None),
                 ((["Meat Grinder", "Slicer"], "Ausführung", ["Fleischwolf", "Hobel"]), None),
                 ((["Blackhead Remover White", "Blackhead Remover Black"], "Ausführung", ["Mitesser-Entferner Weiss", "Mitesser-Entferner Schwarz"]), None)]
    for (orig, name, werte), soll in ki_faelle:
        g = pruefe_ki(orig, *normalisiere_ki(name, werte))
        if (soll is None) != (g is None) or (soll and soll.lower() not in (g or "").lower()):
            fehler += 1
            print(f"  ✗ KI-Prüfung {orig} → {werte}: {g!r} (soll {soll!r})")
    # Ledger: eine früher hart abgelehnte Übersetzung, die die heutige Regel besteht, geht nur noch an den Zweitprüfer —
    # kein neuer Übersetzer-Aufruf (frage darf nicht gerufen werden)
    import tempfile
    global KI_LEDGER
    alt_ledger = KI_LEDGER
    with tempfile.TemporaryDirectory() as td:
        KI_LEDGER = os.path.join(td, "l.jsonl")
        with open(KI_LEDGER, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"v": KI_VERSION, "original": ["Brown", "Beagle"], "name": "Motiv", "werte": ["Braun", "Beagle"],
                                 "ok": False, "grund": "englisches Restwort 'Beagle' in 'Beagle'"}, ensure_ascii=False) + "\n")

        def frage_verboten(_t):
            raise AssertionError("Übersetzer gerufen")
        try:
            r = uebersetze_ki("Hundepulli", [["Brown", "Beagle"]], frage=frage_verboten,
                              pruefer=lambda _t: {"urteile": [{"ok": True}, {"ok": True}]})
            ok = r == [("Motiv", ["Braun", "Beagle"])]
        except AssertionError as e:
            ok, r = False, str(e)
        KI_LEDGER = alt_ledger
    if not ok:
        fehler += 1
        print(f"  ✗ Ledger-Nachprüfung: {r!r}")
    if stecker_zwilling(_v("38", "EU 38"), ["38", "EU 38"])[2] != 0:                                        # Grössen sind keine Stecker
        fehler += 1; print("  ✗ stecker_zwilling fasst Grössen an")
    print(f"Selbsttest: {len(KANARIEN) + len(ki_faelle) + 2 - fehler}/{len(KANARIEN) + len(ki_faelle) + 2} ok")
    return fehler == 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(0 if selbsttest() else 1)
