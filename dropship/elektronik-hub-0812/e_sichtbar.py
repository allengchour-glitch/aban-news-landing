#!/usr/bin/env python3
"""e_sichtbar.py — Prüfung E (08.12.2026), NUR LESEN: (2) sichtbare Mitglieder des Hubs live.
Zwei unabhängige Wege: Storefront-API (was die Kundin sieht; Seite für Seite gezählt, 250 je Anfrage) und Admin-API (productsCount aktiv / aktiv+veröffentlicht).
Die Storefront-Mitgliederliste geht in das Scratchpad (nicht ins Repo); ins Repo nur Zahlen."""
import json, os, sys, time, ssl, urllib.request
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "automation"))
from shop_gql import gql
SCR = "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/e0812"
SHOP = "au3j0y-hq.myshopify.com"
CTX = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")

def sf_token():
    t = (os.environ.get("SHOPIFY_STOREFRONT_TOKEN") or "").strip()
    if t: return t
    if os.path.exists("/tmp/sf_token.txt"):
        t = open("/tmp/sf_token.txt").read().strip()
        if t: return t
    d = gql("{ shop{ storefrontAccessTokens(first:20){ nodes{ title accessToken } } } }")
    ns = d["data"]["shop"]["storefrontAccessTokens"]["nodes"]
    if not ns: raise SystemExit("kein Storefront-Token")
    return ns[0]["accessToken"]

def sf(q, v, tok):
    for i in range(5):
        try:
            r = urllib.request.Request(f"https://{SHOP}/api/2026-01/graphql.json", data=json.dumps({"query": q, "variables": v}).encode(),
                                       headers={"X-Shopify-Storefront-Access-Token": tok, "Content-Type": "application/json"})
            d = json.load(urllib.request.urlopen(r, timeout=90, context=CTX))
            if d.get("data") is not None: return d
            time.sleep(2 * (i + 1))
        except Exception:
            time.sleep(2 * (i + 1))
    raise SystemExit("Storefront nicht erreichbar")

def mitglieder(handle, tok):
    out, cur = [], None
    while True:
        d = sf('query($h:String!,$c:String){ collection(handle:$h){ products(first:250, after:$c){ pageInfo{hasNextPage endCursor} nodes{ id handle title productType availableForSale tags } } } }',
               {"h": handle, "c": cur}, tok)
        c = d["data"]["collection"]
        if not c: return None
        p = c["products"]; out += p["nodes"]
        if not p["pageInfo"]["hasNextPage"]: return out
        cur = p["pageInfo"]["endCursor"]

def main():
    tok = sf_token()
    t0 = time.time()
    m = mitglieder("elektronik-technik", tok)
    ids = [p["id"] for p in m]
    erg = {"gelesen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "storefront_mitglieder": len(m), "storefront_verschiedene_ids": len(set(ids)),
           "storefront_nicht_verfuegbar_availableForSale_false": sum(1 for p in m if not p["availableForSale"]),
           "storefront_mit_tag_elektronik": sum(1 for p in m if "elektronik" in [t.lower() for t in p["tags"]]),
           "storefront_mit_smartwatch_im_titel": sum(1 for p in m if "smartwatch" in p["title"].lower()),
           "storefront_mit_sort_smartwatches_tag": sum(1 for p in m if "sort-smartwatches" in [t.lower() for t in p["tags"]]),
           "dauer_s": round(time.time() - t0, 1)}
    json.dump(m, open(os.path.join(SCR, "hub_storefront_mitglieder.json"), "w"), ensure_ascii=False)
    # Admin-Wege
    def cnt(q):
        return gql('query($q:String!){ productsCount(query:$q, limit:null){ count precision } }', {"q": q})["data"]["productsCount"]
    erg["admin_aktiv"] = cnt("collection_id:689681006977 status:active")
    erg["admin_aktiv_veroeffentlicht"] = cnt("collection_id:689681006977 status:active published_status:published")
    erg["admin_alle_status"] = cnt("collection_id:689681006977")
    erg["admin_entwurf"] = cnt("collection_id:689681006977 status:draft")
    erg["admin_archiviert"] = cnt("collection_id:689681006977 status:archived")
    erg["collection_productsCount"] = gql('{ collectionByHandle(handle:"elektronik-technik"){ productsCount{count precision} updatedAt } }')["data"]["collectionByHandle"]
    erg["grenze_5000"] = 5000
    erg["unter_4000"] = erg["storefront_mitglieder"] < 4000
    json.dump(erg, open(os.path.join(HIER, "e_belege", "e2_sichtbar.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(erg, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
