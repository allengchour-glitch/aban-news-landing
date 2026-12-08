#!/usr/bin/env python3
"""a_export.py — Auftrag A (08.12.2026), NUR LESEN: frischer Voll-Export aller Produkte (Bulk-Abfrage) → Datei `katalog.json` AUSSERHALB des Repos.

WARUM EIGENES SKRIPT: automation/katalog_bulk.mjs (Format: {gelesen, vollstaendig, produkte:[{id,handle,title,productType,tags,g}]}) liegt nur auf origin/main, nicht im
Sitzungszweig, und liest nur `status:active` OHNE createdAt und OHNE Veröffentlichungsstand — für «sichtbar» (aktiv UND im Onlineshop veröffentlicht) und für das Wachstum
(createdAt) reicht es nicht. Dieses Skript holt dasselbe Grundformat + status, vendor, createdAt, publishedAt, Online-Store-Veröffentlichung (publishedOnPublication,
Publication 301970915713 = «Online Store», gelesen am 08.12.), onlineStoreUrl, Shopify-Kategorie. Der Export liegt unter dem Scratchpad (nicht unter dropship/: der
Autocommitter nähme dropship/ in einen Commit mit, die Datei ist gross).

Aufruf:  python3 a_export.py [ziel.json]      (Vorgabe: <Scratchpad>/a0812/katalog.json)
Neustart-fest: die Operation-ID steht in <ziel>.zustand.json; ein Neustart nimmt eine laufende/fertige Operation wieder auf statt eine neue zu starten.
"""
import json, os, sys, time, urllib.request, ssl
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "automation"))
from shop_gql import gql

SCRATCH = "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/a0812"
ZIEL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SCRATCH, "katalog.json")
ZUSTAND = ZIEL + ".zustand.json"
ONLINE_STORE = "gid://shopify/Publication/301970915713"
INNER = ('{ products { edges { node { id legacyResourceId handle title status productType vendor tags createdAt publishedAt onlineStoreUrl '
         'os: publishedOnPublication(publicationId:"%s") category { fullName } '
         'g: metafield(namespace:"mm-google-shopping", key:"google_product_category"){ value } } } } }' % ONLINE_STORE)


def status(op_id=None):
    if op_id:
        return gql('query($i:ID!){ node(id:$i){ ... on BulkOperation { id status errorCode objectCount url createdAt completedAt } } }', {"i": op_id})["data"]["node"]
    return gql('{ currentBulkOperation(type:QUERY){ id status errorCode objectCount url createdAt completedAt } }')["data"]["currentBulkOperation"]


def lade(url):
    ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
    with urllib.request.urlopen(url, context=ctx, timeout=600) as r:
        return r.read().decode("utf-8")


def main():
    z = {}
    if os.path.exists(ZUSTAND):
        try:
            z = json.load(open(ZUSTAND))
        except Exception:
            z = {}
    op = z.get("op")
    if op:
        s = status(op)
        print("Wiederaufnahme der Operation", op, s and s["status"], flush=True)
        if not s or s["status"] in ("FAILED", "CANCELED", "EXPIRED"):
            op = None
    if not op:
        lauf = status()
        if lauf and lauf["status"] in ("CREATED", "RUNNING"):
            print("Es läuft schon eine Bulk-Abfrage (", lauf["id"], ") — bis zu 10 Minuten abwarten", flush=True)
            for _ in range(60):
                time.sleep(10)
                lauf = status()
                if not lauf or lauf["status"] not in ("CREATED", "RUNNING"):
                    break
        m = gql('mutation($q:String!){ bulkOperationRunQuery(query:$q){ bulkOperation{ id status } userErrors{ message } } }', {"q": INNER})["data"]["bulkOperationRunQuery"]
        if m["userErrors"] or not m["bulkOperation"]:
            print("Start fehlgeschlagen:", m["userErrors"]); sys.exit(1)
        op = m["bulkOperation"]["id"]
        json.dump({"op": op, "start": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, open(ZUSTAND, "w"))
        print("Bulk-Operation gestartet:", op, flush=True)
    for i in range(300):
        s = status(op)
        if s["status"] == "COMPLETED":
            break
        if s["status"] in ("FAILED", "CANCELED", "EXPIRED"):
            print("Bulk", s["status"], s.get("errorCode")); sys.exit(1)
        time.sleep(10)
        if i % 6 == 0:
            print("…", s["status"], s.get("objectCount"), flush=True)
    else:
        print("Bulk-Abfrage dauert zu lange"); sys.exit(1)
    if not s.get("url"):
        print("keine Ergebnis-URL (0 Objekte?)", s); sys.exit(1)
    text = lade(s["url"])
    produkte = []
    for zeile in text.split("\n"):
        if not zeile.strip():
            continue
        o = json.loads(zeile)
        produkte.append({"id": o["id"], "num": o.get("legacyResourceId"), "handle": o["handle"], "title": o["title"], "status": o["status"],
                         "productType": o.get("productType") or "", "vendor": o.get("vendor") or "", "tags": o.get("tags") or [],
                         "createdAt": o.get("createdAt"), "publishedAt": o.get("publishedAt"), "os": bool(o.get("os")),
                         "url": bool(o.get("onlineStoreUrl")), "kat": (o.get("category") or {}).get("fullName") or "",
                         "g": (o.get("g") or {}).get("value") or ""})
    aus = {"stand": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "op": op, "objekte": s["objectCount"], "gelesen": len(produkte),
           "vollstaendig": len(produkte) == int(s["objectCount"]), "produkte": produkte}
    with open(ZIEL + ".tmp", "w", encoding="utf-8") as f:
        json.dump(aus, f, ensure_ascii=False)
    os.replace(ZIEL + ".tmp", ZIEL)
    print(json.dumps({"gelesen": len(produkte), "objekte": s["objectCount"], "vollstaendig": aus["vollstaendig"], "datei": ZIEL}))


if __name__ == "__main__":
    main()
