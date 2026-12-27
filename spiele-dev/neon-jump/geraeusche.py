"""Neon Jump, Kampagne: alle Geräusche und Stimmen. Aufnahmen aus @fastmotion/sfx (CC0) und FluidR3 (MIT), dazu eigene Klänge aus klangwerk.py.
Jedes Geräusch hat eine Ziel-Lautheit in dB (lautester Augenblick von 0,1 s), damit nichts heraussticht."""
import numpy as np
import klangwerk as K
from klangwerk import SR, TAU, hoehe, hz, st, filt, eq, norm, tempo, adsr, rausch, pan, hall, lege, mische, zerre, q, inst, lauf, welle, supersaw, zupf, bass_syn, sprich, kick, snare, klatsch, hut, rassel, tomm, becken, anstieg
E = {}
def kurz(d): return int(d * SR)
def huelle(n, an=0.004, form=1.6): t = np.arange(n) / n; return np.minimum(1, np.arange(n) / max(1, an * SR)) * (1 - t) ** form
def gleit(f0, f1, d, art="sin", form=1.6, an=0.004, bogen=1.0, vib=0.0, vibhz=18.0):
    """Ton, der von f0 nach f1 zieht"""
    n = kurz(d); u = (np.arange(n) / n) ** bogen; t = np.arange(n) / SR; f = f0 * (f1 / f0) ** u * 2 ** (vib / 12 * np.sin(TAU * vibhz * t)); y = np.sin(TAU * np.cumsum(f) / SR) if art == "sin" else welle(f, n, 3.2 * np.maximum(f, 500), art, 0.2, 24)
    return st(y * huelle(n, an, form))
def ping(m, d=0.5, hell=1.0): 
    """Glasglöckchen"""
    n = kurz(d); t = np.arange(n) / SR; f = hz(m); y = sum(a * np.sin(TAU * f * k * t) * np.exp(-t / (d * z)) for k, a, z in ((1, 1, .3), (2.0, .34 * hell, .2), (3.01, .2 * hell, .12), (4.8, .16 * hell, .07), (7.1, .10 * hell, .04))); return st(y * np.minimum(1, t / 0.0015) * np.clip((d - t) / 0.02, 0, 1))
def feder(f, d=0.6, tiefe=5.0, schnell=19.0):
    """Sprungfeder: der Ton schwingt immer schneller aus"""
    n = kurz(d); t = np.arange(n) / SR; h = tiefe * np.exp(-t / (d * 0.32)) * np.sin(TAU * (schnell * t + 9 * t * t)); return st(welle(f * 2 ** ((h + 7 * t / d) / 12), n, 2600, "sq", 0.5, 26) * huelle(n, 0.002, 1.3))
def blubb(f, d=0.09, auf=2.2): n = kurz(d); u = np.arange(n) / n; return st(np.sin(TAU * np.cumsum(f * auf ** (u ** 2.2)) / SR) * huelle(n, 0.002, 1.2))
def puff(d=0.25, von=300, bis=2600, form=2.2, stereo=0.4): n = kurz(d); return rausch(n, von, bis, stereo) * huelle(n, 0.006, form)[:, None]
def tief(d=0.35, a=120, b=38): n = kurz(d); return st(np.sin(TAU * np.cumsum(b + (a - b) * np.exp(-np.arange(n) / SR / 0.05)) / SR) * huelle(n, 0.002, 1.5))
def scherben(d=0.8, n=26, von=1800, bis=8200, saat=3):
    g = np.random.default_rng(saat); y = np.zeros((kurz(d + 0.5), 2))
    for i in range(n): a = d * g.random() ** 2.1; y = lege(y, pan(ping(69 + 12 * np.log2(g.uniform(von, bis) / 440), g.uniform(0.1, 0.35), 0.6), g.uniform(-.8, .8)), a, g.uniform(0.2, 1) * (1 - a / d * 0.6))
    return y
def brocken(d=0.8, n=12, r=0.6, saat=5, von=90, bis=3800):
    """Steine und Trümmer kullern aus"""
    g = np.random.default_rng(saat); y = np.zeros((10, 2)); w = [q("foley-wood-touch", 0.55), q("impact-light-soft", 0.8), mische((q("impact-medium-soft", 1.5)[: kurz(.12)], 0, .8), (puff(.10, 300, 2600, 2.4), 0, .5))]
    for i in range(n): a = d * g.random() ** 1.6; y = lege(y, pan(tempo(w[i % 3], g.uniform(0.75, 1.5) * r / 0.6), g.uniform(-.7, .7)), a, g.uniform(0.25, 1) * (1 - 0.7 * a / d))
    return filt(y, von, bis)
def knistern(d=1.0, zahl=40, saat=4): 
    g = np.random.default_rng(saat); y = np.zeros((kurz(d) + 2000, 2))
    for i in range(zahl): m = int(g.uniform(20, 160)); y = lege(y, pan(rausch(m, 1200, 9000)[:, 0] * np.linspace(1, 0, m), g.uniform(-1, 1)), d * g.random(), g.uniform(.1, 1))
    return y
def griff(toene, prog=61, d=0.6, v=112): return inst(prog, [(0, d, h, v) for h in toene.split()])
def blaeser(liste): 
    """kleine Fanfare: 'C5 E5 G5:.5' mit Dauer in s nach dem Doppelpunkt"""
    t = 0; no = []
    for w in liste.split():
        h, d = (w.split(":") + [".12"])[:2]
        for x in h.split("+"): no.append((t, float(d) * 0.95, x, 112))
        t += float(d)
    return mische((inst(56, no), 0, 0.8), (inst(61, no), 0, 0.7))
def rueck(x): return x[::-1]
def lautst(x):
    """lautester Augenblick (0,1 s), nach dem Gehör gewichtet, als Mono"""
    m = np.concatenate([x.mean(1), np.zeros(kurz(0.12))]); m = K.kgewicht(np.stack([m, m], 1))[:, 0]; k = kurz(0.1); c = np.cumsum(np.concatenate([[0], m * m])); return 10 * np.log10((c[k:] - c[:-k]).max() / k + 1e-12)
def e(name, x, db, nass=0.0, d=0.9, hell=7000):
    x = st(x); x = filt(np.vstack([x, np.zeros((600, 2))]), 40); x = hall(x, d, nass, hell) if nass else x; m = x.mean(1); s = np.abs(m).max(); an = np.nonzero(np.abs(m) > s * 0.02)[0][0]; aus = np.nonzero(np.abs(m) > s * 0.014)[0][-1]; m = m[max(0, an - 40): aus + 1].copy(); z = min(len(m) // 3, kurz(0.05)); m[-z:] *= np.linspace(1, 0, z) ** 1.5; m[:20] *= np.linspace(0, 1, 20)
    m = m * 10 ** ((db - lautst(st(m))) / 20); s = np.abs(m).max()
    if s > 0.8: m = np.where(np.abs(m) > 0.55, np.sign(m) * (0.55 + 0.40 * np.tanh((np.abs(m) - 0.55) / 0.40)), m)
    E[name] = m

# ---------- Stimmen ----------
#          Grundton  Formanten  rau  Hauch  Tempo
STIMME = {"0": (61.5, 1.24, 0.00, 0.05, 1.00), "1": (66.5, 1.36, 0.00, 0.06, 0.94), "2": (54.0, 1.02, 0.05, 0.05, 1.14), "3": (69.5, 1.42, 0.00, 0.05, 0.88), "N": (37.5, 0.78, 0.55, 0.16, 1.35), "X": (56.0, 1.12, 0.12, 0.42, 1.08), "G": (83.0, 1.95, 0.0, 0.04, 0.8)}
SILBEN = [("b", "a", 0, 2), ("d", "e", 3, 1), ("n", "o", 1, -1), ("m", "i", 4, 5), ("l", "u", 0, 3), ("g", "a>e", 2, 0), ("p", "o>i", 5, 2), ("t", "a", -1, 2), ("j", "u>a", 1, 4), ("w", "i>e", 3, 0), ("h", "e", 2, 4), ("s", "o", 0, -2)]
def stimme(w, silben, **k): g, f, r, h, z = STIMME[w]; return sprich([(a * z, d * z, kons, vok, g + x, g + y, v) for a, d, kons, vok, x, y, v in silben], f, k.get("rau", r), k.get("hauch", h), k.get("vib", 0.0), weich=k.get("weich", 0.35))
RUFE = {"juhu": [(0, .13, "j", "u", 3, 6, .8), (.14, .36, "h", "u", 11, 9, 1)], "hepp": [(0, .11, "h", "e", 3, 7, 1), (.12, .03, "p", "e", 5, 3, .3)], "uff": [(0, .12, "", "u", 1, -3, 1), (.12, .10, "f", "u", -3, -5, .4)], "aah": [(0, .62, "", "a", 11, -3, 1)], "hihi": [(0, .09, "h", "i", 7, 6, .9), (.12, .09, "h", "i", 6, 5, 1), (.24, .09, "h", "i", 5, 4, .9), (.36, .12, "h", "i", 7, 5, .8)], "wow": [(0, .20, "w", "a", 1, 9, 1), (.19, .22, "", "a>u", 9, 1, .9)], "oje": [(0, .13, "", "o", 4, 4, .9), (.15, .30, "j", "e", 3, -5, 1)], "hallo": [(0, .12, "h", "a", 0, 2, .9), (.14, .26, "l", "o", 7, 3, 1)], "ja": [(0, .24, "j", "a", 2, 7, 1)]}
def stimmen():
    for w in "0123": 
        for i, (kons, vok, x, y) in enumerate(SILBEN): e("silbe%s%d" % (w, i), stimme(w, [(0, .12, kons, vok, x * .8, y * .8, 1)]), -23)
        for n, s in RUFE.items(): e(n + w, stimme(w, s), -18 if n not in ("hihi", "ja") else -20, 0.10, 0.6)
    for w in "NX":
        for i, (kons, vok, x, y) in enumerate(SILBEN): e("silbe%s%d" % (w, i), stimme(w, [(0, .15, kons, vok, x * .5, y * .5, 1)]), -21, 0.35 if w == "N" else 0.25, 1.2, 4000)
    for i, s in enumerate([[(0, .10, "j", "i", 0, 4, 1), (.11, .20, "j", "a", 7, 5, 1)], [(0, .12, "w", "u>i", 0, 9, 1)], [(0, .08, "h", "i", 5, 6, 1), (.10, .08, "h", "i", 4, 5, 1), (.20, .12, "h", "i", 7, 4, 1)], [(0, .10, "d", "a", 2, 2, 1), (.12, .22, "", "a", 7, 2, .9)]]): e("glimmer%d" % i, stimme("G", s), -20, 0.25)
    e("lachen5", stimme("N", [(i * .23, .17, "h", "a", 6 - i * .8, 3 - i * .8, 1 - .07 * i) for i in range(7)], rau=.6), -13, 0.5, 2.2, 3500); e("lachen", stimme("X", [(i * .15, .11, "h", "e", 4 + (i % 2), 2, 1 - .1 * i) for i in range(5)]), -17, 0.3)

# ---------- Endgegner ----------
def gebruell():
    n = kurz(1.7); t = np.arange(n) / SR; u = t / 1.7; b = np.sin(np.pi * np.clip(u, 0, 1) ** 0.6)
    e("bruell1", mische((rausch(n, 180, 3800, .5) * (b ** 1.4)[:, None], 0, .8), (sprich([(0, 1.5, "", "u>a", 38, 34, 1)], .72, .4, .5), .05, .8), (tief(1.3, 90, 34), .1, .8), (q("props-splash", .55), .55, .6)), -10, .4, 1.8)
    e("bruell2", mische((st(zerre(welle(52 * (1 + .25 * np.sin(np.pi * u)), n, 900 + 1500 * b, "saw", .4, 40) * b * (1 + .4 * np.sin(TAU * 23 * t)), 3)), 0, .7), (st(zerre(welle(196 - 20 * u, n, 2600, "saw", .2, 30) + welle(247 - 24 * u, n, 2600, "saw", .2, 30), 2) * b ** 2), .12, .4), (q("cinematic-metal-massive", .8)[:n], 0, .5)), -10, .35, 1.6)
    e("bruell3", mische((sprich([(0, 1.5, "", "a>o", 33, 27, 1)], .62, .7, .25), 0, 1), (st(zerre(welle(41 * (1 + .1 * np.sin(TAU * 7 * t)), n, 700 * b + 200, "saw", .5, 40) * b, 3)), 0, .5), (brocken(1.4, 16, .5), .1, .6), (q("bass-rumble-short"), 0, .5)), -10, .5, 2.2, 4000)
    e("bruell4", mische((sprich([(0, 1.4, "", "u>a", 52, 60, .8)], .9, .2, .6), .1, .7), (q("cinematic-thunder-big"), 0, .8), (rausch(n, 400, 2400, .7) * (b * (.6 + .4 * np.sin(TAU * 3 * t)))[:, None], 0, .4)), -10, .4, 2)
    e("bruell5", mische((sprich([(0, 1.6, "", "o>a", 32, 29, 1)], .66, .6, .3), 0, .9), (sprich([(0, 1.6, "", "o>a", 39, 35.4, 1)], .7, .5, .3), .03, .6), (rueck(norm(becken(1.2, .8))), 0, .3), (q("boom-drop-medium", .8), .1, .7)), -10, .6, 2.6, 4200)
    a = sprich([(0, 1.0, "", "a>i", 57, 64, 1)], 1.05, .35, .3); m = np.arange(len(a)) / SR; e("bruell6", mische((a * (.5 + .5 * np.sin(TAU * 71 * m))[:, None], 0, 1), (rueck(q("reverse-whoosh-short-strong"))[: kurz(.8)], 0, .5), (scherben(.7, 18, 900, 4200), .1, .4), (tief(.9, 80, 36), 0, .7)), -10.5, .45, 1.8)
    e("auftritt", mische((griff("D2 A2 D3", 61, 1.0), 0, .8), (griff("D3 F3 A3 D4", 55, .8), 0, .6), (q("cinematic-drum-massive"), 0, .9), (becken(1.8), 0, .3)), -9, .4, 2.2); e("bosstreffer", mische((q("cinematic-slam-big"), 0, .8), (inst(55, [(0, .5, h, 120) for h in ("D3", "A3", "D4", "F4")]), .01, .7), (gleit(700, 160, .4, "saw"), .02, .3), (scherben(.5, 14), .04, .4)), -8.5, .25, 1.2)
    e("bosstot", mische((q("cinematic-slam-massive"), 0, .9), (q("bass-sub-drop-medium"), .1, .6), (scherben(1.4, 44), .15, .5), (gleit(900, 90, 1.6, "saw", 1.2, vib=1.5, vibhz=11), .05, .25), (q("shimmer-long-bright"), .7, .5), (inst(55, [(0, .8, h, 120) for h in ("D3", "A3", "D4")]), 0, .5)), -8.5, .4, 2.4)
    s = {1: [(q("props-splash", .7), 0, 1), (rausch(kurz(.7), 300, 5000, .6) * huelle(kurz(.7), .01, 1.6)[:, None], 0, .5)], 2: [(q("cinematic-metal-big", 1.1)[: kurz(.9)], 0, .7), (brocken(.6, 9, .8), .05, .5)], 3: [(brocken(.9, 18, .5), .02, 1), (q("impact-heavy-hard", .8), 0, .5)], 4: [(knistern(.4, 60), 0, .7), (zerre(rausch(kurz(.22), 700, 9000) * huelle(kurz(.22), .001, 1.2)[:, None], 3), 0, .8), (q("cinematic-thunder-big", 1.3)[: kurz(1.1)], .03, .6)], 5: [(rueck(q("reverse-whoosh-short-strong"))[: kurz(.7)], 0, .5), (sprich([(0, .5, "", "o", 38, 30, 1)], .7, .6, .3), .02, .5)], 6: [(scherben(.6, 24, 1200, 6000), .01, .7), (gleit(500, 90, .4, "saw"), 0, .3)]}
    for i, x in s.items(): e("einschlag%d" % i, mische((q("boom-hit-medium", 1.25)[: kurz(.9)], 0, .8), *x), -12, .25, 1.2)
    e("warnung", mische((gleit(1500, 520, .8, "sin", .5, .02, 1.0, .35, 14), 0, .8), (gleit(1512, 517, .8, "sin", .5, .02, 1.0, .35, 13), .01, .4), (ping(88, .25), 0, .3)), -22, .15); n = kurz(1.6); m = n + kurz(.4); x = filt(rausch(m, None, None, .5), 30, 240) + st(np.sin(TAU * 41 * np.arange(m) / SR) * .4); e_schleife("rumoren", x, n, -19)

# ---------- Schleifen ----------
SCHLEIFE = []
def e_schleife(name, x, n, db):
    """nahtlos: das Ende blendet in den Anfang; davor und dahinter etwas Vorrat, damit die Schleife auch nach dem Verpacken stimmt"""
    x = st(x)[:, :1].mean(1); r = len(x) - n; w = np.linspace(0, 1, r); y = x[:n].copy(); y[:r] = y[:r] * np.sqrt(w) + x[n: n + r] * np.sqrt(1 - w); v = kurz(.06); y = np.concatenate([y[-v:], y, y[:v]]); y = y * 10 ** ((db - lautst(st(y))) / 20); E[name] = y; SCHLEIFE.append((name, v / SR, n / SR))
def schleifen():
    n = kurz(1.2); m = n + kurz(.3); t = np.arange(m) / SR; g = 1 + .45 * np.sin(TAU * np.round(28 * 1.2) / 1.2 * t); x = sum(filt(rausch(m), f * .93, f * 1.07) * a for f, a in ((720, 1), (1480, .8), (2630, .7), (4100, .55), (6300, .4))) * g[:, None]; x = norm(x) + st(np.sin(TAU * np.round(392 * 1.2) / 1.2 * t) * .16 + np.sin(TAU * np.round(587 * 1.2) / 1.2 * t) * .10); e_schleife("schleif", x, n, -24)
    n = kurz(1.8); m = n + kurz(.4); x = filt(rausch(m, None, None, .4), 260, 1500) + .5 * filt(rausch(m), 1500, 4200); e_schleife("wind", x, n, -27)
    n = kurz(1.5); m = n + kurz(.3); t = np.arange(m) / SR; x = st(sum(np.sin(TAU * np.round(f * 1.5) / 1.5 * t) * a for f, a in ((523, .5), (784, .4), (1046, .3), (1568, .2))) * (1 + .5 * np.sin(TAU * 6 / 1.5 * t))) + filt(rausch(m), 5000, 12000) * .06; e_schleife("koenigsglanz", x, n, -29)

# ---------- Spiel ----------
def spiel():
    stoff = q("foley-fabric-touch", 1.5); tuch = q("foley-fabric-slide", 1.6); holz = q("foley-wood-touch"); glas = q("foley-glass-touch"); huschl = q("swish-soft", 1.3); husch = q("whoosh-fast-soft", 1.5)
    for i in range(3): r = (1, 1.07, .94)[i]; e("sprung%d" % i, mische((gleit(300 * r, 640 * r, .13, "sin", 1.2, .003, .8), 0, .55), (gleit(302 * r, 1280 * r, .10, "sin", 1.8, .003, .8), .01, .12), (tempo(husch, r), 0, .35), (stoff, 0, .3), (tief(.07, 170, 90), 0, .35)), -21.5)
    for i in range(3): r = (1, 1.09, .93)[i]; e("doppel%d" % i, mische((gleit(470 * r, 1050 * r, .16, "sin", 1.1, .003, .8), 0, .5), (tempo(huschl, r), 0, .6), (ping(84 + i, .3), .05, .22), (ping(91 + i, .3), .09, .15), (stoff, 0, .3)), -20)
    e("wand", mische((q("impact-light-firm", 1.4), 0, .6), (gleit(360, 820, .15, "sin", 1.2), .015, .5), (husch, .01, .5)), -19.5); e("dash", mische((q("whoosh-fast-hard", 1.45), 0, .9), (gleit(1300, 240, .26, "saw", 1.8), 0, .22), (tief(.16, 190, 60), 0, .6), (q("zip-out-medium", 1.4), 0, .3)), -16.5, .08); e("segel", mische((tuch, 0, .9), (q("swish-medium", .9), 0, .5), (tief(.12, 150, 80), .05, .3)), -21)
    boden = {"w": lambda r: mische((puff(.09, 240, 1900, 2.4), 0, .8), (tief(.05, 130, 80), 0, .5), (tempo(stoff, r), 0, .35)), "h": lambda r: mische((tempo(glas, .8 * r)[: kurz(.07)], 0, .45), (puff(.035, 900, 5200, 2), 0, .5), (tief(.04, 190, 110), 0, .5)), "m": lambda r: mische((ping(76 * 1 + 3 * (r - 1) * 10, .06, 1.6), 0, .22), (tempo(q("click-latch-soft"), 1.2 * r)[: kurz(.08)], 0, .6), (tief(.04, 210, 120), 0, .4))}
    for b, f in boden.items():
        for i, r in enumerate((1, 1.13, .9)): e("schritt%s%d" % (b, i), f(r), -30 if b != "m" else -31)
        e("land" + b, mische((f(.85), 0, 1), (q("impact-light-soft"), 0, .6), (tief(.12, 130, 62), 0, .9), (puff(.16, 200, 1500, 2.6), .01, .35)), -21.5)
    e("land", mische((q("impact-light-soft"), 0, .7), (tief(.14, 130, 60), 0, 1), (puff(.18, 220, 1600), .01, .5)), -21); e("landhart", mische((q("impact-medium-firm"), 0, .7), (tief(.2, 120, 48), 0, 1), (puff(.3, 180, 1500), .01, .6)), -17, .08)
    e("feder", mische((feder(165, .55), 0, .55), (gleit(280, 1250, .34, "sin", 1.1, .004, .7), .02, .5), (q("move-spring", 1.2), 0, .4), (tief(.1, 160, 80), 0, .5)), -17.5, .06); e("wackelt", mische((q("foley-wood-slide", 1.5)[: kurz(.35)], 0, .8), (tempo(holz, .8), .05, .5), (tempo(holz, 1.1), .16, .5)), -23); e("bricht", mische((q("impact-medium-firm", .95), 0, .6), (brocken(.55, 11, .9), .02, .9)), -19)
    e("schiene", mische((q("mechanical-latch-heavy", 1.3), 0, .5), (ping(79, .5, 1.6), 0, .4), (ping(86, .5, 1.6), .03, .3), (gleit(400, 1500, .3, "saw", 1.4), 0, .14), (husch, 0, .4)), -19, .12); e("ab", mische((huschl, 0, .7), (ping(86, .35), 0, .35), (gleit(420, 900, .15), 0, .45)), -20); e("ende", mische((q("whoosh-medium-hard", 1.4), 0, .7), (lauf("G5 C6 E6 G6", .035, 9), .03, .5), (gleit(380, 1500, .4, "sin", 1.2, .004, .7), 0, .35)), -17, .18)
    e("impuls", mische((q("boom-drop-soft", 1.5), 0, .7), (q("whoosh-fast-hard", 1.1), 0, .5), (supersaw(60, .35, 4200, .003, .3), 0, .28), (supersaw(67, .35, 4200, .003, .3), 0, .24), (supersaw(72, .35, 4600, .003, .3), 0, .22), (lauf("C6 G6 C7", .04, 9), .06, .35)), -13.5, .25, 1.4)
    e("boss", mische((q("cinematic-drum-big"), 0, .9), (griff("D2 D3 A3", 61, .5), 0, .6)), -12, .3, 1.6)
    e("gegner0", mische((q("pop-large-bubble", 1.2), 0, .6), (feder(240, .22, 4, 24), 0, .4), (gleit(900, 330, .2, "sq", 1.2, vib=1, vibhz=30), .03, .2), (tief(.1, 200, 70), 0, .7)), -16); e("gegner1", mische((q("impact-light-hard", 1.1), 0, .8), (q("appear-poof", 1.3), .02, .6), (gleit(1200, 300, .28, "sq", 1.3, vib=1.5, vibhz=26), .03, .2)), -15.5); e("gegner2", mische((q("impact-medium-hard"), 0, .8), (q("appear-poof", 1.05), .02, .6), (gleit(800, 180, .35, "sq", 1.3, vib=1.5, vibhz=22), .03, .2), (brocken(.3, 5, 1), .04, .4)), -15); e("gegnerda", mische((q("appear-poof", 1.4), 0, .7), (blubb(260, .12), .05, .4)), -26)
    e("glas", mische((scherben(.75, 38), 0, .8), (rausch(kurz(.12), 2500, 12000) * huelle(kurz(.12), .001, 1.8)[:, None], 0, .8), (q("foley-glass-touch", .7), 0, .6), (q("impact-light-hard", 1.2), 0, .5)), -15.5, .12); e("luke", mische((q("impact-heavy-firm", .9), 0, .8), (brocken(.9, 20, .55), .03, 1), (tief(.4, 110, 36), 0, .8)), -13.5, .15)
    e("runter", mische((gleit(1250, 330, .24, "sin", .6, .006), 0, .5), (q("swish-medium", 1.2), 0, .5)), -22); e("stampf", mische((q("impact-deep-firm", 1.1), 0, .8), (q("impact-heavy-firm", 1.15), 0, .5), (kick(1.2, 44, .3), 0, .8), (puff(.3, 200, 1800), .01, .5)), -14); e("zusammen", mische((q("cinematic-drum-massive"), 0, .8), (q("boom-hit-strong"), 0, .7), (supersaw(48, .6, 3200, .003, .5), 0, .25), (supersaw(55, .6, 3600, .003, .5), 0, .22), (supersaw(72, .6, 4200, .003, .5), 0, .18), (lauf("C6 G6 C7 G7", .05, 9), .08, .4), (becken(1.4), 0, .3)), -9.5, .3, 1.8)
    e("seil", mische((q("foley-fabric-touch", 1), 0, .9), (ping(83, .4), 0, .35), (gleit(260, 330, .2, "saw", 1.2, vib=.6, vibhz=26), .02, .10), (tief(.08, 160, 90), 0, .4)), -20.5); e("los", mische((q("swish-medium", 1.1), 0, .8), (gleit(420, 1150, .22, "sin", 1.2, .004, .8), 0, .5), (stoff, 0, .4)), -19.5)
    # Funken: Grundton C5, C6 und C7; der Abspieler zieht sie auf die gewünschte Höhe
    for i, m in enumerate((72, 84, 96)): e("funke%d" % i, mische((ping(m, .42, .9), 0, .8), (inst(9, [(0, .3, m, 100)]), 0, .5), (inst(8, [(0, .3, m, 90)]), 0, .4), (gleit(hz(m) * .75, hz(m), .03), 0, .2)), -22 - i * .8, .10, .7)
    e("funkedoppel", mische((ping(84, .3), 0, .8), (ping(91, .4), .05, .8), (q("money-coin-stack", 1.6)[: kurz(.3)], 0, .25)), -20.5, .1); e("koenig", mische((lauf("C5 E5 G5 C6 E6 G6 C7 E7", .035), 0, .8), (inst(61, [(.1, .5, "C4", 100), (.1, .5, "G4", 100), (.1, .5, "C5", 100)]), 0, .5), (sprich([(.1, .6, "", "a", 72, 72, .6)], 1.3, 0, .05, .3), 0, .25), (q("money-coins-pour", 1.3)[: kurz(.8)], .05, .25), (q("shimmer-medium-sparkle"), .1, .4)), -14, .25, 1.4); e("koenigaus", mische((lauf("C6 G5 E5 C5", .06, 11, .5, 80, -4), 0, .7), (q("shimmer-short-soft", .8), 0, .3)), -24, .2)
    for i, l in enumerate(("C5 E5 G5 C6 E6", "E5 G5 C6 E6 G6", "G5 C6 E6 G6 C7 E7 G7")): e("kern%d" % (i + 1), mische((q("mechanical-latch-heavy", 1.1), 0, .5), (scherben(.3, 10), 0, .3), (lauf(l, .055, 8), .06, .7), (lauf(l, .055, 46), .06, .5), (stimme("G", [(0, .10, "j", "u", 0, 3, 1), (.12, .34, "h", "u" if i < 2 else "i", 9, 8 + 2 * i, 1)]), .12, .35), (q("shimmer-medium-bright"), .1, .4)) if i < 2 else mische((q("mechanical-latch-heavy", 1.1), 0, .5), (lauf(l, .055, 8), .06, .7), (lauf(l, .055, 46), .06, .5), (blaeser("G4+C5+E5:.12 G4+C5+E5:.12 C5+E5+G5:.5"), .3, .5), (stimme("G", [(0, .10, "j", "u", 0, 3, 1), (.12, .5, "h", "u", 11, 12, 1)]), .12, .35), (q("shimmer-long-sparkle"), .1, .4)), -14.5, .28, 1.5)
    e("orb", mische((ping(79, .4), 0, .7), (ping(86, .5), .06, .7), (q("shimmer-short-bright", 1.2), 0, .4), (blubb(400, .1), 0, .3)), -19.5, .2); e("schalter", mische((q("mechanical-switch-heavy"), 0, .8), (ping(76, .4), .08, .5), (ping(81, .5), .16, .5)), -19, .15); e("oeffnen", mische((q("foley-glass-slide", .5)[: kurz(.9)], 0, .6), (q("bass-rumble-short", 1.4)[: kurz(.8)], 0, .5), (q("mechanical-latch-heavy", .7), .55, .6)), -20, .2)
    e("check", mische((q("whoosh-fast-soft", .8), 0, .6), (lauf("C5 G5 C6 E6", .07, 12), .08, .7), (lauf("C6 G6", .14, 8), .15, .5), (inst(48, [(.1, .8, "C4", 80), (.1, .8, "G4", 80), (.1, .8, "E5", 80)]), 0, .35), (knistern(.6, 18), .05, .15)), -17, .3, 1.5); e("speichern", mische((ping(84, .5), 0, .5), (ping(79, .5), .09, .5)), -26, .25)
    e("ziel", mische((q("shimmer-short-soft"), 0, .6), (lauf("G5 C6 E6", .06, 9), 0, .6)), -19, .2); e("sieg", mische((blaeser("G4+C5+E5:.12 G4+C5+E5:.12 G4+C5+E5:.12 C5+E5+G5:.9"), 0, .8), (inst(47, [(0, .1, "G2", 110), (.12, .1, "G2", 100), (.24, .1, "G2", 110), (.36, .8, "C3", 124)]), 0, .6), (becken(1.6), .36, .4), (lauf("C6 E6 G6 C7 E7 G7 C8", .05, 9), .4, .4), (sprich([(.36, .8, "h", "e", 76, 76, .7)], 1.35, 0, .05, .3), 0, .3)), -10.5, .3, 1.8)
    e("tod", mische((q("pop-large-out", .9), 0, .7), (inst(12, [(0.02, .12, "E5", 104), (.13, .12, "C5", 100), (.25, .3, "G#4", 104)]), 0, .7), (q("appear-poof", 1.1), .02, .5), (gleit(700, 170, .35, "sin", 1.1, vib=.8, vibhz=13), .02, .25)), -16, .12); e("blase", mische((blubb(190, .16, 2.6), 0, .8), (blubb(270, .12, 2.4), .12, .6), (blubb(390, .10, 2.2), .21, .5), (q("pop-medium-bubble", .7), 0, .5)), -20, .15); e("befreit", mische((q("pop-medium-bubble", 1.15), 0, .9), (lauf("E6 G6 C7", .04, 9), .02, .5), (husch, 0, .4)), -17.5, .15); e("zurueck", mische((q("reverse-whoosh-short-soft", 1.4), 0, .7), (ping(79, .4), .28, .5), (ping(84, .5), .36, .5)), -19.5, .2)
    e("hopp", mische((q("move-bounce", 1.2)[: kurz(.28)], 0, .6), (feder(220, .3, 4, 22), 0, .35), (gleit(420, 1500, .3, "sin", 1.1, .004, .7), .02, .5), (klatsch(), 0, .35)), -16, .08); e("wegab", mische((lauf("G5 E5 C5", .08, 12), 0, .8), (q("pop-small-out"), 0, .3)), -20, .2)
    e("takt2", mische((inst(12, [(0, .2, "C6", 118)]), 0, .5), (klatsch(), 0, .7), (rausch(kurz(.05), 5000, 14000) * huelle(kurz(.05), .001, 2)[:, None], 0, .4), (ping(96, .3), 0, .3)), -19, .12); e("takt1", mische((klatsch(), 0, .6), (inst(12, [(0, .15, "G5", 96)]), 0, .4)), -22, .08); e("takt0", mische((holz, 0, .8)), -25); e("daneben", mische((tief(.14, 130, 70), 0, .8), (q("notification-failure-thud", 1.2)[: kurz(.25)], 0, .5)), -23)
    e("entwischt", mische((q("zip-out-hard"), .1, .7), (stimme("G", [(i * .11, .08, "h", "i", 3 - i, 2 - i, 1) for i in range(6)]), .1, .5), (inst(58, [(.8, .3, "G3", 100), (1.15, .3, "F#3", 100), (1.5, .8, "F3", 104)]), 0, .6)), -15, .2); e("truheauf", mische((q("props-box-open"), 0, .6), (q("money-coins-pour"), .15, .6), (blaeser("G4+B4+D5:.12 G4+B4+D5:.12 B4+D5+G5:.12 D5+G5+B5:.7"), .2, .7), (lauf("G5 B5 D6 G6 B6 D7 G7", .05, 9), .3, .4)), -11, .25, 1.4); e("tick", mische((q("foley-wood-touch", 1.7), 0, 1)), -26); e("tack", mische((q("foley-wood-touch", 1.35), 0, 1), (ping(88, .12), 0, .25)), -23); n = kurz(.7); e("puls", mische((kick(.3, 42, .3, 80), 0, 1), (kick(.3, 40, .3, 74), .2, .7)), -20)

# ---------- Filme, Gesten, Menü ----------
def rest():
    e("titel", mische((q("cinematic-slam-big"), 0, .5), (q("shimmer-medium-bright"), .05, .5), (griff("C4 G4 C5 E5", 61, .7), 0, .7), (becken(1.6), 0, .3)), -12, .3, 1.8); e("karte", mische((q("whoosh-fast-medium", 1.1), 0, .6), (q("impact-medium-soft", 1.1), .16, .8), (klatsch(), .16, .25)), -17, .1); e("grollen", mische((q("bass-rumble-medium"), 0, .8), (q("cinematic-thunder-big", .6)[: kurz(1.8)], 0, .4)), -16, .3, 2.2, 3000)
    e("fang", mische((q("zip-in-medium", 1.2), 0, .7), (stimme("G", [(0, .28, "", "i", 7, -4, 1)]), .02, .6), (blubb(500, .08, .5), .2, .5)), -18, .12); e("kaefig", mische((q("impact-heavy-hard"), 0, .8), (q("cinematic-metal-big", 1.2)[: kurz(1.4)], 0, .5), (q("mechanical-lock-heavy", .8), .25, .6)), -11.5, .3, 1.6); e("wusch", mische((q("whoosh-medium-medium", 1.2), 0, 1)), -18); e("tunnel", mische((q("whoosh-slow-hard", .7), 0, .7), (q("riser-2s-strong"), .3, .4)), -16, .2)
    e("blitz", mische((zerre(rausch(kurz(.3), 500, 9000) * huelle(kurz(.3), .001, 1.4)[:, None], 3), 0, .8), (knistern(.5, 70), 0, .6), (st(welle(120, kurz(.35), 5000, "sq", .2, 40) * huelle(kurz(.35), .001, 1.4)), 0, .3)), -14, .2); n = kurz(1.4); t = np.arange(n) / SR; f = 92 * (1.12 - .24 / (1 + np.exp(-(t - .65) * 9))); e("taxi", mische((st(zerre(welle(f, n, 1100, "saw", .3, 40), 1.6) * np.exp(-((t - .65) / .32) ** 2)), 0, .7), (rausch(n, 300, 3000) * np.exp(-((t - .65) / .28) ** 2)[:, None], 0, .5)), -18, .15); n = kurz(.38); h = np.clip(np.minimum(np.arange(n) / 300, (n - np.arange(n)) / 1500), 0, 1); e("hupe", mische((st(zerre(welle(415, n, 3200, "saw", .2, 24) + welle(523, n, 3200, "saw", .2, 24), 1.8) * h), 0, 1)), -17, .15)
    e("wumm", mische((q("boom-hit-strong"), 0, 1), (tief(.5, 100, 34), 0, .6)), -10.5, .2, 1.4); e("donner", mische((q("cinematic-thunder-big"), 0, 1), (knistern(.2, 40), 0, .5)), -11, .2, 2); e("tor", mische((q("reverse-whoosh-medium-strong", 1.2), 0, .6), (q("shimmer-long-soft"), .3, .5), (inst(48, [(.3, 1.2, h, 84) for h in ("C4", "G4", "D5", "G5")]), 0, .5)), -16, .35, 2); e("startruf", mische((blaeser("G4+C5+E5:.10 C5+E5+G5:.45"), 0, .8), (becken(.9), .1, .3), (klatsch(), .1, .5), (kick(1, 50), .1, .6)), -13, .2)
    e("rakete", mische((gleit(500, 2600, .55, "sin", .5, .02, .8, .3, 24), 0, .3), (rausch(kurz(.55), 1500, 6000) * np.linspace(.1, .6, kurz(.55))[:, None], 0, .35), (q("celebration-fireworks", 1.1)[: kurz(1.6)], .5, .9), (scherben(.7, 20, 2500, 9000), .58, .3)), -14.5, .2); n = kurz(.42); t = np.arange(n) / n; f = 700 + 1500 * np.abs(np.sin(np.pi * 2.5 * t)); z = rausch(n)[:, 0]; ph = np.cumsum(f) / SR * TAU; e("kratz", st((np.sin(ph) * .5 + filt(st(z), 700, 4500)[:, 0]) * np.abs(np.sin(np.pi * 2.5 * t)) ** .6 * np.clip((1 - t) * 8, 0, 1)), -15, .05)
    e("herz", mische((lauf("C5 E5 G5 B5 D6 G6", .07, 46), 0, .7), (lauf("G5 D6 G6", .14, 8), .1, .5), (sprich([(.1, .9, "", "o>a", 67, 67, .6), ], 1.3, 0, .06, .3), 0, .3), (inst(48, [(.1, 1.1, h, 80) for h in ("C4", "G4", "E5", "B5")]), 0, .5)), -15.5, .4, 1.8); e("truhe", mische((q("props-box-open", 1.2), 0, .5), *[(tempo(q("foley-wood-touch"), 1.3 + .1 * (i % 2)), .12 + i * .09, .5) for i in range(8)], (stimme("G", [(i * .10, .07, "h", "i", 4 - i % 2, 3, 1) for i in range(4)]), .2, .5), (q("money-coin-stack", 1.2), .1, .35)), -16.5, .15)
    e("klatsch", mische((q("click-clap-firm"), 0, .9), (klatsch(), 0, .5), (ping(88, .3), .01, .25)), -15.5, .12); e("faust", mische((q("impact-medium-firm", 1.4), 0, .8), (q("boom-drop-soft", 1.8)[: kurz(.5)], .02, .5), (ping(76, .4), .02, .3)), -15.5, .12); e("umarmen", mische((q("foley-fabric-slide"), 0, .7), (lauf("C5 G5 E6", .09, 46), .08, .6), (stimme("G", [(0, .3, "", "o", -5, -7, 1)]), .1, .25)), -19, .25); e("ruecken", mische((q("impact-light-firm", 1.2), 0, .7), (q("impact-light-firm", 1.35), .13, .6), (q("foley-fabric-touch"), 0, .6)), -18); e("schnick", mische((q("click-snap-firm"), 0, 1)), -18, .1); e("tanzschritt", mische((klatsch(), 0, .6), (rassel(.08), .06, .4)), -22)
    e("klick", mische((q("click-tap-medium"), 0, .6), (blubb(620, .05, 1.5), 0, .5)), -24); e("wahl", mische((blubb(880, .045, 1.35), 0, .7), (q("click-hover-medium"), 0, .4)), -27); e("auf", mische((q("swish-soft", 1.1), 0, .7), (lauf("G5 C6", .05, 12), .02, .5)), -23, .1); e("zu", mische((q("swish-soft", .95), 0, .7), (lauf("C6 G5", .05, 12), .02, .5)), -24, .1); e("kauf", mische((q("money-register"), 0, .6), (lauf("G5 C6 E6 G6", .05, 9), .12, .5), (q("money-coin-stack", 1.1), .02, .5)), -16.5, .15)
    for i, l in enumerate(("C6 E6", "E6 G6", "G6 C7 E7")): e("stern%d" % i, mische((lauf(l, .07, 9), .02, .8), (lauf(l, .07, 8), .02, .6), (q("shimmer-short-sparkle"), 0, .4), (q("impact-light-soft", 1.2), 0, .4), *([(blaeser("C5+E5+G5:.45"), .14, .5)] if i == 2 else [])), -16 + i * .5, .25, 1.4)
    e("erfolg", mische((blaeser("C5:.09 E5:.09 G5:.09 C5+E5+G5+C6:.6"), 0, .6), (q("notification-success-flourish"), 0, .5), (becken(1), .27, .2)), -13.5, .25, 1.4); e("aufstieg", mische((blaeser("G4+C5:.14 G4+C5:.14 A4+D5:.14 C5+E5+G5:.9"), 0, .8), (q("cinematic-drum-big"), .42, .6), (lauf("C6 E6 G6 C7 E7 G7", .06, 9), .45, .4), (becken(1.6), .42, .3)), -11.5, .3, 1.7); e("fehler", mische((q("notification-error-soft"), 0, .7), (gleit(330, 220, .22, "sq", 1.2), 0, .15)), -21); e("beitritt", mische((q("pop-medium-in"), 0, .6), (lauf("C5 G5 C6", .07, 12), .03, .8), (lauf("C6 G6", .1, 9), .1, .4)), -17.5, .2)
    e("countdown", mische((q("foley-wood-touch", 1.3), 0, .6), (inst(12, [(0, .25, "G5", 112)]), 0, .8)), -18, .1); e("zaehl", mische((ping(91, .08), 0, .6), (q("click-tap-soft", 1.5), 0, .4)), -29); e("rekord", mische((blaeser("C5+E5:.10 C5+E5:.10 F5+A5:.10 G5+C6:.7"), 0, .8), (lauf("C6 E6 G6 C7 E7", .05, 9), .25, .5), (q("celebration-popper"), .3, .5)), -12.5, .25, 1.4); e("tipp", mische((ping(83, .4), 0, .7), (ping(90, .4), .08, .5)), -23, .2); e("geist", mische((q("reverse-whoosh-short-soft", 1.6), 0, .5), (ping(74, .6), .1, .4)), -25, .35); e("jubel", mische((q("celebration-applause-small"), 0, .5), *[(tempo(E2, 1), .05 * i, .3) for i, E2 in enumerate([st(E["juhu%d" % j]) for j in range(4)])]), -15, .2)
def alles():
    stimmen(); gebruell(); schleifen(); spiel(); rest(); return E, SCHLEIFE

# ---------- Umgebung: je Gebiet eine Schleife in Stereo ----------
UM = 14.0
def kreis(n): return np.zeros((n, 2))
def dazu(y, x, t, v=1.0, p=0.0):
    """legt x in die Schleife; der Überhang läuft in den Anfang"""
    x = pan(st(x).mean(1), p) if p else st(x); i = (int(t * SR) + np.arange(len(x))) % len(y); np.add.at(y, i, x * v); return y
def rauschkreis(n, von, bis, stereo=0.6):
    """Rauschen ohne Naht: im Spektrum gebaut"""
    f = np.fft.rfftfreq(n, 1 / SR); y = []
    for _ in range(3): y.append(np.fft.irfft(np.exp(1j * K.rng.uniform(0, TAU, len(f))) / np.sqrt(1 + (von / np.maximum(f, 1)) ** 6) / np.sqrt(1 + (f / bis) ** 6), n))
    y = np.stack([y[0] * (1 - stereo) + y[1] * stereo, y[0] * (1 - stereo) + y[2] * stereo], 1); return y / np.sqrt((y ** 2).mean())
def moewe(h): return sprich([(i * .34, .28, "", "i>a", h + (4 if i else 6), h - 3, 1 - .15 * i) for i in range(3)], 1.5, .25, .12)
def zwitscher(m, form): return mische(*[(gleit(hz(m + a), hz(m + b), d, "sin", .8, .006), t, v) for t, a, b, d, v in form])
def umwelt(nr):
    n = kurz(UM); y = kreis(n); t = np.arange(n) / SR; g = np.random.default_rng(40 + nr); w = lambda k, ph=0.0, s=1.0: (0.5 + 0.5 * np.sin(TAU * k * t / UM + ph)) ** s
    if nr == 1:
        for k, (ph, p) in enumerate(((0.0, -.4), (2.1, .4))): z = w(2, ph, 3); y += rauschkreis(n, 220, 1500) * (z * .5)[:, None] * [[1 - p, 1 + p]] + rauschkreis(n, 1500, 7000) * (np.roll(z, kurz(.5)) ** 1.6 * .28)[:, None] * [[1 + p, 1 - p]]
        for a, h, p, v in ((2.2, 80, -.6, .30), (6.9, 83, .7, .22), (11.0, 79, .2, .16)): dazu(y, hall(moewe(h), 1.8, .6, 5000), a, v * 2.4, p)
        y += rauschkreis(n, 2500, 8000) * (.05 * w(3, 1))[:, None]
    if nr == 2:
        y += rauschkreis(n, 50, 260) * .8 + st(np.sin(TAU * 100 * t) * .05 * (1 + .3 * w(5)) + np.sin(TAU * 200 * t) * .03)
        for a, p, v in ((1.0, 1, .5), (5.4, -1, .6), (9.2, 1, .4)): m = kurz(3.2); u = np.linspace(-1, 1, m); z = rausch(m, 200, 1800)[:, 0] * np.exp(-(u / .33) ** 2); dazu(y, np.stack([z * (1 + p * u) / 2, z * (1 - p * u) / 2], 1), a, v * 3.2)
        dazu(y, hall(filt(st(E["hupe"]), 200, 1500), 2.2, .9, 2500), 3.8, .5, .6); dazu(y, hall(filt(st(E["hupe"]), 200, 1200), 2.2, .9, 2500), 12.1, .3, -.7)
        for i in range(9): dazu(y, ping(g.choice([81, 84, 88, 91]), .12), g.uniform(0, UM), .10, g.uniform(-.8, .8))
        dazu(y, hall(knistern(.5, 26), 1, .4), 7.4, .35, -.5)
    if nr == 3:
        y += rauschkreis(n, 60, 420) * (.35 + .2 * w(1))[:, None]; tr = q("props-drip")
        for i in range(17): dazu(y, hall(tempo(tr, g.uniform(.7, 1.7)), 2.4, .9, 6000), g.uniform(0, UM), g.uniform(.4, 1.3), g.uniform(-.8, .8))
        for i, h in enumerate((74, 81, 77, 86, 79, 89)): dazu(y, hall(ping(h, 1.4, .7), 2.8, 1.0), 1 + i * 2.2, .26, (-1) ** i * .6)
        dazu(y, hall(brocken(.8, 7, .7), 2.4, .8, 3000), 8.8, .6, .5)
    if nr == 4:
        z = w(2, .4, 2) * .8 + .35 * w(5, 1.7); y += rauschkreis(n, 180, 900) * (z * .7)[:, None] + rauschkreis(n, 900, 3400) * (np.roll(z, 9000) ** 2 * .30)[:, None]; f = 520 + 160 * w(2, .2) + 60 * w(7); pf = np.sin(np.cumsum(f) / SR * TAU); y += st(pf * z ** 3 * .05)
        for a, m, p in ((1.4, 88, -.5), (4.6, 92, .6), (8.8, 86, .1), (12.0, 90, -.7)): dazu(y, hall(zwitscher(m, [(i * .11, 2, -3 + i % 2 * 3, .08, 1) for i in range(5)]), 1.4, .5), a, .30, p)
    if nr == 5:
        y += rauschkreis(n, 45, 200) * (.8 + .4 * w(1))[:, None] + rauschkreis(n, 300, 900) * (.18 * w(3, 1, 2))[:, None]
        for i in range(130): m = int(g.uniform(30, 260)); dazu(y, rausch(m, 900, 7000)[:, 0] * np.linspace(1, 0, m) ** 2, g.uniform(0, UM), g.uniform(.15, .9) ** 2, g.uniform(-.9, .9))
        for i in range(14): dazu(y, hall(tempo(q("foley-wood-touch"), (1.6, 1.3)[i % 2]), 1.6, .6, 3500), i, .5, -.4)
        dazu(y, hall(sprich([(0, 1.6, "", "o", 45, 43, .7)], .8, .3, 1.2), 2.8, 1.2, 2500), 5.2, .5, .6)
    if nr == 6:
        y += rauschkreis(n, 200, 1100) * (.22 + .22 * w(2))[:, None] + rauschkreis(n, 1800, 5200) * (.10 + .08 * w(5))[:, None]
        for i in range(15): m = g.choice([85, 88, 90, 93, 97]); dazu(y, hall(zwitscher(m, [(j * g.uniform(.09, .15), g.uniform(-2, 4), g.uniform(-4, 3), g.uniform(.05, .11), 1) for j in range(g.integers(2, 6))]), 1.2, .35), g.uniform(0, UM), g.uniform(.12, .4), g.uniform(-.9, .9))
        dazu(y, hall(sprich([(0, .22, "", "i", 72, 74, .8), (.26, .16, "", "e", 74, 74, .7), (.46, .9, "", "i>u", 77, 68, 1)], 1.5, .3, .1), 2, .8, 4000), 9.6, .30, .7)
    y = filt(np.vstack([y, y, y]), 35)[n: 2 * n]; y = y * 10 ** ((-24 - 10 * np.log10((K.kgewicht(y) ** 2).mean() * 2)) / 20); s = np.abs(y).max(); return y * min(1, .8 / s)
