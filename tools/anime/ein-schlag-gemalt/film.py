"""«Ein Schlag», gemalte Fassung: 14 Schluesselbilder, belebt mit Wind, Tiefe, getrennten Figuren und Licht. 1920x1080, 24 Bilder je Sekunde.

  export ANIME_ORDNER=/pfad/zum/arbeitsordner     ausserhalb des Repos
  python3 ausbessern.py                            Schluesselbilder vorbereiten
  python3 film.py plan | probe bogen.jpg 40,140 2 | film stumm.mp4 [von bis]
  python3 ton.py ton.wav"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import random
from gemaelde import *
from szene import weich, auslauf, nachher, staub, strahlen, lauf, zeiten
from PIL import ImageEnhance, ImageFont
E = [('01 Abend', 88), ('02 Wanderer', 64), ('03 Sayo', 66), ('04 Klinge', 36), ('05 Blatt', 62), ('06 Augen', 16), ('07 Lauf Sayo', 18), ('08 Lauf Wanderer', 18), ('09 Aufeinander zu', 14), ('10 Hieb', 16), ('11 Sprung', 26), ('12 Blick', 8), ('13 Schlag', 20), ('14 Danach', 94), ('15 Hut', 88), ('16 Scheide', 36), ('17 Ende', 134)]
START, GANZ = zeiten(E)
SCHWARZ, WEISS = (8, 5, 12), (255, 252, 244)
def welle(i, auf=3): return (i//auf % 8)/8                                                       # Wind: acht Zeichnungen im Kreis
def ruck(n, a, saat=5): r = random.Random(n*37+saat); return r.uniform(-a, a), r.uniform(-a, a)*.8     # Kamera zittert
def blende(g, t, farbe=(0, 0, 0)): return Image.blend(Image.new('RGB', g.size, farbe), g, min(1, max(0, t)))
def striche(g, n, zahl, rechts, farbe=WEISS, dick=(2, 9), y=(0, H), deckung=150, lang=(400, 1500), frei=None):
    """Geschwindigkeitslinien im Vordergrund, jedes Bild neu. rechts: Figur laeuft nach rechts"""
    r = random.Random(n*91); l = Image.new('L', (B, H), 0); d = ImageDraw.Draw(l)
    for _ in range(zahl):
        yy, q, x, b = r.uniform(*y), r.uniform(*lang), r.uniform(-700, B), r.uniform(*dick)
        if frei and frei[1] < yy < frei[3] and x < frei[2] and x+q > frei[0]: continue
        d.polygon([(x, yy), (x+q*(.85 if rechts else .15), yy-b/2), (x+q, yy), (x+q*(.85 if rechts else .15), yy+b/2)], fill=int(deckung*r.uniform(.4, 1)))
    return Image.composite(Image.new('RGB', (B, H), farbe), g, l)
def senkrecht(g, n, zahl, farbe=WEISS, deckung=170, luecke=(720, 1200)):
    r = random.Random(n*53); l = Image.new('L', (B, H), 0); d = ImageDraw.Draw(l)
    for _ in range(zahl):
        x, q, y, b = r.uniform(0, B), r.uniform(300, 1100), r.uniform(-500, H), r.uniform(2, 8)
        if luecke[0] < x < luecke[1]: continue
        d.polygon([(x, y), (x-b/2, y+q*.2), (x, y+q), (x+b/2, y+q*.2)], fill=int(deckung*r.uniform(.4, 1)))
    return Image.composite(Image.new('RGB', (B, H), farbe), g, l)
def drueber(g, f): g.paste(f, (0, 0), f); return g
def staub_hinten(g, n, m, *a):
    """Staub nur neben der Figur, sonst sitzen Punkte im Gesicht"""
    return Image.composite(g, staub(g, n, *a), _voll(id(m), m))
_VOLL = {}
def _voll(k, m):
    if k not in _VOLL: _VOLL[k] = Image.fromarray((np.clip(m*1.6, 0, 1)*255).astype(np.uint8)).resize((B, H), Image.BICUBIC)
    return _VOLL[k]
def wucht(name, k, wind, kam, tiefe, zahl=7):
    """Zoom-Unschaerfe: Mittel aus mehreren Zoomstufen"""
    s = sum(np.asarray(zeige(name, k, wind, **{**kam, 'z': kam['z']*(1+tiefe*q/(zahl-1))}), dtype=np.float32)*(1.6 if q == 0 else 1) for q in range(zahl)); return Image.fromarray((s/(zahl+.6)).astype(np.uint8))
def hinter_gras(g, g2, ab):
    """g2 nur dort zeigen, wo in g Himmel ist: Figur oder Blatt verschwindet hinter den Halmen. Halme sind blasser oder dunkler als der orange Himmel"""
    a = np.asarray(g.crop((0, ab, B, H)), dtype=np.float32); r, gr, b = a[..., 0], a[..., 1], a[..., 2]; himmel = np.maximum(np.clip((r-231)/9, 0, 1)*np.clip((r-b-84)/16, 0, 1), np.clip((r-192)/14, 0, 1)*np.clip((.70-gr/np.maximum(r, 1))/.05, 0, 1)); m = Image.new('L', (B, H), 255); m.paste(Image.fromarray((himmel*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)), (0, ab)); return Image.composite(g2, g, m)

# --- 01 Totale
F_WEIT = maske([[(330, 370), (545, 370), (650, 590), (565, 800), (560, 1090), (310, 1090), (215, 890), (330, 700)], [(1310, 370), (1440, 250), (1610, 310), (1640, 500), (1825, 760), (1770, 900), (1700, 1090), (1370, 1090), (1270, 860), (1350, 560)]], 26)
N_WEIT = np.maximum(F_WEIT, maske([[(0, 900), (B, 900), (B, H), (0, H)]], 60)*.9)
W_WEIT = (wedel((395, 385), (345, 590), 55, 11), wedel((385, 420), (322, 540), 34, 7, 1.3), wedel((1600, 560), (1800, 790), 130, 20), wedel((1580, 500), (1770, 670), 80, 12, .9), wedel((1390, 640), (1295, 860), 70, 11, 2.0), wedel((1392, 395), (1360, 430), 16, 4), wedel((450, 560), (400, 760), 40, 3, .5), wiese(700, 1010, 2.4, 15, frei=F_WEIT))
def s_abend(i, n):
    t = i/88; g = zeige('weit', welle(i), W_WEIT, x=960, y=556+8*t, z=1.065+.085*weich(t), tiefe=N_WEIT, zug=.055*weich(t)); g = glut(g, 958, 560, 620, (255, 190, 110), .16+.03*math.sin(i*.13))
    return blende(staub(g, n, 46, 3, .9, .30), i/16)
# --- 02 Wanderer
KOPF = maske([[(120, 480), (150, 380), (600, -40), (1650, -40), (1900, 130), (1880, 260), (1500, 370), (1480, 540), (1330, 670), (1010, 880), (900, 870), (790, 720), (600, 600), (420, 560)]], 34); W_HUT = (wedel((890, 706), (415, 1015), 60, 11, 0, .5), wedel((1395, 470), (1500, 545), 60, 6, .6), wedel((1370, 540), (1440, 690), 50, 5, 1.4), wedel((690, 520), (560, 640), 50, 5, 2.2), wedel((700, 560), (690, 690), 40, 4, 3.0))
F_NAH_ER = np.maximum(KOPF, maske([[(600, 1090), (760, 940), (900, 820), (1450, 640), (1700, 760), (1930, 900), (1930, 1090)]], 20))
def s_wanderer(i, n):
    t = i/64; k = dict(x=985, y=532, z=1.045+.05*weich(t), tiefe=KOPF, zug=.012*t); w = welle(i)
    if i < 36: g = zeige('hut_zu', w, W_HUT+(heben(KOPF, 0, 0 if i < 30 else 7 if i < 33 else 12),), **k)                                  # halten, dann senkt er kurz den Kopf
    else: g = zeige('hut_auf', w, W_HUT+(heben(KOPF, 0, {0: -20, 1: -20, 2: -9, 3: -9, 4: 2, 5: 2}.get(i-36, 0)),), **k)                       # und schaut auf
    if 44 <= i < 52: a = math.sin((i-44)/8*math.pi); zx = (1042-985)*k['z']+960; zy = (386-532)*k['z']+540; g = funkel(g, zx+16, zy-6, 26+50*a, .2, st=.95*a)
    return staub_hinten(g, n, F_NAH_ER, 20, 8, .8)
# --- 03 Sayo
F_SAYO = maske([[(330, 1090), (640, 900), (720, 740), (900, 300), (1300, 300), (1260, 800), (1420, 1090)], [(40, 300), (800, 0), (1400, 0), (1480, 300), (1360, 860), (820, 760), (640, 760), (330, 1000), (90, 1010)]], 30)
W_SAYO = (wedel((800, 40), (95, 960), 170, 34, 0, .8), wedel((640, 260), (330, 980), 130, 24, .8, .8), wedel((520, 200), (45, 660), 90, 26, 1.7, .8), wedel((740, 90), (500, 470), 46, 13, 2.3), wedel((840, 430), (690, 770), 60, 12, 1.1), wedel((1360, 400), (1235, 850), 60, 14, .4), wedel((1400, 120), (1490, 260), 60, 8, 1.9), wedel((1330, 250), (1430, 500), 44, 6, 2.6), wedel((1010, 160), (930, 390), 70, 4, .7), wiese(760, 1080, 2, 8, frei=F_SAYO))
def s_sayo(i, n):
    t = i/66; g = zeige('sayo_zu' if i < 24 else 'sayo_halb' if i < 27 else 'sayo_offen', welle(i), W_SAYO, x=1010, y=520+6*t, z=1.05+.075*weich(t)); g = glut(g, 1850, 600, 760, (255, 160, 90), .30+.04*math.sin(i*.2)); g = staub_hinten(g, n, F_SAYO, 24, 4, .9)
    if 46 <= i < 62:                                                                             # das Blatt zieht nah an der Kamera vorbei
        q = (i-46)/15; b = blattunscharf(); lege(g, b, 2300-2900*q, 150+620*q+60*math.sin(q*5), 1.9, -40+190*q, stauch=.35+.65*abs(math.cos(q*4.2)))
    return g
@lru_cache(1)
def blattunscharf(): b = Image.new('RGBA', (700, 720), (190, 60, 34, 0)); b.paste(G('blatt'), (80, 80)); f = b.filter(ImageFilter.GaussianBlur(8)); return f
# --- 04 / 16 Klinge und Scheide
ACHSE = (.9617, -.274)
def klinge(i, s, z, x, y, hell=0.0):
    """s = Weg des Schwerts entlang der Scheide: 0 = offen, -292 = ganz drin"""
    r = (1804, 1003); k = dict(x=x, y=y, z=z); g = zeige('klinge_gras', welle(i), (wiese(-200, 1080, 7, 10, 700),), x=960+(x-960)*.5, y=540+(y-540)*.5, z=1.04+(z-1)*.4).filter(ImageFilter.GaussianBlur(2.2)); qx, qy = kamera(**k); f = 1.0768
    drueber(g, netz(G('klinge_schwert'), qx-s*f*ACHSE[0], qy-s*f*ACHSE[1], ref=r)); drueber(g, netz(G('klinge_hand'), qx, qy, ref=r)); return g
def s_klinge(i, n):
    s = -292 if i < 13 else {13: -286, 14: -170, 15: -40, 16: 8, 17: 8}.get(i, 0); w = ruck(n, 7) if 14 <= i < 18 else (0, 0); g = klinge(i, s, 1.13+.03*i/36, 1010+w[0], 520+w[1])
    if i >= 16: a = max(0, 1-(i-16)/11); g = funkel(g, 905, 372, 90+330*a, .12+.02*(i-16), st=min(1, a*1.2)) if a > 0 else g; g = glut(g, 905, 380, 520, (255, 244, 214), .5*a+.10)
    return g
def s_scheide(i, n):
    s = 0 if i < 7 else -286*weich((i-7)/13) if i < 20 else -262 if i < 22 else -300 if i < 24 else -292; w = ruck(n, 8) if 22 <= i < 26 else (0, 0); g = klinge(i, s, 1.16-.02*i/36, 1000+w[0], 520+w[1])
    if i < 20: g = funkel(g, 905+20*i/20, 372, 120, .3, st=.35*(1-i/20))
    return ImageChops.multiply(g, Image.new('RGB', g.size, (214, 186, 224)))
# --- 05 Blatt
def s_blatt(i, n):
    t = i/62; g = zeige('blatt_himmel', welle(i, 4), (wiese(640, 1040, 3, 9, 620),), x=960, y=536+10*t, z=1.05+.03*t, staerke=1-.8*weich(i/22)); g = glut(g, 960, 540, 700, (255, 220, 140), .10); j = i//2*2; q = j/62          # Blatt auf zweien, der Wind schlaeft ein
    x = 985+165*math.sin(q*7.4+.4)*(1-.35*q); y = -170+1230*q**1.12+34*math.sin(q*14.8); dr = 34*math.cos(q*7.4+.4)+16; g2 = lege(g.copy(), 'blatt', x, y, .80, dr, stauch=.42+.58*abs(math.cos(q*6.1+.2))); return hinter_gras(g, g2, 760)
# --- 06 Augen
def s_augen(i, n):
    z = 1+.012*i; o = zeige('sayo_offen', 0, (), x=1185, y=560, z=2.05*z); u = scharf(zeige('hut_auf', 0, (), x=1005, y=392, z=2.3*z), 130); a = auslauf((i+1)/5, 3); b = auslauf((i-2)/5, 3); g = Image.new('RGB', (B, H), SCHWARZ); k = 566
    m = Image.new('L', (B, H), 0); ImageDraw.Draw(m).polygon([(0, 0), (B, 0), (B, k-52), (0, k+22)], fill=255); w = int(-B*(1-a)); g.paste(o, (w, 0), m)
    if i >= 2: m = Image.new('L', (B, H), 0); ImageDraw.Draw(m).polygon([(0, k+34), (B, k-40), (B, H), (0, H)], fill=255); g.paste(ImageChops.offset(u, 0, 262), (int(B*(1-b)), 0), m)
    return g
# --- 07 / 08 Lauf
W_LSIE = (wedel((1160, 170), (520, 220), 100, 26, 0, 1.0), wedel((1100, 190), (560, 300), 70, 18, .9, 1.0), wedel((1100, 200), (960, 330), 40, 14, 1.8), wedel((1400, 260), (1480, 330), 50, 7, .5), wedel((1370, 400), (1340, 560), 40, 9, 1.4), wedel((700, 640), (380, 330), 110, 7, 2.2), wedel((800, 900), (160, 1080), 130, 12, .7), wedel((900, 860), (770, 990), 50, 9, 2.6))
W_LER = (wedel((1150, 420), (1900, 330), 130, 26, 0, 1.0), wedel((1300, 330), (1580, 190), 80, 18, .8, 1.0), wedel((1500, 560), (1740, 760), 110, 22, 1.5), wedel((1060, 300), (1290, 180), 26, 12, 2.2), wedel((800, 280), (900, 380), 60, 6, .4), wedel((700, 760), (510, 970), 90, 10, 1.1), wedel((1120, 990), (1200, 1090), 60, 8, 2.7))
SCHRITT = (0, -9, -17, -12, 2, 13, 9, 4)
def renner(name, i, n, r, wind, von):
    """r = +1 laeuft nach rechts, -1 nach links. Hintergrund rast auf einsen, Figur auf zweien"""
    b = ImageChops.offset(G(name+'_bahn'), int(-r*i*230), 0).crop((0, 0, 1804, 1003)).resize((B, H), Image.BILINEAR); j = i//2; s = SCHRITT[j % 8]; ein = [von, von*.36, von*.08, -von*.03, 0][min(4, i)]; w = ruck(n, 3)
    f = zeige(name+'_figur', welle(i, 2), wind, x=960+(ein*0), y=534, z=1.05+.035*i/18, dreh=r*.4*math.sin(j*.8), wackel=(ein+w[0]+r*(i-9)*2.2, s+w[1])); drueber(b, f); return striche(b, n, 13, r > 0, dick=(3, 15), deckung=135, frei=(560, 60, 1500, 560) if r > 0 else (330, 60, 1130, 620))
def s_lauf_sie(i, n): return renner('lauf_sie', i, n, 1, W_LSIE, -1150)
def s_lauf_er(i, n):
    g = renner('lauf_er', i, n, -1, W_LER, 1150)
    if 9 <= i < 16: a = math.sin((i-9)/7*math.pi); g = funkel(g, 1040-22*(i-9)*.4, 806+SCHRITT[i//2 % 8], 60+150*a, .5, st=a)
    return g
# --- 09 Aufeinander zu
def s_zu(i, n):
    t = i/13; w = ruck(n, 9); g = zeige('blatt_himmel', welle(i, 2), (wiese(620, 1040, 6, 22, 620),), x=960+w[0], y=528+w[1], z=1.10+.10*t); g2 = g.copy(); s = SCHRITT[i//2*3 % 8]*.7; q = t**1.25
    for name, r in (('lauf_sie_figur', 1), ('lauf_er_figur', -1)):
        x = 960-r*(760-520*q); y = 1096+s*(r+.4)
        for v, d in ((190, .16), (110, .28), (46, .42)): lege(g2, name, x-r*v, y, .46, 0, (.5, 1), deckung=d)
        lege(g2, name, x, y, .46, 0, (.5, 1))
    g = hinter_gras(g, g2, 600); g = striche(g, n, 18, True, dick=(2, 7), y=(430, 1040), deckung=170, lang=(200, 700)); return striche(g, n+500, 12, False, dick=(2, 7), y=(430, 1040), deckung=150, lang=(200, 700))
# --- 10 Hieb
BOGEN = [(1462, 326), (1560, 346), (1690, 412), (1800, 506), (1866, 612), (1872, 700), (1828, 806), (1736, 896), (1600, 968), (1420, 1016), (1200, 1044), (960, 1056), (700, 1044), (470, 1002), (290, 926), (166, 830), (112, 730), (128, 630), (190, 552), (288, 496), (222, 570), (182, 660), (204, 752), (290, 838), (430, 908), (600, 944), (780, 958), (980, 954), (1200, 928), (1400, 876), (1560, 806), (1672, 716), (1714, 616), (1700, 516), (1638, 426), (1556, 366)]
@lru_cache(1)
def bogen():
    m = Image.new('RGB', (B, H)); ImageDraw.Draw(m).polygon(glatt(BOGEN, 8), fill=(255, 255, 255)); ImageDraw.Draw(m).polygon([(1130, 850), (1180, 860), (1580, 985), (1550, 1000), (1330, 960), (1130, 890)], fill=(0, 0, 0)); return m.filter(ImageFilter.GaussianBlur(2.5))
W_HIEB = (wedel((700, 330), (40, 260), 150, 30, 0, .9), wedel((720, 300), (420, 60), 120, 22, .8, .9), wedel((1200, 330), (1890, 190), 150, 30, .4, .9), wedel((1180, 280), (1420, 50), 110, 20, 1.3, .9), wedel((760, 420), (540, 520), 80, 14, 2.0), wedel((1280, 400), (1420, 380), 80, 14, 2.4), wedel((960, 760), (900, 870), 40, 10, 1.0), wiese(720, 1080, 6, 20, 420, maske([[(690, 1090), (760, 500), (1200, 500), (1330, 1000), (1400, 1090)]], 30)))
def s_hieb(i, n):
    a = max(0, 1-i/7); w = ruck(n, 20*a+2); k = dict(x=965+w[0], y=540+w[1], z=1.055+.16*(1-auslauf(i/6, 3))+.03*i/16); r = max(0, 1-i/7)**1.4; g = wucht('hieb', welle(i, 2), W_HIEB, k, .10-.03*i) if i < 3 else zeige('hieb', welle(i, 2), W_HIEB, **k)      # erste Bilder: Wucht
    if r > 0: g = Image.composite(Image.new('RGB', (B, H), WEISS), g, netz(bogen(), *kamera(**k)).getchannel('R').point(lambda v: int(v*r)))
    for q in range(26):                                                                         # geschnittene Halme fliegen
        z = random.Random(q*7+1); t = i/16; x = 960+(z.uniform(-900, 900))*(1+.5*t); y = 900-z.uniform(200, 900)*t*(1.6-t)+z.uniform(-80, 90); halm(g, x, y, z.uniform(26, 74), z.uniform(0, 6.3)+t*z.uniform(-7, 7), z.uniform(3, 7))
    return strahlen(n, .5, .42, .82, 34, (255, 236, 205), g) if i < 5 else g
def halm(g, x, y, l, w, b, farbe=(196, 170, 96)):
    c, s = math.cos(w), math.sin(w); p = [(x-c*l/2, y-s*l/2), (x-s*b/2, y+c*b/2), (x+c*l/2, y+s*l/2), (x+s*b/2, y-c*b/2)]; ImageDraw.Draw(g).polygon(p, fill=farbe, outline=(66, 46, 34)); return g
# --- 11 Sprung
W_SPR = (wedel((960, 190), (1280, 130), 80, 24, 0, .9), wedel((960, 200), (1200, 210), 60, 18, .9, .9), wedel((870, 700), (790, 960), 110, 13, .4), wedel((1060, 680), (1130, 880), 90, 12, 1.4), wedel((900, 300), (810, 300), 70, 9, 2.0), wedel((1050, 300), (1150, 300), 70, 9, 2.6), wedel((900, 340), (875, 400), 30, 5, .8), wedel((1010, 340), (1040, 400), 30, 5, 1.2))
def s_sprung(i, n):
    if i < 20: y = [640, 330, 130, 40, 4, -8][min(i, 5)]-(max(0, i-5)*1.6); z = 1.0+.05*weich(i/20); hy = [36, 24, 14, 7, 2, 0][min(i, 5)]+max(0, i-5)*.5
    else: q = (i-19)/6; y = -32+1500*q**2.2; z = 1.05+.95*q**1.7; hy = 8-60*q**1.5
    g = zeige('sprung_himmel', welle(i), (wiese(860, 1080, 3, 9),), x=960, y=540-hy, z=1.10+.02*i/26); g = glut(g, 958, 560, 820, (255, 236, 170), .16)
    qx, qy = kamera(x=960, y=540, z=z, wackel=(0, y)); w = welle(i, 3 if 5 < i < 20 else 2); dx = sum(f(qx, qy, w)[0] for f in W_SPR); dy = sum(f(qx, qy, w)[1] for f in W_SPR); drueber(g, netz(G('sprung_figur'), qx+dx, qy+dy+280*1.4155, ref=(1371, 763)))
    if i < 6: g = senkrecht(g, n, 46-6*i)
    if 9 <= i < 18: a = math.sin((i-9)/9*math.pi); g = funkel(g, 952, 40+y*.5, 60+190*a, .1+.03*i, st=a)
    return senkrecht(g, n, 40, luecke=(620, 1300)) if i >= 21 else g
# --- 12 Blick
def s_blick(i, n):
    w = ruck(n, 4); g = zeige('sayo_offen', 0, W_SAYO[7:9], x=1180+w[0], y=446+w[1], z=2.5+.06*i); g = ImageEnhance.Contrast(g).enhance(1.12); l = Image.new('L', (B, H), 0); d = ImageDraw.Draw(l); x = -500+i*400          # Spiegelung der Klinge zieht ueber die Augen
    for v, b, h in ((0, 210, 150), (290, 60, 110)): d.polygon([(x+v, H), (x+v+b, H), (x+v+b+260, 0), (x+v+260, 0)], fill=h)
    g = ImageChops.screen(g, Image.merge('RGB', (l.filter(ImageFilter.GaussianBlur(5)),)*3)); d = ImageDraw.Draw(g); d.rectangle((0, 0, B, 214), fill=SCHWARZ); d.rectangle((0, 846, B, H), fill=SCHWARZ); return g
# --- 13 Schlag
PFAD = [(468, 640), (600, 690), (760, 714), (900, 716), (1010, 690), (1080, 620), (1095, 540), (1060, 440), (980, 340), (860, 240), (700, 160), (520, 100), (350, 70), (200, 58)]; RING = [[(980, 1010), (700, 1000), (430, 960), (230, 890), (80, 800), (20, 740), (40, 690), (110, 666), (210, 660)], [(980, 1010), (1260, 996), (1500, 960), (1700, 890), (1840, 800), (1895, 740), (1880, 700), (1820, 680), (1730, 678)]]
@lru_cache(8)
def enthuellt(t):
    m = Image.new('L', (B//2, H//2), 0); d = ImageDraw.Draw(m)
    for p, b in ([PFAD, 200], [RING[0], 96], [RING[1], 96]):
        q = glatt(p, 8, False); q = q[:max(2, int(len(q)*t))]
        for (a, c), (e, f) in zip(q, q[1:]): d.line([(a/2, c/2), (e/2, f/2)], fill=255, width=b//2)
        for a, c in q: d.ellipse((a/2-b/4, c/2-b/4, a/2+b/4, c/2+b/4), fill=255)
    return m.filter(ImageFilter.GaussianBlur(7)).resize((B, H), Image.BILINEAR)
W_SCH = (wedel((540, 370), (225, 300), 70, 16, 0, .9), wedel((1430, 470), (1810, 400), 110, 24, .5, .9), wedel((1420, 440), (1690, 330), 70, 16, 1.4, .9), wiese(640, 1080, 6, 20, 460, maske([[(250, 900), (340, 440), (620, 440), (670, 900)], [(1180, 960), (1200, 440), (1520, 440), (1720, 900)]], 30)))
def s_schlag(i, n):
    if i >= 16: return Image.new('RGB', (B, H), SCHWARZ)
    j = min(i, 9); a = max(0, 1-j/9); w = ruck(n, 16*a+2); k = dict(x=960+w[0], y=536+w[1], z=1.05+.13*(1-auslauf(j/7, 3))); g = zeige('schlag', welle(i, 2), W_SCH, **k)
    if i < 6: m = netz(enthuellt([0, .22, .50, .78, .94, 1][i]).convert('RGB'), *kamera(**k)).getchannel('R'); g = Image.composite(g, zeige('schlag_leer', welle(i, 2), W_SCH, **k), m)
    if i < 10: return glut(g, 1010, 560, 900, (255, 250, 226), [0, .1, .3, .6, .5, .35, .25, .2, .15, .1][i])
    g = zeige('schlag', 0, (), x=960, y=536, z=[1.10, 1.10, 1.10, 1.24, 1.24, 1.24][i-10])
    if i < 13: return stempel(g, 122, (12, 7, 16), WEISS)                                      # Schlagbild 1: Tusche auf Weiss
    return stempel(g, 246, SCHWARZ, WEISS, (122, 20, 26), 122)                                 # Schlagbild 2: nur der Lichtbogen bleibt weiss
# --- 14 Danach
F_DAN = maske([[(400, 350), (520, 220), (690, 280), (660, 400), (850, 720), (790, 900), (690, 1090), (440, 1090), (430, 720), (130, 870), (120, 850), (430, 690), (450, 420)], [(1090, 520), (1230, 400), (1440, 430), (1520, 500), (1900, 350), (1910, 380), (1640, 540), (1430, 640), (1500, 1060), (1010, 1070), (1010, 850), (1180, 680)]], 24)
W_DAN = (wedel((1330, 430), (1115, 510), 55, 14, 0, .8), wedel((640, 520), (800, 850), 120, 20, .5), wedel((640, 480), (840, 720), 80, 14, 1.3), wedel((1130, 600), (1140, 690), 60, 5, 2.0), wiese(700, 1020, 2.4, 15, frei=F_DAN))
def schnittlinie(x): return 148+.1115*x                                                         # laeuft durch die Wolken bis zu ihrer Schwertspitze
SCHWEBER = [(272, 509), (337, 621), (995, 611), (1524, 645), (678, 375), (865, 573), (1764, 547)]
def s_danach(i, n):
    v = weich((i-50)/14); t = i/94; w = welle(i) if i > 50 else 0; k = dict(x=960, y=536, z=1.055+.04*weich(t)); g = zeige('danach', w, W_DAN if i > 50 else (), staerke=v, **k); j = i-34; z = k['z']; ort = lambda x, y: ((x-k['x'])*z+960, (y-k['y'])*z+540)
    if j >= 0:                                                                                  # der Hieb hat auch den Himmel zerschnitten: oben rutscht er weg
        p = auslauf(j/6, 3)+.012*j; oben = zeige('danach', 0, (), x=960-15*p, y=536+7*p, z=z); L = lambda x, d: ort(x, schnittlinie(x)+d)[1]; sp = 5.2*auslauf(j/3, 2)*(1-.55*weich((j-6)/24)); m = Image.new('L', (B*2, 1000), 0); ImageDraw.Draw(m).polygon([(0, 0), (2*B, 0), (2*B, 2*L(B, 0)), (0, 2*L(0, 0))], fill=255); g.paste(oben.crop((0, 0, B, 500)), (0, 0), m.resize((B, 500), Image.BOX))
        s = Image.new('L', (B, H), 0); d = ImageDraw.Draw(s); e = min(1, (j+1)/3); x1 = -20+1915*e; d.polygon([(-20, L(-20, 0)), (x1*.5, L(x1*.5, -sp)), (x1, L(x1, 0)), (x1*.5, L(x1*.5, sp))], fill=255); s = s.filter(ImageFilter.GaussianBlur(.8)); a = max(.42, 1-j/34)
        g = Image.composite(Image.new('RGB', (B, H), (255, 248, 222)), g, s.point(lambda q: int(q*a))); gl = s.resize((B//4, H//4), Image.BOX).filter(ImageFilter.GaussianBlur(9)).resize((B, H), Image.BICUBIC); h = 2.6*max(.16, 1-j/20); g = ImageChops.screen(g, Image.composite(Image.new('RGB', (B, H), (255, 200, 120)), Image.new('RGB', (B, H)), gl.point(lambda q: min(255, int(q*h)))))
        if j < 9: a = 1-j/9; g = funkel(g, *ort(min(1893, x1), schnittlinie(min(1893, x1))-1), 70+260*a, .12+.03*j, st=min(1, a*1.3))
    for q, (x, y) in enumerate(SCHWEBER):                                                      # Halme stehen in der Luft, bis der Wind zurueckkommt
        f = max(0, i-50-q*2); X, Y = ort(x-f*2.2-9*math.sin(f*.21+q), y+.16*f*f); lege(g, f'schweber{q}', X, Y, 1.0682*z, 14*math.sin(f*.17+q)-14*math.sin(q)+f*(1.5 if q % 2 else -1.2)) if Y < 900 else None
    if i > 50: g = staub(g, n, 40, 6, .9*v, .2)
    return blende(g, (i+1)/3)
# --- 15 Hut
GESICHT_ER = maske([[(728, 440), (716, 398), (790, 366), (880, 395), (985, 388), (1125, 326), (1160, 420), (1240, 500), (1246, 624), (1180, 705), (1050, 835), (930, 845), (850, 725), (786, 585)]], 18)          # Gesicht steht, nur Haar weht
W_RUHIG = (wedel((900, 120), (490, 60), 70, 10, .3), wedel((820, 200), (470, 340), 90, 13, 0), wedel((800, 330), (560, 520), 70, 11, .9), wedel((780, 420), (700, 600), 50, 9, 1.5), wedel((900, 200), (930, 440), 60, 7, 2.2), wedel((1080, 230), (1190, 480), 60, 6, 2.9), wedel((1330, 60), (1470, 170), 70, 10, .5), wedel((1400, 200), (1500, 290), 60, 11, 1.2), wedel((1390, 420), (1470, 560), 60, 11, 1.9), wedel((1360, 500), (1400, 690), 50, 8, 2.5)); W_RUHIG = festhalten(W_RUHIG, GESICHT_ER); SCHNITT = [(1150, -320), (1010, 30), (846, 320), (700, 530)]
F_RUHIG = maske([[(560, 1090), (740, 950), (880, 850), (640, 560), (520, 400), (640, 60), (900, -20), (1300, -20), (1460, 150), (1500, 330), (1440, 640), (1600, 700), (1920, 960), (1920, 1090)]], 30)
def s_hut(i, n):
    a, b = 24, 32; w = ruck(n, 5) if b <= i < b+3 else (0, 0); z = 1.07+.02*weich(i/b) if i < b else 1.09-.03*weich((i-b)/50); k = dict(x=985+w[0], y=520+w[1], z=z)
    ort = lambda u, v: (((u-899)*1.0682+960-k['x'])*z+960, (v*1.0682-k['y'])*z+540)
    if i < b: g = zeige('hut_zu', 0, (), **k)
    else:
        j = i-b; g = zeige('ruhig', welle(i), W_RUHIG, .35+1.5*math.exp(-((j-16)/9)**2)+.25*weich((j-20)/20), wackel=(0, 24*(1-weich(j/16))), **k)
        if j < 34:
            for name, (u, v), (dx, dy, dr) in (('hut_rechts', (1330, 180), (3.0*j+.95*j*j, -2.4*j+1.55*j*j, .5*j+.03*j*j)), ('hut_links', (520, 250), (-1.6*j-.62*j*j, .9*j+1.75*j*j, -.45*j-.035*j*j))): x, y = ort(u, v); lege(g, name, x+dx, y+dy, 1.0682*z, dr, (u/1798, (v+300)/1311))
        if j < 26: x, y = ort(838, 668); lege(g, 'halm', x-3*j, y+.4*j+1.05*j*j, 1.0682*z, -1.6*j, (468/490, 28/371))
    if a <= i < b:                                                                              # feine Lichtlinie laeuft ueber den Hut, dann steht der Schnitt
        p = [ort(*q) for q in glatt(SCHNITT, 12, False)]; e = max(2, int(len(p)*min(1, (i-a+1)/3))); d = ImageDraw.Draw(g); d.line(p[:e], fill=(255, 250, 230) if i < a+4 else (92, 66, 44), width=5 if i < a+4 else 3)
        if i < a+4: g = funkel(g, *p[e-1], 130, .5, st=.9)
    return staub_hinten(g, n, F_RUHIG, 20, 9, .7*weich((i-b)/12)) if i > b+30 else g
# --- 17 Ende
N_END = maske([[(960, 1000), (1000, 880), (1300, 540), (1420, 480), (1430, 470), (1760, 370), (1830, 430), (1700, 800), (1500, 1000)], [(480, 830), (550, 620), (800, 1040), (700, 1040)], [(0, 960), (B, 960), (B, H), (0, H)], [(0, 600), (260, 560), (200, 900), (0, 1000)], [(1930, 460), (1720, 800), (1930, 1000)]], 40); W_END = (wedel((390, 420), (345, 480), 24, 5), wedel((930, 560), (1040, 600), 50, 9, .7), wedel((900, 480), (1000, 560), 40, 5, 1.4), wedel((120, 1000), (240, 570), 60, 13, .5), wedel((60, 1000), (10, 620), 60, 13, 1.3), wedel((350, 1060), (400, 760), 50, 9, 2.0), wedel((1760, 1000), (1920, 500), 70, 13, 2.7), wedel((1100, 1080), (1080, 900), 40, 6, .9), wiese(660, 1080, 2, 6, 560, maske([[(960, 1010), (1300, 520), (1840, 360), (1700, 850), (1500, 1010)], [(480, 830), (550, 620), (800, 1040), (700, 1040)]], 20)))
@lru_cache(1)
def sterne():
    a = np.asarray(zeige('ende', 0, (), x=960, y=540, z=1).convert('L')).astype(np.float32)[:330]; u = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32); y, x = np.nonzero((a-u) > 46); o = np.argsort(-(a-u)[y, x]); r = []
    for q in o:
        if all((x[q]-c)**2+(y[q]-d)**2 > 400 for c, d in r): r.append((int(x[q]), int(y[q])))
        if len(r) >= 30: break
    return r
@lru_cache(1)
def titel():
    f = ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Light.otf', 50) if os.path.exists('/usr/share/fonts/opentype/inter/InterDisplay-Light.otf') else ImageFont.truetype('DejaVuSerif.ttf', 46); l = Image.new('L', (B, H), 0); d = ImageDraw.Draw(l); t = 'EIN SCHLAG'; w = [d.textlength(c, f)+34 for c in t]; x = 960-(sum(w)-34)/2
    for c, q in zip(t, w): d.text((x, 172), c, 255, f); x += q
    return l
def s_ende(i, n):
    t = weich(i/92); k = dict(x=1230-270*t, y=690-146*t, z=1.30-.265*t); g = zeige('ende', welle(i, 4), W_END, tiefe=N_END, zug=.10*(1-t), **k)
    for q, (x, y) in enumerate(sterne()):
        a = .5+.5*math.sin(i*.16*(1+q % 3*.4)+q*1.9); xx, yy = (x-k['x'])*k['z']+960, (y-k['y'])*k['z']+540
        if a > .55 and -20 < yy < 500 and 0 < xx < B: g = funkel(g, xx, yy, 9+15*(a-.55), 0, (235, 232, 255), .75*(a-.4))
    h = weich((i-62)/26); g = Image.composite(Image.new('RGB', (B, H), (247, 236, 218)), g, titel().point(lambda v: int(v*h*.94))) if h > 0 else g; return blende(g, min((i+1)/5, (133-i)/18))
SZENEN = (s_abend, s_wanderer, s_sayo, s_klinge, s_blatt, s_augen, s_lauf_sie, s_lauf_er, s_zu, s_hieb, s_sprung, s_blick, s_schlag, s_danach, s_hut, s_scheide, s_ende); ROH = {12}
def bild(n):
    c = max(j for j, s in enumerate(START) if s <= n); i = n-START[c]; g = SZENEN[c](i, n).convert('RGB')
    return g if c == 12 and i >= 10 else nachher(scharf(g, 55), n, .16, .15)
def liste(): return []
if __name__ == '__main__': lauf(os.path.dirname(os.path.abspath(__file__)), E, bild, liste, ())
