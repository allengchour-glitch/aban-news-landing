#!/usr/bin/env python3
"""menue_leere_entfernen.py — Hauptmenü-Einträge, die auf LEERE Kollektionen zeigen, aus dem Menü nehmen (01.12.2026, «weiter verb. alles mögliche»).

ANLASS: Der Aufseher meldete «LEERE-KOLLEKTIONEN: 2 leere Kollektionen im Onlineshop». `koll_leer_heilen` (301 + Abmelden) übersprang beide mit
«im Menü oder Menü unlesbar» — mit Absicht, denn eine Kollektion, die im Menü steht, wird nicht ohne den Menüeintrag abgemeldet. Gleichzeitig war genau das
der schlechteste Zustand: Hauptmenü → Highlights → «EU-Lager» (300 Produkte, alle DRAFT) und Herbst & Übergang → «🍂 Herbst-Favoriten» (0 Produkte) führten
Besucherinnen auf eine Seite «Keine Produkte gefunden». Dieses Werkzeug nimmt NUR solche Einträge heraus; danach darf der Heiler die Seite umleiten.

SICHERHEITEN (Muster `menue_merkliste_fuss` / `kollektion_accessoires_fix`: menuUpdate mit ALLEN Einträgen, IDs erhalten, Sicherung, Rücklesen):
  · Nur die genannten Handles; die Kollektion muss EXAKT 0 aktive Produkte haben (Nachmessung unmittelbar vorher, `kollektion_leer.aktive`),
    sonst bleibt der Eintrag stehen. Ein Eintrag mit Unterpunkten wird nie entfernt (meldet nur).
  · DRY ist Vorgabe; SCHARF=1 schreibt: Sicherung nach dropship/menu_backup_<Zeit>_vor_leere_entfernen.json → menuUpdate → Rücklesen:
    Eintragszahl = vorher − entfernt, verlorene IDs = genau die entfernten, kein Eintrag mehr auf die Handles. Exit 1 bei jeder Abweichung.
  · Zurück: Eintrag im Menü neu anlegen (Titel/URL stehen in der Sicherung) — die Kollektion selbst bleibt unangetastet.

  python3 automation/menue_leere_entfernen.py eu-lager-schnell herbst-favoriten            # DRY
  SCHARF=1 python3 automation/menue_leere_entfernen.py eu-lager-schnell herbst-favoriten   # schreiben
  python3 automation/menue_leere_entfernen.py --selbsttest
"""
import json
import os
import sys
from datetime import datetime, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
SCHARF = os.environ.get("SCHARF") == "1"


def handle_von(url):
    """/collections/<h>[?…] (relativ oder absolut) → dekodierter Handle, sonst None."""
    from koll_leer_heilen import norm_handle
    u = url or ""
    if "/collections/" not in u:
        return None
    return norm_handle(u.split("/collections/", 1)[1].split("?")[0].split("#")[0].strip("/").split("/")[0])


def finde(items, handles, pfad=()):
    """→ [(Pfad, Eintrag)] aller Menüeinträge (jede Tiefe), die auf einen der Handles zeigen."""
    out = []
    for i in items:
        here = pfad + (i["title"],)
        if handle_von(i.get("url")) in handles:
            out.append((here, i))
        out += finde(i.get("items") or [], handles, here)
    return out


def entferne(items, ids):
    """Baum ohne die Einträge mit diesen IDs (rekursiv, Reihenfolge der übrigen bleibt)."""
    out = []
    for i in items:
        if i["id"] in ids:
            continue
        j = dict(i)
        j["items"] = entferne(i.get("items") or [], ids)
        out.append(j)
    return out


def alle_ids(items, acc=None):
    acc = set() if acc is None else acc
    for i in items:
        acc.add(i["id"])
        alle_ids(i.get("items") or [], acc)
    return acc


def selbsttest():
    f = []
    baum = [{"id": "1", "title": "A", "url": "/collections/a", "items": [
                {"id": "2", "title": "leer", "url": "/collections/leer?x=1", "items": []},
                {"id": "3", "title": "voll", "url": "https://luxestyle.ch/collections/voll", "items": []}]},
            {"id": "4", "title": "B", "url": "/pages/b", "items": [
                {"id": "5", "title": "🍂 leer2", "url": "/collections/%F0%9F%8D%82-leer2", "items": []}]}]
    t = finde(baum, {"leer", "🍂-leer2"})
    if [p for p, _ in t] != [("A", "leer"), ("B", "🍂 leer2")]:
        f.append(f"finde: {[p for p, _ in t]}")
    neu = entferne(baum, {"2", "5"})
    if alle_ids(neu) != {"1", "3", "4"} or [i["id"] for i in neu[0]["items"]] != ["3"]:
        f.append(f"entferne: {alle_ids(neu)}")
    if alle_ids(baum) - alle_ids(neu) != {"2", "5"}:
        f.append("verlorene IDs")
    if handle_von("/pages/x") is not None or handle_von("https://luxestyle.ch/collections/voll/") != "voll":
        f.append("handle_von")
    if f:
        print("SELBSTTEST FEHLER:", *f, sep="\n  ")
        return 1
    print("SELBSTTEST OK (menue_leere_entfernen, 4 Prüfungen)")
    return 0


def main(handles):
    from kollektion_accessoires_fix import _menu_lesen, _als_input, _zaehle_items, gql
    import kollektion_leer as kl
    from koll_leer_heilen import norm_handle
    handles = {norm_handle(h) for h in handles}
    m = _menu_lesen()
    vorher = _zaehle_items(m["items"])
    treffer = finde(m["items"], handles)
    if not treffer:
        print(f"Menü «{m['handle']}»: kein Eintrag auf {sorted(handles)} — nichts zu tun")
        return 0
    entfernen = set()
    for pfad, it in treffer:
        h = handle_von(it.get("url"))
        c = (gql('query($h:String!){collectionByHandle(handle:$h){id}}', {"h": h}) or {}).get("collectionByHandle")
        akt = kl.aktive(c["id"]) if c else None        # None = Lesefehler zählt nie als leer; fehlende Kollektion → Eintrag ist ohnehin tot
        if it.get("items"):
            print(f"  ⏸ {' > '.join(pfad)} hat Unterpunkte — bleibt (nur melden)")
        elif c and akt != 0:
            print(f"  ⏸ {' > '.join(pfad)} → /collections/{h}: {akt} aktive Produkte (nicht leer oder nicht lesbar) — bleibt")
        else:
            print(f"  ✂️  {' > '.join(pfad)} → /collections/{h}: {'Kollektion fehlt' if not c else '0 aktive Produkte'} — Eintrag wird entfernt")
            entfernen.add(it["id"])
    if not entfernen:
        return 0
    print(f"Menü «{m['handle']}» vorher: {vorher} Einträge · entfernen: {len(entfernen)}" + ("" if SCHARF else " · DRY (SCHARF=1 schreibt)"))
    if not SCHARF:
        return 0
    sich = os.path.join(REPO, "dropship", f"menu_backup_{datetime.now(timezone.utc):%Y-%m-%d_%H%M}_vor_leere_entfernen.json")
    json.dump(m, open(sich, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    items = _als_input(entferne(m["items"], entfernen))
    r = gql('mutation($id:ID!,$t:String!,$h:String,$items:[MenuItemUpdateInput!]!){menuUpdate(id:$id,title:$t,handle:$h,items:$items){menu{id} userErrors{field message}}}',
            {"id": m["id"], "t": m["title"], "h": m["handle"], "items": items})["menuUpdate"]
    if r["userErrors"]:
        print("  ⛔ menuUpdate:", r["userErrors"])
        return 1
    n = _menu_lesen()
    nachher = _zaehle_items(n["items"])
    verloren = alle_ids(m["items"]) - alle_ids(n["items"])
    noch = finde(n["items"], handles & {handle_von(it.get("url")) for _, it in treffer if it["id"] in entfernen})
    ok = nachher == vorher - len(entfernen) and verloren == entfernen and not noch
    print(f"Menü nachher: {nachher} (erwartet {vorher - len(entfernen)}) · verlorene IDs: {len(verloren)} (erwartet {len(entfernen)}) · "
          f"Reste auf die Handles: {len(noch)} · Sicherung {os.path.relpath(sich, REPO)} · {'OK' if ok else '⛔ ABWEICHUNG'}")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not args:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(args))
