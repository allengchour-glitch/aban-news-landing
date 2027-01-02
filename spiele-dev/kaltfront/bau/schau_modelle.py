"""Musterfoto der fremden Modelle mit ihrem Dreiecksbudget: schau_modelle.py <Ausgabe.png> <je Reihe> modell[:gross] ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinge import *
aus, je, W = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
neu(); grundstoffe(); dingstoffe(); w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.5, .6, .72, 1); b.inputs[1].default_value = .45
x = y = 0.0; rh = 0; breit = 0
for i, n in enumerate(W):
    n, _, g = n.partition(':'); o = modell(n, gross=float(g or 1)); bpy.context.view_layer.update(); V = np.array([o.matrix_world @ v.co for v in o.data.vertices]); a, c = V.min(0), V.max(0); s = 1.5 / max(c - a); o.scale = [q * s for q in o.scale]; o.rotation_euler = (0, 0, math.radians(28)); o.location = ((i % je) * 1.9 - (a[0] + c[0]) / 2 * s, (i // je) * 2.1 - (a[1] + c[1]) / 2 * s, -a[2] * s); print(n, dreiecke([o]))
N = Netz('grund'); N.flaeche([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], 'halle'); N.fertig(); licht_flaeche((-5, -5, 7), (.55, .6, -.75), 3, 3, 1500, (1, .93, .84)); licht_flaeche((8, 4, 5), (-.7, -.4, -.6), 2, 2, 500, (.7, .84, 1))
rn = (len(W) + je - 1) // je; cx, cy = (je - 1) * .95, (rn - 1) * 1.05; foto(kamera((cx, cy - 6.5 - rn, 5.2 + rn * .8), (cx, cy - .1, .45), 34), aus, 1500, int(1500 * (.24 + .25 * rn) / max(1, je / 5)), 24)
