#!/usr/bin/env python3
"""Beschreibungen zu den 200 berichtigten Titeln (22.12.2026).
  python3 lauf.py titel|texte [--scharf]      zurueck: python3 lauf.py zurueck [--scharf]  (Kategorien/Tags: kategorien.py zurueck)"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(H)))
sys.path.insert(0, R + "/automation"); sys.path.insert(0, H)
import beschreibung_ersetzen as b, neuimport_titel as nt
from seo_autopilot import gql
import texte
TD = H + "/titel"; os.makedirs(TD, exist_ok=True)
ID = json.load(open(H + "/ids.json"))          # Nummer -> Produkt-ID
START = {json.loads(l)["id"].split("/")[-1]: json.loads(l) for l in open(H + "/stand_vorher.jsonl")}
gid = lambda n: "gid://shopify/Product/" + ID[n]
ALT = {1: ["Halsband"], 2: ["Shirt"], 3: ["Pullover"], 4: ["quadratisch"], 5: ["Top"], 6: ["Shirt", "Cardigan"], 7: ["Halsband", "Zugseil"], 8: ["Rucksack"], 9: ["Pullover", "Lapel"],
       10: ["Floral"], 11: ["Weiss"], 12: ["Cardigan"], 13: ["Hoodie"], 14: ["Dress"], 15: ["Satin", "Top"], 17: ["T-Shirt"], 18: ["A-Linien"], 19: ["Poloshirt"], 21: [], 24: ["Rüschenrock"],
       29: ["Hundehalsband"], 30: [], 31: ["Reisetasche"], 33: ["Shirt", "Pulli"], 34: ["Maternity"], 36: ["Kardigan", "Lapel"], 39: ["Maxi"], 40: ["Hemd"], 41: ["Linen"], 42: ["Hoodie"],
       43: ["Hoodie", "Plaid"], 46: ["Bambuslin"], 47: ["Twist"], 51: ["Lapel"], 52: ["Agate"], 54: ["Linensäge", "Sägeblatt"], 55: ["Steering"], 56: ["Perlenrock"]}
def titel(scharf):
    z = [{"id": gid(n), "alt": START[ID[n]]["title"], "neu": t} for n, t in texte.TITEL.items()]
    print(dict(nt.schreiben(gql, z, {}, ordner=TD, scharf=scharf)))
def zeilen():
    out, daten, alt = [], {}, {}
    for n in sorted(set(texte.T) | set(texte.W)):
        p = START[ID[n]]; frei = b.frei_von(p["descriptionHtml"])
        if n in texte.T:
            neu, seo = texte.T[n]
        else:
            neu = frei
            for a, c in texte.W[n]:
                assert a in neu, (n, a)
                neu = neu.replace(a, c)
            seo = None
        out.append({"id": gid(n), "frei_alt_sha": b.sha(frei), "frei_neu": neu, "seo_text": seo, "beleg": "Bilder angesehen: Hauptbild und weitere"})
        daten[gid(n)] = {"cj": {"text": b.sichtbar(frei) + " " + (p["seo"]["description"] or "")}}   # bisherige Angaben, nichts Neues
        alt[gid(n)] = ALT.get(n, [])
    return out, daten, alt
if __name__ == "__main__":
    a, scharf = sys.argv[1], "--scharf" in sys.argv
    if a == "titel": titel(scharf)
    elif a == "texte":
        out, daten, alt = zeilen()
        with open(H + "/texte.jsonl", "w") as f: f.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out))
        print(b.schreiben(out, gql, daten, alt, H, scharf, laufzeit=85))
    elif a == "zurueck":
        print(b.zurueck(gql, H, scharf, laufzeit=85)); print(dict(nt.zurueck(gql, TD, scharf)))
