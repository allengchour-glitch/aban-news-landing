#!/usr/bin/env python3
"""a_storefront.py — Auftrag A (08.12.2026), NUR LESEN: die SICHTBAREN Mitglieder des Hubs, wie der Kunde sie sieht (Storefront-API, 250 je Seite).
Dient der Kalibrierung: die aus dem Admin-Export berechnete Mitgliederliste (aktiv + im Onlineshop veröffentlicht + ODER-Regeln) muss mit dieser Menge übereinstimmen.
Schreibt <ziel> (Vorgabe: Scratchpad/a0812/sf_hub.json): {stand, handle, gelesen, ids:[...], produkte:[{id,handle,productType,tags,createdAt,publishedAt,availableForSale}]}.
Token: SHOPIFY_STOREFRONT_TOKEN oder /tmp/sf_token.txt (wie tools/elektronik_filter_wache.py); es wird nichts erzeugt und nichts geschrieben ausser der Ergebnisdatei.
Aufruf: python3 a_storefront.py [handle] [ziel]
"""
import json, os, ssl, sys, time, urllib.request
SHOP = "au3j0y-hq.myshopify.com"
HANDLE = sys.argv[1] if len(sys.argv) > 1 else "elektronik-technik"
SCRATCH = "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/a0812"
ZIEL = sys.argv[2] if len(sys.argv) > 2 else os.path.join(SCRATCH, "sf_hub.json")
Q = """query($h:String!,$c:String){ collection(handle:$h){ title products(first:250, after:$c){ pageInfo{hasNextPage endCursor}
  nodes{ id handle productType tags createdAt publishedAt availableForSale } } } }"""


def token():
    t = (os.environ.get("SHOPIFY_STOREFRONT_TOKEN") or "").strip()
    if not t and os.path.exists("/tmp/sf_token.txt"):
        t = open("/tmp/sf_token.txt").read().strip()
    if not t:
        raise SystemExit("kein Storefront-Token (SHOPIFY_STOREFRONT_TOKEN / /tmp/sf_token.txt)")
    return t


def sf(q, v, tok):
    ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
    for versuch in range(5):
        try:
            r = urllib.request.Request(f"https://{SHOP}/api/2026-01/graphql.json", data=json.dumps({"query": q, "variables": v}).encode(),
                                       headers={"X-Shopify-Storefront-Access-Token": tok, "Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(r, timeout=90, context=ctx))
        except Exception:
            if versuch == 4:
                raise
            time.sleep(2 * (versuch + 1))


def main():
    tok = token()
    cur, nodes, seiten = None, [], 0
    while True:
        d = sf(Q, {"h": HANDLE, "c": cur}, tok)
        c = (d.get("data") or {}).get("collection")
        if not c:
            raise SystemExit("keine Kollektion / Fehler: " + json.dumps(d)[:300])
        p = c["products"]
        nodes += p["nodes"]
        seiten += 1
        if not p["pageInfo"]["hasNextPage"]:
            break
        cur = p["pageInfo"]["endCursor"]
    ids = [n["id"] for n in nodes]
    aus = {"stand": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "handle": HANDLE, "seiten": seiten, "gelesen": len(nodes), "eindeutig": len(set(ids)),
           "produkte": nodes}
    with open(ZIEL + ".tmp", "w", encoding="utf-8") as f:
        json.dump(aus, f, ensure_ascii=False)
    os.replace(ZIEL + ".tmp", ZIEL)
    print(json.dumps({"handle": HANDLE, "seiten": seiten, "gelesen": len(nodes), "eindeutig": len(set(ids)), "datei": ZIEL}))


if __name__ == "__main__":
    main()
