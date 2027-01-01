"""«Zwei Klingen», Einstellung 2: Sayo schaut zurueck, im Bambus gehen fuenf Laternen an. python3 film.py probe bogen.jpg 0,30 2 | film stumm.mp4"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import random
from gemaelde import *
from szene import weich, nachher, lauf
E = [('02 Sayo schaut zurueck', 108)]
q = 1920/1664; P = lambda *l: [(x*q, y*q) for x, y in l]; p1 = lambda x, y: (x*q, y*q)
FIGUR = maske([P((720, -20), (640, 40), (600, 95), (500, 160), (466, 260), (486, 350), (530, 420), (612, 480), (556, 560), (550, 630), (586, 684), (640, 690), (712, 720), (800, 690), (880, 684), (936, 672), (950, 726), (870, 738), (770, 780), (700, 850), (630, 950), (1700, 950), (1700, -20))], 8)
STAMM = maske([P((58, -20), (176, -20), (140, 480), (90, 950), (-20, 950), (20, 560), (60, 160))], 10)
TIEFE = np.maximum(FIGUR, STAMM*.75)
GESICHT = maske([P((664, 300), (740, 236), (860, 214), (1000, 236), (1086, 300), (1210, 306), (1214, 470), (1160, 486), (1075, 600), (940, 682), (880, 692), (780, 612), (706, 500), (676, 410))], 20)
W = festhalten((wedel(p1(720, 40), p1(480, 190), 95, 13, .2), wedel(p1(700, 130), p1(474, 340), 90, 15, .9), wedel(p1(660, 300), p1(530, 425), 60, 10, 1.6), wedel(p1(700, 430), p1(556, 625), 60, 17, .5), wedel(p1(690, 520), p1(590, 690), 44, 15, 1.2), wedel(p1(706, 520), p1(708, 720), 40, 9, 2.0),
    wedel(p1(1245, 88), p1(1610, 96), 42, 15, .3), wedel(p1(1250, 96), p1(1560, 245), 42, 16, 1.1), wedel(p1(1250, 100), p1(1272, 290), 32, 7, 1.9), wedel(p1(1330, 180), p1(1690, 400), 150, 15, .2, .6), wedel(p1(1330, 420), p1(1660, 800), 170, 20, .9, .6), wedel(p1(1420, 640), p1(1560, 930), 120, 16, 1.6, .6), wedel(p1(1180, 500), p1(1250, 590), 34, 7, .8),
    wedel(p1(90, 20), p1(20, 130), 60, 5, .1), wedel(p1(200, 20), p1(240, 120), 60, 5, .9), wedel(p1(270, 80), p1(450, 170), 70, 7, 1.5), wedel(p1(370, 130), p1(300, 240), 60, 6, 2.2), wedel(p1(420, 0), p1(570, 40), 50, 6, .6), wedel(p1(20, 210), p1(240, 290), 70, 5, 1.1)), GESICHT)
AUGEN = {30: 's2_halb', 31: 's2_halb', 32: 's2_zu', 33: 's2_zu', 34: 's2_zu', 35: 's2_halb', 36: 's2_halb'}
# Laternen: zwei sind gemalt, drei gehen nacheinander an. Ort (Datei), Groesse, Startbild
NEU = [((466, 706), .92, 50), ((118, 702), .82, 64), ((632, 756), 1.25, 76)]
ALT = [((164, 688), 1.0), ((270, 682), 1.0)]
flackern = lambda n, s: .78+.13*math.sin(n*.47+s*2.1)+.09*math.sin(n*1.13+s*5.3)
def nebel(g, n, hinten):
    """Zwei Schwaden treiben verschieden schnell durch den Bambus, nur hinter der Figur"""
    f = np.zeros((H//8, B//8), np.float32); yy, xx = np.mgrid[0:H//8, 0:B//8]
    for a, v, w, s in ((.6, .55, 61, 1.0), (.4, -.32, 37, 2.4)): f += a*(.5+.5*np.sin((xx+n*v)/w*2*math.pi+s+1.3*np.sin(yy/23+s)))*(.6+.4*np.sin(yy/11+n*.02+s))
    f = np.clip(f, 0, 1)*sanft((yy/(H/8)-.52)/.34)*.42; m = Image.fromarray((f*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)).resize((B, H), Image.BICUBIC)
    return Image.composite(Image.new('RGB', (B, H), (92, 112, 178)), g, ImageChops.multiply(m, hinten))
def bild(n):
    t = weich(n/107); k = dict(x=944+10*t, y=538-6*t, z=1.04+.075*t, tiefe=TIEFE, zug=.030*t); w = (n//3 % 8)/8
    g = zeige(AUGEN.get(n, 's2_offen'), w, W, **k)
    # Maske "hinter der Figur" mit derselben Kamera: Licht und Nebel liegen nie auf ihr
    vorn = zeige(_voll(), w, W, **k).getchannel(0); hinten = ImageChops.invert(vorn); h = g.copy()
    kk = dict(x=k['x'], y=k['y'], z=k['z']); L = G('laterne')
    for i, ((x, y), gr, ab) in enumerate(NEU):
        if n < ab: continue
        s = min(1, (n-ab)/7)*flackern(n//2, i+3)*(1.35 if n-ab in (3, 4) else 1); X, Y = ort(p1(x, y), kk); X += 3*math.sin(n*.045+i*2); gr = gr*q*k['z']; l = Image.new('RGB', (B, H)); im = L.resize((int(L.size[0]*gr), int(L.size[1]*gr)), Image.BICUBIC); l.paste(im, (int(X-im.size[0]/2), int(Y-im.size[1]/2))); h = zusatz(zusatz(h, l, min(1, s*1.25)), l, min(1, .45*s)); h = glut(h, X, Y, 150*gr, (255, 96, 48), .26*s)
    for i, ((x, y), gr) in enumerate(ALT): X, Y = ort(p1(x, y), kk); h = glut(h, X, Y, 120, (255, 96, 48), .26*(flackern(n//2, i)-.6)*2.2)
    h = nebel(h, n, Image.new('L', (B, H), 255)); r = random.Random(8)
    for i in range(9):                                                       # Gluehwuermchen
        x0, y0, a, b, f, s = r.uniform(330, 1150), r.uniform(480, 960), r.uniform(24, 70), r.uniform(16, 44), r.uniform(.018, .034), r.uniform(0, 6.3); X, Y = ort((x0+a*math.sin(n*f+s), y0+b*math.sin(n*f*1.7+s*2)), kk); st = max(0, math.sin(n*.07+s*3))**1.5
        if st > .03: h = glut(h, X, Y, 34, (190, 255, 130), .55*st); h = glut(h, X, Y, 9, (250, 255, 210), 1.0*st)
    g = Image.composite(h, g, hinten)
    rot = max(0, min(1, (n-50)/30))                                          # rotes Licht nur auf hellen Flaechen: Wange und Schulter, nie auf dem Haar
    if rot: r = ImageChops.multiply(g, Image.new('RGB', (B, H), (255, 96, 52))); g = Image.composite(ImageChops.screen(g, r.point(lambda v: int(v*.42*rot*flackern(n//2, 9)))), g, _rand(n, k, w))
    return nachher(scharf(g, 45), n, .20, .24)
_V = {}
def _voll():
    if 'v' not in _V: _V['v'] = Image.merge('RGB', (Image.fromarray((FIGUR*255).astype(np.uint8)).resize((1664, 936), Image.BICUBIC),)*3)
    return _V['v']
LICHT = maske([P((690, 400), (730, 420), (760, 540), (870, 672), (800, 640), (720, 520)), P((640, 936), (700, 850), (770, 785), (870, 742), (1000, 742), (880, 770), (790, 850), (740, 936))], 12)
def _rand(n, k, w):
    if 'l' not in _V: _V['l'] = Image.merge('RGB', (Image.fromarray((LICHT*255).astype(np.uint8)).resize((1664, 936), Image.BICUBIC),)*3)
    return zeige(_V['l'], w, W, **k).getchannel(0)
if __name__ == '__main__': lauf(os.path.dirname(os.path.abspath(__file__)), E, bild, lambda: [], ())
