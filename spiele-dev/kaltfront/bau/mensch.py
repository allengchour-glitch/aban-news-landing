"""Menschenkörper aus dem freien Grundnetz von MakeHuman/MPFB2 (CC0): Form, Skelett (Spielskelett mit 53 Knochen), Gewichte.
KF_MPFB zeigt auf .../mpfb2/src/mpfb/data. Achsen wie in Blender: x rechts-links (rechte Hand bei -x), Gesicht nach -y, z oben, Meter, Füsse bei z = 0."""
import gzip, json, os
import numpy as np
D = os.environ.get('KF_MPFB', '/home/user/makehumancommunity/mpfb2/src/mpfb/data')


def _ziel(name, n):
    a = np.zeros((n, 3)); p = os.path.join(D, 'targets', name + '.target.gz')
    with gzip.open(p, 'rt') as f:
        for z in f:
            if z[:1] in '#\n': continue
            q = z.split(); a[int(q[0])] = [float(x) for x in q[1:4]]
    return a


def koerper(ziele=None):
    """Gibt Ecken (Blender-Achsen, Meter), Flächen, Texturort je Flächenecke, Gruppen {Name: Flächennummern}."""
    V, F, G, U, FU = [], [], {}, [], []; g = None
    for z in open(os.path.join(D, '3dobjs', 'base.obj')):
        q = z.split()
        if not q: continue
        if q[0] == 'v': V.append([float(x) for x in q[1:4]])
        elif q[0] == 'vt': U.append([float(x) for x in q[1:3]])
        elif q[0] == 'g': g = q[1]; G.setdefault(g, [])
        elif q[0] == 'f': G[g].append(len(F)); F.append([int(x.split('/')[0]) - 1 for x in q[1:]]); FU.append([int(x.split('/')[1]) - 1 for x in q[1:]])
    V = np.array(V); n = len(V); m = 'macrodetails/'
    Z = ziele or {m + 'caucasian-male-young': .34, m + 'african-male-young': .33, m + 'asian-male-young': .33, m + 'universal-male-young-averagemuscle-averageweight': .55, m + 'universal-male-young-maxmuscle-averageweight': .45, m + 'proportions/male-young-averagemuscle-averageweight-idealproportions': .6, m + 'height/male-young-averagemuscle-averageweight-maxheight': .18}
    for k, w in Z.items(): V = V + _ziel(k, n) * w
    V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1) * .1; boden = np.mean([V[i, 2] for f in G['joint-ground'] for i in F[f]]); V[:, 2] -= boden; return V, F, np.array(U), FU, G


def skelett(V, F, G, art='game_engine'):
    """Knochen: {Name: (Kopf, Ende, Eltern)} und Gewichte {Name: (Ecken, Werte)}."""
    R = json.load(open(os.path.join(D, 'rigs', 'standard', f'rig.{art}.json'))); W = json.load(open(os.path.join(D, 'rigs', 'standard', f'weights.{art}.json')))['weights']
    def ort(e):
        s = e['strategy']
        if s == 'CUBE': return V[sorted({i for f in G[e['cube_name']] for i in F[f]})].mean(0)
        if s == 'MEAN': return V[e['vertex_indices']].mean(0)
        if s == 'VERTEX': return V[e['vertex_index']]
        raise ValueError(s)
    K = {n: (ort(b['head']), ort(b['tail']), b.get('parent') or None) for n, b in R.items()}
    return K, {n: (np.array([a for a, _ in L], int), np.array([b for _, b in L])) for n, L in W.items() if L}
