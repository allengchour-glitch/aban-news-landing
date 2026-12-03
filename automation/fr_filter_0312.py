#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_filter_0312.py — Filter-Beschriftungen der Kollektionen/Suche auf /fr (Search & Discovery, Ressourcentyp FILTER).

BEFUND (Landeseiten-QA b7a-17, GEMESSEN 03.12. 10:05 UTC live): auf jeder /fr-Kollektion und /fr/search steht die Filterleiste «Disponibilité | Prix | Type de produit | Farbe | Grösse | Catégorie»,
auf Kleider-/Rock-Kollektionen zusätzlich «Art der Rock-/Kleidlänge» und «Ärmellängentyp» — vier der acht Filter-Beschriftungen (OnlineStoreFilterSetting) haben KEINE fr-Übersetzung, während alle Filter-WERTE
daneben schon französisch sind (Taxonomie: «Blanc», «Noir», «Robes» …). Ursache: die Filter wurden am 02./06.10.2026 vom Betreiber in Search & Discovery neu angelegt (Klick, keine API); die fr-Beschriftung
wurde nur für die älteren vier registriert (29.06., 02.10., 06.10.) — für die neuen nie. Kein Wächter deckt den Typ FILTER ab (`fr_stand.py` kennt MENU/LINK/SHOP_POLICY + Landeseiten).

WAS ES TUT: nur `translationsRegister` (key «label», locale fr, digest-basiert, fail-closed: deutscher Wortlaut muss der Erwartung entsprechen). KEIN Theme, kein Preis, keine Versandzusage.
Optional (HYGIENE=1): die zwei als «veraltet» markierten (Verfügbarkeit/Preis → bleiben sichtbar) mit demselben Wert neu bestätigen.

  python3 automation/fr_filter_0312.py              # Trockenlauf (nur lesen)
  SCHARF=1 python3 automation/fr_filter_0312.py     # registriert, liest zurück
  SCHARF=1 python3 automation/fr_filter_0312.py --zurueck   # entfernt genau diese vier fr-Beschriftungen wieder (translationsRemove)
  python3 automation/fr_filter_0312.py --selbsttest
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

PREFIX = "gid://shopify/OnlineStoreFilterSetting/"
# numerische ID → (erwarteter deutscher Wortlaut, französische Beschriftung)
PLAN = {
    "145152639367": ("Farbe", "Couleur"),
    "145152999815": ("Grösse", "Taille"),
    "145463411079": ("Art der Rock-/Kleidlänge", "Longueur de robe / jupe"),
    "145463443847": ("Ärmellängentyp", "Longueur des manches"),
}
HYGIENE = {  # nur mit HYGIENE=1: Wert bleibt, nur das «veraltet»-Flag verschwindet
    "117698101633": ("Verfügbarkeit", "Disponibilité"),
    "117698134401": ("Preis", "Prix"),
}

Q = 'query($i:ID!){ translatableResource(resourceId:$i){ translatableContent{ key value digest } translations(locale:"fr"){ key value outdated } } }'
M_REG = 'mutation($i:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$i, translations:$t){ userErrors{ message field } } }'
M_WEG = 'mutation($i:ID!,$k:[String!]!){ translationsRemove(resourceId:$i, translationKeys:$k, locales:["fr"]){ userErrors{ message field } } }'


def planen(inhalt, uebersetzungen, de_soll, fr_neu):
    """(digest | None, Meldung) — None = nichts zu tun/übersprungen. Fail-closed bei abweichendem deutschem Wortlaut; vorhandene, nicht veraltete fr-Werte werden nie überschrieben."""
    c = [x for x in inhalt if x["key"] == "label"]
    if len(c) != 1:
        return None, f"{len(c)} Schlüssel «label» (erwartet 1) — übersprungen"
    if (c[0]["value"] or "").strip() != de_soll:
        return None, f"deutscher Wortlaut weicht ab ({(c[0]['value'] or '')[:40]!r} statt {de_soll!r}) — übersprungen"
    t = [x for x in uebersetzungen if x["key"] == "label"]
    if t and t[0]["value"] == fr_neu and not t[0]["outdated"]:
        return None, "schon vorhanden und aktuell"
    if t and t[0]["value"] != fr_neu and not t[0]["outdated"]:
        return None, f"andere, aktuelle fr-Beschriftung vorhanden ({t[0]['value']!r}) — nicht überschrieben"
    return c[0]["digest"], "geplant"


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {ist!r} ≠ {soll!r}")
    inh = [{"key": "label", "value": "Farbe", "digest": "d1"}]
    gleich("Lücke → geplant mit Digest", planen(inh, [], "Farbe", "Couleur")[0], "d1")
    gleich("falscher deutscher Wortlaut → übersprungen", planen(inh, [], "Grösse", "Taille")[0], None)
    gleich("aktuelle gleiche Übersetzung → nichts", planen(inh, [{"key": "label", "value": "Couleur", "outdated": False}], "Farbe", "Couleur")[0], None)
    gleich("aktuelle ANDERE Übersetzung → nie überschrieben", planen(inh, [{"key": "label", "value": "Teinte", "outdated": False}], "Farbe", "Couleur")[0], None)
    gleich("veraltete gleiche Übersetzung → neu bestätigt", planen(inh, [{"key": "label", "value": "Couleur", "outdated": True}], "Farbe", "Couleur")[0], "d1")
    gleich("kein Schlüssel «label» → übersprungen", planen([], [], "Farbe", "Couleur")[0], None)
    gleich("kein Eszett in FR-Werten", any("ß" in v[1] for v in list(PLAN.values()) + list(HYGIENE.values())), False)
    gleich("vier Einträge im Plan", len(PLAN), 4)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    plan = dict(PLAN)
    if os.environ.get("HYGIENE") == "1":
        plan.update(HYGIENE)
    if "--zurueck" in argv:
        for i in PLAN:
            if not scharf:
                print("TROCKEN zurück:", PREFIX + i)
                continue
            rr = gql(M_WEG, {"i": PREFIX + i, "k": ["label"]})["translationsRemove"]
            print(i, "entfernt" if not rr["userErrors"] else rr["userErrors"])
        return 0
    aus = []
    for i, (de_soll, fr_neu) in plan.items():
        r = gql(Q, {"i": PREFIX + i})["translatableResource"]
        if not r:
            print(f"· {i}: Ressource nicht gefunden — übersprungen")
            continue
        dig, meld = planen(r["translatableContent"], r["translations"], de_soll, fr_neu)
        print(f"· {i} {de_soll!r} → {fr_neu!r}: {meld}")
        if dig:
            aus.append((i, fr_neu, dig))
    print(f"{len(aus)} Übersetzung(en) geplant")
    if not scharf or not aus:
        print("TROCKEN — SCHARF=1 registriert" if aus else "nichts zu tun")
        return 0
    for i, v, d in aus:
        rr = gql(M_REG, {"i": PREFIX + i, "t": [{"locale": "fr", "key": "label", "value": v, "translatableContentDigest": d}]})["translationsRegister"]
        if rr["userErrors"]:
            print("FEHLER", i, rr["userErrors"])
            return 2
    ok = False
    for _ in range(6):
        time.sleep(2.5)
        ok = True
        for i, v, d in aus:
            have = {t["key"]: t for t in gql(Q, {"i": PREFIX + i})["translatableResource"]["translations"]}
            if have.get("label", {}).get("value") != v or have["label"]["outdated"]:
                ok = False
        if ok:
            break
    print("RÜCKGELESEN ✓" if ok else "⚠️ RÜCKLESEN FEHLT")
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
