#!/usr/bin/env python3
"""Berichtigungen des Prüfers (inhalt.py). Ohne --scharf Trockenlauf, nochmal starten = weiter.
  python3 korrektur.py titel|texte|wort [--scharf]   Rückweg: python3 korrektur.py zurueck [--scharf]  (wort, texte, titel)"""
import json, os, sys, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../.."); sys.path[:0] = [H, R + "/automation"]
import beschreibung_ersetzen as b, neuimport_titel as nt
from seo_autopilot import gql
import inhalt as I
V = {p["id"][-7:]: p for p in json.load(open(H + "/vorher.json", encoding="utf-8"))}    # Stand vor der Änderung
S, a = "--scharf" in sys.argv, (sys.argv[1:] or [""])[0]; W = H + "/sicherung_wort.jsonl"
def lies(): return [json.loads(z) for z in open(W, encoding="utf-8")] if os.path.exists(W) else []
if a == "titel":
    print(nt.schreiben(gql, [{"id": V[k]["id"], "alt": V[k]["title"], "neu": t} for k, t in I.TITEL.items()], {}, ordner=H + "/titel", scharf=S, laufzeit=80, leise="-v" not in sys.argv and S))
elif a == "texte":
    z, d = [], {}
    for k, (neu, seo) in I.TEXT.items():
        p = V[k]; frei = b.frei_von(p["descriptionHtml"])
        z.append({"id": p["id"], "frei_alt_sha": b.sha(frei), "frei_neu": neu, "seo_text": seo, "beleg": "Bilder angesehen, bisherige Angaben und Optionen"})
        d[p["id"]] = {"cj": {"text": b.sichtbar(frei) + " " + (p["seo"]["description"] or "") + " " + json.dumps(p["options"], ensure_ascii=False) + " " + I.BELEG.get(k, "")}}
    print(b.schreiben(z, gql, d, {}, H + "/texte", S, laufzeit=80))
elif a == "wort":
    n = 0
    for k, regeln in I.WORT.items():
        if not regeln or any(s["id"] == V[k]["id"] for s in lies()): continue
        p = gql(b.LESEN, {"i": V[k]["id"]})["product"]; neu = p["descriptionHtml"]
        fehlt = [x for x, _ in regeln if x not in neu]
        if fehlt: print("⛔ nicht gefunden", k, fehlt); continue
        for x, y in regeln: neu = neu.replace(x, y)
        n += 1
        if S:
            with open(W, "a", encoding="utf-8") as f: f.write(json.dumps({"id": p["id"], "alt": p["descriptionHtml"], "neu": neu}, ensure_ascii=False) + "\n"); f.flush(); os.fsync(f.fileno())
            e = b.schreibe_shop(gql, p["id"], neu, None) or b.ruecklesen(gql, p["id"], p, neu, None)[0]
            if e: sys.exit(f"FEHLER {k} {e}")
    print("wort", n, "scharf" if S else "trocken")
elif a == "zurueck":
    n = 0
    for s in reversed(lies()):
        if b.norm_html(gql(b.LESEN, {"i": s["id"]})["product"]["descriptionHtml"]) != b.norm_html(s["neu"]): print("übersprungen", s["id"]); continue
        n += 1
        if S: b.schreibe_shop(gql, s["id"], s["alt"], None)
    print("wort", n, b.zurueck(gql, H + "/texte", S), nt.zurueck(gql, H + "/titel", S))
else: print(__doc__)
