#!/usr/bin/env python3
"""auswahl_trennen.py — Farbe und Grösse stecken in EINEM Auswahlfeld («Braun-37-gefüttert», «Orange-IPhone17Pro») → in getrennte Felder zerlegen (28.12.2026)

ANLASS (gemessen 28.12.2026 über 67'175 aktive Artikel): 384 Artikel führen ein einziges Feld «Farbe», dessen Werte Farbe UND Grösse (UND Futter, Absatzhöhe, Gerät …) tragen,
bis zu 102 Einträge in einer Liste. Die Kundin findet ihre Grösse nicht, der Filter «Grösse» kennt den Artikel nicht, Google bekommt kein `size`. Ursache: CJs variantKey hat drei Teile,
die Importer kennen zwei. Verwandt: groesse_im_farbwert.py (Grössenfeld gibt es schon), alter_im_farbwert.py (Babyalter).

REGEL (nichts raten): Jeder Wert des Feldes muss genau einen erkannten Grössen-, Geräte- oder Mengenteil tragen. Der Rest ist die Farbe oder das Motiv; trägt der Rest seinerseits ein
volles Raster («gefüttert/ungefüttert», «Leder/Wildleder», «6 cm/8 cm»), wird er ein drittes Feld. Alles muss eindeutig bleiben, sonst Hand (`dropship/auswahl-trennen/manuell.md`).
Varianten-IDs, SKUs, Preise, Bilder bleiben. Geschrieben wird nur, was in `dropship/auswahl-trennen/frei.json` steht (Plan gelesen) oder was die Regel «sicher» nennt.
`dropship/auswahl-trennen/hand.json` = von Hand gelesene Fälle: {ID: {"feld": Name bei zwei echten Feldern, "namen": {Feld: neu}, "werte": {Teil: neu}}} oder ein ganzer Plan {"felder": [..], "zu": {alter Wert: [Teil je Feld]}}.

  python3 automation/auswahl_trennen.py [ID ..]              Plan lesen (live), schreibt nichts
  SCHARF=1 python3 automation/auswahl_trennen.py [ID ..]     schreiben: productOptionsCreate (LEAVE_AS_IS) → productVariantsBulkUpdate → Rücklesen
  python3 automation/auswahl_trennen.py --zurueck ID         Rückweg aus dropship/auswahl-trennen/sicherung.jsonl
  python3 automation/auswahl_trennen.py --selbsttest
Wer startet DICH? fixer_keepalive.sh täglich mit SCHARF=1 (nur «sicher»), damit auch neue Importe getrennt werden.
"""
import collections
import fcntl
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.environ.get("REPO") or os.path.dirname(HIER)
D = os.path.join(REPO, "dropship", "auswahl-trennen")
EXPORT = os.environ.get("EXPORT", "/tmp/anschluss_katalog.jsonl")
G = "gid://shopify/Product/"
Z = r"\d+(?:[.,]\d+)?"

# ---- Erkenner: (Feldname, Muster eines ganzen Teils, Normalform) -------------------------------------------------------------------------------------------


def _geraet(m):
    t = m.group(0)
    n = re.sub(r"(?i)^(?:apple ?)?i ?phone ?", "iPhone ", t).strip()
    n = re.sub(r"(?i)pro ?max", " Pro Max", n); n = re.sub(r"(?i)(?<![a-z])pro(?! ?max)", " Pro", n); n = re.sub(r"(?i)(?<=\d) ?(plus|mini|air|max|ultra)", lambda x: " " + x[1].capitalize(), n)
    return re.sub(r"\s+", " ", n).strip()


def _spanne(a, b, e):
    return f"{int(a)}–{int(b)} {e}"


def _alter(m):
    a, b, e = m["a"], m["b"], m["e"].lower()
    if (a, b) == ("6", "2") and e[0] == "m":
        b = "12"                                                                             # «6-2M» zwischen 0–6 und 12–18
    e = "Monate" if e[0] == "m" else "Jahre"
    return _spanne(a, b, e) if b else f"{int(a)} {'Monat' if a == '1' and e == 'Monate' else 'Jahr' if a == '1' else e}"


def _schuh(m):
    a, b = m["a"].replace(",", "."), m["b"]
    return f"{a}–{b}" if b else a


def _mass(m):
    z = [x.replace(",", ".") for x in re.findall(Z, m.group(0))]; e = re.search(r"(?:cm|mm|m)$", m.group(0).strip(), re.I)
    return " × ".join(z) + (" " + e[0].lower() if e else "")


GERAET = r"(?:apple ?)?i ?phone ?(?:\d{1,2}|x[rs]?|se\d?)(?: ?(?:pro ?max|pro|plus|mini|air|max|e))?|(?:samsung ?)?(?:galaxy ?)?[sa]\d{1,2}(?: ?(?:ultra|plus|fe|5g))*"
SCHUH = r"(?:(?:grösse|gr\.?|size|eur?|cn|man|woman) ?)?(?P<a>1[4-9]|[234]\d|50)(?P<h>[.,]5)?(?: ?(?:[–/-]| |to|bis) ?(?P<b>1[5-9]|[234]\d|5[01]))?(?: ?(?:code|yards?|\.))?(?:,? innenlänge (?P<i>\d+(?:[.,]\d+)?) ?cm)?"
KIND = re.compile(r"baby|kind|kleinkind|neugeb|säugling|strampler|\bbody|mädchen|jungen?\b|mama|mutter|famil|eltern|overall|partnerlook", re.I)
KLEID = r"(?:[2-9]x[sl]|x{1,5}[sl]|[sml])"
ERK = [
    ("Modell", re.compile(rf"^(?:{GERAET})$", re.I), _geraet),
    ("Grösse", re.compile(rf"^(?:b(?:reite)? ?)?{Z} ?(?:cm|mm|m)? ?[x×*] ?(?:h(?:öhe)? ?)?{Z}(?: ?(?:cm|mm|m)? ?[x×*] ?{Z})? ?(?:cm|mm|m)?$", re.I), _mass),
    ("Grösse", re.compile(r"^(?P<a>\d{1,2})(?: ?(?:[–-]|to|bis| ) ?(?P<b>\d{1,2}))? ?(?P<e>m(?:onate?|onths?)?|y(?:ears?(?: old)?)?|t|jahre?)$", re.I), _alter),
    ("Grösse", re.compile(rf"^{SCHUH}$", re.I), None),
    ("Grösse", re.compile(rf"^(?:gr\.? ?|grösse ?)?({KLEID})$", re.I), None),
    ("Grösse", re.compile(r"^(?:einheitsgrösse|einheitliche grösse|uniform ?code|one ?size|(?P<w>klein|mittler|gross|plus)(?:e|es|er)? ?grösse|klein|mittel|gross|sehr gross|übergrösse|neugeboren(?:e)?)$", re.I), None),
    ("Grösse", re.compile(r"^us ?(?:gr\.? ?|size ?)?(\d{1,2}(?:[.,]5)?)$", re.I), None),
    ("Grösse", re.compile(rf"^(?:innenlänge ?)?({Z}) ?(cm|mm|m|zoll)$", re.I), None),
    ("Menge", re.compile(r"^(\d{1,3}) ?(stück|stk\.?|pcs?|paar|er[- ]?(?:set|pack))$", re.I), None),
    ("Grösse", re.compile(rf"^({KLEID})–({KLEID})$", re.I), None),
    ("Grösse", re.compile(r"^(\d{2,3}(?:/\d{2,3})?) ?(A{1,2}|B|C|D{1,3}|E|F|G|H)$"), None),                                                   # Körbchen «34B», «75C»
    ("Grösse", re.compile(r"^us ?(?:gr\.? ?|size ?|grösse ?)?(\d{1,2}) ?w$", re.I), None),
    ("Grösse", re.compile(r"^(\d)\u2011Sitzer$"), None),
    ("Speicher", re.compile(r"^(\d{1,4}) ?(gb|tb)$", re.I), None),
    ("Inhalt", re.compile(rf"^({Z}) ?(ml|l|liter)$", re.I), None),
]


BUCH = r"(?:[2-9]x[sl]|x{0,4}[sl]|m)"
BUSEN = re.compile(r"\bbh\b|bustier|korsett|corsage|bikini|badeanzug|dessous|büsten|bralette|bodysuit|sport-?bh", re.I)
SITZWARE = re.compile(r"sofa|sessel|couch|sitzer|überwurf|husse|überzug", re.I)
SITZE = {"ein": 1, "einzel": 1, "zwei": 2, "zweier": 2, "doppel": 2, "drei": 3, "dreier": 3, "vier": 4, "vierer": 4}


def _nah(a, b, bis, form):
    return form if 0 < int(b) - int(a) <= bis else None


def vorform(w, titel=""):
    """Lieferanten-Schreibweisen der Grösse in die übliche Form («US65CN37» → «37», «165 M» → «M», «0to3» → «0–3 M», «Zweier-Sitzer» → «2-Sitzer»)."""
    kind = bool(KIND.search(titel or "")); t = w
    t = re.sub(r"(?i)(?<![a-z])us ?\d{1,3} ?(?:cn|eur?) ?([2-5]\d)(?!\d)", r"\1", t)
    t = re.sub(rf"(?i)(?<![\w.,])(?:1[4-9]\d|20\d) ({BUCH})(?![a-z0-9])", lambda m: m[1].upper(), t)
    t = re.sub(rf"(?i)(?<![\w.,])(?:\d{{2,3}}) (?:oder|or) ({BUCH})(?![a-z0-9])", lambda m: m[1].upper(), t)
    t = re.sub(rf"(?i)(?<![\w.,])({BUCH}) ?(?:to|bis) ?({BUCH})(?![a-z0-9])", lambda m: f"{m[1].upper()}–{m[2].upper()}", t)
    if kind:
        t = re.sub(r"(?i)(?<![\w.,])(?:x{1,2}s|xl|[sml])(?=\d{1,2} \d{1,2} ?m\b)", "", t)                                      # «XS0 6M»
        t = re.sub(r"(?i)(?<![\w.,])(\d{1,2}) ?(?:to|or|oder|bis|/) ?(\d{1,2}) ?(m|y|t)(?![a-zäöü])", lambda m: _nah(m[1], m[2], 12, f"{m[1]}–{m[2]} {m[3]}") or m[0], t)
        t = re.sub(r"(?i)(?<![\w.,])(\d{1,2})(?:to|or)(\d{1,2})(?!\w)", lambda m: _nah(m[1], m[2], 6, f"{m[1]}–{m[2]} M") or m[0], t)
        if SCHUHWARE.search(titel or ""):
            t = re.sub(r"(?i)(?<![a-zäöü])gr\.? ?(1[1-9]\d|2[0-4]\d)(?!\d)", lambda m: f"Innenlänge {int(m[1]) / 10:g} cm", t)
    t = re.sub(r"(?i)(?<![\w.,])([1-5]\d) ?(?:oder|or) ?([1-5]\d)(?![\w.,]\d|\w)", lambda m: _nah(m[1], m[2], 2, f"{m[1]}–{m[2]}") or m[0], t)
    t = re.sub(r"(?i)\bgrösse ([1-4]\d)([1-4]\d)(?!\d)", lambda m: _nah(m[1], m[2], 2, f"{m[1]}–{m[2]}") or m[0], t)
    if SITZWARE.search(titel or ""):
        t = re.sub(r"(?i)(?<![\wäöü])(einzel|ein|zweier|zwei|dreier|drei|vierer|vier|doppel|[1-6])[- ]?(?:sitzer|sitzplätze|sitze?|personen|person)(?![a-zäöü])", lambda m: f"{SITZE.get(m[1].lower(), m[1])}\u2011Sitzer", t)   # geschützter Bindestrich, damit «2-Sitzer» ganz bleibt
    return t


def _hand():
    p = os.path.join(D, "hand.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def erkenne(teil, kind=True):
    """→ (Feld, Klasse, Normalform) | None für einen ganzen Teil. «5 m» sind nur bei Kinderware Monate."""
    t = teil.strip()
    for k, (feld, muster, form) in enumerate(ERK):
        m = muster.match(t)
        if not m or (k == 2 and not kind and m["e"].lower() == "m"):
            continue
        if k == 2 and m["b"] and int(m["a"]) >= int(m["b"]) and (m["a"], m["b"]) != ("6", "2"):
            return None
        if k == 3:
            a = m["a"] + (m["h"] or "").replace(",", "."); b = m["b"]
            if b and not 0 < int(b) - int(m["a"]) <= 6:
                return None
            return feld, "schuh", (f"{a}–{b}" if b else a) + (f" (innen {m['i'].replace(',', '.')} cm)" if m["i"] else "")
        if k == 4:
            return feld, "kleid", m[1].upper()
        if k == 5:
            if m["w"]:
                return feld, "wort", {"k": "Klein", "m": "Mittel", "g": "Gross", "p": "Übergrösse"}[m["w"][0].lower()]
            return feld, "wort", "Einheitsgrösse" if re.match(r"(?i)one ?size|einheit|uniform", t) else "Neugeboren" if t.lower().startswith("neu") else t[0].upper() + t[1:]
        if k == 6:
            return feld, "us", "US " + m[1].replace(",", ".")
        if k == 7:
            return feld, "laenge", ("Innenlänge " if t.lower().startswith("innen") else "") + m[1].replace(",", ".") + " " + ("Zoll" if m[2].lower() == "zoll" else m[2].lower())
        if k == 8:
            e = m[2].lower(); return feld, "menge", m[1] + (" Paar" if e == "paar" else "er-Set" if e.startswith("er") else " Stück")
        if k == 9:
            return feld, "kleid", f"{m[1].upper()}–{m[2].upper()}"
        if k == 10:
            return feld, "korb", m[1] + m[2]
        if k == 11:
            return feld, "us", f"US {m[1]}W"
        if k == 12:
            return feld, "sitze", m[1] + "-Sitzer"
        if k == 13:
            return feld, "speicher", f"{m[1]} {m[2].upper()}"
        if k == 14:
            return feld, "inhalt", f"{m[1].replace(',', '.')} {'ml' if m[2].lower() == 'ml' else 'l'}"
        return feld, ("geraet", "mass", "alter")[k], form(m)
    return None


def _binde(m):
    a, b = int(m[1]), int(m[2])
    return f"{a}–{b}" if 0 < b - a <= (12 if m[3] else 6) or (a, b) == (6, 2) else m[0]


def teile(w):
    """→ [Teil, Trenner, Teil, …]; Zahlenspannen («36-37», «0-3M») und Dezimalzahlen («20,5 cm») bleiben ganz."""
    w = re.sub(r"(?<=\d),(?=\d)", ".", w.replace("\u00a0", " ").strip())
    w = re.sub(r"(?<![\d.])(\d{1,2}) ?[-–/] ?(\d{1,2})(?= ?(m|y|t|monate|jahre|months?|years?)?(?:\s*(?:,|·|/|\||-|$)))", _binde, w, flags=re.I)
    w = re.sub(r"(?i)(\d),? (?=innenlänge)", r"\1 ", w)
    x = re.split(r"(\s*(?:,|·|/|\|)\s*|\s+-\s+|(?<=\w)-(?=\w)|\s–\s)", w)
    return [t for t in x if t is not None]


def ohne(x, i):
    """Rest der Teile ohne Teil i, Trenner davor (oder danach) fällt weg."""
    y = x[:i - 1] + x[i + 1:] if i else x[2:]
    return [t for t in y]


# ---- Drittes Feld --------------------------------------------------------------------------------------------------------------------------------------------
FUTTER = re.compile(r"^(?:un)?gefüttert$|^(?:dünn|einzeln|einlagig|samtfutter|plüsch(?:futter|-stil)?|(?:mit|ohne) (?:winter)?futter|baumwollfutter|fleece|(?:ohne )?samt)$", re.I)
LEER = re.compile(r"^(?:usb|mit logo|normalgrösse|code|1 (?:stück|paar|stk\.?)|[a-z]|\d{3,5}|eu(?:[- ]?stecker)?|style)$", re.I)   # sagt nichts, wenn es bei allen gleich ist
MASSREST = re.compile(r"\d ?(?:cm|mm|m|zoll|ml|l|kg|g|stück|stk\.?|paar)(?![a-zäöü])|(?<![\w.])(?:1[4-9]|[234]\d)(?![\w.])", re.I)
MATERIAL = re.compile(r"^(?:leder|wildleder|kunstleder|lackleder|velours(?:leder)?|stoff|canvas|mesh)$", re.I)
UNGEF = re.compile(r"^(?:einzeln|einlagig|ohne (?:winter)?futter|ohne samt)$", re.I)                                # CJ «single» = ohne Winterfutter
LANG = re.compile(r"(?<!k)leine|kabel|\bband\b|seil|schnur|schlauch|lichterkette|girlande|verlängerung", re.I)
FUELLUNG = re.compile(r"^(?:mit|ohne) (?:füllung|kern|inlett|innenkissen)$|^nur bezug$", re.I)
ABSATZ = re.compile(rf"^(?:absatz ?|heel ?(?:high)? ?)?({Z}) ?cm$", re.I)
SCHUHWARE = re.compile(r"schuh|stiefel|boot|pumps|sandale|sneaker|heel|stiletto|slip|pantolette|ballerina|mokassin|loafer|clogs|schlappen|latschen|mary jane", re.I)
FUSSWARE = re.compile(SCHUHWARE.pattern + r"|sohle|socke|söckli|strumpf|flosse|zehen|knöchel|kleid|hose|jeans|jacke|mantel|anzug|shirt|hemd|pullover|strampler|bluse|weste|blazer|velo|helm", re.I)
PLATZ = re.compile(r"^(?:muster|motiv|modell|kombination|stil|typ|nr\.?|no\.?|variante|set|bild)\s?\S{1,6}$|^[A-Z]$", re.I)


def feldname(werte, titel):
    w = list(werte)
    for name, r in (("Futter", FUTTER), ("Material", MATERIAL), ("Füllung", FUELLUNG)):
        if all(r.match(x.strip()) for x in w):
            return name
    if SCHUHWARE.search(titel or "") and all(ABSATZ.match(x.strip()) and float(ABSATZ.match(x.strip())[1].replace(",", ".")) <= 18 for x in w):
        return "Absatzhöhe"
    if all((erkenne(x) or ("",))[0] == "Menge" for x in w):
        return "Menge"
    m = [re.fullmatch(rf"({Z}) ?mm", x.strip(), re.I) for x in w]
    if all(m) and all(float(x[1].replace(",", ".")) <= 12 for x in m):
        return "Dicke"
    return "Ausführung"


def _gross(t):
    return t[:1].upper() + t[1:] if t and not re.match(r"i[A-Z]", t) else t


def _motive(einzel, werte):
    """«10Style», «style3», «Astyle» → «Motiv 10», «Motiv 3», «Motiv A»; lange Lieferantennummern («67192style») werden durchgezählt."""
    m = {w: re.fullmatch(r"(?i)(?:style ?([a-z]|\d+)|([a-z]|\d+) ?style)", v.strip()) for w, v in einzel.items()}
    if not all(m.values()):
        return einzel
    n = {w: (x[1] or x[2]).upper() for w, x in m.items()}; folge = list(dict.fromkeys(n[w] for w in werte))
    lang = any(len(x) > 2 for x in folge)
    return {w: f"Motiv {folge.index(x) + 1 if lang else x}" for w, x in n.items()}


def _groessen(gw):
    """Einheit nachziehen («70 × 140» neben «70 × 140 cm»), Innenlängen prüfen («135 cm» meint 13.5; passt die Reihe nicht, fällt sie weg)."""
    ein = {m[1] for v in gw.values() for m in [re.search(r" × [\d.]+ (cm|mm|m)$", v)] if m}; ohne_e = [v for v in gw.values() if re.fullmatch(r"[\d.]+(?: × [\d.]+)+", v)]
    if ohne_e and (len(ein) == 1 or not ein and all(float(z) >= 10 for v in ohne_e for z in re.findall(r"[\d.]+", v))):
        e = next(iter(ein)) if ein else "cm"; gw = {w: v + " " + e if v in ohne_e else v for w, v in gw.items()}
    I = {v: re.fullmatch(r"(\S+) \(innen ([\d.]+) cm\)", v) for v in gw.values()}
    if any(I.values()):
        z = {v: (float(re.match(r"\d+", m[1])[0]), float(m[2]) / (10 if float(m[2]) > 60 else 1)) for v, m in I.items() if m}; r = sorted(z.values())
        gut = all(b[1] >= a[1] for a, b in zip(r, r[1:])) and len({a for a, _ in r}) == len(r)
        gw = {w: (v if not I[v] else f"{I[v][1]} (innen {z[v][1]:g} cm)" if gut else I[v][1]) for w, v in gw.items()}
    return gw


def farbig(werte):
    from auswahl_werte import _ist_farbwort_de
    def f(w):
        t = re.findall(r"[a-zäöüß]+", w.lower())
        return bool(t) and _ist_farbwort_de(t[-1])
    return sum(f(w) for w in werte) >= 0.7 * len(werte)


def farblos(werte):
    """Kein einziger Wert nennt eine Farbe («Aunties», «Dicht», «Prinzessin») → das Feld darf nicht «Farbe» heissen."""
    from auswahl_werte import _ist_farbwort_de
    return not any(t not in ("locker", "flott", "trott") and (_ist_farbwort_de(t) or _ist_farbwort_de(re.sub(r"e[rsnm]?$", "", t))) or re.match(r"(?:farb|bunt|leopard|zufäll|gemischt|transparent|klar|natur|hell|dunkel|warm|kalt|camou|tarn|holz|gold|silber|kupfer|bronze|messing|nickel|chrom)", t) for w in werte for t in re.findall(r"[a-zäöüß]+", w.lower()))


def _gleich(v):
    """Schlüssel für Schreibvarianten («Pyjama-Set» = «Pyjama Set», «Walblau» = «Wal Blau»); mit Ziffern zählt jedes Zeichen."""
    return v.lower() if re.search(r"\d", v) else re.sub(r"[\s,·/–-]+", "", v.lower())


# ---- Für wen? Familien- und Partnerlook («Rot · Papa S», «Weiss, Damen35», «36 Herren») ------------------------------------------------------------------------
WER = [("Papa", r"papa|vater|dad(?:dy)?|father"), ("Mama", r"mama|mutter|mom(?:my)?|mother"), ("Baby", r"baby(?=[ ,-]|\d|$)|strampler|bodysuit|onesie|kletterkleidung|infants?|säuglinge?"), ("Junge", r"jungen?(?:anzug| anzug)?|knaben(?:anzug| anzug)?|boys?"),
       ("Mädchen", r"mädchen(?:anzug| anzug)?|girls?"), ("Kind", r"kind(?:er)?(?:kleidung)?|kids?"), ("Hund", r"hunde?|pets?|dog|(?:haus)?tier(?:kleidung)?"), ("Erwachsene", r"erwachsene[rn]?"),
       ("Herren", r"herren(?:bekleidung)?|männer"), ("Damen", r"damen(?:bekleidung)?|frauen")]
PERSON = re.compile(r"(?<![A-Za-zäöüÄÖÜ])(?:" + "|".join(f"({r})" for _, r in WER) + r")(?=[^a-zäöü]|$)(?:[- ](?:modelle?|code))?", re.I)
PGR = r"(?:\d{1,2}[TY]\d{2,3}|\d{2,3} \d{1,2} ?(?:[-–/]|to|bis) ?\d{1,2} ?m|[2-9]X[SL]|X{0,4}[SL]|M|\d{1,3}(?:[.,]5)?(?: ?(?:[-–/]|to|bis|oder|or| ) ?\d{1,3}(?:[.,]5)?)? ?(?:cm|m(?:onate?)?|j(?:ahre?)?|t|y)?)(?![A-Za-zÄÖÜäöü0-9])"
NACH = re.compile(rf"^\s*[,·-]?\s*(?:gr\.? ?|grösse ?|us (?:gr\.? ?|grösse ?))?({PGR})", re.I)
VOR = re.compile(rf"(?:^|(?<=[\s,·/-]))(?:gr\.? ?|grösse ?)?({PGR})[\s,·-]*$", re.I)

ENDE = re.compile(rf"[\s,·-]\s*(?:gr\.? ?|grösse ?)?({PGR})$", re.I)


def _pgroesse(t, wer):
    """Grösse zur Person: «12» beim Baby sind Monate, beim Kind Jahre, ab 50 Zentimeter; Buchstaben und Schuhgrössen bleiben."""
    t = t.strip().replace(",", ".")
    m = re.fullmatch(r"(\d{1,2}) ?[ty] ?(\d{2,3})", t, re.I)
    if m:
        return f"{m[1]} Jahre ({m[2]} cm)"
    m = re.fullmatch(r"\d{2,3} (\d{1,2}) ?(?:[-–/]|to|bis) ?(\d{1,2}) ?m", t, re.I)                # «90 12–18M»: das Alter genügt
    if m:
        return f"{m[1]}–{m[2]} Monate"
    m = re.fullmatch(r"(\d{1,3}(?:\.5)?)(?: ?(?:[-–/]|to|bis|oder|or| ) ?(\d{1,3}(?:\.5)?))? ?(cm|m(?:onate?)?|j(?:ahre?)?|t|y)?", t, re.I)
    if not m:
        return t.upper()
    a, b, e = m[1], m[2], (m[3] or "").lower()
    if b and not float(a) < float(b):
        return None
    z = f"{a}–{b}" if b else a; h = float(b or a)
    if e == "cm" or not e and wer in ("Baby", "Kind", "Junge", "Mädchen") and float(a) >= 50:
        return z + " cm"
    if e[:1] == "m" or not e and wer == "Baby" and h <= 36:
        return z + (" Monat" if z == "1" else " Monate")
    if e[:1] in ("j", "t", "y") or not e and wer in ("Kind", "Junge", "Mädchen") and h <= 17:
        return z + (" Jahr" if z == "1" else " Jahre")
    return z


def plan_person(titel, name, werte):
    """Design | Für | Grösse. None, wenn weniger als 90 % der Werte eine Person nennen oder nur eine Person vorkommt."""
    zu = {}; ohne_p = []; familie = len({k for w in werte for m in PERSON.finditer(w) for k, g in enumerate(m.groups()) if g}) >= 2
    for w0 in werte:
        w = re.sub(r"(?i)\beltern[- ]kind\b", "", w0); M = list(PERSON.finditer(w))
        if not M and familie:                                                                # «Rosa, 3M» zwischen Mama und Papa ist die Babygrösse, «Rosa, 150 cm» die Kindergrösse
            x = re.search(r"(?:^|[\s,·-])(\d{1,3}(?: ?[-–] ?\d{1,3})? ?(m|cm))$", w, re.I)
            if x:
                wer = "Baby" if x[2].lower() == "m" else "Kind"; zu[w0] = [_gross(w[:x.start()].strip(" ,·/-:")), wer, _pgroesse(x[1], wer)]; continue
        if len({k for m in M for k, g in enumerate(m.groups()) if g}) != 1:
            ohne_p.append(w0); continue
        m = M[0]; wer = WER[next(k for k, g in enumerate(m.groups()) if g)][0]; vor, nach = re.sub(r"(?i)\s*\bfür\s*$", "", w[:m.start()]), re.sub(r"(?i)^\s*anzug\b", "", w[m.end():])
        n = NACH.match(nach); v = None if n else VOR.search(vor); e = None if n or v else ENDE.search(nach)
        if e:
            g, rest = e[1], vor + " , " + nach[:e.start()]
        elif n:
            g, rest = n[1], vor + " , " + nach[n.end():]
        elif v:
            g, rest = v[1], vor[:v.start()] + " , " + nach
        else:
            g, rest = "", vor + " , " + nach
        g = _pgroesse(g, wer) if g else ""
        if g is None:
            return None
        if not g:                                                                            # «Zufällig-18 m · Mädchen»: Grösse steht als eigener Teil im Rest
            t = teile(rest); k = [k for k in range(0, len(t), 2) if (erkenne(t[k], wer not in ("Herren", "Damen")) or ("",))[0] == "Grösse"]
            if len(k) == 1:
                g = erkenne(t[k[0]])[2]; rest = "".join(ohne(t, k[0]))
        rest = re.sub(r"\s*(?:[,·/|]|(?<=\s)-|-(?=\s|$)|^-)\s*(?:(?:[,·/|]|-)\s*)*", ", ", rest); zu[w0] = [_gross(rest.strip(" ,·/-:")), wer, g]
    if len(ohne_p) > 0.1 * len(werte) or len({v[1] for v in zu.values()}) < 2:
        return None
    if ohne_p:
        return {"sicher": False, "grund": f"ohne Person: {ohne_p[:4]}", "felder": [], "zu": {}}
    groessen = [bool(v[2]) for v in zu.values()]; design = [bool(v[0]) for v in zu.values()]
    if any(groessen) and not all(groessen):
        return {"sicher": False, "grund": f"ohne Grösse: {[w for w in werte if not zu[w][2]][:4]}", "felder": [], "zu": {}}
    if any(design) and not all(design):
        return {"sicher": False, "grund": f"ohne Farbe oder Design: {[w for w in werte if not zu[w][0]][:4]}", "felder": [], "zu": {}}
    D_ = {}
    for w in werte:
        D_.setdefault(_gleich(zu[w][0]), zu[w][0])
    zu = {w: [D_[_gleich(v[0])], v[1], v[2]] for w, v in zu.items()}; spalten = []
    if all(design):
        spalten.append(("Farbe" if not farblos(D_.values()) else "Motiv" if len(D_) > 1 else "Ausführung", 0))
    spalten.append(("Für", 1))
    if all(groessen):
        spalten.append(("Grösse", 2))
    if len(spalten) < 2:
        return None
    if not all(groessen) and len(werte) < 1.4 * len(D_):                                     # jedes Modell nur für eine Person: das Trennen brächte nichts
        return None
    neu = {w: [zu[w][k] for _, k in spalten] for w in werte}; felder = []
    for n, k in spalten:
        x = list(dict.fromkeys(zu[w][k] for w in werte)); felder.append((n, sorted(x, key=rangfolge) if n == "Grösse" else x))
    if len({tuple(x.lower() for x in v) for v in neu.values()}) != len(werte):
        return {"sicher": False, "grund": "nicht eindeutig", "felder": felder, "zu": neu}
    grund = [f"Zahl im Rest: {v}" for v in D_.values() if all(groessen) and MASSREST.search(v)][:1]
    return {"sicher": not grund, "grund": "; ".join(grund), "felder": felder, "zu": neu}


EINHEIT = re.compile(r"^(?P<r>.*[^\s,·/–-])[\s,·/–-]+einheitsgrösse$", re.I)
EIGENSCHAFT = re.compile(r"\b(?:weite|grosse|kleine|lockere|eine|freie|normale|asiatische|übergrösse|x{0,4}[sl]|m)$", re.I)      # «Blau gemustert, weite Einheitsgrösse», «Schwarz-S Einheitsgrösse»: von Hand


def plan_einheit(titel, name, werte):
    """«Schwarz-Einheitsgrösse», «Weiss-Einheitsgrösse» (CJ «Black-Average Size») → Farbe | Grösse. Alle Werte enden gleich, zu raten gibt es nichts: gilt ab einem einzigen Wert (30.12.2026)."""
    m = {w: EINHEIT.match(w.strip()) for w in werte}
    if not werte or not all(m.values()) or name == "Grösse":
        return None
    r = {w: _gross(x["r"].strip()) for w, x in m.items()}; zu = {w: [v, "Einheitsgrösse"] for w, v in r.items()}
    feld = "Farbe" if name in ("Ausführung", "Variante", "Modell", "Stil") and farbig(r.values()) else name
    grund = "nicht eindeutig" if len({_gleich(v) for v in r.values()}) != len(werte) else "Zusatz vor der Einheitsgrösse" if any(EIGENSCHAFT.search(v) for v in r.values()) else ""
    return {"sicher": not grund, "grund": grund, "felder": [(feld, list(r.values())), ("Grösse", ["Einheitsgrösse"])], "zu": zu}


def plan(titel, name, werte):
    """→ {"felder": [(Name, [Werte in Reihenfolge])], "zu": {alter Wert: [Teil je Feld]}, "sicher": bool, "grund": str} | None (kein gemischtes Feld)."""
    e = plan_einheit(titel, name, werte)
    if e:
        return e
    if len(werte) < 4:
        return None
    if sum(bool(PERSON.search(w)) for w in werte) >= 0.7 * len(werte):
        p = plan_person(titel, name, werte)
        if p:
            return p
    kind = bool(KIND.search(titel or "")); T = {w: teile(vorform(w, titel)) for w in werte}
    if sum(len(t) >= 3 for t in T.values()) < 0.9 * len(werte):
        return None
    rang = {"geraet": 0, "schuh": 1, "kleid": 1, "alter": 1, "us": 1, "wort": 2, "mass": 2, "laenge": 3, "menge": 4, "korb": 1, "sitze": 1, "speicher": 2, "inhalt": 3}
    zu, klassen, unklar, nah = {}, collections.Counter(), [], {}
    for w, t in T.items():
        tr = [(i, e) for i, e in ((i, erkenne(t[i], kind)) for i in range(0, len(t), 2)) if e and (e[1] != "korb" or BUSEN.search(titel or ""))]
        if len(t) < 3 or not tr:
            unklar.append(w); continue
        tr.sort(key=lambda x: (rang[x[1][1]], -x[0]))                                        # die Schuhgrösse geht vor Absatzhöhe und Menge
        i, e = tr[0]; klassen[(e[0], e[1])] += 1; zu[w] = (ohne(t, i), e); nah[w] = i in (0, len(t) - 1)
    if unklar:
        return {"sicher": False, "grund": f"ohne erkannte Grösse: {unklar[:4]}", "felder": [], "zu": {}} if len(unklar) <= 0.3 * len(werte) and zu else None
    if len({k[0] for k in klassen}) > 1:
        return {"sicher": False, "grund": f"mehrere Grössenarten {dict(klassen)}", "felder": [], "zu": {}}
    gfeld = klassen.most_common(1)[0][0][0]
    # Teile, die bei allen gleich sind und nichts sagen, fallen weg («…, USB», «…, 1 Stück», Lieferantennummer)
    R = {w: r for w, (r, _) in zu.items()}
    while min(len(r) for r in R.values()) >= 3:
        for wo in (0, -1):
            k = {r[wo].strip().lower() for r in R.values()}
            if len(k) == 1 and LEER.match(next(iter(k))):
                R = {w: (r[2:] if wo == 0 else r[:-2]) for w, r in R.items()}; break
        else:
            break
    kopf = {w: re.sub(r"^\d{3,5}[A-Za-z]?\s+(?!(?:stück|stk|paar|watt)\b)(?=[A-Za-zÄÖÜäöü]{3})", "", r[0], flags=re.I) for w, r in R.items()}
    if len({(kopf[w], *r[1:]) for w, r in R.items()}) == len({tuple(r) for r in R.values()}):
        R = {w: [kopf[w], *r[1:]] for w, r in R.items()}
    einzel, drittes = {w: "".join(r).strip() for w, r in R.items()}, None
    if all(len(r) >= 3 for r in R.values()):
        for schnitt in (-1, 1):
            p = {w: ("".join(r[:schnitt - 1]) if schnitt < 0 else r[0], r[-1] if schnitt < 0 else "".join(r[2:])) for w, r in R.items()}
            A, B = {_gleich(a.strip()) for a, _ in p.values()}, {_gleich(b.strip()) for _, b in p.values()}
            voll = len({(_gleich(a.strip()), _gleich(b.strip())) for a, b in p.values()}) / (len(A) * len(B))
            n3 = feldname({b for _, b in p.values()}, titel)
            if n3 == "Ausführung" and all(nah.values()) and farbig({b for _, b in p.values()}) and farbig({a for a, _ in p.values()}):
                continue                                                                     # «Schwarz / Blau» ist ein Farbpaar, keine Farbe mit Zusatz
            if (2 <= len(B) <= 6 and voll >= (0.8 if n3 == "Ausführung" else 0.6)) or (len(B) == 1 and n3 in ("Absatzhöhe", "Menge", "Futter", "Füllung", "Material")):
                drittes = {w: b for w, (a, b) in p.items()}; einzel = {w: a for w, (a, b) in p.items()}; break
    felder, spalten = [], []

    def feld(n, abb):
        w = {}
        for x in werte:
            v = _gross(abb[x].strip(" ,·/-")); w.setdefault(_gleich(v), v)
        felder.append((n, list(w.values()))); spalten.append({x: w[_gleich(abb[x].strip(" ,·/-"))] for x in werte})
    einzel = _motive(einzel, werte)
    if drittes:
        drittes = {w: (erkenne(v) or ("", "", v.strip()))[2] if (erkenne(v) or ("",))[0] == "Menge" else v for w, v in drittes.items()}
        if feldname({v.strip() for v in drittes.values()}, titel) == "Futter":
            drittes = {w: "Ungefüttert" if UNGEF.match(v.strip()) else v for w, v in drittes.items()}
    gw = _groessen({w: e[2] for w, (_, e) in zu.items()}); ein = {v.lower() for v in einzel.values()}
    basis = re.split(r"\s*(?:&|/|\+|\bund\b)\s*", name)[0].strip() or name
    if basis == gfeld or basis in ("Abmessung", "Grösse"):
        basis = feldname(set(einzel.values()), titel)
    if basis in ("Ausführung", "Variante", "Modell") and farbig(einzel.values()):
        basis = "Farbe"
    if basis == "Farbe" and (all(re.match(r"(?i)(?:mit|ohne|nur) ", v.strip()) for v in einzel.values()) or all((erkenne(v) or ("",))[0] == "Menge" for v in einzel.values()) or all(PLATZ.match(v.strip()) for v in einzel.values())):
        basis = feldname({v.strip() for v in einzel.values()}, titel)
    if basis == "Farbe" and farblos(einzel.values()):
        basis = "Ausführung"
    if gfeld == "Grösse" and LANG.search(titel or "") and {e[1] for _, e in zu.values()} == {"laenge"} and all(re.search(r"\d (?:m|cm)$", v) for v in gw.values()):
        gfeld = "Länge"
    if not (len(ein) == 1 and LEER.match(next(iter(ein)))):
        feld(basis, einzel)
    if not (len(set(gw.values())) == 1 and next(iter(gw.values())) in ("1 Stück", "1 Paar", "Klein", "Mittel", "Gross")):
        feld(gfeld, gw)
    if drittes:
        n3 = feldname(set(drittes.values()), titel); da = {n for n, _ in felder}
        if n3 == "Ausführung" and "Farbe" not in da and farbig(drittes.values()):
            n3 = "Farbe"
        feld(n3 if n3 not in da else "Variante", drittes)
    neu = {w: [x[w] for x in spalten] for w in werte}; grund = []
    if len({tuple(x.lower() for x in v) for v in neu.values()}) != len(werte):
        return {"sicher": False, "grund": "nicht eindeutig", "felder": felder, "zu": neu}
    if len({n for n, _ in felder}) != len(felder):
        return {"sicher": False, "grund": "zwei Felder gleichen Namens", "felder": felder, "zu": neu}
    k = 1
    for _, w in felder:
        k *= len(w)
    if len(werte) / k < (0.6 if len(werte) >= 12 else 0.75):
        grund.append(f"Raster nur {len(werte) / k:.0%}")
    if len({x[1] for x in klassen} - {"wort"}) > 1:
        grund.append(f"gemischte Schreibweisen {sorted(x[1] for x in klassen)}")
    if any(MASSREST.search(v) for v in (set(einzel.values()) if felder and felder[0][0] not in (gfeld, "Menge") else ())):
        grund.append("Mass im Farbteil")
    if any(erkenne(v, kind) for v in einzel.values() if len(ein) > 1):
        grund.append("Farbteil ist selbst eine Grösse")
    if any(re.fullmatch(r"\d{1,3}", v.strip()) for v in einzel.values()):
        grund.append("Farbteil ist nur eine Zahl")
    if any(k[1] == "schuh" for k in klassen) and not (FUSSWARE.search(titel or "") or kind):
        grund.append("Schuhgrösse bei einer Ware ohne Schuhgrösse")
    felder = [(n, sorted(w, key=rangfolge)) if n in (gfeld, "Absatzhöhe", "Menge", "Dicke") else (n, w) for n, w in felder]
    return {"sicher": not grund, "grund": "; ".join(grund), "felder": felder, "zu": neu}


ORDNEN = ("Grösse", "Länge", "Menge", "Absatzhöhe", "Dicke", "Durchmesser", "Breite", "Inhalt", "Sehstärke", "Speicherkarte", "Speicher")
WFOLGE = ["Neugeboren", "Klein", "Mittel", "Gross", "Sehr gross", "Übergrösse", "Einheitsgrösse"]
KFOLGE = ["XXS", "XS", "S", "M", "L", "XL", "XXL", "2XL", "XXXL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL", "9XL"]


def rangfolge(w):
    if w.upper() in KFOLGE:
        return (0, KFOLGE.index(w.upper()), 0.0, w)
    m = re.fullmatch(rf"({KLEID})–({KLEID})", w, re.I)
    if m and m[1].upper() in KFOLGE and m[2].upper() in KFOLGE:
        return (0, KFOLGE.index(m[1].upper()), KFOLGE.index(m[2].upper()) / 100, w)
    if w in WFOLGE:
        return (0, 100 + WFOLGE.index(w), 0.0, w) if w != "Neugeboren" else (0, -1, 0.0, w)
    z = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", w)]
    if "Jahr" in w:
        z = [x * 12 for x in z]
    if re.search(r"\d (?:TB|l)$", w):
        z = [x * 1000 for x in z]
    if re.search(r"\d cm$", w):
        return (1, 1, *(z[:1] or [1e9]), w) if len(z) < 2 else (1, 1, z[0] + z[1] / 1000, w)  # Zentimeter hinter Monate und Jahre
    return (1, 0, *(z[:1] or [1e9]), w) if len(z) < 2 else (1, 0, z[0] + z[1] / 1000, w)


# ---- Shop --------------------------------------------------------------------------------------------------------------------------------------------------
FRAGE = "query($i:ID!,$c:String){product(id:$i){id title status options{id name optionValues{id name hasVariants}} variants(first:100,after:$c){pageInfo{hasNextPage endCursor} nodes{id sku price selectedOptions{name value}}}}}"


def lesen(gql, gid):
    p, c, V = None, None, []
    while True:
        q = gql(FRAGE, {"i": gid, "c": c})["product"]
        if not q:
            return None
        p = p or q; V += q["variants"]["nodes"]; s = q["variants"]["pageInfo"]
        if not s["hasNextPage"]:
            return {**p, "variants": V}
        c = s["endCursor"]


def anpassen(z, h):
    """Von Hand gelesener Fall: Feldnamen und fertige Teilwerte berichtigen; danach gilt er als freigegeben, wenn alles eindeutig bleibt."""
    if h and h.get("zu"):                                                                    # ganzer Plan von Hand: {"felder": [Namen], "zu": {alter Wert: [Teil je Feld]}}
        N, zu = h["felder"], h["zu"]
        w = [list(dict.fromkeys(v[k] for v in zu.values())) for k in range(len(N))]
        w = [sorted(x, key=rangfolge) if n in ORDNEN else x for n, x in zip(N, w)]
        ok = len({tuple(x.lower() for x in v) for v in zu.values()}) == len(zu) and len(set(N)) == len(N) and all(len(v) == len(N) and all(x.strip() for x in v) for v in zu.values())
        return {"felder": list(zip(N, w)), "zu": zu, "sicher": ok, "grund": "" if ok else "Handangabe nicht eindeutig"}
    if not h or not z or not z["zu"]:
        return z
    na, wa = h.get("namen", {}), h.get("werte", {}); zu = {w: [wa.get(t, t) for t in v] for w, v in z["zu"].items()}
    felder = []
    for k, (n, w) in enumerate(z["felder"]):
        neu = list(dict.fromkeys(wa.get(x, x) for x in w)); felder.append((na.get(n, n), neu))
    ok = len({tuple(x.lower() for x in v) for v in zu.values()}) == len(zu) and len({n for n, _ in felder}) == len(felder)
    return {"felder": felder, "zu": zu, "sicher": ok, "grund": "" if ok else "Handangabe nicht eindeutig"}


def feld_waehlen(p, h=None):
    """Das eine Feld mit mehreren Werten; die übrigen Felder müssen festen Wert haben und in die Grenze von drei passen. Eine Handangabe {"feld": Name} geht vor."""
    if h and h.get("feld"):
        return next((o for o in p["options"] if o["name"] == h["feld"]), None)
    mehr = [o for o in p["options"] if len({v["value"] for x in p["variants"] for v in x["selectedOptions"] if v["name"] == o["name"]}) > 1]
    if not mehr:                                                                             # eine einzige Ausführung «Weiss-Einheitsgrösse»
        mehr = [o for o in p["options"] if p["variants"] and all(EINHEIT.match(v["value"]) for x in p["variants"] for v in x["selectedOptions"] if v["name"] == o["name"])]
    return mehr[0] if len(mehr) == 1 else None


def schreiben(gql, p, o, z, sicher):
    alt = {v["id"]: next(s["value"] for s in v["selectedOptions"] if s["name"] == o["name"]) for v in p["variants"]}
    if any(w not in z["zu"] for w in alt.values()):
        return "live anders"
    haupt = o["name"] if o["name"] in {f[0] for f in z["felder"]} else z["felder"][0][0]      # dieses Feld behält seinen Platz, notfalls unter neuem Namen
    # halbfertige Trennung von früher: das Feld «Grösse» steht schon da, aber jede Ausführung trägt denselben Wert → weiterbenutzen statt neu anlegen
    fest = {x["name"]: next(s["value"] for s in p["variants"][0]["selectedOptions"] if s["name"] == x["name"]) for x in p["options"] if x["name"] != o["name"]}
    da = {n: w for n, w in fest.items() if n in {f[0] for f in z["felder"]}}
    if any(len({s["value"] for v in p["variants"] for s in v["selectedOptions"] if s["name"] == n}) > 1 for n in da):
        return "Feldname gibt es schon"
    neu = [f for f in z["felder"] if f[0] != haupt and f[0] not in da]
    if haupt in da:
        return "Feldname gibt es schon"
    if len(p["options"]) + len(neu) > 3:
        return "mehr als drei Felder"
    sicher({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "id": p["id"], "titel": p["title"], "feld": o["name"], "alt": alt, "felder": z["felder"], "haupt": haupt, "neu": [f[0] for f in neu], "fest": da})
    if haupt != o["name"]:
        r = gql("mutation($p:ID!,$o:OptionUpdateInput!){productOptionUpdate(productId:$p,option:$o,variantStrategy:LEAVE_AS_IS){userErrors{message}}}", {"p": p["id"], "o": {"id": o["id"], "name": haupt}})["productOptionUpdate"]
        if r["userErrors"]:
            return "FEHLER Feldname: " + r["userErrors"][0]["message"][:120]
    r = {"userErrors": []} if not neu else gql("mutation($p:ID!,$o:[OptionCreateInput!]!){productOptionsCreate(productId:$p,options:$o,variantStrategy:LEAVE_AS_IS){userErrors{field message code}}}",
            {"p": p["id"], "o": [{"name": n, "values": [{"name": x} for x in w]} for n, w in neu]})["productOptionsCreate"]
    if r["userErrors"]:
        return "FEHLER Felder: " + r["userErrors"][0]["message"][:120]
    namen = [f[0] for f in z["felder"]]
    V = [{"id": i, "optionValues": [{"optionName": n, "name": x} for n, x in zip(namen, z["zu"][w])]} for i, w in alt.items()]
    for k in range(0, len(V), 100):
        r = gql("mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{field message code}}}", {"p": p["id"], "v": V[k:k + 100]})["productVariantsBulkUpdate"]
        if r["userErrors"]:
            return "FEHLER Ausführungen: " + r["userErrors"][0]["message"][:120]
    return pruefen(p, ordnen(gql, p["id"], z), o["name"], z)


def ordnen(gql, gid, z):
    """Werte in die geplante Reihenfolge bringen (Grössen aufsteigend); Shopify legt sie sonst in der Reihenfolge der Ausführungen an. → frisch gelesener Artikel."""
    p = lesen(gql, gid); plan_w = dict(z["felder"]); n = [f[0] for f in z["felder"]] + [o["name"] for o in p["options"] if o["name"] not in plan_w]
    da = {o["name"]: [v["name"] for v in o["optionValues"]] for o in p["options"]}
    soll = [{"name": k, "values": [{"name": x} for x in (plan_w.get(k) or da[k]) if x in da[k]]} for k in n]
    if [(o["name"], da[o["name"]]) for o in p["options"]] == [(o["name"], [v["name"] for v in o["values"]]) for o in soll]:
        return p
    r = gql("mutation($p:ID!,$o:[OptionReorderInput!]!){productOptionsReorder(productId:$p,options:$o){userErrors{message}}}", {"p": gid, "o": soll})["productOptionsReorder"]["userErrors"]
    if r:
        print("    Reihenfolge nicht gesetzt:", r[0]["message"][:120], flush=True)
    return lesen(gql, gid)


def pruefen(vor, nach, feld, z):
    """Rücklesen: gleiche Ausführungen, gleiche SKU und Preise, jede trägt ihre neuen Werte, keine alten Werte mehr an einer Ausführung."""
    a, b = {v["id"]: v for v in vor["variants"]}, {v["id"]: v for v in nach["variants"]}
    if set(a) != set(b):
        return f"RÜCKLESEN: {len(a)} → {len(b)} Ausführungen"
    namen = [f[0] for f in z["felder"]]
    for i, v in a.items():
        w = next(s["value"] for s in v["selectedOptions"] if s["name"] == feld); n = {s["name"]: s["value"] for s in b[i]["selectedOptions"]}
        if (v["sku"], v["price"]) != (b[i]["sku"], b[i]["price"]) or [n.get(x) for x in namen] != z["zu"][w]:
            return f"RÜCKLESEN: {w} → {n}"
    return "ok"                                                                             # Altwerte ohne Ausführung bleiben in der Verwaltung stehen, der Laden zeigt sie nicht (gemessen 28.12. an der Diamantmuster-Hülle)


def zurueck(gql, gid):
    s = [json.loads(l) for l in open(os.path.join(D, "sicherung.jsonl"), encoding="utf-8")]
    s = [x for x in s if x["id"] == gid][-1]; p = lesen(gql, gid)
    fest = [{"optionName": n, "name": w} for n, w in s.get("fest", {}).items()]
    V = [{"id": i, "optionValues": [{"optionName": s.get("haupt", s["feld"]), "name": w}, *fest]} for i, w in s["alt"].items() if i in {v["id"] for v in p["variants"]}]
    for k in range(0, len(V), 100):
        r = gql("mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{message}}}", {"p": gid, "v": V[k:k + 100]})["productVariantsBulkUpdate"]["userErrors"]
        if r:
            return r[0]["message"]
    weg = [o["id"] for o in p["options"] if o["name"] in s["neu"]]
    if weg:
        r = gql("mutation($p:ID!,$o:[ID!]!){productOptionsDelete(productId:$p,options:$o,strategy:NON_DESTRUCTIVE){userErrors{message}}}", {"p": gid, "o": weg})["productOptionsDelete"]["userErrors"]
        if r:
            return r[0]["message"]
    if s.get("haupt", s["feld"]) != s["feld"]:
        gql("mutation($p:ID!,$o:OptionUpdateInput!){productOptionUpdate(productId:$p,option:$o,variantStrategy:LEAVE_AS_IS){userErrors{message}}}", {"p": gid, "o": {"id": next(o["id"] for o in p["options"] if o["name"] == s["haupt"]), "name": s["feld"]}})
    n = lesen(gql, gid)
    return "ok" if {v["id"]: next(x["value"] for x in v["selectedOptions"] if x["name"] == s["feld"]) for v in n["variants"]} == s["alt"] else "RÜCKLESEN abweichend"


def kandidaten():
    h = _hand()
    for l in open(EXPORT, encoding="utf-8"):
        d = json.loads(l)
        if d.get("status", "ACTIVE") != "ACTIVE":
            continue
        O = [(o["name"], o.get("values") or [v["name"] for v in o.get("optionValues", [])]) for o in d.get("options") or []]
        O = [o for o in O if len(o[1]) > 1] or [o for o in O if o[1] and EINHEIT.match(o[1][0])]
        if len(O) == 1 and plan(d["title"], *O[0]) or O and d["id"].split("/")[-1] in h:
            yield d["id"]


def selbsttest():
    global D
    F, N = [], [0]

    def ok(n, ist, soll):
        N[0] += 1
        if ist != soll:
            F.append(f"{n}\n     ist  {ist}\n     soll {soll}")
    f = lambda t, w, n="Farbe": (lambda z: z and (z["felder"], z["sicher"]))(plan(t, n, w))
    ok("Farbe und Schuhgrösse", f("Kinderschuhe", ["Braun-21", "Braun-22", "Rot-21", "Rot-22"]), ([("Farbe", ["Braun", "Rot"]), ("Grösse", ["21", "22"])], True))
    ok("mit Futter", f("Kinder-Stiefeletten", [f"{a}-{g}-{x}" for a in ("Braun", "Grau") for g in (22, 21) for x in ("dünn", "gefüttert")]),
       ([("Farbe", ["Braun", "Grau"]), ("Grösse", ["21", "22"]), ("Futter", ["Dünn", "Gefüttert"])], True))
    ok("Absatzhöhe", f("Elegante Pumps", [f"{a}-{g}-{x} cm" for a in ("Schwarz", "Weiss") for g in (34, 35) for x in (6, 8)])[0][2], ("Absatzhöhe", ["6 cm", "8 cm"]))
    ok("Gerät", f("Telefonhülle", ["Grau-IPhone14promax", "Grau, iPhone 13 Pro Max", "Braun-IPhone14promax", "Braun-IPhone13promax", "Grau-IPhone17", "Braun-IPhone17"]),
       ([("Farbe", ["Grau", "Braun"]), ("Modell", ["iPhone 13 Pro Max", "iPhone 14 Pro Max", "iPhone 17"])], True))
    ok("Spanne bleibt ganz", f("Hausschuhe", ["Blau, 36–37", "Blau, 38–39", "Rot-36-37", "Rot-38-39"])[0][1], ("Grösse", ["36–37", "38–39"]))
    ok("Babyalter", f("Body", ["Blau-0to3M", "Blau-3to6M", "Rot-0to3M", "Rot-3to6M"])[0][1], ("Grösse", ["0–3 Monate", "3–6 Monate"]))
    ok("Farbpaar bleibt", f("Sneaker", ["Schwarz / Rot, 39", "Schwarz / Rot, 40", "Weiss, 39", "Weiss, 40"])[0][0], ("Farbe", ["Schwarz / Rot", "Weiss"]))
    ok("Leine in Metern heisst Länge", f("Automatische Zugleine", ["Rot-5m", "Blau-5m", "Rot-3m", "Blau-3m"])[0][1], ("Länge", ["3 m", "5 m"]))
    ok("Farbpaar vor der Grösse ist kein drittes Feld", len(f("Jungen-Sandalen", [f"Schwarz / {b}, {g}" for b in ("Blau", "Rot") for g in (28, 29, 30)])[0]), 2)
    ok("Schnallenfarbe hinter der Grösse ist eins", len(f("Stoff-Armband", [f"{a}-{g} mm-{b}" for a in ("Rot", "Blau") for g in (22, 26) for b in ("Schwarz", "Silber")])[0]), 3)
    ok("Einheit nachgezogen", f("Badetuch", ["Rot, 70 × 140", "Rot, 90 × 180 cm", "Blau, 70 × 140 cm", "Blau, 90 × 180 cm"])[0][1], ("Grösse", ["70 × 140 cm", "90 × 180 cm"]))
    ok("«100 Stück» bleibt", f("Federstege", [f"100 Stück, {g} mm" for g in (16, 18, 20, 22)])[0], [("Menge", ["100 Stück"]), ("Grösse", ["16 mm", "18 mm", "20 mm", "22 mm"])])
    ok("verlorener Dezimalpunkt", f("Mädchen-Stiefel", [f"Rot, {g} Innenlänge {i} cm" for g, i in ((21, 135), (22, 14), (23, 145), (24, 15))])[0][1], ("Grösse", ["21 (innen 13.5 cm)", "22 (innen 14 cm)", "23 (innen 14.5 cm)", "24 (innen 15 cm)"]))
    ok("Innenlängen passen nicht → weg", f("Mädchen-Stiefel", [f"Rot, {g} Innenlänge {i} cm" for g, i in ((21, 14), (22, 13), (23, 14.5), (24, 15))])[0][1], ("Grösse", ["21", "22", "23", "24"]))
    ok("Lieferantennummern durchgezählt", f("Kinder-Shirt", [f"{m}style-{g}T" for m in (67192, 6018) for g in (2, 3)])[0][0], ("Ausführung", ["Motiv 1", "Motiv 2"]))
    ok("nur Zahlen als Farbe → Hand", f("Pfeffermühle", ["2, 1 Stück", "2, 2 Stück", "1, 1 Stück", "1, 2 Stück"])[1], False)
    ok("Uhrenarmband hat keine Schuhgrösse", f("Edelstahl-Uhrenarmband", ["Rot, 41", "Rot, 45", "Blau, 41", "Blau, 45"])[1], False)
    ok("Handangabe", (lambda z: (z["felder"], z["sicher"]))(anpassen(plan("Stoff-Armband", "Farbe", [f"{a}-{g} mm-{b}" for a in ("Rot", "Blau") for g in (22, 26) for b in ("Schwarz", "Silber")]), {"namen": {"Ausführung": "Schnalle"}, "werte": {"Rot": "Weinrot"}})), ([("Farbe", ["Weinrot", "Blau"]), ("Grösse", ["22 mm", "26 mm"]), ("Schnalle", ["Schwarz", "Silber"])], True))
    ok("Familie: Farbe, Für, Grösse", f("Pyjama für die ganze Familie", ["Rot · Papa S", "Rot · Papa XL", "Rot · Mama S", "Rot · Kind 2T", "Rot · Kinder 10", "Rot · Baby 12m", "Rot · Baby 18", "Rot · Hund XXL"], "Ausführung & Grösse"),
       ([("Farbe", ["Rot"]), ("Für", ["Papa", "Mama", "Kind", "Baby", "Hund"]), ("Grösse", ["S", "XL", "XXL", "12 Monate", "18 Monate", "2 Jahre", "10 Jahre"])], True))
    ok("Damen35 und Herren 43", f("Freizeitschuhe", [f"Weiss-{p}{g}" for p in ("Damen", "Herren ") for g in (38, 39)])[0], [("Farbe", ["Weiss"]), ("Für", ["Damen", "Herren"]), ("Grösse", ["38", "39"])])
    ok("36 Damen", f("Sneaker", ["Pink, 36 Damen", "Pink, 37 Damen", "Pink, 41 Herren", "Pink, 42 Herren"])[0][2], ("Grösse", ["36", "37", "41", "42"]))
    ok("Paaruhr ohne Grösse", f("Uhr für Paare", ["Silber Herren", "Silber Damen", "Gold Herren", "Gold Damen"])[0], [("Farbe", ["Silber", "Gold"]), ("Für", ["Herren", "Damen"])])
    ok("Junge 100 sind Zentimeter", f("Partnerlook", ["Lila, Junge 100", "Lila, Junge 110", "Lila, Mutter S", "Lila, Vater XL"])[0][2][1], ["S", "XL", "100 cm", "110 cm"])
    ok("Babygrösse ohne Wort", f("Partnerlook", ["Rosa, 3M", "Rosa, 12M", "Rosa, Mutter S", "Rosa, Mutter M", "Rosa, Jungen XS", "Rosa, Vater L", "Rosa, Vater XL"])[0][1:], [("Für", ["Baby", "Mama", "Junge", "Papa"]), ("Grösse", ["XS", "S", "M", "L", "XL", "3 Monate", "12 Monate"])])
    ok("Alter und Körperlänge", f("Pyjama", ["Weiss · Papa S", "Weiss · Mama M", "Weiss · Kind 2T90", "Weiss · Baby 90 12–18M"])[0][2][1], ["S", "M", "12–18 Monate", "2 Jahre (90 cm)"])
    ok("Grösse als eigener Teil", f("Baby-Set", [f"Zufällig-{g} m, {p}" for g in (3, 6) for p in ("Jungen", "Mädchen")])[0], [("Farbe", ["Zufällig"]), ("Für", ["Junge", "Mädchen"]), ("Grösse", ["3 Monate", "6 Monate"])])
    ok("jedes Modell nur für eine Person", plan("Sportuhr", "Farbe", ["31 Schwarz Herren", "32 Blau Herren", "33 Rot Damen", "34 Pink Damen", "35 Weiss Damen"]), None)
    ok("nur Herren → kein Personenfeld", plan("Herrenuhr", "Farbe", ["Schwarz Herren", "Blau Herren", "Grün Herren", "Rot Herren"]), None)
    ok("Papa ohne Grösse → Hand", f("Familie", ["Papa", "Rot · Papa S", "Rot · Papa M", "Rot · Mama S", "Rot · Mama M", "Rot · Mama L", "Rot · Baby 6", "Rot · Baby 9", "Rot · Baby 12", "Rot · Kind 2"])[1], False)
    ok("doppelte US-Grösse bleibt liegen", (plan("Stiefel", "Farbe", ["Rot-5 Damen 4 Herren", "Rot-6 Damen 5 Herren", "Rot-7 Damen 6 Herren", "Rot-8 Damen 7 Herren"]) or {"sicher": False})["sicher"], False)
    ok("Dezimalkomma", f("Teller", ["Blau, 20,5 cm", "Blau, 25,5 cm", "Grün, 20,5 cm", "Grün, 25,5 cm"])[0], [("Farbe", ["Blau", "Grün"]), ("Grösse", ["20.5 cm", "25.5 cm"])])
    ok("Schuh 43 mit Absatz 20 cm", f("Laufsteg-Pumps", [f"Pink-{g}-{a} cm" for g in (42, 43) for a in (15, 20)] + [f"Rot-{g}-{a} cm" for g in (42, 43) for a in (15, 20)])[0][1], ("Grösse", ["42", "43"]))
    ok("«1 Stück» überall fällt weg", f("Armreif", [f"Muster {k}, 1 Stück" for k in range(1, 6)]), ([("Ausführung", [f"Muster {k}" for k in range(1, 6)])], True))
    ok("«5 Paar» überall bleibt sichtbar", f("Sandalen", [f"{a}, {g}, 5 Paar" for a in ("Rot", "Blau") for g in (36, 37)])[0][2], ("Menge", ["5 Paar"]))
    ok("Nummer vor der Farbe", f("Boots", ["9917 Hellbraun-38", "9917 Hellbraun-39", "9917 Schwarz-38", "9917 Schwarz-39"])[0][0], ("Farbe", ["Hellbraun", "Schwarz"]))
    ok("Feld hiess Grösse", f("Kissenhülle", ["30 × 50 cm, mit Füllung", "30 × 50 cm, nur Bezug", "45 × 45 cm, mit Füllung", "45 × 45 cm, nur Bezug"], "Grösse")[0], [("Füllung", ["Mit Füllung", "Nur Bezug"]), ("Grösse", ["30 × 50 cm", "45 × 45 cm"])])
    ok("Ausführung mit Farben heisst Farbe", f("Hoodie-Set", [f"{a}, {g}, {x}" for a in ("Schwarz", "Grau") for g in ("M", "L") for x in ("Hose", "Hoodie")], "Ausführung")[0], [("Farbe", ["Schwarz", "Grau"]), ("Grösse", ["M", "L"]), ("Ausführung", ["Hose", "Hoodie"])])
    ok("Neugeboren", f("Baby-Overall", ["Rot-0to3M", "Rot-Neugeboren", "Blau-0to3M", "Blau-Neugeboren"])[0][1], ("Grösse", ["Neugeboren", "0–3 Monate"]))
    ok("Innenlänge", f("Kinder-Sandalen", ["Rot, 28 Innenlänge 17.8 cm", "Rot, 29 Innenlänge 18.4 cm", "Blau, 28, Innenlänge 17.8 cm", "Blau, 29 Innenlänge 18.4 cm"])[0][1], ("Grösse", ["28 (innen 17.8 cm)", "29 (innen 18.4 cm)"]))
    ok("Einheitsgrösse klebt an zwei Farben", f("Häkelmütze", ["Beige-Einheitsgrösse", "Schwarz-Einheitsgrösse"]), ([("Farbe", ["Beige", "Schwarz"]), ("Grösse", ["Einheitsgrösse"])], True))
    ok("Einheitsgrösse an einer Farbe", f("Tanktop", ["Weiss, Einheitsgrösse"]), ([("Farbe", ["Weiss"]), ("Grösse", ["Einheitsgrösse"])], True))
    ok("Ausführung mit Farbe heisst Farbe", f("Pullover", ["Grau, Einheitsgrösse"], "Ausführung")[0][0], ("Farbe", ["Grau"]))
    ok("Modell bleibt Modell", f("Kimono", ["Modell 01, Einheitsgrösse", "Modell 07, Einheitsgrösse"], "Modell")[0][0], ("Modell", ["Modell 01", "Modell 07"]))
    ok("weite Einheitsgrösse → Hand", f("Kleid", ["Blau gemustert, weite Einheitsgrösse"])[1], False)
    ok("S Einheitsgrösse → Hand", f("Rock", ["Schwarz-S Einheitsgrösse", "Rot-Einheitsgrösse"])[1], False)
    ok("nur teilweise Einheitsgrösse", plan("Mütze", "Farbe", ["Schwarz-Einheitsgrösse", "Rot"]), None)
    ok("Einheitsgrösse allein", plan("Mütze", "Grösse", ["Einheitsgrösse"]), None)
    ok("doppelte Farbe → Hand", f("Mütze", ["Rot-Einheitsgrösse", "Rot, Einheitsgrösse"])[1], False)
    ok("nur Farben", plan("Hülle", "Farbe", ["Rot", "Blau", "Schwarz-Weiss", "Grün"]), None)
    ok("Rest nicht erkannt → Hand", f("Schuh", ["Rot-38", "Rot-39", "Rot-40", "Blau-Gross-Sonder"])[1], False)
    ok("Mass im Farbteil → Hand", f("Vorhang", ["Rot 20 cm breit-1.5 m", "Rot 20 cm breit-2 m", "Blau-1.5 m", "Blau-2 m"])[1], False)
    ok("doppelte Kombination → Hand", plan("Schuhe", "Farbe", ["Rot-38", "Rot, 38", "Rot-39", "Blau-39"])["grund"], "nicht eindeutig")
    ok("Reihenfolge", sorted(["XL", "S", "3XL", "M"], key=rangfolge) + sorted(["12–18 Monate", "2 Jahre", "3–6 Monate"], key=rangfolge), ["S", "M", "XL", "3XL", "3–6 Monate", "12–18 Monate", "2 Jahre"])
    ok("Futter: einzeln = ungefüttert", f("Stiefel", [f"{a}-{g}-{x}" for a in ("Braun", "Schwarz") for g in (37, 38) for x in ("Einzeln", "Gefüttert")])[0][2], ("Futter", ["Ungefüttert", "Gefüttert"]))
    ok("Dicke in mm", f("Carbon-Einlegesohle", [f"Schwarz, {x}, {g}" for g in (37, 38, 39) for x in ("0.8 mm", "1.0 mm")])[0][2], ("Dicke", ["0.8 mm", "1.0 mm"]))
    ok("Schreibvarianten zusammen", f("Kinder Pyjama", [f"Rot, Jungen {x}, {g} Jahre" for g, x in ((2, "Pyjama-Set"), (3, "Pyjama Set"), (4, "Pyjama Set"), (5, "Pyjama-Set"))])[0][0][1], ["Rot, Jungen Pyjama-Set"])
    ok("1.5 und 15 bleiben zwei", len(f("Kissen", [f"Muster 1.5 {a}, {g}" for a in ("Rot", "Blau") for g in ("S", "M")] + [f"Muster 15 {a}, {g}" for a in ("Rot", "Blau") for g in ("S", "M")])[0][0][1]), 4)
    ok("keine Farbe → Ausführung", f("Magnetische Wimpern", [f"{a}, {g} Stück" for a in ("Dicht", "Locker") for g in (1, 2)])[0][0][0], "Ausführung")
    ok("Kleine Schuhe sind keine Leine", f("Kleine Blumen Schuhe", ["Rot, 11 cm", "Rot, 12 cm", "Blau, 11 cm", "Blau, 12 cm"])[0][1][0], "Grösse")
    ok("gebeugte Farbe bleibt Farbe", f("Hausschuhe", ["Brauner Bär, 26–27", "Brauner Bär, 28–29", "Grauer Bär, 26–27", "Grauer Bär, 28–29"])[0][0][0], "Farbe")
    ok("Breite × Höhe", f("Gardine", [f"{a}, Breite 100 X Höhe {h}" for a in ("Rot", "Weiss") for h in (130, 200)])[0][1], ("Grösse", ["100 × 130 cm", "100 × 200 cm"]))
    ok("voller Plan von Hand", (lambda z: (z["felder"], z["sicher"]))(anpassen(None, {"felder": ["Farbe", "Grösse"], "zu": {"A": ["Rot", "L"], "B": ["Rot", "S"]}})), ([("Farbe", ["Rot"]), ("Grösse", ["S", "L"])], True))
    ok("voller Plan doppelt → nein", anpassen(None, {"felder": ["Farbe", "Grösse"], "zu": {"A": ["Rot", "S"], "B": ["Rot", "S"]}})["sicher"], False)

    # Schreibweg an einem nachgebauten Shop
    class Laden:
        """Shopify im Kleinen: Werte entstehen in der Reihenfolge der Ausführungen, die Reihenfolge ändert nur productOptionsReorder."""
        def __init__(self, feld, werte, kaputt=""):
            self.f, self.kaputt, self.ordnung = [feld], kaputt, {}
            self.v = [{"id": f"v{k}", "sku": f"S{k}", "price": "9", "o": {feld: w}} for k, w in enumerate(werte)]; self.leer = {}

        def stand(self):
            O = []
            for n in self.f:
                w = list(dict.fromkeys(v["o"][n] for v in self.v)); w = [x for x in self.ordnung.get(n, []) if x in w] + [x for x in w if x not in self.ordnung.get(n, [])]
                O.append({"id": n, "name": n, "optionValues": [{"id": x, "name": x, "hasVariants": True} for x in w] + [{"id": x, "name": x, "hasVariants": False} for x in self.leer.get(n, [])]})
            return {"id": G + "1", "title": "Schuhe", "status": "ACTIVE", "options": O, "variants": {"pageInfo": {"hasNextPage": False, "endCursor": None},
                    "nodes": [{"id": v["id"], "sku": v["sku"], "price": v["price"], "selectedOptions": [{"name": n, "value": v["o"][n]} for n in self.f]} for v in self.v]}}

        def gql(self, q, x):
            if "OptionsCreate" in q:
                for n in x["o"]:
                    self.f.append(n["name"])
                    for v in self.v:
                        v["o"][n["name"]] = n["values"][0]["name"]
                return {"productOptionsCreate": {"userErrors": []}}
            if "productOptionUpdate" in q:
                alt, neu = x["o"]["id"], x["o"]["name"]; self.f = [neu if n == alt else n for n in self.f]
                for v in self.v:
                    v["o"][neu] = v["o"].pop(alt)
                return {"productOptionUpdate": {"userErrors": []}}
            if "OptionsReorder" in q:
                if self.kaputt != "ordnung":
                    self.f = [o["name"] for o in x["o"]]; self.ordnung = {o["name"]: [w["name"] for w in o["values"]] for o in x["o"]}
                return {"productOptionsReorder": {"userErrors": [] if self.kaputt != "ordnung" else [{"message": "geht nicht"}]}}
            if "OptionsDelete" in q:
                self.f = [n for n in self.f if n not in x["o"]]
                for v in self.v:
                    v["o"] = {n: w for n, w in v["o"].items() if n in self.f}
                return {"productOptionsDelete": {"userErrors": []}}
            if "BulkUpdate" in q:
                for u in x["v"]:
                    v = next(y for y in self.v if y["id"] == u["id"])
                    for o in u["optionValues"]:
                        if o["optionName"] in v["o"]:
                            v["o"][o["optionName"]] = o["name"]
                if self.kaputt == "sku":
                    self.v[0]["sku"] = "X"
                if self.kaputt == "leer":
                    self.leer = {self.f[0]: ["Rot-22"]}
                return {"productVariantsBulkUpdate": {"userErrors": []}}
            return {"product": self.stand()}

    def lauf(feld, werte, kaputt="", log=None):
        L = Laden(feld, werte, kaputt); p = lesen(L.gql, G + "1"); o = feld_waehlen(p)
        return L, schreiben(L.gql, p, o, plan("Schuhe", feld, werte), (log if log is not None else []).append)
    W = [f"{a}-{g}" for a in ("Braun", "Rot") for g in (22, 21)]; log = []
    L, r = lauf("Farbe", W, log=log); st = L.stand()
    ok("Schreiben", r, "ok")
    ok("Sicherung", (len(log), log[0]["alt"]["v3"], log[0]["neu"]), (1, "Rot-21", ["Grösse"]))
    ok("Ergebnis", [[s["value"] for s in v["selectedOptions"]] for v in st["variants"]["nodes"]], [["Braun", "22"], ["Braun", "21"], ["Rot", "22"], ["Rot", "21"]])
    ok("Grössen aufsteigend", [v["name"] for v in st["options"][1]["optionValues"]], ["21", "22"])
    ok("fremde SKU fällt auf", lauf("Farbe", W, "sku")[1][:9], "RÜCKLESEN")
    ok("leerer Altwert stört nicht", lauf("Farbe", W, "leer")[1], "ok")
    ok("ohne Reihenfolge trotzdem getrennt", lauf("Farbe", W, "ordnung")[1], "ok")
    import tempfile
    alt_d, D = D, tempfile.mkdtemp()
    for feld in ("Farbe", "Farbe & Grösse"):                                                 # das zweite Mal wird auch der Feldname geändert
        log = []; L, r = lauf(feld, W, log=log); open(os.path.join(D, "sicherung.jsonl"), "w", encoding="utf-8").write(json.dumps(log[0]) + "\n")
        ok(f"Rückweg {feld}", (r, zurueck(L.gql, G + "1"), [o["name"] for o in L.stand()["options"]], [v["o"][feld] for v in L.v]), ("ok", "ok", [feld], W))
    L = Laden("Farbe", W); L.f.append("Grösse")                                              # halbfertig: Feld da, überall derselbe Wert
    for v in L.v:
        v["o"]["Grösse"] = "21"
    log = []; p = lesen(L.gql, G + "1"); r = schreiben(L.gql, p, feld_waehlen(p), plan("Schuhe", "Farbe", W), log.append)
    ok("halbfertige Trennung fertig machen", (r, [list(v["o"].values()) for v in L.v], L.f), ("ok", [["Braun", "22"], ["Braun", "21"], ["Rot", "22"], ["Rot", "21"]], ["Farbe", "Grösse"]))
    open(os.path.join(D, "sicherung.jsonl"), "w", encoding="utf-8").write(json.dumps(log[0]) + "\n")
    ok("Rückweg halbfertig", (zurueck(L.gql, G + "1"), {v["o"]["Grösse"] for v in L.v}, [v["o"]["Farbe"] for v in L.v]), ("ok", {"21"}, W))
    L = Laden("Farbe", W); L.f.append("Grösse")
    for k, v in enumerate(L.v):
        v["o"]["Grösse"] = str(k)
    p = lesen(L.gql, G + "1"); ok("echtes zweites Feld wird nie überschrieben", schreiben(L.gql, p, next(o for o in p["options"] if o["name"] == "Farbe"), plan("Schuhe", "Farbe", W), [].append), "Feldname gibt es schon")
    ok("Handangabe wählt das Feld", (feld_waehlen(p), feld_waehlen(p, {"feld": "Farbe"})["name"]), (None, "Farbe"))
    D = alt_d
    for a, t, b in (("Schwarz-US6CN36", "Schuhe", "Schwarz-36"), ("Schwarz-US65CN37", "Schuhe", "Schwarz-37"), ("Blau-165 M", "Pullover", "Blau-M"), ("Schwarz-105 oder 2XL", "Cardigan", "Schwarz-2XL"), ("Latte-XStoS", "Leggings", "Latte-XS–S"),
                    ("Rot-0to3", "Baby-Overall", "Rot-0–3 M"), ("Rot-0to3", "Schal", "Rot-0to3"), ("Beige-XS0 6M", "Baby-Set", "Beige-0 6M"), ("Weiss-9 To 12m", "Babyanzug", "Weiss-9–12 m"), ("Pink-Gr. 150", "Kinder-Stiefel", "Pink-Innenlänge 15 cm"),
                    ("Beige, 24 oder 25", "Sandalen", "Beige, 24–25"), ("Rosa, Grösse 2829", "Laufschuhe", "Rosa, 28–29"), ("Karo, Zweier-Sitzer", "Sofabezug", "Karo, 2\u2011Sitzer"), ("Grau, 3 Personen", "Sofaüberzug", "Grau, 3\u2011Sitzer"), ("Grün, 3 Personen", "Zelt", "Grün, 3 Personen"),
                    ("Weiss, 24 oder 38", "Sandalen", "Weiss, 24 oder 38")):
        ok("Vorform " + a, vorform(a, t), b)
    z = plan("Sofaüberzug aus Maisvlies", "Farbe", [f"{c}, {n} Personen" for c in ("Rot", "Blau") for n in (2, 3)]); ok("Sitzer", (z["sicher"], z["felder"][1]), (True, ("Grösse", ["2-Sitzer", "3-Sitzer"])))
    z = plan("Korsett-Top", "Farbe", [f"{c}-{n}" for c in ("Rot", "Blau") for n in ("34B", "36B")]); ok("Körbchen", (z["sicher"], z["felder"][1]), (True, ("Grösse", ["34B", "36B"])))
    ok("Folge XS–S", sorted(["2XL–3XL", "L–XL", "M–L", "XS–S", "S"], key=rangfolge), ["XS–S", "S", "M–L", "L–XL", "2XL–3XL"])
    ok("Körbchen nur bei Wäsche", plan("Lampe", "Farbe", [f"{c}-{n}" for c in ("Rot", "Blau") for n in ("34B", "36B")]), None)
    z = plan("USB-Stick", "Farbe", [f"{c}-{n}" for c in ("Rot", "Blau") for n in ("512 GB", "1 TB", "64GB")]); ok("Speicher", (z["sicher"], z["felder"][1]), (True, ("Speicher", ["64 GB", "512 GB", "1 TB"])))
    z = plan("Trinkflasche", "Farbe", [f"{c}, {n}" for c in ("Rot", "Blau") for n in ("500ml", "1L")]); ok("Inhalt", z["felder"][1], ("Inhalt", ["500 ml", "1 l"]))
    print("AUSWAHL-TRENNEN Selbsttest:", f"OK ({N[0]})" if not F else "FEHLER\n  " + "\n  ".join(F))
    return 1 if F else 0


def main():
    from kaufwille_zeile import gql
    if "--zurueck" in sys.argv:
        for i in [a for a in sys.argv[1:] if a.isdigit()]:
            print(i, zurueck(gql, G + i))
        return 0
    scharf = os.environ.get("SCHARF") == "1"; ids = [G + a for a in sys.argv[1:] if a.isdigit()] or list(kandidaten())
    os.makedirs(D, exist_ok=True); frei = set(json.load(open(os.path.join(D, "frei.json"), encoding="utf-8"))) if os.path.exists(os.path.join(D, "frei.json")) else set()
    n, hand, hand_an = collections.Counter(), [], _hand()

    def sicher(x):
        with open(os.path.join(D, "sicherung.jsonl"), "a", encoding="utf-8") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX); fh.write(json.dumps(x, ensure_ascii=False) + "\n"); fh.flush()      # mehrere Läufe nebeneinander dürfen sich nicht in die Zeile schreiben
    for gid in ids:
        p = lesen(gql, gid); i = gid.split("/")[-1]
        o = feld_waehlen(p, hand_an.get(i)) if p and p["status"] == "ACTIVE" else None
        werte = []
        for v in (p or {}).get("variants", []):
            w = next((s["value"] for s in v["selectedOptions"] if o and s["name"] == o["name"]), None)
            if w and w not in werte:
                werte.append(w)
        z = anpassen(plan(p["title"], o["name"], werte), hand_an.get(i)) if o else None
        if not z:
            n["nichts zu tun"] += 1; continue
        art = "sicher" if z["sicher"] else "frei" if i in frei and z["zu"] else "Hand"; n[art] += 1
        zeile = f"{art:6} {i} {p['title'][:46]} | {len(werte)} | " + " ‖ ".join(f"{a}: " + ", ".join(b[:14]) + (f" … ({len(b)})" if len(b) > 14 else "") for a, b in z["felder"]) + (f" | {z['grund']}" if z["grund"] else "")
        if art == "Hand":
            hand.append(zeile)
        r = ""
        if scharf and art != "Hand":
            r = schreiben(gql, p, o, z, sicher); n["geschrieben" if r == "ok" else "⚠️ " + r.split(":")[0]] += 1; r = f" [{r}]"
        print("  " + zeile + r, flush=True)
    if scharf and not [a for a in sys.argv[1:] if a.isdigit()]:
        with open(os.path.join(D, "manuell.md"), "w", encoding="utf-8") as fh:
            fh.write("# Gemischte Auswahlfelder, die einen Menschen brauchen\n\n" + "\n".join("- " + h for h in hand) + "\n")
    schlecht = sum(v for k, v in n.items() if k.startswith("⚠️"))
    print(f"FERTIG {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}: AUSWAHL-TRENNEN " + " · ".join(f"{v} {k}" for k, v in n.most_common()))
    return 1 if schlecht else 0


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main())
