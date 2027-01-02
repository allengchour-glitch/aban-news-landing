"""Baut die Waffen aus eigenem Entwurf. Aufruf: python waffen_bau.py <Waffe> [schau|backen] ...
Ursprung: Gabel der Griffhand. Lauflinie bei z = 52 mm. Masse in Millimetern."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector
import schmiede as S
from schmiede import Werk

LAUF = 52


def griffstueck(w, stoff='kunst', schale='griff', unten=-92, dx=0, neig=0):
    """Pistolengriff, rundum gerundet, mit gestippten Schalen."""
    P = [(-31, 6), (4, 6, 4), (7, -8, 8), (0, -30, 14), (-9, -62, 20), (-15, unten, 7), (-55, unten, 9), (-58, unten + 10, 6), (-47, -52, 30), (-41, -22, 24), (-44, -7, 7), (-50, -1, 4), (-46, 6)]
    P = [(a + dx + (neig * b / 100), b, *r) for a, b, *r in P]; w.platte(P, 30, stoff, fase=9.5, seg=5, bogen=6)
    Q = [(-30, -14, 5), (-3, -14, 6), (-7, -30, 12), (-15, -60, 16), (-20, unten + 12, 5), (-48, unten + 12, 5), (-40, -52, 24), (-34, -28, 16)]; Q = [(a + dx + (neig * b / 100), b, *r) for a, b, *r in Q]
    for x in (-13.2, 13.2): w.platte(Q, 5.6, schale, x=x, fase=2.2, seg=3, bogen=5)


def greifhuelle(w, schutz=None, mag=None, schacht=(66, 134, -44, 16), kasten=((-50, 176, 33, 84, 15.5), (-54, 138, 0, 34, 12)), buegel=(9, 66, -29, -22)):
    """Einfache geschlossene Körper, an denen sich die Finger schliessen. Nicht sichtbar, wird nicht ausgegeben."""
    w.gruppe = '_huelle'; griffstueck(w)
    for a, b, c, d, x in kasten: w.kasten((-x, a, c), (x, b, d), 'kunst', fase=1)
    if buegel: a, b, c, d = buegel; w.kasten((-11, a, c), (11, b, d), 'kunst', fase=2)
    if schacht: a, b, c, x = schacht; w.kasten((-x, a, c), (x, b, 34), 'kunst', fase=2)
    if schutz: y0, y1, z, b, h = schutz; k = b * .58 + 1; w.platte([(-b - 1.6, z - h * .5), (-k, z - h - 1), (k, z - h - 1), (b + 1.6, z - h * .5), (b + 1.6, z + h * .5), (k, z + h + 12), (-k, z + h + 12), (-b - 1.6, z + h * .5)], y1 - y0, 'kunst', x=(y0 + y1) / 2, fase=1, achse='y')
    if mag: y, z, l, bi, di, ti = mag; w.gruppe = '_mag'; w.platte([(y + bi * t * t, z - l * t) for t in (1, .75, .5, .25, 0)] + [(y + ti + bi * t * t * 1.02, z - l * t - 7 * t) for t in (0, .25, .5, .75, 1)], di + 3, 'kunst', fase=2)
    w.gruppe = 'fest'


def leuchtpunkt(w, y, z, stoff='eloxiert', hoehe=14):
    """Kleines offenes Reflexvisier. Die Mitte der Scheibe liegt auf der Visierlinie z + hoehe + 17."""
    u = z + hoehe; w.kasten((-17, y - 30, z), (17, y + 26, z + 5), 'stahl', fase=1); w.platte([(y - 28, z + 4), (y + 24, z + 4), (y + 24, u, 2), (y - 28, u, 3)], 27, stoff, fase=1.4)
    a, b = 23, 19; R = [(-a, u - 3, 3), (a, u - 3, 3), (a, u + 24, 9), (a - 7, u + 2 * b - 2, 8), (-a + 7, u + 2 * b - 2, 8), (-a, u + 24, 9)]; I = [(-a + 3.2, u + 1.5, 2), (-a + 3.2, u + 23, 7), (-a + 8.5, u + 2 * b - 5.2, 6), (a - 8.5, u + 2 * b - 5.2, 6), (a - 3.2, u + 23, 7), (a - 3.2, u + 1.5, 2)]
    w.platte(R, 9, stoff, x=y + 17, fase=1.1, loch=[I], achse='y', bogen=6); w.platte(R, 3.2, 'signal' if stoff == 'firn' else 'kunst', x=y + 11.5, fase=.6, seg=1, loch=[I], achse='y', bogen=6)
    for x in (-1, 1): w.platte([(y - 24, u - 2), (y + 16, u - 2), (y + 16, u + 22, 3), (y + 8, u + 22, 6), (y - 18, u + 4, 8), (y - 24, u + 3, 2)], 2.6, stoff, x=x * 21.6, fase=.8)
    w.kasten((-15, y - 26, u - 2), (15, y - 4, u + 4.5), stoff, fase=1.5); w.dreh([(0, 4.6), (1.4, 4.6), (1.4, 3.4), (2, 3.4)], 'gummi', (13.5, y - 14, z + 10), n=16, achse='x'); w.dreh([(0, 7), (4, 7), (4.6, 6), (4.6, 0)], 'eloxiert', (-13, y - 8, z + 9), n=20, achse='x', M=None)
    w.schraube((17, y + 14, z + 2.5), 'x', 2.6); w.schraube((17, y - 20, z + 2.5), 'x', 2.6); w.kasten((-2, y + 12, u - 1), (2, y + 15, u + 1.5), 'innen', fase=.4)
    return dict(visier=[0, y, u + 17], glas=(0, (u + 17.15) * .001, -(y + 17) * .001, .0398, .0316))


def klappvisier(w, y, z, vorn=True, stoff='eloxiert'):
    w.platte([(y - 17, z), (y + 17, z), (y + 17, z + 6, 2), (y - 17, z + 6, 2)], 20, stoff, fase=1); w.platte([(y - 13, z + 5), (y + 13, z + 5), (y + 10, z + 10, 3), (y - 11, z + 10, 3)], 12, stoff, fase=1.2); w.schraube((6.4, y + 12 * (1 if vorn else -1), z + 6.6), 'x', 2.2); w.schraube((-6.4, y + 12 * (1 if vorn else -1), z + 6.6), 'x', 2.2, sinn=-1)


def muendung(w, y, r=11, l=56, rippen=8, stoff='stahl', z=LAUF):
    """Mündungsbremse mit offenen Schlitzen."""
    w.dreh([(0, r - 2.5), (1, r - 1), (9, r), (13, r), (13, r - 3.4), (14, r - 3.4)], stoff, (0, y, z)); k = 3
    for i in range(k): a = 14 + i * (l - 22) / k; b = (l - 22) / k; w.dreh([(0, r - 4.6), (b - 5, r - 4.6), (b - 5, r), (b, r), (b, r - 4.4)], stoff, (0, y + a, z), zu=False)
    w.dreh([(0, r - 4.4), (0, r), (6.2, r), (7.6, r - 1.6), (7.6, 4.2), (1, 4.2), (1, 0)], stoff, (0, y + l - 8.4, z)); w.dreh([(l - 6, 4.1), (l - 1, 4.1)], 'innen', (0, y, z), zu=False, n=20, fase=0)
    for i in range(rippen): w.kasten((-1.5, y + 12, r - 5.4), (1.5, y + l - 4, r - .5), stoff, fase=.5, seg=1, M=Matrix.Translation((0, 0, z)) @ Matrix.Rotation(2 * math.pi * i / rippen, 4, 'Y'))


def handschutz(w, y0, y1, stoff, z=46, b=23, h=26, schlitz=(34, 11, 9), teil='firn'):
    """Achtkant aus Platten mit schrägen Schlitzen; oben sitzt die Schiene, innen ist er offen."""
    l = y1 - y0; sl, sh, ab = schlitz; k = b * .58
    def loecher(a, e, hh, schief=7):
        L = []; y = a
        while y + sl < e: L.append([(y, -hh, 3.5), (y + sl - schief, -hh, 3.5), (y + sl, hh, 3.5), (y + schief, hh, 3.5)]); y += sl + ab
        return L
    seite = [(y0, -h * .5, 0), (y1 - 12, -h * .5, 0), (y1, -h * .5 + 12, 6), (y1, h * .5, 0), (y0, h * .5, 0)]
    for s in (1, -1):
        M = Matrix.Translation((s * b, 0, z)); w.platte(seite, 2.8, teil, fase=.8, loch=loecher(y0 + 16, y1 - 14, sh / 2), M=M @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), achse='z')
        for o, zz in ((1, z + h * .5), (-1, z - h * .5)):   # schräge Platten oben und unten
            q = math.hypot(b - k, h * .44); w_ = math.atan2(b - k, h * .44); N = Matrix.Translation((s * (b + k) / 2, 0, zz + o * h * .22)) @ Matrix.Rotation(-s * o * w_, 4, 'Y'); U = [(y0, -q / 2 - .8), (y1 - (16 if o < 0 else 4), -q / 2 - .8, 3), (y1 - (16 if o < 0 else 4), q / 2 + .8, 3), (y0, q / 2 + .8)]
            w.platte(U, 2.6, stoff, fase=.7, loch=loecher(y0 + 16, y1 - 34, min(3.6, q / 2 - 3.2), 4) if o < 0 or True else (), M=N @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), achse='z')
    w.platte([(-k - 1, y0), (k + 1, y0), (k + 1, y1 - 16, 4), (-k - 1, y1 - 16, 4)], 2.8, stoff, x=z - h * .94, fase=.8, achse='z', loch=[[(-5, y, 3), (5, y, 3), (5, y + sl, 3), (-5, y + sl, 3)] for y in range(int(y0 + 18), int(y1 - 20 - sl), int(sl + ab))])
    w.platte([(-k - 1, y0), (k + 1, y0), (k + 1, y1 - 4, 3), (-k - 1, y1 - 4, 3)], 3, stoff, x=z + h * .94, fase=.8, achse='z')
    w.platte([(-b + 1, z - h * .45, 2), (-k, z - h * .9, 2), (k, z - h * .9, 2), (b - 1, z - h * .45, 2), (b - 1, z + h * .45, 2), (k, z + h * .9, 2), (-k, z + h * .9, 2), (-b + 1, z + h * .45, 2)], 9, 'eloxiert', x=y0 + 4, fase=.8, achse='y', loch=[[(13 * math.cos(a), z + 6 + 13 * math.sin(a)) for a in (2 * math.pi * i / 24 for i in range(24))]])
    for y in (y0 + 7,):
        for s in (1, -1): w.schraube((s * (b + 1.4), y, z + 6), 'x', 3, sinn=s); w.schraube((s * (b + 1.4), y, z - 6), 'x', 3, sinn=s)


def bogenmagazin(w, y=74, z=-8, l=172, biegung=22, dicke=22, tiefe=58, stoff='kunst', fuss='signal', rippen=3, fenster=True):
    """Gebogenes Kastenmagazin mit Rippen und Sichtfenster."""
    w.gruppe = 'magazin'; n = 9; H = []; V = []
    for i in range(n): t = i / (n - 1); q = biegung * t * t; H.append((y + q, z - l * t)); V.append((y + tiefe + q * 1.02, z - l * t - 7 * t))
    w.platte([(a, b) for a, b in reversed(H)] + V, dicke, stoff, fase=2.6, seg=3)
    for i in range(rippen):
        t0, t1 = .30 + i * .2, .30 + i * .2 + .09; f = lambda t, a: (y + a + biegung * t * t, z - l * t - 7 * t * (a / tiefe)); R = [f(t1, 5), f(t1, tiefe - 17), f(t0, tiefe - 17), f(t0, 5)]
        for s in (1, -1): w.platte([(*p, 2.4) for p in R], 2.4, stoff, x=s * (dicke / 2 + .2), fase=.9)
    for s in (1, -1):
        L = [(y + tiefe - 13 + biegung * t * t, z - l * t - 6 * t) for t in (.30, .42, .54, .66, .78)]; w.platte([(a + 6.5, b) for a, b in reversed(L)] + L, 1.8, 'innen' if fenster else stoff, x=s * (dicke / 2 + .15), fase=.5, seg=1)
        if fenster:
            for i in range(9): t = .31 + i * .052; w.dreh([(0, 2.5), (5.6, 2.5)], 'messing', (s * (dicke / 2 + .2), y + tiefe - 12.4 + biegung * t * t, z - l * t - 6 * t), n=10, fase=0)
    a, b = H[-1], V[-1]; w.platte([(a[0] - 3, a[1] + 5, 2), (a[0] - 3, a[1] - 9, 4), (b[0] + 4, b[1] - 9, 4), (b[0] + 4, b[1] + 5, 2)], dicke + 5, fuss, fase=2.2, seg=3)
    w.platte([(a[0] + 8, a[1] - 8), (a[0] + 8, a[1] - 11, 1), (b[0] - 8, b[1] - 11, 1), (b[0] - 8, b[1] - 8)], dicke - 4, 'kunst', fase=.8)
    w.dreh([(-9, 4.6), (10, 4.6), (16, 3.6), (22, 3.1)], 'messing', (0, y + 22, z + 2.5), n=14); w.dreh([(22, 3.0), (32, 1.6), (36, .2)], 'kupfer', (0, y + 22, z + 2.5), n=14); w.kasten((-dicke / 2 + 2, y + 1, z - 6), (-dicke / 2 + 4, y + tiefe - 6, z + 3.4), 'stahl', fase=.5, seg=1); w.kasten((dicke / 2 - 4, y + 1, z - 6), (dicke / 2 - 2, y + tiefe - 6, z + 3.4), 'stahl', fase=.5, seg=1)
    w.gruppe = 'fest'


MAGGRIFF = dict(art='vorne', an='_mag', ort=(0, .146, -.098), F_=(-.66, -.04, .75), N_=(.05, -1, .05), ab={'thumb_01': (4, 8), 'thumb_02': (22, 0), 'thumb_03': (26, 0)}, fest=('thumb',))


def grat(w):
    """Sturmgewehr GRAT: Fachwerkschaft, heller Handschutz mit schrägen Schlitzen."""
    L = LAUF
    # Oberteil: Kern, links geschlossen, rechts mit Auswurf
    O = [(-50, 33), (176, 33), (176, 79, 2), (150, 84, 3), (-38, 84, 5), (-50, 74, 5)]; w.platte(O, 15, 'eloxiert', fase=.8)
    w.platte(O, 9, 'eloxiert', x=-11.5, fase=2.2, seg=3); auswurf = [(52, 46, 4), (112, 46, 4), (112, 65, 4), (52, 65, 4)]; w.platte(O, 9, 'eloxiert', x=11.5, fase=2.2, seg=3, loch=[auswurf])
    w.platte([(50, 41, 3), (116, 41, 3), (116, 45.5, 2), (50, 45.5, 2)], 3, 'eloxiert', x=16.4, fase=1); w.platte([(28, 48, 2), (48, 56, 6), (48, 74, 3), (40, 78, 3), (28, 70, 5)], 8, 'eloxiert', x=17.5, fase=2.2, seg=3)
    w.gruppe = 'verschluss'; w.dreh([(-3, 12.6), (92, 12.6)], 'blank', (0, 30, L + 3), n=30); w.platte([(58, 49, 1), (100, 49, 1), (100, 61, 1), (58, 61, 1)], 2, 'stahl', x=12.7, fase=.5, seg=1); w.gruppe = 'fest'
    w.schiene(-40, 172, 83, 'eloxiert'); [w.platte([(y, 70), (y + 13, 70), (y + 17, 80, 3), (y + 4, 80, 3)], 2.2, 'eloxiert', x=s * 15.4, fase=.7, seg=1) for s in (1, -1) for y in (120, 138)]
    # Spannhebel
    w.gruppe = 'hebel'; w.platte([(-64, 71, 2), (-20, 71, 2), (-20, 80, 2), (-64, 80, 2)], 9, 'eloxiert', fase=1.2); w.platte([(-22, -60, 3), (-9, -74, 4), (9, -74, 4), (22, -60, 3), (22, -52, 3), (-22, -52, 3)], 8, 'eloxiert', x=75.5, fase=1.6, seg=2, achse='z'); w.gruppe = 'fest'
    # Unterteil mit Abzugsbügel und Magazinschacht
    U = [(-54, 34), (-54, 15, 5), (-40, 6, 6), (-6, 4, 6), (3, -3, 5), (9, -25, 7), (54, -29, 7), (63, -22, 6), (70, -30, 6), (122, -38, 6), (135, -30, 6), (138, 34)]; B = [(13, 1, 5), (55, 1, 4), (57, -16, 7), (50, -22, 7), (18, -18, 8), (13, -8, 6)]; w.platte(U, 24, 'eloxiert', fase=2.2, seg=3, loch=[B], bogen=5)
    w.platte([(66, 20, 4), (66, -24, 5), (124, -33, 5), (132, -26, 5), (134, 20, 4)], 30, 'eloxiert', fase=2.4, seg=3); [w.platte([(78 + i * 15, 12, 3), (84 + i * 15, 12, 3), (81 + i * 15, -18, 3), (75 + i * 15, -18, 3)], 1.6, 'eloxiert', x=s * 15.3, fase=.6, seg=1) for s in (1, -1) for i in range(3)]
    w.platte([(68, -22, 5), (66, -34, 4), (126, -44, 4), (130, -30, 5)], 33, 'eloxiert', fase=2.6, seg=3)
    w.gruppe = 'abzug'; w.platte([(33, 6), (39, 6), (38, -4, 4), (33, -12, 6), (34, -17, 2), (30.5, -18, 2), (27, -9, 8), (29, 0, 4)], 7, 'stahl', fase=1.6, seg=3); w.gruppe = 'fest'
    griffstueck(w)
    # Bedienteile
    for s in (1, -1): w.dreh([(0, 6.5), (3, 6.5), (3.6, 5.8), (3.6, 0)], 'eloxiert', (s * 12, -14, 20), n=22, achse='x', M=Matrix.Identity(4) if s > 0 else Matrix.Translation((0, -28, 0)) @ Matrix.Rotation(math.pi, 4, 'Z')); w.platte([(-14, 17, 2), (-14, 23, 2), (-36, 24.5, 2), (-36, 18.5, 2)], 3.2, 'signal', x=s * 15.2, fase=.9)
    w.platte([(58, 8, 2), (66, 8, 2), (66, 0, 2), (58, 0, 2)], 5, 'signal', x=15.4, fase=1.2); w.platte([(64, 30, 3), (88, 30, 3), (88, 22, 3), (74, 20, 4), (64, 14, 3)], 3.4, 'eloxiert', x=-16, fase=1)
    for y, z in ((-38, 24), (126, 25), (20, 20), (48, 20)): [w.dreh([(0, 3.6), (1.2, 3.6), (1.7, 3.0), (1.7, 0)], 'stahl', (s * 12, y, z), n=16, achse='x', M=Matrix.Identity(4) if s > 0 else Matrix.Translation((0, 2 * y, 0)) @ Matrix.Rotation(math.pi, 4, 'Z')) for s in (1, -1)]
    # Schaft
    w.dreh([(0, 17), (6, 17), (6, 14.6), (176, 14.6), (178, 13), (178, 0)], 'eloxiert', (0, -228, L), n=30); w.dreh([(0, 18.5), (7, 18.5)], 'stahl', (0, -62, L), n=12, fase=.8); [w.kasten((-2.4, -66 + 0, 0), (2.4, -55, 1.6), 'stahl', fase=.5, seg=1, M=Matrix.Translation((0, 0, L)) @ Matrix.Rotation(a * math.pi / 3, 4, 'Y') @ Matrix.Translation((0, 0, 17.8))) for a in range(6)]
    A = [(-108, 74, 6), (-238, 76, 6), (-252, 70, 7), (-256, -34, 9), (-244, -48, 10), (-226, -46, 9), (-214, -22, 20), (-166, 20, 26), (-116, 28, 9), (-104, 36, 6)]; I1 = [(-168, 34, 9), (-205, 2, 14), (-232, -27, 7), (-240, -24, 5), (-239, 34, 6)]; w.platte(A, 33, 'kunst', fase=5.2, seg=4, loch=[I1], bogen=6)
    w.platte([(-112, 80, 5), (-118, 64, 6), (-226, 64, 6), (-234, 72, 5), (-230, 84, 7), (-120, 86, 7)], 38, 'firn', fase=6.5, seg=4, bogen=5); w.platte([(-253, 73, 5), (-262, 70, 6), (-267, -32, 8), (-254, -51, 8), (-246, -47, 4), (-254, -30, 8)], 36, 'gummi', fase=3.4, seg=3)
    [w.platte([(-262 + .2, z), (-268.2, z + 1, 1), (-268.2, z + 6, 1), (-262, z + 7)], 30, 'gummi', fase=1, seg=1) for z in range(-24, 62, 12)]; w.platte([(-176, 23, 3), (-150, 28, 3), (-152, 20, 3), (-172, 14, 3)], 12, 'signal', fase=1.6); [w.schraube((s * 16.6, -126, 46), 'x', 3.4, sinn=s) for s in (1, -1)]; [w.schraube((s * 16.6, -246, 52), 'x', 3.0, sinn=s) for s in (1, -1)]
    # Handschutz, Lauf, Gasrohr
    handschutz(w, 177, 452, 'eloxiert'); w.schiene(177, 448, 70.6, 'eloxiert', hoch=12.4 + 8); w.dreh([(0, 9.2), (190, 9.2), (190, 8.2), (384, 8.2)], 'stahl', (0, 170, L), n=24); w.dreh([(0, 3.1), (196, 3.1)], 'blank', (0, 178, L + 15), n=12); w.platte([(366, 42, 3), (392, 42, 3), (392, 72, 4), (366, 72, 4)], 18, 'stahl', fase=1.6); muendung(w, 512, 11.4, 58)
    # Visierung
    V = leuchtpunkt(w, 74, 91, 'eloxiert'); w.platte([(300, 91), (436, 91), (436, 93.4, 1), (300, 93.4, 1)], 17, 'gummi', fase=.8, seg=1)
    # Lampe links vorn
    w.dreh([(0, 9), (2, 11), (58, 11), (66, 14), (84, 14), (85, 13), (85, 10.8), (82, 10.4), (82, 0)], 'eloxiert', (-36, 356, 52), n=24); w.platte([(372, 44, 2), (404, 44, 2), (404, 60, 2), (372, 60, 2)], 14, 'eloxiert', x=-28, fase=1.4); w.dreh([(81.6, 10.2), (83, 10.2), (83, 0)], 'glas', (-36, 356, 52), n=24, fase=0); [w.kasten((-1.2, 418, 12.9), (1.2, 436, 14.9), 'eloxiert', fase=.5, seg=1, M=Matrix.Translation((-36, 0, 52)) @ Matrix.Rotation(a * math.pi / 5, 4, 'Y')) for a in range(10)]; w.dreh([(-5, 8), (0, 8.4)], 'gummi', (-36, 356, 52), n=20)
    bogenmagazin(w); greifhuelle(w, (177, 440, 46, 23, 26), (74, -8, 172, 22, 22, 58))
    return dict(muendung=[0, 572, L], auswurf=[16, 82, 56], **V, griffe=dict(rechts=dict(art='griff'), links=dict(art='vorne'), magazin=MAGGRIFF))


def abzug(w, y=33): w.gruppe = 'abzug'; d = y - 33; w.platte([(33 + d, 6), (39 + d, 6), (38 + d, -4, 4), (33 + d, -12, 6), (34 + d, -17, 2), (30.5 + d, -18, 2), (27 + d, -9, 8), (29 + d, 0, 4)], 7, 'stahl', fase=1.6, seg=3); w.gruppe = 'fest'


BUEGEL = [(13, 1, 5), (55, 1, 4), (57, -16, 7), (50, -22, 7), (18, -18, 8), (13, -8, 6)]
beid = lambda w, ort, *a, **k: [w.schraube((s * ort[0], ort[1], ort[2]), 'x', *a, sinn=s, **k) for s in (1, -1)]


def sicherung(w, x=12, y=-14, z=20, farbe='signal'):
    for s in (1, -1): w.dreh([(0, 6.2), (3, 6.2), (3.6, 5.5), (3.6, 0)], 'eloxiert', (s * x, y, z), n=20, achse='x', M=Matrix.Identity(4) if s > 0 else Matrix.Translation((0, 2 * y, 0)) @ Matrix.Rotation(math.pi, 4, 'Z')); w.platte([(y, z - 3, 2), (y, z + 3, 2), (y - 21, z + 4.5, 2), (y - 21, z - 1.5, 2)], 3, farbe, x=s * (x + 3.1), fase=.9)


def marder(w):
    """Maschinenpistole MARDER: kurzes Gehäuse, Mantel mit Löchern um den Lauf, Schaft aus zwei Streben."""
    L = LAUF; O = [(-44, 31), (150, 31), (150, 72, 3), (138, 82, 5), (-26, 82, 6), (-44, 68, 8)]; w.platte(O, 14, 'eloxiert', fase=.8); w.platte(O, 8, 'eloxiert', x=-10.5, fase=2.2, seg=3); w.platte(O, 8, 'eloxiert', x=10.5, fase=2.2, seg=3, loch=[[(42, 45, 4), (88, 45, 4), (88, 62, 4), (42, 62, 4)]])
    w.gruppe = 'verschluss'; w.dreh([(-3, 11.5), (70, 11.5)], 'blank', (0, 26, L + 2), n=28); w.platte([(46, 48, 1), (84, 48, 1), (84, 58, 1), (46, 58, 1)], 2, 'stahl', x=11.6, fase=.5, seg=1); w.gruppe = 'fest'
    for s in (1, -1): w.platte([(-36, 52, 4), (30, 52, 4), (38, 62, 6), (38, 76, 4), (-24, 76, 5), (-36, 66, 6)], 2.6, 'oliv', x=s * 14.8, fase=1); [w.platte([(y, 40, 1), (y + 4, 40, 1), (y + 7, 47, 1), (y + 3, 47, 1)], 1.8, 'eloxiert', x=s * 14.9, fase=.5, seg=1) for y in range(100, 142, 9)]
    w.gruppe = 'hebel'; w.dreh([(0, 4.4), (18, 4.4), (20, 6.4), (30, 6.4), (31.5, 5), (31.5, 0)], 'stahl', (12, 118, 68), n=18, achse='x'); w.gruppe = 'fest'; w.platte([(66, 65.5, 2), (134, 65.5, 2), (134, 70.5, 2), (66, 70.5, 2)], 2, 'innen', x=14.1, fase=.4, seg=1)
    w.schiene(-30, 146, 81, 'eloxiert')
    U = [(-50, 34), (-52, 16, 6), (-40, 6, 6), (-6, 4, 6), (3, -3, 5), (9, -25, 7), (54, -29, 7), (62, -24, 5), (66, -44, 5), (112, -50, 5), (118, -40, 5), (124, 4, 8), (150, 10, 6), (150, 34)]; w.platte(U, 25, 'oliv', fase=2.6, seg=3, loch=[BUEGEL], bogen=5); w.platte([(66, 18, 4), (68, -38, 4), (110, -44, 4), (116, -34, 5), (120, 18, 4)], 30, 'oliv', fase=2.6, seg=3)
    for s in (1, -1): [w.platte([(74, z, 2), (110, z - 2, 2), (110, z + 2, 2), (74, z + 4, 2)], 1.6, 'oliv', x=s * 15.2, fase=.6, seg=1) for z in (-30, -20, -10, 0)]
    abzug(w); griffstueck(w); sicherung(w, 12.5); w.platte([(56, 2, 2), (64, 2, 2), (64, -8, 2), (56, -8, 2)], 5, 'signal', x=13.2, fase=1.2); beid(w, (12.6, -38, 24), 3.2); beid(w, (12.6, 138, 22), 3.2)
    # Mantel: Achtkant mit runden Löchern, darin der Lauf; vorn ein dicker Dämpfer
    handschutz(w, 151, 300, 'oliv', z=48, b=22, h=25, schlitz=(24, 10, 8), teil='oliv'); w.schiene(150, 296, 71.4, 'eloxiert', hoch=17.6)
    w.dreh([(0, 8), (70, 8)], 'stahl', (0, 236, L), n=24); w.dreh([(0, 15), (2, 17.5), (118, 17.5), (122, 15.5), (122, 5.5), (118, 5.5), (118, 0)], 'eloxiert', (0, 304, L), n=32); [w.dreh([(0, 17.4), (.8, 18.3), (5, 18.3), (5.8, 17.4)], 'eloxiert', (0, 312 + i * 9, L), n=32, zu=False, fase=.2) for i in range(4)]; [w.kasten((-1.2, 360, 16.4), (1.2, 416, 18.5), 'eloxiert', fase=.5, seg=1, M=Matrix.Translation((0, 0, L)) @ Matrix.Rotation(a * math.pi / 7, 4, 'Y')) for a in range(14)]
    # Anschlag unten vorn, damit die Hand nicht rutscht
    w.platte([(292, 22), (292, 4, 4), (284, -6, 5), (276, 4, 8), (270, 24)], 15, 'kunst', fase=2.4, seg=3)
    # Schaft: Gelenk, zwei Streben, Schulterplatte
    w.platte([(-44, 70, 3), (-44, 34, 3), (-60, 34, 4), (-64, 42, 4), (-64, 64, 4), (-60, 70, 4)], 30, 'stahl', fase=2, seg=3); w.dreh([(0, 5), (38, 5)], 'stahl', (-13, -56, 52), n=14, achse='z', M=Matrix.Translation((0, 0, -19)))
    for s in (1, -1): w.rohr([(s * 11, -60, 60), (s * 11, -150, 60), (s * 11, -232, 58), (s * 11, -250, 40)], 4.6, 'stahl', 14); w.rohr([(s * 11, -60, 44), (s * 11, -130, 40), (s * 11, -210, 4), (s * 11, -244, -26)], 4.6, 'stahl', 14)
    w.platte([(-240, 70, 6), (-254, 72, 5), (-262, 20, 30), (-256, -44, 8), (-242, -42, 6), (-248, 18, 30)], 36, 'gummi', fase=3.6, seg=3); w.platte([(-90, 66, 4), (-196, 66, 4), (-200, 54, 4), (-90, 54, 4)], 30, 'oliv', fase=4, seg=3); w.platte([(-212, 4, 4), (-224, 8, 4), (-226, 54, 4), (-214, 54, 4)], 20, 'stahl', fase=1.6)
    V = leuchtpunkt(w, 46, 89, 'eloxiert', 12); bogenmagazin(w, 72, -12, 158, 14, 20, 40, 'kunst', 'signal', 2)
    greifhuelle(w, (151, 292, 48, 22, 25), (72, -12, 158, 14, 20, 40), (66, 120, -46, 15), ((-46, 150, 31, 82, 14), (-50, 150, 0, 34, 12.5)))
    return dict(muendung=[0, 427, L], auswurf=[15, 66, 54], hub=.042, kreis=1, **V, griffe=dict(rechts=dict(art='griff'), links=dict(art='vorne', ort=(.004, .226, .0225)), magazin=dict(MAGGRIFF, ort=(0, .128, -.098))))


def lawine(w):
    """Vorderschaftrepetierer LAWINE: Stahlgehäuse, Lochring-Visier, sechs Patronen an der Seite."""
    L = LAUF; O = [(-64, 62, 10), (-60, 20, 10), (-40, 6, 8), (-4, 3, 6), (4, -5, 5), (10, -25, 7), (54, -29, 7), (64, -18, 7), (72, 3, 6), (150, 6, 4), (150, 74, 3), (138, 82, 4), (-38, 82, 12)]; w.platte(O, 20, 'stahl', fase=1, loch=[BUEGEL], bogen=5); w.platte(O, 9, 'eloxiert', x=-13, fase=2.6, seg=3, loch=[BUEGEL], bogen=5); w.platte(O, 9, 'eloxiert', x=13, fase=2.6, seg=3, loch=[BUEGEL, [(40, 42, 5), (116, 42, 5), (116, 66, 5), (40, 66, 5)]], bogen=5)
    w.gruppe = 'verschluss'; w.dreh([(-2, 13), (96, 13)], 'blank', (0, 28, L + 2), n=30); w.platte([(44, 46, 1), (108, 46, 1), (108, 62, 1), (44, 62, 1)], 3, 'stahl', x=12.6, fase=.5, seg=1); w.gruppe = 'fest'; w.platte([(72, 1.5), (136, 1.5), (136, 5), (72, 5)], 22, 'innen', fase=.6, seg=1)
    for s in (1, -1): beid(w, (17.6, -34, 20), 3.6); w.platte([(-50, 70, 4), (30, 70, 4), (30, 75, 2), (-44, 75, 3)], 1.4, 'eloxiert', x=s * 17.6, fase=.5, seg=1)
    abzug(w); griffstueck(w, 'sand', 'griff'); w.dreh([(0, 5), (38, 5)], 'signal', (-19, 60, -12), n=18, achse='x')
    # Lauf, Röhre, Klammer
    w.dreh([(0, 14), (26, 14), (26, 11.6), (404, 11.6), (404, 12.6), (420, 12.6), (420, 9.2), (404, 9.2), (404, 0)], 'stahl', (0, 148, L), n=32); w.dreh([(0, 13.4), (356, 13.4), (356, 15.4), (384, 15.4), (388, 13), (388, 0)], 'eloxiert', (0, 148, 24), n=30); w.platte([(486, 8, 4), (512, 8, 4), (512, 66, 5), (486, 66, 5)], 15, 'stahl', fase=1.8); beid(w, (7.6, 499, 38), 3)
    w.platte([(150, 63), (560, 63), (560, 68.6, 1), (150, 68.6, 1)], 7.6, 'eloxiert', fase=.8, seg=1); [w.kasten((-3.3, y, 62.2), (3.3, y + 6, 64), 'innen', fase=0) for y in range(170, 540, 24)]
    w.gruppe = 'vorderschaft'; w.dreh([(0, 16), (2, 20), (10, 22.4), (18, 22.4), (19.5, 20.4)], 'sand', (0, 214, 24), n=30, zu=False); q = [(19.5, 20.4)]
    for i in range(7): a = 22 + i * 15; q += [(a, 22.6), (a + 9, 22.6), (a + 11.5, 20.2), (a + 13, 20.2)]
    w.dreh(q + [(128, 23), (142, 23.4), (150, 21), (152, 15)], 'sand', (0, 214, 24), n=30, zu=False); w.platte([(210, 30, 2), (226, 30, 2), (226, 40, 2), (150, 40, 2), (150, 34, 2), (206, 34, 2)], 3, 'stahl', x=-15, fase=.6, seg=1); w.platte([(210, 30, 2), (226, 30, 2), (226, 40, 2), (150, 40, 2), (150, 34, 2), (206, 34, 2)], 3, 'stahl', x=15, fase=.6, seg=1); w.gruppe = 'fest'
    # Schaft
    w.platte([(-60, 66, 8), (-238, 74, 8), (-246, -44, 10), (-222, -52, 12), (-168, -6, 30), (-110, 14, 30), (-62, 18, 8)], 35, 'sand', fase=7.5, seg=4, bogen=6, loch=[[(-170, 30, 12), (-214, 36, 10), (-216, -8, 10), (-186, 12, 20)]]); w.platte([(-244, 72, 5), (-258, 70, 7), (-266, 14, 40), (-258, -46, 9), (-243, -48, 5)], 38, 'gummi', fase=4, seg=3); [w.platte([(-262, z), (-267.5, z + 1, 1), (-267.5, z + 5, 1), (-262, z + 6)], 28, 'gummi', fase=1, seg=1) for z in range(-28, 56, 12)]; w.platte([(-90, 78, 5), (-100, 64, 5), (-212, 66, 5), (-216, 82, 6), (-98, 82, 6)], 38, 'kunst', fase=6, seg=4)
    # Patronen links
    w.platte([(4, 26, 3), (132, 26, 3), (132, 50, 3), (4, 50, 3)], 5, 'kunst', x=-20, fase=1.4)
    for i in range(6): y = 14 + i * 21.5; w.dreh([(0, 11), (2.4, 11), (2.4, 10), (17, 10), (17, 9.7)], 'messing', (-31, y, 12), n=20, achse='z'); w.dreh([(17, 9.9), (60, 9.9), (64, 7.5), (64, 0)], 'signal', (-31, y, 12), n=20, achse='z'); w.platte([(y - 11.5, 30, 2), (y + 11.5, 30, 2), (y + 11.5, 46, 2), (y - 11.5, 46, 2)], 11, 'kunst', x=-25, fase=2)
    w.gruppe = 'patrone'; w.dreh([(0, 11), (2.4, 11), (2.4, 10), (17, 10), (17, 9.8)], 'messing', (0, 72, -4), n=20); w.dreh([(17, 9.9), (60, 9.9), (64, 7.5), (64, 0)], 'signal', (0, 72, -4), n=20); w.gruppe = 'fest'
    # Lochring hinten, Balken vorn
    z = 97; w.kasten((-14, -26, 80), (14, 6, 88), 'eloxiert', fase=1.6); N = Matrix.Translation((0, 0, z)); w.dreh([(0, 8.2), (0, 12.4), (1, 13), (7, 13), (8, 12.4), (8, 8.2)], 'eloxiert', (0, -14, z), n=36, zu=False); w.dreh([(8, 8.2), (0, 8.2)], 'eloxiert', (0, -14, z), n=36, zu=False, fase=0)
    w.platte([(-20, 86, 3), (-2, 86, 3), (-2, z - 9, 2), (-18, z - 9, 2)], 9, 'eloxiert', fase=1.2); [w.platte([(-22, 84, 2), (2, 84, 2), (0, 104, 6), (-14, 106, 6)], 3, 'eloxiert', x=s * 15.5, fase=.9) for s in (1, -1)]
    w.platte([(534, 66), (562, 66), (556, z - 1, 2), (549, z - 1, 2)], 3.4, 'eloxiert', fase=.6); w.dreh([(0, 1.9), (10, 1.9)], 'signal', (0, 545, z - 1), n=14); [w.platte([(530, 66), (564, 66), (556, z + 4, 4), (546, z + 4, 4)], 2.4, 'eloxiert', x=s * 9.5, fase=.7) for s in (1, -1)]; w.kasten((-11, 530, 64), (11, 564, 68), 'eloxiert', fase=1)
    greifhuelle(w, (216, 360, 24, 21, 21), None, None, ((-60, 150, 33, 82, 17.5), (-60, 150, 3, 34, 17.5)))
    return dict(muendung=[0, 568, L], auswurf=[18, 84, 54], visier=[0, -10, z], hub=.060, pump=.072, griffe=dict(rechts=dict(art='griff'), links=dict(art='vorne', ort=(.004, .288, .0005)), magazin=dict(art='fest', ort=(.002, .104, -.036), F_=(-.62, .74, .12), N_=(.10, -.16, 1), W={'index_01': (22, -3), 'index_02': (36, 0), 'index_03': (22, 0), 'middle_01': (24, 0), 'middle_02': (38, 0), 'middle_03': (24, 0), 'ring_01': (30, 2), 'ring_02': (44, 0), 'ring_03': (28, 0), 'pinky_01': (36, 4), 'pinky_02': (48, 0), 'pinky_03': (30, 0), 'thumb_01': (6, 10), 'thumb_02': (16, 0), 'thumb_03': (20, 0)})))


def firn(w):
    """Repetiergewehr FIRN .338: helles Chassis mit Daumenloch, schwerer Lauf, grosses Zielfernrohr, Zweibein angeklappt."""
    L = LAUF; w.dreh([(0, 15), (3, 17.5), (236, 17.5), (240, 15.5)], 'stahl', (0, -44, L), n=36); w.platte([(28, 46, 4), (108, 46, 4), (108, 64, 4), (28, 64, 4)], 4, 'innen', x=15.6, fase=.4, seg=1); w.schiene(-34, 168, 66, 'eloxiert')
    C = [(-62, 46, 6), (-62, 16, 8), (-40, 6, 6), (-6, 4, 6), (3, -3, 5), (9, -25, 7), (54, -29, 7), (64, -20, 6), (74, -24, 6), (136, -26, 6), (146, -2, 10), (196, 6, 14), (540, 12, 16), (556, 26, 8), (556, 42, 6), (196, 46, 4)]; w.platte(C, 18, 'firn', fase=.8, loch=[BUEGEL], bogen=5)
    for s in (1, -1): w.platte(C, 10, 'firn', x=s * 14, fase=3, seg=3, loch=[BUEGEL, *[[(y, 20, 5), (y + 42, 21, 5), (y + 48, 33, 5), (y + 6, 32, 5)] for y in range(214, 480, 62)]], bogen=5); [w.platte([(y - 2, 18, 5), (y + 44, 19, 5), (y + 50, 35, 5), (y + 4, 34, 5)], 2, 'eloxiert', x=s * 12, fase=.5, seg=1) for y in range(214, 480, 62)]; beid(w, (19, 180, 26), 3.6); beid(w, (19, 496, 26), 3.6); beid(w, (19, -46, 28), 3.6)
    abzug(w); griffstueck(w, 'firn', 'griff')
    w.gruppe = 'magazin'; w.platte([(76, 14, 2), (134, 14, 2), (136, -56, 5), (78, -50, 5)], 24, 'kunst', fase=2.4, seg=3); w.platte([(74, -46, 3), (74, -54, 3), (140, -62, 3), (140, -54, 3)], 27, 'signal', fase=2, seg=3); [w.platte([(84, z, 2), (128, z - 3, 2), (128, z + 3, 2), (84, z + 6, 2)], 2, 'kunst', x=s * 12.4, fase=.8) for z in (-44, -32) for s in (1, -1)]; w.dreh([(-6, 5.6), (22, 5.6), (30, 4.2), (36, 4.2)], 'messing', (0, 86, 16), n=16); w.dreh([(36, 4.1), (50, 1.4), (53, .2)], 'kupfer', (0, 86, 16), n=14); w.gruppe = 'fest'
    # Kammer mit Griff rechts
    w.gruppe = 'kammer'; w.dreh([(-58, 0), (-58, 9), (-54, 11.5), (-8, 11.5), (-8, 10.6), (88, 10.6)], 'blank', (0, 8, L), n=30); K = Matrix.Translation((0, -24, L)) @ Matrix.Rotation(math.radians(38), 4, 'Y'); w.dreh([(8, 6), (30, 4.6), (52, 4.2), (56, 7), (62, 10.4), (72, 11), (79, 8.4), (82, 0)], 'stahl', (0, 0, 0), n=22, achse='x', M=K); [w.dreh([(62 + i * 4, 11.2), (63 + i * 4, 11.9), (64.4 + i * 4, 11.2)], 'gummi', (0, 0, 0), n=22, achse='x', M=K, zu=False, fase=.1) for i in range(3)]; w.gruppe = 'fest'
    # Lauf: kanneliert, grosse Bremse
    w.dreh([(0, 16), (60, 16), (90, 12.4), (560, 10.4)], 'stahl', (0, 190, L), n=32); [w.kasten((-1.6, 300, 9.2), (1.6, 640, 11.3), 'innen', fase=.6, seg=1, M=Matrix.Translation((0, 0, L)) @ Matrix.Rotation(a * math.pi / 4 + .39, 4, 'Y')) for a in range(8)]
    w.dreh([(0, 11), (4, 15.5), (14, 15.5)], 'stahl', (0, 744, L), n=30, zu=False); [w.platte([(-17, L - 13, 5), (17, L - 13, 5), (17, L + 13, 5), (-17, L + 13, 5)], 9, 'stahl', x=762 + i * 20, fase=1.6, achse='y') for i in range(4)]; w.dreh([(0, 10), (80, 10)], 'innen', (0, 752, L), n=20, zu=False); w.kasten((-16.4, 752, L - 12.4), (16.4, 826, L - 8), 'stahl', fase=1); w.kasten((-16.4, 752, L + 8), (16.4, 826, L + 12.4), 'stahl', fase=1); w.dreh([(77.5, 5), (77, 5)], 'innen', (0, 750, L), n=20, fase=0)
    # Schaft mit Daumenloch, Backe, Kappe
    w.platte([(-60, 50, 6), (-120, 66, 20), (-292, 66, 7), (-298, -52, 10), (-270, -62, 12), (-214, -32, 24), (-150, -16, 30), (-112, -40, 20), (-62, 12, 6)], 34, 'firn', fase=6.5, seg=4, bogen=6, loch=[[(-98, 40, 14), (-140, 44, 16), (-136, 2, 18), (-104, -4, 12)], [(-190, 44, 8), (-262, 46, 8), (-266, -20, 10), (-232, -8, 14)]]); w.platte([(-128, 74, 6), (-134, 84, 8), (-250, 84, 8), (-254, 74, 6)], 34, 'kunst', fase=7, seg=4); [w.dreh([(0, 4), (18, 4)], 'stahl', (0, y, 62), n=14, achse='z') for y in (-160, -224)]; w.platte([(-298, 62, 5), (-312, 60, 6), (-318, 6, 50), (-311, -56, 9), (-297, -56, 5)], 37, 'gummi', fase=4, seg=3); w.platte([(-292, 64, 3), (-299, 64, 3), (-299, -58, 3), (-292, -58, 3)], 35, 'signal', fase=1)
    # Fernrohr
    z = 112; w.dreh([(0, 20), (1, 22.6), (30, 23.4), (46, 23.4), (54, 21), (60, 17)], 'eloxiert', (0, -118, z), n=40, zu=False); w.dreh([(0, 17), (252, 17)], 'eloxiert', (0, -60, z), n=40, zu=False); w.dreh([(0, 17), (26, 24), (54, 30.5), (100, 31), (102, 29.5), (102, 27.6), (88, 27)], 'eloxiert', (0, 186, z), n=44, zu=False); w.dreh([(0, 27), (.5, 0)], 'glas', (0, 278, z), n=40, zu=False, fase=0); w.dreh([(0, 0), (.5, 19.6)], 'glas', (0, -114, z), n=40, zu=False, fase=0); w.dreh([(0, 20), (3, 19.6)], 'eloxiert', (0, -117, z), n=40, zu=False, fase=0)
    [w.dreh([(y, 23.5), (y + 1, 24.3), (y + 2.6, 23.5)], 'gummi', (0, -118, z), n=40, zu=False, fase=.1) for y in range(33, 46, 4)]; w.kasten((-19, 46, z - 19), (19, 88, z + 19), 'eloxiert', fase=6, seg=3)
    w.dreh([(17, 13), (22, 13), (22, 15), (38, 15), (39.5, 13.6), (39.5, 0)], 'eloxiert', (0, 67, z), n=30, achse='z'); w.dreh([(17, 12), (22, 12), (22, 13.6), (34, 13.6), (35.4, 12), (35.4, 0)], 'eloxiert', (0, 67, z), n=28, achse='x'); w.dreh([(39.6, 5), (40, 5), (40, 0)], 'signal', (0, 67, z), n=18, achse='z')
    for y in (8, 128): w.platte([(-19, 74, 3), (19, 74, 3), (20, z - 6, 6), (22, z + 2, 2), (-22, z + 2, 2), (-20, z - 6, 6)], 22, 'eloxiert', x=y, fase=1.8, achse='y', loch=[]); w.dreh([(-11, 21), (11, 21)], 'eloxiert', (0, y, z), n=36); beid(w, (20, y - 5, z), 2.8); beid(w, (20, y + 5, z), 2.8)
    # Zweibein
    w.platte([(508, 14, 3), (548, 16, 3), (546, 0, 4), (512, -2, 4)], 30, 'eloxiert', fase=2)
    for s in (1, -1): w.rohr([(s * 18, 528, 2), (s * 20, 440, -3), (s * 20, 350, -4)], 5.4, 'eloxiert', 14); w.rohr([(s * 20, 352, -4), (s * 20, 290, -4)], 4, 'stahl', 12); w.dreh([(-13, 7), (0, 8), (4, 6)], 'gummi', (s * 20, 290, -4), n=16)
    greifhuelle(w, (196, 500, 28, 19, 17), (76, 14, 70, 2, 24, 58), None, ((-62, 196, 33, 69, 17), (-60, 146, 2, 34, 18)))
    return dict(muendung=[0, 830, L], auswurf=[18, 64, 56], visier=[0, -118, z], hub=.082, kammer=[0, 0, L], knauf=[56.7, -24, 7.7], griffe=dict(rechts=dict(art='griff'), links=dict(art='vorne', ort=(.004, .300, .0085)), magazin=dict(MAGGRIFF, ort=(0, .150, -.040)), kammer=dict(art='fest', rechts=True, ort=(.066, -.034, .018), F_=(-.28, .90, -.20), N_=(-.62, -.05, .55), W={'index_01': (34, -2), 'index_02': (62, 0), 'index_03': (36, 0), 'middle_01': (40, 0), 'middle_02': (66, 0), 'middle_03': (38, 0), 'ring_01': (50, 2), 'ring_02': (70, 0), 'ring_03': (40, 0), 'pinky_01': (54, 4), 'pinky_02': (70, 0), 'pinky_03': (40, 0), 'thumb_01': (4, 10), 'thumb_02': (20, 0), 'thumb_03': (26, 0)})))


def foehn(w):
    """Leichtes Maschinengewehr FÖHN 48: langes Gehäuse mit Deckel, Trommel, Tragegriff an der Seite, Zweibein."""
    L = LAUF; O = [(-58, 30), (232, 30), (232, 84, 4), (216, 90, 4), (-40, 90, 5), (-58, 76, 6)]; w.platte(O, 22, 'eloxiert', fase=.8); w.platte(O, 9, 'eloxiert', x=-15, fase=2.6, seg=3); w.platte(O, 9, 'eloxiert', x=15, fase=2.6, seg=3, loch=[[(60, 44, 4), (126, 44, 4), (126, 64, 4), (60, 64, 4)]])
    w.gruppe = 'verschluss'; w.dreh([(-3, 13), (104, 13)], 'blank', (0, 34, L + 2), n=30); w.platte([(66, 47, 1), (116, 47, 1), (116, 60, 1), (66, 60, 1)], 2.6, 'stahl', x=14.5, fase=.5, seg=1); w.gruppe = 'fest'
    for s in (1, -1): w.platte([(-46, 70, 3), (52, 70, 3), (62, 78, 4), (212, 78, 4), (212, 86, 3), (-38, 86, 4)], 2.4, 'sand', x=s * 20, fase=.9); [w.platte([(y, 38, 2), (y + 12, 38, 2), (y + 18, 56, 3), (y + 6, 56, 3)], 2, 'eloxiert', x=s * 19.8, fase=.7, seg=1) for y in range(146, 212, 20)]; beid(w, (20, -44, 44), 3.6); beid(w, (20, 222, 40), 3.6)
    w.gruppe = 'hebel'; w.platte([(118, 64, 2), (134, 64, 2), (134, 74, 2), (118, 74, 2)], 22, 'stahl', x=28, fase=1.6); w.dreh([(0, 7), (20, 7), (22, 5.6), (22, 0)], 'kunst', (36, 126, 69), n=18, achse='x'); w.gruppe = 'fest'; w.platte([(66, 67, 1), (206, 67, 1), (206, 71, 1), (66, 71, 1)], 2, 'innen', x=19.6, fase=.3, seg=1)
    w.schiene(-38, 210, 89, 'eloxiert')
    U = [(-60, 34), (-60, 16, 6), (-40, 6, 6), (-6, 4, 6), (3, -3, 5), (9, -25, 7), (54, -29, 7), (64, -18, 7), (72, 4, 8), (156, 8, 6), (176, 18, 10), (232, 22, 4), (232, 34)]; w.platte(U, 32, 'sand', fase=3, seg=3, loch=[BUEGEL], bogen=5); w.platte([(76, 22, 3), (150, 22, 3), (148, -2, 4), (80, -4, 4)], 42, 'eloxiert', fase=2.6, seg=3)
    abzug(w); griffstueck(w, 'sand', 'griff'); sicherung(w, 16.4); w.platte([(60, 16, 3), (74, 16, 3), (74, 4, 3), (60, 4, 3)], 38, 'signal', fase=1.6)
    # Trommel
    w.gruppe = 'magazin'; w.platte([(84, 18, 2), (144, 18, 2), (144, -30), (84, -30)], 30, 'kunst', fase=2); w.dreh([(0, 46), (2, 54), (6, 57), (22, 57), (24, 54.6), (28, 54.6), (30, 57), (46, 57), (48, 54.6), (52, 54.6), (54, 57), (68, 57), (72, 54), (74, 46), (74, 20), (72, 18), (72, 0)], 'kunst', (0, 77, -54), n=44); w.dreh([(74, 44), (75.4, 43), (75.4, 23), (74, 22)], 'signal', (0, 77, -54), n=44, zu=False, fase=.3); w.dreh([(70, 17), (78, 17), (80, 14), (80, 0)], 'eloxiert', (0, 77, -54), n=28); [w.kasten((-3, 149, 22), (3, 153.6, 40), 'kunst', fase=1, M=Matrix.Translation((0, 0, -54)) @ Matrix.Rotation(a * math.pi / 4, 4, 'Y')) for a in range(8)]; [w.kasten((-2.4, 80, 54), (2.4, 148, 59), 'kunst', fase=1.2, M=Matrix.Translation((0, 0, -54)) @ Matrix.Rotation(a * math.pi / 9 + .17, 4, 'Y')) for a in range(18)]; w.dreh([(-8, 4.8), (12, 4.8), (18, 3.7), (24, 3.2)], 'messing', (0, 100, 21), n=14); w.dreh([(24, 3.1), (34, 1.6), (38, .2)], 'kupfer', (0, 100, 21), n=14); w.gruppe = 'fest'
    # Lauf und Mantel
    handschutz(w, 233, 486, 'sand', z=50, b=26, h=29, schlitz=(46, 13, 10), teil='sand'); w.schiene(232, 480, 77.6, 'eloxiert', hoch=19.4); w.dreh([(0, 13), (120, 13), (122, 11), (300, 11), (300, 14), (330, 14), (330, 10), (424, 10)], 'stahl', (0, 200, L), n=28); [w.dreh([(0, 11), (1, 15.4), (4, 15.4), (5, 11)], 'stahl', (0, 500 + i * 10, L), n=28, zu=False, fase=.2) for i in range(9)]; muendung(w, 622, 13.5, 66, 6)
    # Tragegriff links angeklappt
    w.rohr([(-26, 250, 60), (-44, 262, 62), (-46, 300, 64), (-46, 350, 64), (-44, 388, 62), (-26, 400, 60)], 5.2, 'eloxiert', 14); w.dreh([(0, 9), (3, 10), (66, 10), (69, 9)], 'griff', (-46, 292, 64), n=20)
    # Schaft
    w.platte([(-58, 78, 5), (-76, 82, 6), (-76, 28, 6), (-58, 32, 5)], 34, 'eloxiert', fase=2.4, seg=3); w.platte([(-74, 78, 6), (-248, 80, 7), (-256, -48, 10), (-230, -56, 12), (-196, -30, 20), (-150, 12, 30), (-74, 30, 6)], 34, 'sand', fase=6, seg=4, bogen=6, loch=[[(-108, 62, 8), (-170, 64, 10), (-166, 34, 16), (-110, 44, 8)], [(-190, 62, 8), (-230, 62, 8), (-234, -24, 9), (-214, -20, 12), (-188, 20, 20)]]); w.platte([(-252, 78, 5), (-268, 76, 7), (-274, 12, 50), (-267, -50, 9), (-252, -52, 5)], 39, 'gummi', fase=4, seg=3); w.platte([(-96, 84, 5), (-102, 74, 5), (-218, 74, 5), (-222, 90, 7), (-104, 90, 7)], 39, 'kunst', fase=6.5, seg=4)
    # Zweibein
    w.platte([(530, 42, 4), (566, 42, 4), (566, 20, 5), (534, 18, 5)], 34, 'eloxiert', fase=2.2)
    for s in (1, -1): w.rohr([(s * 17, 548, 24), (s * 19, 470, 14), (s * 19, 372, 12)], 5.8, 'eloxiert', 14); w.rohr([(s * 19, 374, 12), (s * 19, 318, 11)], 4.2, 'stahl', 12); w.dreh([(-14, 8), (0, 8.6), (4, 6.4)], 'gummi', (s * 19, 318, 11), n=16)
    V = leuchtpunkt(w, 92, 97, 'eloxiert'); greifhuelle(w, (233, 470, 46, 27, 36), None, None, ((-58, 232, 33, 90, 19.5), (-60, 232, 3, 34, 16)))
    w.gruppe = '_mag'; w.dreh([(0, 57), (74, 57)], 'kunst', (0, 77, -54), n=30); w.gruppe = 'fest'
    return dict(muendung=[0, 690, L], auswurf=[20, 92, 54], hub=.055, **V, griffe=dict(rechts=dict(art='griff'), links=dict(art='vorne', ort=(.004, .322, .0085)), magazin=dict(art='vorne', an='_mag', ort=(-.018, .110, -.122), F_=(-.58, .74, .22), N_=(-.38, -.08, .92), ab={'thumb_01': (-10, 20)})))


def kauz(w):
    """Pistole KAUZ 9: Schlitten mit schrägen Fenstern, heller Lauf, griffiger Rahmen."""
    L = 29; S_ = [(-54, 16), (140, 16), (140, 40, 4), (132, 44.5, 4), (-44, 44.5, 4), (-54, 34, 5)]; fen = [[(y, 27, 2), (y + 9, 27, 2), (y + 14, 38, 2), (y + 5, 38, 2)] for y in (78, 94, 110)]; w.gruppe = 'verschluss'
    w.platte(S_, 5.6, 'stahl', x=-10.6, fase=1.8, seg=3, loch=fen); w.platte([(-54, 16), (140, 16), (140, 40, 4), (132, 44.5, 4), (66, 44.5), (66, 27, 2), (30, 27, 2), (30, 44.5), (-44, 44.5, 4), (-54, 34, 5)], 5.6, 'stahl', x=10.6, fase=1.8, seg=3, loch=fen); w.platte([(-52, 37), (30, 37), (30, 44.6), (-43, 44.6, 4), (-50, 38, 3)], 20, 'stahl', fase=1); w.platte([(66, 37), (138, 37), (138, 40, 3), (132, 44.6, 3), (66, 44.6)], 20, 'stahl', fase=1); w.platte([(-54, 17), (28, 17), (28, 40), (-46, 40), (-53, 34, 4)], 17, 'stahl', fase=.8); w.kasten((-9, 126, 17), (9, 138, 22), 'stahl', fase=1)
    for s in (1, -1): [w.platte([(y, 19, 1), (y + 3.4, 19, 1), (y + 8.4, 41, 1), (y + 5, 41, 1)], 1.7, 'stahl', x=s * 13.3, fase=.6, seg=1) for y in [*range(-50, -14, 7), *range(122, 130, 7)]]; w.platte([(2, 24, 2), (22, 24, 2), (22, 30, 2), (2, 30, 2)], 1, 'firn', x=s * 13.5, fase=.3, seg=1)
    w.kasten((-10, -46, 43), (10, -36, 48.4), 'eloxiert', fase=1); [w.kasten((s * 2.1 if s > 0 else -8.6, -45, 47), (8.6 if s > 0 else -2.1, -37, 52.5), 'eloxiert', fase=.6) for s in (1, -1)]; [w.dreh([(0, 1.25), (1.2, 1.25), (1.2, 0)], 'signal', (s * 5.2, -46.1, 49.8), n=12, fase=0) for s in (1, -1)]; w.platte([(118, 43), (132, 43), (130, 52.4, 1), (121, 52.4, 1)], 3.4, 'eloxiert', fase=.5); w.dreh([(0, 1.4), (1, 1.4), (1, 0)], 'signal', (0, 119.6, 49.9), n=14, fase=0); w.gruppe = 'fest'
    w.dreh([(0, 9), (36, 9), (36, 7.6), (118, 7.6), (118, 4.6), (112, 4.6), (112, 0)], 'messing', (0, 26, L), n=28); w.kasten((-9, 28, 20), (9, 66, 41), 'blank', fase=1); w.dreh([(0, 4.4), (96, 4.4)], 'stahl', (0, 36, 19), n=16)
    R = [(-54, 16), (-58, 10, 4), (-48, 3, 5), (-6, 4, 6), (3, -3, 5), (9, -24, 7), (52, -28, 7), (62, -20, 7), (66, 0, 6), (134, 1, 4), (136, 16)]; w.platte(R, 24, 'kunst', fase=2, seg=3, loch=[BUEGEL], bogen=5); [w.kasten((-11, y, -1.6), (11, y + 5, 2), 'kunst', fase=.6) for y in range(78, 132, 10)]; w.platte([(60, 4, 2), (134, 4, 2), (134, 12, 2), (60, 12, 2)], 26, 'kunst', fase=1)
    abzug(w); griffstueck(w, 'kunst', 'griff'); [w.platte([(-34, 8, 3), (2, 8, 3), (2, 13, 2), (-34, 13, 2)], 2.6, 'eloxiert', x=s * 12.8, fase=.9) for s in (1, -1)]; w.dreh([(0, 5), (3, 5), (3.6, 4), (3.6, 0)], 'signal', (-15.6, 4, -6), n=18, achse='x', M=Matrix.Translation((-12, 0, 0))); beid(w, (12.4, 72, 8), 2.4)
    w.gruppe = 'magazin'; w.platte([(-50, 12), (-14, 12), (-19, -90), (-52, -90), (-44, -46, 30)], 19, 'stahl', fase=1.6); w.platte([(-9, -91, 4), (-10, -101, 4), (-62, -102, 5), (-60, -92, 4)], 33, 'kunst', fase=3, seg=3); w.platte([(-14, -99), (-16, -104, 2), (-56, -105, 2), (-56, -99)], 27, 'signal', fase=1.2); w.dreh([(-6, 4.6), (10, 4.6)], 'messing', (0, -38, 14), n=14); w.dreh([(10, 4.5), (16, 3), (19, .4)], 'kupfer', (0, -38, 14), n=14); w.gruppe = 'fest'
    w.gruppe = '_huelle'; griffstueck(w); w.kasten((-12.5, -50, 2), (12.5, 134, 82), 'kunst', fase=1); w.kasten((-11, 9, -28), (11, 62, -22), 'kunst', fase=2); w.gruppe = '_faust'; w.platte([(-22, -52, 10), (12, -52, 10), (26, -20, 16), (24, 20, 14), (-4, 27, 16), (-30, 18, 12), (-30, -22, 12)], 74, 'kunst', x=-48, fase=5, seg=3, achse='z'); w.kasten((-13, -52, 0), (13, 138, 44), 'kunst', fase=1); w.gruppe = 'fest'
    return dict(muendung=[0, 146, L], auswurf=[10, 48, 42], visier=[0, -41, 51], hub=.036, griffe=dict(rechts=dict(art='griff'), links=dict(art='vorne', an='_faust', ort=(-.040, .002, -.052), F_=(-.52, .84, .02), N_=(-.86, -.50, .05), fest=('thumb',), ab={'thumb_01': (10, 25), 'thumb_02': (0, 0), 'thumb_03': (8, 0), 'index_01': (10, -3)}), magazin=dict(art='fest', ort=(-.004, -.030, -.128), F_=(-.50, .80, .10), N_=(.02, -.10, 1), W={k + '_0' + str(i): (v[i - 1], 0) for k, v in dict(index=(24, 40, 26), middle=(28, 44, 28), ring=(34, 48, 30), pinky=(40, 52, 32), thumb=(8, 18, 22)).items() for i in (1, 2, 3)})))


WAFFEN = dict(grat=grat, marder=marder, lawine=lawine, firn=firn, foehn=foehn, kauz=kauz)



def schau(name, aus, proben=40):
    """Bilder zum Prüfen: rechts, links schräg, Blick des Spielers."""
    s = bpy.context.scene; s.view_settings.view_transform = 'AgX'; w = s.world = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.32, .36, .42, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    def flaeche(ort, ziel, g, watt, f): l = bpy.data.lights.new('l', 'AREA'); l.size = g; l.energy = watt; l.color = f; o = bpy.data.objects.new('l', l); bpy.context.collection.objects.link(o); o.location = ort; o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
    m = (0, .15, .02); flaeche((1.2, .5, 1.3), m, .8, 26, (1, .93, .84)); flaeche((-1.4, -.2, .8), m, 1.0, 14, (.75, .87, 1)); flaeche((.3, 1.6, .5), m, .5, 10, (1, 1, 1)); flaeche((.6, -.6, -.9), m, 1, 4, (1, .9, .8))
    s.render.film_transparent = False; s.cycles.samples = proben; s.cycles.use_denoising = True; s.render.image_settings.file_format = 'PNG'
    for n, (o, z, b, W, H) in {'rechts': ((1.05, .16, .10), (0, .155, .0), 42, 1500, 640), 'links': ((-.62, .74, .34), (0, .12, .02), 44, 1300, 760), 'auge': ((-.07, -.34, .20), (0, .55, .03), 30, 1280, 720), 'nah': ((.42, .02, .02), (0, .02, -.02), 50, 1000, 800), 'nahl': ((-.40, .10, .0), (0, .02, -.02), 46, 1000, 800)}.items():
        if n not in os.environ.get('KF_BLICK', 'rechts,links,auge').split(','): continue
        c = bpy.data.cameras.new('c'); c.lens = b; c.clip_start = .01; k = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(k); k.location = o; k.rotation_euler = (Vector(z) - Vector(o)).to_track_quat('-Z', 'Y').to_euler(); s.camera = k; s.render.resolution_x = W; s.render.resolution_y = H; s.render.filepath = f'{aus}_{n}.png'; bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    N = sys.argv[1]; was = sys.argv[2] if len(sys.argv) > 2 else 'schau'; aus = os.environ.get('KF_WAFFEN', '/tmp/waffen'); os.makedirs(aus, exist_ok=True); S.leer(); w = Werk(N); punkte = WAFFEN[N](w); G = w.fertig(); griffe = punkte.pop('griffe')
    import haende as H; A = H.griffe(H.laden(), G, griffe) if was in ('backen', 'griffe') else None; [bpy.data.objects.remove(G.pop(g), do_unlink=True) for g in [g for g in G if g.startswith('_')]]; print(N, 'Dreiecke', {g: S.zahl([o]) for g, o in G.items()}, 'ganz', S.zahl(G.values()), flush=True)
    if was == 'backen':
        from packer import Packung
        O = list(G.values()); S.auslegen(O); S.malen(O, os.path.join(aus, N), int(os.environ.get('KF_GROSS', 2048)), int(os.environ.get('KF_PROBEN', 8))); P = Packung(); P.kopf.update(name=N, punkte={k: [round(x * .001, 5) for x in (v[0], v[2], -v[1])] if isinstance(v, list) else v for k, v in punkte.items()}, griffe=H.griffe_kopf(A), teile=S.ausgeben(P, G)); P.schreiben(os.path.join(aus, N + '.bin')); print('Ecken', {g: e['n'] for g, e in P.kopf['teile'].items()})
    if was == 'griffe':   # nur die Handhaltungen in der fertigen Packung erneuern
        import gzip, json, struct
        p = os.path.join(aus, N + '.bin'); r = gzip.decompress(open(p, 'rb').read()); n = struct.unpack('<I', r[:4])[0]; k = json.loads(r[4:4 + n]); k['griffe'] = H.griffe_kopf(A); b = json.dumps(k, separators=(',', ':')).encode(); b += b' ' * (-(len(b) + 4) % 4); open(p, 'wb').write(gzip.compress(struct.pack('<I', len(b)) + b + r[4 + n:], 9)); print('Griffe neu', N, list(k['griffe']))
    if was == 'schau': S.schalten('echt'); schau(N, os.path.join(aus, N), int(os.environ.get('KF_PROBEN', 40)))
