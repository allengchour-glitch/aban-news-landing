"""Bergpanorama rund um die Festung: himmel.py <Ausgabe ohne Endung> [Breite] [Proben]. Schreibt .exr (Licht für die Karten) und .webp + .json (Hintergrund im Spiel).
Norden (+y) ist der Berg der Festung, im Süden liegt das Tal. Sonne: siehe SONNE, dieselbe Richtung wie in der Karte."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from werk import *
import json
from mathutils import noise
aus = sys.argv[1]; BR = int(sys.argv[2]) if len(sys.argv) > 2 else 2048; PR = int(sys.argv[3]) if len(sys.argv) > 3 else 48
SONNE = Vector((.66, .71, -.245)).normalized(); SONNENFARBE = (1, .80, .58)   # Richtung, in die das Licht fliegt: tief aus Südwesten, streift die Felswand
neu(); s = bpy.context.scene
AUGE = Vector((0, -25, 2.2)); na, nr = (1800, 560) if BR > 2048 else (1000, 340) if BR > 1024 else (720, 260)
def rausch(x, y, z, okt=6, h=1.0): return noise.hetero_terrain(Vector((x, y, z)), h, 2.03, okt, .7)
def grat(x, y, z): return noise.ridged_multi_fractal(Vector((x, y, z)), .95, 2.07, 7, .96, 2.0)
def weich(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
BX, BY = (float(v) for v in os.environ.get('KF_BERG', '7.9,-8.8').split(','))   # welcher Ausschnitt des Gebirges
V = []; n1_ = int(nr * .42); rr = [1 + 7 * i / 5 for i in range(6)] + [9 * (900 / 9) ** (i / n1_) for i in range(n1_)] + [900 * (13500 / 900) ** (i / (nr - 7 - n1_)) for i in range(nr - 6 - n1_)]; so = math.atan2(-SONNE.y, -SONNE.x)   # dicht, wo die Berge stehen
for r in rr:
    for j in range(na):
        a = 2 * math.pi * j / na; x, y = math.cos(a) * r, math.sin(a) * r; nord = math.sin(a); X, Y = x / 1000, y / 1000
        tal = -(5 * weich(8.2, 11, r) + 34 * weich(10, 46, r) + 480 * weich(40, 1250, r)) * weich(.55, -.05, nord)                                           # das Tal fällt nach Süden ab
        berg = weich(1000, 3300, r) * (330 + 1500 * max(0, grat(X * .27 + BX, Y * .27 + BY, 1.3) - .50)) * (1 - .10 * weich(6000, 13000, r))
        d = abs((a - so + math.pi) % (2 * math.pi) - math.pi); berg *= 1 - .58 * weich(.60, .10, d)           # Lücke für die Sonne
        haus = weich(.16, .70, nord) * weich(130, 820, r) * (230 + 1150 * max(0, grat(X * .78 + 4.2, Y * .78 + 1.7, 1.3) - .46) + 60 * (grat(X * 6.1, Y * 6.1, 9.0) - .5)) if nord > .16 else 0   # eigener Berg: steht ein Stück hinter der Wand, gleiche Art wie die anderen
        fein = (rausch(X * 2.6, Y * 2.6, 2.0) - .8) * 85 * weich(60, 1500, r) + (rausch(X * 19, Y * 19, 5.0) - .8) * 9 * weich(36, 200, r)
        V.append((x + AUGE.x, y + AUGE.y, -3.0 + tal + berg + haus + fein ))
F = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nr - 1) for j in range(na)]
me = bpy.data.meshes.new('land'); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('land', me); bpy.context.collection.objects.link(o)
m = bpy.data.materials.new('land'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); ziel = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
def kn(t, **k): n = N.new('ShaderNode' + t); [setattr(n, q, v) for q, v in k.items()]; return n
geo = kn('NewGeometry'); sep = kn('SeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0]); hoe = kn('SeparateXYZ'); L.new(geo.outputs['Position'], hoe.inputs[0])
def rn(sk, det=8, rau=.62): n = kn('TexNoise'); n.inputs['Scale'].default_value = sk; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rau; L.new(geo.outputs['Position'], n.inputs['Vector']); return n.outputs[0]
def r(op, a, b_, c=None):
    n = kn('Math', operation=op)
    for i, q in enumerate((a, b_, c)):
        if q is None: continue
        if isinstance(q, (int, float)): n.inputs[i].default_value = q
        else: L.new(q, n.inputs[i])
    return n.outputs[0]
def stufe(x, a, b_): n = kn('MapRange', interpolation_type='SMOOTHSTEP'); L.new(x, n.inputs[0]); n.inputs[1].default_value = a; n.inputs[2].default_value = b_; return n.outputs[0]
def misch(f, a, b_):
    n = kn('Mix', data_type='RGBA'); L.new(f, n.inputs[0])
    for i, q in ((6, a), (7, b_)):
        if isinstance(q, tuple): n.inputs[i].default_value = (*q, 1)
        else: L.new(q, n.inputs[i])
    return n.outputs[2]
def scan(name, m, art='diff'):   # Felsfoto, von drei Seiten aufgelegt; m = Meter je Kachel
    t = kn('TexImage', projection='BOX', projection_blend=.35); t.image = bpy.data.images.load(os.path.join(Q, 'tex', name, art + '.jpg'), check_existing=True); t.image.colorspace_settings.name = 'sRGB' if art == 'diff' else 'Non-Color'
    v = kn('VectorMath', operation='SCALE'); L.new(geo.outputs['Position'], v.inputs[0]); v.inputs['Scale'].default_value = 1 / m; L.new(v.outputs[0], t.inputs[0]); return t.outputs[0]
n1, n2, n3, n4 = rn(.011), rn(.0021), rn(.06, 6), rn(.085, 10, .7); ab = kn('CameraData').outputs['View Distance']; w1 = stufe(ab, 90, 420); w2 = stufe(ab, 1100, 3600); F_ = 'marble_cliff_05'
# Fels in drei Massstäben: nah 17 m, mittel 110 m, fern 640 m je Kachel. Das Relief des Scans macht Kanten, auf denen Schnee liegt.
bild = misch(w2, misch(w1, scan(F_, 17), scan(F_, 110)), scan(F_, 640)); fleck = misch(stufe(r('ADD', r('MULTIPLY', n1, .6), r('MULTIPLY', n4, .4)), .36, .64), (.20, .22, .26), (.43, .45, .49))
grau = kn('HueSaturation'); grau.inputs['Saturation'].default_value = .38; L.new(bild, grau.inputs['Color']); fm = kn('Mix', data_type='RGBA', blend_type='MULTIPLY'); fm.inputs[0].default_value = 1; L.new(grau.outputs[0], fm.inputs[6]); L.new(fleck, fm.inputs[7]); fels = fm.outputs[2]
h1 = r('MULTIPLY', r('MULTIPLY', scan(F_, 17, 'disp'), 1.3), r('SUBTRACT', 1, w1)); h2 = r('MULTIPLY', r('MULTIPLY', scan(F_, 110, 'disp'), 8.0), r('MULTIPLY', w1, r('SUBTRACT', 1, w2))); h3 = r('MULTIPLY', r('MULTIPLY', scan(F_, 640, 'disp'), 44.0), w2)
bump = kn('Bump'); bump.inputs['Strength'].default_value = .9; bump.inputs['Distance'].default_value = 1.0; L.new(r('ADD', r('ADD', h1, h2), r('ADD', h3, r('MULTIPLY', rn(.035, 10, .68), 2.2))), bump.inputs['Height'])
bz = kn('SeparateXYZ'); L.new(bump.outputs[0], bz.inputs[0]); steil = r('ADD', r('ADD', r('MULTIPLY', sep.outputs[2], .50), r('MULTIPLY', bz.outputs[2], .50)), r('ADD', r('MULTIPLY', r('SUBTRACT', n1, .5), .30), r('MULTIPLY', r('SUBTRACT', n4, .5), .25))); schnee = stufe(steil, .60, .70)
wald = r('MULTIPLY', r('MULTIPLY', stufe(r('ADD', hoe.outputs[2], r('MULTIPLY', r('SUBTRACT', n2, .5), 520)), 330, 120), stufe(n2, .44, .54)), stufe(n3, .30, .62))
farbe = misch(wald, misch(schnee, fels, (.80, .84, .90)), (.020, .030, .030)); L.new(farbe, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85
sb = kn('Bump'); sb.inputs['Strength'].default_value = .5; sb.inputs['Distance'].default_value = 1.0; L.new(rn(.02, 8, .55), sb.inputs['Height']); nm = kn('Mix', data_type='VECTOR'); L.new(schnee, nm.inputs[0]); L.new(bump.outputs[0], nm.inputs[4]); L.new(sb.outputs[0], nm.inputs[5]); L.new(nm.outputs[1], b.inputs['Normal'])
kd = kn('CameraData'); dunst = r('SUBTRACT', 1, r('POWER', 2.718, r('DIVIDE', kd.outputs['View Distance'], -15000.0))); em = kn('Emission'); em.inputs[0].default_value = (.34, .47, .70, 1); em.inputs[1].default_value = .62; mx = kn('MixShader'); L.new(dunst, mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], ziel.inputs['Surface']); o.data.materials.append(m)
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; wt = w.node_tree; e = wt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(Q, 'hdri', 'kloppenheim_06_puresky.hdr')); mp = wt.nodes.new('ShaderNodeMapping'); tc = wt.nodes.new('ShaderNodeTexCoord'); wt.links.new(tc.outputs['Generated'], mp.inputs[0]); wt.links.new(mp.outputs[0], e.inputs[0]); bg = next(n for n in wt.nodes if n.type == 'BACKGROUND'); wt.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = float(os.environ.get('KF_HIMMEL', .72)); mp.inputs['Rotation'].default_value = (0, 0, math.radians(float(os.environ.get('KF_DREH', 94.7))))
l = bpy.data.lights.new('sonne', 'SUN'); l.energy = 9.5; l.color = SONNENFARBE; l.angle = math.radians(1.2); q = bpy.data.objects.new('sonne', l); bpy.context.collection.objects.link(q); q.rotation_euler = SONNE.to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.cameras.new('p'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; c.clip_end = 60000; k = bpy.data.objects.new('p', c); bpy.context.collection.objects.link(k); k.location = AUGE; k.rotation_euler = (math.pi / 2, 0, 0); s.camera = k
s.render.resolution_x = BR; s.render.resolution_y = BR // 2; s.render.resolution_percentage = 100; s.cycles.samples = PR; s.cycles.use_denoising = True; s.view_settings.view_transform = 'Raw'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; s.render.filepath = aus + '.exr'; t = time.time(); bpy.ops.render.render(write_still=True); print('Panorama', BR, round(time.time() - t, 1), 's', flush=True)
i = bpy.data.images.load(aus + '.exr'); i.colorspace_settings.name = 'Non-Color'; A = np.empty(len(i.pixels), np.float32); i.pixels.foreach_get(A); A = A.reshape(BR // 2, BR, 4)[::-1, :, :3]
from PIL import Image
mxw = 12.0; Image.fromarray(np.round(np.sqrt(np.clip(A / mxw, 0, 1)) * 255).astype(np.uint8)).save(aus + '.webp', quality=86, method=6); json.dump(dict(bild=os.path.basename(aus) + '.webp', mx=mxw), open(aus + '.json', 'w')); print('Mittel', A.mean((0, 1)), 'webp', os.path.getsize(aus + '.webp') // 1000, 'kB')
Hm = A[:BR // 4].sum(-1); sp = np.convolve(np.concatenate([Hm.mean(0)] * 3), np.ones(BR // 24) / (BR // 24), 'same')[BR:2 * BR]; print('hellste Richtung im Himmel: u', round(float(sp.argmax()) / BR, 3), 'Sonne soll', round((math.atan2(-SONNE.x, -SONNE.y) / (2 * math.pi) + .5) % 1, 3))
def sicht(az, hoehe, br=800, ho=450, fov=78):
    f = br / 2 / math.tan(math.radians(fov / 2)); X, Y = np.meshgrid(np.arange(br) - br / 2 + .5, ho / 2 - np.arange(ho) - .5); a, h = math.radians(az), math.radians(hoehe); vor = np.array([math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h)]); re = np.array([math.cos(a), -math.sin(a), 0]); ob = np.cross(re, vor)
    D = vor * f + re * X[..., None] + ob * Y[..., None]; D /= np.linalg.norm(D, axis=-1, keepdims=True); u = ((np.arctan2(D[..., 0], D[..., 1]) / (2 * math.pi) + .5) * BR).astype(int) % BR; v = np.clip(((.5 - np.arcsin(D[..., 2]) / math.pi) * (BR // 2)).astype(int), 0, BR // 2 - 1); return A[v, u]
x = np.concatenate([np.concatenate([sicht(180, 8), sicht(225, 8)], 1), np.concatenate([sicht(130, 8), sicht(180, -22)], 1)], 0) * .75; x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14); Image.fromarray((np.clip(x, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(aus + '_schau.jpg', quality=88)
