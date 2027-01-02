"""Seitenansicht einer Waffe als Schattenriss (weiss mit Deckung) für Anzeige und Menü: waffe_bild.py <Ordner der .bin> <Ziel> <Waffe …>"""
import sys, os, gzip, json, struct, tempfile
import bpy
import numpy as np
T = dict(u1=np.uint8, i1=np.int8, u2=np.uint16, i2=np.int16, u4=np.uint32, f4=np.float32)
if __name__ == '__main__':
    ordner, ziel, N = sys.argv[1], sys.argv[2], sys.argv[3:]
    for n in N:
        r = gzip.decompress(open(f'{ordner}/{n}.bin', 'rb').read()); a = struct.unpack('<I', r[:4])[0]; k = json.loads(r[4:4 + a]); F = lambda f: np.frombuffer(r, T[f['t']], f['n'], 4 + a + f['o']); bpy.ops.wm.read_factory_settings(use_empty=True); V, L = [], []; o = 0
        for g, e in k['teile'].items():
            if g in ('patrone', 'fern'): continue
            V.append(F(e['p']).reshape(-1, 3)); L.append(F(e['i']).astype(np.int64).reshape(-1, 3) + o); o += e['n']
        V, L = np.concatenate(V), np.concatenate(L); me = bpy.data.meshes.new(n); me.from_pydata(np.stack([-V[:, 2], V[:, 0], V[:, 1]], 1).tolist(), [], L.tolist()); ob = bpy.data.objects.new(n, me); sc = bpy.context.scene; sc.collection.objects.link(ob)
        m = bpy.data.materials.new('w'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); em = t.nodes.new('ShaderNodeEmission'); ao = t.nodes.new('ShaderNodeBevel'); aus = t.nodes.new('ShaderNodeOutputMaterial'); em.inputs[0].default_value = (1, 1, 1, 1); t.links.new(em.outputs[0], aus.inputs[0]); t.nodes.remove(ao); me.materials.append(m)
        x0, x1, z0, z1 = -V[:, 2].max(), -V[:, 2].min(), V[:, 1].min(), V[:, 1].max(); b, h = x1 - x0, z1 - z0; W = 512; H = int(np.ceil(W * h / b / 2) * 2); c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(b, h) * 1.015; co = bpy.data.objects.new('c', c); co.location = ((x0 + x1) / 2, 3, (z0 + z1) / 2); co.rotation_euler = (np.pi / 2, 0, np.pi); sc.collection.objects.link(co); sc.camera = co
        sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; p = os.path.join(tempfile.gettempdir(), f'kf_{n}.png'); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
        from PIL import Image; i = Image.open(p).convert('RGBA'); d = np.array(i); d[..., :3] = 255; Image.fromarray(d).save(f'{ziel}/{n}.webp', lossless=True, quality=90); os.remove(p); print(n, W, H, os.path.getsize(f'{ziel}/{n}.webp'), 'Byte')
