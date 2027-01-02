"""Macht aus der frisch gebackenen Karte die Datei für die Auslieferung: dicht.py <roh.bin> <ziel.bin> <spiegel.webp>
1. Netze: Ecken in der Reihenfolge ihres ersten Gebrauchs, jede Zahlenreihe als Unterschied zur vorigen, Bytes nach Ebenen getrennt. Das packt gzip viel besser.
2. Spiegelbilder: statt 32 Bit je Bildpunkt ein gemeinsames WebP in logarithmischer Helligkeit (ein Schritt ist rund 3,5 %), die kleinen Stufen roh.
Gegenstück im Spiel: oeffnen() in laden.js, welt() in bild.js, spiegelbild() in glsl.js."""
import sys, gzip, struct, json, zlib
import numpy as np
from PIL import Image
T = {'u1': np.uint8, 'i1': np.int8, 'u2': np.uint16, 'i2': np.int16, 'u4': np.uint32, 'f4': np.float32}
HELL, SPITZE = 256.0, 24.0; LOG = np.log2(1 + HELL * SPITZE)


def lesen(p):
    b = gzip.decompress(open(p, 'rb').read()); n = struct.unpack('<I', b[:4])[0]; return json.loads(b[4:4 + n]), b[4 + n:]


class Neu:
    def __init__(s): s.b = bytearray()
    def roh(s, a, t, **m):
        while len(s.b) % 4: s.b += b'\0'
        o = len(s.b); s.b += a; return dict(o=o, t=t, **m)
    def feld(s, a, t): a = np.ascontiguousarray(a, T[t]); return s.roh(a.tobytes(), t, n=int(a.size))
    def reihe(s, a, t, c):
        """a: [Ecken, c]. Nimmt von drei Ablagen die, die am kleinsten packt."""
        a = np.ascontiguousarray(a, T[t]).reshape(-1, c); w = a.itemsize * 8; z = lambda q: len(zlib.compress(q, 6)); eb = lambda q: q.view(np.uint8).reshape(len(q), -1).T.tobytes()
        d = np.diff(a.astype(np.int64), axis=0, prepend=np.zeros((1, c), np.int64)); m = 1 << w; d = (d + m // 2) % m - m // 2; d = np.ascontiguousarray(np.where(d >= 0, d * 2, -d * 2 - 1).astype({8: np.uint8, 16: np.uint16}[w])); K = [(a.tobytes(), 0), (eb(d), 1), (eb(a), 2)]
        q, e = min(K, key=lambda x: z(x[0])); return s.roh(q, t, n=int(a.size), **(dict(c=c, e=e) if e else {}))
    def ecken(s, i, t):
        """Nummern der Ecken gegen die höchste bisher gesehene."""
        i = i.astype(np.int64); hw = np.maximum.accumulate(np.concatenate([[-1], i[:-1]])); h = np.ascontiguousarray((hw + 1 - i).astype(np.uint16)); assert ((hw + 1 - i) >= 0).all(); return s.roh(h.view(np.uint8).reshape(len(h), 2).T.tobytes(), t, n=int(len(i)), e=3)


def netze(k, D, N, listen=('waende', 'dinge', 'schilder')):
    F = lambda f: np.frombuffer(D, T[f['t']], f['n'], f['o'])
    for art in listen:
        for g in k.get(art, []):
            i = F(g['i']).astype(np.int64); nv = g['p']['n'] // 4; assert i.max() < 65536; _, erst = np.unique(i, return_index=True); folge = i[np.sort(erst)]; um = np.full(nv, -1); um[folge] = np.arange(len(folge)); rest = np.nonzero(um < 0)[0]; um[rest] = np.arange(len(folge), nv); ordn = np.argsort(um)
            for n in ('p', 'no', 'ta', 'uv', 'u2', 'f'):
                if isinstance(g.get(n), dict): a = F(g[n]); c = len(a) // nv; assert c * nv == len(a); g[n] = N.reihe(a.reshape(nv, c)[ordn], g[n]['t'], c)
            g['i'] = N.ecken(um[i], g['i']['t'])


def e5zurueck(v): e = np.exp2((v >> 27).astype(np.float64) - 24); return np.stack([v & 511, v >> 9 & 511, v >> 18 & 511], -1) * e[..., None]


def spiegel(k, D, N, ziel, breit=1536, guete=92):
    Z = k['zonen']; F = lambda f: np.frombuffer(D, T[f['t']], f['n'], f['o']); ko = lambda a: np.clip(np.round(np.log2(1 + np.clip(a, 0, SPITZE) * HELL) / LOG * 255), 0, 255).astype(np.uint8); x = y = h = 0; P = []
    for z in sorted(Z, key=lambda z: -z['gr']):   # Regale: grosse Würfel zuerst
        b, hh = z['gr'] * 6, z['gr'] * 3 // 2
        if x + b > breit: x = 0; y += h; h = 0
        z['bild'] = [x, y]; x += b; h = max(h, hh)
    A = np.zeros((y + h, breit, 3), np.uint8)
    for z in Z:
        x, y = z['bild']; g = z['gr']; klein = []; x1 = x
        for nr, f in enumerate(z.pop('stufen')):
            q = g >> nr; a = ko(e5zurueck(F(f)).reshape(6, q, q, 3))
            if q < 32: klein.append(a); continue
            X, Y = (x, y) if nr == 0 else (x1, y + g)
            for s in range(6): A[Y:Y + q, X + s * q:X + (s + 1) * q] = a[s]
            if nr: x1 += 6 * q
        z['klein'] = N.roh(b''.join(np.moveaxis(a, -1, 0).tobytes() for a in klein), 'u1', n=sum(a.size for a in klein)); z['anzahl'] = sum(1 for nr in range(12) if g >> nr >= 32) + len(klein)
    Image.fromarray(A).save(ziel, quality=guete, method=6); k['spiegel'] = dict(bild=ziel.split('/')[-1], b=breit, h=int(A.shape[0])); return A


def rest(o, D, N):
    """Alle übrigen Felder unverändert mitnehmen."""
    if isinstance(o, dict):
        if {'o', 'n', 't'} <= set(o) and not o.get('_'): q = T[o['t']]().itemsize * o['n']; return N.roh(D[o['o']:o['o'] + q], o['t'], n=o['n'])
        return {a: rest(c, D, N) for a, c in o.items()}
    return [rest(c, D, N) for c in o] if isinstance(o, list) else o


if __name__ == '__main__':
    roh, ziel, sp = sys.argv[1:4]; k, D = lesen(roh); N = Neu(); netze(k, D, N); spiegel(k, D, N, sp); fertig = {a: k.pop(a) for a in ('waende', 'dinge', 'schilder', 'zonen')}; k = {**rest(k, D, N), **fertig}
    kopf = json.dumps(k, separators=(',', ':')).encode(); kopf += b' ' * (-len(kopf) % 4); open(ziel, 'wb').write(gzip.compress(struct.pack('<I', len(kopf)) + kopf + bytes(N.b), 9, mtime=0))
    import os; print(f'{os.path.getsize(roh) / 1e6:.2f} MB -> {os.path.getsize(ziel) / 1e6:.2f} MB + Spiegel {os.path.getsize(sp) / 1e6:.2f} MB')
