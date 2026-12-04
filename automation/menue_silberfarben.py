#!/usr/bin/env python3
"""menue_silberfarben.py — «Silberfarbene Sets» ins Hauptmenü hängen: Schmuck › Sets & Besonderes, nach «Kette-Armband-Ohrring-Sets» (04.12.2026).

Betreiber «komplette schmuck silber für frau set in shop»: Das Regal `silberfarbene-schmuck-sets-damen` (automation/silberfarben_sets.py) braucht einen Menüplatz,
sonst findet es niemand. Gleiches Verfahren wie menue_neue_kollektionen.py (menuUpdate mit ALLEN Einträgen, IDs erhalten, Sicherung, Rücklesen) — die Schwelle
«≥ 10 aktive Produkte» gilt hier bewusst nicht (kuratiertes Regal, Betreiberwunsch; es wächst mit den Importen).

  python3 automation/menue_silberfarben.py            # DRY
  SCHARF=1 python3 automation/menue_silberfarben.py   # Sicherung nach dropship/, menuUpdate, Rücklesen (+1, 0 verlorene IDs, Ziel stimmt)
Rücknahme: den Eintrag im Shopify-Admin (Navigation › Hauptmenü) löschen oder die Sicherung dropship/menu_backup_*_vor_silberfarben.json einspielen.
"""
import json, os, sys
from datetime import datetime, timezone

HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
from kollektion_accessoires_fix import _menu_lesen, _als_input, _zaehle_items, gql  # noqa: E402

SCHARF = os.environ.get("SCHARF") == "1"
TITEL, HANDLE, PFAD, NACH = "Silberfarbene Sets", "silberfarbene-schmuck-sets-damen", ["Schmuck", "Sets & Besonderes"], "kombisets-kette-armband-ohrringe"


def ids(items, acc):
    for i in items:
        acc.add(i["id"]); ids(i.get("items") or [], acc)
    return acc


def finde(items, titel):
    return next((i for i in items if i["title"].strip().lower() == titel.lower()), None)


def main():
    c = gql('query($h:String!){collectionByHandle(handle:$h){id resourcePublicationsCount{count}}}', {"h": HANDLE})["collectionByHandle"]
    if not c or c["resourcePublicationsCount"]["count"] < 6:
        print("⛔ Sammlung fehlt oder nicht in allen 6 Kanälen — kein Menüpunkt"); return 1
    m = _menu_lesen(); vorher = _zaehle_items(m["items"]); items = _als_input(m["items"])
    schon = [i for i in ids(m["items"], set())]  # nur zum Zählen
    if any((i.get("resourceId") == c["id"]) for i in _flach(m["items"])):
        print("= steht schon im Menü"); return 0
    eltern = items
    for t in PFAD:
        e = finde(eltern, t)
        if not e: print(f"⛔ Menüpunkt «{t}» nicht gefunden"); return 1
        eltern = e["items"]
    pos = len(eltern)
    for k, i in enumerate(eltern):
        if (i.get("url") or "").rstrip("/").endswith(f"/collections/{NACH}"): pos = k + 1; break
    eltern.insert(pos, {"title": TITEL, "type": "COLLECTION", "resourceId": c["id"], "items": []})
    print(f"+ «{TITEL}» → {' › '.join(PFAD)} an Position {pos + 1} von {len(eltern)} · Menü vorher {vorher} Einträge" + ("" if SCHARF else " · DRY"))
    if not SCHARF: return 0
    sich = os.path.join(REPO, "dropship", f"menu_backup_{datetime.now(timezone.utc):%Y-%m-%d_%H%M}_vor_silberfarben.json")
    json.dump(m, open(sich, "w"), ensure_ascii=False, indent=1); print("Sicherung:", os.path.relpath(sich, REPO))
    r = gql('mutation($id:ID!,$t:String!,$h:String,$items:[MenuItemUpdateInput!]!){menuUpdate(id:$id,title:$t,handle:$h,items:$items){menu{id} userErrors{field message}}}',
            {"id": m["id"], "t": m["title"], "h": m["handle"], "items": items})["menuUpdate"]
    if r["userErrors"]: print("⛔ menuUpdate:", r["userErrors"]); return 1
    n = _menu_lesen(); nachher = _zaehle_items(n["items"])
    verloren = ids(m["items"], set()) - ids(n["items"], set())
    ziel = [i for i in _flach(n["items"]) if i.get("resourceId") == c["id"]]
    print(f"Menü nachher: {nachher} (vorher {vorher}, erwartet {vorher + 1}) · verlorene IDs: {len(verloren)} · neuer Eintrag: {[(z['title'], z['url']) for z in ziel]}")
    return 0 if (nachher == vorher + 1 and not verloren and len(ziel) == 1) else 1


def _flach(items):
    for i in items:
        yield i
        yield from _flach(i.get("items") or [])


if __name__ == "__main__":
    sys.exit(main())
