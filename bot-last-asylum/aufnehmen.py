"""Nimmt Bilder vom Emulator auf — die Grundlage fuer jede Vorlage.

⚠️ WICHTIG: Vorlagen muessen aus Bildern dieses Skripts geschnitten werden,
NICHT aus einem Bildschirmfoto des BlueStacks-Fensters. Im Fensterfoto sind
die Seitenleiste, der Fensterrahmen und ein anderer Massstab mit drin; eine
daraus geschnittene Vorlage wird im Spiel nie gefunden.

   python3 aufnehmen.py                 ein Bild
   python3 aufnehmen.py --alle 3 --takt 2   drei Bilder im Abstand von 2 s
"""
import argparse
import os
import time

import cv2

import adb

ORDNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bilder")


def main():
    p = argparse.ArgumentParser(description="Bildschirm des Emulators aufnehmen")
    p.add_argument("--alle", type=int, default=1, help="Anzahl Bilder")
    p.add_argument("--takt", type=float, default=2.0, help="Sekunden zwischen den Bildern")
    p.add_argument("--name", default="bild", help="Namensanfang der Dateien")
    a = p.parse_args()

    os.makedirs(ORDNER, exist_ok=True)
    g = adb.Geraet()
    g.verbinden()
    b, h = g.aufloesung()
    print("Verbunden — Bildschirm %dx%d" % (b, h))
    print("Vorlagen, die du aus diesen Bildern schneidest, gelten GENAU fuer")
    print("diese Aufloesung. Aendere sie in BlueStacks danach nicht mehr.\n")

    for i in range(a.alle):
        if i:
            time.sleep(a.takt)
        bild = g.bild()
        # Zaehler fortlaufend, damit nichts ueberschrieben wird
        n = 0
        while True:
            pfad = os.path.join(ORDNER, "%s_%03d.png" % (a.name, n))
            if not os.path.exists(pfad):
                break
            n += 1
        cv2.imwrite(pfad, bild)
        print("%d/%d  %s  (%dx%d)" % (i + 1, a.alle, pfad, bild.shape[1], bild.shape[0]))

    print("\nWeiter mit:  python3 ausschneiden.py %s/<datei>.png" % os.path.basename(ORDNER))


if __name__ == "__main__":
    main()
