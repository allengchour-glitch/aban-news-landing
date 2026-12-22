#!/usr/bin/env python3
"""Bulk-Export (nur lesen): alle aktiven Produkte → live_titel.jsonl (nicht ins Git)."""
import os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "automation"))
from seo_autopilot import gql
from bulk_laden import bulk_laden
Q = '{products(query:"status:active"){edges{node{id title handle createdAt status vendor productType tags category{fullName} publishedOnPublication(publicationId:"gid://shopify/Publication/302872297857")}}}}'
for _ in range(40):
    r = gql("mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}", {"q": Q})["bulkOperationRunQuery"]
    if not r["userErrors"]: break
    print(r["userErrors"], flush=True); time.sleep(20)
i = r["bulkOperation"]["id"]
while True:
    time.sleep(6); b = gql("query($i:ID!){node(id:$i){... on BulkOperation{status objectCount url errorCode}}}", {"i": i})["node"]
    print(b["status"], b["objectCount"], flush=True)
    if b["status"] == "COMPLETED": print(bulk_laden(b["url"], os.path.join(H, "live_titel.jsonl"))); break
    if b["status"] in ("FAILED", "CANCELED", "EXPIRED"): sys.exit(1)
