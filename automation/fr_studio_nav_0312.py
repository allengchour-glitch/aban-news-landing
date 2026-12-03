#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_studio_nav_0312.py — der erste Menüpunkt der französischen Seiten heisst «Selbst gestalten» (03.12.2026, Top-Landeseiten-QA, Befund b1a-2).

BEFUND (Prüfer, Handy + Desktop): im französischen Hauptmenü steht der erste Eintrag auf Deutsch, alle anderen auf Französisch. Ursache: der Eintrag kommt nicht aus dem Menü, sondern aus dem Snippet
`snippets/luxe-studio-navigation-link.liquid` (setzt den Link ein, wenn das Menü die Sammlung «selbst-gestalten-1» nicht enthält) und liest seinen Text aus dem Theme-Übersetzungsschlüssel
`luxe_studio.navigation_title` — der hat in `OnlineStoreThemeLocaleContent` keine französische Übersetzung (GEMESSEN 03.12.: das ganze Namensfeld `luxe_studio.*`, 111 Schlüssel, steht ohne fr).
Der Menü-Eintrag «Selbst gestalten» (Link 798550753665) und der Hero auf der Startseite heissen französisch schon «Personnaliser» — dieselbe Übersetzung kommt hierher.

NUR DIESER EINE Schlüssel (der Rest des Designstudios ist ein eigener Auftrag): Lücke füllen, nie überschreiben, nur wenn der deutsche Wortlaut und der Digest stimmen.

  python3 automation/fr_studio_nav_0312.py              # Trockenlauf
  python3 automation/fr_studio_nav_0312.py --live       # registriert, Liste für den Rückweg nach dropship/fr-studio-nav-0312-liste.json, liest zurück
  python3 automation/fr_studio_nav_0312.py --zurueck    # entfernt genau diese Übersetzung wieder (translationsRemove)
  python3 automation/fr_studio_nav_0312.py --selbsttest
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
LISTE = os.path.join(REPO, "dropship", "fr-studio-nav-0312-liste.json")
THEME_ID = "214565814663"
RID = "gid://shopify/OnlineStoreThemeLocaleContent/" + THEME_ID
# Schlüssel → (erwarteter deutscher Wortlaut, Französisch)
PLAN = {"luxe_studio.navigation_title": ("Selbst gestalten", "Personnaliser")}

Q = 'query($i:ID!,$l:String!){ translatableResource(resourceId:$i){ translatableContent{ key value digest } translations(locale:$l){ key value outdated } } }'
M_REG = 'mutation($i:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$i, translations:$t){ userErrors{ message field } } }'
M_WEG = 'mutation($i:ID!,$k:[String!]!){ translationsRemove(resourceId:$i, translationKeys:$k, locales:["fr"]){ userErrors{ message field } } }'


def planen(inhalt, uebersetzungen):
    """([(key, fr, digest)], [Meldung]) — nur Lücken, nur bei passendem deutschem Wortlaut."""
    aus, meld = [], []
    de = {c["key"]: c for c in inhalt}
    fr = {t["key"]: t for t in uebersetzungen}
    for key, (erwartet, fr_text) in PLAN.items():
        c = de.get(key)
        if not c:
            meld.append(f"{key}: Schlüssel fehlt in der Ressource")
        elif c["value"].strip() != erwartet:
            meld.append(f"{key}: deutscher Wortlaut {c['value']!r} ≠ erwartet {erwartet!r} — übersprungen")
        elif key in fr:
            meld.append(f"{key}: hat schon fr {fr[key]['value']!r} — nicht überschrieben")
        else:
            aus.append((key, fr_text, c["digest"]))
    return aus, meld


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {ist!r} ≠ {soll!r}")
    de = [{"key": "luxe_studio.navigation_title", "value": "Selbst gestalten", "digest": "abc"}]
    gleich("Lücke wird geplant", planen(de, []), ([("luxe_studio.navigation_title", "Personnaliser", "abc")], []))
    gleich("vorhandene Übersetzung bleibt", planen(de, [{"key": "luxe_studio.navigation_title", "value": "X", "outdated": False}])[0], [])
    gleich("geänderter deutscher Wortlaut → übersprungen", planen([{**de[0], "value": "Gestalten"}], [])[0], [])
    gleich("Schlüssel fehlt → übersprungen", planen([], [])[0], [])
    gleich("kein Eszett, keine Zusage", ("ß" in PLAN["luxe_studio.navigation_title"][1]), False)
    gleich("gleiche Übersetzung wie Menü-Link und Hero", PLAN["luxe_studio.navigation_title"][1], "Personnaliser")
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    if "--zurueck" in argv:
        if not os.path.exists(LISTE):
            print("keine Liste — nichts zu entfernen"); return 0
        keys = [e["key"] for e in json.load(open(LISTE))]
        r = gql(M_WEG, {"i": RID, "k": keys})["translationsRemove"]
        print("entfernt:", keys, "userErrors:", r["userErrors"])
        return 1 if r["userErrors"] else 0
    r = gql(Q, {"i": RID, "l": "fr"})["translatableResource"]
    aus, meld = planen(r["translatableContent"], r["translations"])
    for m in meld:
        print("·", m)
    print(f"{len(aus)} Übersetzung(en) geplant:", [(k, v) for k, v, d in aus])
    if "--live" not in argv or not aus:
        print("TROCKEN — --live registriert" if aus else "nichts zu tun")
        return 0
    for key, fr, dig in aus:
        rr = gql(M_REG, {"i": RID, "t": [{"locale": "fr", "key": key, "value": fr, "translatableContentDigest": dig}]})["translationsRegister"]
        if rr["userErrors"]:
            print("FEHLER", key, rr["userErrors"]); return 2
    json.dump([{"key": k, "fr": v, "digest": d} for k, v, d in aus], open(LISTE, "w"), ensure_ascii=False, indent=1)
    ok = False
    for _ in range(6):
        time.sleep(2.5)
        r2 = gql(Q, {"i": RID, "l": "fr"})["translatableResource"]
        have = {t["key"]: t for t in r2["translations"]}
        ok = all(k in have and have[k]["value"] == v and not have[k]["outdated"] for k, v, d in aus)
        if ok:
            break
    print("RÜCKGELESEN ✓" if ok else "⚠️ RÜCKLESEN FEHLT")
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
