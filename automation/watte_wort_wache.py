#!/usr/bin/env python3
"""watte_wort_wache.py — «PP-Baumwolle» ist Kunstfaser-Watte und heisst auch so (29.12.2026).

BEFUND: 402 Artikel (Kissen, Plüschtiere, Hundebetten, Halskrausen) nannten ihre Füllung «PP-Baumwolle» oder «PP Cotton». Das ist die Handelsbezeichnung für Polypropylen-
oder Polyesterwatte (PP棉); wer es liest, erwartet Baumwolle. Die Text-KI hat den Lieferantennamen wörtlich übersetzt.
REGEL: steht an EINER Stelle, automation/lib/fuellung.mjs (kunstfaserStellen). Der Import wendet sie auf jeden neuen Text an, dieser Lauf auf den Bestand; texte_von_hand.py lehnt das Wort ab.
DAZU SEIT 30.12.2026: «Sohle aus Rindersehnen» (牛筋底, «beef tendon sole») ist eine Gummisohle; gleiche Regel, gleicher Lauf (94 Schuhe).
DAZU SEIT 31.12.2026: wörtlich übersetzte Modewörter («Lotusblatt-Saum» = Rüschen, «Laternenärmel» = Ballonärmel, «Gold-Samt» = Samt, «Lotuswurzelrosa» = Altrosa, «Ein-Wort-Schnalle» = Riemenschnalle …).
NUR MELDEN: «Perlbaumwolle», «Pearl/Space Cotton» — je nach Ware Schaumstoff (Tasche), Kunstfaser (Kissen) oder Piqué (Poloshirt), das entscheidet ein Mensch.
    python3 automation/watte_wort_wache.py --selbsttest
    python3 automation/watte_wort_wache.py [--neu TAGE]                 # Probelauf über neue Artikel (Vorgabe 3 Tage)
    python3 automation/watte_wort_wache.py --export KATALOG.jsonl [--zeigen N] [--aus DATEI]
    SCHARF=1 WORKER=3 python3 automation/watte_wort_wache.py …          # schreiben (Kandidaten werden vorher live gelesen), zurück: texte_von_hand.py --zurueck ID
"""
import json
import os
import re
import subprocess
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
BERICHT = os.path.join(os.path.dirname(HIER), "dropship", "_watte_wort.tsv")
NODE = "/opt/node22/bin/node"
HAND = re.compile(r"(?<![A-Za-zÄÖÜäöü])(?:(?:Perl|Kristall)baumwoll\w*|(?:Pearl|Space)[\s\u00a0\u202f\u2010-\u2013-]*Cotton|Rindersehnenleder)", re.I)
VIELLEICHT = re.compile(r"PP[\s\u00a0\u202f\u2010-\u2013-]*(?:baumwoll|cotton)|(?:rinder|kuh|ochsen)[\s-]?sehne|beef[\s-]tendon|sehnen-?(?:sohle|material)"
                        r"|lotus(?!rosa|blüt)|laternen[\u2010-\u2013-]?ärmel|puppen[\u2010-\u2013-]?kragen|gold[\u2010-\u2013-]?(?:samt|velours)|fischschwanz|(?:ein|1)[\u2010-\u2013 -]wort[\u2010-\u2013 -]"
                        r"|(?:sieben|neun|fünf|[579])[\u2010-\u2013 -]?punkte?[\u2010-\u2013 -]?(?:ärmel|hose|länge|lang|stil)|neuntel|fleisch(?:rosa|farb)|xingx|leder[\u2010-\u2013 -]?(?:rosa|pink|rot)(?![a-zäöü])|hautrot|lila[ -]kaschmir", re.I)   # 30.12.2026: «Sohle aus Rindersehnen» = Gummisohle
JS = """import {kunstfaserStellen as s} from '%s/lib/fuellung.mjs'; let r=''; for await (const x of process.stdin) r+=x;
const {texte,pp}=JSON.parse(r); process.stdout.write(JSON.stringify(texte.map((t,i)=>s(t,{pp:pp[i]}))));""" % HIER


def stellen(texte, pp=None):
    """[[[Stelle, alt, neu], …] je Text] — ein Node-Lauf für alle; die Stelle zählt in UTF-16-Einheiten und wird hier auf Python-Zeichen umgerechnet."""
    r = subprocess.run([NODE, "--input-type=module", "-e", JS], input=json.dumps({"texte": texte, "pp": pp or [False] * len(texte)}), capture_output=True, text=True, timeout=120)
    if r.returncode:
        raise RuntimeError(r.stderr[-400:])
    aus = []
    for t, S in zip(texte, json.loads(r.stdout)):
        b = t.encode("utf-16-le")
        aus.append([[len(b[:2 * i].decode("utf-16-le")), a, n] for i, a, n in S])
    return aus


def setze(t, S):
    for i, a, n in reversed(S):
        t = t[:i] + n + t[i + len(a):]
    return t


def paare(t, S):
    """→ [[alt, neu], …], jedes alt genau einmal im Text: so wenig Umgebung wie nötig, höchstens der eigene Textabschnitt; überlappende Umgebungen werden zusammengelegt."""
    fenster = []
    for i, a, n in S:
        lo = t.rfind(">", 0, i) + 1; hi = t.find("<", i + len(a)); hi = hi if hi >= 0 else len(t); v, e = i, i + len(a); k = 0
        while t.count(t[v:e]) != 1 and (v > lo or e < hi):
            k += 1; v, e = max(lo, i - k), min(hi, i + len(a) + k)
        while t.count(t[v:e]) != 1 and (v > 0 or e < len(t)):          # derselbe Satz steht zweimal: über die Marke hinaus
            v, e = max(0, v - 1), min(len(t), e + 1)
        if fenster and v < fenster[-1][1]:
            fenster[-1][1] = max(e, fenster[-1][1]); fenster[-1][2].append([i, a, n])
        else:
            fenster.append([v, e, [[i, a, n]]])
    return [[t[v:e], setze(t[v:e], [[i - v, a, n] for i, a, n in X])] for v, e, X in fenster]


def schlicht(titel):
    return f"{re.sub(r'\s+[–—-]\s+', ', ', titel)}. Lieferung 10–20 Werktage, 30 Tage Rückgabe."


def zeile(p, S):
    """S = Stellen für [Text, Titel, Suchtext, Suchtitel] → Zeile für texte_von_hand.py oder None"""
    from texte_von_hand import pruefe
    z = {"id": str(p["id"]).split("/")[-1]}; titel = p.get("title") or ""; seo = p.get("seo") or {}
    if S[0]: z["ersetzen"] = paare(p["descriptionHtml"], S[0])
    if S[1]: z["titel"] = titel = setze(titel, S[1])
    if S[2]:
        s = setze(seo["description"], S[2])
        z["seo_text"] = s if len(s) <= 160 and not pruefe({"seo_text": s}) else schlicht(titel)
    if S[3]: z["seo_titel"] = re.sub(r"(?:\s*[|–-]\s*LuxeStyle(?:\s*CH)?)+\s*$", "", setze(seo["title"], S[3]))
    return z if len(z) > 1 else None


FELDER = "id title status descriptionHtml seo{title description}"


def neue(tage):
    from kaufwille_zeile import gql
    ab = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - tage * 86400)); a = None
    while True:
        d = gql("query($a:String,$q:String!){products(first:100,after:$a,query:$q){pageInfo{hasNextPage endCursor} nodes{%s}}}" % FELDER, {"a": a, "q": f"created_at:>='{ab}' AND status:active"})["products"]
        yield from d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return
        a = d["pageInfo"]["endCursor"]


def live(ids):
    from kaufwille_zeile import gql
    for i in range(0, len(ids), 40):
        yield from (p for p in gql("query($i:[ID!]!){nodes(ids:$i){... on Product{%s}}}" % FELDER, {"i": [f"gid://shopify/Product/{x}" for x in ids[i:i + 40]]})["nodes"] if p and p["status"] == "ACTIVE")


def alles(p):
    s = p.get("seo") or {}
    return [p.get("descriptionHtml") or "", p.get("title") or "", s.get("description") or "", s.get("title") or ""]


def zeilen(P):
    P = [p for p in P if VIELLEICHT.search(" ".join(alles(p)))]
    if not P:
        return []
    T = [t for p in P for t in alles(p)]; S = stellen(T, [bool(VIELLEICHT.search(" ".join(alles(p)))) for p in P for _ in range(4)])
    return [(z, p) for k, p in enumerate(P) if (z := zeile(p, S[4 * k:4 * k + 4]))]


def selbsttest():
    n = [0]

    def ok(name, ist, soll):
        n[0] += 1
        if ist != soll:
            print(f"❌ {name}: {ist!r} statt {soll!r}"); sys.exit(1)
    P = lambda i, t="", titel="Kissen", s="", st="": {"id": f"gid://shopify/Product/{i}", "title": titel, "descriptionHtml": t, "seo": {"title": st, "description": s}}
    Z = lambda p: (lambda x: x[0][0] if x else None)(zeilen([p]))
    ok("eine Stelle", Z(P(1, "<p>Mit PP-Baumwolle gefüllt.</p>")), {"id": "1", "ersetzen": [["PP-Baumwolle", "Kunstfaserwatte"]]})
    t = "<p>Füllung aus PP-Baumwolle.</p><li>Weiche PP-Baumwolle</li><li>Füllung aus PP-Baumwolle</li>"
    z = Z(P(2, t)); x = t
    for a, b in z["ersetzen"]:
        ok("alt steht genau einmal", x.count(a), 1); x = x.replace(a, b)
    ok("dreimal dasselbe Wort", x, t.replace("PP-Baumwolle", "Kunstfaserwatte"))
    t = "<li>PP-Baumwolle</li><li>PP-Baumwolle</li>"; x = t
    for a, b in Z(P(3, t))["ersetzen"]:
        ok("alt genau einmal, gleiche Punkte", x.count(a), 1); x = x.replace(a, b)
    ok("gleiche Punkte nebeneinander", x, t.replace("PP-Baumwolle", "Kunstfaserwatte"))
    t = "<p>😀 PP-Baumwolle, 😀 PP-Baumwolle</p>"; x = t
    for a, b in Z(P(4, t))["ersetzen"]:
        x = x.replace(a, b)
    ok("Emoji davor verschiebt nichts", x, t.replace("PP-Baumwolle", "Kunstfaserwatte"))
    ok("Nachbarwort im selben Artikel, anderes Feld", Z(P(5, "<p>Weiche Baumwollfüllung.</p>", s="Kissen mit PP-Baumwolle."))["ersetzen"], [["Baumwollfüllung", "Kunstfaserfüllung"]])
    ok("Suchtext", Z(P(6, s="Kissen mit PP-Baumwolle, 45 cm."))["seo_text"], "Kissen mit Kunstfaserwatte, 45 cm.")
    ok("Suchtext mit Floskel → schlicht", Z(P(7, titel="Sofakissen – blau", s="Hochwertig: PP-Baumwolle."))["seo_text"], "Sofakissen, blau. Lieferung 10–20 Werktage, 30 Tage Rückgabe.")
    ok("Titel", Z(P(8, titel="PP Baumwoll-Kissen für Hotels"))["titel"], "Kunstfaserkissen für Hotels")
    ok("Suchtitel ohne Shop-Zusatz", Z(P(9, st="Kissen PP-Baumwolle | LuxeStyle CH"))["seo_titel"], "Kissen Kunstfaserwatte")
    ok("echte Baumwolle", Z(P(10, "<p>Bezug aus Baumwolle, weiche Baumwollfüllung.</p>")), None)
    ok("Gummisohle", Z(P(11, "<p>Sohle aus Rindersehnen.</p>", titel="Sandalen"))["ersetzen"], [["Rindersehnen", "Gummi"]])
    ok("zum Lesen", bool(HAND.search("aus Perlbaumwolle")) and bool(HAND.search("Space‑Cotton")) and not HAND.search("Baumwolle"), True)
    ok("Handtexte lehnen das Wort ab", ["PP-Baumwolle" in x for x in __import__("texte_von_hand").pruefe({"seo_text": "Kissen mit PP Cotton"})], [True])
    print(f"Selbsttest: {n[0]} von {n[0]} bestanden")


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    ex, zeigen = arg("--export", ""), int(arg("--zeigen", "12")); scharf = os.environ.get("SCHARF") == "1"
    P = [p for p in (json.loads(z) for z in open(ex, encoding="utf-8")) if "descriptionHtml" in p] if ex else list(neue(float(arg("--neu", "3"))))
    n = len(P); lesen = [p for p in P if HAND.search(" ".join(alles(p)))]; Z = zeilen(P)
    if ex and scharf and Z:
        Z = zeilen(list(live([z["id"] for z, _ in Z])))
    print(f"{n} Artikel gelesen, {len(Z)} mit «PP-Baumwolle» oder «Rindersehne» ({sum(len(z.get('ersetzen') or []) for z, _ in Z)} Textstellen, {sum('seo_text' in z for z, _ in Z)} Suchtexte, {sum('titel' in z for z, _ in Z)} Titel)"
          + (f" · ⚠️ {len(lesen)} mit «Perlbaumwolle»/«Space Cotton»/«Rindersehnenleder» von Hand: {', '.join(str(p['id']).split('/')[-1] for p in lesen[:8])}" if lesen else ""))
    for z, p in Z[::max(1, len(Z) // max(1, zeigen))][:zeigen]:
        print(" ", z["id"], p["title"][:44], "|", " ; ".join(f"«{a}» → «{b}»" for a, b in z.get("ersetzen") or [])[:300], "| SEO: " + z["seo_text"] if "seo_text" in z else "", "| TITEL: " + z["titel"] if "titel" in z else "")
    if arg("--aus", ""):
        open(arg("--aus", ""), "w", encoding="utf-8").writelines(json.dumps(z, ensure_ascii=False) + "\n" for z, _ in Z)
    if scharf and Z:
        import fcntl
        import texte_von_hand as tvh
        from kaufwille_zeile import gql
        with open("/tmp/lock_produkttext.lock", "w") as s:
            fcntl.flock(s, fcntl.LOCK_EX)
            tvh.gleichzeitig([z for z, _ in Z], gql, True, int(os.environ.get("WORKER", "3")))
        with open(BERICHT, "a", encoding="utf-8") as f:
            f.writelines(f"{time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())}\t{z['id']}\t{len(z.get('ersetzen') or [])}\t{' '.join(k for k in ('titel', 'seo_text', 'seo_titel') if k in z)}\t{p['title']}\n" for z, p in Z)
    print("FERTIG")


if __name__ == "__main__":
    main()
