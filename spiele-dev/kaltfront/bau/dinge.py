"""Selbst gebaute Dinge: Flugzeug, Treppen, Stege, Geländer, Container, Generatoren, Pulte, Betten, Tore, Kran, Sandsäcke, Schilder.
Alles in Metern. Jede Funktion baut am Ort (x, y, z) mit Drehung in Grad und meldet ihre festen Körper an KOLL."""
from teile import *
import json as _json
FELD = _json.load(open(os.path.join(Q, 'tex', 'anzeigen', 'felder.json'))); SCHILD = _json.load(open(os.path.join(Q, 'tex', 'schilder', 'felder.json')))
KOLL = []   # feste Körper: dict(art='kasten'|'keil'|'prisma', m=4x4, ..., st='beton')

def dingstoffe():
    stoff('jet', 'blech', 3.0, (.50, .53, .56), (.95, 0), 0.0); stoff('jetdunkel', 'blech', 3.0, (.20, .22, .24), (1, .02), 0.0); stoff('maschine', 'blech', 2.2, (.10, .36, .34), (.85, 0), 0.0); stoff('maschinehell', 'blech', 2.2, (.62, .62, .56), (.9, 0), 0.0)
    stoff('blau', 'blue_metal_plate', 2.0, (1.2, 1.2, 1.2), (1, 0)); stoff('containerrot', 'rusty_painted_metal', 2.4, (.72, .62, .60), (1, 0)); stoff('containergruen', 'green_metal_rust', 2.4, (1.0, 1.15, 1.05), (1, .05), 0.0)
    stoff('kachel', None, 1, (.60, .63, .60), (0, .22), 0); stoff('schnee', 'schnee', 4.0, (.98, .99, 1.0), (1, 0), 0.0, 1.0); stoff('teer', 'asphalt_snow', 4.0, (.55, .57, .60), (1, 0), 0.0)
    stoff('sack', 'hessian_230', .42, (.50, .49, .40), (1, 0), 0.0, 1.5); stoff('decken', 'rough_linen', .6, (.42, .38, .17), (1, 0), 0.0); stoff('kissen', 'rough_linen', .6, (1.1, .95, .78), (1, 0), 0.0); stoff('sperrholz', 'plywood', 1.6, (1.0, .95, .85), (1, 0), 0.0); stoff('bretter', 'wood_planks_grey', 1.4, (1.5, 1.35, 1.15), (1, 0), 0.0)
    stoff('gummi', None, 1, (.022, .022, .024), (0, .75), 0); stoff('kanzel', None, 1, (.006, .009, .012), (0, .05), 0.0); stoff('chrom', None, 1, (.62, .62, .60), (0, .16), 1.0); stoff('messing', None, 1, (.62, .42, .16), (0, .3), 1.0); stoff('rotlack', None, 1, (.42, .025, .02), (0, .34), 0); stoff('dunkel', None, 1, (.012, .013, .014), (0, .6), 0); stoff('grau', None, 1, (.26, .28, .28), (0, .45), 0); stoff('creme', None, 1, (.50, .47, .38), (0, .42), 0); stoff('gelblack', None, 1, (.72, .44, .03), (0, .38), 0); stoff('plane', 'rough_linen', .5, (.20, .22, .11), (1, 0), 0.0); stoff('glasaus', None, 1, (.20, .22, .22), (0, .12), 0)
    stoff('anzeigen', 'anzeigen', 1, (1, 1, 1), (1, 0), 0.0, glutbild=6.0); stoff('schilder', 'schilder', 1, (.85, .85, .85), (1, 0), 0.0, alpha=True)

def M_(ort, dreh=0): return Matrix.Translation(ort) @ Matrix.Rotation(math.radians(dreh), 4, 'Z')
def setz(o, ort, dreh=0): o.matrix_world = M_(ort, dreh); return o
def koll(a, b, ort=(0, 0, 0), dreh=0, st='metall', neig=None):
    """Fester Kasten von a bis b (lokal), gesetzt an ort mit Drehung; neig = weitere Drehmatrix."""
    a, b = Vector(a), Vector(b); m = M_(ort, dreh); m = m @ neig if neig else m; KOLL.append(dict(art='kasten', m=[list(r) for r in m], a=list(a), b=list(b), st=st))
def rampe(l, b, h, ort, dreh=0, st='metall', dick=.3):
    """Schiefe Ebene: lokal von (0,0,0) nach (0,l,h), Breite b."""
    KOLL.append(dict(art='rampe', m=[list(r) for r in M_(ort, dreh)], l=l, b=b, h=h, dick=dick, st=st))

def tafel(N, P, feld, st='anzeigen'):
    """Viereck (unten links, unten rechts, oben rechts, oben links) mit einem Ausschnitt der Bildtafel."""
    u0, v0, u1, v1 = (FELD if st == 'anzeigen' else SCHILD)[feld]; N.flaeche(P, st, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

def schild(feld, ort, breit, hoch, dreh=0, boden=False, name='schild', kipp=0):
    """Aufgemalte Schrift. Ohne boden: an der Wand, Vorderseite zeigt nach -Y (dreh=0). boden: liegt, Oberkante nach +Y."""
    N = Netz(name); b, h = breit / 2, hoch / 2; P = [(-b, -h, 0), (b, -h, 0), (b, h, 0), (-b, h, 0)] if boden else [(-b, 0, -h), (b, 0, -h), (b, 0, h), (-b, 0, h)]; tafel(N, P, feld, 'schilder'); o = N.fertig(weld=False); o.name = name; o.matrix_world = M_(ort, dreh) @ Matrix.Rotation(math.radians(kipp), 4, 'X'); return o

def loft(N, ringe, st, zu=(True, True), glatt=True, uvl=1.0, naht=None):
    """Haut über Ringe (gleich viele Punkte, gegen den Uhrzeigersinn gegen die Laufrichtung gesehen)."""
    n = len(ringe[0]); R = [[Vector(p) for p in r] for r in ringe]; lauf = [0.0]
    for a, b in zip(R, R[1:]): lauf.append(lauf[-1] + (sum(a, Vector()) / n - sum(b, Vector()) / n).length)
    for i, (a, b) in enumerate(zip(R, R[1:])):
        ua = [0.0]; ub = [0.0]
        for j in range(n): ua.append(ua[-1] + (a[(j + 1) % n] - a[j]).length); ub.append(ub[-1] + (b[(j + 1) % n] - b[j]).length)
        ma, mb = ua[-1] / 2, ub[-1] / 2; e = st if isinstance(st, str) else st[i]
        for j in range(n):
            k = (j + 1) % n; P = [a[j], b[j], b[k], a[k]]; uv = [(ua[j] - ma, lauf[i] * uvl), (ub[j] - mb, lauf[i + 1] * uvl), (ub[j + 1] - mb, lauf[i + 1] * uvl), (ua[j + 1] - ma, lauf[i] * uvl)]
            if (P[0] - P[3]).length < 1e-5: P, uv = P[:3], uv[:3]
            elif (P[1] - P[2]).length < 1e-5: P, uv = [P[0], P[1], P[3]], [uv[0], uv[1], uv[3]]
            N.flaeche(P, e, uv, glatt)
    if zu[0]: N.flaeche(R[0], st if isinstance(st, str) else st[0])
    if zu[1]: N.flaeche(list(reversed(R[-1])), st if isinstance(st, str) else st[-1])

def oval(y, b, zo, zu_, mz, n=20, ex=2.4, x=0):
    """Querschnitt: halbe Breite b, oben zo, unten zu_ um die Mitte mz; gegen den Uhrzeigersinn gegen +Y gesehen."""
    P = []
    for i in range(n):
        a = 2 * math.pi * i / n + math.pi / n; c, s = math.cos(a), math.sin(a); r = (abs(c) ** ex + abs(s) ** ex) ** (-1 / ex); P.append((x + c * r * b, y, mz + s * r * (zo if s > 0 else zu_)))
    return P

def rad(N, c, r, b, achse='x', st='gummi', felge='grau'):
    """Rad mit Reifenwulst und Felge um die Achse."""
    pr = [(-b / 2, r * .58), (-b / 2, r * .86), (-b * .36, r), (b * .36, r), (b / 2, r * .86), (b / 2, r * .58)]; n = 18; c = Vector(c)
    def p(a, q): u, w = math.cos(a) * q[1], math.sin(a) * q[1]; return c + (Vector((q[0], u, w)) if achse == 'x' else Vector((u, q[0], w)))
    for i in range(n):
        a, e = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for q, t in zip(pr, pr[1:]): P = [p(a, q), p(e, q), p(e, t), p(a, t)]; N.flaeche(P if achse == 'y' else list(reversed(P)), st, [(0, 0), (1, 0), (1, 1), (0, 1)], True)
    for s, k in ((-1, 0), (1, 5)):
        P = [p(2 * math.pi * i / n, (s * b * .38, r * .6)) for i in range(n)]; N.flaeche(P if (s > 0) == (achse == 'x') else list(reversed(P)), felge); nb = [p(2 * math.pi * i / 8, (s * b * .47, r * .2)) for i in range(8)]; N.flaeche(nb if (s > 0) == (achse == 'x') else list(reversed(nb)), 'chrom')

def jet(ort=(0, 0, 0), dreh=0):
    """Abgestellter Abfangjäger, eigener Entwurf: 14,6 m lang, 9 m breit. Nase zeigt nach -Y."""
    N = Netz('jet'); mz = 2.02; Z = [(-7.3, .025, .02, .02, -.10), (-7.0, .12, .10, .10, -.08), (-6.5, .24, .21, .21, -.06), (-5.6, .41, .36, .36, -.02), (-4.7, .54, .50, .46, .02), (-3.6, .64, .60, .56, .05), (-2.4, .74, .66, .62, .06), (-1.2, .86, .70, .68, .06), (.2, 1.0, .72, .70, .06), (1.8, 1.06, .72, .70, .06), (3.4, 1.0, .68, .66, .05), (4.8, .84, .60, .60, .03), (5.8, .68, .54, .54, .02), (6.35, .60, .50, .50, 0)]
    loft(N, [oval(y, b, o, u, mz + d) for y, b, o, u, d in Z], ['jetdunkel', 'jetdunkel'] + ['jet'] * 11, (True, False))
    D = [(6.35, .60, .50), (6.35, .54, .46), (6.9, .48, .42), (7.25, .44, .385), (7.25, .40, .35), (6.7, .43, .38), (6.0, .40, .36)]; loft(N, [oval(y, b, h, h, mz, ex=2) for y, b, h in D], ['stahl', 'rost', 'rost', 'rost', 'dunkel', 'dunkel'], (False, False)); N.flaeche([p for p in oval(6.05, .41, .37, .37, mz, ex=2)], 'dunkel')
    # Kanzel
    K_ = [(-4.95, .05, .03, .44), (-4.6, .25, .17, .47), (-4.1, .36, .34, .50), (-3.5, .41, .44, .50), (-2.9, .41, .42, .52), (-2.3, .34, .30, .56), (-1.7, .20, .14, .62), (-1.35, .06, .03, .66)]; loft(N, [oval(y, b, o, .10, mz + d, 16, 2.0) for y, b, o, d in K_], 'kanzel')
    for y, b, o, d in ((-4.12, .365, .345, .50), (-3.0, .42, .435, .515)): R = oval(y, b + .012, o + .012, .1, mz + d, 16, 2.0); N.rohr([R[i] for i in range(0, 9)], .016, 'jetdunkel', 5)
    # Buckel hinter der Kanzel, Lufteinläufe mit roten Abdeckungen
    loft(N, [oval(y, b, o, .2, mz + .5, 12, 2.2) for y, b, o in ((-1.9, .05, .1), (-1.0, .28, .26), (.6, .34, .32), (2.4, .28, .28), (4.2, .10, .16))], 'jet')
    for s in (-1, 1):
        E = [(-2.55, .22, .44, .42, .88, .06), (-1.6, .25, .47, .45, .92, .06), (-.4, .26, .48, .46, .94, .05), (1.0, .22, .46, .44, .96, .05), (2.6, .08, .36, .36, 1.0, .05)]; loft(N, [oval(y, b, o, u, mz + d, 14, 4.0, s * x) for y, b, o, u, x, d in E], 'jet', (False, True))
        loft(N, [oval(y, b, h, h, mz + .07, 14, 4.0, s * .88) for y, b, h in ((-2.55, .22, .43), (-2.60, .20, .41), (-2.60, .17, .38), (-2.48, .17, .38))], ['jetdunkel', 'jetdunkel', 'rotlack'], (False, False)); N.flaeche(oval(-2.5, .175, .385, .385, mz + .07, 14, 4.0, s * .88), 'rotlack'); N.kasten((s * .88 - .015, -2.58, mz - .55), (s * .88 + .015, -2.56, mz - .2), 'rotlack')
        # Tragfläche: Pfeilform mit dickerer Wurzel
        W_ = [(s * .9, -.9, 5.0, .15, mz - .10), (s * 1.6, .1, 5.0, .125, mz - .11), (s * 3.2, 2.35, 4.95, .07, mz - .13), (s * 4.45, 4.05, 5.0, .03, mz - .15)]
        def prof(x, v, h, d, z): l = h - v; return [(x, v, z), (x, v + l * .06, z + d * .55), (x, v + l * .34, z + d), (x, v + l * .78, z + d * .5), (x, h, z + .008), (x, h, z - .008), (x, v + l * .78, z - d * .35), (x, v + l * .34, z - d * .7), (x, v + l * .06, z - d * .4)]
        R = [prof(*w) for w in W_]; R = R if s > 0 else [list(reversed(r)) for r in R]; n = len(R[0])
        for a, b in zip(R, R[1:]):
            for j in range(n): k = (j + 1) % n; P = [a[j], a[k], b[k], b[j]]; N.flaeche(P, 'jet', [(p[0], p[1]) for p in P], True)
        N.flaeche(R[-1], 'jetdunkel')
        # Zusatztank und Träger
        tx = s * 2.55; loft(N, [oval(y, r, r, r, mz - .56, 12, 2.0, tx) for y, r in ((.2, .01), (.5, .10), (1.1, .19), (2.0, .225), (3.4, .225), (4.2, .16), (4.75, .02))], 'jet'); N.kasten((tx - .035, 1.5, mz - .40), (tx + .035, 3.5, mz - .12), 'jetdunkel')
        # Höhenruder
        R = [prof(s * x, v, h, d, mz - .02) for x, v, h, d in ((.62, 5.3, 7.0, .05), (2.35, 6.5, 7.35, .015))]; R = R if s > 0 else [list(reversed(r)) for r in R]
        for j in range(n): k = (j + 1) % n; P = [R[0][j], R[0][k], R[1][k], R[1][j]]; N.flaeche(P, 'jet', [(p[0], p[1]) for p in P], True)
        N.flaeche(R[1], 'jetdunkel')
        # Hauptfahrwerk
        x = s * 1.28; N.rohr([(s * .95, 2.0, mz - .5), (x, 2.15, .36)], .055, 'chrom', 10); N.rohr([(s * .7, 2.5, mz - .6), (x, 2.15, .55)], .03, 'grau', 8); rad(N, (x + s * .10, 2.15, .36), .36, .22); N.kasten((x - s * .05 - .012, 1.75, .62), (x - s * .05 + .012, 2.6, mz - .6), 'jet')
    # Leitwerk
    F_ = [(3.6, 6.9, .075, mz + .55), (5.0, 7.1, .05, mz + 1.6), (6.25, 7.35, .022, mz + 2.75)]; R = [[(0, v, z), (d, v + (h - v) * .3, z), (d * .6, v + (h - v) * .8, z), (.006, h, z), (-.006, h, z), (-d * .6, v + (h - v) * .8, z), (-d, v + (h - v) * .3, z)] for v, h, d, z in F_]; n = 7
    for a, b in zip(R, R[1:]):
        for j in range(n): k = (j + 1) % n; P = [a[k], a[j], b[j], b[k]]; N.flaeche(list(reversed(P)), 'jet', [(p[1], p[2]) for p in reversed(P)], True)
    N.flaeche(R[-1], 'jetdunkel')
    # Bugfahrwerk, Staurohr, Fanghaken, Leiter
    N.rohr([(0, -4.3, mz - .45), (0, -4.15, .27)], .05, 'chrom', 10); N.rohr([(0, -3.5, mz - .5), (0, -4.12, .6)], .026, 'grau', 8)
    for s in (-1, 1): rad(N, (s * .11, -4.15, .27), .27, .13); N.kasten((s * .22 - .01, -4.6, mz - .95), (s * .22 + .01, -3.6, mz - .5), 'jet')
    N.rohr([(0, -7.28, mz - .10), (0, -8.15, mz - .11)], .014, 'chrom', 6, enden=True)
    for s in (-1, 1): N.rohr([(-.98 + s * .17, -3.4, 0), (-.72 + s * .17, -3.4, mz + .55)], .02, 'gelblack', 6)
    for k in range(7): z = .28 + k * .33; x = -.98 + .26 * z / (mz + .55); N.rohr([(x - .17, -3.4, z), (x + .17, -3.4, z)], .015, 'gelblack', 6)
    for s in (-1, 1):
        for a, b in ((-.25, .25),): N.kasten((s * 1.55 - .12, 1.72, 0), (s * 1.55 + .12, 1.80, .16), 'gelblack'); N.kasten((s * 1.55 - .12, 2.50, 0), (s * 1.55 + .12, 2.58, .16), 'gelblack')
    o = N.fertig(winkel=32); o.name = 'jet'; setz(o, ort, dreh)
    for a, b in (((-.5, -6.6, 1.55), (.5, -4.8, 2.5)), ((-.75, -4.8, 1.42), (.75, -2.4, 2.95)), ((-1.12, -2.5, 1.34), (1.12, 4.6, 2.75)), ((-.75, 4.6, 1.45), (.75, 7.2, 2.6)), ((-2.6, .9, 1.80), (2.6, 5.0, 2.06)), ((-4.4, 3.4, 1.80), (4.4, 5.0, 2.02)), ((-2.3, 5.9, 1.95), (2.3, 7.2, 2.08)), ((-.08, 4.4, 2.6), (.08, 7.1, 4.6)), ((-.25, -4.5, 0), (.25, -3.9, 1.5)), ((1.1, 1.75, 0), (1.6, 2.6, 1.5)), ((-1.6, 1.75, 0), (-1.1, 2.6, 1.5)), ((2.33, .5, 1.24), (2.77, 4.4, 1.7)), ((-2.77, .5, 1.24), (-2.33, 4.4, 1.7))): koll(a, b, ort, dreh)
    return o

def gelaender(N, P, h=1.06, st='gelblack', fuss=True, teil=1.35):
    """Geländer entlang von Punkten (Fusspunkte)."""
    for a, b in zip(P, P[1:]):
        a, b = Vector(a), Vector(b); n = max(1, round((b - a).length / teil))
        for i in range(n + 1): p = a.lerp(b, i / n); N.rohr([p, p + Vector((0, 0, h))], .021, st, 7)
        for z in (h, h * .52): N.rohr([a + Vector((0, 0, z)), b + Vector((0, 0, z))], .021 if z == h else .016, st, 7, enden=True)
        if fuss: d = (b - a).normalized(); q = Vector((-d.y, d.x, 0)) * .004; N.flaeche([a - q, b - q, b - q + Vector((0, 0, .11)), a - q + Vector((0, 0, .11))], st); N.flaeche([b + q, a + q, a + q + Vector((0, 0, .11)), b + q + Vector((0, 0, .11))], st)

def gel_koll(P, h=1.06):
    for a, b in zip(P, P[1:]):
        a, b = Vector(a), Vector(b); d = b - a; l = math.hypot(d.x, d.y); w = math.degrees(math.atan2(d.y, d.x))
        if abs(d.z) < .05: koll((0, -.03, 0), (l, .03, h), a, w, 'gitter')
        else: KOLL.append(dict(art='schraeg', m=[list(r) for r in M_(a, w)], l=l, dz=d.z, h=h, st='gitter'))

def steg(x0, y0, x1, y1, z, rand='', st='riffel', stuetz=None, name='steg'):
    """Laufsteg aus Riffelblech mit Randträgern; rand: Seiten mit Geländer (x X y Y), auch mit Lücken als Liste [(seite, von, bis)]."""
    N = Netz(name); N.kasten((x0, y0, z - .012), (x1, y1, z), st); t = .18
    for a, b in (((x0, y0), (x0 + .07, y1)), ((x1 - .07, y0), (x1, y1)), ((x0, y0), (x1, y0 + .07)), ((x0, y1 - .07), (x1, y1))): N.kasten((a[0], a[1], z - t), (b[0], b[1], z - .012), 'grau')
    lang = y1 - y0 > x1 - x0; n = max(1, round(max(y1 - y0, x1 - x0) / 1.6))
    for i in range(1, n):
        q = (y0 + (y1 - y0) * i / n) if lang else (x0 + (x1 - x0) * i / n); N.kasten((x0, q - .03, z - .15), (x1, q + .03, z - .012), 'grau') if lang else N.kasten((q - .03, y0, z - .15), (q + .03, y1, z - .012), 'grau')
    G_ = []
    for s in (rand if not isinstance(rand, str) else [(c, None, None) for c in rand]):
        c, a, b = s; lo, hi = (y0, y1) if c in 'xX' else (x0, x1); a = lo if a is None else a; b = hi if b is None else b; q = {'x': x0 + .035, 'X': x1 - .035, 'y': y0 + .035, 'Y': y1 - .035}[c]; G_.append([(q, a, z), (q, b, z)] if c in 'xX' else [(a, q, z), (b, q, z)])
    for P in G_: gelaender(N, P); gel_koll(P)
    if stuetz:
        for x, y in stuetz: N.kasten((x - .07, y - .07, 0), (x + .07, y + .07, z - t), 'grau', 'zZ'); N.kasten((x - .16, y - .16, 0), (x + .16, y + .16, .02), 'grau', 'z'); koll((x - .08, y - .08, 0), (x + .08, y + .08, z - t))
    koll((x0, y0, z - t), (x1, y1, z)); o = N.fertig(weld=False); o.name = name; return o

def treppe(ort, dreh, l, b, h, gel='lr', name='treppe'):
    """Stahltreppe: lokal nach +Y hinauf, Breite b, Lauflänge l, Höhe h."""
    N = Netz(name); n = max(2, round(h / .19)); dy = l / n; dz = h / n; w = math.atan2(h, l)
    for i in range(n): y = i * dy; z = (i + 1) * dz; N.kasten((-b / 2, y - .02, z - .035), (b / 2, y + dy + .01, z), 'riffel')
    for s in (-1, 1):
        x = s * (b / 2 + .02); d = Vector((0, l, h)).normalized(); u = Vector((0, -d.z, d.y)) * .13; a, e = Vector((x, -.08, -.02)), Vector((x, l, h - .02)); q = Vector((.02, 0, 0)); P = [a - u * .9, e - u * .9, e + u * .9, a + u * .9]
        N.flaeche([p + q for p in P], 'grau'); N.flaeche([p - q for p in reversed(P)], 'grau'); N.flaeche([P[3] - q, P[3] + q, P[2] + q, P[2] - q], 'grau'); N.flaeche([P[0] + q, P[0] - q, P[1] - q, P[1] + q], 'grau')
        if ('l' if s < 0 else 'r') in gel: gelaender(N, [(x, 0, 0), (x, l, h)], fuss=False); m = M_(ort, dreh); gel_koll([m @ Vector((x, 0, 0)), m @ Vector((x, l, h))])
    o = setz(N.fertig(weld=False), ort, dreh); o.name = name; rampe(l, b, h, ort, dreh, 'metall'); return o

def container(ort, dreh=0, st='containerrot', offen=False, l=6.06):
    b, h = 2.44, 2.59; N = Netz('container'); e = .09
    for s in (-1, 1):   # gewellte Längswände
        n = round((l - 2 * e) / .28); y = -l / 2 + e; d = (l - 2 * e) / n; P = []
        for i in range(n): P += [(0, y + i * d), (0, y + i * d + d * .26), (-.036, y + i * d + d * .42), (-.036, y + i * d + d * .84)]
        P.append((0, y + n * d)); z0, z1 = .16, h - .10; lauf = 0
        for p, q in zip(P, P[1:]):
            a = (s * (b / 2 - .005 + p[0]), p[1]); c = (s * (b / 2 - .005 + q[0]), q[1]); k = math.dist(p, q); F_ = [(a[0], a[1], z0), (c[0], c[1], z0), (c[0], c[1], z1), (a[0], a[1], z1)]; uv = [(lauf, z0), (lauf + k, z0), (lauf + k, z1), (lauf, z1)]; lauf += k
            N.flaeche(F_ if s > 0 else list(reversed(F_)), st, uv if s > 0 else list(reversed(uv)))
    for x in (-1, 1):
        for y in (-1, 1): X_, Y_ = x * (b / 2 - e / 2), y * (l / 2 - e / 2); N.kasten((X_ - e / 2, Y_ - e / 2, 0), (X_ + e / 2, Y_ + e / 2, h), st)
        N.kasten((x * b / 2 - (e if x > 0 else 0), -l / 2, 0), (x * b / 2 + (0 if x > 0 else e), l / 2, .16), st); N.kasten((x * b / 2 - (.06 if x > 0 else 0), -l / 2, h - .10), (x * b / 2 + (0 if x > 0 else .06), l / 2, h), st)
    N.kasten((-b / 2 + .05, -l / 2 + .02, h - .03), (b / 2 - .05, l / 2 - .02, h - .008), st)
    for s in (-1, 1):
        y = s * l / 2; i = -s
        N.kasten((-b / 2, min(y, y + i * .06), 0), (b / 2, max(y, y + i * .06), .16), st); N.kasten((-b / 2, min(y, y + i * .06), h - .12), (b / 2, max(y, y + i * .06), h), st)
        if s > 0:   # Stirnwand gewellt wie die Seiten
            n = 8; w = (b - 2 * e) / n; lauf = 0; P = [(-b / 2 + e + k * w + q * w, t) for k in range(n) for q, t in ((0, .012), (.26, .012), (.42, .046), (.84, .046))] + [(b / 2 - e, .012)]
            for p, q in zip(P, P[1:]): k = math.dist(p, q); N.flaeche([(q[0], y - q[1], .16), (p[0], y - p[1], .16), (p[0], y - p[1], h - .12), (q[0], y - q[1], h - .12)], st, [(-lauf - k, .16), (-lauf, .16), (-lauf, h - .12), (-lauf - k, h - .12)]); lauf += k
        else: N.kasten((-b / 2 + e, y + .03, .16), (b / 2 - e, y + .07, h - .12), st)
        if s < 0:
            for x in (-.86, -.34, .34, .86): N.rohr([(x, y - .035, .12), (x, y - .035, h - .08)], .018, 'zink', 6); N.kasten((x - .05, y - .06, 1.02), (x + .05, y - .02, 1.10), 'zink'); N.rohr([(x, y - .05, 1.06), (x + (.26 if x < 0 else -.26), y - .055, 1.06)], .012, 'zink', 5)
            N.kasten((-.006, y - .004, .16), (.006, y + .03, h - .12), 'dunkel')
            for z in (.4, 1.3, 2.2):
                for x in (-1, 1): N.kasten((x * 1.13 - .04, y - .02, z - .05), (x * 1.13 + .04, y + .03, z + .05), 'zink')
    o = setz(N.fertig(weld=False, fase=0), ort, dreh); o.name = 'container'; koll((-b / 2, -l / 2, 0), (b / 2, l / 2, h), ort, dreh, 'metall'); return o

def generator(ort, dreh=0):
    """Wasserturbinen-Satz: Generator, Welle, Spiralgehäuse. Achse längs Y, 6,4 m lang."""
    N = Netz('generator'); z = 1.55; n = 28
    def ring(y, r, r2=None): return [(math.cos(2 * math.pi * i / n) * r, y, z + math.sin(2 * math.pi * i / n) * r) for i in range(n)]
    N.kasten((-1.35, -3.2, 0), (1.35, 3.2, .34), 'beton', 'z'); N.kasten((-1.1, -2.1, .34), (1.1, 1.2, .55), 'grau', 'z')
    loft(N, [ring(y, r) for y, r in ((-2.35, .30), (-2.3, .62), (-2.05, 1.02), (-1.95, 1.16), (-1.95, 1.22), (-1.78, 1.22), (-1.78, 1.10), (.80, 1.10), (.80, 1.22), (.97, 1.22), (.97, 1.16), (1.08, 1.02), (1.3, .62), (1.34, .30))], ['maschinehell', 'maschine', 'maschine', 'maschine', 'maschine', 'maschine', 'maschine', 'maschine', 'maschine', 'maschine', 'maschine', 'maschinehell', 'maschinehell'])
    for i in range(18):   # Kühlrippen
        a = 2 * math.pi * i / 18; c, s_ = math.cos(a), math.sin(a)
        if s_ < -.55: continue
        u = Vector((c, 0, s_)); v = Vector((-s_, 0, c)) * .022; A = Vector((0, 0, z)); P = [A + u * 1.08 - v, A + u * 1.20 - v, A + u * 1.20 + v, A + u * 1.08 + v]; y0, y1 = Vector((0, -1.70, 0)), Vector((0, .72, 0))
        for k in range(4): p, q = P[k], P[(k + 1) % 4]; N.flaeche([p + y0, q + y0, q + y1, p + y1][::-1], 'maschine')
        N.flaeche([p + y0 for p in P], 'maschine'); N.flaeche([p + y1 for p in reversed(P)], 'maschine')
    for y in (-1.95, -1.78, .80, .97): pass
    for i in range(20): a = 2 * math.pi * i / 20; c = Vector((math.cos(a) * 1.18, 0, z + math.sin(a) * 1.18)); [N.rohr([c + Vector((0, y, 0)), c + Vector((0, y + d, 0))], .022, 'zink', 6, enden=True) for y, d in ((-1.95, -.035), (.97, .035))]
    N.rohr([(0, 1.3, z), (0, 2.0, z)], .17, 'chrom', 16); loft(N, [[(math.cos(2 * math.pi * i / 20) * r, y, z + math.sin(2 * math.pi * i / 20) * r) for i in range(20)] for y, r in ((1.52, .17), (1.52, .34), (1.60, .36), (1.70, .36), (1.78, .34), (1.78, .17))], 'gelblack', (False, False))
    # Spiralgehäuse
    T = []; m = 22
    for i in range(m + 1):
        a = -math.pi / 2 + 2 * math.pi * i / m; r = .46 - .26 * i / m; R = .78 + r * .55; c = Vector((math.cos(a) * R, 2.5, z + math.sin(a) * R)); u = Vector((math.cos(a), 0, math.sin(a))); T.append([c + u * math.cos(q) * r + Vector((0, 1, 0)) * math.sin(q) * r for q in (2 * math.pi * k / 12 for k in range(12))])
    loft(N, T, 'maschine'); loft(N, [ring(y, r) for y, r in ((2.02, .3), (2.06, .74), (2.2, .80), (2.8, .80), (2.94, .74), (2.98, .28))], 'maschinehell'); a = T[0]; c = sum(a, Vector()) / 12; loft(N, [[p + Vector((d, 0, 0)) for p in a] for d in (0, -.5, -1.3)], 'maschine', (False, True)) if False else None
    N.rohr([(.02, 2.5, .36), (.02, 2.5, .9)], .44, 'maschine', 16); N.rohr([(0, 2.98, z), (0, 3.6, z), (0, 3.9, z - .3), (0, 3.9, .2)], .30, 'maschine', 16)
    # Klemmkasten, Kabel, Typenschild, Steigbügel
    N.kasten((1.0, -1.2, .9), (1.42, -.1, 1.9), 'maschinehell'); tafel(N, [(1.425, -1.1, 1.0), (1.425, -.2, 1.0), (1.425, -.2, 1.8), (1.425, -1.1, 1.8)], 'zeiger')
    for k in range(4): N.rohr([(1.2, -1.05 + k * .25, .9), (1.25, -1.05 + k * .25, .5), (1.5, -1.05 + k * .25, .34)], .035, 'kabel', 7)
    o = setz(N.fertig(winkel=34), ort, dreh); o.name = 'generator'
    koll((-1.35, -3.2, 0), (1.35, 3.2, .34), ort, dreh, 'beton'); koll((-1.0, -2.3, .34), (1.0, 1.3, 2.62), ort, dreh); koll((-1.2, 1.95, .34), (1.2, 3.1, 2.7), ort, dreh); koll((1.0, -1.2, .34), (1.42, -.1, 1.9), ort, dreh); koll((-.3, 3.1, 0), (.3, 4.2, 1.9), ort, dreh); return o

def schaltschraenke(ort, dreh=0, n=4):
    """Reihe Schaltschränke, Front nach -Y."""
    N = Netz('schraenke'); b, t, h = .82, .6, 2.1
    for i in range(n): x = (i - n / 2) * b; N.kasten((x + .006, 0, .08), (x + b - .006, t, h), 'grau', 'y'); N.kasten((x + .04, .05, 0), (x + b - .04, t - .02, .08), 'dunkel', 'zZ'); tafel(N, [(x + .006, 0, .08), (x + b - .006, 0, .08), (x + b - .006, 0, h), (x + .006, 0, h)], 'schrank')
    o = setz(N.fertig(weld=False), ort, dreh); o.name = 'schraenke'; koll((-n * b / 2, 0, 0), (n * b / 2, t, h), ort, dreh); return o

def pult(ort, dreh=0, n=2, bilder=('radar', 'text', 'welle', 'text2', 'kamera')):
    """Bedienpult mit Bildschirmen; man sitzt auf der Seite -Y."""
    N = Netz('pult'); b = 1.25; L_ = n * b; P = [(-.42, 0), (.42, 0), (.42, 1.16), (.30, 1.22), (.06, .80), (-.42, .72), (-.42, .66), (-.16, .62), (-.16, .06), (-.42, .06)]
    for p, q in zip(P, P[1:] + P[:1]): N.flaeche([(-L_ / 2, p[0], p[1]), (L_ / 2, p[0], p[1]), (L_ / 2, q[0], q[1]), (-L_ / 2, q[0], q[1])] if True else None, 'grau')
    for s in (-1, 1):
        T = [[(-.42, 0), (.42, 0), (.42, .06), (-.42, .06)], [(-.16, .06), (.42, .06), (.42, .62), (-.16, .62)], [(-.42, .66), (-.16, .62), (.42, .62), (.42, .80), (.06, .80), (-.42, .72)], [(.06, .80), (.42, .80), (.42, 1.16), (.30, 1.22)]]
        for t in T: R = [(s * L_ / 2, y, z) for y, z in t]; N.flaeche(R if s > 0 else list(reversed(R)), 'grau')
    d = Vector((0, .24, .42)).normalized(); no = Vector((0, -d.z, d.y)) * .006
    for i in range(n):
        x = -L_ / 2 + (i + .5) * b
        for k, dx in ((0, -.30), (1, .30)):
            a = Vector((x + dx, .085, .845)); u = Vector((.26, 0, 0)); v = d * .36; N.flaeche([a - u + no * .5, a + u + no * .5, a + u + v + no * .5, a - u + v + no * .5], 'dunkel'); u, v0, v1 = u * .93, d * .015, d * .345; tafel(N, [a - u + v0 + no, a + u + v0 + no, a + u + v1 + no, a - u + v1 + no], bilder[(i * 2 + k) % len(bilder)])
        for k, (f, dx, w) in enumerate((('tasten', -.26, .24), ('schalter', .26, .26))): z = lambda y: .72 + (y + .42) / .48 * .08 + .003; tafel(N, [(x + dx - w, -.36, z(-.36)), (x + dx + w, -.36, z(-.36)), (x + dx + w, -.10, z(-.10)), (x + dx - w, -.10, z(-.10))], f)
    o = setz(N.fertig(weld=False, fase=0), ort, dreh); o.name = 'pult'; koll((-L_ / 2, -.42, 0), (L_ / 2, .42, 1.0), ort, dreh); return o

def lagewand(ort, dreh=0, b=4.2, h=2.36):
    """Grosse leuchtende Lagekarte an der Wand, Front nach -Y."""
    N = Netz('lagewand'); N.kasten((-b / 2 - .08, 0, -h / 2 - .08), (b / 2 + .08, .10, h / 2 + .08), 'dunkel'); tafel(N, [(-b / 2, -.004, -h / 2), (b / 2, -.004, -h / 2), (b / 2, -.004, h / 2), (-b / 2, -.004, h / 2)], 'karte'); o = setz(N.fertig(weld=False), ort, dreh); o.name = 'lagewand'; return o

def bett(ort, dreh=0):
    """Etagenbett aus Stahlrohr, 2 m längs Y."""
    N = Netz('bett'); b, l = .86, 1.98
    for x in (-1, 1):
        for y in (-1, 1): N.rohr([(x * b / 2, y * l / 2, 0), (x * b / 2, y * l / 2, 1.78)], .021, 'grau', 8, enden=True)
    for z in (.42, 1.28):
        for x in (-1, 1): N.rohr([(x * b / 2, -l / 2, z), (x * b / 2, l / 2, z)], .019, 'grau', 7)
        for y in (-1, 1): [N.rohr([(-b / 2, y * l / 2, z + q), (b / 2, y * l / 2, z + q)], .017, 'grau', 7) for q in (0, .30)]
    o = N.fertig(weld=False); T = Netz('matratze')
    for z in (.43, 1.29): T.kasten((-b / 2 + .03, -l / 2 + .03, z), (b / 2 - .03, l / 2 - .03, z + .13), 'kissen'); T.kasten((-b / 2 + .015, -l / 2 + .02, z + .03), (b / 2 - .015, l / 2 - .55, z + .155), 'decken'); T.kasten((-.24, l / 2 - .42, z + .13), (.24, l / 2 - .08, z + .22), 'kissen')
    t = T.fertig(fase=.03); o.name = 'bett'; t.name = 'bett'; setz(o, ort, dreh); setz(t, ort, dreh); koll((-b / 2, -l / 2, 0), (b / 2, l / 2, 1.5), ort, dreh); return o

def spinde(ort, dreh=0, n=4):
    N = Netz('spinde'); b = .38; h = 1.86
    for i in range(n):
        x = (i - n / 2) * b; N.kasten((x + .004, .02, .09), (x + b - .004, .48, h), 'blau'); N.kasten((x + .018, 0, .12), (x + b - .018, .02, h - .03), 'blau', 'Y')
        for z in (.28, .31, .34, 1.58, 1.61, 1.64): N.kasten((x + .10, -.003, z), (x + b - .10, .0, z + .012), 'dunkel', 'Y')
        N.kasten((x + b - .075, -.022, .96), (x + b - .055, 0, 1.06), 'zink', 'Y'); N.kasten((x + .03, .05, 0), (x + .06, .08, .09), 'dunkel'); N.kasten((x + b - .06, .4, 0), (x + b - .03, .43, .09), 'dunkel')
    o = setz(N.fertig(weld=False), ort, dreh); o.name = 'spinde'; koll((-n * b / 2, 0, 0), (n * b / 2, .48, h), ort, dreh); return o

_sack = {}
def sandsaecke(ort, dreh=0, n=4, reihen=5, saat=1):
    """Brustwehr aus Sandsäcken längs X, n Säcke breit."""
    if 'v' not in _sack or _sack['v'].name not in bpy.data.objects:
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0); uv = bm.loops.layers.uv.new('UV')
        for v in bm.verts:
            p = v.co; e = lambda a, k: math.copysign(abs(a) ** k, a); q = Vector((e(p.x, .55) * .31, e(p.y, .62) * .185, e(p.z, .62) * .082)); z_ = max(0, (abs(q.x) - .22) / .09); q.z *= 1 - .62 * z_; q.y *= 1 - .10 * z_ + .05 * math.sin(q.x * 19); q.z += .012 * math.sin(q.x * 11 + 1) * (1 - z_); k = noise.noise(q * 7); v.co = q + q.normalized() * (k * .016 + noise.noise(q * 23) * .005)
        for f in bm.faces:
            f.smooth = True
            for l in f.loops: l[uv].uv = (l.vert.co.x * 2, (l.vert.co.y + l.vert.co.z) * 2)
        me = bpy.data.meshes.new('sack'); bm.to_mesh(me); bm.free(); me.materials.append(werk_mat('sack')); v = bpy.data.objects.new('sackvorlage', me); bpy.context.collection.objects.link(v); v.hide_render = True; v.hide_viewport = True; _sack['v'] = v
    r = random.Random(saat); O = []
    for z in range(reihen):
        for i in range(n - (z % 2)):
            for q in ((-.17, .17) if z < 2 else (0,)): o = bpy.data.objects.new('sack', _sack['v'].data); bpy.context.collection.objects.link(o); o.matrix_world = M_(ort, dreh) @ Matrix.Translation(((i - (n - 1 - z % 2) / 2) * .56 + r.uniform(-.02, .02), q + r.uniform(-.02, .02), .08 + z * .145)) @ Matrix.Rotation(r.uniform(-.09, .09), 4, 'Z') @ Matrix.Rotation(r.uniform(-.07, .07), 4, 'Y') @ Matrix.Rotation(r.uniform(-.06, .06), 4, 'X') @ Matrix.Diagonal((r.uniform(.94, 1.06), r.uniform(.92, 1.08), r.uniform(.9, 1.06), 1)); O.append(o)
    h = reihen * .145; koll((-n * .28, -.32, 0), (n * .28, .32, h * .45), ort, dreh, 'sand'); koll((-n * .28, -.19, 0), (n * .28, .19, h), ort, dreh, 'sand'); return O

def werk_mat(n): import werk; return werk._mat[n]

def rahmen(ort, dreh, b, h, t=.26, tief=.34, st='stahl', streifen=True):
    """Stahlrahmen in einer Maueröffnung; Öffnung b x h, Achse längs Y."""
    N = Netz('rahmen')
    for s in (-1, 1): N.kasten((s * b / 2 - (0 if s > 0 else t * .5), -tief / 2, 0), (s * b / 2 + (t * .5 if s > 0 else 0), tief / 2, h), st, 'z')
    N.kasten((-b / 2 - t * .5, -tief / 2, h), (b / 2 + t * .5, tief / 2, h + t * .5), st); o = N.fertig(fase=.01); o.name = 'rahmen'; setz(o, ort, dreh)
    for s in (-1, 1): koll((s * b / 2 - (0 if s > 0 else t * .5), -tief / 2, 0), (s * b / 2 + (t * .5 if s > 0 else 0), tief / 2, h), ort, dreh)
    if streifen:
        T = Netz('streifenrahmen'); u0, v0, u1, v1 = SCHILD['streifen']
        for y, r in ((-tief / 2 - .003, 1), (tief / 2 + .003, -1)):
            for s in (-1, 1):
                x0, x1 = sorted((s * b / 2, s * (b / 2 + t * .5))); z = 0
                while z < h - .2: e = min(z + 1.25, h); P = [(x0, y, z), (x1, y, z), (x1, y, e), (x0, y, e)]; k = (e - z) / 1.25; uv = [(u0, v0), (u0, v1), (u0 + (u1 - u0) * k, v1), (u0 + (u1 - u0) * k, v0)]; T.flaeche(P if r > 0 else list(reversed(P)), 'schilder', uv if r > 0 else list(reversed(uv))); z = e
        q = T.fertig(weld=False); q.name = 'schild'; setz(q, ort, dreh)
    return o

def saeule(x, y, h, b=.56, st='beton'):
    N = Netz('saeule'); N.kasten((-b / 2, -b / 2, 0), (b / 2, b / 2, h), st, 'zZ'); N.kasten((-b / 2 - .012, -b / 2 - .012, 0), (b / 2 + .012, b / 2 + .012, .06), 'streifen', 'z'); o = setz(N.fertig(fase=.025), (x, y, 0)); o.name = 'saeule'; koll((-b / 2, -b / 2, 0), (b / 2, b / 2, h), (x, y, 0), 0, 'beton'); T = Netz('schild'); u0, v0, u1, v1 = SCHILD['streifen']
    for k in range(4):
        a = Matrix.Rotation(math.pi / 2 * k, 3, 'Z'); P = [a @ Vector(p) for p in ((-b / 2 + .03, -b / 2 - .004, .9), (b / 2 - .03, -b / 2 - .004, .9), (b / 2 - .03, -b / 2 - .004, 1.06), (-b / 2 + .03, -b / 2 - .004, 1.06))]; T.flaeche(P, 'schilder', [(u0, v0), (u0 + (u1 - u0) * .45, v0), (u0 + (u1 - u0) * .45, v1), (u0, v1)])
    setz(T.fertig(weld=False), (x, y, 0)).name = 'schild'; return o

def traeger(P0, P1, b=.3, h=.5, st='beton', name='traeger'):
    """Balken zwischen zwei Punkten (Unterkante = z)."""
    N = Netz(name); N.strang([(-b / 2, 0), (b / 2, 0), (b / 2, h), (-b / 2, h)], [P0, P1], st, zu=True, glatt=False, enden=True); o = N.fertig(fase=.015); o.name = name; return o

def doppelt(P0, P1, h=.5, b=.24, st='gelblack', name='kran'):
    """Doppel-T-Träger."""
    N = Netz(name); w, f = .02, .03; N.strang([(-b / 2, 0), (b / 2, 0), (b / 2, f), (w / 2, f), (w / 2, h - f), (b / 2, h - f), (b / 2, h), (-b / 2, h), (-b / 2, h - f), (-w / 2, h - f), (-w / 2, f), (-b / 2, f)], [P0, P1], st, zu=True, glatt=False, enden=False); o = N.fertig(weld=False); o.name = name; return o

def kran(y, x0, x1, z, ya, yb, katze=.3):
    """Laufkran: Schienen längs Y, Brücke quer, Katze mit Haken."""
    for x in (x0, x1):
        doppelt((x, ya, z - .5), (x, yb, z - .5), .34, .22, 'grau')
        N = Netz('kran'); n = round((yb - ya) / 3.4)
        for i in range(n + 1): q = ya + (yb - ya) * i / n; s = 1 if x > 0 else -1; N.kasten((min(x - s * .12, x + s * 1.1), q - .14, z - .74), (max(x - s * .12, x + s * 1.1), q + .14, z - .5), 'grau')
        N.fertig(fase=.01).name = 'kran'
    for d in (-.62, .62): doppelt((x0, y + d, z), (x1, y + d, z), .62, .28, 'gelblack')
    N = Netz('kran')
    for x in (x0, x1): N.kasten((x - .16, y - 1.15, z - .14), (x + .16, y + 1.15, z + .2), 'gelblack')
    kx = x0 + (x1 - x0) * katze; N.kasten((kx - .55, y - .85, z + .62), (kx + .55, y + .85, z + .72), 'grau'); N.kasten((kx - .35, y - .5, z + .72), (kx + .35, y + .5, z + 1.1), 'grau'); N.rohr([(kx - .2, y - .7, z + .95), (kx - .2, y + .7, z + .95)], .17, 'gelblack', 14, enden=True)
    for s in (-.06, .06): N.rohr([(kx + s, y, z + .7), (kx + s, y, z - 2.1)], .009, 'dunkel', 5)
    N.kasten((kx - .14, y - .07, z - 2.45), (kx + .14, y + .07, z - 2.1), 'gelblack'); N.rohr([(kx, y, z - 2.45), (kx, y, z - 2.62), (kx + .09, y, z - 2.76), (kx + .03, y, z - 2.9), (kx - .1, y, z - 2.84), (kx - .11, y, z - 2.74)], .026, 'dunkel', 7); N.fertig(weld=False, winkel=40).name = 'kran'

def kanal(P, r=.34, st='zink', name='kanal', halter=None):
    """Runder Lüftungskanal mit Wülsten und Aufhängung."""
    N = Netz(name); N.rohr(P, r, st, 18, enden=True); W = [Vector(p) for p in P]
    for a, b in zip(W, W[1:]):
        n = max(1, round((b - a).length / 1.25)); d = (b - a).normalized()
        for i in range(n + 1):
            p = a.lerp(b, i / n); loft(N, [[p + d * y + q * rr for q in (_quer(d, 2 * math.pi * k / 18) for k in range(18))] for y, rr in ((-.02, r), (-.02, r + .018), (.02, r + .018), (.02, r))], st, (False, False))
            if halter and i % 2: N.rohr([p + Vector((-r, 0, 0)), p + Vector((-r, 0, halter - p.z))], .008, 'dunkel', 5); N.rohr([p + Vector((r, 0, 0)), p + Vector((r, 0, halter - p.z))], .008, 'dunkel', 5)
    o = N.fertig(weld=False, winkel=40); o.name = name; return o
def _quer(d, a): u = d.cross(Vector((0, 0, 1))); u = u.normalized() if u.length > 1e-3 else Vector((1, 0, 0)); v = u.cross(d).normalized(); return u * math.cos(a) + v * math.sin(a)

def rohre(P, r=.06, n=3, st='zink', abstand=.17, richt=(0, 0, 1), halter=True):
    """Bündel gerader Leitungen mit Schellen."""
    N = Netz('rohre'); q = Vector(richt)
    for k in range(n):
        W = [Vector(p) + q * abstand * k for p in P]; N.rohr(W, r * (1 if k % 2 else .72), st if k != 1 else 'rotlack', 10)
        if halter:
            for a, b in zip(W, W[1:]):
                m = max(1, round((b - a).length / 2.1))
                for i in range(1, m): p = a.lerp(b, i / m); d = (b - a).normalized(); N.rohr([p - d * .025, p + d * .025], r + .012, 'grau', 10, enden=True)
    o = N.fertig(weld=False, winkel=40); o.name = 'rohre'; return o

def torfluegel(x0, x1, y, h, dicke=.42, seite=1):
    """Schiebetor aus Stahl, quer zu Y; Rippen auf beiden Seiten, Warnstreifen an der Kante."""
    N = Netz('torfluegel'); N.kasten((x0, y - dicke / 2, .04), (x1, y + dicke / 2, h), 'lack'); n = max(2, round((x1 - x0) / 1.1))
    for s in (-1, 1):
        a, b = sorted((y + s * dicke / 2, y + s * (dicke / 2 + .14)))
        for i in range(n + 1): x = x0 + .09 + (x1 - x0 - .18) * i / n; N.kasten((x - .07, a, .04), (x + .07, b, h), 'lack')
        a2, b2 = sorted((y + s * dicke / 2, y + s * (dicke / 2 + .11)))
        for z in (.25, h * .33, h * .66, h - .2): N.kasten((x0, a2, z - .08), (x1, b2, z + .08), 'lack')
    k = x1 if seite > 0 else x0; N.kasten((k - .05, y - dicke / 2 - .15, .04), (k + .05, y + dicke / 2 + .15, h), 'stahl'); o = N.fertig(fase=.012); o.name = 'torfluegel'; koll((x0, y - dicke / 2 - .14, 0), (x1, y + dicke / 2 + .14, h)); T = Netz('schild'); u0, v0, u1, v1 = SCHILD['streifen']; z = .1
    while z < h - .3:
        e = min(z + 2.4, h); P = [(k + seite * .052, y - dicke / 2 - .14, z), (k + seite * .052, y + dicke / 2 + .14, z), (k + seite * .052, y + dicke / 2 + .14, e), (k + seite * .052, y - dicke / 2 - .14, e)]; f = (e - z) / 2.4; uv = [(u0, v0), (u0, v1), (u0 + (u1 - u0) * f, v1), (u0 + (u1 - u0) * f, v0)]; T.flaeche(P if seite > 0 else list(reversed(P)), 'schilder', uv if seite > 0 else list(reversed(uv))); z = e
    T.fertig(weld=False).name = 'schild'; return o
