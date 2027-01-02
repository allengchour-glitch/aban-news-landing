"""Baukasten für die Festung: Stoffe, Körper, Modelle, Licht ausrechnen. Läuft mit bpy (Blender 5.3).
Masse in Metern, Z zeigt nach oben. Texturkoordinaten stehen in Metern geteilt durch die Kachelgrösse des Stoffs."""
import bpy, bmesh, math, os, json, random, sys, time
import numpy as np
from mathutils import Vector, Matrix, Euler

Q = os.environ.get('KF_QUELLEN') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'quellen')
STOFFE = {}      # Name -> Angaben (gehen auch ins Spiel)
_mat = {}        # Name -> Blender-Material
_schalter = []   # Mischknoten: 1 = Fläche ist für das Auge weiss und matt (Licht ausrechnen), 0 = echt


def neu():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mat.clear(); _schalter.clear()
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.render.threads_mode = 'AUTO'
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Base Contrast'
    s.cycles.max_bounces = 8; s.cycles.diffuse_bounces = 6; s.cycles.glossy_bounces = 3; s.cycles.transmission_bounces = 2
    s.cycles.sample_clamp_indirect = 8; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False
    s.cycles.use_adaptive_sampling = True; s.cycles.blur_glossy = 1.0
    return s


def _bild(pfad, farbe):
    i = bpy.data.images.load(pfad, check_existing=True)
    i.colorspace_settings.name = 'sRGB' if farbe else 'Non-Color'
    return i


def _tex(nt, pfad, farbe, uv):
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = _bild(pfad, farbe); nt.links.new(uv, n.inputs['Vector']); return n


def _datei(d, n):
    for e in ('jpg', 'png'):
        p = os.path.join(Q, 'tex', d, f'{n}.{e}')
        if os.path.exists(p): return p


def _bake_mix(m, bsdf):
    """Hängt vor die Ausgabe einen Mischer: Beim Licht-Ausrechnen sieht das Auge weisses, mattes Material, die Strahlen das echte."""
    nt = m.node_tree; L = nt.links
    aus = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    weg = nt.nodes.new('ShaderNodeLightPath'); mal = nt.nodes.new('ShaderNodeMath'); mal.operation = 'MULTIPLY'; mal.inputs[1].default_value = 0
    L.new(weg.outputs['Is Camera Ray'], mal.inputs[0]); _schalter.append(mal.inputs[1])
    weiss = nt.nodes.new('ShaderNodeBsdfDiffuse'); weiss.inputs['Color'].default_value = (1, 1, 1, 1)
    mix = nt.nodes.new('ShaderNodeMixShader'); L.new(mal.outputs[0], mix.inputs['Fac']); L.new(bsdf, mix.inputs[1]); L.new(weiss.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], aus.inputs['Surface'])


def backmodus(an):
    for s in _schalter: s.default_value = 1.0 if an else 0.0


def stoff(name, tex=None, kachel=2.0, farbe=(1, 1, 1), rau=(1.0, 0.0), metall=None, normal=1.0, glut=None, staerke=0.0, **mehr):
    """Ein Stoff aus Foto-Oberflächen. farbe multipliziert, rau = (mal, plus)."""
    STOFFE[name] = dict(tex=tex, kachel=kachel, farbe=list(farbe), rau=list(rau), metall=metall, normal=normal, glut=list(glut) if glut else None, staerke=staerke, **mehr)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    if tex:
        uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UV'
        d = _tex(nt, _datei(tex, 'diff'), True, uv.outputs[0]); arm = _tex(nt, _datei(tex, 'arm'), False, uv.outputs[0]); no = _tex(nt, _datei(tex, 'nor'), False, uv.outputs[0])
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1
        L.new(d.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = (*farbe, 1); L.new(mix.outputs[2], b.inputs['Base Color'])
        sep = nt.nodes.new('ShaderNodeSeparateColor'); L.new(arm.outputs[0], sep.inputs[0])
        ma = nt.nodes.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.use_clamp = True; L.new(sep.outputs[1], ma.inputs[0]); ma.inputs[1].default_value = rau[0]; ma.inputs[2].default_value = rau[1]
        L.new(ma.outputs[0], b.inputs['Roughness'])
        if metall is None: L.new(sep.outputs[2], b.inputs['Metallic'])
        else: b.inputs['Metallic'].default_value = metall
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'UV'; nm.inputs['Strength'].default_value = normal; L.new(no.outputs[0], nm.inputs['Color']); L.new(nm.outputs[0], b.inputs['Normal'])
    else:
        b.inputs['Base Color'].default_value = (*farbe, 1); b.inputs['Roughness'].default_value = min(1, rau[0] * 0.5 + rau[1]); b.inputs['Metallic'].default_value = metall or 0
    if glut:
        b.inputs['Emission Color'].default_value = (*glut, 1); b.inputs['Emission Strength'].default_value = staerke
    if mehr.get('glutbild'):   # blauer Kanal der Maske = Leuchten in der Farbe der Fläche
        L.new(d.outputs[0], b.inputs['Emission Color']); gm = nt.nodes.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; L.new(sep.outputs[2], gm.inputs[0]); gm.inputs[1].default_value = mehr['glutbild']; L.new(gm.outputs[0], b.inputs['Emission Strength'])
    _bake_mix(m, b.outputs[0]); _mat[name] = m
    if mehr.get('alpha'):      # durchsichtig nach dem Alpha des Farbbilds, sitzt auf der Wand
        aus = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); q = aus.inputs['Surface'].links[0].from_socket; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); L.new(d.outputs[1], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(q, mx.inputs[2]); L.new(mx.outputs[0], aus.inputs['Surface'])
    return name


class Netz:
    """Sammelt Flächen mit Stoff und Texturkoordinaten in Metern."""
    def __init__(s, name): s.name = name; s.v = []; s.f = []; s.uv = []; s.m = []; s.stoffe = []; s.glatt = []; s.stueck = 1.4

    def _s(s, st):
        if st not in s.stoffe: s.stoffe.append(st)
        return s.stoffe.index(st)

    def flaeche(s, P, st, uv=None, glatt=False):
        """Vieleck gegen den Uhrzeigersinn von aussen gesehen. Ohne uv: auf die stärkste Achse gelegt."""
        k = STOFFE[st]['kachel'] or 1; P = [Vector(p) for p in P]; i = len(s.v); s.v += P
        if uv is None:
            n = Vector((0, 0, 0))
            for a in range(len(P)): n += P[a].cross(P[(a + 1) % len(P)])
            ax = max(range(3), key=lambda a: abs(n[a]))
            uv = [((p.y, p.z) if ax == 0 else (p.x, p.z) if ax == 1 else (p.x, p.y)) for p in P]
        s.f.append(list(range(i, i + len(P)))); s.uv.append([(a / k, b / k) for a, b in uv]); s.m.append(s._s(st)); s.glatt.append(glatt)

    def kasten(s, a, b, st, ohne=''):
        """Achsparalleler Kasten; ohne = Seiten weglassen (x X y Y z Z, gross = obere Seite)."""
        x, y, z = a; X, Y, Z = b
        F = {'x': [(x, Y, z), (x, y, z), (x, y, Z), (x, Y, Z)], 'X': [(X, y, z), (X, Y, z), (X, Y, Z), (X, y, Z)],
             'y': [(x, y, z), (X, y, z), (X, y, Z), (x, y, Z)], 'Y': [(X, Y, z), (x, Y, z), (x, Y, Z), (X, Y, Z)],
             'z': [(x, Y, z), (X, Y, z), (X, y, z), (x, y, z)], 'Z': [(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)]}
        for k, P in F.items():
            if k not in ohne: s.flaeche(P, st)

    def strang(s, profil, weg, st, zu=False, glatt=True, oben=(0, 0, 1), enden=False, uvmal=1.0):
        """Zieht ein Profil (Punkte rechts/oben, gegen den Uhrzeigersinn, Blick gegen die Laufrichtung) einen Weg entlang. st: Name oder Liste je Profilkante."""
        W = [Vector(p) for p in weg]; n = len(profil); kn = n if zu else n - 1; oben = Vector(oben); ringe = []; lauf = [0.0]
        for i in range(1, len(W)): lauf.append(lauf[-1] + (W[i] - W[i - 1]).length)
        um = [0.0]
        for i in range(1, n + 1): um.append(um[-1] + (Vector((*profil[i % n], 0)) - Vector((*profil[i - 1], 0))).length)
        for i, p in enumerate(W):
            d = (W[min(i + 1, len(W) - 1)] - W[max(i - 1, 0)]).normalized(); r = d.cross(oben)
            r = r.normalized() if r.length > 1e-4 else Vector((1, 0, 0)); o = r.cross(d).normalized()
            if 0 < i < len(W) - 1:  # Gehrung
                a = (W[i] - W[i - 1]).normalized(); c = max(0.35, a.dot(d)); q = (W[i + 1] - W[i]).normalized() - a
                if q.length > 1e-4:
                    q.normalize(); ringe.append([p + (r * x + o * z) + q * ((r * x + o * z).dot(q)) * (1 / c - 1) for x, z in profil]); continue
            ringe.append([p + r * x + o * z for x, z in profil])
        for i in range(len(W) - 1):
            for j in range(kn):
                k = (j + 1) % n; e = st if isinstance(st, str) else st[j]
                if e is None: continue
                s.flaeche([ringe[i][j], ringe[i + 1][j], ringe[i + 1][k], ringe[i][k]], e, [(lauf[i], um[j] * uvmal), (lauf[i + 1], um[j] * uvmal), (lauf[i + 1], um[j + 1] * uvmal), (lauf[i], um[j + 1] * uvmal)], glatt)
        if enden and zu:
            e = st if isinstance(st, str) else st[0]
            s.flaeche(ringe[0], e); s.flaeche(list(reversed(ringe[-1])), e)

    def rohr(s, weg, r, st, seiten=10, enden=False):
        W = [Vector(weg[0])]
        for p in weg[1:]: p = Vector(p); n = max(1, math.ceil((p - W[-1]).length / s.stueck)); a = W[-1]; W += [a.lerp(p, k / n) for k in range(1, n + 1)]
        weg = W
        s.strang([(math.cos(a) * r, math.sin(a) * r) for a in (2 * math.pi * k / seiten for k in range(seiten))], weg, st, zu=True, enden=enden)

    def fertig(s, weld=True, fase=0.0, winkel=35):
        me = bpy.data.meshes.new(s.name); me.from_pydata(s.v, [], s.f); uv = me.uv_layers.new(name='UV'); flach = [c for f in s.uv for c in f]
        uv.data.foreach_set('uv', [x for c in flach for x in c]); me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', s.glatt)
        for st in s.stoffe: me.materials.append(_mat[st])
        o = bpy.data.objects.new(s.name, me); bpy.context.collection.objects.link(o)
        if weld or fase:
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
            bm.to_mesh(me); bm.free()
        if fase:
            md = o.modifiers.new('Fase', 'BEVEL'); md.width = fase; md.segments = 1; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(winkel); md.harden_normals = True
            anwenden(o)
        kanten(o, winkel); o.data.update(); return o


def anwenden(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    alt = o.data; o.modifiers.clear(); o.data = me; me.name = o.name
    if alt.users == 0: bpy.data.meshes.remove(alt)


def kanten(o, grad):
    """Flächen weich, Kanten über dem Winkel scharf."""
    me = o.data; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(grad))


_geladen = {}
ZIEL = {k: int(v) for k, v in (z.split('=') for z in '''wooden_military_crate=420 ammo_box=360 cardboard_box_01=220 caged_hanging_light=620 plastic_crate_02=480 steel_frame_shelves_01=900 tool_cart=2400 mounted_fluorescent_lights=160 concrete_road_barrier_02=520 Barrel_01=720
Barrel_02=720 barrel_03=900 hanging_industrial_lamp=640 industrial_wall_lamp=520 GreenChair_01=1300 utility_box_02=1300 utility_box_01=1100 flood_lights=1800 power_box_01=1300 vintage_radio_transceiver=2400 metal_office_desk=1300 industrial_storage_cart=1800 metal_tool_chest=1500
hand_truck=1600 korean_fire_extinguisher_01=900 drawer_cabinet=1200 old_military_compressor=5000 portable_welding_cart=3000 drill_press_01=3000 portable_generator=2800 covered_car=5500 old_tyre=900 old_gas_mask=2000 propane_tank=1000 metal_jerrycan=900 metal_jerrycan_green=900 small_lpg_tank=900
old_military_crate=1500 modular_industrial_pipes_01=450 wooden_crate_01=900 wooden_crate_02=900 classic_laptop=1100 cement_bag=600 medical_box=700 wall_clock=500 ladder_sectioned_01=900 metal_trash_can=800'''.split())}   # höchstens so viele Dreiecke je Stück


def modell(datei, teile=None, ort=(0, 0, 0), dreh=(0, 0, 0), gross=1.0, rest=1.0, name=None, tausch=None, glut=None):
    """Poly-Haven-Modell als ein Objekt. teile: Namen (ohne Vorsilbe) oder None = alle. rest: Anteil der Dreiecke, der bleibt.
    tausch: {Stoff im Modell: eigener Stoff}. glut: Stärke, mit der das Leuchtbild des Modells leuchtet (0 = Lampe aus)."""
    key = (datei, tuple(teile) if teile else None, rest, tuple(sorted(tausch.items())) if tausch else None, glut)
    if key not in _geladen or _geladen[key].name not in bpy.data.objects:
        vor = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(Q, 'modell', datei, datei + '.gltf')); neu_ = [o for o in bpy.data.objects if o not in vor]
        N = [o for o in neu_ if o.type == 'MESH' and (teile is None or any(o.name.split('.')[0].endswith(t) for t in teile))]
        for o in neu_:
            if o.type == 'MESH': o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix()
        for o in N:
            for i, m in enumerate(list(o.data.materials)):
                grund = m.name.split('.')[0]
                if tausch and grund in tausch: o.data.materials[i] = _mat[tausch[grund]]; continue
                n = grund + ('' if glut is None else '_aus' if not glut else '_an')
                if n in _mat: o.data.materials[i] = _mat[n]
                else: m.name = n; _umbau(m, datei, glut, n)
        me = _verein(N, f'{datei}_{len(_geladen)}'); vorlage = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(vorlage)
        for o in neu_: bpy.data.objects.remove(o, do_unlink=True)
        me.calc_loop_triangles(); n = len(me.loop_triangles); rest = min(rest, ZIEL.get(datei, 1e9) / n)
        if rest < 1:
            md = vorlage.modifiers.new('weniger', 'DECIMATE'); md.ratio = rest; md.use_collapse_triangulate = True; anwenden(vorlage); vorlage.data.set_sharp_from_angle(angle=math.radians(46))
        vorlage.hide_render = True; vorlage.hide_viewport = True; _geladen[key] = vorlage
    v = _geladen[key]; o = bpy.data.objects.new(name or datei, v.data); bpy.context.collection.objects.link(o)
    o.location = ort; o.rotation_euler = [math.radians(a) for a in dreh]; o.scale = (gross,) * 3 if isinstance(gross, (int, float)) else gross
    return o


def _umbau(m, datei, glut=None, name=None):
    name = name or m.name
    if name in STOFFE: return
    nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    STOFFE[name] = dict(modell=datei, kachel=1, farbe=[1, 1, 1], rau=[1, 0], metall=None, normal=1.0, glut=None, staerke=0, bilder={})
    for n in nt.nodes:
        if n.type == 'TEX_IMAGE' and n.image:
            p = bpy.path.abspath(n.image.filepath); s = os.path.basename(p).lower(); k = 'diff' if 'diff' in s else 'nor' if 'nor' in s else 'arm' if 'arm' in s or 'rough' in s else 'glut' if 'emis' in s else None
            if k and (k != 'glut' or glut): STOFFE[name]['bilder'][k] = os.path.relpath(p, Q)
    if b:
        if 'glut' in STOFFE[name]['bilder']: b.inputs['Emission Strength'].default_value = glut; STOFFE[name]['glutbild'] = glut
        else:
            for l in list(b.inputs['Emission Color'].links): nt.links.remove(l)
            b.inputs['Emission Strength'].default_value = 0
        _bake_mix(m, b.outputs[0]); _mat[name] = m


def _verein(N, name):
    """Mehrere Netze zu einem; die erste Texturlage heisst danach UV."""
    bm = bmesh.new(); mats = []
    for o in N:
        me = o.data.copy(); idx = []
        for m in me.materials:
            if m not in mats: mats.append(m)
            idx.append(mats.index(m))
        if me.uv_layers: me.uv_layers[0].name = 'UV'
        while len(me.uv_layers) > 1: me.uv_layers.remove(me.uv_layers[-1])
        for p in me.polygons: p.material_index = idx[p.material_index] if idx else 0
        me.transform(o.matrix_world); bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(40)); return me


def licht_flaeche(ort, richtung, gx, gy, watt, farbe=(1, 1, 1), name='Licht'):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size = gx; l.size_y = gy; l.energy = watt; l.color = farbe
    o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o); o.location = ort; o.rotation_euler = Vector(richtung).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o


def licht_punkt(ort, watt, farbe=(1, 1, 1), r=0.05, name='Licht'):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = watt; l.color = farbe; l.shadow_soft_size = r; o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o); o.location = ort; o.visible_camera = False; return o


def licht_kegel(ort, ziel, watt, farbe=(1, 1, 1), grad=50, weich=0.5, r=0.08, name='Licht'):
    l = bpy.data.lights.new(name, 'SPOT'); l.energy = watt; l.color = farbe; l.spot_size = math.radians(grad); l.spot_blend = weich; l.shadow_soft_size = r
    o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o); o.location = ort; o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o


def kamera(ort, ziel, brenn=20, name='Kamera'):
    c = bpy.data.cameras.new(name); c.lens = brenn; o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o); o.location = ort; o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat('-Z', 'Y').to_euler(); return o


def foto(kam, pfad, w=960, h=540, proben=48):
    s = bpy.context.scene; s.camera = kam; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.cycles.samples = proben; s.cycles.use_denoising = True
    try: s.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    s.render.image_settings.file_format = 'PNG'; s.render.filepath = pfad; t = time.time(); bpy.ops.render.render(write_still=True); print('Foto', pfad, round(time.time() - t, 1), 's', flush=True)


def dreiecke(O=None):
    return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (O or bpy.data.objects) if o.type == 'MESH' and not o.hide_render)
