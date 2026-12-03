#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kollektionstexte_0312.py — zwei Kollektions-Einleitungen ohne Füllwort bzw. Maschinensatz (03.12.2026, Top-Landeseiten-QA, Bündel B30, Nachprüfung der Ursachen-Linse).

  · `hype-jetzt` («Gerade im Trend»): «Was gerade gefragt ist — mit Bildern, echtem Preis und Lieferung in die Schweiz.» («echtem Preis» legt nahe, andere Preise seien unecht) → «Was gerade gefragt ist: Produkte, die im Netz auffallen. Die Auswahl wechselt regelmässig.»
    Die Quelle für eine Neuanlage (`hype_kuratieren.py`, Zeilen 592–594) trägt denselben neuen Text.
  · `herren-jeans-destroyed`: erster Absatz «Destroyed & Vintage aus unserer Auswahl «Jeans» für Herren.» (Maschinensatz) → ein Satz, der sagt, was die Seite zeigt (Sätze stammen aus dem schon stehenden FAQ-Block und den Produkttiteln).
NUR der genannte Absatz je Kollektion; Rest (FAQ-Block ab <h2>Häufige Fragen</h2>) bleibt Byte für Byte. Fail-closed: der alte Absatz muss genau einmal stehen (oder schon der neue). Vorher-Text im Ledger `dropship/kollektionstexte-0312.json`; Rückweg `--zurueck`.

  python3 automation/kollektionstexte_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/kollektionstexte_0312.py      # schreibt, liest zurück
  SCHARF=1 python3 automation/kollektionstexte_0312.py --zurueck
  python3 automation/kollektionstexte_0312.py --selbsttest
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LEDGER = os.path.join(REPO, "dropship", "kollektionstexte-0312.json")

PLAN = [
    {"handle": "hype-jetzt", "id": "gid://shopify/Collection/691558744449",
     "alt": "<p>Was gerade gefragt ist — mit Bildern, echtem Preis und Lieferung in die Schweiz. Die Auswahl wechselt regelmässig.</p>",
     "neu": "<p>Was gerade gefragt ist: Produkte, die im Netz auffallen. Die Auswahl wechselt regelmässig.</p>"},
    {"handle": "herren-jeans-destroyed", "id": "gid://shopify/Collection/755407290759",
     "alt": "<p>Destroyed &amp; Vintage aus unserer Auswahl «Jeans» für Herren.</p>",
     "neu": "<p>Destroyed- und Vintage-Jeans für Herren im Used-Look: mit Rissen (Ripped, Distressed), Waschungen (Washed) oder Patchwork sowie in Vintage- und Retro-Optik. Einzelne Artikel nennen den Schnitt im Titel, etwa Straight, Slim oder Loose-Fit.</p>"},
]
Q = 'query($i:ID!){ collection(id:$i){ id handle descriptionHtml } }'
M = 'mutation($i:CollectionInput!){ collectionUpdate(input:$i){ collection{ id } userErrors{ field message } } }'


def anwenden(text, alt, neu, rueck=False):
    a, n = (neu, alt) if rueck else (alt, neu)
    k = text.count(a)
    if k == 1:
        return text.replace(a, n, 1)
    if k == 0 and text.count(n) == 1:
        return text            # schon im Zielzustand
    raise ValueError(f"{k}× statt 1×: {a[:70]!r}")


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:90]!r} ≠ {str(soll)[:90]!r}")

    def wirft(name, fn):
        n[0] += 1
        try:
            fn()
        except ValueError:
            return
        f.append(f"{name}: hätte ValueError werfen müssen")
    for p in PLAN:
        roh = p["alt"] + "<h2>Häufige Fragen</h2><p>Rest.</p>"
        neu = anwenden(roh, p["alt"], p["neu"])
        gleich(f"{p['handle']}: Absatz ersetzt, Rest gleich", neu, p["neu"] + "<h2>Häufige Fragen</h2><p>Rest.</p>")
        gleich(f"{p['handle']}: zweiter Lauf = unverändert", anwenden(neu, p["alt"], p["neu"]), neu)
        gleich(f"{p['handle']}: Rückweg = Original", anwenden(neu, p["alt"], p["neu"], rueck=True), roh)
        wirft(f"{p['handle']}: Fundstelle fehlt", lambda p=p: anwenden("nichts", p["alt"], p["neu"]))
        wirft(f"{p['handle']}: Fundstelle doppelt", lambda p=p: anwenden(p["alt"] + p["alt"], p["alt"], p["neu"]))
    alle = "".join(p["neu"] for p in PLAN)
    gleich("kein Eszett", "ß" in alle, False)
    gleich("«echtem Preis» weg", "echtem Preis" in alle, False)
    gleich("keine Preis-/Liefer-/Rückgabezusage", bool(re.search(r"CHF|Gratis|Werktag|Rückgabe|Lieferzeit|kostenlos", alle)), False)
    src = open(os.path.join(HIER, "hype_kuratieren.py"), encoding="utf-8").read()
    gleich("Quelle hype_kuratieren.py trägt den neuen Text (Neuanlage fällt nicht zurück)", ("die im Netz auffallen" in src and "Was gerade gefragt ist: Produkte," in src and "mit Bildern, echtem Preis" not in src and "echtem Preis und Lieferung" not in src), True)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    rueck = "--zurueck" in argv
    ledger = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}
    rc = 0
    for p in PLAN:
        c = (gql(Q, {"i": p["id"]}) or {}).get("collection")
        if not c or c["handle"] != p["handle"]:
            print(f"{p['handle']}: nicht gefunden/Handle abweichend — übersprungen")
            rc = rc or 3
            continue
        try:
            neu = anwenden(c["descriptionHtml"], p["alt"], p["neu"], rueck)
        except ValueError as e:
            print(f"{p['handle']}: ABBRUCH (fail-closed): {e}")
            rc = rc or 3
            continue
        print(f"{p['handle']}: {'unverändert' if neu == c['descriptionHtml'] else 'Änderung'} ({len(c['descriptionHtml'])} → {len(neu)} Zeichen)" + ("" if scharf or neu == c["descriptionHtml"] else "  (TROCKEN)"))
        if not scharf or neu == c["descriptionHtml"]:
            continue
        if not rueck and p["handle"] not in ledger:
            ledger[p["handle"]] = {"id": p["id"], "descriptionHtml_vorher": c["descriptionHtml"]}
            json.dump(ledger, open(LEDGER, "w"), ensure_ascii=False, indent=1)
        r = gql(M, {"i": {"id": p["id"], "descriptionHtml": neu}})["collectionUpdate"]
        if r["userErrors"]:
            print("  FEHLER", r["userErrors"])
            rc = rc or 2
            continue
        ok = False
        for _ in range(8):
            time.sleep(2.5)
            ok = gql(Q, {"i": p["id"]})["collection"]["descriptionHtml"] == neu
            if ok:
                break
        print(("  RÜCKGELESEN ✓ " if ok else "  ⚠️ RÜCKLESEN FEHLT ") + p["handle"])
        rc = rc or (0 if ok else 2)
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
