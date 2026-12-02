#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""uhren_unterkoll_regeln_0212.py — «Herrenuhren» und «Damenuhren» fangen auch «Herren-Armbanduhr», «Damen Quarzuhr» (02.12.2026).

ANLASS: Ampel «UNTERKATEGORIEN: Uhren 58 % ohne Unterkollektion» (gemessen 01.12.: 1'732 von 2'957 aktiven Uhren). Die beiden Menü-
Kollektionen `uhren-herren` und `uhren-damen` stammen aus `make_more_subcollections.mjs` und suchten nur die Titel «Herrenuhr /
Herren-Uhr / Herren Uhr» (bzw. Damen…): «Herren-Armbanduhr», «Herren Quarz-Uhr», «Saphir Business Automatikuhr für Herren»,
«Damen Quarzuhr» fielen durch — 562 Uhren mit «Herren», 69 mit «Damen» im Titel standen in KEINER Unterkollektion.

NEU: UND-Regel: Typ = «Uhren» UND Titel enthält «Herren» (bzw. «Damen») UND Titel enthält NICHT eines der Zubehör-/Smart-Wörter
(Uhrenarmband, Ersatzarmband, «Armband für», Smartwatch, Fitness-Tracker …; die haben eigene Kollektionen). Offline gegen die 2'957
aktiven Uhren gerechnet (02.12.): Herren 303 → 912 (611 neu, 2 weniger), Damen 51 → 128 (77 neu); Stichproben der Neuzugänge sind
Armbanduhren/Quarzuhren/Chronographen; Abdeckung aller Uhren-Unterkollektionen 42 % → 60 %. Der Rest (≈ 1'170 ohne Geschlecht im Titel,
«Quarzuhr 340, Armbanduhr 148, Sportuhr 130, Kalender 79») braucht die Uhren-Taxonomie (origin/main: dropship/taxonomie-2610-b/
bereiche/schmuck-uhren.json) — nicht Teil dieses Skripts. Handles, Titel, Menü und Reihenfolge bleiben unverändert; kein täglicher Job
schreibt diese Regeln (geprüft: weder kategorie_rein*.py noch ein Aufseher-Lauf).

  python3 automation/uhren_unterkoll_regeln_0212.py              # Trockenlauf: liest live, zeigt alt → neu je Kollektion
  SCHARF=1 python3 automation/uhren_unterkoll_regeln_0212.py     # Sicherung, schreiben, zurücklesen
  SCHARF=1 python3 automation/uhren_unterkoll_regeln_0212.py --zurueck   # alte Regeln aus der Sicherung zurückschreiben
  python3 automation/uhren_unterkoll_regeln_0212.py --selbsttest # ohne Netz
Sicherung: dropship/kategorien-sicherung/<handle>.uhren-0212.json
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

KOLL = {"uhren-herren": "Herren", "uhren-damen": "Damen"}
# Zubehör und Smart-Ware gehören nicht zu «Herrenuhren»/«Damenuhren» (eigene Kollektionen: uhrenarmbaender, smartwatches-wearables).
# Bewusst NICHT «armbänder»: «Herrenuhr mit Wechselarmbändern» ist eine Uhr.
AUSSCHLUSS = ["Uhrenarmband", "Uhrarmband", "Ersatzarmband", "Uhrband", "Armband für", "Smartwatch", "Smart Watch",
              "Fitness-Tracker", "Fitnesstracker", "Fitnessarmband", "Fitnessuhr", "Smartband", "Smart-Band"]
SICH = os.path.join(HIER, "..", "dropship", "kategorien-sicherung")


def regeln(wort):
    """Rein: die Regelliste (Shopify-Form) einer Kollektion."""
    return ([{"column": "TYPE", "relation": "EQUALS", "condition": "Uhren"},
             {"column": "TITLE", "relation": "CONTAINS", "condition": wort}]
            + [{"column": "TITLE", "relation": "NOT_CONTAINS", "condition": a} for a in AUSSCHLUSS])


def trifft(produkt, regelliste, oder=False):
    """Rein: Shopify-Semantik der Smart-Collection-Regeln (Teilstring ohne Gross-/Kleinschreibung, Typ-Gleichheit)."""
    def eine(r):
        t = {"TITLE": produkt.get("title", ""), "TYPE": produkt.get("productType", "")}[r["column"]].lower()
        c = r["condition"].lower()
        return {"CONTAINS": c in t, "NOT_CONTAINS": c not in t, "EQUALS": t == c}[r["relation"]]
    erg = [eine(r) for r in regelliste]
    return any(erg) if oder else all(erg)


def gleich(ist, soll):
    """Rein: sind zwei Regelsätze (UND) gleich — Reihenfolge egal."""
    f = lambda rs: sorted((r["column"], r["relation"], r["condition"]) for r in rs)
    return bool(ist) and not ist.get("appliedDisjunctively") and f(ist.get("rules") or []) == f(soll)


def selbsttest():
    H, D = regeln("Herren"), regeln("Damen")
    P = lambda t, typ="Uhren": {"title": t, "productType": typ}
    erg = [
        ("Herren-Armbanduhr mit Kalender ∈ Herren", trifft(P("Herren-Armbanduhr mit Kalender"), H)),
        ("Saphir Business Automatikuhr für Herren ∈ Herren", trifft(P("Saphir Business Automatikuhr für Herren"), H)),
        ("Herrenuhr (alte Schreibweise) ∈ Herren", trifft(P("Herrenuhr klassisch"), H)),
        ("Gross-/Kleinschreibung egal", trifft(P("HERREN QUARZUHR"), H)),
        ("Herrenuhr mit Wechselarmbändern im Geschenkset ∈ Herren (Uhr, kein Zubehör)", trifft(P("Herrenuhr mit Wechselarmbändern im Geschenkset"), H)),
        ("Damen Quarzuhr ∈ Damen, ∉ Herren", trifft(P("Damen Quarzuhr mit Kalender"), D) and not trifft(P("Damen Quarzuhr mit Kalender"), H)),
        ("Unisex «Damen und Herren» ∈ beide", trifft(P("Multifunktions-Armbanduhr für Damen und Herren"), H) and trifft(P("Multifunktions-Armbanduhr für Damen und Herren"), D)),
        ("Uhrenarmband für Herren ∉ Herren", not trifft(P("Edelstahl-Uhrenarmband für Herren"), H)),
        ("Stoff-Armband für Herrenuhr ∉ Herren", not trifft(P("Elastisches Stoff-Armband für Herrenuhr"), H)),
        ("Smartwatch für Herren ∉ Herren", not trifft(P("Smartwatch für Herren mit GPS"), H)),
        ("Fitness-Tracker Damen ∉ Damen", not trifft(P("Fitness-Tracker für Damen"), D)),
        ("Herren-Geldbörse (anderer Typ) ∉ Herren", not trifft(P("Herren-Geldbörse aus Leder", typ="Geldbörsen"), H)),
        ("Herren-Uhrenbox (anderer Typ) ∉ Herren", not trifft(P("Herren Uhrenbox mit Fenster", typ="Aufbewahrung"), H)),
        ("alte Regel kannte «Herren-Armbanduhr» NICHT (Beleg für den Befund)",
         not trifft(P("Herren-Armbanduhr mit Kalender"), [{"column": "TITLE", "relation": "CONTAINS", "condition": c} for c in ("Herrenuhr", "Herren-Uhr", "Herren Uhr")], oder=True)),
        ("Regel ist UND (nicht ODER) und enthält den Typ", gleich({"appliedDisjunctively": False, "rules": regeln("Herren")}, regeln("Herren"))
         and not gleich({"appliedDisjunctively": True, "rules": regeln("Herren")}, regeln("Herren"))),
        ("Regelzahl unter dem Shopify-Limit (60)", len(regeln("Herren")) < 60),
        ("kein Ausschlusswort ist ein Teil von «armbanduhr»", not any(a.lower() in "herren-armbanduhr quarzuhr chronograph" for a in AUSSCHLUSS)),
    ]
    ok = 0
    for name, gut in erg:
        ok += bool(gut)
        print(f"  {'ok ' if gut else 'FEHLER'} {name}")
    print(f"SELBSTTEST {'OK' if ok == len(erg) else 'FEHLER'}: {ok}/{len(erg)}")
    return ok == len(erg)


def lesen(gql, handle):
    d = gql('query($h:String!){collectionByHandle(handle:$h){id title productsCount{count} ruleSet{appliedDisjunctively rules{column relation condition}}}}', {"h": handle})["collectionByHandle"]
    if not d:
        raise SystemExit(f"{handle}: Kollektion nicht gefunden")
    return d


def schreiben(gql, cid, regelliste):
    r = gql("mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{id} userErrors{field message}}}",
            {"i": {"id": cid, "ruleSet": {"appliedDisjunctively": False, "rules": regelliste}}})["collectionUpdate"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {r['userErrors']}")


def main():
    args = sys.argv[1:]
    if args == ["--selbsttest"]:
        return 0 if selbsttest() else 1
    if args not in ([], ["--zurueck"]):   # nie still live arbeiten (Lehre 5)
        print(f"unbekannter Schalter {args} — erlaubt: --zurueck, --selbsttest", file=sys.stderr)
        return 2
    zurueck = args == ["--zurueck"]
    scharf = os.environ.get("SCHARF") == "1"
    from kaufwille_zeile import gql
    rc = 0
    for handle, wort in KOLL.items():
        d = lesen(gql, handle)
        pfad = os.path.join(SICH, f"{handle}.uhren-0212.json")
        if zurueck:
            if not os.path.exists(pfad):
                print(f"{handle}: keine Sicherung ({pfad}) — nichts zurückgeschrieben"); rc = 1; continue
            alt = json.load(open(pfad, encoding="utf-8"))
            ziel = alt["ruleSet"]["rules"]
            oder = alt["ruleSet"]["appliedDisjunctively"]
        else:
            ziel, oder = regeln(wort), False
        schon = gleich(d["ruleSet"], ziel) if not oder else (d["ruleSet"] or {}).get("appliedDisjunctively") and sorted((r["column"], r["relation"], r["condition"]) for r in d["ruleSet"]["rules"]) == sorted((r["column"], r["relation"], r["condition"]) for r in ziel)
        print(f"{handle}: {d['productsCount']['count']} Produkte (alle Status) · Regeln {len(d['ruleSet']['rules'])} ({'ODER' if d['ruleSet']['appliedDisjunctively'] else 'UND'}) → {len(ziel)} ({'ODER' if oder else 'UND'}) · {'schon so' if schon else 'ändert sich'}")
        if schon or not scharf:
            continue
        if not zurueck:
            os.makedirs(SICH, exist_ok=True)
            if not os.path.exists(pfad):   # die ERSTE Sicherung (Zustand vor dem Eingriff) bleibt
                json.dump({"id": d["id"], "title": d["title"], "ruleSet": d["ruleSet"], "productsCount": d["productsCount"]["count"]},
                          open(pfad, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        if oder:   # Rückweg einer ODER-Regel
            r = gql("mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{field message}}}",
                    {"i": {"id": d["id"], "ruleSet": {"appliedDisjunctively": True, "rules": ziel}}})["collectionUpdate"]
            if r["userErrors"]:
                raise SystemExit(f"userErrors {r['userErrors']}")
        else:
            schreiben(gql, d["id"], ziel)
        ok = False
        for _ in range(5):
            time.sleep(3)
            d2 = lesen(gql, handle)
            rs = d2["ruleSet"] or {}
            ok = bool(rs) and bool(rs.get("appliedDisjunctively")) == bool(oder) and sorted((r["column"], r["relation"], r["condition"]) for r in rs.get("rules") or []) == sorted((r["column"], r["relation"], r["condition"]) for r in ziel)
            if ok:
                break
        print(("  RÜCKGELESEN ✓ " if ok else "  ⚠️ RÜCKLESEN ABWEICHEND ") + f"Regeln {len(rs.get('rules') or [])}, Produkte jetzt {d2['productsCount']['count']} (füllt sich im Hintergrund)")
        rc = rc or (0 if ok else 1)
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
    return rc


if __name__ == "__main__":
    sys.exit(main())
