#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Selbsttest fuer ist_handklinge — die VERSANDFRAGE (Lehre 16.09.2026, Bestellung #1017).

Jeder Fall stammt aus dem echten Katalog vom 16.09.2026. Die NEIN-Faelle sind
wichtiger als die JA-Faelle: ein Fehlalarm nimmt verkaufsfaehige Ware aus dem
Shop, und genau daran ist die erste Fassung dieser Regel gescheitert
(«Elektrischer Schleifer fuer Bohrer und Messer» ist ein Schaerfgeraet).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from klingenregel import ist_handklinge, ist_klinge

SPERREN = [
    "Holzschnitz-Set aus Manganstahl, 12-teilig",          # 14.10.2026 Bildprüfung: 12 offene Schnitzmesser, Titel ohne «messer»
    "12-teiliges Schnitzwerkzeug-Set",
    "Wood Carving Tools 12pcs",
    "Keramikmesser-Set mit vier Messern und Schäler",        # 07.10.2026 Kopfwort: Beigabe «Schäler» kippte das Urteil
    "Boningmesser MTG15 Blut Sandelholz ohne Schutzhülle",   # 07.10.2026 Kopfwort: «ohne Schutzhülle» las als Zubehör
    "Fuda Taschenmesser aus Damaststahl",          # die zurueckgesandte Ware selbst
    "5‑Stück‑Set Küchenmesser mit Obstschneidebrett",   # 04.10.: Kontextwort nur Beigabe
    "Messerset & Schneidebrett aus Bambus",
    "Damast Kochmesser mit Hammerschlag-Finish",
    "Longquan Knochenhackmesser, handgeschmiedet",
    "Dragon's Descendant Knochenbeil",
    "Multifunktionsaxt für Outdoor und Reise",
    "Klappmesser aus Damaskus-Stahl",
    "Edelstahl-Messerset, 6-teilig",               # Fugen-s: ist_klinge sagt hier FALSE
    "Keramikmesser-Set mit schwarzer Klinge, 5-teilig",
    "Käsebrett-Set mit 3 Messern",                 # Plural-n: ist_klinge sagt hier FALSE
    "Klingen-Set mit Metallgriff",
    "Wild Wolf Sever Messer, scharf und leicht zu schleifen",
    "Stahlmesser für Fleisch",
    # 23.09.2026 (Social-Messung): englische CJ-Titel und «Messer MIT Hülle» fielen durch
    "Alloy Outdoor A Folding Knife Blade Removable",
    "Damast Boning Knife aus AUS10-Stahl",
    "Hackmesser aus Edelstahl mit Schutzhülle",
    "Geschmiedetes Küchenmesser mit Lederscheide",
    "Kitchen Cleaver with Sheath",
    "Messerblock mit 6 Messern",
    "Knife Block Set with 5 Knives",
    "Klappmesser inkl. Etui",
    # 05.10.2026: Klingen-Komposita vor den Ausnahmen
    "Titanlegierung Faltmesser Mini Schlüsselanhänger",
    "Vintage Rasiermesser aus Edelstahl",
    "Garten-Veredelungsmesser aus geschmiedetem Stahl",
    "Küchenmesser mit Strass",
    # 13.10.2026: Hackmesser ohne das Wort «Messer» (Groq-Titel aus «bone chopper»), 7 CJ-Hackbeile waren ACTIVE
    "Küchenhacker aus 4116 Molybdän-Vanadium-Stahl",          # 28.12.2026: drei Koch- und Hackmesser als «Hacker/Chopper» ACTIVE
    "Handgefertigter Küchenchopper – 8 Zoll",
    "Handgefertigter runder Chopper mit Holzgriff",
    "Drachen Nachfahre Knochenspalter",
    "Raptor Knochenschneider",
    "Beastmaster Knochenhauer",
    "Chinesisches Hackbeil aus Damaststahl",
    "Klappmesser mit Armband aus Paracord",                    # 28.12.2026 Gegenproben zu den neuen Ausnahmen
    "Langes Ritterschwert aus Stahl",
]
DURCHLASSEN = [
    "Retro-Lederarmband mit Schnitzereien",                # 14.10.2026 Gegenproben zu «schnitz-…»
    "Handstück für Schleif- und Schnitzmaschine",
    "Fräser-Set für Holzschnitzereien, 5-teilig",
    "Holzgeschnitzte Bärenfigur mit LED-Licht",
    "Beschwerte Augenmaske mit Glaskügelchen",                 # 28.12.2026: sechs Fehlgriffe der Wache vom 27.12.
    "Lederarmband mit Axt oder Hammer, Edelstahl",
    "Piratenring mit Totenkopf und Säbeln, Edelstahl",
    "Bierkrug im Ritterstil mit Schwertern",
    "Schärfplatte mit Profilrillen für Schnitzeisen",
    "Akku-Mini-Kettensäge, Schwert rund 10 cm",
    "Küchenhacker elektrisch, 600 ml, mit USB-Ladung",         # 28.12.2026 Gegenproben zu «Küchenhacker/Chopper»
    "Manueller Küchenhacker mit Seilzug für Zwiebeln",
    "Grüne Gemüse-Chopper",
    "Mini-Chopper elektrisch – Kunststoff, modern",
    "Handgefertigter Chopper-Lederarmreif",
    "Knochenschneider-Schere für Geflügel",                   # 13.10.2026: Schere hinter dem Kompositum = Gerät
    "Kauknochen für Hunde",                                   # 13.10.2026: «knochen» allein ist keine Klinge
    "Knochenspalter-Motiv T-Shirt",                           # 13.10.2026: Motiv/Druck
    "Messer- und Schneidebretthalter aus Edelstahl",          # 07.10.2026 Kopfwort-Kanarie: Ergänzungsstrich = Halter
    "Messer- und Schneidebrettständer aus Holz",              # 07.10.2026 Kopfwort-Kanarie
    "Haarmesser 6″ – 17,5 cm, 12-Zahn-Schere",                # 07.10.2026 Kopfwort-Kanarie: Schere ist das Produkt
    "Küchenmesser Aufbewahrung",                   # 05.10.: Zubehör hinter dem Kompositum
    "Profi Messerschärfer – Präzisions-Schleifer für scharfe Küchenmesser",
    "Küchenmesser-Schärfer mit 3 Stufen",
    "Elektrischer Rasierer für Herren",
    "Digitaler Windmesser (Anemometer)",            # 05.10.: Messgerät, kein Messer
    "Diamant-Schärfstab für Küchen- und Gartenmesser",  # 05.10.: Schärfer ohne Klinge
    "Messerschärf-System mit Winkelführung",         # 05.10.: Bindestrich-Schreibung
    "Magnetischer Messerhalter aus Bambus",        # Zubehoer, keine Klinge im Paket
    "Messerblock aus Massivholz",
    "Elektrischer Messerschärfer",
    "Elektrischer Schleifer für Bohrer und Messer",# Fehlgriff der ersten Fassung
    "Messer-Wetzstahl mit Holzgriff",
    "Yoland Schwertpflegeöl – Rostschutz für Klingen",
    "Retro Schwertabdeckung",
    "Mittelalterlicher Doppel-Schwertgurt aus PU-Leder",
    "Küchenregal für Gewürze & Messer",
    "350ml USB-Blender mit 3D-Messer",             # gekapselte Klinge im Geraet
    "Rasierer mit LCD-Display und 2-in-1-Klinge",
    "Kabelloser Trimmer mit SK5-Klinge",
    "Retro Schere mit spitzer Klinge",
    "Keramik Sparschäler mit Zirkonia-Klinge",
    "Elektrischer 3-Klingen Zwiebelschneider",
    "Elektronischer Handkraft-Messer",             # Dynamometer, kein Messer
    "90W Lötspitze, messerförmig, Ø 5mm",
    "Washed Machete Jeans für Herren",             # Waschung
    "Farbenprächtige Schwertfisch-Diamantmalerei", # Fisch
    "Kissen mit Schwertblatt-Nagelblumen-Muster",  # Bogenhanf
    "Roland Plotter-Klingen (15er-Set)",           # Bastelgeraet-Zubehoer
    # 23.09.2026: Gegenrichtung der englischen Woerter und der Mit-Huelle-Regel
    "Knife Sharpener 3-Stage",
    "Leather Knife Sheath",
    "Magnetic Knife Holder Strip",
    "Sticker Swiss Army Knife",
    "Tasse mit Taschenmesser-Motiv",
    "Messerschärfer mit Schutzhülle",
    "Gemüsehobel mit 5 Klingen und Schutzhülle",
    "Spiralschneider mit 3 Klingen",
    "Handyhülle mit Messer-Motiv",
    "Dagger Earrings aus Silber",
    "Bambus-Schneidebrett mit Messerhalter",
]

def main():
    fehler = []
    for t in SPERREN:
        if not ist_handklinge(t):
            fehler.append(f"  ❌ sollte SPERREN, tut es nicht: {t}")
    for t in DURCHLASSEN:
        if ist_handklinge(t):
            fehler.append(f"  ❌ sollte DURCHLASSEN, sperrt aber: {t}")
    print(f"{len(SPERREN)+len(DURCHLASSEN)} Faelle geprueft — "
          f"{len(SPERREN)} sollen sperren, {len(DURCHLASSEN)} sollen durch.")
    # Die Gegenprobe, die den Zweck der zweiten Frage belegt: drei Faelle, in denen
    # sich ist_klinge und ist_handklinge BEWUSST unterscheiden.
    for t, k, h in [("Edelstahl-Messerset, 6-teilig", False, True),
                    ("Messerblock aus Massivholz", False, False),
                    ("Retro Schwertabdeckung", True, False)]:
        if (ist_klinge(t), ist_handklinge(t)) != (k, h):
            fehler.append(f"  ❌ Unterschied verloren bei {t}: "
                          f"ist_klinge={ist_klinge(t)} ist_handklinge={ist_handklinge(t)}")
    if fehler:
        print("\n".join(fehler)); sys.exit(1)
    print("✅ Handklingenregel: alle Faelle richtig.")

if __name__ == "__main__":
    main()
