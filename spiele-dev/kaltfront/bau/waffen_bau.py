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


MAGGRIFF = dict(art='vorne', an='_mag', ort=(0, .146, -.098), F_=(-.95, -.05, -.22), N_=(.05, -1, .05), ab={'thumb_01': (4, 8), 'thumb_02': (22, 0), 'thumb_03': (26, 0)}, fest=('thumb',))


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
    leuchtpunkt(w, 74, 91, 'eloxiert'); klappvisier(w, 428, 91); klappvisier(w, -18, 91, False)
    # Lampe links vorn
    w.dreh([(0, 9), (2, 11), (58, 11), (66, 14), (84, 14), (85, 13), (85, 10.8), (82, 10.4), (82, 0)], 'eloxiert', (-36, 356, 52), n=24); w.platte([(372, 44, 2), (404, 44, 2), (404, 60, 2), (372, 60, 2)], 14, 'eloxiert', x=-28, fase=1.4); w.dreh([(81.6, 10.2), (83, 10.2), (83, 0)], 'glas', (-36, 356, 52), n=24, fase=0); [w.kasten((-1.2, 418, 12.9), (1.2, 436, 14.9), 'eloxiert', fase=.5, seg=1, M=Matrix.Translation((-36, 0, 52)) @ Matrix.Rotation(a * math.pi / 5, 4, 'Y')) for a in range(10)]; w.dreh([(-5, 8), (0, 8.4)], 'gummi', (-36, 356, 52), n=20)
    bogenmagazin(w); greifhuelle(w, (177, 440, 46, 23, 26), (74, -8, 172, 22, 22, 58))
    return dict(muendung=[0, 572, L], auswurf=[16, 82, 56], visier=[0, 74, 91 + 14 + 17], griffe=dict(rechts=dict(art='griff'), links=dict(art='vorne'), magazin=MAGGRIFF))


WAFFEN = dict(grat=grat)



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
    import haende as H; A = H.griffe(H.laden(), G, griffe) if was == 'backen' else None; [bpy.data.objects.remove(G.pop(g), do_unlink=True) for g in [g for g in G if g.startswith('_')]]; print(N, 'Dreiecke', {g: S.zahl([o]) for g, o in G.items()}, 'ganz', S.zahl(G.values()), flush=True)
    if was == 'backen':
        from packer import Packung
        O = list(G.values()); S.auslegen(O); S.malen(O, os.path.join(aus, N), int(os.environ.get('KF_GROSS', 2048)), int(os.environ.get('KF_PROBEN', 8))); P = Packung(); P.kopf.update(name=N, punkte={k: [round(x * .001, 5) for x in (v[0], v[2], -v[1])] if isinstance(v, list) else v for k, v in punkte.items()}, griffe=H.griffe_kopf(A), teile=S.ausgeben(P, G)); P.schreiben(os.path.join(aus, N + '.bin')); print('Ecken', {g: e['n'] for g, e in P.kopf['teile'].items()})
    if was == 'schau': S.schalten('echt'); schau(N, os.path.join(aus, N), int(os.environ.get('KF_PROBEN', 40)))
