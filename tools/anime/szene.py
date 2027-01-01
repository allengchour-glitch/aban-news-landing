"""Gemeinsame Bausteine fuer Szenen: Kamera, Ebenen, Licht, Korn, Linien und der Ablauf (folien, plan, probe, film).

Eine Szene ist ein Ordner mit film.py (Laengen, Funktion bild(n), Folienliste) und Zeichnungen in .js. Kleinstes Beispiel: fuchs/, grosses: ein-schlag/.
  export ANIME_ORDNER=/pfad/zum/arbeitsordner          ausserhalb des Repos
  python3 film.py folien                               Zeichnungen und Himmel rendern
  python3 film.py plan                                 Einstellungen mit Zeiten
  python3 film.py probe bogen.jpg 40,140,206 [3]       Bilder als Kontaktbogen, letzte Zahl = Spalten
  python3 film.py film stumm.mp4 [von bis]             lange Szenen in Teilen rendern, rund 6 Bilder je Sekunde"""
import sys, os, math, random, subprocess, json
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance, ImageOps
HIER = os.path.dirname(os.path.abspath(__file__)); ORDNER = os.environ.get('ANIME_ORDNER', ''); B, H = 1920, 1080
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
_BILD = None
def teil(a):
    v, b, ziel = a; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{B}x{H}', '-r', '24', '-i', 'pipe:0', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-threads', '1', ziel], stdin=subprocess.PIPE)
    for n in range(v, b): p.stdin.write(_BILD(n).tobytes())
    p.stdin.close(); p.wait(); return ziel
def zeiten(E):
    """Startbild jeder Einstellung und Gesamtlaenge"""
    st, s = [], 0
    for _, l in E: st.append(s); s += l
    return st, s
def lauf(ordner, E, bild, liste, skripte, nach=None):
    """Ablauf einer Szene. skripte: .js-Dateien relativ zum Szenenordner; nach: Funktion nach dem Rendern der Folien"""
    global _BILD
    _BILD = bild; START, GANZ = zeiten(E)
    if len(sys.argv) < 2: sys.exit(__doc__)
    if sys.argv[1] == 'plan':
        for s, (nm, l) in zip(START, E): print(f'{s/24:6.2f}s {l:4d} Bilder  {nm}')
        print('gesamt', GANZ, round(GANZ/24, 2), 's'); return
    if not ORDNER: sys.exit('ANIME_ORDNER fehlt: export ANIME_ORDNER=/pfad/zum/arbeitsordner')
    if sys.argv[1] == 'folien':
        os.makedirs(f'{ORDNER}/bilder', exist_ok=True); json.dump(liste(), open(f'{ORDNER}/liste.json', 'w')); a = subprocess.Popen([sys.executable, f'{HIER}/himmel.py', f'{ORDNER}/bilder/himmel.png'])
        subprocess.run(['node', f'{HIER}/folien.mjs', f'{ORDNER}/liste.json', f'{ORDNER}/bilder', *(os.path.join(ordner, n) for n in skripte)], check=True); a.wait()
        if nach: nach()
    if sys.argv[1] == 'probe':
        N = [int(x) for x in sys.argv[3].split(',')]; sp = int(sys.argv[4]) if len(sys.argv) > 4 else 4; W = 1920//sp; hh = W*9//16
        with Pool(4) as p: b = p.map(bild, N, chunksize=1)
        s = Image.new('RGB', (sp*W, (len(b)+sp-1)//sp*hh))
        for j, (n, x) in enumerate(zip(N, b)): x = x.resize((W, hh), Image.LANCZOS); ImageDraw.Draw(x).text((5, 4), f'{n} / {n/24:.2f}s', fill=(255, 255, 255)); s.paste(x, (j%sp*W, j//sp*hh))
        s.save(sys.argv[2], quality=90)
    if sys.argv[1] == 'film':
        von, bis = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, GANZ); k = min(16, bis-von); g = [von+round((bis-von)*i/k) for i in range(k+1)]
        with Pool(4) as p: t = p.map(teil, [(g[i], g[i+1], f'{ORDNER}/teil{von}_{i:02d}.mp4') for i in range(k)], chunksize=1)
        open(f'{ORDNER}/teile{von}.txt', 'w').write(''.join(f"file '{x}'\n" for x in t)); subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{ORDNER}/teile{von}.txt', '-c', 'copy', sys.argv[2]], check=True)
