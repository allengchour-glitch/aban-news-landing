#!/usr/bin/env python3
"""Nur lesen: Bulk-Export aktiver Produkte + Landeseiten 90 Tage (ShopifyQL). Grosse Rohdaten nach $ROH (nicht ins Git)."""
import json, os, sys, time, urllib.parse
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "automation"))
from seo_autopilot import gql
from bulk_laden import bulk_laden
ROH = os.environ["ROH"]
def landeseiten():
    r = gql('query($q:String!){shopifyqlQuery(query:$q){tableData{rows} parseErrors}}',
            {"q": "FROM sessions SHOW sessions GROUP BY landing_page_path SINCE -90d UNTIL today ORDER BY sessions DESC LIMIT 100000"})["shopifyqlQuery"]
    assert not r["parseErrors"], r["parseErrors"]
    rows = r["tableData"]["rows"]; print("Landeseiten", len(rows), "letzte", rows[-1])
    aus = {}
    for z in rows:
        p = urllib.parse.unquote((z["landing_page_path"] or "").split("?")[0])
        if "/products/" in p:
            h = p.split("/products/")[1].strip("/")
            aus[h] = aus.get(h, 0) + int(z["sessions"])
    json.dump(aus, open(os.path.join(ROH, "besuche.json"), "w"), ensure_ascii=False); print("Produkthandles", len(aus))
def export():
    Q = '{products(query:"status:active"){edges{node{id title handle createdAt productType vendor tags seo{title} featuredMedia{preview{image{url}}}}}}}'
    r = gql("mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}", {"q": Q})["bulkOperationRunQuery"]
    assert not r["userErrors"], r["userErrors"]
    i = r["bulkOperation"]["id"]
    while True:
        time.sleep(8); b = gql("query($i:ID!){node(id:$i){... on BulkOperation{status objectCount url errorCode}}}", {"i": i})["node"]
        print(b["status"], b["objectCount"], flush=True)
        if b["status"] == "COMPLETED": bulk_laden(b["url"], os.path.join(ROH, "export.jsonl")); break
        if b["status"] in ("FAILED", "CANCELED", "EXPIRED"): sys.exit(1)
landeseiten(); export()
