#!/usr/bin/env python3
"""Neon Jump, Kampagne: baut Musik und Geräusche aus js/neon-jump/lieder.js.
Aufruf: ton-bauen.py <Ordner mit @fastmotion/sfx/sounds> <FluidR3_GM.sf2> musik NAME… | geraeusche | umwelt
Braucht node, numpy, ffmpeg, fluidsynth. Quellen und Lizenzen: audio/neon-jump/QUELLEN.md"""
import json, os, subprocess, sys
import numpy as np
sys.dont_write_bytecode = True; HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
import klangwerk as K
from klangwerk import SR, akkord, hoehe, zupf, supersaw, bass_syn, kick, snare, klatsch, hut, rassel, tomm, becken, anstieg, linie, leadsaege, pfeife, rechteck, kazoo, chor, sprich, q, inst, lauf, mische, norm, filt, eq, hall, pan, zerre, rausch, st, tempo, Pult
K.SFX, K.SF2 = sys.argv[1], sys.argv[2]; WAS = sys.argv[3:]; ZIEL = os.path.join(HIER, "../../audio/neon-jump"); os.makedirs(ZIEL, exist_ok=True); rng = K.rng
NOTEN = json.loads(subprocess.run(["node", "-e", 'const L=require("%s/../../js/neon-jump/level.js"),l=require("%s/../../js/neon-jump/lieder.js");const t={};L.LEVEL.filter(x=>x.tanz).forEach(x=>{const b=L.baue(x);t[x.lied]=b.tanz});console.log(JSON.stringify({l,t}))' % (HIER, HIER)], capture_output=True, text=True, check=True).stdout)
LIED = NOTEN["l"]; TANZ = NOTEN["t"]
STUFEN = {"C": [0, 2, 4, 5, 7, 9, 11], "Am": [9, 11, 0, 2, 4, 5, 7], "Dm": [2, 4, 5, 7, 9, 10, 0], "Em": [4, 6, 7, 9, 11, 0, 2], "Cm": [0, 2, 3, 5, 7, 8, 10], "F": [5, 7, 9, 10, 0, 2, 4], "G": [7, 9, 11, 0, 2, 4, 6]}
TONART = {"welt1": "C", "welt2": "Am", "welt3": "Dm", "welt4": "Em", "welt5": "Cm", "welt6": "F", "boss": "Dm", "truhe": "G"}

class Stueck:
    """Form A A B A zu je acht Takten; o = Vorlauf in Schlägen (Musiklevel: vier)"""
    def __init__(s, lied, bpm, vor=0, nach=0, kreis=True, form="AABA", **k):
        s.L = LIED[lied]; s.lied = lied; s.o = vor; s.form = form; s.P = Pult(bpm, vor + 32 * len(form) + nach, kreis, **k); s.sek = s.P.sek; s.stufen = STUFEN[TONART[lied]]
        s.namen = [n for t in form for n in s.L[t].split()]; s.akk = [akkord(n) for n in s.namen]; s.mel = []
        for i, t in enumerate(form.lower()):
            b = 0
            for takt in s.L[t].split("|"):
                for w in takt.split(): h, d = w.split(":"); s.mel.append((i * 32 + b, float(d), hoehe(h))); b += float(d)
        s._st = {}
    def takte(s, teile=(0, 1, 2, 3)):
        n = len(s.akk)
        for i in range(n):
            if i // 8 in teile: yield i // 8, i % 8, i, s.o + i * 4, s.akk[i], s.akk[(i + 1) % n]
    def tonleiter(s, a):
        """Leiter, in der die Akkordtöne Vorrang haben (A-Dur in d-Moll: cis statt c)"""
        l = set(s.stufen)
        for p in a:
            if p not in l: l -= {(p + 1) % 12, (p - 1) % 12}; l.add(p)
        return l | set(a)
    def melodie(s, teile, okt=0, v=96, laenge=0.96, tausch=None):
        aus = []
        for b, d, m in s.mel:
            if int(b // 32) in teile and (tausch is None or tausch(int(b // 4) % 8)): aus.append((s.o + b, d * laenge, m + okt, v + (6 if b % 4 == 0 else 3 if b % 1 == 0 else -5)))
        return aus
    def zweite(s, teile, okt=0, v=84, laenge=0.96, unten=True):
        """zweite Stimme: Akkordton, der drei bis neun Halbtöne neben der Melodie liegt"""
        aus = []
        for b, d, m in s.mel:
            if int(b // 32) not in teile: continue
            a = s.akk[int(b // 4)]; l = s.tonleiter(a); f = -1 if unten else 1
            if m % 12 in a: w = [m + f * i for i in range(3, 10) if (m + f * i) % 12 in a]
            else: w = [m + f * i for i in (3, 4) if (m + f * i) % 12 in l]
            aus.append((s.o + b, d * laenge, (w or [m + f * 12])[0] + okt, v))
        return aus
    def griffe(s, unten, oben, n=3):
        """Akkordlagen mit kleinen Schritten zwischen den Takten"""
        k = (unten, oben, n)
        if k not in s._st:
            alt = None; aus = []
            for a in s.akk:
                best = None
                for u in range(unten, oben):
                    if u % 12 not in a: continue
                    g = [u]; h = u
                    while len(g) < n:
                        h += 1
                        if h % 12 in a: g.append(h)
                    if g[-1] > oben: continue
                    fehlt = 6 * len(set(a) - {x % 12 for x in g}); c = fehlt + (sum(abs(x - y) for x, y in zip(g, alt)) if alt else abs(sum(g) / n - (unten + oben) / 2))
                    if best is None or c < best[0]: best = (c, g)
                alt = best[1]; aus.append(alt)
            s._st[k] = aus
        return s._st[k]
    def flaeche(s, teile, unten=55, oben=74, n=3, v=80, laenge=4.02):
        g = s.griffe(unten, oben, n); return [(b, laenge, h, v) for _, _, i, b, _, _ in s.takte(teile) for h in g[i]]
    def schlag(s, teile, muster, unten=57, oben=76, n=4, v=90, laenge=0.3, spreiz=0.012, wechsel=None):
        """Akkorde im Rhythmus eines 16tel-Musters; Kleinbuchstaben a..i = Aufschlag (von oben)"""
        g = s.griffe(unten, oben, n); aus = []
        for _, t, i, b, _, _ in s.takte(teile):
            for j, z in enumerate((wechsel or {}).get(t, muster)):
                if z == ".": continue
                auf = z.isalpha(); f = (ord(z) - 96 if auf else int(z)) / 9; l = g[i][::-1] if auf else g[i]
                for x, h in enumerate(l): aus.append((b + j / 4 + x * spreiz / s.sek, laenge, h, v * f * (1 - 0.04 * x)))
        return aus
    def bass(s, teile, muster, v=100, tief=28, wechsel=None):
        """muster: Liste (Beginn, Dauer, r|5|o|a|t, Stärke); a = Leitton zum nächsten Grundton"""
        aus = []
        for _, t, i, b, a, n in s.takte(teile):
            r = tief + (a[0] - tief) % 12; rn = tief + (n[0] - tief) % 12
            for x, d, w, f in (wechsel or {}).get(t, muster):
                h = {"r": r, "o": r + 12, "5": r + (a[2] - a[0]) % 12, "3": r + (a[1] - a[0]) % 12, "u": r - 5 if r - 5 >= tief - 2 else r + 7, "a": rn - 1 if (rn - 1) % 12 in s.tonleiter(n) else rn - 2 if rn > tief + 1 else rn + 2}[w]; aus.append((b + x, d, h, v * f / 9))
        return aus
    def arp(s, teile, folge, schritt=0.25, unten=60, v=70, laenge=None, muster=None, spanne=8, wechsel=0):
        """Akkordbrechung: folge = Stufen im Tonvorrat des Akkords ab 'unten'"""
        aus = []
        for _, t, i, b, a, _ in s.takte(teile):
            vor = [h for h in range(unten, unten + 40) if h % 12 in a][: spanne + 6]; n = int(round(4 / schritt))
            for j in range(n):
                if muster and muster[j % len(muster)] == ".": continue
                f = int(muster[j % len(muster)]) / 9 if muster else 1 if j % 4 == 0 else 0.78; aus.append((b + j * schritt, laenge or schritt * 0.9, vor[folge[(j + (wechsel if t % 2 else 0)) % len(folge)]], v * f))
        return aus
    def antwort(s, teile, unten=72, v=70, lang=1.5, n=4, schritt=0.25, auf=True):
        """kleine Läufe, wo die Melodie einen langen Ton hält"""
        aus = []
        for b, d, m in s.mel:
            if int(b // 32) not in teile or d < lang: continue
            a = s.akk[int(b // 4)]; vor = [h for h in range(unten, unten + 26) if h % 12 in a][:n]; vor = vor if auf else vor[::-1]; ab = b + d - n * schritt
            for j, h in enumerate(vor): aus.append((s.o + ab + j * schritt, schritt * 1.6, h, v + 4 * j))
        return aus
    def r(s, muster, teile=(0, 1, 2, 3), wechsel=None, swing=0.0, ab=0, laut=1.0):
        """Schlagzeugmuster: 16 Zeichen je Takt, Ziffer = Stärke"""
        aus = []
        for _, t, i, b, _, _ in s.takte(teile):
            if t < ab: continue
            m = (wechsel or {}).get(t, muster); m = m[(t % (len(m) // 16)) * 16:][:16] if len(m) > 16 else m
            for j, z in enumerate(m):
                if z != ".": aus.append((b + j / 4 + (swing / 4 if j % 2 else 0), int(z) / 9 * laut))
        return aus
    def gmt(s, muster, note, teile=(0, 1, 2, 3), wechsel=None, v=110, d=0.2, **k): return [(b, d, note, v * f) for b, f in s.r(muster, teile, wechsel, **k)]
    def anfaenge(s, teile=(0, 1, 2, 3)): return [(s.o + t * 32, 1.0) for t in teile]
    def tomwirbel(s, teile=(0, 1, 2, 3), hoch=(190, 150, 118, 88), muster="........99.88.99"):
        aus = {}
        for t in teile:
            b = s.o + t * 32 + 28; js = [j for j, z in enumerate(muster) if z != "."]
            for x, j in enumerate(js): aus.setdefault(hoch[min(len(hoch) - 1, x * len(hoch) // len(js))], []).append((b + j / 4, int(muster[j]) / 9))
        y = s.P.leer()
        for f, z in aus.items(): y += s.P.schlag(z, tomm(f, 0.42))
        return y

# ---------- Musik: jedes Gebiet hat seine eigene Kapelle ----------
LA = lambda a, d: ("l", "a") if d >= 0.9 else ("d", "a") if (a * 2) % 2 < 1 else ("b", "u")
DU = lambda a, d: ("d", "u") if d < 1 else ("n", "a")
def schlagwerk(s, k, sn, h, laut=(-15.5, -18.5, -31), kl=None, snl=None, hl=None, ks=None, sw=None, swing=0.0, pump=True, snhall=0.22):
    """Grundgerüst: Bassdrum, Snare oder Klatschen, Becken; die Bassdrum steuert das Pumpen"""
    P = s.P; laut = (laut[0] + 1.5, laut[1], laut[2]); ks = ks or {}; z = s.r(k, wechsel=ks.get("k")); P.kicks += [a for a, v in z if v > 0.5] if pump else []
    P.spur("Bassdrum", P.schlag(z, kick() if kl is None else kl), laut[0], "b", 0.03, w=False); P.spur("Snare", P.schlag(s.r(sn, wechsel=ks.get("s")), snare() if snl is None else snl), laut[1], "b", snhall); P.spur("Hut", P.schlag(s.r(h, wechsel=ks.get("h"), swing=swing), [hut(0.04), hut(0.03, 0.8), hut(0.05)] if hl is None else hl), laut[2], "b", 0.05)
def crash(s, teile=(0, 1, 2, 3), db=-27): s.P.spur("Becken", s.P.schlag(s.anfaenge(teile), becken()), db, "b", 0.3)
def steigerung(s, teile, db=-29, d=4):
    """Anlauf vor jedem neuen Teil"""
    x = anstieg(d * s.sek); s.P.spur("Anlauf", s.P.schlag([(s.o + t * 32 + 32 - d, 1) for t in teile], x, 0, 0), db, "b", 0.25)

def welt1(s, konz=False):
    """Sonnenküste: Ukulele, Steeldrum, Pfeifen, Marimba, Bläser"""
    P = s.P; crash(s, (0, 1, 2, 3)); w = {7: "9.....9.9..9.9.9"}
    schlagwerk(s, "9.....6.9.....5." if not konz else "9...9...9...9...", "....8.......8..4", "6.4.7.4.6.4.7.46", (-15.5, -19.5, -31), kick(0.85, 50), [mische((klatsch(), 0, 0.8), (snare(0.14, 210, 0.7), 0, 0.5))], None, {"k": w, "s": {7: "....8.......8.88", 3: "....8.......8.6."}})
    P.spur("Rassel", P.schlag(s.r("5273527352735273"), [rassel(0.09), rassel(0.07)]), -33, "b", 0.06, lage=0.3)
    P.spur("Conga", P.gm("schlag", s.gmt("..5.6...5...7.8.", 62, (1, 2, 3)) + s.gmt("......7.......6.", 64, (1, 2, 3)) + s.gmt("7..5..7...5.7...", 77, (2, 3), v=70)), -26, "b", 0.15, lage=-0.3)
    P.spur("Tomwirbel", s.tomwirbel((1, 3)), -23, "b", 0.2); steigerung(s, (1,), -30)
    P.spur("Ukulele", P.gm(24, s.schlag((0, 1, 2, 3), "7...6.d...d.6.d.", 60, 77, 4, 92, 0.32, 0.013, {7: "7...6.d.7.d.7.7."})), -23, "a", 0.12, lage=-0.25, von=170, kurve=[(200, -2), (900, 0), (2500, 2), (9000, 1)])
    P.spur("Bass", P.gm(33, s.bass((0, 1, 2, 3), [(0, 1.3, "r", 9), (1.5, 0.45, "5", 7), (2, 0.9, "r", 8), (3, 0.4, "o", 7), (3.5, 0.4, "a", 7)])) * 0.9 + P.tupf(s.bass((0, 1, 2, 3), [(0, 1.3, "r", 9), (1.5, 0.45, "5", 7), (2, 0.9, "r", 8), (3, 0.4, "o", 7), (3.5, 0.4, "a", 7)]), lambda m, d: bass_syn(m, d, 420, 110, 0.1, 0.2, 1.1, 1.0)) * 0.10, -14.8, "a", 0.02, pump=0.25, w=False)
    P.spur("Marimba", P.gm(12, s.arp((1, 2, 3), [0, 2, 4, 3, 5, 4, 2, 3], 0.25, 60, 74, 0.3, "8..7..7.7..7..6.")), -25, "a", 0.18, 0.1, lage=0.35)
    P.spur("Akkordeon", P.gm(21, s.flaeche((1, 2, 3), 55, 72, 3, 70)), -30, "a", 0.25, pump=0.3, breit=1.4)
    P.spur("Pfeifen", linie(s.melodie((0, 3), 12), s.sek, P.n, pfeife, 0.05, 0.28), -18.5, "a", 0.3, 0.16, lage=0.05)
    P.spur("Steeldrum", P.gm(114, s.melodie((0,), 0, 70) + s.melodie((1,), 0, 104) + s.zweite((1, 3), 0, 74)), -18.5, "a", 0.25, 0.1, lage=0.1)
    P.spur("Glimmer", chor(s.melodie((1, 3), 0, 92), s.sek, P.n, LA, 5, 1.32), -18.5, "a", 0.32, 0.08)
    P.spur("Trompeten", P.gm(56, s.melodie((2,), 0, 100, 0.9) + s.zweite((2,), 0, 86, 0.9)), -17.5, "a", 0.25, 0.05, lage=-0.1)
    P.spur("Saxofon", P.gm(66, s.melodie((2,), -12, 88, 0.92) + s.zweite((3,), -12, 82)), -23, "a", 0.2, lage=0.15)
    P.spur("Bläserstoss", P.gm(61, s.schlag((3,), "......8.......8.", 58, 74, 3, 100, 0.28, 0.0, {7: "8..8..8.8......."})), -24, "a", 0.22)
    P.spur("Antwort", P.gm(114, s.antwort((0, 2, 3), 72, 78)), -25, "a", 0.3, 0.2, lage=0.4)
    P.spur("Chor", chor(s.flaeche((2,), 62, 79, 3, 80, 3.9), s.sek, P.n, ("", "u"), 2, 1.2, 0.9, 0.2), -27, "a", 0.4, pump=0.25)
    P.spur("Glocken", P.gm(9, [(s.o + t * 32 + j / 4, 0.5, h, 80) for t in range(4) for j, h in enumerate((84, 88, 91, 96))]), -31, "a", 0.4, 0.2)

def welt2(s, konz=False):
    """Neonstadt: Synthwave. Sägezahn, Saxofon, grosse Snare"""
    P = s.P; crash(s); tor = mische((snare(0.3, 175, 1.1), 0, 1), (klatsch(0.2), 0, 0.5)); nach = hall(tor, 1.1, 0.75, 7000); n = int(0.42 * SR); nach = nach[:n] * np.clip((n - np.arange(n)) / 900, 0, 1)[:, None]
    schlagwerk(s, "9...9...9...9..." if konz else "9...9...9...9..5", "....9.......9...", "7373737373737373", (-15, -17.5, -32), kick(1.1, 46), [nach], None, {"k": {7: "9...9...9...9.9."}, "s": {7: "....9.......9.79"}, "h": {3: "73737373737373a3".replace("a", "7")}}, snhall=0.1)
    P.spur("Offen", P.schlag(s.r("..7...7...7...7."), hut(0.13)), -32, "b", 0.06, lage=0.2); P.spur("Tomwirbel", s.tomwirbel((0, 1, 2, 3), (220, 170, 125, 85), "........9.98.999"), -20, "b", 0.35); steigerung(s, (0, 1, 2), -29)
    P.spur("Bass", P.tupf(s.bass((0, 1, 2, 3), [(i / 2, 0.42, "r" if i % 4 != 3 else "o", 9 if i % 2 == 0 else 7) for i in range(8)], 100, 28), lambda m, d: bass_syn(m, d, 1100, 160, 0.09, 0.7, 1.8, 0.9)), -14, "a", 0.03, pump=0.45, w=False)
    c = {}
    fl = lambda hell: lambda m, d: supersaw(m, d, hell, 0.05, 0.3, 5, 0.13, 0.95)
    P.spur("Fläche", P.tupf(s.flaeche((0, 1), 57, 76, 3, 80, 4.0), fl(1300)) + P.tupf(s.flaeche((2, 3), 57, 76, 3, 90, 4.0), fl(2600)), -23.5, "a", 0.3, pump=0.6, von=180)
    P.spur("Zupfer", P.tupf(s.arp((0, 1, 2, 3), [0, 1, 2, 3, 4, 3, 2, 1], 0.25, 69, 80, 0.3), lambda m, d: zupf(m, 0.32, 3600, 300, 0.07)), -26, "a", 0.15, 0.3, pump=0.3, lage=0.2)
    P.spur("Glockenton", P.tupf(s.melodie((0,), 0, 96), lambda m, d: zupf(m, max(0.5, d * 1.5), 5200, 500, 0.16, 0.3, "sq")), -18.5, "a", 0.3, 0.32)
    P.spur("Säge", linie(s.melodie((0,), 0, 70) + s.melodie((1, 3), 0, 100), s.sek, P.n, leadsaege, 0.055, 0.3), -17.5, "a", 0.26, 0.28)
    P.spur("Saxofon", P.gm(66, s.melodie((2,), 0, 108)), -16.5, "a", 0.32, 0.2, kurve=[(200, 0), (1200, 1), (3000, 2), (8000, -2)])
    P.spur("Zweite", linie(s.zweite((3,), 0, 90), s.sek, P.n, rechteck, 0.05, 0.2), -23, "a", 0.25, 0.15, lage=-0.3); P.spur("Zweite Sax", P.gm(65, s.zweite((2,), 0, 88)), -23, "a", 0.3, 0.1, lage=-0.25)
    P.spur("Stoss", P.tupf(s.schlag((1, 3), "..7..7....7..7..", 60, 79, 3, 90, 0.2, 0.0), lambda m, d: supersaw(m, 0.14, 4200, 0.003, 0.06, 5, 0.15, 0.9)), -25, "a", 0.22, 0.12, von=250)
    P.spur("Glimmer", chor(s.melodie((3,), 0, 90), s.sek, P.n, lambda a, d: ("", "o") if d >= 0.9 else ("d", "o"), 4, 1.3), -21, "a", 0.4, 0.15)
    P.spur("Chor", chor(s.flaeche((2,), 62, 79, 3, 80, 3.9), s.sek, P.n, ("", "a"), 2, 1.15, 0.9, 0.2), -27, "a", 0.45, pump=0.35)
    P.spur("Klavier", P.gm(5, s.schlag((0, 1), "8.....6...7.....", 57, 76, 4, 84, 0.6, 0.0)), -27, "a", 0.2, 0.1, lage=-0.2)

def welt3(s, konz=False):
    """Kristallhöhle: Kalimba, Vibrafon, Holzbläser, und der Berg klopft mit"""
    P = s.P; berg = hall(mische((tomm(62, 0.7), 0, 1), (q("impact-deep-soft"), 0, 0.5)), 1.8, 0.5, 3000); pick = [hall(mische((q("cinematic-metal-big", 2.6)[: int(0.5 * SR)], 0, 0.35), (inst(9, [(0, 0.4, h, 80)]), 0, 0.35)), 1.4, 0.4) for h in ("D6", "F6", "A6")]
    schlagwerk(s, "9.....7...6....." if not konz else "9..9..9...9.9...", "....7.......7...", "4364536443645364", (-16, -21, -32), kick(0.8, 45, 0.3), [mische((q("foley-wood-touch", 0.8), 0, 0.7), (snare(0.12, 230, 0.55), 0, 0.6))], [rassel(0.08), hut(0.025)], {"k": {7: "9.....7.9.7.7.7."}, "s": {7: "....7.....7.7.77"}}, 0.14)
    P.spur("Berg", P.schlag([(b + i % 4, 1 if i % 4 == 0 else 0.55) for _, t, i, b, _, _ in s.takte() for j in (0,)], berg), -21, "b", 0.4, w=False)
    P.spur("Zählen", P.schlag([(b + z, 0.9) for _, t, i, b, _, _ in s.takte() for z in range(t % 4 + 1)], pick), -28, "b", 0.4, 0.2, lage=0.3)
    P.spur("Holz", P.gm("schlag", s.gmt("7..6..5.7..6.5..", 76, (1, 2, 3), v=84) + s.gmt("..5...6...5...6.", 77, (1, 2, 3), v=80)), -29, "b", 0.2, lage=-0.35); P.spur("Tomwirbel", s.tomwirbel((1, 3), (150, 120, 92, 70), "..........9.9.99"), -22, "b", 0.4)
    P.spur("Bass", P.gm(32, s.bass((0, 1, 2, 3), [(0, 1.4, "r", 9), (1.5, 0.4, "o", 6), (2.5, 0.9, "5", 7), (3.5, 0.4, "a", 6)])) + 0.1 * P.tupf(s.bass((0, 1, 2, 3), [(0, 1.4, "r", 9), (2.5, 0.9, "5", 7)]), lambda m, d: bass_syn(m, d, 300, 90, 0.2, 0, 1, 1)), -14.5, "a", 0.05, w=False)
    P.spur("Ostinato", P.gm(12, s.arp((0, 1, 2, 3), [0, 2, 1, 2, 3, 2, 1, 2], 0.5, 57, 78, 0.5)), -25, "a", 0.25, 0.12, lage=-0.3)
    P.spur("Kalimba", P.gm(108, s.melodie((0, 3), 0, 104) + s.arp((1, 2), [0, 3, 1, 4, 2, 5, 3, 4], 0.25, 69, 56, 0.4, "6.5.6..56.5..6.5")), -19.5, "a", 0.3, 0.25, lage=0.12)
    P.spur("Celesta", P.gm(8, s.melodie((0,), 12, 84) + s.antwort((1, 2, 3), 81, 72, 1.5, 4, 0.25)), -23.5, "a", 0.35, 0.25, lage=0.3)
    P.spur("Vibrafon", P.gm(11, s.melodie((1,), 0, 100) + s.zweite((1, 3), 0, 76) + s.schlag((2,), "7.....7...7.....", 62, 79, 4, 70, 0.9)), -19, "a", 0.3, 0.12, lage=-0.1)
    P.spur("Flöte", P.gm(73, s.melodie((1, 3), 0, 96)), -20, "a", 0.35, 0.1, lage=0.15)
    P.spur("Klarinette", P.gm(71, s.melodie((2,), 0, 104)), -17.5, "a", 0.32, 0.1); P.spur("Fagott", P.gm(70, s.zweite((2,), -12, 92)), -21, "a", 0.3, lage=-0.25)
    P.spur("Zupfgeigen", P.gm(45, s.schlag((1, 2, 3), "..7...7...7...7.", 62, 81, 3, 92, 0.2)), -26, "a", 0.3, lage=0.25)
    P.spur("Kristall", P.gm(89, s.flaeche((0, 1, 2, 3), 57, 76, 3, 70, 4.0)), -30, "a", 0.4, breit=1.5, bis=4500); P.spur("Glimmer", chor(s.melodie((3,), 0, 90), s.sek, P.n, DU, 5, 1.35), -20, "a", 0.42, 0.15); P.spur("Chor", chor(s.flaeche((2, 3), 50, 67, 3, 80, 3.9), s.sek, P.n, ("", "o"), 2, 0.95, 0.9, 0.2), -28, "a", 0.5)

def welt4(s, konz=False):
    """Sturmhimmel: Gitarre, Blechflöte, Geige, Streicher und Hörner"""
    P = s.P; bod = [mische((tomm(82, 0.32), 0, 1), (q("impact-light-soft", 0.8), 0, 0.25)), mische((tomm(104, 0.2), 0, 0.7), (q("impact-light-soft", 1.1), 0, 0.2))]
    schlagwerk(s, "9.....9.9.....5." if not konz else "9...9...9...9...", "....8.......8...", "5353535353535353", (-16, -19.5, -33), kick(0.9, 48), [mische((klatsch(), 0, 0.9), (q("impact-light-firm", 0.9), 0, 0.4), (snare(0.16, 200, 0.6), 0, 0.4))], [rassel(0.08), rassel(0.06)], {"k": {7: "9.....9.9.9.9.9."}, "s": {7: "....8.....8.8.88"}})
    P.spur("Bodhran", P.schlag(s.r("9.66966.9.669667", (0, 1, 2, 3)), bod), -23, "b", 0.2, lage=-0.2); crash(s, (1, 2, 3), -28); P.spur("Schelle", P.gm("schlag", s.gmt("..5...7...5...7.", 54, (1, 2, 3), v=78)), -32, "b", 0.15, lage=0.3); steigerung(s, (1,), -30); P.spur("Tomwirbel", s.tomwirbel((1, 3), (160, 128, 100, 76), "......9.9.9.9999"), -22, "b", 0.3)
    P.spur("Pauke", P.gm(47, [(b, 1.5, 36 + (a[0] - 36) % 12, 104) for t0, t, i, b, a, _ in s.takte((2, 3)) if t % 2 == 0] + [(s.o + t0 * 32 + 30 + j / 8, 0.2, 40, 54 + 4 * j) for t0 in (1, 2) for j in range(16)]), -22, "b", 0.4, w=False)
    P.spur("Gitarre", P.gm(25, s.schlag((0, 1, 2, 3), "8..e6.e.8..e6.e6", 55, 77, 4, 90, 0.4, 0.010, {7: "8..e6.e.8.8.8.8."})), -23, "a", 0.12, lage=-0.3, von=140, kurve=[(200, -2), (3000, 2), (10000, 2)])
    P.spur("Gitarre zwei", P.gm(24, s.arp((0, 1, 2, 3), [0, 2, 1, 3, 2, 4, 3, 1], 0.25, 55, 66, 0.5, "8.67.68.67.68.66")), -26, "a", 0.18, lage=0.35)
    P.spur("Bass", P.gm(32, s.bass((0, 1, 2, 3), [(0, 1.4, "r", 9), (1.5, 0.45, "r", 6), (2, 0.95, "5", 7), (3, 0.9, "r", 7)])) + 0.1 * P.tupf(s.bass((0, 1, 2, 3), [(0, 1.4, "r", 9), (2, 0.95, "5", 7), (3, 0.9, "r", 7)]), lambda m, d: bass_syn(m, d, 380, 100, 0.15, 0, 1, 1)), -14.5, "a", 0.03, pump=0.15, w=False)
    P.spur("Blechflöte", P.gm(72, s.melodie((0, 1, 3), 0, 100)) * 0.6 + P.gm(74, s.melodie((0, 1, 3), 0, 96)), -18, "a", 0.32, 0.18, lage=0.08)
    P.spur("Geige", P.gm(110, s.zweite((1,), 0, 86) + s.melodie((3,), 0, 92)), -20.5, "a", 0.26, 0.08, lage=-0.25); P.spur("Geigenlauf", P.gm(110, s.antwort((0, 1, 3), 74, 84, 1.5, 4)), -24, "a", 0.3, 0.12, lage=0.3)
    P.spur("Streicher", P.gm(48, s.flaeche((1, 3), 55, 76, 3, 78)) + P.gm(48, s.melodie((2,), 0, 108, 1.0) + s.melodie((2,), -12, 92, 1.0) + s.flaeche((2,), 50, 67, 3, 74)), -19.5, "a", 0.38, breit=1.3)
    P.spur("Hörner", P.gm(60, s.zweite((2,), -12, 104) + s.melodie((3,), -12, 86)), -21, "a", 0.38, lage=-0.12); P.spur("Glimmer", chor(s.melodie((2, 3), 0, 92), s.sek, P.n, lambda a, d: ("", "a") if d >= 1.4 else ("l", "a"), 6, 1.25), -19.5, "a", 0.42, 0.12)
    P.spur("Chor", chor(s.flaeche((2, 3), 62, 79, 3, 80, 3.9), s.sek, P.n, ("", "a"), 2, 1.1, 0.95, 0.2), -27, "a", 0.5); P.spur("Harfe", P.gm(46, [(s.o + t * 32 + j / 8, 1.5, h, 70) for t in (0, 1, 2, 3) for j, h in enumerate((64, 67, 71, 74, 76, 79, 83, 86, 88))]), -28, "a", 0.45, 0.15)

def welt5(s, konz=False):
    """Herz der Nacht: hetzende Streicher, Cembalo, Chor, schwere Trommeln, eine Uhr"""
    P = s.P; gross = hall(mische((kick(1.4, 42, 0.5, 130), 0, 1), (q("cinematic-drum-big"), 0, 0.35)), 1.4, 0.35, 4000); hart = hall(mische((snare(0.26, 165, 1.0), 0, 1), (q("impact-heavy-hard", 1.1), 0, 0.4)), 1.2, 0.4, 7000)
    schlagwerk(s, "9..9..6.9....6.." if not konz else "9...9..69...9.7.", "....9.......9...", "6363736363637363", (-14.5, -17.5, -33), gross, [hart], None, {"k": {7: "9..9..9.9.9.9999", 3: "9..9..6.9.6..6.6"}, "s": {7: "....9.....7.9.99"}}, snhall=0.15)
    P.spur("Uhr", P.gm("schlag", s.gmt("8...6...8...6...", 76, v=84) + s.gmt("..5...5...5...5.", 77, v=70)), -29, "b", 0.25, 0.1, lage=0.4); P.spur("Taiko", P.gm(116, [(b + x, 0.8, 45 if y else 40, v) for _, t, i, b, _, _ in s.takte((1, 2, 3)) for x, y, v in ((0, 0, 112), (1.5, 1, 84), (2.5, 1, 92), (3.25, 1, 72), (3.5, 0, 100))]), -21, "b", 0.4, w=False); crash(s, (0, 1, 2, 3), -26); steigerung(s, (0, 1, 2), -28); P.spur("Tomwirbel", s.tomwirbel((0, 1, 2, 3), (140, 110, 84, 64), "......9.9.9.9999"), -20, "b", 0.4)
    P.spur("Bass", P.tupf(s.bass((0, 1, 2, 3), [(0, 0.7, "r", 9), (0.75, 0.7, "r", 8), (1.5, 0.45, "r", 7), (2, 0.7, "r", 9), (2.75, 0.45, "o", 7), (3.25, 0.7, "a", 7)], 100, 28), lambda m, d: bass_syn(m, d, 800, 120, 0.16, 0.8, 2.6, 0.8)), -14, "a", 0.04, pump=0.35, w=False)
    P.spur("Hetzstreicher", P.gm(48, s.arp((0, 1, 2, 3), [0, 0, 3, 0, 2, 0, 1, 0], 0.25, 60, 104, 0.16)) + 0.6 * P.gm(45, s.arp((0, 1, 2, 3), [0, 0, 3, 0, 2, 0, 1, 0], 0.25, 60, 96, 0.2)), -21, "a", 0.22, lage=-0.2, kurve=[(300, 0), (2500, 3), (8000, 2)])
    P.spur("Celli", P.gm(42, s.bass((1, 2, 3), [(i / 2, 0.3, "r" if i % 4 != 3 else "5", 9 if i % 2 == 0 else 7) for i in range(8)], 104, 40)), -23, "a", 0.2, lage=0.2)
    P.spur("Cembalo", P.gm(6, s.melodie((0,), 0, 108) + s.melodie((0,), -12, 80) + s.arp((2,), [0, 1, 2, 3, 4, 3, 2, 1], 0.25, 67, 64, 0.22)), -19, "a", 0.3, 0.14, lage=0.1); P.spur("Klarinette", P.gm(71, s.melodie((0,), -12, 84)), -24, "a", 0.3, lage=-0.3)
    P.spur("Spieldose", P.gm(10, s.antwort((0, 1, 2, 3), 84, 74, 1.5, 4, 0.25, False)), -26, "a", 0.45, 0.3, lage=0.35)
    P.spur("Geigen", P.gm(48, s.melodie((1, 3), 0, 112, 1.0) + s.melodie((1, 3), 12, 80, 1.0)), -18, "a", 0.34, breit=1.2); P.spur("Blech", P.gm(61, s.melodie((2,), -12, 112, 0.92) + s.zweite((2,), -12, 92, 0.92)), -18, "a", 0.32); P.spur("Posaunen", P.gm(57, s.schlag((1, 3), "9.....7.....7...", 43, 60, 3, 110, 0.35, 0.0, {7: "9.....7.9.9.9.9."})), -21, "a", 0.32, lage=0.1)
    P.spur("Männerchor", chor(s.flaeche((1, 2, 3), 48, 65, 3, 90, 3.9), s.sek, P.n, ("", "a"), 3, 0.86, 0.95, 0.25), -23, "a", 0.5); P.spur("Stimmen", chor(s.melodie((2, 3), 0, 92), s.sek, P.n, lambda a, d: ("d", "o") if d < 0.9 else ("", "a"), 6, 1.12), -19.5, "a", 0.45, 0.1); P.spur("Orgel", P.gm(19, s.flaeche((3,), 48, 67, 4, 84)), -26, "a", 0.4)

def welt6(s, konz=False):
    """Morgenrot: Klavier, Koto, Streicher, alle Glimmer singen"""
    P = s.P; crash(s); schlagwerk(s, "9...9...9...9..." if konz else "9.....7.9..6....", "....9.......9...", "5373537353735373", (-15.5, -18.5, -32), kick(0.9, 48), [mische((klatsch(), 0, 1), (snare(0.16, 200, 0.7), 0, 0.5), (q("click-clap-firm"), 0, 0.35))], None, {"k": {7: "9...9...9.9.9.9."}, "s": {7: "....9.......9.89", 3: "....9.......9.6."}})
    P.spur("Schelle", P.gm("schlag", s.gmt("4.6.4.7.4.6.4.7.", 54, (1, 2, 3), v=76)), -32, "b", 0.12, lage=0.3); P.spur("Schnipsen", P.schlag(s.r("..5.....5..5....", (0, 1)), q("click-snap-firm")), -30, "b", 0.25, 0.1, lage=-0.3); steigerung(s, (0, 1, 2), -29); P.spur("Tomwirbel", s.tomwirbel((1, 3)), -22, "b", 0.3)
    P.spur("Bass", P.gm(33, s.bass((0, 1, 2, 3), [(0, 1.3, "r", 9), (1.5, 0.9, "r", 7), (2.5, 0.45, "5", 7), (3, 0.45, "o", 8), (3.5, 0.4, "a", 6)])) + 0.12 * P.tupf(s.bass((0, 1, 2, 3), [(0, 1.3, "r", 9), (1.5, 0.9, "r", 7), (3, 0.45, "o", 8)]), lambda m, d: bass_syn(m, d, 520, 110, 0.12, 0.2, 1.2, 1)), -14.3, "a", 0.02, pump=0.3, w=False)
    P.spur("Klavier", P.gm(0, s.schlag((0, 1, 2, 3), "8..7..7.7..6..6.", 57, 77, 4, 88, 0.6, 0.004, {7: "8..7..7.8.8.8..."}) + [(b, 1.8, 41 + (a[0] - 41) % 12, 84) for _, t, i, b, a, _ in s.takte()]), -21, "a", 0.18, lage=-0.15)
    P.spur("Koto", P.gm(107, s.arp((0, 1, 2, 3), [0, 2, 3, 5, 4, 3, 2, 1], 0.25, 65, 72, 0.5, "7.67.76.7.67.767")), -25.5, "a", 0.28, 0.22, lage=0.35); P.spur("Glockenspiel", P.gm(9, s.antwort((0, 1, 2, 3), 84, 70)), -29, "a", 0.4, 0.2, lage=-0.3)
    P.spur("Glimmer", chor(s.melodie((0, 1, 3), 0, 96), s.sek, P.n, LA, 7, 1.34), -17, "a", 0.34, 0.12); P.spur("Glimmer zwei", chor(s.zweite((1, 3), 0, 84), s.sek, P.n, LA, 4, 1.22), -22, "a", 0.36)
    P.spur("Flöte", P.gm(73, s.melodie((0,), 0, 84) + s.melodie((3,), 12, 80)), -23, "a", 0.35, 0.12, lage=0.2); P.spur("Geigen", P.gm(48, s.flaeche((0,), 55, 74, 3, 66) + s.flaeche((1, 2, 3), 57, 77, 4, 80)), -23, "a", 0.36, pump=0.25, breit=1.4); P.spur("Geigenmelodie", P.gm(48, s.melodie((2, 3), 0, 104, 1.0) + s.melodie((2,), 12, 76, 1.0)), -19, "a", 0.34)
    P.spur("Trompeten", P.gm(56, s.melodie((2,), 0, 100, 0.92) + s.zweite((2,), 0, 88, 0.92)), -19, "a", 0.28, lage=-0.1); P.spur("Bläserstoss", P.gm(61, s.schlag((2, 3), "8.....8.....8...", 56, 74, 3, 98, 0.4, 0.0)), -24, "a", 0.28); P.spur("Leuchten", P.tupf(s.schlag((1, 3), "8..8..8.8..8..8.", 60, 81, 4, 90, 0.5, 0.0), lambda m, d: supersaw(m, 0.26, 3600, 0.008, 0.1, 5, 0.15, 0.95)), -23.5, "a", 0.25, pump=0.55, von=240)

def boss(s, konz=False):
    """Endgegner: Streicher im Laufschritt, verzerrte Gitarren, Blech, Chor"""
    P = s.P; gross = mische((kick(1.5, 45, 0.32), 0, 1), (q("cinematic-drum-big"), 0, 0.22)); hart = hall(mische((snare(0.24, 180, 1.15), 0, 1), (klatsch(), 0, 0.35), (q("impact-medium-hard"), 0, 0.3)), 0.9, 0.35, 8000)
    schlagwerk(s, "9.7.9..79.7.9.7.", "....9..3....9.35", "8484848484848484", (-14.5, -16.5, -31), gross, [hart], None, {"k": {3: "9.7.9..79.779977", 7: "9.9.9.9.99999999"}, "s": {7: "....9.....9.9999"}}, snhall=0.12); crash(s, (0, 1, 2, 3), -24); steigerung(s, (0, 1, 2), -27)
    P.spur("Taiko", P.gm(116, [(b + x, 0.8, h, v) for _, t, i, b, _, _ in s.takte() for x, h, v in ((0, 38, 118), (0.75, 45, 84), (1.5, 45, 92), (2, 38, 104), (2.75, 45, 84), (3.5, 43, 100))]), -20.5, "b", 0.35, w=False); P.spur("Tomwirbel", s.tomwirbel((0, 1, 2, 3), (170, 130, 98, 70), "........99999999"), -19, "b", 0.35)
    P.spur("Bass", P.tupf(s.bass((0, 1, 2, 3), [(i / 2, 0.4, "r", 9 if i % 2 == 0 else 8) for i in range(7)] + [(3.5, 0.4, "a", 8)], 100, 28), lambda m, d: bass_syn(m, d, 1200, 180, 0.12, 0.8, 3, 0.9)), -13.8, "a", 0.02, pump=0.35, w=False)
    git = [(b + x, d, h, 112) for _, t, i, b, a, _ in s.takte() for x, d in (((0, .4), (.5, .2), (.75, .2), (1, .4), (1.5, .2), (1.75, .2), (2, .4), (2.5, .4), (3, .2), (3.25, .2), (3.5, .4)) if t % 4 != 3 else ((0, 1.4), (1.5, 1.4), (3, .9))) for g in (38 + (a[0] - 38) % 12,) for h in (g, g + 7, g + 12)]
    for l in (-0.75, 0.75): P.spur("Gitarre", eq(zerre(norm(P.gm(30, git, wackel=0.01)), 2.2), [(70, -14), (110, 0), (400, -2), (900, -3), (2200, 3), (4200, 1), (6500, -14), (12000, -30)]), -23.5, "a", 0.06, lage=l)
    P.spur("Hetzstreicher", P.gm(48, s.arp((0, 1, 2, 3), [3, 2, 1, 2, 3, 2, 4, 2], 0.25, 62, 110, 0.16)), -22, "a", 0.2, kurve=[(300, 0), (2500, 3), (8000, 2)]); P.spur("Blech", P.gm(61, s.melodie((0, 1), -12, 116, 0.92) + s.zweite((1,), -12, 96, 0.92) + s.melodie((3,), -12, 116, 0.92)), -17, "a", 0.3); P.spur("Trompeten", P.gm(56, s.melodie((1, 3), 0, 104, 0.92)), -20, "a", 0.3, lage=0.15)
    P.spur("Säge", linie(s.melodie((0, 2, 3), 0, 96), s.sek, P.n, leadsaege, 0.05, 0.35), -20, "a", 0.24, 0.16); P.spur("Geigen", P.gm(48, s.melodie((2, 3), 0, 112, 1.0) + s.melodie((2,), 12, 84, 1.0)), -18.5, "a", 0.32); P.spur("Chor", chor(s.flaeche((0, 1, 2, 3), 50, 69, 3, 90, 1.9) + [(b + 2, d, h, v) for b, d, h, v in s.flaeche((0, 1, 2, 3), 50, 69, 3, 80, 1.8)], s.sek, P.n, ("d", "a"), 3, 0.92, 0.95, 0.2), -22, "a", 0.45); P.spur("Stimmen", chor(s.melodie((2, 3), 0, 92), s.sek, P.n, lambda a, d: ("d", "o") if d < 0.9 else ("d", "a"), 6, 1.12), -20, "a", 0.42)

LIED["truhe"] = {"A": "G G C D G C D G", "B": "Em C G D Em C D D", "leiter": [7, 9, 11, 2, 4], "name": "Haltet die Truhe!",
    "a": "B5:.5 B5:.25 C6:.25 D6:.5 B5:.5 G5:1 D5:1|G5:.5 A5:.5 B5:.5 G5:.5 D5:1 D5:1|E5:.5 G5:.5 C6:1 B5:.5 A5:.5 G5:1|F#5:.5 A5:.5 D6:1 C6:.5 A5:.5 F#5:1|B5:.5 B5:.25 C6:.25 D6:.5 B5:.5 G5:1 B5:1|C6:.5 B5:.5 A5:.5 G5:.5 E5:1 C6:1|A5:.5 D6:.5 C6:.5 A5:.5 F#5:1 A5:1|G5:1 G5:.5 B5:.5 G5:1 D5:1",
    "b": "E5:.5 G5:.5 B5:1 E6:1 B5:1|C6:1 G5:.5 E5:.5 C5:1 E5:1|D5:.5 G5:.5 B5:1 D6:1 B5:1|A5:1 F#5:.5 A5:.5 D6:2|E6:1 B5:.5 G5:.5 E5:1 G5:1|C6:.5 D6:.5 E6:1 C6:1 G5:1|A5:.5 B5:.5 C6:.5 A5:.5 F#5:1 A5:1|D6:1 D5:1 D6:.5 C6:.5 A5:.5 F#5:.5"}
def truhe(s, konz=False):
    """Truhenjagd: Banjo, Geige, Kazoo, Waschbrett"""
    P = s.P; crash(s, (0, 2), -28); schlagwerk(s, "9...9...9...9...", "..8...8...8...8.", "6474647464746474", (-16, -20, -32), kick(0.9, 52, 0.2), [mische((snare(0.1, 230, 0.8), 0, 0.8), (q("click-clap-medium"), 0, 0.3))], [rassel(0.05), rassel(0.04)], {"k": {7: "9...9...9.9.9..."}, "s": {7: "..8...8...8.8888"}})
    P.spur("Waschbrett", P.gm("schlag", s.gmt("7.567.567.567.56", 69, v=80) + s.gmt("....7.......7...", 56, (1, 3), v=70)), -29, "b", 0.08, lage=0.35); P.spur("Löffel", P.schlag(s.r("8..8..8.8..8.888", (1, 2, 3)), [q("foley-wood-touch", 1.5), q("foley-wood-touch", 1.7)]), -29, "b", 0.1, lage=-0.35)
    P.spur("Bass", P.gm(32, s.bass((0, 1, 2, 3), [(0, 0.45, "r", 9), (0.5, 0.45, "5", 8), (1, 0.45, "r", 8), (1.5, 0.45, "5", 8), (2, 0.45, "r", 9), (2.5, 0.45, "5", 8), (3, 0.45, "r", 8), (3.5, 0.4, "a", 8)])), -14.8, "a", 0.03, w=False)
    P.spur("Banjo", P.gm(105, s.arp((0, 1, 2, 3), [2, 4, 3, 5, 2, 4, 5, 3], 0.25, 55, 96, 0.3) + s.melodie((0, 1), 0, 108)), -19, "a", 0.1, lage=-0.2, kurve=[(150, -4), (1500, 0), (5000, -3)]); P.spur("Gitarre", P.gm(25, s.schlag((0, 1, 2, 3), "..8...8...8...8.", 57, 77, 4, 96, 0.14, 0.006)), -25, "a", 0.08, lage=0.3, von=160)
    P.spur("Kazoo", linie(s.melodie((1, 3), 0, 100), s.sek, P.n, kazoo, 0.05, 0.3, 6.2), -19.5, "a", 0.16, 0.06, lage=0.1); P.spur("Geige", P.gm(110, s.melodie((0,), 0, 74) + s.melodie((2, 3), 0, 108) + s.zweite((2,), 0, 90)), -18.5, "a", 0.18, lage=0.22); P.spur("Klimperklavier", P.gm(3, s.schlag((1, 2, 3), "..8...8...8...8.", 60, 79, 3, 88, 0.2) + s.antwort((1, 2, 3), 79, 88, 1.0, 4, 0.25, False)), -24, "a", 0.12, lage=-0.35)
    P.spur("Tuba", P.gm(58, s.bass((2, 3), [(0, 0.4, "r", 9), (1, 0.4, "5", 8), (2, 0.4, "r", 9), (3, 0.4, "5", 8)], 104, 33)), -21, "a", 0.1, w=False); P.spur("Glimmer", chor([(b, 0.35, h, v) for b, _, h, v in s.schlag((3,), "....8.......8...", 67, 84, 3, 96)], s.sek, P.n, ("h", "e"), 3, 1.3), -23, "a", 0.25)
KAPELLE = {"welt1": welt1, "welt2": welt2, "welt3": welt3, "welt4": welt4, "welt5": welt5, "welt6": welt6, "boss": boss, "truhe": truhe}
LAUT = {"boss": -15.5, "truhe": -16.5}
def fertig(name, teile, ziel=-16.5, rate="96k", einzeln=False, ueberhang=0.6, **k):
    """Meistern, pegeln, schreiben. Beide Schichten erhalten dieselbe Verstärkung"""
    teile, kurve = K.meister(teile, **k); summe = sum(teile.values()); g = 10 ** ((ziel - K.lautheit(summe)) / 20); m = int(ueberhang * SR)
    for sch, x in teile.items():
        y = x * g; y = np.vstack([y, y[:m]]) if m else y; K.schreib(y, os.path.join(ZIEL, name + ("" if einzeln else "-" + sch) + ".mp3"), rate if sch == "a" or einzeln else "80k")
    return summe * g, kurve
def bogen(s, x, db=(-2.6, -1.2, -0.4, 0.6)):
    """Spannungsbogen über die vier Teile; die Übergänge laufen über einen Schlag, auch von hinten nach vorn"""
    e = [(-1, db[3] if s.P.kreis else db[0])] + [(s.o + t * 32 + d, v) for t, v in enumerate(db) for d in (0, 31)] + [(s.P.schlaege + 9, db[3])]; b = np.arange(s.P.n) / SR / s.sek; return x * (10 ** (np.interp(b, [a for a, _ in e], [v for _, v in e]) / 20))[:, None]
def bericht(name, s, summe, kurve):
    t = K.terzen(summe); print(name, "Dauer", round(s.P.n / SR, 3), "| Terzen", " ".join("%d:%.0f" % (c, p - t[12][1]) for c, p in t[::3]), "| EQ", " ".join("%.0f" % v for _, v in kurve[::3]))
    if os.environ.get("SPUREN"): print("   " + " ".join("%s/%s %s(%s)" % z for z in s.P.bericht))
def schleife(name):
    s = Stueck(name, 112); KAPELLE[name](s); x, k = fertig(name, {"a": bogen(s, s.P.summe("a")), "b": bogen(s, s.P.summe("b"))}, LAUT.get(name, -16.5)); bericht(name, s, x, k); return round(s.P.n / SR, 5)
def konzert(nr):
    """Musiklevel: 128 Schläge pro Minute, vier Schläge Vorlauf, jeder Sprung bekommt einen Akzent"""
    name = "welt%d" % nr; s = Stueck(name, 128, 4, 4, False, rest=2.6, raumlaenge=1.6); P = s.P; KAPELLE[name](s, True)
    P.spur("Einzählen", P.schlag([(0, 0.8), (1, 0.8), (2, 0.8), (3, 0.9), (3.5, 0.7)], mische((q("foley-wood-touch", 1.4), 0, 0.9), (klatsch(), 0, 0.4)), 0), -19, "b", 0.15); a = akkord(s.namen[0]); P.spur("Schluss", P.schlag([(132, 1)], mische((becken(2.6), 0, 0.5), (kick(1.3, 45, 0.4), 0, 0.9), (inst(61, [(0, 1.6, 60 + (h - 60) % 12, 110) for h in a] + [(0, 1.6, 48 + a[0] % 12, 110)]), 0, 0.8), (inst(48, [(0, 2.2, 60 + (h - 60) % 12 + 12, 100) for h in a]), 0, 0.6)), 0), -17, "a", 0.4)
    hoch = {"S": mische((q("impact-medium-firm", 1.1), 0, 0.5), (hut(0.2), 0, 0.5), (q("whoosh-fast-medium", 1.4), 0, 0.25)), "D": mische((q("impact-light-firm", 1.4), 0, 0.6), (hut(0.15), 0, 0.5)), "s": mische((q("click-snap-firm"), 0, 0.7), (rassel(0.06), 0, 0.4)), "d": mische((q("whoosh-fast-hard", 1.5), 0, 0.5), (q("impact-light-hard"), 0, 0.5))}
    for art, x in hoch.items(): P.spur("Akzent " + art, P.schlag([(b, 1) for b, w, _ in TANZ[name] if w == art], x, 0, 0), {"S": -21, "D": -23, "s": -25, "d": -22}[art], "b", 0.15)
    x, k = fertig("konzert%d" % nr, {"a": bogen(s, P.summe("a") + P.summe("b"))}, -15.5, "112k", True, 0); bericht("konzert%d" % nr, s, x, k); return round(P.n / SR, 5)
# ---------- Musik zu Karte und Filmen ----------
def allein(name, s, laut=-17.5, rate="96k", ueberhang=0.6, extra=None):
    x = s.P.summe("a"); x = x if extra is None else extra(x); y, k = fertig(name, {"a": x}, laut, rate, True, ueberhang if s.P.kreis else 0); bericht(name, s, y, k); return round(s.P.n / SR, 5)
def karte():
    """Karte und Menü: das Thema ganz ruhig, mit E-Piano, Gitarre und Vibrafon"""
    s = Stueck("welt1", 92, form="AB", raumlaenge=1.5); P = s.P; T = (0, 1); k = s.r("8.....4.7..4....", T); P.kicks = [a for a, v in k if v > 0.6]
    P.spur("Bassdrum", P.schlag(k, kick(0.5, 48, 0.3)), -17, "a", 0.03, w=False); P.spur("Rand", P.schlag(s.r("....7.......7..2", T), mische((q("foley-wood-touch", 1.1), 0, 0.8), (snare(0.1, 220, 0.4), 0, 0.35))), -25, "a", 0.2); P.spur("Rassel", P.schlag(s.r("4.5.4.6.4.5.4.6.", T, swing=0.12), rassel(0.1)), -34, "a", 0.08, lage=0.3)
    P.spur("Bass", P.gm(32, s.bass(T, [(0, 1.8, "r", 9), (2, 1.4, "5", 7), (3.5, 0.4, "a", 6)])), -15.5, "a", 0.04, w=False); P.spur("E-Piano", P.gm(4, s.schlag(T, "8.....5...6.....", 57, 76, 4, 78, 1.1, 0.01)), -22, "a", 0.22, lage=-0.12, pump=0.2); P.spur("Gitarre", P.gm(24, s.arp(T, [0, 2, 3, 4, 3, 2, 4, 3], 0.5, 60, 74, 0.8)), -23.5, "a", 0.2, 0.12, lage=0.3)
    P.spur("Vibrafon", P.gm(11, s.melodie((0,), 0, 94)), -19, "a", 0.32, 0.2); P.spur("Pfeifen", linie(s.melodie((1,), 0, 90), s.sek, P.n, pfeife, 0.06, 0.3), -20, "a", 0.35, 0.2, lage=0.1); P.spur("Summen", chor(s.zweite((0, 1), 0, 80), s.sek, P.n, ("m", "u"), 4, 1.25), -25, "a", 0.4, 0.1); P.spur("Fläche", P.gm(89, s.flaeche(T, 57, 76, 3, 70)), -29, "a", 0.4, breit=1.5, pump=0.25); P.spur("Glocken", P.gm(9, s.antwort(T, 84, 60)), -31, "a", 0.45, 0.3, lage=-0.3)
    return allein("karte", s, -18)
def vorspann():
    """Vor der Dunkelheit: Spieldose, Harfe, Streicher, summende Glimmer"""
    s = Stueck("welt1", 84, form="A", raumlaenge=2.2); P = s.P; T = (0,); P.spur("Spieldose", P.gm(10, s.melodie(T, 12, 92)), -18.5, "a", 0.4, 0.2); P.spur("Harfe", P.gm(46, s.arp(T, [0, 2, 3, 4, 5, 4, 3, 2], 0.5, 48, 78, 1.2)), -21, "a", 0.35, lage=-0.2)
    P.spur("Streicher", P.gm(48, s.flaeche(T, 55, 74, 3, 66)), -23, "a", 0.45, breit=1.4); P.spur("Bass", P.gm(43, s.bass(T, [(0, 3.9, "r", 8)], 84, 33)), -19, "a", 0.2, w=False); P.spur("Glimmer", chor(s.melodie(T, 0, 84), s.sek, P.n, ("n", "u"), 6, 1.32), -21.5, "a", 0.45, 0.1); P.spur("Glocken", P.gm(9, s.antwort(T, 84, 64)), -29, "a", 0.5, 0.3, lage=0.3)
    return allein("vorspann", s, -19)
def dunkel():
    """Etwas kommt: tiefe Streicher, Herzschlag, flüsternder Chor"""
    P = Pult(60, 16, True, raumlaenge=2.8); s = type("S", (), {"P": P, "sek": 1.0, "o": 0})(); n = P.n; t = np.arange(n) / SR; f = 73.4
    d = sum(np.sin(2 * np.pi * np.round(f * k * (1 + x) * 16) / 16 * t + k) / k ** 1.3 for k in range(1, 9) for x in (-0.004, 0.0, 0.004)) * (0.7 + 0.3 * np.sin(2 * np.pi * t / 8)); P.spur("Brummen", st(zerre(d * 0.3, 1.5)), -18, "a", 0.3, w=False, bis=900)
    P.spur("Zittern", P.gm(44, [(0, 8.1, 38, 88), (0, 8.1, 45, 80), (8, 8.1, 39, 92), (8, 8.1, 46, 84), (4, 4, 50, 70), (12, 4, 51, 78)]), -20, "a", 0.4); P.spur("Chor", chor([(0, 7.8, 62, 80), (0, 7.8, 63, 70), (8, 7.8, 60, 80), (8, 7.8, 66, 70), (4, 3.8, 69, 64)], 1.0, n, ("", "u"), 4, 0.95, 0.95, 0.35), -24, "a", 0.6)
    P.spur("Herz", P.schlag([(b + x, v) for b in range(0, 16, 2) for x, v in ((0, 1), (0.32, 0.7))], kick(0.4, 40, 0.4, 90), 0.05), -17, "a", 0.15, w=False); P.spur("Metall", P.schlag([(3.4, 0.8), (7.2, 0.6), (11.3, 1), (14.6, 0.7)], [filt(q("cinematic-metal-big", r), 200, 3500) for r in (0.5, 0.7, 0.42)]), -29, "a", 0.6, 0.3, lage=0.3); P.spur("Spieldose", P.gm(10, [(b, 1, h, 62) for b, h in ((1.5, 86), (5.5, 87), (6, 81), (9.5, 86), (13.5, 80), (14, 87))]), -30, "a", 0.6, 0.4, lage=-0.3)
    return allein("dunkel", s, -19)
def hoffnung():
    """Die Spur aus Funken: ein aufsteigender Bogen, der in das erste Gebiet führt"""
    P = Pult(112, 10, False, rest=2.5, raumlaenge=2.2); s = type("S", (), {"P": P, "sek": 60 / 112, "o": 0})(); l = [67, 71, 74, 79, 83, 86, 91, 95]; P.spur("Harfe", P.gm(46, [(i * 0.5, 2, h, 74 + 4 * i) for i, h in enumerate(l)] + [(4 + i * 0.25, 1.5, h, 70 + 2 * i) for i, h in enumerate([67, 71, 74, 77, 79, 83, 86, 89, 91, 95, 98, 101, 103, 107])]), -19, "a", 0.4, 0.15)
    P.spur("Celesta", P.gm(8, [(1 + i, 1.2, h, 88) for i, h in enumerate((79, 83, 86, 91, 89, 86, 83))]), -21, "a", 0.45, 0.2, lage=0.2); P.spur("Streicher", P.gm(48, [(0, 8, 55, 50), (0, 8, 62, 54), (2, 6, 67, 60), (4, 4, 71, 74), (6, 2, 77, 90)]), -20, "a", 0.4); P.spur("Glimmer", chor([(4, 1, 79, 70), (5, 1, 83, 80), (6, 2, 86, 94)], 60 / 112, P.n, ("", "a"), 6, 1.32, kreis=False), -21, "a", 0.45); P.spur("Anlauf", P.schlag([(4, 1)], anstieg(4 * 60 / 112), 0, 0), -27, "a", 0.2)
    return allein("hoffnung", s, -18.5)
def tunnel():
    """Sprung ins nächste Gebiet: alles steigt, dann der Einschlag"""
    P = Pult(120, 6.2, False, rest=2.6, raumlaenge=2.4); s = type("S", (), {"P": P, "sek": 0.5, "o": 0})(); n = P.n; t = np.arange(n) / SR; e = np.clip(t / 3.05, 0, 1); f = 110 * 2 ** (e ** 1.5 * 2); y = (K.welle(f, n, 500 + 7000 * e ** 2, "saw", 0.4, 40) + K.welle(f * 1.5, n, 500 + 7000 * e ** 2, "saw", 0.4, 40) * 0.6 + K.welle(f * 1.007, n, 500 + 7000 * e ** 2, "saw", 0.4, 40)) * (0.15 + 0.85 * e) * (t < 3.05); P.spur("Säge", st(y), -20, "a", 0.3, 0.2)
    P.spur("Lauf", P.gm(48, [(i * 0.25, 0.25, 55 + [0, 2, 4, 5, 7, 9, 11][i % 7] + 12 * (i // 7), 70 + 2 * i) for i in range(24)]), -19.5, "a", 0.35); P.spur("Pauke", P.gm(47, [(i * 0.125, 0.2, 43, 40 + 1.7 * i) for i in range(48)]), -20, "a", 0.3, w=False); P.spur("Chor", chor([(0, 3, 67, 60), (0, 3, 74, 60), (3, 3, 71, 84), (3, 3, 79, 90)], 0.5, n, ("", "a"), 6, 1.2, kreis=False), -20, "a", 0.5)
    P.spur("Trommeln", P.schlag([(i * 0.5, 0.4 + 0.05 * i) for i in range(12)], mische((tomm(100, 0.3), 0, 1), (klatsch(), 0, 0.3))), -22, "a", 0.3); P.spur("Einschlag", P.schlag([(6.15, 1)], mische((q("cinematic-slam-big"), 0, 0.8), (kick(1.5, 40, 0.8, 120), 0, 0.8), (becken(2.4), 0, 0.5)), 0, 0), -14, "a", 0.3, w=False); P.spur("Anlauf", P.schlag([(0, 1)], anstieg(3.05, 200, 12000), 0, 0), -23, "a", 0.15)
    return allein("tunnel", s, -16)
def sieg():
    """Geschafft: Blaskapelle mit dem Thema, Klatschen, alle singen"""
    s = Stueck("welt1", 126, form="AB"); P = s.P; T = (0, 1); k = s.r("9...8...9...8...", T); P.kicks = [a for a, _ in k]; P.spur("Bassdrum", P.schlag(k, kick(0.9, 50)), -14.5, "a", 0.04, w=False); P.spur("Klatschen", P.schlag(s.r("....9.......9...", T, {7: "....9.....9.9.99", 3: "....9.......9.9."}), [mische((klatsch(), 0, 1), (q("click-clap-firm"), 0.004, 0.5), (snare(0.15), 0, 0.4))]), -18.5, "a", 0.2); P.spur("Marsch", P.gm("schlag", s.gmt("7.565.567.565656", 38, T, v=74)), -27, "a", 0.15, lage=0.2); P.spur("Schelle", P.gm("schlag", s.gmt("5.7.5.7.5.7.5.7.", 54, T, v=84)), -30, "a", 0.1, lage=-0.3); P.spur("Becken", P.schlag([(0, 1), (16, 0.7), (32, 1), (48, 0.7)], becken()), -26, "a", 0.3)
    P.spur("Tuba", P.gm(58, s.bass(T, [(0, 0.8, "r", 9), (1, 0.6, "5", 7), (2, 0.8, "r", 9), (3, 0.45, "5", 7), (3.5, 0.4, "a", 7)], 108, 33)), -15.5, "a", 0.08, w=False); P.spur("Ukulele", P.gm(24, s.schlag(T, "..8...8...8...8.", 60, 77, 4, 96, 0.2)), -24, "a", 0.12, lage=0.3); P.spur("Trompeten", P.gm(56, s.melodie(T, 0, 110, 0.9) + s.zweite(T, 0, 92, 0.9)), -17, "a", 0.24); P.spur("Blech", P.gm(61, s.schlag(T, "8..8....8..8....", 55, 74, 3, 104, 0.3, 0.0)), -23, "a", 0.22, lage=-0.15)
    P.spur("Glimmer", chor(s.melodie(T, 0, 94), s.sek, P.n, LA, 7, 1.33), -18, "a", 0.32, 0.06); P.spur("Klarinette", P.gm(71, s.antwort(T, 79, 96, 1.0, 4)), -23, "a", 0.25, lage=0.3); P.spur("Glocken", P.gm(9, s.melodie((1,), 12, 80)), -28, "a", 0.35); return allein("sieg", s, -16)
def ende():
    """Schlussfilme: das letzte Lied, erst Klavier, dann alle"""
    s = Stueck("welt6", 80, form="AB", raumlaenge=2.4); P = s.P; P.spur("Klavier", P.gm(0, s.melodie((0,), 0, 88) + s.arp((0, 1), [0, 2, 3, 4, 5, 4, 3, 2], 0.5, 53, 66, 0.9) + [(b, 3.8, 41 + (a[0] - 41) % 12, 76) for _, t, i, b, a, _ in s.takte((0, 1))]), -19.5, "a", 0.28); P.spur("Cello", P.gm(42, s.zweite((0, 1), -12, 84)), -22.5, "a", 0.35, lage=-0.2)
    P.spur("Streicher", P.gm(48, s.flaeche((0,), 55, 74, 3, 60) + s.flaeche((1,), 53, 77, 4, 86) + s.melodie((1,), 12, 84, 1.0)), -20, "a", 0.42, breit=1.3); P.spur("Glimmer", chor(s.melodie((0,), 0, 74) + s.melodie((1,), 0, 96), s.sek, P.n, lambda a, d: ("l", "a") if d >= 0.9 else ("n", "a"), 8, 1.3), -19, "a", 0.42, 0.08); P.spur("Hörner", P.gm(60, s.zweite((1,), -12, 88)), -23, "a", 0.4); P.spur("Bass", P.gm(43, s.bass((0, 1), [(0, 3.9, "r", 8)], 90, 29)), -17, "a", 0.15, w=False)
    P.spur("Harfe", P.gm(46, s.antwort((0, 1), 77, 76, 1.0, 6, 0.25)), -26, "a", 0.45, 0.2, lage=0.3); P.spur("Trommel", P.schlag(s.r("8.......6.......", (1,)), hall(kick(0.6, 46, 0.4), 1.6, 0.4)), -19, "a", 0.3, w=False); P.spur("Becken", P.schlag([(30, 1)], anstieg(2 * s.sek, 1500, 11000), 0, 0), -28, "a", 0.3); return allein("ende", s, -18)
FILM = {"karte": karte, "vorspann": vorspann, "dunkel": dunkel, "hoffnung": hoffnung, "tunnel": tunnel, "sieg": sieg, "ende": ende}
# ---------- Geräusche: eine Datei, viele Ausschnitte ----------
def geraeusche():
    import geraeusche as G
    E, schleife = G.alles(); ruhe = int(0.06 * SR); t = ruhe; teile = [np.zeros(ruhe)]; plan = {}
    for n, x in E.items(): plan[n] = [round(t / SR, 4), round(len(x) / SR, 4)]; teile += [x, np.zeros(ruhe)]; t += len(x) + ruhe
    for n, a, d in schleife: plan[n] = [round(plan[n][0] + a, 4), round(d, 5)]
    y = np.concatenate(teile); K.schreib(np.stack([y, y], 1), os.path.join(ZIEL, "effekte.mp3"), "72k", 1, 0.97)
    for nr in range(1, 7): u = G.umwelt(nr); K.schreib(np.vstack([u, u[: int(0.6 * SR)]]), os.path.join(ZIEL, "umwelt%d.mp3" % nr), "64k")
    dauer = {"umwelt": G.UM}
    for n in sorted(KAPELLE): dauer[n] = round(128 * 60 / 112, 5)
    dauer.update(karte=round(64 * 60 / 92, 5), vorspann=round(32 * 60 / 84, 5), dunkel=16, sieg=round(64 * 60 / 126, 5), ende=round(64 * 60 / 80, 5))
    json.dump({"plan": plan, "schleife": [n for n, _, _ in schleife], "dauer": dauer}, open(os.path.join(HIER, "../../js/neon-jump/klangplan.json"), "w"), separators=(",", ":")); f = os.path.join(HIER, "../../js/neon-jump/klangplan"); d = open(f + ".json").read(); os.unlink(f + ".json")
    open(f + ".js", "w").write("/* erzeugt von spiele-dev/neon-jump/ton-bauen.py: Beginn und Dauer jedes Geräuschs in effekte.mp3, Schleifenlängen der Musik */\n(function (r) { \"use strict\"; r.JumpKlangplan = " + d + "; })(window);\n"); print(len(plan), "Geräusche", round(t / SR, 1), "s")
if __name__ == "__main__":
    if WAS[0] == "geraeusche": geraeusche()
    if WAS[0] == "musik":
        for n in WAS[1:]:
            if n in KAPELLE: print(json.dumps({n: schleife(n)}))
            elif n.startswith("konzert"): print(json.dumps({n: konzert(int(n[-1]))}))
            else: print(json.dumps({n: FILM[n]()}))
