"""Nachtgeraeusche zur Probe: Grillen, Wind im Bambus, jede neue Laterne ein dumpfer Ton. Gerechnet, keine Musik, keine Stimme"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from klaenge import *
D = 108/24; s = Spur(D); F = lambda n: n/24
P = [(0, 0), (.5, .8), (F(44), .9), (F(50), .45), (F(76), .35), (D-.5, .6), (D, 0)]
s.bett(wind(D), P, .32, 1300); s.bett(rascheln(D, 46), P, .20, 700)
g = raum(glockengrille(2.0), 1.4, .4, 6500); s.setz(.1, g, .055, -.5)                                   # eine Grille singt, dann ist es ploetzlich still
s.setz(.7, raum(glockengrille(1.2, 4480), 1.2, .4, 6500), .032, .6)
def knarren(d=.45):
    """Bambus knarrt: kurze, enge Stoesse"""
    n = int(d*SR); y = np.zeros(n); t0 = .0
    while t0 < d-.03: i = int(t0*SR); l = int(.012*SR); y[i:i+l] += np.sin(2*np.pi*520*np.arange(l)/SR)*np.exp(-np.arange(l)/(l/4))*R.uniform(.4, 1); t0 += R.uniform(.018, .034)
    return norm(tief(y, 1800)*np.hanning(n))
s.setz(F(44), raum(knarren(), 1.2, .35), .07, -.6)
for n, pan, g in ((50, -.35, .20), (64, -.85, .23), (76, -.1, .30)): s.setz(F(n), bass(1.5, 47), g, pan*.4); s.setz(F(n), raum(norm(tief(rausch(.16), 900)*np.exp(-zeit(.16)/.03)), 1.3, .4), .10, pan)
s.setz(F(90), herz(), .24)
y = s.schreiben(sys.argv[1]); print('Spitze', round(float(np.abs(y).max()), 3), 'Laenge', round(len(y)/SR, 2))
