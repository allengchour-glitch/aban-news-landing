#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""klinge_set_0312.py — Sets mit einem Messer im Karton, deren TITEL kein Klingenwort trägt, aus dem Verkauf (03.12.2026, Top-Landeseiten-QA, Bündel B07).

KLASSE: `klingenregel.ist_handklinge` liest nur den Titel. «Stahlküchengeräte-Set 6-8 Stück» (Obst- und Küchenmesser im Set), «Picknick-Kochset für unterwegs (8-teilig)» («Enthält … Küchenmesser … Schere …»,
Galeriebilder 2/4/5 zeigen ein Santoku mit Stahlklinge), «Picknicktasche für 4 Personen» («… 1 Steakmesser …», `steak…messer` steht in der Regel unter «immer eine Klinge») und «Sieben-teiliger Fahrzeugfolien-Set»
(«… Stahlmesser, Universalmesser, Schlittenmesser …») sind für die Titelregel unsichtbar, liegen aber als Klinge im Paket: dieselbe Ursache wie #1016/#1017 (CJ nimmt an, versendet, bekommt «verbotener Artikel» zurück,
Kundin erstattet). Eine Frachtauskunft «ok» widerlegt das nicht (Lehre 16.09.).

WAS ES TUT: je Eintrag der Liste PLAN → Status DRAFT + Tags `cj-nicht-versendbar-ch`, `handklinge-kein-ch-versand` (nur `tagsAdd`, nie `productUpdate(tags)`; `cj_versand_ch_revive.RISIKO` kennt den Sperr-Tag, kein Rückholer reaktiviert).
Das Produkt bleibt im Shop (DRAFT), der Vorher-Zustand steht im Ledger `dropship/klinge-set-0312.json`; Rückweg `--zurueck` (nur auf Anweisung des Betreibers). Eine Zeile je Produkt kommt zusätzlich in `dropship/landeseiten-qa-0312-klinge-set.txt`.

BEWUSST NICHT in der Liste (Betreiber-/CJ-Frage, siehe `dropship/LANDESEITEN-QA-0312.md`): ≈ 10 «Besteck-Set»-Artikel mit Tafelmesser (Titel ohne «Messer», 3–30 Teile; Titanium-Spork mit «passendem Messer»), Buttermesser in der Butterdose,
Gemüseschneider/Mandoline/Allesschneider (gekapselte Klinge, Geräte-Ausnahme der Regel), Schärfer/Halter/Wetzstahl (Zubehör), Schaumstoffmesser am Hundekostüm (Deko), Armband mit «Messer» als Motiv. Ob CJ Besteck mit Tafelmessern in die Schweiz fährt, ist nicht belegt
(0 Bestellungen mit Besteck in den 50 Bestellungen; die beiden Klingenbestellungen waren Taschenmesser).

  python3 automation/klinge_set_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/klinge_set_0312.py      # DRAFT + Tags, liest per nodes(ids:) zurück
  SCHARF=1 python3 automation/klinge_set_0312.py --zurueck
  python3 automation/klinge_set_0312.py --pruefen     # eine Zeile «KLINGEN-SET: …» (nur lesen)
  python3 automation/klinge_set_0312.py --selbsttest
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LEDGER = os.path.join(REPO, "dropship", "klinge-set-0312.json")
PROTOKOLL = os.path.join(REPO, "dropship", "landeseiten-qa-0312-klinge-set.txt")
TAGS = ["cj-nicht-versendbar-ch", "handklinge-kein-ch-versand"]

# (Handle, was im Paket liegt)
PLAN = [
    ("stahlkuchengerate-set-6-8-stuck-827008", "Obstmesser + Küchenmesser im Set (morgens gedraftet, Befund b8b-10)"),
    ("picknick-kochset-fur-unterwegs-8-teilig-963968", "Küchenmesser + Schere; Galeriebild 2/4/5 Santoku mit Stahlklinge (Befund B07)"),
    ("picknicktasche-fur-4-personen-63975d", "1 Steakmesser im Lieferumfang («steak…messer» = immer eine Klinge)"),
    ("sieben-teiliger-fahrzeugfolien-set-52c4b3", "Werkzeugset mit Stahlmesser, Universalmesser, Schlittenmesser"),
]

Q_H = 'query($h:String!){ productByHandle(handle:$h){ id handle title status tags } }'
Q_N = 'query($i:[ID!]!){ nodes(ids:$i){ ... on Product{ id handle status tags } } }'
M_U = 'mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id } userErrors{ field message } } }'
M_TA = 'mutation($id:ID!,$t:[String!]!){ tagsAdd(id:$id,tags:$t){ userErrors{ field message } } }'
M_TR = 'mutation($id:ID!,$t:[String!]!){ tagsRemove(id:$id,tags:$t){ userErrors{ field message } } }'


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:90]!r} ≠ {str(soll)[:90]!r}")
    handles = [h for h, _ in PLAN]
    gleich("vier Produkte", len(PLAN), 4)
    gleich("Handles eindeutig", len(set(handles)), len(handles))
    gleich("kein Zubehör (Schärfer/Halter/Block/Wetzstahl) in der Liste", [h for h in handles if re.search(r"scharf|schaerf|halter|block|wetz|schleif", h)], [])
    gleich("kein Besteck-Set in der Liste (offene Frage an CJ/Betreiber)", [h for h in handles if "besteck" in h], [])
    gleich("jede Zeile nennt, was im Paket liegt", all(len(w) > 15 for _, w in PLAN), True)
    w = open(os.path.join(HIER, "klinge_ch_wache.py"), encoding="utf-8").read()
    gleich("Sperr-Tag und Tag-Paar wie in klinge_ch_wache.py", ('SPERR_TAG = "handklinge-kein-ch-versand"' in w and 'TAGS = ["cj-nicht-versendbar-ch", SPERR_TAG]' in w), True)
    r = open(os.path.join(HIER, "cj_versand_ch_revive.py"), encoding="utf-8").read()
    gleich("Rückholer kennt den Sperr-Tag (kein Reaktivieren)", '"handklinge-kein-ch-versand"' in r, True)
    gleich("TAGS = die beiden Sperr-Tags", TAGS, ["cj-nicht-versendbar-ch", "handklinge-kein-ch-versand"])
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    rueck = "--zurueck" in argv
    prod = []
    for h, wort in PLAN:
        p = (gql(Q_H, {"h": h}) or {}).get("productByHandle")
        if not p:
            print(f"{h}: nicht gefunden — übersprungen")
            continue
        prod.append((p, wort))
    if "--pruefen" in argv:
        aktiv = [p["handle"][:36] for p, _ in prod if p["status"] == "ACTIVE"]
        print("KLINGEN-SET: " + (f"alle {len(prod)} Sets mit Messer im Paket sind aus dem Verkauf" if not aktiv else f"{len(aktiv)} noch aktiv: " + ", ".join(aktiv)))
        return 1 if aktiv else 0
    ledger = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}
    rc = 0
    ids = []
    for p, wort in prod:
        if rueck:
            if p["status"] == "ACTIVE" and not (set(TAGS) & set(p["tags"])):
                print(f"{p['handle'][:48]}: schon ACTIVE ohne Sperr-Tags — nichts zu tun")
                continue
            print(f"{p['handle'][:48]}: {p['status']} → ACTIVE, Tags weg" + ("" if scharf else "  (TROCKEN)"))
        else:
            if p["status"] != "ACTIVE" and set(TAGS) <= set(p["tags"]):
                print(f"{p['handle'][:48]}: schon DRAFT + Sperr-Tags — nichts zu tun")
                ids.append(p["id"])
                continue
            if p["status"] != "ACTIVE":
                # DRAFT ohne unsere Tags: nur die Tags ergänzen (kein Rückholer darf es reaktivieren)
                print(f"{p['handle'][:48]}: {p['status']} — nur Sperr-Tags ergänzen" + ("" if scharf else "  (TROCKEN)"))
            else:
                print(f"{p['handle'][:48]}: ACTIVE → DRAFT + Sperr-Tags · im Paket: {wort}" + ("" if scharf else "  (TROCKEN)"))
        if not scharf:
            continue
        if not rueck and p["handle"] not in ledger:
            ledger[p["handle"]] = {"id": p["id"], "status_vorher": p["status"], "tags_vorher": p["tags"], "im_paket": wort}
            json.dump(ledger, open(LEDGER, "w"), ensure_ascii=False, indent=1)
            with open(PROTOKOLL, "a", encoding="utf-8") as fh:
                fh.write(f"2026-12-03 {p['handle']} gedraftet ({wort}). Rückweg: status ACTIVE + Tags {', '.join(TAGS)} entfernen (klinge_set_0312.py --zurueck).\n")
        if rueck or p["status"] == "ACTIVE":
            r = gql(M_U, {"p": {"id": p["id"], "status": "ACTIVE" if rueck else "DRAFT"}})["productUpdate"]
            if r["userErrors"]:
                print("  FEHLER productUpdate", r["userErrors"])
                rc = rc or 2
                continue
        r = gql(M_TR if rueck else M_TA, {"id": p["id"], "t": TAGS})["tagsRemove" if rueck else "tagsAdd"]
        if r["userErrors"]:
            print("  FEHLER Tags", r["userErrors"])
            rc = rc or 2
            continue
        ids.append(p["id"])
    if scharf and ids:
        ok = False
        for _ in range(8):
            time.sleep(2.5)
            nodes = gql(Q_N, {"i": ids})["nodes"]
            ok = all((n["status"] == ("ACTIVE" if rueck else "DRAFT")) and (not (set(TAGS) & set(n["tags"])) if rueck else set(TAGS) <= set(n["tags"])) for n in nodes if n)
            if ok:
                break
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"{len(ids)} Produkte per nodes(ids:)")
        rc = rc or (0 if ok else 2)
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
