#!/usr/bin/env python3
"""titel_kategorien.py — in welche automatischen Kategorien fällt ein Artikel durch einen neuen Titel hinein oder heraus? (28.12.2026, nur lesen)

ANLASS: 178 Kategorien füllen sich über Wörter im Titel. Nach einer Titelwelle fehlt ein Artikel plötzlich in «Schals» (richtig, er ist ein Cape) oder in «Badezimmer» (falsch, nur das Wort fiel weg).
    python3 automation/titel_kategorien.py EXPORT.jsonl TEXTE.jsonl [AUS.json]
        EXPORT = Bulk-Export VOR der Welle (id, title, tags, productType, vendor), TEXTE = Zeilen mit id und titel
        AUS.json: je Kategorie die Artikel, die hinein- und herausfallen, und ein Tag, mit dem ein Artikel wieder hineinkäme
    python3 automation/titel_kategorien.py --selbsttest"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def trifft(p, r):
    """True/False, None wenn die Regel mit diesen Daten nicht prüfbar ist (Preis, Bestand, Gewicht)."""
    v = {"TITLE": [p["title"]], "TAG": p.get("tags") or [], "TYPE": [p.get("productType") or ""], "VENDOR": [p.get("vendor") or ""]}.get(r["column"])
    if v is None:
        return None
    v, x = [a.lower() for a in v], r["condition"].lower()
    return {"EQUALS": any(a == x for a in v), "NOT_EQUALS": all(a != x for a in v), "CONTAINS": any(x in a for a in v), "NOT_CONTAINS": all(x not in a for a in v),
            "STARTS_WITH": any(a.startswith(x) for a in v), "ENDS_WITH": any(a.endswith(x) for a in v)}.get(r["relation"])


def drin(p, regeln):
    e = [trifft(p, r) for r in regeln["rules"]]
    if regeln["appliedDisjunctively"]:
        return True if True in e else None if None in e else False
    return False if False in e else None if None in e else True


def vergleich(P, neu, K):
    """→ {handle: {"titel", "rein": [ids], "raus": [ids], "tag": Tag, der allein genügt oder None}}"""
    R = {}
    for k in K:
        s = k.get("ruleSet")
        if not s or not any(r["column"] == "TITLE" for r in s["rules"]):
            continue
        rein, raus = [], []
        for i, t in neu.items():
            if i not in P or P[i]["title"] == t:
                continue
            a, b = drin(P[i], s), drin({**P[i], "title": t}, s)
            if a != b:
                (rein if b else raus).append(i)
        if rein or raus:
            tag = next((r["condition"] for r in s["rules"] if r["column"] == "TAG" and r["relation"] == "EQUALS"), None) if s["appliedDisjunctively"] else None
            R[k["handle"]] = {"titel": k["title"], "anzahl": k.get("productsCount", {}).get("count"), "tag": tag, "rein": rein, "raus": raus, "worte": [r["condition"] for r in s["rules"] if r["column"] == "TITLE" and not r["relation"].startswith("NOT")]}
    return R


def kategorien(gql):
    K, c = [], None
    while True:
        d = gql("query($c:String){collections(first:120,after:$c){pageInfo{hasNextPage endCursor} nodes{id handle title productsCount{count} ruleSet{appliedDisjunctively rules{column relation condition}}}}}", {"c": c})["collections"]
        K += d["nodes"]; c = d["pageInfo"]["endCursor"]
        if not d["pageInfo"]["hasNextPage"]:
            return K


def selbsttest():
    f = []
    r = lambda c, x, rel="CONTAINS": {"column": c, "relation": rel, "condition": x}
    P = {"1": {"title": "Schal Rot", "tags": ["neu"], "productType": "Accessoires", "vendor": "L"}, "2": {"title": "Schal Blau", "tags": ["schals"], "productType": "Accessoires", "vendor": "L"}, "3": {"title": "Hut", "tags": [], "productType": "", "vendor": ""}}
    N = {"1": "Cape Rot", "2": "Cape Blau", "3": "Mütze", "9": "x"}
    K = [{"handle": "schals", "title": "Schals", "ruleSet": {"appliedDisjunctively": True, "rules": [r("TITLE", "Schal"), r("TAG", "schals", "EQUALS")]}},
         {"handle": "capes", "title": "Capes", "ruleSet": {"appliedDisjunctively": False, "rules": [r("TITLE", "cape"), r("TYPE", "Accessoires", "EQUALS")]}},
         {"handle": "ohne-schal", "title": "O", "ruleSet": {"appliedDisjunctively": False, "rules": [r("TITLE", "Schal", "NOT_CONTAINS"), r("VARIANT_PRICE", "10", "GREATER_THAN")]}},
         {"handle": "tag", "title": "T", "ruleSet": {"appliedDisjunctively": True, "rules": [r("TAG", "neu", "EQUALS")]}}, {"handle": "hand", "title": "H", "ruleSet": None}]
    R = vergleich(P, N, K)
    for name, a, s in (("Schal raus, Tag hält", (R["schals"]["raus"], R["schals"]["tag"]), (["1"], "schals")), ("Cape rein", R["capes"]["rein"], ["1", "2"]), ("UND-Kategorie ohne Tag-Vorschlag", R["capes"]["tag"], None),
                       ("Preisregel unklar zählt als hinein", R["ohne-schal"]["raus"] + R["ohne-schal"]["rein"], ["1", "2"]), ("ohne Titelregel unberührt", "tag" in R or "hand" in R, False)):
        if a != s:
            f.append((name, a, s))
    print("TITEL-KATEGORIEN Selbsttest:", f"{len(f)} FEHLER {f}" if f else "5/5 grün")
    return 1 if f else 0


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    if len(sys.argv) < 3:
        print(__doc__); return 2
    from kaufwille_zeile import gql
    neu = {str(z["id"]).split("/")[-1]: z["titel"] for z in map(json.loads, open(sys.argv[2], encoding="utf-8")) if z.get("titel")}
    P = {}
    for l in open(sys.argv[1], encoding="utf-8"):
        p = json.loads(l)
        if "title" in p and p["id"].split("/")[-1] in neu:
            P[p["id"].split("/")[-1]] = {k: p.get(k) for k in ("title", "tags", "productType", "vendor")}
    R = vergleich(P, neu, kategorien(gql))
    if len(sys.argv) > 3:
        json.dump({"alt": {i: p["title"] for i, p in P.items()}, "neu": neu, "kategorien": R}, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for h, k in sorted(R.items(), key=lambda x: -len(x[1]["raus"])):
        print(f"{h:44} raus {len(k['raus']):3} · rein {len(k['rein']):3} · Tag {k['tag'] or '-':28} · Wörter {', '.join(k['worte'])[:90]}")
    c = collections.Counter(i for k in R.values() for i in k["raus"])
    print(f"TITEL-KATEGORIEN: {len(P)} neue Titel · {len(R)} Kategorien berührt · {sum(len(k['raus']) for k in R.values())} Abgänge bei {len(c)} Artikeln · {sum(len(k['rein']) for k in R.values())} Zugänge")
    return 0


if __name__ == "__main__":
    sys.exit(main())
