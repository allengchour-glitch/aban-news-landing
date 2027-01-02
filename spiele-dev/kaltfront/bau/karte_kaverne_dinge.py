# Einrichtung der Kaverne; wird von karte_kaverne.py ausgeführt.
# ================================================================ Licht von draussen
# Panorama aus himmel.py (Berge, Himmel); die Sonne steht wie dort tief im Südwesten, streift den Fels und fällt schräg durch das Tor in die Halle
w = bpy.data.worlds.new('Himmel'); S.world = w; w.use_nodes = True; nt = w.node_tree; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(AUS, 'himmel.exr')); e.image.colorspace_settings.name = 'Linear Rec.709'; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); nt.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
SONNE = Vector((.66, .71, -.245)).normalized(); l = bpy.data.lights.new('sonne', 'SUN'); l.energy = 11; l.color = (1, .80, .58); l.angle = math.radians(1.2); q = bpy.data.objects.new('sonne', l); bpy.context.collection.objects.link(q); q.rotation_euler = SONNE.to_track_quat('-Z', 'Y').to_euler()
def pforte(ort, gx, gy): o = licht_flaeche(ort, (0, 1, 0), gx, gy, 1); o.data.cycles.is_portal = True
pforte((0, -18.6, 3.0), 8.6, 6.2); [pforte((x, -18.6, 1.7), 4.6, 3.5) for x in (-19.2, 19.2)]
licht_flaeche((0, -17.4, 4.4), (0, 1, -.3), 7.6, 3.0, 420, (.62, .80, 1))      # kühles Streulicht am Tor

# ================================================================ Halle
for y in (-14.9, -8.6, -2.3, 4.0, 10.3, 16.6): rippe(y, [(-10.9, 0), (-10.9, 1.5)] + [(x * .992, z) for x, z in bogen(11, 3.0, 6.86, 22)] + [(10.9, 1.5), (10.9, 0)], .62, .22, fase=.03).name = 'rippe'
N = Netz('linien')   # Bodenlinien
for x in (-6.2, 6.2): N.flaeche([(x - .06, -15.5, .004), (x + .06, -15.5, .004), (x + .06, 17.3, .004), (x - .06, 17.3, .004)], 'gelb')
N.flaeche([(-.05, -15.8, .004), (.05, -15.8, .004), (.05, -5, .004), (-.05, -5, .004)], 'gelb')
for y in (-14.4, -11.4): N.flaeche([(-6.2, y - .05, .004), (6.2, y - .05, .004), (6.2, y + .05, .004), (-6.2, y + .05, .004)], 'gelb')
N.fertig(weld=False)
jet((0, 3.2, 0), 0); schild('warnung', (1.245, 1.6, 2.1), .9, .11, 90, name='schild'); schild('warnung', (-1.245, 1.6, 2.1), .9, .11, -90, name='schild'); schild('jet', (.70, -1.0, 2.12), .74, .28, 84); schild('jet', (-.70, -1.0, 2.12), .74, .28, -84)
container((6.9, -8.9, 0), 12, 'containerrot'); container((-6.9, -12.6, 0), 97, 'containergruen'); container((8.3, 11.9, 0), -4, 'blau')
kisten(5.35, 13.9, WAND, 84, 3); kisten(6.35, 15.9, [(-.3, 0, 0, 0), (-.3, .55, 0, 0), (-.3, .3, 1, 0)], 10, 4); kisten(3.9, -6.3, STAPEL, 25, 5); kisten(-4.7, -5.2, WAND, 70, 6); kisten(-4.9, 13.2, STAPEL, -12, 7)
stell('tool_cart', -2.3, -1.4, 80, rest=.3); stell('metal_tool_chest', -2.25, .2, 95, rest=.35); stell('old_military_compressor', 3.0, 1.2, -6, rest=.10, fest=False); koll((2.35, 4.4, 0), (3.1, 6.35, 1.15))
stell('portable_generator', -3.9, 8.9, 30, rest=.25); stell('portable_welding_cart', 2.6, 8.7, 200, rest=.25); stell('drill_press_01', -8.9, -1.6, 90, .86, rest=.12, fest=False); stell('metal_office_desk', -9.6, -1.2, 90, rest=.5)
for x, y, d in ((9.4, 2.2, 0), (9.0, 2.9, 40), (9.65, 3.0, 80)): stell('Barrel_01', x, y, d)
for x, y, d in ((-3.3, 6.7, 10), (4.4, 9.9, 60)): stell('barrel_03', x, y, d)
stell('metal_jerrycan_green', -3.75, 7.2, 70, rest=.4, fest=False); stell('metal_jerrycan', -2.8, 7.2, 20, rest=.25, fest=False); stell('propane_tank', 2.15, 9.3, 0, fest=False); stell('korean_fire_extinguisher_01', 10.25, 7.0, -90, rest=.3, fest=False)
for x, y, d in ((-3.1, -13.6, 4), (3.3, -12.7, -8), (-1.2, -9.6, 90)): stell('concrete_road_barrier_02', x, y, d, rest=.10, st='beton')
sandsaecke((-3.5, 15.9, 0), 6, 4, 6, 2); sandsaecke((3.7, 16.3, 0), -4, 3, 6, 3); stell('industrial_storage_cart', -8.9, -6.4, 88, rest=.25); stell('wooden_crate_02', -8.9, -6.4, 95, .92, .6, fest=False, st='holz'); stell('cardboard_box_01', -9.9, -3.0, 30, rest=.12, fest=False)
stell('ladder_sectioned_01', 10.35, -2.6, 90, rest=.12, teile=['section_01'], fest=False, kipp=(-10, 0)); stell('old_tyre', 9.9, -4.3, 0, .30, fest=False, kipp=(0, 0)); stell('old_tyre', 9.4, -4.6, 20, .08, fest=False, kipp=(90, 0))
for p in ((10.45, 9.0), (-10.45, 4.9)): stell('power_box_01', p[0], p[1], -90 if p[0] > 0 else 90, 1.35, .25, fest=False)
steg(-10.6, 8.2, -8.0, 17.5, OB, [('X', 8.2, 17.5), ('y', -10.6, -9.95), ('y', -8.35, -8.0)], stuetz=[(-8.12, 8.5), (-8.12, 13), (-8.12, 17.2)]); treppe((-9.15, 2.4, 0), 0, 5.8, 1.3, OB)
kran(-1.2, -8.55, 8.55, 7.15, -15.2, 17.4, .62); kanal([(9.3, -15.5, 5.35), (9.3, 17.6, 5.35)], .38, halter=None); kanal([(9.3, -10, 5.35), (9.3, -10, 4.1)], .24)
rohre([(-10.45, -15.4, 3.35), (-10.45, 2.0, 3.35)], .07, 3); rohre([(10.5, -7.6, 2.55), (10.5, 1.2, 2.55)], .055, 4, 'zink', .15)
for y in (-11.6, -4.6, 4.8, 12.6):
    for x in (-5.4, 5.4): hallenlampe(x, y, 9.2, 1700, not (x > 0 and y == 4.8))
fuell((0, -6, 8.8), 14, 16, 1500, (1, .90, .78)); fuell((0, 9, 8.8), 14, 15, 1400, (.98, .92, .84))   # Streulicht, damit Schattenseiten lesbar bleiben
strahler(-3.3, -7.6, (0, 1, 2.2), 620, dreh=150); strahler(7.0, 7.4, (1, 2, 2.0), 560, dreh=-118)
schild('halle', (0, 17.97, 6.95 + .35), 3.0, 1.34, 0); schild('tor1', (0, -15.97, 7.2), 3.4, 1.06, 180); schild('pfeil', (-10.72, -7.3, 2.0), 1.1, .55, 90); schild('weststollen', (-10.72, -5.6, 2.0), 1.9, .30, 90); schild('pfeil', (10.74, -12.9, 2.0), 1.1, .55, -90)
schild('depot', (-10.74, 3.9, 2.3), 1.7, .5, 90); schild('kraftwerk', (10.74, 7.6, 2.3), 2.2, .42, -90); schild('zahl7', (-6.6, -2.3, .006), 2.6, 1.9, 0, True); schild('oel', (1.7, 6.6, .006), 2.6, 1.6, 40, True); schild('oel2', (-3.0, -3.3, .006), 2.2, 1.5, 10, True); schild('oel', (5.2, -2.6, .006), 1.7, 1.0, 120, True); schild('halt', (0, -13.0, .006), 2.4, .85, 0, True)
notaus(0, 17.95, 3.45, 0)

# ================================================================ Tor und Vorplatz
torfluegel(-5.6, -2.5, -16.55, 5.75, .40, 1); torfluegel(2.9, 5.6, -16.55, 5.75, .40, -1); N = Netz('bruestung'); N.kasten((-2.6, -20.0, 6.75), (2.6, -19.84, 8.25), 'grau'); [N.kasten((x - .06, -19.9, 7.0), (x + .06, -18.0, 7.14), 'stahl') for x in (-2.1, 2.1)]; N.fertig(fase=.01).name = 'rahmen'; schild('tor1', (0, -20.01, 7.5), 4.2, 1.31, 0); wandleuchte(-1.5, -20.1, 8.45, 0, 60, WARM); wandleuchte(1.5, -20.1, 8.45, 0, 60, WARM); schild('hoch', (-3.35, -18.03, 2.6), 1.1, .22, 0)
def bergwand(y=-18, fein=.34):
    """Durchgehende Felswand vor dem Berg mit Öffnungen für Tor und Seitentore, an den Öffnungen glatt. Das Relief kommt aus demselben Scan wie das Bild darauf, dazu Pfeiler, Rinnen und Bänke;
    auf den Absätzen bleibt im Spiel der Schnee liegen. Links und rechts läuft die Wand hinter der Brüstung in den Berg aus."""
    from PIL import Image
    B = np.asarray(Image.open(os.path.join(Q, 'tex', STOFFE['fels']['tex'], 'disp.jpg')).convert('L').resize((96, 96), Image.BOX), np.float32); B = (B - B.mean()) / B.std(); ka = STOFFE['fels']['kachel']
    def scan(u, v):
        u = (u / ka % 1) * 96 - .5; v = ((1 - v / ka) % 1) * 96 - .5; i, j = math.floor(u), math.floor(v); a, b = u - i, v - j; g = lambda p, q: float(B[q % 96, p % 96]); return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b
    teil = lambda G: [v for a, b in zip(G, G[1:]) for v in [a + (b - a) * i / max(1, round((b - a) / fein)) for i in range(max(1, round((b - a) / fein)))]] + [G[-1]]
    LOCH = [(-4.4, 4.4, 6.3), (-21.45, -16.95, 3.5), (16.95, 21.45, 3.5)]; stufe = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t))); nz = lambda *p: noise.noise(Vector(p))
    def punkt(x, z):
        r = 1.0
        for a, b, h in LOCH: r = min(r, math.hypot(max(a - x, 0, x - b), max(0, z - h)) / 1.5)
        r = stufe(r); aus_ = max(0, abs(x) - 24); hinten = 10 * (aus_ / 18) ** 1.25 + 5.5 * max(0, (z - 10.5) / 6) ** 1.6
        u = (z + 1.25 * nz(x * .15, z * .10, 3.3) + .42 * nz(x * .55, z * .3, 8.8)) / 1.9 + 20; k = math.floor(u); f = u - k; lage = lambda k: .5 + .62 * nz(x * .30 + k * 7.7, k * 3.1, 1.7); bank = lage(k) + (lage(k + 1) - lage(k)) * stufe((f - .76) / .24)
        pfeiler = .55 + .75 * nz(x * .17, z * .035, 12.1) + .35 * nz(x * .43, z * .07, 2.2); rinne = max(0, .22 - abs(nz(x * .21, z * .04, 31.0))) / .22
        d = .30 + .62 * max(-.2, pfeiler) + .42 * bank + .20 * max(-2, min(2, scan(x, z))) - .55 * rinne + .10 * noise.multi_fractal(Vector((x * .9, z * .9, 5.1)), .9, 2.1, 4)
        h = z + (1.6 * nz(x * .22, 4.4, 1.0) + .8 * nz(x * .7, 7.7, 2.0)) * stufe((z - 12) / 5) - .22 * aus_ * stufe((z - 3) / 9)
        return Vector((x + nz(x * .9, z * .9, 14.0) * .12 * r, y - .02 - max(0, min(1.75, d)) * r * (1 - .5 * stufe(-z / 3)) + hinten, h + nz(x * .8, z * .8, 21.0) * .10 * r * (z > 0)))
    Z = teil([0, 3.5, 6.3, 13]) + [13.45, 14.0, 14.7, 15.5, 16.4, 17.2]; U = [-7, -4.6, -2.8, -1.5, -.7]
    def netz_(name, X, Z):
        P = [[punkt(x, z) for x in X] for z in Z]; N = Netz(name)
        for j in range(len(Z) - 1):
            for i in range(len(X) - 1):
                mx, mz = (X[i] + X[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2
                if any(a < mx < b and mz < h for a, b, h in LOCH): continue
                F = (P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]); N.flaeche(F, 'fels', [(p.x, p.z - p.y * .5) for p in F], True)
        o = N.fertig(winkel=180); o.name = name; return o, P
    X = teil([-24, -21.45, -16.95, -4.4, 4.4, 16.95, 21.45, 24]); o, P = netz_('felswand', X, Z); KOLL.append(dict(art='netz', ob=o.name, st='fels'))   # Kugeln treffen den Fels, Leute laufen an einer glatten Wand davor
    F_ = [24, 24.4, 24.9, 25.5, 26.2, 27, 28, 29.1, 30.3, 31.6, 33, 34.6, 36.4, 38.5, 41]; netz_('fernfels', F_, U + Z); netz_('fernfels', [-x for x in reversed(F_)], U + Z)
    vor = [max(y - P[j][i].y for j in range(len(Z)) if Z[j] < 2.3) for i in range(len(X))]; vor = [max(vor[max(0, i - 1):i + 2]) for i in range(len(vor))]; vor = [sum(vor[max(0, i - 2):i + 3]) / len(vor[max(0, i - 2):i + 3]) for i in range(len(vor))]; zug = []
    for i, x in enumerate(X):
        if any(a - .01 < x < b + .01 for a, b, h in LOCH): zug.append((x, y)) if any(abs(x - v) < .02 for a, b, h in LOCH for v in (a, b)) else None
        else: zug.append((x, y - vor[i]))
    for (xa, ya), (xb, yb) in zip(zug, zug[1:]):
        if not any(a - .02 < (xa + xb) / 2 < b + .02 for a, b, h in LOCH): KOLL.append(dict(art='band', p=[(xa, ya), (xb, yb)], z=(-.2, 4.0)))
    return o
bergwand()
for s in (-1, 1): N = Netz('portal'); N.strang([(-.34, -.3), (.02, -.3), (.02, .3), (-.34, .3)], [(s * 19.2 + x, -18.15, z) for x, z in [(-2.2, 0), (-2.2, 1.0)] + bogen() + [(2.2, 1.0), (2.2, 0)]], ['beton', None, 'beton', 'beton'], zu=True, oben=(0, 1, 0), glatt=False); N.fertig(fase=.02).name = 'rippe'
rippe(-18.1, [(-4.2, 0), (-4.2, 1.7)] + bogen(4.2, 3.4, 2.6, 18) + [(4.2, 1.7), (4.2, 0)], .7, .42, fase=.03).name = 'rippe'
N = Netz('bruestung'); N.kasten((-24, -33.3, -.6), (24, -33, 1.02), 'beton', 'z'); N.kasten((-24, -33.36, 1.02), (24, -32.94, 1.12), 'beton'); [N.kasten((x - .2, -33.42, -.6), (x + .2, -32.88, 1.16), 'beton', 'z') for x in range(-24, 25, 6)]; N.fertig(fase=.02).name = 'bruestung'; koll((-24, -33.4, 0), (24, -32.9, 1.14), st='beton')
for s in (-1, 1): N = Netz('bruestung'); N.kasten((min(s * 24, s * 24.3), -33.3, -.6), (max(s * 24, s * 24.3), -18, 1.02), 'beton', 'z'); N.fertig(fase=.02).name = 'bruestung'; koll((min(s * 23.95, s * 24.3), -33.4, 0), (max(s * 23.95, s * 24.3), -18, 1.1), st='beton')
KOLL.append(dict(art='grenze', a=[-24.2, -33.6, 0], b=[24.2, -33.0, 9])); KOLL.append(dict(art='grenze', a=[-24.6, -33.6, 0], b=[-24, -18, 9])); KOLL.append(dict(art='grenze', a=[24, -33.6, 0], b=[24.6, -18, 9]))
def wehe(x, y, a, b, h, dreh=0, saat=0):
    """Schneewehe, flacher Hügel."""
    N = Netz('wehe'); n, m = 20, 6; R = [[(0, 0, h)]]; M = M_((x, y, 0), dreh)
    for j in range(1, m + 1):
        r = j / m; R.append([(math.cos(2 * math.pi * i / n) * a * r * (1 + .12 * noise.noise(Vector((math.cos(2 * math.pi * i / n) * 2, math.sin(2 * math.pi * i / n) * 2, saat)))), math.sin(2 * math.pi * i / n) * b * r * (1 + .15 * noise.noise(Vector((math.cos(2 * math.pi * i / n) * 2, math.sin(2 * math.pi * i / n) * 2, saat + 5)))), -.02 if j == m else h * (math.cos(r * math.pi / 2) ** 1.3) * (1 + .22 * noise.noise(Vector((i * .9, j * 1.3, saat))))) for i in range(n)])
    P = [[M @ Vector(p) for p in r] for r in R]; uv = lambda F: [(p.x, p.y) for p in F]
    for i in range(n): F = [P[0][0], P[1][i], P[1][(i + 1) % n]]; N.flaeche(F, 'schnee', uv(F), True)
    for j in range(1, m):
        for i in range(n): k = (i + 1) % n; F = [P[j][i], P[j + 1][i], P[j + 1][k], P[j][k]]; N.flaeche(F, 'schnee', uv(F), True)
    o = N.fertig(winkel=180); o.name = 'wehe'
    if h > .3: KOLL.append(dict(art='netz', ob=o.name, st='schnee'))
    return o
for i, q in enumerate(((-9.5, -19.3, 4.2, 1.5, .9, 0), (9.0, -19.4, 3.6, 1.4, .8, 0), (-22.2, -24, 2.2, 5.5, 1.0, 0), (22.4, -26, 2.0, 6, 1.1, 0), (-6, -32.1, 5, 1.3, .55, 0), (8, -32.2, 6, 1.2, .5, 0), (-14.6, -22.3, 1.5, 1.0, .28, 20), (14.5, -28.6, 2.2, 1.3, .30, 50), (-3.9, -20.9, .9, 1.6, .22, 0), (4.3, -21.2, 1.0, 1.8, .24, 0))): wehe(*q, saat=i * 3)
N = Netz('fahrbahn'); N.flaeche([(-3.1, -32.9, .012), (3.1, -32.9, .012), (3.1, -18.3, .012), (-3.1, -18.3, .012)], 'teer'); N.fertig(weld=False)
stell('covered_car', -9.3, -25.2, 64, rest=.5); container((11.0, -24.3, 0), 74, 'blau'); kisten(-3.9, -23.6, WAND, 12, 21); kisten(4.9, -26.8, STAPEL, 40, 22); sandsaecke((-15.6, -26.8, 0), 84, 4, 6, 9); sandsaecke((1.0, -23.2, 0), 4, 4, 6, 10)
for x, y, d in ((-13.0, -20.9, 88), (15.9, -22.0, 84), (6.1, -21.6, 20), (-6.6, -29.5, -10)): stell('concrete_road_barrier_02', x, y, d, rest=.10, st='beton')
for x, y in ((8.2, -28.9), (8.85, -28.6), (8.4, -28.1)): stell('Barrel_02', x, y, x * 30)
stell('exterior_aircon_unit', -12.4, -18.95, 0, 1.0, .3, teile=['~'], fest=False) if False else None
for x in (-5.6, 5.6): wandleuchte(x, -18.62, 4.3, 0, 260, WARM)
wandleuchte(10.86, -6.2, 3.1, -90, 130, WARM); fuell((8.2, -12.2, 8.4), 5, 7, 620, (1, .90, .78)); wandleuchte(-14.03, 3.9, 2.7, -90, 100, WARM); wandleuchte(11.24, -11.2, 3.0, -90, 210, WARM); wandleuchte(-17.3, -.97, 3.1, 180, 170, WARM)   # die letzten beiden: dunkle Containerseiten
for x in (-16.9, 16.9): wandleuchte(x, -18.35, 3.1, 0, 120, WARM)
schild('weststollen', (-19.2, -18.34, 3.85), 2.6, .42, 0); schild('bahnstollen', (19.2, -18.34, 3.85), 2.6, .42, 0)
for s in (-1, 1): strahler(s * 9.5 + 2, -30.8, (s * 6, -20, 2), 500, WARM, 180)

# ================================================================ Weststollen, Querstollen
WP = [(-G, -.02), (-G, 1.0)] + bogen() + [(G, 1.0), (G, -.02)]
def rippen(x, YY):
    for y in YY: o = rippe(y, WP); o.location.x += x; o.name = 'rippe'
rippen(-19.2, (-17.6, -14.0, -11.6, -7.4, -4.0, -1.2)); rippen(19.2, (-17.6, -14.6, -12.6, -8.4, -5.4, -3.2))
def kabel(x, z, y0, y1, s): o = kabelbahn(x, z, y0, y1, s); o.name = 'kabelbahn'; return o
kabel(-21.4, 2.02, -18.2, -.6, 1); [setattr(o, 'name', 'leitung') for o in leitung(-17.17, 2.08, -7.6, -.8)]; rohre([(-17.12, -18.2, 1.95), (-17.12, -11.4, 1.95)], .06, 3)
for y, an in ((-16, 1), (-12.4, 1), (-6.9, 0), (-2.6, 1)): stollenlampe(-19.2, y, 3.35, 250, an)
kisten(-20.55, -12.2, WAND, 88, 31); stell('old_military_crate', -18.1, -6.1, 80, rest=.4, teile=['crate_a', 'lid_a', 'loop_a', 'latch_a', 'cloth_a'], st='holz'); stell('wooden_military_crate', -17.85, -5.0, 92, 0, KR, st='holz'); stell('wooden_military_crate', -17.8, -5.05, 86, .46, KR, st='holz'); stell('ammo_box', -18.3, -4.2, 30, rest=.5, fest=False); stell('ammo_box', -18.5, -4.45, -20, rest=.5, fest=False)
stell('utility_box_02', -21.15, -3.6, 90); stell('utility_box_01', -21.15, -4.45, 90); stell('hand_truck', -17.6, -13.2, 200, rest=.35, fest=False, kipp=(10, 0)); wandleuchte(-21.38, -8.4, 2.35, 90, 14, ROT, True); stollenlampe(-14.2, -9.5, 2.6, 150, True, 0); schild('pfeil', (-17.03, -8.0, 1.75), .9, .45, -90)
schild('depot', (-21.37, -1.9, 1.72), 1.5, .44, 90); schild('lauf2', (-21.36, -10.2, 2.1), 1.3, 1.5, 90); schild('lauf', (-17.04, -15.4, 2.0), 1.2, 1.4, -90)

# ================================================================ Depot (Ziel A)
for x in (-24.6, -18.4):
    for y in (.9, 12.4): saeule(x, y, 6.4)
for y in (.9, 6.6, 12.4): traeger((-28, y, 5.9), (-14, y, 5.9), .34, .5)
def regal(x, y, dreh, saat):
    r = random.Random(saat); stell('steel_frame_shelves_01', x, y, dreh, gross=.1, rest=.5); m = M_((x, y, 0), dreh)
    for z in (.16, .80, 1.44):
        for dx in (-.30, .22):
            p = m @ Vector((dx, r.uniform(-.04, .04), z + .03)); k = r.random()
            if k < .34: stell('cardboard_box_01', p.x, p.y, dreh + 90 + r.uniform(-8, 8), p.z, .10, fest=False)
            elif k < .6: [stell('ammo_box', p.x + q, p.y, dreh + 90 + r.uniform(-9, 9), p.z, .5, fest=False) for q in (-.1, .05)]
            elif k < .82: stell('plastic_crate_02', p.x, p.y, dreh + r.uniform(-4, 4), p.z, .3, fest=False)
for i in range(4): regal(-27.66, 2.1 + i * 1.12, 90, i); regal(-26.9 + i * 1.12, 10.3, 0, 10 + i); regal(-26.9 + i * 1.12, 10.85, 180, 20 + i)
container((-17.35, 3.35, 0), 2, 'containergruen'); kisten(-21.6, 5.4, STAPEL + [(.94, .5, 0, 0), (.96, .48, 1, 0)], 8, 41); kisten(-23.0, .0, WAND, 0, 42); kisten(-25.6, 7.4, WAND, 92, 43); kisten(-20.2, 10.6, [(-.3, 0, 0, 0), (-.3, .55, 0, 0), (-.3, .25, 1, 3)], 90, 44)
steg(-18.2, 7.6, -14, 15, OB, [('x', 9.05, 15), ('y', -18.2, -14)], stuetz=[(-18.0, 7.8), (-18.0, 14.8)]); treppe((-24.0, 8.35, 0), -90, 5.8, 1.25, OB); gelaender_ = None
stell('hand_truck', -15.0, 12.2, 250, rest=.35, fest=False, kipp=(10, 0)); stell('industrial_storage_cart', -16.4, 13.4, 5, rest=.25); stell('medical_box', -14.9, 9.9, 20, OB, rest=.5, fest=False); kisten(-15.0, 13.6, [(0, 0, 0, 0), (0, .02, 1, 4)], 90, 45)
for o in [o for o in bpy.data.objects if o.name.startswith('ding_wooden_military_crate') and False]: pass
for x, y, an in ((-24.6, 3.8, 1), (-19.2, 3.8, 1), (-24.6, 9.6, 1), (-20.4, 12.6, 1)): hallenlampe(x, y, 6.38, 900, bool(an), (1, .78, .52))
fuell((-21, 7, 6.2), 12, 14, 900, (1, .84, .66)); wandleuchte(-27.97, 9.2, 3.0, 90, 30, ROT, True); wandleuchte(-14.03, 5.4, 3.1, -90, 26, ROT, True); wandleuchte(-21.3, 14.97, 3.05, 0, 30, ROT, True); stollenlampe(-16.1, 11.4, 6.38, 170, True, 90, WARM)
schild('A', (-27.96, 5.8, 3.9), 1.9, 2.4, 90); schild('A', (-20.6, 2.9, .006), 1.9, 2.3, 0, True); schild('rauchen', (-25.0, 14.96, 2.9), 2.0, .26, 0); schild('achtung', (-17.2, 14.96, 2.2), .6, .54, 0); schild('halle', (-14.04, 2.95, 3.35), 1.5, .6, -90); schild('lauf', (-23.2, -.965, 4.6), 1.9, 2.2, 180); schild('lauf2', (-27.96, 13.2, 4.6), 1.6, 2.4, 90)
kanal([(-27.2, -.9, 5.3), (-27.2, 14.9, 5.3)], .32); rohre([(-14.15, -.8, 5.2), (-14.15, 14.8, 5.2)], .06, 3, abstand=.16); rahmen((-12.4, 1.0, 0), 90, 2.72, 2.86); rahmen((-21.3, 15.3, 0), 0, 2.36, 2.56); rahmen((-12.2, 10.3, OB), 90, 1.62, 2.08, streifen=False)

# ================================================================ Bahnstollen
o = schienen(-33, 15) if False else None; N = Netz('schienen')
for x in (18.84, 19.56): N.strang([(x + .032, .002), (x + .032, .05), (x - .032, .05), (x - .032, .002)], [(0, -32.5, 0), (0, -1.2, 0)], ['rost', 'schiene', 'rost'])
for k in range(38): y = -32.2 + k * .82; N.kasten((18.5, y - .09, .0), (19.9, y + .09, .012), 'bretter', 'z')
o = N.fertig(weld=False); o.name = 'schienen'; kabel(21.4, 2.02, -18.2, -2.6, -1); [setattr(o, 'name', 'leitung') for o in leitung(17.17, 2.08, -8.8, -2.8)]
for y, an in ((-16.2, 1), (-13.2, 1), (-7.0, 1), (-4.2, 0)): stollenlampe(19.2, y, 3.35, 240, an)
def lore(x, y, dreh=0, st='rost'):
    """Kipplore auf dem Gleis."""
    N = Netz('lore'); P = [(-.62, 1.28), (-.60, .85), (-.34, .52), (.34, .52), (.60, .85), (.62, 1.28)]; l = .95
    for (a, b), (c, d) in zip(P, P[1:]): N.flaeche([(a, l, b), (a, -l, b), (c, -l, d), (c, l, d)], st); N.flaeche([(a * .95, -l, b), (a * .95, l, b), (c * .95, l, d + .03), (c * .95, -l, d + .03)], st)
    for s in (-1, 1): R = [(a, s * l, b) for a, b in P]; N.flaeche(R if s < 0 else list(reversed(R)), st); R = [(a, s * l * .96, b) for a, b in P]; N.flaeche(R if s > 0 else list(reversed(R)), st); N.rohr([(-.64, s * l, 1.28), (.64, s * l, 1.28)], .025, 'stahl', 6); N.rohr([(s * .63, -l, 1.28), (s * .63, l, 1.28)], .025, 'stahl', 6)
    N.kasten((-.40, -1.1, .30), (-.30, 1.1, .44), 'grau'); N.kasten((.30, -1.1, .30), (.40, 1.1, .44), 'grau'); [N.kasten((-.40, q - .05, .30), (.40, q + .05, .54), 'grau') for q in (-.7, .7)]; [rad(N, (s * .36, q, .21), .17, .09, st='stahl', felge='stahl') for s in (-1, 1) for q in (-.5, .5)]
    o = setz(N.fertig(weld=False), (x, y, 0), dreh); o.name = 'lore'; koll((-.64, -1.05, 0), (.64, 1.05, 1.3), (x, y, 0), dreh); return o
lore(19.2, -12.0); lore(19.2, -5.2); lore(19.2, -27.0); kisten(20.7, -9.0, [(0, 0, 0, 0), (0, .02, 1, 3)], 90, 51); stell('Barrel_01', 17.6, -6.4); stell('Barrel_02', 17.55, -7.0); stell('cement_bag', 20.9, -15.4, 90, fest=False); stell('cement_bag', 20.85, -15.35, 84, .17, fest=False); stell('cement_bag', 20.9, -14.7, 92, fest=False)
stollenlampe(13.8, -10.5, 2.6, 150, True, 0); wandleuchte(21.38, -10.4, 2.35, -90, 14, ROT, True); schild('kraftwerk', (17.04, -3.7, 1.72), 1.9, .36, 90); schild('pfeil', (21.36, -8.9, 1.75), .9, .45, -90); schild('lauf2', (21.36, -13.3, 2.1), 1.3, 1.5, -90)

# ================================================================ Kraftwerk (Ziel B)
generator((20.9, 5.6, -1.3)); generator((25.1, 5.6, -1.3)); treppe((23, 3.4, -1.3), 180, 2.4, 1.2, 1.3, ''); treppe((23, 8.6, -1.3), 0, 2.4, 1.2, 1.3, '')
for P in ([(18.4, 1, 0), (22.3, 1, 0)], [(23.7, 1, 0), (27.6, 1, 0), (27.6, 11, 0), (23.7, 11, 0)], [(22.3, 11, 0), (18.4, 11, 0), (18.4, 7.4, 0)], [(18.4, 4.6, 0), (18.4, 1, 0)]): N = Netz('gelaender'); gelaender(N, P); N.fertig(weld=False).name = 'gelaender'; gel_koll(P)
steg(16.0, 3.9, 16.0, 3.9, 0) if False else None
steg(14, 12.5, 30, 15, OB, [('y', 14, 27.5)], stuetz=[(14.3, 12.7), (18.6, 12.7), (24.4, 12.7)]); steg(27.5, 4.6, 30, 12.5, OB, [('x', 4.6, 12.5), ('y', 27.5, 28.1), ('y', 29.5, 30)], stuetz=[(27.7, 4.9), (27.7, 12.3)]); treppe((28.8, -1.2, 0), 0, 5.8, 1.3, OB)
schaltschraenke((14.62, 9.4, 0), 90, 5); schaltschraenke((24.5, -2.4, 0), 180, 4); pult((16.4, 8.9, 0), -90, 1, ('welle', 'text')); stell('GreenChair_01', 17.5, 8.9, -80, rest=.5)
kisten(16.3, -.9, STAPEL, 95, 61); kisten(15.4, 6.9, [(0, 0, 0, 0), (0, .02, 1, 5)], 90, 62); stell('metal_tool_chest', 21.4, 12.0, 10, rest=.35); stell('tool_cart', 24.6, 13.6, 92, rest=.3); stell('Barrel_01', 29.4, 13.9); stell('Barrel_01', 28.8, 14.3, 40); stell('small_lpg_tank', 29.4, 2.2, rest=.3, fest=False); stell('korean_fire_extinguisher_01', 14.3, 1.2, 90, rest=.3, fest=False)
sandsaecke((19.0, 13.4, 0), 88, 3, 6, 12)
for y in (.9, 7.0, 12.8): traeger((14, y, 6.9), (30, y, 6.9), .34, .5)
for x in (18, 23, 28):
    for y in (-1.0, 3.9, 9.9): roehre(x, y, 7.34, 330, 0, KALT, not (x == 28 and y == -1.0))
roehre(21, 14.0, OB - .2, 90, 0); roehre(26, 14.0, OB - .2, 90, 0); wandleuchte(29.97, 9.0, 2.6, -90, 30, (1, .6, .2))
kanal([(22.9, -2.9, 6.3), (22.9, 12.2, 6.3)], .36); rohre([(29.85, -2.8, 2.6), (29.85, 14.8, 2.6)], .09, 4, 'zink', .24); rohre([(14.15, -2.8, 5.6), (14.15, 14.8, 5.6)], .06, 3)
schild('B', (29.96, 5.6, 4.9 + .7), 1.7, 2.1, -90); schild('B', (16.2, 2.6, .006), 1.9, 2.3, 0, True); schild('strom', (14.04, 13.6, 2.6), .7, .62, 90); schild('strom', (27.0, -2.96, 2.9), .7, .62, 180); schild('halle', (14.04, 6.6, 3.0), 1.5, .6, 90); schild('kraftwerk', (20.6, 14.96, 5.8), 3.4, .62, 0); schild('oel', (17.1, 11.4, .006), 1.7, 1.1, 30, True)
rahmen((12.4, 3.8, 0), 90, 3.3, 3.24); rahmen((21.7, 15.3, 0), 0, 2.36, 2.56); rahmen((16.5, 15.3, OB), 0, 1.62, 2.08, streifen=False); rahmen((19.2, -2.9, 0), 0, 4.0, 3.05) if False else None

# ================================================================ Nordgang
def schott(x, y0, y1):
    """Querwand im Nordgang mit Durchgang von y0 bis y1."""
    N = Netz('schott'); a, b = 20.6, 25.0
    for p, q in ((a, y0), (y1, b)):
        if q - p > .05: N.kasten((x - .16, p, 0), (x + .16, q, 3.2), 'beton', 'zZ'); koll((x - .16, p, 0), (x + .16, q, 3.2), st='beton')
    N.kasten((x - .16, y0, 2.15), (x + .16, y1, 3.2), 'beton'); koll((x - .16, y0, 2.15), (x + .16, y1, 3.2), st='beton'); N.fertig(fase=.015).name = 'schott'; rahmen((x, (y0 + y1) / 2, 0), 90, y1 - y0 - .06, 2.12, tief=.38)
schott(-11.9, 22.9, 24.4); schott(11.9, 21.2, 22.7)
for x in (-20.6, -16, -8, -3.4, 3.4, 8, 15.4, 20.0): stollenlampe(x, 22.8, 2.9, 270, x != 8, 0)
o = kabelbahn(0, 2.02, -23.4, 24.4, -1); o.name = 'kabelbahn'; o.matrix_world = Matrix(((0, 1, 0, 0), (1, 0, 0, 24.68), (0, 0, 1, 0), (0, 0, 0, 1))) @ Matrix.Scale(1, 4); rohre([(-23.2, 20.98, 1.96), (-2.6, 20.98, 1.96)], .06, 3); rohre([(2.6, 20.98, 1.96), (20.2, 20.98, 1.96)], .06, 3)
kisten(-8.8, 21.7, WAND, 2, 71); kisten(-16.8, 23.9, WAND, 1, 72); kisten(8.9, 23.9, WAND, -2, 73); kisten(16.2, 21.7, [(0, 0, 0, 0), (0, .02, 1, 5)], 0, 74); stell('wooden_crate_01', 1.6, 24.3, 5, rest=.5, fest=False, st='holz'); stell('utility_box_02', -14, 24.45, 0); stell('utility_box_01', 14.2, 24.45, 0); stell('metal_trash_can', 23.2, 24.1, 0, rest=.3, teile=['can'], fest=False); stell('korean_fire_extinguisher_01', -2.9, 21.15, 180, rest=.3, fest=False)
for x, t, d in ((-3.6, 'kommando', 0), (-19.0, 'depot', 180), (18.6, 'kraftwerk', 180), (7.6, 'unterkunft', 0)): schild(t, (x, 24.66 if d == 0 else 20.94, 1.72), 1.9, .34, d)
notaus(5.5, 24.62, 2.62, 0); notaus(-5.5, 24.62, 2.62, 0); rahmen((0, 19.4, 0), 0, 4.1, 2.86); rahmen((-5.5, 26.4, 0), 0, 1.6, 2.28, streifen=False); rahmen((5.5, 26.4, 0), 0, 1.6, 2.28, streifen=False)

# ================================================================ Unterkunft (Start der Verteidigung)
for i, x in enumerate((-7.9, -5.6, -3.3, 3.3, 5.6, 7.9)): bett((x, 35.2, 0))
spinde((-8.72, 31.0, 0), 90, 5); spinde((8.72, 31.0, 0), -90, 5); stell('metal_office_desk', -.0, 32.2, 0, rest=.5); stell('classic_laptop', .35, 32.25, 0, .79, .2, fest=False); stell('vintage_radio_transceiver', -.5, 32.2, 0, .79, .25, fest=False); [stell('GreenChair_01', x, y, d, rest=.5, fest=False) for x, y, d in ((-.5, 31.2, 185), (.6, 33.2, 10))]
for x in (-3.2, 3.2): saeule(x, 30.6, 3.4, .46)
for x, y, an in ((-5, 31, 1), (0, 32.2, 1), (5, 31, 1)): stollenlampe(x, y, 3.38, 330, bool(an), 0)
fuell((0, 32, 3.3), 15, 7, 420, (1, .88, .72))
stell('wooden_military_crate', -8.1, 28.2, 90, 0, KR, st='holz'); stell('wooden_military_crate', 8.0, 28.3, 88, 0, KR, st='holz'); stell('drawer_cabinet', 1.6, 27.72, 180, rest=.15); stell('drawer_cabinet', -1.6, 27.72, 180, rest=.15); stell('wall_clock', 0, 36.36, 0, 2.5, .5, fest=False); schild('anlage', (0, 36.36, 1.9), 2.6, .74, 0); schild('zahl7', (0, 29.4, .006), 1.9, 1.4, 180, True); stell('old_gas_mask', -8.2, 28.1, 120, .62 + .0, .3, fest=False); rohre([(-8.9, 36.2, 2.95), (8.9, 36.2, 2.95)], .05, 2)

# ================================================================ Kommandoraum, Flure oben
lagewand((0, 25.48, OB + 1.78), 0, 4.2, 2.36); pult((-2.3, 20.35, OB), 180, 3); pult((2.3, 20.35, OB), 180, 3, ('text2', 'kamera', 'radar', 'welle', 'text')); pult((0, 23.1, OB), 0, 2, ('kamera', 'text', 'radar', 'welle')); schaltschraenke((6.94, 24.0, OB), -90, 3); [stell('GreenChair_01', x, y, d, OB, .5, fest=False) for x, y, d in ((-2.6, 21.5, 10), (2.5, 21.45, -15), (.4, 22.1, 200))]
licht_flaeche((0, 25.2, OB + 1.8), (0, -1, -.1), 4.0, 2.2, 95, (.30, .95, .92)); licht_flaeche((-2.3, 20.7, OB + 1.25), (0, 1, .5), 3.4, .4, 26, (.55, .95, .75)); licht_flaeche((2.3, 20.7, OB + 1.25), (0, 1, .5), 3.4, .4, 26, (.95, .75, .45)); roehre(-4.6, 23.4, OB + 3.06, 60, 0, WARM, True, 1); roehre(4.6, 21.6, OB + 3.06, 60, 0, WARM, True, 1)
N = Netz('fenster'); [N.kasten((x - .04, 18.0, OB + 1.02), (x + .04, 18.1, OB + 2.7), 'grau') for x in (-5.16, -2.6, 0, 2.6, 5.16)]; N.kasten((-5.2, 17.95, OB + 1.0), (5.2, 18.2, OB + 1.06), 'grau'); N.fertig(fase=.006).name = 'rahmen'; [koll((x - .05, 18.0, OB + 1.0), (x + .05, 18.1, OB + 2.7)) for x in (-2.6, 0, 2.6)]
schild('kommando', (-10.17, 19.2, OB + 1.7), 1.5, .27, 90); stollenlampe(-9.25, 20.9, OB + 2.18, 90, True, 90) if False else roehre(-9.25, 20.2, OB + 2.16, 50, 90, WARM, True, 1); roehre(11.6, 21.1, OB + 2.16, 70, 0, KALT, True, 1); roehre(16.5, 18.2, OB + 2.16, 60, 90, KALT, True, 1); wandleuchte(8.0, 21.97, OB + 1.8, 0, 10, ROT, True); stell('metal_office_desk', 13.2, 21.5, 0, OB, .5); stell('cardboard_box_01', 13.6, 21.5, 20, OB + .79, .12, fest=False)
