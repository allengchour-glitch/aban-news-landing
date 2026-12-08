#!/usr/bin/env python3
"""c_sicherung.py — Auftrag C (08.12.2026), NUR LESEN: liest die LIVE-Regel des Hubs «Elektronik & Technik» und schreibt sie als Sicherung nach
dropship/elektronik-hub-0812/c_sicherung_hub_regel_vorher.json (Rückweg-Quelle, falls die Sicherung in dropship/_filtergrenze_regeln_alt.json fehlt).
Enthält keine Schlüssel und keine Personendaten: Kollektions-ID, Handle, Regelsatz, Sortierung, Mitgliederzahlen, Stand.
Aufruf: python3 c_sicherung.py"""
import json, os, sys, datetime as dt
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HIER)), "automation"))
from shop_gql import gql

c = gql('query($h:String!){collectionByIdentifier(identifier:{handle:$h}){id handle title sortOrder updatedAt ruleSet{appliedDisjunctively rules{column relation condition}}}}',
        {"h": "elektronik-technik"})["data"]["collectionByIdentifier"]
n_aktiv = gql('query($q:String!){productsCount(query:$q,limit:null){count}}', {"q": "collection_id:%s status:active" % c["id"].split("/")[-1]})["data"]["productsCount"]["count"]
n_alle = gql('query($i:ID!){collection(id:$i){productsCount{count}}}', {"i": c["id"]})["data"]["collection"]["productsCount"]["count"]
aus = {"gelesen": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"), "zweck": "Rückweg des Hub-Schnitts (Plan C): diesen Regelsatz zurückschreiben",
       "id": c["id"], "handle": c["handle"], "titel": c["title"], "sortOrder": c["sortOrder"], "updatedAt": c["updatedAt"],
       "regelsatz": c["ruleSet"], "mitglieder_aktiv_admin": n_aktiv, "mitglieder_alle_status": n_alle}
ziel = os.path.join(HIER, "c_sicherung_hub_regel_vorher.json")
if os.path.exists(ziel):   # eine vorhandene Sicherung wird nie überschrieben (sie ist der Zustand VOR dem Schnitt)
    alt = json.load(open(ziel, encoding="utf-8"))
    if alt.get("regelsatz") == aus["regelsatz"]:
        print("Sicherung vorhanden und unverändert:", ziel, alt["gelesen"])
        sys.exit(0)
    ziel = ziel.replace(".json", "." + aus["gelesen"].replace(":", "") + ".json")
json.dump(aus, open(ziel, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("gesichert:", ziel, "| Regeln:", len(c["ruleSet"]["rules"]), "ODER" if c["ruleSet"]["appliedDisjunctively"] else "UND", "| aktiv", n_aktiv, "alle Status", n_alle)
