"""Musterfotos der selbst gebauten Dinge: schau_dinge.py <Ausgabe> [name ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinge import *
B = {'jet': (lambda: jet(), (-9, -11, 3.4), (0, .2, 1.9), 26), 'jet2': (lambda: jet(), (7, 9.5, 2.0), (0, 1.5, 2.0), 24), 'treppe': (lambda: (treppe((0, 0, 0), 0, 4.2, 1.2, 2.9), steg(-2.2, 4.2, 2.2, 6, 2.9, 'xXY', stuetz=[(-2, 5.8), (2, 5.8)])), (4.6, -3.6, 1.7), (-.2, 2.9, 1.6), 24), 'container': (lambda: container((0, 0, 0), 20), (4.4, -6.4, 1.8), (0, 0, 1.2), 26), 'generator': (lambda: generator((0, 0, 0)), (5.4, -5, 2.4), (0, .4, 1.4), 28),
     'pult': (lambda: (pult((0, 0, 0)), lagewand((0, 2.4, 1.9)), schaltschraenke((3.2, 1.9, 0))), (-2.6, -3.4, 1.7), (.6, 1, 1.0), 24), 'bett': (lambda: (bett((0, 0, 0)), spinde((1.9, .6, 0)), sandsaecke((-2.2, 0, 0))), (-.6, -4.2, 1.6), (0, 0, .7), 26), 'tor': (lambda: (torfluegel(-5, -2, 1.5, 5), rahmen((1.2, 0, 0), 0, 1.8, 2.3), saeule(3.4, 0, 3.4), kanal([(-3, 1, 4.2), (5, 1, 4.2)])), (-.6, -6.4, 1.7), (.4, 0, 1.9), 20)}
aus = sys.argv[1]; W = sys.argv[2:] or list(B)
for n in W:
    neu(); grundstoffe(); dingstoffe(); KOLL.clear(); w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .6, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35
    f, a, z, br = B[n]; f(); N = Netz('grund'); N.flaeche([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], 'halle'); N.fertig(); licht_flaeche((-5, -5, 7), (.55, .6, -.75), 3, 3, 1500, (1, .93, .84)); licht_flaeche((6, 4, 5), (-.7, -.4, -.6), 2, 2, 500, (.7, .84, 1)); print(n, 'Dreiecke', dreiecke() - 2, 'Körper', len(KOLL)); foto(kamera(a, z, br), f'{aus}_{n}.png', 620, 400, 32)
