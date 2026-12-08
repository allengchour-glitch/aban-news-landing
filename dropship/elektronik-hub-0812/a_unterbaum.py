#!/usr/bin/env python3
"""a_unterbaum.py — Auftrag A (08.12.2026), NUR LESEN: Menü-Teilbaum «Elektronik» (main-menu) + Regeln jeder Kollektion darin.
Schreibt dropship/elektronik-hub-0812/a_unterbaum.json: {stand, hub:{id,handle,rules,applied_disjunctively,updatedAt}, kollektionen:[{handle,titel,pfad,id,smart,regeln,anzahl_admin,sortOrder}]}.
Aufruf: python3 dropship/elektronik-hub-0812/a_unterbaum.py
"""
import json, os, re, sys, time, datetime as dt
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "automation"))
from shop_gql import gql   # liest /tmp/cj_shop_token.txt (Admin-Token, gleicher Helfer wie tools/shop_gql.py laut Auftrag; tools/shop_gql.py existiert im Zweig nicht)

HUB = "elektronik-technik"
HUB_ID = "gid://shopify/Collection/689681006977"


def handle_aus_url(url):
    m = re.search(r"/collections/([^/?#]+)", url or "")
    import urllib.parse
    return urllib.parse.unquote(m.group(1)) if m else None


def lies_menue():
    d = gql('''{ menus(first:30){ nodes{ handle items{ title url type items{ title url type items{ title url type items{ title url type items{ title url type } } } } } } } }''')
    main = next(m for m in d["data"]["menus"]["nodes"] if m["handle"] == "main-menu")
    return main["items"]


def teilbaum(items):
    """Liste (handle, titel, pfad) im Teilbaum des Hauptmenüpunkts «Elektronik» (Reihenfolge des Menüs, Mehrfachnennungen bleiben als zusätzliche Pfade)."""
    out = []

    def geh(it, pfad):
        h = handle_aus_url(it.get("url"))
        p = pfad + [it["title"].strip()]
        if h:
            out.append((h, it["title"].strip(), " › ".join(p)))
        for c in it.get("items") or []:
            geh(c, p)
    for it in items:
        if it["title"].strip() == "Elektronik":
            geh(it, [])
    return out


def lies_kollektion(handle):
    d = gql('query($h:String!){collectionByIdentifier(identifier:{handle:$h}){id handle title sortOrder updatedAt ruleSet{appliedDisjunctively rules{column relation condition}} productsCount{count}}}', {"h": handle})
    return d["data"]["collectionByIdentifier"]


def main():
    items = lies_menue()
    tb = teilbaum(items)
    eindeutig = {}
    for h, t, p in tb:
        e = eindeutig.setdefault(h, {"handle": h, "titel": t, "pfade": []})
        e["pfade"].append(p)
    ergebnis = []
    for h, e in eindeutig.items():
        c = lies_kollektion(h)
        if not c:
            ergebnis.append({**e, "fehler": "Kollektion nicht gefunden"})
            continue
        rs = c.get("ruleSet")
        ergebnis.append({**e, "id": c["id"], "smart": bool(rs), "angewandt_oder": (rs or {}).get("appliedDisjunctively"),
                         "regeln": (rs or {}).get("rules"), "anzahl_admin": (c.get("productsCount") or {}).get("count"),
                         "sortOrder": c.get("sortOrder"), "updatedAt": c.get("updatedAt")})
        time.sleep(0.15)
    hub = lies_kollektion(HUB)
    aus = {"stand": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"),
           "hub": {"id": hub["id"], "handle": HUB, "titel": hub["title"], "updatedAt": hub["updatedAt"], "anzahl_admin": hub["productsCount"]["count"],
                   "angewandt_oder": hub["ruleSet"]["appliedDisjunctively"], "regeln": hub["ruleSet"]["rules"]},
           "menue_punkte": len(tb), "kollektionen": ergebnis}
    ziel = os.path.join(HIER, "a_unterbaum.json")
    with open(ziel + ".tmp", "w", encoding="utf-8") as f:
        json.dump(aus, f, ensure_ascii=False, indent=1)
    os.replace(ziel + ".tmp", ziel)
    smart = sum(1 for k in ergebnis if k.get("smart"))
    print(f"Menüpunkte im Teilbaum: {len(tb)}, eindeutige Kollektionen: {len(ergebnis)}, davon smart {smart}, manuell {len(ergebnis) - smart}")
    spalten = {}
    for k in ergebnis:
        for r in k.get("regeln") or []:
            spalten[(r["column"], r["relation"])] = spalten.get((r["column"], r["relation"]), 0) + 1
    print("Regelspalten/Relationen:", spalten)


if __name__ == "__main__":
    main()
