"""«Ein Schlag»: eigene kurze Anime-Szene, ganz aus Code. Belichtungsbogen (Liste E und Funktion bild) und Compositing. 1920x1080, 24 Bilder je Sekunde.

  export ANIME_ORDNER=/pfad/zum/arbeitsordner        (ausserhalb des Repos, rund 250 MB)
  python3 film.py folien                              alle Zeichnungen und den Himmel rendern, wenige Sekunden
  python3 film.py plan                                Einstellungen mit Zeiten
  python3 film.py probe bogen.jpg 40,140,206 [3]      einzelne Bilder als Kontaktbogen, letzte Zahl = Spalten
  python3 film.py film stumm-a.mp4 0 330              Bilder von bis; zwei Haelften, je rund eine Minute
  python3 ton.py ton.wav"""
import sys, os, math, random, subprocess, json
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance, ImageOps
HIER = os.path.dirname(os.path.abspath(__file__)); ORDNER = os.environ.get('ANIME_ORDNER', ''); B, H = 1920, 1080
E = [('01 Abend', 96), ('02 Wanderer', 60), ('03 Sayo', 60), ('04 Klinge', 34), ('05 Blatt', 64), ('06 Augen', 12), ('07 Sprung', 10), ('08 Schlag', 13), ('09 Stille', 82), ('10 Hut', 86), ('11 Scheide', 32), ('12 Ende', 104)]
START = []; _s = 0
for _, l in E: START.append(_s); _s += l
GANZ = _s
def weich(t): t = min(1, max(0, t)); return t*t*(3-2*t)
def auslauf(t, k=3): return 1-(1-min(1, max(0, t)))**k
@lru_cache(28)
def F(n, unsch=0):
    im = Image.open(f'{ORDNER}/bilder/{n}.png'); im = im.convert('RGBA') if im.mode != 'RGB' else im
    if unsch: im = im.filter(ImageFilter.GaussianBlur(unsch))
    return im
def blick(im, x, y, z, dx=0, dy=0, dreh=0):
    """Ausschnitt aus einer Folie: Mitte x,y (0..1), Zoom z bezogen auf 1920 Breite"""
    bw, bh = im.size; s = 1/z*(bw/2304 if bw > 2000 else 1); s *= 1.2 if bw > 2000 else 1; w = math.radians(dreh); c, si = math.cos(w)*s, math.sin(w)*s; mx, my = B/2+dx, H/2+dy
    return im.transform((B, H), Image.AFFINE, (c, -si, x*bw-c*mx+si*my, si, c, y*bh-si*mx-c*my), Image.BICUBIC)
def auf(g, im): g.paste(im, (0, 0), im)
def frei(g, im, x, y, gr=1.0, dreh=0, licht=1.0):
    k = im.crop((560, 140, 1360, 940)); n = max(4, int(800*gr)); k = k.resize((n, n), Image.LANCZOS)
    if dreh: k = k.rotate(dreh, Image.BICUBIC)
    g.paste(k, (int(x-n/2), int(y-n/2)), k)
_V = {}
def maske(name, f):
    if name not in _V:
        k = Image.new('L', (B//8, H//8)); p = k.load()
        for j in range(H//8):
            for i in range(B//8): p[i, j] = int(255*min(1, max(0, f(i*8/B, j*8/H))))
        _V[name] = k.resize((B, H), Image.BICUBIC)
    return _V[name]
def schein(g, name, f, farbe): return ImageChops.screen(g, Image.composite(Image.new('RGB', (B, H), farbe), Image.new('RGB', (B, H)), maske(name, f)))
def nachher(g, n, glanz=.30, rand=.26):
    k = g.resize((B//4, H//4), Image.BILINEAR); m = ImageOps.grayscale(k).point(lambda v: 0 if v < 168 else min(255, (v-168)*4)); s = Image.composite(k, Image.new('RGB', k.size), m).filter(ImageFilter.GaussianBlur(9)).resize((B, H), Image.BICUBIC)
    g = ImageChops.screen(g, s.point(lambda v: int(v*glanz))); v = maske('rand', lambda x, y: 1-rand*max(0, math.hypot((x-.5)*2, (y-.5)*2)-.62)**1.5); g = ImageChops.multiply(g, Image.merge('RGB', (v,)*3))
    r = random.Random(n//2); k = ImageChops.offset(korn(), r.randrange(B), r.randrange(H)); return Image.blend(g, ImageChops.overlay(g, k), .20)
def korn():
    if 'korn' not in _V: random.seed(3); _V['korn'] = Image.merge('RGB', (Image.effect_noise((B, H), 17),)*3)
    return _V['korn']
def staub(g, n, zahl, saat=1, hell=1.0, ab=0.0):
    """Schwebeteilchen im Gegenlicht, treiben mit dem Wind nach links"""
    r = random.Random(saat); l = Image.new('L', (B//2, H//2), 0); d = ImageDraw.Draw(l)
    for _ in range(zahl):
        x, y, t, q, p = r.random(), r.random(), r.uniform(.25, 1), r.uniform(0, 6.3), r.uniform(.5, 1)
        X = ((x-n*.0022*t) % 1.1-.05)*B/2; Y = (ab+(1-ab)*((y+.018*math.sin(n*.05*p+q)-n*.0003)%1))*H/2; s = 1+3.0*t*t; d.ellipse((X-s, Y-s, X+s, Y+s), fill=int(230*t*hell))
    l = l.filter(ImageFilter.GaussianBlur(1.1)).resize((B, H), Image.BILINEAR); return Image.composite(Image.new('RGB', (B, H), (255, 214, 140)), g, l.point(lambda v: int(v*.8)))
def linien(n, breit, rechts, farben, saat=0, y0=0, y1=H):
    """Hintergrund aus Geschwindigkeitslinien (Ryusen), jedes Bild neu"""
    r = random.Random(n*91+saat); g = Image.new('RGB', (B, H), farben[0]); d = ImageDraw.Draw(g)
    for _ in range(breit):
        y = r.uniform(y0, y1); x = r.uniform(-500, B); q = r.uniform(300, 1600); k = r.choice((1, 2, 2, 4, 6, 11)); d.polygon([(x, y), (x+q*(.8 if rechts else .2), y-k/2), (x+q, y), (x+q*(.8 if rechts else .2), y+k/2)], fill=r.choice(farben[1:]))
    return g
def strahlen(n, x, y, innen, zahl, farbe, g):
    r = random.Random(n//2*7); d = ImageDraw.Draw(g); cx, cy = x*B, y*H
    for i in range(zahl):
        a = (i+r.uniform(-.45, .45))/zahl*2*math.pi; b = r.uniform(.004, .022); q = innen*H*r.uniform(.8, 1.7); d.polygon([(cx+math.cos(a)*q, cy+math.sin(a)*q*.75)]+[(cx+math.cos(a+s*b)*2600, cy+math.sin(a+s*b)*2600) for s in (-1, 1)], fill=farbe)
    return g
def ton(im, farbe): return Image.merge('RGBA', [Image.new('L', im.size, v) for v in farbe]+[im.getchannel('A')])
def totale(i, w, fig, z, x, y, still=False, halb=False, hebung=0.0, dunkel=0.0, himmel_z=1.0, unsch=2.2):
    gw = (lambda l: f'gras{l}_halb') if halb else (lambda l: f'gras{l}_still') if still else (lambda l: f'gras{l}_{(w+l)%8}')
    g = blick(F('himmel'), .5+(x-.5)*.35, .5+(y-.5)*.35-.005, himmel_z+(z-1)*.35); auf(g, blick(F(gw(1)), .5+(x-.5)*.75, .5+(y-.5)*.8+hebung*.4, z*.985+.015))
    for f in fig: auf(g, blick(F(f), x, y+hebung*.6, z))
    auf(g, blick(F(gw(2)), x, y+hebung*.7, z)); return g, blick(F(gw(3), unsch), .5+(x-.5)*1.5, .5+(y-.5)*1.4+hebung*1.6, z*1.06)
def nah_hg(x, y, z=1.0): h = .5/z; return blick(F('himmel', 7), min(max(x, h), 1-h), min(max(y, h), 1-h), z)
def bild(n):
    c = max(k for k, s in enumerate(START) if s <= n); i = n-START[c]; l = E[c][1]; w = i//3 % 8; t = i/l
    if c == 0:   # langsame Fahrt hinein, Gras vorn schneller
        g, v = totale(i, w, (f'sa_{w}', f'wa_{w}'), 1.0+.055*weich(t), .5, .485+.02*weich(t)); g = staub(g, n, 46, 2, .9, .52); auf(g, v); g = nachher(g, n, .42)
        return Image.blend(Image.new('RGB', g.size, (18, 8, 24)), g, weich((i+1)/16)) if i < 16 else g
    if c == 1:   # Hut tief, dann gibt er den Blick frei
        g = nah_hg(.60, .50, 1.18); k = 1.02+.035*t
        if i < 33: f, dy = f'hut0_{w}', 0
        elif i < 35: f, dy = f'hut0_{w}', -34
        else: f, dy = f'hut1_{w}', max(0, 8-(i-35)*4)
        auf(g, blick(F(f), .5, .5, k, 0, dy)); g = schein(g, 'links', lambda x, y: .42*max(0, 1-math.hypot(x*1.1, (y-.55)*1.2)/.8)**1.6, (255, 150, 70)); return nachher(staub(g, n, 26, 5, .8), n)
    if c == 2:   # Augen zu, ein Zwischenbild, offen
        g = nah_hg(.40, .50, 1.18); k = 1.0+.05*weich(t); f = f'auge0_{w}' if i < 27 else 'auge1_0' if i < 30 else f'auge2_{w}'
        auf(g, blick(F(f), .5, .5, k)); g = schein(g, 'rechts', lambda x, y: .40*max(0, 1-math.hypot((1-x)*1.1, (y-.5)*1.2)/.8)**1.6, (255, 150, 70)); return nachher(staub(g, n, 26, 9, .8), n)
    if c in (3, 10):   # Daumen schiebt die Klinge frei; am Ende dieselben Folien rueckwaerts
        f = ('hand_0' if i < 14 else 'hand_1' if i < 16 else 'hand_2') if c == 3 else ('hand_2' if i < 9 else 'hand_1' if i < 11 else 'hand_0'); r = random.Random(n); a = 5*math.exp(-(i-(16 if c == 3 else 11))/2) if i >= (16 if c == 3 else 11) else 0
        g = nah_hg(.46, .56, 1.3); auf(g, blick(F(f), .5, .5, 1.03+.02*t, r.choice((-1, 1))*a, r.choice((-1, 1))*a)); g = schein(g, 'rechts', lambda x, y: .40*max(0, 1-math.hypot((1-x)*1.1, (y-.5)*1.2)/.8)**1.6, (255, 150, 70))
        return nachher(g, n, .5 if c == 3 and 16 <= i < 22 else .3)
    if c == 4:   # Wind weg, ein Blatt faellt
        k = min(2, i//3); g, v = totale(i, 0, (f'sa_h{k}', f'wa_h{k}'), 1.16, .5, .515, still=True, halb=i < 5); q = i/3; y = 150+(i//3*3)*11.0; x = 1010+92*math.sin(q*.55); auf(g, v); frei(g, F(f'blatt_{int(q*.8)%8}'), x, y, .24, 18*math.cos(q*.55)); return nachher(g, n, .42)
    if c == 5:   # zwei Augenpaare, oben und unten
        g = Image.new('RGB', (B, H), (8, 4, 12)); a = nah_hg(.6, .5, 1.3); auf(a, blick(F('hut1_0'), .43, .565, 1.75)); b = nah_hg(.4, .5, 1.3); auf(b, blick(F('auge2_3'), .555, .515, 1.45)); k = i*1.6
        g.paste(a.crop((0, 360, B, 720)), (int(-k), 130)); g.paste(b.crop((0, 360, B, 720)), (int(k), 590)); d = ImageDraw.Draw(g); d.rectangle((0, 490, B, 590), fill=(8, 4, 12)); return nachher(g, n, .2)
    if c == 6:   # beide gleichzeitig, Diagonale
        a = linien(n, 150, False, ((44, 22, 60), (120, 60, 110), (255, 150, 90), (255, 214, 160), (30, 14, 44)), 1); auf(a, blick(F(f'spr_w{i//2%2}'), .5, .5, 1.0, 150-i*44, -215)); b = linien(n, 150, True, ((60, 22, 52), (190, 70, 80), (255, 170, 90), (255, 226, 170), (36, 12, 40)), 2); auf(b, blick(F(f'spr_s{i//2%2}'), .5, .5, 1.0, -170+i*46, 210))
        m = Image.new('L', (B, H), 0); ImageDraw.Draw(m).polygon([(0, 620), (B, 470), (B, H), (0, H)], fill=255); g = Image.composite(b, a, m); ImageDraw.Draw(g).polygon([(0, 612), (B, 462), (B, 478), (0, 628)], fill=(255, 248, 230)); return nachher(g, n, .3)
    if c == 7:   # der Schlag: ein einziges Einschlagbild, danach Stillstand
        def paar(farbe, g):
            for f, x in (('sn_2', .600), ('wn_2', .450)): auf(g, ton(blick(F(f), x, .695, 1.85), farbe))
            return g
        if i < 2: g = Image.new('RGB', (B, H), (4, 3, 8)); auf(g, F('sichel_0')); return g
        if i < 5: g = Image.new('RGB', (B, H), (4, 3, 8)); auf(g, F('sichel_1')); return g
        if i < 7: g = paar((8, 5, 14), strahlen(n, .5, .55, .34, 90, (8, 5, 14), Image.new('RGB', (B, H), (252, 250, 244)))); auf(g, ton(F('sichel_0'), (8, 5, 14))); return g
        if i < 9: g = paar((252, 250, 244), strahlen(n, .5, .55, .34, 90, (252, 250, 244), Image.new('RGB', (B, H), (8, 5, 14)))); auf(g, F('sichel_0')); return g
        if i < 11: g = paar((10, 4, 12), Image.new('RGB', (B, H), (186, 28, 40))); auf(g, F('sichel_2')); return g
        return Image.new('RGB', (B, H), (255, 252, 244))
    if c == 8:   # vollkommen still, dann loesen sich die Grasspitzen und der Wind kommt zurueck
        still = i < 44; k = 'h%d' % (0 if i < 12 else 1 if i < 16 else 2 if i < 40 else 1 if i < 44 else 0) if 8 <= i < 48 else ('2' if i < 8 else str(w)); g, v = totale(i, w, (f'sn_{k}', f'wn_{k}'), 1.05-.02*weich(t), .5, .50, still=still, halb=44 <= i < 50); auf(g, v)
        if i < 8: g = Image.blend(Image.new('RGB', g.size, (255, 250, 236)), g, auslauf((i+1)/8, 2))
        if i >= 38: g = spitzen(g, i-38, 46, 3)
        return nachher(g, n, .42)
    if c == 9:   # der Hut: Strich, Halt, zwei Haelften
        g = nah_hg(.60, .50, 1.18); k = 1.02+.02*t; auf(g, blick(F(f'hut2_{w}'), .5, .5, k))
        if i < 66:
            s = max(0, i-30)//2*2; p = s*s*1.55; u = 3.6*s
            for h, r in ((0, -1), (1, 1)): auf(g, blick(F(f'halb_{h}'), .5, .5, k, r*u*2.2, p, r*s*1.0))
            if i < 14: d = Image.new('RGBA', (B, H)); auf(g, blick(F('naht'), .5, .5, k))
        g = schein(g, 'links', lambda x, y: .42*max(0, 1-math.hypot(x*1.1, (y-.55)*1.2)/.8)**1.6, (255, 150, 70)); return nachher(staub(g, n, 26, 5, .8), n)
    g, v = totale(i, w, (f'se_{w}', f'we_{w}'), 1.10-.10*weich(t*1.1), .5, .505-.02*weich(t)); auf(g, v); g = spitzen(g, i+44, 34, 8); g = nachher(staub(g, n, 34, 2, .9, .52), n, .42)
    return Image.blend(g, Image.new('RGB', g.size, (12, 5, 18)), weich((i-l+20)/17)) if i > l-20 else g
def spitzen(g, i, zahl, saat):
    r = random.Random(saat); j = i//2*2
    for k in range(zahl):
        x, d, v, h, q, s = r.uniform(.02, 1.05), r.uniform(0, 10), r.uniform(3, 9), r.uniform(8, 22), r.randrange(8), r.uniform(.07, .20); u = j-d
        if u <= 0: continue
        X = x*B-v*u-.05*u*u*.6; Y = 850+90*r.random()-h*18*auslauf(u/34, 2)+.10*max(0, u-26)**1.7+10*math.sin(u*.3+k)
        if -60 < X < B+60: frei(g, F(f'spitze_{(q+int(u/4))%8}'), X, Y, s*1.5)
    return g
def teil(a):
    v, b, ziel = a; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{B}x{H}', '-r', '24', '-i', 'pipe:0', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-threads', '1', ziel], stdin=subprocess.PIPE)
    for n in range(v, b): p.stdin.write(bild(n).tobytes())
    p.stdin.close(); p.wait(); return ziel
def liste():
    """Alle Folien: Name, Zeichenfunktion, Regler. W = Phase des Winds (acht Zeichnungen, auf Dreiern), WIND = Staerke fuer Haar und Stoff, STILL = Gras steht"""
    G = dict(b=2304, h=1296); L = []; neu = lambda n, f, p, **k: L.append(dict(n=n, f=f, p=p, **k))
    for w in range(8):
        W = dict(W=w/8)
        for l in (1, 2, 3): neu(f'gras{l}_{w}', 'gras', l, fenster=W, **G)
        for n, f, p, s in (('sa', 'sayoweit', 0, [560, 1070, 400]), ('wa', 'wandererweit', 0, [1740, 1070, 430]), ('sn', 'sayoweit', 1, [1600, 1090, 420]), ('wn', 'wandererweit', 2, [760, 1070, 430]), ('se', 'sayoweit', 0, [1640, 1080, 410])): neu(f'{n}_{w}', f, p, setze=s, fenster=W, **G)
        neu(f'we_{w}', 'wandererweit', 1, setze=[740, 1056, 480], fenster=dict(OHNEHUT=True, **W), **G)
        for n, f, p in (('auge0', 'sayo', 0), ('auge2', 'sayo', 2), ('hut0', 'hut', 0), ('hut1', 'hut', 1), ('hut2', 'hut', 2)): neu(f'{n}_{w}', f, p, fenster=W)
        neu(f'blatt_{w}', 'blatt', w); neu(f'spitze_{w}', 'spitze', w)
    for l in (1, 2, 3): neu(f'gras{l}_still', 'gras', l, fenster=dict(W=.2, STILL=1), **G); neu(f'gras{l}_halb', 'gras', l, fenster=dict(W=.2, STILL=.5), **G)
    for k, v in enumerate((.6, .25, 0)):
        for n, f, p, s in (('sa', 'sayoweit', 0, [560, 1070, 400]), ('wa', 'wandererweit', 0, [1740, 1070, 430]), ('sn', 'sayoweit', 1, [1600, 1090, 420]), ('wn', 'wandererweit', 2, [760, 1070, 430])): neu(f'{n}_h{k}', f, p, setze=s, fenster=dict(W=.25, WIND=v), **G)
    neu('auge1_0', 'sayo', 1, fenster=dict(W=.4))
    for i, p in enumerate((0, .35, 1)): neu(f'hand_{i}', 'hand', p)
    for i in (0, 1): neu(f'spr_s{i}', 'sprung_sayo', i); neu(f'spr_w{i}', 'sprung_wanderer', i); neu(f'halb_{i}', 'huthaelfte', i)
    for i in range(3): neu(f'sichel_{i}', 'sichel', i)
    return L
def folien():
    os.makedirs(f'{ORDNER}/bilder', exist_ok=True); json.dump(liste(), open(f'{ORDNER}/liste.json', 'w'))
    a = subprocess.Popen([sys.executable, f'{HIER}/himmel.py', f'{ORDNER}/bilder/himmel.png']); subprocess.run(['node', f'{HIER}/../folien.mjs', f'{ORDNER}/liste.json', f'{ORDNER}/bilder', *(f'{HIER}/{n}.js' for n in ('sayo', 'weit', 'nah', 'aktion'))], check=True); a.wait()
    x = Image.open(f'{ORDNER}/bilder/halb_0.png').convert('RGBA').crop((985, 0, 1000, 1080)); o = Image.new('RGBA', (1920, 1080)); o.paste(x.transpose(Image.FLIP_LEFT_RIGHT), (999, 0)); o.save(f'{ORDNER}/bilder/naht.png')   # deckt die Schnittlinie zu, solange der Hut noch ganz ist
if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    if not ORDNER: sys.exit('ANIME_ORDNER fehlt: export ANIME_ORDNER=/pfad/zum/arbeitsordner')
    if sys.argv[1] == 'folien': folien()
    if sys.argv[1] == 'plan':
        for s, (nm, l) in zip(START, E): print(f'{s/24:6.2f}s {l:4d} Bilder  {nm}')
        print('gesamt', GANZ, round(GANZ/24, 2), 's')
    if sys.argv[1] == 'probe':
        N = [int(x) for x in sys.argv[3].split(',')]; sp = int(sys.argv[4]) if len(sys.argv) > 4 else 4; W = 1920//sp; hh = W*9//16
        with Pool(4) as p: b = p.map(bild, N, chunksize=1)
        s = Image.new('RGB', (sp*W, (len(b)+sp-1)//sp*hh))
        for j, (n, x) in enumerate(zip(N, b)): x = x.resize((W, hh), Image.LANCZOS); ImageDraw.Draw(x).text((5, 4), f'{n} / {n/24:.2f}s', fill=(255, 255, 255)); s.paste(x, (j%sp*W, j//sp*hh))
        s.save(sys.argv[2], quality=90)
    if sys.argv[1] == 'film':
        von, bis = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, GANZ); k = 16; g = [von+round((bis-von)*i/k) for i in range(k+1)]
        with Pool(4) as p: t = p.map(teil, [(g[i], g[i+1], f'{ORDNER}/teil{von}_{i:02d}.mp4') for i in range(k)], chunksize=1)
        open(f'{ORDNER}/liste.txt', 'w').write(''.join(f"file '{x}'\n" for x in t)); subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{ORDNER}/liste.txt', '-c', 'copy', sys.argv[2]], check=True)
