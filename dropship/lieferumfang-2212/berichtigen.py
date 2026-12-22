#!/usr/bin/env python3
"""Berichtigt unbelegte Lieferumfang-Zusagen (22.12.2026). Ohne Argument = Trockenlauf, --scharf schreibt, --zurueck stellt die Sicherung wieder her.
Ersetzt nur die eine Aussage; Aussage nicht mehr wörtlich da -> nichts schreiben. Liste: berichtigungen.json {id: {titel, beleg, ersatz:[[alt,neu]]}}."""
import json, os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "..", "automation"))
from seo_autopilot import gql

L = json.load(open(os.path.join(HIER, "berichtigungen.json"), encoding="utf-8"))
SCHARF, ZURUECK = "--scharf" in sys.argv, "--zurueck" in sys.argv
os.makedirs(os.path.join(HIER, "sicherung"), exist_ok=True)


def lies(i):
    return gql("query($i:ID!){product(id:$i){title descriptionHtml seo{title description} translations(locale:\"fr\"){key value}}}", {"i": i})["product"]


def schreib(i, html):
    r = gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{field message}}}", {"p": {"id": i, "descriptionHtml": html}})
    if r["productUpdate"]["userErrors"]:
        raise RuntimeError(str(r["productUpdate"]["userErrors"]))


fehler = 0
assert len(L) <= 150
for nr, e in L.items():
    i = "gid://shopify/Product/" + nr
    datei = os.path.join(HIER, "sicherung", nr + ".json")
    p = lies(i)
    if ZURUECK:
        if not os.path.exists(datei):
            continue
        s = json.load(open(datei, encoding="utf-8"))
        if p["descriptionHtml"] != s["nachher"]:
            print(nr, "seit dem Lauf verändert – nicht zurückgestellt"); fehler += 1; continue
        schreib(i, s["vorher"])
        print(nr, "zurück", lies(i)["descriptionHtml"] == s["vorher"])
        continue
    neu = p["descriptionHtml"]
    for alt, ers in e["ersatz"]:
        if neu.count(alt) == 1:
            neu = neu.replace(alt, ers)
        elif ers not in neu:
            print(nr, "Aussage nicht (mehr) genau einmal da:", alt[:60]); fehler += 1
    if neu == p["descriptionHtml"]:
        print(nr, "nichts zu tun", e["titel"]); continue
    rest = [a for a, _ in e["ersatz"] if a in (p["seo"]["description"] or "") or any(a in (t["value"] or "") for t in p["translations"])]
    print(nr, e["titel"], "|", "; ".join(f"«{a}» -> «{b}»" for a, b in e["ersatz"]), "| SEO/FR betroffen:", rest or "nein")
    if SCHARF:
        # Zweiter Lauf auf dem eigenen Ergebnis: das Original in «vorher» behalten, sonst ginge der Rückweg verloren
        alt_s = json.load(open(datei, encoding="utf-8")) if os.path.exists(datei) else None
        vorher = alt_s["vorher"] if alt_s and p["descriptionHtml"] == alt_s["nachher"] else p["descriptionHtml"]
        json.dump({"vorher": vorher, "nachher": neu}, open(datei, "w", encoding="utf-8"), ensure_ascii=False)
        schreib(i, neu)
        nach = lies(i)["descriptionHtml"]
        gut = all(a not in nach and b in nach for a, b in e["ersatz"])
        # Shopify kann HTML umschreiben: die zurückgelesene Fassung ist der Vergleich für --zurueck
        json.dump({"vorher": vorher, "nachher": nach}, open(datei, "w", encoding="utf-8"), ensure_ascii=False)
        print(nr, "geschrieben, zurückgelesen:", "ok" if gut else "ABWEICHUNG"); fehler += 0 if gut else 1
sys.exit(1 if fehler else 0)
