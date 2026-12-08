#!/usr/bin/env python3
"""e_export.py — Prüfung E (08.12.2026), NUR LESEN: eigener frischer Export der Produkte, die VOR dem Schnitt im Hub standen (aktiv + einer der 13 ODER-Tags),
MIT der von Shopify selbst berechneten Mitgliedschaft in allen Kollektionen (geschachtelte `collections`-Verbindung der Bulk-Abfrage).
Ergebnis (gross) im Scratchpad: <ziel>.json = {stand, op, objekte, produkte:[{id,handle,title,status,productType,vendor,tags,createdAt,os,kolls:[handle,…]}]}.
Neustart-fest: die Operation-ID steht in <ziel>.zustand.json. Aufruf: python3 e_export.py [ziel.json]"""
import json, os, sys, time, ssl, urllib.request
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "automation"))
from shop_gql import gql
SCR = "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/e0812"
ZIEL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SCR, "e_export.json")
ZUSTAND = ZIEL + ".zustand.json"
TAGS = ["elektronik", "sort-powerbanks", "sort-ladegeraete-netzteile", "sort-kabellos-laden", "sort-ladekabel-datenkabel", "sort-tastaturen",
        "sort-computer-maeuse", "sort-kopfhoerer-ohrhoerer", "sort-bluetooth-lautsprecher-boxen", "sort-beamer-heimprojektoren",
        "sort-fernbedienungen-universal", "sort-smart-home-geraete", "sort-konsolen-zubehoer-ladestationen"]

def online_store_id():
    d = gql("{ publications(first:20){ nodes{ id name } } }")
    for n in d["data"]["publications"]["nodes"]:
        if n["name"].strip().lower() in ("online store", "onlineshop"):
            return n["id"]
    raise SystemExit("Publication «Online Store» nicht gefunden: " + str(d["data"]["publications"]["nodes"]))

def status(op=None):
    if op:
        return gql('query($i:ID!){ node(id:$i){ ... on BulkOperation { id status errorCode objectCount url createdAt completedAt } } }', {"i": op})["data"]["node"]
    return gql('{ currentBulkOperation(type:QUERY){ id status errorCode objectCount url createdAt completedAt } }')["data"]["currentBulkOperation"]

def main():
    z = {}
    if os.path.exists(ZUSTAND):
        try: z = json.load(open(ZUSTAND))
        except Exception: z = {}
    op = z.get("op")
    if op:
        s = status(op)
        print("Wiederaufnahme:", op, s and s["status"], flush=True)
        if not s or s["status"] in ("FAILED", "CANCELED", "EXPIRED"): op = None
    if not op:
        lauf = status()
        if lauf and lauf["status"] in ("CREATED", "RUNNING"):
            print("andere Bulk-Abfrage läuft:", lauf["id"], "— bis 10 Minuten warten", flush=True)
            for _ in range(60):
                time.sleep(10); lauf = status()
                if not lauf or lauf["status"] not in ("CREATED", "RUNNING"): break
        pub = online_store_id()
        such = "status:active AND (" + " OR ".join("tag:" + t for t in TAGS) + ")"
        inner = ('{ products(query: "%s") { edges { node { id legacyResourceId handle title status productType vendor tags createdAt '
                 'os: publishedOnPublication(publicationId:"%s") collections { edges { node { id handle } } } } } } }') % (such, pub)
        m = gql('mutation($q:String!){ bulkOperationRunQuery(query:$q){ bulkOperation{ id status } userErrors{ message } } }', {"q": inner})["data"]["bulkOperationRunQuery"]
        if m["userErrors"] or not m["bulkOperation"]:
            print("Start fehlgeschlagen:", m["userErrors"]); sys.exit(1)
        op = m["bulkOperation"]["id"]
        json.dump({"op": op, "start": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "pub": pub}, open(ZUSTAND, "w"))
        print("gestartet:", op, flush=True)
    for i in range(300):
        s = status(op)
        if s["status"] == "COMPLETED": break
        if s["status"] in ("FAILED", "CANCELED", "EXPIRED"):
            print("Bulk", s["status"], s.get("errorCode")); sys.exit(1)
        time.sleep(8)
        if i % 5 == 0: print("…", s["status"], s.get("objectCount"), flush=True)
    else:
        print("zu lange"); sys.exit(1)
    if not s.get("url"):
        print("keine Ergebnis-URL", s); sys.exit(1)
    ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
    text = urllib.request.urlopen(s["url"], context=ctx, timeout=600).read().decode("utf-8")
    prod, kolls = {}, {}
    for zeile in text.split("\n"):
        if not zeile.strip(): continue
        o = json.loads(zeile)
        if "__parentId" in o:
            if o["id"].startswith("gid://shopify/Collection/"):
                kolls.setdefault(o["__parentId"], []).append(o["handle"])
        else:
            prod[o["id"]] = {"id": o["id"], "num": o.get("legacyResourceId"), "handle": o["handle"], "title": o["title"], "status": o["status"],
                             "productType": o.get("productType") or "", "vendor": o.get("vendor") or "", "tags": o.get("tags") or [],
                             "createdAt": o.get("createdAt"), "os": bool(o.get("os"))}
    for pid, p in prod.items(): p["kolls"] = sorted(kolls.get(pid, []))
    aus = {"stand": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "op": op, "bulk_abgeschlossen": s.get("completedAt"), "objekte": s["objectCount"],
           "produkte": list(prod.values())}
    json.dump(aus, open(ZIEL + ".tmp", "w", encoding="utf-8"), ensure_ascii=False)
    os.replace(ZIEL + ".tmp", ZIEL)
    print(json.dumps({"produkte": len(prod), "objekte": s["objectCount"], "mit_kolls": sum(1 for p in prod.values() if p["kolls"]), "datei": ZIEL}))

if __name__ == "__main__":
    main()
