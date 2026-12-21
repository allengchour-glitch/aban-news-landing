#!/usr/bin/env python3
"""hook_start.py — Einstiegssekunde fuer den Bestandspfad make_reel.sh (30.09.2026, v2 20.12.2026 Werbestil §4 Punkte 7-9).

ANLASS v1 (gemessen 30.09.): der Reel-Motor rendert mit START=min(2, Dauer/4) — ein fester Einstieg, meist Karton, Titel-
Einblendung oder ruhige Totale. Das Meisterwerk-Tor (automation/meisterwerk_tor.py, HOOK = mittlere Bilddifferenz der
ersten Sekunde ≥ 3,0) wies danach 14 von 14 Post-Versuchen am 30.09. ab. v1 nahm darum die bewegteste Sekunde.

ANLASS v2 (Werbestil 20.12.2026, dropship/WERBESTIL-1912.md §4 Punkte 7, 8, 9; gemessen an 10 CJ-Quellen und 274 Bestands-Reels):
  · Punkt 8 Ghosting: 34 von 274 Reels in social/reels zeigen in den ersten 2 s ein Doppelbild (Ueberblendung zweier
    Einstellungen, Messgeraet Mischtest unten, Gegenprobe xfade/harter Schnitt/Kamerafahrt), 12 davon um 1,0 s. make_reel.sh
    hat KEINEN Crossfade — die Ueberblendung steckt in der QUELLE (Quelle 6: Ueberblendung 2,88-3,52 s, mit START=2 im Reel
    genau bei 0,88-1,56 s). Darum: keine Quell-Ueberblendung in den ersten EINSTIEG_FREI_S (2,0) Sekunden des Reels.
  · Punkt 9 Einstieg: nie Quellsekunde 0, nie das Quell-Intro (Skill videoschnitt Regel 1: min(4 s, 12 %) gesperrt, wenn der
    Rest reicht), Bild bei t+0,04 s nach Bildnote (reel/einstieg.py: hell, scharf, Haende, Produktanteil) — nicht nur Bewegung.
  · Punkt 7 Fremdtext im Bestandspfad: Fremdtext/Fremdpreis/Fremdlogo per schnitt.analyse() (dieselben Regeln wie im Motor:
    OCR eng + chi_sim, Fremdpreis, Handle, Marke, Wasserzeichen, Kanten-Heuristik). Liegt Fremdtext im SCHARFEN Fenster, das
    make_reel.sh zeigt (Geometrie wie dort) → diese Stellen sind fuer das Reel gesperrt; bleibt kein sauberes Fenster →
    «verwerfen» (Skill Regel 5: Einstellung weg, nie make_reel.sh als Rueckfall). Steht Fremdtext nur im Spiegel-Hintergrund
    (ausserhalb des scharfen Fensters) oder irgendwo im genutzten Material → «bg_modus»: «ruhig» (kein gespiegelter Hintergrund,
    sonst stuende der Quelltext unscharf doppelt im Bild, Befund Hunde-Reel «Improve dog intelligence»).

  python3 automation/reel/hook_start.py <quelle.mp4> [--dauer 11] [--ohne-ocr]
     → JSON {"start", "hook_quelle", "start_standard", "hook_standard",          (v1-Felder, unveraendert)
             "bg_modus": "blur"|"ruhig", "verwerfen": bool, "grund", "ueberblendungen", "fremdtext", "intro_bis",
             "bildnote", "ocr"}
  Exit 0 = gemessen (auch bei verwerfen=true — der Aufrufer liest das Feld), 2 = nicht messbar, 1 = OCR-Ausfall (Regel 6:
  ein OCR-Ausfall ist ein Fehler, kein «sauber»; mit --ohne-ocr wird die Fremdtext-Pruefung bewusst uebersprungen und
  bg_modus vorsichtshalber «ruhig» gesetzt).
  Umgebung: HOOK_START_CACHE (Analyse-Cache, Standard /tmp/reelbuild/schnitt — NIE neben der Quelle im Repo),
            SCHNITT_TESSDATA (chinesische OCR, wie schnitt.py).
  python3 automation/reel/hook_start.py --selbsttest   (synthetische Quellen, ohne Netz)
"""
import json, os, subprocess, sys
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 96, 170, 15
MIN_REST = float(os.environ.get("MIN_REST", "6"))
EINSTIEG_FREI_S = 2.0          # keine Quell-Ueberblendung in den ersten 2 s des Reels (Punkt 8, Messung um 1,0 s)
MISCH_SCHWELLE = 0.6           # wie schnitt.MISCH_SCHWELLE (Gegenprobe Kamerafahrt 0,10, harter Schnitt <= 0,45, xfade 0,85+)
HOOK_TOR = 3.0                 # meisterwerk_tor.py: mittlere Bilddifferenz der ersten Sekunde
CACHE = os.environ.get("HOOK_START_CACHE", "/tmp/reelbuild/schnitt")
# 20.12.2026: GENAU die Werte, die make_reel.sh kennt (case blur|ruhig, sonst exit 2) — Pruefer-Befund: v2 lieferte «spiegel».
BG_MODI = ("blur", "ruhig")
SCHWACH_KURZ = 720             # kurze Seite < 720 px = schwache Quelle (Betreiber 20.12.: besseres Original suchen, sonst markieren)


def _graubilder(pfad):
    roh = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", pfad, "-vf",
                          f"fps={FPS},scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    n = len(roh) // (W * H)
    if n < FPS * 2:
        raise RuntimeError("zu wenige Bilder dekodiert")
    return np.frombuffer(roh[: n * W * H], np.uint8).reshape(n, H, W).astype(np.float32)


def bewegung(pfad, fr=None):
    fr = _graubilder(pfad) if fr is None else fr
    return np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))


def mischtest(fr, ds=(2, 3)):
    """Je Bild 0..1 «ist eine Mischung der Nachbarn» (Ueberblendung = Doppelbild). EINE Fassung fuer Motor und Bestandspfad:
    schnitt.mischbilder() (dort beschrieben und begruendet)."""
    try:
        import schnitt as S
    except ImportError:
        sys.path.insert(0, HIER); import schnitt as S
    return S.mischbilder(fr, ds)


def _laeufe(maske, dt, rand=0.0):
    iv, st = [], None
    for k, v in enumerate(list(maske) + [False]):
        if v and st is None:
            st = k
        elif not v and st is not None:
            iv.append([max(0.0, st * dt - rand), (k - 1) * dt + rand]); st = None
    return iv


def bester_start(diff):
    """v1 (unveraendert): bewegteste 1-s-Stelle ab 0,5 s mit >= MIN_REST s Material danach."""
    dauer = (len(diff) + 1) / FPS
    fenster = np.convolve(diff, np.ones(FPS) / FPS, mode="valid")        # fenster[i] = Hook bei Start i/FPS
    grenze = max(1, int((dauer - MIN_REST) * FPS))
    kand = fenster[:grenze]
    ab = int(0.5 * FPS) if len(kand) > FPS else 0
    i = ab + int(np.argmax(kand[ab:]))
    standard = min(2.0, dauer / 4)
    j = min(int(standard * FPS), len(fenster) - 1)
    return round(i / FPS, 2), float(kand[i]), float(fenster[j]), round(standard, 2)


def sichtfenster(w, h):
    """Scharfes Fenster von make_reel.sh in QUELL-Pixeln (x0, x1): Hochformat > 1,3 → Breite max(1080, 1920*w/h), quadratisch/
    leicht hoch → Hoehe 970, quer → Hoehe 860; danach mittig auf hoechstens 1080 Breite beschnitten. Hoehe bleibt ganz."""
    r = h / w
    if r > 1.3:
        sw = max(1080.0, 1920.0 * w / h)
    else:
        sw = (970.0 if r > 0.7222 else 860.0) * w / h
    sichtbar = min(1.0, 1080.0 / sw)
    x0 = w * (1 - sichtbar) / 2
    return x0, w - x0


def fremd_strecken(A, x0, x1):
    """Aus schnitt.analyse(): Quellstrecken mit Fremdmaterial, getrennt nach «im scharfen Fenster» und «nur am Rand»."""
    scharf, rand, gruende = [], [], []
    for lg in A.get('logos') or []:
        bx = lg.get('box') or [0, 0, 0, 0]
        ziel = scharf if (bx[0] < x1 and bx[0] + bx[2] > x0) else rand
        ziel.append([0.0, float(A['dauer'])]); gruende.append(lg.get('grund') or f"Logo/Wasserzeichen {bx}")
    for e in A.get('einstellungen') or []:
        if not e.get('fremdtext'):
            continue
        a, b = float(e['start']), float(e['ende'])
        teil = [tuple(x) for x in (e.get('teil_nutzbar') or [])]
        dreckig = [[a, b]]
        for ta, tb in sorted(teil):                      # saubere Teilstrecken (Regel 5 Teilrettung) herausnehmen
            neu = []
            for da, db in dreckig:
                if tb <= da or ta >= db:
                    neu.append([da, db]); continue
                if ta > da: neu.append([da, ta])
                if tb < db: neu.append([tb, db])
            dreckig = neu
        boxen = e.get('text_boxen') or []
        im_fenster = (not boxen) or any(bx[0] < x1 and bx[0] + bx[2] > x0 for bx in boxen)
        (scharf if im_fenster else rand).extend(dreckig)
        gruende.append(f"{a:.1f}-{b:.1f} s: {e.get('fremdtext_grund', '')[:90]}" + ('' if im_fenster else ' (nur Rand)'))
    return scharf, rand, gruende


def _ueberlappt(iv, a, b):
    return any(x0 < b and x1 > a for x0, x1 in iv)


def _strecken(start, dauer_reel, dauer_q):
    """Quellstrecken, die make_reel.sh (-stream_loop) fuer DUR Sekunden ab START zeigt."""
    if start + dauer_reel <= dauer_q:
        return [(start, start + dauer_reel)]
    return [(start, dauer_q), (0.0, start + dauer_reel - dauer_q)]


def bildnoten(pfad, zeiten):
    try:
        import einstieg as ein
    except ImportError:
        sys.path.insert(0, HIER); import einstieg as ein
    mm = {}
    for t in zeiten:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t + 0.04:.3f}", "-i", pfad, "-frames:v", "1", "-vf", "scale=360:-2",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
        a = np.frombuffer(r.stdout, np.uint8)
        if a.size < 360 * 3:
            continue
        hh = a.size // (360 * 3)
        mm[t] = ein.merkmale(a[: hh * 360 * 3].reshape(hh, 360, 3))
    smax = max([m['schaerfe'] for m in mm.values()] or [1.0])
    return {t: ein.note(m, smax) for t, m in mm.items()}


def quelle_technik(pfad, bildrate=None):
    """20.12.2026 (Betreiber-Entscheide Werbestil): Bildrate + kurze Seite fuer make_reel.sh.
      fps     = Ausgabe-Bildrate fuer make_reel.sh (FPS=…): 60/50 nur fuer 50- bzw. 59,94/60-fps-Container mit ECHTEN >= 49 fps
                (schnitt.ziel_fps, Doppelbilder abgezogen; 48 fps geht NIE hoch); hochgerechnete Quelle -> 30/25/24; sonst None =
                wie bisher (make_reel.sh uebernimmt die Quellrate).
      schwach = kurze Seite < 720 px (Aufrufer: besseres Original suchen, sonst markieren)."""
    try:
        import schnitt as S
    except ImportError:
        sys.path.insert(0, HIER); import schnitt as S
    i = S.info(pfad)
    br = bildrate if (bildrate and 'fps' in bildrate) else S.ziel_fps(pfad, i=i)
    kurz = int(min(i['w'], i['h']))
    return dict(fps=br.get('fps'), fps_hoch=bool(br.get('hoch')), fps_grund=br.get('grund', ''), fps_quelle=br.get('container'),
                fps_echt=br.get('echt'), kurze_seite=kurz, schwach=kurz < SCHWACH_KURZ)


def waehlen(pfad, dauer_reel=11.0, ocr=True, analyse=None):
    r = _waehlen(pfad, dauer_reel=dauer_reel, ocr=ocr, analyse=analyse)
    r.update(quelle_technik(pfad, r.pop('_bildrate', None)))
    if r.get('bg_modus') not in BG_MODI:                 # nie einen Wert liefern, an dem make_reel.sh abbricht
        r['bg_modus'] = 'ruhig'
    return r


def _waehlen(pfad, dauer_reel=11.0, ocr=True, analyse=None):
    A = None
    fr = _graubilder(pfad)
    diff = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    s_v1, h_v1, hs, std = bester_start(diff)
    n = len(fr); dt = 1.0 / FPS; dq = n / FPS
    fenster = np.convolve(diff, np.ones(FPS) / FPS, mode="valid")
    misch = mischtest(fr)
    ueber = _laeufe(misch >= MISCH_SCHWELLE, dt, rand=dt)
    intro = min(4.0, 0.12 * dq)
    if dq - intro < max(MIN_REST, 0.6 * dauer_reel):         # Rest reicht nicht → nur die erste halbe Sekunde sperren
        intro = 0.5
    # Fremdtext (Punkt 7)
    scharf, rand, gruende, ocr_info = [], [], [], dict(an=False)
    if ocr:
        try:
            import schnitt as S
        except ImportError:
            sys.path.insert(0, HIER); import schnitt as S
        os.makedirs(CACHE, exist_ok=True)
        A = analyse or S.analyse(pfad, cache_pfad=S._cache_pfad(pfad, CACHE))
        o = A.get('ocr') or {}
        ocr_info = dict(an=bool(o.get('an')), eng=bool(o.get('eng')), chi_sim=bool(o.get('chi_sim')), proben=o.get('proben'))
        if o.get('an') and o.get('aufrufe_eng', 0) and o.get('fehler_eng', 0) >= o.get('aufrufe_eng', 0):
            raise OSError('OCR-Ausfall: jeder eng-Aufruf gescheitert (Regel 6)')
        x0, x1 = sichtfenster(int(A['w']), int(A['h']))
        scharf, rand, gruende = fremd_strecken(A, x0, x1)
    # Kandidaten: jede 1/15 s, harte Filter, dann Bewegung + Bildnote
    grenze = max(1, int((dq - MIN_REST) * FPS))
    kand = []
    for i in range(min(grenze, len(fenster))):
        t = i / FPS
        if t < intro:
            continue
        if _ueberlappt(ueber, t - 0.05, t + EINSTIEG_FREI_S + 0.05):     # 0,05 s Rand gegen Rundung (Start wird auf 0,01 s gerundet)
            continue
        st = _strecken(t, dauer_reel, dq)
        if any(_ueberlappt(scharf, a, b) for a, b in st):
            continue
        kand.append((t, float(fenster[i]), len(st) > 1))
    verwerfen, grund = False, ''
    if not kand:
        verwerfen = True
        grund = ('Fremdtext im scharfen Fenster an jeder moeglichen Stelle: ' + '; '.join(gruende[:3])) if scharf \
            else 'kein Einstieg ohne Intro/Ueberblendung mit genug Material'
        return dict(start=s_v1, hook_quelle=round(h_v1, 2), start_standard=std, hook_standard=round(hs, 2), bg_modus='ruhig',
                    verwerfen=True, grund=grund, ueberblendungen=[[round(a, 2), round(b, 2)] for a, b in ueber],
                    fremdtext=gruende, intro_bis=round(intro, 2), bildnote=None, ocr=ocr_info,
                    _bildrate=(A or {}).get('bildrate'))
    # Kurzliste: ohne Rundlauf bevorzugt, je Stelle >= 1 s Abstand, Bewegung zuerst
    ohne = [k for k in kand if not k[2]] or kand
    ohne.sort(key=lambda k: -k[1])
    kurz = []
    for k in ohne:
        if all(abs(k[0] - c[0]) >= 1.0 for c in kurz):
            kurz.append(k)
        if len(kurz) >= 8:
            break
    # Meisterwerk-Tor (HOOK >= 3,0) ist hart, wenn mindestens eine Stelle es schafft — GEMESSEN 20.12. an 153 Quellen: als blosser
    # Abzug fielen 3 Starts unter das Tor (149 statt 152 wie v1), weil die Bildnote den Abzug ueberwog.
    if any(k[1] >= HOOK_TOR for k in kurz):
        kurz = [k for k in kurz if k[1] >= HOOK_TOR]
    noten = bildnoten(pfad, [k[0] for k in kurz])

    def wert(k):
        return min(k[1], 10.0) / 10.0 * 3.0 + (noten.get(k[0], (0.0, []))[0])
    sieger = max(kurz, key=wert)
    t = sieger[0]
    st = _strecken(t, dauer_reel, dq)
    # 20.12.2026 (Integrationstest Reel #0: englischer Lieferanten-Untertitel «Can be hung to dry» stand im Blur-Hintergrund doppelt,
    # die Analyse hatte ihn nur in einzelnen Proben): OCR prueft Stichproben — wo die Quelle IRGENDWO Fremdtext/Logo traegt, ist
    # damit zu rechnen, dass er auch zwischen den Proben steht. Dann nie spiegeln (ruhig), nicht nur bei Ueberlappung des Fensters.
    bg = 'ruhig' if (any(_ueberlappt(rand + scharf, a, b) for a, b in st) or not ocr or gruende) else 'blur'
    return dict(start=round(t, 2), hook_quelle=round(sieger[1], 2), start_standard=std, hook_standard=round(hs, 2),
                bg_modus=bg, verwerfen=False, grund='', ueberblendungen=[[round(a, 2), round(b, 2)] for a, b in ueber],
                fremdtext=gruende, intro_bis=round(intro, 2), bildnote=noten.get(t), rundlauf=bool(sieger[2]),
                start_v1=s_v1, ocr=ocr_info, _bildrate=(A or {}).get('bildrate'))


def selbsttest():
    """Synthetisch, ohne Netz: Ueberblendung erkannt (xfade), harter Schnitt und Kamerafahrt nicht; Start meidet Intro + Ueberblendung."""
    import tempfile
    ok = True

    def p(name, ist, soll):
        nonlocal ok
        g = ist == soll; ok &= g
        print(('OK  ' if g else 'FEHL') + f' {name}: {ist!r} (soll {soll!r})')
    with tempfile.TemporaryDirectory() as td:
        def mk(name, fc):
            out = os.path.join(td, name)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc2=s=1080x1920:r=25', '-f', 'lavfi', '-i',
                            'mandelbrot=s=540x960:r=25', '-f', 'lavfi', '-i', 'smptehdbars=s=540x960:r=25', '-filter_complex', fc,
                            '-map', '[v]', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', out], check=True)
            return out
        fahrt = "[0:v]scroll=h=0.004:v=0.002,crop=540:960,trim=0:{d},setpts=PTS-STARTPTS,format=yuv420p,settb=1/25[{o}]"
        bars = "[2:v]trim=0:{d},setpts=PTS-STARTPTS,format=yuv420p,settb=1/25[{o}]"
        # 19,5 s: ruhige Fahrt 0-10 s, 0,6-s-Ueberblendung bei 9,5-10,1 s auf Farbbalken — so sehen CJ-Ueberblendungen aus (zwei
        # ruhige Produkteinstellungen; Quelle 6 im Messlauf 20.12.: 2,88-3,52 s, Mischwert 0,85). GRENZE des Messgeraets
        # (GEMESSEN 20.12.): bei schneller Bewegung waehrend der Blende (Scroll + Drehung) sinkt der Wert auf ~0,45 < 0,6.
        x = mk('x.mp4', "[0:v]scroll=h=0.0008:v=0.0004,crop=540:960,trim=0:10.1,setpts=PTS-STARTPTS,format=yuv420p,settb=1/25[a];"
               + bars.format(d=10, o='b') + ";[a][b]xfade=transition=fade:duration=0.6:offset=9.5,format=yuv420p[v]")
        h = mk('h.mp4', fahrt.format(d=6, o='a') + ';' + bars.format(d=6, o='b') + ';[a][b]concat=n=2:v=1[v]')
        fr = _graubilder(x); m = mischtest(fr); iv = _laeufe(m >= MISCH_SCHWELLE, 1 / FPS)
        print("     Mischstrecken", [[round(a, 2), round(b, 2)] for a, b in iv])
        p('Ueberblendung 9,5-10,1 s erkannt', any(a < 10.0 and b > 9.6 for a, b in iv), True)
        p('Kamerafahrt 0-9 s ohne Mischbild', float(m[: 9 * FPS].max()) < MISCH_SCHWELLE, True)
        fh = _graubilder(h); mh = mischtest(fh)
        p('harter Schnitt ohne Mischbild', float(mh.max()) < MISCH_SCHWELLE, True)
        r = waehlen(x, dauer_reel=8.0, ocr=False)
        p('Start nicht im Intro', r['start'] >= r['intro_bis'], True)
        p('Start > 0', r['start'] > 0, True)
        p('keine Ueberblendung in den ersten 2 s', not _ueberlappt([tuple(v) for v in r['ueberblendungen']], r['start'], r['start'] + 2.0), True)
        p('ohne OCR → bg ruhig', r['bg_modus'], 'ruhig')
        # Fremdtext-Logik ohne OCR-Lauf: gestellte Analyse
        A = dict(dauer=20.0, w=960, h=540, logos=[], einstellungen=[
            dict(start=0.0, ende=12.0, fremdtext=True, fremdtext_grund='Fremdpreis $12.99', text_boxen=[[400, 200, 100, 40]], teil_nutzbar=[]),
            dict(start=12.0, ende=20.0, fremdtext=False)])
        x0, x1 = sichtfenster(960, 540)
        sc, ra, gr = fremd_strecken(A, x0, x1)
        p('Text mittig = scharfes Fenster', sc, [[0.0, 12.0]])
        A['einstellungen'][0]['text_boxen'] = [[10, 200, 60, 40]]
        sc, ra, gr = fremd_strecken(A, x0, x1)
        p('Text am Rand (Querformat, ausserhalb 70 %) = nur Hintergrund', (sc, ra), ([], [[0.0, 12.0]]))
        A['einstellungen'][0]['text_boxen'] = [[400, 200, 100, 40]]; A['einstellungen'][0]['teil_nutzbar'] = [[3.0, 8.0]]
        sc, ra, gr = fremd_strecken(A, x0, x1)
        p('Teilrettung nimmt saubere Strecke heraus', sc, [[0.0, 3.0], [8.0, 12.0]])
        p('Sichtfenster 9:16 = ganze Breite', tuple(round(v) for v in sichtfenster(540, 960)), (0, 540))
        # 20.12.2026 (Integrationstest Reel #0): Fremdtext NUR in einer ungenutzten Strecke (Intro 0-1 s) -> Start ausserhalb, aber
        # bg ruhig (Untertitel kann zwischen den OCR-Proben auch im genutzten Material stehen; nie unscharf doppelt)
        A_rand = dict(dauer=19.5, w=540, h=960, logos=[], ocr=dict(an=True, aufrufe_eng=5, fehler_eng=0), einstellungen=[
            dict(start=0.0, ende=1.0, fremdtext=True, fremdtext_grund='Untertitel «Can be hung to dry»', text_boxen=[[20, 800, 300, 40]]),
            dict(start=1.0, ende=19.5, fremdtext=False)])
        r_rand = waehlen(x, dauer_reel=8.0, ocr=True, analyse=A_rand)
        p('Fremdtext nur ausserhalb der genutzten Strecke -> nicht verworfen, Start >= 1 s', (r_rand['verwerfen'], r_rand['start'] >= 1.0), (False, True))
        p('... aber bg ruhig (kein doppelter Untertitel im Blur)', r_rand['bg_modus'], 'ruhig')
        A_sauber = dict(A_rand, einstellungen=[dict(start=0.0, ende=19.5, fremdtext=False)])
        p('saubere Quelle -> bg blur', waehlen(x, dauer_reel=8.0, ocr=True, analyse=A_sauber)['bg_modus'], 'blur')
        p('Sichtfenster 16:9 ≈ 70,6 % mittig', tuple(round(v) for v in sichtfenster(960, 540)), (141, 819))
        # 20.12.2026: bg_modus nur blur|ruhig (make_reel.sh bricht sonst mit exit 2 ab)
        p('bg_modus in (blur, ruhig)', r['bg_modus'] in BG_MODI, True)
        p('kurze Seite gemeldet (540 = schwach)', (r['kurze_seite'], r['schwach']), (540, True))
        # Bildrate: echte 60 / 50 -> hoch; 60-fps-Container aus 30-fps-Material (jedes Bild doppelt) -> 30; 25 -> wie bisher (None)
        try:
            import schnitt as S
        except ImportError:
            sys.path.insert(0, HIER); import schnitt as S

        def rate(name, r_src, r_out=None):
            out = os.path.join(td, name)
            vf = f"scroll=h=0.004:v=0.002,crop=540:960" + (f",fps={r_out}" if r_out else '')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'testsrc2=s=1080x1920:r={r_src}', '-t', '10', '-vf', vf,
                            '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', out], check=True)
            return S.ziel_fps(out)
        z60, z50, zf, z25 = rate('r60.mp4', 60), rate('r50.mp4', 50), rate('rf.mp4', 30, 60), rate('r25.mp4', 25)
        z48, z5994 = rate('r48.mp4', 48), rate('r5994.mp4', '60000/1001')
        print('     Bildrate', {k: (v['fps'], v['echt'], v['doppel_anteil']) for k, v in
                                dict(r60=z60, r50=z50, fake60=zf, r25=z25, r48=z48, r5994=z5994).items()})
        # 20.12.2026 (Pruefer-Befund 2): echte 48 fps gingen auf 60 (Doppelanteil 0,20 im Reel) — jetzt nie hochgerechnet
        p('echte 48 fps -> NICHT hoch (Quellrate, None)', (z48['fps'], z48['hoch']), (None, False))
        p('echte 59,94 fps -> 60', (z5994['fps'], z5994['hoch']), (60, True))
        p('echte 60 fps -> 60', (z60['fps'], z60['hoch']), (60, True))
        p('echte 50 fps -> 50 (kein 50->60-Doppelbild)', (z50['fps'], z50['hoch']), (50, True))
        p('hochgerechnete 60 (aus 30) -> 30, nicht hoch', (zf['fps'], zf['hoch']), (30, False))
        p('25 fps -> wie bisher (None)', (z25['fps'], z25['hoch']), (None, False))
        # CJ-Wasserzeichen (Pruefer-Befund Quelle 9): blau/orange halbtransparent auf bewegtem hellem Grund; Gegenproben ohne Zeichen
        # und mit fremder blauer Schrift ohne CJ-Muster
        from PIL import Image as _I, ImageDraw as _D, ImageFont as _F

        def zeichen(name, zeilen):
            im = _I.new('RGBA', (540, 960), (0, 0, 0, 0)); dr = _D.Draw(im)
            try:
                f1 = _F.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 34)
                f2 = _F.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
            except OSError:
                f1 = f2 = _F.load_default()
            if zeilen:
                dr.text((70, 430), 'CJ', font=f1, fill=(240, 120, 40, 150))
                dr.text((130, 430), zeilen[0], font=f1, fill=(40, 140, 230, 150))
                if len(zeilen) > 1:
                    dr.text((130, 475), zeilen[1], font=f2, fill=(90, 90, 90, 130))
            png = os.path.join(td, name + '.png'); im.save(png)
            out = os.path.join(td, name + '.mp4')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'mandelbrot=s=1080x1920:r=25', '-i', png, '-t', '12',
                            '-filter_complex', '[0:v]scroll=h=0.003,crop=540:960,eq=brightness=0.35:saturation=0.3[b];[b][1:v]overlay=0:0,'
                            'format=yuv420p[v]', '-map', '[v]', '-c:v', 'libx264', '-crf', '20', out], check=True)
            return out
        wz = S.cj_wasserzeichen(zeichen('wz', ['Dropshipping.com', 'You sell - We source and ship for you!']))
        p('CJ-Wasserzeichen erkannt', bool(wz), True)
        p('ohne Zeichen: kein Treffer', S.cj_wasserzeichen(zeichen('leer', [])), [])
        p('fremde blaue Schrift ohne CJ-Muster: kein Treffer', S.cj_wasserzeichen(zeichen('fremd', ['Summer Collection'])), [])
        A_wz = dict(dauer=12.0, w=540, h=960, logos=wz, einstellungen=[dict(start=0.0, ende=12.0, fremdtext=False)])
        sc, ra, gr = fremd_strecken(A_wz, *sichtfenster(540, 960))
        p('CJ-Wasserzeichen mittig = ganzes Video im scharfen Fenster', sc, [[0.0, 12.0]])
    print('SELBSTTEST', 'OK' if ok else 'FEHLER')
    return 0 if ok else 1


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); return 2
    if a[0] == '--selbsttest':
        return selbsttest()
    dauer = float(a[a.index('--dauer') + 1]) if '--dauer' in a else float(os.environ.get('DUR', '11'))
    try:
        r = waehlen(a[0], dauer_reel=dauer, ocr='--ohne-ocr' not in a)
    except OSError as e:
        print(json.dumps({"fehler": str(e)[:200]})); return 1
    except Exception as e:
        print(json.dumps({"fehler": str(e)[:200]})); return 2
    print(json.dumps(r, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
