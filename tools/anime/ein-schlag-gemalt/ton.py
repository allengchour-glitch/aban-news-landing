"""Ton zur gemalten Fassung: nur gerechnete Geraeusche, keine Musik, keine Stimme. python3 ton.py <ziel.wav>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from klaenge import *
E = [88, 64, 66, 36, 62, 16, 18, 18, 14, 16, 26, 8, 20, 94, 88, 36, 134]; A = np.cumsum([0]+E)/24; T = lambda c, b=0: A[c-1]+b/24; D = A[-1]+.4; s = Spur(D)
# Wind und Gras tragen die ruhigen Bilder; vor dem Blatt schlafen sie ein, nach dem Schlag kommen sie erst spaet zurueck
P = [(0, 0), (1.2, 1), (T(2), .9), (T(2, 1), .5), (T(5)-.02, .5), (T(5, 24), 0), (T(14, 50), 0), (T(14, 72), .85), (T(15), .8), (T(15, 1), .22), (T(15, 40), .5), (T(16), .45), (T(17), .55), (T(17, 14), .9), (D-1.2, .7), (D, 0)]
z = raum(zikade(3.2), 2.4, .45, 4200); s.setz(.9, z, .046, -.5); s.setz(T(3, 4), z, .020, .5)
s.setz(T(2, 34), schwung(.34, 1400), .09, .1); s.setz(T(2, 36), reissen(.25), .07, .1); s.setz(T(2, 44), raum(stahl(1.2, 3300, 0), 1.4, .4), .030, .1)       # er schaut auf
s.setz(T(3, 24), bass(1.4, 50), .20); s.setz(T(3, 24), schwung(.22, 2200), .05); s.flug(T(3, 45), schwung(.62, 1500, .5), .12, .9, -.9)                       # Augen auf, Blatt fliegt vorbei
s.setz(T(4, 13), raum(klick(), 1.0, .22), .42, .15); s.setz(T(4, 14), zug(.16, 2600, .7), .14, .15); s.setz(T(4, 16), raum(stahl(1.7, 2300, .1), 1.6, .3), .12, .2)   # Daumen
s.setz(T(5, 57), tief(klick(.2), 1200), .06)                                                                                                                 # Blatt beruehrt das Gras
s.flug(T(6, -1), schwung(.26, 900, .5), .40, -.9, .2); s.flug(T(6, 1), schwung(.26, 700, .5), .40, .9, -.2); s.setz(T(6, 1), bass(.9, 58), .40); s.setz(T(6, 8), herz(), .42)
# Lauf: Schritte, Fahrtwind, Ziehen
for c, pan, sw, f in ((7, -.25, .35, 1150), (8, .25, .8, 760)): s.setz(T(c), schritte(.78, 10.5 if c == 7 else 9, sw), .52, pan); s.flug(T(c, -1), schwung(.55, f, .3), .44, pan*3.4, -pan); r = schwung(1.0, 420, .5); s.setz(T(c), r[:int(.76*SR)], .30)
s.setz(T(8, 8), norm(zug(.34, 2500, .9)), .34, .1); s.setz(T(8, 12), raum(stahl(1.1, 2050, .2), 1.2, .3), .13, .1)
s.setz(T(9), schritte(.6, 12, .7), .48, -.5); s.setz(T(9), schritte(.6, 11, 1.0), .48, .5); s.setz(T(9), norm(np.cumsum(np.abs(rausch(.6)))*tief(rausch(.6), 170)), .40)     # beide, anschwellend
s.flug(T(10, -2), schwung(.60, 560, .3), .72, .9, -.9); s.setz(T(10), norm(zug(.30, 2100, -.4)), .30, -.2); s.setz(T(10), bass(1.0, 50), .50); s.setz(T(10, 1), reissen(.45), .28, -.3); s.setz(T(10, 2), hoch(rascheln(.6, 220), 2200), .22)   # sein Hieb
s.setz(T(11), schwung(.42, 1300, .35), .46); s.setz(T(11, 6), tief(rascheln(.7, 40), 2600), .07); s.setz(T(11, 10), raum(stahl(1.6, 3050, 0), 2.0, .5), .055)      # Sprung, dann fast nichts
s.setz(T(11, 19), schwung(.40, 1700, .75), .44)
s.setz(T(12, 1), herz(), .50); s.flug(T(12, 0), raum(stahl(.8, 3900, 0), 1.0, .4), .05, -.7, .7)                                                              # Blick
s.setz(T(13), norm(zug(.28, 3600, .9)), .62, .1); s.flug(T(13, 0), schwung(.34, 1500, .5), .60, -.8, .8); s.setz(T(13, 4), raum(stahl(3.0, 1510, .8), 2.0, .30), .56); s.setz(T(13, 4), bass(1.9, 40), .86); s.setz(T(13, 10), bass(1.6, 34), .80); s.setz(T(13, 10), raum(norm(tief(rausch(.5), 900)*np.exp(-zeit(.5)/.09)), 1.4, .4), .40)
s.daempfen(T(13, 15), T(14, 10))                                                                                              # Schnitt auf Schwarz: Stille
s.bett(wind(D), P, .30, 1300); s.bett(wind(D, 900), P, .11, 2100); s.bett(rascheln(D), [(a, b*(1 if a < A[1] or A[13] <= a < A[14] or a >= A[16] else .45)) for a, b in P], .16, 700)
g = raum(glockengrille(4.6), 1.8, .4, 6500); s.setz(T(17, 10), g, .040, -.45); s.setz(T(17, 60), raum(glockengrille(2.9, 4480), 1.8, .4, 6500), .026, .55)
s.flug(T(14, 33), raum(zug(.5, 3900, .25), 2.2, .45), .13, -.8, .8); s.setz(T(14, 34), raum(stahl(2.4, 2620, .05), 2.6, .45), .11, .3); s.setz(T(14, 35), bass(2.2, 36), .20)   # der Himmel ist geschnitten
s.setz(T(14, 50), hoch(rascheln(1.7, 170), 1800), .20)
s.setz(T(15, 24), raum(stahl(.8, 3100, .5), 1.0, .2), .13, .05); s.setz(T(15, 24), zug(.14, 4200, .4), .10); s.setz(T(15, 32), reissen(.7), .36); s.setz(T(15, 40), schwung(.8, 420), .18); s.setz(T(15, 60), tief(reissen(.4), 1300), .16, -.3); s.setz(T(15, 63), tief(reissen(.35), 1000), .12, .4)
s.setz(T(16, 7), zug(.62, 1900, -.35), .13, .1); s.setz(T(16, 22), raum(klick(1.2), 1.8, .32), .60, .1); s.setz(T(16, 22), raum(stahl(1.6, 1890, .1), 1.8, .35), .07, .1)
y = s.schreiben(sys.argv[1]); m = y.mean(1)
for n, a, b in (('Wind', 2, 3), ('Klick', T(4, 13), T(4, 17)), ('Stille mit Blatt', T(5, 30), T(5, 55)), ('Lauf', T(7, 2), T(8, 14)), ('Hieb', T(10), T(10, 6)), ('Schwebe', T(11, 9), T(11, 17)), ('Schlag', T(13, 4), T(13, 9)), ('Stille danach', T(14, 14), T(14, 32)), ('Himmel', T(14, 34), T(14, 40)), ('Scheide zu', T(16, 22), T(16, 26)), ('Ende', T(17, 40), T(17, 90))): q = m[int(a*SR):int(b*SR)]; print(f'{n:18s}{20*np.log10(np.sqrt((q*q).mean())+1e-7):7.1f} dB')
