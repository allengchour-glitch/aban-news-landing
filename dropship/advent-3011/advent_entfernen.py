#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Adventskalender aus dem Verkauf nehmen, wenn die Lieferung den Anlass verfehlt (30.11.2026).

Warum: CJ-Direktversand braucht 10–20 Werktage (in der Praxis 7 von 11 Verspätungen). Ein Adventskalender, der am 30.11. bestellt wird,
kommt frühestens um den 15.12., oft nach Weihnachten, also nach dem Anlass → Rückerstattungen. Ware mit Schweizer Lager bleibt.

  python3 advent_entfernen.py            # Trockenlauf: zeigt, was gedraftet würde
  python3 advent_entfernen.py --live     # DRAFT + Tag saison-vorbei-advent-3011, Liste nach manifest.json
  python3 advent_entfernen.py --zurueck  # nur die im Manifest stehenden Produkte wieder ACTIVE, Tag weg
"""
import json, os, sys, urllib.request, datetime

HIER = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(HIER, "manifest.json")
TAG = "saison-vorbei-advent-3011"
SCHON_ZEIT_SCHWEIZ = ("profil-ch-lager", "ch-lager", "blitzversand", "fortura", "eu-lager-de-geprueft")
tok = open("/tmp/cj_shop_token.txt").read().strip()


def gql(q, v=None):
    req = urllib.request.Request("https://au3j0y-hq.myshopify.com/admin/api/2026-01/graphql.json",
                                 data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req, timeout=60))
    if d.get("errors"):
        raise RuntimeError(str(d["errors"])[:300])
    return d["data"]


def kandidaten():
    out, cur = [], None
    while True:
        d = gql('query($c:String){products(first:100, after:$c, query:"status:active AND (title:*advent* OR tag:adventskalender)"){pageInfo{hasNextPage endCursor} nodes{id handle title tags}}}', {"c": cur})["products"]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        cur = d["pageInfo"]["endCursor"]


def main():
    if "--zurueck" in sys.argv:
        m = json.load(open(MANIFEST))
        for p in m["produkte"]:
            gql('mutation($i:ProductUpdateInput!){productUpdate(product:$i){userErrors{message}}}', {"i": {"id": p["id"], "status": "ACTIVE"}})
            gql('mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{message}}}', {"id": p["id"], "t": [TAG]})
        print("zurück:", len(m["produkte"]))
        return
    alle = kandidaten()
    echt = [p for p in alle if "advent" in p["title"].lower() and "kalender" in p["title"].lower()]
    direkt = [p for p in echt if "cj-real" in p["tags"] and not any(t in p["tags"] for t in SCHON_ZEIT_SCHWEIZ)]
    rest = [p for p in echt if p not in direkt]
    print(f"Treffer {len(alle)} · echte Adventskalender {len(echt)} · CJ-Direktversand {len(direkt)} · bleiben (Schweizer Lager/anderes) {len(rest)}")
    for p in direkt:
        print("  DRAFT", p["handle"], "|", p["title"][:60])
    for p in rest:
        print("  BLEIBT", p["handle"], "|", p["title"][:60], [t for t in p["tags"] if t in SCHON_ZEIT_SCHWEIZ])
    if "--live" not in sys.argv:
        print("(Trockenlauf)")
        return
    ok = []
    for p in direkt:
        r = gql('mutation($i:ProductUpdateInput!){productUpdate(product:$i){product{id status} userErrors{message}}}', {"i": {"id": p["id"], "status": "DRAFT"}})["productUpdate"]
        if r["userErrors"]:
            print("FEHLER", p["handle"], r["userErrors"]); continue
        gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}', {"id": p["id"], "t": [TAG]})
        ok.append({"id": p["id"], "handle": p["handle"], "title": p["title"]})
    json.dump({"stand": datetime.datetime.utcnow().isoformat() + "Z", "tag": TAG, "produkte": ok}, open(MANIFEST, "w"), ensure_ascii=False, indent=1)
    print("gedraftet:", len(ok), "→ manifest.json")


main()
