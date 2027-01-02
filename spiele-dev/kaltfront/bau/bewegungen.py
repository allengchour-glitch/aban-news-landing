"""Freie Bewegungen (Mesh2Motion, CC0) auf die Kämpfer übertragen und klein einpacken.
Aufruf: python bewegungen.py <Ordner mit .glb> <Ziel.bin>"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector, Matrix, Quaternion
import mensch
from packer import Packung
from figur import KN

# Name im Spiel: (Datei, Schleife)
CLIPS = dict(steh=('rifle-idle', 1), geh=('rifle-walk', 1), renn=('rifle-run', 1), sprint=('sprint', 1), rueck=('walk-backwards', 1), links=('strafe-left', 1), rechts=('strafe-right', 1), duck=('crouch-idle', 1), duckgeh=('crouch-walk', 1), sprung=('jump-start', 0), luft=('jump-air', 1), land=('jump-land', 0), rutsch=('slide', 1), laden=('rifle-reload', 0), wurf=('grenade-throw', 0), stich=('melee-hook', 0), tot_a=('death-a', 0), tot_b=('death-b', 0), tot_c=('death-c', 0), tot_d=('death-d', 0), treffer=('hit-chest', 0), klettern=('climbup-1m-rm', 0), knie=('fixing-kneeling', 1), sieg=('victory-fist-pump', 0), ruhe=('idle-a', 1), zieh=('weapon-draw', 0), gewehr=('rifle-fire', 0))
S_ = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))   # Blender -> Spiel


def rahmen(f, q): f = f.normalized(); s = (q - f * q.dot(f)).normalized(); return Matrix((f, s, s.cross(f))).transposed()


def ausrichten(Z, Q):
    """Drehung, die die Grundhaltung unserer Figur in die der Vorlage bringt, je Knochen."""
    A = {k: Matrix.Identity(3) for k in KN}; r = lambda K, a, b: (K[b] - K[a]).normalized()
    for z in 'lr':
        for a, b in (('upperarm_', 'lowerarm_'), ('lowerarm_', 'hand_'), ('thigh_', 'calf_'), ('calf_', 'foot_')): A[a + z] = r(Z, a + z, b + z).rotation_difference(r(Q, a + z, b + z)).to_matrix()
        A['hand_' + z] = rahmen(Q['middle_01_' + z] - Q['hand_' + z], Q['index_01_' + z] - Q['pinky_01_' + z]) @ rahmen(Z['middle_01_' + z] - Z['hand_' + z], Z['index_01_' + z] - Z['pinky_01_' + z]).inverted()
        u, v = (K['ball_' + z] - K['foot_' + z] for K in (Z, Q)); u.z = v.z = 0; A['foot_' + z] = A['ball_' + z] = u.rotation_difference(v).to_matrix()
    return A


def lesen(pfad):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=pfad); return next(o for o in bpy.data.objects if o.type == 'ARMATURE')


if __name__ == '__main__':
    Q_, ziel = sys.argv[1:3]; V, F, _, _, G = mensch.koerper(); K, _ = mensch.skelett(V, F, G); Z = {k: Vector(v[0]) for k, v in K.items()}; P = Packung(); P.kopf.update(name='bewegung', knochen=KN, fps=30, clips={}); el = [KN.index(K[k][2]) if K[k][2] in KN else -1 for k in KN]; bein = lambda K_: (K_['thigh_l'] - K_['calf_l']).length + (K_['calf_l'] - K_['foot_l']).length + K_['foot_l'].z
    a = lesen(os.path.join(Q_, 'skeleton.glb')); Q = {b.name: a.matrix_world @ b.head_local for b in a.data.bones}; R0 = {b.name: (a.matrix_world @ b.matrix_local).to_3x3().normalized() for b in a.data.bones}; A = ausrichten(Z, Q); mal = bein(Z) / bein(Q); print('Massstab', round(mal, 3))
    for name, (datei, rund) in CLIPS.items():
        a = lesen(os.path.join(Q_, datei + '.glb')); s = bpy.context.scene; s.render.fps = 30; ak = a.animation_data.action if a.animation_data and a.animation_data.action else max(bpy.data.actions, key=lambda x: x.frame_range[1]); a.animation_data_create(); a.animation_data.action = ak
        if hasattr(a.animation_data, 'action_slot') and a.animation_data.action_slot is None and ak.slots: a.animation_data.action_slot = ak.slots[0]
        f0, f1 = (round(x) for x in ak.frame_range); n = f1 - f0 + 1; q = np.empty((n, len(KN), 4)); p = np.empty((n, 3)); tief = []; W = []
        for i in range(n):
            s.frame_set(f0 + i); M = {}
            for k in KN: b = a.pose.bones[k]; M[k] = ((a.matrix_world @ b.matrix).to_3x3().normalized() @ R0[k].inverted()) @ A[k]
            po = a.matrix_world @ a.pose.bones['pelvis'].head; d = (po - Q['pelvis']) * mal; X = {}
            for j, k in enumerate(KN):
                e = el[j]; L = M[KN[e]].inverted() @ M[k] if e >= 0 else M[k]; g = (S_ @ L @ S_.inverted()).to_quaternion(); q[i, j] = (g.x, g.y, g.z, g.w); X[k] = X[KN[e]] + M[KN[e]] @ (Z[k] - Z[KN[e]]) if e >= 0 else Z[k] + d
            p[i] = (d.x, d.z, -d.y); W.append([X['ball_l'], X['ball_r'], X['pelvis'], X['foot_r'].z + X['ball_r'].z - X['foot_l'].z - X['ball_l'].z]); so = [(X[b] + M[b] @ Vector((0, 0, -Z[b].z)) + M[b] @ Vector((0, y, 0))).z for b in ('ball_l', 'ball_r', 'foot_l', 'foot_r') for y in ((0, -.07) if 'ball' in b else (0, .05))]; tief.append(min(so))
        for i in range(1, n):   # kürzester Weg zwischen den Bildern
            fl = (q[i] * q[i - 1]).sum(1) < 0; q[i][fl] *= -1
        if rund and n > 3 and np.abs((q[0] * q[-1]).sum(1)).min() > .9995: q, p, tief, W = q[:-1], p[:-1], tief[:-1], W[:-1]; n -= 1
        v = []   # Tempo des Standfusses
        for i in range(n - 1):
            z = 0 if W[i][0].z < W[i][1].z else 1; a_, b_ = W[i][z] - W[i][2], W[i + 1][z] - W[i + 1][2]; v.append(((a_ - b_) * 30)[:2])
        hub = np.array([w[3] for w in W]); ph = float(np.angle(np.sum(hub * np.exp(2j * np.pi * np.arange(n) / n)))) / (2 * np.pi) % 1 if rund else 0   # Takt: rechter Fuss am höchsten
        v = np.median(np.array(v), 0) if v else np.zeros(2); st = float(np.median(tief)) if rund else float(np.percentile(tief, 20)); p[:, 1] -= st if name not in ('luft', 'sprung') else 0
        P.kopf['clips'][name] = dict(n=n, rund=rund, ph=round(ph, 4), tempo=[round(float(v[0]), 3), round(float(-v[1]), 3)], q=P.feld(np.round(q.reshape(-1) * 32767).astype(np.int16)), p=P.feld(p.reshape(-1).astype(np.float32))); print(f'{name:9s} {n:3d} Bilder Tempo {np.hypot(*v):.2f} Boden {st:+.3f} bis {min(tief) - st:+.3f} Becken {p[:, 1].min():+.2f}..{p[:, 1].max():+.2f}', flush=True)
    P.schreiben(ziel)
