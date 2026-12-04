#!/usr/bin/env python3
"""menue_anschluss.py — «Nach Anschluss» ins Hauptmenü hängen: Elektronik › Nach Anschluss › Bluetooth · WLAN · USB-C · HDMI · AUX (04.12.2026).

Gehört zu automation/anschluss_seiten.py (Seiten `bluetooth-geraete`, `wlan-geraete`, `usb-c-anschluss`, `hdmi-anschluss`, `aux-klinke-anschluss`, Sammel-Seite
`elektronik-nach-anschluss`). Verfahren wie menue_silberfarben.py (menuUpdate mit ALLEN Einträgen, IDs erhalten, Sicherung im Repo, Rücklesen). Die Cinch-Seite (3 Produkte)
steht nur auf der Sammel-Seite, nicht im Menü; Seiten ab 12 Produkten kommen ins Menü.

  python3 automation/menue_anschluss.py            # DRY
  SCHARF=1 python3 automation/menue_anschluss.py   # Sicherung nach dropship/, menuUpdate, Rücklesen (+6 Einträge, 0 verlorene IDs)
Rücknahme: Eintrag «Nach Anschluss» im Shopify-Admin (Navigation › Hauptmenü) löschen oder die Sicherung dropship/menu_backup_*_vor_anschluss.json einspielen.
"""
import json, os, sys
from datetime import datetime, timezone

HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
from kollektion_accessoires_fix import _menu_lesen, _als_input, _zaehle_items, gql  # noqa: E402

SCHARF = os.environ.get("SCHARF") == "1"
ELTERN, NACH = "Elektronik", "/collections/kopfhoerer-audio"
HUB = ("Nach Anschluss", "elektronik-nach-anschluss")
KINDER = [("Bluetooth", "bluetooth-geraete"), ("WLAN & WiFi", "wlan-geraete"), ("USB-C", "usb-c-anschluss"), ("HDMI", "hdmi-anschluss"), ("AUX & Klinke (3,5 mm)", "aux-klinke-anschluss")]


def ids(items, acc):
    for i in items:
        acc.add(i["id"]); ids(i.get("items") or [], acc)
    return acc


def flach(items):
    for i in items:
        yield i
        yield from flach(i.get("items") or [])


def sammlung_id(handle):
    c = gql('query($h:String!){collectionByHandle(handle:$h){id resourcePublicationsCount{count}}}', {"h": handle})["collectionByHandle"]
    return c["id"] if c and c["resourcePublicationsCount"]["count"] >= 6 else None


def main():
    hub_id = sammlung_id(HUB[1])
    kinder = [(t, sammlung_id(h)) for t, h in KINDER]
    if not hub_id or any(i is None for _, i in kinder):
        print("⛔ Sammlung fehlt oder nicht in 6 Kanälen:", [h for (t, h), (_, i) in zip(KINDER, kinder) if i is None] or HUB[1]); return 1
    m = _menu_lesen(); vorher = _zaehle_items(m["items"]); items = _als_input(m["items"])
    if any(i.get("resourceId") == hub_id for i in flach(m["items"])):
        print("= «Nach Anschluss» steht schon im Menü"); return 0
    el = next((i for i in items if i["title"].strip().lower().startswith(ELTERN.lower())), None)
    if not el: print("⛔ Menüpunkt «Elektronik» nicht gefunden"); return 1
    pos = len(el["items"])
    for k, i in enumerate(el["items"]):
        if (i.get("url") or "").rstrip("/").endswith(NACH): pos = k + 1; break
    el["items"].insert(pos, {"title": HUB[0], "type": "COLLECTION", "resourceId": hub_id,
                             "items": [{"title": t, "type": "COLLECTION", "resourceId": i, "items": []} for t, i in kinder]})
    print(f"+ «{HUB[0]}» mit {len(kinder)} Unterpunkten → Elektronik an Position {pos + 1} von {len(el['items'])} · Menü vorher {vorher} Einträge" + ("" if SCHARF else " · DRY"))
    if not SCHARF: return 0
    sich = os.path.join(REPO, "dropship", f"menu_backup_{datetime.now(timezone.utc):%Y-%m-%d_%H%M}_vor_anschluss.json")
    json.dump(m, open(sich, "w"), ensure_ascii=False, indent=1); print("Sicherung:", os.path.relpath(sich, REPO))
    r = gql('mutation($id:ID!,$t:String!,$h:String,$items:[MenuItemUpdateInput!]!){menuUpdate(id:$id,title:$t,handle:$h,items:$items){menu{id} userErrors{field message}}}',
            {"id": m["id"], "t": m["title"], "h": m["handle"], "items": items})["menuUpdate"]
    if r["userErrors"]: print("⛔ menuUpdate:", r["userErrors"]); return 1
    n = _menu_lesen(); nachher = _zaehle_items(n["items"])
    verloren = ids(m["items"], set()) - ids(n["items"], set())
    neu = [i for i in flach(n["items"]) if i.get("resourceId") in {hub_id} | {i2 for _, i2 in kinder}]
    print(f"Menü nachher: {nachher} (vorher {vorher}, erwartet {vorher + 1 + len(kinder)}) · verlorene IDs: {len(verloren)} · neue Einträge: {len(neu)} {[x['title'] for x in neu]}")
    return 0 if (nachher == vorher + 1 + len(kinder) and not verloren and len(neu) == 1 + len(kinder)) else 1


if __name__ == "__main__":
    sys.exit(main())
