"""Schmiede: Körper mit gerundeten Kanten für Waffen und Ausrüstung, dazu das Ausrechnen der Bilder (Farbe, Normalen, Maske) auf ein gemeinsames Blatt.
Masse in Millimetern im Bauplan, Meter im Netz. Achsen: x rechts, y vorn (Mündung), z oben."""
import bpy, bmesh, math, os, time
import numpy as np
from mathutils import Vector, Matrix

MM = .001
_stoffe = {}


def leer():
    bpy.ops.wm.read_factory_settings(use_empty=True); _stoffe.clear(); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.render.threads_mode = 'AUTO'; return s


def runden(P, n=4):
    """Vieleck mit (x, y[, Radius]): Ecken mit Radius werden zu Bögen."""
    A = []; N = len(P)
    for i, p in enumerate(P):
        x, y = p[0], p[1]; r = p[2] if len(p) > 2 else 0
        if not r: A.append((x, y)); continue
        a = Vector(P[i - 1][:2]); b = Vector((x, y)); c = Vector(P[(i + 1) % N][:2]); u = (a - b).normalized(); v = (c - b).normalized(); w = math.acos(max(-1, min(1, u.dot(v))))
        if w > math.pi - .02: A.append((x, y)); continue
        t = min(r / math.tan(w / 2), (a - b).length * .49, (c - b).length * .49); r = t * math.tan(w / 2); m = b + (u + v).normalized() * (r / math.sin(w / 2)); s = b + u * t - m; e = b + v * t - m; g = s.angle_signed(e); k = max(2, math.ceil(abs(g) / (math.pi / 2) * n))
        for j in range(k + 1): q = s.copy(); q.rotate(Matrix.Rotation(-g * j / k, 2)); A.append(tuple(m + q))
    return A


class Werk:
    """Ein Ding aus vielen Teilen. Jedes Teil hat einen Stoff und gehört zu einer Gruppe (fest, magazin, schlitten ...)."""
    def __init__(s, name): s.name = name; s.teile = []; s.gruppe = 'fest'

    def _rein(s, me, stoff, M=None):
        if M is not None: me.transform(M)
        me.transform(Matrix.Scale(MM, 4)); me.materials.clear(); me.materials.append(stoffe(stoff)); o = bpy.data.objects.new(f'{s.name}_{len(s.teile)}', me); bpy.context.collection.objects.link(o); o['gruppe'] = s.gruppe; s.teile.append(o); return o

    def platte(s, P, dicke, stoff, x=0, fase=1.0, seg=2, loch=(), achse='x', bogen=4, M=None):
        """Umriss ausstanzen und Kanten runden. achse x: P = (y, z), Dicke quer. achse y: P = (x, z), Dicke längs. achse z: P = (x, y)."""
        c = bpy.data.curves.new('p', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = max(.01, dicke / 2 - fase); c.bevel_depth = fase; c.bevel_resolution = max(0, seg - 1); c.offset = -fase
        for L in (P, *loch):
            Q = runden(L, bogen); sp = c.splines.new('POLY'); sp.points.add(len(Q) - 1); sp.use_cyclic_u = True
            for p, q in zip(sp.points, Q): p.co = (q[0], q[1], 0, 1)
        o = bpy.data.objects.new('p', c); bpy.context.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); bpy.data.objects.remove(o, do_unlink=True); bpy.data.curves.remove(c)
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        A = {'x': Matrix(((0, 0, 1, x), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), 'y': Matrix(((1, 0, 0, 0), (0, 0, -1, x), (0, 1, 0, 0), (0, 0, 0, 1))), 'z': Matrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, x), (0, 0, 0, 1)))}[achse]
        return s._rein(me, stoff, A if M is None else M @ A)

    def kasten(s, a, b, stoff, fase=1.0, seg=2, M=None):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); m = [(p + q) / 2 for p, q in zip(a, b)]; g = [abs(q - p) for p, q in zip(a, b)]
        for v in bm.verts: v.co = Vector([v.co[i] * g[i] + m[i] for i in range(3)])
        f = min(fase, min(g) * .49)
        if f > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=f, segments=seg, profile=.5, affect='EDGES')
        me = bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free(); return s._rein(me, stoff, M)

    def dreh(s, P, stoff, ort=(0, 0, 0), n=28, achse='y', zu=True, M=None, fase=.5):
        """Drehteil: P = (Länge, Radius), Ecken werden leicht gerundet."""
        Q = []
        for i, (l, r) in enumerate(P):
            if 0 < i < len(P) - 1 and fase:
                a = Vector(P[i - 1]) - Vector((l, r)); c = Vector(P[i + 1]) - Vector((l, r)); f = min(fase, a.length * .45, c.length * .45)
                if a.length > 1e-6 and c.length > 1e-6 and a.angle(c) < 2.9: Q += [tuple(Vector((l, r)) + a.normalized() * f), tuple(Vector((l, r)) + c.normalized() * f)]; continue
            Q.append((l, r))
        V = []; F = []
        for l, r in Q:
            for j in range(n): w = 2 * math.pi * j / n; V.append((math.cos(w) * r, l, math.sin(w) * r))
        m = len(Q)
        for i in range(m - 1):
            for j in range(n): k = (j + 1) % n; F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
        if zu:
            if Q[0][1] > .01: F.append(tuple(range(n)))
            if Q[-1][1] > .01: F.append(tuple(reversed(range((m - 1) * n, m * n))))
        me = bpy.data.meshes.new('d'); me.from_pydata(V, [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        A = {'y': Matrix(), 'x': Matrix.Rotation(-math.pi / 2, 4, 'Z'), 'z': Matrix.Rotation(math.pi / 2, 4, 'X')}[achse]; A = Matrix.Translation(ort) @ A; return s._rein(me, stoff, A if M is None else M @ A)

    def rohr(s, weg, r, stoff, n=10):
        c = bpy.data.curves.new('r', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = max(1, n // 4); c.use_fill_caps = True; sp = c.splines.new('BEZIER'); sp.bezier_points.add(len(weg) - 1)
        for p, q in zip(sp.bezier_points, weg): p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'
        c.resolution_u = 6; o = bpy.data.objects.new('r', c); bpy.context.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); bpy.data.objects.remove(o, do_unlink=True); return s._rein(me, stoff)

    def schraube(s, ort, achse='x', r=3.2, stoff='stahl', sinn=1, tief=1.2):
        """Kopf mit Innensechskant, schaut 1 mm heraus."""
        k = r * .52; M = {'x': Matrix.Rotation(math.pi / 2 * sinn, 4, 'Y'), 'y': Matrix.Rotation(-math.pi / 2 * sinn, 4, 'X'), 'z': Matrix() if sinn > 0 else Matrix.Rotation(math.pi, 4, 'X')}[achse]; V = []; F = []; n = 12
        R = [(r, -1.0), (r, .5), (r * .86, 1.0), (k, 1.0), (k, 1.0 - tief), (0, 1.0 - tief)]
        for q, h in R:
            for j in range(n):
                w = 2 * math.pi * j / n; c = q
                if q <= k * 1.02 and q > 0: a = (w % (math.pi / 3)) - math.pi / 6; c = q * math.cos(math.pi / 6) / math.cos(a)
                V.append((math.cos(w) * c, math.sin(w) * c, h))
        for i in range(len(R) - 1):
            for j in range(n): g = (j + 1) % n; F.append((i * n + j, i * n + g, (i + 1) * n + g, (i + 1) * n + j))
        me = bpy.data.meshes.new('s'); me.from_pydata(V, [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001); bm.to_mesh(me); bm.free(); return s._rein(me, stoff, Matrix.Translation(ort) @ M)

    def schiene(s, y0, y1, z, stoff, breit=21, hoch=8, teilung=10, x=0, M=None):
        """Montageschiene mit Querrillen."""
        N = Matrix.Translation((x, 0, z)); N = N if M is None else M @ N
        s.kasten((-breit * .37, y0, 0), (breit * .37, y1, hoch * .6), stoff, fase=.4, seg=1, M=N); y = y0; W_ = breit / 2; f = .8; z0, z1 = hoch - 4.2, hoch; V = []; F = []
        def zahn(a, b):
            i = len(V); Q = [(-W_ + 1.6, z0), (-W_, z0 + 1.6), (-W_, z1 - 1.5), (-W_ + 1.5, z1), (W_ - 1.5, z1), (W_, z1 - 1.5), (W_, z0 + 1.6), (W_ - 1.6, z0)]
            for e, k in ((a, .88), (a + f, 1), (b - f, 1), (b, .88)):
                for x_, z_ in Q: V.append((x_ * k, e, z0 + (z_ - z0) * (1 if k == 1 else .84) + (0 if k == 1 else .1)))
            for r in range(3):
                for j in range(8): g = (j + 1) % 8; F.append((i + r * 8 + j, i + r * 8 + g, i + r * 8 + 8 + g, i + r * 8 + 8 + j))
            F.append(tuple(range(i + 7, i - 1, -1))); F.append(tuple(range(i + 24, i + 32)))
        zahn(y0, y0 + 5); y = y0 + teilung
        while y + 5 < y1 - 3: zahn(y, y + 4.8); y += teilung
        zahn(y1 - 5, y1); s.kasten((-breit * .44, y0 + .5, hoch * .45), (breit * .44, y1 - .5, hoch - 3.0), stoff, fase=.3, seg=1, M=N); me = bpy.data.meshes.new('z'); me.from_pydata(V, [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return s._rein(me, stoff, N)

    def spiegeln(s, o, neu=True):
        """Teil auf die andere Seite spiegeln."""
        me = o.data.copy(); me.transform(Matrix.Scale(-1, 4, (1, 0, 0))); me.flip_normals(); p = bpy.data.objects.new(o.name + 's', me); bpy.context.collection.objects.link(p); p['gruppe'] = o['gruppe']; s.teile.append(p); return p

    def fertig(s, winkel=38):
        """Alle Teile je Gruppe zu einem Netz; eigene Lage 'hart' trägt scharfe Kanten."""
        G = {}
        for o in s.teile: G.setdefault(o['gruppe'], []).append(o)
        aus = {}
        for g, L in G.items():
            bm = bmesh.new(); mats = []
            for o in L:
                m = o.data.materials[0]
                if m not in mats: mats.append(m)
                for p in o.data.polygons: p.material_index = mats.index(m)
                bm.from_mesh(o.data)
            me = bpy.data.meshes.new(f'{s.name}_{g}'); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], ngon_method='EAR_CLIP'); bm.to_mesh(me); bm.free()
            for m in mats: me.materials.append(m)
            me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(winkel)); o = bpy.data.objects.new(f'{s.name}_{g}', me); bpy.context.collection.objects.link(o); md = o.modifiers.new('n', 'WEIGHTED_NORMAL'); md.keep_sharp = True; md.weight = 80
            dg = bpy.context.evaluated_depsgraph_get(); dg.update(); neu = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o.modifiers.clear(); o.data = neu; aus[g] = o
        for o in s.teile: bpy.data.objects.remove(o, do_unlink=True)
        s.teile = []; return aus


# ---------- Stoffe: Farbe, Rauheit, Metall, Abrieb an Kanten, Staub in Ecken ----------
ART = dict(   # Farbe, Rauheit, Metall, Abrieb (Stärke, Farbe, Rauheit, Metall), Körnung (Stärke, Grösse in 1/m), Fleckigkeit
    eloxiert=((.030, .032, .036), .40, .55, (.9, (.52, .53, .55), .30, 1), (.10, 2600), .5),
    stahl=((.085, .088, .095), .38, 1.0, (.8, (.60, .60, .61), .24, 1), (.10, 1800), .7),
    blank=((.56, .56, .57), .22, 1.0, (.3, (.8, .8, .8), .16, 1), (.05, 1500), .5),
    kunst=((.026, .027, .029), .56, .0, (.5, (.10, .10, .105), .42, 0), (.35, 3200), .35),
    griff=((.022, .023, .025), .70, .0, (.45, (.085, .085, .09), .5, 0), (2.2, 620), .3),
    gummi=((.018, .018, .019), .80, .0, (.3, (.05, .05, .05), .7, 0), (.5, 2200), .25),
    firn=((.47, .50, .53), .50, .0, (.95, (.055, .056, .06), .40, .6), (.22, 2400), .6),
    sand=((.30, .255, .185), .54, .0, (.9, (.07, .07, .072), .42, .5), (.22, 2400), .6),
    oliv=((.072, .082, .052), .55, .0, (.9, (.30, .30, .30), .36, .8), (.22, 2400), .6),
    signal=((.78, .17, .018), .46, .0, (.6, (.09, .09, .09), .4, 0), (.15, 2400), .4),
    messing=((.72, .46, .17), .26, 1.0, (.3, (.9, .68, .36), .2, 1), (.05, 1500), .5),
    kupfer=((.72, .32, .18), .30, 1.0, (.3, (.9, .5, .36), .2, 1), (.05, 1500), .5),
    innen=((.010, .010, .011), .6, .3, (.0, (.1, .1, .1), .4, 0), (.1, 1500), .2),
    glas=((.02, .03, .045), .04, .0, (0, (0, 0, 0), .1, 0), (0, 1000), 0))
KEINMETALL = False   # Figuren: der Metallkanal trägt dort das Leuchten
KANTE = 1.1   # Breite des Abriebs in mm
TUCH = dict(   # Stoffe: Farben des Musters, Rauheit, Gewebe (Bild, Kachel in m, Stärke), Grösse der Flecken in 1/m, Abnutzung
    winter=(((.60, .625, .65), (.33, .36, .40), (.79, .80, .815)), .86, ('rough_linen', .11, .45), 9, .6),
    nacht=(((.055, .062, .075), (.028, .031, .038), (.105, .115, .135)), .86, ('rough_linen', .11, .45), 9, .6),
    handschuh=(((.040, .042, .046), (.030, .031, .034), (.055, .057, .062)), .80, ('wool_boucle', .06, .35), 30, .5),
    leder=(((.115, .112, .108), (.085, .083, .080), (.15, .146, .14)), .62, ('rough_linen', .05, .18), 22, .8),
    gurt=(((.060, .062, .060), (.045, .047, .046), (.075, .078, .075)), .84, ('hessian_230', .035, .6), 20, .7),
    gurthell=(((.34, .345, .34), (.27, .275, .27), (.40, .405, .40)), .84, ('hessian_230', .035, .6), 20, .7),
    orange=(((.80, .19, .025), (.66, .15, .02), (.86, .25, .05)), .78, ('hessian_230', .035, .5), 20, .5))
BILDER = os.path.join(os.environ.get('KF_QUELLEN', ''), 'tex')


def tuch(name):
    """Gewebter Stoff: Fleckenmuster, Fadenbild als Höhe, Staub in Falten, ausgebleichte Kanten."""
    (c0, c1, c2), rau, (bild, kachel, stark), gr, ab = TUCH[name]; m = bpy.data.materials.new('w_' + name); m.use_nodes = True; nt = m.node_tree; L = nt.links; N = nt.nodes; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    def kn(t, **k):
        n = N.new('ShaderNode' + t)
        for a, v in k.items(): setattr(n, a, v)
        return n
    def re(op, a, b=None, c=None, fest=False):
        n = kn('Math', operation=op, use_clamp=fest)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def mi(a, b, t, art='MIX'):
        n = kn('Mix', data_type='RGBA', blend_type=art)
        for i, v in ((6, a), (7, b)):
            if isinstance(v, tuple): n.inputs[i].default_value = (*v, 1)
            else: L.new(v, n.inputs[i])
        if isinstance(t, (int, float)): n.inputs[0].default_value = t
        else: L.new(t, n.inputs[0])
        return n.outputs[2]
    ort = kn('TexCoord').outputs['Object']
    def rausch(g, d=3, w=.5, v=(0, 0, 0)): mp = kn('Mapping'); L.new(ort, mp.inputs[0]); mp.inputs['Location'].default_value = v; n = kn('TexNoise'); L.new(mp.outputs[0], n.inputs['Vector']); n.inputs['Scale'].default_value = g; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = w; return n.outputs['Fac']
    a1, a2 = rausch(gr, 2, .45), rausch(gr * 1.4, 2, .45, (3, 7, 1)); f1 = re('MULTIPLY_ADD', a1, 26, -14.2, fest=True); f2 = re('MULTIPLY_ADD', a2, 26, -14.8, fest=True); c = mi(mi(c0, c1, f1), c2, f2)
    mp = kn('Mapping'); L.new(ort, mp.inputs[0]); mp.inputs['Scale'].default_value = (1 / kachel,) * 3; i = kn('TexImage', projection='BOX', projection_blend=.25); i.image = bpy.data.images.load(next(os.path.join(BILDER, bild, 'diff' + e) for e in ('.jpg', '.png') if os.path.exists(os.path.join(BILDER, bild, 'diff' + e))), check_existing=True); L.new(mp.outputs[0], i.inputs[0]); gw = kn('RGBToBW'); L.new(i.outputs[0], gw.inputs[0]); mittel = {'rough_linen': .62, 'wool_boucle': .5, 'hessian_230': .45}.get(bild, .5)
    faden = re('MULTIPLY_ADD', re('SUBTRACT', gw.outputs[0], mittel), .9, 1.0, fest=False); ck = kn('CombineColor'); [L.new(faden, ck.inputs[q]) for q in range(3)]; c = mi(c, ck.outputs[0], .75, 'MULTIPLY')
    ec = kn('AmbientOcclusion'); ec.samples = 12; ec.inputs['Distance'].default_value = .02; ka = kn('AmbientOcclusion'); ka.inside = True; ka.samples = 12; ka.inputs['Distance'].default_value = .004; gross, fein = rausch(14, 5, .6), rausch(160, 4, .6); staub = re('MULTIPLY', re('MULTIPLY_ADD', re('SUBTRACT', 1, ec.outputs['AO']), 1.5, -.2, fest=True), .55); hellk = re('MULTIPLY', re('MULTIPLY_ADD', re('ADD', re('SUBTRACT', 1, ka.outputs['AO']), re('MULTIPLY', fein, .5)), 2.4, -1.5, fest=True), .35 * ab, fest=True)
    c = mi(c, tuple(x * .45 for x in c0), staub); c = mi(c, tuple(min(.9, x * 1.35 + .05) for x in c2), hellk); fl = re('MULTIPLY_ADD', gross, .42, .79); cf = kn('CombineColor'); [L.new(fl, cf.inputs[q]) for q in range(3)]; c = mi(c, cf.outputs[0], 1.0, 'MULTIPLY'); r = re('MULTIPLY_ADD', fein, .16, rau - .08, fest=True)
    bu = kn('Bump'); bu.inputs['Strength'].default_value = stark; bu.inputs['Distance'].default_value = .0011; L.new(re('ADD', gw.outputs[0], re('MULTIPLY', fein, .35)), bu.inputs['Height'])
    L.new(c, b.inputs['Base Color']); L.new(r, b.inputs['Roughness']); b.inputs['Metallic'].default_value = 0; L.new(bu.outputs[0], b.inputs['Normal']); ao = kn('AmbientOcclusion'); ao.samples = 12; ao.inputs['Distance'].default_value = .05; arm = kn('CombineColor'); L.new(ao.outputs['AO'], arm.inputs[0]); L.new(r, arm.inputs[1]); arm.inputs[2].default_value = 0
    e1, e2 = kn('Emission'), kn('Emission'); L.new(c, e1.inputs[0]); L.new(arm.outputs[0], e2.inputs[0]); m['aus'] = [n.name for n in N if n.type == 'OUTPUT_MATERIAL'][0]; m['echt'] = b.name; m['farbe'] = e1.name; m['maske'] = e2.name; _stoffe[name] = m; return m


def stoffe(name):
    if name in _stoffe: return _stoffe[name]
    if name in TUCH: return tuch(name)
    f, rau, met, (ab, af, ar, am), (korn, kg), fleck = ART[name]; met, am = (met, am) if not KEINMETALL or name == 'licht' else (0, 0); m = bpy.data.materials.new('w_' + name); m.use_nodes = True; nt = m.node_tree; L = nt.links; N = nt.nodes; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    def kn(t, **k):
        n = N.new('ShaderNode' + t)
        for a, v in k.items(): setattr(n, a, v)
        return n
    def re(op, a, b=None, c=None, fest=False):
        n = kn('Math', operation=op, use_clamp=fest)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def mi(a, b, t):
        n = kn('Mix', data_type='RGBA')
        for i, v in ((6, a), (7, b)):
            if isinstance(v, tuple): n.inputs[i].default_value = (*v, 1)
            else: L.new(v, n.inputs[i])
        L.new(t, n.inputs[0]); return n.outputs[2]
    def mf(a, b, t): return re('ADD', re('MULTIPLY', re('SUBTRACT', 1, t), a), re('MULTIPLY', t, b))
    ort = kn('TexCoord').outputs['Object']
    def rau_(g, d=4, w=.6): n = kn('TexNoise'); L.new(ort, n.inputs['Vector']); n.inputs['Scale'].default_value = g; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = w; return n.outputs['Fac']
    gross, mittel, fein = rau_(28), rau_(120, 5, .65), rau_(620, 3)
    ka = kn('AmbientOcclusion'); ka.inside = True; ka.samples = 12; ka.inputs['Distance'].default_value = KANTE * MM * 1.25; ka.only_local = False
    ec = kn('AmbientOcclusion'); ec.samples = 12; ec.inputs['Distance'].default_value = .012
    kante = re('SUBTRACT', 1, ka.outputs['AO']); muster = re('ADD', re('MULTIPLY', gross, .75), re('ADD', re('MULTIPLY', mittel, .75), re('MULTIPLY', fein, .25)))
    w = re('MULTIPLY', re('MULTIPLY_ADD', re('ADD', re('MULTIPLY', kante, 1.0), re('MULTIPLY', muster, .95)), 5.0, -5.05, fest=True), ab, fest=True)
    kratz = kn('TexNoise'); mp = kn('Mapping'); L.new(ort, mp.inputs[0]); mp.inputs['Rotation'].default_value = (.5, .3, .9); mp.inputs['Scale'].default_value = (900, 26, 900); L.new(mp.outputs[0], kratz.inputs['Vector']); kratz.inputs['Detail'].default_value = 2; kr = re('MULTIPLY', re('MULTIPLY_ADD', re('ADD', kratz.outputs['Fac'], re('MULTIPLY', gross, .35)), 14, -12.1, fest=True), .35 * ab, fest=True); w = re('MAXIMUM', w, kr)
    staub = re('MULTIPLY', re('MULTIPLY_ADD', re('SUBTRACT', 1, ec.outputs['AO']), 1.4, -.25, fest=True), re('MULTIPLY_ADD', mittel, 1.6, -.3, fest=True), fest=True)
    flecken = re('MULTIPLY_ADD', re('ADD', re('MULTIPLY', gross, .6), re('MULTIPLY', mittel, .4)), .7 * fleck, 1 - .35 * fleck); farbe = kn('Mix', data_type='RGBA', blend_type='MULTIPLY'); farbe.inputs[0].default_value = 1; farbe.inputs[6].default_value = (*f, 1); ck = kn('CombineColor'); [L.new(flecken, ck.inputs[i]) for i in range(3)]; L.new(ck.outputs[0], farbe.inputs[7])
    c = mi(farbe.outputs[2], af, w); c = mi(c, tuple(x * .45 + .09 for x in f), re('MULTIPLY', staub, .5 if met < .9 else .3)) if name != 'glas' else farbe.outputs[2]
    r = mf(re('MULTIPLY_ADD', mittel, .30 * (.3 + fleck), rau - .15 * (.3 + fleck), fest=True), ar, w); r = mf(r, .82, re('MULTIPLY', staub, .6)) if name != 'glas' else re('ADD', rau, 0.0); me = mf(met, am, w)
    hub = re('ADD', re('MULTIPLY', rau_(kg, 2, .5), korn), re('MULTIPLY', w, -.6)); bu = kn('Bump'); bu.inputs['Strength'].default_value = .55; bu.inputs['Distance'].default_value = .00016; L.new(hub, bu.inputs['Height'])
    if name == 'griff':   # gestippte Griffschalen
        v = kn('TexVoronoi'); L.new(ort, v.inputs['Vector']); v.inputs['Scale'].default_value = 620; h2 = re('MULTIPLY_ADD', v.outputs['Distance'], -1.6, 1.0, fest=True); L.new(re('ADD', re('MULTIPLY', h2, 1.9), hub), bu.inputs['Height']); bu.inputs['Distance'].default_value = .00045
    L.new(c, b.inputs['Base Color']); L.new(r, b.inputs['Roughness']); L.new(me, b.inputs['Metallic']); L.new(bu.outputs[0], b.inputs['Normal'])
    ao = kn('AmbientOcclusion'); ao.samples = 12; ao.inputs['Distance'].default_value = .035; arm = kn('CombineColor'); L.new(re('POWER', ao.outputs['AO'], .9), arm.inputs[0]); L.new(r, arm.inputs[1]); L.new(me, arm.inputs[2])
    e1, e2 = kn('Emission'), kn('Emission'); L.new(c, e1.inputs[0]); L.new(arm.outputs[0], e2.inputs[0]); m['aus'] = [n.name for n in N if n.type == 'OUTPUT_MATERIAL'][0]; m['echt'] = b.name; m['farbe'] = e1.name; m['maske'] = e2.name; _stoffe[name] = m; return m


def schalten(was):
    for m in _stoffe.values(): nt = m.node_tree; nt.links.new(nt.nodes[m[was]].outputs[0], nt.nodes[m['aus']].inputs['Surface'])


def auslegen(O, rand=.004, form='CONCAVE'):
    """Gemeinsames Blatt für alle Gruppen."""
    for o in bpy.data.objects: o.select_set(False)
    for o in O:
        o.select_set(True)
        if not o.data.uv_layers: o.data.uv_layers.new(name='UV')
    bpy.context.view_layer.objects.active = O[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=rand, shape_method=form); bpy.ops.object.mode_set(mode='OBJECT')


def malen(O, ordner, g=2048, proben=10, hoch=None, weite=.008, nur=('farbe', 'maske', 'echt')):
    """Rechnet Farbe, Maske (Schatten, Rauheit, Metall) und Normalen aus."""
    s = bpy.context.scene; s.cycles.samples = proben; s.cycles.use_denoising = False; s.render.bake.margin = 12; s.render.bake.use_selected_to_active = False; os.makedirs(ordner, exist_ok=True)
    for o in bpy.data.objects: o.select_set(False)
    for o in O: o.select_set(True)
    if hoch:   # feine Körper auf die groben übertragen; die groben bekommen einen leeren Stoff, der nur das Bild hält
        s.render.bake.use_selected_to_active = True; s.render.bake.cage_extrusion = weite * .5; s.render.bake.max_ray_distance = weite; lm = bpy.data.materials.new('leer'); lm.use_nodes = True; assert len(O) == 1; O[0].data.materials.clear(); O[0].data.materials.append(lm)
        for o in hoch: o.select_set(True)
        for o in bpy.data.objects:
            if o.type == 'MESH' and o not in hoch: o.visible_diffuse = o.visible_glossy = o.visible_shadow = o.visible_transmission = False
    bpy.context.view_layer.objects.active = O[0]
    for was, art in (('farbe', 'EMIT'), ('maske', 'EMIT'), ('echt', 'NORMAL')):
        if was not in nur: continue
        t = time.time(); n = {'farbe': 'diff', 'maske': 'arm', 'echt': 'nor'}[was]; i = bpy.data.images.new(n, g, g, alpha=False, float_buffer=False); i.colorspace_settings.name = 'sRGB' if was == 'farbe' else 'Non-Color'; i.generated_color = (.5, .5, 1, 1) if was == 'echt' else (0, 0, 0, 1); schalten(was)
        for m in ([lm] if hoch else _stoffe.values()):
            nt = m.node_tree; k = nt.nodes.get('ziel') or nt.nodes.new('ShaderNodeTexImage'); k.name = 'ziel'; k.image = i
            for q in nt.nodes: q.select = False
            k.select = True; nt.nodes.active = k
        bpy.ops.object.bake(type=art, margin=12, use_clear=True); i.filepath_raw = os.path.join(ordner, n + '.png'); i.file_format = 'PNG'; i.save(); print('Bild', n, round(time.time() - t, 1), 's', flush=True)
    schalten('echt')


def ausgeben(P, O, haut=None):
    """Netze als Zahlenfelder in eine Packung: Ort, Normale, Tangente, Bildort, Dreiecke. Achsen des Spiels (x, z, -y)."""
    aus = {}
    for g, o in O.items():
        me = o.data; me.calc_loop_triangles(); me.calc_tangents(uvmap=me.uv_layers[0].name); n = len(me.loops); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', vi); no = np.empty(n * 3, np.float32); me.loops.foreach_get('normal', no); ta = np.empty(n * 3, np.float32); me.loops.foreach_get('tangent', ta); bi = np.empty(n, np.float32); me.loops.foreach_get('bitangent_sign', bi); uv = np.empty(n * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', T)
        dr = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); co = np.round(dr(co[vi]) * 2e4) / 2e4; no = dr(no.reshape(-1, 3)); ta = np.concatenate([dr(ta.reshape(-1, 3)), bi[:, None]], 1); uv = uv.reshape(-1, 2); key = np.concatenate([co * 2e4, no * 60, ta * 24, uv * 4096], 1).round().astype(np.int32); _, erst, inv = np.unique(key[T], axis=0, return_index=True, return_inverse=True); e = T[erst]; r = np.argsort(erst); rang = np.empty_like(r); rang[r] = np.arange(len(r)); e = e[r]; i = rang[inv.reshape(-1)]
        s8 = lambda a: np.clip(np.round(a * 127), -127, 127).astype(np.int8); hh = {}
        if haut and g in haut: hi, hw = haut[g]; hh = dict(hi=P.feld(hi[vi[e]].astype(np.uint8)), hw=P.feld(np.round(hw[vi[e]] * 255).astype(np.uint8)))
        aus[g] = dict(**hh, n=len(e), p=P.feld(co[e].astype(np.float32)), no=P.feld(np.concatenate([s8(no[e]), np.zeros((len(e), 1), np.int8)], 1)), ta=P.feld(s8(ta[e])), uv=P.feld(np.clip(np.round(uv[e] * 65535), 0, 65535).astype(np.uint16)), i=P.feld(i.astype(np.uint16 if len(e) < 65536 else np.uint32)))
    return aus


def zahl(O): return sum(len(p.vertices) - 2 for o in O for p in o.data.polygons)
