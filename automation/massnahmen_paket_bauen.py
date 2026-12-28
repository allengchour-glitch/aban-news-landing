#!/usr/bin/env python3
"""massnahmen_paket_bauen.py — Pakete für den Workflow «massnahmen-umsetzen»: gemeldete Fehler je Artikel + frischer Shop-Stand (28.12.2026).

  python3 automation/massnahmen_paket_bauen.py MELDUNGEN.json ORDNER PAKETE     MELDUNGEN = [{"id","art","text"}, ..] (Ergebnis des Workflows texte-berichtigen, Schreiber und Prüfer zusammen)
Schreibt ORDNER/ein_1.json …: je Artikel Titel, Text, Auswahl, Ausführungen (Preis, Gewicht, Bildnummer), Bilder (Position, Nummer, Adresse, Bildtext), Tags, Warengruppe, Google-Felder und die Meldungen.
Entwürfe und gelöschte Artikel fallen heraus. Nur lesen, schreibt nichts im Shop.
"""
import collections
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FRAGE = ("query($i:ID!){product(id:$i){title status productType tags descriptionHtml category{fullName} media(first:80){nodes{id}} options{name values} "
         "g:metafields(first:30,namespace:\"mm-google-shopping\"){nodes{key value}} "
         "variants(first:100){nodes{title sku price inventoryItem{measurement{weight{value unit}}} media(first:1){nodes{id}}}}}}")


def gramm(v):
    w = ((v["inventoryItem"] or {}).get("measurement") or {}).get("weight") or {}
    return round((w.get("value") or 0) * {"KILOGRAMS": 1000, "OUNCES": 28.35, "POUNDS": 453.6}.get(w.get("unit"), 1))


def main(datei, ordner, pakete):
    from kaufwille_zeile import gql
    je = collections.OrderedDict()
    for m in json.load(open(datei, encoding="utf-8")):
        t = f"[{m['art']}] {m['text']}"
        if not re.fullmatch(r"\d{12,}", str(m["id"])):      # Meldung zu einer ganzen Klasse: gehört zur Sitzung, nicht ins Paket
            continue
        L = je.setdefault(str(m["id"]), [])
        if t not in L: L.append(t)
    A, weg = [], 0
    for i, L in je.items():
        p = gql(FRAGE, {"i": "gid://shopify/Product/" + i})["product"]
        if not p or p["status"] != "ACTIVE":
            weg += 1; continue
        nr = lambda x: x["id"].split("/")[-1]
        d = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", p["descriptionHtml"] or "")))
        A.append({"id": i, "titel": p["title"], "text": d[:1400], "warengruppe": p["productType"], "google_kategorie": (p["category"] or {}).get("fullName"),
                  "google": {x["key"]: x["value"] for x in p["g"]["nodes"] if x["key"] in ("gender", "age_group", "material", "color")}, "tags": [t for t in p["tags"] if not re.match(r"cj-|hype-|ls-|img-|preis|marge|google|feed|gmc", t)], "auswahl": {o["name"]: o["values"] for o in p["options"]},
                  "ausfuehrungen (Name | CHF | Gramm | Bildnummer)": [f"{v['title']} | {v['price']} | {gramm(v)} | {next((nr(m) for m in v['media']['nodes']), '-')}" for v in p["variants"]["nodes"]],
                  "bilder (Position:Nummer)": " ".join(f"{k + 1}:{nr(m)}" for k, m in enumerate(p["media"]["nodes"])), "meldungen": L, "_b": len(p["media"]["nodes"])})
    os.makedirs(ordner, exist_ok=True)
    A.sort(key=lambda a: -a.pop("_b") - 3 * len(a["meldungen"]))
    for k in range(pakete):
        json.dump(A[k::pakete], open(os.path.join(ordner, f"ein_{k + 1}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"MASSNAHMEN-PAKETE: {len(A)} Artikel, {sum(len(a['meldungen']) for a in A)} Meldungen in {pakete} Paketen · {weg} nicht mehr aktiv")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]))
