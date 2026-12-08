#!/usr/bin/env python3
"""e_regeln.py — Prüfung E (08.12.2026), NUR LESEN: (1) Live-Regel des Hubs gegen Plan, Werkzeug und Sicherung.
Eigener Code, nutzt nur den gemeinsamen Lesehelfer automation/shop_gql.py (gql). Schreibt nur e_belege/e1_regeln.json."""
import json, os, sys, hashlib
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "automation"))
from shop_gql import gql

# Aus dem Prüfauftrag (NICHT aus dem Werkzeug): die ursprüngliche ODER-Regel
ORIGINAL_TAGS = ["elektronik", "sort-powerbanks", "sort-ladegeraete-netzteile", "sort-kabellos-laden", "sort-ladekabel-datenkabel", "sort-tastaturen",
                 "sort-computer-maeuse", "sort-kopfhoerer-ohrhoerer", "sort-bluetooth-lautsprecher-boxen", "sort-beamer-heimprojektoren",
                 "sort-fernbedienungen-universal", "sort-smart-home-geraete", "sort-konsolen-zubehoer-ladestationen"]

def norm(satz):
    return {"disj": bool(satz["appliedDisjunctively"]),
            "rules": sorted((r["column"], r["relation"], r["condition"]) for r in satz["rules"])}

q = '''{ collectionByHandle(handle:"elektronik-technik"){ id handle title sortOrder updatedAt
  ruleSet{ appliedDisjunctively rules{ column relation condition } } } }'''
c = gql(q)["data"]["collectionByHandle"]
live = norm(c["ruleSet"])

plan = json.load(open(os.path.join(HIER, "c_plan.json")))
ziel = norm(plan["ausfuehrung"]["ziel_regel"])
alt_plan = norm(plan["ausfuehrung"]["alt_regel"])
orig = {"disj": True, "rules": sorted(("TAG", "EQUALS", t) for t in ORIGINAL_TAGS)}

sich_vorher = json.load(open(os.path.join(HIER, "c_sicherung_hub_regel_vorher.json")))
alt = json.load(open(os.path.join(REPO, "dropship", "_filtergrenze_regeln_alt.json")))
schluessel = sorted(k for k in alt if k.startswith("elektronik-technik@"))
sich_alt = {k: norm(alt[k]) for k in schluessel}

# Soll aus dem Prüfauftrag, eigenständig formuliert: Tag elektronik UND NICHT Familie Smartwatches & Wearables (11 Bedingungen laut Plan)
ausg = [r for r in live["rules"] if r != ("TAG", "EQUALS", "elektronik")]
erg = {
  "gelesen_utc": __import__("time").strftime("%Y-%m-%dT%H:%M:%SZ", __import__("time").gmtime()),
  "hub": {"id": c["id"], "handle": c["handle"], "sortOrder": c["sortOrder"], "updatedAt": c["updatedAt"]},
  "live_regel": {"und": not live["disj"], "anzahl": len(live["rules"]), "regeln": live["rules"]},
  "live_gleich_plan_ziel": live == ziel,
  "live_basis_ist_tag_elektronik": ("TAG", "EQUALS", "elektronik") in live["rules"],
  "live_ausgeschlossen_nur_NOT": all(r[1] in ("NOT_CONTAINS", "NOT_EQUALS") for r in ausg),
  "live_ausgeschlossen_anzahl": len(ausg),
  "plan_alt_gleich_original_13_tags": alt_plan == orig,
  "sicherung_vorher_gleich_original": norm(sich_vorher["regelsatz"]) == orig,
  "sicherung_alt_schluessel": schluessel,
  "sicherung_alt_gleich_original": {k: v == orig for k, v in sich_alt.items()},
  "sicherung_vorher_updatedAt": sich_vorher.get("updatedAt"),
  "sicherung_vorher_aktiv_alle": [sich_vorher.get("mitglieder_aktiv_admin"), sich_vorher.get("mitglieder_alle_status")],
}
# Unterschied Live ↔ Ziel, falls vorhanden
erg["diff_live_minus_ziel"] = sorted(set(live["rules"]) - set(ziel["rules"]))
erg["diff_ziel_minus_live"] = sorted(set(ziel["rules"]) - set(live["rules"]))
os.makedirs(os.path.join(HIER, "e_belege"), exist_ok=True)
json.dump(erg, open(os.path.join(HIER, "e_belege", "e1_regeln.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(erg, ensure_ascii=False, indent=1))
