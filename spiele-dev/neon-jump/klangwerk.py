"""Neon Jump, Kampagne: Klangwerkstatt. Eigene Synthesizer, Schlagzeug, Singstimmen, Raum und Mischpult.
Wird von ton-bauen.py benutzt. Braucht numpy, ffmpeg, fluidsynth."""
import os, struct, subprocess, tempfile, zlib
import numpy as np
SR = 44100; TAU = 2 * np.pi; TMP = tempfile.mkdtemp(); SFX = SF2 = None
rng = np.random.default_rng(11)

# ---------- Noten ----------
N = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
def hoehe(s):
    p = N[s[0]]; i = 1
    while s[i] in "#b": p += 1 if s[i] == "#" else -1; i += 1
    return p + 12 * (int(s[i:]) + 1)
def akkord(s):
    """'Am' -> [9, 0, 4]"""
    moll = s.endswith("m"); r = hoehe((s[:-1] if moll else s) + "0") % 12
    return [r, (r + (3 if moll else 4)) % 12, (r + 7) % 12]
def hz(m): return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)

# ---------- Werkzeug ----------
def lies(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).astype(np.float64)
def st(x): return x if x.ndim == 2 else np.repeat(x[:, None], 2, 1)
def filt(x, von=None, bis=None, steil=3):
    n = len(x); m = np.ones(n // 2 + 1); f = np.fft.rfftfreq(n, 1 / SR)
    if von: m = m / np.sqrt(1 + (von / np.maximum(f, 1e-3)) ** (2 * steil))
    if bis: m = m / np.sqrt(1 + (f / bis) ** (2 * steil))
    return np.fft.irfft(np.fft.rfft(x, axis=0) * (m[:, None] if x.ndim == 2 else m), n, axis=0)
def eq(x, punkte):
    """Kurve aus (Hz, dB)-Punkten"""
    n = len(x); f = np.fft.rfftfreq(n, 1 / SR); p = sorted(punkte); m = 10 ** (np.interp(np.log2(np.maximum(f, 10)), [np.log2(a) for a, _ in p], [b for _, b in p]) / 20)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * (m[:, None] if x.ndim == 2 else m), n, axis=0)
def norm(x, s=0.9): return x * (s / max(1e-9, np.abs(x).max()))
def tempo(x, r):
    n = int(len(x) / r); p = np.arange(n) * r; i = np.arange(len(x)); return np.stack([np.interp(p, i, x[:, c]) for c in (0, 1)], 1)
def adsr(n, a=0.005, d=0.1, s=0.7, r=0.08):
    """n = gehaltene Länge; der Ausklang kommt dazu"""
    A, D, Rl = max(1, int(a * SR)), max(1, int(d * SR)), max(1, int(r * SR)); t = np.arange(n); h = np.where(t < A, t / A, s + (1 - s) * np.exp(-(t - A) / D * 3))
    return np.concatenate([h, h[-1] * np.exp(-np.arange(Rl) / Rl * 5) * np.linspace(1, 0, Rl)])
def rausch(n, von=None, bis=None, stereo=0.0):
    a = rng.normal(size=(n, 1)); x = a * (1 - stereo) + rng.normal(size=(n, 2)) * stereo if stereo else np.repeat(a, 2, 1)
    if von or bis: x = filt(x, von, bis)
    return x / (np.abs(x).max() + 1e-9)
def pan(x, p):
    x = st(x); w = (p + 1) * np.pi / 4; return x * np.array([[np.cos(w), np.sin(w)]]) * 1.414
def raum(d, hell=7000, vor=0.016, saat=5):
    """Hallfahne: hohe Töne verklingen schneller, dazu frühe Rückwürfe"""
    g = np.random.default_rng(saat); n = int(d * 1.25 * SR); t = np.arange(n) / SR; ir = np.zeros((n, 2))
    for lo, hi, f, v in ((70, 260, 1.1, .8), (260, 700, 1.0, 1), (700, 1900, .92, .95), (1900, 4500, .68, .7), (4500, 11000, .42, .42)):
        if lo < hell: ir += filt(g.normal(size=(n, 2)), lo, min(hi, hell)) * np.exp(-6.9 * t / (d * f))[:, None] * v
    for _ in range(9):
        i = int(g.uniform(0.006, 0.055) * SR); ir[i] += g.uniform(-1, 1, 2) * 9 * np.exp(-i / SR * 24)
    v = int(vor * SR); ir = np.vstack([np.zeros((v, 2)), ir]); return ir / np.sqrt((ir ** 2).sum(0))
def falte(x, ir, kreis=False):
    n = len(x); m = n if kreis else n + len(ir); k = np.fft.rfft(ir if not kreis or len(ir) <= n else ir[:n], m, axis=0); return np.fft.irfft(np.fft.rfft(x, m, axis=0) * k, m, axis=0)
_ir = {}
def hall(x, d=1.4, v=0.25, hell=6000):
    k = (d, hell); _ir.setdefault(k, raum(d, hell)); x = st(x); y = falte(x, _ir[k]); y *= v * np.sqrt((x ** 2).sum() / max(1e-12, (y ** 2).sum())) * 1.6; y[: len(x)] += x; return y
def lege(ziel, x, t, v=1.0):
    x = st(x); a = max(0, int(round(t * SR))); e = a + len(x)
    if e > len(ziel): ziel = np.vstack([ziel, np.zeros((e - len(ziel), 2))])
    ziel[a:e] += x * v; return ziel
def mische(*t):
    y = np.zeros((10, 2))
    for x, a, v in t: y = lege(y, x, a, v)
    return y
def zerre(x, k=2.0): return np.tanh(x * k) / np.tanh(k)
_q = {}
def q(name, r=1.0):
    """aufgenommenes Geräusch aus @fastmotion/sfx (CC0)"""
    if name not in _q:
        for w, _, fs in os.walk(SFX):
            if name + ".flac" in fs: x = lies(os.path.join(w, name + ".flac")); break
        else: raise SystemExit("fehlt: " + name)
        l = np.nonzero(np.abs(x).max(1) > np.abs(x).max() * 0.004)[0]; _q[name] = norm(x[l[0]: l[-1] + 1])
    return tempo(_q[name], r) if r != 1 else _q[name].copy()

# ---------- Aufgenommene Instrumente (FluidR3) ----------
def vlq(n):
    b = [n & 127]
    while n > 127: n >>= 7; b.insert(0, n & 127 | 128)
    return bytes(b)
def gm(prog, noten, bpm, laenge, wackel=0.006, streu=5, wheel=None):
    """noten: (Beginn, Dauer, Tonhöhe, Stärke) in Schlägen; prog 'schlag' = Schlagzeug. Trocken, ohne Hall."""
    k = 9 if prog == "schlag" else 0; ev = [(0, 0, bytes([0xB0 | k, 7, 110])), (0, 0, bytes([0xB0 | k, 91, 0]))]
    if k == 0: ev.append((0, 0, bytes([0xC0, prog])))
    for a, d, h, s in noten:
        t = max(0, int((a + (rng.normal(0, wackel) if wackel else 0)) * 480)) + 1; v = int(np.clip(s + rng.normal(0, streu), 6, 127)); ev += [(t, 2, bytes([0x90 | k, int(h), v])), (t + max(12, int(d * 480)), 1, bytes([0x80 | k, int(h), 0]))]
    ev.sort(key=lambda e: (e[0], e[1])); tr = b"\0\xff\x51\x03" + struct.pack(">I", int(6e7 / bpm))[1:]; z = 0
    for t, _, b in ev: tr += vlq(t - z) + b; z = t
    tr += vlq(max(0, int(laenge * 480) - z)) + b"\xff\x2f\0"; f = os.path.join(TMP, "m%d.mid" % rng.integers(1 << 40)); w = f + ".wav"
    open(f, "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, 480) + b"MTrk" + struct.pack(">I", len(tr)) + tr)
    subprocess.run(["fluidsynth", "-niq", "-g", "0.6", "-r", str(SR), "-o", "synth.chorus.active=0", "-o", "synth.reverb.active=0", "-o", "synth.dynamic-sample-loading=1", "-F", w, SF2, f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); x = lies(w); os.unlink(f); os.unlink(w); return x
def inst(prog, toene, laenge=None):
    """toene: (Beginn, Dauer, Ton[, Stärke]) in Sekunden"""
    no = [(a[0], a[1], a[2] if isinstance(a[2], (int, np.integer)) else hoehe(a[2]), a[3] if len(a) > 3 else 100) for a in toene]; x = gm(prog, no, 60, laenge or max(a[0] + a[1] for a in no) + 1.5, 0, 0)
    l = np.nonzero(np.abs(x).max(1) > np.abs(x).max() * 0.002)[0]; return norm(x[: l[-1] + 1])
def lauf(l, s=0.06, p=46, d=1.2, v=88, plus=3): return inst(p, [(i * s, d, h, min(126, v + plus * i)) for i, h in enumerate(l.split())])

# ---------- Synthesizer ----------
def teiltoene(ph, K, amp):
    """Summe amp(k)*sin(k*ph) ohne Spiegelfrequenzen"""
    c = 2 * np.cos(ph); s1 = np.sin(ph); s0 = np.zeros_like(s1); y = amp(1) * s1
    for k in range(2, K + 1): s0, s1 = s1, c * s1 - s0; y += amp(k) * s1
    return y
def welle(f, n, fc, art="saw", reso=0.0, K=48, phase0=None):
    """Sägezahn oder Rechteck durch ein bewegliches Tiefpassfilter; f und fc Zahl oder Verlauf"""
    f = np.broadcast_to(np.asarray(f, float), (n,)); fc = np.asarray(fc, float); ph = TAU * np.cumsum(f) / SR + (rng.uniform(0, TAU) if phase0 is None else phase0); K = max(1, int(min(K, 15500 / f.max(), 3.2 * np.max(fc) / f.min() + 1)))
    def amp(k):
        if art == "sq" and k % 2 == 0: return 0.0
        x = k * f / fc; x2 = x * x; a = 1 / (1 + x2 * x2) / k
        if reso: a = a * (1 + reso * np.exp(-np.log(np.maximum(x, 1e-6)) ** 2 / 0.05))
        return a
    return teiltoene(ph, K, amp)
def supersaw(m, d, fc=3200, an=0.02, ab=0.25, stimmen=7, weite=0.13, breit=0.85, halt=0.85, fil=None, art="saw"):
    n = int(d * SR); e = adsr(n, an, 0.3, halt, ab); L = len(e); y = np.zeros((L, 2)); t = np.arange(L) / SR; F = fc if fil is None else fil(t) * fc
    for i in range(stimmen):
        u = 0 if stimmen == 1 else (i / (stimmen - 1) * 2 - 1); w = welle(hz(m + weite * u + rng.normal(0, 0.008)), L, F, art); y += pan(w * (1 - 0.35 * abs(u)), breit * (u if i % 2 else -u))
    return y * e[:, None] / np.sqrt(stimmen)
def zupf(m, d=0.35, fc=4200, tief=350, schnell=0.09, reso=0.5, art="saw", breit=0.25):
    n = int(d * SR); t = np.arange(n) / SR; F = tief + (fc - tief) * np.exp(-t / schnell); e = np.minimum(1, t / 0.002) * np.exp(-t / (d * 0.34)) * np.clip((d - t) / 0.02, 0, 1)
    a = welle(hz(m - 0.05), n, F, art, reso); b = welle(hz(m + 0.05), n, F, art, reso); return (pan(a, -breit) + pan(b, breit)) * e[:, None] * 0.6
def bass_syn(m, d, fc=900, tief=140, schnell=0.12, reso=0.6, dreck=1.6, sub=0.8, art="saw"):
    n = int(d * SR); e = adsr(n, 0.004, 0.16, 0.72, 0.03); L = len(e); t = np.arange(L) / SR; F = tief + (fc - tief) * np.exp(-t / schnell); f = hz(m)
    y = welle(f * 1.003, L, F, art, reso, phase0=0) + 0.7 * welle(f * 0.997, L, F, art, reso, phase0=1.1); y = zerre(y * e * 0.8, dreck) + sub * np.sin(TAU * f * t) * e * 0.8; return st(y * 0.5)
def linie(noten, sek, n, stimme, glide=0.045, vib=0.22, vibhz=5.4, an=0.012, ab=0.07, kreis=True):
    """einstimmige Melodie mit Schleifern. noten: (Beginn, Dauer, Ton, Stärke) in Schlägen; stimme(f, huelle, t) -> mono/stereo"""
    f = np.zeros(n); e = np.zeros(n); alt = None; ende = -9; noten = sorted(noten)
    for a, d, m, v in noten:
        i = int(a * sek * SR); k = int(d * sek * SR); r = int(ab * SR); L = min(k + r, n - i)
        if L <= 0: continue
        t = np.arange(L) / SR; kurz = d * sek; z = m + (alt - m) * np.exp(-t / glide * 2.2) if alt is not None and a - ende < 0.12 and abs(alt - m) < 13 else m - 0.55 * np.exp(-t / 0.03)
        w = np.clip((t - 0.16) / 0.22, 0, 1) if kurz > 0.3 else 0; z = z + vib * w * np.sin(TAU * vibhz * t + 0.4); g = np.minimum(1, t / an) * (0.72 + 0.28 * np.exp(-t / 0.18)) * np.clip((kurz + ab - t) / ab, 0, 1) * (v / 100) ** 1.3
        s = slice(i, i + L); o = g > e[s] * 0.6; f[s] = np.where((f[s] == 0) | (t < kurz + ab), hz(z), f[s]); e[s] = np.maximum(e[s] * (1 - np.minimum(1, t / 0.01)), g); alt = m; ende = a + d
    leer = f == 0
    if leer.all(): return np.zeros((n, 2))
    i = np.arange(n); f[leer] = np.interp(i[leer], i[~leer], f[~leer]); return st(stimme(f, e, np.arange(n) / SR))
def leadsaege(f, e, t):
    F = 1500 + 3800 * e; n = len(f); a = welle(f * 1.0035, n, F, "saw", 0.25, 34); b = welle(f * 0.9965, n, F, "saw", 0.25, 34); c = welle(f * 0.5, n, F * 0.6, "sq", 0, 20); return (pan(a, -0.45) + pan(b, 0.45) + st(c) * 0.5) * e[:, None] * 0.5
def pfeife(f, e, t):
    """Pfeifen: fast reiner Ton mit Atem"""
    n = len(f); ph = TAU * np.cumsum(f) / SR; h = np.fft.rfft(rng.normal(size=n)); fr = np.fft.rfftfreq(n, 1 / SR); luft = np.fft.irfft(h * np.exp(-((fr - 1500) / 900) ** 2), n); luft /= np.abs(luft).max() + 1e-9
    return st((np.sin(ph) + 0.09 * np.sin(2 * ph) + 0.03 * np.sin(3 * ph)) * e * 0.8 + luft * e * 0.10 * (1 + 0.5 * np.sin(ph)))
def rechteck(f, e, t):
    n = len(f); F = 1200 + 3200 * e; return st((welle(f, n, F, "sq", 0.2, 30) + 0.5 * welle(f * 1.004, n, F, "sq", 0.2, 30)) * e * 0.5)
def kazoo(f, e, t):
    n = len(f); F = 5200; y = welle(f * (1 + 0.004 * np.sin(TAU * 27 * t)), n, F, "saw", 0, 30); return st(eq(zerre(y * e, 2.6), [(100, -18), (400, -6), (750, 4), (1100, 0), (1900, 3), (2900, 5), (5000, -6), (9000, -24)]) * 0.6)

# ---------- Stimmen: Quelle und Formanten ----------
VOKAL = {"a": (800, 1250, 2700, 3700), "e": (460, 1950, 2700, 3650), "i": (310, 2300, 3050, 3750), "o": (480, 900, 2600, 3500), "u": (340, 760, 2450, 3400), "ae": (680, 1720, 2600, 3600), "oe": (430, 1500, 2350, 3500), "m": (270, 1000, 2100, 3200), "l": (370, 1150, 2650, 3400), "w": (310, 640, 2300, 3300)}
STARK = {"a": (1, .62, .3, .16), "e": (1, .5, .38, .2), "i": (1, .34, .36, .2), "o": (1, .55, .14, .08), "u": (1, .34, .09, .05), "ae": (1, .6, .36, .18), "oe": (1, .5, .28, .14), "m": (.6, .06, .04, .02), "l": (.75, .2, .12, .05), "w": (.8, .22, .05, .03)}
def sprich(silben, stimme=1.2, rau=0.0, hauch=0.05, vib=0.0, vibhz=5.6, laut=1.0, breit=0.0, weich=0.35):
    """silben: (Beginn s, Dauer s, Mitlaut, Vokal oder 'a>u', Tonhöhe Anfang, Tonhöhe Ende, Stärke). stimme = Grösse der Formanten (klein = tiefer)"""
    ende = max(s[0] + s[1] for s in silben) + 0.12; n = int(ende * SR); H = 96; m = n // H + 2; tc = np.arange(m) * H / SR; f = np.zeros(m); F = np.zeros((4, m)); A = np.zeros((4, m)); g = np.zeros(m); luft = np.zeros((n, 2)); alt = None
    for a, d, kons, vok, h0, h1, v in silben:
        t = (tc - a) / d; an = (t >= -0.02) & (tc <= a + d + 0.1); u = np.clip(t, 0, 1); f = np.where(an | (f == 0), hz(h0 + (h1 - h0) * u ** 0.8), f); vs = vok.split(">"); FA = np.array(VOKAL[vs[0]], float); AA = np.array(STARK[vs[0]], float)
        if len(vs) > 1: w = np.clip((u - 0.25) / 0.5, 0, 1); w = w * w * (3 - 2 * w); Ft = FA[:, None] + (np.array(VOKAL[vs[1]], float) - FA)[:, None] * w; At = AA[:, None] + (np.array(STARK[vs[1]], float) - AA)[:, None] * w
        else: Ft = np.repeat(FA[:, None], m, 1); At = np.repeat(AA[:, None], m, 1)
        von = {"l": ("l", .05), "n": ("m", .055), "m": ("m", .06), "w": ("w", .07), "j": ("i", .07), "b": ("w", .03), "d": ("e", .03), "g": ("i", .035)}.get(kons); lt = tc - a; auf = 0.012
        if von: w = np.clip((lt - von[1] * 0.45) / (von[1] * 0.9), 0, 1); Ft = np.array(VOKAL[von[0]], float)[:, None] * (1 - w) + Ft * w; At = np.array(STARK[von[0]], float)[:, None] * (1 - w) * (0.55 if kons in "nml" else 0.8) + At * w
        if kons in ("h", "s", "sch", "f"): auf = 0.05
        G = np.clip(lt / auf, 0, 1) * np.clip((d - lt) / (d * weich + 0.02), 0, 1) ** 0.8 * v; o = an & (G >= g * 0.5); F = np.where(o, Ft, F); A = np.where(o, At, A); g = np.maximum(g, G * an)
        i = int(max(0, a - 0.03) * SR); r = {"s": (4800, 9500, .11, .3), "sch": (2200, 6000, .11, .34), "f": (1500, 8000, .09, .14), "h": (700, 3000, .08, .22), "d": (2600, 6500, .014, .4), "t": (3500, 8000, .03, .45), "k": (1400, 4200, .028, .5), "p": (500, 2400, .02, .5), "b": (300, 1500, .014, .4), "g": (900, 2800, .018, .35)}.get(kons)
        if r: k = int(r[2] * SR); z = rausch(k, r[0], r[1]) * (np.sin(np.linspace(0, np.pi, k))[:, None] if r[2] > .05 else np.exp(-np.arange(k) / k * 4)[:, None]) * r[3] * v; j = min(n, i + k); luft[i:j] += z[: j - i]
    F = np.where(F == 0, 500, F) * stimme; f = np.where(f == 0, 200, f); fv = f * 2 ** (vib / 12 * np.sin(TAU * vibhz * tc + rng.uniform(0, 6)) * np.clip((tc - 0.12) / 0.15, 0, 1)) * (1 + rng.normal(0, 0.004, m)); x = np.arange(n) / H; i = np.arange(m)
    ph = TAU * np.cumsum(np.interp(x, i, fv)) / SR; K = int(min(46, 9500 / max(60, np.percentile(fv, 20)))); B = np.array([90, 110, 170, 230])[:, None] * (0.8 + 0.2 * stimme)
    def amp(k):
        fk = k * fv; r = sum(A[j] / np.sqrt(1 + ((fk * fk - F[j] ** 2) / (B[j] * fk)) ** 2) for j in range(4)); return np.interp(x, i, (r + 0.012) * k ** -0.35 * g)
    y = teiltoene(ph, K, amp)
    if rau: y = y * (1 + rau * np.sign(np.sin(ph / 2))) ; y = zerre(y * 1.6, 1 + 2 * rau)
    if hauch: z = rausch(n, 900, 7000)[:, 0] * np.interp(x, i, g); y = y + z * hauch * 2
    y = pan(y, breit) + luft; return y * laut
def chor(noten, sek, n, silbe=("l", "a"), stimmen=5, groesse=1.3, breit=0.8, vib=0.3, oktave=0, kreis=True):
    """viele kleine Stimmen singen dieselbe Linie, jede ein wenig anders"""
    y = np.zeros((n, 2)); weich = 0.2
    for s in range(stimmen):
        gr = groesse * (1 + 0.09 * (s - (stimmen - 1) / 2) / max(1, stimmen / 2)); p = breit * ((s % 2) * 2 - 1) * (0.3 + 0.7 * s / max(1, stimmen - 1)); ver = rng.normal(0, 0.012); st_ = rng.normal(0, 0.05); merk = {}
        for a, d, m, v in noten:
            si = silbe(a, d) if callable(silbe) else silbe; dd = round(max(0.09, d * sek * 0.96), 3); k = (dd, m, si, v // 12)
            if k not in merk: merk[k] = sprich([(0.02, dd, si[0], si[1], m + oktave - 0.7 + st_, m + oktave + st_, v / 100)], gr, 0, 0.035, vib, 5.2 + 0.5 * s / stimmen, breit=p, weich=weich) if dd < 0.2 else sprich([(0.02, dd, si[0], si[1], m + oktave + st_, m + oktave + st_, v / 100)], gr, 0, 0.035, vib, 5.2 + 0.5 * s / stimmen, breit=p, weich=weich)
            x = merk[k]; i = int((a * sek + ver + rng.normal(0, 0.006) - 0.02) * SR); j = (i + np.arange(len(x))) % n if kreis else None
            if kreis: np.add.at(y, j, x) if len(x) > n else y.__setitem__(j, y[j] + x)
            else: i = max(0, i); e = min(n, i + len(x)); y[i:e] += x[: e - i]
    return y / np.sqrt(stimmen)

# ---------- Schlagzeug ----------
def kick(hart=1.0, tief=47, d=0.34, hoch=165):
    n = int(d * SR); t = np.arange(n) / SR; f = tief + (hoch - tief) * np.exp(-t / 0.026) + 260 * hart * np.exp(-t / 0.005); y = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-t / (d * 0.36)) * np.clip((d - t) / 0.03, 0, 1); k = rausch(int(0.006 * SR), 1800, 9000)[:, 0] * np.linspace(1, 0, int(0.006 * SR)); y = zerre(y, 1.5 * hart + 0.2); y[: len(k)] += k * 0.28 * hart; return st(y * 0.9)
def snare(d=0.2, ton=190, hell=1.0, koerper=0.8):
    n = int((d + 0.12) * SR); t = np.arange(n) / SR; y = koerper * (np.sin(TAU * ton * t * (1 + 0.25 * np.exp(-t / 0.012))) * np.exp(-t / 0.07) + 0.55 * np.sin(TAU * ton * 1.78 * t) * np.exp(-t / 0.05)); r = rausch(n, 1100, 10500, 0.5); return st(y * 0.6) + r * (np.exp(-t / (d * 0.42)) * 0.75 * hell)[:, None]
def klatsch(d=0.18):
    n = int(0.36 * SR); t = np.arange(n) / SR; e = sum(np.where(t >= a, np.exp(-(t - a) / 0.007), 0) for a in (0, 0.011, 0.022)) * 0.7 + np.where(t >= 0.031, np.exp(-(t - 0.031) / (d * 0.4)), 0); return rausch(n, 850, 5200, 0.6) * e[:, None]
def hut(d=0.045, hell=1.0):
    n = int(max(0.06, d * 5) * SR); t = np.arange(n) / SR; m = sum(np.sign(np.sin(TAU * f * t + i)) for i, f in enumerate((2050, 3070, 4150, 5430, 6790, 8210))) / 6; x = filt(st(m * 0.5) + rausch(n, None, None, 0.5) * 0.7, 7200, 15000); return x / np.abs(x).max() * np.exp(-t / d)[:, None] * hell * 0.6
def rassel(d=0.09): n = int(d * SR); t = np.arange(n) / n; return rausch(n, 5200, 12500, 0.5) * (np.minimum(1, t / 0.35) * np.clip((1 - t) / 0.65, 0, 1) ** 1.4)[:, None] * 0.5
def tomm(f=110, d=0.4): n = int(d * SR); t = np.arange(n) / SR; return st(np.sin(TAU * np.cumsum(f * (1 + 0.7 * np.exp(-t / 0.035))) / SR) * np.exp(-t / (d * 0.32)) * 0.9) + rausch(n, 300, 3500) * (np.exp(-t / 0.012) * 0.22)[:, None]
def becken(d=2.2, hell=1.0): n = int(d * SR); t = np.arange(n) / SR; return rausch(n, 3200, 15000, 0.9) * (np.exp(-t / (d * 0.26)) * 0.55 * hell + np.exp(-t / 0.05) * 0.4)[:, None]
def anstieg(d, von=300, bis=9000):
    """Rauschen, das aufgeht"""
    n = int(d * SR); y = np.zeros((n, 2)); k = 14; x = rausch(n, None, None, 0.7); u = np.arange(n) / n
    for i in range(k): f = von * (bis / von) ** (i / (k - 1)); y += filt(x, f * 0.75, f * 1.35) * np.exp(-((u - i / (k - 1)) / 0.09) ** 2)[:, None]
    return norm(y) * (u ** 1.6)[:, None]

# ---------- Mischpult ----------
def kgewicht(x):
    n = len(x); f = np.fft.rfftfreq(n, 1 / SR); m = 1 / np.sqrt(1 + (70 / np.maximum(f, 1e-3)) ** 4) * (1 + 0.58 / (1 + (1500 / np.maximum(f, 1)) ** 4)); return np.fft.irfft(np.fft.rfft(x, axis=0) * m[:, None], n, axis=0)
def pegel(x, gewicht=True):
    """Lautheit in dB, nur die Stellen, an denen wirklich etwas klingt"""
    if gewicht: x = kgewicht(x)
    k = int(0.2 * SR); m = max(1, len(x) // k); p = (x[: m * k] ** 2).sum(1).reshape(m, k).mean(1) if len(x) >= k else np.array([(x ** 2).sum(1).mean()]); g = p > p.max() * 0.06; return 10 * np.log10(p[g].mean() / 2 + 1e-12)
class Pult:
    """Ein Stück: Spuren mit Lautheit in dB, Hall, Echo und Pumpen; am Ende eine Summe je Schicht (a = Musik, b = Antrieb)"""
    def __init__(s, bpm, schlaege, kreis=True, rest=0.0, raumlaenge=1.7, echo=0.75):
        s.bpm, s.sek, s.schlaege, s.kreis = bpm, 60 / bpm, schlaege, kreis; s.n = int(round((schlaege * s.sek + rest) * SR)); s.bus = {}; s.hallbus = {}; s.echobus = {}; s.kicks = []; s.ir = raum(raumlaenge, 8500); s.echozeit = echo * s.sek; s.bericht = []
    def leer(s): return np.zeros((s.n, 2))
    def falt(s, x):
        """Überhang läuft im Kreis in den Anfang"""
        x = st(x); y = np.zeros((s.n, 2)); m = min(len(x), s.n); y[:m] += x[:m]
        if s.kreis and len(x) > s.n: r = x[s.n: 2 * s.n]; y[: len(r)] += r
        return y
    def gm(s, prog, noten, **k): return s.falt(gm(prog, noten, s.bpm, s.schlaege + 6, **k)) if noten else s.leer()
    def tupf(s, noten, fn, streu=0.0, wackel=0.003):
        """jede Note einzeln: fn(Ton, Dauer in s) -> Klang; gleiche Noten werden nur einmal gerechnet"""
        y = s.leer(); c = {}
        for a, d, m, v in noten:
            k = (m, round(d, 3)); c.setdefault(k, fn(m, d * s.sek)) if k not in c else None; x = c[k] * (v / 100) * (1 + rng.uniform(-streu, streu)); i = int(round((a * s.sek + (rng.normal(0, wackel) if wackel else 0)) * SR)); s.auf(y, x, i)
        return y
    def auf(s, y, x, i):
        i = max(0, i) if not s.kreis else i % s.n
        if i >= s.n: return
        m = min(len(x), s.n - i); y[i: i + m] += x[:m]
        if s.kreis and len(x) > m: r = x[m: m + s.n]; y[: len(r)] += r
    def schlag(s, zeiten, klang, streu=0.12, wackel=0.0015):
        """zeiten: (Schlag, Stärke); klang: Ausschnitt oder Liste davon"""
        y = s.leer(); L = klang if isinstance(klang, list) else [klang]
        for j, (a, v) in enumerate(zeiten): s.auf(y, L[j % len(L)] * v * (1 + rng.uniform(-streu, streu)), int(round((a * s.sek + rng.normal(0, wackel)) * SR)))
        return y
    def pumpe(s, tiefe, l=0.26):
        if not s.kicks: return 1
        e = np.zeros(s.n + SR); k = int(l * SR); t = np.arange(k) / k; h = np.minimum(1, t / 0.02) * (1 - t) ** 1.6 * tiefe
        for a in s.kicks:
            i = int((a % s.schlaege if s.kreis else a) * s.sek * SR)
            if i < s.n: e[i: i + k] = np.maximum(e[i: i + k], h)
        if s.kreis: e[:SR] = np.maximum(e[:SR], e[s.n: s.n + SR])
        return (1 - e[: s.n])[:, None]
    def spur(s, name, x, db, schicht="a", hall=0.12, echo=0.0, pump=0.0, lage=0.0, von=None, bis=None, kurve=None, w=True, breit=None):
        if not np.abs(x).max() > 0: return
        if von or bis: x = filt(x, von, bis)
        if kurve: x = eq(x, kurve)
        if breit is not None: m = x.mean(1, keepdims=True); x = m + (x - m) * breit
        if lage: x = x * np.array([[min(1, 1 - lage), min(1, 1 + lage)]])
        p = pegel(x, w); x = x * 10 ** ((db - p) / 20)
        if pump: x = x * s.pumpe(pump)
        spitze = 20 * np.log10(np.abs(x).max()); s.bericht.append((name, schicht, round(db, 1), round(spitze, 1)))
        for bus, v in ((s.bus, 1), (s.hallbus, hall), (s.echobus, echo)):
            if v: bus[schicht] = bus.get(schicht, 0) + x * v
    def summe(s, schicht):
        y = s.bus.get(schicht, s.leer()) + 0.0; h = s.hallbus.get(schicht); e = s.echobus.get(schicht)
        if e is not None:
            d = int(round(s.echozeit * SR)); z = filt(e, 260, 5200); m = z.mean(1); w = s.leer()
            for i in range(1, 7): r = np.roll(m, d * i); r[: d * i] = 0 if not s.kreis else r[: d * i]; w[:, i % 2] += r * 0.46 ** (i - 1) * 0.62; w[:, 1 - i % 2] += r * 0.46 ** (i - 1) * 0.16
            y += w; h = (h if h is not None else 0) + w * 0.25
        if h is not None: y += falte(filt(h, 160, 9500), s.ir, True)[: s.n] * 1.5 if s.kreis else falte(filt(h, 160, 9500), s.ir)[: s.n] * 1.5
        return y
ZIELKURVE = [(31, -7), (50, 0), (63, 1), (100, 0.5), (125, 0), (200, -2.5), (250, -3.5), (500, -6.5), (1000, -9.5), (2000, -12.5), (4000, -16), (8000, -21), (12500, -27), (16000, -33)]
def terzen(x):
    n = len(x); X = (np.abs(np.fft.rfft(x, axis=0)) ** 2).sum(1); f = np.fft.rfftfreq(n, 1 / SR); aus = []
    for c in [31.5 * 2 ** (i / 3) for i in range(28)]: m = (f >= c * 2 ** (-1 / 6)) & (f < c * 2 ** (1 / 6)); aus.append((c, 10 * np.log10(X[m].sum() / n / n + 1e-14)))
    return aus
def meister(teile, anteil=0.6, grenze=4.5, druck=0.5):
    """teile: {schicht: Klang}. Gemeinsame Klangfarbe Richtung Zielkurve, gemeinsame sanfte Verdichtung, weiche Spitzen"""
    summe = sum(teile.values()); T = terzen(summe); ziel = np.interp([np.log2(c) for c, _ in T], [np.log2(a) for a, _ in ZIELKURVE], [b for _, b in ZIELKURVE]); ist = np.array([p for _, p in T]); d = ziel - ist; mitte = np.median(d[4:24]); d = np.clip((d - mitte) * anteil, -grenze, grenze); d = np.convolve(np.pad(d, 2, "edge"), [.1, .2, .4, .2, .1], "valid"); k = [(c, v) for (c, _), v in zip(T, d)]
    teile = {s: filt(eq(x, k), 28, 17500) for s, x in teile.items()}; summe = sum(teile.values()); p = np.sqrt(np.maximum(1e-9, filt((summe ** 2).mean(1), None, 4, 1))); mit = np.sqrt((p ** 2).mean()); g = (np.maximum(p, mit * 0.35) / mit) ** (-druck * 0.5); g = g / g.mean()
    z = 0.17 / mit; teile = {s: x * g[:, None] * z for s, x in teile.items()}; summe = sum(teile.values()); weich = np.tanh(summe * 1.05) / 1.05; f = np.where(np.abs(summe) > 1e-6, weich / np.where(np.abs(summe) > 1e-6, summe, 1), 1); return {s: x * f for s, x in teile.items()}, k
def lautheit(x):
    w = os.path.join(TMP, "l%d.f32" % rng.integers(1 << 40)); st(x).astype(np.float32).tofile(w); r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", w, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; os.unlink(w); return float(r.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0])
def schreib(x, pfad, rate, kanaele=2, grenze=0.89):
    w = os.path.join(TMP, "s%d.f32" % rng.integers(1 << 40)); st(x).astype(np.float32).tofile(w)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", w, "-af", f"alimiter=limit={grenze}:level=0:latency=1", "-c:a", "libmp3lame", "-b:a", rate, "-compression_level", "0", "-ac", str(kanaele), "-map_metadata", "-1", pfad], check=True); os.unlink(w)
