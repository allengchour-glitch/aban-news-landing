#!/usr/bin/env python3
"""Tempel der Zwei, Kampagne: baut Musik und Effekte.
Aufruf: ton-bauen.py <Ordner mit @fastmotion/sfx/sounds> <FluidR3_GM.sf2> [musik NAME|effekte]
Braucht numpy, ffmpeg, fluidsynth. Quellen und Lizenzen: audio/tempel/QUELLEN.md"""
import os, struct, subprocess, sys, tempfile, json
import numpy as np
SR = 44100; SFX, SF2 = sys.argv[1], sys.argv[2]; WAS = sys.argv[3:]
ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../audio/tempel"); os.makedirs(ZIEL, exist_ok=True)
TMP = tempfile.mkdtemp(); rng = np.random.default_rng(7)

# ---------- Instrumente ----------
N = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
def hoehe(s):
    p = N[s[0]]; i = 1
    while s[i] in "#b": p += 1 if s[i] == "#" else -1; i += 1
    return p + 12 * (int(s[i:]) + 1)
def dreiklang(s):
    moll = s.endswith("m"); r = hoehe((s[:-1] if moll else s) + "0") % 12
    return [r, (r + (3 if moll else 4)) % 12, (r + 7) % 12]
def vlq(n):
    b = [n & 127]
    while n > 127: n >>= 7; b.insert(0, n & 127 | 128)
    return bytes(b)
def spiele(noten, prog, bpm, laenge, hall=(0.75, 0.3, 0.8, 0.45)):
    """noten: (Kanal, Beginn, Dauer, Tonhöhe, Stärke) in Schlägen; prog: Kanal -> (Programm, Lautstärke, Lage)"""
    ev = []
    for k, (p, v, l) in prog.items():
        ev += [(0, 0, bytes([0xB0 | k, 7, v])), (0, 0, bytes([0xB0 | k, 10, l])), (0, 0, bytes([0xB0 | k, 91, 80]))]
        if k != 9: ev.append((0, 0, bytes([0xC0 | k, p])))
    for k, t, d, h, s in noten:
        a = max(0, int((t + rng.normal(0, 0.008)) * 480)) + 1; s = int(np.clip(s + rng.normal(0, 4), 8, 126))
        ev += [(a, 2, bytes([0x90 | k, int(h), s])), (a + max(20, int(d * 480)), 1, bytes([0x80 | k, int(h), 0]))]
    ev.sort(key=lambda e: (e[0], e[1])); tr = b"\0\xff\x51\x03" + struct.pack(">I", int(6e7 / bpm))[1:]; z = 0
    for t, _, b in ev: tr += vlq(t - z) + b; z = t
    tr += vlq(max(0, int(laenge * 480) - z)) + b"\xff\x2f\0"
    f = os.path.join(TMP, "s.mid"); w = f + ".wav"
    open(f, "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, 480) + b"MTrk" + struct.pack(">I", len(tr)) + tr)
    subprocess.run(["fluidsynth", "-niq", "-g", "0.5", "-r", str(SR), "-o", "synth.chorus.active=0", "-o", f"synth.reverb.room-size={hall[0]}", "-o", f"synth.reverb.damp={hall[1]}", "-o", f"synth.reverb.width={hall[2]}", "-o", f"synth.reverb.level={hall[3]}", "-F", w, SF2, f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return lies(w)
def lies(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).astype(np.float64)

# ---------- Werkzeug ----------
def filt(x, von=None, bis=None):
    n = len(x); X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(n, 1 / SR); m = np.ones(len(f))
    if von: m *= 1 / np.sqrt(1 + (von / np.maximum(f, 1)) ** 6)
    if bis: m *= 1 / np.sqrt(1 + (f / bis) ** 6)
    return np.fft.irfft(X * m[:, None], n, axis=0)
def rauschen(d, von, bis, stereo=0.6):
    n = int(d * SR); a = rng.normal(size=(n, 1)); b = rng.normal(size=(n, 2)); x = filt(a * (1 - stereo) + b * stereo, von, bis); return x / np.abs(x).max()
def huelle(x, an, ab, hoch=2.0):
    n = len(x); t = np.arange(n) / n; e = np.minimum(1, t / max(an, 1e-4)) * np.where(t > an, np.clip((1 - t) / max(1 - an, 1e-4), 0, 1) ** hoch, 1); return x * (e ** (ab or 1))[:, None]
def tempo(x, r):
    n = int(len(x) / r); p = np.arange(n) * r; i = np.arange(len(x)); return np.stack([np.interp(p, i, x[:, c]) for c in (0, 1)], 1)
def lege(ziel, x, t, v=1.0):
    a = int(t * SR); e = a + len(x)
    if e > len(ziel): ziel = np.vstack([ziel, np.zeros((e - len(ziel), 2))])
    ziel[a:e] += x * v; return ziel
def norm(x, s=0.9): return x * (s / max(1e-9, np.abs(x).max()))
def hall(x, d=1.6, v=0.25, hell=4200):
    n = int(d * SR); ir = filt(rng.normal(size=(n, 2)) * np.exp(-np.arange(n) / SR * 6.5 / d)[:, None], 180, hell); ir[: int(0.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); m = len(x) + n; F = np.fft.rfft
    nass = np.fft.irfft(F(x, m, axis=0) * F(ir, m, axis=0), m, axis=0); y = np.vstack([x, np.zeros((n, 2))]); return y + nass * v
def knistern(d, dichte=28, hell=5200):
    y = np.zeros((int(d * SR), 2))
    for _ in range(int(d * dichte)):
        n = int(rng.uniform(0.002, 0.014) * SR); k = rng.normal(size=(n, 1)) * np.exp(-np.arange(n) / n * 5)[:, None] * rng.pareto(2.2) * 0.2; l = rng.uniform(0.25, 0.75); y = lege(y, k * np.array([[1 - l, l]]), rng.uniform(0, d - 0.03))
    y = filt(y[: int(d * SR)], 500, hell); return np.clip(y / (np.percentile(np.abs(y), 99.9) + 1e-9), -1, 1) * 0.8
def schleifen(d, tief=90, hoch=900):
    """Stein auf Stein: Rauschen mit rauer Körnung"""
    x = rauschen(d, tief, hoch, 0.3); n = len(x); k = np.interp(np.arange(n), np.arange(0, n + 900, 900), rng.uniform(0.15, 1, n // 900 + 2)) ** 1.6; return x * k[:, None]
_c = {}
def q(name, r=1.0):
    if name not in _c:
        for w, _, fs in os.walk(SFX):
            if name + ".flac" in fs: x = lies(os.path.join(w, name + ".flac")); break
        else: raise SystemExit("fehlt: " + name)
        l = np.nonzero(np.abs(x).max(1) > np.abs(x).max() * 0.004)[0]; _c[name] = norm(x[l[0]: l[-1] + 1])
    return tempo(_c[name], r) if r != 1 else _c[name].copy()
def inst(prog, töne, bpm=60, laenge=None, laut=110):
    """töne: Liste (Beginn, Dauer, Ton[, Stärke]) in Sekunden bei bpm 60"""
    k = 9 if prog == "schlag" else 0; no = [(k, a[0], a[1], a[2] if isinstance(a[2], int) else hoehe(a[2]), a[3] if len(a) > 3 else 100) for a in töne]
    x = spiele(no, {k: (0 if k == 9 else prog, laut, 64)}, bpm, (laenge or max(a[0] + a[1] for a in töne) + 1.5))
    l = np.nonzero(np.abs(x).max(1) > np.abs(x).max() * 0.002)[0]; return norm(x[: l[-1] + 1])

# ---------- Musik ----------
M = {
 "thema": dict(bpm=76, z=4, A="Dm Bb F C Dm Bb Gm A", B="F C Dm Am Bb F Gm A", ember=71, aqua=73, zupf=46, flaeche=48, bass=43, tupf=0, chor=52, trommel=0, amb="halle",
  a="A4:1 D5:1.5 E5:.5 F5:1|F5:1.5 E5:.5 D5:2|C5:1 F5:1.5 E5:.5 F5:1|G5:1.5 F5:.5 E5:2|A5:1.5 G5:.5 F5:1 E5:1|D5:1 F5:1 Bb4:2|Bb4:1 D5:1 G5:1 F5:1|E5:3 C#5:1",
  b="F5:1 A5:1.5 G5:.5 F5:1|E5:1.5 F5:.5 G5:2|F5:1 D5:1.5 E5:.5 F5:1|E5:2 C5:1 A4:1|Bb4:1 D5:1 F5:1.5 D5:.5|C5:1 F5:1 A5:2|G5:1.5 F5:.5 D5:1 Bb4:1|A4:2 C#5:1 E5:1"),
 "welt1": dict(bpm=96, z=3, A="G D Em C G C Am D", B="Em Bm C G Am Em C D", ember=75, aqua=73, zupf=46, flaeche=48, bass=32, tupf=108, chor=None, trommel=1, amb="bach",
  a="D5:1 G5:1.5 A5:.5|F#5:2 D5:1|E5:1 G5:1.5 F#5:.5|E5:2 C5:1|D5:1 B4:1 D5:1|E5:1.5 D5:.5 C5:1|C5:1 E5:1 A5:1|F#5:1.5 E5:.5 D5:1",
  b="B5:1.5 A5:.5 G5:1|F#5:2 D5:1|E5:1 G5:1 C6:1|B5:2 G5:1|A5:1.5 G5:.5 E5:1|G5:1 E5:1 B4:1|C5:1 E5:1 G5:1|A5:2 F#5:1"),
 "welt2": dict(bpm=104, z=4, A="Dm Eb Dm Cm Dm Gm Eb Dm", B="Gm Dm Eb Bb Gm Cm Eb Dm", ember=60, aqua=68, zupf=45, flaeche=48, bass=43, tupf=12, chor=None, trommel=3, amb="glut",
  a="D5:1.5 Eb5:.5 D5:1 A4:1|Bb4:2 G4:2|D5:1 F5:1 Eb5:.5 D5:.5 A4:1|Eb5:1.5 D5:.5 C5:2|A4:1 D5:1 F5:1.5 G5:.5|G5:1 F5:.5 D5:.5 Bb4:2|G4:1 Bb4:1 Eb5:1.5 F5:.5|D5:4",
  b="G5:1.5 A5:.5 Bb5:2|A5:1 F5:1 D5:2|Eb5:1 G5:1 Bb5:1.5 G5:.5|F5:2 D5:2|Bb4:1 D5:1 G5:2|Eb5:1 C5:1 G4:2|Bb4:1 Eb5:1 G5:1 F5:1|D5:3 A4:1"),
 "welt3": dict(bpm=80, z=4, A="C D Em Bm C D G D", B="Am Em C G Am Em C D", ember=71, aqua=11, zupf=46, flaeche=49, bass=43, tupf=8, chor=53, trommel=0, amb="grotte",
  a="E5:2 G5:1.5 E5:.5|F#5:3 A5:1|G5:1.5 F#5:.5 E5:1 B4:1|D5:4|E5:1 G5:1 C6:1.5 B5:.5|A5:1.5 F#5:.5 D5:2|B4:1 D5:1 G5:2|F#5:4",
  b="C6:1.5 B5:.5 A5:2|B5:1 G5:1 E5:2|G5:1 E5:1 C5:1 E5:1|D5:4|A4:1 C5:1 E5:2|G5:1.5 F#5:.5 E5:2|E5:1 G5:1 C6:2|A5:2 F#5:2"),
 "welt4": dict(bpm=104, z=3, A="Cm Ab Fm G Cm Ab Fm G", B="Eb Bb Cm Gm Ab Eb Fm G", ember=70, aqua=10, zupf=45, flaeche=44, bass=43, tupf=10, chor=52, trommel=0, amb="wind",
  a="G5:1 Eb5:1 C5:1|C5:1.5 D5:.5 Eb5:1|F5:1 Ab5:1 F5:1|D5:2 B4:1|C5:1 Eb5:1 G5:1|Ab5:1.5 G5:.5 Eb5:1|F5:1 C5:1 Ab4:1|B4:1 D5:1 G5:1",
  b="Bb5:1.5 Ab5:.5 G5:1|F5:2 D5:1|Eb5:1 G5:1 C6:1|Bb5:2 G5:1|Ab5:1 Eb5:1 C5:1|G5:2 Eb5:1|F5:1 Eb5:1 C5:1|D5:2 B4:1"),
 "waechter": dict(bpm=138, z=4, A="Dm Dm Bb Gm Dm F Gm A", B="Bb C Dm Am Bb C F A", ember=60, aqua=56, zupf=45, flaeche=48, bass=43, tupf=None, chor=52, trommel=4, amb=None, wild=1,
  a="D5:3 F5:1|E5:1 D5:3|D5:1 F5:1 Bb5:2|A5:.5 G5:1.5 D5:2|A5:3 G5:.5 F5:.5|C6:2 A5:2|Bb5:1 A5:1 G5:1 D5:1|E5:2 C#5:2",
  b="F5:2 D5:2|E5:1 G5:3|F5:1 E5:1 D5:2|E5:2 C5:2|D5:1 F5:1 Bb5:2|G5:2 E5:2|A5:3 F5:1|E5:2 C#5:2")}
M["welt5"] = dict(M["thema"], bpm=100, ember=60, aqua=40, flaeche=48, tupf=8, trommel=2, amb="halle")
def melodie(s, z):
    aus = []
    for t, takt in enumerate(s.split("|")):
        b = 0
        for w in takt.split(): h, d = w.split(":"); aus.append((t, t * z + b, float(d), hoehe(h))); b += float(d)
        assert abs(b - z) < 1e-6, (t, takt)
    assert t == 7; return aus
def musik(name):
    m = M[name]; z = m["z"]; no = []; wild = m.get("wild"); tuch = {}
    prog = {0: (m["ember"], 96 if wild else 84, 46), 1: (m["aqua"], 82, 82), 2: (m["zupf"], 96, 34), 3: (m["flaeche"], 112, 64), 4: (m["bass"], 88, 64), 7: (42, 92, 50), 8: (116, 104, 64), 9: (0, 120, 64), 10: (47, 100, 60)}
    if m["tupf"] is not None: prog[5] = (m["tupf"], 84, 96)
    if m["chor"] is not None: prog[6] = (m["chor"], 96, 64)
    ein = lambda k, t, d, h, s: no.append((k, t, d, h, s))
    lage = [60, 64, 67]
    for teil, (mel, ak) in enumerate([("a", "A"), ("a", "A"), ("b", "B"), ("a", "A")]):
        o = teil * 8 * z; akk = m[ak].split(); voll = teil == 3; gross = teil >= 2
        for t, a in enumerate(akk):
            s = o + t * z; d = dreiklang(a)
            # Fläche: jede Stimme geht zum nächsten Akkordton
            best = None
            for r in range(3):
                for ok in (4, 5):
                    v = sorted([12 * ok + d[(r + i) % 3] + (12 if (r + i) >= 3 else 0) for i in range(3)])
                    c = sum(abs(x - y) for x, y in zip(v, lage)) + (30 if v[0] < 52 or v[-1] > 76 else 0)
                    if best is None or c < best[0]: best = (c, v)
            lage = best[1]
            for h in lage: ein(3, s, z * 1.02, h, 50 + teil * 7)
            if m["chor"] is not None and (gross or name in ("welt4",)): [ein(6, s, z, h + (12 if h < 60 else 0), 52 + 8 * voll) for h in lage[1:]]
            g = 36 + d[0] - (12 if d[0] > 7 else 0); quint = g + 7
            if wild:
                for i in range(8): ein(7, s + i / 2, 0.3, (g + 12 if i % 4 != 3 else quint + 12), 92 if i % 4 == 0 else 72)
                for i in range(16): ein(2, s + i / 4, 0.2, 60 + d[[0, 1, 2, 1][i % 4]] % 12, 78 if i % 4 == 0 else 56)
                ein(4, s, 1.8, g, 96); ein(4, s + 2, 1.8, g, 84)
            else:
                ein(4, s, z * 0.9 if teil == 0 else z * 0.6, g, 74 + 5 * teil)
                if teil: ein(4, s + z - 1, 0.8, quint, 58 + 4 * teil)
                # Zupfen: Achtel auf und ab über den Akkord
                lauf = [d[0] + 48, d[2] + 48 + (12 if d[2] < d[0] else 0), d[0] + 60, d[1] + 60 + (12 if d[1] < d[0] else 0)]
                lauf = lauf + [d[2] + 60 + (12 if d[2] < d[0] else 0)] + lauf[:0:-1]
                for i in range(z * 2):
                    if z == 3 and m["zupf"] == 45 and i % 2: continue
                    ein(2, s + i / 2, 1.2, lauf[i % len(lauf)], (64 if i == 0 else 48) + 4 * teil)
                if m["tupf"] is not None and teil: # helle Tupfer, jeder zweite Takt
                    if t % 2 or gross:
                        for i, h in enumerate([d[2], d[0] + 12, d[1] + 12]): ein(5, s + z - 1.5 + i / 2, 0.8, 72 + h % 12, 46 + 4 * i)
                if gross: ein(7, s, z, 48 + d[1] - (12 if d[1] > 9 else 0), 56)
            T = m["trommel"]
            if T >= 1 and teil: # leise Handtrommel
                for b, h, v in ([(0, 64, 62), (1, 63, 40), (2, 63, 46), (2.5, 62, 32)] if z == 3 else [(0, 64, 66), (1.5, 63, 44), (2, 64, 54), (3, 62, 44), (3.5, 63, 36)]): ein(9, s + b, 0.3, h, v + 4 * teil)
            if T >= 2 and gross:
                for b in ([0, 2, 3.5] if T >= 3 else [0]): ein(8, s + b, 1, 45, 84 if b == 0 else 62)
                ein(10, s, 1, g + 12, 74)
            if T == 4:
                for b, v in ((0, 112), (0.75, 70), (1.5, 88), (2, 104), (2.75, 66), (3.5, 86)): ein(8, s + b, 0.6, 43 if b in (0, 2) else 50, v)
            if (T >= 2 or voll) and t == 7:
                for i in range(8): ein(10, s + z - 2 + i / 4, 0.3, g + 12, 40 + i * 8)
            if t == 0 and gross: ein(9, s, 3, 49 if T >= 2 else 81, 62 if T < 4 else 88)
        for t, b, d, h in melodie(m[mel], z):
            wer = t // 2 % 2 if teil == 1 else 0 # zweiter Durchgang: Ember fragt, Aqua antwortet
            tief = 12 if name == "waechter" or prog[0][0] in (60, 70) else 0
            s = 84 + (6 if b % z == 0 else 0) + 4 * teil
            if teil == 2: wer = 1
            ein(wer, o + b, d * 0.96, h - (tief if wer == 0 else 0), s)
            if gross: ein(1 - wer, o + b, d * 0.96, h - (tief if wer == 1 else 0) - (12 if voll and not tief else 0), s - 20)
    laenge = 32 * z; dauer = laenge * 60 / m["bpm"]
    if os.environ.get("STIMMEN"):
        pe = lambda f: [round(float(20 * np.log10(np.sqrt((u ** 2).mean()) + 1e-9)), 1) for u in np.array_split(spiele([a for a in no if f(a[0])], prog, m["bpm"], laenge)[: round(dauer * SR)], 4)]
        print(name, "Melodie", pe(lambda k: k < 2), "Rest", pe(lambda k: k > 1), "Fläche", pe(lambda k: k in (3, 6)), "Bass", pe(lambda k: k == 4), "Schlag", pe(lambda k: k > 7)); return 0
    x = spiele(no, prog, m["bpm"], laenge + 4 * m["bpm"] / 60)
    n = round(dauer * SR); y = np.zeros((n, 2)); y += x[:n]; r = x[n: 2 * n]; y[: len(r)] += r # Ausklang läuft in den Anfang
    y /= np.sqrt((y ** 2).mean()); am = m["amb"]
    if am:
        k = {"bach": lambda: rauschen(dauer, 500, 2600) * 0.5, "glut": lambda: rauschen(dauer, 60, 240) * 0.25 + knistern(dauer, 9) * 0.5, "grotte": lambda: rauschen(dauer, 60, 380) * 0.35, "wind": lambda: rauschen(dauer, 180, 900) * 0.6, "halle": lambda: rauschen(dauer, 90, 500) * 0.3}[am]()[:n]
        k = np.vstack([k, np.zeros((n - len(k), 2))]); t = np.arange(n) / n * 2 * np.pi; k *= (0.62 + 0.23 * np.sin(t * 5) + 0.15 * np.sin(t * 13 + 1))[:, None]
        if am in ("grotte", "bach"):
            for _ in range(int(dauer / (4 if am == "grotte" else 9))):
                p = hall(q("props-drip", rng.uniform(0.75, 1.3)), 2.2, 0.6); l = rng.uniform(0.2, 0.8); a = int(rng.uniform(0, n)); i = (a + np.arange(len(p))) % n; k[i] += p * np.array([[1 - l, l]]) * rng.uniform(0.2, 0.55)
        y += k * 0.55
    y = filt(y, 32, 15500); y = np.tanh(y * 0.24 * 1.15) / 1.15
    y = np.vstack([y, y[: int(0.6 * SR)]]) # Überhang: der Spieler springt von 0,3 + Dauer nach 0,3
    schreib(y, name + ".mp3", "96k"); return round(n / SR, 5)
def schreib(x, name, rate, laut=-20, kanaele=2):
    w = os.path.join(TMP, "a.f32"); x.astype(np.float32).tofile(w); roh = ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", w]
    f = []
    if laut:
        r = subprocess.run(["ffmpeg", "-hide_banner", *roh, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; i = float(r.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0]); f = ["-af", f"volume={laut - i:.2f}dB,alimiter=limit=0.89:level=0:latency=1"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *roh, *f, "-c:a", "libmp3lame", "-b:a", rate, "-ac", str(kanaele), "-map_metadata", "-1", os.path.join(ZIEL, name)], check=True)

# ---------- Effekte ----------
def mische(*t):
    y = np.zeros((10, 2))
    for x, a, v in t: y = lege(y, x, a, v)
    return y
def harfe(l, s=0.06, p=46, d=1.2): return inst(p, [(i * s, d, h, 88 + 4 * i) for i, h in enumerate(l.split())])
def dampf(d, h=7000): return huelle(rauschen(d, 1400, h), 0.08, 1, 1.6)
def feuer(d): return mische((huelle(rauschen(d, 90, 900), 0.12, 1, 1.5), 0, 0.8), (huelle(knistern(d, 60), 0.05, 1, 1.0), 0.03, 0.9), (huelle(rauschen(d * 0.6, 600, 3200), 0.15, 1, 2), 0, 0.35))
LANG = {"win": 5.2, "besiegt": 4.5, "gongs": 4, "gong": 3.5, "dampf": 3.6, "seal": 3, "anfang": 3, "altar0": 2.8, "altar1": 2.8}
def effekte():
    E = {}
    def e(n, x, laut, nass=0.22, d=1.3): E[n] = (hall(x, d, nass) if nass else x, laut)
    akk = lambda l, p, d=1.6: inst(p, [(0, d, h, 92) for h in l.split()])
    e("wurf", mische((q("whoosh-medium-hard"), 0, 0.8), (q("impact-medium-soft"), 0, 0.5), (harfe("D4 F4 A4 D5 F5 A5 D6", 0.045), 0.05, 0.4)), 0.8)
    e("land", mische((q("impact-heavy-firm", 0.9), 0, 1), (schleifen(0.35, 150, 1800) * 0.35, 0.03, 1), (q("bass-808-short"), 0, 0.25)), 0.85)
    e("five", mische((q("click-clap-firm"), 0.2, 1), (q("impact-light-firm"), 0.2, 0.5), (harfe("A5 D6 F#6 A6", 0.04, 9, 1.4), 0.22, 0.45), (q("shimmer-short-sparkle"), 0.24, 0.4)), 0.8)
    e("vines", mische((feuer(1.3), 0, 1), (q("whoosh-fast-medium", 0.8), 0, 0.5)), 0.7)
    eis = np.zeros((10, 2))
    for i in range(9): eis = lege(eis, q("foley-glass-touch", rng.uniform(0.8, 1.9)), 0.05 * i + rng.uniform(0, 0.05), rng.uniform(0.3, 0.9))
    e("ice", mische((eis, 0, 0.9), (feuer(0.6), 0, 0.4), (q("props-splash", 1.1), 0.4, 0.4), (q("shimmer-short-soft"), 0.1, 0.3)), 0.7)
    e("crust", mische((q("props-splash", 0.8), 0, 0.6), (dampf(1.6), 0.08, 0.7), (q("impact-deep-soft"), 0.25, 0.7), (knistern(0.6, 50, 3000), 0.3, 0.6)), 0.75)
    e("seed", mische((q("props-splash", 1.4), 0, 0.35), (q("transform-grow"), 0.1, 0.35), (harfe("D4 E4 G4 A4 B4 D5 E5 G5", 0.085), 0.1, 0.7), (schleifen(0.7, 300, 2600), 0.12, 0.25)), 0.7)
    e("altar0", mische((feuer(1.5), 0, 0.9), (q("whoosh-fast-hard", 0.75), 0, 0.5), (akk("D4 A4 D5 F5", 46), 0.12, 0.5), (akk("D3 A3", 52, 1.4), 0.1, 0.35)), 0.75, 0.35, 2)
    e("altar1", mische((q("props-splash"), 0, 0.8), (q("props-drip"), 0.35, 0.4), (akk("D4 A4 D5 F5", 46), 0.12, 0.5), (akk("D4 A4", 53, 1.4), 0.1, 0.35)), 0.75, 0.35, 2)
    e("kessel0", mische((feuer(1.1), 0, 1), (inst(14, [(0, 1, "D4", 70)]), 0, 0.25)), 0.65)
    e("kessel1", mische((q("props-splash", 0.9), 0, 0.9), (q("pop-medium-bubble"), 0.35, 0.3), (q("pop-small-bubble"), 0.55, 0.3), (inst(14, [(0, 1, "F4", 70)]), 0, 0.2)), 0.65)
    e("dampf", mische((dampf(2.4), 0, 0.8), (q("boom-hit-soft"), 0, 0.7), (q("reverse-whoosh-short-soft"), 0, 0.3), (harfe("D4 F4 A4 D5 F5 A5", 0.12), 0.15, 0.6), (akk("D4 F4 A4", 52, 2), 0.2, 0.5), (q("shimmer-medium-soft"), 0.4, 0.35)), 0.85, 0.35, 2)
    e("lever", mische((q("mechanical-lock-heavy"), 0, 1), (schleifen(0.25, 200, 1500), 0, 0.4), (q("impact-medium-soft"), 0.12, 0.5)), 0.75)
    e("timer", mische((q("mechanical-ratchet-heavy"), 0, 0.8), (q("impact-light-firm", 0.8), 0, 0.6), (inst(12, [(0, 0.4, "A4"), (0.12, 0.4, "D5")]), 0.02, 0.4)), 0.65)
    e("mirror", mische((schleifen(0.4, 200, 1400), 0, 0.5), (q("mechanical-latch-heavy"), 0.3, 0.5), (inst(9, [(0, 1, "A6", 80), (0.06, 1, "E7", 70)]), 0.28, 0.3), (q("shimmer-short-bright"), 0.28, 0.3)), 0.6)
    gong = lambda h, v=1: mische((q("cinematic-metal-big"), 0, 0.45 * v), (inst(14, [(0, 3, h, 112)], laenge=4.5), 0, 0.7), (inst("schlag", [(0, 3, 52, 60)], laenge=4), 0, 0.25))
    e("gong", gong("D3"), 0.75, 0.3, 2.2)
    e("gongs", mische((gong("D3"), 0, 0.8), (gong("A3"), 0.05, 0.6), (akk("D4 F#4 A4 D5", 52, 2.2), 0.15, 0.5), (harfe("D5 F#5 A5 D6", 0.09), 0.2, 0.4)), 0.85, 0.35, 2.4)
    e("seal", mische((q("impact-deep-firm"), 0, 0.6), (akk("D4 A4 D5", 52, 1.8), 0, 0.5), (harfe("D5 F#5 A5 D6 F#6", 0.07, 11), 0.05, 0.5), (q("shimmer-medium-soft"), 0.05, 0.35)), 0.8, 0.35, 2)
    e("lit", mische((harfe("E5 G#5 B5 E6 G#6", 0.055, 8), 0, 0.7), (q("shimmer-medium-sparkle"), 0, 0.5)), 0.65, 0.35, 2)
    e("open", mische((schleifen(0.95, 60, 750), 0, 0.9), (q("bass-rumble-short"), 0, 0.5), (q("impact-heavy-firm", 0.8), 0.85, 0.7)), 0.8, 0.3, 1.8)
    e("close", mische((schleifen(0.4, 60, 750), 0, 0.8), (q("impact-deep-firm", 0.9), 0.32, 1)), 0.75, 0.3, 1.8)
    e("push", mische((schleifen(0.36, 80, 1100), 0, 1), (q("impact-medium-soft", 0.7), 0.26, 0.5)), 0.6, 0.12)
    e("sink", mische((schleifen(0.3, 80, 900), 0, 0.5), (q("props-splash", 0.6), 0.3, 1), (q("impact-deep-hard", 0.9), 0.34, 0.8), (q("pop-large-bubble"), 0.8, 0.3)), 0.85, 0.3, 1.8)
    e("hit", mische((q("whoosh-fast-hard", 0.7), 0, 0.6), (q("impact-heavy-soft"), 0.05, 0.8), (inst(52, [(0, 0.9, "D3"), (0, 0.9, "Eb3"), (0, 0.9, "A3")]), 0, 0.5), (q("faller-1s-soft"), 0.05, 0.35)), 0.75, 0.35, 1.8)
    e("zurueck", mische((q("reverse-whoosh-short-soft"), 0, 0.8), (q("props-splash", 1.3), 0.1, 0.3)), 0.5)
    e("timeout", mische((q("mechanical-latch-heavy", 0.8), 0, 0.8), (inst(12, [(0, 0.5, "D4"), (0.14, 0.6, "Bb3")]), 0, 0.5)), 0.6)
    for i, l in enumerate(("D6 A6", "F#6 D7", "A6 D7 F#7")): e("shard%d" % i, mische((harfe(l, 0.07, 9, 1.6), 0, 0.6), (harfe(l, 0.07, 8, 1.6), 0, 0.5), (q("shimmer-short-sparkle"), 0, 0.5)), 0.65, 0.35, 1.8)
    e("win", mische((spiele([(0, 0, .3, 62, 96), (0, .33, .3, 66, 98), (0, .66, .3, 69, 100), (0, 1, 3, 74, 116), (0, 1, 3, 69, 100), (0, 1, 3, 66, 100), (1, 0, 1, 50, 90), (1, 1, 3, 38, 100), (1, 1, 3, 57, 96), (1, 1, 3, 62, 96), (2, 1, 3, 74, 90), (2, 1, 3, 78, 90), (2, 1, 3, 81, 90), (3, 0.6, .1, 38, 60), (3, .7, .1, 38, 70), (3, .8, .1, 38, 84), (3, .9, .1, 38, 96), (3, 1, 2, 38, 118), (9, 1, 3, 49, 90)] + [(4, 1 + i * 0.08, 1.5, h, 84) for i, h in enumerate((62, 66, 69, 74, 78, 81, 86, 90, 93, 98))], {0: (61, 100, 50), 1: (48, 100, 70), 2: (52, 90, 64), 3: (47, 110, 64), 4: (46, 100, 84), 9: (0, 80, 64)}, 66, 5), 0, 3), (q("shimmer-long-sparkle"), 0.95, 0.35), (q("boom-hit-soft"), 0.92, 0.5)), 0.9, 0.2, 2)
    e("nein", mische((q("foley-wood-touch", 0.7), 0, 0.8), (q("impact-light-soft", 0.7), 0.1, 0.7)), 0.5, 0.1)
    e("tick", q("foley-wood-touch", 1.2), 0.3, 0)
    e("klick", mische((q("click-tap-medium"), 0, 0.8), (inst(108, [(0, 0.5, "D5", 70)]), 0, 0.4)), 0.42, 0.12)
    e("wechsel0", mische((q("swish-medium", 0.85), 0, 0.6), (harfe("A4 D4", 0.08), 0, 0.6), (feuer(0.35), 0, 0.25)), 0.5)
    e("wechsel1", mische((q("swish-medium", 1.15), 0, 0.6), (harfe("D5 A5", 0.08), 0, 0.6), (q("props-drip", 1.2), 0.05, 0.4)), 0.5)
    for i, l in enumerate(("D5 A5 D6", "F#5 D6 F#6", "A5 F#6 A6 D7")): e("stern%d" % i, mische((harfe(l, 0.045, 9, 1.8), 0, 0.6), (q("impact-light-firm"), 0, 0.4), (q("shimmer-medium-sparkle" if i == 2 else "shimmer-short-bright"), 0.02, 0.45)), 0.7, 0.3, 1.8)
    e("anfang", mische((gong("D3", 0.6), 0, 0.5), (q("reverse-whoosh-medium-soft"), 0, 0.3), (akk("D3 A3 D4", 52, 1.6), 0.1, 0.4)), 0.55, 0.35, 2.2)
    e("blick", mische((q("whoosh-fast-soft", 0.6), 0, 0.5), (inst(44, [(0, 0.8, "D3"), (0, 0.8, "Ab3")]), 0, 0.7), (inst(47, [(0, 0.3, "D2"), (0.18, 0.4, "D2", 118)]), 0, 0.7)), 0.5, 0.25)
    e("besiegt", mische((q("cinematic-slam-big"), 0, 0.8), (q("faller-2s-strong"), 0, 0.4), (schleifen(1.6, 50, 700), 0.2, 0.7), (akk("D3 A3 D4 F#4", 52, 2.4), 0.9, 0.5), (harfe("D4 F#4 A4 D5 F#5 A5 D6", 0.09), 1.0, 0.45)), 0.95, 0.35, 2.4)
    for w in (0, 1):
        for i in range(4):
            r = rng.uniform(0.92, 1.12); x = mische((q("impact-light-soft", (0.62 if w == 0 else 0.85) * r), 0, 0.9), (schleifen(0.09, 300, 2600 if w == 0 else 3800), 0.01, 0.3))
            if w: x = mische((x, 0, 1), (q("props-drip", 1.6 * r), 0.02, 0.14))
            e("schritt%d%d" % (w, i), x[: int(0.4 * SR)], 0.28, 0.07, 0.5)
    y = np.zeros((int(0.1 * SR), 2)); plan = {}
    for n, (x, laut) in E.items():
        x = norm(filt(x, 45, 15000), laut); l = np.nonzero(np.abs(x).max(1) > 0.012)[0]; x = x[: min(l[-1] + 1, int(LANG.get(n, 2.2) * SR))]; k = min(len(x) // 2, int(0.6 * SR)); x[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5; x = np.repeat(x.mean(1, keepdims=True), 2, 1); x = norm(x, laut)
        plan[n] = [round(len(y) / SR, 3), round(len(x) / SR, 3)]; y = np.vstack([y, x, np.zeros((int(0.12 * SR), 2))])
    schreib(y, "effekte.mp3", "72k", None, 1); return plan
def pruefe(name):
    """Melodie gegen Akkord auf betonten Schlägen, Pegel Melodie gegen Begleitung"""
    m = M[name]; z = m["z"]; aus = []
    for mel, ak in (("a", "A"), ("b", "B")):
        for t, b, d, h in melodie(m[mel], z):
            c = dreiklang(m[ak].split()[t])
            if b % z in ((0, 2) if z == 4 else (0,)) and d >= 1 and h % 12 not in c: aus.append((mel, t + 1, b % z, h % 12, m[ak].split()[t]))
    print(name, "Vorhalte auf betontem Schlag:", aus)
if WAS[0] == "pruefe": [pruefe(n) for n in M]
elif WAS[0] == "effekte": print(json.dumps(effekte(), separators=(",", ":")))
else: print(json.dumps({WAS[1]: musik(WAS[1])}))
