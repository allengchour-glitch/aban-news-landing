#!/usr/bin/env python3
"""wert_de_cli.py — Brücke Importer → Tabellen-Übersetzer (17.12.2026, dropship/NEUIMPORT-QUALITAET-1712.md «Reste 17.12.»).

URSACHE (gemessen 17.12.): Die Importer übersetzten Farbwerte nur als GANZEN Wert (farben_de.json: «black» → «Schwarz»).
«Black Sleeve», «Green Floral», «Brown leopard print» blieben englisch, obwohl variant_value_clean.wert_de() sie Wort für
Wort kennt. Dieser Tabellen-Lauf geht aber per Cursor durch den GANZEN Katalog (51k) — Neuware erreicht er erst nach Tagen;
variantenwert_ki (KI, 60/Tag) ist nur für Wörter gedacht, die keine Tabelle kennt. 31 von 955 Neuimporten (24 h) trugen
englische Farbphrasen, 34 von 180 Werten hätte die Tabelle sofort gekonnt.

Eingabe (stdin, JSON): {"titel": "...", "werte": ["Black Sleeve", "Green Floral", ...]}
Ausgabe (stdout, JSON): {"werte": [...gleich lang...], "geaendert": n, "grund": "..."}
Dieselben Tore wie der Tageslauf (option_plan): Kleidungsstück im Wert → nur melden, Kollision → nichts, POD nie.
Bei JEDEM Fehler: Werte unverändert zurück (der Importer legt dann wie bisher an).

  echo '{"titel":"Shirt","werte":["Black Floral","Red Plaid"]}' | python3 automation/wert_de_cli.py
  python3 automation/wert_de_cli.py --selbsttest
"""
import contextlib, io, json, os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

KANARIEN = [  # (titel, werte, erwartet)
    ("Women Floral Dress", ["Green Floral", "Red Plaid", "Dark Blue"], ["Grün geblümt", "Rot kariert", "Dunkelblau"]),
    ("Leopard Heels", ["Brown leopard print", "Black patent leather"], ["Braun Leopardenmuster", "Schwarz Lackleder"]),
    ("Kids Set", ["Vineyard", "Muwa Manor"], ["Vineyard", "Muwa Manor"]),            # Designnamen: nie raten
    ("Jeans Set", ["Blue Coat", "Blue Pants"], ["Blue Coat", "Blue Pants"]),          # Kleidungsstück = andere Ware → nur melden
    ("Lamp", ["Modell 1", "Modell 2"], ["Modell 1", "Modell 2"]),
    ("Shoes", ["Black", "Schwarz"], ["Black", "Schwarz"]),                             # Kollision → nichts
    ("Quilted Jacket", ["Type A", "Type B", "Type C"], ["Typ A", "Typ B", "Typ C"]),   # Buchstaben-Reihe, kein USB-C (17.12. Prüfer)
    ("USB Charging Cable", ["Type C", "Lightning"], ["USB-C", "Lightning"]),         # Kabel: Type C = USB-C
]


def uebersetze(titel, werte):
    import variant_value_clean as vvc
    werte = [str(w or "") for w in werte]
    if not werte or not any(vvc.englisch(w) for w in werte):
        return werte, 0, "nichts englisch"
    p = {"id": "gid://shopify/Product/0", "title": titel or "", "handle": ""}
    o = {"id": "o", "name": "Farbe", "linkedMetafield": None,
         "optionValues": [{"id": str(i), "name": w} for i, w in enumerate(werte)]}
    st = vvc._state_neu()
    with contextlib.redirect_stdout(io.StringIO()):
        plan = vvc.option_plan(p, o, st)
    if not plan:
        return werte, 0, "kein Plan (Kollision/Kleidung)"
    final = plan[0]
    neu = [final.get(str(i), w) or w for i, w in enumerate(werte)]
    if len({x.strip().lower() for x in neu}) != len({x.strip().lower() for x in werte}):
        return werte, 0, "Kollision"
    return neu, sum(1 for a, b in zip(werte, neu) if a != b), "ok"


def selbsttest():
    f = []
    for titel, ein, soll in KANARIEN:
        ist, _, _ = uebersetze(titel, ein)
        if ist != soll:
            f.append(f"{ein} → {ist} (soll {soll})")
    if f:
        print("WERT-DE-BRUECKE: ROT\n  " + "\n  ".join(f)); return 1
    print(f"WERT-DE-BRUECKE: {len(KANARIEN)} von {len(KANARIEN)} Kanarien grün"); return 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    try:
        d = json.load(sys.stdin)
        neu, n, grund = uebersetze(d.get("titel", ""), d.get("werte") or [])
        print(json.dumps({"werte": neu, "geaendert": n, "grund": grund}, ensure_ascii=False))
    except Exception as e:  # noqa: BLE001
        w = []
        try:
            w = d.get("werte") or []  # type: ignore[name-defined]
        except Exception:  # noqa: BLE001
            pass
        print(json.dumps({"werte": w, "geaendert": 0, "grund": f"fehler {type(e).__name__}"}, ensure_ascii=False))
