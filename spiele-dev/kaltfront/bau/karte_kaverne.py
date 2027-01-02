"""Karte 1 «Kaverne»: Flugzeugkaverne einer Bergfestung. Drei Wege, zwei Ziele (A Depot, B Kraftwerk), Galerie oben.
Aufruf: karte_kaverne.py foto [Nummern] | backen [schnell] | plan
Achsen hier: x Ost, y Nord, z oben (Spiel: x, z, -y)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from luft import *
from dinge import *
import dinge
NAME = 'kaverne'; AUS = os.environ.get('KF_AUS') or os.path.join(os.path.dirname(Q), 'aus_' + NAME); os.makedirs(AUS, exist_ok=True); was = sys.argv[1:] or ['foto']
S = neu(); random.seed(11); grundstoffe(); dingstoffe(); KOLL.clear()
OB = 3.9   # Höhe des oberen Stockwerks
SO = [(.10, 'streifen'), (1.22, 'farbe'), (1.29, 'streifen')]; SK = [(.12, 'streifen'), (2.05, 'kachel'), (2.12, 'streifen')]; SU = [(.10, 'streifen'), (1.10, 'farbe'), (1.15, 'streifen')]
# ---------------------------------------------------------------- Räume
L = Luft()
L.fels('halle', 0, -16, 18, 11, 3.0, 7.0)
L.gewoelbe('torgang', 0, -18.4, -15.6, 4.2, 3.4, 2.6, boden='halle', sockel='beton', decke='beton')
L.kasten('vorplatz', (-24, -33, 0), (24, -18, 13), wand='fels', boden='schnee', decke='beton', feld=3.0)
L.gewoelbe('weststollen', -19.2, -18.4, -.5, 2.2, 1.9, 1.45); L.gewoelbe('querwest', -9.5, -18, -10.2, 1.5, 1.7, .9, achse='x')
L.kasten('depot', (-28, -1, 0), (-14, 15, 6.4), baender=SO, boden='boden'); L.kasten('depottor', (-14.6, -.5, 0), (-10.2, 2.5, 3.0)); L.kasten('galerietor', (-14.6, 9.4, OB), (-9.9, 11.2, OB + 2.2))
L.gewoelbe('bahnstollen', 19.2, -18.4, -2.5, 2.2, 1.9, 1.45); L.gewoelbe('querost', -10.5, 10.2, 18, 1.5, 1.7, .9, achse='x')
L.kasten('kraftwerk', (14, -3, 0), (30, 15, 7.4), baender=SK, boden='halle', wand='beton'); L.kasten('grube', (18.4, 1, -1.3), (27.6, 11, .5), wand='beton', boden='bodenrand'); L.kasten('krafttor', (10.2, 2, 0), (14.6, 5.6, 3.4), boden='halle')
L.gewoelbe('nordgang', 22.8, -23.5, 24.5, 1.9, 1.9, 1.0, achse='x')
L.kasten('nordtor', (-2.4, 17.4, 0), (2.4, 21.6, 3.0)); L.kasten('depotnord', (-22.6, 14.6, 0), (-20, 21.6, 2.7)); L.kasten('kraftnord', (20.4, 14.6, 0), (23, 21.6, 2.7))
L.kasten('unterkunft', (-9, 27.4, 0), (9, 36.4, 3.4), baender=SU, boden='boden'); L.kasten('utuer1', (-6.4, 24.0, 0), (-4.6, 27.8, 2.4)); L.kasten('utuer2', (4.6, 24.0, 0), (6.4, 27.8, 2.4))
L.kasten('kommando', (-7, 19.2, OB), (7, 25.6, OB + 3.1), baender=SU, boden='streifen'); L.kasten('fenster', (-5.2, 17.4, OB + 1.02), (5.2, 19.6, OB + 2.7)); L.kasten('ktuer', (-10.2, 17.4, OB), (-8.3, 21.8, OB + 2.2), boden='streifen'); L.kasten('kflur', (-10.2, 20.0, OB), (-6.6, 21.8, OB + 2.2), boden='streifen')
L.kasten('ostflur', (6.6, 20.2, OB), (17.4, 22.0, OB + 2.2), baender=SU, boden='streifen'); L.kasten('ostflur2', (15.6, 14.6, OB), (17.4, 22.0, OB + 2.2), boden='streifen')
H = L.verschmelzen(); L.offen(H, lambda c: c.y < -17.99 and (c.z > 12.99 or c.y < -32.99 or abs(c.x) > 23.99))

ZONEN = [  # Name, Kasten (erster Treffer zählt), Ort des Spiegelbilds, Name im Funk
 ('kommando', (-8.3, 17.9, 3.7, 8, 26, 8), (0, 22.4, 5.5), 'Kommando'), ('ostflur', (6.6, 14.9, 3.7, 18, 22.5, 7), (12, 21.1, 5.0), 'Ostflur'), ('galerie', (-14.3, 7.6, 3.5, -7.6, 22, 7.2), (-9.2, 12.5, 5.4), 'Galerie'),
 ('vorplatz_w', (-60, -40, -8, -7, -17.9, 30), (-15, -25, 2.0), 'Vorplatz'), ('vorplatz', (-7, -40, -8, 7, -17.9, 30), (0, -25, 2.0), 'Vorplatz'), ('vorplatz_o', (7, -40, -8, 60, -17.9, 30), (15, -25, 2.0), 'Vorplatz'), ('tor', (-4.6, -18.4, -1, 4.6, -15.5, 9), (0, -16.9, 2.0), 'Tor'),
 ('west_s', (-22, -18, -1, -16.4, -9.4, 4), (-19.2, -14, 1.6), 'Weststollen'), ('west_n', (-22, -9.4, -1, -16.4, -.8, 4), (-19.2, -5, 1.6), 'Weststollen'), ('querwest', (-17.2, -11.2, -1, -10.8, -7.8, 4), (-14, -9.5, 1.5), 'Querstollen West'),
 ('depottor', (-14.2, -1, -1, -10.8, 3, 3.5), (-12.5, 1, 1.6), 'Depottor'), ('depot_oben', (-18.2, 7.3, 3.4, -13.8, 15.2, 8), (-16, 11, 5.3), 'Depot oben'), ('depot_s', (-29, -1.5, -1, -13.5, 7.3, 8), (-22, 2.6, 2.0), 'Depot'), ('depot_n', (-29, 7.3, -1, -13.5, 15.2, 8), (-22, 11.4, 2.0), 'Depot'),
 ('ost_s', (16.4, -18, -1, 22, -10.2, 4), (19.2, -14.4, 1.6), 'Bahnstollen'), ('ost_n', (16.4, -10.2, -1, 22, -2.8, 4), (19.2, -6.5, 1.6), 'Bahnstollen'), ('querost', (10.8, -12.2, -1, 17.2, -8.8, 4), (14, -10.5, 1.5), 'Querstollen Ost'),
 ('krafttor', (10.8, 1.5, -1, 14.2, 6, 4), (12.5, 3.8, 1.7), 'Krafttor'), ('kraft_oben', (13.8, 12.3, 3.4, 30.5, 15.5, 8), (22, 13.8, 5.4), 'Kraftwerk oben'), ('grube', (18.2, .8, -2, 27.8, 11.2, .05), (23, 6, .3), 'Grube'), ('kraft_s', (13.5, -3.5, -1, 30.5, 5.5, 8), (17, 1.2, 2.2), 'Kraftwerk'), ('kraft_n', (13.5, 5.5, -1, 30.5, 15.5, 8), (17, 10.5, 2.2), 'Kraftwerk'),
 ('nord_w', (-24, 15, -1, -12, 25, 3.5), (-17.5, 22.8, 1.6), 'Nordgang West'), ('nord_o', (12, 15, -1, 25, 25, 3.5), (18, 22.8, 1.6), 'Nordgang Ost'), ('nord_m', (-12, 17.7, -1, 12, 25, 3.5), (0, 22.8, 1.6), 'Nordgang'), ('unterkunft', (-10, 25, -1, 10, 37, 4), (0, 31.8, 1.8), 'Unterkunft'),
 ('halle_sw', (-12, -17, -1, 0, 1, 12), (-5.5, -8, 2.4), 'Halle'), ('halle_so', (0, -17, -1, 12, 1, 12), (5.5, -6, 2.4), 'Halle'), ('halle_nw', (-12, 1, -1, 0, 19, 12), (-5.8, 9.5, 2.4), 'Halle'), ('halle_no', (0, 1, -1, 12, 19, 12), (5.8, 9.5, 2.4), 'Halle')]
# Kästen für die Spiegelung (Innenmass der Räume)
KAST = {'kommando': (-7, 19.2, OB, 7, 25.6, OB + 3.1), 'ostflur': (6.6, 20.2, OB, 17.4, 22, OB + 2.2), 'galerie': (-11, 1, 0, 11, 18, 10), 'vorplatz_w': (-60, -90, 0, 60, -18, 60), 'vorplatz': (-60, -90, 0, 60, -18, 60), 'vorplatz_o': (-60, -90, 0, 60, -18, 60), 'tor': (-4.2, -40, 0, 4.2, 18, 6), 'west_s': (-21.4, -18.4, 0, -17, -.5, 3.2), 'west_n': (-21.4, -18.4, 0, -17, -.5, 3.2), 'querwest': (-18, -11, 0, -10.2, -8, 2.5), 'depottor': (-14.6, -.5, 0, -10.2, 2.5, 3),
        'depot_oben': (-28, -1, 0, -14, 15, 6.4), 'depot_s': (-28, -1, 0, -14, 15, 6.4), 'depot_n': (-28, -1, 0, -14, 15, 6.4), 'ost_s': (17, -18.4, 0, 21.4, -2.5, 3.2), 'ost_n': (17, -18.4, 0, 21.4, -2.5, 3.2), 'querost': (10.2, -12, 0, 18, -9, 2.5), 'krafttor': (10.2, 2, 0, 14.6, 5.6, 3.4), 'kraft_oben': (14, -3, 0, 30, 15, 7.4), 'grube': (18.4, 1, -1.3, 27.6, 11, 7.4), 'kraft_s': (14, -3, 0, 30, 15, 7.4), 'kraft_n': (14, -3, 0, 30, 15, 7.4),
        'nord_w': (-23.5, 20.9, 0, -12, 24.7, 2.8), 'nord_o': (12, 20.9, 0, 24.5, 24.7, 2.8), 'nord_m': (-12, 20.9, 0, 12, 24.7, 2.8), 'unterkunft': (-9, 27.4, 0, 9, 36.4, 3.4), 'halle_sw': (-11, -16, 0, 11, 18, 9.4), 'halle_so': (-11, -16, 0, 11, 18, 9.4), 'halle_nw': (-11, -16, 0, 11, 18, 9.4), 'halle_no': (-11, -16, 0, 11, 18, 9.4)}

# ---------------------------------------------------------------- Helfer
def stell(datei, x, y, dreh=0, z=0, rest=1.0, teile=None, gross=1.0, fest=True, st='metall', name=None, kipp=(0, 0), **k):
    """Modell hinstellen; fest: Kasten in der Grösse des Modells gegen Durchlaufen."""
    o = modell(datei, teile, (x, y, z), (kipp[0], kipp[1], dreh), gross, rest, name or 'ding_' + datei, **k)
    if fest:
        V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3) * (gross if isinstance(gross, (int, float)) else 1); a, b = V.min(0), V.max(0); m = (b - a) * .04; koll(a + m * (1, 1, 0), b - m * (1, 1, 0), (x, y, z), dreh, st, Matrix.Rotation(math.radians(kipp[0]), 4, 'X') if kipp[0] else None)
    return o
def kisten(x, y, plan, dreh=0, saat=0):
    """Stapel aus Holzkisten: plan = Liste (dx, dy, Lage, Zusatzdrehung)."""
    r = random.Random(saat); m = M_((x, y, 0), dreh)
    for dx, dy, lage, d in plan: p = m @ Vector((dx, dy, lage * .462)); stell('wooden_military_crate', p.x, p.y, dreh + d + r.uniform(-3, 3), p.z, KR, st='holz')
STAPEL = [(-.30, -.55, 0, 0), (-.30, 0, 0, 0), (-.30, .55, 0, 0), (.96, -.3, 0, 90), (-.30, -.28, 1, 0), (-.28, .28, 1, 0), (.94, -.28, 1, 90), (-.3, 0, 2, 4)]
WAND = [(-.62, 0, 0, 0), (.64, .02, 0, 0), (-.60, .02, 1, 0), (.62, 0, 1, 0), (0, 0, 2, 0)]
KR = .065   # Anteil der Dreiecke bei Kisten
KEGEL = []   # Lichtkegel für das Spiel: Ort, Richtung, Länge, Radius oben und unten, Farbe, Deckung
WARM = (1, .80, .56); KALT = (.82, .92, 1); ROT = (1, .12, .05)
def hallenlampe(x, y, z, watt=900, an=True, farbe=(1, .88, .70)):
    modell('hanging_industrial_lamp', None, (x, y, z), (0, 0, 0), 1.7, .14, 'lampe', glut=14 if an else 0, tausch={'hanging_industrial_lamp_glass': 'glut' if an else 'glasaus'})
    if an: KEGEL.append([x, y, z - 2.3, 0, 0, -1, 4.2, .26, 2.1, *farbe, .30 * min(1.3, watt / 1100)])
    if an: licht_kegel((x, y, z - 2.34), (x, y, 0), watt, farbe, 128, .9, .16); licht_punkt((x, y, z - 2.3), watt * .05, farbe, .15)
def fuell(ort, lx, ly, watt, farbe): licht_flaeche(ort, (0, 0, -1), lx, ly, watt, farbe)
def stollenlampe(x, y, z, watt=230, an=True, dreh=90, farbe=(1, .86, .66)):
    modell('caged_hanging_light', None, (x, y, z), (0, 0, dreh), rest=.085, name='lampe', glut=12 if an else 0)
    if an: licht_flaeche((x, y, z - .78), (0, 0, -1), .2 if dreh == 90 else 1.05, 1.05 if dreh == 90 else .2, watt, farbe); licht_punkt((x, y, z - .5), watt * .07, farbe, .12)
def roehre(x, y, z, watt=150, dreh=0, farbe=KALT, an=True, n=2):
    """Leuchtstoffröhren an der Decke, n hintereinander längs X (dreh=0)."""
    for k in range(n):
        d = (k - (n - 1) / 2) * 1.0; p = (x + d, y, z) if dreh == 0 else (x, y + d, z)
        for q in (-.09, .09): modell('mounted_fluorescent_lights', ['lights_b'], (p[0] + (q if dreh else 0), p[1] + (0 if dreh else q) , p[2]), (0, 0, dreh), 1.0, .12, 'lampe', tausch={'mounted_fluorescent_lights_glass': 'glutkalt' if an else 'glasaus'})
    N = Netz('lampe'); b, l = .22, n * .5 + .06; N.kasten((x - (l if dreh == 0 else b), y - (b if dreh == 0 else l), z - .002), (x + (l if dreh == 0 else b), y + (b if dreh == 0 else l), z + .05), 'maschinehell'); N.fertig(weld=False).name = 'lampe'
    if an: licht_flaeche((x, y, z - .07), (0, 0, -1), n * .95 if dreh == 0 else .3, .3 if dreh == 0 else n * .95, watt, farbe)
def strahler(x, y, ziel, watt=700, farbe=(1, .84, .62), dreh=0):
    """Doppelstrahler auf Stativ; Modell leuchtet nach -Y."""
    stell('flood_lights', x, y, dreh, teile=['standing_double_a_bar', 'standing_double_a_handle_01', 'standing_double_a_handle_02', 'standing_double_a_light_01', 'standing_double_a_light_02', 'standing_double_a_stand', 'standing_double_a_support_01', 'standing_double_a_support_02'], rest=.3, fest=False, name='lampe', glut=10, tausch={'flood_lights_glass': 'glut'})
    koll((-2.4, -.4, 0), (-1.72, .35, 1.7), (x, y, 0), dreh); c = M_((x, y, 0), dreh) @ Vector((-2, -.2, 1.57)); licht_kegel(c, ziel, watt, farbe, 78, .5, .14); r = (Vector(ziel) - c).normalized(); KEGEL.append([*c, *r, 5.0, .30, 1.9, *farbe, .34])
def wandleuchte(x, y, z, dreh, watt=40, farbe=WARM, rot=False):
    modell('industrial_wall_lamp', None, (x, y, z), (0, 0, dreh), 1.15, .5, 'lampe', tausch={'industrial_wall_lamp_glass': 'glutrot' if rot else 'glut'}); r = Matrix.Rotation(math.radians(dreh), 4, 'Z') @ Vector((0, -.22, 0)); licht_punkt(Vector((x, y, z)) + r, watt, farbe, .06)
def notaus(x, y, z, dreh): N = Netz('tafel'); N.kasten((-.33, -.05, -.14), (.33, 0, .14), 'grau'); tafel(N, [(-.32, -.052, -.13), (.32, -.052, -.13), (.32, -.052, .13), (-.32, -.052, .13)], 'notaus'); setz(N.fertig(weld=False), (x, y, z), dreh).name = 'tafel'

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'karte_kaverne_dinge.py')).read())

RAUM = ((-28.4, -33.4, -1.1), (30.4, 36.6, 10.9))   # Lichtraum
SPIEL = dict(
    angriff=[[x, -28.6 - (abs(x) % 3) * .5 if abs(x) < 7 else -28.5, 0, 0] for x in (-4.5, -1.5, 1.5, 4.5, 0, -7, 7)], verteidigung=[[x, 29.2 + (i % 2) * 1.3, 0, 180] for i, x in enumerate((-4.2, -2, 0, 2, 4.2, -6, 6))],
    ziele=dict(A=dict(kasten=[-25.4, 1.6, 0, -19.0, 9.8, 2.5], mitte=[-20.6, 2.9, 0]), B=dict(kasten=[14.4, -2.6, 0, 18.3, 8.4, 2.5], mitte=[16.2, 2.6, 0])),
    zugang=dict(A=[[-12.4, 1, 0], [-19.2, -1.6, 0], [-21.3, 15.6, 0], [-12.2, 10.3, 3.9]], B=[[12.4, 3.8, 0], [19.2, -3.6, 0], [21.7, 15.6, 0], [16.5, 15.4, 3.9]], M=[[0, -17.2, 0], [-10.4, -9.5, 0], [10.4, -10.5, 0]]), wache=[[-4.5, 11, 0], [4.5, 9.5, 0], [0, 15.8, 0], [-9.2, 12.8, 3.9], [-9.2, 15.6, 3.9], [7.6, 5.2, 0]],   # wache: Plätze der Mitte für die Verteidigung
   
    bahnen=dict(west=[[-19.2, -15.5, 0], [-19.2, -5.5, 0]], mitte=[[0, -17, 0], [-5.5, -8.0, 0]], ost=[[19.2, -16, 0], [18.0, -7.5, 0]]),
    punkte=[[-19.2, -15.8, 0], [-19.2, -3.0, 0], [19.2, -15.0, 0], [19.2, -3.4, 0], [-22.6, 13.4, 0], [-26, 4.6, 0], [-9.4, -14.6, 0], [9.2, -14.4, 0], [9.4, 16.2, 0], [-6.6, 16.6, 0], [-21.3, 22.8, 0], [21.8, 22.8, 0], [0, 23.0, 0], [-4, 30, 0], [4, 30, 0], [29, 2.2, 0], [16.4, 11.4, 0], [25.6, -1.4, 0], [0, -30.6, 0], [-17, -28.6, 0], [18, -30.4, 0], [5.6, 23.6, 3.9], [-16, 13.0, 3.9], [20.6, 13.8, 3.9], [-9.2, 13.0, 3.9], [29.0, 8.4, 3.9], [11.5, 21.1, 3.9], [14.0, -10.5, 0], [-14.0, -9.5, 0], [0, -11.5, 0], [0, 15.4, 0]])
SPIEL['aussen'] = [17.2, 21]   # ab hier (Spielachse z) ist man draussen: klare Luft, hellere Belichtung
SPIEL['kegel'] = [[round(v, 3) for v in (x, z, -y, a, c, -b, *R)] for x, y, z, a, b, c, *R in KEGEL]; SPIEL['schnee'] = [[-24, 0, 18.3], [24, 12.5, 33]]
FOTOS = [((0, -26.5, 1.65), (0, 4, 2.6), 20), ((-9.6, -9.9, 1.65), (4.0, 7, 2.0), 15), ((9.6, 16.6, 1.65), (-4, -3, 2.0), 15), ((-9.0, 16.2, OB + 1.65), (3.5, -6, 1.2), 15), ((-19.9, -16.4, 1.65), (-19.0, 0, 1.4), 17), ((-15.0, -.2, 1.65), (-26, 5.0, 1.6), 14), ((-15.0, 13.8, OB + 1.65), (-25, 1, .6), 14), ((15.2, -2.0, 1.65), (26, 9.5, 1.2), 14), ((29.0, 13.6, OB + 1.65), (17, 0, .2), 14), ((-23, 22.2, 1.65), (0, 23.2, 1.4), 17), ((-7.6, 28.4, 1.65), (5, 35.5, 1.1), 14), ((-5.9, 24.6, OB + 1.65), (4.0, 18.6, OB + .7), 14), ((19.6, -16.2, 1.65), (19.2, 0, 1.3), 17), ((6.5, -28, 1.65), (-14, -18, 3.0), 15),
         ((0, -31, 1.7), (0, -18, 3.5), 16), ((-14, -30, 1.7), (-19, -18, 2.5), 16), ((10, -29, 1.7), (17, -18, 2.5), 16), ((-4, -21, 1.7), (-14, -26, 1.2), 16), ((3, -20, 1.7), (12, -26, 1.4), 16), ((-9, -22, 1.7), (6, -32, 1.5), 16), ((-4, -14.5, 1.7), (7, -5, 1.6), 16)]
print('Dreiecke', dreiecke(), 'Objekte', sum(o.type == 'MESH' and not o.hide_render for o in bpy.data.objects), 'Körper', len(KOLL), flush=True)
import collections; zz = collections.Counter(); [zz.update({o.name.split('.')[0]: dreiecke([o])}) for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]; print('grösste:', zz.most_common(22), flush=True)
if 'foto' in was:
    W = [int(x) for x in was if x.isdigit()] or range(len(FOTOS))
    for i in W: a, z, b = FOTOS[i]; foto(kamera(a, z, b), f'{AUS}/bild{i}.png', 960, 540, int(os.environ.get('KF_PROBEN', 24)))
if 'speichern' in was: bpy.ops.wm.save_as_mainfile(filepath=AUS + '/karte.blend')
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'karte_fest.py')).read())
if 'fest' in was: fest_tauschen(f'{AUS}/{NAME}.bin')
if 'backen' in was: exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'karte_backen.py')).read())
