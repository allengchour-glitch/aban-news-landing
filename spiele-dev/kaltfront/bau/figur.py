"""Kämpfer im Schutzanzug: Faltenstoff aus der Simulation, dazu Weste, Gurt, Stiefel, Handschuhe, Helm mit Visier. Kein Gesicht.
Aufruf: python figur.py schau <stoff.npz>      python figur.py backen <stoff.npz> [Gewichte]
Grundhaltung: Arme seitlich nach unten, Blick nach -y, Meter."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import schmiede as S, mensch, haende as H

KN = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head', 'clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r', 'thigh_l', 'calf_l', 'foot_l', 'ball_l', 'thigh_r', 'calf_r', 'foot_r', 'ball_r']
S.KEINMETALL = True
FEIN = float(os.environ.get('KF_FEIN', 2.9))   # Dreiecke der nahen Fassung im Verhältnis zu den Zahlen bei den Teilen
S.ART.update(visier=((.018, .024, .034), .07, .0, (0, (0, 0, 0), .1, 0), (0, 1000), 0), licht=((.10, .62, 1.0), .5, 1.0, (0, (0, 0, 0), .1, 0), (0, 1000), 0), helm=((.50, .525, .55), .58, .0, (.9, (.07, .07, .075), .45, 0), (.9, 900), .6), helmn=((.040, .043, .050), .58, .0, (.9, (.16, .16, .17), .45, 0), (.9, 900), .6), sohle=((.020, .020, .021), .86, .0, (.3, (.06, .06, .06), .8, 0), (.8, 900), .4))
S.TUCH['stiefel'] = (((.046, .044, .043), (.036, .035, .034), (.06, .058, .056)), .66, ('rough_linen', .05, .2), 22, .8)


class Figur:
    def __init__(s, stoff):
        S.leer(); s.V, s.F, _, _, s.G = mensch.koerper(); s.K, s.W = mensch.skelett(s.V, s.F, s.G); s.T = []; d = np.load(stoff); s.w = S.Werk('figur'); me = bpy.data.meshes.new('stoff'); me.from_pydata(d['v'].tolist(), [], d['f'].tolist()); s.stoffnetz = me; bm = bmesh.new(); bm.from_mesh(me); s.baum = BVHTree.FromBMesh(bm); bm.free(); s.haut = BVHTree.FromPolygons(s.V.tolist(), s.F[:13378])
        n = len(s.V); s.ge = np.zeros((n, len(KN)))
        for k, (i, x) in s.W.items():
            z = k if k in KN else ('hand_' + k[-1] if any(f in k for f in ('index', 'middle', 'ring', 'pinky', 'thumb')) else 'pelvis'); s.ge[i, KN.index(z)] += x
        s.kopf = lambda k: Vector(s.K[k][0]); s.ende = lambda k: Vector(s.K[k][1])

    def dazu(s, me, stoff, name, ziel, knochen=None, glatt=True):
        """me: fertiges Netz in Metern. ziel: Dreiecke im Spiel. knochen: starr an diesem Knochen, sonst Gewichte vom Körper."""
        if stoff: me.materials.clear(); me.materials.append(S.stoffe(stoff))
        if glatt: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); s.T.append((o, ziel, knochen)); return o

    def teil(s, ziel, knochen):   # zuletzt geschmiedetes Teil übernehmen
        o = s.w.teile.pop(); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(40)); s.T.append((o, ziel, knochen)); return o

    def feld(s, C, X, Y, D, umriss, nx=18, ny=20, glatt=10, baum=None, weit=.35):
        """Strahlenfeld auf den Anzug: umriss(u, v) in [-1, 1] -> (x, y) in Metern. Liefert Punkte und Richtung nach aussen, stark geglättet."""
        b = baum or s.baum; C, X, Y, D = (Vector(a) for a in (C, X, Y, D)); D.normalize(); t = np.full((ny, nx), np.nan); O = np.empty((ny, nx), object)
        for j in range(ny):
            for i in range(nx): x, y = umriss(i / (nx - 1) * 2 - 1, j / (ny - 1) * 2 - 1); o = C + X * x + Y * y + D * weit; O[j, i] = o; q = b.ray_cast(o, -D, weit * 2); t[j, i] = q[3] if q[0] is not None else np.nan
        m = np.nanmedian(t); t = np.where(np.isnan(t), m, t); t = np.minimum(t, m + .06)
        for _ in range(glatt): p = np.pad(t, 1, 'edge'); g = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4; t = np.minimum(t, g) * .5 + g * .5
        return np.array([[O[j, i] - D * t[j, i] for i in range(nx)] for j in range(ny)]), D

    def polster(s, P, D, ab, dick, rund=5, stoff='gurt', name='polster', ziel=200, knochen=None, falten=0):
        """Aus einem Punktefeld ein Polster mit runden Rändern."""
        ny, nx = P.shape[:2]; D = np.array(D); V_ = []; F = []; u, v = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny)); pr = np.clip((1 - np.abs(u) ** rund), 0, 1) ** .5 * np.clip((1 - np.abs(v) ** rund), 0, 1) ** .5; dx = np.gradient(P.astype(float), axis=1); dy = np.gradient(P.astype(float), axis=0); N = np.cross(dx, dy); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; N *= np.sign((N @ D))[..., None]; a = P + N * (ab + dick * (.25 + .75 * pr))[..., None]; b = P + N * (ab - .004); V_ = np.concatenate([a.reshape(-1, 3), b.reshape(-1, 3)]); n = nx * ny
        for j in range(ny - 1):
            for i in range(nx - 1): k = j * nx + i; F += [(k, k + 1, k + nx + 1, k + nx), (n + k, n + k + nx, n + k + nx + 1, n + k + 1)]
        R = [(0, i) for i in range(nx)] + [(j, nx - 1) for j in range(1, ny)] + [(ny - 1, i) for i in range(nx - 2, -1, -1)] + [(j, 0) for j in range(ny - 2, 0, -1)]; R = [j * nx + i for j, i in R]
        for q in range(len(R)): k, l = R[q], R[(q + 1) % len(R)]; F.append((k, n + k, n + l, l))
        me = bpy.data.meshes.new(name); me.from_pydata(V_.tolist(), [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return s.dazu(me, stoff, name, ziel, knochen), N

    def ring(s, C, achse, hoehen, stoff, name, ziel, knochen=None, n=48, weit=.35, glatt=2, baum=None, bereich=None):
        """Band um ein Glied: hoehen = [(Weg auf der Achse, Abstand von der Haut)]."""
        b = baum or s.baum; C = Vector(C); A = Vector(achse).normalized(); r1 = Vector((0, -1, 0)); r1 = (r1 - A * r1.dot(A)).normalized(); r2 = A.cross(r1); w = [2 * math.pi * j / n for j in range(n)]; V_ = []; F = []; R = []
        for h, e in hoehen:
            c = C + A * h; r = []
            for a in w: d = r1 * math.cos(a) + r2 * math.sin(a); q = b.ray_cast(c, d, weit); r.append(q[3] if q[0] is not None else np.nan)
            r = np.array(r); r = np.where(np.isnan(r), np.nanmedian(r), r); r = np.minimum(r, np.nanmedian(r) * 1.45)
            for _ in range(glatt): r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2) * .5 + (np.roll(r, 1) + np.roll(r, -1)) / 4
            R.append(r); V_ += [tuple(c + (r1 * math.cos(a) + r2 * math.sin(a)) * (x + e)) for a, x in zip(w, r)]
        m = len(hoehen)
        for i in range(m - 1):
            for j in range(n): k = (j + 1) % n; F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
        me = bpy.data.meshes.new(name); me.from_pydata(V_, [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); ort = lambda grad, h, ab=0: (lambda a, c: (c + (r1 * math.cos(a) + r2 * math.sin(a)) * (float(np.interp(a % (2 * math.pi), w + [2 * math.pi], list(R[m // 2]) + [R[m // 2][0]])) + ab), (r1 * math.cos(a) + r2 * math.sin(a)).normalized()))(math.radians(grad), C + A * h); return s.dazu(me, stoff, name, ziel, knochen), ort

    def rahmen(s, p, n, hoch=(0, 0, 1)):
        """Lage für geschmiedete Teile (mm): x quer, y nach aussen weg vom Körper, z hoch."""
        y = Vector(n).normalized(); h = Vector(hoch); z = (h - y * h.dot(y)).normalized(); x = y.cross(z); return Matrix.Translation(Vector(p) * 1000) @ Matrix((x, y, z)).transposed().to_4x4()

    def tasche(s, p, n, b, h, t, knochen, ziel=90, klappe=True, stoff='gurt', hoch=(0, 0, 1), riemen=True):
        M = s.rahmen(p, n, hoch); w = s.w; w.kasten((-b / 2, -4, -h / 2), (b / 2, t, h / 2), stoff, fase=min(t, b) * .22, seg=3, M=M); s.teil(ziel, knochen)
        if klappe: w.kasten((-b / 2 - 1.5, -3, h / 2 - h * .36), (b / 2 + 1.5, t + 4, h / 2 + 4), stoff, fase=4, seg=3, M=M); s.teil(40, knochen)
        if riemen: w.kasten((-9, t - 2, -h * .10), (9, t + 6.5, h / 2 - 2), 'gurthell', fase=1.2, M=M); s.teil(12, knochen); w.kasten((-12, t, -h * .16), (12, t + 8, -h * .05), 'kunst', fase=2, M=M); s.teil(20, knochen)

    def bauen(s):
        w = s.w; k = s.kopf; b = bmesh.new(); b.from_mesh(s.stoffnetz); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < .259 or (v.co.z > 1.488 and math.hypot(v.co.x, v.co.y + .01) < .112 + .25 * max(0, v.co.z - 1.52))], context='VERTS'); b.to_mesh(s.stoffnetz); b.free(); s.dazu(s.stoffnetz, 'winter', 'anzug', 4300)
        # ---- Weste ----
        um = lambda b0, b1, h: lambda u, v: ((b0 + (b1 - b0) * max(0, (v - .25) / .75)) * u * (1 - .10 * max(0, -v - .6)), h * v)
        P, D = s.feld((0, 0, 1.325), (1, 0, 0), (0, 0, 1), (0, -1, 0), um(.155, .100, .170), glatt=40); vorn, NV = s.polster(P, D, .006, .024, 6, 'gurt', 'weste_v', 330, 'spine_03'); R_, D2 = s.feld((0, 0, 1.335), (-1, 0, 0), (0, 0, 1), (0, 1, 0), um(.155, .105, .180), glatt=40); hint, NH = s.polster(R_, D2, .006, .024, 6, 'gurt', 'weste_h', 260, 'spine_03')
        an = lambda Q, N, u, v, ab=0: (lambda j, i: (Vector(Q[j, i]) + Vector(N[j, i]) * ab, Vector(N[j, i])))(int(round((v + 1) / 2 * (Q.shape[0] - 1))), int(round((u + 1) / 2 * (Q.shape[1] - 1))))
        s.ring((0, .012, 1.17), (0, 0, 1), [(0, .002), (.004, .011), (.095, .012), (.10, .002)], 'gurt', 'flanke', 190, 'spine_02', glatt=14)
        for x in (-.105, .105):   # Schulterträger: von vorn über die Schulter nach hinten
            L = []
            for y in np.linspace(-.155, .175, 15): q = s.baum.ray_cast(Vector((x * (1 + .18 * (1 - abs(y) / .17)), y, 2)), Vector((0, 0, -1))); L.append(q[0] if q[0] is not None else Vector((x, y, 1.45)))
            L = [Vector(a) for a in L]
            for _ in range(3): L = [L[0]] + [(L[i - 1] + L[i] * 2 + L[i + 1]) / 4 for i in range(1, len(L) - 1)] + [L[-1]]
            V_, F_ = [], []; n = len(L)
            for i, p in enumerate(L): t = (L[min(n - 1, i + 1)] - L[max(0, i - 1)]).normalized(); q = Vector((1, 0, 0)); q = (q - t * q.dot(t)).normalized(); o = q.cross(t); o = o if o.z + abs(o.y) * .2 > 0 else -o; V_ += [p + q * a + o * b for a, b in ((-.031, .002), (-.029, .013), (-.020, .018), (.020, .018), (.029, .013), (.031, .002))]
            for i in range(n - 1):
                for j in range(5): a = i * 6 + j; F_.append((a, a + 1, a + 7, a + 6))
            me = bpy.data.meshes.new('traeger'); me.from_pydata(V_, [], F_); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); s.dazu(me, 'gurt', 'traeger', 70, 'spine_03')
        for v in (.06, .30, .54): p, n = an(P, NV, 0, v, .029); w.kasten((-112 + v * 60, -1, -9), (112 - v * 60, 2.4, 9), 'gurthell', fase=.9, M=s.rahmen(p, n)); s.teil(12, 'spine_03')
        for i, u in enumerate((-.58, 0, .58)):   # drei Magazintaschen
            p, n = an(P, NV, u, -.52, .026); s.tasche(p, n, 76, 128, 30, 'spine_02' if False else 'spine_03', 70); M = s.rahmen(p, n); w.kasten((-29, 4, 52), (29, 24, 92), 'kunst', fase=3, M=M); s.teil(20, 'spine_03') if i != 1 else s.teil(20, 'spine_03')
        p, n = an(P, NV, .74, .42, .026); M = s.rahmen(p, n); w.kasten((-29, 0, -52), (29, 30, 46), 'kunst', fase=5, seg=3, M=M); s.teil(44, 'spine_03'); w.dreh([(0, 7), (16, 7), (20, 4.5), (190, 3), (192, 0)], 'gummi', (-14, 14, 46), n=10, achse='z', M=M); s.teil(36, 'spine_03'); w.kasten((-20, 29, 10), (20, 33, 34), 'innen', fase=1, M=M); s.teil(12, 'spine_03'); [(w.dreh([(0, 7), (9, 7), (10, 5.5), (10, 0)], 'signal' if x < 0 else 'kunst', (x, 15, 46), n=12, achse='z', M=M), s.teil(24, 'spine_03')) for x in (6, 20)]
        p, n = an(P, NV, -.70, .50, .026); s.tasche(p, n, 62, 74, 22, 'spine_03', 50, riemen=False); M = s.rahmen(p, n); w.kasten((-17, 25, -18), (17, 29.5, -9), 'licht', fase=1.5, M=M); s.teil(12, 'spine_03')
        # ---- Rückenpack ----
        p, n = an(R_, NH, 0, .05, .020); M = s.rahmen(p, n); w.kasten((-132, -2, -165), (132, 96, 165), 'gurt', fase=34, seg=5, M=M); s.teil(210, 'spine_03'); w.kasten((-104, 80, -140), (104, 124, 18), 'gurt', fase=17, seg=4, M=M); s.teil(110, 'spine_03'); w.kasten((-136, 4, 70), (136, 104, 178), 'gurt', fase=24, seg=4, M=M); s.teil(110, 'spine_03')
        for x in (-76, 76): w.kasten((x - 12, 60, -150), (x + 12, 130, 172), 'gurthell', fase=6, seg=3, M=M); s.teil(40, 'spine_03'); w.kasten((x - 16, 122, 30), (x + 16, 134, 54), 'kunst', fase=3, M=M); s.teil(16, 'spine_03')
        w.dreh([(-150, 0), (-150, 44), (-144, 50), (144, 50), (150, 44), (150, 0)], 'winter', (0, 52, -196), n=18, achse='x', M=M); s.teil(90, 'spine_02'); [(w.dreh([(x - 11, 52.5), (x + 11, 52.5)], 'gurt', (0, 52, -196), n=18, achse='x', zu=False, M=M), s.teil(40, 'spine_02')) for x in (-86, 86)]; w.kasten((-60, 125, 92), (60, 129, 104), 'licht', fase=1.5, M=M); s.teil(12, 'spine_03')
        # ---- Gurt ----
        _, go = s.ring((0, .0, 1.055), (0, 0, 1), [(-.026, .001), (-.024, .010), (.024, .010), (.026, .001)], 'gurt', 'gurt', 200, 'pelvis', glatt=8); p, n = go(0, 0, .010); w.kasten((-30, 0, -22), (30, 9, 22), 'kunst', fase=4, seg=2, M=s.rahmen(p, n)); s.teil(30, 'pelvis')
        for a, b, h, t in ((62, 84, 118, 44), (100, 70, 104, 40), (-58, 92, 124, 46), (-142, 110, 110, 50), (142, 110, 110, 50)): p, n = go(a, -.045, .012); s.tasche(p, n, b, h, t, 'pelvis', 60)
        # ---- Beinholster rechts, Knieschützer ----
        t0, t1 = k('thigh_r'), k('calf_r'); ax = (t1 - t0).normalized(); c = t0.lerp(t1, .47); _, ho = s.ring(c, ax, [(-.012, .002), (-.011, .007), (.011, .007), (.012, .002)], 'gurt', 'beingurt', 90, 'thigh_r', n=28, weit=.2, glatt=6); p, n = ho(98, 0, .010); M = s.rahmen(p, n, -ax); w.kasten((-44, 0, -78), (40, 34, 62), 'kunst', fase=9, seg=3, M=M); s.teil(70, 'thigh_r'); w.platte([(-34, 58, 4), (30, 58, 6), (34, 92, 10), (20, 128, 8), (-16, 132, 8), (-30, 100, 10)], 26, 'griff', x=18, fase=6, seg=3, achse='y', M=M); s.teil(70, 'thigh_r')
        for z in 'lr':
            kn = k('calf_' + z); ob, un = k('thigh_' + z), k('foot_' + z); ax = (un - kn).normalized(); hoch = (ob - un).normalized(); D = Vector((0, -1, 0)); D = (D - hoch * D.dot(hoch)).normalized(); X = hoch.cross(D).normalized()
            Q, DD = s.feld(kn - hoch * .012, X, hoch, D, lambda u, v: (.058 * u * (1 - .18 * v * v), .088 * v), 14, 16, 24, weit=.2); kp, NK = s.polster(Q, DD, .005, .020, 4, 'gurt', 'knie', 90, 'calf_' + z); Q2, _ = s.feld(kn - hoch * .008, X, hoch, D, lambda u, v: (.044 * u * (1 - .25 * v * v), .064 * v), 12, 12, 40, weit=.2); s.polster(Q2, DD, .020, .014, 5, 'kunst', 'kappe', 80, 'calf_' + z)
            for h in (-.050, .062): s.ring(kn - hoch * .012 + ax * h, ax, [(-.012, .000), (-.011, .0095), (.011, .0095), (.012, .000)], 'gurt', 'kniegurt', 60, 'calf_' + z if h > 0 else 'thigh_' + z, n=24, weit=.16, glatt=6)
            s.stiefel(z)
            # Schulterplatte mit Licht
            o, u = k('upperarm_' + z), k('lowerarm_' + z); aa = (o - u).normalized(); aus = Vector((1 if z == 'l' else -1, -.12, .55)); aus = (aus - aa * aus.dot(aa)).normalized(); Q, DD = s.feld(o.lerp(u, .33), aus.cross(aa).normalized(), aa, aus, lambda u_, v: (.050 * u_ * (1 - .2 * max(0, -v)), .062 * v), 12, 12, 24, weit=.2); _, NS = s.polster(Q, DD, .004, .013, 5, 'kunst', 'schulter', 80, 'upperarm_' + z); p, n = an(Q, NS, 0, .35, .015); M = s.rahmen(p, n, aa); w.kasten((-26, 0, -4), (26, 4, 4), 'licht', fase=1.4, M=M); s.teil(12, 'upperarm_' + z)
        s.helm(); s.haende(); return s

    def stiefel(s, z):
        V = s.V; f = s.kopf('foot_' + z); sx = 1 if z == 'l' else -1; da = s.ge[:, [KN.index(a + z) for a in ('foot_', 'ball_', 'calf_')]].sum(1) > .5; i = [a for a in np.nonzero(da)[0] if a < 13380 and V[a, 2] < .38]; P = V[i]; fuss = P[P[:, 2] < .085]
        ye = Vector(s.kopf('ball_' + z) - f); ye.z = 0; ye.normalize(); xe = Vector((-ye.y, ye.x, 0)); bm = bmesh.new()
        def hoch(pts, ab):
            b = bmesh.new(); [b.verts.new(p) for p in pts]; r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.normal_update(); q = [(v.co + v.normal * ab).copy() for v in b.verts]; b.free(); return q
        teile = [hoch(fuss, .007)]
        beinachse = (s.kopf('calf_' + z) - f).normalized(); r1 = Vector((1, 0, 0)); r1 = (r1 - beinachse * r1.dot(beinachse)).normalized(); r2 = beinachse.cross(r1); H0 = np.arange(.085, .325, .03); R_ = []
        for h in H0:   # Schaft: Ringe auf der Haut
            mi = f + beinachse * ((h - f.z) / beinachse.z); r = []
            for j in range(20): w = 2 * math.pi * j / 20; d = r1 * math.cos(w) + r2 * math.sin(w); q = s.haut.ray_cast(mi, d, .12); r.append(q[3] if q[0] is not None else np.nan)
            r = np.array(r); r = np.where(np.isnan(r), np.nanmedian(r), r); r = np.minimum(r, np.nanmedian(r) * 1.3); R_.append([mi + (r1 * math.cos(2 * math.pi * j / 20) + r2 * math.sin(2 * math.pi * j / 20)) * (r[j] + .011) for j in range(20)])
        teile += [R_[i] + R_[i + 1] for i in range(len(R_) - 1)]
        for q in teile: b = bmesh.new(); [b.verts.new(p) for p in q]; bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(b, faces=b.faces); m = bpy.data.meshes.new('t'); b.to_mesh(m); b.free(); bm.from_mesh(m)
        me = bpy.data.meshes.new('stiefel'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('st', me); bpy.context.collection.objects.link(o); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .0045; g = o.modifiers.new('g', 'SMOOTH'); g.iterations = 7; g.factor = .5; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); bpy.data.objects.remove(o, do_unlink=True); b = bmesh.new(); b.from_mesh(me); geo = b.verts[:] + b.edges[:] + b.faces[:]; bmesh.ops.bisect_plane(b, geom=geo, plane_co=(0, 0, .295), plane_no=(0, 0, 1), clear_outer=True); geo = b.verts[:] + b.edges[:] + b.faces[:]; bmesh.ops.bisect_plane(b, geom=geo, plane_co=(0, 0, .016), plane_no=(0, 0, -1), clear_outer=True); b.to_mesh(me); b.faces.ensure_lookup_table(); baum = BVHTree.FromBMesh(b); None; b.free(); s.dazu(me, 'stiefel', 'stiefel', 420)
        # Sohle: Umriss des Fusses, etwas breiter
        H_ = bmesh.new(); [H_.verts.new((p[0], p[1], 0)) for p in hoch(fuss, .012)]; r = bmesh.ops.convex_hull(H_, input=H_.verts); pts = np.array([(v.co - f).to_tuple() for v in H_.verts if v.link_faces]); H_.free(); e = pts[:, :2] @ np.array([[xe.x, ye.x], [xe.y, ye.y]]); n = 36; U = []
        for j in range(n): a = 2 * math.pi * j / n; d = np.array([math.cos(a), math.sin(a)]); i_ = np.argmax(e @ d); U.append(e[i_] * .5 + e[np.argmax(e @ np.array([math.cos(a + .14), math.sin(a + .14)]))] * .25 + e[np.argmax(e @ np.array([math.cos(a - .14), math.sin(a - .14)]))] * .25)
        M = Matrix.Translation((f.x * 1000, f.y * 1000, 0)) @ Matrix((xe, ye, Vector((0, 0, 1)))).transposed().to_4x4(); s.w.platte([(float(a) * 1000, float(b) * 1000) for a, b in U], 20, 'sohle', x=11, fase=4, seg=3, achse='z', M=M); s.teil(150, None)
        for y in (-62, -40, -18, 4, 26, 48, 70, 92, 114): s.w.kasten((-34, y, .0), (34, y + 12, 3.4), 'sohle', fase=1, seg=1, M=M); s.teil(0, None)
        s.gamasche(z, baum)
        for h, sc in ((.105, 1),): mi = f + beinachse * ((h - f.z) / beinachse.z); s.ring(mi, beinachse, [(-.010, .001), (-.009, .0055), (.009, .0055), (.010, .001)], 'gurt', 'riemen', 50, None, n=24, weit=.14, glatt=3, baum=baum); q = baum.ray_cast(mi, Vector((sx, -.15, 0)).normalized()); (s.w.kasten((-13, 0, -12), (13, 8.5, 12), 'kunst', fase=2.5, M=s.rahmen(q[0], Vector((sx, -.15, 0)))), s.teil(16, None)) if q[0] is not None else None
        for h in np.linspace(.092, .128, 3): q = baum.ray_cast(f + beinachse * ((h - f.z) / beinachse.z), Vector(ye)); s.w.rohr([tuple(q[0] * 1000 + xe * 24 - Vector(ye) * 6), tuple(q[0] * 1000 + Vector(ye) * 3), tuple(q[0] * 1000 - xe * 24 - Vector(ye) * 6)], 2.4, 'gurthell', n=6) if q[0] is not None else None; s.teil(0, None) if q[0] is not None else None

    def gamasche(s, z, stiefel):
        """Stoffgamasche über Stiefelschaft und Hosenende: deckt den Saum ab. Halbmesser von aussen gemessen."""
        f = s.kopf('foot_' + z); ax = (s.kopf('calf_' + z) - f).normalized(); r1 = Vector((1, 0, 0)); r1 = (r1 - ax * r1.dot(ax)).normalized(); r2 = ax.cross(r1); n = 32; W = [2 * math.pi * j / n for j in range(n)]; R = []; H_ = [(.138, .003), (.139, .0095), (.160, .011), (.185, .012), (.210, .014), (.236, .0155), (.262, .014), (.284, .012), (.285, .004)]
        for h, e in H_:
            c = f + ax * ((h - f.z) / ax.z); r = []
            for a in W:
                d = r1 * math.cos(a) + r2 * math.sin(a); x = [.16 - q[3] for q in (b.ray_cast(c + d * .16, -d, .15) for b in ((stiefel, s.baum) if h > .25 else (stiefel,))) if q[0] is not None]; r.append(max(x) if x else np.nan)
            r = np.array(r); r = np.where(np.isnan(r), np.nanmedian(r), r); r = np.minimum(r, np.median(r) * 1.5)
            for _ in range(5): r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2) * .5 + (np.roll(r, 1) + np.roll(r, -1)) / 4
            R.append(r + e)
        R = np.array(R)
        for i in range(2, len(R) - 2): R[i] = np.maximum(R[i], (R[i - 1] + R[i + 1]) / 2 - .002)   # gespannt, keine Einschnürung
        falten = lambda h, a: .0016 * math.sin(a * 5 + h * 90) + .0012 * math.sin(a * 9 - h * 140); V_ = []; F = []
        for (h, e), r in zip(H_, R): c = f + ax * ((h - f.z) / ax.z); V_ += [tuple(c + (r1 * math.cos(a) + r2 * math.sin(a)) * (x + (falten(h, a) if .15 < h < .27 else 0))) for a, x in zip(W, r)]
        for i in range(len(H_) - 1):
            for j in range(n): k = (j + 1) % n; F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
        me = bpy.data.meshes.new('gamasche'); me.from_pydata(V_, [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); s.dazu(me, 'nacht', 'gamasche', 260, 'calf_' + z)
        for h, i in ((.272, 6), (.150, 1)):   # Säume oben und unten
            V_ = []; F = []
            for o, e in ((-.008, -.001), (-.007, .0035), (.007, .0035), (.008, -.001)): c = f + ax * ((h + o - f.z) / ax.z); V_ += [tuple(c + (r1 * math.cos(a) + r2 * math.sin(a)) * (x + e)) for a, x in zip(W, (R[i] + R[i + 1]) / 2)]
            for a_ in range(3):
                for j in range(n): k = (j + 1) % n; F.append((a_ * n + j, a_ * n + k, (a_ + 1) * n + k, (a_ + 1) * n + j))
            me = bpy.data.meshes.new('saum'); me.from_pydata(V_, [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); s.dazu(me, 'gurt', 'saum', 90, 'calf_' + z)

    def helm(s):
        V = s.V; i = [a for a in range(13380) if s.ge[a, KN.index('head')] > .7 and V[a, 2] > 1.70]; P = V[i]; lo, hi = P.min(0), P.max(0); ob = P[P[:, 2] > 1.80]; c = Vector((0, (ob[:, 1].min() + ob[:, 1].max()) / 2, hi[2] - .118)); s.hc = c; rx, ry, rz = (ob[:, 0].max() - ob[:, 0].min()) / 2 + .020, (ob[:, 1].max() - ob[:, 1].min()) / 2 + .019, .118 + .012; w = s.w
        wei = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); voll = lambda q, n: math.copysign(abs(q) ** n, q); pt = lambda a, e, k=1, dz=0: c + Vector((rx * k * voll(math.cos(e), .80) * voll(math.sin(a), .92), -ry * k * voll(math.cos(e), .80) * voll(math.cos(a), .92), rz * k * voll(math.sin(e), .96) + dz)); s.pt = pt; rand = lambda a: math.radians(-34 + 48 * wei(.30, .78, math.cos(a)) + 6 * wei(-.5, -1, math.cos(a)))
        def schale(a0, a1, unten, oben, k0, dick, na, ne, stoff, name, ziel, kn='head', zu=False, form=None):
            """Gewölbte Fläche zwischen zwei Höhen mit Dicke."""
            V_, F_ = [], []; W = np.linspace(a0, a1, na, endpoint=not zu)
            for lage in (0, 1):
                for a in W:
                    for j in range(ne): t = j / (ne - 1); e0, e1 = unten(a), oben(a); k = k0 - (dick if lage else 0); k += (form(a, t) if form else 0); V_.append(pt(a, e0 + (e1 - e0) * t, k))
            n = na * ne; g = na if zu else na - 1
            for lage in (0, 1):
                for i_ in range(g):
                    for j in range(ne - 1): a = lage * n + i_ * ne + j; b = lage * n + ((i_ + 1) % na) * ne + j; F_.append((a, b, b + 1, a + 1) if not lage else (a, a + 1, b + 1, b))
            for i_ in range(g):
                for j in ((0,) if zu else (0, ne - 1)): a, b = i_ * ne + j, ((i_ + 1) % na) * ne + j; F_.append((a, n + a, n + b, b) if j == 0 else (a, b, n + b, n + a))
            if not zu:
                for i_ in (0, na - 1):
                    for j in range(ne - 1): a = i_ * ne + j; F_.append((a, a + 1, n + a + 1, n + a) if i_ == 0 else (a, n + a, n + a + 1, a + 1))
            me = bpy.data.meshes.new(name); me.from_pydata(V_, [], F_); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0008); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return s.dazu(me, stoff, name, ziel, kn)
        pi = math.pi; wulst = lambda a, t: .030 * math.exp(-(t / .035) ** 2) + .020 * wei(.84, .99, math.cos(a)) * (1 - wei(.0, .24, t)); schale(-pi, pi, rand, lambda a: pi / 2 - .002, 1, .075, 72, 30, 'helm', 'helm', 560, zu=True, form=wulst)
        # Visier, Rahmen, Kinnschutz
        va = math.radians(82); vu, vo = lambda a: math.radians(-44 + 16 * (abs(a) / va) ** 2), lambda a: math.radians(15 - 5 * (abs(a) / va) ** 2); schale(-va, va, vu, vo, .985, .05, 40, 16, 'visier', 'visier', 260); schale(-va - .05, va + .05, lambda a: vu(min(va, max(-va, a))) - .06, lambda a: vu(min(va, max(-va, a))) + .05, 1.015, .07, 44, 5, 'kunst', 'rahmen_u', 150); schale(-va - .10, -va + .05, lambda a: vu(va) - .06, lambda a: vo(va) + .1, 1.03, .09, 6, 10, 'kunst', 'seite', 50); schale(va - .05, va + .10, lambda a: vu(va) - .06, lambda a: vo(va) + .1, 1.03, .09, 6, 10, 'kunst', 'seite', 50)
        schale(-1.15, 1.15, lambda a: math.radians(-70 + 10 * abs(a)), lambda a: vu(a) - .03, 1.0, .08, 32, 12, 'kunst', 'kinn', 200, form=lambda a, t: .05 * math.exp(-(a / .42) ** 2) * math.sin(pi * t) - .03 * t); [(lambda p, n: (w.kasten((-7, -2, -2.4), (7, 4, 2.4), 'innen', fase=1, M=s.rahmen(p, n)), s.teil(0, 'head')))(pt(a, math.radians(e), 1.03), (pt(a, math.radians(e), 1.1) - pt(a, math.radians(e), 1))) for a in (-.42, -.21, 0, .21, .42) for e in (-56, -61)]
        for x in (-1, 1):   # Schienen, Lichtband, Ohrschale
            for a0, a1, e0, hh, stoff, k_, zi in ((64, 128, -4, 9.5, 'kunst', 1.035, 60), (70, 118, 1.5, 2.6, 'licht', 1.062, 30)):
                A = np.radians(np.linspace(a0, a1, 12)) * x; E = math.radians(e0); V_, F_ = [], []
                for a in A: p = pt(a, E, k_); n = (pt(a, E, 1.1) - pt(a, E, 1)).normalized(); up = Vector((0, 0, 1)); up = (up - n * up.dot(n)).normalized(); V_ += [p + up * b * .001 + n * o * .001 for b, o in ((-hh, -4), (-hh, 2), (-hh + 1.5, 4), (hh - 1.5, 4), (hh, 2), (hh, -4))]
                for i_ in range(11):
                    for j in range(5): a = i_ * 6 + j; F_.append((a, a + 1, a + 7, a + 6))
                F_ += [tuple(range(6)), tuple(range(71, 65, -1))]; me = bpy.data.meshes.new('schiene'); me.from_pydata(V_, [], F_); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); s.dazu(me, stoff, 'schiene', zi, 'head', glatt=False)
            p, n = pt(math.radians(88) * x, math.radians(-26), .99), Vector((x, 0, 0)); M = s.rahmen(p, n); w.dreh([(-8, 30), (12, 30), (19, 24), (19, 0)], 'kunst', (0, 0, 0), n=22, achse='y', M=M); s.teil(70, 'head'); w.dreh([(19, 17), (21, 16), (21, 0)], 'gummi', (0, 0, 0), n=18, achse='y', M=M); s.teil(20, 'head')
        p = pt(0, math.radians(42), 1.02); n = pt(0, math.radians(42), 1.1) - pt(0, math.radians(42), 1); M = s.rahmen(p, n); w.platte([(-17, -24, 5), (17, -24, 5), (21, 12, 6), (12, 24, 6), (-12, 24, 6), (-21, 12, 6)], 7, 'kunst', x=2, fase=2, achse='y', M=M); s.teil(40, 'head'); w.kasten((-8, 3, -14), (8, 9, 12), 'innen', fase=1.5, M=M); s.teil(12, 'head')
        # Haube und Halstuch: Körperfläche, etwas aufgetragen
        for name, tor, ab, ziel, stoff in (('haube', lambda p: 1.55 < p[2] < 1.80 and p[1] > -.10 and abs(p[0]) < .10, .006, 150, 'nacht'), ('tuch', lambda p: 1.46 < p[2] < 1.69 and abs(p[0]) < .16, .018, 340, 'nacht')):
            FL = [f for f in s.F[:13378] if all(tor(V[a]) for a in f)]; j = sorted({a for f in FL for a in f}); r = {a: b for b, a in enumerate(j)}; me = bpy.data.meshes.new(name); me.from_pydata([tuple(V[a]) for a in j], [], [[r[a] for a in f] for f in FL]); bm = bmesh.new(); bm.from_mesh(me)
            for _ in range(10 if name == 'tuch' else 5): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
            bm.normal_update(); pos = {v: v.co + v.normal * (ab + (.012 * max(0, min(1, (1.55 - v.co.z) / .05)) if name == 'tuch' else 0)) for v in bm.verts}; [v.__setattr__('co', q) for v, q in pos.items()]
            if name == 'tuch':
                bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True, smooth=.4); bm.normal_update(); pos = {v: v.co + v.normal * .006 * math.sin((v.co.z - .28 * abs(v.co.x) + .25 * v.co.y) * 2 * pi / .030 + 2.2 * math.sin(math.atan2(v.co.x, -v.co.y) * 2.3)) for v in bm.verts}; [v.__setattr__('co', q) for v, q in pos.items()]
                for co, no in (((0, 0, 1.640), (0, -.25, 1)), ((0, 0, 1.487), (0, .16, -1))): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
                r = bmesh.ops.extrude_edge_only(bm, edges=[e for e in bm.edges if e.is_boundary]); mi = Vector((0, -.02, 0)); [v.__setattr__('co', v.co + (Vector((mi.x, mi.y, v.co.z)) - v.co).normalized() * .009 + Vector((0, 0, -.004 if v.co.z > 1.57 else .004))) for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); s.dazu(me, stoff, name, ziel)

    def haende(s):
        h = H.Hand(s.V, s.F, s.G, s.K, s.W); me = H.bauen_netz(h, 'hs'); Z = H.zubehoer(h, me); E = Matrix(); g = (30, 66, 44)
        R = {f'{f}_0{i}': ((56, 62, 40)[i - 1] + {'middle': 0, 'ring': 3, 'pinky': 6}.get(f, 0), 0) for f in H.FINGER for i in (1, 2, 3)}; R.update(index_01=(24, -6), index_02=(46, 0), index_03=(30, 0), thumb_01=(6, 6), thumb_02=(24, 0), thumb_03=(30, 0)); L = {f'{f}_0{i}': ((30, 40, 26)[i - 1], 0) for f in H.FINGER for i in (1, 2, 3)}; L.update(thumb_01=(-10, 14), thumb_02=(12, 0), thumb_03=(14, 0))
        for W_, links in ((R, False), (L, True)):
            n = H.biegen(h, me, W_, E, links); s.dazu(n, 'handschuh', 'handschuh', 560, 'hand_l' if links else 'hand_r'); M = h.gelenke(W_)
            for o, b in Z:
                m = o.data.copy(); m.transform(M[b] if b and b != 'hand' else E)
                if links: m.transform(H.SPIEGEL); m.flip_normals()
                q = s.dazu(m, None, 'hz', 14 if len(m.polygons) < 200 else 40, 'hand_l' if links else 'hand_r', glatt=False); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); m.set_sharp_from_angle(angle=math.radians(40))
        [bpy.data.objects.remove(o, do_unlink=True) for o, _ in Z]

    def grob(s):
        """Ein Netz fürs Spiel: jedes Teil auf seine Zahl Dreiecke verkleinert, Knochen je Ecke gemerkt."""
        bm = bmesh.new()
        for o, n, k in s.T:
            if not n: continue
            x = bpy.data.objects.new('g', o.data.copy()); bpy.context.collection.objects.link(x); x.data.calc_loop_triangles(); d = x.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, n * FEIN / max(1, len(x.data.loop_triangles))); d.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); y = bpy.data.meshes.new_from_object(x.evaluated_get(dg), depsgraph=dg); bpy.data.objects.remove(x, do_unlink=True); a = y.attributes.new('fest', 'INT', 'POINT'); a.data.foreach_set('value', [KN.index(k) if k else -1] * len(y.vertices)); bm.from_mesh(y)
        me = bpy.data.meshes.new('figur'); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(58)); o = bpy.data.objects.new('figur', me); bpy.context.collection.objects.link(o); return o

    def gewichte(s, o):
        ok = np.nonzero(s.ge.sum(1) > .5)[0]; ok = ok[ok < 13380]; kd = KDTree(len(ok)); [kd.insert(s.V[a], int(a)) for a in ok]; kd.balance(); fe = np.empty(len(o.data.vertices), np.int32); o.data.attributes['fest'].data.foreach_get('value', fe); I, W_ = np.zeros((len(fe), 4), int), np.zeros((len(fe), 4))
        for n, v in enumerate(o.data.vertices):
            if fe[n] >= 0: I[n, 0] = fe[n]; W_[n, 0] = 1; continue
            g = np.zeros(len(KN))
            for q, a, d in kd.find_n(v.co, 5): g += s.ge[a] / (d + 2e-3)
            r = np.argsort(-g)[:4]; x = g[r] / g[r].sum(); x[x < .04] = 0; I[n] = r; W_[n] = x / x.sum()
        return I, W_


def schau(aus, O, proben=24, blicke=((2.6, -2.6, 1.5), (-2.2, 2.9, 1.5)), ziel=(0, 0, .95), linse=70):
    s = bpy.context.scene; s.view_settings.view_transform = 'AgX'; w = s.world = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.34, .38, .44, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7; s.cycles.samples = proben; s.cycles.use_denoising = True
    for ort, e, f in (((3, -2, 3.4), 190, (1, .93, .84)), ((-3, -1.5, 2.2), 80, (.75, .87, 1)), ((.5, 3, 2.6), 130, (1, 1, 1))): l = bpy.data.lights.new('l', 'AREA'); l.size = 1.6; l.energy = e; l.color = f; o = bpy.data.objects.new('l', l); bpy.context.collection.objects.link(o); o.location = ort; o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
    s.render.resolution_x = 760; s.render.resolution_y = 1100; s.render.image_settings.file_format = 'PNG'
    for i, ort in enumerate(blicke): c = bpy.data.cameras.new('c'); c.lens = linse; k = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(k); k.location = ort; k.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat('-Z', 'Y').to_euler(); s.camera = k; s.render.filepath = f'{aus}_{i}.png'; bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    was, stoff = sys.argv[1:3]; aus = os.environ.get('KF_WAFFEN', '/tmp/waffen'); f = Figur(stoff).bauen(); print('Teile', len(f.T), 'fein', S.zahl([o for o, _, _ in f.T]), flush=True)
    if was == 'backen':
        from packer import Packung
        g = f.grob(); hoch = [o for o, _, _ in f.T]; print('grob', S.zahl([g]), flush=True); bm = bmesh.new(); bm.from_mesh(g.data); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5); bm.to_mesh(g.data); bm.free(); S.auslegen([g], .003, 'CONVEX'); print('ausgelegt', flush=True); N, GR = int(os.environ.get('KF_PROBEN', 8)), int(os.environ.get('KF_GROSS', 2048)); I, W_ = f.gewichte(g); S.malen([g], os.path.join(aus, 'figur'), GR, N, hoch=hoch, weite=.012); tausch = dict(winter='nacht', helm='helmn'); S.ART['licht2'] = ((1.0, .20, .035), *S.ART['licht'][1:]); S.stoffe('licht2')
        for o in hoch:
            for i, m in enumerate(o.data.materials):
                n = m.name[2:]; z = 'licht2' if n == 'licht' else tausch.get(n)
                if z: o.data.materials[i] = S.stoffe(z)
        S.malen([g], os.path.join(aus, 'figur_b'), GR, N, hoch=hoch, weite=.012, nur=('farbe',))
        def kleiner(name, zahl):
            q = bpy.data.objects.new(name, g.data.copy()); bpy.context.collection.objects.link(q); d = q.modifiers.new('d', 'DECIMATE'); d.ratio = zahl / S.zahl([g]); d.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); q.data = bpy.data.meshes.new_from_object(q.evaluated_get(dg), depsgraph=dg); q.modifiers.clear(); return q, f.gewichte(q)
        m, Gm = kleiner('mittel', 13500); q, Gq = kleiner('fern', 3200)
        P = Packung(); d = lambda v: [round(x, 6) for x in (v[0], v[2], -v[1])]; h = H.Hand(f.V, f.F, f.G, f.K, f.W); P.kopf.update(name='figur', knochen=KN, eltern=[KN.index(f.K[k][2]) if f.K[k][2] in KN else -1 for k in KN], kopf=[d(f.kopf(k)) for k in KN], ende=[d(f.ende(k)) for k in KN], hand=dict(fd=d(h.Fd), s=d(h.S), n=d(h.N), mitte=d(h.Fd * h.laenge * .62 + h.N * .012)), teile=S.ausgeben(P, dict(mittel=m, fern=q), dict(mittel=Gm, fern=Gq))); P.schreiben(os.path.join(aus, 'figur.bin')); P2 = Packung(); P2.kopf.update(name='figur_nah', teile=S.ausgeben(P2, dict(nah=g), dict(nah=(I, W_)))); P2.schreiben(os.path.join(aus, 'figur_nah.bin')); print('nah', S.zahl([g]), 'mittel', S.zahl([m]), 'fern', S.zahl([q]), {k: e['n'] for p_ in (P, P2) for k, e in p_.kopf['teile'].items()}); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(aus, 'figur.blend'))
    if was == 'schau':
        if os.environ.get('KF_GROB'): g = f.grob(); print('grob', S.zahl([g])); [o.__setattr__('hide_render', True) for o, _, _ in f.T]
        S.schalten('echt'); K_ = os.environ.get('KF_BLICK'); schau(os.path.join(aus, 'figur'), None, int(os.environ.get('KF_PROBEN', 16)), *([((.75, -.95, 1.72), (-1.0, -.3, 1.7)), (0, -.05, 1.66), 70] if K_ == 'kopf' else []))
