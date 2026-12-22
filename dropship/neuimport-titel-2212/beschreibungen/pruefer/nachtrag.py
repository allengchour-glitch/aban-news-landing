#!/usr/bin/env python3
"""Nachtrag des Prüfers zu den 200 Neuimport-Titeln (22.12.2026). Ohne --scharf Trockenlauf.
  python3 nachtrag.py titel|titel2|texte|klein|kat [--scharf]     Rückweg: python3 nachtrag.py zurueck [--scharf]  (Reihenfolge kat, klein, texte, titel)"""
import collections, json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../../.."); sys.path[:0] = [H, R + "/automation"]
import beschreibung_ersetzen as b, neuimport_titel as nt
from seo_autopilot import gql
import inhalt as I
REST = json.load(open(H + "/ids_rest.json")); HAUPT = json.load(open(H + "/../ids.json")); S = "--scharf" in sys.argv
g = lambda k: "gid://shopify/Product/" + (str(HAUPT[int(k[1:])]) if k[0] == "p" else REST[k])
Q = 'query($i:ID!){product(id:$i){title status tags category{id} metafields(first:80){nodes{namespace key type value}}}}'
def ruf(q, v, k):
    e = gql(q, v)[k]["userErrors"]
    if e: raise RuntimeError(str(e))
def setze(pid, kat, weg, dazu, felder, loesch=()):
    if kat: ruf('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}', {"p": {"id": pid, "category": kat}}, "productUpdate")
    if weg: ruf('mutation($i:ID!,$t:[String!]!){tagsRemove(id:$i,tags:$t){userErrors{message}}}', {"i": pid, "t": weg}, "tagsRemove")
    if dazu: ruf('mutation($i:ID!,$t:[String!]!){tagsAdd(id:$i,tags:$t){userErrors{message}}}', {"i": pid, "t": dazu}, "tagsAdd")
    if felder: ruf('mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{message}}}', {"m": [dict(ownerId=pid, namespace=I.MM, key=k, type=t, value=v) for k, t, v in felder]}, "metafieldsSet")
    if loesch: ruf('mutation($m:[MetafieldIdentifierInput!]!){metafieldsDelete(metafields:$m){userErrors{message}}}', {"m": [dict(ownerId=pid, namespace=I.MM, key=k) for k in loesch]}, "metafieldsDelete")
def sichere(name, z):
    with open(f"{H}/{name}", "a") as f: f.write(json.dumps(z, ensure_ascii=False) + "\n"); f.flush(); os.fsync(f.fileno())
START = {json.loads(l)["id"]: json.loads(l) for l in open(H + "/stand_vorher.jsonl")}
a = sys.argv[1]
if a == "titel":
    print(nt.schreiben(gql, [{"id": g(k), "alt": START[g(k)]["title"], "neu": v} for k, v in I.TITEL.items()], {}, ordner=H + "/titel", scharf=S, laufzeit=85))
elif a == "titel2":
    print(nt.schreiben(gql, [{"id": g(k), "alt": I.TITEL[k], "neu": v} for k, v in I.TITEL2.items()], {}, ordner=H + "/titel2", scharf=S, laufzeit=85))
elif a == "texte":
    z, d = [], {}
    for k, (neu, seo) in I.T.items():
        p = START[g(k)]; frei = b.frei_von(p["descriptionHtml"])
        z.append({"id": g(k), "frei_alt_sha": b.sha(frei), "frei_neu": neu, "seo_text": seo, "beleg": "alle Bilder angesehen, bisherige Angaben und Optionen"})
        d[g(k)] = {"cj": {"text": b.sichtbar(frei) + " " + (p["seo"]["description"] or "") + " " + json.dumps(p["options"], ensure_ascii=False) + (" Bambus-Motiv" if k == "p19" else "")}}
    print(b.schreiben(z, gql, d, {}, H, S, laufzeit=85))
elif a == "klein":
    for k, regeln in I.K.items():
        p = gql(b.LESEN, {"i": g(k)})["product"]; neu = p["descriptionHtml"]; alt = neu; seo = (p["seo"] or {}).get("description") or ""; sn = seo
        for x, y in regeln:
            if x not in neu:
                if not y or y not in neu: print("FEHLT", k, x)
            neu, sn = neu.replace(x, y), sn.replace(x, y)
        if neu == alt and sn == seo: continue
        print(k, p["title"][:50], "SEO" if sn != seo else "")
        if S:
            sichere("sicherung_klein.jsonl", {"id": g(k), "alt": alt, "neu": neu, "seo_alt": p["seo"], "seo_neu": sn if sn != seo else None})
            f = b.schreibe_shop(gql, g(k), neu, {"title": (p["seo"] or {}).get("title") or "", "description": sn} if sn != seo else None)
            if f or b.norm_html(gql(b.LESEN, {"i": g(k)})["product"]["descriptionHtml"]) != b.norm_html(neu): sys.exit(f"FEHLER {k} {f}")
elif a == "kat":
    n = 0; t0 = time.time()
    for k, (kat, weg, dazu, feld) in I.KAT.items():
        if time.time() - t0 > 85: print("Zeit, nochmal starten"); break
        p = gql(Q, {"i": g(k)})["product"]; altk = (p["category"] or {}).get("id"); kat = "gid://shopify/TaxonomyCategory/" + kat if kat else ""
        kat = kat if kat != altk else ""; w = [t for t in weg.split() if t in p["tags"]]; d = [t for t in dazu.split() if t not in p["tags"]]
        mf = {m["key"]: m for m in p["metafields"]["nodes"] if m["namespace"] == I.MM}
        f = [(x, mf[x]["type"] if x in mf else "single_line_text_field", v) for x, v in feld.items() if mf.get(x, {}).get("value") != v]
        if not (kat or w or d or f): continue
        n += 1; print(k, p["title"][:45], "|", kat.split("/")[-1], "| -", *w, "| +", *d, "|", [x[2] for x in f])
        if S:
            sichere("sicherung_kat.jsonl", {"id": g(k), "kat_alt": altk if kat else "", "weg": w, "dazu": d, "felder_alt": [(x, mf[x]["type"], mf[x]["value"]) for x, _, _ in f if x in mf], "neu_angelegt": [x for x, _, _ in f if x not in mf]})
            setze(g(k), kat, w, d, f); q = gql(Q, {"i": g(k)})["product"]
            assert (not kat or q["category"]["id"] == kat) and not set(w) & set(q["tags"]) and set(d) <= set(q["tags"]), k
    print("Produkte", n)
elif a == "zurueck":
    z = collections.Counter()
    for name in ("sicherung_kat.jsonl", "sicherung_klein.jsonl"):
        for l in reversed(open(f"{H}/{name}").readlines()) if os.path.exists(f"{H}/{name}") else []:
            s = json.loads(l)
            if "weg" in s:
                if S: setze(s["id"], s["kat_alt"], s["dazu"], s["weg"], s["felder_alt"], s["neu_angelegt"])
            else:
                p = gql(b.LESEN, {"i": s["id"]})["product"]
                if b.norm_html(p["descriptionHtml"]) != b.norm_html(s["neu"]): z["übersprungen"] += 1; continue
                if S: b.schreibe_shop(gql, s["id"], s["alt"], {k: s["seo_alt"].get(k) or "" for k in ("title", "description")} if s["seo_neu"] is not None else None)
            z[name] += 1
    print(dict(z), b.zurueck(gql, H, S), nt.zurueck(gql, H + "/titel2", S), nt.zurueck(gql, H + "/titel", S))
