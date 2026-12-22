#!/usr/bin/env python3
"""Daten für den Beschreibungs-Lauf (nur lesen).  python3 sammeln.py live|teile|bilder   (sicherung.jsonl wird nie überschrieben)"""
import concurrent.futures as cf, csv, datetime as dt, html, io, json, os, re, sys, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(H, "..", ".."))
os.chdir(REPO); sys.path.insert(0, os.path.join(REPO, "automation"))
P = lambda n: os.path.join(H, n)
E = os.path.join(REPO, "dropship", "einwort-titel-2212")
# aus BERICHT.md: Beschreibung passt nicht / Kompatibilität / Versprechen / Lieferumfang
BERICHT = {**{i: "passt nicht zur Ware" for i in "15469995557249 15469999718785 15500990415233 15500285378945 15501053624705 15496271495553 15497533653377 15466022371713 15477420851585".split()},
           "15500262867329": "Kompatibilität fehlt",
           **{i: "Versprechen in Text/Bild" for i in "15479320117633 15500351897985 15500192874881 15453531799937 15500194021761 15483935326593".split()},
           **{i: "Lieferumfang/Verkauf" for i in "15470375633281 15497567043969 15501848904065 16656662233479 15500897812865 15501845201281".split()}}


def lies(p):
    return [json.loads(z) for z in open(p, encoding="utf-8") if z.strip()] if os.path.exists(p) else []


def live():
    from seo_autopilot import gql
    ids = [r["id"] for r in csv.DictReader(open(os.path.join(E, "beschreibung_altes_wort.tsv"), encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)]
    ids = list(dict.fromkeys(ids + list(BERICHT))); out, weg = [], []
    for i in range(0, len(ids), 20):
        d = gql("""query($i:[ID!]!){nodes(ids:$i){... on Product{id handle title status productType tags descriptionHtml seo{title description}
          options{name values} media(first:4){nodes{... on MediaImage{alt image{url}}}}}}}""", {"i": ["gid://shopify/Product/" + x for x in ids[i:i+20]]})
        for x, n in zip(ids[i:i+20], d["nodes"]):
            (out if n and n["status"] == "ACTIVE" else weg).append(n or {"id": x, "status": "WEG", "title": ""})
    with open(P("roh.jsonl"), "w", encoding="utf-8") as f: f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in out)
    da = {s["id"] for s in lies(P("sicherung.jsonl"))}; t = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(P("sicherung.jsonl"), "a", encoding="utf-8") as f:
        for x in out:
            if x["id"] not in da: f.write(json.dumps({"zeit": t, "id": x["id"], "handle": x["handle"], "titel": x["title"], "seo": x["seo"], "descriptionHtml": x["descriptionHtml"]}, ensure_ascii=False) + "\n")
    print(len(ids), "IDs,", len(out), "aktiv, nicht aktiv:", [(w["id"].split("/")[-1], w["status"], w["title"][:40]) for w in weg])
