#!/usr/bin/env python3
"""a_hauptmenue.py — Auftrag A (08.12.2026), NUR LESEN: ALLE Kollektionen des Hauptmenüs (main-menu) samt Regeln → a_hauptmenue.json.
Gebraucht für die zweite Waisen-Zahl: «steht in IRGENDEINER Kollektion des Hauptmenüs» (nicht nur im Teilbaum Elektronik), z. B. klassische Uhren → Menüpunkt «Uhren».
Aufruf: python3 dropship/elektronik-hub-0812/a_hauptmenue.py
"""
import json, os, re, sys, time, urllib.parse, datetime as dt
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "automation"))
from shop_gql import gql


def handle_aus_url(url):
    m = re.search(r"/collections/([^/?#]+)", url or "")
    return urllib.parse.unquote(m.group(1)) if m else None


def main():
    d = gql('''{ menus(first:30){ nodes{ handle items{ title url items{ title url items{ title url items{ title url items{ title url } } } } } } } }''')
    main_ = next(m for m in d["data"]["menus"]["nodes"] if m["handle"] == "main-menu")
    pfade = {}

    def geh(it, wurzel):
        h = handle_aus_url(it.get("url"))
        if h:
            pfade.setdefault(h, set()).add(wurzel)
        for c in it.get("items") or []:
            geh(c, wurzel)
    for it in main_["items"]:
        geh(it, it["title"].strip())
    handles = sorted(pfade)
    ergebnis = {}
    for i in range(0, len(handles), 12):
        teil = handles[i:i + 12]
        q = "query{" + " ".join(f'c{j}: collectionByIdentifier(identifier:{{handle:{json.dumps(h)}}}){{ id handle title ruleSet{{ appliedDisjunctively rules{{ column relation condition }} }} }}' for j, h in enumerate(teil)) + "}"
        r = gql(q)["data"]
        for j, h in enumerate(teil):
            c = r.get(f"c{j}")
            ergebnis[h] = (None if not c else {"id": c["id"], "titel": c["title"], "smart": bool(c.get("ruleSet")),
                                               "angewandt_oder": (c.get("ruleSet") or {}).get("appliedDisjunctively"), "regeln": (c.get("ruleSet") or {}).get("rules")})
        time.sleep(0.2)
    aus = {"stand": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "kollektionen": {h: {**(ergebnis[h] or {"fehler": "nicht gefunden"}), "wurzeln": sorted(pfade[h])} for h in handles}}
    ziel = os.path.join(HIER, "a_hauptmenue.json")
    with open(ziel + ".tmp", "w", encoding="utf-8") as f:
        json.dump(aus, f, ensure_ascii=False)
    os.replace(ziel + ".tmp", ziel)
    smart = sum(1 for v in aus["kollektionen"].values() if v.get("smart"))
    fehl = [h for h, v in aus["kollektionen"].items() if v.get("fehler")]
    spalten = {}
    for v in aus["kollektionen"].values():
        for r in v.get("regeln") or []:
            spalten[(r["column"], r["relation"])] = spalten.get((r["column"], r["relation"]), 0) + 1
    print(f"Hauptmenü: {len(handles)} Kollektionen, smart {smart}, manuell {len(handles) - smart - len(fehl)}, nicht gefunden {len(fehl)} {fehl[:5]}")
    print("Regelspalten/Relationen:", spalten)


if __name__ == "__main__":
    main()
