#!/usr/bin/env python3
"""tier_typ_heilen.py — Tierartikel mit falscher Warengruppe auf «Haustierbedarf» setzen (28.12.2026).

GEMESSEN am Export vom 27.12.: 150 von 67'262 aktiven Produkten nennen im Titel ein Tier als Benutzer («Plüschtier mit Sound für Hunde», «Trinkbrunnen
für Katzen»), stehen aber unter Spielzeug & Spiele (49), Taschen, Aufbewahrung, Sport …; 15 davon in der Kategorie «Kinderspielzeug». Regel, Ausnahmen
und Kanarien in data/tier_typ_regel.json; die CJ-Importer setzen die Gruppe seit heute selbst richtig (lib/tier_typ.mjs), dieser Lauf hält den Bestand.
Zweite Regel «aus_spielzeug»: «plüsch» im Titel machte beim Import aus Mänteln, Winterstiefeln, Handtaschen und Kostümen Kinderspielzeug (65 Produkte).
Ändert Warengruppe, Tags der falschen Gruppe und die Shopify-Kategorie (nur wenn sie nicht unter «Tiere» liegt). Sicherung dropship/_tier_typ_vorher.jsonl.
    python3 automation/tier_typ_heilen.py              # zeigt, ändert nichts
    SCHARF=1 python3 automation/tier_typ_heilen.py     # schreibt, liest zurück
    SCHARF=1 python3 automation/tier_typ_heilen.py --zurueck
    python3 automation/tier_typ_heilen.py --selbsttest
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
R = json.load(open(os.path.join(HIER, "data", "tier_typ_regel.json"), encoding="utf-8"))
TIER, NICHT = [re.compile(x) for x in R["tier"]], re.compile(R["nicht"])
EXPORT = os.environ.get("EXPORT", "/tmp/versprechen_export.jsonl")
VORHER = os.path.join(REPO, "dropship", "_tier_typ_vorher.jsonl")
ZIEL = "gid://shopify/TaxonomyCategory/ap-2"
SCHARF = os.environ.get("SCHARF") == "1"


S = R["aus_spielzeug"]
ECHT, ZEILEN = re.compile(S["echt"]), [(re.compile(a), b) for a, b in S["zeilen"]]


def ist_tier(t):
    return any(r.search(t or "") for r in TIER) and not NICHT.search(t or "")


def neue_tags(typ, tags):
    weg = set(R["tags_weg"].get(typ, []))
    n = [t for t in tags if t.lower() not in weg]
    return n + [t for t in R["tags_dazu"] if t not in {x.lower() for x in n}]


def aus_spielzeug(titel, tags=()):
    """→ richtige Gruppe, wenn die Ware kein Spielzeug ist, sonst None"""
    if ECHT.search(titel or ""):
        return None
    z = next((b for r, b in ZEILEN if r.search(titel or "")), None)
    s = [t for t in tags if t.startswith("sort-")]
    return "Herrenmode" if z == "Damenmode" and any(t.startswith("sort-herren-") for t in s) and not any(t.startswith("sort-damen-") for t in s) else z


A = R["aus_tier"]
A_ZEILEN, A_WEG = [(re.compile(a), b) for a, b in A["zeilen"]], re.compile(A["tags_weg"], re.I)


def aus_tier(titel):
    """Tiermotiv ist kein Tierartikel → richtige Gruppe, None wenn der Titel ein Tier als Nutzer nennt"""
    if any(r.search(titel or "") for r in TIER):
        return None
    return next((b for r, b in A_ZEILEN if r.search(titel or "")), None)


def tags_aus_tier(z, tags):
    n = [t for t in tags if not A_WEG.search(t)]
    return n + [t for t in A["tags_dazu"].get(z, []) if t not in {x.lower() for x in n}]


def warengruppe(titel, typ, tags):
    """→ (Gruppe, Tags) oder None, wenn nichts zu ändern ist"""
    if typ != R["typ"] and ist_tier(titel):
        return R["typ"], neue_tags(typ, tags)
    if typ == R["typ"]:
        z = aus_tier(titel)
        return (z, tags_aus_tier(z, tags)) if z else None
    if typ == S["von"]:
        z = aus_spielzeug(titel, tags)
        if z:
            return z, [t for t in tags if t.lower() not in S["tags_weg"]]
    return None


def selbsttest():
    f = [f"{t!r} → {ist_tier(t)} statt {s}" for t, s in R["kanarien"] if ist_tier(t) != s]
    n = neue_tags("Spielzeug & Spiele", ["cj-real", "Spielzeug", "kinder", "haustier"])
    if n != ["cj-real", "haustier", "pet"]:
        f.append(f"Tags: {n}")
    f += [f"{t!r} → {aus_spielzeug(t)} statt {s}" for t, s in S["kanarien"] if aus_spielzeug(t) != s]
    f += [f"{t!r} → {aus_tier(t)} statt {s}" for t, s in A["kanarien"] if aus_tier(t) != s]
    if warengruppe("Malen nach Zahlen, Katze", R["typ"], ["cj-real", "Katze", "kat-katzen", "sort-tier-naepfe", "sort-malen-nach-zahlen-sets"]) != ("Basteln & DIY", ["cj-real", "sort-malen-nach-zahlen-sets", "basteln"]):
        f.append("Tags beim Verlassen von Haustierbedarf")
    if aus_spielzeug("Plüschpullover mit Spinne", ["sort-herren-pullover-fleece"]) != "Herrenmode" or warengruppe("Plüschtier Hase", S["von"], ["spielzeug"]) is not None or warengruppe("Plüschschal", "Accessoires", []) is not None:
        f.append("warengruppe()")
    for x in f:
        print("  FAIL", x)
    n = len(R["kanarien"]) + len(S["kanarien"]) + len(A["kanarien"]) + 3
    print(f"TIER-TYP Selbsttest: {n - len(f)}/{n}")
    return not f


def main():
    from kaufwille_zeile import gql
    from kategorie_wache import TABELLE
    M = "mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{productType tags category{id}} userErrors{message}}}"
    if "--zurueck" in sys.argv:
        for l in open(VORHER, encoding="utf-8"):
            z = json.loads(l)
            if SCHARF:
                print(z["title"], gql(M, {"p": {"id": z["id"], "productType": z["typ"], "tags": z["tags"], "category": z["kat"]}})["productUpdate"]["userErrors"] or "zurück")
            else:
                print("DRY", z["title"], "→", z["typ"])
        return 0
    if not selbsttest():
        return 2
    if not os.path.exists(EXPORT) or time.time() - os.path.getmtime(EXPORT) > 3 * 86400:
        print("TIER-TYP: unklar (Katalog-Export fehlt oder ist älter als 3 Tage)")
        return 0
    ids = []
    for l in open(EXPORT, encoding="utf-8"):
        p = json.loads(l)
        if "descriptionHtml" in p and warengruppe(p["title"], p.get("productType") or "", p.get("tags") or []):
            ids.append(p["id"])
    ok = fehl = 0
    for i in range(0, len(ids), 50):
        for p in gql("query($i:[ID!]!){nodes(ids:$i){... on Product{id title status productType tags category{id}}}}", {"i": ids[i:i + 50]})["nodes"]:
            w = p and p["status"] == "ACTIVE" and warengruppe(p["title"], p["productType"], p["tags"])
            if not w:
                continue
            kat = (p["category"] or {}).get("id")
            e = {"id": p["id"], "productType": w[0], "tags": w[1]}
            if w[0] == R["typ"] and (not kat or "/ap-" not in kat):
                e["category"] = ZIEL
            elif ("/tg-" in (kat or "") or (p["productType"] == R["typ"] and "/ap-" in (kat or ""))) and w[0] in TABELLE:                 # Shopify-Kategorie sagt noch «Toys & Games»
                e["category"] = "gid://shopify/TaxonomyCategory/" + TABELLE[w[0]]
            if not SCHARF:
                ok += 1
                print(f"  {p['productType'][:20]:20} → {w[0][:22]:22} {p['title'][:60]:60} {'+Kategorie' if 'category' in e else ''}")
                continue
            with open(VORHER, "a", encoding="utf-8") as f:
                f.write(json.dumps({"id": p["id"], "title": p["title"], "typ": p["productType"], "tags": p["tags"], "kat": kat, "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, ensure_ascii=False) + "\n")
            r = gql(M, {"p": e})["productUpdate"]
            q = r["product"] or {}
            if r["userErrors"] or q.get("productType") != w[0] or sorted(t.lower() for t in q["tags"]) != sorted({t.lower() for t in e["tags"]}):
                fehl += 1
                print("  ⛔", p["title"], r["userErrors"], q.get("productType"))
            else:
                ok += 1
    print(f"WARENGRUPPE: {ok} Produkte {'berichtigt' if SCHARF else 'zu berichtigen'}, {fehl} Fehler")
    return 1 if fehl else 0


if __name__ == "__main__":
    sys.exit((0 if selbsttest() else 1) if "--selbsttest" in sys.argv else main())
