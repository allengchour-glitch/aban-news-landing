#!/usr/bin/env python3
"""menue_anschluss_mp3.py — Unterpunkt «Bluetooth + MP3» unter Elektronik › Nach Anschluss (04.12.2026, Betreiber «su hr bloototh gerät mit mp3»).

Ergänzt menue_anschluss.py (der legt «Nach Anschluss» einmalig an und bricht ab, wenn der Hub schon im Menü steht). Hier: genau EIN neuer Unterpunkt
direkt nach «Bluetooth», Ziel = Sammlung `bluetooth-mp3-geraete` (Tags anschluss-bluetooth UND funktion-mp3; Definition: automation/anschluss_seiten.py KOMBI).

  python3 automation/menue_anschluss_mp3.py            # DRY
  SCHARF=1 python3 automation/menue_anschluss_mp3.py   # Sicherung nach dropship/, menuUpdate, Rücklesen (+1 Eintrag, 0 verlorene IDs)
Rücknahme: Eintrag im Shopify-Admin (Navigation › Hauptmenü) löschen oder die Sicherung dropship/menu_backup_*_vor_anschluss_mp3.json einspielen.
"""
import json, os, sys
from datetime import datetime, timezone

HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
from kollektion_accessoires_fix import _menu_lesen, _als_input, _zaehle_items, gql  # noqa: E402

SCHARF = os.environ.get("SCHARF") == "1"
HUB_HANDLE, KIND = "elektronik-nach-anschluss", ("Bluetooth + MP3", "bluetooth-mp3-geraete")
NACH_HANDLE = "bluetooth-geraete"


def ids(items, acc):
    for i in items:
        acc.add(i["id"]); ids(i.get("items") or [], acc)
    return acc


def flach(items):
    for i in items:
        yield i
        yield from flach(i.get("items") or [])


def sammlung(handle):
    return gql('query($h:String!){collectionByHandle(handle:$h){id resourcePublicationsCount{count}}}', {"h": handle})["collectionByHandle"]


def main():
    hub, kind, davor = sammlung(HUB_HANDLE), sammlung(KIND[1]), sammlung(NACH_HANDLE)
    if not hub or not kind or kind["resourcePublicationsCount"]["count"] < 6:
        print("⛔ Hub oder Sammlung fehlt bzw. nicht in 6 Kanälen"); return 1
    m = _menu_lesen(); vorher = _zaehle_items(m["items"])
    if any(i.get("resourceId") == kind["id"] for i in flach(m["items"])):
        print("= «Bluetooth + MP3» steht schon im Menü"); return 0
    items = _als_input(m["items"])
    # Hub im Eingabebaum suchen (resourceId bleibt in _als_input erhalten)
    ziel = next((i for i in flach(items) if i.get("resourceId") == hub["id"]), None)
    if not ziel: print("⛔ Menüpunkt «Nach Anschluss» nicht gefunden — erst menue_anschluss.py"); return 1
    pos = len(ziel["items"])
    for k, i in enumerate(ziel["items"]):
        if davor and i.get("resourceId") == davor["id"]: pos = k + 1; break
    ziel["items"].insert(pos, {"title": KIND[0], "type": "COLLECTION", "resourceId": kind["id"], "items": []})
    print(f"+ «{KIND[0]}» unter «Nach Anschluss» an Position {pos + 1} von {len(ziel['items'])} · Menü vorher {vorher} Einträge" + ("" if SCHARF else " (DRY)"))
    if not SCHARF: return 0
    sich = os.path.join(REPO, "dropship", f"menu_backup_{datetime.now(timezone.utc):%Y-%m-%d_%H%M}_vor_anschluss_mp3.json")
    json.dump(m, open(sich, "w"), ensure_ascii=False, indent=1); print("Sicherung:", os.path.relpath(sich, REPO))
    r = gql('mutation($id:ID!,$t:String!,$h:String,$items:[MenuItemUpdateInput!]!){menuUpdate(id:$id,title:$t,handle:$h,items:$items){menu{id} userErrors{field message}}}',
            {"id": m["id"], "t": m["title"], "h": m["handle"], "items": items})["menuUpdate"]
    if r["userErrors"]: print("⛔ menuUpdate:", r["userErrors"]); return 1
    n = _menu_lesen(); nachher = _zaehle_items(n["items"])
    verloren = ids(m["items"], set()) - ids(n["items"], set())
    neu = [i for i in flach(n["items"]) if i.get("resourceId") == kind["id"]]
    print(f"Menü nachher: {nachher} (vorher {vorher}, erwartet {vorher + 1}) · verlorene IDs: {len(verloren)} · neue Einträge: {len(neu)}")
    return 0 if (nachher == vorher + 1 and not verloren and len(neu) == 1) else 1


if __name__ == "__main__":
    sys.exit(main())
