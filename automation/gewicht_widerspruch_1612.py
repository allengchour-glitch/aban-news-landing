#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gewicht_widerspruch_1612.py — einmalige Bereinigung (16.12.2026, Elektronik-Specs Lauf 2).

Entfernt die Faktenblock-Zeile «Gewicht: <wert>» bei Produkten, deren Wert aus CJ-productWeight stammt, das die neue Regel
cj_specs.gewichtBelegt() verwirft (Gewichtsklasse «0-1.5kg» oder Widerspruch zum eigenen CJ-Fliesstext). Liste = JSON
[{handle,id,wert}] (erzeugt aus dem CJ-Zwischenspeicher, siehe dropship/ELEKTRONIK-SPECS-1612.md «Lauf 2»).
Sicherung je Produkt (descriptionHtml vorher) in dropship/_gewicht_widerspruch_vor_1612.jsonl, danach Rücklesen.

    python3 automation/gewicht_widerspruch_1612.py LISTE.json            # Trockenlauf
    python3 automation/gewicht_widerspruch_1612.py LISTE.json --schreiben
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaufwille_zeile import gql

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SICH = os.path.join(REPO, "dropship", "_gewicht_widerspruch_vor_1612.jsonl")

def main():
    liste = json.load(open(sys.argv[1]))
    schreiben = "--schreiben" in sys.argv
    ok = 0
    for x in liste:
        r = gql("query($id:ID!){product(id:$id){id handle descriptionHtml}}", {"id": x["id"]})
        p = (r.get("data") or r)["product"]
        h = p["descriptionHtml"]
        li = re.compile(r"\s*<li>\s*<strong>Gewicht:</strong>\s*" + re.escape(x["wert"]) + r"\s*</li>")
        blk = re.search(r'<div class="ls-produktdetails">[\s\S]*?</div>', h)
        if not blk or len(li.findall(blk.group(0))) != 1:
            print("  ⏭", x["handle"], "Zeile nicht eindeutig im Block"); continue
        neu_blk = li.sub("", blk.group(0), count=1)
        if "<li" not in neu_blk:
            print("  ⏭", x["handle"], "Block wäre leer"); continue
        neu = h.replace(blk.group(0), neu_blk, 1)
        print(("  ✎ " if schreiben else "  [DRY] ") + x["handle"], "−", x["wert"])
        if not schreiben:
            continue
        with open(SICH, "a", encoding="utf-8") as f:
            f.write(json.dumps({"id": p["id"], "handle": p["handle"], "descriptionHtml": h}, ensure_ascii=False) + "\n")
        a = gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}", {"p": {"id": p["id"], "descriptionHtml": neu}})
        errs = ((a.get("data") or a).get("productUpdate") or {}).get("userErrors")
        b = gql("query($id:ID!){product(id:$id){descriptionHtml}}", {"id": p["id"]})
        zur = (b.get("data") or b)["product"]["descriptionHtml"]
        if errs or "<strong>Gewicht:</strong> " + x["wert"] in zur:
            print("    ✗ Rücklesen:", errs or "Zeile noch da"); continue
        ok += 1
    print(f"{'geschrieben' if schreiben else 'DRY'}: {ok if schreiben else len(liste)} von {len(liste)}")

if __name__ == "__main__":
    main()
