#!/usr/bin/env python3
"""Nur lesen: aktive Produkte, deren Faktenblock-Material dem Titel widerspricht.
Aufruf: python3 zaehlen.py <bulk.jsonl> [ausgabe.tsv]   (bulk: id handle title descriptionHtml)
Widerspruch = Titel nennt ein Material der Ware, die Material-Zeile nennt mindestens eine Materialklasse und KEINE passende."""
import json, re, sys, html, collections

# Klasse: (Titelmuster, Wertmuster, was im Wert ebenfalls passt)
K = {
 "keramik": (r"(?<!kunst)(keramik|porzellan|steingut|steinzeug)", r"keramik|porzellan|porcelain|steingut|steinzeug|ceramic", ""),
 "stein":   (r"(naturstein|marmor(?!iert))", r"stein|marmor|achat|quarz|jade|obsidian|kristall", ""),
 "leder":   (r"(?<!kunst)(?<!kunst-)(?<!wild)(?<!f)leder(?!imitat|optik|-optik|pflege|fett|stanz|nadel|werkzeug)", r"(?<![a-z-])(rinds?|echt|spalt|nappa|kalbs|schafs|ziegen|wild|vollnarben)?leder(?!imitat)|leather", ""),
 "kunstleder": (r"kunstleder|lederimitat|\bpu-?leder", r"kunstleder|\bpu\b|polyurethan|lederimitat|\bpvc\b|mikrofaser|synthet", "kunststoff"),
 "holz":    (r"(?<![a-z])(holz(?!ig)|massivholz|echtholz|buchenholz|akazienholz|eichenholz|nussholz|bambus(?!-?(?:grün|stil)))(?!-?optik|-?look|-?maserung|muster|design|farb|kohle|faser|bearbeit|schraube|bohrer|säge|schnitz|fäll|feuchte|spalt|leim|fräs)", r"holz|bambus|mdf|sperrholz|wood|buche|akazie|eiche|kiefer|paulownia|nussbaum", ""),
 "metall":  (r"(edelstahl|carbonstahl|kohlenstoffstahl|aluminium|messing|kupfer(?!farb)|zinklegierung|gusseisen|schmiedeeisen|titanstahl|wolframstahl|(?<![a-z])metall(?!ic|farb|-?optik|detektor|such))", r"metall|stahl|eisen|alu|messing|kupfer|zink|legierung|titan|wolfram|metal|silber|gold|chrom", ""),
 "silikon": (r"silikon(?!fett|spray)", r"silikon|silicon|\btpe\b|\btpu\b|gummi|kunststoff|harz", ""),
 "glas":    (r"(borosilikatglas|(?<![a-z])glas(?![a-z])|kristallglas)", r"glas|glass|kristall", ""),
 "baumwolle": (r"baumwoll|(?<![a-z])cotton", r"baumwoll|cotton|denim|canvas|leinwand|frottee", "stoff_allg"),
 "leinen":  (r"(?<![a-z])leinen(?!-?optik|streifen|halter|führ)", r"leinen|flachs|linen", "stoff_allg"),
 "wolle":   (r"(schurwolle|merino|(?<![a-z])wolle(?![a-z])|woll-?mix|kaschmir)", r"wolle|merino|kaschmir|wool|cashmere", "stoff_allg"),
 "seide":   (r"(?<!kunst)(maulbeerseide|(?<![a-z])seide(?![a-z])|seiden(?!matt|glanz|weich|optik))", r"(?<!kunst)seide|silk", "stoff_allg"),
 "silber925": (r"\b925\b|sterlingsilber|sterling-silber", r"925|sterling", ""),
 "kunststoff": (r"(kunststoff|(?<![a-z])pvc(?![a-z])|(?<![a-z])acryl(?![a-z]))", r"kunststoff|plastik|pvc|acryl|\babs\b|\bpp\b|\bpe\b|\bpc\b|polypropylen|polycarbonat|harz|resin|\bpet\b|polyethylen|polystyrol|nylon|\beva\b|polyvinyl|polyamid|polyester", ""),
}
# Wert nennt überhaupt ein Material (sonst kein Widerspruch: «Sonstige», «Mischmaterial»)
ALLG = {"stoff_allg": r"^\W*(stoff|textil|gewebe)\W*$", "kunststoff": r"kunststoff"}
IRGEND = re.compile("|".join(v[1] for v in K.values()) + r"|stoff|textil|polyester|elasthan|viskose|gummi|latex|papier|karton|schaum|leder|stein", re.I)
# Titelstelle beschreibt NICHT die Ware selbst
VOR = re.compile(r"(für|zum|zur|gegen|von)\s+(\w+[- ]){0,2}$", re.I)
NACH = re.compile(r"^[a-zäöü]*[- ]?(optik|look|design|muster|maserung|effekt|gefühl|farben|farbig|reiniger|pflege|schneider|bohrer|polier)", re.I)
# Titelstelle beschreibt nur ein TEIL der Ware («Holzgriff», «Lederarmband», «mit Metallschnalle») oder gar kein Material
TEIL = re.compile(r"^[a-zäöü]{0,3}[- ]?(arm(?:band|uhrband)?band|armband|uhrarmband|uhrenarmband|band\b|griff|stiel|deckel|sockel|fuss\b|schnalle|verschluss|schloss|klammer|knopf|knöpfe|absatz|bre?mse|buckle|schliesse|"
    r"detail|akzent|sohle|laufsohle|futter(?!napf|schüssel|behälter|dose|- und)|fliesen|polster|fassung|hülle|etui|gehäuse|zifferblatt|rahmen|mahlwerk|beschicht|kopf|düse|heizplatte|klinge|haken|draht|perlen|borsten|dichtung|rolle|ball|bänder|"
    r"stempel|hammer|stich|arbeit|feucht|hand(?:kreis)?säge|kreissäge|verarbeitung|papier|pla\b| pla\b|folie)", re.I)


def klartext(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def material(h):
    """Material-Zeile(n) NUR aus dem Faktenblock «Produktdetails»."""
    m = re.search(r"<h4>\s*Produktdetails\s*</h4>\s*<ul>(.*?)</ul>", h or "", re.S)
    if not m: return None
    w = [klartext(x) for x in re.findall(r"<li>\s*(?:<(?:strong|b)>)?\s*Material\s*:\s*(?:</(?:strong|b)>)?(.*?)</li>", m.group(1), re.S)]
    return " / ".join(w) or None


def widerspruch(titel, wert):
    treffer, passt = [], False
    for k, (rt, rw, auch) in K.items():
        for m in re.finditer(rt, titel, re.I):
            vor, nach = titel[:m.start()], titel[m.end():]
            if VOR.search(vor) or NACH.search(nach) or TEIL.search(nach): continue
            if re.search(r"(\bmit\b|\bund\b)\s+([\wäöü-]+\s+){0,2}$", vor, re.I): continue   # «mit Metall-Details», «mit blauem Glas»
            if k == "leder" and re.search(r"(\bpu[ -]?|synthetik[- ]?|vegane[mnrs]? |carbon-|wild)$", vor, re.I): continue
            if k == "leder" and re.search(r"\bpu\b|kunstleder|lederimitat|vegan", titel, re.I) and re.search(r"\bpu\b|kunstleder|polyurethan", wert, re.I): continue
            if k == "kunstleder" and re.search(r"wild$", vor, re.I) and re.search(r"polyester|samt", wert, re.I): passt = True; continue   # Wildlederimitat ist meist Polyester
            if re.search(rw, wert, re.I) or (auch and re.search(ALLG[auch], wert, re.I)): passt = True
            else: treffer.append((k, m.group(0)))
    # ein passendes Material im Titel reicht NICHT, wenn ein anderes fehlt UND echtes Leder/Keramik/925 behauptet wird
    if passt: treffer = [t for t in treffer if t[0] in ("leder", "silber925")]
    return treffer if treffer and IRGEND.search(wert) else []


KANARIEN = [("Keramik-Futternapf für Katzen", "Stein", True), ("Keramikschüssel mit Deckel", "Keramik", False),
    ("Damen-Tasche aus Leder", "PU-Leder", True), ("Damen-Tasche aus Leder", "Rindsleder", False), ("Tasche aus Kunstleder", "Leder", True),
    ("Schneidebrett aus Bambus", "Kunststoff", True), ("Wandregal in Holzoptik", "Kunststoff", False), ("Bohrer für Holz", "Metall", False),
    ("Flasche aus Edelstahl", "Kunststoff", True), ("Schüssel aus Edelstahl", "Metall", False), ("Ring aus 925 Silber", "Kupfer", True),
    ("Haken aus Kunststoff", "Kupfer", True), ("Napf aus Keramik und Bambus", "Keramik", False), ("T-Shirt aus Baumwolle", "Polyester", True),
    ("T-Shirt aus Baumwolle", "Stoff", False), ("Vase aus Glas", "Sonstiges", False), ("Uhr mit Lederarmband", "Metall", False),
    ("Gemüseschneider mit Edelstahlklingen", "Kunststoff", False), ("Lederstempel-Set", "Metall", False), ("Keramikschale mit Glasur", "Stein", True),
    ("Holzfeuchtigkeitsprüfer mit LCD", "Kunststoff", False), ("Männer-Rucksack aus PU-Leder", "PU-Leder", False), ("Herren-Lederstiefel", "Kunststoff", True),
    ("Silikonform für Kuchen", "Kunststoff", False), ("Fledermaus-Lampe", "Kunststoff", False),
    ("Tasche im Leder-Look", "Polyester", False), ("Uhr mit blauem Glas", "Metall", False), ("Rock aus veganem Leder", "Baumwolle", False),
    ("PU-Tasche, Leder, schwarz", "PU-Leder", False), ("Napf, Keramik, Holz", "Keramik", False),
    # Abnahme 22.12.: am Bestand gelesene Fehlalarme und ein verpasster Fall
    ("Retro Minirock aus Wildlederimitat mit Quasten", "Polyester", False), ("Jacke aus Lederimitat", "Polyester", True),
    ("Knotenbrosche – Bambusgrün oder Traumrot", "Metall", False), ("Holziges Raumfeuchtigkeitsgerät", "Kunststoff", False),
    ("Rückziehbarer Leinenstreifen für Haustiere", "Kunststoff", False), ("Leinenschuhe für Kleinkinder", "PU-Leder", True),
    ("Ölbeständiger Keramikfliesen-Aufkleber", "Kunststoff", False), ("Sakura Keramik-Futter- und Trinkschüssel für Katze", "Stein", True)]


def main():
    f = [c for c in KANARIEN if bool(widerspruch(c[0], c[1])) != c[2]]
    print(f"Kanarien: {len(KANARIEN)-len(f)}/{len(KANARIEN)}", f or "")
    n = fb = mat = 0; out = []
    for l in open(sys.argv[1], encoding="utf-8"):
        p = json.loads(l); n += 1
        h = p.get("descriptionHtml") or ""
        fb += "<h4>Produktdetails</h4>" in h
        w = material(h)
        if not w: continue
        mat += 1
        t = widerspruch(p["title"], w)
        if t: out.append((p["id"].split("/")[-1], p["handle"], p["title"], "+".join(sorted({k for k, _ in t})), w))
    print(f"aktiv {n} · mit Faktenblock {fb} · mit Material-Zeile {mat} · Widerspruch {len(out)}")
    print(collections.Counter(o[3] for o in out).most_common())
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", encoding="utf-8") as fh:
            fh.write("id\thandle\ttitel\ttitel_material\tfaktenblock_material\n")
            for o in sorted(out, key=lambda x: (x[3], x[2])): fh.write("\t".join(o) + "\n")


if __name__ == "__main__":
    main()
