"""Kleinste gemalte Szene: 48 Bilder, ein Mann im Wind, die Kamera faehrt naeher, links blitzt ein Licht. Als Vorlage kopieren.

  python3 ausbessern.py rest                          Gemaelde nach $ANIME_ORDNER/bilder/*.png legen (dort sucht zeige() sie)
  python3 wind.py probe bogen.jpg 0,12,25,47 2        ansehen
  python3 wind.py film stumm.mp4                      rendern"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from gemaelde import *
from szene import weich, nachher, lauf
E = [('01 Wind', 48)]                                                      # Einstellungen mit Laenge in Bildern
# Alle Orte im Bildraum 1920 x 1080, egal wie gross die Datei ist
GESICHT = maske([[(728, 440), (716, 398), (790, 366), (880, 395), (985, 388), (1125, 326), (1160, 420), (1240, 500), (1246, 624), (1180, 705), (1050, 835), (930, 845), (850, 725), (786, 585)]], 18)
W = festhalten((wedel((900, 120), (490, 60), 70, 10, .3), wedel((820, 200), (470, 340), 90, 13), wedel((800, 330), (560, 520), 70, 11, .9), wedel((900, 200), (930, 440), 60, 7, 2.2), wedel((1330, 60), (1470, 170), 70, 10, .5), wedel((1400, 200), (1500, 290), 60, 11, 1.2), wedel((1390, 420), (1470, 560), 60, 11, 1.9),
                wedel((1420, 730), (1800, 880), 80, 17, .4), wedel((960, 900), (650, 1070), 80, 16, 1.7)), GESICHT)            # Straehnen, dann Stoff
def bild(n):
    t = weich(n/47); k = dict(x=975, y=535-10*t, z=1.035+.065*t); g = zeige('ruhig', (n//3 % 8)/8, W, **k)                 # Wind: alle drei Bilder eine neue Zeichnung, acht im Kreis
    if 24 <= n < 31: st = (.6, 1, .9, .7, .48, .28, .12)[n-24]; x, y = ort((330, 690), k); g = funkel(glut(g, x, y, 170, (255, 236, 200), .55*st), x, y, 40+75*st, .25, st=st)
    return nachher(scharf(g, 55), n, .16, .15)                             # Schaerfe, Schein, Randabdunklung, Korn
if __name__ == '__main__': lauf(os.path.dirname(os.path.abspath(__file__)), E, bild, lambda: [], ())
