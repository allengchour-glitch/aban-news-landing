# Licht ausrechnen und alles in eine Datei packen; wird von der Kartendatei ausgeführt (S, H, ZONEN, KAST, KOLL, AUS, NAME, SPIEL).
from backen import *
from PIL import Image
schnell = 'schnell' in was; T0 = time.time()
KARTE = ('huelle', 'container', 'steg', 'treppe', 'saeule', 'traeger', 'torfluegel', 'rahmen', 'generator', 'jet', 'pult', 'schraenke', 'spinde', 'rippe', 'schott', 'bruestung', 'wehe', 'felswand', 'fahrbahn', 'linien', 'lagewand', 'lore', 'matratze', 'tafel')
alle = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]
KN = {k['ob'] for k in KOLL if k['art'] == 'netz'}; KN = {n: [[list(o.matrix_world @ v.co) for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons]] for n in KN for o in [bpy.data.objects[n]]}
huelle = [[list(v.co) for v in H.data.vertices], [list(p.vertices) for p in H.data.polygons], [H.data.materials[p.material_index].name for p in H.data.polygons]]
A = [o for o in alle if o.name.startswith('schild')]; W = [o for o in alle if o.name.startswith(KARTE)]; D = [o for o in alle if o not in A and o not in W]
print('Karte', len(W), dreiecke(W), '| Ecken', len(D), dreiecke(D), '| Schilder', len(A), dreiecke(A), flush=True)
W = verbinden(W, 'waende'); D = verbinden(D, 'dinge'); A = verbinden(A, 'schilder')
def teilen(o, lang, runden=4):
    """Lange Kanten teilen, damit Licht je Ecke genau genug ist."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(runden):
        E = [e for e in bm.edges if e.calc_length() > lang]
        if not E: break
        bmesh.ops.subdivide_edges(bm, edges=E, cuts=1, use_grid_fill=False)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(o.data); bm.free(); return o
teilen(D, 1.5, 3); teilen(A, .45)
lichtuv(W, .0009); gr, pr = (1024, 12) if schnell else (2048, 72)
a = karte(W, gr, pr); a = entrauschen(a, 'karte'); mx = float(np.percentile(a, 99.9)); mx = max(2.0, min(mx, 20)); print('Höchstwert Karte', a.max(), 'gedeckelt', mx)
rng = np.random.default_rng(1); q = np.sqrt(np.clip(a / mx, 0, 1)) * 255 + rng.uniform(-.5, .5, a.shape); Image.fromarray(np.clip(np.round(q), 0, 255).astype(np.uint8)).save(AUS + '/licht.webp', quality=93, method=6)
c = ecken(D, 24 if schnell else 112)
# Schilder: Licht auf weisser Fläche messen, danach die echten Stoffe zurück
MA = list(A.data.materials); mi = np.empty(len(A.data.polygons), np.int32); A.data.polygons.foreach_get('material_index', mi); wm = bpy.data.materials.new('weiss'); wm.use_nodes = True; ntw = wm.node_tree
for k in list(ntw.nodes):
    if k.type != 'OUTPUT_MATERIAL': ntw.nodes.remove(k)
dw = ntw.nodes.new('ShaderNodeBsdfDiffuse'); dw.inputs[0].default_value = (1, 1, 1, 1); ntw.links.new(dw.outputs[0], ntw.nodes[0].inputs['Surface']); A.data.materials.clear(); A.data.materials.append(wm)
for k in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow', 'visible_volume_scatter'): setattr(A, k, False)
ca = ecken(A, 48 if schnell else 160); A.data.materials.clear(); [A.data.materials.append(m) for m in MA]; A.data.polygons.foreach_set('material_index', mi)
for k in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow', 'visible_volume_scatter'): setattr(A, k, True)
R_, kasten_, N_ = lichtraum(*RAUM, 1.0, 96 if schnell else 448)
# ---------------------------------------------------------------- Packen
P = Packung(); k = P.kopf; k['name'] = NAME; k['licht'] = dict(bild='licht.webp', mx=mx)
ZB = np.array([z[1] for z in ZONEN], np.float32)   # Blender-Achsen
def zone(m, n=None):
    p = np.stack([m[:, 0], -m[:, 2], m[:, 1]], -1)
    if n is not None: p = p + np.stack([n[:, 0], -n[:, 2], n[:, 1]], -1) * .12
    z = np.full(len(p), -1)
    for i in range(len(ZB) - 1, -1, -1): z[((p >= ZB[i, :3]) & (p <= ZB[i, 3:])).all(1)] = i
    f = np.nonzero(z < 0)[0]
    if len(f):
        d = np.maximum(ZB[None, :, :3] - p[f][:, None], p[f][:, None] - ZB[None, :, 3:]).clip(0).sum(-1); z[f] = d.argmin(1)
    return z
SN = {}; ST = []; TS = {'g': [], 'k': [], 'a': [], 's': []}   # Stofftafel und Ebenen je Bildersatz
def stoffnr(name):
    name = name if name in STOFFE else name.rsplit('.', 1)[0]   # Blender hängt bei gleichen Namen .001 an
    if name in SN: return SN[name]
    s = STOFFE[name]; hat = bool(s.get('tex') or s.get('bilder')); satz = 's' if s.get('alpha') else 'a' if s.get('tex') == 'anzeigen' else 'g' if s.get('tex') else 'k' if hat else ''
    schl = (s.get('tex') or name) if hat else None
    if hat and schl not in TS[satz]: TS[satz].append(schl)
    SN[name] = len(ST); ST.append(dict(name=name, satz=satz, schl=schl, farbe=s['farbe'], rau=s['rau'], metall=s['metall'], normal=s['normal'], nass=s.get('nass', 0), glut=[x * s['staerke'] for x in s['glut']] if s.get('glut') else None, glutbild=s.get('glutbild', 0))); return SN[name]
def teile_(o, lage2, farbe, art):
    """Ecken je (Zone, Bildersatz) zusammenfassen; die Stoffnummer reist in der Ecke mit."""
    G_ = {}
    for d in netzdaten(o, lage2, farbe, zone):
        nr = stoffnr(d['stoff']); s = ST[nr]['satz'] or ('g' if art != 'ecken' else 'k'); G_.setdefault((d['zone'], s), []).append((nr, d))
    aus = []
    for (z, s), L_ in sorted(G_.items(), key=lambda q: q[0]):
        v = 0; E = dict(co=[], no=[], ta=[], uv=[], u2=[], f=[], i=[], nr=[])
        for nr, d in L_:
            for q in ('co', 'no', 'ta', 'uv', 'u2', 'f'): E[q].append(d[q])
            E['nr'].append(np.full(len(d['co']), nr, np.uint16)); E['i'].append(d['i'] + v); v += len(d['co'])
        d = {q: np.concatenate(x) for q, x in E.items()}; d.update(stoff=s, zone=int(z)); aus.append(d)
    return aus
def netz(D_):
    """Wie Packung.netz, dazu die Stoffnummer als vierte Ortszahl."""
    E = P.netz(D_)
    for e, d in zip(E, D_):
        b = np.frombuffer(P.b, np.uint16, e['p']['n'], e['p']['o']).copy().reshape(-1, 4); b[:, 3] = d['nr']; P.b[e['p']['o']:e['p']['o'] + b.nbytes] = b.tobytes(); e['satz'] = e.pop('stoff')
    return E
k['waende'] = netz(teile_(W, True, None, 'karte')); k['dinge'] = netz(teile_(D, False, c, 'ecken')); k['schilder'] = netz(teile_(A, False, ca, 'schild')); k['stoffe'] = ST; k['saetze'] = TS
V = R_.transpose(1, 0, 2, 3, 4)[::-1]; V = V[:, :, :, [0, 1, 4, 5, 3, 2]]; B = np.concatenate([V[:, :, :, d] for d in range(6)], 0); lo, hi = kasten_
k['raum'] = dict(lo=[lo[0], lo[2], -hi[1]], hi=[hi[0], hi[2], -lo[1]], n=[N_[0], N_[2], N_[1]], feld=P.feld(e5(B)))
sp = lambda a, b: ([a[0], a[2], -b[1]], [b[0], b[2], -a[1]]); k['zonen'] = []
for i, (n, ka, ort, funk) in enumerate(ZONEN):
    gross_ = n.startswith(('halle', 'kraft_s', 'kraft_n', 'vorplatz', 'tor')); g0 = 128 if gross_ else 64; E = spiegel(ort, (64 if schnell else 160) if gross_ else 64, 24 if schnell else 112, n); C = wuerfel(E, g0); S_ = [C]; M0 = C if g0 == 64 else None
    for r in (.2, .4, .6, .8, 1.0): S_.append(rau(C if len(S_) == 1 else C.reshape(6, g0 // 2, 2, g0 // 2, 2, 3).mean((2, 4)) if len(S_) == 2 else S_[-1], r))
    lo, hi = sp(KAST[n][:3], KAST[n][3:]); zl, zh = sp(ka[:3], ka[3:]); k['zonen'].append(dict(name=n, funk=funk, lo=zl, hi=zh, klo=lo, khi=hi, ort=[ort[0], ort[2], -ort[1]], gr=g0, mittel=float((C.mean((0, 1, 2)) * [.2126, .7152, .0722]).sum()), stufen=[P.feld(e5(x)) for x in S_]))
# ---------------------------------------------------------------- feste Körper als Dreiecke
SORTE = ['beton', 'metall', 'holz', 'schnee', 'sand', 'fels', 'gitter', 'grenze']; KP, KI, KS = [], [], []; HS = 0
def kd(P_, F_, st):
    v = len(KP); KP.extend([(p[0], p[2], -p[1]) for p in P_])
    for f in F_:
        for j in range(1, len(f) - 1): KI.append((v + f[0], v + f[j], v + f[j + 1])); KS.append(SORTE.index(st))
def quader(a, b, m, st): a, b = Vector(a), Vector(b); E = [m @ Vector((x, y, z)) for z in (a.z, b.z) for y in (a.y, b.y) for x in (a.x, b.x)]; kd(E, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], st)
SM = {'schnee': 'schnee', 'fels': 'fels'}
for p, n in zip(huelle[1], huelle[2]): pass
hv = [Vector(v) for v in huelle[0]]
for art in set(huelle[2]): kd(hv, [f for f, n in zip(huelle[1], huelle[2]) if n == art], SM.get(art, 'beton'))
HS = len(KS)   # so viele Dreiecke gehören zur Hülle
for q in KOLL:
    st = q.get('st', 'metall'); st = st if st in SORTE else 'metall'; m = Matrix(q['m']) if 'm' in q else Matrix()
    if q['art'] == 'kasten': quader(q['a'], q['b'], m, st)
    elif q['art'] == 'grenze': quader(q['a'], q['b'], Matrix(), 'grenze')
    elif q['art'] == 'rampe': b, l, h, t = q['b'] / 2, q['l'], q['h'], q['dick']; E = [m @ Vector(p) for p in ((-b, -.12, 0), (b, -.12, 0), (b, l, h), (-b, l, h), (-b, .3, -.02), (b, .3, -.02), (b, l, h - t), (-b, l, h - t))]; kd(E, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7), (0, 4, 5, 1)], st)
    elif q['art'] == 'schraeg': l, d, h = q['l'], q['dz'], q['h']; E = [m @ Vector(p) for p in ((0, -.03, 0), (l, -.03, d), (l, -.03, d + h), (0, -.03, h), (0, .03, 0), (l, .03, d), (l, .03, d + h), (0, .03, h))]; kd(E, [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (0, 4, 5, 1), (0, 3, 7, 4), (1, 5, 6, 2)], 'gitter')
    elif q['art'] == 'netz': kd([Vector(v) for v in KN[q['ob']][0]], KN[q['ob']][1], st)
KP = np.array(KP, np.float32); used, inv = np.unique(np.array(KI).ravel(), return_inverse=True); KP = KP[used]; k['fest'] = dict(ort=P.feld(KP), i=P.feld(inv.astype(np.uint32)), sorte=P.feld(np.array(KS, np.uint8)), sorten=SORTE); print('fest', len(KS), 'Dreiecke')
k['himmel'] = json.load(open(AUS + '/himmel.json')); SPIEL['huelle'] = HS; k['spiel'] = SPIEL; P.schreiben(f'{AUS}/{NAME}.bin'); json.dump(dict(stoffe={s['name']: STOFFE[s['name']] for s in ST}, saetze=TS), open(AUS + '/stoffe.json', 'w'), indent=1); print('Zeit', round((time.time() - T0) / 60, 1), 'min', 'Ecken', sum(e['n'] for x in ('waende', 'dinge', 'schilder') for e in k[x]), 'Netze', sum(len(k[x]) for x in ('waende', 'dinge', 'schilder')), 'Dreiecke', sum(e['i']['n'] // 3 for x in ('waende', 'dinge', 'schilder') for e in k[x]), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=AUS + '/karte_gebacken.blend')
