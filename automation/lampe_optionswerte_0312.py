#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""lampe_optionswerte_0312.py — sechs englische/halb eingedeutschte Optionswerte der Kristall-Tischlampe einheitlich deutsch (03.12.2026, Top-Landeseiten-QA, Bündel B18, Teil B der Nachprüfung).

BEFUND: `kristall-tischlampe-mit-touch-funktion-775808` hat eine Option «Ausführung» mit 12 Werten; sechs stehen schon in der Form «Farbe, Bauart, Lichtfarben, USB» auf Deutsch («Rauchgrau, Plug-in Modelle drei Farben, USB», «Transparent, Lade-Fernbedienung 16 Farben, USB»),
sechs sind Lieferantenschlüssel («Transparent-Plugin models three colors-USB», «Amber-Charging touch 3colors-USB», …). Jede Zielwortwahl steht schon wörtlich auf demselben Produkt (Rauchgrau-Werte, Lade-Fernbedienung).

WAS ES TUT: `productOptionUpdate` mit `variantStrategy LEAVE_AS_IS` benennt GENAU diese sechs Werte um (Wert-IDs live gelesen, Name muss exakt der erwarteten alten Schreibweise entsprechen, der neue Name darf in der Option noch nicht vorkommen).
Die zwölf Varianten, ihre SKUs (`CJ-CJJT…`), Preise und Bilder bleiben unberührt — nur der Anzeigename ändert sich (vorher 12 Varianten, nachher 12; SKUs vorher/nachher gleich). Ledger `dropship/lampe-optionswerte-0312.json`; Rückweg `--zurueck`.
Folge: die FR-Übersetzung dieser sechs Werte fehlt (sie fehlte auch vorher: Lieferantentext); /fr zeigt dort bis zur Übersetzung den deutschen Wert.

  python3 automation/lampe_optionswerte_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/lampe_optionswerte_0312.py      # schreibt, liest zurück (Namen, 12 Varianten, SKUs)
  SCHARF=1 python3 automation/lampe_optionswerte_0312.py --zurueck
  python3 automation/lampe_optionswerte_0312.py --selbsttest
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LEDGER = os.path.join(REPO, "dropship", "lampe-optionswerte-0312.json")
HANDLE = "kristall-tischlampe-mit-touch-funktion-775808"
OPTION = "Ausführung"

PLAN = [   # (alt, neu)
    ("Transparent-Plugin models three colors-USB", "Transparent, Plug-in Modelle drei Farben, USB"),
    ("Transparent-Charging touch 3colors-USB", "Transparent, Lade-Touch 3 Farben, USB"),
    ("Transparent-Plugin models 16colors-USB", "Transparent, Plug-in Modelle 16 Farben, USB"),
    ("Amber-Plugin models three colors-USB", "Bernstein, Plug-in Modelle drei Farben, USB"),
    ("Amber-Charging touch 3colors-USB", "Bernstein, Lade-Touch 3 Farben, USB"),
    ("Amber-Plugin models 16colors-USB", "Bernstein, Plug-in Modelle 16 Farben, USB"),
]

Q = ('query($h:String!){ productByHandle(handle:$h){ id title variantsCount{count} options{ id name optionValues{ id name } } '
     'variants(first:50){ nodes{ sku title } } } }')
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
    ov = [{"id": f"i{i}", "name": a} for i, (a, _) in enumerate(PLAN)] + [{"id": "r1", "name": "Rauchgrau, Plug-in Modelle drei Farben, USB"}]
    p = planen(ov, PLAN)
    gleich("sechs Umbenennungen", len(p), 6)
    ov2 = [{"id": x[0], "name": x[2]} for x in p] + [{"id": "r1", "name": "Rauchgrau, Plug-in Modelle drei Farben, USB"}]
    gleich("zweiter Lauf = nichts", planen(ov2, PLAN), [])
    gleich("Rückweg stellt die alten Namen her", [x[2] for x in planen(ov2, PLAN, rueck=True)], [a for a, _ in PLAN])
    wirft("alter Name fehlt", lambda: planen([{"id": "x", "name": "irgendwas"}], PLAN))
    wirft("alter Name doppelt", lambda: planen(ov + [{"id": "d", "name": PLAN[0][0]}], PLAN))
    wirft("neuer Name schon vergeben", lambda: planen(ov + [{"id": "d", "name": PLAN[0][1]}], PLAN))
    gleich("alle neuen Namen verschieden", len({b for _, b in PLAN}), 6)
    gleich("kein Eszett, kein Sie", any("ß" in b or " Sie " in b for _, b in PLAN), False)
    gleich("höchstens 60 Zeichen", [b for _, b in PLAN if len(b) > 60], [])
    gleich("Muster wie die vorhandenen deutschen Werte («Farbe, Bauart, …, USB»)", all(b.endswith(", USB") and b.count(",") == 2 for _, b in PLAN), True)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    rueck = "--zurueck" in argv
    p = gql(Q, {"h": HANDLE})["productByHandle"]
    if not p:
        print("Produkt nicht gefunden")
        return 3
    opt = [o for o in p["options"] if o["name"] == OPTION]
    if len(opt) != 1:
        print(f"Option «{OPTION}»: {len(opt)}× (erwartet 1) — ABBRUCH")
        return 3
    opt = opt[0]
    sku_vorher = sorted(v["sku"] for v in p["variants"]["nodes"])
    nvar = p["variantsCount"]["count"]
    try:
        plan = planen(opt["optionValues"], PLAN, rueck)
    except ValueError as e:
        print(f"ABBRUCH (fail-closed): {e}")
        return 3
    for _, a, b in plan:
        print(f"{a!r} → {b!r}" + ("" if scharf else "  (TROCKEN)"))
    if not plan:
        print("nichts zu tun (Zielzustand)")
        return 0
    if not scharf:
        print(f"TROCKEN — SCHARF=1 schreibt ({nvar} Varianten bleiben)")
        return 0
    if not rueck:
        led = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}
        led.setdefault(HANDLE, {"produkt": p["id"], "option": opt["id"], "werte": [{"id": i, "alt": a, "neu": b} for i, a, b in plan], "varianten": nvar, "skus": sku_vorher})
        json.dump(led, open(LEDGER, "w"), ensure_ascii=False, indent=1)
    r = gql(M, {"p": p["id"], "o": {"id": opt["id"]}, "v": [{"id": i, "name": b} for i, a, b in plan]})["productOptionUpdate"]
    if r["userErrors"]:
        print("FEHLER", r["userErrors"])
        return 2
    ok = False
    for _ in range(8):
        time.sleep(2.5)
        q = gql(Q, {"h": HANDLE})["productByHandle"]
        namen = {ov["name"] for o in q["options"] if o["name"] == OPTION for ov in o["optionValues"]}
        ok = all(b in namen and a not in namen for _, a, b in plan) and q["variantsCount"]["count"] == nvar and sorted(v["sku"] for v in q["variants"]["nodes"]) == sku_vorher
        if ok:
            break
    print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"{len(plan)} Werte umbenannt, {nvar} Varianten, SKUs unverändert")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
