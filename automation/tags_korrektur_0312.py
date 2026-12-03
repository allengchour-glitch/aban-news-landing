#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tags_korrektur_0312.py — fünf Fehlkarten aus Kuratier-Kollektionen nehmen, indem der eine Kuratier-Tag entfernt wird (03.12.2026, Top-Landeseiten-QA, Bündel B29).

BEFUND (Reproduktion + Bildsichtung, 03.12. 09:25–09:31 UTC; jede Karte in den ersten 24 ihrer Kollektion):
  · «Gruselpuppe 50 cm weiss» (weisse Geisterpuppe, Halloween) auf Platz 10 von `spielzeug-ch-lager` — die Weihnachts-Ankündigung führt seit heute früh genau dorthin (Regel: Tag `spielzeug-ch-front`).
  · «Herz-Print Pyjama-Set für Eltern & Kind» (Herzen, «HUG ME») und «Bambus-Baumwoll-Pyjama für Eltern & Kind» (Herbst-, Pilz-, Blumenmuster) in `weihnachtspyjama-familie` (Regel: Tag `such-weihnachtspyjama`) — kein Weihnachtsmotiv.
  · «Dirndl rot» (Kostüm, CHF 66.90) auf Platz 4 von `weihnachten-2026` (Regel: Tag `weihnachten`); die eigene Tag-Wache führt es als «unverdient, nur gemeldet».
  · «Automatisches Haar-Flechtsystem» (Kinderspielzeug ab 6, Typ «Spass-Elektronik») auf Platz 8 von `glaetteisen-locken-foehn` (Regel: Tag `sort-glaetteisen-locken-foehn`).
Alle vier Kollektionen sind reine Tag-Regeln: der Tag weg = die Karte weg, das Produkt bleibt im Shop und in allen anderen Kollektionen. Die Tags werden nur beim Import (`cj_category_fill.mjs`, `pluesch_textil_fix.py`) bzw. von Hand gesetzt, kein Lauf setzt sie wieder.
Der Tag `sort-glaetteisen-locken-foehn` kommt aus der Kategorien-Engine (`kategorien_anlegen.mjs PHASE=tags`): ein erneuter Lauf mit der heutigen Regel setzt ihn wieder — dann gehört die Regel des Haar-Flechtsystems verengt (Betreiber-/Engine-Pflege), nicht dieses Skript.
NICHT angefasst: «Smart Lamp mit RGB- und Warmlicht» und «PS5 Portal Ladestation» in `pc-gaming` (Titelregel «RGB», nicht Tag — Regeländerung der Sammlung), «Weihnachts-Pyjama für Mutter & Tochter» (Titelbild Leopard, Entscheid Bild).

  python3 automation/tags_korrektur_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/tags_korrektur_0312.py      # tagsRemove, liest per nodes(ids:) zurück
  SCHARF=1 python3 automation/tags_korrektur_0312.py --zurueck   # tagsAdd derselben Tags
  python3 automation/tags_korrektur_0312.py --selbsttest
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LEDGER = os.path.join(REPO, "dropship", "tags-korrektur-0312.json")

# (Handle, Tag, Grund)
PLAN = [
    ("dirndl-rot-fgsshb2100", "weihnachten", "Kostüm, kein Weihnachtsgeschenk (Tag-Wache: unverdient)"),
    ("gruselpuppe-50-cm-weiss-fga910036", "spielzeug-ch-front", "Halloween-Gruselpuppe auf der Weihnachts-Geschenkseite"),
    ("herz-print-pyjama-set-fur-eltern-kind-620400", "such-weihnachtspyjama", "kein Weihnachtsmotiv (Herzen, «HUG ME»)"),
    ("bambus-baumwoll-pyjama-fur-eltern-kind-629000", "such-weihnachtspyjama", "kein Weihnachtsmotiv (Herbst-, Pilz-, Blumenmuster)"),
    ("automatisches-haar-flechtsystem-fur-kinder-762112", "sort-glaetteisen-locken-foehn", "Kinderspielzeug ab 6 in der Haargeräte-Kollektion"),
]

Q_H = 'query($h:String!){ productByHandle(handle:$h){ id handle title status tags } }'
Q_N = 'query($i:[ID!]!){ nodes(ids:$i){ ... on Product{ id tags } } }'
M_TA = 'mutation($id:ID!,$t:[String!]!){ tagsAdd(id:$id,tags:$t){ userErrors{ field message } } }'
M_TR = 'mutation($id:ID!,$t:[String!]!){ tagsRemove(id:$id,tags:$t){ userErrors{ field message } } }'


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:90]!r} ≠ {str(soll)[:90]!r}")
    gleich("fünf Einträge", len(PLAN), 5)
    gleich("Handle+Tag eindeutig", len({(h, t) for h, t, _ in PLAN}), 5)
    gleich("nur Kuratier-Tags, nie `cj-real`, `dropship`, `bild-ok`", [t for _, t, _ in PLAN if t in ("cj-real", "dropship", "bild-ok", "neu", "geschenkkarte")], [])
    gleich("keine Geschenkkarte in der Liste (deren weihnachten-Tag ist Absicht)", [h for h, _, _ in PLAN if "geschenkkarte" in h or "gift-card" in h], [])
    gleich("jede Zeile hat einen Grund", all(len(g) > 12 for _, _, g in PLAN), True)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    rueck = "--zurueck" in argv
    ledger = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}
    rc, ids = 0, []
    for h, tag, grund in PLAN:
        p = (gql(Q_H, {"h": h}) or {}).get("productByHandle")
        if not p:
            print(f"{h}: nicht gefunden — übersprungen")
            rc = rc or 3
            continue
        hat = tag in p["tags"]
        if rueck:
            if hat:
                print(f"{h[:46]}: Tag {tag} schon da — nichts zu tun")
                continue
            print(f"{h[:46]}: Tag {tag} wieder setzen" + ("" if scharf else "  (TROCKEN)"))
        else:
            if not hat:
                print(f"{h[:46]}: Tag {tag} schon weg — nichts zu tun")
                continue
            print(f"{h[:46]}: Tag {tag} entfernen · {grund}" + ("" if scharf else "  (TROCKEN)"))
        if not scharf:
            continue
        if not rueck:
            ledger.setdefault(f"{h}|{tag}", {"id": p["id"], "tags_vorher": p["tags"], "grund": grund})
            json.dump(ledger, open(LEDGER, "w"), ensure_ascii=False, indent=1)
        r = gql(M_TA if rueck else M_TR, {"id": p["id"], "t": [tag]})["tagsAdd" if rueck else "tagsRemove"]
        if r["userErrors"]:
            print("  FEHLER", r["userErrors"])
            rc = rc or 2
            continue
        ids.append((p["id"], tag))
    if scharf and ids:
        ok = False
        for _ in range(8):
            time.sleep(2.5)
            nodes = {x["id"]: x["tags"] for x in gql(Q_N, {"i": [i for i, _ in ids]})["nodes"] if x}
            ok = all((t in nodes.get(i, [])) if rueck else (t not in nodes.get(i, [t])) for i, t in ids)
            if ok:
                break
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"{len(ids)} Tag-Änderungen per nodes(ids:)")
        rc = rc or (0 if ok else 2)
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
