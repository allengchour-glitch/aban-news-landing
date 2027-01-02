"""Kleine Fassung einer Waffe (ein Netz) für die Hand der anderen: waffe_fern.py <Packung.bin> [Dreiecke]. Fügt das Teil 'fern' hinzu."""
import sys, os, gzip, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
import schmiede as S
from packer import Packung

T = dict(u1=np.uint8, i1=np.int8, u2=np.uint16, i2=np.int16, u4=np.uint32, f4=np.float32)
if __name__ == '__main__':
    p = sys.argv[1]; ziel = int(sys.argv[2]) if len(sys.argv) > 2 else 2600; r = gzip.decompress(open(p, 'rb').read()); n = struct.unpack('<I', r[:4])[0]; k = json.loads(r[4:4 + n]); F = lambda f: np.frombuffer(r, T[f['t']], f['n'], 4 + n + f['o']); k['teile'].pop('fern', None); S.leer(); co, uv, tri = [], [], []; o = 0
    for g, e in k['teile'].items():
        if g == 'patrone': continue
        co.append(F(e['p']).reshape(-1, 3)); uv.append(F(e['uv']).reshape(-1, 2) / 65535); tri.append(F(e['i']).astype(np.int64).reshape(-1, 3) + o); o += e['n']
    co, uv, tri = np.concatenate(co), np.concatenate(uv), np.concatenate(tri); co = np.stack([co[:, 0], -co[:, 2], co[:, 1]], 1); q, erst, inv = np.unique(np.round(co * 2e4).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); f = inv[tri]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, tri = f[ok], tri[ok]; _, e1 = np.unique(np.sort(f, 1), axis=0, return_index=True); f, tri = f[e1], tri[e1]
    me = bpy.data.meshes.new('fern'); me.from_pydata(co[erst].tolist(), [], f.tolist()); me.uv_layers.new(name='UV').data.foreach_set('uv', uv[tri].reshape(-1)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); ob = bpy.data.objects.new('fern', me); bpy.context.collection.objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(me); inseln = []; da = set()   # winzige Körper (Schrauben, Patronen im Fenster) fallen weg
    for v in bm.verts:
        if v in da: continue
        L = [v]; da.add(v)
        for w in L:
            for e in w.link_edges:
                u = e.other_vert(w)
                if u not in da: da.add(u); L.append(u)
        P = np.array([w.co for w in L]); inseln.append((np.linalg.norm(P.max(0) - P.min(0)), L))
    bmesh.ops.delete(bm, geom=[w for g, L in inseln if g < .013 for w in L], context='VERTS'); bm.to_mesh(me); bm.free()
    md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, ziel / max(1, len(me.polygons))); md.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg, preserve_all_data_layers=True); ob.modifiers.clear(); ob.data = m2; m2.set_sharp_from_angle(angle=.7)
    P = Packung(); P.kopf = {a: b for a, b in k.items() if a != 'teile'}; P.kopf['teile'] = {}
    for g, e in k['teile'].items(): P.kopf['teile'][g] = {a: P.feld(F(b).copy()) if isinstance(b, dict) else b for a, b in e.items()}
    P.kopf['teile']['fern'] = S.ausgeben(P, dict(fern=ob))['fern']; P.schreiben(p); print(os.path.basename(p), 'fern', len(m2.polygons), 'Dreiecke')
