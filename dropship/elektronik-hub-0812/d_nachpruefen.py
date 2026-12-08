#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""d_nachpruefen.py — Auftrag D (08.12.2026), NUR LESEN: Waisen-Prüfung NACH dem Hub-Schnitt am LIVE-Stand (Shopifys Mitgliedschaft, nicht die eigene Regelrechnung).

Frage: Jedes aktive Produkt, das mit dem Schnitt aus dem Hub «Elektronik & Technik» gefallen ist, steht es noch in mindestens einer der 93 anderen Kollektionen des
Menü-Teilbaums «Elektronik» (der Hub selbst zählt nicht)?

  python3 d_nachpruefen.py <katalog_vorschnitt.json> <unterbaum.json> [ausgabe.json]

  katalog_vorschnitt.json  Export (a_export.py) VOR dem Schnitt: daraus die alte Hub-Menge (13 ODER-Tags, aktiv + im Onlineshop veröffentlicht)
  unterbaum.json           c_lesen.py-Ausgabe (Kollektions-IDs und Regeln der 93 Kinder + Hub)
Live gelesen (Admin-API, Suche `collection_id:<id> status:active`): die neue Hub-Menge und die Mitglieder aller Kinder. Fall-Menge F = alt − neu(live); Waisen = F − Vereinigung der Kinder.
Exit 0 = 0 Waisen, 1 = Waisen > 0, 2 = nicht prüfbar. Schreibt nichts im Shop. Hilfsfunktionen: automation/shop_gql.py (gql, nur Lesen)."""
import collections, json, os, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HIER)), "automation"))
from shop_gql import gql

HUB = "elektronik-technik"


def live_ids(cid):
    """Aktive Produkte einer Kollektion (Shopify-Suche collection_id) als Menge von GIDs; Fehler → Ausnahme (nie still 0)."""
    ids, cur = set(), None
    while True:
        d = gql('query($q:String!,$c:String){products(first:250,query:$q,after:$c){pageInfo{hasNextPage endCursor} nodes{id}}}',
                {"q": "collection_id:%s status:active" % cid.split("/")[-1], "c": cur})
        if d.get("data") is None:
            raise RuntimeError("Abfrage fehlgeschlagen: " + json.dumps(d.get("errors"))[:200])
        p = d["data"]["products"]
        ids |= {n["id"] for n in p["nodes"]}
        if not p["pageInfo"]["hasNextPage"]:
            return ids
        cur = p["pageInfo"]["endCursor"]


def alte_hub_menge(produkte, tags_alt):
    """Rein: aktive, im Onlineshop veröffentlichte Produkte, die EINEN der alten ODER-Tags tragen → {id: Produkt}."""
    soll = {t.lower() for t in tags_alt}
    return {p["id"]: p for p in produkte if p["status"] == "ACTIVE" and p.get("os") and soll & {t.lower() for t in p["tags"]}}


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        print(__doc__)
        return 2
    kat = json.load(open(a[0], encoding="utf-8"))
    unter = json.load(open(a[1], encoding="utf-8"))
    ausgabe = a[2] if len(a) > 2 else None
    tags_alt = [r["condition"] for r in json.load(open(os.path.join(HIER, "c_sicherung_hub_regel_vorher.json"), encoding="utf-8"))["regelsatz"]["rules"]]
    alt = alte_hub_menge(kat["produkte"], tags_alt)
    hub = unter["hub"]
    t0 = time.time()
    neu = live_ids(hub["id"])
    kinder = [k for k in unter["kollektionen"] if k["handle"] != HUB and k.get("id")]
    live = {}
    for k in kinder:
        live[k["handle"]] = live_ids(k["id"])
    union = set().union(*live.values()) if live else set()
    fall = set(alt) - neu                      # waren im alten Hub, sind es live nicht mehr
    neu_dazu = neu - set(alt)                  # seit dem Export neu im Hub (Zufluss)
    waisen = sorted(fall - union)
    je_kind = collections.Counter()
    for pid in fall:
        for h, ids in live.items():
            if pid in ids:
                je_kind[h] += 1
    familie = ["smartwatches-wearables", "smartwatches", "fitness-tracker-smartbands", "uhrenarmbaender-smartwatch", "smartwatch-zubehoer", "smarte-brillen-ki"]
    fam_union = set().union(*[live.get(h, set()) for h in familie])
    aus = {"geprueft_um": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "export_vor_schnitt": kat["stand"], "alt_hub_export": len(alt), "neu_hub_live": len(neu),
           "fall_menge": len(fall), "neu_seit_export": len(neu_dazu), "im_neuen_hub_aber_nicht_im_alten": len(neu_dazu), "alt_nicht_mehr_im_hub_live": len(fall),
           "kinder_gelesen": len(live), "kinder_mitglieder_vereinigung": len(union), "waisen": len(waisen), "waisen_ids": waisen[:20],
           "fall_in_familien_kindern": len(fall & fam_union), "fall_nur_in_anderen_kindern": len((fall - fam_union) & union),
           "fall_je_kind_top": je_kind.most_common(8), "dauer_s": round(time.time() - t0)}
    titel = {p["id"]: p["title"] for p in kat["produkte"]}
    aus["waisen_titel"] = [titel.get(i, i) for i in waisen[:10]]
    print(json.dumps(aus, ensure_ascii=False, indent=1))
    if ausgabe:
        json.dump(aus, open(ausgabe, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 1 if waisen else 0


if __name__ == "__main__":
    sys.exit(main())
