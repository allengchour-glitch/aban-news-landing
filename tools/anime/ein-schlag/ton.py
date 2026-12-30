"""Ton zu «Ein Schlag»: nur gerechnete Geraeusche. python3 ton.py <ziel.wav>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from klaenge import *; from film import START, E, GANZ
A = [s/24 for s in START]; T = lambda c, b=0: A[c-1]+b/24; D = GANZ/24+.4; s = Spur(D)
# Wind und Gras: da bis zur fuenften Einstellung, dann nichts; zurueck, wenn sich die Grasspitzen loesen
P = [(0, 0), (1.2, 1), (T(2), .9), (T(2)+.05, .55), (T(5)-.02, .55), (T(5)+.35, .0), (T(9, 38), .0), (T(9, 60), .8), (T(10), .8), (T(10)+.05, .5), (T(11), .5), (T(12), .6), (T(12)+.4, 1), (D-1.2, .8), (D, 0)]
s.bett(wind(D), P, .34, 1300); s.bett(wind(D, 900), P, .13, 2100); s.bett(rascheln(D), [(a, b*(1 if (a < A[1] or T(9) <= a < A[9] or a >= A[11]) else .5)) for a, b in P], .17, 700)
z = raum(zikade(3.2), 2.4, .45, 4200); s.setz(.9, z, .050, -.5); s.setz(T(3, 6), z, .022, .5); s.setz(T(12, 16), raum(zikade(3.4, 3480), 2.4, .5, 4000), .046, .45)
s.setz(T(2, 32), schwung(.35, 1500), .09, .1); s.setz(T(2, 34), reissen(.25), .07, .1)                       # Hut
s.setz(T(3, 27), schwung(.22, 2200), .05); s.setz(T(3, 28), bass(1.4, 50), .22)                             # Augen auf
s.setz(T(4, 14), raum(klick(), 1.0, .22), .42, .15); s.setz(T(4, 15), raum(stahl(1.6, 2300, .1), 1.6, .3), .10, .2)   # Daumen
s.setz(T(5, 61), tief(klick(.2), 1200), .05)                                                                   # Blatt
s.setz(T(6, 0), herz(), .62)                                                                                   # vor dem Sprung
s.flug(T(7, -2), schwung(.62, 620, .6), .50, .9, -.9); s.flug(T(7, -1), schwung(.60, 1150, .6), .46, -.9, .9); s.setz(T(7), bass(.6, 60), .34)
s.setz(T(8), norm(zug(.30, 3600, .9)), .62, .1); s.setz(T(8), raum(stahl(2.6, 1510, .8), 1.7, .30), .48); s.setz(T(8, 2), bass(1.9, 38), .78)
s.setz(T(9, 38), hoch(rascheln(1.6, 160), 1800), .22)                                                          # Grasspitzen
s.setz(T(10, 13), raum(stahl(.8, 3100, .5), 1.0, .2), .10, .05); s.setz(T(10, 29), reissen(.6), .34); s.setz(T(10, 34), schwung(.7, 420), .16); s.setz(T(10, 62), tief(reissen(.4), 1400), .12)
s.setz(T(11, 8), zug(.18, 2000, -.4), .10, .1); s.setz(T(11, 11), raum(klick(1.2), 1.6, .30), .56, .1); s.setz(T(11, 11), raum(stahl(1.5, 1890, .1), 1.6, .3), .06, .1)
y = s.schreiben(sys.argv[1]); m = y.mean(1)
for n, a, b in (('Wind', 2, 3), ('Klick', T(4, 14), T(4, 17)), ('Stille mit Blatt', T(5, 24), T(5, 55)), ('Sprung', T(7), T(7, 8)), ('Schlag', T(8), T(8, 4)), ('Stille danach', T(9, 20), T(9, 36)), ('Ende', T(12, 40), T(12, 70))): q = m[int(a*SR):int(b*SR)]; print(f'{n:18s}{20*np.log10(np.sqrt((q*q).mean())+1e-7):7.1f} dB')
