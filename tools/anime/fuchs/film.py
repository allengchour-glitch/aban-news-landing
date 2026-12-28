"""Kleinstes Beispiel: 48 Bilder, ein Fuchs im Abendgras dreht einmal den Kopf. Als Vorlage kopieren. Befehle stehen in ../szene.py"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from szene import *
E = [('01 Fuchs', 48)]                                     # Einstellungen mit Laenge in Bildern
def bild(n):
    w = n//3 % 8; t = weich(n/47)                          # Wind: alle drei Bilder eine neue Zeichnung, acht im Kreis
    k = 0 if n < 19 else 1 if n < 22 else 2 if n < 25 else 3 if n < 28 else 4      # Kopf: halten, ausholen, drehen, ueberschwingen, halten
    z, y = 1.02+.05*t, .50+.008*t; g, vorn = totale(n, w, ('leib', f'kopf_{k}'), z, .5, y)     # Himmel, Gras hinten, Figur, Gras Mitte; vorderes Gras kommt zuletzt
    g = staub(g, n, 40, 2, .9, .45); auf(g, blick(F(f'kopf_{k}'), .5, y, z)); auf(g, vorn); return nachher(g, n, .42)   # Kopf ueber den Staub, sonst sitzen Punkte im Gesicht
def liste():
    G = dict(b=2304, h=1296); S = [1180, 1088, 640]        # S = Fusspunkt x, y und Hoehe der Figur im grossen Bild
    L = [dict(n=f'gras{l}_{w}', f='gras', p=l, fenster=dict(W=w/8), **G) for w in range(8) for l in (1, 2, 3)]
    return L+[dict(n='leib', f='fuchs', p='leib', setze=S, **G)]+[dict(n=f'kopf_{k}', f='fuchs', p=k, setze=S, **G) for k in range(5)]
if __name__ == '__main__': lauf(os.path.dirname(os.path.abspath(__file__)), E, bild, liste, ('../ein-schlag/weit.js', 'fuchs.js'))
