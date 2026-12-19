"""Schneidet aus einem aufgenommenen Bild eine Vorlage heraus.

Ohne Koordinaten oeffnet es ein Fenster zum Aufziehen eines Rechtecks. Auf
einem Rechner ohne Bildschirm (Server) gibt man den Ausschnitt in Zahlen an:

   python3 ausschneiden.py bilder/bild_000.png --name abholen
   python3 ausschneiden.py bilder/bild_000.png --name abholen --kasten 318 376 125 44

--kasten ist links oben breit hoch, in Pixeln des aufgenommenen Bildes.
Das Skript prueft die Vorlage sofort auf Tauglichkeit und sagt es, wenn sie
zu einfarbig ist, um je wiedergefunden zu werden.
"""
import argparse
import os
import sys

import cv2

import sicht

VORLAGEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vorlagen")


def raster_schreiben(bild, quellpfad, schritt=50):
    """Schreibt eine Kopie mit beschriftetem Gitter.

    Damit kann man die Zahlen fuer --kasten ablesen, auch ohne Maus und ohne
    Bildbearbeitung — z. B. wenn man das Bild nur auf dem Handy anschaut.
    """
    h, b = bild.shape[:2]
    kopie = bild.copy()
    for x in range(0, b, schritt):
        dick = 2 if x % (schritt * 2) == 0 else 1
        cv2.line(kopie, (x, 0), (x, h), (0, 0, 255), dick)
        if x % (schritt * 2) == 0:
            cv2.putText(kopie, str(x), (x + 3, 18), cv2.FONT_HERSHEY_SIMPLEX,
                        0.45, (0, 0, 0), 3)
            cv2.putText(kopie, str(x), (x + 3, 18), cv2.FONT_HERSHEY_SIMPLEX,
                        0.45, (0, 255, 255), 1)
    for y in range(0, h, schritt):
        dick = 2 if y % (schritt * 2) == 0 else 1
        cv2.line(kopie, (0, y), (b, y), (0, 0, 255), dick)
        if y % (schritt * 2) == 0:
            cv2.putText(kopie, str(y), (3, y - 4), cv2.FONT_HERSHEY_SIMPLEX,
                        0.45, (0, 0, 0), 3)
            cv2.putText(kopie, str(y), (3, y - 4), cv2.FONT_HERSHEY_SIMPLEX,
                        0.45, (0, 255, 255), 1)
    stamm, endung = os.path.splitext(quellpfad)
    ziel = stamm + "_raster" + (endung or ".png")
    cv2.imwrite(ziel, kopie)
    return ziel


def main():
    p = argparse.ArgumentParser(description="Vorlage aus einem Bild schneiden")
    p.add_argument("bild")
    p.add_argument("--name", required=True, help="Dateiname ohne .png")
    p.add_argument("--kasten", nargs=4, type=int, metavar=("LINKS", "OBEN", "BREIT", "HOCH"))
    p.add_argument("--raster", action="store_true",
                   help="legt ein beschriftetes Gitter ueber das Bild und speichert es, "
                        "damit man --kasten ohne Maus ablesen kann")
    a = p.parse_args()

    bild = cv2.imread(a.bild, cv2.IMREAD_COLOR)
    if bild is None:
        print("Bild nicht lesbar: %s" % a.bild)
        sys.exit(1)

    if a.raster:
        ziel = raster_schreiben(bild, a.bild)
        print("Gitter geschrieben: %s" % ziel)
        print("Darin die Zahlen ablesen und dann aufrufen mit:")
        print("   python3 ausschneiden.py %s --name <name> --kasten LINKS OBEN BREIT HOCH" % a.bild)
        return

    if a.kasten:
        x, y, b, h = a.kasten
    else:
        try:
            x, y, b, h = cv2.selectROI("Ausschnitt ziehen, dann Enter", bild, False)
            cv2.destroyAllWindows()
        except cv2.error:
            print("Kein Bildschirm vorhanden — bitte --kasten LINKS OBEN BREIT HOCH angeben.")
            sys.exit(1)
    if b <= 0 or h <= 0:
        print("Leerer Ausschnitt — nichts geschnitten.")
        sys.exit(1)

    aus = bild[y:y + h, x:x + b]
    os.makedirs(VORLAGEN, exist_ok=True)
    ziel = os.path.join(VORLAGEN, a.name + ".png")
    cv2.imwrite(ziel, aus)
    print("Geschrieben: %s  (%dx%d)" % (ziel, aus.shape[1], aus.shape[0]))

    # Sofortige Tauglichkeitspruefung — besser hier als spaeter im Dauerlauf.
    s = sicht.streuung(aus)
    print("Streuung (Mass fuer Struktur): %.1f" % s)
    if s < sicht.MIN_STREUUNG:
        print("⚠️  ZU EINFARBIG. Diese Vorlage wuerde ueberall 'passen' und damit")
        print("    falsch tippen. Nimm mehr Rand mit, z. B. die Schrift im Knopf.")
    else:
        fund = sicht.finde(bild, aus, 0.95)
        print("Gegenprobe im Ursprungsbild: %s"
              % ("gefunden bei (%d|%d), Guete %.3f" % fund if fund else "NICHT gefunden (!)"))


if __name__ == "__main__":
    main()
