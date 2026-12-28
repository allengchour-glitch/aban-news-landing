#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""einheiten_wache.py — falsch gelesene Einheiten in Auswahlwerten («32 g» Speicher, «3050cm», «384041 mm») (28.12.2026)

ANLASS (gemessen 28.12.2026 über 67'175 aktive Artikel): Rund 45 Artikel zeigten in der Auswahl eine Einheit, die es nicht gibt. «32G» wurde beim Übersetzen
zu «32 g» (USB-Stick, SSD, MP3-Player, Kamerakarten), «30*50cm» verlor das Mal-Zeichen («3050cm»), «38/40/41mm» den Schrägstrich («384041 mm»).

REGELN (jede nur mit Beleg im Titel oder in der Schreibweise, sonst bleibt der Wert stehen):
  speicher   Zahl aus der Speicherreihe + «g/G» → GB, nur bei Titeln mit Speicher/Kamera/Player/Uhr/Tablet. «4G»/«5G» nur, wenn die Liste noch andere
             Speichergrössen führt (sonst ist es der Mobilfunk).
  kissen     vier Ziffern + cm = zwei runde Kissenmasse (30–90) → «30×50 cm»; sechs Ziffern + cm = zwei Masse von 100 bis 300 → «132×160 cm»
  uhr        Folge aus Apple-Watch-Grössen + mm → «38/40/41 mm»
  rosa       «Powder/Puder/Pulver» als Farbe ist CJs Übersetzung von 粉 = Rosa (61 Artikel berichtigt 28.12.); nie bei Kosmetik, Nagelware und echten Pulvern
  ring       «7», «No 7», «US7» beim Fingerring → «54 mm (US 7)» (so steht es an den übrigen Ringen im Shop), Option «Ringgrösse»: Schweizer Ringe tragen den Umfang in mm. Nur wenn alle Zahlen zwischen 4 und 14 liegen
             und die kleinste höchstens 8 ist (US-Reihe); chinesische Reihen (9–20) und Durchmesser (15–19) bleiben für die Hand
  spanne     «135 to 165cm» → «135–165 cm»
  uhrfarbe   «Weiss X Weiss X G» = Armband × Gehäuse × Zifferblatt (21 Uhren am Bild geprüft 28.12.), «G/Gramm» = Schwarz, «Weiss» am Metallband = Silber
Heisst die Option «Gewicht/Volumen/Inhalt» und sind alle Werte Speichergrössen, heisst sie danach «Speicher».

  python3 automation/einheiten_wache.py                 Probe (liest /tmp/anschluss_katalog.jsonl, sonst EXPORT=…)
  SCHARF=1 … | --zurueck | --selbsttest                 Sicherung dropship/_einheiten_vorher.jsonl
Wer startet DICH? fixer_keepalive.sh, täglich mit SCHARF=1. Vor jedem Schreiben wird live neu gelesen, danach zurückgelesen.
"""
import json, os, re, sys, time
HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.environ.get("REPO") or os.path.dirname(HIER)
sys.path.insert(0, HIER)
EXPORT = os.environ.get("EXPORT", "/tmp/anschluss_katalog.jsonl"); SICHER = os.path.join(REPO, "dropship", "_einheiten_vorher.jsonl")
SP_TITEL = re.compile(r"\bssd\b|usb-?\s?stick|speicher|mp3|mp4|flash|festplatte|\bram\b|kamera|camcorder|recorder|diktier|tablet|tv-box|smartwatch|smartphone|dashcam|konsole|aufnahmeger", re.I)
SP_ZAHL = r"(?:4|8|16|32|64|128|256|512|1024|60|120|240)"
SP = re.compile(rf"(?<![\w.,×])({SP_ZAHL}) ?g(?=$|[\s·,)/+-])", re.I)
RAM = re.compile(r"^([1-9]|1[0-6]) (?=(?:16|32|64|128|256|512) ?gb?\b)", re.I)          # «2 16g Schwarz» = 2 GB Arbeitsspeicher + 16 GB
RAM_TO = re.compile(r"(?<![\d.,])([1-9]|1[0-6]) ?to ?(16|32|64|128|256|512) ?gb?(?![a-zäöü])", re.I)
MPIX = re.compile(r"(?<![\d.,])(\d{1,2}) ?millions?(?: pixels?)?\b(?!en)", re.I)
UHR = re.compile(r"(?<!\d)((?:38|40|41|42|44|45|46|49){2,4}) ?mm\b", re.I)
KISSEN = re.compile(r"(?<![\d.,×x])([3-9][05])([3-9][05]) ?cm\b", re.I)
GROSS = re.compile(r"(?<![\d.,×x])([12]\d\d)([12]\d\d) ?cm\b", re.I)


PUDER_WARE = re.compile(r"puder|pulver|powder|lidschatt|rouge|make-?up|foundation|concealer|lippen|nagel|n[äa]gel|wimper|augenbrau|palette|pigment|pinsel|eyeliner|\btee|kaffee|gew[üu]rz|protein|shaker|streuer|dosier|l[öo]ffel|kleber|harz|toner|baby-?milch|mixer|k[üu]chen|farb(?:e|en|set)\b|beschicht", re.I)
ROSA = re.compile(r"(?<![a-zäöü])(?:powder|puder|pulver)(?![a-zäöü])(?![ -]?(?:blue|blau|coat|besch|lack|room))", re.I)


UHR_TITEL = re.compile(r"uhr(?!werk|enarmb|enbox|enhalter|enst|enroll|enbew)|chronograph", re.I)
UHR_KEINE = re.compile(r"wanduhr|wecker|tischuhr|standuhr|spieluhr|smartwatch|armband für", re.I)
WEICHBAND = re.compile(r"leder|silikon|kautschuk|gummi|nylon|stoffband|textil", re.I)
XYZ = re.compile(r"([A-Za-zäöüéß]+) ?[xX×] ?([A-Za-zäöüéß]+) ?[xX×] ?([A-Za-zäöüéß]+)")
UFARBE = {**dict.fromkeys(("g", "gram", "gramm", "grams", "ke", "schwarz", "black"), "Schwarz"), **dict.fromkeys(("weiss", "white"), "Weiss"), **dict.fromkeys(("silber", "silver"), "Silber"),
          **dict.fromkeys(("rosa", "rosé", "rose", "may", "roségold", "pink"), "Roségold"), **dict.fromkeys(("kaffee", "kaffeebraun", "coffee", "braun", "brown"), "Braun"), **dict.fromkeys(("blau", "blue"), "Blau"),
          **dict.fromkeys(("grün", "green"), "Grün"), **dict.fromkeys(("grau", "gray", "grey"), "Grau"), **dict.fromkeys(("rot", "red"), "Rot"), **dict.fromkeys(("gelb", "yellow"), "Gelb"), "gold": "Gold", "orange": "Orange", "beige": "Beige"}


def uhrfarbe(titel, werte):
    """«A X B X C» bei Armbanduhren → verständlicher Name; {} wenn auch nur ein Teil keine bekannte Farbe ist."""
    if not UHR_TITEL.search(titel or "") or UHR_KEINE.search(titel or ""):
        return {}
    weich, aus = bool(WEICHBAND.search(titel or "")), {}
    for w in werte:
        m = XYZ.fullmatch(w.strip())
        if not m:
            continue
        t = [UFARBE.get(x.lower()) for x in m.groups()]
        if not all(t):
            return {}
        band, geh, blatt = t
        geh = "Silber" if geh == "Weiss" else geh
        band = "Silber" if band == "Weiss" and not weich else band
        blatt = "Rosa" if blatt == "Roségold" else blatt
        aus[w] = (band if band == geh == blatt else f"{band}, Zifferblatt {blatt}" if band == geh else f"{band}, Gehäuse {geh}" if band == blatt
                  else f"Band {band}, Gehäuse {geh}" if geh == blatt else f"Band {band}, Zifferblatt {blatt}")
    if len({x.lower() for x in aus.values()}) != len(aus):                     # zwei gleich → alle drei Teile nennen
        aus = {w: "Band {}, {}, Blatt {}".format(*[UFARBE[x.lower()] for x in XYZ.fullmatch(w.strip()).groups()]) for w in aus}
    return aus


RING_JA = re.compile(r"(?<![a-zäöü])(?:(?:finger|siegel|verlobungs|ehe|trau|partner|herren|damen|herz|statement|moissanit|natur|edel|stein|paar|smart|zirkonia?|perlen|band|birthstone|geburtsstein)*-?ring(?:e|s|set|-set)?)(?![a-zäöü])", re.I)
RING_NEIN = re.compile(r"ohr|schl[üu]ssel|sicherung|gymnastik|sandale|zehen|sticker|beiss|teeth|schwimm|dichtung|serviette|vorhang|gardin|o-ring|d-ring|ringlicht|ring ?light|halter|zange|werkzeug|fessel|nasen|septum|piercing|boxring|stick|karabiner|binder|ordner|hantel|fitness|yoga|pilates", re.I)
US_UMFANG = {4: 47, 5: 49, 6: 52, 7: 54, 8: 57, 9: 60, 10: 62, 11: 65, 12: 67, 13: 70, 14: 72}      # US-Ringgrösse → Innenumfang in mm (US 7 = 54.4)
RZ = re.compile(r"(?:US ?|Nr\.? ?|No\.? ?|Grösse ?|Size ?|#)?(\d{1,2})(?: \(Umfang \d\d mm\))?", re.I)
RING_FEST = re.compile(r"verstellbar|adjustable.*|offen|freie grösse|einheitsgrösse", re.I)


def ringgroesse(titel, name, werte):
    """{alt: neu} für die US-Reihe eines Fingerrings, sonst {}."""
    if name not in ("Grösse", "Ringgrösse", "Ausführung", "Variante") or not RING_JA.search(titel or "") or RING_NEIN.search(titel or ""):
        return {}
    z = {w: RZ.fullmatch(w.strip()) for w in werte}; n = [int(m[1]) for m in z.values() if m]
    if not n or min(n) > 8 or any(k not in US_UMFANG for k in n) or any(not m and not RING_FEST.fullmatch(w.strip()) for w, m in z.items()):
        return {}
    if len(n) < 2 and len(werte) > 1:
        return {}
    return {w: f"{US_UMFANG[int(m[1])]} mm (US {int(m[1])})" if m else "Verstellbar" for w, m in z.items() if m or w != "Verstellbar"}


SPANNE = re.compile(r"(?<![\d.,])(\d+(?:[.,]\d+)?) ?to ?(\d+(?:[.,]\d+)?) ?((?:[cm]m|kg|g|ml|m|l)(?![a-zäöü])|CM|MM|KG|ML|L|M)(?![a-zäöü])", re.I)
BABY = re.compile(r"baby|kleinkind|neugeboren|strampler|\bbody|bodys?uit|kinder|m[äa]dchen|jungen|kleid|mutter|familie|partnerlook|schlafsack|socken|anzug|overall", re.I)


def spanne(w, titel=""):
    """«135 to 165cm» → «135–165 cm»; «3to6M» am Kinderkleid = 3–6 Monate; fallende Spannen («200 to 90») und grosses M ausserhalb der Kinderkleidung bleiben."""
    def eins(m):
        a, b, e = m[1], m[2], m[3]
        if float(a.replace(",", ".")) >= float(b.replace(",", ".")):
            return m[0]
        if e in "mM":
            if BABY.search(titel or "") and "." not in a + b and int(b) <= 36:
                return f"{a}–{b} Monate"
            if e == "M":
                return m[0]
        return f"{a}–{b} {e.lower()}"
    return SPANNE.sub(eins, w)


def neu(titel, werte):
    """{alt: neu} für die Werte einer Option."""
    uf = uhrfarbe(titel, werte)
    if uf:
        return uf
    aus = {}; sp_ok = bool(SP_TITEL.search(titel or ""))
    andere = {m[1] for w in werte for m in SP.finditer(w)} | {m[1] for w in werte for m in re.finditer(rf"(?<!\d)({SP_ZAHL}) ?gb\b", w, re.I)}
    for w in werte:
        n = RAM_TO.sub(r"\1 + \2 GB", w) if sp_ok else w                                      # «2to16g» = 2 GB Arbeitsspeicher + 16 GB, keine Spanne
        n = UHR.sub(lambda m: "/".join(re.findall(r"\d\d", m[1])) + " mm", spanne(n, titel))
        n = KISSEN.sub(r"\1×\2 cm", n); n = GROSS.sub(r"\1×\2 cm", n)
        if not PUDER_WARE.search(titel or "") and not re.search(r"[a-zäöü](?:es|er|en) (?:pulver|puder)\b", n, re.I):   # «Blaues Pulver» braucht einen Menschen (Blau / Rosa)
            n = ROSA.sub("Rosa", n)
        if sp_ok:
            n = RAM.sub(r"\1 + ", n); n = MPIX.sub(r"\1 MP", n)
            n = SP.sub(lambda m: m[0] if m[1] == "4" and not (andere - {"4"}) else f"{m[1]} GB", n)
        if n != w:
            aus[w] = n
    return aus


def plan(titel, optionen):
    """optionen = [{name, values}] → [(Name, neuer Name, {alt: neu})]; Zusammenfallen zweier Werte → Option bleibt unverändert."""
    P = []
    for o in optionen or []:
        rg = ringgroesse(titel, o["name"], o["values"])
        a = rg or neu(titel, o["values"])
        if not a:
            continue
        fertig = [a.get(w, w) for w in o["values"]]
        if len({x.lower() for x in fertig}) != len(fertig):
            continue
        name = o["name"]
        if name in ("Gewicht", "Volumen", "Inhalt", "Grösse") and all(re.fullmatch(rf"{SP_ZAHL} GB|Kein Speicher|Ohne Karte", x.replace("16GB", "16 GB")) for x in fertig):
            name = "Speicher"
        if rg and not any(x["name"] == "Ringgrösse" for x in optionen if x is not o):
            name = "Ringgrösse"
        P.append((o["name"], name, a))
    return P


def lesen():
    for l in open(EXPORT, encoding="utf-8"):
        p = json.loads(l)
        if p.get("status", "ACTIVE") != "ACTIVE" or not p.get("options"):
            continue
        yield p["id"], p["title"], [{"name": o["name"], "values": o.get("values") or [v["name"] for v in o.get("optionValues", [])]} for o in p["options"]]


def setzen(gql, pid, name_alt, name_neu, abb):
    """Eine Option live umbenennen → 'ok' | Grund."""
    p = gql("query($i:ID!){product(id:$i){id title status options{id name optionValues{id name}}}}", {"i": pid})["product"]
    o = next((x for x in (p or {}).get("options", []) if x["name"] == name_alt), None)
    if not o or p["status"] != "ACTIVE":
        return "live anders"
    upd = [{"id": v["id"], "name": abb[v["name"]]} for v in o["optionValues"] if v["name"] in abb]
    if not upd and name_alt == name_neu:
        return "live nichts zu tun"
    with open(SICHER, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "id": pid, "titel": p["title"], "option": o, "neu": [name_neu, abb]}, ensure_ascii=False) + "\n")
    r = gql("mutation($p:ID!,$o:OptionUpdateInput!,$u:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$u,variantStrategy:LEAVE_AS_IS){userErrors{field message}}}",
            {"p": pid, "o": {"id": o["id"], "name": name_neu}, "u": upd})["productOptionUpdate"]
    if r["userErrors"]:
        return "FEHLER " + r["userErrors"][0]["message"][:100]
    q = gql("query($i:ID!){product(id:$i){options{id name optionValues{name}}}}", {"i": pid})["product"]["options"]
    x = next((y for y in q if y["id"] == o["id"]), None); soll = [abb.get(v["name"], v["name"]) for v in o["optionValues"]]
    return "ok" if x and x["name"] == name_neu and sorted(v["name"] for v in x["optionValues"]) == sorted(soll) else "RÜCKLESEN ABWEICHEND"


def selbsttest():
    F = 0

    def ok(n, ist, soll):
        nonlocal F
        if ist != soll:
            F += 1; print("FEHLER", n, "\n  ist ", ist, "\n  soll", soll)
    ok("USB-Stick", neu("USB-Stick in Roboterform", ["4 g", "8 g", "64 g"]), {"4 g": "4 GB", "8 g": "8 GB", "64 g": "64 GB"})
    ok("SSD", plan("M.2 NGFF SSD", [{"name": "Gewicht", "values": ["120 g", "60 g"]}]), [("Gewicht", "Speicher", {"120 g": "120 GB", "60 g": "60 GB"})])
    ok("Kamerakarte im Text", neu("Drehbare 2K-Kamera", ["Weiss 32g", "Weiss 4K-128G", "Mit 64G Speicher"]), {"Weiss 32g": "Weiss 32 GB", "Weiss 4K-128G": "Weiss 4K-128 GB", "Mit 64G Speicher": "Mit 64 GB Speicher"})
    ok("Mobilfunk 4G bleibt", neu("Solarkamera", ["WLAN", "4 g", "4G Version"]), {})
    ok("Mobilfunk neben Speicher", neu("4G-Kamera", ["2.4G WLAN", "EU-4G-3 Million", "4G"]), {"EU-4G-3 Million": "EU-4G-3 MP"})
    ok("Arbeitsspeicher + Speicher", neu("Smartwatch", ["2 16g Schwarz", "4 64G Silber"]), {"2 16g Schwarz": "2 + 16 GB Schwarz", "4 64G Silber": "4 + 64 GB Silber"})
    ok("zweite weisse Kamera ist kein Arbeitsspeicher", neu("Überwachungskamera", ["Weiss 2 32G"]), {"Weiss 2 32G": "Weiss 2 32 GB"})
    ok("Megapixel", neu("Überwachungskamera", ["2million-8G set", "2 Millionen Pixel"]), {"2million-8G set": "2 MP-8 GB set"})
    ok("Gramm bleibt Gramm", neu("UV-Harzkleber, 10 bis 100 g", ["60 g", "120 g"]), {})
    ok("Küchenwaage mit Speicherfunktion? Titel entscheidet", neu("Kissen aus Velours", ["8 g"]), {})
    ok("Apple Watch", neu("Armband für Apple Watch", ["384041 mm", "42444549mm Titan Armband"]), {"384041 mm": "38/40/41 mm", "42444549mm Titan Armband": "42/44/45/49 mm Titan Armband"})
    ok("echte Millimeter bleiben", neu("Schraube", ["3840 mm lang", "4000 mm", "450 mm", "45 mm"]), {"3840 mm lang": "38/40 mm lang"})
    ok("Kissen", neu("Kissen", ["3050cm mit Füllung", "4545cm"]), {"3050cm mit Füllung": "30×50 cm mit Füllung", "4545cm": "45×45 cm"})
    ok("Folie 1000 cm bleibt", neu("Whiteboard-Folie", ["45×1000 cm", "1000 cm", "1500cm"]), {})
    ok("Hundematte", neu("Schutzmatte 132 × 160 cm", ["Schwarz-132160 cm"]), {"Schwarz-132160 cm": "Schwarz-132×160 cm"})
    ok("Rosa", neu("Sandale für Mädchen", ["Cherry powder", "PU Powder", "Puder", "Powder-Optical 35 cm", "Powder Blue", "Blaues Pulver", "Puderrosa"]), {"Cherry powder": "Cherry Rosa", "PU Powder": "PU Rosa", "Puder": "Rosa", "Powder-Optical 35 cm": "Rosa-Optical 35 cm"})
    ok("Rosa nicht bei Puderware", [neu(t, ["Puder", "02 Powder"]) for t in ("Kompaktpuder zweifarbig", "Make-up-Pinsel-Set", "Acrylpulver für Nageldesign", "Kaffeemühle")], [{}, {}, {}, {}])
    ok("Rosa gibt es schon", plan("Kissen", [{"name": "Farbe", "values": ["Rosa", "Puder"]}]), [])
    ok("Zusammenfall verhindert den Umbau", plan("USB-Stick", [{"name": "Inhalt", "values": ["32 g", "32 GB"]}]), [])
    ok("Optionsname nur bei reinen Speicherwerten", plan("Innenkamera mit Karte", [{"name": "Volumen", "values": ["Kein Speicher", "16GB", "32g"]}, {"name": "Modell", "values": ["Kamera", "32G Karte"]}]),
       [("Volumen", "Speicher", {"32g": "32 GB"}), ("Modell", "Modell", {"32G Karte": "32 GB Karte"})])
    ok("Uhr aus Metall", neu("Herren-Armbanduhr mit 6 Zeigern", ["Weiss X Weiss X Weiss", "G X Rosa X G", "G X G X Weiss", "Kaffee X Rosa X Kaffee", "G X G X G"]),
       {"Weiss X Weiss X Weiss": "Silber, Zifferblatt Weiss", "G X Rosa X G": "Schwarz, Gehäuse Roségold", "G X G X Weiss": "Schwarz, Zifferblatt Weiss", "Kaffee X Rosa X Kaffee": "Braun, Gehäuse Roségold", "G X G X G": "Schwarz"})
    ok("Uhr mit Silikonband", neu("Unisex-Uhr mit Silikonarmband", ["Weiss X Weiss X Weiss", "Rot X G X Blau", "Grau X Schwarz X Schwarz"]),
       {"Weiss X Weiss X Weiss": "Weiss, Gehäuse Silber", "Rot X G X Blau": "Band Rot, Zifferblatt Blau", "Grau X Schwarz X Schwarz": "Band Grau, Gehäuse Schwarz"})
    ok("gleiche Namen → alle drei Teile", neu("Quarzuhr mit Lederarmband", ["Rot X Gold X Blau", "Rot X G X Blau"]), {"Rot X Gold X Blau": "Band Rot, Gold, Blatt Blau", "Rot X G X Blau": "Band Rot, Schwarz, Blatt Blau"})
    ok("unbekannte Farbe → nichts anfassen", neu("Herrenuhr", ["G X Rosa X G", "Kex X Jin X Bai"]), {})
    ok("keine Uhr, Grösse XXL", [neu("Kissen", ["G X G X G"]), neu("Herrenuhr", ["XXL", "XXXL"]), neu("Wanduhr", ["G X G X G"]), neu("Armband für Apple Watch, passt zur Uhr", ["G X G X G"])], [{}, {}, {}, {}])
    r = lambda t, w, n="Grösse": plan(t, [{"name": n, "values": w}])
    ok("Ring US-Reihe", r("Statement-Ring Zirkonia · Grosser Kristall", ["No 6", "No 7", "US8", "9"]), [("Grösse", "Ringgrösse", {"No 6": "52 mm (US 6)", "No 7": "54 mm (US 7)", "US8": "57 mm (US 8)", "9": "60 mm (US 9)"})])
    ok("Ring mit verstellbarer Ausführung", r("Hao Stone Herzring für Damen", ["5", "Adjustable Opening", "14"]), [("Grösse", "Ringgrösse", {"5": "49 mm (US 5)", "Adjustable Opening": "Verstellbar", "14": "72 mm (US 14)"})])
    ok("Ring aus dem Zwischenstand vom 28.12.", r("Herz-Ring", ["6 (Umfang 52 mm)", "7 (Umfang 54 mm)"], "Ringgrösse"), [("Ringgrösse", "Ringgrösse", {"6 (Umfang 52 mm)": "52 mm (US 6)", "7 (Umfang 54 mm)": "54 mm (US 7)"})])
    ok("Ring schon umgestellt", r("Herz-Ring", ["52 mm (US 6)", "54 mm (US 7)"], "Ringgrösse"), [])
    ok("chinesische Reihe und Durchmesser bleiben", [r("Ring mit Moissanit", ["9", "10", "20"]), r("Breiter Ring", ["16", "17", "18"]), r("Ring mit Moissanit", ["9", "10", "12"]), r("Smarter Ring", ["7", "15"])], [[], [], [], []])
    ok("kein Fingerring", [r(t, ["6", "7", "9"]) for t in ("Sicherungsringzangen-Set", "Ohrringe mit Perle", "Römersandale mit D-Ring", "Zehenring-Sandale", "Federring", "Handy-Ringhalter")], [[]] * 6)
    ok("fremder Wert daneben → Hand", r("Herz-Ring", ["6", "7", "Rot"]), [])
    ok("Ring mit einer einzigen Grösse", r("Herren-Ring", ["8"]), [("Grösse", "Ringgrösse", {"8": "57 mm (US 8)"})])
    ok("Ringgrösse gibt es schon → Name bleibt", plan("Herz-Ring", [{"name": "Grösse", "values": ["6", "7"]}, {"name": "Ringgrösse", "values": ["A"]}]), [("Grösse", "Grösse", {"6": "52 mm (US 6)", "7": "54 mm (US 7)"})])
    ok("andere Option am Ring bleibt", r("Herz-Ring", ["6", "7"], "Farbe"), [])
    ok("doppelt nach der Umstellung → unverändert", r("Smart Ring", ["7", "Grösse 7", "8"]), [])
    ok("Spanne", neu("Sofabezug", ["L 135 to 165cm", "XL 165 to200cm", "1.5to2 m", "2 bis 4 cm", "90 to 60 cm", "Back to 2 cm", "3 to 5L"]), {"L 135 to 165cm": "L 135–165 cm", "XL 165 to200cm": "XL 165–200 cm", "1.5to2 m": "1.5–2 m", "3 to 5L": "3–5 l"})
    ok("Monate statt Meter", neu("Baby-Body mit Stickerei", ["Schwarz E-3to6M", "Rot-9 to 12m", "0to3M"]), {"Schwarz E-3to6M": "Schwarz E-3–6 Monate", "Rot-9 to 12m": "Rot-9–12 Monate", "0to3M": "0–3 Monate"})
    ok("Meter bleiben Meter", neu("Bettwäsche-Set", ["1.5 to1.8m", "3to6M"]), {"1.5 to1.8m": "1.5–1.8 m"})
    ok("Arbeitsspeicher mit «to»", neu("Smartwatch Armband", ["Schwarz 2to16g", "Silber 4to64GB", "Grün 16 GB"]), {"Schwarz 2to16g": "Schwarz 2 + 16 GB", "Silber 4to64GB": "Silber 4 + 64 GB"})
    ok("Gewichtsspanne bleibt Gewicht", neu("Hundefutter-Spender", ["2 to 16kg"]), {"2 to 16kg": "2–16 kg"})
    print("EINHEITEN-SELBSTTEST", "OK (40 Fälle)" if not F else f"{F} FEHLER"); return F


def main():
    if "--selbsttest" in sys.argv:
        sys.exit(1 if selbsttest() else 0)
    from kaufwille_zeile import gql
    if "--zurueck" in sys.argv:
        for l in reversed(open(SICHER, encoding="utf-8").read().splitlines()):
            s = json.loads(l); n, abb = s["neu"]; print(s["titel"][:50], setzen(gql, s["id"], n, s["option"]["name"], {v: k for k, v in abb.items()}))
        return
    scharf = os.environ.get("SCHARF") == "1"; n = e = 0
    if not os.path.exists(EXPORT) or time.time() - os.path.getmtime(EXPORT) > 60 * 3600:
        print("EINHEITEN: ⚠️ kein frischer Export"); sys.exit(2)
    for pid, titel, opt in lesen():
        for alt, name, abb in plan(titel, opt):
            n += 1; r = "Probe"
            if scharf:
                r = setzen(gql, pid, alt, name, abb); e += r not in ("ok", "live nichts zu tun", "live anders"); time.sleep(0.3)
            print(f"  {pid.split('/')[-1]} {titel[:46]} | {alt}{' → ' + name if name != alt else ''}: " + ", ".join(f"{a} → {b}" for a, b in list(abb.items())[:6]) + f" [{r}]", flush=True)
    print(f"FERTIG {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}: EINHEITEN {'⚠️ ' if e else ''}{n} Optionen, {e} Fehler"); sys.exit(1 if e else 0)


if __name__ == "__main__":
    main()
