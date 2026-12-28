#!/usr/bin/env python3
"""kategorie_suche.py — welche Artikel tragen ein Wort im Titel, und fehlen sie in einer Kategorie? (28.12.2026, nur lesen)

    python3 automation/kategorie_suche.py EXPORT.jsonl KATEGORIEN.json HANDLE WORT [WORT ..] [MEHR=20]
        je Wort: Zahl der Artikel, Warengruppen, wie viele davon schon in der Kategorie stehen, Beispiele der FEHLENDEN
    python3 automation/kategorie_suche.py EXPORT.jsonl KATEGORIEN.json HANDLE --drin [MEHR=40]
        Zufallsprobe der Artikel, die heute drin sind, nach Warengruppe (um falsche Ware zu sehen)
    python3 automation/kategorie_suche.py EXPORT.jsonl KATEGORIEN.json HANDLE --gruppe "Küche & Bar" [MEHR=60]
        Zufallsprobe der Artikel dieser Warengruppe, die in der Kategorie FEHLEN"""
import collections
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from titel_kategorien import drin                                                        # noqa: E402


def main():
    A = [a for a in sys.argv[1:] if not a.startswith("MEHR=")]; mehr = next((int(a[5:]) for a in sys.argv if a.startswith("MEHR=")), None)
    if len(A) < 4: print(__doc__); return 2
    P = [json.loads(l) for l in open(A[0], encoding="utf-8")]
    K = {k["handle"]: k for k in json.load(open(A[1], encoding="utf-8"))}; k = K[A[2]]; r = k["ruleSet"]
    print(f"{k['handle']} «{k['title']}» {'ODER' if r['appliedDisjunctively'] else 'UND'}:", ", ".join(f"{x['column']} {x['relation']} {x['condition']}" for x in r["rules"]))
    zufall = random.Random(7)
    if A[3] == "--drin":
        D = [p for p in P if drin(p, r)]; G = collections.defaultdict(list)
        for p in D: G[p["productType"]].append(p["title"])
        n = mehr or 40; print(len(D), "aktive Artikel")
        for g, T in sorted(G.items(), key=lambda x: -len(x[1])):
            print(f"  [{g}] {len(T)}: " + " · ".join(t[:60] for t in zufall.sample(T, min(len(T), max(3, round(n * len(T) / len(D)))))))
        return 0
    if A[3] == "--gruppe":
        D = [p["title"] for p in P if p["productType"] == A[4] and not drin(p, r)]
        print(f"[{A[4]}] {len(D)} fehlen: " + " · ".join(t[:60] for t in zufall.sample(D, min(len(D), mehr or 60)))); return 0
    for w in A[3:]:
        T = [p for p in P if w.lower() in p["title"].lower()]; F = [p for p in T if not drin(p, r)]
        print(f"«{w}» {len(T)} Artikel, {len(F)} fehlen {dict(collections.Counter(p['productType'] for p in F).most_common(6))}")
        for p in zufall.sample(F, min(len(F), mehr or 12)): print(f"     [{p['productType']}] {p['title'][:90]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
