"""stecker_ch — welche Variante trägt einen Netzstecker, der in CH/LI nicht passt? (22.12.2026, Anlass Glätteisen 281472)

Regeln: data/stecker_ch_regel.json (dieselbe Datei wie automation/lib/stecker_ch.mjs = Tor der Importer).
Lücken, die der alte Prüfer hatte (alle im Bestand gemessen 22.12.): «U.S. regulations», «BlackUSplug», «Britische
Regulierung», «US-Regulierungen», «Chinese national», «Australische Regularien», «Taiwan-Stecker», «Israel Gauge»,
«Koreanisch», «KR», «Australia» allein neben «Europe», «China / EU», «Chinesische Version» neben «EU», «110V» neben «220V».

Zwei Stärken:
  fest  = Code + Stecker-Wort, Code an «plug» geklebt, Code neben Spannung — zählt immer.
  lose  = freistehender Code/Länderwort — zählt nur bei Netzgeräten oder neben einer EU-Geschwistervariante, nie bei
          Kleidern/Schuhen/Ringen/Bettwäsche (Grössen), nie bei Grössen-Kontext («US 8», «UK 10», «US Size»), nie USB.
  Sprachwörter (English/Deutsch) allein zählen nie (Menü-/Verpackungssprache).
Reiseadapter sind ausgenommen (der fremde Stecker ist ihr Zweck); Radios: «American/European Version» = Frequenzband.
"""
import json, os, re

REGEL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "stecker_ch_regel.json"), encoding="utf-8"))
W = REGEL["woerter_stecker"]
_EDGE_L, _EDGE_R = r"(?<![A-Za-zÄÖÜäöü0-9])", r"(?![A-Za-zÄÖÜäöü])"
_FEST = []
for code, pat in REGEL["laender"].items():
    _FEST.append((code, re.compile(rf"{_EDGE_L}(?:{pat})[\s_-]*(?:{W})", re.I)))
_GEKLEBT = re.compile(r"(US|UK|AU|EU|CN|(?<![A-Za-z])U[sk](?=\d))(?=\s?(?:plug|Plug|PLUG|plus(?![a-z])|\d\s?[Pp][Cc][Ss]?(?![A-Za-z])))")        # «BlackUSplug», «USplus» (CJ-Tippfehler)
_WORT_CODE = re.compile(r"(?:[Ss][Tt][Ee][Cc][Kk][Ee][Rr]|[Pp][Ll][Uu][Gg])[\s_-]*(US|UK|AU|EU|CN|JP|KR)(?![A-Za-z])")
_VOLT_CODE = re.compile(r"(?<![A-Za-z])(US|UK|AU|EU|CN|JP|Us|Cn|USA(?= ))[\s_-]*\d{3}\s*V(?![a-z])|(?<![0-9])\d{3}\s*V[\s_-]*(US|UK|AU|EU|CN|JP)(?![A-Za-z])")
_KURZ = re.compile(rf"(?<![A-Za-z0-9])({REGEL['kurzcodes_gross']})(?![A-Za-z0-9])")
_GEKLEBT_GB = re.compile(r"(?<=\dGB)(US|UK|AU|EU)(?![A-Za-z])")
_LAND_WORT = [(c, re.compile(p + r"(?![a-zäöü])(?![\s_-]*(?:red|rot|blue|blau|green|size))", re.I)) for c, p in (
    ("US", r"(?<![a-z])(?:u\.\s?s\.(?:\s?a\.?)?|usa|america|american|amerikanisch[a-zäöü]*)"),
    ("UK", r"(?<![a-z])(?:u\.\s?k\.|british|britain|britisch[a-zäöü]*)"),
    ("AU", r"(?<![a-z])(?:australia|australian|australien|australisch[a-zäöü]*)"),
    ("CN", r"(?<![a-z])(?:china|chinese|chinesisch[a-zäöü]*|festland|mainland)"),
    ("JP", r"(?<![a-z])(?:japan|japanese|japanisch[a-zäöü]*)"),
    ("KR", r"(?<![a-z])(?:(?:s[üu]d)?korea|korean|(?:s[üu]d)?koreanisch[a-zäöü]*)"),
    ("TW", r"(?<![a-z])taiwan[a-zäöü]*"),
    ("IL", r"(?<![a-z])israel[a-zäöü]*"),
    ("EU", r"(?<![a-z])(?:europ[a-zäöü]*|euro[\s_-]*code|euro|swiss|schweiz[a-zäöü]*)"))]
_UEB = [(c, re.compile(p, re.I), nur_eu) for c, p, nur_eu in REGEL["uebersetzt"]]
_ZWILLING = re.compile(r"(?<![A-Za-z])(US|UK|AU|CN|JP|KR|CH|EU)(?![A-Za-z])")
_GR_VOR = re.compile(REGEL["groesse_davor"], re.I)
_GR_NACH = re.compile(REGEL["groesse_danach"])
V110 = re.compile(REGEL["spannung_110"], re.I)
V220 = re.compile(REGEL["spannung_220"], re.I)
NETZ = re.compile(REGEL["netzgeraet"], re.I)
KEINE = re.compile(REGEL["keine_netzware"], re.I)
REISE = re.compile(REGEL["reise"], re.I)
_LADE = re.compile(r"Ladeger[äa]t|Ladestation|Charger|Netzteil|Ladeadapter", re.I)
_RADIOVERSION = re.compile(r"(?:american|amerikanisch\w*|europ\w*)[\s_-]*version", re.I)
EU_GLEICH = {"EU"}   # «CH» ist bei CJ China (Regeldatei ch_heisst_china), Schweizer Stecker = swiss/schweiz* → EU
_EUWORT = re.compile(r"(?<![a-z])euro(?:p[a-zäöü]*|[\s_-]*code)?(?![a-zäöü])", re.I)


def fest(text):
    s = text or ""
    codes = {c for c, p in _FEST if p.search(s)}
    codes |= {m.group(1).upper() for m in _GEKLEBT.finditer(s)}
    codes |= {m.group(1).upper() for m in _WORT_CODE.finditer(s)}
    # «220VUS» ist in manchen CJ-Schlüsseln nur das Spannungs-Etikett («220VUS-Eurocode», «220VUS-British rules»): der Code neben der
    # Spannung zählt nur, wenn der Text weder ein Stecker-Wort-Paar noch ein EU-Wort trägt.
    if not codes and not _EUWORT.search(s):
        codes |= {(m.group(1) or m.group(2)).upper().replace("USA", "US") for m in _VOLT_CODE.finditer(s)}
    return codes


def _groesse(s, a, b):
    return bool(_GR_VOR.search(s[:a]) or _GR_NACH.search(s[b:]))


def lose(text, worte=True):
    """worte=False: nur Kürzel — ein Länderwort allein («Chinesisch», «American Style») ist ohne EU-Geschwister oft Sprache/Stil/Gewinde."""
    s = text or ""
    codes = set()
    for m in _KURZ.finditer(s):
        if not _groesse(s, m.start(), m.end()):
            codes.add({"AUS": "AU", "USA": "US", "Cn": "CN", "Eu": "EU", "CH": "CN"}.get(m.group(1), m.group(1)))
    codes |= {m.group(1) for m in _GEKLEBT_GB.finditer(s)}
    for c, p in (_LAND_WORT if worte else ()):
        for m in p.finditer(s):
            if not _groesse(s, m.start(), m.end()):
                codes.add(c)
    return codes


def vereinen(codes):
    if not codes:
        return None
    codes = {"EU" if c in EU_GLEICH else c for c in codes}
    if "EU" in codes:
        return "EU" if len(codes) == 1 else "MEHRFACH"
    return "/".join(sorted(codes))


def ist_netz(titel, typ=""):
    t = f"{titel or ''} {typ or ''}"
    if KEINE.search(t) and not _LADE.search(t):
        return False
    return bool(NETZ.search(t))


def _knapp(s):
    return re.sub(r"[\s_-]+", "", s or "").lower()


def zwillinge(teile_je_variante):
    """«1.8US» neben «1.8EU», SKU «US 2PC» neben «EU 2PC»: gleicher Text, nur der Code anders → Stecker, auch wo der Grössenschutz greift."""
    alle = {_knapp(t) for teile in teile_je_variante for t in teile if t}
    out = []
    for teile in teile_je_variante:
        c = set()
        for t in teile:
            m = _ZWILLING.findall(t or "")
            if len(m) != 1:
                continue
            if m[0] != "EU" and _knapp(_ZWILLING.sub("EU", t)) in alle:
                c.add("CN" if m[0] == "CH" else m[0])
            elif m[0] == "EU" and any(_knapp(_ZWILLING.sub(x, t)) in alle for x in ("US", "UK", "AU", "CN", "JP", "KR", "CH")):
                c.add("EU")
        out.append(c)
    return out


def codes_je_variante(titel, teile_je_variante, typ=""):
    """teile_je_variante: je Variante eine Liste von Texten (Optionswerte, SKU-Rest / CJ-variantKey).
    → je Variante 'EU' | fremder Code | 'MEHRFACH' | None."""
    text = f"{titel or ''} {typ or ''}"
    if REISE.search(text):
        return [None] * len(teile_je_variante)
    radio = bool(re.search(r"radio", text, re.I))
    netz = ist_netz(titel, typ)
    keine = bool(KEINE.search(text)) and not _LADE.search(text)
    f = [set().union(*[fest(t) for t in teile]) if teile else set() for teile in teile_je_variante]

    def lose_alle(worte):
        out_ = []
        for teile in teile_je_variante:
            c = set()
            for t in teile:
                t2 = _RADIOVERSION.sub(" ", t or "") if radio else (t or "")
                c |= lose(t2, worte)
            out_.append(c)
        return out_
    l = lose_alle(True)
    hat_eu = any(vereinen(x | y) == "EU" for x, y in zip(f, l))
    if not hat_eu:
        l = lose_alle(False)
    lose_zaehlt = not keine and (netz or hat_eu)
    out = [vereinen(x) if x else (vereinen(y) if lose_zaehlt else None) for x, y in zip(f, l)]
    if netz:
        out = [o if o is not None else vereinen(z) for o, z in zip(out, zwillinge(teile_je_variante))]
    if lose_zaehlt:
        hat_eu = hat_eu or "EU" in out
        for i, teile in enumerate(teile_je_variante):
            if out[i] is None:
                out[i] = vereinen({c for c, p, nur_eu in _UEB if hat_eu or not nur_eu for t in teile if p.search(t or "")})
    # 110 V ohne Ländercode: fremd nur, wenn das Produkt auch eine 220-240-V-Ausführung hat (sonst Weitbereich/Unklares)
    if any(V220.search(t or "") for teile in teile_je_variante for t in teile):
        for i, teile in enumerate(teile_je_variante):
            if out[i] is None and any(V110.search(t or "") for t in teile) and not any(V220.search(t or "") for t in teile):
                out[i] = "110V"
    return out


def fremd(code):
    return code not in (None, "EU", "MEHRFACH")


KANARIEN = [
    # (titel, [Werte je Variante], [Soll je Variante])
    ("Glätteisen für nasses Haar", [["EU-Stecker"], ["US-Stecker"], ["UK-Stecker"], ["AU-Stecker"]], ["EU", "US", "UK", "AU"]),
    ("3-in-1 Warmluftbürste", [["European regulations"], ["U.S. regulations"], ["UK regulations"]], ["EU", "US", "UK"]),
    ("Wireless Ladestation", [["Weiss EU-Stecker"], ["BlackUSplug"], ["USplus"], ["Schwarz"]], ["EU", "US", "US", None]),
    ("Lichtwecker mit Sonnenaufgang", [["D20", "UK3PC"], ["D20", "EU2PC"], ["WiFi-Version", "Us3pc"], ["Weiss", "EU"]], ["UK", "EU", "US", "EU"]),   # 31.12.2026
    ("TYME Glätteisen", [["Britische Regulierung"], ["Europäische Regulierungen"], ["US-Regulierungen"]], ["UK", "EU", "US"]),
    ("Glätteisen 2-in-1", [["Chinese national"], ["EU"]], ["CN", "EU"]),
    ("Armmassagegurt mit Wärmefunktion", [["Schwarz Europäischer Standard"], ["Schwarz Australische Regularien"]], ["EU", "AU"]),
    ("Luftentfeuchter 800 ml", [["EU"], ["Taiwan-Stecker"], ["Festland-Stecker"], ["Japan-Stecker"], ["Südkorea-Stecker"]],
     ["EU", "TW", "CN", "JP", "KR"]),
    ("Wand-Touch-Lampe", [["Israel Gauge Schwarz 1 Kanal"]], ["IL"]),
    ("Handy- & Tablet-Ladegerät", [["Europäischer Standard Schwarz"], ["Koreanisch Schwarz"], ["Koreanischer Stil Pink"]], ["EU", "KR", "KR"]),
    ("Luftbefeuchter mit Fernbedienung", [["Europe"], ["U.S."], ["Australia"]], ["EU", "US", "AU"]),
    ("Volumen-Glätteisen", [["EU", "Platin"], ["China", "Platin"]], ["EU", "CN"]),
    ("Mini Beamer", [["Schwarz", "Chinesisch"], ["Schwarz", "EU"]], ["CN", "EU"]),
    ("Nacken-Massage-Schal elektrisch", [["Grau", "Chinesische Version"], ["Grau", "EU"]], ["CN", "EU"]),
    ("Elektrische Nagelfräse", [["Euro-Stecker · 220 V"], ["Flachstecker · 110 V"]], ["EU", "110V"]),
    ("Auto-Stromwandler 12V auf 220V", [["110V2.1A"], ["220V2.1A"]], ["110V", None]),
    ("Dampf-Haarglätter", [["Australia"], ["Euro"]], ["AU", "EU"]),
    ("Ozon-Maschine zur Luftreinigung", [["UK 5g pro H"], ["UK 58g pro H"]], ["UK", "UK"]),
    ("Uutone Mikrostrom Gesichtsstraffer", [["EU 2 Stück"], ["US 2 Stück"]], ["EU", "US"]),
    ("Haartrockner", [["Schwarz"], ["US 220V Standard"]], [None, "US"]),
    ("65W GaN Ladegerät", [["Weiss-US+EU"]], ["MEHRFACH"]),
    ("Funk-Türklingel", [["UK"], ["CH"]], ["UK", "CN"]),
    ("Elektrische Nähmaschine", [["Blaues Englisches Europäische Norm"], ["Blaues Englisches Britische Verordnung"], ["Violett"]], ["EU", "UK", None]),
    # Fallen: Grössen, USB, Sprache, Farbe, Marken, Reise, Radio-Frequenzband
    ("Schlichte Sandalen", [["Silber US Grösse", "36"], ["US 8"], ["UK 10"]], [None, None, None]),
    ("Vintage-Ring aus Titanstahl", [["US No 10"], ["US 7"]], [None, None]),
    ("Elegantes Maxikleid", [["Apfelgrün-US 14W"], ["USA L"]], [None, None]),
    ("Kaleidoskop-Bettwäsche", [["1 Style-US Twin"]], [None]),
    ("Herren-Langarmhemd", [["Schwarz-US Gr. L"], ["China Red"]], [None, None]),
    ("Elektrische Zahnbürste", [["USB · 36 Meter"], ["USB-C Weiss"], ["Plus"], ["2 in 1"]], [None, None, None, None]),
    ("Retro Konsole", [["128g Chinesische Version"], ["128g Englische Version"]], [None, None]),
    ("Festplatten-Dockingstation", [["K3082, Englisch, Doppel-Disk"], ["K3082 Euro"]], [None, "EU"]),
    ("Reiseadapter weltweit", [["US-Stecker"], ["UK-Stecker"]], [None, None]),
    ("Notfallradio mit Kurbel", [["Grün, Amerikanische Version, 4000 mAh"], ["Grün, Europäische Version, 4000 mAh"]], [None, None]),
    ("Gummischlauch mit Düse", [["75FT", "America"], ["75FT", "Europe"]], [None, None]),
    ("Auto-Kompressor 12V", [["Chinesisch Version Upgrade"]], [None]),
    ("3D Metallpuzzle Motorrad", [["US-Militär Motorrad"]], [None]),
    ("Elektro-Werkzeug", [["100-240 V"]], [None]),
    ("Aromadiffuser mit Bergmotiv", [["Blau", "Britische Regeln"], ["Gelb"]], ["UK", None]),
    ("Elektrisches Heftgerät", [["Weißes Britisches Stromkabel"]], ["UK"]),
    ("Elektrischer Massagekamm", [["Weiss / Handbuch Chinesisch"], ["Chinesischrot"]], [None, None]),
    ("Kinder Smartwatch mit GPS", [["China-Version Blau"], ["China-Version Rot"]], [None, None]),
    ("Elektrischer Kochtopf", [["CN"], ["Vier in Einem"]], ["CN", None]),
    ("Aromadiffuser Eurocode", [["Blue-220VUS-British rules"], ["Blue-220VUS-Eurocode"]], ["UK", "EU"]),
    ("Beheizbare Unterlage", [["9style-220VUS"]], ["US"]),
    ("Geschenkartikel ohne Gerätewort", [["US-Stecker"], ["Britischer Stecker"]], ["US", "UK"]),
    ("Massagegerät in Grössen", [["38 US"], ["US 8"], ["EU"]], [None, None, "EU"]),
    # Prüfer 22.12.: wörtlich übersetzte Kürzel, CH = China, Zwillinge trotz Grössenschutz (alle live kaufbar gefunden)
    ("6L Mini-Kühlschrank Gerät", [["European Standard"], ["National Standard"], ["Sundial"], ["USB"]], ["EU", "CN", "JP", None]),
    ("UV-Lampe für Wimpernkleber", [["Europäischer Standard"], ["Alltagsregeln"]], ["EU", "JP"]),
    ("Full HD Beamer", [["Europäischer Standard"], ["Mittlere Stärke"]], ["EU", "CN"]),
    ("Laser-Haarentfernungsgerät", [["EU"], ["Nationale Bestimmungen"]], ["EU", "CN"]),
    ("Professioneller Glätteisen", [["Europa Stecker"], ["Schöner Stecker"]], ["EU", "US"]),
    ("Elektrischer Mini-Kochtopf", [["1.8EU"], ["1.8US"], ["1.8UK"]], ["EU", "US", "UK"]),
    ("Kavitationsgerät", [["OPP-Beutel", "EU OPP bag"], ["US 2-Stlg.", "US 2PC"], ["2-Stlg.", "EU 2PC"]], ["EU", "US", "EU"]),
    ("Beheizbarer Futternapf elektrisch", [["Weiss / EU"], ["Weiss / PSE"]], ["EU", "JP"]),
    ("LED-Gesichtsmaske Lichttherapie", [["EU"], ["GB", "GB-7color"], ["32 GB"]], ["EU", "UK", None]),
    ("Nagellampe Phototherapiegerät", [["Weiss-EU"], ["Weiss, Andere Spezifikationen Stecker"]], ["EU", "ANDERE"]),
    ("Glätteisen mit Swiss Plug", [["Swiss plug"], ["Schweizer Stecker"]], ["EU", "EU"]),
    ("Tischlampe Garten", [["Sundial"], ["Moon"]], [None, None]),
    ("Hundehalsband aus PVC", [["Sundial Gelb"], ["National Rot"]], [None, None]),
    ("Elektrische Zahnbürste weich", [["Mittlere Stärke"], ["Weich"]], [None, None]),
    ("Elektrische Heizjacke", [["US 8"], ["EU 8"]], [None, None]),
    ("Smartphone Halter", [["iPhone 12 Mini"], ["Eu de Parfum"]], [None, "EU"]),
]


def selbsttest(melden=True):
    fehler = []
    for titel, werte, soll in KANARIEN:
        ist = codes_je_variante(titel, werte)
        if ist != soll:
            fehler.append(f"{titel} {werte}: {ist} (soll {soll})")
    if melden:
        for f in fehler:
            print("❌", f)
        print(f"stecker_ch: {len(KANARIEN) - len(fehler)}/{len(KANARIEN)} Kanarien grün")
    return not fehler


if __name__ == "__main__":
    raise SystemExit(0 if selbsttest() else 1)
