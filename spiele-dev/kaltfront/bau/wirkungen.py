"""Zeichnet das Bildblatt für Rauch, Feuer, Funken und Einschläge (4 x 4 Felder). Nur numpy und PIL.
Aufruf: python wirkungen.py <Ziel.webp> [Feldgrösse]"""
import sys, math
import numpy as np
from PIL import Image
g = int(sys.argv[2]) if len(sys.argv) > 2 else 256; r = np.random.default_rng(11); Y, X = np.mgrid[0:g, 0:g]; x, y = (X + .5) / g * 2 - 1, 1 - (Y + .5) / g * 2; R = np.hypot(x, y); W = np.arctan2(y, x)
weich = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); mix = lambda a, b, t: a + (b - a) * t


def rausch(n=1.9, lo=2, hi=90, saat=0, gr=g):
    """Wolken aus gefiltertem Zufall; grosse Formen stark, kleine schwach."""
    q = np.random.default_rng(saat); f = np.fft.fft2(q.normal(size=(gr, gr))); k = np.fft.fftfreq(gr) * gr; K = np.hypot(*np.meshgrid(k, k)); f *= np.where((K >= lo) & (K <= hi), 1 / np.maximum(K, 1) ** n, 0); a = np.fft.ifft2(f).real; a -= a.mean(); return a / a.std()


def ziehen(a, dx, dy): i = np.clip(Y + dy, 0, g - 1); j = np.clip(X + dx, 0, g - 1); i0, j0 = i.astype(int), j.astype(int); i1, j1 = np.minimum(i0 + 1, g - 1), np.minimum(j0 + 1, g - 1); u, v = j - j0, i - i0; return (a[i0, j0] * (1 - u) + a[i0, j1] * u) * (1 - v) + (a[i1, j0] * (1 - u) + a[i1, j1] * u) * v


def glatt(a, s):
    """Weichzeichner im Frequenzraum."""
    k = np.fft.fftfreq(g); K = np.hypot(*np.meshgrid(k, k)); return np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * K * s) ** 2)).real


def rauch(s):
    """Dichte aus weichen Ballen und Wolken, Licht von oben nach unten durchgerechnet."""
    q = np.random.default_rng(s); d = np.zeros((g, g))
    for _ in range(34): w, rr = q.uniform(0, 6.28), q.uniform(0, 1) ** .6 * .52; cx, cy, cr = math.cos(w) * rr, math.sin(w) * rr, q.uniform(.15, .34); d = np.maximum(d, np.clip(1 - ((x - cx) ** 2 + (y - cy) ** 2) / cr ** 2, 0, 1) ** .8 * q.uniform(.75, 1))
    d = ziehen(glatt(d, 2), glatt(rausch(2.1, 2, 26, s + 50), 1.2) * g * .032, glatt(rausch(2.1, 2, 26, s + 51), 1.2) * g * .032); d = glatt(d * np.clip(.80 + .20 * rausch(1.6, 3, 70, s + 52), .2, 1.5), 1.1) * weich(1.0, .55, R)
    licht = np.ones((g, g)); o = np.zeros(g); ke = np.exp(-np.linspace(-2, 2, 15) ** 2); ke /= ke.sum()
    for i in range(g): licht[i] = np.exp(-o * 1.9); o = (o + d[i] * 3.4 / g) * .990; o = np.convolve(np.pad(o, 7, 'edge'), ke, 'valid')
    f = np.clip(.44 + .62 * licht + np.clip(np.gradient(glatt(d, 2.5), axis=0) * g * .035, -.16, .16), .25, 1.1); a = 1 - np.exp(-np.clip(d, 0, 2) ** 1.25 * 2.1); return np.stack([f * .965, f * .98, f]), np.clip(a, 0, 1) * weich(1, .72, R)


def feuer(strahlen, s, lang=.92, kern=.20):
    """Mündungsfeuer von vorn: heller Kern, ausgefranste Zungen."""
    q = np.random.default_rng(s); d = np.zeros((g, g))
    for i in range(strahlen): w = 2 * math.pi * i / strahlen + q.uniform(-.2, .2); l = lang * q.uniform(.62, 1); b = q.uniform(.07, .13); u, v = x * math.cos(w) + y * math.sin(w), -x * math.sin(w) + y * math.cos(w); t = np.clip(u / l, 0, 1); d = np.maximum(d, np.clip(1 - np.abs(v) / (b * (1 - t) ** .7 * (.35 + 1.8 * t * (1 - t) + .4) + 1e-4), 0, 1) * (1 - t) ** .6 * (u > -.02))
    d = ziehen(d, rausch(1.5, 3, 70, s + 3) * g * .022, rausch(1.5, 3, 70, s + 4) * g * .022); k = np.exp(-(R / kern) ** 2); h = np.clip(d * 1.1 + k * 1.25, 0, 1.6); a = np.clip(h * 1.25, 0, 1) * weich(1, .84, R); c = np.stack([np.clip(.55 + h, 0, 1), np.clip(h * .78 - .02, 0, 1), np.clip(h * .72 - .34, 0, 1)]); return c, a


def loch(art):
    n, n2 = rausch(1.5, 3, 90, 71 + art), rausch(1.0, 8, 120, 81 + art); rr = R * (1 + .16 * n * weich(0, .5, R))
    if art == 0:   # Beton: Krater, helle Abplatzung, Staubkranz, Risse
        kr = weich(.17, .10, rr); ab = weich(.40, .28, rr + .05 * n2); st = weich(.92, .30, rr + .06 * n); ri = np.zeros((g, g)); q = np.random.default_rng(5)
        for i in range(6): w = q.uniform(0, 6.28); dw = np.abs((W - w - .18 * np.sin(R * 9 + i) + np.pi) % (2 * np.pi) - np.pi); ri = np.maximum(ri, weich(.016, .004, dw * R) * weich(q.uniform(.4, .8), .2, R))
        h = mix(.50, .60 + .10 * n2, ab); h = mix(h, .07, kr); h = mix(h, .12, ri * (1 - kr) * .9); h += weich(.40, .33, rr) * weich(.27, .33, rr) * np.clip(-y / (R + .01), -1, 1) * .16; a = np.maximum(np.maximum(ab * .96, kr), np.maximum(ri * .8, st * .30)); return np.stack([h, h * .985, h * .96]), np.clip(a, 0, 1)
    if art == 1:   # Metall: dunkles Loch, blanker Rand, Russ
        kr = weich(.145, .125, rr); ra = weich(.27, .18, rr); ru = weich(.72, .16, rr + .05 * n); l = .5 + .5 * np.clip((y * .8 - x * .4) / (R + .01), -1, 1) * np.where(R < .2, -1, 1); h = mix(.06, .34 + .5 * l, ra); h = mix(h, .015, kr); a = np.maximum(ra * .95, np.maximum(kr, ru * .55)); return np.stack([h, h, h * 1.02]), np.clip(a, 0, 1)
    q = weich(.30, .16, rr + .06 * n2); kr = weich(.20, .08, rr); h = mix(.42, .16, kr); a = np.maximum(q * .85, kr); return (np.stack([h, h * .80, h * .58]) if art == 2 else np.stack([h * 1.5, h * 1.6, h * 1.7])), np.clip(a, 0, 1)


F = [rauch(1), rauch(2), rauch(3), rauch(4), feuer(7, 21), feuer(5, 22, .95, .17)]
# Feuer von der Seite: Zunge nach oben
u = (y + .92) / 1.8; b = .30 * np.sin(np.clip(u, 0, 1) * math.pi) ** .6 * (1 - .5 * np.clip(u, 0, 1)); d = np.clip(1 - np.abs(ziehen(x, rausch(1.5, 3, 60, 31) * g * .02, 0 * x)) / (b + 1e-3), 0, 1) * (u > 0) * weich(1, .55, u); h = np.clip(d * 1.5 + np.exp(-((x / .12) ** 2 + ((y + .72) / .22) ** 2)), 0, 1.5); F.append((np.stack([np.clip(.5 + h, 0, 1), np.clip(h * .8, 0, 1), np.clip(h * .7 - .3, 0, 1)]), np.clip(h * 1.2, 0, 1) * weich(1, .8, R)))
F.append((np.ones((3, g, g)), np.clip(np.exp(-(R / .36) ** 2) - .0005, 0, 1) * weich(1, .8, R)))   # weicher Schein
F += [loch(0), loch(1), loch(2)]
n = rausch(1.3, 3, 80, 91); ru = weich(.95, .15, R * (1 + .22 * n)); F.append((np.stack([.035 + .02 * n] * 3), np.clip(ru * (.86 + .1 * n), 0, 1)))   # Brandfleck
F.append((np.stack([np.ones((g, g)), np.clip(1.1 - np.abs(x) * 5, 0, 1) * .5 + .45, np.clip(1 - np.abs(x) * 9, 0, 1) * .8 + .1]), np.clip(1 - np.abs(x) / .10, 0, 1) ** 1.3 * weich(1, .55, np.abs(y))))   # Funke
q = np.clip(rausch(1.2, 2, 30, 95) * .18 + .62 - R, 0, 1) * 6; F.append((np.stack([.34 + .16 * np.clip(y + .4 * n, -1, 1)] * 3), np.clip(q, 0, 1)))   # Brocken
d = np.clip(.8 - R + .17 * rausch(1.25, 3, 110, 97), 0, 1); F.append((np.stack([.9 + .1 * n * .5] * 3), np.clip(d * 1.5, 0, 1) ** 1.5 * weich(1, .7, R)))   # Staub, rau
F.append((np.ones((3, g, g)), np.exp(-((R - .78) / .07) ** 2) * weich(1, .93, R)))   # Druckwelle
aus = np.zeros((4 * g, 4 * g, 4), np.uint8)
for i, (c, a) in enumerate(F): s, z = i % 4, 3 - i // 4; aus[z * g:(z + 1) * g, s * g:(s + 1) * g] = np.round(np.clip(np.concatenate([np.broadcast_to(c, (3, g, g)), a[None]]), 0, 1).transpose(1, 2, 0) * 255).astype(np.uint8)
im = Image.fromarray(aus, 'RGBA'); im.save(sys.argv[1], quality=88, method=6, exact=True); print('Blatt', im.size, round(__import__('os').path.getsize(sys.argv[1]) / 1e3), 'kB')
gr = Image.new('RGBA', im.size, (70, 78, 90, 255)); gr.alpha_composite(im); gr.convert('RGB').resize((1000, 1000)).save(sys.argv[1].rsplit('.', 1)[0] + '_schau.png') if len(sys.argv) > 3 else None
