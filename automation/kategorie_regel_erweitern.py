#!/usr/bin/env python3
"""kategorie_regel_erweitern.py — Regeln automatischer Kategorien erweitern oder ersetzen, mit Vorschau am ganzen Sortiment (28.12.2026).

ANLASS: «Hunde-Zubehör» hörte nur auf sechs Wörter und zeigte 856 von 2'461 Hundeartikeln, «Bademode» kannte «Badekleid» und «Tankini» nicht. Mit jedem besseren Titel fiel mehr Ware heraus.
Eine Zeile JSON je Kategorie: {"handle", "grund", "dazu": [["TITLE","CONTAINS","Badekleid"], ["TYPE","EQUALS","…"]], "weg"?: [[..]], "ersetzen"?: {"und": true, "regeln": [[..], [..]]}}
    python3 automation/kategorie_regel_erweitern.py DATEI.jsonl EXPORT.jsonl            # Vorschau: vorher → nachher, Beispiele der neuen Artikel je Regel
    SCHARF=1 python3 automation/kategorie_regel_erweitern.py DATEI.jsonl                # schreiben (Sicherung dropship/_kategorie_regeln_sicherung.jsonl, Rücklesen)
    python3 automation/kategorie_regel_erweitern.py --zurueck HANDLE                    # letzte Sicherung
    python3 automation/kategorie_regel_erweitern.py --selbsttest"""
import collections
import json
import os
import random
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from titel_kategorien import drin                                                        # noqa: E402

SICHER = os.path.join(os.path.dirname(HIER), "dropship", "_kategorie_regeln_sicherung.jsonl")
FRAGE = "query($h:String!){collectionByHandle(handle:$h){id handle title productsCount{count} ruleSet{appliedDisjunctively rules{column relation condition}}}}"
R = lambda x: {"column": x[0], "relation": x[1], "condition": x[2]}
S = lambda r: (r["column"], r["relation"], r["condition"].lower())


def neue_regeln(alt, z):
    """→ (neues ruleSet, Grund). Grund gesetzt = nicht schreiben."""
    if not alt:
        return None, "keine automatische Kategorie"
    if z.get("ersetzen"):
        L = [R(x) for x in z["ersetzen"]["regeln"]]
        return ({"appliedDisjunctively": not z["ersetzen"].get("und"), "rules": L}, "") if L else (None, "leere Regel")
    hat = {S(r) for r in alt["rules"]}; weg = {S(R(x)) for x in z.get("weg") or []}
    L = [r for r in alt["rules"] if S(r) not in weg] + [r for r in map(R, z.get("dazu") or []) if S(r) not in hat]
    if z.get("dazu") and not alt["appliedDisjunctively"]:
        return None, "UND-Kategorie: eine weitere Regel würde sie enger machen → «ersetzen» nehmen"
    if not L or len(L) > 60:
        return None, f"{len(L)} Regeln (Shopify erlaubt höchstens 60)"
    return {"appliedDisjunctively": alt["appliedDisjunctively"], "rules": L}, ""


def gleich(a, b):
    return a["appliedDisjunctively"] == b["appliedDisjunctively"] and sorted(map(S, a["rules"])) == sorted(map(S, b["rules"]))


def schreiben(gql, k, regeln, warte=time.sleep):
    e = gql("mutation($i:CollectionInput!){collectionUpdate(input:$i){job{id done} userErrors{message}}}", {"i": {"id": k["id"], "ruleSet": regeln}})["collectionUpdate"]["userErrors"]
    q = gql(FRAGE, {"h": k["handle"]})["collectionByHandle"]
    return not e and gleich(q["ruleSet"], regeln), e


def lauf(zeilen, gql, P, scharf, sicher, melde=print):
    n = collections.Counter()
    for z in zeilen:
        k = gql(FRAGE, {"h": z["handle"]})["collectionByHandle"]
        neu, grund = neue_regeln((k or {}).get("ruleSet"), z)
        if grund:
            n["halt"] += 1; melde(f"  ⚠️ {z['handle']}: {grund}"); continue
        if gleich(k["ruleSet"], neu):
            n["schon"] += 1; continue
        text = f"  {z['handle']} «{k['title']}»"
        if P:
            A = {i for i, p in P.items() if drin(p, k["ruleSet"])}; B = {i for i, p in P.items() if drin(p, neu)}
            melde(f"{text}: {len(A)} → {len(B)} (+{len(B - A)}, −{len(A - B)}) {dict(collections.Counter(P[i]['productType'] for i in B - A).most_common(5))}")
            if len(B) > 5000: melde("     ⚠️ über 5000 Artikel: Shopify blendet die Filter aus")
            for r in neu["rules"]:
                T = [P[i]["title"][:46] for i in sorted(B - A) if drin(P[i], {"appliedDisjunctively": True, "rules": [r]})]
                if T: melde(f"     {r['condition']} {len(T)}: " + " · ".join(random.Random(4).sample(T, min(5, len(T)))))
            for i in sorted(A - B)[:5]: melde(f"     − {P[i]['title'][:60]}")
        if not scharf:
            n["offen"] += 1; continue
        sicher({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "id": k["id"], "handle": k["handle"], "grund": z.get("grund", ""), "vorher": k["ruleSet"], "anzahl": k["productsCount"]["count"]})
        ok, e = schreiben(gql, k, neu)
        n["geschrieben" if ok else "Fehler"] += 1; melde(f"{text}: " + ("geschrieben" if ok else f"⚠️ {e or 'Rücklesen weicht ab'}"))
    return dict(n)


def selbsttest():
    f, zahl = [], 0

    def gl(name, a, b):
        nonlocal zahl
        zahl += 1
        if a != b: f.append((name, a, b))
    alt = {"appliedDisjunctively": True, "rules": [R(("TITLE", "CONTAINS", "Bikini"))]}
    gl("dazu, ohne Doppel", [r["condition"] for r in neue_regeln(alt, {"dazu": [["TITLE", "CONTAINS", "bikini"], ["TITLE", "CONTAINS", "Tankini"]]})[0]["rules"]], ["Bikini", "Tankini"])
    gl("weg", [r["condition"] for r in neue_regeln(alt, {"dazu": [["TITLE", "CONTAINS", "Tankini"]], "weg": [["TITLE", "CONTAINS", "Bikini"]]})[0]["rules"]], ["Tankini"])
    gl("UND-Kategorie hält an", bool(neue_regeln({**alt, "appliedDisjunctively": False}, {"dazu": [["TITLE", "CONTAINS", "x"]]})[1]), True)
    gl("ersetzen mit UND", neue_regeln(alt, {"ersetzen": {"und": True, "regeln": [["TITLE", "CONTAINS", "Hund"], ["TYPE", "EQUALS", "Haustierbedarf"]]}})[0]["appliedDisjunctively"], False)
    gl("von Hand gefüllte Kategorie", bool(neue_regeln(None, {"dazu": [["TITLE", "CONTAINS", "x"]]})[1]), True)
    gl("nie leer", bool(neue_regeln(alt, {"weg": [["TITLE", "CONTAINS", "Bikini"]]})[1]), True)
    K = {"id": "1", "handle": "bad", "title": "Bad", "productsCount": {"count": 1}, "ruleSet": alt}; log = []

    def gql(q, v):
        if "collectionUpdate" in q:
            log.append(v); K["ruleSet"] = v["i"]["ruleSet"]; return {"collectionUpdate": {"userErrors": []}}
        return {"collectionByHandle": json.loads(json.dumps(K))}
    Z = [{"handle": "bad", "dazu": [["TITLE", "CONTAINS", "Tankini"]]}]; still = lambda *a: None; G = []
    P = {"1": {"title": "Tankini", "tags": [], "productType": "Damenmode", "vendor": ""}}
    gl("Vorschau schreibt nicht", (lauf(Z, gql, P, False, G.append, still), log, G), ({"offen": 1}, [], []))
    gl("scharf mit Sicherung", (lauf(Z, gql, None, True, G.append, still), len(log), G[0]["vorher"]), ({"geschrieben": 1}, 1, alt))
    gl("zweiter Lauf", (lauf(Z, gql, None, True, G.append, still), len(log)), ({"schon": 1}, 1))
    gl("Rücklesen fängt Abweichung", schreiben(lambda q, v: {"collectionUpdate": {"userErrors": []}} if "collectionUpdate" in q else {"collectionByHandle": {**K, "ruleSet": alt}}, K, {"appliedDisjunctively": True, "rules": [R(("TITLE", "CONTAINS", "y"))]})[0], False)
    print("KATEGORIE-REGEL Selbsttest:", f"{len(f)} FEHLER {f}" if f else f"{zahl}/{zahl} grün")
    return 1 if f else 0


def main():
    A = sys.argv[1:]
    if "--selbsttest" in A: return selbsttest()
    if not A: print(__doc__); return 2
    from kaufwille_zeile import gql

    def sicher(z):
        with open(SICHER, "a", encoding="utf-8") as fh: fh.write(json.dumps(z, ensure_ascii=False) + "\n")
    if A[0] == "--zurueck":
        z = [json.loads(l) for l in open(SICHER, encoding="utf-8") if json.loads(l)["handle"] == A[1]][-1]
        print(schreiben(gql, z, z["vorher"])); return 0
    P = None
    if len(A) > 1:
        P = {}
        for l in open(A[1], encoding="utf-8"):
            p = json.loads(l)
            if "title" in p: P[p["id"].split("/")[-1]] = {k: p.get(k) for k in ("title", "tags", "productType", "vendor")}
    n = lauf([json.loads(l) for l in open(A[0], encoding="utf-8") if l.strip()], gql, P, os.environ.get("SCHARF") == "1", sicher)
    print("KATEGORIE-REGEL:", ", ".join(f"{v} {k}" for k, v in n.items()) or "nichts")
    return 1 if n.get("Fehler") else 0


if __name__ == "__main__":
    sys.exit(main())
