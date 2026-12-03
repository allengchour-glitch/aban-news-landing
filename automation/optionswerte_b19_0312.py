#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""optionswerte_b19_0312.py — sieben Optionswerte auf drei Produkten sprachlich bereinigt (03.12.2026, Top-Landeseiten-QA, Bündel B19, Teil A der Nachprüfung).

  · Fleece-Pyjama (`warmes-fleece-pyjama-set-mit-kapuze-632900`), Option «Farbe»: «Heller Leopardenmuster» → «Helles Leopardenmuster», «Dunkler Leopardenmuster» → «Dunkles Leopardenmuster» (das Muster).
  · Küchenhelfer-Set (`kuchenhelfer-set-aus-edelstahl-633300`), Option «Farbe»: «Schwarz Anzug» / «Pink Anzug» / «Lindgrün Anzug» → «Schwarz» / «Pink» / «Lindgrün» («Anzug» ist die wörtliche Übersetzung von «Set», die Auswahl heisst Farbe).
  · Wellen-Lockenstab (`wellen-lockenstab-601200`), Option «Farbe»: «Four Gear Powder-EU» → «Rosa, EU», «Vier Gänge Lila, EU» → «Lila, EU» (die Beschreibung sagt: «Es gibt den Lockenstab in Rosa und in Lila, jeweils in der EU-Ausführung»; «EU» bleibt im Wert,
    weil Werkzeuge und Prüfungen die Steckerart am Optionswert lesen).
WAS ES TUT: `productOptionUpdate` mit `variantStrategy LEAVE_AS_IS`, je Wert nur wenn der Name EXAKT dem alten entspricht und der neue in der Option noch nicht vorkommt (fail-closed). Varianten, SKUs, Preise und Bilder bleiben (vorher/nachher gezählt und verglichen).
Ledger `dropship/optionswerte-b19-0312.json`; Rückweg `--zurueck`. Nicht Teil dieses Skripts: die anderen Befunde von B19 (Bügeltransfer-Grösse, Hardcase «iPhone 17 Air», Teak-Set mit 15 Grösse-Werten, Nackenkissen «Modell 1/2») — brauchen Lieferantenangaben.

  python3 automation/optionswerte_b19_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/optionswerte_b19_0312.py      # schreibt, liest zurück
  SCHARF=1 python3 automation/optionswerte_b19_0312.py --zurueck
  python3 automation/optionswerte_b19_0312.py --selbsttest
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LEDGER = os.path.join(REPO, "dropship", "optionswerte-b19-0312.json")

PLAN = [   # (Handle, Option, [(alt, neu)])
    ("warmes-fleece-pyjama-set-mit-kapuze-632900", "Farbe", [("Heller Leopardenmuster", "Helles Leopardenmuster"), ("Dunkler Leopardenmuster", "Dunkles Leopardenmuster")]),
    ("kuchenhelfer-set-aus-edelstahl-633300", "Farbe", [("Schwarz Anzug", "Schwarz"), ("Pink Anzug", "Pink"), ("Lindgrün Anzug", "Lindgrün")]),
    ("wellen-lockenstab-601200", "Farbe", [("Four Gear Powder-EU", "Rosa, EU"), ("Vier Gänge Lila, EU", "Lila, EU")]),
]

Q = ('query($h:String!){ productByHandle(handle:$h){ id title variantsCount{count} options{ id name optionValues{ id name } } '
     'variants(first:50){ nodes{ sku title price } } } }')
M = ('mutation($p:ID!,$o:OptionUpdateInput!,$v:[OptionValueUpdateInput!]){ productOptionUpdate(productId:$p, option:$o, optionValuesToUpdate:$v, variantStrategy:LEAVE_AS_IS){ '
     'userErrors{ field message code } } }')


def planen(optionswerte, plan, rueck=False):
    """Gibt [(wert_id, alt_name, neu_name)] zurück oder wirft ValueError (fail-closed)."""
    vorhanden = {}
    for ov in optionswerte:
        vorhanden.setdefault(ov["name"], []).append(ov["id"])
    aus = []
    for alt, neu in plan:
        von, nach = (neu, alt) if rueck else (alt, neu)
        ids = vorhanden.get(von, [])
        if len(ids) == 1 and nach not in vorhanden:
            aus.append((ids[0], von, nach))
        elif not ids and len(vorhanden.get(nach, [])) == 1:
            continue    # schon im Zielzustand
        else:
            raise ValueError(f"{von!r}: {len(ids)}× vorhanden, Ziel {nach!r} {'schon vergeben' if nach in vorhanden else 'frei'}")
    namen = [n for n in vorhanden]
    return aus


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
    gleich("drei Produkte, sieben Umbenennungen", (len(PLAN), sum(len(p) for _, _, p in PLAN)), (3, 7))
    for h, o, paare in PLAN:
        ov = [{"id": f"i{i}", "name": a} for i, (a, _) in enumerate(paare)] + [{"id": "x", "name": "Weitere Farbe"}]
        pl = planen(ov, paare)
        gleich(f"{h[:20]}: alle Umbenennungen geplant", len(pl), len(paare))
        ov2 = [{"id": x[0], "name": x[2]} for x in pl] + [{"id": "x", "name": "Weitere Farbe"}]
        gleich(f"{h[:20]}: zweiter Lauf = nichts", planen(ov2, paare), [])
        gleich(f"{h[:20]}: Rückweg stellt die alten Namen her", [x[2] for x in planen(ov2, paare, rueck=True)], [a for a, _ in paare])
        wirft(f"{h[:20]}: alter Name fehlt", lambda paare=paare: planen([{"id": "x", "name": "irgendwas"}], paare))
        wirft(f"{h[:20]}: neuer Name schon vergeben", lambda ov=ov, paare=paare: planen(ov + [{"id": "d", "name": paare[0][1]}], paare))
    neue = [b for _, _, p in PLAN for _, b in p]
    gleich("kein Eszett, keine Sie-Form", any("ß" in b for b in neue), False)
    gleich("EU bleibt im Lockenstab-Wert (Stecker)", all(b.endswith(", EU") for _, _, p in PLAN[2:] for _, b in p), True)
    gleich("keine Dopplung innerhalb eines Produkts", all(len({b for _, b in p}) == len(p) for _, _, p in PLAN), True)
    print("SELBSTTEST " + ("FEHLER:\\n  " + "\\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    rueck = "--zurueck" in argv
    led = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}
    rc = 0
    for h, optname, paare in PLAN:
        p = (gql(Q, {"h": h}) or {}).get("productByHandle")
        if not p:
            print(f"{h}: nicht gefunden — übersprungen")
            rc = rc or 3
            continue
        opt = [o for o in p["options"] if o["name"] == optname]
        if len(opt) != 1:
            print(f"{h}: Option «{optname}» {len(opt)}× (erwartet 1) — übersprungen")
            rc = rc or 3
            continue
        opt = opt[0]
        nvar = p["variantsCount"]["count"]
        vor = sorted((v["sku"], v["price"]) for v in p["variants"]["nodes"])
        try:
            plan = planen(opt["optionValues"], paare, rueck)
        except ValueError as e:
            print(f"{h}: ABBRUCH (fail-closed): {e}")
            rc = rc or 3
            continue
        if not plan:
            print(f"{h[:44]}: schon im Zielzustand")
            continue
        for _, a, b in plan:
            print(f"{h[:34]}: {a!r} → {b!r}" + ("" if scharf else "  (TROCKEN)"))
        if not scharf:
            continue
        if not rueck and h not in led:
            led[h] = {"produkt": p["id"], "option": opt["id"], "werte": [{"id": i, "alt": a, "neu": b} for i, a, b in plan], "varianten": nvar}
            json.dump(led, open(LEDGER, "w"), ensure_ascii=False, indent=1)
        r = gql(M, {"p": p["id"], "o": {"id": opt["id"]}, "v": [{"id": i, "name": b} for i, a, b in plan]})["productOptionUpdate"]
        if r["userErrors"]:
            print("  FEHLER", r["userErrors"])
            rc = rc or 2
            continue
        ok = False
        for _ in range(8):
            time.sleep(2.5)
            q = gql(Q, {"h": h})["productByHandle"]
            namen = {ov["name"] for o in q["options"] if o["name"] == optname for ov in o["optionValues"]}
            nach = sorted((v["sku"], v["price"]) for v in q["variants"]["nodes"])
            ok = all(b in namen and a not in namen for _, a, b in plan) and q["variantsCount"]["count"] == nvar and nach == vor
            if ok:
                break
        print(("  RÜCKGELESEN ✓ " if ok else "  ⚠️ RÜCKLESEN FEHLT ") + f"{len(plan)} Werte, {nvar} Varianten, SKUs und Preise gleich")
        rc = rc or (0 if ok else 2)
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
