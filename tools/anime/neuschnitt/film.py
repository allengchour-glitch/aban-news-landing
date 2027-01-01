"""Neuschnitt eines KI-Films aus seinen eigenen sauberen Zeichnungen (Beispiel «Sturmklinge»). Die Bilder liegen NICHT im Repo.

  export ANIME_ORDNER=/pfad/zum/arbeitsordner
  1. ffmpeg -i film.mp4 $ANIME_ORDNER/voll/%04d.png      Einzelbilder ab 0: -start_number 0
  2. saubere Schluesselbilder (keine Mischbilder) nach $ANIME_ORDNER/zeichnung/<nummer>.png kopieren; Nummern: python3 film.py nummern
  3. python3 film.py folien                             Folien-Look und Augen von Hand (augen.py)
  4. python3 film.py plan | probe bogen.jpg 40,95,418 | film stumm.mp4
  5. python3 ton.py ton.wav

BOGEN: n = Name, z = (Zeichnung, Bilder), kam = (Bild, x, y, Zoom). 24 Bilder je Sekunde."""
import sys, os, math, random, subprocess
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from tisch import *
ORDNER = os.environ.get('ANIME_ORDNER', '')
BOGEN = [
 dict(n='01 Totale, Stille',      z=[(10, 42), (20, 3), (30, 23)],            kam=[(0, .50, .52, 1.02), (68, .53, .47, 1.10)], blitz=[28, 29, 31], regen=1.0),
 dict(n='02 Gegner öffnet Auge',  z=[(40, 24), (44, 3), (52, 17), (63, 13)],  kam=[(0, .47, .48, 1.03), (57, .44, .45, 1.13)], licht=(44, 57, .72, .62, .7, (150, 70, 255)), zittern=(44, 57, 1.6), regen=.8),
 dict(n='03 Fuss drückt ab',      z=[(64, 13), (66, 3), (70, 3), (75, 4)],    kam=[(0, .52, .55, 1.12), (13, .52, .57, 1.16), (23, .50, .50, 1.06)], schlag=[(13, 9, 4)], regen=1.0),
 dict(n='04 Ansturm, Ausholen',   z=[(78, 6), (83, 3), (84, 10)],             kam=[(0, .60, .50, 1.18), (9, .50, .50, 1.06), (19, .47, .46, 1.12)], linien=(0, 19, 174, 60), regen=.9),
 dict(n='05 Sprung und Kontakt',  z=[(90, 3), (92, 3), (98, 4), (99, 9)],     kam=[(0, .50, .52, 1.0), (6, .50, .48, 1.05), (7, .50, .42, 1.16), (19, .49, .41, 1.19)], weiss={6: .92, 7: .25}, strahl=(7, 11, .47, .30, .33, 'w'), funken=(7, 19, .47, .30), schlag=[(6, 22, 4)], regen=.9),
 dict(n='06 Klinge an Klinge',    z=[(116, 15), (131, 18)],                   kam=[(0, .50, .50, 1.04), (33, .50, .47, 1.13)], zittern=(0, 33, 3.2), funken=(0, 33, .53, .36), regen=.7),
 dict(n='07 Lösen, Rutschen',     z=[(137, 2), (139, 3), (142, 3), (145, 15)], kam=[(0, .47, .45, 1.10), (8, .52, .50, 1.02), (23, .56, .52, 1.06)], weiss={0: .55}, schlag=[(0, 14, 3)], regen=1.0),
 dict(n='08 Hieb, Tritt, Block',  z=[(149, 10), (158, 6), (160, 4), (166, 3), (178, 3), (184, 10), (188, 3), (192, 4), (200, 14)], kam=[(0, .50, .52, 1.04), (10, .50, .52, 1.06), (26, .47, .50, 1.05), (27, .42, .47, 1.20), (36, .42, .46, 1.24), (37, .48, .52, 1.04), (57, .52, .50, 1.08)], weiss={26: .85}, strahl=(27, 31, .30, .47, .40, 'w'), schlag=[(10, 7, 3), (26, 20, 4)], linien=(10, 16, 176, 26), regen=1.0),
 dict(n='09 Stille vor dem Schlag', z=[(204, 36), (214, 3), (223, 17)],       kam=[(0, .50, .52, 1.02), (56, .47, .48, 1.13)], blitz=[41, 42, 44], regen=.35),
 dict(n='10 Er hebt den Blick',   z=[(224, 11), (226, 14), (230, 3), (235, 3)], kam=[(0, .52, .50, 1.03), (25, .54, .42, 1.16), (31, .52, .46, 1.05)], schlag=[(25, 8, 3)], linien=(25, 31, 172, 40), regen=1.0),
 dict(n='11 Sturm nach vorn',     z=[(237, 3), (240, 3), (243, 3), (244, 10)], kam=[(0, .44, .48, 1.12), (9, .55, .48, 1.03), (19, .52, .47, 1.10)], linien=(0, 19, 6, 54), blitz=[9], regen=.9),
 dict(n='12 Beide',               z=[(291, 9)],                               kam=[(0, .50, .52, 1.02), (9, .50, .48, 1.22)], linien=(3, 9, 4, 24), regen=1.0),
 dict(n='13 Gesicht an Gesicht',  z=[(295, 6)],                               kam=[(0, .50, .50, 1.02), (6, .52, .50, 1.16)], strahl=(0, 6, .56, .47, .46, 'w'), regen=.8),
 dict(n='14 Einschlag, Halt',     z=[(301, 17), (309, 12)],                   kam=[(0, .50, .50, 1.05), (17, .50, .49, 1.08), (29, .50, .48, 1.17)], ton={0: (110, False, 0), 1: (110, False, 0), 2: (110, True, 1), 3: (110, True, 1), 4: (150, False, 1)}, zittern=(17, 29, 5), funken=(5, 17, .47, .42), regen=.8),
 dict(n='15 Die Klinge bricht',   z=[(312, 11), (319, 13)],                   kam=[(0, .52, .46, 1.10), (24, .55, .44, 1.17)], weiss={0: 1.0, 1: .45, 2: .15}, schlag=[(0, 16, 5)], regen=.7),
 dict(n='16 Fall',                z=[(320, 4), (323, 15)],                    kam=[(0, .52, .50, 1.04), (19, .54, .51, 1.07)], schlag=[(4, 15, 4)], regen=1.0),
 dict(n='17 Es klart auf',        z=[(350, 88)],                              kam=[(0, .52, .50, 1.12), (76, .50, .50, 1.0), (88, .50, .50, 1.0)], regen=(1.0, .0, 46), aus=16),
]
START = []; _s = 0
for c in BOGEN: c['l'] = sum(b for _, b in c['z']); START.append(_s); _s += c['l']
GANZ = _s; _Z = {}
def zeichnung(k):
    if k not in _Z:
        if len(_Z) > 5: _Z.clear()
        _Z[k] = laden(f'{ORDNER}/zelle/{k}.png')
    return _Z[k]
def fahrt(k, i):
    for (a, *p), (b, *q) in zip(k[:-1], k[1:]):
        if i <= b: t = weich((i-a)/max(1, b-a)) if len(k) == 2 else (i-a)/max(1, b-a); return [u+(v-u)*t for u, v in zip(p, q)]
    return k[-1][1:]
def funken(n, x, y, zahl=20):
    """Funken: kurze Tropfenform mit heller Spitze, fliegen vom Treffpunkt weg; neue Zeichnung bei jedem Zweier."""
    r = random.Random(40+n//2*3); l = Image.new('L', (B, H), 0); d = ImageDraw.Draw(l)
    for _ in range(zahl):
        a = r.uniform(0, 2*math.pi); q = 26+r.random()**1.7*300; s = r.uniform(10, 40)*(0.5+q/260); w = r.uniform(0.8, 2.2)
        c, si = math.cos(a), math.sin(a)*0.82; X, Y = x*B+c*q, y*H+si*q+q*q*0.0006
        d.polygon([(X, Y), (X+c*s*.8-si*w, Y+si*s*.8+c*w), (X+c*s, Y+si*s), (X+c*s*.8+si*w, Y+si*s*.8-c*w)], fill=int(255*max(.35, 1-q/420)))
    return l
def funkenbild(im, n, x, y):
    k = funken(n, x, y); g = k.filter(ImageFilter.GaussianBlur(5)).point(lambda v: min(255, int(v*2.6)))
    im = ImageChops.screen(im, Image.composite(Image.new('RGB', im.size, (255, 120, 30)), Image.new('RGB', im.size), g))
    return ebene(im, k, (255, 246, 222))
def bild(n):
    c = max(k for k, s in enumerate(START) if s <= n); C = BOGEN[c]; i = n-START[c]; s = 0
    for k, b in C['z']:
        if i < s+b: break
        s += b
    x, y, z = fahrt(C['kam'], i); dx = dy = 0; r = random.Random(n*31+7)
    for f, a, ab in C.get('schlag', []):
        if i >= f: a *= math.exp(-(i-f)/ab); dx += r.choice((-1, 1))*a*r.uniform(.6, 1); dy += r.choice((-1, 1))*a*r.uniform(.6, 1)
    if 'zittern' in C and C['zittern'][0] <= i < C['zittern'][1]:
        q = random.Random(n//2*17); dx += q.uniform(-1, 1)*C['zittern'][2]; dy += q.uniform(-1, 1)*C['zittern'][2]
    im = kamera(zeichnung(k), x, y, z*(1.03 if (C.get('schlag') or C.get('zittern')) else 1), dx, dy)
    if i in C.get('ton', {}):
        w, u, st = C['ton'][i]; t = ton2(im, w, u); return ebene(t, strahlen(n, .47, .42, .36), (6, 8, 18) if u else (246, 250, 255)) if st else t
    if 'linien' in C and C['linien'][0] <= i < C['linien'][1]: im = ebene(im, linien(n, C['linien'][2], C['linien'][3], 200), (196, 224, 255), .62)
    if 'licht' in C and C['licht'][0] <= i < C['licht'][1]:
        _, _, lx, ly, lr, lf, lk = (*C['licht'][:5], C['licht'][5], .5); im = ImageChops.screen(im, licht(lx, ly, lr, lf, lk*(.6+.4*random.Random(n//2).random())))
    if 'funken' in C and C['funken'][0] <= i < C['funken'][1]:
        fx, fy = C['funken'][2:]; g = .35+.4*random.Random(n//2*5).random(); im = ImageChops.screen(im, licht(fx, fy, .75, (255, 176, 96), g)); im = funkenbild(im, n, fx, fy)
    if 'strahl' in C and C['strahl'][0] <= i < C['strahl'][1]: im = ebene(im, strahlen(n, *C['strahl'][2:5], breite=.9), (246, 250, 255), .8)
    rg = C.get('regen', 0)
    if isinstance(rg, tuple): rg = rg[0]+(rg[1]-rg[0])*min(1, i/rg[2])
    if rg > .03: im = ebene(im, regen(n, rg, saat=c), kraft=.75*min(1, rg+.25))
    if i in C.get('blitz', []): im = ImageChops.screen(ImageEnhance.Brightness(im).enhance(1.5), Image.new('RGB', im.size, (42, 60, 84)))
    im = korn(rand(glanz(im, .34)), n)
    if i in C.get('weiss', {}): im = Image.blend(im, Image.new('RGB', im.size, (248, 251, 255)), C['weiss'][i])
    if 'aus' in C and i >= C['l']-C['aus']: im = Image.blend(im, Image.new('RGB', im.size), min(1, (i-C['l']+C['aus']+1)/(C['aus']-3)))
    if c == 0 and i < 10: im = Image.blend(Image.new('RGB', im.size), im, (i+1)/10)
    return im
def teil(a):
    v, b, ziel = a; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{B}x{H}', '-r', '24', '-i', 'pipe:0', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', '-threads', '1', ziel], stdin=subprocess.PIPE)
    for n in range(v, b): p.stdin.write(bild(n).tobytes())
    p.stdin.close(); p.wait(); return ziel
NAH = {40, 44, 52, 63, 64, 66, 70, 75, 116, 131, 204, 214, 223, 224, 226}   # Nahaufnahmen: dicke Feder
def eine_folie(k):
    from folie import folie; from augen import augen
    # im Abendlicht ist das Wasser nicht blau: dort die Linie nur in den Kaesten der Figuren
    augen(k, folie(Image.open(f'{ORDNER}/zeichnung/{k}.png'), k in NAH, kaesten=[(.02, .22, 0, .86), (.62, .97, .50, .97)] if k == 350 else None)).save(f'{ORDNER}/zelle/{k}.png'); return k
if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    if sys.argv[1] == 'nummern': print(*sorted({k for c in BOGEN for k, _ in c['z']})); sys.exit()
    if sys.argv[1] != 'plan' and not ORDNER: sys.exit('ANIME_ORDNER fehlt: export ANIME_ORDNER=/pfad/zum/arbeitsordner')
    if sys.argv[1] == 'folien':
        os.makedirs(f'{ORDNER}/zelle', exist_ok=True)
        with Pool(4) as p: print(len(p.map(eine_folie, sorted({k for c in BOGEN for k, _ in c['z']}), chunksize=2)), 'Folien')
    if sys.argv[1] == 'plan':
        for s, c in zip(START, BOGEN): print(f"{s/24:5.2f}s  {c['l']:3d} Bilder  {c['n']:26s}", ' '.join(f'{k}x{b}' for k, b in c['z']))
        print('gesamt', GANZ, 'Bilder', round(GANZ/24, 2), 's')
    if sys.argv[1] == 'probe':
        N = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else list(range(3, GANZ, max(1, GANZ//29)))
        with Pool(4) as p: b = p.map(bild, N)
        W = 480; hh = 270; s = Image.new('RGB', (4*W, (len(b)+3)//4*hh))
        for j, (n, x) in enumerate(zip(N, b)):
            x = x.resize((W, hh), Image.LANCZOS); ImageDraw.Draw(x).text((5, 4), f'{n} / {n/24:.2f}s', fill=(255, 255, 0)); s.paste(x, (j%4*W, j//4*hh))
        s.save(sys.argv[2], quality=88)
    if sys.argv[1] == 'film':
        k = 12; g = [round(GANZ*i/k) for i in range(k+1)]
        with Pool(4) as p: t = p.map(teil, [(g[i], g[i+1], f'{ORDNER}/teil{i:02d}.mp4') for i in range(k)], chunksize=1)
        open(f'{ORDNER}/liste.txt', 'w').write(''.join(f"file '{x}'\n" for x in t))
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{ORDNER}/liste.txt', '-c', 'copy', sys.argv[2]], check=True)
