#!/usr/bin/env python3
"""Kristall-Set: SKU LX-23-KRISTALL-SET-3-TEILIG -> LX-23-KRISTALL-SET-8-TEILIG (17.12.2026).

Erst ausfuehren, wenn die neue Zeile in dropship/_cj_varianten_zuordnung.tsv GEPUSHT ist
(cj_order_engine, bestell_ampel und cj_lager_abgleich lesen die SKU nur ueber diese Datei;
ein Klon ohne die Zeile wuerde die naechste Kristall-Bestellung als «anderer Lieferant» liegen lassen).

  python3 dropship/kristall-set-1712/sku_umbenennen.py          # Trockenlauf
  SCHARF=1 python3 dropship/kristall-set-1712/sku_umbenennen.py # schreiben + zuruecklesen
  ZURUECK=1 SCHARF=1 ...                                        # alte SKU wieder setzen
"""
import os, subprocess, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "automation"))
from shop_gql import gql

PID = "gid://shopify/Product/15408458006913"
VID = "gid://shopify/ProductVariant/55732479361409"
ALT, NEU = "LX-23-KRISTALL-SET-3-TEILIG", "LX-23-KRISTALL-SET-8-TEILIG"
if os.environ.get("ZURUECK"):
    ALT, NEU = NEU, ALT
TSV = "dropship/_cj_varianten_zuordnung.tsv"

# Tor 1: Zeile fuer die Ziel-SKU muss auf dem Remote-Zweig stehen
subprocess.run(["git", "-C", REPO, "fetch", "-q", "origin"], check=False)
up = subprocess.run(["git", "-C", REPO, "rev-parse", "--abbrev-ref", "@{u}"], capture_output=True, text=True).stdout.strip() or "origin/main"
remote = subprocess.run(["git", "-C", REPO, "show", f"{up}:{TSV}"], capture_output=True, text=True).stdout
if not any(z.split("\t")[0].strip().upper() == NEU for z in remote.splitlines() if not z.startswith("#")):
    sys.exit(f"STOPP: {NEU} steht noch nicht in {up}:{TSV} — erst committen + pushen.")

# Tor 2: Live-Stand pruefen
v = gql('query($id:ID!){productVariant(id:$id){sku product{id title}}}', {"id": VID})["data"]["productVariant"]
print("live:", v)
if v["product"]["id"] != PID or v["sku"] != ALT:
    sys.exit(f"STOPP: erwartet {ALT} an {PID}, gefunden {v['sku']}")
if not os.environ.get("SCHARF"):
    sys.exit(f"(Trockenlauf) wuerde {ALT} -> {NEU} setzen")

r = gql('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{field message}}}',
        {"p": PID, "v": [{"id": VID, "inventoryItem": {"sku": NEU}}]})
print("antwort:", r["data"]["productVariantsBulkUpdate"])
neu = gql('query($id:ID!){productVariant(id:$id){sku}}', {"id": VID})["data"]["productVariant"]["sku"]
print("zurueckgelesen:", neu, "OK" if neu == NEU else "FEHLER")
