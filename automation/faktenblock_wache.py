#!/usr/bin/env python3
"""faktenblock_wache.py — Zeilen unter «Produktdetails», die einer Kundin nichts sagen oder falsch sind, berichtigen oder streichen (28.12.2026).

BEFUND (GEMESSEN 28.12. an 25'508 Blöcken): englische Reste («Regular Length (50cm < Length ≤ 65cm)», «width 33cm, length 43cm»), Zahlen ohne Einheit («Masse: 26», «Fassungsvermögen: 100»),
Filterspannen des Lieferanten als Volumen («36-55L», rund 430×), «Spannung: ≤36V» (rund 200×), Schuhgrössen unter «Masse», Grössen- und Farblisten, die der Auswahl widersprechen, «Muster: Uni»
beim Artikel mit Blumenmuster, «Material: Glas» beim Keramikteller. Quelle sind ältere Fassungen von cj_specs.mjs; der heutige Generator prüft Einheiten, die alten Blöcke blieben stehen.
Es wird NICHTS erfunden: Einheiten werden nur ergänzt, wo das Feld sie festlegt (Bildschirm = Zoll, Akku = mAh, Leistung = W, Dicke = mm), sonst fällt die Zeile weg.
    python3 automation/faktenblock_wache.py --selbsttest
    python3 automation/faktenblock_wache.py [EXPORT.jsonl]                   # Trockenlauf mit Beispielen je Regel (ohne Export: Artikel der letzten 3 Tage)
    SCHARF=1 [WORKER=3] [CAP=n] python3 automation/faktenblock_wache.py [EXPORT.jsonl]   # schreibt (immer frisch gelesen, Textschloss), Sicherung dropship/_faktenblock_vorher.jsonl
    python3 automation/faktenblock_wache.py --zurueck ID,ID
Auch die ältere Tabelle «Technische Daten» (class ls-fakten, 416 Artikel) läuft durch dieselben Regeln.
Letzte Zeile = «FAKTENBLOCK: …»."""
import collections
import fcntl
import html as H
import json
import os
import random
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
SICHER = os.path.join(os.path.dirname(HIER), "dropship", "_faktenblock_vorher.jsonl")
BLOCK = re.compile(r'<div class="ls-produktdetails"[^>]*>.*?</div>', re.S)
ZEILE = re.compile(r"\s*<li>\s*<strong>(.*?)</strong>:?\s*(.*?)</li>", re.S)
ENGLISCH = re.compile(r"\b(?:lengths?|widths?|heights?|thick(?:ness)?|inch(?:es)?|about|approx|appro|men'?s|women'?s|kids|adults?|size|adjustable|classic|silver|plated|colou?rs?|black|white|with|and|the|for|below|above|under|"
                      r"small|large|medium|pcs|pieces?|pack(?:ing|age)?|weight|bags?|left|right|front|back|single|double|high|low|regular|short|long|ultra|mid|normal length|diameter|dial|capacity|or less|less than|inclusive|"
                      r"style|hook|through|layer|outer|inner|water|food|bottle|bucket|kettle|bowl|towels?|months?|set of|screen|full|square|circle|resolution|external|ternal|pansion|sleeves?|vest|sling|velvet|lining|fleece lining|cashmere|purple|blue|green|orange,|pink suit|suit)\b", re.I)
MUSTERWORT = re.compile(r"muster|print|druck|motiv|streif|karo|kariert|blumen|blüten|floral|geblümt|leo|zebra|tupfen|punkt|zickzack|batik|paisley|blätter|tarn|camouf|camo|bunt|regenbogen|schriftzug|patchwork|tie-dye|hahnentritt|"
                        r"fischgr|animal|schlange|kuh|gras|stern|herz|farbverlauf|colorblock|mehrfarbig|ornament|mandala|norweger|weihnacht|totenkopf|schmetterling|graffiti", re.I)
SPANNE = re.compile(r"^(?:0|1|20|21|35|36|55|56|75)\s*[-–]\s*(?:20|35|55|75)\s*l$|^(?:201|301|401|501|601|801)\s*(?:ml)?(?:\s*\(inclusive\))?\s*[-–]\s*(?:300|400|500|600|800|1000)\s*ml(?:\s*\(inclusive\))?$|^(?:500|800)\s*[-–]\s*1000\s*ml$|"
                    r"^(?:below|under|less than|above|over|more than|weniger als|mehr als)\b|\bor (?:less|more)$", re.I)
ZELLE = re.compile(r"(?:10440|14500|16340|18350|18500|18650|20700|21700|26650|32700)$")          # Bauform der Akkuzelle, keine Kapazität
GROESSEN = re.compile(r"^(?:\s*(?:\d{1,2}(?:\.5)?(?:\s*[-–/]\s*\d{1,2}(?:\.5)?)?)\s*[,;\s]\s*){2,}\d{0,2}(?:\s*[-–]\s*\d{1,2})?[,\s]*$|^\d{2}\s*[-–]\s*\d{2}(?:\s*,\s*\d{2}\s*[-–]\s*\d{2})*$")
# Material: Titelwort → (Anzeige, was im Block dazu passt)
MATERIAL = [(r"keramik|porzellan|steingut|steinzeug", "Keramik", r"keramik|porzellan|steingut|steinzeug|ton\b"), (r"edelstahl", "Edelstahl", r"stahl|metall|eisen"), (r"silikon", "Silikon", r"silikon|tpu|tpe|gummi"),
            (r"holz|bambus|walnuss|\beiche\b|akazie|\bbuche\b", None, r"holz|bambus|walnuss|eiche|akazie|buche|birke|kiefer|paulownia|kork|rattan|mdf"), (r"wellkarton|karton|papier", None, r"karton|papier|pappe"),
            (r"kunstleder|pu-leder|lederoptik|leder-optik", "Kunstleder", r"pu|kunstleder|synthet|polyurethan"), (r"plüsch", None, r"plüsch|polyester|baumwolle|fleece|samt|kunstfell|acryl|velours|textil|stoff"),
            (r"baumwolle", "Baumwolle", r"baumwoll|canvas|denim|segeltuch"), (r"aluminium|\balu\b", "Aluminium", r"alu|metall|legierung"), (r"glas(?!faser|optik)", None, r"glas|borosilikat|kristall"),
            (r"acryl", None, r"acryl|kunststoff|pmma|baumwoll|polyester|wolle"), (r"kunststoff", "Kunststoff", r"kunststoff|abs|pp\b|pvc|pet|pe\b|tpu|acryl|polycarbonat|\bpc\b|harz|nylon|polyester|silikon|melamin")]
GLASWARE = re.compile(r"glas|gläs|vase|lamp|leucht|flasche|karaffe|spiegel|becher|tasse|krug|kanne|schale|schüssel|display|dose|teller|kerze|terrarium|aquarium|uhr|ornament|kugel|anhänger|perle|tisch|dekanter|shaker|kaffee|tee|mixer|"
                      r"kocher|linse|lupe|thermo|sanduhr|figur|schmuck|ohr|kette|diffuser|zerstäuber|spender|topf|deckel|ofen|bong|pfeife|mosaik|fenster|vitrine|licht|parfum|parfüm|nagelfeile|feile|windlicht|teelicht|prisma", re.I)
WEICH = {"Damenmode", "Herrenmode", "Mode", "Heimtextilien", "Damenschuhe", "Herrenschuhe", "Kinderschuhe", "Taschen", "Kostüme & Verkleidung"}
EINHEIT = [(r"mah", "mAh"), (r"wh", "Wh"), (r"kg", "kg"), (r"mm", "mm"), (r"cm", "cm"), (r"ml", "ml"), (r"g", "g"), (r"l", "l"), (r"m", "m"), (r"w", "W"), (r"v", "V"), (r"a", "A"), (r"h", "h")]
HERSTELLER_SPANNUNG = re.compile(r"^≤")


def z(x):
    x = f"{x:.1f}" if x < 10 else f"{x:.0f}"
    return x[:-2] if x.endswith(".0") else x


def einheiten(w):
    """«300ml» → «300 ml», «35 (ml)» → «35 ml», «260MM» → «260 mm», «5V2A» bleibt lesbar «5 V / 2 A»."""
    w = re.sub(r"(\d\s*)(mah|wh|kg|mm|cm|ml|g|l|m|w|v|a|h)\s*\(\s*\2\s*\)", r"\1\2", w, flags=re.I)   # «220V (V)»
    w = re.sub(r"(\d)\s*\(\s*(mah|wh|kg|mm|cm|ml|g|l|m|w|v|a|h)\s*\)", r"\1 \2", w, flags=re.I)
    w = re.sub(r"(\d)\s*(v)\s*[/ ]?\s*(\d)", r"\1 V / \3", w, flags=re.I) if re.search(r"\d\s*v\s*[/ ]?\s*\d+(?:\.\d+)?\s*a\b", w, re.I) else w
    w = re.sub(r"(\d)\.\s+(\d)", r"\1.\2", w); w = re.sub(r"^((?:ca\. )?\d) (\d\d)(?=\s*[cm]m\b)", r"\1\2", w)          # «10. 1mm», «1 80mm»
    w = re.sub(r"(?<=[a-zA-Z])\s*\((?:ml|l|m|cm|mm|g|kg|v|w)\)$", "", w, flags=re.I); w = re.sub(r"(\d\s*[cm]m)\s*/\s*\d[\d.]*\s*[\"″”].*$", r"\1", w)   # «23L-27L (ml)», «3cm/7.67\" × …»
    for a, b in EINHEIT:
        w = re.sub(rf"(\d)\s*{a}(?![A-Za-zäöüÄÖÜ²³{'' if a in 'wva' else '/'}])", rf"\1 {b}", w, flags=re.I)
    w = re.sub(r"(\d)\s*hz\b", r"\1 Hz", w, flags=re.I); w = re.sub(r"(\d) V\s*-+\.?\s*(\d+(?:\.\d+)? A)\b", r"\1 V / \2", w)          # «5V--2A 9V--1.6A»
    w = re.sub(r"(\d A) (?=\d+(?:\.\d+)? V\b)", r"\1, ", w); w = re.sub(r"\bDC\s*/?\s*(?=\d)", "DC ", w); w = re.sub(r"(?<=\d)\s*X\s*(?=\d)", " × ", w); w = re.sub(r"(?<=[cm]m)\s*\+\s*(?=\d)", " + ", w)
    w = re.sub(r"(\d+(?:\.\d+)?) (l|ml)\s*[-–]\s*(\d+(?:\.\d+)?) \2\b", r"\1–\3 \2", w)
    w = re.sub(r"(\d+) V\s*[-–]\s*(\d+) V", r"\1–\2 V", w)
    w = re.sub(r"(?<=[a-zA-Z])\s*,\s*(?=\d)", ", ", re.sub(r"\b(cm|mm|m|ml)\s*(?=\d+(?:\.\d+)?\s*(?:cm|mm|m|ml)\b)", r"\1, ", w))   # «78 cm,90 cm», «1 m 2 m», «32 mm50 mm»
    w = re.sub(r"\b(\d+)\.0(?=\s*(?:kg|g|l|ml|cm|mm|m|W|V)\b)", r"\1", w)
    return re.sub(r"\s*[×x*]\s*(?=\d)", " × ", w) if re.search(r"\d\s*[×x*]\s*\d", w) else w


def laenge(w):
    m = re.search(r"(\d+(?:\.\d+)?)\s*cm\s*<\s*length\s*≤\s*(\d+(?:\.\d+)?)\s*cm", w, re.I)
    if m: return f"{m.group(1)}–{m.group(2)} cm"
    m = re.search(r"\(\s*≤\s*(\d+)\s*cm\s*\)", w)
    if m: return f"bis {m.group(1)} cm"
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(?:[‘'’″\"]{1,2}|inch(?:es)?)", w.strip(), re.I)
    return f"ca. {z(float(m.group(1)) * 2.54)} cm" if m else re.sub(r",?\s*adjustable", ", verstellbar", w, flags=re.I)


def masse(w, typ):
    """Masse mit Einheit, deutsch; '' = Zeile streichen."""
    w = re.sub(r"\s*\(\s*(cm|mm)\s*\)", r" \1", w, flags=re.I)
    if re.search(r"\.\s*\.|\d\.\s+\d|×\s*×|nicht eindeutig|e\s*×\s*[a-z]|[A-Za-z]{2,}\s*×\s*[A-Za-z]{2,}(?!.*\d)", w): return ""
    if GROESSEN.match(w): return ""
    if re.search(r"zoll|inch|″|\d\"", w, re.I) and not re.search(r"\bcm\b|\dcm|\bmm\b|\dmm", w, re.I):
        Z = re.findall(r"\d+(?:\.\d+)?", w)
        if typ in ("Sport & Outdoor", "Werkzeug & Heimwerken", "Auto-Zubehör"): return re.sub(r"\s*(?:inch(?:es)?|″|\")", " Zoll", w, flags=re.I)         # Velofelge, Rohr, Bohrfutter: Zoll ist dort das Mass
        if typ in ("Taschen", "Elektronik", "Uhren", "Gadget") and not re.search(r"\d\s*[×x]\s*\d", w) or ENGLISCH.search(re.sub(r"inch(?:es)?", "", w, flags=re.I)) or len(Z) > 12 or "/" in w: return ""
        t = re.sub(r"\d+(?:\.\d+)?", lambda m: z(float(m.group()) * 2.54), re.sub(r"\s*(?:zoll|inch(?:es)?|″|\")", "", w, flags=re.I))
        return "ca. " + einheiten(re.sub(r"(?<=\d)(?=\s*(?:,|$))", " cm", t).replace("  ", " "))
    m = {}
    for wort, d in (("length", "Länge"), ("width", "Breite"), ("height", "Höhe"), ("thickness", "Tiefe"), ("thick", "Tiefe")):
        x = re.search(rf"{wort}\s*:?\s*(?:ca\.?)?\s*(\d+(?:\.\d+)?)\s*(cm|mm)?", w, re.I)
        if x and d not in m: m[d] = (x.group(1), (x.group(2) or "").lower())
    if len(m) >= 2:
        e = {b for _, b in m.values() if b} or ({y.lower() for y in re.findall(r"(?<![A-Za-z])(cm|mm)(?![A-Za-z])", w, re.I)})
        return ", ".join(f"{d} {m[d][0]} {next(iter(e))}" for d in ("Länge", "Breite", "Höhe", "Tiefe") if d in m) if len(e) == 1 else ""
    x = re.fullmatch(r"(\d+(?:\.\d+)?)\s*cm in diameter", w.strip(), re.I)
    if x: return f"Durchmesser {x.group(1)} cm"
    if not re.search(r"(?:\d|\)|\s)(?:cm|mm|m)(?![a-zäöü])", w, re.I) or ENGLISCH.search(w): return ""
    return einheiten(w)


def masse_mm(w, titel, paket):
    """«294 × 65 × 65cm» bei 600 g Paket: über 150 Liter und doch leicht → es sind Millimeter. Faltbares, Textiles und Aufblasbares bleibt."""
    m = re.fullmatch(r"(\d+(?:\.\d+)?) × (\d+(?:\.\d+)?) × (\d+(?:\.\d+)?) cm", w)
    if not m or not paket or paket[1] >= 4000: return w
    a = sorted(map(float, m.groups()))
    if a[0] * a[1] * a[2] < 100 * max(paket[1], 300) or a[0] < 8 or a[2] < 60: return w
    if re.search(r"zelt|decke|netz|vorhang|teppich|matte|pavillon|plane|tasche|organizer|regal|schrank|baum|ballon|aufblas|pool|hülle|abdeck|bezug|kissen|gitter|tunnel|haus|höhle|bett|sofa|sack|girlande|falt|klapp|korb|kasten|box|"
                 r"kleid|umhang|cape|schirm|rucksack|koffer|hängematte|poncho|pack|tüte|beutel|geschirr", titel, re.I): return ""
    return w[:-2] + "mm"


def ohne(w, muster):
    """Einzelne Stoffe aus einer Aufzählung streichen."""
    return ", ".join(x for x in re.split(r"\s*,\s*", w) if not re.fullmatch(muster, x))


def material(w, titel, typ):
    """→ Wert, '' = streichen. Der Titel (gegen das Bild geprüft) schlägt die Sammelbegriffe des Lieferanten — aber nur, wenn er vom Material der WARE spricht: «aus Keramik» oder «Keramikteller» am Anfang."""
    t = titel.lower()
    if typ in ("Elektronik", "Gadget", "Uhren", "Haustierbedarf") and re.search(r"\b(?:Wolle|Seide|Kaschmir)\b", w) and not re.search(r"woll|seide|kaschmir", t): w = ohne(w, r"Wolle|Seide|Kaschmir")          # «Türspion aus Wolle»
    if re.search(r"\bSeide\b", w) and "," not in w.replace("Seide und", "") and not re.search(r"seide", t) or re.search(r"\bSeide\b", w) and re.search(r"seiden-?(?:optik|look|imitat)|eisseide|satin", t) \
            or re.search(r"Polyester|Viskose|Elastan|Nylon|Acryl", w) and re.search(r"\bSeide\b", w) and not re.search(r"seide", t): w = ohne(w, r"Seide")                                            # CJ schreibt «Silk» für Kühlgarn und Satin
    if re.search(r"\bKaschmir\b(?!-Optik)", w) and (re.search(r"faux|gefühl|optik|imitat", t) or not re.search(r"kaschmir", t)): w = ohne(w, r"Kaschmir(?!-Optik)")
    if not w: return ""
    kopf = re.split(r"\s(?:mit|für|zum|zur|im|in|auf|ohne|und|von|bis)\s|,|\s[–·-]\s", t)[0]
    if re.search(r"optik\b|imitat|-look", t) and re.search(r"holz|leder|marmor|stein|metall", w, re.I) and not re.search(r"kunst|pu", w, re.I):
        o = re.search(r"(holz|leder|marmor|stein|metall|beton|rattan)[\w-]*(?:optik|imitat|look)|in (\w+)-?optik", t)
        if o and re.search(re.escape(re.sub(r"-$", "", next(x for x in o.groups() if x))[:4]), w, re.I): return ""
    aus = " ".join(re.findall(r"\baus ((?:(?!mit\b|für\b)[\wäöüß-]+[ ,]*(?:und )?){1,3})", t))
    vorn = kopf if re.match(r"(?:\w+(?:e|er|es)\s|\d+er-set\s)*(?:keramik|porzellan|silikon|edelstahl|kunstleder|pu-leder)", kopf) and not re.search(r"beschicht|fliesen|aufkleber|reinig|bohr|fräs|säge|zange|schneid|profil|kleber|pflege|spray|armband|griff|hülle für", kopf) else ""
    da = [(name, passt) for wort, name, passt in MATERIAL if re.search(wort, aus + " | " + vorn)]
    if da and not any(re.search(passt, w, re.I) for _, passt in da):
        namen = [n for n, _ in da if n]
        return namen[0] if len(da) == 1 and namen and re.fullmatch(r"[A-Za-zÄÖÜäöü-]+", w) else ""
    if re.fullmatch(r"Glas", w) and (typ in WEICH or not GLASWARE.search(titel)): return ""
    if re.fullmatch(r"Metall", w) and (typ in WEICH and typ != "Taschen" or re.search(r"zelt\b|rucksack|tasche\b|\bgurt|kissen|decke\b|matte\b|handschuh|mütze\b|springseil", kopf)): return ""
    if re.fullmatch(r"Leder", w) and re.search(r"gewebe|oxford|nylon|canvas|polyester|stoff\b|filz", t): return ""
    return w


def gewicht(w, paket, typ=""):
    """paket = (leichtestes, schwerstes Paketgewicht in g). Nettogewicht weit unter oder über dem Paket ist falsch → streichen."""
    w = re.sub(r"\s*\((?:the weight of|with pack)[^)]*\)?", "", w, flags=re.I)
    if ENGLISCH.search(w): return ""
    G = [float(a) * (1000 if b.lower() == "kg" else 1) for a, b in re.findall(r"(\d+(?:\.\d+)?)\s*(kg|g)\b", w, re.I)]
    if G and paket and paket[1] >= 200 and (max(G) < (0.45 if re.search(r"schuh|sneaker", typ, re.I) else 0.36) * paket[0] and paket[0] - max(G) > 150 or min(G) > 1.6 * paket[1]): return ""
    return einheiten(w)


def putzen(Z, titel, typ, optionen, paket=None):
    """Z = [(Stichwort, Wert)] → neue Liste. optionen = {Name: [Werte]}."""
    out, hat = [], set()
    alles = " ".join([titel] + [str(v) for W in optionen.values() for v in W])
    for a, w in Z:
        n = w.strip()
        if a in ("Grösse", "Grössen", "Farbe", "Farben"):
            L = [x.strip() for x in re.split(r"[,;]", n) if x.strip()]
            wahl = [x for W in optionen.values() for x in W if x not in ("Default Title", "Standard")]
            if len(L) > 1 or "verschiedene" in n or ENGLISCH.search(n) or (len(wahl) > 1 and any(k.startswith(a[:4]) for k in optionen)): n = ""
        elif a == "Masse":
            if re.fullmatch(r"\d+(?:\.\d+)?\s*(?:l|ml)", n, re.I) and not any(x == "Fassungsvermögen" for x, _ in Z): a, n = "Fassungsvermögen", einheiten(n)
            else: n = masse_mm(masse(n, typ), titel, paket)
        elif a == "Länge":
            n = laenge(n); n = "" if ENGLISCH.search(n) or n.count("(") != n.count(")") or not re.search(r"cm|mm|\dm|\d m|Hersteller", n, re.I) else einheiten(n)
        elif a == "Spannung":
            n = "" if re.match(r"^\s*≤|^\s*(?:below|under)", n, re.I) else einheiten(n)
            if n and not re.search(r"\dV|\d V|Volt", n): n = ""
        elif a == "Fassungsvermögen":
            if re.search(r"\bmAh\b", n, re.I) and not any(x == "Akku-Kapazität" for x, _ in Z): a, n = "Akku-Kapazität", einheiten(n)
            else: n = "" if SPANNE.search(n) or ENGLISCH.search(n) or not re.search(r"\d\s*\(?(?:ml|l|cl|kg|g|stk|liter)\b", n, re.I) or re.search(r"\bTB\b|Zoll", n) else einheiten(n)
        elif a == "Akku-Kapazität":
            if ZELLE.match(n): a = "Akku"
            else: n = n + " mAh" if re.fullmatch(r"\d{2,5}", n) else "" if ENGLISCH.search(n) else einheiten(n)
        elif a == "Leistung": n = n + " W" if re.fullmatch(r"\d+(?:\.\d+)?", n) else "" if ENGLISCH.search(n) or re.search(r"\d\s*(?:g|kg|cm|mm|m)$", n, re.I) else einheiten(n)
        elif a == "Dicke": n = n + " mm" if re.fullmatch(r"\d{1,2}(?:\.\d+)?", n) else "" if ENGLISCH.search(n) or "appro" in n else re.sub(r"mm\s*\(?\s*mm\)?", "mm", einheiten(n))
        elif a == "Bildschirmgrösse":
            m = re.match(r"\s*(\d+(?:\.\d+)?)\s*(?:-?\s*(?:Zoll|inch)|$)", n, re.I); n = f"{m.group(1)} Zoll" if m and 0.4 <= float(m.group(1)) <= 120 else einheiten(n) if re.search(r"×.*[cm]m", n, re.I) or re.fullmatch(r"[\d.]+(?:\s*[-–/]\s*[\d.]+)+\s*Zoll", n) else ""
        elif a in ("Höhe", "Breite", "Durchmesser", "Kabellänge", "Armbandbreite", "Armbandlänge", "Verpackungsmasse", "Gehäusedurchmesser"):
            n = laenge(n); n = "" if ENGLISCH.search(n) or not re.search(r"cm|mm|\d\s*\(?m\b", n, re.I) or re.search(r"\.\s*\.|×\s*×", n) else einheiten(n)
            if a == "Kabellänge" and re.match(r"(?:ca\. )?(\d+)", n) and int(re.match(r"(?:ca\. )?(\d+)", n).group(1)) > 10 and re.search(r"\d m\b", n) and not re.search(r"kabel|kette|strip|leitung|schlauch", titel, re.I): n = ""
        elif a in ("Muster", "Muster/Design"):
            if a == "Muster/Design" and "Muster" in hat: n = ""
            elif re.fullmatch(r"(?:Uni|Unifarben|einfarbig)", n, re.I) and MUSTERWORT.search(alles): n = ""
        elif a == "Ärmellänge":
            t = titel.lower()
            if n == "Ärmellos" and re.search(r"jacke|mantel|pullover|hoodie|langarm|kurzarm|ärmeln\b|sweat|strick(?!top|kleid|-?body)|parka|blazer|cardigan", t) and "ärmellos" not in t or n == "Langarm" and (re.search(r"kurzarm|ärmellos|tanktop|bandeau", t) or re.search(r"träger|weste\b", t) and not re.search(r"hemd|shirt|pullover|set|jacke|strampler|kleid", t)) \
                    or n == "Kurzarm" and re.search(r"langarm|ärmellos|träger|mantel|winterjacke", t) or not re.search(r"mode|kinder|kostüm|sport|shirt", typ, re.I) or re.search(r"handschuh|(?<!latz)hose\b|rock\b|socken|schuh|mütze|hut\b", t) and not re.search(r"set|anzug|kleid|strampler|overall|jumpsuit|pullover|hemd|shirt|body|bluse|jacke", t): n = ""
        elif a == "Stil":
            L = [x for x in re.split(r"\s*,\s*", n) if x not in ("Koreanisch", "Europäisch") and not (x == "Japanisch" and typ not in ("Küche & Bar", "Wohnen & Deko", "Haushalt & Wohnen", "Beleuchtung", "Heimtextilien"))]; n = ", ".join(L)
        elif a in ("Stoffdicke", "Passform") and n == "normal": n = ""
        elif a == "Material": n = material(n, titel, typ)
        elif a == "Gewicht": n = gewicht(n, paket, typ)
        elif a == "Für":
            t = titel.lower()
            if n == "Damen" and re.search(r"\bherren", t) and "damen" not in t or n == "Herren" and re.search(r"\bdamen", t) and "herren" not in t: n = ""
        elif a == "Absatzhöhe" and n == "flach" and "flach" not in titel.lower() and re.search(r"absatz|high heel|pumps|stiletto|plateau|keil", titel, re.I): n = ""
        elif a == "Lieferumfang":
            n = ", ".join(dict.fromkeys(re.split(r"\s*,\s*", n))) if re.search(r"×", n) else n
            if re.fullmatch(r"1 × (?:Box|Beutel|Karton|Verpackung)", n): n = ""
        elif ENGLISCH.search(n) and a not in ("Schnitt", "Bio-Baumwolle", "Versand", "Netzstecker"): n = ""
        n = re.sub(r"\s{2,}", " ", n).strip(" ,;")
        if n and a not in hat:
            out.append((a, n)); hat.add(a)
    return out


def lesen(text):
    m = BLOCK.search(text or "")
    return (m, [(re.sub(r"<[^>]+>", "", a).strip(" :"), H.unescape(re.sub(r"<[^>]+>", "", b)).strip()) for a, b in ZEILE.findall(m.group(0))]) if m else (None, [])


# Ältere Fassung (416 Artikel aus dem Sommer): Tabelle «Technische Daten» mit «Material: Andere», «Anlass: Kindertag», «Akku: 650MAH»; 145 davon tragen daneben schon den neuen Block mit denselben Zeilen.
ALT_BLOCK = re.compile(r'(?:<!-- ls-fakten-v1 -->\s*)?<div class="ls-fakten"[^>]*>.*?</div>(?:\s*<!-- /ls-fakten-v1 -->)?', re.S)
ALT_ZEILE = re.compile(r"\s*<tr>\s*(<th[^>]*>)(.*?)</th>\s*(<td[^>]*>)(.*?)</td>\s*</tr>", re.S)
ALT_NAME = {"Akku": "Akku-Kapazität", "Kapazität": "Fassungsvermögen", "Ärmel": "Ärmellänge", "Zielgruppe": "Für"}
ALT_LEER = re.compile(r"andere[rs]?|sonstige[rs]?|normal|fashion|modisch|national|universal|alle jahreszeiten|vier jahreszeiten|ganzjährig", re.I)
ALT_PACK = re.compile(r"^\s*(?:\d+\s*[x×]?\s*)?(?:\S*(?:verpackung|karton|tüte|opp-?beutel)|(?:geschenk)?box|schachtel|beutel)\s*$", re.I)


def alt_lesen(text):
    m = ALT_BLOCK.search(text or ""); klar = lambda x: H.unescape(re.sub(r"<[^>]+>", "", x)).strip(" :\n")
    return (m, [(klar(a), klar(w)) for _, a, _, w in ALT_ZEILE.findall(m.group(0))]) if m else (None, [])


def alt_neu(text, titel, typ, optionen, paket=None):
    """Tabelle «Technische Daten» nach denselben Regeln putzen; was schon unter «Produktdetails» steht, fällt weg."""
    m, Z = alt_lesen(text)
    if not m: return text
    b = m.group(0); schon = {a for a, _ in lesen(text)[1]}
    name = lambda a, w: a if a == "Akku" and not re.search(r"\d\s*mah", w, re.I) else ALT_NAME.get(a, a)
    N = [(a, w) for a, w in putzen([(name(a, w), re.sub(r"Japanisch/Koreanisch\s*", "", w) if a == "Stil" else w) for a, w in Z if a != "Anlass" and not ALT_LEER.fullmatch(w)], titel, typ, optionen, paket) if a not in schon]
    if N != Z and Z:
        L = list(ALT_ZEILE.finditer(b)); th, td = L[0].group(1), L[0].group(3)
        if N: b = b[:L[0].start()] + "".join(f"\n<tr>\n{th}{H.escape(a, quote=False)}</th>\n{td}{H.escape(w, quote=False)}</td>\n</tr>" for a, w in N) + b[L[-1].end():]
        else: b = re.sub(r"\s*(?:<h4>Technische Daten</h4>\s*)?<table\b.*?</table>", "", b, count=1, flags=re.S)
    li = re.search(r"(<h4>Lieferumfang</h4>\s*<ul>)(.*?)(</ul>)", b, re.S)
    if li:
        P = re.findall(r"<li>.*?</li>", li.group(2), re.S); Q = [x for x in P if not ALT_PACK.match(H.unescape(re.sub(r"<[^>]+>", "", x)))]
        if len(Q) < len(P): b = b[:li.start()] + (li.group(1) + "\n" + "\n".join(Q) + "\n" + li.group(3) if Q else "") + b[li.end():]
    if b == m.group(0): return text
    return text[:m.start()] + b + text[m.end():] if re.search(r"<tr\b|<li\b", b) else text[:m.start()].rstrip() + "\n" + text[m.end():].lstrip()


def stand(text):
    """Vergleichsbild für das Rücklesen: beide Blöcke, ohne Rücksicht auf Leerraum im HTML."""
    m = ALT_BLOCK.search(text or "")
    return lesen(text)[1], re.sub(r"\s+", "", H.unescape(re.sub(r"<[^>]+>", " ", m.group(0)))) if m else ""


def neuer_text(text, titel, typ, optionen, paket=None):
    return alt_neu(block_neu(text, titel, typ, optionen, paket), titel, typ, optionen, paket)


def block_neu(text, titel, typ, optionen, paket=None):
    """→ neuer Text oder derselbe. Nur Blöcke mit <li>-Zeilen; Tabellenform bleibt unberührt."""
    m, Z = lesen(text)
    if not m or not Z or "<tr" in m.group(0): return text
    N = putzen(Z, titel, typ, optionen, paket)
    if N == Z: return text
    b = m.group(0)
    if not N: return text[:m.start()].rstrip() + "\n" + text[m.end():].lstrip()
    L = list(ZEILE.finditer(b))
    li = "".join(f"\n<li>\n<strong>{H.escape(a, quote=False)}:</strong> {H.escape(w, quote=False)}</li>" for a, w in N)
    return text[:m.start()] + b[:L[0].start()] + li + b[L[-1].end():] + text[m.end():]


FRAGE = "query($i:[ID!]!){nodes(ids:$i){... on Product{id title status productType descriptionHtml options{name values} variants(first:100){nodes{inventoryItem{measurement{weight{value unit}}}}}}}}"


KURZ = "query($i:[ID!]!){nodes(ids:$i){... on Product{id title status productType descriptionHtml options{name values}}}}"
PAKET = {}


def gewichte_laden(pfad):
    """Alle Paketgewichte aus einem Varianten-Export (GEWICHTE=…): spart im grossen Lauf die teure Varianten-Abfrage."""
    for l in open(pfad, encoding="utf-8"):
        v = json.loads(l)
        if "__parentId" in v:
            g = ((v.get("inventoryItem") or {}).get("measurement") or {}).get("weight") or {}
            if g.get("value"): PAKET.setdefault(v["__parentId"], []).append(g["value"] * (1000 if g["unit"] == "KILOGRAMS" else 1))


def paketgewicht(p):
    if "variants" not in p: return (min(PAKET[p["id"]]), max(PAKET[p["id"]])) if PAKET.get(p["id"]) else None
    G = [v["inventoryItem"]["measurement"]["weight"] for v in p["variants"]["nodes"] if v["inventoryItem"]["measurement"]["weight"]]
    G = [g["value"] * (1000 if g["unit"] == "KILOGRAMS" else 1) for g in G if g["value"]]
    return (min(G), max(G)) if G else None


def pruefen(p):
    return neuer_text(p["descriptionHtml"], p["title"], p["productType"] or "", {o["name"]: o["values"] for o in p["options"]}, paketgewicht(p))


def kandidaten(gql, export):
    if export:
        for l in open(export, encoding="utf-8"):
            if re.fullmatch(r"\d+\s*", l): yield "gid://shopify/Product/" + l.strip(); continue                 # reine Nummernliste
            p = json.loads(l)
            if "title" in p and re.search(r'class="ls-(?:produktdetails|fakten)"', p.get("descriptionHtml") or ""): yield p["id"]
        return
    seit = time.strftime("%Y-%m-%d", time.gmtime(time.time() - 3 * 86400)); c = None
    while True:
        d = gql("query($q:String!,$c:String){products(first:250,query:$q,after:$c){pageInfo{hasNextPage endCursor} nodes{id}}}", {"q": f"status:active AND created_at:>={seit}", "c": c})["products"]
        yield from (n["id"] for n in d["nodes"]); c = d["pageInfo"]["endCursor"]
        if not d["pageInfo"]["hasNextPage"]: return


def lauf(gql, export, scharf, melde=print):
    I = list(kandidaten(gql, export)); cap = int(os.environ.get("CAP", "0")) or None; n = collections.Counter(); B = collections.defaultdict(list); S = threading.Lock()
    if os.environ.get("GEWICHTE"): gewichte_laden(os.environ["GEWICHTE"])

    def schreiben(G):
        """Bis zu fünf Artikel in einem Aufruf, jeder mit eigener Quittung."""
        try:
            e = gql("mutation(" + ",".join(f"$p{k}:ProductUpdateInput!" for k in range(len(G))) + "){" + " ".join(f"a{k}:productUpdate(product:$p{k}){{product{{descriptionHtml}} userErrors{{message}}}}" for k in range(len(G))) + "}",
                    {f"p{k}": {"id": p["id"], "descriptionHtml": t} for k, (p, t, N) in enumerate(G)})
        except Exception as x:
            with S: n["Fehler"] += len(G); melde("  ⚠️", str(x)[:120])
            return
        with S:
            for k, (p, t, N) in enumerate(G):
                a = e.get(f"a{k}") or {}
                if a.get("userErrors") or not a.get("product") or stand(a["product"]["descriptionHtml"]) != stand(t): n["Fehler"] += 1; melde("  ⚠️", p["id"], a.get("userErrors") or "Rücklesen weicht ab")
                else:
                    n["geändert"] += 1
                    if n["geändert"] % 500 == 0: melde(f"  … {n['geändert']} geändert, {n['geprüft']} geprüft", flush=True)

    def stapel(ids):
        if cap and n["geändert"] + n["offen"] >= cap: return
        try: P = gql(KURZ if PAKET else FRAGE, {"i": ids})["nodes"]
        except Exception as e:                                                           # ein Stapel darf den Lauf nicht kippen
            with S: n["Fehler"] += len(ids); melde("  ⚠️", str(e)[:120])
            return
        G = []
        for p in P:
            if not p or p["status"] != "ACTIVE": continue
            t = pruefen(p)
            with S: n["geprüft"] += 1
            if t == p["descriptionHtml"]: continue
            A, N = lesen(p["descriptionHtml"])[1] + alt_lesen(p["descriptionHtml"])[1], lesen(t)[1] + alt_lesen(t)[1]; d = dict(N)
            with S:
                if cap and n["geplant"] >= cap: break
                n["geplant"] += 1
                for a, w in A:
                    if d.get(a) != w: B[a + (" weg" if a not in d else " neu")].append((w, d.get(a, ""), p["title"], p["id"].split("/")[-1]))
                n["Zeilen weg"] += len(A) - len(N); n["Zeilen neu"] += sum(d.get(a) not in (None, w) for a, w in A)
                if not scharf: n["offen"] += 1; continue
                with open(SICHER, "a", encoding="utf-8") as fh: fh.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "id": p["id"], "block": (BLOCK.search(p["descriptionHtml"]) or [""])[0], "alt": (ALT_BLOCK.search(p["descriptionHtml"]) or [""])[0]}, ensure_ascii=False) + "\n")
            G.append((p, t, N))
        for k in range(0, len(G), 5): schreiben(G[k:k + 5])
    with ThreadPoolExecutor(int(os.environ.get("WORKER", "3"))) as ex: list(ex.map(stapel, [I[a:a + 25] for a in range(0, len(I), 25)]))
    if not scharf:
        for k, L in sorted(B.items(), key=lambda x: -len(x[1])):
            melde(f"  {k} {len(L)}: " + " | ".join(f"{a[:46]}{' → ' + b if b else ''} [{t[:30]}]" for a, b, t, _ in random.Random(3).sample(L, min(6, len(L)))))
    melde(f"FAKTENBLOCK: {n['geprüft']} geprüft · {n['geändert'] if scharf else n['offen']} Artikel {'berichtigt' if scharf else 'zu berichtigen'} ({n['Zeilen neu']} Zeilen neu, {n['Zeilen weg']} gestrichen){' · ⚠️ ' + str(n['Fehler']) + ' Fehler' if n['Fehler'] else ''}")
    if scharf and not n["Fehler"]: melde(f"FERTIG {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}: FAKTENBLOCK")          # der Aufseher ruht darauf 20 h
    return 1 if n["Fehler"] else 0


def zurueck(gql, ids):
    S = {}
    for l in open(SICHER, encoding="utf-8"):
        x = json.loads(l); S.setdefault(x["id"].split("/")[-1], x)
    for i in ids:
        t = gql("query($i:ID!){product(id:$i){descriptionHtml}}", {"i": "gid://shopify/Product/" + i})["product"]["descriptionHtml"]; fehlt = []
        for feld, muster in (("block", BLOCK), ("alt", ALT_BLOCK)):
            m = muster.search(t); x = S[i].get(feld)
            if x and m: t = t[:m.start()] + x + t[m.end():]
            elif x: fehlt.append(x[:200])
        print(i, gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}", {"p": {"id": "gid://shopify/Product/" + i, "descriptionHtml": t}})["productUpdate"]["userErrors"], *("Block fehlt ganz, von Hand: " + x for x in fehlt))


def selbsttest():
    f, k = [], 0

    def gl(name, a, b):
        nonlocal k
        k += 1
        if a != b: f.append((name, a, b))
    E = lambda a, w, titel="Artikel", typ="Gadget", opt=None, paket=None: (putzen([(a, w)], titel, typ, opt or {}, paket) or [("", "")])[0][1]
    for name, a, b in [
        ("Längenspanne", E("Länge", "Regular Length (50cm < Length ≤ 65cm)"), "50–65 cm"), ("sehr kurz", E("Länge", "Ultra-Short (≤40cm)"), "bis 40 cm"), ("abgeschnitten", E("Länge", "normal (50cm"), ""), ("verstellbar", E("Länge", "20 cm, adjustable"), "20 cm, verstellbar"),
        ("Grossbuchstaben", E("Länge", "260MM"), "260 mm"), ("Meter", E("Länge", "3M"), "3 m"), ("Zollzeichen", E("Länge", "11.81‘’"), "ca. 30 cm"), ("Masse englisch", E("Masse", "width 33cm, length 43cm, height 31cm"), "Länge 43 cm, Breite 33 cm, Höhe 31 cm"),
        ("Masse ohne Einheit", E("Masse", "26"), ""), ("Schuhgrössen unter Masse", E("Masse", "35, 36, 37, 38"), ""), ("Schuhspanne unter Masse", E("Masse", "35-39"), ""), ("Schuhgrössen ohne Komma", E("Masse", "35 36 37 38 39 40"), ""), ("Zoll umgerechnet", E("Masse", "7.5 Zoll", typ="Küche & Bar"), "ca. 19 cm"),
        ("Zollpaare", E("Masse", "6×4 Zoll, 8×5 Zoll", typ="Beleuchtung"), "ca. 15 × 10 cm, 20 × 13 cm"), ("Zoll bei Taschen", E("Masse", "15.6 Zoll", typ="Taschen"), ""), ("Einheit abgesetzt", E("Masse", "10 × 20 × 5cm"), "10 × 20 × 5 cm"), ("gute Masse bleiben", E("Masse", "40 × 60 cm"), "40 × 60 cm"),
        ("Liter mit ml dahinter", E("Fassungsvermögen", "23L-27L (ml)", "Picknick-Rucksack", "Küche & Bar"), "23–27 l"), ("Komma mit Lücke", E("Höhe", "10. 1mm"), "10.1 mm"), ("Tausender mit Lücke", E("Länge", "ca. 1 80mm"), "ca. 180 mm"),
        ("Zoll dahinter", E("Verpackungsmasse", '19.5cm × 15.5cm × 3cm/7.67" × 6.10" × 1.18"'), "19.5 cm × 15.5 cm × 3 cm"), ("Einheit in Klammern", E("Masse", "44 × 18 × 30 (cm)"), "44 × 18 × 30 cm"), ("flacher Absatz", E("Absatzhöhe", "flach", "Sneaker mit flachem Absatz", "Herrenschuhe"), "flach"), ("Durchmesser", E("Masse", "80cm in diameter"), "Durchmesser 80 cm"), ("kaputte Zahl", E("Masse", "117. .8 × 133. .4 × 94. 9m"), ""), ("Kleinspannung", E("Spannung", "≤36V (V)"), ""), ("Netzspannung", E("Spannung", "220V (V)"), "220 V"), ("Spannung mit Strom", E("Spannung", "5V2A"), "5 V / 2 A"),
        ("Filterspanne", E("Fassungsvermögen", "36-55L"), ""), ("unter 20 l", E("Fassungsvermögen", "below 20L"), ""), ("Liter", E("Fassungsvermögen", "20L"), "20 l"), ("ml", E("Fassungsvermögen", "300ml"), "300 ml"), ("ohne Einheit", E("Fassungsvermögen", "100"), ""), ("Akku im falschen Feld", putzen([("Fassungsvermögen", "200 mAh")], "x", "Gadget", {}), [("Akku-Kapazität", "200 mAh")]),
        ("Akku ohne Einheit", E("Akku-Kapazität", "800"), "800 mAh"), ("Akkuzelle ist keine Kapazität", putzen([("Akku-Kapazität", "18650")], "Lampe", "Gadget", {}), [("Akku", "18650")]), ("Netzteilstufen", E("Spannung", "5V--2A 9V--1.6A 12V-.1.5A"), "5 V / 2 A, 9 V / 1.6 A, 12 V / 1.5 A"),
        ("Gleichstrom", E("Spannung", "DC5V/ 1A"), "DC 5 V / 1 A"), ("grosses X", E("Masse", "87.6 X 87.6 x 13.4mm"), "87.6 × 87.6 × 13.4 mm"), ("Schliesskraft ist keine Leistung", E("Leistung", "800 G"), ""), ("weniger als", E("Fassungsvermögen", "weniger als 1 L"), ""), ("Drehmoment bleibt", E("Leistung", "12Nm"), "12Nm"), ("Leistung", E("Leistung", "10"), "10 W"), ("Dicke", E("Dicke", "11"), "11 mm"), ("doppelte Einheit", E("Dicke", "1.5mm (mm)"), "1.5 mm"), ("Bildschirm", E("Bildschirmgrösse", "1.57-Zoll TFT HD square screen"), "1.57 Zoll"), ("Bildschirm nackt", E("Bildschirmgrösse", "1.28"), "1.28 Zoll"), ("Gehäuse statt Bildschirm", E("Bildschirmgrösse", "49mm"), ""),
        ("Farbliste mit Auswahl", E("Farbe", "Schwarz, Weiss", opt={"Farbe": ["Schwarz", "Weiss"]}), ""), ("Farbliste ohne Auswahl", E("Farben", "Schwarz, Weiss"), ""), ("eine Farbe bleibt", E("Farbe", "Schwarz", opt={"Title": ["Default Title"]}), "Schwarz"), ("Grösse ohne Wahl", E("Grösse", "XS, S, M", opt={"Farbe": ["Rot", "Blau"]}), ""),
        ("Uni gegen Muster im Titel", E("Muster", "Unifarben", "Badekleid mit Blätterprint"), ""), ("Uni bleibt", E("Muster", "Unifarben", "Badekleid schwarz"), "Unifarben"), ("Muster doppelt", len(putzen([("Muster", "Karo"), ("Muster/Design", "kariert")], "Hemd", "Herrenmode", {})), 1),
        ("ärmellose Jacke", E("Ärmellänge", "Ärmellos", "Winterjacke für Damen", "Damenmode"), ""), ("ärmelloses Kleid", E("Ärmellänge", "Ärmellos", "Sommerkleid mit Trägern", "Damenmode"), "Ärmellos"), ("Ärmel am Handschuh", E("Ärmellänge", "Langarm", "Handschuhe für Damen", "Accessoires"), ""), ("Koreanisch", E("Stil", "Casual, Koreanisch"), "Casual"),
        ("Glas statt Keramik", E("Material", "Glas", "Pastateller aus Keramik", "Küche & Bar"), "Keramik"), ("Glas beim Malkoffer", E("Material", "Glas", "Malkoffer für Kinder", "Spielzeug & Spiele"), ""), ("Glasvase bleibt", E("Material", "Glas", "Vase mit Rillen", "Wohnen & Deko"), "Glas"), ("Holzoptik", E("Material", "Holz", "Luftbefeuchter in Holzoptik"), ""),
        ("Leder gegen Kunstleder", E("Material", "Leder", "Gürtel aus Kunstleder", "Accessoires"), "Kunstleder"), ("Edelstahl gegen Metall", E("Material", "Metall", "Topf aus Edelstahl", "Küche & Bar"), "Metall"), ("Mischung bleibt", E("Material", "Metall, Glas", "Karaffe aus Glas", "Küche & Bar"), "Metall, Glas"), ("Metall am Rucksack", E("Material", "Metall", "Rucksack für Wanderungen", "Taschen"), ""),
        ("Silikonarmband macht keine Silikonuhr", E("Material", "Metall", "Herrenuhr mit Silikonarmband", "Uhren"), "Metall"), ("Kühlshirt ist keine Seide", E("Material", "Seide", "Kühlendes Business-Poloshirt für Herren", "Herrenmode"), ""), ("Polyester ohne Seide", E("Material", "Polyester, Elastan, Seide", "Neckholder-Kleid", "Damenmode"), "Polyester, Elastan"),
        ("Seidentop bleibt", E("Material", "Seide", "Seiden-Top mit Schleife", "Damenmode"), "Seide"), ("Seiden-Optik", E("Material", "Polyester, Seide", "Schal in Seiden-Optik", "Damenmode"), "Polyester"), ("Faux-Kaschmir", E("Material", "Polyester, Kaschmir", "Faux-Kaschmir Schal", "Damenmode"), "Polyester"),
        ("Kaschmir-Optik bleibt", E("Material", "Wolle, Kaschmir-Optik", "Cardigan aus Wolle", "Herrenmode"), "Wolle, Kaschmir-Optik"), ("Türspion aus Wolle", E("Material", "Wolle", "Elektronischer Türspion", "Gadget"), ""), ("Holzbohrer ist aus Metall", E("Material", "Metall", "Holzbohrer mit Dreikantschaft", "Werkzeug & Heimwerken"), "Metall"), ("Stahl mit Holzgriff", E("Material", "Metall", "Unkrautstecher aus Stahl mit Holzgriff", "Garten & Pflanzen"), "Metall"),
        ("Fliesenaufkleber", E("Material", "Kunststoff", "Keramikfliesen-Aufkleber", "Wohnen & Deko"), "Kunststoff"), ("matter Ring", E("Material", "Metall", "Breiter, matter Ring", "Schmuck"), "Metall"), ("Tisch mit Seitentaschen", E("Material", "Metall", "Pflegetisch für Hunde mit Seitentaschen", "Haustierbedarf"), "Metall"),
        ("Silikonform", E("Material", "Kunststoff", "Silikonform Rose für Kuchen", "Küche & Bar"), "Silikon"), ("Lederoptik", E("Material", "Leder", "Rucksack in Lederoptik", "Taschen"), ""), ("«weicher» ist keine Eiche", E("Material", "PU-Leder", "Pantoletten mit weicher Sohle", "Damenschuhe"), "PU-Leder"),
        ("Taschenuhr", E("Material", "Metall", "Taschenuhr mit Blumenmuster", "Uhren"), "Metall"), ("Liter unter Masse", putzen([("Masse", "25L")], "Rucksack", "Taschen", {}), [("Fassungsvermögen", "25 l")]), ("Zentimeter statt Millimeter", E("Masse", "294 × 65 × 65cm", "Laptop-Kühler", paket=(600, 650)), "294 × 65 × 65 mm"),
        ("Zelt bleibt gross", E("Masse", "200 × 150 × 110cm", "Wurfzelt", "Sport & Outdoor", paket=(1500, 1500)), ""), ("Kabellänge am Holzständer", E("Kabellänge", "22 (m)", "Laptop-Ständer aus Holz"), ""), ("Velofelge in Zoll", E("Masse", "26 Zoll", typ="Sport & Outdoor"), "26 Zoll"), ("Liste mit Komma", E("Höhe", "80cm,90cm"), "80 cm, 90 cm"),
        ("Netzspannung mit Spanne", E("Spannung", "110v-240v/60Hz 50Hz"), "110–240 V/60 Hz 50 Hz"), ("Bildschirmbereich", E("Bildschirmgrösse", "4.5–6.7 Zoll"), "4.5–6.7 Zoll"), ("Gewicht zu klein", E("Gewicht", "ca. 60 g", paket=(470, 470)), ""), ("Gewicht passt", E("Gewicht", "ca. 400 g", paket=(470, 470)), "ca. 400 g"), ("Klammer englisch", E("Gewicht", "1.6KG (The weight of the package is ca. 2.3KG)"), "1.6 kg"), ("leichter Artikel", E("Gewicht", "ca. 20 g", paket=(90, 90)), "ca. 20 g"),
        ("flach bei Absatz", E("Absatzhöhe", "flach", "Pumps mit Blockabsatz", "Damenschuhe"), ""), ("Lieferumfang doppelt", E("Lieferumfang", "1 × Uhr, 1 × Box, 1 × Uhr, 1 × Box"), "1 × Uhr, 1 × Box"), ("nur Schachtel", E("Lieferumfang", "1 × Box"), ""), ("normale Stoffdicke", E("Stoffdicke", "normal"), ""), ("Rest englisch", E("Kragen", "round with lining"), ""),
    ]: gl(name, a, b)
    T = '<p>K</p>\n<div class="ls-produktdetails">\n<h3>Produktdetails</h3>\n<ul>\n<li>\n<strong>Material:</strong> Glas</li>\n<li>\n<strong>Masse:</strong> 26</li>\n</ul>\n</div>\n<h3>Versand</h3>'
    N = neuer_text(T, "Teller aus Keramik", "Küche & Bar", {})
    gl("HTML: Zeile neu, Zeile weg, Rest bleibt", (lesen(N)[1], N.startswith("<p>K</p>") and N.endswith("<h3>Versand</h3>") and "<h3>Produktdetails</h3>" in N), ([("Material", "Keramik")], True))
    gl("leerer Block verschwindet", neuer_text(T.replace("Glas", "Glas"), "Malkoffer", "Spielzeug & Spiele", {}), "<p>K</p>\n<h3>Versand</h3>")
    gl("zweiter Lauf ändert nichts", neuer_text(N, "Teller aus Keramik", "Küche & Bar", {}), N)
    gl("Sonderzeichen", lesen(neuer_text(T.replace("26", "20 × 30cm").replace("Glas", "Holz &amp; Metall"), "Brett", "Küche & Bar", {}))[1], [("Material", "Holz & Metall"), ("Masse", "20 × 30 cm")])
    tr = lambda a, w: f'<tr>\n<th style="x">{a}</th>\n<td style="y">{w}</td>\n</tr>'
    alt = lambda *Z, um="": '<p>K</p><!-- ls-fakten-v1 --><div class="ls-fakten" style="m">\n<h4>Technische Daten</h4>\n<table style="t">\n' + "\n".join(tr(a, w) for a, w in Z) + f'\n</table>\n{um}<p style="k">Angaben laut Hersteller.</p>\n</div><!-- /ls-fakten-v1 --><h3>Versand</h3>'
    A = alt(("Material", "Andere"), ("Anlass", "Kindertag"), ("Akku", "650MAH"), ("Saison", "Alle Jahreszeiten"), ("Gewicht", "600 g"), ("Farbe", "Schwarz"))
    B2 = neuer_text(A, "Lautsprecher", "Gadget", {"Farbe": ["Rot", "Blau"]})
    gl("alter Block: leere Zeilen weg, Einheit richtig, Farbe steht in der Auswahl", (alt_lesen(B2)[1], B2.count('<th style="x">'), B2.startswith("<p>K</p><!-- ls-fakten-v1 -->"), B2.endswith("<!-- /ls-fakten-v1 --><h3>Versand</h3>")), ([("Akku-Kapazität", "650 mAh"), ("Gewicht", "600 g")], 2, True, True))
    gl("alter Block: Zelle bleibt Zelle", alt_lesen(neuer_text(alt(("Akku", "18650"), ("Anlass", "x")), "Klingel", "Gadget", {}))[1], [("Akku", "18650")])
    gl("alter Block: zweiter Lauf ändert nichts", neuer_text(B2, "Lautsprecher", "Gadget", {"Farbe": ["Rot", "Blau"]}), B2)
    gl("alter Block: guter Stand bleibt Zeichen für Zeichen", neuer_text(alt(("Gewicht", "600 g")), "Lampe", "Gadget", {}), alt(("Gewicht", "600 g")))
    gl("alter Block: nichts übrig = Block weg", neuer_text(alt(("Material", "Andere")), "Lampe", "Gadget", {}), "<p>K</p>\n<h3>Versand</h3>")
    C = neuer_text(alt(("Anlass", "Kindertag"), um="<h4>Lieferumfang</h4>\n<ul><li>1 Handyhalter</li><li>1 Farbkartonverpackung</li></ul>\n"), "Halter", "Gadget", {})
    gl("alter Block: Tabelle weg, Lieferumfang bleibt ohne Schachtel", ("<table" in C, "Technische Daten" in C, "Handyhalter" in C, "karton" in C, C.count("<h4>")), (False, False, True, False, 1))
    gl("alter Block: Box als Ware bleibt", "Aufbewahrungsbox" in neuer_text(alt(("Gewicht", "1 kg"), um="<h4>Lieferumfang</h4><ul><li>1 Aufbewahrungsbox</li></ul>"), "Box", "Gadget", {}), True)
    D = T.replace("26", "20 × 30 cm") + alt(("Material", "Metall"), ("Höhe", "10 mm"))
    gl("alter Block neben neuem: doppelte Zeile weg", (alt_lesen(neuer_text(D, "Teller aus Keramik", "Küche & Bar", {}))[1], lesen(neuer_text(D, "Teller aus Keramik", "Küche & Bar", {}))[1][0]), ([("Höhe", "10 mm")], ("Material", "Keramik")))
    gl("Vergleichsbild merkt eine andere Zeile im alten Block", stand(A) == stand(B2), False)
    gl("Vergleichsbild überhört Leerraum", stand(B2) == stand(B2.replace("\n", "")), True)
    print("FAKTENBLOCK Selbsttest:", f"{len(f)} FEHLER {f}" if f else f"{k}/{k} grün")
    return 1 if f else 0


def main():
    A = sys.argv[1:]
    if "--selbsttest" in A: return selbsttest()
    from kaufwille_zeile import gql
    if A and A[0] == "--zurueck": zurueck(gql, A[1].split(",")); return 0
    scharf = os.environ.get("SCHARF") == "1"
    if scharf:
        s = open("/tmp/lock_produkttext.lock", "w")
        try: fcntl.flock(s, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError: print("FAKTENBLOCK: Textschloss belegt, nächster Lauf"); return 0
    return lauf(gql, A[0] if A else None, scharf)


if __name__ == "__main__":
    sys.exit(main())
