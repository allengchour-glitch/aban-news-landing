#!/usr/bin/env python3
"""einstieg.py — das ERSTE BILD eines Reels nach dem Bild selbst wählen, nicht nur nach der Bewegung (16.12.2026).

ANLASS (gemessen 16.12., dropship/_gemini_jury.tsv, Video-Reels je Datei, letztes Urteil):
  7 T: 37 von 63 bestanden (59 %), 30 T: 74 von 124 (60 %). Häufigster Ablehnungsgrund in den Jury-Texten der 26 bzw. 50
  Durchfaller: «erstes Bild/Start/unklarer Ausschnitt» (13 bzw. 29) und «unscharf/dunkel/Silhouette» (18 bzw. 25);
  Note erstes_bild im Mittel 5,3 bei den Durchfallern. Beispiele: «zeigt das Produkt nur als dunkle Silhouette»,
  «startet mit einem unklaren Ausschnitt», «wirkt steril … liegend auf dem Tisch».
  schnitt.py wählte den Hook nur nach Bewegung, Schärfe der EINSTELLUNG, Helligkeit des ganzen Fensters und Übergängen —
  das erste Bild selbst sah niemand an.

WAS ES TUT (in schnitt.plan, Schritt «einstieg»): die besten Hook-Kandidaten (verschiedene Stellen, ≤ 4 Punkte hinter dem
bisher besten) bekommen eine Bildnote für das Bild bei t+0,04 s:
  hell (Produktbereich nicht dunkel/Silhouette) · Kontrast · Schärfe (Laplace, relativ zu den Mitbewerbern) · Farbe ·
  Haut (Hände = Anwendung statt sterilem Produktfoto) · Produktanteil (Vordergrund gegen den Rand-Hintergrund).
Danach wählt — wenn ein Gemini-Schlüssel da ist — EIN Vision-Aufruf unter den 4 Besten das Bild, das eine Kundin im Feed
stoppt (Produkt gross, scharf, hell, in Anwendung, ohne fremde Marke/Schrift). Ohne Schlüssel/bei Fehler: nur die Bildnote.
SCHNITT_EINSTIEG=alt schaltet alles ab (A/B-Messung), SCHNITT_VISION=0 nur den Vision-Aufruf.
Die Jury-Schwelle bleibt unverändert (Regel: Ursache an der Quelle beheben, nie Schwelle senken).
"""
import base64, json, os, re, subprocess, urllib.request
import numpy as np


def merkmale(rgb):
    """rgb: (h,w,3) uint8 → Kennzahlen des Mittelbereichs (das Fenster des Reels liegt meist mittig)."""
    h, w = rgb.shape[:2]
    a = rgb.astype(np.float32)
    y = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    y0, y1, x0, x1 = int(h * 0.15), int(h * 0.85), int(w * 0.15), int(w * 0.85)
    yc = y[y0:y1, x0:x1]
    ac = a[y0:y1, x0:x1]
    # Schärfe: Varianz des Laplace (4-Nachbarn)
    lap = (-4 * yc[1:-1, 1:-1] + yc[:-2, 1:-1] + yc[2:, 1:-1] + yc[1:-1, :-2] + yc[1:-1, 2:])
    schaerfe = float(lap.var()) if lap.size else 0.0
    # Farbigkeit (Hasler/Süsstrunk)
    rg = ac[..., 0] - ac[..., 1]; yb = 0.5 * (ac[..., 0] + ac[..., 1]) - ac[..., 2]
    farbe = float(np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2))
    # Haut (YCrCb-Kasten) — Hände/Arm im Bild = Anwendung
    cr = 128 + 0.5 * a[..., 0] - 0.4187 * a[..., 1] - 0.0813 * a[..., 2]
    cb = 128 - 0.1687 * a[..., 0] - 0.3313 * a[..., 1] + 0.5 * a[..., 2]
    haut_m = (cr > 135) & (cr < 180) & (cb > 85) & (cb < 135) & (y > 70)
    haut = float(haut_m[y0:y1, x0:x1].mean())
    # Produktanteil: Mittelbereich weicht vom Rand-Hintergrund ab (Median-Farbe eines 6-%-Rings)
    r = max(2, int(min(h, w) * 0.06))
    ring = np.concatenate([a[:r].reshape(-1, 3), a[-r:].reshape(-1, 3), a[:, :r].reshape(-1, 3), a[:, -r:].reshape(-1, 3)])
    grund = np.median(ring, axis=0)
    dist = np.sqrt(((ac - grund) ** 2).sum(axis=-1))
    produkt = float((dist > 45).mean())
    return dict(hell=float(yc.mean()), kontrast=float(yc.std()), schaerfe=schaerfe, farbe=farbe, haut=haut, produkt=produkt)


def note(m, schaerfe_max):
    """Bildnote ≈ −8 … +5 (addiert zur Hook-Bewertung von schnitt.plan). Gründe als Liste für das Entscheidungslog."""
    p, g = 0.0, []
    if m['hell'] < 60:
        p -= 3.0; g.append('dunkel')
    elif m['hell'] < 85:
        p -= 1.5; g.append('eher dunkel')
    elif m['hell'] > 235:
        p -= 1.0; g.append('überstrahlt')
    if m['kontrast'] < 25:
        p -= 1.5; g.append('flau')
    rel = m['schaerfe'] / schaerfe_max if schaerfe_max > 0 else 1.0
    if rel < 0.35:
        p -= 2.0; g.append(f'unscharf ({rel:.2f})')
    else:
        p += 1.5 * min(rel, 1.0)
    p += min(m['farbe'] / 60.0, 1.0)
    if 0.03 <= m['haut'] <= 0.45 and rel >= 0.6:          # Hand nur als Pluspunkt, wenn das Bild scharf ist (Jury 16.12.: «verwischte Hand im Vordergrund»)
        p += 1.5; g.append('Hände/Anwendung')
    elif m['haut'] > 0.6:
        p -= 0.5; g.append('fast nur Haut')
    if m['produkt'] < 0.12:
        p -= 2.0; g.append('Produkt klein/leer')
    elif 0.25 <= m['produkt'] <= 0.85:
        p += 1.0
    return round(p, 2), g


def _schluessel():
    for name in ('GEMINI_API_KEY', 'GEMINI_API_KEY_TEXT'):          # bezahlter zuerst: das Gratis-Kontingent gehört der Jury
        k = os.environ.get(name, '').strip()
        if not k and os.path.exists('/tmp/dienste.env'):
            mm = re.search(r'(?m)^\s*(?:export\s+)?' + re.escape(name) + r"=['\"]?([^\s'\"]+)", open('/tmp/dienste.env').read())
            k = mm.group(1) if mm else ''
        if k:
            yield name, k


VISION_PROMPT = """Du bist Art-Direktorin eines Schweizer Online-Shops. Produkt: «{produkt}».
Du siehst {n} Kandidaten (Bild 1 bis {n}) für das ERSTE Bild eines 10-Sekunden-Reels (TikTok/Instagram).
Wähle das Bild, das eine Kundin im Feed am sichersten stoppt:
- das Produkt sofort gross, scharf, hell und klar erkennbar (keine dunkle Silhouette, kein unklarer Ausschnitt),
- am besten in Anwendung (Hände, am Körper, im Einsatz) statt steril liegend,
- KEIN fremder Markenname/Logo, keine fremde Schrift oder Preise im Bild.
Antworte NUR mit JSON: {{"wahl": <1..{n}>, "noten": [<0-10 je Bild>], "grund": "1 kurzer Satz"}}"""


def vision_wahl(jpgs, produkt, modell=None, timeout=60):
    """jpgs: Liste JPEG-Bytes → (index 0-basiert, antwort) oder (None, grund). Nie eine Ausnahme nach aussen."""
    if os.environ.get('SCHNITT_VISION', '1') == '0':
        return None, 'aus (SCHNITT_VISION=0)'
    modell = modell or os.environ.get('JURY_MODELL', 'gemini-2.5-flash')
    teile = [{'text': VISION_PROMPT.format(produkt=(produkt or 'Produkt')[:120], n=len(jpgs))}]
    for i, b in enumerate(jpgs):
        teile.append({'text': f'Bild {i + 1}:'})
        teile.append({'inline_data': {'mime_type': 'image/jpeg', 'data': base64.b64encode(b).decode()}})
    body = json.dumps({'contents': [{'parts': teile}],
                       'generationConfig': {'temperature': 0.1, 'response_mime_type': 'application/json'}}).encode()
    letzter = 'kein Schlüssel'
    for name, k in _schluessel():
        try:
            url = f'https://generativelanguage.googleapis.com/v1beta/models/{modell}:generateContent?key={k}'
            j = json.load(urllib.request.urlopen(urllib.request.Request(url, data=body, headers={'Content-Type': 'application/json'}),
                                                 timeout=timeout))
            txt = j['candidates'][0]['content']['parts'][0]['text']
            v = json.loads(re.search(r'\{.*\}', txt, re.S).group(0))
            w = int(v.get('wahl', 0)) - 1
            if 0 <= w < len(jpgs):
                return w, v
            letzter = f'ungültige Wahl {v.get("wahl")}'
        except Exception as e:                              # 402/404/429/Netz → nächster Schlüssel, sonst ohne Vision
            letzter = f'{name}: {type(e).__name__} {str(e)[:80]}'
    return None, letzter


def jpg(rgb, breite=360):
    """rgb → JPEG-Bytes (ffmpeg, keine PIL-Pflicht)."""
    h, w = rgb.shape[:2]
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-i', '-',
                        '-vf', f'scale={breite}:-2', '-frames:v', '1', '-q:v', '4', '-f', 'mjpeg', '-'],
                       input=np.ascontiguousarray(rgb).tobytes(), capture_output=True)
    return r.stdout
