"""Schutzanzug: Der Stoff wird auf dem Körper simuliert (etwas zu weit geschnitten, an Bund, Ärmeln und Stiefeln gehalten), daraus entstehen echte Falten.
Aufruf: python anzug.py stoff <Ziel.npz>"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector
import mensch


def huelle(V, F, G, gruppe='helper-tights'):
    i = sorted({a for q in G[gruppe] for a in F[q]}); r = {a: b for b, a in enumerate(i)}; return V[i], [[r[a] for a in F[q]] for q in G[gruppe]], i


def netz(name, V, F):
    me = bpy.data.meshes.new(name); me.from_pydata([list(v) for v in V], [], F); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def simulieren(ziel, bilder=40, weit=.085, stufen=2, steif=9.0, saat=1):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; V, F, U, FU, G = mensch.koerper(); K, W = mensch.skelett(V, F, G); HV, HF, idx = huelle(V, F, G)
    koerper = netz('koerper', HV, HF); c = koerper.modifiers.new('c', 'COLLISION'); koerper.collision.thickness_outer = .004; koerper.collision.cloth_friction = 12; koerper.collision.damping = .6
    st = netz('stoff', HV, HF); me = st.data; z = HV[:, 2]; hand = np.array([max(0, 1) for _ in HV])
    # Abstand: Rumpf 2,2 cm, Arme und Beine 1,8 cm, an den Bündchen eng
    hr = K['hand_r'][0]; hl = K['hand_l'][0]; fr = K['foot_r'][0]; h = np.minimum(np.linalg.norm(HV - hr, axis=1), np.linalg.norm(HV - hl, axis=1)); hals = np.clip((K['neck_01'][0][2] + .035 - z) / .05, 0, 1); fuss = np.clip((z - .15) / .07, 0, 1); arm = np.clip((h - .035) / .06, 0, 1); eng = np.minimum(np.minimum(hals, fuss), arm)
    gurt = np.exp(-((z - 1.055) / .03) ** 2) * (np.abs(HV[:, 0]) < .26); eng = eng * (1 - gurt * .85); n = np.empty(len(HV) * 3); me.vertices.foreach_get('normal', n); n = n.reshape(-1, 3); r = np.random.default_rng(saat)
    me.vertices.foreach_set('co', (HV + n * (.006 + .024 * eng)[:, None]).ravel()); halt = st.vertex_groups.new(name='halt')
    for i, e in enumerate(eng):
        if e < .55: halt.add([i], float(1 - e / .55), 'REPLACE')
    bpy.context.view_layer.objects.active = st; st.select_set(True); m = st.modifiers.new('fein', 'SUBSURF'); m.levels = m.render_levels = stufen; bpy.ops.object.modifier_apply(modifier='fein')
    co = np.empty(len(st.data.vertices) * 3); st.data.vertices.foreach_get('co', co); co += r.normal(0, .0003, co.shape); st.data.vertices.foreach_set('co', co)
    cl = st.modifiers.new('tuch', 'CLOTH'); q = cl.settings; q.quality = 7; q.mass = .32; q.tension_stiffness = q.compression_stiffness = 18; q.shear_stiffness = 8; q.bending_model = 'ANGULAR'; q.bending_stiffness = steif; q.bending_damping = .5; q.air_damping = 2; q.vertex_group_mass = 'halt'; q.pin_stiffness = 1; q.shrink_min = -weit; q.shrink_max = -weit
    k = cl.collision_settings; k.collision_quality = 3; k.distance_min = .003; k.use_self_collision = True; k.self_distance_min = .003; k.self_friction = 8; s.frame_start = 1; s.frame_end = bilder; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = bilder; t = time.time()
    for f in range(1, bilder + 1): s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(st.evaluated_get(dg), depsgraph=dg); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); fl = np.array([list(p.vertices) for p in me.polygons]); print('Stoff', len(me.vertices), 'Ecken', round(time.time() - t, 1), 's', flush=True); np.savez_compressed(ziel, v=co.reshape(-1, 3).astype(np.float32), f=fl.astype(np.int32)); return co.reshape(-1, 3), fl


def aermel(ziel, bilder=40, weit=.07, stufen=3, kurz=.24, steif=12.0, saat=2):
    """Nur der rechte Ärmel, feiner: Oberarm bis Handgelenk, beim Simulieren zum Handgelenk hin zusammengeschoben."""
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; V, F, U, FU, G = mensch.koerper(); K, W = mensch.skelett(V, F, G); HV, HF, idx = huelle(V, F, G); el = K['lowerarm_r'][0]; ha = K['hand_r'][0]; sc = K['upperarm_r'][0]; r = {a: b for b, a in enumerate(idx)}
    w = np.zeros(len(V))
    for n in ('lowerarm_r', 'upperarm_r'): i, x = W[n]; w[i] += x
    w = w[idx]; d2 = (HV - el) @ ((sc - el) / np.linalg.norm(sc - el)); drin = (w > .6) & (d2 < .21); FL = [f for f in HF if all(drin[a] for a in f)]; j = sorted({a for f in FL for a in f}); q = {a: b for b, a in enumerate(j)}; AV = HV[j]; AF = [[q[a] for a in f] for f in FL]
    k = netz('arm', AV, AF); k.modifiers.new('c', 'COLLISION'); k.collision.thickness_outer = .003; k.collision.cloth_friction = 14
    u = (ha - el) / np.linalg.norm(ha - el); lang = np.linalg.norm(ha - el); t_ = (AV - el) @ u / lang   # 0 Ellbogen, 1 Handgelenk
    n = np.empty(len(AV) * 3); k.data.vertices.foreach_get('normal', n); n = n.reshape(-1, 3); eng = np.clip((.97 - t_) / .16, 0, 1); weit_ = .005 + .023 * eng * (1 + .2 * np.sin(t_ * 9)); st = netz('stoff', AV + n * weit_[:, None], AF); halt = st.vertex_groups.new(name='halt')
    for i, e in enumerate(t_):
        if e > .93: halt.add([i], 1.0, 'REPLACE')
        elif (AV[i] - el) @ ((sc - el) / np.linalg.norm(sc - el)) > .185: halt.add([i], 1.0, 'REPLACE')
    st.select_set(True); bpy.context.view_layer.objects.active = st; m = st.modifiers.new('fein', 'SUBSURF'); m.levels = m.render_levels = stufen; bpy.ops.object.modifier_apply(modifier='fein'); N_ = len(st.data.vertices); co = np.empty(N_ * 3); st.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); rg = np.random.default_rng(saat); co += rg.normal(0, .0002, co.shape)
    # Zuschnitt: entlang des Arms länger als der Arm, damit sich Ringe bilden
    st.data.vertices.foreach_set('co', co.ravel()); tv = (co - el) @ u; lang_ = co.copy(); vorn = tv > 0; lang_[vorn] += np.outer(tv[vorn] * kurz, u); ho = (co - el) @ ((sc - el) / np.linalg.norm(sc - el)); hin = ho > 0; lang_[hin] += np.outer(ho[hin] * kurz, (sc - el) / np.linalg.norm(sc - el)); st.shape_key_add(name='Basis'); sk = st.shape_key_add(name='zuschnitt'); sk.data.foreach_set('co', lang_.ravel()); sk.value = 0
    cl = st.modifiers.new('tuch', 'CLOTH'); q = cl.settings; q.quality = 8; q.mass = .25; q.tension_stiffness = q.compression_stiffness = 22; q.shear_stiffness = 9; q.bending_model = 'ANGULAR'; q.bending_stiffness = steif; q.bending_damping = .5; q.air_damping = 2; q.vertex_group_mass = 'halt'; q.pin_stiffness = 1; q.rest_shape_key = sk; q.shrink_min = q.shrink_max = -weit
    c = cl.collision_settings; c.collision_quality = 3; c.distance_min = .0025; c.use_self_collision = True; c.self_distance_min = .002; c.self_friction = 8; s.frame_start = 1; s.frame_end = bilder; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = bilder; t = time.time(); s.gravity = (0, 0, -3)
    for f in range(1, bilder + 1): s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(st.evaluated_get(dg), depsgraph=dg); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); fl = np.array([list(p.vertices) for p in me.polygons]); print('Ärmel', len(me.vertices), 'Ecken', round(time.time() - t, 1), 's', flush=True); np.savez_compressed(ziel, v=co.reshape(-1, 3).astype(np.float32), f=fl.astype(np.int32))


if __name__ == '__main__':
    if sys.argv[1] == 'stoff': simulieren(sys.argv[2], *(eval(a) for a in sys.argv[3:]))
    if sys.argv[1] == 'aermel': aermel(sys.argv[2], *(eval(a) for a in sys.argv[3:]))
