#!/usr/bin/env python3
"""zurueck.py <handle|alles>  – zeigt den Plan; mit SCHARF=1 wird der Stand aus sicherung/vorher.json zurückgeschrieben."""
import json, os, sys
from lib import *  # noqa
import texte as T
from anwenden import SICH

s = json.load(open(SICH))
wahl = sys.argv[1] if len(sys.argv) > 1 else ""
SCHARF = os.environ.get("SCHARF") == "1"
alle = list(s["produkte"]) + list(s["kollektionen"]) + list(s["artikel"])
if wahl != "alles" and wahl not in alle:
    sys.exit("Aufruf: zurueck.py alles|" + "|".join(alle))
for h, a in s["produkte"].items():
    if wahl not in ("alles", h):
        continue
    print("zurück:", h)
    if SCHARF:
        seo_setzen(a["id"], a["descriptionHtml"], a["seo"]["title"], a["seo"]["description"])
        alt_setzen([(x["id"], x["alt"]) for x in a["media"]["nodes"] if x])
        soll = T.PRODUKTE[h].get("option")
        if soll:
            o = a["options"][0]
            option_setzen(a["id"], o["id"], [(v["id"], v["name"]) for v in o["optionValues"]])
for h, a in s["kollektionen"].items():
    if wahl not in ("alles", h):
        continue
    print("zurück:", h)
    if SCHARF:
        koll_setzen(a["id"], a["descriptionHtml"], a["seo"]["title"], a["seo"]["description"])
        alt = {t["key"]: t["value"] for t in a["translations"]}
        fr_weg(a["id"], [k for k in ("body_html", "meta_title", "meta_description") if k not in alt])
        fr_setzen(a["id"], {k: v for k, v in alt.items() if k in ("body_html", "meta_title", "meta_description")} or {"title": alt["title"]})
        if h == T.AROMA["handle"]:
            vorne = [produkt(x)["id"] for x in T.AROMA["vorne"]]
            moves = sorted((s["aroma_reihenfolge"].index(i), i) for i in vorne)
            m("mutation($i:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$i,moves:$m){userErrors{field message}}}",
              {"i": a["id"], "m": [{"id": i, "newPosition": str(n)} for n, i in moves]})
for h, a in s["artikel"].items():
    if wahl not in ("alles", h):
        continue
    print("zurück:", h)
    if SCHARF:
        artikel_setzen(a["id"], a["body"])
print("geschrieben" if SCHARF else "nur Plan (SCHARF=1 zum Schreiben)")
