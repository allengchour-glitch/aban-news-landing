#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""menue_regale_0612.py — zwei Regale ins Hauptmenü hängen und einen unehrlichen Menü-/Kollektionstitel richtigstellen (06.12.2026, «ich_jetzt»-Inventar).

BEFUND (Admin-API 06.12.):
  · Die Regale «Streetwear & Grafik-Looks» (streetwear-grafik, 293 Produkte) und «Glamour & Glitzer» (glamour-glitzer, 87) sind veröffentlicht (Onlineshop + App-Kanal) und stehen als
    Reihen auf der Startseite, kommen aber in KEINEM Menü vor (main-menu 21 Hauptpunkte / 786 Einträge, footer, customer-account-main-menu).
  · Die Kollektion «Luftreiniger & Klimageräte» (luftreiniger-klimageraete, 55 Produkte) verspricht Klimageräte; es gibt keines (Hälfte Mini-Geräte, 9 Heizlüfter, 4 Entfeuchter, 3 Kühlschrank-Geräte).
    Der SEO-Titel sagt es schon ehrlich («Luftreiniger, Heizlüfter & Entfeuchter kaufen»). UWG: ein Titel darf kein Sortiment versprechen, das es nicht gibt. Handle und URL bleiben.

WAS ES TUT (Trockenlauf ist Vorgabe, SCHARF=1 schreibt):
  1. main-menu frisch lesen, die zwei Regale als LETZTE Unterpunkte von «Highlights» einhängen (nur wenn ≥ 30 aktive Produkte, im Onlineshop UND Headless veröffentlicht, noch nicht im Menü);
  2. den Menüeintrag «Luftreiniger & Klimageräte» (Handle luftreiniger-klimageraete) in «Luftreiniger, Heizlüfter & Entfeuchter» umbenennen — nur den Titel;
  3. die Kollektion selbst umbenennen (collectionUpdate title) und die FR-Fassung neu registrieren («Purificateurs d'air, radiateurs soufflants & déshumidificateurs»).
  Sicherung (Menübaum + alte Kollektionstitel) nach dropship/menu_backup_<Zeit>_vor_regale_0612.json; menuUpdate ersetzt den ganzen Baum, darum Lesen und Schreiben unmittelbar nacheinander
  (andere Menü-Schreiber nicht gleichzeitig laufen lassen); Rücklesen: gleiche Zahl + 2, KEINE verlorenen IDs, neue Einträge am Ende von «Highlights», Titel umbenannt.

  python3 automation/menue_regale_0612.py                  # Trockenlauf
  SCHARF=1 python3 automation/menue_regale_0612.py         # schreibt
  SCHARF=1 python3 automation/menue_regale_0612.py --zurueck DATEI   # Menü UND Kollektionstitel aus der Sicherung zurück
  python3 automation/menue_regale_0612.py --selbsttest
"""
import copy
import json
import os
import sys
import time
from datetime import datetime, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
SCHARF = os.environ.get("SCHARF") == "1"

ELTERN = "Highlights"
NEU = [("Streetwear & Grafik-Looks", "streetwear-grafik"), ("Glamour & Glitzer", "glamour-glitzer")]
UMBENENNEN = {"handle": "luftreiniger-klimageraete", "alt": "Luftreiniger & Klimageräte", "neu": "Luftreiniger, Heizlüfter & Entfeuchter",
              "fr_neu": "Purificateurs d'air, radiateurs soufflants & déshumidificateurs"}


def handle_von(i):
    u = (i.get("url") or "")
    return u.split("/collections/", 1)[1].split("?")[0].strip("/") if "/collections/" in u else None


def alle_handles(items, acc=None):
    acc = set() if acc is None else acc
    for i in items:
        h = handle_von(i)
        if h:
            acc.add(h)
        alle_handles(i.get("items") or [], acc)
    return acc


def neu_einhaengen(items, eltern_titel, titel, handle):
    """Hängt «titel» als LETZTEN Unterpunkt unter den Hauptpunkt `eltern_titel`; False, wenn der Hauptpunkt fehlt."""
    punkt = next((i for i in items if (i.get("title") or "").strip() == eltern_titel), None)
    if not punkt:
        return False
    punkt.setdefault("items", []).append({"title": titel, "type": "HTTP", "url": f"/collections/{handle}", "items": []})
    return True


def umbenennen(items, handle, alt, neu):
    """Setzt den Titel jedes Eintrags mit diesem Handle und genau dem alten Titel; gibt die Zahl der Treffer zurück (Rekursion über alle Ebenen)."""
    n = 0
    for i in items:
        if handle_von(i) == handle and (i.get("title") or "") == alt:
            i["title"] = neu
            n += 1
        n += umbenennen(i.get("items") or [], handle, alt, neu)
    return n


def ids(items, acc=None):
    acc = set() if acc is None else acc
    for i in items:
        if i.get("id"):
            acc.add(i["id"])
        ids(i.get("items") or [], acc)
    return acc


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:100]!r} ≠ {str(soll)[:100]!r}")
    baum = [
        {"id": "m/1", "title": "Highlights", "type": "HTTP", "url": "/collections/bestseller", "items": [
            {"id": "m/11", "title": "Topseller", "type": "HTTP", "url": "/collections/bestseller", "items": []},
            {"id": "m/12", "title": "Viral-Hits", "type": "HTTP", "url": "/collections/viral-hits", "items": []}]},
        {"id": "m/2", "title": "Wohnen & Garten", "type": "HTTP", "url": "/collections/wohnen-dekoration", "items": [
            {"id": "m/21", "title": "Raumluft & Klima", "type": "COLLECTION", "url": "/en/collections/aroma-diffuser-duftlampen", "items": [
                {"id": "m/211", "title": "Luftreiniger & Klimageräte", "type": "COLLECTION", "url": "/en/collections/luftreiniger-klimageraete", "items": []}]}]},
        {"id": "m/3", "title": "Küche", "type": "HTTP", "url": "/collections/kueche-kochen", "items": []},
    ]
    vorher = copy.deepcopy(baum)
    gleich("Regal 1 eingehängt", neu_einhaengen(baum, "Highlights", "Streetwear & Grafik-Looks", "streetwear-grafik"), True)
    gleich("Regal 2 eingehängt", neu_einhaengen(baum, "Highlights", "Glamour & Glitzer", "glamour-glitzer"), True)
    gleich("beide am ENDE von Highlights, Reihenfolge bleibt", [i["title"] for i in baum[0]["items"]], ["Topseller", "Viral-Hits", "Streetwear & Grafik-Looks", "Glamour & Glitzer"])
    gleich("Neue Einträge: Link /collections/<handle>, leere Kinder", [(i["url"], i["items"]) for i in baum[0]["items"][2:]], [("/collections/streetwear-grafik", []), ("/collections/glamour-glitzer", [])])
    gleich("fehlender Hauptpunkt → False, nichts verändert", (neu_einhaengen(copy.deepcopy(baum), "Gibt es nicht", "x", "y"), baum[1] == vorher[1], baum[2] == vorher[2]), (False, True, True))
    teil = [{"id": "x/1", "title": "Mehr Highlights", "type": "HTTP", "url": "/collections/a", "items": []}, {"id": "x/2", "title": "Highlights", "type": "HTTP", "url": "/collections/b", "items": []}]
    neu_einhaengen(teil, "Highlights", "T", "t")
    gleich("Hauptpunkt nur bei GENAUEM Titel («Mehr Highlights» davor bleibt leer)", (len(teil[0]["items"]), len(teil[1]["items"])), (0, 1))
    gleich("Umbenennen: genau 1 Treffer", umbenennen(baum, UMBENENNEN["handle"], UMBENENNEN["alt"], UMBENENNEN["neu"]), 1)
    gleich("Umbenennen: Titel neu, ID/Typ/URL unverändert", (baum[1]["items"][0]["items"][0]["title"], baum[1]["items"][0]["items"][0]["id"], baum[1]["items"][0]["items"][0]["url"]),
           ("Luftreiniger, Heizlüfter & Entfeuchter", "m/211", "/en/collections/luftreiniger-klimageraete"))
    gleich("Umbenennen zweimal: 0 Treffer (idempotent)", umbenennen(baum, UMBENENNEN["handle"], UMBENENNEN["alt"], UMBENENNEN["neu"]), 0)
    gleich("Umbenennen: gleicher Handle, anderer Titel → unberührt", umbenennen(copy.deepcopy(vorher), UMBENENNEN["handle"], "Anderer Titel", "x"), 0)
    gleich("Umbenennen: anderer Handle, gleicher Titel → unberührt", umbenennen(copy.deepcopy(vorher), "anderer-handle", UMBENENNEN["alt"], "x"), 0)
    gleich("IDs: keine verloren, vier alte + nichts Neues mit ID", ids(vorher) - ids(baum), set())
    gleich("Handles: die zwei Regale sind jetzt im Menü", {"streetwear-grafik", "glamour-glitzer"} <= alle_handles(baum), True)
    gleich("handle_von: /en/-Präfix und Query", (handle_von({"url": "/en/collections/a?x=1"}), handle_von({"url": "/pages/b"}), handle_von({})), ("a", None, None))
    gleich("Neuer Kollektionstitel ist kürzer als 60 Zeichen und enthält kein «Klima»", (len(UMBENENNEN["neu"]) < 60, "klima" in UMBENENNEN["neu"].lower()), (True, False))
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


M_UPD = 'mutation($id:ID!,$t:String!,$h:String,$items:[MenuItemUpdateInput!]!){menuUpdate(id:$id,title:$t,handle:$h,items:$items){menu{id} userErrors{field message}}}'


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    from kollektion_accessoires_fix import _menu_lesen, _als_input, _zaehle_items, gql
    from menue_unterkat_ordnen import pruefe_ziel
    if "--zurueck" in sys.argv:
        sich = json.load(open(sys.argv[sys.argv.index("--zurueck") + 1], encoding="utf-8"))
        akt = _menu_lesen()
        if "menu" not in sich:
            print("Sicherung hat kein «menu» — Abbruch"); return 3
        r = gql(M_UPD, {"id": sich["menu"]["id"], "t": sich["menu"]["title"], "h": sich["menu"]["handle"], "items": _als_input(sich["menu"]["items"])})["menuUpdate"]
        print("MENÜ ZURÜCK:", r["userErrors"] or "ok")
        k = sich.get("kollektion")
        if k and SCHARF:
            r2 = gql('mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{message}}}', {"i": {"id": k["id"], "title": k["titel_alt"]}})["collectionUpdate"]
            print("KOLLEKTIONSTITEL ZURÜCK:", r2["userErrors"] or "ok")
        return 1 if r["userErrors"] else 0
    m = _menu_lesen()
    vorher_n, vorher_ids = _zaehle_items(m["items"]), ids(m["items"])
    items = _als_input(m["items"])
    drin = alle_handles(items)
    neu_n = 0
    for titel, handle in NEU:
        if handle in drin:
            print(f"  = «{titel}» steht schon im Menü"); continue
        n, grund = pruefe_ziel(gql, handle)[:2]   # 07.12.: pruefe_ziel liefert seit menue_unterkat_ordnen 3 Werte (n, grund, rid)
        if grund:
            print(f"  ⏭️ «{titel}» ({handle}): {grund} — nicht verlinkt"); continue
        if neu_einhaengen(items, ELTERN, titel, handle):
            neu_n += 1
            print(f"  + «{titel}» ({n} aktiv) → am Ende von «{ELTERN}»")
        else:
            print(f"  ⛔ Hauptpunkt «{ELTERN}» nicht gefunden")
    u = UMBENENNEN
    um_n = umbenennen(items, u["handle"], u["alt"], u["neu"])
    print(f"  Umbenennen «{u['alt']}» → «{u['neu']}»: {um_n} Menüeintrag(e)")
    koll = gql('query($h:String!){collectionByHandle(handle:$h){id title}}', {"h": u["handle"]})["collectionByHandle"]
    print(f"  Kollektion {u['handle']}: Titel jetzt {koll['title']!r}" + ("" if koll["title"] != u["alt"] else f" → {u['neu']!r}"))
    print(f"Menü vorher: {vorher_n} Einträge · geplant: +{neu_n}" + ("" if SCHARF else " · DRY"))
    if not SCHARF:
        return 0
    sich = os.path.join(REPO, "dropship", f"menu_backup_{datetime.now(timezone.utc):%Y-%m-%d_%H%M}_vor_regale_0612.json")
    json.dump({"menu": m, "kollektion": {"id": koll["id"], "handle": u["handle"], "titel_alt": koll["title"]}}, open(sich, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("  Sicherung:", os.path.relpath(sich, REPO))
    rc = 0
    if neu_n or um_n:
        r = gql(M_UPD, {"id": m["id"], "t": m["title"], "h": m["handle"], "items": items})["menuUpdate"]
        if r["userErrors"]:
            print("  ⛔ menuUpdate:", r["userErrors"]); return 1
        time.sleep(2)
        n = _menu_lesen()
        nachher_n, nachher_ids = _zaehle_items(n["items"]), ids(n["items"])
        verloren = vorher_ids - nachher_ids
        hl = next((i for i in n["items"] if i["title"].strip() == ELTERN), {"items": []})
        letzte = [i["title"] for i in hl["items"]][-len(NEU):] if neu_n == len(NEU) else None
        titel_ok = um_n == 0 or any(i["title"] == u["neu"] and handle_von(i) == u["handle"] for i in _flach(n["items"]))
        ok = nachher_n == vorher_n + neu_n and not verloren and titel_ok and (letzte is None or letzte == [t for t, _ in NEU])
        print(f"Menü nachher: {nachher_n} (vorher {vorher_n}, erwartet {vorher_n + neu_n}) · verlorene IDs: {len(verloren)} · Titel {'ok' if titel_ok else 'ABWEICHEND'} · Highlights-Ende {letzte}")
        rc = rc or (0 if ok else 2)
    if koll["title"] == u["alt"]:
        r = gql('mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{title} userErrors{message}}}', {"i": {"id": koll["id"], "title": u["neu"]}})["collectionUpdate"]
        if r["userErrors"]:
            print("  ⛔ collectionUpdate:", r["userErrors"]); return 2
        # FR-Fassung: nach der Änderung ist die alte «veraltet» — neu registrieren (Digest des NEUEN Quelltitels)
        time.sleep(2)
        tr = gql('query($id:ID!){translatableResource(resourceId:$id){translatableContent{key digest locale}}}', {"id": koll["id"]})["translatableResource"]
        digest = next((c["digest"] for c in tr["translatableContent"] if c["key"] == "title"), None)
        if digest:
            r3 = gql('mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{message}}}',
                     {"id": koll["id"], "t": [{"locale": "fr", "key": "title", "value": u["fr_neu"], "translatableContentDigest": digest}]})["translationsRegister"]
            print("  FR-Titel:", r3["userErrors"] or "registriert")
        lies = gql('query($h:String!){collectionByHandle(handle:$h){title translations(locale:"fr"){key value outdated}}}', {"h": u["handle"]})["collectionByHandle"]
        fr = next((t for t in lies["translations"] if t["key"] == "title"), {})
        ok_t = lies["title"] == u["neu"] and fr.get("value") == u["fr_neu"] and not fr.get("outdated")
        print(f"Kollektion nachher: {lies['title']!r} · FR {fr.get('value')!r} outdated={fr.get('outdated')} → {'ok' if ok_t else 'ABWEICHEND'}")
        rc = rc or (0 if ok_t else 2)
    return rc


def _flach(items):
    for i in items:
        yield i
        yield from _flach(i.get("items") or [])


if __name__ == "__main__":
    sys.exit(main())
