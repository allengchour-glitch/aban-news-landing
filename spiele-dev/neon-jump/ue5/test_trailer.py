"""Prüft die Rechnung von neonjump_trailer.py ohne Unreal: python3 -B test_trailer.py"""
import math, os, random, sys
os.environ['NEONJUMP_TEST'] = '1'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import neonjump_trailer as t


def dreh(r, p, y):   # FRotationMatrix
    r, p, y = (math.radians(a) for a in (r, p, y)); sr, cr, sp, cp, sy, cy = math.sin(r), math.cos(r), math.sin(p), math.cos(p), math.sin(y), math.cos(y)
    return [(cp * cy, cp * sy, sp), (sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp), (-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp)]


def quat():
    q = [random.gauss(0, 1) for _ in range(4)]; n = math.sqrt(sum(a * a for a in q)); x, y, z, w = (a / n for a in q)
    return [[1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)], [2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)], [2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)]]


random.seed(3); schlimmst = 0.0
for eich in (t.eichung((100, 400, 200)), t.eichung((400, 100, 200)), t.eichung((-100, 200, 400)) , t.eichung((1, 4, 2))):
    haendig = eich[0][1] * eich[1][1] * eich[2][1] * (1 if [e[0] for e in eich] in ([0, 1, 2], [1, 2, 0], [2, 0, 1]) else -1)
    for _ in range(400):
        c = quat(); g = [random.uniform(.2, 3) * (random.choice((-1, 1)) if i == 0 else 1) for i in range(3)]; o = [random.uniform(-50, 50) for _ in range(3)]
        m = sum(([a * g[i] for a in c[i]] + [0] for i in range(3)), []) + o + [1]; ort, w, s = t.zerlege(m, eich); R = dreh(*w); v = [random.uniform(-1, 1) for _ in range(3)]
        welt = [sum(m[4 * j + i] * v[j] for j in range(3)) + o[i] for i in range(3)]; soll = [100 * a for a in t.tausch(welt)]
        netz = [vz * k * v[a] for a, vz, k in eich]; ist = [sum(R[j][i] * s[j] * netz[j] for j in range(3)) + ort[i] for i in range(3)]; schlimmst = max(schlimmst, max(abs(a - b) for a, b in zip(ist, soll)))
print('grösste Abweichung', schlimmst, 'uu'); assert schlimmst < 1e-3
for _ in range(300):   # Kamera: Vorwärts und oben müssen stimmen
    c = quat(); s = t.kamerabahn([c[0] + [0] + c[1] + [0] + c[2] + [0, 1, 2, 3, 1, 36]]); R = dreh(s[3][0], s[4][0], s[5][0])
    assert max(abs(a - b) for a, b in zip(R[0], t.tausch([-x for x in c[2]]))) < 1e-6 and max(abs(a - b) for a, b in zip(R[2], t.tausch(c[1]))) < 1e-6
alt = (0, 0, 0)
for i in range(200):   # Winkel ohne Sprung
    neu = t.nahe(alt, t.winkel(*dreh(i * 7, 80 + i, i * 3))); a, b = dreh(*neu), dreh(i * 7, 80 + i, i * 3); assert max(abs(x - y) for p, q in zip(a, b) for x, y in zip(p, q)) < 1e-6; alt = neu
s = t.bahn([None, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 1, 2, 3, 1], None], t.eichung((100, 400, 200))); assert s[6] == [0, 1, 0] and s[0] == [100, 100, 100] and s[1][0] == 300
print('alles grün')
