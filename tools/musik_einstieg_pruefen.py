#!/usr/bin/env python3
"""musik_einstieg_pruefen.py — liegt der erste starke Akzent nach dem Musik-Einstieg bei 0,8–3,0 s? (15.12.2026)

Befund Musik-Workflow 15.12.: Zuschauer gehen im Median nach 1,8 s; erfolgreiche Reels setzen den ersten starken
Akzent bei 1–3 s (mit der Produktenthüllung), Musik ab 0 s, hartes Ende. Die gespeicherten Einstiege
(automation/music/_einstiege.json, _fenster.json) wurden bisher nur nach RMS-Energie gewählt — wo im Fenster der
stärkste Schlag liegt, prüfte niemand.

Messung je Einstieg s:
  · Onset-Hüllkurve (librosa.onset.onset_strength, hop 512 @ 22,05 kHz ≈ 23 ms) über das GANZE Stück
  · Akzent = Zeitpunkt des Onset-Maximums in [s, s + HORIZONT] (HORIZONT = 6 s), relativ zu s
  · ok, wenn 0,8 ≤ Akzent ≤ 3,0 s; sonst «zu früh» / «zu spät»
Verschieben (nur mit --schreiben wirksam): neuer Start s' möglichst nah an s (≤ MAX_VERSCHIEBUNG), Akzent in einem
Kernbereich (erst 1,2–2,6 s, dann 1,0–2,8, zuletzt 0,8–3,0 — Spielraum für das Beat-Einrasten in schnitt.py, das den
Einstieg bis zu einem halben Schlag verschiebt), Abstände bleiben: Fenster ≥ 9 s (musik_wahl.FENSTER_ABSTAND),
Einstiege ≥ 3 s (einstiege.py); s' ≥ 0, und s' + REEL ≤ Dauer, sofern das vorher galt. Reihenfolge der Listen
bleibt (Rotation/Rang). Gesperrte Stücke (_gesperrt.txt) werden nicht angefasst.
BPM wird gemessen (librosa.beat.beat_track), nicht aus CREDITS.txt gelesen (dort widersprüchlich).

  python3 tools/musik_einstieg_pruefen.py                 # nur messen (vorher/nachher-Vorschau)
  python3 tools/musik_einstieg_pruefen.py --schreiben     # Sicherung nach dropship/, dann JSON ändern
  python3 tools/musik_einstieg_pruefen.py --selbsttest    # künstliche Signale + Mutanten (müssen rot werden)
  [--json PFAD]  Messbericht als JSON
Stücke, die schnitt.py nimmt: Kandidaten auf dessen Schlagraster (beat_raster), und der Akzent muss auch NACH dem
Einrasten 0,8–3,0 s ergeben (Gegenprobe vorher/nachher wird immer gedruckt). Andere (CC BY): librosa-Beats.
"""
import json, os, shutil, subprocess, sys, datetime as dt
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUSIK = os.path.join(REPO, "automation", "music")
SR, HOP = 22050, 512
HORIZONT = 6.0
OK_VON, OK_BIS = 0.8, 3.0
KERNE = [(1.2, 2.6), (1.0, 2.8), (OK_VON, OK_BIS)]
MAX_VERSCHIEBUNG = 8.0
SCHRITT = 0.05
REEL = 12.0
ABSTAND = {"fenster": 9.0, "einstiege": 3.0}
ANSCHNITT, ANSCHNITT_ANTEIL = 0.3, 0.6
ENERGIE_MIN = 0.85


def lade(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def huelle(y):
    import librosa
    return librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP)


def akzent(env, s, horizont=HORIZONT):
    """Sekunden vom Einstieg s bis zum Onset-Maximum in [s, s+horizont]. None, wenn das Fenster leer ist."""
    a = int(round(s * SR / HOP))
    b = int(round((s + horizont) * SR / HOP))
    a, b = max(a, 0), min(b, len(env))
    if b <= a:
        return None
    i = a + int(np.argmax(env[a:b]))
    return round(i * HOP / SR - s, 3)


def urteil(rel):
    if rel is None:
        return "leer"
    if rel < OK_VON:
        return "zu früh"
    if rel > OK_BIS:
        return "zu spät"
    return "ok"


def _anschnitt(env, t, rel):
    """True, wenn in den ANSCHNITT s vor dem Start ein Schlag liegt, der ≥ ANSCHNITT_ANTEIL des Akzents erreicht
    (die Musik begänne dann im Ausklang eines Schlags)."""
    a = max(0, int(round((t - ANSCHNITT) * SR / HOP)))
    b = max(0, int(round(t * SR / HOP)))
    if b <= a:
        return False
    i = int(round((t + rel) * SR / HOP))
    spitze = float(env[min(i, len(env) - 1)])
    return float(env[a:b].max()) >= ANSCHNITT_ANTEIL * spitze


def verschiebe(env, s, andere, abstand, dauer, reel=REEL, akzent_fn=None, raster=None, anschnitt_fn=None, pruef_fn=None, energie_fn=None):
    """Neuer Start nahe s mit Akzent im Kernbereich; None, wenn keiner passt.
    raster: erlaubte Startzeiten (gemessene Beats), damit schnitt.py beim Einrasten auf den Schlag den Start kaum
    verschiebt; ohne raster ein 0,05-s-Gitter. pruef_fn(t) → Akzent nach dem Einrasten durch schnitt.py (muss
    ebenfalls 0,8–3,0 s ergeben). energie_fn(t) → mittlere RMS des Reel-Fensters ab t; der neue Start muss
    ≥ ENERGIE_MIN der alten Fensterenergie behalten (der Einstieg war nach Energie gewählt)."""
    akzent_fn = akzent_fn or akzent
    anschnitt_fn = anschnitt_fn or _anschnitt
    obergrenze = dauer - reel if s + reel <= dauer else max(s, 0.0)
    if raster is None:
        zeiten = [round(s + float(k), 2) for k in np.arange(-MAX_VERSCHIEBUNG, MAX_VERSCHIEBUNG + 1e-9, SCHRITT)]
    else:
        zeiten = [round(float(r), 2) for r in raster if abs(r - s) <= MAX_VERSCHIEBUNG]
    kands = []
    for t in zeiten:
        if t < 0 or t > obergrenze + 1e-9:
            continue
        if any(abs(t - o) < abstand - 1e-9 for o in andere):
            continue
        r = akzent_fn(env, t)
        if r is None or anschnitt_fn(env, t, r):
            continue
        if energie_fn is not None and energie_fn(t) < ENERGIE_MIN * energie_fn(s):
            continue
        kands.append((t, r))
    for lo, hi in KERNE:
        gut = sorted((abs(t - s), abs(r - 1.8), t, r) for t, r in kands if lo <= r <= hi)
        for _, _, t, r in gut[:40]:
            if pruef_fn is None or urteil(pruef_fn(t)) == "ok":
                return t, r
    return None


def beats(y):
    """Gemessenes Tempo und Beat-Zeiten (librosa) — nicht aus CREDITS.txt."""
    import librosa
    tempo, bt = librosa.beat.beat_track(y=y, sr=SR, hop_length=HOP, units="time")
    return round(float(np.atleast_1d(tempo)[0]), 1), [float(x) for x in bt]


def gesperrt():
    p = os.path.join(MUSIK, "_gesperrt.txt")
    out = set()
    for z in open(p, encoding="utf-8"):
        z = z.strip()
        if z and not z.startswith("#"):
            out.add(z.split("\t")[0].strip())
    return out


def bearbeite_liste(env, starts, abstand, dauer, akzent_fn=None, raster_fn=None, pruef_fn=None, energie_fn=None):
    """Gibt [(alt, rel_alt, neu, rel_neu, status)] zurück; Reihenfolge bleibt, Abstände gegen die übrigen Starts."""
    akzent_fn = akzent_fn or akzent
    neu = list(starts)
    zeilen = []
    for i, s in enumerate(starts):
        r = akzent_fn(env, s)
        u = urteil(r)
        if u == "ok" and pruef_fn is not None:
            u2 = urteil(pruef_fn(s))
            if u2 != "ok":
                u = "eingerastet " + u2
        if u == "ok":
            zeilen.append((s, r, s, r, "ok"))
            continue
        andere = [x for j, x in enumerate(neu) if j != i]
        v = verschiebe(env, s, andere, abstand, dauer, akzent_fn=akzent_fn,
                       raster=raster_fn(s) if raster_fn else None, pruef_fn=pruef_fn, energie_fn=energie_fn)
        if v is None:
            zeilen.append((s, r, s, r, u + " · nicht verschiebbar"))
            continue
        neu[i] = v[0]
        zeilen.append((s, r, v[0], v[1], u + " → verschoben"))
    return neu, zeilen


# ---------------------------------------------------------------- Selbsttest
def _signal(akzente, dauer=20.0, grund=0.0, seed=1):
    """Stille (oder leises Rauschen) + kurze laute Klicks (Akzente) an den Zeitpunkten in akzente (s, Stärke)."""
    rng = np.random.default_rng(seed)
    y = (rng.standard_normal(int(dauer * SR)) * grund).astype(np.float32)
    n = int(0.03 * SR)
    klick = np.hanning(n) * np.sin(2 * np.pi * 1000 * np.arange(n) / SR)
    for t, a in akzente:
        i = int(t * SR)
        y[i:i + n] += (a * klick).astype(np.float32)
    return y


def _faelle(akzent_fn, urteil_fn, verschiebe_fn):
    f = []
    env5 = huelle(_signal([(5.0, 1.0)]))
    f.append(("Akzent bei 5 s ab Einstieg 0 = zu spät", urteil_fn(akzent_fn(env5, 0.0)) == "zu spät"))
    env2 = huelle(_signal([(2.0, 1.0)]))
    r2 = akzent_fn(env2, 0.0)
    f.append(("Akzent bei 2 s = ok", urteil_fn(r2) == "ok" and abs(r2 - 2.0) < 0.06))
    f.append(("Einstieg 3 s, Akzent bei 5 s → 2 s relativ = ok", urteil_fn(akzent_fn(env5, 3.0)) == "ok"))
    env0 = huelle(_signal([(0.2, 1.0), (10.0, 0.3)]))
    f.append(("Akzent bei 0,2 s = zu früh", urteil_fn(akzent_fn(env0, 0.0)) == "zu früh"))
    # Verschieben (stilles Signal, damit nur der Klick zählt): Akzent bei 5 s, Einstieg 0 (rel 5) → kleinste
    # Verschiebung mit Akzent im Kern 1,2–2,6 s = Start 2,4 (Akzent 2,6)
    envv = huelle(_signal([(5.0, 1.0)], dauer=30.0, grund=0.0))
    v = verschiebe_fn(envv, 0.0, [], 9.0, 30.0)
    f.append(("Verschieben: Akzent landet bei 1,2–2,6 s, kleinste Verschiebung",
              v is not None and 1.2 <= v[1] <= 2.6 and abs(v[0] + v[1] - 5.0) < 0.06 and abs(v[0] - 2.4) < 0.06))
    # Abstand: Nachbarfenster bei 11,2 s erlaubt nur Starts ≤ 2,2 → Kern 1,0–2,8 (Start 2,2, Akzent 2,8)
    v2 = verschiebe_fn(envv, 0.0, [11.2], 9.0, 30.0)
    f.append(("Abstand ≥ 9 s zum Nachbarfenster bleibt", v2 is not None and v2[0] <= 2.2 + 1e-9 and v2[1] <= 3.0))
    # Ende: einziger Akzent bei 15,5 s, Dauer 22, REEL 12 → Start ≤ 10 nötig, dort kein Akzent → nicht verschiebbar
    env_end = huelle(_signal([(15.5, 1.0)], dauer=22.0, grund=0.0))
    v3 = verschiebe_fn(env_end, 5.0, [], 9.0, 22.0)
    f.append(("Start + REEL ≤ Dauer bleibt (sonst nicht verschiebbar)", v3 is None))
    # Anschnitt: starker Schlag bei 2,35 s, Akzent bei 5 s → Start 2,4 läge im Ausklang des Schlags → erst ab 2,65
    enva = huelle(_signal([(2.35, 0.6), (5.0, 1.0)], dauer=30.0, grund=0.0))
    v4 = verschiebe_fn(enva, 0.0, [], 9.0, 30.0)
    f.append(("kein Start im Ausklang eines Schlags (≥ 0,3 s danach)", v4 is not None and v4[0] >= 2.6 and v4[1] <= 3.0))
    # Raster: nur gemessene Beat-Zeiten sind erlaubte Starts
    rast = [0.5 * k for k in range(60)]
    v5 = verschiebe_fn(envv, 0.0, [], 9.0, 30.0, raster=rast)
    f.append(("Start liegt auf dem Beat-Raster", v5 is not None and min(abs(v5[0] - r) for r in rast) < 1e-6
              and 1.2 <= v5[1] <= 2.6))
    # Einrasten: verschiebt das Einrasten (schnitt.py) den Akzent um +1,5 s, muss der gewählte Start das aushalten
    v6 = verschiebe_fn(envv, 0.0, [], 9.0, 30.0, pruef_fn=lambda t: akzent_fn(envv, t) + 1.5)
    f.append(("Akzent bleibt auch nach dem Einrasten 0,8–3,0 s", v6 is not None and v6[1] + 1.5 <= 3.0 + 1e-6))
    # Energie: Fenster ab 2,4 hat (gespielt) nur 50 % der alten Energie, ab 3,0 genug → 3,0 oder später
    v7 = verschiebe_fn(envv, 0.0, [], 9.0, 30.0, energie_fn=lambda t: 1.0 if t == 0.0 or t >= 3.0 else 0.5)
    f.append(("neuer Start behält ≥ 85 % der Fensterenergie", v7 is not None and v7[0] >= 3.0))
    return f


def selbsttest():
    print("SELBSTTEST musik_einstieg_pruefen")
    rot = 0
    for name, ok in _faelle(akzent, urteil, verschiebe):
        print(f"  {'OK ' if ok else 'ROT'}  {name}")
        rot += not ok
    if rot:
        print(f"ERGEBNIS: ROT ({rot} Fälle)")
        return 1
    # Gegenproben: jede Mutante muss mindestens einen Fall rot machen
    mutanten = {
        "Akzent ab Dateianfang statt ab Einstieg": (lambda env, s, h=HORIZONT: akzent(env, 0.0, h + s), urteil, verschiebe),
        "Obergrenze 6 s statt 3 s": (akzent, lambda r: "ok" if r is not None and OK_VON <= r <= 6.0 else urteil(r), verschiebe),
        "Verschieben ignoriert Nachbarabstand": (akzent, urteil, lambda env, s, andere, ab, d, **k: verschiebe(env, s, [], ab, d, **k)),
        "Verschieben ignoriert Stückende": (akzent, urteil, lambda env, s, andere, ab, d, **k: verschiebe(env, s, andere, ab, d + 50, **k)),
        "Verschieben ohne Anschnitt-Sperre": (akzent, urteil, lambda env, s, andere, ab, d, **k: verschiebe(env, s, andere, ab, d, anschnitt_fn=lambda *x: False, **k)),
        "Verschieben ignoriert Beat-Raster": (akzent, urteil, lambda env, s, andere, ab, d, **k: verschiebe(env, s, andere, ab, d, pruef_fn=k.get("pruef_fn"))),
        "Verschieben ignoriert Einrasten": (akzent, urteil, lambda env, s, andere, ab, d, **k: verschiebe(env, s, andere, ab, d, raster=k.get("raster"))),
        "Verschieben ignoriert Energie": (akzent, urteil, lambda env, s, andere, ab, d, **k: verschiebe(env, s, andere, ab, d, **{x: y for x, y in k.items() if x != "energie_fn"})),
    }
    alle_rot = True
    for name, (a, u, v) in mutanten.items():
        rote = [n for n, ok in _faelle(a, u, v) if not ok]
        print(f"  Mutante «{name}»: {'ROT (gut)' if rote else 'GRÜN (schlecht — Test zu schwach)'}"
              + (f" — {rote[0]}" if rote else ""))
        alle_rot &= bool(rote)
    print("ERGEBNIS:", f"GRÜN ({len(_faelle(akzent, urteil, verschiebe))} Fälle, {len(mutanten)}/{len(mutanten)} Mutanten rot)" if alle_rot else "ROT (eine Mutante überlebt)")
    return 0 if alle_rot else 1


# ---------------------------------------------------------------- Hauptlauf
def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    schreiben = "--schreiben" in sys.argv
    jpfad = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    pe, pf = os.path.join(MUSIK, "_einstiege.json"), os.path.join(MUSIK, "_fenster.json")
    E = json.load(open(pe, encoding="utf-8"))
    F = json.load(open(pf, encoding="utf-8"))
    sperre = gesperrt()
    bericht = {}
    zaehl = {"ok": 0, "verschoben": 0, "nicht": 0}
    gegen = True  # schnitt.py rastet jeden Start auf den Schlag ein — immer mitprüfen
    gp = {"vorher": [0, 0], "nachher": [0, 0]}
    import tempfile
    sys.path.insert(0, os.path.join(REPO, "automation", "reel"))
    import schnitt
    gp_ordner = tempfile.mkdtemp(prefix="_einstieg_gp_")

    def schnitt_ok(name):
        try:
            schnitt.musik_pfad(name)
            return True
        except Exception:  # z. B. CC-BY-Stücke: schnitt.py nimmt sie gar nicht
            return False

    def eingerastet(name, t, env):
        """Wie schnitt.py den Start auf den Schlag einrastet — Akzent danach relativ zum eingerasteten Start."""
        e2 = schnitt.beat_raster(name, t, REEL + 1.0, cache_ordner=gp_ordner)["einstieg"]
        return e2, akzent(env, e2)

    def schnitt_raster(name, t):
        """Schlagraster, wie schnitt.py es um den Start t misst (Phase + Periode), ±MAX_VERSCHIEBUNG."""
        R = schnitt.beat_raster(name, t, REEL + 1.0, cache_ordner=gp_ordner)
        P = R["periode"]
        k = int(MAX_VERSCHIEBUNG / P) + 2
        return [R["einstieg"] + j * P for j in range(-k, k + 1)]
    nachher_ok = 0
    gesamt = 0
    for name in sorted(E):
        if name in sperre:
            print(f"{name:32} GESPERRT — unverändert")
            continue
        pfad = os.path.join(MUSIK, name)
        if not os.path.exists(pfad):
            print(f"{name:32} Datei fehlt — unverändert")
            continue
        y = lade(pfad)
        dauer = len(y) / SR
        env = huelle(y)
        b, rast = beats(y)
        rec = {"bpm_gemessen": b, "dauer": round(dauer, 1)}
        _h = int(SR * 0.25)
        _rms = np.array([np.sqrt(np.mean(y[i:i + _h] ** 2) + 1e-12) for i in range(0, len(y) - _h, _h)])

        def energie(t, _rms=_rms):
            a = int(round(t / 0.25))
            return float(_rms[a:a + int(REEL / 0.25)].mean()) if a < len(_rms) else 0.0
        print(f"{name:32} {dauer:6.1f}s  {b:6.1f} BPM")
        for art, quelle in (("fenster", F), ("einstiege", None)):
            starts = (F.get(name) if art == "fenster" else E[name].get("einstiege")) or []
            if not starts:
                continue
            if schnitt_ok(name):
                neu, zeilen = bearbeite_liste(env, starts, ABSTAND[art], dauer,
                                              raster_fn=lambda t: schnitt_raster(name, t),
                                              pruef_fn=lambda t: eingerastet(name, t, env)[1], energie_fn=energie)
            else:  # Stück läuft nicht durch schnitt.py: gemessene librosa-Beats als Raster, kein Einrasten
                neu, zeilen = bearbeite_liste(env, starts, ABSTAND[art], dauer, raster_fn=lambda t: rast, energie_fn=energie)
            rec[art] = [dict(alt=a, akzent_alt=ra, neu=n, akzent_neu=rn, status=st) for a, ra, n, rn, st in zeilen]
            for a, ra, n, rn, st in zeilen:
                gesamt += 1
                zaehl["ok" if st == "ok" else "verschoben" if "verschoben" in st else "nicht"] += 1
                nachher_ok += urteil(rn) == "ok"
                pfeil = f"→ {n:7.2f} (Akzent {rn:.2f} s)" if n != a else ""
                if gegen and schnitt_ok(name):
                    for wann, t in (("vorher", a), ("nachher", n)):
                        e2, r2 = eingerastet(name, t, env)
                        gp[wann][0] += urteil(r2) == "ok"; gp[wann][1] += 1
                        rec.setdefault("gegenprobe", []).append(dict(art=art, wann=wann, start=t, eingerastet=e2, akzent=r2))
                    pfeil += f"  [schnitt.py rastet {n:.2f}→{e2:.2f}, Akzent {r2:.2f} s {urteil(r2)}]"
                print(f"   {art:9} {a:7.2f}  Akzent {ra:.2f} s  {st:24} {pfeil}")
            if art == "fenster":
                F[name] = neu
            else:
                E[name]["einstiege"] = neu
        bericht[name] = rec
    print(f"\nVORHER ok: {zaehl['ok']}/{gesamt} · verschoben: {zaehl['verschoben']} · nicht verschiebbar: {zaehl['nicht']}"
          f" · NACHHER ok: {nachher_ok}/{gesamt}")
    if gegen:
        print(f"GEGENPROBE schnitt.py (Start auf Schlag eingerastet): vorher ok {gp['vorher'][0]}/{gp['vorher'][1]}"
              f" · nachher ok {gp['nachher'][0]}/{gp['nachher'][1]}")
    if jpfad:
        json.dump(bericht, open(jpfad, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if schreiben:
        stamp = dt.datetime.utcnow().strftime("%d%m_%H%M")
        for p in (pe, pf):
            ziel = os.path.join(REPO, "dropship", f"_musik{os.path.basename(p)[:-5]}_vor_akzent_{stamp}.json")
            shutil.copy2(p, ziel)
            print("Sicherung:", os.path.relpath(ziel, REPO))
        json.dump(E, open(pe, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        json.dump(F, open(pf, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        # Rücklesen: jede geschriebene Liste neu messen
        E2, F2 = json.load(open(pe, encoding="utf-8")), json.load(open(pf, encoding="utf-8"))
        assert E2 == E and F2 == F, "Rücklesen weicht ab"
        print("geschrieben + zurückgelesen:", os.path.relpath(pe, REPO), os.path.relpath(pf, REPO))
    return 0


if __name__ == "__main__":
    sys.exit(main())
