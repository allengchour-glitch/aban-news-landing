#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pod_text_0312.py — Lieferanten-Rohtexte aus den «Selbst gestalten»-Produktseiten nehmen (03.12.2026, Top-Landeseiten-QA, Bündel B16).

BEFUND (Prüfer, Handy): in der Kundenbeschreibung stehen Sätze aus dem Printful-Katalog und der Shop-App: «Die Angaben beziehen sich auf die aktuell zugeordneten Printful-Rohlinge» (Hoodie), «Angaben laut Hersteller des Rohlings (Printful)»
(T-Shirt, Poster, Samsung-Hülle, iPhone-Hartschale), «Wichtig: Dieses Produkt kann nicht nach Südkorea, Hongkong, Taiwan, Japan oder Singapur versendet werden …» (iPhone-Hartschale, transparente iPhone-Hülle — der Shop liefert nur in die Schweiz und
nach Liechtenstein, derselbe Seitenvertrauensblock sagt es) und «In Shop führt der Händlerlink in der aufgeklappten Beschreibung zum Editor» (Jutebeutel; die Kundin ist schon auf luxestyle.ch, der Editor steht unter dem Text).
Shirt und Tasse waren früher schon bereinigt, das Notizbuch heute früh (einmalig). GEMESSEN: keiner der sieben hat eine französische Übersetzung (die /fr-Seite zeigt den deutschen Text).

WAS ES TUT: je Produkt genau die genannten Sätze ersetzen oder entfernen (Tabelle PLAN). Der Editor-Block (`lspod`) bleibt unberührt: vor dem Schreiben müssen alle Marker mit `lspod` vor und nach der Änderung gleich sein, sonst Abbruch.
Fail-closed: jede Fundstelle genau einmal (oder schon im Zielzustand). Vorher-Zustand je Produkt im Ledger `dropship/pod-text-0312.json`. NICHT angefasst: «Druckvorlage von Printful» (Mauspad: ein Download-Link, den die Kundin braucht), «Rohprodukt aus China oder Südkorea»
(Herkunftsangabe im Datenblatt der transparenten Hülle).

  python3 automation/pod_text_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/pod_text_0312.py      # schreibt, liest zurück (danach `node automation/pod_editor_qa.mjs`: 0 Befunde Pflicht)
  SCHARF=1 python3 automation/pod_text_0312.py --zurueck
  python3 automation/pod_text_0312.py --pruefen     # eine Zeile «POD-TEXT: …» (nur lesen)
  python3 automation/pod_text_0312.py --selbsttest
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LEDGER = os.path.join(REPO, "dropship", "pod-text-0312.json")

ROHLING_ALT = "Angaben laut Hersteller des Rohlings (Printful). Den Preis je Material"
ROHLING_NEU = "Angaben laut Hersteller. Den Preis je Material"

PLAN = [
    {"handle": "unisex-hoodie-selbst-gestalten", "id": "gid://shopify/Product/15422815699329",
     "paare": [("Die Angaben beziehen sich auf die aktuell zugeordneten Printful-Rohlinge.", "Die Angaben beziehen sich auf die aktuell zugeordneten Modelle.")]},
    {"handle": "hardcase-iphone®-hulle-mit-magsafe®-selbst-gestalten", "id": "gid://shopify/Product/15422939988353",
     "paare": [(ROHLING_ALT, ROHLING_NEU),
               ("<br>\n<br>\nWichtig: Dieses Produkt kann nicht nach Südkorea, Hongkong, Taiwan, Japan oder Singapur versendet werden. "
                "Wenn sich deine Lieferadresse in einer dieser Regionen befindet, wähle bitte ein anderes Produkt aus.<p><strong>🛍️",
                "<p><strong>🛍️")]},
    {"handle": "transparente-iphone®-hulle-selbst-gestalten", "id": "gid://shopify/Product/15422946804097",
     "paare": [("<br>\n<br>\nWichtig: Die Serien iPhone 15 und 16 können nicht nach Südkorea, Hongkong, Taiwan, Japan oder Singapur versendet werden. "
                "Wenn deine Lieferadresse in diesen Regionen liegt, wähle bitte ein anderes iPhone-Modell.<p><strong>🛍️",
                "<p><strong>🛍️")]},
    {"handle": "unisex-t-shirt-selbst-gestalten", "id": "gid://shopify/Product/15422811439489", "paare": [(ROHLING_ALT, ROHLING_NEU)]},
    {"handle": "poster-zum-selbstgestalten", "id": "gid://shopify/Product/15427182330241", "paare": [(ROHLING_ALT, ROHLING_NEU)]},
    {"handle": "samsung-huelle-selbst-gestalten", "id": "gid://shopify/Product/16672778289543", "paare": [(ROHLING_ALT, ROHLING_NEU)]},
    {"handle": "bio-jutebeutel-selbst-gestalten", "id": "gid://shopify/Product/15422819991937",
     "paare": [("In Shop führt der Händlerlink in der aufgeklappten Beschreibung zum Editor. Wähle auf luxestyle.ch die Farbe", "Wähle die Farbe")]},
]

Q_P = 'query($i:ID!){ product(id:$i){ id handle descriptionHtml } }'
M_P = 'mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id } userErrors{ field message } } }'
LSPOD = re.compile(r"<[^>]*lspod[^>]*>|lspod[-\w]*")


def ersetzen(text, paare, rueck=False):
    """Jedes Paar muss GENAU einmal vorkommen (neu→alt beim Rückweg); steht schon der Zielzustand, wird übersprungen. Wirft ValueError.
    Sicherung: alle `lspod`-Marker des Textes bleiben vor und nach der Änderung gleich."""
    vorher = LSPOD.findall(text)
    for alt, neu in paare:
        a, n = (neu, alt) if rueck else (alt, neu)
        if text.count(a) != 1:
            if text.count(n) == 1:
                continue
            raise ValueError(f"{text.count(a)}× statt 1×: {a[:70]!r}")
        text = text.replace(a, n, 1)
    if LSPOD.findall(text) != vorher:
        raise ValueError("lspod-Marker des Editor-Blocks hätten sich verändert")
    return text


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

    gleich("sieben Produkte", len(PLAN), 7)
    gleich("jedes Paar: Fundstelle nie Teilstück des Zielzustands (wiederholbar)", [a in nn for p in PLAN for a, nn in p["paare"]], [False] * sum(len(p["paare"]) for p in PLAN))
    hc = PLAN[1]
    roh = "x<!-- lspod-start -->e<!-- lspod-end -->y " + hc["paare"][0][0] + " z" + hc["paare"][1][0] + " ende"
    neu = ersetzen(roh, hc["paare"])
    gleich("hardcase: beide Ersetzungen", ("Printful" in neu, "Südkorea" in neu), (False, False))
    gleich("zweiter Lauf = unverändert", ersetzen(neu, hc["paare"]), neu)
    gleich("Rückweg = Original", ersetzen(neu, hc["paare"], rueck=True), roh)
    gleich("Editor-Marker bleiben", LSPOD.findall(neu), LSPOD.findall(roh))
    wirft("Fundstelle fehlt", lambda: ersetzen("nichts", hc["paare"]))
    wirft("Fundstelle doppelt", lambda: ersetzen(roh + hc["paare"][0][0], hc["paare"]))
    wirft("lspod-Marker in der Fundstelle", lambda: ersetzen("a<!-- lspod -->SUCH b", [("<!-- lspod -->SUCH", "SUCH")]))
    gleich("kein Eszett", any("ß" in nn for p in PLAN for _, nn in p["paare"]), False)
    gleich("Ziele nennen weder Printful noch Südkorea noch In Shop", any(w in nn for p in PLAN for _, nn in p["paare"] for w in ("Printful", "Südkorea", "In Shop")), False)
    gleich("Jutebeutel: Satz bleibt vollständig", PLAN[6]["paare"][0][1], "Wähle die Farbe")
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    rueck = "--zurueck" in argv
    if "--pruefen" in argv:
        offen = []
        for p in PLAN:
            d = (gql(Q_P, {"i": p["id"]})["product"] or {}).get("descriptionHtml", "")
            if any(a in d for a, _ in p["paare"]):
                offen.append(p["handle"].split("-selbst")[0][:24])
        print("POD-TEXT: " + ("alle sieben ohne Lieferanten-Rohsätze" if not offen else "noch Rohsätze in " + ", ".join(offen)))
        return 1 if offen else 0
    rc = 0
    ledger = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}
    for p in PLAN:
        pr = gql(Q_P, {"i": p["id"]})["product"]
        if not pr or pr["handle"] != p["handle"]:
            print(f"{p['handle']}: Produkt nicht gefunden/Handle abweichend — übersprungen")
            rc = rc or 3
            continue
        try:
            neu = ersetzen(pr["descriptionHtml"], p["paare"], rueck)
        except ValueError as e:
            print(f"{p['handle']}: ABBRUCH (fail-closed): {e}")
            rc = rc or 3
            continue
        print(f"{p['handle'][:48]}: {'unverändert' if neu == pr['descriptionHtml'] else 'Änderung'} ({len(pr['descriptionHtml'])} → {len(neu)} Zeichen)")
        if not scharf or neu == pr["descriptionHtml"]:
            continue
        if not rueck:
            ledger.setdefault(p["handle"], {})["vorher"] = pr["descriptionHtml"]
            json.dump(ledger, open(LEDGER, "w"), ensure_ascii=False, indent=1)
        r = gql(M_P, {"p": {"id": p["id"], "descriptionHtml": neu}})["productUpdate"]
        if r["userErrors"]:
            print("  FEHLER productUpdate", r["userErrors"])
            rc = rc or 2
            continue
        ok = False
        for _ in range(8):
            time.sleep(2.5)
            ok = gql(Q_P, {"i": p["id"]})["product"]["descriptionHtml"] == neu
            if ok:
                break
        print(("  RÜCKGELESEN ✓ " if ok else "  ⚠️ RÜCKLESEN FEHLT ") + p["handle"][:40])
        rc = rc or (0 if ok else 2)
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
