#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_veraltet_0312.py — veraltete französische Produktübersetzungen aus dem heutigen deutschen Text neu erzeugen (03.12.2026, Landeseiten-QA Befund b1a-3).

BEFUND: die FR-Karte «Mini-projecteur 1080p YG300» nannte «1080p», die deutsche Karte seit der Textprüfung nicht mehr. Shopify markiert eine Übersetzung als `outdated`, sobald der deutsche Text sich ändert,
liefert sie aber weiter aus. GEMESSEN 03.12.: 153 Produkte haben eine französische Übersetzung, 89 davon sind (mindestens in einem Feld) veraltet — also Aussagen, die Deutsch längst zurückgenommen hat.
`fr_uebersetzen.py` überspringt Handles, die in seinem Ledger stehen (am 01.12. übersetzt) — darum hier ein eigenes Ledger `dropship/_fr_uebersetzung_2026-12-03.jsonl`
(Rückweg: `python3 automation/fr_veraltet_0312.py --zurueck`).

  python3 automation/fr_veraltet_0312.py --liste                 # welche Handles (aus der Messung scan.py / frisch gelesen), nur anzeigen
  python3 automation/fr_veraltet_0312.py [--live] [--max N] [handle …]   # ohne Handles: alle veralteten, die noch nicht im neuen Ledger stehen
Nur Übersetzer, Prüfungen und Schreibweg von fr_uebersetzen.py (Groq gratis, Sie-Form, Prüfung vor dem Schreiben, POD/Kostüme nie).
"""
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
import fr_uebersetzen as f  # noqa: E402

f.LEDGER = os.path.join(REPO, "dropship", "_fr_uebersetzung_2026-12-03.jsonl")


def veraltete_handles():
    from kaufwille_zeile import gql
    q = '''query($a:String){translatableResources(resourceType:PRODUCT,first:100,after:$a){nodes{resourceId translations(locale:"fr"){key outdated}} pageInfo{hasNextPage endCursor}}}'''
    ids, cur = [], None
    while True:
        d = gql(q, {"a": cur})["translatableResources"]
        ids += [x["resourceId"] for x in d["nodes"] if any(t["outdated"] for t in x["translations"])]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    out = []
    for i in range(0, len(ids), 50):
        r = gql("query($ids:[ID!]!){nodes(ids:$ids){... on Product{id handle status}}}", {"ids": ids[i:i + 50]})["nodes"]
        out += [(n["handle"], n["status"]) for n in r if n]
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--liste" in a:
        v = veraltete_handles()
        print(len(v), "Produkte mit veralteter Übersetzung;", sum(1 for h, s in v if s == "ACTIVE"), "aktiv")
        for h, s in v:
            print(" ", s[:3], h)
        sys.exit(0)
    handles = [x for x in a if not x.startswith("--") and not x.isdigit()]
    if not handles and "--zurueck" not in a and "--selbsttest" not in a:
        handles = [h for h, s in veraltete_handles() if s == "ACTIVE"]
        print(len(handles), "aktive Produkte mit veralteter Übersetzung")
        a = [x for x in a if x.startswith("--") or x.isdigit()] + handles
    sys.argv = [sys.argv[0]] + a
    sys.exit(f.main())
