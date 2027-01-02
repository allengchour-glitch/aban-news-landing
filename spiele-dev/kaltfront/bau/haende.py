"""Hände mit Handschuhen: Netz aus dem freien Grundnetz, Fingerhaltungen werden an der Waffe ausgerechnet (Finger schliessen sich, bis sie anliegen).
Aufruf: python haende.py schau <Waffe>      python haende.py backen"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
import mensch

FINGER = ('index', 'middle', 'ring', 'pinky', 'thumb'); GLIED = [f'{f}_0{i}' for f in FINGER for i in (1, 2, 3)]; KNOCHEN = ['lowerarm', 'hand', *GLIED]


class Hand:
    """Rechte Hand in ihrer Ruhehaltung; Kopf jedes Gelenks, Achsen zum Beugen. Die linke Hand ist das Spiegelbild (x -> -x)."""
    def __init__(s, V, F, G, K, W):
        s.V, s.F, s.K, s.W = V, F, K, W; k = lambda n: Vector(K[n + '_r'][0]); e = lambda n: Vector(K[n + '_r'][1]); s.hand = k('hand'); s.mitte = k('middle_01'); f = (s.mitte - s.hand).normalized(); q = (k('index_01') - k('pinky_01')).normalized()
        s.S = (q - f * q.dot(f)).normalized(); s.N = s.S.cross(f).normalized() * 1; s.Fd = f   # S = F x N  ->  N = S x F
        s.kopf = {n: k(n) for n in KNOCHEN}; s.ende = {n: e(n) for n in KNOCHEN}; s.laenge = (s.mitte - s.hand).length; s.achse = {}
        for fi in FINGER:
            p = [k(f'{fi}_0{i}') for i in (1, 2, 3)] + [e(f'{fi}_03')]
            if fi == 'thumb': a = (p[1] - p[0]).cross(p[2] - p[1]) + (p[2] - p[1]).cross(p[3] - p[2]); s.achse[fi] = a.normalized()
            else: d = (p[1] - p[0]).normalized(); s.achse[fi] = d.cross(s.N).normalized()   # Drehung um diese Achse führt die Spitze zur Handfläche
        s.spreiz = s.N

    def rahmen(s):
        """Matrix: Handgelenk, Spalten F (zu den Knöcheln), S (Daumenseite), N (aus der Handfläche)."""
        M = Matrix((s.Fd, s.S, s.N)).transposed().to_4x4(); M.translation = s.hand; return M

    def gelenke(s, W_):
        """W_: {Gelenk: (beugen, spreizen)} in Grad -> Matrix je Knochen (Ruhe -> gebeugt), im Raum der Ruhehaltung."""
        M = {'hand': Matrix(), 'lowerarm': Matrix()}
        for fi in FINGER:
            A = Matrix()
            for i in (1, 2, 3):
                n = f'{fi}_0{i}'; b, q = W_.get(n, (0, 0)); p = s.kopf[n]; R = Matrix.Translation(p) @ Matrix.Rotation(math.radians(b), 4, s.achse[fi]) @ Matrix.Rotation(math.radians(q), 4, s.spreiz) @ Matrix.Translation(-p); A = A @ R; M[n] = A
        return M

    def greifen(s, baum, lage, start, grenzen, radius, fest=()):
        """Schliesst jeden Finger Glied um Glied, bis er am Netz anliegt. lage: Ruhe -> Waffe."""
        W_ = {n: list(start.get(n, (0, 0))) for n in GLIED}
        def eng(fi, i):
            """Wie tief steckt das Glied i (und alles danach) im Netz? Nahe am Gelenk zählt es nicht, dort liegt der Finger schon an."""
            M = s.gelenke(W_); tief = 0
            for j in range(i, 4):
                m = f'{fi}_0{j}'; A = lage @ M[m]; a, b = A @ s.kopf[m], A @ s.ende[m]; rr = radius[fi] * (1 - .09 * (j - 1))
                for t in ((.45, .65, .85, 1.0) if j == i else (.3, .6, 1.0)):
                    p = a.lerp(b, t); q = baum.find_nearest(p, rr * 2.5)
                    if q[0] is None: continue
                    d = q[3] if (p - q[0]).dot(q[1]) > 0 else -q[3]; tief = max(tief, rr - d)
            return tief
        for fi in FINGER:
            if fi in fest: continue
            for i in (1, 2, 3):
                n = f'{fi}_0{i}'; t0 = eng(fi, i)
                while t0 > .0012 and W_[n][0] > grenzen[fi][i - 1] - 130 and W_[n][0] > -24:   # steckt schon drin: erst öffnen
                    W_[n][0] -= 2; t0 = eng(fi, i)
                while W_[n][0] < grenzen[fi][i - 1]:
                    W_[n][0] += 2
                    if eng(fi, i) > .0012: W_[n][0] -= 2; break
        return W_


def lage(h, ort, F_, N_, links=False, tiefe=.012):
    """Stellt die Hand so, dass die Mitte der Handfläche bei ort liegt. F_: Richtung zu den Knöcheln, N_: Blickrichtung der Handfläche. Für die linke Hand im gespiegelten Raum gerechnet."""
    F_, N_ = Vector(F_).normalized(), Vector(N_); N_ = (N_ - F_ * N_.dot(F_)).normalized(); S_ = F_.cross(N_); Z = Matrix((F_, S_, N_)).transposed().to_4x4(); mitte = h.Fd * h.laenge * .62 + h.N * tiefe; R = Z @ h.rahmen().inverted(); M = Matrix.Translation(Vector(ort) - (R @ (h.hand + mitte))) @ R; return M


GRENZEN = dict(index=(88, 100, 70), middle=(90, 104, 72), ring=(92, 104, 72), pinky=(92, 104, 72), thumb=(34, 52, 62)); RADIUS = dict(index=.0094, middle=.0096, ring=.0092, pinky=.0084, thumb=.0108)
SPIEGEL = Matrix.Scale(-1, 4, (1, 0, 0))


def haltung_griff(h, baum, ort=(.0115, -.0335, -.0300), N_=(-.84, .54), S_=(0, .30, .954), ab=None):
    """Rechte Hand am Pistolengriff, Zeigefinger am Abzug. N_: wohin die Handfläche quer zum Griff schaut, S_: Achse des Griffs nach oben."""
    S_ = Vector(S_).normalized(); q = S_.cross(Vector((1, 0, 0))).normalized() * -1; q = q if q.y > 0 else -q; N_ = (Vector((1, 0, 0)) * N_[0] + q * N_[1]).normalized(); F_ = N_.cross(S_); L = lage(h, ort, F_, N_); W0 = {'index_01': (20, -21), 'index_02': (54, 0), 'index_03': (34, 0), 'middle_01': (20, 0), 'ring_01': (22, 2), 'pinky_01': (24, 5), 'thumb_01': (-6, 8)}; W0.update(ab or {}); return L, h.greifen(baum, L, W0, GRENZEN, RADIUS, fest=('index',))


def haltung_vorne(h, baum, ort=(.004, .262, .0195), F_=(-.66, .70, .10), N_=(.06, -.10, 1), ab=None, fest=()):
    """Linke Hand unter dem Handschutz; gerechnet mit der rechten Hand im Spiegelraum."""
    L = lage(h, (-ort[0], ort[1], ort[2]), F_, N_); W0 = {'index_01': (8, -5), 'middle_01': (6, 0), 'ring_01': (8, 3), 'pinky_01': (10, 7), 'thumb_01': (-14, 16)}; W0.update(ab or {}); return L, h.greifen(baum, L, W0, GRENZEN, RADIUS, fest)


def handnetz(h, V=None):
    """Handschuh: Ecken der Hand und des Handgelenks, leicht aufgetragen, Nägel geglättet."""
    V = h.V; w = np.zeros(len(V)); arm = np.zeros(len(V))
    for n in ('hand', *GLIED): i, x = h.W[n + '_r']; w[i] += x
    i, x = h.W['lowerarm_r']; arm[i] += x; d = np.array([(Vector(p) - h.hand).dot(-h.Fd) for p in V]); drin = (w > .02) | ((arm > .2) & (d < .060)); drin &= V[:, 0] < -.3
    FL = [f for f in h.F[:13378] if all(drin[a] for a in f)]; i = sorted({a for f in FL for a in f}); r = {a: b for b, a in enumerate(i)}; return np.array(i), [[r[a] for a in f] for f in FL]


def bauen_netz(h, name, spiegeln=False):
    idx, FL = handnetz(h); me = bpy.data.meshes.new(name); me.from_pydata([tuple(h.V[a]) for a in idx], [], FL); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); spitze = {}
    lg = bm.verts.layers.int.new('alt')
    for v, a in zip(bm.verts, idx): v[lg] = int(a)
    for _ in range(4): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update(); auf = {}
    for v in bm.verts:
        d = (v.co - h.hand).dot(-h.Fd); rueck = max(0, -(v.co - h.hand).dot(h.N) / .02); auf[v] = .0024 + .0008 * min(1, rueck) + max(0, min(1, (d - .005) / .05)) * .0045
    for v, a in auf.items(): v.co += v.normal * a
    bm.normal_update(); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return me


def biegen(h, me, W_, L, links=False):
    """Netz mit Gewichten in die Haltung bringen (zum Anschauen)."""
    M = h.gelenke(W_); alt = np.empty(len(me.vertices), np.int32); me.attributes['alt'].data.foreach_get('value', alt); G = np.zeros((len(h.V), len(KNOCHEN)))
    for j, n in enumerate(KNOCHEN): i, x = h.W[n + '_r']; G[i, j] = x
    P = []
    for v, a in zip(me.vertices, alt):
        g = G[a]; s = g.sum() or 1; q = Vector((0, 0, 0))
        for j in np.nonzero(g)[0]: q += (M[KNOCHEN[j]] @ v.co) * (g[j] / s)
        q = L @ q
        if links: q = SPIEGEL @ q
        P.append(q)
    n = me.copy(); n.vertices.foreach_set('co', [c for p in P for c in p])
    if links: n.flip_normals()
    n.update(); return n


def laden(): V, F, U, FU, G = mensch.koerper(); K, W = mensch.skelett(V, F, G); return Hand(V, F, G, K, W)


def zubehoer(h, me):
    """Knöchelschutz, Rippen auf den Fingern, Handgelenkband. Gibt Körper und je Körper den Knochen zurück."""
    import schmiede as S
    R = []; w = S.Werk('hs'); basis = lambda p, x, y, z: Matrix((x, y, z)).transposed().to_4x4() if False else Matrix.Translation(Vector(p) * 1000) @ Matrix((x, y, z)).transposed().to_4x4(); bm = bmesh.new(); bm.from_mesh(me); baum = BVHTree.FromBMesh(bm); aussen = -h.N
    def auf_haut(p, d): q = baum.ray_cast(p + d * .05, -d); return q[0] if q[0] is not None else p + d * .012
    def dazu(knochen): o = w.teile[-1]; R.append((o, knochen))
    for fi in FINGER[:4]:
        p = h.kopf[fi + '_01']; d = (h.ende[fi + '_01'] - p).normalized(); z = (aussen - d * aussen.dot(d)).normalized(); x = d.cross(z); q = auf_haut(p - d * .004, z); M = basis(q, x, d, z); k = .88 if fi == 'pinky' else 1
        w.platte([(-7.6 * k, -13, 4), (7.6 * k, -13, 4), (7.8 * k, 8, 5), (0, 13, 6), (-7.8 * k, 8, 5)], 6.4, 'gummi', x=.9, fase=2.4, seg=3, achse='z', M=M, bogen=3); dazu('hand'); w.platte([(-4.6 * k, -9, 2), (4.6 * k, -9, 2), (4.4 * k, 4, 3), (0, 8, 3), (-4.4 * k, 4, 3)], 2, 'kunst', x=3.9, fase=.8, seg=2, achse='z', M=M, bogen=3); dazu('hand')
        for i, n in ((1, 3), (2, 2)):
            a, b = h.kopf[f'{fi}_0{i}'], h.ende[f'{fi}_0{i}']; d = (b - a).normalized(); z = (aussen - d * aussen.dot(d)).normalized(); x = d.cross(z)
            for j in range(n): t_ = (.52, .68, .84)[j] if i == 1 else (.38, .58)[j]; q = auf_haut(a.lerp(b, t_), z); w.kasten((-5.0 * k, -1.7, -1.2), (5.0 * k, 1.7, 1.3), 'gummi', fase=.8, seg=2, M=basis(q, x, d, z)); dazu(f'{fi}_0{i}')
    # Platte auf dem Handrücken
    p = (h.kopf['middle_01'] + h.kopf['ring_01']) / 2; d = h.Fd; z = (aussen - d * aussen.dot(d)).normalized(); q = auf_haut(h.hand.lerp(p, .56), z); w.platte([(-22, -19, 7), (19, -19, 7), (25, 17, 6), (-26, 17, 6)], 3.6, 'handschuh', x=.2, fase=1.4, seg=2, achse='z', M=basis(q, d.cross(z), d, z)); dazu('hand'); w.platte([(-9, -5, 2), (9, -5, 2), (9, 5, 2), (-9, 5, 2)], 2, 'orange', x=2.4, fase=.7, achse='z', M=basis(q, d.cross(z), d, z)); dazu('hand')
    # Band: Ring auf der Haut, 16 mm breit
    u = -h.Fd; el = (h.kopf['hand'] - h.kopf['lowerarm']).normalized(); ax = -el; r1 = aussen - ax * aussen.dot(ax); r1.normalize(); r2 = ax.cross(r1); V_, F_ = [], []; n = 30
    for s_, e in ((.006, .0006), (.0075, .0026), (.0205, .0026), (.022, .0006)):
        c = h.hand + ax * s_
        for j in range(n): w_ = 2 * math.pi * j / n; d = r1 * math.cos(w_) + r2 * math.sin(w_); g = baum.ray_cast(c + d * .09, -d); V_.append((g[0] if g[0] is not None else c + d * .03) + d * e)
    for i in range(3):
        for j in range(n): k = (j + 1) % n; F_.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
    b = bpy.data.meshes.new('band'); b.from_pydata([v * 1000 for v in V_], [], F_); bb = bmesh.new(); bb.from_mesh(b); bmesh.ops.recalc_face_normals(bb, faces=bb.faces); bb.to_mesh(b); bb.free(); w._rein(b, 'gurt'); dazu(None); c = h.hand + ax * .0142; g = baum.ray_cast(c + r1 * .09, -r1)[0]; w.platte([(-15, -6.5, 2), (15, -6.5, 2), (15, 6.5, 2), (-15, 6.5, 2)], 2.4, 'gurthell', x=3.0, fase=.7, achse='z', M=basis(g, r2, ax, r1)); dazu(None); return R


def gewichte(h, P, fest=None):
    """Vier stärkste Knochen je Ecke, aus der nächsten Ecke des Grundnetzes."""
    from mathutils.kdtree import KDTree
    G = np.zeros((len(h.V), len(KNOCHEN)))
    for j, n in enumerate(KNOCHEN): i, x = h.W[n + '_r']; G[i, j] = x
    i, x = h.W['upperarm_r']; G[i, 0] += x; ok = np.nonzero(G.sum(1) > .5)[0]; kd = KDTree(len(ok)); [kd.insert(h.V[a], int(a)) for a in ok]; kd.balance(); I, W_ = np.zeros((len(P), 4), int), np.zeros((len(P), 4))
    for n, p in enumerate(P):
        if fest is not None and fest[n] >= 0: I[n, 0] = fest[n]; W_[n, 0] = 1; continue
        g = np.zeros(len(KNOCHEN)); s = 0
        for q, a, d in kd.find_n(p, 3): k = 1 / (d + 1e-4); g += G[a] * k; s += k
        o = np.argsort(-g)[:4]; x = g[o] / g[o].sum(); I[n] = o; W_[n] = x
    return I, W_


def arm_bauen(h, aermel):
    """Grobes Netz fürs Spiel und feine Körper zum Ausrechnen der Bilder."""
    import schmiede as S
    me = bauen_netz(h, 'handschuh'); Z = zubehoer(h, me); hs = bpy.data.objects.new('hs_hoch', me.copy()); bpy.context.collection.objects.link(hs); md = hs.modifiers.new('f', 'SUBSURF'); md.levels = md.render_levels = 2; hs.data.materials.clear(); hs.data.materials.append(S.stoffe('handschuh')); hs.data.materials.append(S.stoffe('leder'))
    dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(hs.evaluated_get(dg), depsgraph=dg); hs.modifiers.clear(); hs.data = m2
    for p in m2.polygons: c = Vector(p.center) - h.hand; n = p.normal; p.material_index = 1 if n.dot(h.N) > .25 and c.dot(h.Fd) > .012 else 0   # Handfläche aus Leder
    d = np.load(aermel); AV, AF = d['v'], d['f']; el, ha = h.kopf['lowerarm'], h.kopf['hand']; u = (ha - el); lang = u.length; u = u / lang; t_ = (AV - np.array(el)) @ np.array(u) / lang; cut = .885; FL = AF[(t_[AF] < cut + .09).all(1) & (t_[AF] > -.16).all(1)]; i = np.unique(FL); r = np.full(len(AV), -1); r[i] = np.arange(len(i)); am = bpy.data.meshes.new('aermel'); am.from_pydata(AV[i].tolist(), [], r[FL].tolist()); am.polygons.foreach_set('use_smooth', [True] * len(FL)); bm = bmesh.new(); bm.from_mesh(am); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-5, plane_co=el + u * lang * cut, plane_no=u, clear_outer=True)   # gerader Saum
    saum = [v for v in bm.verts if (v.co - el).dot(u) / lang > cut - .09]; mitte = sum((v.co for v in saum), Vector()) / len(saum); ring = [v for v in saum if (v.co - el).dot(u) / lang > cut - 1e-4]; weg = lambda v: (v.co - mitte) - u * (v.co - mitte).dot(u); rm = float(np.median([weg(v).length for v in ring]))
    for v in saum: q = weg(v); z = min(1, max(0, ((v.co - el).dot(u) / lang - cut + .09) / .09)) ** 2; v.co += q * ((1 - z) + z * (rm * .985) / max(q.length, 1e-4) - 1)   # läuft glatt ins Bündchen
    bm.normal_update()
    # Bündchen: letzter Rand als gestricktes Band, 20 mm
    rand = [e for e in bm.edges if e.is_boundary and ((e.verts[0].co + e.verts[1].co) / 2 - el).dot(u) / lang > .7]; rv = sorted({v for e in rand for v in e.verts}, key=lambda v: 0); c = sum((v.co for v in rv), Vector()) / len(rv); ax = u; r1 = (-h.N - ax * (-h.N).dot(ax)).normalized(); r2 = ax.cross(r1); R = np.mean([(v.co - c - ax * (v.co - c).dot(ax)).length for v in rv]); bm.to_mesh(am); bm.free(); am.materials.append(S.stoffe('winter')); ao = bpy.data.objects.new('ae_hoch', am); bpy.context.collection.objects.link(ao)
    V_, F_ = [], []; n = 72; L = [(-.010, .96), (-.008, 1.05), (0, 1.07), (.012, 1.0), (.018, .97), (.0195, .90), (.018, .84)]
    for s_, k in L:
        for j in range(n): w_ = 2 * math.pi * j / n; V_.append(c + ax * s_ + (r1 * math.cos(w_) + r2 * math.sin(w_)) * R * k * (1 + .014 * (1 if j % 2 else -1)))
    for a in range(len(L) - 1):
        for j in range(n): k = (j + 1) % n; F_.append((a * n + j, (a + 1) * n + j, (a + 1) * n + k, a * n + k))
    bn = bpy.data.meshes.new('bund'); bn.from_pydata(V_, [], F_); bn.polygons.foreach_set('use_smooth', [True] * len(F_)); bq = bmesh.new(); bq.from_mesh(bn); bmesh.ops.recalc_face_normals(bq, faces=bq.faces); bq.to_mesh(bn); bq.free(); bn.materials.append(S.stoffe('gurthell')); bo = bpy.data.objects.new('bund_hoch', bn); bpy.context.collection.objects.link(bo); hoch = [hs, ao, bo] + [o for o, _ in Z]
    # grob
    def grob(o, n_, name): x = o.data.copy(); q = bpy.data.objects.new(name, x); bpy.context.collection.objects.link(q); x.calc_loop_triangles(); md = q.modifiers.new('w', 'DECIMATE'); md.ratio = min(1, n_ / len(x.loop_triangles)); md.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); y = bpy.data.meshes.new_from_object(q.evaluated_get(dg), depsgraph=dg); q.modifiers.clear(); q.data = y; return q
    hl = bpy.data.objects.new('hs_grob', me); bpy.context.collection.objects.link(hl); TE = [(hl, None), (grob(ao, 1500, 'ae_grob'), None), (grob(bo, 420, 'bund_grob'), None)]
    for o, k in Z: q = bpy.data.objects.new(o.name + '_g', o.data.copy()); bpy.context.collection.objects.link(q); TE.append((q, k))
    bm = bmesh.new(); kn = []
    for o, k in TE: kn += [KNOCHEN.index(k) if k else -1] * len(o.data.vertices); bm.from_mesh(o.data)
    fest = bm.verts.layers.int.new('fest'); [v.__setitem__(fest, a) for v, a in zip(bm.verts, kn)]; bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); g = bpy.data.meshes.new('arm'); bm.to_mesh(g); bm.free(); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); g.set_sharp_from_angle(angle=math.radians(50)); a = bpy.data.objects.new('arm', g); bpy.context.collection.objects.link(a)
    for o, _ in TE: bpy.data.objects.remove(o, do_unlink=True)
    return a, hoch


def spiegel_netz(o):
    me = o.data.copy(); me.transform(SPIEGEL); me.flip_normals(); q = bpy.data.objects.new(o.name + '_l', me); bpy.context.collection.objects.link(q); return q


def backen(aus, aermel, g=2048, proben=8):
    import schmiede as S
    from packer import Packung
    S.leer(); h = laden(); a, hoch = arm_bauen(h, aermel); print('Arm grob', S.zahl([a]), 'Dreiecke, fein', S.zahl(hoch), flush=True); S.auslegen([a], .003); S.malen([a], os.path.join(aus, 'arm'), g, proben, hoch=hoch, weite=.014); l = spiegel_netz(a)
    fe = np.empty(len(a.data.vertices), np.int32); a.data.attributes['fest'].data.foreach_get('value', fe); I, W_ = gewichte(h, [v.co for v in a.data.vertices], fe); P = Packung(); d = lambda v: [round(x, 6) for x in (v[0], v[2], -v[1])]; P.kopf.update(name='arm', knochen=KNOCHEN, kopf={n: d(p) for n, p in h.kopf.items()}, ende={n: d(p) for n, p in h.ende.items()}, achse={f: d(x) for f, x in h.achse.items()}, spreiz=d(h.spreiz), finger=list(FINGER), teile=S.ausgeben(P, dict(rechts=a, links=l), dict(rechts=(I, W_), links=(I, W_)))); P.schreiben(os.path.join(aus, 'arm.bin')); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(aus, 'arm.blend'))


ACHSEN = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
def spielmatrix(L): return [round(x, 6) for r in (ACHSEN @ L @ ACHSEN.inverted()).transposed() for x in r]   # spaltenweise, Achsen des Spiels


def griffe(h, G, angaben):
    """Rechnet die Haltungen an den einfachen Körpern aus (_huelle, _mag) und nimmt diese aus der Waffe heraus.
    angaben: {Name: dict(art='griff'|'vorne'|'fest', an='_huelle', ...)}. Rückgabe {Name: (Lage, Winkel, links?)}"""
    B = {}
    for g in [g for g in G if g.startswith('_')]:
        for s in (0, 1):
            bm = bmesh.new(); me = G[g].data.copy()
            if s: me.transform(SPIEGEL); me.flip_normals()
            bm.from_mesh(me); B[g, s] = BVHTree.FromBMesh(bm)
        bpy.data.objects.remove(G.pop(g), do_unlink=True)
    aus = {}
    for n, a in angaben.items():
        a = dict(a); art = a.pop('art'); an = a.pop('an', '_huelle'); links = art != 'griff' and not a.pop('rechts', False)
        if art == 'griff': L, W_ = haltung_griff(h, B[an, 0], **a)
        elif art == 'vorne': L, W_ = haltung_vorne(h, B[an, 1], **a)
        else: L = lage(h, (-a['ort'][0] if links else a['ort'][0], *a['ort'][1:]), a['F_'], a['N_']); W_ = {k: list(a.get('W', {}).get(k, (18, 0))) for k in GLIED}
        aus[n] = (L, W_, links)
    return aus


def griffe_kopf(A): return {n: dict(links=l, lage=spielmatrix(L), w=[[round(x, 2) for x in W_[g]] for g in GLIED]) for n, (L, W_, l) in A.items()}


if __name__ == '__main__':
    import schmiede as S, waffen_bau as B
    if sys.argv[1] == 'backen': backen(os.environ.get('KF_WAFFEN', '/tmp/waffen'), sys.argv[2], int(os.environ.get('KF_GROSS', 2048)), int(os.environ.get('KF_PROBEN', 8))); sys.exit()
    was = sys.argv[1]; N = sys.argv[2] if len(sys.argv) > 2 else 'grat'; aus = os.environ.get('KF_WAFFEN', '/tmp/waffen'); S.leer(); h = laden(); w = S.Werk(N); punkte = B.WAFFEN[N](w); G = w.fertig(); A = griffe(h, G, punkte['griffe'])
    for n, (L, W_, l) in A.items(): print(n, {g: tuple(round(x) for x in a) for g, a in W_.items()}, flush=True)
    me = bauen_netz(h, 'handschuh'); print('Ecken', len(me.vertices), 'Dreiecke', sum(len(p.vertices) - 2 for p in me.polygons))
    if was == 'schau':
        S.stoffe('kunst'); m = bpy.data.materials.new('haut'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.20, .21, .225, 1); b.inputs['Roughness'].default_value = .75
        zeig = os.environ.get('KF_ZEIG', 'rechts,links').split(',')
        for n, x in ((n, biegen(h, me, A[n][1], A[n][0], A[n][2])) for n in zeig): x.materials.clear(); x.materials.append(m); o = bpy.data.objects.new(n, x); bpy.context.collection.objects.link(o)
        S.schalten('echt'); B.schau(N, os.path.join(aus, N + '_hand'), int(os.environ.get('KF_PROBEN', 12)))
