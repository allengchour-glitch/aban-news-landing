"""Feste Körper einer Karte als Dreiecke (für Bewegung, Schüsse und Wege). Wird von der Kartendatei ausgeführt; kennt H (Hülle), KOLL (Körper), SPIEL."""
SORTE = ['beton', 'metall', 'holz', 'schnee', 'sand', 'fels', 'gitter', 'grenze']


def fest_sammeln():
    """Vor dem Verbinden der Netze aufrufen. Blender zerlegt die Vielecke: Eine Wand mit Torbogen ist ein hohles Vieleck, ein einfacher Fächer würde das Tor verschliessen."""
    KP, KI, KS = [], [], []
    def kd(P_, F_, st):
        v = len(KP); KP.extend([(p[0], p[2], -p[1]) for p in P_])
        for f in F_:
            for j in range(1, len(f) - 1): KI.append((v + f[0], v + f[j], v + f[j + 1])); KS.append(SORTE.index(st))
    def drei(o): o.data.calc_loop_triangles(); return [list(d.vertices) for d in o.data.loop_triangles], [o.data.polygons[d.polygon_index].material_index for d in o.data.loop_triangles]
    def quader(a, b, m, st): a, b = Vector(a), Vector(b); E = [m @ Vector((x, y, z)) for z in (a.z, b.z) for y in (a.y, b.y) for x in (a.x, b.x)]; kd(E, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], st)
    T, M_i = drei(H); N_ = [m.name for m in H.data.materials]; hv = [H.matrix_world @ v.co for v in H.data.vertices]
    for art in sorted({N_[m] for m in M_i}): kd(hv, [f for f, m in zip(T, M_i) if N_[m] == art], {'schnee': 'schnee', 'fels': 'fels'}.get(art, 'beton'))
    HS = len(KS)   # so viele Dreiecke gehören zur Hülle
    for q in KOLL:
        st = q.get('st', 'metall'); st = st if st in SORTE else 'metall'; m = Matrix(q['m']) if 'm' in q else Matrix()
        if q['art'] == 'kasten': quader(q['a'], q['b'], m, st)
        elif q['art'] == 'grenze': quader(q['a'], q['b'], Matrix(), 'grenze')
        elif q['art'] == 'rampe': b, l, h, t = q['b'] / 2, q['l'], q['h'], q['dick']; E = [m @ Vector(p) for p in ((-b, -.12, 0), (b, -.12, 0), (b, l, h), (-b, l, h), (-b, .3, -.02), (b, .3, -.02), (b, l, h - t), (-b, l, h - t))]; kd(E, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7), (0, 4, 5, 1)], st)
        elif q['art'] == 'schraeg': l, d, h = q['l'], q['dz'], q['h']; E = [m @ Vector(p) for p in ((0, -.03, 0), (l, -.03, d), (l, -.03, d + h), (0, -.03, h), (0, .03, 0), (l, .03, d), (l, .03, d + h), (0, .03, h))]; kd(E, [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (0, 4, 5, 1), (0, 3, 7, 4), (1, 5, 6, 2)], 'gitter')
        elif q['art'] == 'band': (xa, ya), (xb, yb) = q['p']; z0, z1 = q['z']; kd([(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], [(0, 1, 2, 3)], 'grenze')
        elif q['art'] == 'netz': o = bpy.data.objects[q['ob']]; kd([o.matrix_world @ v.co for v in o.data.vertices], drei(o)[0], st)
    used, inv = np.unique(np.array(KI).ravel(), return_inverse=True); print('fest', len(KS), 'Dreiecke, davon Hülle', HS, flush=True); return dict(ort=np.array(KP, np.float32)[used], i=inv.astype(np.uint32), sorte=np.array(KS, np.uint8), huelle=HS)


def fest_tauschen(pfad):
    """Nur die festen Körper und Spielangaben in einer fertigen Packung ersetzen; Licht und Netze bleiben."""
    import gzip, struct
    from packer import Packung
    roh = gzip.open(pfad).read(); n = struct.unpack('<I', roh[:4])[0]; P = Packung(); P.kopf = json.loads(roh[4:4 + n]); ende = min(P.kopf['fest'][f]['o'] for f in ('ort', 'i', 'sorte')); P.b = bytearray(roh[4 + n:]); assert all(e['o'] < ende for L in ('waende', 'dinge', 'schilder') for e in P.kopf[L] for e in [e['p']]); P.b = P.b[:ende]
    F_ = fest_sammeln(); P.kopf['fest'] = dict(ort=P.feld(F_['ort']), i=P.feld(F_['i']), sorte=P.feld(F_['sorte']), sorten=SORTE); SPIEL['huelle'] = F_['huelle']; P.kopf['spiel'] = SPIEL; P.schreiben(pfad)
