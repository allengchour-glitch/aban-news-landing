#!/usr/bin/env python3
"""Berichtigungen des Prüfers (inhalt.py). Ohne --scharf Trockenlauf, nochmal starten = weiter.
  python3 korrektur.py titel|texte|wort|kat [--scharf]   Rückweg: python3 korrektur.py zurueck [--scharf]  (kat, wort, texte, titel)"""
import json, os, sys, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../.."); sys.path[:0] = [H, R + "/automation"]
import beschreibung_ersetzen as b, neuimport_titel as nt
from seo_autopilot import gql
import inhalt as I
V = {p["id"][-7:]: p for p in json.load(open(H + "/vorher.json", encoding="utf-8"))}    # Stand vor der Änderung
S, a = "--scharf" in sys.argv, (sys.argv[1:] or [""])[0]; W = H + "/sicherung_wort.jsonl"
K = H + "/sicherung_kat.jsonl"
Q = 'query($i:ID!){product(id:$i){title tags category{id} metafields(first:80,namespace:"mm-google-shopping"){nodes{key type value}}}}'
def ruf(q, v, k):
    e = gql(q, v)[k]["userErrors"]
    if e: raise RuntimeError(str(e))
def setze(pid, kat, weg, dazu, feld):
    if kat: ruf('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}', {"p": {"id": pid, "category": kat}}, "productUpdate")
    if weg: ruf('mutation($i:ID!,$t:[String!]!){tagsRemove(id:$i,tags:$t){userErrors{message}}}', {"i": pid, "t": weg}, "tagsRemove")
    if dazu: ruf('mutation($i:ID!,$t:[String!]!){tagsAdd(id:$i,tags:$t){userErrors{message}}}', {"i": pid, "t": dazu}, "tagsAdd")
    if feld: ruf('mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{message}}}', {"m": [dict(ownerId=pid, namespace="mm-google-shopping", **feld)]}, "metafieldsSet")
def lies_kat(): return [json.loads(z) for z in open(K, encoding="utf-8")] if os.path.exists(K) else []
def lies(): return [json.loads(z) for z in open(W, encoding="utf-8")] if os.path.exists(W) else []
if a == "titel":
    print(nt.schreiben(gql, [{"id": V[k]["id"], "alt": V[k]["title"], "neu": t} for k, t in I.TITEL.items()], {}, ordner=H + "/titel", scharf=S, laufzeit=80, leise="-v" not in sys.argv and S))
elif a == "texte":
    z, d = [], {}
    for k, (neu, seo) in I.TEXT.items():
        p = V[k]; frei = b.frei_von(p["descriptionHtml"])
        z.append({"id": p["id"], "frei_alt_sha": b.sha(frei), "frei_neu": neu, "seo_text": seo, "beleg": "Bilder angesehen, bisherige Angaben und Optionen"})
        d[p["id"]] = {"cj": {"text": b.sichtbar(frei) + " " + (p["seo"]["description"] or "") + " " + json.dumps(p["options"], ensure_ascii=False) + " " + I.BELEG.get(k, "")}}
    # texte/ wurde am 22.12. 11:46–11:48 UTC bei 48 Produkten versehentlich zurückgenommen; diese 48 stehen seither in texte2/
    t2 = {l.split("\t")[1] for l in open(H + "/texte/ledger.tsv", encoding="utf-8") if "\tzurueck\t" in l}
    for o, w in (("/texte", False), ("/texte2", True)):
        os.makedirs(H + o, exist_ok=True); print(b.schreiben([x for x in z if (x["id"] in t2) == w], gql, d, {}, H + o, S, laufzeit=70))
elif a == "wort":
    n = 0
    for k, regeln in I.WORT.items():
        if not regeln or any(s["id"] == V[k]["id"] for s in lies()): continue
        p = gql(b.LESEN, {"i": V[k]["id"]})["product"]; neu = p["descriptionHtml"]
        fehlt = [x for x, _ in regeln if x not in neu]
        if fehlt: print("⛔ nicht gefunden", k, fehlt); continue
        for x, y in regeln: neu = neu.replace(x, y)
        n += 1
        if S:
            with open(W, "a", encoding="utf-8") as f: f.write(json.dumps({"id": p["id"], "alt": p["descriptionHtml"], "neu": neu}, ensure_ascii=False) + "\n"); f.flush(); os.fsync(f.fileno())
            e = b.schreibe_shop(gql, p["id"], neu, None) or b.ruecklesen(gql, p["id"], p, neu, None)[0]
            if e: sys.exit(f"FEHLER {k} {e}")
    print("wort", n, "scharf" if S else "trocken")
elif a == "kat":
    G = {p["id"][-7:]: p["id"] for p in json.load(open(H + "/vorher.json", encoding="utf-8"))}; G["7415431"] = "gid://shopify/Product/16822547415431"
    for k, (kat, goo, weg, dazu) in I.KAT.items():
        p = gql(Q, {"i": G[k]})["product"]; altk = (p["category"] or {}).get("id") or ""; kat = "gid://shopify/TaxonomyCategory/" + kat if kat else ""
        kat = kat if kat != altk else ""; w = [t for t in weg.split() if t in p["tags"]]; d = [t for t in dazu.split() if t not in p["tags"]]
        mf = next((m for m in p["metafields"]["nodes"] if m["key"] == "google_product_category"), None); f = dict(mf, value=goo) if goo and mf and mf["value"] != goo else None
        if not (kat or w or d or f): continue
        print(k, p["title"][:45], "|", kat.split("/")[-1], "| -", *w, "| +", *d, "|", f and goo)
        if S:
            with open(K, "a", encoding="utf-8") as fh: fh.write(json.dumps({"id": G[k], "kat_alt": altk if kat else "", "weg": w, "dazu": d, "feld_alt": mf if f else None}, ensure_ascii=False) + "\n"); fh.flush(); os.fsync(fh.fileno())
            setze(G[k], kat, w, d, f); q = gql(Q, {"i": G[k]})["product"]
            assert (not kat or q["category"]["id"] == kat) and not set(w) & set(q["tags"]) and set(d) <= set(q["tags"]) and (not f or f in q["metafields"]["nodes"]), k
elif a == "zurueck":
    n = 0
    for s in reversed(lies_kat()):
        print("kat", s["id"])
        if S: setze(s["id"], s["kat_alt"], s["dazu"], s["weg"], s["feld_alt"])
    for s in reversed(lies()):
        if b.norm_html(gql(b.LESEN, {"i": s["id"]})["product"]["descriptionHtml"]) != b.norm_html(s["neu"]): print("übersprungen", s["id"]); continue
        n += 1
        if S: b.schreibe_shop(gql, s["id"], s["alt"], None)
    print("wort", n, b.zurueck(gql, H + "/texte2", S), b.zurueck(gql, H + "/texte", S), nt.zurueck(gql, H + "/titel", S))
else: print(__doc__)
