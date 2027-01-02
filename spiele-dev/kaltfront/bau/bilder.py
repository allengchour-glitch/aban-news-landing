"""Eigene Bilder für die Karten: genietetes Blech, Anzeigetafeln, Schilder. Schreibt nach quellen/tex/<name>/ (wie die Foto-Oberflächen)."""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
Q = os.environ.get('KF_QUELLEN') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'quellen')
def F(n, g): return ImageFont.truetype(os.path.join(Q, 'schrift', n + '.ttf'), g)
def ordner(n): p = os.path.join(Q, 'tex', n); os.makedirs(p, exist_ok=True); return p

def rausch(g, n, saat, okt=5):
    """Kachelndes Wolkenrauschen 0..1."""
    r = np.random.default_rng(saat); A = np.zeros((g, g)); w = 0
    for o in range(okt):
        k = n * 2 ** o
        if k > g: break
        z = r.random((k, k)); x = np.arange(g) / g * k; i = np.floor(x).astype(int); f = x - i; f = f * f * (3 - 2 * f); a = z[np.ix_(i % k, i % k)]; b = z[np.ix_(i % k, (i + 1) % k)]; c = z[np.ix_((i + 1) % k, i % k)]; d = z[np.ix_((i + 1) % k, (i + 1) % k)]
        A += ((a * (1 - f) + b * f) * (1 - f[:, None]) + (c * (1 - f) + d * f) * f[:, None]) * .5 ** o; w += .5 ** o
    A /= w; return np.clip((A - .5) * 1.6 + .5, 0, 1)

def normal(h, stark):
    """Höhe -> Normalenbild (GL, grün nach oben), kachelnd."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * stark; dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * stark; n = np.dstack([-dx, -dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return ((n * .5 + .5) * 255).round().astype(np.uint8)

def sichern(n, diff, nor, arm):
    p = ordner(n); Image.fromarray(np.clip(diff, 0, 255).astype(np.uint8)).save(p + '/diff.png'); Image.fromarray(nor).save(p + '/nor.png'); Image.fromarray(np.clip(arm, 0, 255).astype(np.uint8)).save(p + '/arm.png'); print(n, 'fertig')

def blech(g=2048):
    """Lackiertes Flugzeugblech, 3 x 3 m: Stossfugen, Nietreihen, Klappen, Schmutz."""
    im = Image.new('L', (g, g), 128); d = ImageDraw.Draw(im); r = np.random.default_rng(5); m = g / 3.0
    X = [0, .62, 1.34, 2.02, 2.58]; Y = [0, .48, 1.10, 1.52, 2.26]; L = []
    for x in X: L.append(((x * m, 0), (x * m, g)))
    for j, y in enumerate(Y):
        L.append(((0, y * m), (g, y * m)))
    N = Image.new('L', (g, g), 0); n = ImageDraw.Draw(N)
    for a, b in L: n.line([a, b], fill=255, width=4)
    K = [(.14, .60, .30, .22), (1.50, 1.20, .34, .20), (.78, 1.70, .22, .30), (2.14, .12, .28, .22), (2.66, 1.66, .2, .36), (1.42, 2.40, .40, .30)]
    for x, y, w, h in K: n.rounded_rectangle([x * m, y * m, (x + w) * m, (y + h) * m], 14, outline=255, width=4)
    R = Image.new('L', (g, g), 0); rr = ImageDraw.Draw(R); ab = .034 * m; q = 4.6
    def niete(x, y): rr.ellipse([x - q, y - q, x + q, y + q], fill=255)
    for x in X:
        for s in (-1, 1):
            for k in range(int(g / ab)): niete((x * m + s * .018 * m) % g, k * ab + ab / 2)
    for y in Y:
        for s in (-1, 1):
            for k in range(int(g / ab)): niete(k * ab + ab / 2, (y * m + s * .018 * m) % g)
    for x, y, w, h in K:
        for fx, fy in ((.08, .1), (.92, .1), (.08, .9), (.92, .9), (.5, .1), (.5, .9)): X_ = (x + w * fx) * m; Y_ = (y + h * fy) * m; rr.ellipse([X_ - 9, Y_ - 9, X_ + 9, Y_ + 9], fill=255); rr.line([X_ - 6, Y_, X_ + 6, Y_], fill=40, width=2)
    N = np.asarray(N) / 255.; R = np.asarray(R.filter(ImageFilter.GaussianBlur(1.0))) / 255.; w1 = rausch(g, 4, 1); w2 = rausch(g, 16, 2); w3 = rausch(g, 64, 3, 4)
    h = -N * 1.0 + R * .55 + (w1 - .5) * 2.2; nor = normal(h, 2.1)
    zug = np.zeros((g, g)); zz = rausch(g, 8, 9)   # Schlieren entlang der Flugrichtung (senkrecht im Bild)
    st = (N + R * .25); acc = np.zeros(g)
    for _ in range(2):
        for y in range(g): acc = np.maximum(acc * .992, st[y] * (.5 + .5 * zz[y])); zug[y] = np.maximum(zug[y], acc)
    zug = np.asarray(Image.fromarray((zug * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))) / 255. * (w2 * .9 + .1)
    ton = .74 + (w1 - .5) * .10 + (w3 - .5) * .05; feld = np.zeros((g, g))
    for i in range(len(X)):
        for j in range(len(Y)):
            a, b = int(X[i] * m), int((X[i + 1] if i + 1 < len(X) else 3) * m); c, e = int(Y[j] * m), int((Y[j + 1] if j + 1 < len(Y) else 3) * m); feld[c:e, a:b] = r.uniform(-.035, .035)
    ton = ton + feld - zug * .20 - N * .42 - R * .05; col = np.dstack([ton * 255 * .985, ton * 255, ton * 255 * 1.01]); rau = .46 + (w2 - .5) * .22 + zug * .2 + N * .2 + feld * 1.2; ao = 1 - N * .55; sichern('blech', col, nor, np.dstack([ao * 255, rau * 255, np.zeros_like(rau)]))

def riffel(g=1024):
    """Tränenblech für Stege und Treppen, 0,8 x 0,8 m, abgetreten."""
    n = 12; z = g / n; y, x = np.mgrid[0:g, 0:g].astype(float); h = np.zeros((g, g))
    for i in range(-1, n + 1):
        for j in range(-1, n + 1):
            cx, cy = (i + .5) * z, (j + .5) * z; w = math.pi / 4 if (i + j) % 2 else -math.pi / 4; u = (x - cx) * math.cos(w) + (y - cy) * math.sin(w); v = -(x - cx) * math.sin(w) + (y - cy) * math.cos(w); d = (np.abs(u) / (z * .50)) ** 2.2 + (np.abs(v) / (z * .135)) ** 2; h = np.maximum(h, np.clip((1 - d) * 2.2, 0, 1))
    w1, w2, w3, w4 = rausch(g, 3, 21), rausch(g, 12, 22), rausch(g, 48, 23, 4), rausch(g, 5, 24); nor = normal(h * 3.4 + (w3 - .5) * .5, 1.5); dreck = np.clip((w1 * .6 + w2 * .4 - .38) * 2.4, 0, 1) * (1 - h * .75); blank = h * np.clip(w4 * 1.5 - .25, 0, 1); rost = np.clip((w2 * .55 + w4 * .45 - .60) * 7, 0, 1) * (1 - h * .5)
    ton = .50 + (w3 - .5) * .08 + blank * .26 - dreck * .20; col = np.dstack([ton * .97, ton, ton * 1.03]); col = col * (1 - rost[..., None] * .55) + np.array([.40, .23, .12]) * rost[..., None] * .55; sichern('riffel', col * 255, nor, np.dstack([(1 - dreck * .35 - (1 - h) * .08) * 255, (.52 + dreck * .30 - blank * .20 + rost * .2) * 255, np.clip(.72 - rost * .7 - dreck * .35, 0, 1) * 255]))

def schnee(g=1024):
    """Windgepresster Schnee, 4 x 4 m: weiche Wellen, feine Riffel quer zum Wind, Körnung, wenige Glitzerpunkte."""
    w1, w2, w3, w4, w5 = rausch(g, 3, 41), rausch(g, 9, 42), rausch(g, 32, 43, 4), rausch(g, 128, 44, 3), rausch(g, 256, 45, 2); y, x = np.mgrid[0:g, 0:g] / g * 2 * math.pi
    ri = np.sin(y * 11 + x * 2 + (w1 - .5) * 16 + (w2 - .5) * 5) * .5 + .5; ri = ri ** 1.6 * np.clip((w1 - .25) * 2.2, 0, 1); h = (w1 - .5) * 30 + (w2 - .5) * 9 + ri * 3.2 + (w3 - .5) * 1.5 + (w4 - .5) * .5 + (w5 - .5) * .35; nor = normal(h, .55)
    tief = np.clip(.5 - (w2 * .5 + ri * .5), 0, 1); ton = .90 + (w3 - .5) * .035 + ri * .03 - tief * .07; col = np.dstack([ton * .972, ton * .99, np.minimum(1, ton * 1.018)]); ao = 1 - tief * .22; sichern('schnee', col * 255, nor, np.dstack([ao * 255, (.62 + (w4 - .5) * .25 - (w5 > .93) * .25) * 255, np.zeros_like(ton)]))

def hoehen(w, h, saat=3):
    g = 512; A = rausch(g, 3, saat, 6); return np.asarray(Image.fromarray((A * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)) / 255.

FELDER = {}   # Name -> Ausschnitt (u0, v0, u1, v1) mit v nach oben
def anzeigen(g=2048):
    """Bildschirme, Zeigerinstrumente, Schalttafeln. Blauer Kanal der Maske = Leuchten."""
    D = Image.new('RGB', (g, g), (26, 28, 30)); E = Image.new('L', (g, g), 0); d = ImageDraw.Draw(D); e = ImageDraw.Draw(E); s = g // 1024
    def feld(n, x, y, w, h): FELDER[n] = (x / 1024, 1 - (y + h) / 1024, (x + w) / 1024, 1 - y / 1024); return [v * s for v in (x, y, w, h)]
    def schirm(x, y, w, h, bild):
        D.paste(Image.fromarray((np.clip(bild, 0, 1) * 255).astype(np.uint8)), (x, y)); E.paste(Image.fromarray((np.clip(bild.max(2) * .0 + .55 + .45 * bild.max(2), 0, 1) * 255).astype(np.uint8)), (x, y))
    def zeilen(w, h): return (.86 + .14 * np.sin(np.arange(h) * math.pi / 1.5))[:, None, None] * np.ones((1, w, 1))
    # Lagekarte mit Höhenlinien
    x, y, w, h = feld('karte', 0, 0, 512, 288); H = hoehen(w, h); l = np.abs(((H * 22) % 1) - .5) * 2; li = np.clip((l - .86) / .14, 0, 1); di = np.abs(((H * 4.4) % 1) - .5) * 2; li = np.maximum(li * .55, np.clip((di - .96) / .04, 0, 1)); gr = np.zeros((h, w)); gr[::64 * s // 2] = .12; gr[:, ::64 * s // 2] = .12
    b = np.dstack([.02 + li * .18 + gr * .3, .07 + li * .78 + gr + H * .10, .09 + li * .74 + gr + H * .12]); im = Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8)); q = ImageDraw.Draw(im); f = F('mono', 15 * s)
    for t, px, py, c in (('FESTUNG', .47, .44, (255, 190, 60)), ('TOR 1', .44, .62, (120, 255, 235)), ('HOCHTAL', .20, .30, (120, 255, 235)), ('GRAT 2841', .74, .22, (120, 255, 235)), ('SEILBAHN', .68, .72, (120, 255, 235))): X_, Y_ = px * w, py * h; q.ellipse([X_ - 5 * s, Y_ - 5 * s, X_ + 5 * s, Y_ + 5 * s], outline=c, width=2 * s); q.text((X_ + 9 * s, Y_ - 8 * s), t, font=f, fill=c)
    q.line([(.47 * w, .44 * h), (.55 * w, .56 * h), (.68 * w, .72 * h)], fill=(255, 190, 60), width=2 * s); schirm(x, y, w, h, np.asarray(im) / 255. * zeilen(w, h))
    # Radar
    x, y, w, h = feld('radar', 512, 0, 256, 192); yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot(xx - w / 2, yy - h / 2) / (h * .47); a = np.arctan2(yy - h / 2, xx - w / 2); ring = sum(np.clip(1 - np.abs(r - k) * 60, 0, 1) for k in (.33, .66, 1.)); kr = np.clip(1 - np.abs(xx - w / 2) / 1.5, 0, 1) + np.clip(1 - np.abs(yy - h / 2) / 1.5, 0, 1); sw = np.clip(1 - ((a - 1.1) % (2 * math.pi)) / 1.3, 0, 1) ** 2 * (r < 1); g_ = .05 + (ring + kr * (r < 1)) * .35 + sw * .55
    for px, py in ((.62, .3), (.36, .44), (.58, .66)): g_ += np.exp(-((xx - px * w) ** 2 + (yy - py * h) ** 2) / (18 * s * s)) * .9
    schirm(x, y, w, h, np.dstack([g_ * .25, g_, g_ * .45]) * zeilen(w, h))
    # Textschirm
    def text(n, x, y, w, h, T, c, hg):
        x, y, w, h = feld(n, x, y, w, h); im = Image.new('RGB', (w, h), hg); q = ImageDraw.Draw(im); f = F('mono', 14 * s)
        for i, t in enumerate(T): q.text((10 * s, 8 * s + i * 17 * s), t, font=f, fill=c)
        schirm(x, y, w, h, np.asarray(im) / 255. * zeilen(w, h))
    text('text', 768, 0, 256, 192, ['ANLAGE 7  STATUS', '----------------------', 'TOR 1 .......... OFFEN', 'LUEFTUNG ........ 62 %', 'STROM ......... 2.4 MW', 'KAVERNE ......... 6 GRD', 'DEPOT ....... GESPERRT', 'AUSSEN ........ -19 GRD', 'WIND ......... 96 KM/H', '> KALTFRONT NAEHERT SICH'], (255, 176, 52), (22, 13, 3))
    text('text2', 768, 192, 256, 192, ['FUNK KANAL 4', '', '21:04 TRUPP OST MELDEN', '21:06 KEIN EMPFANG', '21:11 TOR WESTSTOLLEN', '21:12 BEWEGUNG HALLE', '21:12 BEWEGUNG DEPOT', '21:13 ALARM STUFE 3', '', '_'], (130, 255, 190), (3, 18, 12))
    x, y, w, h = feld('welle', 512, 192, 256, 192); yy, xx = np.mgrid[0:h, 0:w]; k = np.zeros((h, w))
    for i, c in enumerate((.25, .5, .75)): f0 = c * h + np.sin(xx / w * (22 + i * 9)) * h * .07 * np.sin(xx / w * 5 + i) + np.sin(xx / w * 90) * h * .015; k += np.clip(1.6 - np.abs(yy - f0) / (1.4 * s), 0, 1)
    k += ((xx % (32 * s) < 1) | (yy % (32 * s) < 1)) * .12; schirm(x, y, w, h, np.dstack([k * .3 + .02, k * .85 + .05, k + .06]) * zeilen(w, h))
    # Zeigerinstrumente 4 x 2
    x, y, w, h = feld('zeiger', 0, 288, 512, 256); d.rectangle([x, y, x + w, y + h], fill=(70, 78, 74)); r = np.random.default_rng(8)
    for i in range(8):
        cx, cy, R_ = x + (i % 4 + .5) * w / 4, y + (i // 4 + .5) * h / 2, 52 * s; d.ellipse([cx - R_ - 6 * s, cy - R_ - 6 * s, cx + R_ + 6 * s, cy + R_ + 6 * s], fill=(18, 18, 18)); d.ellipse([cx - R_, cy - R_, cx + R_, cy + R_], fill=(226, 220, 200)); e.ellipse([cx - R_, cy - R_, cx + R_, cy + R_], fill=34)
        for t in range(0, 11): a = math.radians(225 - t * 27); d.line([cx + math.cos(a) * R_ * .78, cy - math.sin(a) * R_ * .78, cx + math.cos(a) * R_ * .93, cy - math.sin(a) * R_ * .93], fill=(20, 20, 20) if t < 8 else (180, 20, 10), width=2 * s if t % 5 else 4 * s)
        a = math.radians(225 - r.uniform(2, 8.5) * 27); d.line([cx, cy, cx + math.cos(a) * R_ * .76, cy - math.sin(a) * R_ * .76], fill=(190, 25, 12), width=3 * s); d.ellipse([cx - 6 * s, cy - 6 * s, cx + 6 * s, cy + 6 * s], fill=(25, 25, 25)); d.text((cx, cy + R_ * .45), ('kV', 'A', 'bar', 'MW', 'Hz', '°C', 'V', '1/min')[i], font=F('schmal', 16 * s), fill=(20, 20, 20), anchor='mm')
    # Schalterfeld mit Lampen
    x, y, w, h = feld('schalter', 512, 384, 512, 160); d.rectangle([x, y, x + w, y + h], fill=(58, 64, 62)); F_ = [(255, 60, 30), (60, 255, 90), (255, 180, 40), (230, 240, 255)]
    for i in range(16):
        for j in range(3):
            cx, cy = x + (i + .5) * w / 16, y + (j + .5) * h / 3; c = F_[r.integers(0, 4)]; an = r.random() < .55; d.ellipse([cx - 7 * s, cy - 18 * s, cx + 7 * s, cy - 4 * s], fill=c if an else tuple(v // 5 for v in c)); d.rectangle([cx - 4 * s, cy + 3 * s, cx + 4 * s, cy + 15 * s], fill=(200, 200, 196)); d.rectangle([cx - 9 * s, cy + 18 * s, cx + 9 * s, cy + 22 * s], fill=(190, 190, 180))
            if an: e.ellipse([cx - 7 * s, cy - 18 * s, cx + 7 * s, cy - 4 * s], fill=255)
    # Front eines Schaltschranks (hoch)
    x, y, w, h = feld('schrank', 0, 544, 240, 480); d.rectangle([x, y, x + w, y + h], fill=(118, 128, 122)); d.rectangle([x + 4 * s, y + 4 * s, x + w - 4 * s, y + h - 4 * s], outline=(70, 76, 72), width=2 * s); d.rectangle([x + 22 * s, y + 20 * s, x + w - 22 * s, y + 52 * s], fill=(222, 222, 214)); d.text((x + w / 2, y + 36 * s), 'FELD 07 · 16 kV', font=F('schmal', 20 * s), fill=(20, 20, 20), anchor='mm')
    for i in range(3):
        cx, cy = x + (40 + i * 80) * s, y + 92 * s; d.rectangle([cx - 28 * s, cy - 28 * s, cx + 28 * s, cy + 28 * s], fill=(20, 20, 20)); d.rectangle([cx - 24 * s, cy - 24 * s, cx + 24 * s, cy + 22 * s], fill=(228, 224, 206)); e.rectangle([cx - 24 * s, cy - 24 * s, cx + 24 * s, cy + 22 * s], fill=26); a = math.radians(r.uniform(40, 130)); d.line([cx, cy + 18 * s, cx + math.cos(a) * 34 * s, cy + 18 * s - math.sin(a) * 34 * s], fill=(160, 20, 10), width=2 * s)
    for i in range(6): cx, cy = x + (32 + i * 35) * s, y + 148 * s; c = F_[i % 2]; an = i in (1, 3, 5); d.ellipse([cx - 8 * s, cy - 8 * s, cx + 8 * s, cy + 8 * s], fill=c if an else tuple(v // 5 for v in c)); e.ellipse([cx - 8 * s, cy - 8 * s, cx + 8 * s, cy + 8 * s], fill=255 if an else 0)
    d.rectangle([x + 16 * s, y + 180 * s, x + w - 16 * s, y + h - 60 * s], outline=(70, 76, 72), width=3 * s); d.rectangle([x + w - 44 * s, y + 290 * s, x + w - 32 * s, y + 340 * s], fill=(30, 30, 30))
    for i in range(7): d.rectangle([x + 40 * s, y + (430 + i * 6) * s, x + w - 40 * s, y + (432 + i * 6) * s], fill=(52, 58, 55))
    d.polygon([(x + 120 * s, y + 214 * s), (x + 84 * s, y + 276 * s), (x + 156 * s, y + 276 * s)], fill=(250, 200, 20), outline=(15, 15, 15)); d.polygon([(x + 124 * s, y + 228 * s), (x + 110 * s, y + 252 * s), (x + 119 * s, y + 252 * s), (x + 114 * s, y + 270 * s), (x + 131 * s, y + 244 * s), (x + 121 * s, y + 244 * s)], fill=(15, 15, 15))
    # Tastenpult
    x, y, w, h = feld('tasten', 240, 544, 400, 160); d.rectangle([x, y, x + w, y + h], fill=(44, 47, 49))
    for j in range(5):
        for i in range(15): cx, cy = x + (16 + i * 25) * s, y + (14 + j * 28) * s; c = (196, 190, 176) if (i * 7 + j * 3) % 11 else (190, 60, 30); d.rounded_rectangle([cx, cy, cx + 21 * s, cy + 23 * s], 4 * s, fill=tuple(int(v * .62) for v in c)); d.rounded_rectangle([cx + 2 * s, cy + 1 * s, cx + 19 * s, cy + 18 * s], 3 * s, fill=c)
    # Notausgang (leuchtet)
    x, y, w, h = feld('notaus', 640, 544, 384, 160); d.rectangle([x, y, x + w, y + h], fill=(6, 120, 52)); e.rectangle([x, y, x + w, y + h], fill=210); d.polygon([(x + 250 * s, y + 80 * s), (x + 300 * s, y + 34 * s), (x + 300 * s, y + 62 * s), (x + 360 * s, y + 62 * s), (x + 360 * s, y + 98 * s), (x + 300 * s, y + 98 * s), (x + 300 * s, y + 126 * s)], fill=(235, 255, 240)); d.text((x + 122 * s, y + 80 * s), 'AUSGANG', font=F('schmal', 50 * s), fill=(235, 255, 240), anchor='mm')
    # Überwachungsbild
    x, y, w, h = feld('kamera', 240, 704, 256, 192); yy, xx = np.mgrid[0:h, 0:w]; u = np.abs(xx / w - .5); v = np.abs(yy / h - .52); t = np.maximum(u, v * 1.1); b = np.clip(.75 - t * 1.1, .05, 1) * (.7 + .3 * (np.floor(1 / (t + .05) * 1.6) % 2)) + np.random.default_rng(4).normal(0, .05, (h, w)); im = Image.fromarray((np.clip(np.dstack([b * .8, b * .95, b]), 0, 1) * 255).astype(np.uint8)); ImageDraw.Draw(im).text((8 * s, 6 * s), 'KAM 03  WESTSTOLLEN', font=F('mono', 13 * s), fill=(255, 255, 255)); schirm(x, y, w, h, np.asarray(im) / 255. * zeilen(w, h) * .8)
    # glatte Flächen: weisses Leuchten, dunkles Gehäuse
    x, y, w, h = feld('weiss', 496, 704, 64, 64); d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255)); e.rectangle([x, y, x + w, y + h], fill=255); x, y, w, h = feld('dunkel', 560, 704, 64, 64); d.rectangle([x, y, x + w, y + h], fill=(22, 23, 24)); x, y, w, h = feld('grau', 624, 704, 64, 64); d.rectangle([x, y, x + w, y + h], fill=(104, 112, 108)); x, y, w, h = feld('creme', 688, 704, 64, 64); d.rectangle([x, y, x + w, y + h], fill=(168, 158, 134))
    C = np.asarray(D).astype(float); L = np.asarray(E).astype(float); ha = np.asarray(D.convert('L').filter(ImageFilter.GaussianBlur(1.5))) / 255.; nor = normal(np.where(L > 60, .5, ha), .8); rau = np.where(L > 90, 40, 120); sichern('anzeigen', C, nor, np.dstack([np.full_like(L, 255), rau, L]))
    import json; json.dump(FELDER, open(ordner('anzeigen') + '/felder.json', 'w'))

SCHILD = {}
def schilder(w=2048, h=1024):
    """Aufgemalte Schrift und Warnzeichen mit Alpha (abgenutzt)."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def feld(n, x, y, b, t): SCHILD[n] = (x / w, 1 - (y + t) / h, (x + b) / w, 1 - y / h); return x, y, b, t
    def wort(n, x, y, b, t, s, c=(232, 232, 226), f='stencil', g=None):
        feld(n, x, y, b, t); g = g or t
        while F(f, g).getbbox(s)[2] > b - 8 or F(f, g).getbbox(s)[3] - F(f, g).getbbox(s)[1] > t - 6: g -= 2
        d.text((x + b / 2, y + t / 2), s, font=F(f, g), fill=c + (255,), anchor='mm')
    wort('A', 0, 0, 256, 320, 'A', (236, 172, 28)); wort('B', 256, 0, 256, 320, 'B', (236, 172, 28)); wort('tor1', 512, 0, 640, 200, 'TOR 1'); wort('halle', 1152, 0, 448, 200, 'HALLE'); wort('zahl7', 1600, 0, 448, 320, '07')
    wort('depot', 512, 200, 420, 120, 'DEPOT'); wort('kraftwerk', 932, 200, 660, 120, 'KRAFTWERK'); wort('kommando', 0, 320, 620, 110, 'KOMMANDO'); wort('unterkunft', 620, 320, 700, 110, 'UNTERKUNFT'); wort('weststollen', 1320, 320, 728, 110, 'WESTSTOLLEN'); wort('bahnstollen', 0, 430, 728, 110, 'BAHNSTOLLEN')
    wort('rauchen', 728, 430, 620, 80, 'RAUCHEN VERBOTEN', (190, 30, 20), 'schmal'); wort('hoch', 1348, 430, 400, 80, 'MAX 2.5 m', (226, 226, 220), 'schmal'); wort('halt', 1748, 430, 300, 110, 'HALT', (236, 172, 28))
    x, y, b, t = feld('pfeil', 0, 540, 320, 160); d.polygon([(x + 10, y + 55), (x + 190, y + 55), (x + 190, y + 8), (x + 312, y + 80), (x + 190, y + 152), (x + 190, y + 105), (x + 10, y + 105)], fill=(232, 232, 226, 255))
    x, y, b, t = feld('strom', 320, 540, 180, 160); d.polygon([(x + 90, y + 6), (x + 6, y + 152), (x + 174, y + 152)], fill=(245, 196, 20, 255), outline=(12, 12, 12, 255), width=9); d.polygon([(x + 98, y + 42), (x + 66, y + 98), (x + 88, y + 98), (x + 78, y + 138), (x + 116, y + 82), (x + 92, y + 82)], fill=(12, 12, 12, 255))
    x, y, b, t = feld('achtung', 500, 540, 180, 160); d.polygon([(x + 90, y + 6), (x + 6, y + 152), (x + 174, y + 152)], fill=(245, 196, 20, 255), outline=(12, 12, 12, 255), width=9); d.rounded_rectangle([x + 82, y + 50, x + 98, y + 106], 7, fill=(12, 12, 12, 255)); d.ellipse([x + 81, y + 116, x + 99, y + 134], fill=(12, 12, 12, 255))
    x, y, b, t = feld('streifen', 680, 540, 800, 80)
    ST = Image.new('RGBA', (800, 80)); sd = ImageDraw.Draw(ST)
    for i in range(-2, 11): sd.polygon([(i * 80, 80), (i * 80 + 40, 80), (i * 80 + 120, 0), (i * 80 + 80, 0)], fill=(240, 184, 20, 255)); sd.polygon([(i * 80 + 40, 80), (i * 80 + 80, 80), (i * 80 + 160, 0), (i * 80 + 120, 0)], fill=(16, 16, 16, 255))
    im.paste(ST, (680, 540)); wort('druck', 680, 620, 800, 80, 'DRUCKTÜR GESCHLOSSEN HALTEN', (226, 226, 220), 'schmal'); wort('anlage', 1480, 540, 568, 160, 'ANLAGE 7', (226, 226, 220), 'schablone')
    for i in range(8): wort(f'n{i + 1}', i * 128, 700, 128, 160, str(i + 1), (232, 232, 226))
    wort('jet', 1024, 700, 420, 160, '207', (70, 74, 78)); wort('warnung', 1444, 700, 604, 70, 'VORSICHT TRIEBWERK', (190, 40, 24), 'schmal'); wort('nicht', 1444, 770, 604, 90, 'NICHT BETRETEN', (60, 62, 64), 'schmal')
    # Schmutzfahnen und Ölflecken
    def wolke(n, x, y, b, t, form, c): feld(n, x, y, b, t); a = np.clip(form, 0, 1) * 255; im.paste(Image.fromarray(np.dstack([np.full((t, b), v, np.uint8) for v in c] + [a.astype(np.uint8)])), (x, y))
    yy, xx = np.mgrid[0:164, 0:256]; k = rausch(256, 6, 21)[:164]; r = np.hypot((xx - 128) / 120, (yy - 82) / 76); wolke('oel', 0, 860, 256, 164, np.clip((1.05 - r - (k - .5) * 1.3) * 2.2, 0, 1) * .85, (14, 12, 10)); k2 = rausch(256, 5, 33)[:164]; wolke('oel2', 256, 860, 256, 164, np.clip((.9 - r - (k2 - .5) * 1.7) * 2, 0, 1) * .8, (20, 16, 12))
    z = rausch(256, 24, 5)[:1].repeat(164, 0); v = (yy / 164); wolke('lauf', 512, 860, 256, 164, np.clip((z - .42) * 3, 0, 1) * (1 - v) ** 1.2 * np.clip(1 - np.abs(xx - 128) / 124, 0, 1) ** .5 * .8, (30, 22, 15)); wolke('lauf2', 768, 860, 256, 164, np.clip((rausch(256, 30, 15)[:1].repeat(164, 0) - .5) * 4, 0, 1) * (1 - v) ** .8 * np.clip(1 - np.abs(xx - 128) / 124, 0, 1) ** .5 * .8, (90, 46, 18))
    A = np.asarray(im).astype(float).copy(); ab = rausch(1024, 64, 44, 4); ab2 = rausch(1024, 9, 45, 5); ab = np.tile(ab, (1, 2))[:h, :w]; ab2 = np.tile(ab2, (1, 2))[:h, :w]; m = np.clip((ab * .55 + ab2 * .45 - .24) * 6, .12, 1); m[860:] = 1; A[..., 3] *= m * .96; p = ordner('schilder')
    fl = A[..., 3] < 8; rgb = A[..., :3].copy(); voll = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)); dick = np.asarray(voll.filter(ImageFilter.MaxFilter(9))); rgb[fl] = dick[fl]; A[..., :3] = rgb
    Image.fromarray(np.clip(A, 0, 255).astype(np.uint8), 'RGBA').save(p + '/diff.png'); Image.fromarray(np.full((8, 8, 3), (128, 128, 255), np.uint8)).save(p + '/nor.png'); Image.fromarray(np.full((8, 8, 3), (255, 150, 0), np.uint8)).save(p + '/arm.png'); import json; json.dump(SCHILD, open(p + '/felder.json', 'w')); print('schilder fertig')

if __name__ == '__main__':
    import sys; W = sys.argv[1:] or ['blech', 'riffel', 'schnee', 'anzeigen', 'schilder']
    for n in W: globals()[n]()
