#!/usr/bin/env python3
"""a_gegenprobe.py — Auftrag A (08.12.2026), NUR LESEN: unabhängige Gegenprobe der Export-Rechnung gegen Shopifys eigene Zähler (Admin productsCount mit Suchtext).
(1) Für alle 94 Kollektionen des Teilbaums: `collection_id:<id> status:active` gegen die berechnete Mitgliederzahl.
(2) Waisen ohne Umweg über Tags (die Admin-Suche zählt `tag:` als TOKEN-Treffer und kombiniert `tag:` nicht mit `collection_id:`): `collection_id:<Hub> status:active [product_type:T]` plus
    `-collection_id:` für alle 93 anderen Kollektionen. Aufruf: python3 a_gegenprobe.py  (schreibt a_gegenprobe.json)
"""
import collections, json, os, sys, time
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "automation"))
from shop_gql import gql
SCR = "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/a0812"
U = json.load(open(os.path.join(HIER, "a_unterbaum.json"), encoding="utf-8"))
kat = json.load(open(os.path.join(SCR, "katalog.json"), encoding="utf-8"))
sicht = [p for p in kat["produkte"] if p["status"] == "ACTIVE" and p["os"]]
for p in sicht:
    p["_t"] = {t.lower() for t in p["tags"]}; p["_ti"] = p["title"].lower(); p["_ty"] = (p["productType"] or "").lower()


def zaehle(q):
    return gql('query($q:String!){productsCount(query:$q,limit:null){count precision}}', {"q": q})["data"]["productsCount"]["count"]


def mitglied(p, k):
    t = []
    for r in k["regeln"]:
        c = r["condition"].lower()
        t.append((c in p["_t"]) if r["column"] == "TAG" else (c in p["_ti"]))
    return any(t) if k["angewandt_oder"] else all(t)


aus = {"stand": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "export_stand": kat["stand"], "kollektionen": [], "waisen": {}}
ab = 0
for k in U["kollektionen"]:
    admin = zaehle(f"collection_id:{k['id'].split('/')[-1]} status:active")
    mein = sum(1 for p in sicht if mitglied(p, k))
    aus["kollektionen"].append({"handle": k["handle"], "admin": admin, "berechnet": mein})
    ab += (admin != mein)
diffs = [(x["handle"], x["admin"] - x["berechnet"]) for x in aus["kollektionen"] if x["admin"] != x["berechnet"]]
print(f"(1) {len(aus['kollektionen'])} Kollektionen, {ab} mit Abweichung (Admin − berechnet; Zeit zwischen Export und Abfrage = Neuzugänge): {diffs[:12]}", flush=True)
hub_id = U["hub"]["id"].split("/")[-1]
neg = " ".join("-collection_id:" + k["id"].split("/")[-1] for k in U["kollektionen"] if k["handle"] != "elektronik-technik")
for name, q in {"Hub gesamt": f"collection_id:{hub_id} status:active", "Waisen gesamt": f"collection_id:{hub_id} status:active {neg}",
                "Waisen Typ Uhren": f"collection_id:{hub_id} status:active product_type:Uhren {neg}", "Waisen Typ Gadget": f"collection_id:{hub_id} status:active product_type:Gadget {neg}",
                "Waisen Typ Elektronik": f"collection_id:{hub_id} status:active product_type:Elektronik {neg}", "Hub Typ Uhren": f"collection_id:{hub_id} status:active product_type:Uhren"}.items():
    aus["waisen"][name] = zaehle(q)
    print(f"(2) {aus['waisen'][name]:6}  {name}", flush=True)
    time.sleep(0.3)
json.dump(aus, open(os.path.join(HIER, "a_gegenprobe.json"), "w"), ensure_ascii=False, indent=1)
