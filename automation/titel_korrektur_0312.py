#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""titel_korrektur_0312.py — Kartentitel mit Grammatik-, Tipp-, Umschrift- und Englisch-Fehlern korrigieren (03.12.2026, Top-Landeseiten-QA, Bündel B43/B44).

BEFUND (Prüfer, Kollektionskarten): in den Weihnachts-/Geschenk-Kollektionen und weiteren Seiten stehen Titel wie «Weihnachtliche Hausschuh», «Runder Edelstahl-Armband», «Elastische Stoffhuelle», «Blauzahn-Tastatur», «Gesichtsvisier blau-violet»,
«LED Lichterkette Icicle», «Makeup-Pinsel-Set … Holz-Handle», «Abstrakte Tiermalerei für Ihr Wohnzimmer» (Sie-Form, der Shop duzt), «Washed Machete Jeans» («Machete» liest sich wie eine Waffe).
Bei zwei Gruppen wurde NICHT nur die Grammatik geändert, und genau dort lag mein erster Entwurf falsch («Elastische Stoffhuelle» ist KEIN Sofabezug, sondern Strickstoff zum Selbernähen, Beige):
  · INHALTLICH an der Produktbeschreibung (Admin-API, 03.12.) gegengeprüft: Elastischer Strickstoff (Beschreibung: «gestrickter Stoff … Selbernähen … Beige»), Mantel (Option «Grösse» heisst 1XL–5XL, der Titel behält die Spanne),
    Tanzstiefel (Obermaterial Seide, Ledersohle: «mit weichen Sohlen», nicht Einzahl), Kerzenhalter (Beschreibung: Keramik, für Kerzen und Räucherstäbe), Kuschelkissen (Beschreibung: «Kissen mit integrierter Decke», Hundemotiv, Modelle A–E:
    darum kein «Husky»), Plüschtier (Beschreibung: «ca. 40 cm», Pinguin/Schwein/Panda/Braunbär).
  · REIN SPRACHLICH (Fall, Zahl, Rechtschreibung; Bedeutung unverändert): Hausschuhe, 28-teiliges, Herzfrequenz & SpO2, Rundes Armband, blau-violett, Pufferjacke, Keramik, Holzgriff, Eiszapfen, dein Wohnzimmer, Bluetooth (= «Blauzahn», wörtliche
    Übersetzung; die Beschreibung sagt «per Funk, bis zu drei Geräte koppeln»).
  · BEWUSST NICHT geändert: «Skull-Ring» (Lehnwort, das im Schmuckhandel gesucht wird; der Ring hängt in `punk-gothic-schmuck`, eine Titelregel könnte ihn verlieren) und alles, was nach Wortwahl statt nach Fehler aussieht.
Rest der Beschreibung der Tanzstiefel («Latinen-Tanzstiefel …» im ersten Satz) bleibt vorerst unverändert (nur die Karte/der Titel).

WAS ES TUT: je Eintrag den Titel nur ändern, wenn GENAU ein Produkt (egal welcher Status) den alten Titel exakt trägt; der Handle (URL) bleibt unverändert. Vorher-Titel im Ledger `dropship/titel-korrektur-0312.json`, Rückweg `--zurueck`.
Folge: eine vorhandene französische Titel-Übersetzung wird «veraltet» (bleibt aber sichtbar) und vom FR-Lauf (`fr_veraltet_0312.py`) neu gemacht.

  python3 automation/titel_korrektur_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/titel_korrektur_0312.py      # schreibt, liest zurück
  SCHARF=1 python3 automation/titel_korrektur_0312.py --zurueck
  python3 automation/titel_korrektur_0312.py --selbsttest
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LEDGER = os.path.join(REPO, "dropship", "titel-korrektur-0312.json")

TITEL = [   # (alt, neu)
    ("Weihnachtliche Hausschuh", "Weihnachtliche Hausschuhe"),
    ("28-teilige Weihnachtsbaumschmuck-Kugel-Set", "28-teiliges Weihnachtsbaumschmuck-Kugel-Set"),
    ("Smartwatch mit Herzfrequenz& SpO2", "Smartwatch mit Herzfrequenz & SpO2"),
    ("Blauzahn-Tastatur, rollbar, 196 g", "Bluetooth-Tastatur, rollbar, 196 g"),
    ("Runder Edelstahl-Armband", "Rundes Edelstahl-Armband"),
    ("Gesichtsvisier blau-violet", "Gesichtsvisier blau-violett"),
    ("Elastische Stoffhuelle", "Elastischer Strickstoff zum Selbernähen, Beige"),
    ("Kurz geschnittener bunter Pufferjacke mit Kapuze", "Kurz geschnittene bunte Pufferjacke mit Kapuze"),
    ("Weitläufiger, mit Kapuze, schwarzer Mantel – 1XL-5XL", "Schwarzer Mantel mit Kapuze – 1XL-5XL"),
    ("Latinen-Tanzstiefel mit weichem Sohlen", "Latein-Tanzstiefel mit weichen Sohlen"),
    ("Abstrakte Tiermalerei für Ihr Wohnzimmer", "Abstrakte Tiermalerei für dein Wohnzimmer"),
    ("Ceramik-Ätherkerzenhalter Lotus", "Keramik-Kerzenhalter Lotus für Kerzen und Räucherstäbe"),
    ("Makeup-Pinsel-Set 11-teilig, Holz-Handle", "Makeup-Pinsel-Set 11-teilig, Holzgriff"),
    ("LED Lichterkette Icicle 3,5 m, 96 Lampen", "LED-Lichterkette Eiszapfen 3,5 m, 96 Lampen"),
    ("Washed Machete Jeans für Herren", "Washed Jeans für Herren"),
    ("Husky Nap Pillow Kuscheldecke", "Hunde-Kuschelkissen mit integrierter Decke"),
    ("Tier-Plüschtier «Warm Companionship»", "Tier-Plüschtier, ca. 40 cm"),
]

Q_S = 'query($q:String!){ products(first:6, query:$q){ nodes{ id handle title status } } }'
Q_N = 'query($i:[ID!]!){ nodes(ids:$i){ ... on Product{ id title } } }'
M_U = 'mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id } userErrors{ field message } } }'


def suche_exakt(gql, titel):
    """Alle Produkte, deren Titel EXAKT `titel` ist (Suche nach den Wörtern, danach exakter Vergleich)."""
    q = " ".join(f'title:"{w}"' if " " not in w else f'title:"{w}"' for w in [titel.replace('"', "")])
    r = gql(Q_S, {"q": q})["products"]["nodes"]
    return [p for p in r if p["title"] == titel]


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:90]!r} ≠ {str(soll)[:90]!r}")
    gleich("Titel eindeutig (alt)", len({a for a, _ in TITEL}), len(TITEL))
    gleich("alt ≠ neu", [a for a, b in TITEL if a == b], [])
    gleich("kein Eszett in den neuen Titeln", any("ß" in b for _, b in TITEL), False)
    gleich("keine Sie-Form in den neuen Titeln", any(" Ihr " in f" {b} " or " Ihre " in f" {b} " or " Sie " in f" {b} " for _, b in TITEL), False)
    gleich("neue Titel höchstens 70 Zeichen", [b for _, b in TITEL if len(b) > 70], [])
    import re as _re
    gleich("jede Zahl des alten Titels steht im neuen (Mengen, Masse, Grössen gehen nicht verloren)", [a for a, b in TITEL if any(z not in b for z in _re.findall(r"\d+(?:,\d+)?", a))], [])
    gleich("kein neuer Titel ist leer oder kürzer als 12 Zeichen", [b for _, b in TITEL if len(b) < 12], [])
    gleich("kein Titel wird zur Waffe/Klinge (Machete, Messer, Dolch, Klinge)", [b for _, b in TITEL if _re.search(r"machete|messer|dolch|klinge|schwert", b, _re.I)], [])
    gleich("kein Gesundheitsversprechen im neuen Titel", [b for _, b in TITEL if _re.search(r"heil|therap|schmerz|linder|kur\b|medizin", b, _re.I)], [])
    gleich("«Skull-Ring» bleibt (bewusst nicht in der Liste)", [a for a, _ in TITEL if "Skull" in a], [])
    gleich("«Sofa» kommt nicht in den neuen Titeln vor (der Stoff ist kein Sofabezug)", [b for _, b in TITEL if "Sofa" in b], [])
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
    ids = []
    for alt, neu in TITEL:
        von, nach = (neu, alt) if rueck else (alt, neu)
        treffer = suche_exakt(gql, von)
        if len(treffer) != 1:
            if rueck or not suche_exakt(gql, nach):
                print(f"{von[:50]!r}: {len(treffer)} Treffer (erwartet 1) — übersprungen")
                rc = rc or 3
            else:
                print(f"{von[:50]!r}: schon im Zielzustand")
            continue
        p = treffer[0]
        print(f"{von[:48]!r} → {nach[:48]!r}  [{p['status']}, {p['handle'][:34]}]" + ("" if scharf else "  (TROCKEN)"))
        if not scharf:
            continue
        if not rueck:
            ledger[p["id"]] = {"handle": p["handle"], "alt": alt, "neu": neu}
            json.dump(ledger, open(LEDGER, "w"), ensure_ascii=False, indent=1)
        r = gql(M_U, {"p": {"id": p["id"], "title": nach}})["productUpdate"]
        if r["userErrors"]:
            print("  FEHLER", r["userErrors"])
            rc = rc or 2
            continue
        ids.append((p["id"], nach))
    if scharf and ids:
        ok = False
        for _ in range(8):
            time.sleep(2.5)
            nodes = {n["id"]: n["title"] for n in gql(Q_N, {"i": [i for i, _ in ids]})["nodes"] if n}
            ok = all(nodes.get(i) == t for i, t in ids)
            if ok:
                break
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"{len(ids)} Titel per nodes(ids:)")
        rc = rc or (0 if ok else 2)
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
