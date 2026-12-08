#!/usr/bin/env python3
"""e_hauptmenue_regeln.py — Prüfung E (08.12.2026), NUR LESEN: (8) Regeln, Sortierung, Titel aller 758 Hauptmenü-Kollektionen jetzt (direkt gelesen, nicht über die Suchliste)
gegen den Stand von Auftrag A (a_hauptmenue.json, 04:13 UTC). Einziger erlaubter Unterschied: der Hub. Schreibt e_belege/e8b_hauptmenue_regeln.json."""
import json, os, sys, time
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "automation"))
from shop_gql import gql
vor = json.load(open(os.path.join(HIER, "a_hauptmenue.json")))["kollektionen"]
hs = sorted(vor)
jetzt = {}
for i in range(0, len(hs), 25):
    chunk = hs[i:i + 25]
    q = "query(" + ",".join("$h%d:String!" % j for j in range(len(chunk))) + "){" + " ".join(
        "c%d: collectionByIdentifier(identifier:{handle:$h%d}){ handle title sortOrder updatedAt ruleSet{ appliedDisjunctively rules{ column relation condition } } }" % (j, j) for j in range(len(chunk))) + "}"
    d = gql(q, {"h%d" % j: h for j, h in enumerate(chunk)})["data"]
    for j, h in enumerate(chunk): jetzt[h] = d["c%d" % j]
norm = lambda disj, rules: (bool(disj), sorted((r["column"], r["relation"], str(r["condition"]).lower()) for r in rules or []))
abw = {"fehlt_jetzt": [], "regeln": [], "titel": [], "sort_gewechselt": [], "direkt_updatedAt_ab_0542": []}
for h in hs:
    c, v = jetzt.get(h), vor[h]
    if not c: abw["fehlt_jetzt"].append(h); continue
    rs = c.get("ruleSet")
    if (norm(rs["appliedDisjunctively"], rs["rules"]) if rs else None) != (norm(v.get("angewandt_oder"), v.get("regeln")) if v.get("smart") else None):
        abw["regeln"].append(h)
    if (c["title"] or "").strip() != (v.get("titel") or "").strip(): abw["titel"].append((h, v.get("titel"), c["title"]))
    if v.get("sortOrder") and c["sortOrder"] != v["sortOrder"]: abw["sort_gewechselt"].append((h, v["sortOrder"], c["sortOrder"]))
    if c["updatedAt"] >= "2026-12-08T05:42:00Z": abw["direkt_updatedAt_ab_0542"].append((h, c["updatedAt"]))
erg = {"gelesen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "kollektionen_vorher_0413": len(vor), "jetzt_gelesen": len([1 for c in jetzt.values() if c]),
       "felder_in_a_hauptmenue": sorted(next(iter(vor.values())).keys()), "abweichungen": abw}
json.dump(erg, open(os.path.join(HIER, "e_belege", "e8b_hauptmenue_regeln.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: (v if k != "abweichungen" else {a: (len(b), b[:12]) for a, b in v.items()}) for k, v in erg.items()}, ensure_ascii=False, indent=1))
