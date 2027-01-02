"""Bauteile der Festung: Stollen, Kaverne, Fels, Türen, Leitungen, Lampen."""
from werk import *
from mathutils import noise

def grundstoffe():
    stoff('beton', 'concrete_wall_009', 2.4, (.80, .79, .76), (1.05, 0))
    stoff('decke', 'concrete_layers_02', 3.0, (.80, .80, .80))
    stoff('farbe', 'painted_concrete', 2.2, (.66, .80, .74), (.85, 0))
    stoff('streifen', 'painted_concrete_02', 2.0, (.55, .55, .56), (.9, 0))
    stoff('gelb', 'painted_concrete_02', 2.0, (3.2, 2.1, .25), (1, 0))
    stoff('boden', 'hangar_concrete_floor', 3.0, (1.9, 1.85, 1.75), (.9, 0), nass=1)
    stoff('bodenrand', 'concrete_floor_worn_001', 2.0, (.62, .60, .57), (.9, 0), nass=1)
    stoff('halle', 'garage_floor', 4.0, (.50, .52, .55), (.62, 0), nass=.55)
    stoff('fels', 'marble_cliff_05', 11.0, (.60, .62, .66), (1, 0), normal=1.6, fein=('rock_boulder_dry', 2.6))   # grosse Wand aus dem Scan, aus der Nähe feines Gestein
    stoff('stahl', 'metal_plate_02', 1.5, (.9, .95, 1), (1, 0), 1.0)
    stoff('riffel', 'riffel', .8, (.92, .95, 1.0), (1, .0), None, 1.1)
    stoff('schiene', None, 1, (.42, .40, .38), (0, .28), 1.0)
    stoff('zink', None, 1, (.46, .47, .48), (0, .42), 1.0)
    stoff('rost', 'rusty_metal_02', 1.2, (.55, .42, .34), (1.1, .1), .3)
    stoff('lack', 'green_metal_rust', 1.6, (1.15, 1.2, 1.0), (1, .05), 0.0)
    stoff('kabel', None, 1, (.018, .018, .02), (0, .5), 0)
    stoff('kabelrot', None, 1, (.30, .03, .02), (0, .45), 0)
    stoff('glut', None, 1, (0, 0, 0), (0, 1), 0, glut=(1, .90, .76), staerke=30)
    stoff('glutrot', None, 1, (0, 0, 0), (0, 1), 0, glut=(1, .10, .03), staerke=30)
    stoff('glutkalt', None, 1, (0, 0, 0), (0, 1), 0, glut=(.80, .92, 1), staerke=60)

G, K, H = 2.2, 1.9, 1.45
def bogen(g=G, k=K, h=H, n=16): return [(-g * math.cos(math.pi * i / n), k + h * math.sin(math.pi * i / n)) for i in range(n + 1)]

def stollen(y0, y1, schnitt=1.3):
    N = Netz('stollen'); B = bogen(); P = [(-G, 0), (-G, .10), (-G, 1.22), (-G, 1.29)] + B + [(G, 1.29), (G, 1.22), (G, .10), (G, 0)]
    m = ['streifen', 'farbe', 'streifen', 'beton'] + ['decke'] * (len(B) - 1) + ['beton', 'streifen', 'farbe', 'streifen']; n = max(1, round((y1 - y0) / schnitt)); W = [(0, y0 + (y1 - y0) * i / n, 0) for i in range(n + 1)]; N.strang(P, W, m)
    F = [(G, 0), (1.95, 0), (1.95, -.11), (1.72, -.11), (1.72, 0), (.36, 0), (.36, -.045), (.268, -.045), (.228, -.045), (.228, 0), (-.228, 0), (-.228, -.045), (-.268, -.045), (-.36, -.045), (-.36, 0), (-G, 0)]
    N.strang(F, W, ['bodenrand'] * 4 + ['boden', 'boden', None, 'boden', 'boden', 'boden', 'boden', 'boden', None, 'boden', 'boden'], glatt=False); return N.fertig()

def schienen(y0, y1):
    N = Netz('schienen')
    for x in (.30, -.30): N.strang([(x + .032, -.045), (x + .032, .006), (x + .024, .014), (x - .024, .014), (x - .032, .006), (x - .032, -.045)], [(0, y0, 0), (0, y1, 0)], ['rost', 'schiene', 'schiene', 'schiene', 'rost'])
    return N.fertig(weld=False)

def rippe(y, P, b=.42, t=.085, st='beton', fase=.012):
    N = Netz('rippe'); N.strang([(-t, -b / 2), (.01, -b / 2), (.01, b / 2), (-t, b / 2)], [(x, y, z) for x, z in P], [st, None, st, st], zu=True, oben=(0, 1, 0), glatt=False); return N.fertig(fase=fase)

def gitterrost(x0, x1, y0, y1, z=0, st='zink'):
    N = Netz('rost'); n = round((y1 - y0) / .045)
    for i in range(n): y = y0 + (i + .5) * (y1 - y0) / n; N.kasten((x0, y - .004, z - .03), (x1, y + .004, z), st, 'xXz')
    for x in (x0, x1): N.kasten((x - .006, y0, z - .035), (x + .006, y1, z + .001), st, 'yYz')
    return N.fertig(weld=False)

def kabelbahn(x, z, y0, y1, seite=1, breit=.24, kabel=6):
    """Gelochte Rinne an der Wand mit losen Kabeln; seite = Richtung weg von der Wand."""
    N = Netz('kabelbahn'); a, b = (x, x + seite * breit) if seite > 0 else (x - breit, x)
    N.kasten((a, y0, z), (b, y1, z + .006), 'zink'); N.kasten((a, y0, z), (a + .004, y1, z + .06), 'zink'); N.kasten((b - .004, y0, z), (b, y1, z + .06), 'zink'); y = y0 + .7
    while y < y1: N.kasten((a - .0, y - .02, z - .05), (b, y + .02, z), 'zink'); N.kasten((x - .004, y - .03, z - .2), (x + seite * .03 if seite > 0 else x + .004, y + .03, z), 'zink') if seite > 0 else N.kasten((x - .03, y - .03, z - .2), (x + .004, y + .03, z), 'zink'); y += 1.55
    for k in range(kabel):
        r = random.choice((.009, .012, .016, .02)); c = a + .03 + (breit - .06) * (k + .5) / kabel; W = []; n = round((y1 - y0) / .9)
        for i in range(n + 1): W.append((c + random.uniform(-.014, .014), y0 + (y1 - y0) * i / n, z + .008 + r + random.uniform(0, .012)))
        N.rohr(W, r, 'kabelrot' if k == kabel - 1 else 'kabel', 6)
    return N.fertig(weld=False)

def leitung(x, z, y0, y1, teil='pipe02', lang=1.95):
    """Gusseiserne Flanschrohre hintereinander (Modell liegt danach längs Y)."""
    n = round((y1 - y0) / lang); aus = []
    for i in range(n): aus.append(modell('modular_industrial_pipes_01', [teil], (x, y0 + i * lang, z), (-90, 0, 0), name='leitung'))
    return aus

def lampe(y, x=0, z=3.35, watt=70, an=True, farbe=(1, .90, .76), dreh=90):
    modell('caged_hanging_light', None, (x, y, z), (0, 0, dreh), rest=.22, name='lampe')
    if an:
        N = Netz('roehre'); q = Vector((0, 1, 0)) if dreh == 90 else Vector((1, 0, 0))
        for s in (-.055, .055): d = Vector((s, 0, 0)) if dreh == 90 else Vector((0, s, 0)); c = Vector((x, y, z - .655)) + d; N.rohr([c - q * .5, c + q * .5], .013, 'glut', 6)
        o = N.fertig(weld=False); o.visible_diffuse = False; o.visible_shadow = False; licht_flaeche((x, y, z - .70), (0, 0, -1), .2 if dreh == 90 else 1.05, 1.05 if dreh == 90 else .2, watt, farbe); licht_punkt((x, y, z - .55), watt * .10, farbe, .1)

def wandlampe(ort, dreh, watt=12, farbe=(1, .55, .2)):
    modell('industrial_wall_lamp', None, ort, (0, 0, dreh), name='wandlampe'); r = Matrix.Rotation(math.radians(dreh), 4, 'Z') @ Vector((0, -.11, 0)); licht_punkt(Vector(ort) + r * 1.35, watt, farbe, .05)

def panzertuer(ort, dreh=0, auf=0, b=1.0, h=2.0, schrift=None):
    """Gas- und druckdichte Stahltür mit Zarge, Hebeln und Rad. Front zeigt nach -Y."""
    N = Netz('zarge'); d = .16
    N.kasten((-b / 2 - .16, -.07, -.02), (-b / 2, d, h + .16), 'stahl', 'Yz'); N.kasten((b / 2, -.07, -.02), (b / 2 + .16, d, h + .16), 'stahl', 'Yz'); N.kasten((-b / 2, -.07, h), (b / 2, d, h + .16), 'stahl', 'Y'); N.kasten((-b / 2, -.07, -.02), (b / 2, d, .035), 'stahl', 'Yz')
    for z in (.3, .8, 1.3, 1.8):
        for s in (-1, 1): N.rohr([(s * (b / 2 + .08), -.07, z), (s * (b / 2 + .08), -.088, z)], .016, 'zink', 6, enden=True)
    o = N.fertig(fase=.008); T = Netz('blatt'); w = b + .07; T.kasten((-w / 2, -.145, .0), (w / 2, -.075, h + .05), 'lack')
    T.kasten((-w / 2 + .12, -.16, .14), (w / 2 - .12, -.145, .92), 'lack', 'Y'); T.kasten((-w / 2 + .12, -.16, 1.06), (w / 2 - .12, -.145, h - .1), 'lack', 'Y')
    for z in (.22, h / 2, h - .2): T.kasten((-w / 2 - .09, -.15, z - .07), (-w / 2 + .05, -.07, z + .07), 'stahl'); T.rohr([(-w / 2 - .06, -.11, z - .09), (-w / 2 - .06, -.11, z + .09)], .028, 'zink', 8, enden=True)
    for z in (.35, h - .35): T.rohr([(w / 2 - .10, -.20, z - .13), (w / 2 - .10, -.20, z + .13)], .017, 'zink', 8, enden=True); T.rohr([(w / 2 - .10, -.145, z), (w / 2 - .10, -.215, z)], .024, 'zink', 8, enden=True)
    c = Vector((.0, -.235, 1.0)); ring = [c + Vector((math.cos(a) * .17, 0, math.sin(a) * .17)) for a in (2 * math.pi * k / 18 for k in range(19))]; T.rohr(ring, .014, 'kabelrot', 6)
    for a in range(5): q = Vector((math.cos(a * 1.2566), 0, math.sin(a * 1.2566))) * .17; T.rohr([c, c + q], .009, 'zink', 5)
    T.rohr([c + Vector((0, .09, 0)), c - Vector((0, .012, 0))], .03, 'zink', 10, enden=True); t = T.fertig(fase=.006)
    M = Matrix.Translation(ort) @ Matrix.Rotation(math.radians(dreh), 4, 'Z'); o.matrix_world = M
    t.matrix_world = M @ Matrix.Translation((-w / 2 - .06, -.11, 0)) @ Matrix.Rotation(math.radians(-auf), 4, 'Z') @ Matrix.Translation((w / 2 + .06, .11, 0)); return o, t

def fels(P, y0, y1, fein=.45, tief=.35, st='fels', saat=0):
    """Gesprengter Fels entlang eines Bogens: Punkte P (x, z), nach aussen ausgebeult."""
    Q_ = []; 
    for a, b in zip(P, P[1:]):
        l = math.dist(a, b); n = max(1, round(l / fein)); Q_ += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    Q_.append(P[-1]); ny = max(2, round((y1 - y0) / fein)); M = []; um = [0]
    for i in range(1, len(Q_)): um.append(um[-1] + math.dist(Q_[i], Q_[i - 1]))
    cz = sum(p[1] for p in Q_) / len(Q_)
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny; R = []; rand = min(1, min(j, ny - j) / 2)
        for i, (x, z) in enumerate(Q_):
            a = Q_[max(i - 1, 0)]; b = Q_[min(i + 1, len(Q_) - 1)]; t = Vector((b[0] - a[0], b[1] - a[1])).normalized(); n = Vector((-t.y, t.x)); n = n if n.x * x + n.y * (z - cz) > 0 else -n; p = Vector((x * .55, y * .55, z * .55 + saat))
            d = noise.multi_fractal(p, .9, 2.1, 5) * .5 + abs(noise.noise(p * 2.3)) * .5; d = (d * tief) * rand; R.append(Vector((x + n.x * d, y + noise.noise(p * 3) * .08 * rand, max(z + n.y * d, -.03))))
        M.append(R)
    N = Netz('fels')
    for j in range(ny):
        for i in range(len(Q_) - 1): y = [y0 + (y1 - y0) * k / ny for k in (j, j + 1)]; N.flaeche([M[j][i], M[j + 1][i], M[j + 1][i + 1], M[j][i + 1]], st, [(y[0], um[i]), (y[1], um[i]), (y[1], um[i + 1]), (y[0], um[i + 1])], True)
    return N.fertig(winkel=180)

def stirnwand(Pi, Pa, y, st='beton', richtung=-1):
    """Wand mit Öffnung: zwischen innerem und äusserem Bogen (gleich viele Punkte)."""
    N = Netz('stirn')
    for i in range(len(Pi) - 1):
        q = [(Pi[i][0], y, Pi[i][1]), (Pi[i + 1][0], y, Pi[i + 1][1]), (Pa[i + 1][0], y, Pa[i + 1][1]), (Pa[i][0], y, Pa[i][1])]; N.flaeche(q if richtung < 0 else list(reversed(q)), st)
    return N.fertig()
