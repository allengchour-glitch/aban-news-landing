#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_navigation_0112.py — veraltete französische Navigationstitel (MENU + LINK) auf den heutigen deutschen Wortlaut nachziehen (01.12.2026).

ANLASS: `fr_stand.py` meldete seit Tagen «Menü veraltet 3 / Links veraltet 25». Gelesen 01.12.: die französischen Titel stammen vom 05.10. und
widersprechen dem deutschen Menü von heute:
  · «EU-Lager»            → FR «Entrepôt de l'UE — Livré rapidement»  (Lieferversprechen, das Deutsch nicht mehr macht; EU-Lager-Versprechen 30.11. widerlegt)
  · «🇨🇭 Ab Schweizer Lager» → FR «… · 1–2 jours»                        (Frist, die Deutsch nicht nennt)
  · «Kinder & Baby»       → FR «Enfants & Animaux de compagnie»        (= Haustiere! falsche Kategorie)
  · «Elektronik»          → zwei verschiedene FR-Titel in zwei Menüs («Technologie & Gaming» / «Technologie & Jeux»)
  · «Kostüme ab CH-Lager» → FR «Costumes à partir de CH-Lager 🎃» (Lager nicht übersetzt, anderes Emoji)
Regel: die französische Fassung folgt dem deutschen Titel, übersetzt ihn (keine Zusätze, keine Fristen, keine Versprechen).

Nur Einträge, deren fr-Übersetzung als `outdated` markiert ist UND deren deutscher Titel im Wörterbuch steht, werden geschrieben; alles andere wird
gemeldet. Ledger `dropship/_fr_uebersetzung_2026-12-01.jsonl` (alt/neu/digest → Rückweg `fr_uebersetzen.py --zurueck`). Rücklesen: kein Eintrag mehr outdated.

  python3 automation/fr_navigation_0112.py [--live] [--angleichen]
"""
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import fr_uebersetzen as f  # noqa: E402

# deutscher Titel (heutiger Wortlaut) → französischer Titel
WB = {
    "Schmuck": "Bijoux",
    "Elektronik": "Électronique",
    "Kinder & Baby": "Enfants & Bébé",
    "EU-Lager": "Entrepôt UE",
    "Haare, Rasur & Haarentfernung": "Cheveux, rasage & épilation",
    "Wandern, Angeln & Wasser": "Randonnée, pêche & eau",
    "🇨🇭 Ab Schweizer Lager": "🇨🇭 Depuis l'entrepôt suisse",
    "Damen-Jacken & Mäntel": "Vestes & manteaux femme",
    "Handy & Laden": "Téléphone & recharge",
    "Kostüme ab CH-Lager 🎭": "Costumes depuis l'entrepôt suisse 🎭",
    "TV, Beamer & Streaming": "TV, projecteurs & streaming",
    "Kamera, Foto & Drohnen": "Caméra, photo & drones",
    "PC & Computer": "PC & ordinateurs",
    "Fitness & Training": "Fitness & entraînement",
    "Yoga, Pilates & Dehnen": "Yoga, pilates & étirements",
    "Camping": "Camping",
    "Make-up & Wimpern": "Maquillage & cils",
    "Gesicht & Haut": "Visage & peau",
    "Büro & Drucker": "Bureau & imprimantes",
    "Körper, Mund & Düfte": "Corps, bouche & parfums",
    "Fahrzeuge & Ferngesteuertes": "Véhicules & télécommandés",
    "Winterjacken Damen": "Vestes d'hiver femme",
    "Modellbau & Bausätze": "Maquettes & kits de construction",
}

Q = ('query($t:TranslatableResourceType!,$a:String){ translatableResources(first:100,resourceType:$t,after:$a){ pageInfo{hasNextPage endCursor} '
     'edges{ node{ resourceId translatableContent{ key value digest } translations(locale:"fr"){ key value outdated } } } } }')


def lesen(gql, typ):
    """→ Liste (resourceId, key, de, digest, fr_alt, outdated) aller title-Felder des Typs"""
    out, after = [], None
    while True:
        d = gql(Q, {"t": typ, "a": after})["translatableResources"]
        for e in d["edges"]:
            n = e["node"]
            tr = {x["key"]: x for x in n["translations"]}
            for c in n["translatableContent"]:
                if c["key"] != "title" or not (c["value"] or "").strip():
                    continue
                x = tr.get("title")
                out.append((n["resourceId"], c["key"], c["value"], c["digest"], x["value"] if x else None, bool(x and x["outdated"])))
        if not d["pageInfo"]["hasNextPage"]:
            return out
        after = d["pageInfo"]["endCursor"]


def main():
    live = "--live" in sys.argv
    angleichen = "--angleichen" in sys.argv   # zusätzlich: nicht veraltete Einträge mit abweichendem Wortlaut (gleiche DE-Bezeichnung → gleiche FR)
    gql = f._gql()
    plan, unbekannt = [], []
    for typ in ("MENU", "LINK"):
        for rid, key, de, digest, alt, veraltet in lesen(gql, typ):
            if not veraltet and not angleichen:
                continue
            fr = WB.get(de.strip())
            if fr is None and not veraltet:
                continue
            if fr is None:
                unbekannt.append((typ, rid.split("/")[-1], de))
            elif fr != alt:
                plan.append((rid, key, de, digest, alt, fr))
    print(f"zu schreiben: {len(plan)} · ohne Wörterbuch-Eintrag: {len(unbekannt)}")
    for rid, key, de, digest, alt, fr in plan:
        print(f"  {rid.split('/')[-2]}/{rid.split('/')[-1]:>14}  {de[:32]:32s} | alt: {(alt or '')[:38]:38s} → {fr}")
    for u in unbekannt:
        print("  ⚠️ kein Wörterbuch-Eintrag:", u)
    if not live:
        print("trocken — nichts geschrieben (--live schreibt)")
        return 0 if not unbekannt else 1
    fehler = 0
    with open(f.LEDGER, "a", encoding="utf-8") as fh:
        for rid, key, de, digest, alt, fr in plan:
            r = gql('mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{message}}}',
                    {"id": rid, "t": [{"key": key, "value": fr, "locale": "fr", "translatableContentDigest": digest}]})["translationsRegister"]
            if r["userErrors"]:
                print("  FEHLER", rid, r["userErrors"])
                fehler += 1
                continue
            fh.write(json.dumps({"resourceId": rid, "handle": "nav:" + rid.split("/")[-1], "key": key, "alt": alt, "neu": fr, "digest": digest},
                                ensure_ascii=False) + "\n")
    # Rücklesen: weder veraltet noch abweichend
    rest = 0
    for typ in ("MENU", "LINK"):
        for rid, key, de, digest, alt, veraltet in lesen(gql, typ):
            soll = WB.get(de.strip())
            if veraltet or (soll and alt is not None and alt != soll):
                rest += 1
                print("  Rest:", typ, rid.split("/")[-1], de[:30], "→", (alt or "")[:30], "outdated" if veraltet else "")
    print(f"geschrieben {len(plan) - fehler} · Fehler {fehler} · nach dem Rücklesen noch veraltet/abweichend: {rest}")
    return 0 if (fehler == 0 and rest == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
