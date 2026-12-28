#!/usr/bin/env python3
"""kollektion_regeln_2812.py — elf Kategorien zeigten fremde Ware, weil ihre Titelregel nur ein Wortstück trifft (28.12.2026).

GEMESSEN am Export vom 27.12. (67'262 aktive Produkte, Regeln lokal nachgerechnet; «enthält» ist bei Shopify ein wörtlicher Teilstring):
  sonnenbrillen-damen   272 Artikel, davon 3 Sonnenbrillen — Regeln «schmetterling», «oversized», «cat-eye» ohne «Brille» (Broschen, Nägel, Sandalen)
  spielzeug-schminkset   45, davon 7 für Kinder — «Schmink» traf Schminkspiegel, Schminktisch, «Abschminkpads»
  speicher-datentraeger  «ssd» traf «stossdämpfend», «Heissdecke», «Weissdorn» (18)
  kaffee-ecke            «French Press» traf «French Press-on-Nägel» (5 von 6)
  sub-trinkflaschen      «Isolier» traf Abisolierzangen, Rucksäcke, Arbeitsschuhe
  licht-solar-aussen     «Solar-» traf Uhren, Radios, Ladegeräte · bastel-diy «Häkel» traf Kleider, «Stick-Set» traf «Lipstick-Set»
  camping-schlafen       «schlafsack» traf 24 Babyschlafsäcke, «zelt» traf «Einzeltrage» · spielzeug-musik «Trommel» traf Gemüseschneider
  garten-deko-outdoor    «dekofigur» traf Wohnzimmerfiguren · geschenkverpackung «Geschenkbox» traf jedes Set «in Geschenkbox»

    python3 automation/kollektion_regeln_2812.py            # zeigt vorher/nachher am Export, ändert nichts
    SCHARF=1 python3 automation/kollektion_regeln_2812.py   # schreibt, sichert vorher, liest zurück
    python3 automation/kollektion_regeln_2812.py --zurueck  # alte Regeln aus dropship/_kollektion_regeln_alt_2812.json
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaufwille_zeile import gql

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SICHERUNG = os.path.join(REPO, "dropship", "_kollektion_regeln_alt_2812.json")
KAFFEE = ["Kaffeemaschine", "Kaffeebereiter", "Espresso", "Kaffeekapsel", "Kaffeebohne", "Kaffeemühle", "Kaffeemuehle", "Milchaufschäumer", "Kaffeebecher", "Kaffeetasse", "Cold Brew",
          "Barista", "Mokka", "Cappuccino", "Kaffeevollautomat"]
# Handle: (UND/ODER, Titel enthält, Titel enthält nicht); «TAG:x» = Tag ist gleich
NEU = {
    "sonnenbrillen-damen": ("UND", ["Sonnenbrille"], ["Herren-Sonnenbrille", "Geschenkset", "Set mit", "für ihn", "Etui", "halter", "Aufbewahrung", "Organizer", "Wandtuch", "Headset", "Uhr", "Kinder", "Hunde"]),
    "licht-solar-aussen": ("ODER", ["Solarlampe", "Solarleuchte", "Solarlicht", "Solar-Licht", "Solar-LED", "Solar LED Outdoor", "Solar-Garten", "Solar-Strassenleuchte", "Solar-Warnleuchte", "Solar-Wandl", "Solar-Tischlampe",
                                    "Solar-Schneeflocken", "Solar-Hausnummer", "Solar-Laterne", "Solarlaterne", "Solar-Treppenleuchte", "Solar-Beleuchtung", "Solar-Klemmlampe", "Solar-Glaskugel", "Solar-Weihnachtsmann-Lampe",
                                    "Aussenleuchte", "Aussenlampe", "Gartenleuchte", "Gartenlampe", "Wegleuchte"], []),
    "spielzeug-musik": ("ODER", ["Zungentrommel", "Stahlzungen", "Stahltrommel", "Trommel mit Tier", "Handroll-Trommel", "Kindertrommel", "Kinder-Gitarre", "Kindergitarre", "Kinderklavier", "Daumenklavier", "Kalimba", "Spieldose",
                                 "Spieluhr", "Holz-Musik", "Musikspielzeug", "Musik- & Licht-Spiel", "Musik-Hund", "Musikmatte", "Xylophon", "Mundharmonika"], []),
    "bastel-diy": ("ODER", ["Bastel", "DIY", "Häkelnadel", "Häkelset", "Häkel-Set", "Häkel-Kit", "Häkel-Materialpaket", "gehäkelte Puppen", "Häkelzubehör", "Häkelgarn", "zum Häkeln", "& Häkeln", "Stickset", "Stickerei-Set", "Kreuzstich",
                            "Diamond Painting", "Nähset"], []),
    "speicher-datentraeger": ("ODER", ["M.2", "NVMe", "mSATA", "NGFF", "SSD-Gehäuse", "SSD Gehäuse", "HDD/SSD", "SSD/HDD", "Externe SSD", "Mobile SSD", "Mini-SSD", "SSD für", "SSD-Festplatte", "Zoll SSD", "Multifunktionale SSD",
                                       "Hochgeschwindigkeits-SSD", "Festplattengehäuse", "USB-Stick", "Speicherkarte", "SD-Karte", "Externe Festplatte"], []),
    "camping-schlafen": ("ODER", ["Campingzelt", "Automatikzelt", "Faltzelt", "Umkleidezelt", "-Zelt", "Zelt-Feldbett", "Feldbett", "Outdoor-Zelt", "Zelt für Camping", "Zeltpfosten", "Zeltunterlage", "Zeltschnüre", "Zeltstangen", "Zeltstifte",
                                  "Zeltleine", "Zelt- und", "Wetterfestes Zelt", "Einfaches Zelt", "Zeltaufsatz", "Camping-Schlafsack", "Camping Schlafsack", "Outdoor-Schlafsack", "Daunenschlafsack", "Winterschlafsack", "Mumienschlafsack",
                                  "Deckenschlafsack", "& Schlafsack", "Schlafsack Outdoor", "Leichter Schlafsack", "Notfall-Schlafsack", "Isomatte", "Luftbett", "Schlafmatte", "Campingmatte", "Luftmatratze"], []),
    "spielzeug-schminkset": ("ODER", ["Kinderschmink", "Kinder-Schmink", "Schminkset", "Schmink- & Frisier", "Schminkkoffer mit Zubehör für Kinder", "Schminktisch zum Falten für Kinder", "Kinder-Make-up", "Schönheitsset"], []),
    "garten-deko-outdoor": ("ODER", ["Gartenfigur", "Gartendeko", "Vogelhaus", "Windspiel", "Gartenstecker", "Gartenzwerg", "Solar-Glaskugel", "Vogeltränke", "Vogelfutterhaus"], []),
    "sub-trinkflaschen": ("ODER", ["Trinkflasche", "Wasserflasche", "Thermosflasche", "Thermoflasche", "Thermoskanne", "Thermokanne", "Thermosbecher", "Thermos Becher", "Thermobecher", "Trinkbecher", "Thermo-Isolierbecher", "Isolierflasche",
                                   "Isolierbecher", "Isolierkanne", "Isolierter Becher", "Thermos-Lunchbox", "Thermos-Flaschenwärmer", "Sportflasche"], []),
    "kaffee-ecke": ("ODER", KAFFEE, []),
    "geschenkverpackung": ("ODER", ["TAG:geschenkverpackung", "Geschenkpapier", "Geschenktüte", "Geschenkbeutel", "Geschenkband", "Geschenkanhänger", "Geschenkschleife", "Schmuck-Geschenkbox", "Geschenkbox aus", "Geschenkbox im",
                                    "Geschenkbox für", "Geschenkbox Set", "Ovale Geschenkbox", "Geschenkbox mit Seitenfenster", "Geschenkschachtel", "Geschenkkarton"], []),
    # zweite Runde 28.12. (vom Wächter kollektion_teilwort_wache.py gemeldet): Wortstücke durch Warengruppe oder die täglich gepflegten sort-Tags ersetzt
    "katzenwelt": ("UND", ["Katzen", "TYP:Haustierbedarf"], []),                                     # vorher Katzenauge-Nagellack, Hoodies mit Katzenmotiv, Katzenohren-Kopfhörer (171 von 1'009)
    "haustier-napf-futter": ("ODER", ["TAG:sort-tier-naepfe"], []),                                  # vorher 47 «Saugnapf»-Artikel (Handyhalter, Duschablage)
    "hautpflege": ("ODER", ["TAG:sort-gesichtscreme-serum", "TAG:sort-gesichtscremes-lotionen", "TAG:sort-gesichtsmasken-peelings", "TAG:sort-serum-essenzen-gesicht", "TAG:sort-gesichtsreinigung-toner",
                            "TAG:sort-hautpflege-sets", "TAG:sort-koerperpflege-bad", "TAG:sort-gesichtsreinigungsgeraete", "TAG:sort-gua-sha-gesichtsroller", "TAG:sort-gesichtsdampfer-nanospray",
                            "TAG:sort-led-masken-lichtgeraete", "TAG:sort-mikrostrom-lifting-geraete", "Gesichtspflege", "Hautpflege", "Gesichtscreme", "Gesichtsserum", "Nachtcreme", "Tagescreme", "Augencreme", "Hautcreme",
                            "Pflegecreme", "Körpercreme", "Tuchmaske", "Augenmasken", "Gesichtsmasken mit", "Sprudelnde Gesichtsmaske", "Feuchtigkeitscreme"], []),                                # vorher Holzfeuchtigkeitsmesser, Urne «feuchtigkeitsdicht», Lippenstifte
    "camping-outdoor": ("ODER", ["TAG:camping", "Camping", "Isomatte", "Outdoor-Schlafsack", "Daunenschlafsack", "Winterschlafsack", "& Schlafsack", "Schlafsack Outdoor", "Leichter Schlafsack", "Notfall-Schlafsack",
                                 "Gaskocher", "Kühlbox", "Picknick", "Stirnlampe", "Hängematte mit Moskitonetz", "Nylon-Hängematte", "Reise-Hängematte", "Baum-Hängematte", "Outdoor-Hängematte", "Dreieckshängematte",
                                 "Doppelhängematte", "Doppel-Hängematte", "Moskitonetz-Hängematte", "Netz-Hängematte", "Kurze Hängematte", "Unterdecke für Hängematten", "Survival", "Trekking", "Wanderrucksack"], []),
    "wandern-trekking": ("ODER", ["Trekking", "Wanderrucksack", "Stirnlampe", "Thermosflasche", "Isomatte", "Camping-Schlafsack", "Wanderschuhe", "Kartenkompass", "Kompass für Camping", "Fernglas"], []),
}
Q = "query($h:String!){collectionByHandle(handle:$h){id handle title sortOrder productsCount{count} ruleSet{appliedDisjunctively rules{column relation condition}} products(first:14){nodes{title}}}}"
M = "mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{id ruleSet{appliedDisjunctively rules{column relation condition}}} userErrors{field message}}}"


def regelsatz(v):
    art, ja, nein = v

    def r(w, rel):
        if w[:4] in ("TAG:", "TYP:"):
            return {"column": {"TAG:": "TAG", "TYP:": "TYPE"}[w[:4]], "relation": "EQUALS", "condition": w[4:]}
        return {"column": "TITLE", "relation": rel, "condition": w}
    return {"appliedDisjunctively": art == "ODER", "rules": [r(w, "CONTAINS") for w in ja] + [r(w, "NOT_CONTAINS") for w in nein]}


def gleich(a, b):
    f = lambda s: (s["appliedDisjunctively"], sorted((r["column"], r["relation"], r["condition"].lower()) for r in s["rules"]))
    return f(a) == f(b)


def schreiben(cid, rs):
    e = gql(M, {"i": {"id": cid, "ruleSet": rs}})["collectionUpdate"]
    return not e["userErrors"] and gleich(e["collection"]["ruleSet"], rs), e["userErrors"]


def main():
    scharf = os.environ.get("SCHARF") == "1"
    if "--zurueck" in sys.argv:
        for h, k in json.load(open(SICHERUNG, encoding="utf-8")).items():
            print(h, schreiben(k["id"], k["ruleSet"]))
        return 0
    alt = json.load(open(SICHERUNG, encoding="utf-8")) if os.path.exists(SICHERUNG) else {}
    for h, v in NEU.items():
        k = gql(Q, {"h": h})["collectionByHandle"]
        soll = regelsatz(v)
        if gleich(k["ruleSet"], soll):
            print(f"{h}: schon richtig ({k['productsCount']['count']})")
            continue
        print(f"{h}: {k['productsCount']['count']} Artikel, {len(k['ruleSet']['rules'])} → {len(soll['rules'])} Regeln ({v[0]})")
        if scharf:
            alt.setdefault(h, k)
            json.dump(alt, open(SICHERUNG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            ok, f = schreiben(k["id"], soll)
            print("   geschrieben und zurückgelesen" if ok else f"   ⚠️ {f}")
            time.sleep(0.5)
    return 0


if __name__ == "__main__":
    sys.exit(main())
