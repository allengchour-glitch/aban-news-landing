#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""c_gegenprobe.py — Auftrag C (08.12.2026), NUR LESEN: Gegenprobe der Waisen-Rechnung mit SHOPIFYS Mitgliedschaft statt der eigenen Regel-Auswertung.
Für den empfohlenen Schnitt (c_rechnen.py Option A): jedes Produkt, das aus dem Hub fällt, muss in mindestens einer anderen Kollektion des Teilbaums stehen.
Hier wird die Mitgliedschaft der Kinder LIVE über die Admin-API gelesen (collection.products, nur aktive), nicht aus den Regeln gerechnet.
  · Fall-Menge (Titel-/Tag-Bedingungen der Smartwatch-Familie): muss in der Vereinigung der 6 Familien-Kinder stehen.
  · UND-Nebenwirkung (Mitglieder ohne Tag elektronik): muss in der Vereinigung der Kinder mit dem passenden sort-Tag stehen (Ausnahme: das eine Produkt mit Vorarbeit-Tag).
Schreibt c0812/gegenprobe_live.json (Scratchpad) und druckt das Ergebnis."""
import json, os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HIER)), "automation"))
from shop_gql import gql
import c_rechnen as R

K, W = R.K, R.W
smart = R.fam["Smartwatches & Wearables"]
nA = R.nots_fuer(smart)
b, f, _ = W.schnitt(nA)
fix = {p["id"] for p in R.BASIS_WAISEN}
fall = [p for p in f if p["id"] not in fix]


def mitglieder_live(handle):
    c = gql('query($h:String!){collectionByIdentifier(identifier:{handle:$h}){id}}', {"h": handle})["data"]["collectionByIdentifier"]
    ids, cur = set(), None
    while True:
        d = gql('query($i:ID!,$c:String){collection(id:$i){products(first:250,after:$c){pageInfo{hasNextPage endCursor} nodes{id status}}}}', {"i": c["id"], "c": cur})["data"]["collection"]["products"]
        ids |= {n["id"] for n in d["nodes"] if n["status"] == "ACTIVE"}
        if not d["pageInfo"]["hasNextPage"]:
            return ids
        cur = d["pageInfo"]["endCursor"]


live = {}
brauche = set(smart)
# Kinder, die zu den sort-Tags der 12 Hub-Regeln gehören (Tag gleich Kind-Regel)
sort_kinder = {}
for k in W.kinder:
    if len(k["regeln"]) == 1 and k["regeln"][0]["column"] == "TAG" and k["regeln"][0]["condition"].lower() in R.SORT:
        sort_kinder[k["regeln"][0]["condition"].lower()] = k["handle"]
brauche |= set(sort_kinder.values())
for h in sorted(brauche):
    live[h] = mitglieder_live(h)
    print(f"  {h}: {len(live[h])} aktive Mitglieder (live)", flush=True)

fam_union = set().union(*[live[h] for h in smart])
mit_tag = [p for p in fall if "elektronik" in p["_t"]]
ohne_tag = [p for p in fall if "elektronik" not in p["_t"]]
a_nicht_in_familie = [p for p in mit_tag if p["id"] not in fam_union]
alle_kinder_union = set().union(*live.values())
b_nicht_in_kind = [p for p in ohne_tag if p["id"] not in alle_kinder_union]
# Eigene Auswertung gegen Shopifys Mitgliedschaft der Familie: Abweichungen?
eigene_fam = {p["id"] for p in W.hub if any(h in p["_in"] for h in smart)}
aus = {"fall_gesamt": len(fall), "fall_mit_tag_elektronik": len(mit_tag), "fall_ohne_tag_elektronik": len(ohne_tag),
       "mit_tag_nicht_in_familien_kindern_live": len(a_nicht_in_familie), "ohne_tag_nicht_in_sort_kindern_live": len(b_nicht_in_kind),
       "beispiele_a": [p["title"] for p in a_nicht_in_familie[:5]], "beispiele_b": [p["title"] for p in b_nicht_in_kind[:5]],
       "familie_live_union_hub_mitglieder": len(fam_union & W.hub_ids), "familie_eigene_rechnung_hub_mitglieder": len(eigene_fam),
       "familie_abweichung_live_minus_eigen": len((fam_union & W.hub_ids) ^ eigene_fam),
       "sort_kinder": sort_kinder, "stand": R.W.kat_stand}
json.dump(aus, open(os.path.join(K.SCR, "gegenprobe_live.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(aus, ensure_ascii=False, indent=1))
