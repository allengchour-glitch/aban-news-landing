#!/usr/bin/env python3
"""google_kanal_saeubern_test.py — Kanarienvögel für die Rauchzubehör-Regel des Werbekanal-Säuberers (01.12.2026).

ANLASS: «Zigarettenanzünder» ist auch die STECKDOSE im Auto. Der Stamm Zigarett\\w* nahm «Digitales Auto-Ladegerät für Zigarettenanzünder» und
«Auto-Zigarettenanzünder mit USB-Lader und Bluetooth» als Rauchzubehör aus dem Google-Kanal (dort verkauft sich Kfz-Zubehör). Die Regel bleibt
BEWUSST streng (ein übersehener Zigarrenbohrer kostet nach Googles «Prohibited Content» das ganze Konto) — neutralisiert werden nur die
Fahrzeug-Wendungen, nie die Ware «Zigarettenanzünder» selbst. Gegenproben in BEIDE Richtungen: was bleiben muss, und was raus muss.

Aufruf: python3 automation/google_kanal_saeubern_test.py   (Exit 0 = alle grün; liest nur, schreibt nichts, kein Netz)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import google_kanal_saeubern as g  # noqa: E402


def p(titel, typ="", tags=()):
    return {"title": titel, "productType": typ, "tags": list(tags), "descriptionHtml": "", "mf": {}}


# (Titel, erwartet) — erwartet: None = bleibt im Kanal, "rauchzubehoer" = muss raus
FAELLE = [
    # Fahrzeug-Steckdose / Kfz-Zubehör: bleibt
    ("Digitales Auto-Ladegerät für Zigarettenanzünder", None),
    ("Auto-Zigarettenanzünder mit USB-Lader und Bluetooth", None),
    ("Adapter für Zigarettenanzünder 3-fach Verteiler", None),
    ("Zigarettenanzünder-Steckdose 12V", None),
    ("KFZ Zigarettenanzünder Splitter mit Schalter", None),
    ("Autoladegerät 12V mit zwei USB Anschlüssen", None),
    # Rauchware: muss raus (auch wenn «Zigarettenanzünder» im Titel steht)
    ("Elektronischer Zigarettenanzünder USB aufladbar", "rauchzubehoer"),     # die Ware selbst — Gegenprobe gegen eine zu breite Ausnahme
    ("Taschenlampe mit Zigarettenanzünder", "rauchzubehoer"),                 # «mit» wird bewusst nicht neutralisiert
    ("Ladegerät für Zigarettenanzünder und Aschenbecher", "rauchzubehoer"),   # ein echtes Rauchwort daneben greift weiter
    ("Auto-Aschenbecher mit LED", "rauchzubehoer"),
    ("Zigarettenetui aus Metall", "rauchzubehoer"),
    ("Zigarrenbohrer Edelstahl", "rauchzubehoer"),
    ("Multifunktionale elektronische Uhr mit Feuerzeug", "rauchzubehoer"),
    ("Shisha Set mit Kohleanzünder", "rauchzubehoer"),
]


def main():
    fehler = 0
    for titel, soll in FAELLE:
        ist = g.pruefen(p(titel))
        ist = ist[0] if ist else None
        ok = ist == soll
        fehler += not ok
        print(f"  {'ok  ' if ok else 'FEHL'} {str(ist):14s} (soll {str(soll):14s}) | {titel}")
    print("ALLE GRUEN" if not fehler else f"FEHLSCHLAG ({fehler})")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
