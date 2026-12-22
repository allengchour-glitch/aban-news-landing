#!/usr/bin/env python3
"""Berichtigungen aus der Sichtung vom 22.12.2026 (inhalt.py). Ohne --scharf Trockenlauf. Nochmal starten = weiter.
  python3 korrektur.py titel|texte|klein|kat [--scharf]      Rückweg: python3 korrektur.py zurueck [--scharf]   (kat, klein, texte, titel)"""
import collections, json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../.."); sys.path[:0] = [H, R + "/automation"]
import beschreibung_ersetzen as b, neuimport_titel as nt
from seo_autopilot import gql
import inhalt as I
V = {int(k): v for k, v in json.load(open(H + "/nummern.json", encoding="utf-8")).items()}   # Nr → {id, titel, html, seo, options} vor der Änderung
S, a, t0 = "--scharf" in sys.argv, (sys.argv[1:] or [""])[0], time.time()
Q = 'query($i:ID!){product(id:$i){title tags category{id} metafields(first:80){nodes{namespace key type value}}}}'
def ruf(q, v, k):
    e = gql(q, v)[k]["userErrors"]
    if e: raise RuntimeError(str(e))
def setze(pid, kat, weg, dazu, felder=()):
    if kat: ruf('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}', {"p": {"id": pid, "category": kat}}, "productUpdate")
    if weg: ruf('mutation($i:ID!,$t:[String!]!){tagsRemove(id:$i,tags:$t){userErrors{message}}}', {"i": pid, "t": weg}, "tagsRemove")
    if dazu: ruf('mutation($i:ID!,$t:[String!]!){tagsAdd(id:$i,tags:$t){userErrors{message}}}', {"i": pid, "t": dazu}, "tagsAdd")
    if felder: ruf('mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{message}}}', {"m": [dict(ownerId=pid, namespace="mm-google-shopping", key=k, type=t, value=v) for k, t, v in felder]}, "metafieldsSet")
def sichere(name, z):
    with open(f"{H}/{name}", "a", encoding="utf-8") as f: f.write(json.dumps(z, ensure_ascii=False) + "\n"); f.flush(); os.fsync(f.fileno())
def lies(name): return [json.loads(l) for l in open(f"{H}/{name}", encoding="utf-8")] if os.path.exists(f"{H}/{name}") else []
if a == "titel":
    print(nt.schreiben(gql, [{"id": V[k]["id"], "alt": V[k]["titel"], "neu": v} for k, v in I.TITEL.items()], {}, ordner=H + "/titel", scharf=S, laufzeit=80))
elif a == "texte":
    z, d = [], {}
    for k, (neu, seo) in I.T.items():
        p = V[k]; frei = b.frei_von(p["html"])
        z.append({"id": p["id"], "frei_alt_sha": b.sha(frei), "frei_neu": neu, "seo_text": seo, "beleg": "alle Bilder angesehen, bisherige Angaben und Optionen"})
        d[p["id"]] = {"cj": {"text": b.sichtbar(frei) + " " + (p["seo"]["description"] or "") + " " + json.dumps(p["options"], ensure_ascii=False)}}
    print(b.schreiben(z, gql, d, {}, H + "/texte", S, laufzeit=80))
elif a == "klein":
    for k, regeln in I.K.items():
        pid = V[k]["id"]; p = gql(b.LESEN, {"i": pid})["product"]; neu = p["descriptionHtml"]; sn = seo = (p["seo"] or {}).get("description") or ""
        for x, y in regeln: neu, sn = neu.replace(x, y), sn.replace(x, y)
        if neu == p["descriptionHtml"] and sn == seo: continue
        print(k, p["title"], "SEO" if sn != seo else "", "|", b.sichtbar(b.frei_von(neu)))
        if S:
            sichere("sicherung_klein.jsonl", {"id": pid, "alt": p["descriptionHtml"], "neu": neu, "seo_alt": p["seo"], "seo_neu": sn if sn != seo else None})
            f = b.schreibe_shop(gql, pid, neu, {"title": (p["seo"] or {}).get("title") or "", "description": sn} if sn != seo else None)
            if f or b.norm_html(gql(b.LESEN, {"i": pid})["product"]["descriptionHtml"]) != b.norm_html(neu): sys.exit(f"FEHLER {k} {f}")
elif a == "kat":
    for k, (kat, weg, dazu) in I.KAT.items():
        pid = V[k]["id"]; p = gql(Q, {"i": pid})["product"]; altk = (p["category"] or {}).get("id"); kat = "gid://shopify/TaxonomyCategory/" + kat if kat else ""
        kat = kat if kat != altk else ""; w = [t for t in weg.split() if t in p["tags"]]; d = [t for t in dazu.split() if t not in p["tags"]]
        mf = {m["key"]: m for m in p["metafields"]["nodes"] if m["namespace"] == "mm-google-shopping"}
        g = [(x, mf[x]["type"], v) for x, v in I.GF.get(k, {}).items() if x in mf and mf[x]["value"] != v]
        if not (kat or w or d or g): continue
        print(k, p["title"], "|", kat.split("/")[-1], "| -", *w, "| +", *d, "|", *[x[2] for x in g])
        if S:
            sichere("sicherung_kat.jsonl", {"id": pid, "kat_alt": altk if kat else "", "weg": w, "dazu": d, "felder_alt": [(x, mf[x]["type"], mf[x]["value"]) for x, _, _ in g]}); setze(pid, kat, w, d, g); q = gql(Q, {"i": pid})["product"]
            assert (not kat or q["category"]["id"] == kat) and not set(w) & set(q["tags"]) and set(d) <= set(q["tags"]) and all(any(m["key"] == x and m["value"] == v for m in q["metafields"]["nodes"]) for x, _, v in g), k
elif a == "zurueck":
    z = collections.Counter()
    for s in reversed(lies("sicherung_kat.jsonl")):
        z["kat"] += 1
        if S: setze(s["id"], s["kat_alt"], s["dazu"], s["weg"], s["felder_alt"])
    for s in reversed(lies("sicherung_klein.jsonl")):
        if b.norm_html(gql(b.LESEN, {"i": s["id"]})["product"]["descriptionHtml"]) != b.norm_html(s["neu"]): z["klein übersprungen"] += 1; continue
        z["klein"] += 1
        if S: b.schreibe_shop(gql, s["id"], s["alt"], {k: s["seo_alt"].get(k) or "" for k in ("title", "description")} if s["seo_neu"] is not None else None)
    print(dict(z), b.zurueck(gql, H + "/texte", S), nt.zurueck(gql, H + "/titel", S))
else: print(__doc__)
