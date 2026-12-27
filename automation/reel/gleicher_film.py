#!/usr/bin/env python3
"""gleicher_film.py — zeigt ein Reel denselben Lieferantenfilm wie ein anderes? (27.12.2026)

ANLASS: In der Warteschlange standen 3 Reels mit demselben Geburtstagskarten-Film und 3 mit demselben Tiger-Film, je für ein
ANDERES Produkt (einmal ein Set mit Baufahrzeugen, in dem kein Tiger steckt). Die Doppelpost-Sperre vergleicht Dateinamen und
Produkt-Kennungen; CJ-Lieferanten laden aber denselben Film bei mehreren Produkten hoch. Regel (Betreiber 06.07.2026): nie dasselbe
Video zweimal.

MESSUNG am fertigen Reel, weil Quellen gelöscht werden: Filmfeld ohne Texttafeln (y 430–1150), 4 Bilder/s, 36×24 Graustufen. Zwei
Bilder gelten als gleich, wenn der Mittelausschnitt des einen in einem verschobenen Fenster des anderen mit r ≥ 0,92 wiederkehrt
(der Schnitt zoomt und versetzt). Gleicher Film = mindestens ANTEIL der Bilder des kürzeren Reels kommen im anderen vor.

  python3 automation/reel/gleicher_film.py --paare a.mp4 b.mp4 …      Vergleich untereinander
  python3 automation/reel/gleicher_film.py --pruefen neu.mp4 --id cjreel-X [--quelle]   gegen social/_film/; Exit 0 neu, 5 schon gezeigt
  python3 automation/reel/gleicher_film.py --merken reel.mp4 --id cjreel-X [--quelle]   Abdruck ablegen (~8 KB je Reel, eigene Datei)
    --quelle = der ROHE Lieferantenfilm vor dem Schnitt (ganzes Bild) — so fällt eine Dublette auf, bevor eine Minute gerendert wird
  python3 automation/reel/gleicher_film.py --selbsttest
"""
import datetime, glob, json, os, re, subprocess, sys, tempfile, zlib
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HIER, '..', '..'))
ORDNER = os.environ.get('FILM_ORDNER', os.path.join(REPO, 'social', '_film'))
B, H, FPS = 36, 24, 4
GLEICH_R = 0.92
ANTEIL = 0.25          # GEMESSEN 27.12. an 17 wartenden Reels (136 Paare): die 4 Paare mit gleichem Film 0,35–0,65, alle anderen höchstens 0,14;
                       # mit dem abgelegten Abdruck (1 Bild/s) 0,33 gegen 0,09
FLACH = 9.0            # Bilder mit weniger Streuung (weisser Tisch) sagen nichts aus und zählen nicht


def lesen(pfad, quelle=False):
    if re.match(r'https?://', pfad):
        with tempfile.NamedTemporaryFile(suffix='.mp4') as f:
            r = subprocess.run(['curl', '-sS', '-L', '--fail', '--max-time', '90', '-o', f.name, pfad], capture_output=True, text=True)
            if r.returncode:
                raise RuntimeError('nicht ladbar: ' + r.stderr.strip()[:100])
            return lesen(f.name, quelle)
    feld = 'fps=2,' if quelle else f'fps={FPS},crop=iw:ih*0.375:0:ih*0.224,'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-t', '60', '-i', pfad, '-vf', f'{feld}scale={B}:{H},format=gray', '-f', 'rawvideo', '-'], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, B)
    if len(a) < 6:
        raise RuntimeError(f'nur {len(a)} Bilder lesbar')
    return a


def _norm(a):
    a = a.reshape(len(a), -1).astype(np.float32); a = a - a.mean(1, keepdims=True); s = np.sqrt((a * a).sum(1, keepdims=True))
    return a / np.maximum(s, 1e-3)


def _mitte(a):
    return _norm(a[:, 4:20, 6:30])


def _fenster(a):
    return [_norm(a[:, y:y + 16, x:x + 24]) for y in range(0, H - 16 + 1, 2) for x in range(0, B - 24 + 1, 3)]


def anteil(a, b):
    """Welcher Anteil der aussagekräftigen Bilder des kürzeren Reels kommt im anderen vor? (0–1)"""
    def ri(x, y):
        gut = x.reshape(len(x), -1).std(1) >= FLACH
        if gut.sum() < 5:
            return None
        m = _mitte(x)[gut]; c = np.max([m @ z.T for z in _fenster(y)], axis=0).max(1)
        return float((c >= GLEICH_R).mean())
    w = [v for v in (ri(a, b), ri(b, a)) if v is not None]
    return max(w) if w else 0.0


def _datei(rid, quelle):
    return os.path.join(ORDNER, re.sub(r'[^A-Za-z0-9._-]', '_', rid) + ('.q' if quelle else '.r'))


def abdruecke(quelle=False):
    """(id, datum, Bilder) aller abgelegten Reels."""
    for f in sorted(glob.glob(os.path.join(ORDNER, '*.q' if quelle else '*.r'))):
        try:
            kopf, rest = open(f, 'rb').read().split(b'\n', 1); k = json.loads(kopf)
            yield k['id'], k.get('zeit', ''), np.frombuffer(zlib.decompress(rest), np.uint8).reshape(-1, H, B)
        except Exception:
            continue


def treffer(a, rid, quelle=False):
    t = [(round(q, 2), i, z) for i, z, b in abdruecke(quelle) if i != rid for q in [anteil(a, b)] if q >= ANTEIL]
    return sorted(t, reverse=True)


def merken(a, rid, quelle=False, zeit=None):
    f = _datei(rid, quelle)
    if os.path.exists(f):
        return False
    os.makedirs(ORDNER, exist_ok=True); schritt = 2 if quelle else FPS          # abgelegt wird 1 Bild/s
    kopf = json.dumps({'id': rid, 'zeit': zeit or datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d')}).encode()
    open(f + '.tmp', 'wb').write(kopf + b'\n' + zlib.compress(a[::schritt].tobytes(), 9)); os.replace(f + '.tmp', f)
    return True


def selbsttest():
    global ORDNER
    n = 0
    def ok(b, was):
        nonlocal n
        if not b:
            print('SELBSTTEST FEHLER:', was); sys.exit(1)
        n += 1
    g = np.random.default_rng(7)
    def film(saat, k=40):            # glatte, wandernde Muster statt Rauschen
        r = np.random.default_rng(saat); f = r.normal(size=(k, 6, 9))
        for i in range(1, k):
            f[i] = 0.8 * f[i - 1] + 0.6 * f[i]
        big = np.stack([np.kron(x, np.ones((8, 8))) for x in f]); c = np.cumsum(np.cumsum(np.pad(big, ((0, 0), (5, 0), (5, 0))), 1), 2)
        w = (c[:, 5:, 5:] - c[:, :-5, 5:] - c[:, 5:, :-5] + c[:, :-5, :-5]) / 25
        return np.clip(128 + 45 * w, 0, 255).astype(np.uint8)    # k × 48 × 72, grösser als das Fenster
    A, C = film(1), film(2)
    aus = lambda f, y, x: f[:, y:y + H, x:x + B]
    ok(anteil(aus(A, 8, 12), aus(A, 8, 12)) == 1.0, 'gleiches Reel = 1')
    ok(anteil(aus(A, 8, 12), aus(A, 10, 15)) >= 0.9, 'verschobener Ausschnitt desselben Films')
    ok(anteil(aus(A, 8, 12)[:24], aus(A, 8, 12)[g.permutation(40)]) >= 0.9, 'andere Schnittfolge desselben Films')
    hell = np.clip(aus(A, 8, 12).astype(int) * 0.8 + 30, 0, 255).astype(np.uint8)
    ok(anteil(aus(A, 8, 12), hell) >= 0.9, 'andere Helligkeit')
    ok(anteil(aus(A, 8, 12), aus(C, 8, 12)) < ANTEIL / 2, f'fremder Film klar darunter: {anteil(aus(A, 8, 12), aus(C, 8, 12)):.2f}')
    ok(anteil(np.full((20, H, B), 240, np.uint8), aus(C, 8, 12)) == 0.0, 'leere Fläche ist kein Beweis')
    with tempfile.TemporaryDirectory() as t:
        ORDNER = os.path.join(t, 'film')
        ok(merken(aus(A, 8, 12), 'x') and not merken(aus(A, 8, 12), 'x'), 'nicht doppelt ablegen')
        ok([z[1] for z in treffer(aus(A, 10, 15), 'neu')] == ['x'], 'Ledger-Treffer')
        ok(treffer(aus(A, 8, 12), 'x') == [] and treffer(aus(C, 8, 12), 'neu') == [], 'eigene Kennung und fremder Film: kein Treffer')
        ok(treffer(aus(A, 8, 12), 'neu', True) == [] and merken(aus(A, 8, 12), 'x', True) and treffer(aus(A, 8, 12), 'neu', True)[0][1] == 'x',
           'Rohfilm und fertiges Reel liegen getrennt')
        open(os.path.join(ORDNER, 'kaputt.r'), 'wb').write(b'x'); ok(len(list(abdruecke())) == 1, 'kaputte Datei hält nichts auf')
    print(f'gleicher_film.py Selbsttest: {n}/{n} ok')


def main():
    a = sys.argv[1:]
    if '--selbsttest' in a:
        selbsttest(); return 0
    if '--paare' in a:
        from concurrent.futures import ThreadPoolExecutor
        fs = a[a.index('--paare') + 1:]
        with ThreadPoolExecutor(3) as ex:
            M = list(ex.map(lambda f: (f, lesen(f)), fs))
        E = sorted(((anteil(M[i][1], M[j][1]), M[i][0], M[j][0]) for i in range(len(M)) for j in range(i + 1, len(M))), reverse=True)
        for q, x, y in E[:int(os.environ.get('ZEIGE', '25'))]:
            print(f"{'GLEICH ' if q >= ANTEIL else '       '}{q:.2f}  {os.path.basename(x)} ~ {os.path.basename(y)}")
        return 0
    rid = a[a.index('--id') + 1] if '--id' in a else ''; quelle = '--quelle' in a
    for wort in ('--pruefen', '--merken'):
        if wort in a:
            try:
                m = lesen(a[a.index(wort) + 1], quelle)
            except Exception as e:
                print(json.dumps({'ok': None, 'grund': str(e)[:160]}, ensure_ascii=False)); return 2
            if wort == '--merken':
                print(json.dumps({'neu': merken(m, rid, quelle)})); return 0
            t = treffer(m, rid, quelle)
            print(json.dumps({'ok': not t, 'gleich': t[:5]}, ensure_ascii=False)); return 5 if t else 0
    print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main())
