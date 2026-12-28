"""Macht aus weich gemalten Bildern (KI-Bilder, Filmbilder) Anime-Folien: flache Farben, harte Schattenkante,
Tuschelinie nur auf den Figuren, Hintergrund wie gemalt.

  python3 tools/anime/folie.py <ordner-mit-png> <zielordner> [nah,mit,komma]

Namen in der dritten Angabe sind Nahaufnahmen: dicke Feder, grosse Flaechen. Alle anderen Bilder bekommen die feine Feder,
sonst laufen kleine Gesichter zu. Pupillen gehen bei kleinen Gesichtern trotzdem verloren: von Hand nachmalen (augen.py)."""
import numpy as np, sys, os
from multiprocessing import Pool
from PIL import Image, ImageFilter
G = np.array([.299, .587, .114], np.float32)
def bildaus(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def weich(a, s): return np.asarray(bildaus(a).filter(ImageFilter.GaussianBlur(s)), np.float32)
def weich_frei(a, s): n = np.abs(a).max()+1e-6; return (weich((a/n*.5+.5)*255, s)/255-.5)*2*n
def kasten(a, r):
    """Mittelwert ueber ein Quadrat, schnell ueber die Summentabelle"""
    p = np.pad(a, ((r+1, r), (r+1, r))+((0, 0),)*(a.ndim-2), 'edge').cumsum(0).cumsum(1); n = 2*r+1
    return (p[n:, n:]-p[:-n, n:]-p[n:, :-n]+p[:-n, :-n])/(n*n)
def kuwahara(a, r):
    """Flache Stellen, scharfe Kanten: je Bildpunkt der ruhigste von vier Nachbarkaesten. Sieht aus wie Gouache."""
    h = max(1, r//2); m = kasten(a, h); g = a @ G; v = kasten(g*g, h)-kasten(g, h)**2; best = None
    for dy in (-h-1, h+1):
        for dx in (-h-1, h+1):
            vv, mm = np.roll(v, (dy, dx), (0, 1)), np.roll(m, (dy, dx), (0, 1))
            if best is None: best, out = vv.copy(), mm.copy()
            else: w = vv < best; best[w] = vv[w]; out[w] = mm[w]
    return out
def schieb(a, w, f, achse):
    o = a.copy()
    for d in range(-w, w+1):
        if d: o = f(o, np.roll(a, d, achse))
    return o
def schliessen(y, w): return schieb(schieb(schieb(schieb(y, w, np.maximum, 1), w, np.maximum, 0), w, np.minimum, 1), w, np.minimum, 0)
def regenweg(a, w=4):
    """Eingemalte Regenstriche entfernen: Regen gehoert als eigene Ebene in den Schnitt, sonst steht er bei jedem Standbild still"""
    y = a @ G; o = schieb(schieb(y, w, np.minimum, 1), w, np.maximum, 1); hell = np.clip(y-o-5, 0, 255); satt = a.max(2)-a.min(2)
    return np.clip(a-(hell*np.clip(1-(satt-60)/50, 0, 1)*np.clip(1-(y-185)/40, 0, 1))[..., None], 0, 255)
def stufen(v, k, n=12):
    c = np.quantile(v, (np.arange(k)+.5)/k)
    for _ in range(n): i = np.abs(v[:, None]-c[None]).argmin(1); c = np.array([v[i == j].mean() if (i == j).any() else c[j] for j in range(k)])
    return np.sort(c)
def richtung(y):
    gx, gy = np.gradient(y, axis=1), np.gradient(y, axis=0); e, f, g = (weich_frei(x, 3.0) for x in (gx*gx, gx*gy, gy*gy)); w = .5*np.arctan2(2*f, e-g)+np.pi/2; return np.cos(w).astype(np.float32), np.sin(w).astype(np.float32)
def ziehen(k, tx, ty, n):
    """Linie entlang ihrer Richtung zusammenziehen: aus Strichelei wird ein durchgezogener Federstrich"""
    h, b = k.shape; Y, X = np.mgrid[0:h, 0:b].astype(np.float32); s = k.copy(); w = 1.0
    for v in (1, -1):
        x, y, dx, dy = X.copy(), Y.copy(), tx*v, ty*v
        for i in range(1, n+1):
            x += dx*1.6; y += dy*1.6; xi, yi = np.clip(x+.5, 0, b-1).astype(np.int32), np.clip(y+.5, 0, h-1).astype(np.int32); nx, ny = tx[yi, xi], ty[yi, xi]; q = np.where(nx*dx+ny*dy < 0, -1, 1); dx, dy = nx*q, ny*q; g = float(np.exp(-(i/n)**2*1.6)); s += k[yi, xi]*g; w += g
    return s/w
def blauer_hintergrund(s, y):
    """Maske der Figuren bei blauem Hintergrund (Nacht, Regen): Gruen kaum ueber Rot, oder dunkles Haar"""
    r, g, b = s[..., 0], s[..., 1], s[..., 2]; f = ((g-r < 15) | ((g >= b-5) & (y < 72))).astype(np.float32); return np.clip((weich(f*255, 11)/255-.16)/.22, 0, 1)
def folie(im, nah=False, breite=1920, regen=True, figur=blauer_hintergrund, kaesten=None, satt=1.14):
    """figur: Funktion (geglaettet, helligkeit) -> Maske 0..1, oder None = Linie ueberall. kaesten: [(x0, x1, y0, y1)] in Anteilen, nur dort Linie"""
    r, k, feder, zug, schwelle = (7, 6, 5, 9, .17) if nah else (3, 8, 3, 5, .15); im = im.convert('RGB'); hoehe = round(breite*im.height/im.width); a = np.asarray(im.resize((breite, hoehe), Image.LANCZOS), np.float32); b = regenweg(regenweg(a)) if regen else a
    s = kuwahara(kuwahara(kuwahara(b, r), r), r//2+2) if nah else kuwahara(kuwahara(b, r), 2); y = s @ G; c = stufen(y[::9, ::9].ravel(), k); yy = weich(y, 1.8); t = np.full_like(y, c[0])
    for g, d in zip((c[1:]+c[:-1])/2, np.diff(c)): t += d*np.clip((yy-g)/2.2+.5, 0, 1)          # harte Schattenkante
    flach = np.clip(t[..., None]*.88+y[..., None]*.12+(s-y[..., None])*satt, 0, 255); yb = weich(b @ G, .8 if nah else .6); zu = schliessen(yb, feder)
    l = ziehen(np.clip((zu-yb)/(zu*.35+16), 0, 1), *richtung(yb), zug)                             # nur duenne dunkle Striche, nicht jede Kante
    if figur: l = l*figur(s, y)
    if kaesten:
        m = np.zeros_like(l); h, w = m.shape
        for x0, x1, y0, y1 in kaesten: m[int(y0*h):int(y1*h), int(x0*w):int(x1*w)] = 1
        l = l*np.clip(weich(m*255, 14)/255*2-.5, 0, 1)
    l = np.clip(weich(np.clip((l-schwelle)/.13, 0, 1)*255, .8 if nah else .6)/255*1.35-.12, 0, 1)[..., None]; return bildaus(flach*(1-l)+np.array([10, 12, 26], np.float32)*l)
def _eins(a): ein, aus, n, nah = a; folie(Image.open(f'{ein}/{n}'), nah).save(f'{aus}/{n}')
if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    ein, aus = sys.argv[1:3]; nah = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else set(); os.makedirs(aus, exist_ok=True); N = [f for f in sorted(os.listdir(ein)) if f.endswith('.png')]
    with Pool(4) as p: p.map(_eins, [(ein, aus, n, n[:-4] in nah) for n in N], chunksize=2)
    print(len(N), 'Folien')
