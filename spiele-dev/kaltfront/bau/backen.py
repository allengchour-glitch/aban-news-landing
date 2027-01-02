"""Licht ausrechnen: Lichtkarte für Wände, Licht je Ecke für Dinge, Lichtraum für alles Bewegte, Spiegelbilder je Ort. Danach packen."""
from werk import *
import werk, struct, gzip


def _waehlen(O):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in O: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = O[0]


def verbinden(O, name):
    """Macht aus vielen Objekten (auch Kopien) ein Netz in Weltkoordinaten und nimmt sie aus der Szene."""
    bm = bmesh.new(); mats = []
    for o in O:
        me = o.data.copy(); me.transform(o.matrix_world); idx = []
        if o.matrix_world.determinant() < 0: me.flip_normals()
        for m in me.materials:
            if m not in mats: mats.append(m)
            idx.append(mats.index(m))
        a = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', a); me.polygons.foreach_set('material_index', np.array(idx, np.int32)[a])
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for o in O: bpy.data.objects.remove(o, do_unlink=True)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); md = o.modifiers.new('n', 'WEIGHTED_NORMAL'); md.keep_sharp = True; dt = o.modifiers.new('d', 'TRIANGULATE'); dt.keep_custom_normals = True; anwenden(o); return o


def lichtuv(o, rand=0.0016, winkel=66):
    me = o.data; l = me.uv_layers.new(name='licht'); me.uv_layers.active = l; _waehlen([o]); t = time.time()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(winkel), island_margin=rand, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=rand, shape_method='CONVEX')
    bpy.ops.object.mode_set(mode='OBJECT'); print('Licht-UV', round(time.time() - t, 1), 's', flush=True)


def _ziel(O, img):
    mats = {m for o in O for m in o.data.materials}
    for m in mats:
        nt = m.node_tree; n = nt.nodes.get('Backziel') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'Backziel'; n.image = img; n.select = True; nt.nodes.active = n


def _pixel(img):
    a = np.empty(len(img.pixels), np.float32); img.pixels.foreach_get(a); return a.reshape(img.size[1], img.size[0], 4)


def karte(o, gr=1024, proben=96, name='lichtkarte', rand=6):
    """Lichtkarte (linear, Himmelslicht und Abprall) auf die UV-Lage licht."""
    s = bpy.context.scene; img = bpy.data.images.new(name, gr, gr, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Linear Rec.709' if 'Linear Rec.709' in [e.name for e in img.colorspace_settings.bl_rna.properties['name'].enum_items] else 'Non-Color'
    o.data.uv_layers.active = o.data.uv_layers['licht']; _ziel([o], img); _waehlen([o]); backmodus(True)
    b = s.render.bake; b.use_pass_direct = True; b.use_pass_indirect = True; b.use_pass_color = False; b.margin = rand; b.margin_type = 'EXTEND'; b.target = 'IMAGE_TEXTURES'; b.use_clear = True
    s.cycles.samples = proben; s.cycles.use_denoising = False; t = time.time(); bpy.ops.object.bake(type='DIFFUSE'); backmodus(False); a = _pixel(img)[..., :3].copy(); print(name, gr, proben, 'Proben', round(time.time() - t, 1), 's', 'Mittel', a[a.sum(-1) > 0].mean().round(3), flush=True); return a


def entrauschen(a, name='e'):
    """OpenImageDenoise über den Blender-Kompositor."""
    h, w, _ = a.shape; s = bpy.context.scene; img = bpy.data.images.new('roh_' + name, w, h, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1), np.float32)], -1).ravel()); img.update(); p = f'/tmp/_ent_{os.getpid()}_{name}.exr'; img.filepath_raw = p; img.file_format = 'OPEN_EXR'; img.save()
    sz = bpy.data.scenes.new('ent'); sz.render.engine = 'CYCLES'; sz.cycles.samples = 1; sz.render.compositor_device = 'CPU'; sz.render.resolution_x = w; sz.render.resolution_y = h; sz.render.resolution_percentage = 100; sz.view_settings.view_transform = 'Raw'
    ng = bpy.data.node_groups.new('entrauschen', 'CompositorNodeTree'); sz.compositing_node_group = ng; ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    i = ng.nodes.new('CompositorNodeImage'); i.image = bpy.data.images.load(p); i.image.colorspace_settings.name = 'Non-Color'; d = ng.nodes.new('CompositorNodeDenoise'); aus = ng.nodes.new('NodeGroupOutput')
    ng.links.new(i.outputs[0], d.inputs[0]); ng.links.new(d.outputs[0], aus.inputs[0]); cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); sz.collection.objects.link(cam); sz.camera = cam
    sz.render.use_compositing = True; sz.render.image_settings.file_format = 'OPEN_EXR'; sz.render.image_settings.color_depth = '32'; q = p[:-4] + '_aus.exr'; sz.render.filepath = q
    bpy.ops.render.render(write_still=True, scene='ent'); r = bpy.data.images.load(q); r.colorspace_settings.name = 'Non-Color'; b = _pixel(r)[..., :3].copy()
    for x in (img, i.image, r): bpy.data.images.remove(x)
    bpy.data.scenes.remove(sz); bpy.data.node_groups.remove(ng); os.remove(p); os.remove(q); return b


def ecken(o, proben=128, hinein=.12, vor=.006):
    """Licht je Ecke (für Dinge), linear. Gemessen wird an einem Messnetz: jede Ecke ein Stück zur Flächenmitte gerückt und knapp vor der Fläche.
    Sonst sitzen die wenigen Ecken einer Kiste alle in dunklen Ritzen und die ganze Seite wird schwarz."""
    s = bpy.context.scene; me = o.data; nl = len(me.loops); np_ = len(me.polygons); g = lambda q, n, k, z, d=np.float32: (lambda a: (q.foreach_get(n, a), a.reshape(-1, k) if k > 1 else a)[1])(np.empty(z * k, d))
    co = g(me.vertices, 'co', 3, len(me.vertices)); vi = g(me.loops, 'vertex_index', 1, nl, np.int32); cn = g(me.corner_normals, 'vector', 3, nl); ls = g(me.polygons, 'loop_start', 1, np_, np.int32); lt = g(me.polygons, 'loop_total', 1, np_, np.int32); pn = g(me.polygons, 'normal', 3, np_); pc = g(me.polygons, 'center', 3, np_)
    pol = np.empty(nl, np.int32); pol[np.concatenate([np.arange(a, a + b) for a, b in zip(ls, lt)]) if (ls != np.arange(np_) * 3).any() else np.arange(nl)] = np.repeat(np.arange(np_), lt)
    p = co[vi]; d = pc[pol] - p; l = np.linalg.norm(d, axis=1, keepdims=True); q = p + d * np.minimum(.34, hinein / np.maximum(l, 1e-6)) + pn[pol] * vor
    m = bpy.data.meshes.new('messdinge'); m.vertices.add(nl); m.vertices.foreach_set('co', q.astype(np.float32).ravel()); m.loops.add(nl); m.loops.foreach_set('vertex_index', np.arange(nl, dtype=np.int32)); m.polygons.add(np_); m.polygons.foreach_set('loop_start', ls); m.update(calc_edges=True); m.normals_split_custom_set(cn.tolist())
    mw = bpy.data.materials.new('messweiss'); mw.use_nodes = True; nt = mw.node_tree
    for k in list(nt.nodes):
        if k.type != 'OUTPUT_MATERIAL': nt.nodes.remove(k)
    w = nt.nodes.new('ShaderNodeBsdfDiffuse'); w.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(w.outputs[0], nt.nodes[0].inputs['Surface']); m.materials.append(mw)
    x = bpy.data.objects.new('messdinge', m); x.matrix_world = o.matrix_world; bpy.context.collection.objects.link(x)
    for k in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow', 'visible_volume_scatter'): setattr(x, k, False)
    c = m.color_attributes.new('Licht', 'FLOAT_COLOR', 'CORNER'); m.color_attributes.active_color = c; _waehlen([x])
    b = s.render.bake; b.use_pass_direct = True; b.use_pass_indirect = True; b.use_pass_color = False; b.target = 'VERTEX_COLORS'; s.cycles.samples = proben; s.cycles.use_denoising = False; t = time.time(); bpy.ops.object.bake(type='DIFFUSE')
    c = m.color_attributes['Licht']; a = np.empty(nl * 4, np.float32); c.data.foreach_get('color', a); a = a.reshape(-1, 4)[:, :3].copy(); bpy.data.objects.remove(x, do_unlink=True); print('Ecken', len(a), round(time.time() - t, 1), 's', 'Mittel', a.mean().round(3), flush=True); return a


def lichtraum(a, b, weite=1.0, proben=768):
    """Licht von sechs Seiten an jedem Gitterpunkt (für Bewegtes und für die Richtung auf Wänden). Liefert [z,y,x,6,3]."""
    s = bpy.context.scene; a = Vector(a); b = Vector(b); N = [max(2, round((b[i] - a[i]) / weite) + 1) for i in range(3)]; P = np.array([(a.x + (b.x - a.x) * i / (N[0] - 1), a.y + (b.y - a.y) * j / (N[1] - 1), a.z + (b.z - a.z) * k / (N[2] - 1)) for k in range(N[2]) for j in range(N[1]) for i in range(N[0])])
    R = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]; n = len(P) * 6; w = math.ceil(math.sqrt(n)); h = math.ceil(n / w); V = []; F = []; U = []; e = .004
    for i, p in enumerate(P):
        for k, r in enumerate(R):
            r = Vector(r); u = r.orthogonal().normalized(); v = r.cross(u); q = Vector(p) + r * .006; x, y = (i * 6 + k) % w, (i * 6 + k) // w; F.append((len(V), len(V) + 1, len(V) + 2)); V += [q - u * e - v * e, q + u * e - v * e, q + v * e]
            U += [((x - .5) / w, (y - .2) / h), ((x + 1.5) / w, (y - .2) / h), ((x + .5) / w, (y + 1.9) / h)]
    # Jedes Dreieck deckt genau die Mitte seines Bildpunkts; Ueberlappung in der Karte stoert nicht, weil nur Mittelpunkte zaehlen
    U = [((x + dx) / w, (y + dy) / h) for i in range(n) for x, y in [(i % w, i // w)] for dx, dy in ((.1, .1), (.9, .1), (.5, .95))]
    me = bpy.data.meshes.new('mess'); me.from_pydata(V, [], F); uv = me.uv_layers.new(name='licht'); uv.data.foreach_set('uv', [c for u in U for c in u]); m = bpy.data.materials.new('mess'); m.use_nodes = True; nt = m.node_tree
    for k in list(nt.nodes):
        if k.type != 'OUTPUT_MATERIAL': nt.nodes.remove(k)
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(d.outputs[0], nt.nodes[0].inputs['Surface']); me.materials.append(m)
    o = bpy.data.objects.new('mess', me); bpy.context.collection.objects.link(o)
    for k in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow', 'visible_volume_scatter'): setattr(o, k, False)
    img = bpy.data.images.new('raum', w, h, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; _ziel([o], img); _waehlen([o]); bb = s.render.bake; bb.use_pass_direct = True; bb.use_pass_indirect = True; bb.use_pass_color = False; bb.target = 'IMAGE_TEXTURES'; bb.margin = 0; bb.use_clear = True
    s.cycles.samples = proben; s.cycles.use_denoising = False; t = time.time(); bpy.ops.object.bake(type='DIFFUSE'); A = _pixel(img)[..., :3].reshape(-1, 3)[:n].reshape(N[2], N[1], N[0], 6, 3).copy(); bpy.data.objects.remove(o, do_unlink=True)
    # Punkte im Fels: von dort treffen Strahlen die Rueckseiten. Solche Punkte bekommen das Licht ihrer Nachbarn.
    dg = bpy.context.evaluated_depsgraph_get(); dirs = [Vector((math.cos(i * 2.4) * math.sqrt(1 - z * z), math.sin(i * 2.4) * math.sqrt(1 - z * z), z)) for i in range(14) for z in [1 - 2 * (i + .5) / 14]]; innen = np.zeros(len(P), bool)
    for i, p in enumerate(P):
        hi = 0; rueck = 0
        for r in dirs:
            ok, ort, no, *_ = s.ray_cast(dg, Vector(p), r)
            if ok: hi += 1; rueck += no.dot(r) > 0
        innen[i] = hi == 0 or rueck > hi * .3
    innen = innen.reshape(N[2], N[1], N[0]); frei = ~innen; g0 = innen.copy()
    for _ in range(12):
        if frei.all(): break
        S = np.zeros_like(A); C = np.zeros(frei.shape)
        for ax in range(3):
            for d in (1, -1):
                f = np.roll(frei, d, ax); sl = [slice(None)] * 3; sl[ax] = 0 if d == 1 else -1; f[tuple(sl)] = False; S += np.where(f[..., None, None], np.roll(A, d, ax), 0); C += f
        neu_ = innen & (C > 0); A[neu_] = S[neu_] / C[neu_][:, None, None]; frei |= neu_; innen &= ~neu_
    print('Lichtraum', N, 'im Fels', int(g0.sum()), 'von', g0.size, round(time.time() - t, 1), 's', flush=True); return A, [list(a), list(b)], N


def spiegel(ort, gr=128, proben=128, name='s'):
    """Rundumbild (HDR) an einem Ort, daraus sechs Würfelseiten in den Achsen des Spiels (Y nach oben)."""
    s = bpy.context.scene; c = bpy.data.cameras.new('pano'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; o = bpy.data.objects.new('pano', c); bpy.context.collection.objects.link(o); o.location = ort; o.rotation_euler = (math.pi / 2, 0, 0); c.clip_start = .02
    s.camera = o; s.render.resolution_x = gr * 4; s.render.resolution_y = gr * 2; s.render.resolution_percentage = 100; s.cycles.samples = proben; s.cycles.use_denoising = True; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'
    p = f'/tmp/_sp_{os.getpid()}.exr'; s.render.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); i = bpy.data.images.load(p); i.colorspace_settings.name = 'Non-Color'; E = _pixel(i)[..., :3].copy(); bpy.data.images.remove(i); os.remove(p); bpy.data.objects.remove(o, do_unlink=True); s.render.image_settings.file_format = 'PNG'
    print('Spiegel', name, [round(x, 1) for x in ort], round(time.time() - t, 1), 's', flush=True); return E


def wuerfel(E, gr):
    """Rundumbild -> 6 Seiten in GL-Reihenfolge (+x -x +y -y +z -z), Achsen des Spiels: x = Blender x, y = Blender z, z = -Blender y."""
    h, w, _ = E.shape; k = (np.arange(gr) + .5) / gr * 2 - 1; S, T = np.meshgrid(k, k); o = np.ones_like(S); D = [(o, -T, -S), (-o, -T, S), (S, o, T), (S, -o, -T), (S, -T, o), (-S, -T, -o)]; aus = []
    for x, y, z in D:
        bx, by, bz = x, -z, y; n = np.sqrt(bx * bx + by * by + bz * bz); bx, by, bz = bx / n, by / n, bz / n
        lon = np.arctan2(bx, by); lat = np.arcsin(np.clip(bz, -1, 1)); u = (lon / (2 * math.pi) + .5) * w - .5; v = (lat / math.pi + .5) * h - .5
        u0 = np.floor(u).astype(int); v0 = np.floor(v).astype(int); fu = (u - u0)[..., None]; fv = (v - v0)[..., None]; g = lambda a, b: E[np.clip(b, 0, h - 1), a % w]
        aus.append((g(u0, v0) * (1 - fu) + g(u0 + 1, v0) * fu) * (1 - fv) + (g(u0, v0 + 1) * (1 - fu) + g(u0 + 1, v0 + 1) * fu) * fv)
    return np.stack(aus).astype(np.float32)


def rau(C, r, proben=160):
    """Würfelbild für eine Rauheit vorfiltern (GGX, N = V = R). Liefert die halbe Kantenlänge."""
    gr = C.shape[1] // 2; al = max(r * r, 1e-3); k = (np.arange(gr) + .5) / gr * 2 - 1; S, T = np.meshgrid(k, k); o = np.ones_like(S); D = [(o, -T, -S), (-o, -T, S), (S, o, T), (S, -o, -T), (S, -T, o), (-S, -T, -o)]; aus = np.zeros((6, gr, gr, 3), np.float32)
    i = np.arange(proben); xi = np.stack([(i + .5) / proben, (i * .6180339887) % 1], -1); ph = 2 * math.pi * xi[:, 1]; ct = np.sqrt((1 - xi[:, 0]) / (1 + (al * al - 1) * xi[:, 0])); st = np.sqrt(1 - ct * ct); Hn = np.stack([st * np.cos(ph), st * np.sin(ph), ct], -1); Ln = np.stack([2 * Hn[:, 2] * Hn[:, 0], 2 * Hn[:, 2] * Hn[:, 1], 2 * Hn[:, 2] ** 2 - 1], -1); g = Ln[:, 2] > 0; Ln = Ln[g]
    # kleinere Stufe abtasten, damit wenige Proben reichen
    M = C
    while M.shape[1] > max(8, gr * (1 if r < .3 else .5)): M = M.reshape(6, M.shape[1] // 2, 2, M.shape[1] // 2, 2, 3).mean((2, 4))
    for f, d in enumerate(D):
        n = np.stack(d, -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); up = np.where(np.abs(n[..., 1:2]) < .99, np.array([0, 1, 0.]), np.array([1, 0, 0.])); t = np.cross(up, n); t /= np.linalg.norm(t, axis=-1, keepdims=True); b = np.cross(n, t)
        L = t[..., None, :] * Ln[:, 0:1] + b[..., None, :] * Ln[:, 1:2] + n[..., None, :] * Ln[:, 2:3]; w = Ln[:, 2]; aus[f] = (wuerfelprobe(M, L) * w[:, None]).sum(-2) / w.sum()
    return aus


def wuerfelprobe(M, L):
    x, y, z = L[..., 0], L[..., 1], L[..., 2]; ax, ay, az = abs(x), abs(y), abs(z); g = M.shape[1]; f = np.where((ax >= ay) & (ax >= az), np.where(x > 0, 0, 1), np.where(ay >= az, np.where(y > 0, 2, 3), np.where(z > 0, 4, 5))); ma = np.maximum(np.maximum(ax, ay), az)
    s = np.choose(f, [-z, z, x, x, x, -x]) / ma; t = np.choose(f, [-y, -y, z, -z, -y, -y]) / ma; u = np.clip(((s + 1) * .5 * g).astype(int), 0, g - 1); v = np.clip(((t + 1) * .5 * g).astype(int), 0, g - 1); return M[f, v, u]


# ---------- Packen ----------

def netzdaten(o, lage2=True, farbe=None, zone=None):
    """Zerlegt ein Objekt in Dreiecke je Stoff mit zusammengefassten Ecken. Achsen des Spiels: (x, z, -y)."""
    me = o.data; me.calc_loop_triangles(); uvl = me.uv_layers['UV']; me.uv_layers.active = uvl
    try: me.calc_tangents(uvmap='UV'); hat = True
    except Exception as e: print('ohne Tangenten', e); hat = False
    nl = len(me.loops); g = lambda q, n, k, d=np.float32: (lambda a: (q.foreach_get(n, a), a.reshape(-1, k))[1])(np.empty(nl * k if q is me.loops or len(q) == nl else len(q) * k, d))
    vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]; no = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3)
    ta = np.zeros((nl, 4), np.float32); ta[:, 0] = 1
    if hat: t = np.empty(nl * 3, np.float32); me.loops.foreach_get('tangent', t); ta[:, :3] = t.reshape(-1, 3); q = np.empty(nl, np.float32); me.loops.foreach_get('bitangent_sign', q); ta[:, 3] = q
    uv = np.empty(nl * 2, np.float32); uvl.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); u2 = np.zeros((nl, 2), np.float32)
    if lage2: me.uv_layers['licht'].data.foreach_get('uv', (b := np.empty(nl * 2, np.float32))); u2 = b.reshape(-1, 2)
    dr = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], -1); co, no = dr(co), dr(no); ta[:, :3] = dr(ta[:, :3]); nt = len(me.loop_triangles); tl = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(-1, 3); mi = np.empty(nt, np.int32); me.loop_triangles.foreach_get('material_index', mi); aus = []
    f = farbe if farbe is not None else np.zeros((nl, 0), np.float32); pi = np.empty(nt, np.int32); me.loop_triangles.foreach_get('polygon_index', pi); pm = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('center', pm); mitte = dr(pm.reshape(-1, 3))[pi]; nn = np.cross(co[tl[:, 1]] - co[tl[:, 0]], co[tl[:, 2]] - co[tl[:, 0]]); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); zo = zone(mitte, nn) if zone else np.zeros(nt, int)
    for m, z in [(m, z) for m in range(len(me.materials)) for z in np.unique(zo)]:
        mat = me.materials[m]; T = tl[(mi == m) & (zo == z)]
        if not len(T): continue
        l = T.ravel(); key = np.concatenate([np.round(co[l] * 2048), np.round(no[l] * 100), np.round(uv[l] * 4096), np.round(u2[l] * 16384), np.round(ta[l] * 30)], 1).astype(np.int32)
        _, erst, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); e = l[erst]; inv = inv.reshape(-1); za = np.bincount(inv, minlength=len(e))[:, None]; ff = np.stack([np.bincount(inv, f[l][:, c], len(e)) for c in range(f.shape[1])], 1).astype(np.float32) / za if f.shape[1] else f[e]   # Licht gleicher Ecken mitteln
        aus.append(dict(stoff=mat.name, zone=int(z), co=co[e], no=no[e], ta=ta[e], uv=uv[e], u2=u2[e], f=ff, i=inv.reshape(-1).astype(np.uint32)))
    return aus


from packer import Packung, rgbm


def e5(a):
    """Linear -> RGB9_E5 (32 bit, von WebGL2 direkt lesbar und filterbar)."""
    a = np.clip(a, 0, 65408.0).astype(np.float64); mx = a.max(-1); ex = np.maximum(-16, np.floor(np.log2(np.maximum(mx, 1e-9)))) + 1 + 15; d = 2.0 ** (ex - 15 - 9); mm = np.floor(mx / d + .5); ex = np.where(mm == 512, ex + 1, ex); d = 2.0 ** (ex - 24); q = np.clip(np.floor(a / d[..., None] + .5), 0, 511).astype(np.uint32); return q[..., 0] | q[..., 1] << 9 | q[..., 2] << 18 | ex.astype(np.uint32) << 27
