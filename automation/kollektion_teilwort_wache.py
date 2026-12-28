#!/usr/bin/env python3
"""kollektion_teilwort_wache.py — Kategorie-Regeln, deren Titelwort in fremder Ware steckt (28.12.2026).

ANLASS: «Sonnenbrillen Damen» zeigte auf der ersten Seite nur Broschen, Nägel und Sandalen (Regel «schmetterling»), «Speicher & Datenträger» Hundeleinen
(«ssd» in «stossdämpfend»). «Titel enthält» ist bei Shopify ein wörtlicher Teilstring; gemerkt hat es bis heute nur, wer zufällig hinsah.

PRÜFT alle ODER-Kategorien am Katalog-Export (alle aktiven Produkte), je Titelregel drei Zeichen:
  AUSREISSER  die Regel bringt ≥ 4 Artikel allein ein (≥ 8 % der Kategorie), und mehr als die Hälfte hat eine Warengruppe, die sonst nicht vorne liegt
  MITTEN      ≥ 3 Treffer (≥ 15 %), bei denen das Wort mitten in einem anderen steckt («Abschminkpads», «stossdämpfend»)
  ZUSAMMEN    eine Zusammensetzung mit ≥ 5 Artikeln, von denen ≥ 70 % fremde Warengruppen haben («Katzenohren» in «Katzenwelt»)
Gesichtete Fälle stehen in dropship/_kollektion_teilwort_gesichtet.json; gemeldet wird nur NEUES (Exit 1).
    python3 automation/kollektion_teilwort_wache.py              # prüfen (liest nur), Bericht dropship/KOLLEKTION-TEILWORT.md
    python3 automation/kollektion_teilwort_wache.py --gesichtet  # die heutigen Fälle als angesehen eintragen
    python3 automation/kollektion_teilwort_wache.py --selbsttest
Berichtigen: Regel enger fassen wie in kollektion_regeln_2812.py (Sicherung, Rücklesen).
"""
import collections
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
EXPORT = os.environ.get("EXPORT", "/tmp/versprechen_export.jsonl")
LEDGER = os.path.join(REPO, "dropship", "_kollektion_teilwort_gesichtet.json")
BERICHT = os.path.join(REPO, "dropship", "KOLLEKTION-TEILWORT.md")
BU = "a-zäöüß"
BEUGUNG = r"(?:e|n|en|er|ern|s|es|se|sen|chen)?"


def tagform(t):
    return re.sub(r"[\s_-]+", "-", t.strip().lower())


class Katalog:
    def __init__(self, produkte):
        """produkte = [(titel, warengruppe, tags)]"""
        self.p = produkte
        self.t = [p[0].lower() for p in produkte]
        self.memo = {}
        self.tag, self.typ = collections.defaultdict(set), collections.defaultdict(set)
        for i, p in enumerate(produkte):
            self.typ[(p[1] or "").lower()].add(i)
            for x in p[2]:
                self.tag[tagform(x)].add(i)

    def titel(self, w):
        w = w.lower()
        if w not in self.memo:
            self.memo[w] = {i for i, t in enumerate(self.t) if w in t}
        return self.memo[w]

    def regel(self, r):
        if r["relation"] not in ("CONTAINS", "EQUALS"):
            return set()
        if r["column"] == "TITLE":
            return self.titel(r["condition"])
        if r["column"] == "TAG":
            return self.tag.get(tagform(r["condition"]), set())
        if r["column"] == "TYPE":
            return self.typ.get(r["condition"].lower(), set())
        return set()


def pruefe(kat, handle, regeln):
    """→ [(art, handle, wort, zusatz, anzahl, beispiele)] für EINE ODER-Kategorie."""
    S = [(r, kat.regel(r)) for r in regeln]
    alle = set().union(*[s for _, s in S]) if S else set()
    aus = []
    if len(alle) < 8:
        return aus
    gruppe = lambda s: collections.Counter(kat.p[i][1] for i in s)
    top4 = {t for t, _ in gruppe(alle).most_common(4)}
    bsp = lambda l: [kat.p[i][0][:44] for i in sorted(l)[:4]]
    for r, s in S:
        if r["column"] != "TITLE" or not s:
            continue
        w = r["condition"].lower()
        rest = set().union(*[x for q, x in S if q is not r]) if len(S) > 1 else set()
        nur = s - rest
        if len(rest) >= 3 and len(nur) >= 4 and len(nur) / len(alle) > 0.08:
            top3 = {t for t, _ in gruppe(rest).most_common(3)}
            f = [i for i in nur if kat.p[i][1] not in top3]
            if len(f) / len(nur) > 0.5:
                aus.append(("AUSREISSER", handle, w, "", len(f), bsp(f)))
        e = re.escape(w)
        mitten = re.compile(rf"[{BU}]{e}(?!{BEUGUNG}(?![{BU}]))[{BU}]{{2,}}")
        sauber = re.compile(rf"(?<![{BU}]){e}|{e}{BEUGUNG}(?![{BU}])")
        m = [i for i in s if mitten.search(kat.t[i]) and not sauber.search(kat.t[i])]
        if len(m) >= 3 and len(m) / len(s) >= 0.15:
            aus.append(("MITTEN", handle, w, "", len(m), bsp(m)))
        tok = collections.defaultdict(set)
        for i in s:
            for x in re.findall(rf"[{BU}0-9]*{e}[{BU}0-9]*", kat.t[i]):
                tok[x].add(i)
        for x, l in tok.items():
            if x == w or len(l) < 5:
                continue
            f = [i for i in l if kat.p[i][1] not in top4]
            if len(f) / len(l) >= 0.7:
                aus.append(("ZUSAMMEN", handle, w, x, len(f), bsp(f)))
    return aus


def schluessel(b):
    return "|".join(b[:4])


def selbsttest():
    P = ([(f"Sonnenbrille Modell {i}", "Accessoires", ["sonnenbrille"]) for i in range(20)]
         + [(f"Brosche Schmetterling {i}", "Schmuck", []) for i in range(15)]
         + [(f"SSD-Gehäuse {i}", "Elektronik", []) for i in range(10)] + [(f"Hundeleine stossdämpfend {i}", "Haustierbedarf", []) for i in range(4)]
         + [(f"Katzenbett {i}", "Haustierbedarf", []) for i in range(30)] + [(f"Kopfhörer mit Katzenohren {i}", "Elektronik", []) for i in range(6)]
         + [(f"Katzenspielzeug {i}", t, []) for i, t in enumerate(["Haustierbedarf", "Wohnen & Deko", "Taschen", "Damenmode"] * 8)]
         + [(f"Leder-Stiefel {i}", "Damenschuhe", []) for i in range(9)] + [(f"Stiefelette {i}", "Damenschuhe", []) for i in range(9)])
    k = Katalog(P)
    T = lambda *w: [{"column": "TITLE", "relation": "CONTAINS", "condition": x} for x in w]
    F = [("fremde Regel", pruefe(k, "brillen", T("sonnenbrille", "schmetterling")), {"AUSREISSER"}),
         ("nur Brillen", pruefe(k, "brillen", T("sonnenbrille")), set()),
         ("mitten im Wort", pruefe(k, "speicher", T("ssd")), {"MITTEN"}),
         ("enger gefasst", pruefe(k, "speicher", T("ssd-gehäuse")), set()),
         ("Zusammensetzung", pruefe(k, "katzen", T("katzen")), {"ZUSAMMEN"}),
         ("Beugung zählt nicht", pruefe(k, "stiefel", T("stiefel")), set()),
         ("Tag-Regel mitgezählt", pruefe(k, "brillen", T("schmetterling") + [{"column": "TAG", "relation": "EQUALS", "condition": "Sonnenbrille"}]), {"AUSREISSER"}),
         ("zu klein", pruefe(k, "klein", T("schmetterling 1", "modell 1")[:1]), set())]
    fehler = [f"{n}: {sorted({x[0] for x in b})} statt {sorted(s)}" for n, b, s in F if {x[0] for x in b} != s]
    print(f"KOLLEKTION-TEILWORT Selbsttest: {len(F) - len(fehler)}/{len(F)}")
    for x in fehler:
        print("  FAIL", x)
    return not fehler


def main():
    if not os.path.exists(EXPORT) or time.time() - os.path.getmtime(EXPORT) > 5 * 86400:
        print("KOLLEKTION-TEILWORT: unklar (Katalog-Export fehlt oder ist älter als 5 Tage)")
        return 0
    from kaufwille_zeile import gql
    P = []
    for l in open(EXPORT, encoding="utf-8"):
        p = json.loads(l)
        if p.get("title") and "descriptionHtml" in p:
            P.append((p["title"], p.get("productType") or "", p.get("tags") or []))
    kat, c, K = Katalog(P), None, []
    while True:
        d = gql('query($c:String){collections(first:100,after:$c,query:"collection_type:smart"){pageInfo{hasNextPage endCursor} nodes{handle title ruleSet{appliedDisjunctively rules{column relation condition}}}}}', {"c": c})["collections"]
        K += d["nodes"]
        c = d["pageInfo"]["endCursor"]
        if not d["pageInfo"]["hasNextPage"]:
            break
    B, name = [], {}
    for k in K:
        rs = k["ruleSet"]
        if rs and rs["appliedDisjunctively"] and not re.search(r"-alt-\d{8}$", k["handle"]):
            name[k["handle"]] = k["title"]
            B += pruefe(kat, k["handle"], rs["rules"])
    alt = json.load(open(LEDGER, encoding="utf-8")) if os.path.exists(LEDGER) else {}
    if "--gesichtet" in sys.argv:
        for b in B:
            alt.setdefault(schluessel(b), {"seit": time.strftime("%Y-%m-%d", time.gmtime()), "anzahl": b[4]})
        json.dump(alt, open(LEDGER, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
        print(f"KOLLEKTION-TEILWORT: {len(B)} Fälle als gesichtet eingetragen")
        return 0
    # neu = noch nie gesichtet ODER seit der Sichtung auf mehr als das Doppelte (und um mindestens 10) gewachsen
    neu = [b for b in B if schluessel(b) not in alt or b[4] > max(2 * alt[schluessel(b)]["anzahl"], alt[schluessel(b)]["anzahl"] + 10)]
    with open(BERICHT, "w", encoding="utf-8") as f:
        f.write(f"# Kategorie-Regeln, die fremde Ware hereinziehen ({time.strftime('%d.%m.%Y %H:%M', time.gmtime())} UTC)\n\n{len(K)} Regel-Kategorien geprüft, {len(B)} Auffälligkeiten, davon {len(neu)} neu.\n\n")
        for b in sorted(neu, key=lambda b: -b[4]):
            f.write(f"- **{name[b[1]]}** ({b[1]}): Regel «{b[2]}»{' → ' + b[3] if b[3] else ''}, {b[0]}, {b[4]} Artikel, z. B. {', '.join(b[5])}\n")
    if neu:
        w = max(neu, key=lambda b: b[4])
        print(f"KOLLEKTION-TEILWORT: ⚠️ {len(neu)} neue Regel(n) ziehen fremde Ware herein, z. B. «{name[w[1]]}» über «{w[2]}» ({w[4]} Artikel) → dropship/KOLLEKTION-TEILWORT.md")
        return 1
    print(f"KOLLEKTION-TEILWORT: ok ({len(K)} Kategorien, {len(B)} gesichtete Fälle)")
    return 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(0 if selbsttest() else 1)
    sys.exit(main())
