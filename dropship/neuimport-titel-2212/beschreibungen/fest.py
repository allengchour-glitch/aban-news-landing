#!/usr/bin/env python3
"""Zwei falsche Zeilen im Faktenblock (Lieferantencodes/«Karo» beim Sweatshirt, «Stein» beim Keramiktopf).
  python3 fest.py [--scharf]      python3 fest.py zurueck [--scharf]"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(H)))
sys.path.insert(0, R + "/automation")
from seo_autopilot import gql
import beschreibung_ersetzen as b
ID = json.load(open(H + "/ids.json")); S = H + "/sicherung_fest.jsonl"; scharf = "--scharf" in sys.argv
def li(kopf, wert): return r"\s*<li>\s*<strong>" + kopf + r":</strong>\s*" + wert + r"\s*</li>"
AEND = {43: [(li("Farben", r"SH\d+(?:, SH\d+)*"), ""), (li("Muster/Design", "floral"), ""), (li("Muster", "Karo"), "")],
        26: [(r"(<strong>Material:</strong>\s*)Stein", r"\1Keramik")]}
if "zurueck" in sys.argv:
    for l in open(S):
        s = json.loads(l); p = gql(b.LESEN, {"i": s["id"]})["product"]
        if b.norm_html(p["descriptionHtml"]) != b.norm_html(s["neu"]): print("übersprungen (geändert)", s["id"]); continue
        print(s["id"], b.schreibe_shop(gql, s["id"], s["alt"], None) if scharf else "trocken")
else:
    for n, regeln in AEND.items():
        pid = "gid://shopify/Product/" + ID[n]; alt = gql(b.LESEN, {"i": pid})["product"]["descriptionHtml"]; neu = alt
        for a, c in regeln:
            neu, k = re.subn(a, c, neu); print(n, k, "Treffer", a[:30])
        if neu == alt or not scharf: continue
        with open(S, "a") as f: f.write(json.dumps({"id": pid, "alt": alt, "neu": neu}, ensure_ascii=False) + "\n"); f.flush(); os.fsync(f.fileno())
        print(n, "Fehler:", b.schreibe_shop(gql, pid, neu, None) or "keine")
        assert b.norm_html(gql(b.LESEN, {"i": pid})["product"]["descriptionHtml"]) == b.norm_html(neu)
