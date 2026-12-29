#!/usr/bin/env python3
"""groessen_text_wache.py — nennt der Text andere Grössen als die Auswahl? (29.12.2026)

ANLASS: «Es ist in der Grösse M erhältlich» stand unter Artikeln mit fünf bis dreizehn Grössen (gemessen 137), dazu Spannen wie «Grössen XS bis XL», obwohl es kein XS gibt.
Die Text-KI des Imports kennt nur einen Teil der Lieferantenliste, und spätere Ergänzungen der Auswahl ändern den Text nicht. Wer S oder 3XL sucht, geht wieder.
REGEL: Massgebend ist die Auswahl. Drei Formen werden berichtigt: «in der Grösse M erhältlich», «Grössen XS bis XL» und «Grössen S, M, L». Angefasst wird nur, wenn JEDER Wert der
Grössen-Auswahl eine reine Buchstaben- oder Zahlengrösse ist (gemischte Auswahl wie «S Hund» bleibt für die Handprüfung). Geschrieben wird mit texte_von_hand.py (frisch lesen,
Sicherung, Rücklesen, Textschloss).
   python3 automation/groessen_text_wache.py --selbsttest
   python3 automation/groessen_text_wache.py --export KATALOG.jsonl [--zeigen N]     # Trockenlauf über einen Voll-Export (id, title, descriptionHtml, options, seo)
   python3 automation/groessen_text_wache.py [--neu TAGE]                            # Artikel, die in den letzten TAGEN (3) angelegt wurden, live lesen
   SCHARF=1 …                                                                        # dasselbe, danach schreiben (Bericht dropship/_groessen_text.tsv)
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
BERICHT = os.path.join(os.path.dirname(HIER), "dropship", "_groessen_text.tsv")
L = r"(?:\s|\u00a0|\u202f|&nbsp;)"
SZ = r"(?:X{1,4}S|S|M|L|X{1,5}L|(?:[2-9]|10)XL|\d{2}(?![\d.,]*\s*(?:cm|mm|kg|g|%|€|CHF|Zoll|Stück|×|x\b)))"
VOR, NACH = r"(?<![A-Za-zÄÖÜäöü0-9/&.-])", r"(?![A-Za-zÄÖÜäöü0-9/])"
S1 = VOR + SZ + NACH
WOFUER = r"(?i:erhältlich|verfügbar|lieferbar|angeboten|vorhanden)"
STRICH = r"(?:-|–|‑|—)"
EINE_A = re.compile(rf"\bin{L}+(?:der|einer)(?:{L}+einzigen)?{L}+Grösse{L}+{S1}(?:{L}*\([^)<]{{0,40}}\))?(?!{L}*(?:bis|und|oder|sowie|,{L}*{SZ}{NACH}|/|{STRICH}{L}*{SZ}))(?=[^.<]{{0,60}}?\b{WOFUER})")
EINE_B = re.compile(rf"(\b{WOFUER}{L}+in{L}+)(?:der{L}+)?Grösse{L}+{S1}(?!{L}*(?:bis|und|oder|sowie|,{L}*{SZ}{NACH}|/|\(|{STRICH}{L}*{SZ}))")
SPANNE = re.compile(rf"\bGrössen?(:?)({L}+von)?{L}+({S1}){L}*(?:bis(?:{L}+zu)?|{STRICH}){L}*({S1})(?!{L}*(?:/|,{L}*{SZ}{NACH}|(?:und|oder|sowie|bis){L}+{SZ}{NACH}))")
LISTE = re.compile(rf"\bGrössen?(:?){L}+({S1}(?:{L}*(?:,|und|oder|sowie){L}*(?:und{L}+|oder{L}+)?{S1})+)(?!{L}*(?:/|\(|{STRICH}|(?:,|und|oder|sowie|bis){L}*{SZ}{NACH}))")
# Nennt der Satz Masse, ein Gewicht oder nur einen Teil der Grössen («26 bis 31 (Innenlänge …)», «bei Grösse M–XL», «weitere Grössen …», «46, 47 und 48 derzeit nicht verfügbar»), bleibt er stehen.
TEIL_VOR = re.compile(rf"(?:\bbei(?:{L}+de[nr])?|\bweitere[nr]?|\bab|\bausser|\bohne|\bzusätzlich|\bhalbe[nr]?){L}+$", re.I)
TEIL_NACH = re.compile(rf"^{L}*(?:\(|:|=|entsprechen|haben|messen|eignen)|^[^.<]{{0,45}}\b(?:nicht|kein|ausverkauft)", re.I)
RANG = {s: i for i, s in enumerate(["4XS", "3XS", "2XS", "XS", "S", "M", "L", "XL", "2XL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL", "9XL", "10XL"])}
GLEICH = {"XXS": "2XS", "XXXS": "3XS", "XXXXS": "4XS", "XXL": "2XL", "XXXL": "3XL", "XXXXL": "4XL", "XXXXXL": "5XL"}


def rang(wert):
    """→ Rang der Grösse oder None. «2XL» = «XXL»."""
    w = re.sub(r"\s+", "", str(wert)).upper()
    w = GLEICH.get(w, w)
    return RANG.get(w) if not w.isdigit() else (1000 + int(w) if 16 <= int(w) <= 70 else None)


def auswahl(optionen):
    """→ sortierte Liste [(Rang, Anzeigewert)] oder [] (keine reine Grössen-Auswahl)."""
    for o in optionen or []:
        if not re.fullmatch(r"\s*(?:(?:schuh|kleider)?gr(?:ö|oe)sse|size)\s*", o.get("name") or "", re.I):
            continue
        r = [(rang(v), str(v).strip()) for v in o.get("values") or []]
        if len(r) < 2 or any(x is None for x, _ in r) or len({x > 900 for x, _ in r}) > 1:
            return []
        return sorted(dict(r).items())
    return []


def worte(w):
    """«S bis 3XL», «S und M» oder «S, L und XL» — je nachdem, ob Grössen dazwischen fehlen."""
    r, n = [x for x, _ in w], [y for _, y in w]
    if len(n) == 2:
        return f"{n[0]} und {n[1]}"
    schritte = {b - a for a, b in zip(r, r[1:])}
    if len(schritte) == 1 and (schritte == {1} or r[0] > 900) or len(n) > 7:
        return f"{n[0]} bis {n[-1]}"
    return ", ".join(n[:-1]) + " und " + n[-1]


def berichtigen(text, w):
    """→ [[alt, neu], …] für jede Stelle, deren Grössen nicht zur Auswahl passen."""
    if not text or not w:
        return []
    ziel, menge, aus, gruppen = worte(w), {r for r, _ in w}, [], []
    teil = lambda m: TEIL_VOR.search(text[max(0, m.start() - 30):m.start()]) or TEIL_NACH.search(text[m.end():m.end() + 60])
    zahl = w[0][0] > 900
    passt = lambda s: rang(s) is not None and (rang(s) > 900) == zahl
    for m in EINE_A.finditer(text):
        if passt(re.search(S1, m.group(0)[m.group(0).index("Grösse") + 6:]).group(0)):
            aus.append([m.group(0), f"in den Grössen {ziel}"])
    for m in EINE_B.finditer(text):
        if passt(re.search(S1, m.group(0)[m.group(0).index("Grösse") + 6:]).group(0)):
            aus.append([m.group(0), f"{m.group(1)}den Grössen {ziel}"])
    for m in SPANNE.finditer(text):
        a, b = m.group(3), m.group(4)
        if teil(m) or not (passt(a) and passt(b)):
            continue
        gruppen.append({r for r in range(rang(a), rang(b) + 1)})
        if (rang(a), rang(b)) != (w[0][0], w[-1][0]):
            aus.append([m.group(0), f"Grössen{m.group(1)}{' von' if m.group(2) and ' bis ' in ziel else ''} {ziel}"])
    for m in LISTE.finditer(text):
        s = re.findall(S1, m.group(2))
        if teil(m) or not all(passt(x) for x in s):
            continue
        gruppen.append({rang(x) for x in s})
        if gruppen[-1] != menge:
            aus.append([m.group(0), f"Grössen{m.group(1)} {ziel}"])
    if any(not a & b for i, a in enumerate(gruppen) for b in gruppen[i + 1:]):
        return []                                               # «Grössen S, M: 1,5 cm breit · Grössen L, XL: 2 cm»: der Text beschreibt Gruppen, nicht das Angebot
    einzig = []
    for a, b in aus:                                            # dieselbe Stelle zweimal gefunden oder ineinander: die längere gewinnt
        if a != b and not any(a in x for x, _ in einzig):
            einzig = [z for z in einzig if z[0] not in a] + [[a, b]]
    return einzig


def zeile(p):
    """→ JSON-Zeile für texte_von_hand.py oder None. Mehrdeutige Stellen (zweimal im Text) werden mit Umgebung eindeutig gemacht."""
    w = auswahl(p.get("options"))
    if not w:
        return None
    t, z = p.get("descriptionHtml") or "", {"id": str(p["id"]).split("/")[-1]}
    paare = []
    for a, b in berichtigen(t, w):
        if t.count(a) != 1:                                     # so wenig Umgebung wie nötig, damit die Prüfung auf Floskeln nur die Stelle selbst sieht
            i = t.index(a); ende = t.find("<", i + len(a)); ende = ende if ende > 0 else len(t); anfang = t.rfind(">", 0, i) + 1
            for n in range(1, 61):
                lang = t[max(anfang, i - n):min(ende, i + len(a) + n)]
                if t.count(lang) == 1:
                    break
            else:
                continue
            a, b = lang, lang.replace(a, b, 1)
        paare.append([a, b])
    if paare:
        z["ersetzen"] = paare
    s = (p.get("seo") or {}).get("description") or ""
    neu = s
    for a, b in berichtigen(s, w):
        neu = neu.replace(a, b)
    if neu != s:
        from texte_von_hand import pruefe
        if len(neu) > 160 or pruefe({"seo_text": neu}):          # alter Suchtext mit Werbefloskel oder zu lang: schlichte neue Fassung statt Abbruch der ganzen Zeile
            neu = f"{re.sub(r'\s+[–-]\s+', ', ', p.get('title') or '')}, Grössen {worte(w)}. Lieferung 10–20 Werktage, 30 Tage Rückgabe."
        if len(neu) <= 160:
            z["seo_text"] = neu
    return z if len(z) > 1 else None


def neue(tage):
    from kaufwille_zeile import gql
    ab = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - tage * 86400)); a = None
    while True:
        d = gql("query($a:String,$q:String!){products(first:100,after:$a,query:$q){pageInfo{hasNextPage endCursor} nodes{id title descriptionHtml options{name values} seo{description}}}}",
                {"a": a, "q": f"created_at:>='{ab}' AND status:active"})["products"]
        yield from d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return
        a = d["pageInfo"]["endCursor"]


def live(ids):
    """Kandidaten aus einem Export frisch lesen: Text UND Auswahl können sich seither geändert haben."""
    from kaufwille_zeile import gql
    for i in range(0, len(ids), 40):
        d = gql("query($i:[ID!]!){nodes(ids:$i){... on Product{id title status descriptionHtml options{name values} seo{description}}}}", {"i": [f"gid://shopify/Product/{x}" for x in ids[i:i + 40]]})
        yield from (p for p in d["nodes"] if p and p.get("status") == "ACTIVE")


def selbsttest():
    n = [0]

    def ok(name, ist, soll):
        n[0] += 1
        if ist != soll:
            print(f"❌ {name}: {ist!r} statt {soll!r}"); sys.exit(1)
    O = lambda *w: [{"name": "Farbe", "values": ["Schwarz"]}, {"name": "Grösse", "values": list(w)}]
    T = lambda text, *w: (lambda x: [b for _, b in x])(berichtigen(text, auswahl(O(*w))))
    ok("eine Grösse", T("<p>Es ist in der Grösse M erhältlich und hat Taschen.</p>", "M", "L", "XL", "2XL"), ["in den Grössen M bis 2XL"])
    ok("eine Grösse, verfügbar weiter hinten", T("Das Hemd ist in der Grösse S sowohl für Damen verfügbar.", "S", "M"), ["in den Grössen S und M"])
    ok("erhältlich in Grösse 26", T("Erhältlich in Grösse 26.", "26", "27", "28", "29"), ["Erhältlich in den Grössen 26 bis 29"])
    ok("mit Klammer", T("ist in der Grösse XXS (chinesische Grösse L) verfügbar", "XXS", "XS", "S"), ["in den Grössen XXS bis S"])
    ok("Model trägt M bleibt", T("Das Model trägt Grösse M.", "S", "M", "L"), [])
    ok("Spanne falsch", T("in den Grössen XS bis XL.", "S", "M", "L", "XL"), ["Grössen S bis XL"])
    ok("Spanne mit Strich", T("Grössen XS–XL</li>", "S", "M", "L", "XL"), ["Grössen S bis XL"])
    ok("Spanne richtig bleibt", T("Grössen S–XL und Grössen S bis XL", "S", "M", "L", "XL"), [])
    ok("XXL = 2XL", T("Grössen S bis XXL", "S", "M", "L", "XL", "2XL"), [])
    ok("Reihenfolge der Auswahl egal", T("Grössen M bis XXXL", "L", "XL", "2XL", "3XL", "M"), [])
    ok("von … bis", T("Grössen von S bis L.", "S", "M", "L", "XL"), ["Grössen von S bis XL"])
    ok("von … bis, nur zwei", T("Grössen von S bis L.", "S", "M"), ["Grössen S und M"])
    ok("Liste falsch", T("in den Grössen M, L, XL, 2XL und 3XL erhältlich", "S", "M", "L", "XL", "2XL", "3XL"), ["Grössen S bis 3XL"])
    ok("Liste richtig bleibt", T("in den Grössen S, M und L erhältlich", "S", "M", "L"), [])
    ok("Lücke in der Auswahl", T("Grössen S, M, L, XL", "S", "L", "XL"), ["Grössen S, L und XL"])
    ok("Doppelpunkt bleibt", T("Grössen: S, M, L, XL", "S", "M", "L"), ["Grössen: S bis L"])
    ok("gemischte Auswahl bleibt", T("Grössen S und M", "S", "M", "S Hund", "M Hund"), [])
    ok("Masse in cm bleiben", T("in der Grösse 45 × 45 cm erhältlich", "30", "45"), [])
    ok("Masse in cm bleiben 2", T("in der Grösse 38 cm erhältlich", "36", "38"), [])
    ok("Klammer hinter der Liste bleibt", T("Grössen L (45 kg), XL (54 kg)", "M", "L", "XL"), [])
    ok("Masse je Grösse bleiben", T("Grössen 26 bis 31 (Innenlänge 16 cm)", "26", "27", "28", "38"), [])
    ok("bei Grösse bleibt", T("Breite 2,5 cm bei Grösse M–XL", "XS", "S", "M", "L", "XL"), [])
    ok("nicht verfügbar bleibt", T("wobei die Grössen 46, 47 und 48 derzeit nicht verfügbar sind", "44", "45"), [])
    ok("zwei Gruppen bleiben", T("<li>Grössen S, M breit</li><li>Grössen L, XL schmal</li>", "S", "M", "L", "XL"), [])
    ok("weitere Grössen bleiben", T("weitere Grössen von S bis 2XL", "S", "M", "L", "XL", "2XL", "3XL"), [])
    ok("Paargrössen bleiben", T("Grössen S/M und L/XL", "S", "M", "L", "XL"), [])
    ok("Zahlen gegen Buchstaben bleiben", T("Grössen 36 bis 42", "S", "M", "L"), [])
    ok("Schuhe", T("Grössen 36 bis 42", "36", "37", "38", "39", "40"), ["Grössen 36 bis 40"])
    ok("gerade Kleidergrössen", T("Grössen 34, 36, 38", "34", "36", "38", "40"), ["Grössen 34 bis 40"])
    ok("ohne Auswahl nichts", berichtigen("in der Grösse M erhältlich", auswahl([{"name": "Farbe", "values": ["Rot", "Blau"]}])), [])
    ok("nur eine Grösse: kein Fall", auswahl(O("M")), [])
    ok("Leerzeichen des Imports", T("in den Grössen\u202fXS\u202fbis\u202fXL", "S", "M", "L", "XL"), ["Grössen S bis XL"])
    z = zeile({"id": "gid://shopify/Product/7", "options": O("S", "M", "L"), "descriptionHtml": "<p>Er ist in der Grösse S erhältlich.</p>", "seo": {"description": "Pulli in Grössen S bis XL."}})
    ok("Zeile", z, {"id": "7", "ersetzen": [["in der Grösse S", "in den Grössen S bis L"]], "seo_text": "Pulli in Grössen S bis L."})
    z = zeile({"id": "8", "options": O("S", "M", "L"), "descriptionHtml": "<p>Weste, Grössen S bis XL.</p><li>Grössen S bis XL</li>", "seo": {}})
    ok("zweimal dieselbe Stelle", z["ersetzen"][0], [" Grössen S bis XL.", " Grössen S bis L."])
    z = zeile({"id": "8", "title": "Boots für Herren – Winter", "options": O("39", "40", "41"), "descriptionHtml": "", "seo": {"description": "Die perfekte Wahl in den Grössen 39 bis 44."}})
    ok("Floskel im alten Suchtext → schlichte Fassung", z, {"id": "8", "seo_text": "Boots für Herren, Winter, Grössen 39 bis 41. Lieferung 10–20 Werktage, 30 Tage Rückgabe."})
    ok("richtiger Artikel → keine Zeile", zeile({"id": "9", "options": O("S", "M", "L"), "descriptionHtml": "<p>Grössen S bis L.</p>", "seo": {}}), None)
    print(f"Selbsttest: {n[0]} von {n[0]} bestanden")


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    ex, zeigen = arg("--export", ""), int(arg("--zeigen", "12"))
    quelle = (json.loads(z) for z in open(ex, encoding="utf-8")) if ex else neue(float(arg("--neu", "3")))
    if ex and os.environ.get("SCHARF") == "1":
        quelle = live([z["id"] for z in map(zeile, (p for p in quelle if "options" in p)) if z])
    zeilen, n = [], 0
    for p in quelle:
        if "options" not in p:
            continue
        n += 1; z = zeile(p)
        if z:
            zeilen.append((z, p["title"]))
    print(f"{n} Artikel gelesen, {len(zeilen)} mit falscher Grössenangabe ({sum(len(z.get('ersetzen') or []) for z, _ in zeilen)} Textstellen, {sum('seo_text' in z for z, _ in zeilen)} Suchtexte)")
    schritt = max(1, len(zeilen) // max(1, zeigen))
    for z, t in zeilen[::schritt][:zeigen]:
        print(" ", z["id"], t[:48], "|", " ; ".join(f"«{a}» → «{b}»" for a, b in z.get("ersetzen") or []), "| SEO:" + z["seo_text"][:90] if "seo_text" in z else "")
    if arg("--aus", ""):
        open(arg("--aus", ""), "w", encoding="utf-8").writelines(json.dumps(z, ensure_ascii=False) + "\n" for z, _ in zeilen)
    if os.environ.get("SCHARF") == "1" and zeilen:
        import fcntl
        import texte_von_hand as tvh
        from kaufwille_zeile import gql
        with open("/tmp/lock_produkttext.lock", "w") as s:
            fcntl.flock(s, fcntl.LOCK_EX)
            tvh.gleichzeitig([z for z, _ in zeilen], gql, True, int(os.environ.get("WORKER", "3")))
        with open(BERICHT, "a", encoding="utf-8") as f:
            f.writelines(f"{time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())}\t{z['id']}\t{len(z.get('ersetzen') or [])}\t{'seo' if 'seo_text' in z else ''}\t{t}\n" for z, t in zeilen)
    print("FERTIG")


if __name__ == "__main__":
    main()
