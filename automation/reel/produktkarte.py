#!/usr/bin/env python3
"""produktkarte.py — bringt das ECHTE Produktbild aus dem Shop in ein fertiges Reel
(27.12.2026, Betreiber: «in youtube insta sind filme, kannst du auch produktbild ergänzen»).

WARUM: Die Reels zeigen nur Lieferanten-Film; wer danach im Shop sucht, hat das Produktbild nie gesehen. Zwei Teile:
  LEISTE  ab dem Ende des Hooks (~2–3,5 s) bis zur Karte: helles Band mit kleinem Produktbild, Name und Preis — ersetzt das
          dunkle Infofeld. Nötig, weil die meisten vor dem Schluss gehen (TikTok im Mittel 1,8 s, gemessen 27.09.).
  KARTE   letzte ~2 s: Bild gross, Name, Preis, Versand-Satz, luxestyle.ch. Taugt zugleich als Titelbild im Profilraster
          (cover_s im Ergebnis → videoCoverMilliseconds bei Metricool).
Es ist IMMER ein Bild des Shopify-Produkts, nie ein erzeugtes. Welches, entscheidet das Bildmodell (bildurteil): kein fremder
Markenname, kein Text, ganzes Produkt, beste Note. Urteile liegen in social/_produktbild_urteil.jsonl und werden nicht wiederholt.

WAS SIE NICHT ANFASST: Dauer, Bildzahl, Ton (Spur wird kopiert, Bit für Bit) und den Film über der Leiste. Sie läuft NACH dem
Ausgabetor von schnitt.py; Meisterwerk-, Fremdmarken-Tor und Jury kommen danach und
sehen das fertige Reel mit Karte.

BEWEGUNG (Skill motion-design): Fläche wischt in 0,24 s von unten ein, Bild federt von 0,86 auf 1,00, Name → Preis → Adresse
folgen im Abstand von 0,07 s, danach langsamer Zoom 1,00 → 1,05 nur im Bild. Nach 0,6 s steht alles; mindestens 1 s Lesezeit.

  python3 automation/reel/produktkarte.py --reel in.mp4 --bild <url|datei> [--bild …] --titel "…" --preis "CHF 16.90" --out neu.mp4
          [--log <schnitt.json>]  Beginn aus dem Schnittplan (Takt der Musik); sonst gemessen (Wechsel der Schlussleiste)
          [--ab 9.2]              Beginn in Sekunden vorgeben
  python3 automation/reel/produktkarte.py --selbsttest
  Exit 0 = Karte liegt drauf · 3 = kein geeignetes Bild (Reel bleibt ohne Karte) · 4 = eigene Prüfung nicht bestanden · 1 = Fehler
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import overlay as ov          # noqa: E402
import schriften              # noqa: E402

FF = os.environ.get('FFMPEG', 'ffmpeg')
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
W, H = 1080, 1920
SAND, TINTE, BORDEAUX, GOLD, WEISS = ov.SAND, ov.TINTE, ov.BORDEAUX, ov.GOLD_RGB, ov.WEISS
KASTEN = 760                  # grösste Kantenlänge des Bildfelds; Text gleich breit (x 160–920, links der Knopfleiste)
BILD_Y, UNTEN = 352, 1440     # Bildfeld ab hier; unter 1440 liegt die Oberfläche von TikTok/Instagram
X0 = (W - KASTEN) // 2
MIN_KANTE = 600               # kleinere Shopbilder wirken aufgeblasen
DAUER_MIN, DAUER_WUNSCH, DAUER_MAX = 1.7, 2.0, 2.6
LEISTE_Y, LEISTE_BILD = 1156, 226   # Band 1156–1440 deckt das dunkle Infofeld (1170–1440) ganz ab
PREIS_FORMAT = re.compile(r'(?:ab )?CHF \d{1,4}\.\d{2}')
VERSAND = 'Gratis Versand ab CHF 50 · Klarna & TWINT'     # Wortlaut wie die bestehende Fusszeile, keine neue Zusage
ADRESSE = 'luxestyle.ch'


def f_anzeige(px, schnitt=700):
    return ov.font(schriften.pfad('anzeige', schnitt) or ov.F_SANS_XB, px)


def f_text(px, schnitt=600):
    return ov.font(schriften.pfad('text', schnitt) or ov.F_SANS_B, px)


# ------------------------------------------------------------------------------------------------ Bewegung
def aus(p):
    """Ease-out (kubisch): schnell los, weich ankommen."""
    p = min(1.0, max(0.0, p)); return 1 - (1 - p) ** 3


def feder(p, ueber=1.35):
    """Ease-out mit kleinem Überschwinger (≈ 3 %) — nur für das Bild, nie für Text."""
    p = min(1.0, max(0.0, p)) - 1
    return 1 + (ueber + 1) * p ** 3 + ueber * p ** 2


# ------------------------------------------------------------------------------------------------ Bild wählen
def _laden(quelle, ordner, i):
    if not re.match(r'https?://', quelle):
        return Image.open(quelle).convert('RGB')
    u = quelle
    if 'cdn.shopify.com' in u and 'width=' not in u:
        u += ('&' if '?' in u else '?') + 'width=1200'
    z = os.path.join(ordner, f'bild_{i}')
    r = subprocess.run(['curl', '-sS', '-L', '--fail', '--max-time', '40', '-o', z, u], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f'Bild nicht ladbar: {r.stderr.strip()[:120]}')
    return Image.open(z).convert('RGB')


def _text_im_bild(im):
    """Wörter im Bild (Lieferantentext, Grössentabelle, Werbung)? None = keine OCR möglich → kein Urteil."""
    try:
        import schnitt
        g = np.asarray(im.convert('L').resize((720, int(720 * im.height / im.width))))
        w = schnitt.ocr(g)
    except Exception:
        return None
    if w is None:
        return None
    gut = [x[0] for x in w if float(x[1]) >= 70 and len(re.sub(r'[^A-Za-zÀ-ÿ]', '', str(x[0]))) >= 3]
    return gut


URTEIL_LEDGER = os.environ.get('PRODUKTBILD_LEDGER', os.path.join(REPO, 'social', '_produktbild_urteil.jsonl'))
URTEIL_FRAGE = """Du wählst das Produktbild für die Schlusskarte eines Werbevideos des Schweizer Shops LuxeStyle. Produkt: «{titel}».
Du siehst {n} Kandidaten, über jedem steht seine Nummer («Bild 1» …). Bewerte JEDES Bild:
  "marke": fremder Marken-, Firmen- oder Shopname bzw. Logo, irgendwo im Bild lesbar (auch schräg, klein, im Hintergrund, auf
           Anhängern oder Verpackung) — genau abschreiben, sonst "".
  "text": true, wenn Werbe-, Erklär- oder Masstext im Bild steht (Zentimeter-Angaben, «Package include», Pfeile mit Beschriftung).
  "produkt": true, wenn das ganze Produkt aus dem Titel klar zu erkennen ist (nicht nur Zubehör, Einzelteil oder Anleitung).
  "note": 0–10, wie hochwertig und verständlich das Bild als einziges Produktbild wirkt (hell, ruhig, scharf, ein klarer Held).
Antworte NUR mit JSON: {{"bilder": [{{"bild": 1, "marke": "", "text": false, "produkt": true, "note": 7}}, …]}}"""


def bildurteil(kandidaten, titel):
    """Kandidaten (PIL) vom Bildmodell beurteilen lassen → {index: dict} oder None (kein Modell). 27.12.2026: Die Texterkennung
    las «balenciaga» auf einem schräg liegenden Anhänger im Hintergrund nicht — das Bild stand schon auf der Karte."""
    import io
    sys.path.insert(0, os.path.join(REPO, 'automation'))
    K = 430; streifen = []; ab = 0
    je = max(3, -(-len(kandidaten) // 3))
    while ab < len(kandidaten):
        ims = kandidaten[ab:ab + je]; s = Image.new('RGB', (K * len(ims) + 8 * (len(ims) - 1), K + 40), 'white'); d = ImageDraw.Draw(s)
        for k, im in enumerate(ims):
            v = im.copy(); v.thumbnail((K, K), Image.LANCZOS); x = k * (K + 8)
            s.paste(v, (x + (K - v.width) // 2, 40 + (K - v.height) // 2)); d.text((x + 8, 2), f'Bild {ab + k + 1}', fill='black', font=f_text(28))
        b = io.BytesIO(); s.save(b, 'JPEG', quality=88); streifen.append(b.getvalue()); ab += je
    try:
        import zweitmodell
        j = zweitmodell.chat_json(URTEIL_FRAGE.format(titel=titel, n=len(kandidaten)), streifen)
        u = {int(x['bild']) - 1: x for x in j.get('bilder', []) if isinstance(x, dict) and str(x.get('bild', '')).isdigit()}
        return u if len(u) >= len(kandidaten) else None
    except Exception as e:
        print(f'  Bildurteil nicht möglich: {str(e)[:140]}', file=sys.stderr); return None


def _urteil_merken(schluessel, u):
    try:
        with open(URTEIL_LEDGER, 'a', encoding='utf-8') as f:
            f.write(json.dumps({'s': schluessel, 'u': {str(k): v for k, v in u.items()}}, ensure_ascii=False) + '\n')
    except OSError:
        pass


def _urteil_gemerkt(schluessel):
    try:
        for z in open(URTEIL_LEDGER, encoding='utf-8'):
            if schluessel in z:
                return {int(k): v for k, v in json.loads(z)['u'].items()}
    except (OSError, ValueError, KeyError):
        pass
    return None


def bild_waehlen(quellen, ordner, titel=''):
    """Bestes Shopbild: gross genug, kein fremder Markenname, möglichst ohne Text und mit dem ganzen Produkt; bei Gleichstand die
    Reihenfolge des Shops. Ohne Urteil des Bildmodells gibt es KEIN Bild (BILD_OHNE_URTEIL=1 erlaubt die reine Texterkennung).
    Rückgabe (Bild, Quelle) oder (None, Gründe)."""
    gruende, kand = [], []
    for i, q in enumerate(quellen[:9]):
        try:
            im = _laden(q, ordner, i)
        except Exception as e:
            gruende.append(f'{i + 1}: {str(e)[:80]}'); continue
        if min(im.size) < MIN_KANTE:
            gruende.append(f'{i + 1}: nur {im.width}×{im.height} px'); continue
        if not 0.5 <= im.width / im.height <= 2.0:
            gruende.append(f'{i + 1}: Seitenverhältnis {im.width / im.height:.2f}'); continue
        kand.append((im, q))
    if not kand:
        return None, gruende
    s = hashlib.sha1('|'.join([titel] + [q for _, q in kand]).encode()).hexdigest()
    u = _urteil_gemerkt(s)
    if u is None:
        u = bildurteil([im for im, _ in kand], titel)
        if u:
            _urteil_merken(s, u)
    if not u:
        if os.environ.get('BILD_OHNE_URTEIL') != '1':
            return None, gruende + ['kein Urteil des Bildmodells']
        u = {i: {'marke': '', 'text': len(_text_im_bild(im) or []) >= 2, 'produkt': True, 'note': 5} for i, (im, _) in enumerate(kand)}
    import fremdmarke
    rang = []
    for i, (im, q) in enumerate(kand):
        x = u.get(i, {}); marke = fremdmarke.marken_filtern([str(x.get('marke') or '')])
        if marke:
            gruende.append(f'{i + 1}: Fremdmarke «{marke[0]}»'); continue
        if x.get('text') or not x.get('produkt'):
            gruende.append(f"{i + 1}: {'Text im Bild' if x.get('text') else 'Produkt nicht ganz zu sehen'}"); continue
        rang.append((-float(x.get('note') or 0), i, im, q))
    if not rang:
        return None, gruende
    rang.sort(key=lambda r: r[:2])
    if -rang[0][0] < 5:
        return None, gruende + [f'bestes Bild nur Note {-rang[0][0]:.0f}']
    return rang[0][2], rang[0][3]


# ------------------------------------------------------------------------------------------------ Karte zeichnen
def _zeilen(d, s, breite, px_max=46, px_min=36, maxz=2):
    """Name in höchstens zwei Zeilen; passt er nicht, wird die Schrift kleiner, dann fällt ein Zusatz nach «·», «:» oder «,» weg.
    Nie «…», nie ein halbes Wort."""
    s = ov.ohne_emoji(s)
    while True:
        for px in range(px_max, px_min - 1, -2):
            z = ov.umbruch(d, s, f_text(px), breite)
            if len(z) <= maxz and all(d.textlength(x, font=f_text(px)) <= breite for x in z):
                return z, px
        kurz = re.sub(r'\s*(?:[·:,–|]|\bmit\b|\bfür\b)[^·:,–|]*$', '', s).strip()
        if not kurz or kurz == s:
            return [], px_min
        s = kurz


class Karte:
    def __init__(self, bild, titel, preis):
        self.bild = bild
        # 1. Texte messen (Name 1–2 Zeilen, Preis, Versand-Satz, Adresse) — danach füllt das Bild, was übrig bleibt
        d0 = ImageDraw.Draw(Image.new('RGB', (10, 10)))
        z, px = _zeilen(d0, titel, KASTEN)
        teile = []                                  # (Zeilen, Schrift, Farbe, Zeilenhöhe, Abstand danach, Knopf)
        if z:
            teile.append((z, f_text(px), TINTE, int(px * 1.16), 8, False))
        if preis:
            p = 100
            while d0.textlength(preis, font=f_anzeige(p)) > KASTEN:
                p -= 4
            teile.append(([preis], f_anzeige(p), BORDEAUX, int(p * 1.06), 6, False))
        teile.append(([VERSAND], f_text(31, 500), (70, 66, 60), 42, 14, False))
        teile.append(([ADRESSE], f_text(40), WEISS, 64, 0, True))
        texthoehe = sum(len(x[0]) * x[3] + x[4] for x in teile)
        kante = min(KASTEN, UNTEN - BILD_Y - 28 - texthoehe)
        ar = bild.width / bild.height
        self.bw, self.bh = (kante, int(round(kante / ar))) if ar >= 1 else (int(round(kante * ar)), kante)
        self.bx, self.by = (W - self.bw) // 2, BILD_Y + (kante - self.bh) // 2
        # 2. Grund mit Wortmarke (steht mit der Fläche)
        g = Image.new('RGB', (W, H), SAND); d = ImageDraw.Draw(g)
        fS = ov.font(ov.F_MARKE, 44); b = sum(d.textlength(c, font=fS) + 8 for c in 'LUXESTYLE') - 8
        x = (W - b) / 2
        for c in 'LUXESTYLE':
            d.text((x, 258), c, font=fS, fill=TINTE); x += d.textlength(c, font=fS) + 8
        d.rectangle((W / 2 - 60, 322, W / 2 + 60, 325), fill=(190, 150, 60))
        # 3. weicher Schatten unter dem Bild
        s = Image.new('L', (W, H), 0)
        ImageDraw.Draw(s).rounded_rectangle((self.bx + 6, self.by + 18, self.bx + self.bw - 6, self.by + self.bh + 22), 36, fill=70)
        self.schatten = s.filter(ImageFilter.GaussianBlur(22))
        self.grund = g
        self.maske = Image.new('L', (self.bw * 2, self.bh * 2), 0)
        ImageDraw.Draw(self.maske).rounded_rectangle((0, 0, self.bw * 2 - 1, self.bh * 2 - 1), 72, fill=255)
        self.maske = self.maske.resize((self.bw, self.bh), Image.LANCZOS)
        # 4. Textblöcke als eigene Ebenen (bewegen sich nacheinander)
        self.boxen = []; self.bloecke = []
        y = UNTEN - texthoehe if kante < KASTEN else BILD_Y + kante + 28 + (UNTEN - BILD_Y - kante - 28 - texthoehe) // 3
        for zeilen, f, farbe, schritt, danach, knopf in teile:
            y = self._block(zeilen, f, farbe, y, schritt, knopf) + danach
        # 5. Leiste (kleines Bild + Name + Preis) für die Zeit zwischen Hook und Karte
        self.leiste, self.leiste_boxen = self._leiste(titel, preis)

    def _block(self, zeilen, f, farbe, y, schritt, knopf=False):
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for z in zeilen:
            fz = ov.sicher(f, z); b = d.textlength(z, font=fz); x = (W - b) / 2
            if knopf:
                d.rounded_rectangle((x - 44, y, x + b + 44, y + schritt), schritt // 2, fill=TINTE + (255,))
                bb = d.textbbox((0, 0), z, font=fz); ty = y + (schritt - (bb[3] - bb[1])) / 2 - bb[1]
                self.boxen.append([int(x - 44), int(y), int(x + b + 44), int(y + schritt)])
            else:
                ty = y
                self.boxen.append([int(v) for v in d.textbbox((x, ty), z, font=fz)])
            d.text((x, ty), z, font=fz, fill=tuple(farbe) + (255,))
            y += schritt
        kasten = im.getbbox(); self.bloecke.append((im.crop(kasten), kasten[0], kasten[1]))
        return y

    def _leiste(self, titel, preis):
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle((0, LEISTE_Y, W, UNTEN), fill=SAND + (255,)); d.rectangle((0, LEISTE_Y, W, LEISTE_Y + 4), fill=(190, 150, 60, 255))
        k = min(self.bild.size); l, o = (self.bild.width - k) // 2, (self.bild.height - k) // 2
        klein = self.bild.crop((l, o, l + k, o + k)).resize((LEISTE_BILD, LEISTE_BILD), Image.LANCZOS)
        m = Image.new('L', (LEISTE_BILD * 2, LEISTE_BILD * 2), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, LEISTE_BILD * 2 - 1, LEISTE_BILD * 2 - 1), 52, fill=255)
        by = LEISTE_Y + 4 + (UNTEN - LEISTE_Y - 4 - LEISTE_BILD) // 2
        im.paste(klein, (44, by), m.resize((LEISTE_BILD, LEISTE_BILD), Image.LANCZOS))
        x, breite = 44 + LEISTE_BILD + 34, 930 - (44 + LEISTE_BILD + 34)          # rechts ab x 930 liegt die Knopfleiste der App
        z, px = _zeilen(d, titel, breite, 42, 34)
        teile = [([s], f_text(px), TINTE, int(px * 1.15)) for s in z]
        if preis:
            p = 76
            while d.textlength(preis, font=f_anzeige(p)) > breite:
                p -= 4
            teile.append(([preis], f_anzeige(p), BORDEAUX, int(p * 1.08)))
        teile.append(([VERSAND], f_text(29, 500), (70, 66, 60), 36))
        y = LEISTE_Y + 4 + (UNTEN - LEISTE_Y - 4 - sum(s for *_, s in teile)) // 2
        boxen = []
        for (s,), f, farbe, schritt in teile:
            f = ov.sicher(f, s); d.text((x, y), s, font=f, fill=tuple(farbe) + (255,))
            boxen.append([int(v) for v in d.textbbox((x, y), s, font=f)]); y += schritt
        return im, boxen

    def zone_ok(self):
        """Alles in der sicheren Zone, Zeilen überlappen weder einander noch das Bild."""
        if not all(k[2] <= 932 and LEISTE_Y < k[1] and k[3] <= UNTEN for k in self.leiste_boxen):
            return False
        b = self.boxen
        return (all(k[0] >= X0 - 10 and k[2] <= W - X0 + 10 and k[3] <= UNTEN + 4 for k in b)
                and all(b[i][3] <= b[i + 1][1] + 2 for i in range(len(b) - 1)) and self.by + self.bh + 8 <= b[0][1])

    def bild_bei(self, t, dauer):
        """Vollbild der Karte zur Zeit t (Sekunden seit Kartenbeginn), ohne Einwisch-Versatz."""
        im = self.grund.copy()
        pf = feder((t - 0.06) / 0.34); sk = 0.86 + 0.14 * pf; al = aus((t - 0.04) / 0.16)
        if al > 0:
            im.paste(Image.new('RGB', (W, H), (60, 48, 30)), (0, 0), self.schatten.point(lambda v: int(v * al)))
            zoom = 1 + 0.05 * min(1.0, t / max(dauer, 0.1))
            bw, bh = self.bild.size; cw, ch = bw / zoom, bh / zoom
            foto = self.bild.transform((self.bw, self.bh), Image.EXTENT,
                                       ((bw - cw) / 2, (bh - ch) / 2, (bw + cw) / 2, (bh + ch) / 2), Image.BICUBIC)
            if abs(sk - 1) > 0.002:
                zw, zh = max(2, int(self.bw * sk)), max(2, int(self.bh * sk))
                foto = foto.resize((zw, zh), Image.BICUBIC); m = self.maske.resize((zw, zh), Image.BICUBIC)
            else:
                zw, zh, m = self.bw, self.bh, self.maske
            if al < 1:
                m = m.point(lambda v: int(v * al))
            im.paste(foto, (self.bx + (self.bw - zw) // 2, self.by + (self.bh - zh) // 2), m)
        for k, (blk, x, y) in enumerate(self.bloecke):
            p = aus((t - 0.14 - 0.07 * k) / 0.26)
            if p <= 0:
                continue
            b = blk if p >= 1 else Image.merge('RGBA', (*blk.split()[:3], blk.split()[3].point(lambda v: int(v * p))))
            im.paste(b, (x, y + int(round(44 * (1 - p)))), b)
        return im


# ------------------------------------------------------------------------------------------------ Video messen
def _ffinfo(p):
    e = subprocess.run([FF, '-hide_banner', '-i', p], capture_output=True, text=True).stderr
    m = re.search(r'Video:.*?(\d{3,5})x(\d{3,5}).*?([\d.]+) fps', e, re.S); d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', e)
    if not m or not d:
        raise RuntimeError('kein Videostrom lesbar')
    return dict(w=int(m[1]), h=int(m[2]), fps=float(m[3]), dauer=int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]), ton='Audio:' in e)


def _klein(p, b=54, h=96):
    r = subprocess.run([FF, '-v', 'error', '-i', p, '-an', '-vf', f'scale={b}:{h}:flags=area,format=gray', '-f', 'rawvideo', '-'],
                       capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode('utf8', 'ignore')[-200:])
    n = len(r.stdout) // (b * h)
    return np.frombuffer(r.stdout[:n * b * h], np.uint8).reshape(n, h, b).astype(np.float32)


def _ton_md5(p):
    r = subprocess.run([FF, '-v', 'error', '-i', p, '-map', '0:a', '-c', 'copy', '-f', 'md5', '-'], capture_output=True, text=True)
    return r.stdout.strip()


def beginn(G, fps, log=None):
    """Bild, an dem die Karte beginnt. Quelle 1: Schnittplan (CTA auf dem Takt). Quelle 2: grösster Wechsel der Schlussleiste
    (y 1170–1440) in den letzten 3 s. Sonst DAUER_WUNSCH vor Schluss."""
    n = len(G); a = None; quelle = 'fest'
    if log:
        try:
            a = int(round(float(json.load(open(log, encoding='utf-8'))['plan']['text']['cta'][0]) * fps)); quelle = 'plan'
        except Exception:
            a = None
    if a is None:
        lo = max(1, n - int(3.0 * fps)); hi = max(lo + 1, n - int(1.2 * fps))
        leiste = G[:, 59:72, 4:44]
        d = np.abs(leiste[lo:hi] - leiste[lo - 1:hi - 1]).mean(axis=(1, 2)); k = int(np.argmax(d)) if len(d) else 0
        if len(d) and d[k] >= 12 and d[k] >= 3 * max(1.0, float(np.median(d))):
            a = lo + k; quelle = 'gemessen'
    rest = (n - a) / fps if a is not None else 0
    hoch = max(DAUER_MIN, min(DAUER_MAX, 0.26 * n / fps))       # höchstens gut ein Viertel: bei 7,7 s waren 2,5 s Karte zu viel
    if a is None or rest < DAUER_MIN or rest > hoch:
        a = n - int(round((min(DAUER_WUNSCH, hoch) if rest < DAUER_MIN else hoch) * fps)); quelle += '+laenge'
    return max(int(4 * fps), a), quelle


def beginn_leiste(G, fps, a, log=None):
    """Bild, ab dem die Leiste steht (= das dunkle Infofeld erscheint). Plan, sonst grösster Wechsel im Infofeld zwischen 1,2 und
    5,5 s. None = nicht sicher erkannt → nur die Karte."""
    if log:
        try:
            f = int(round(float(json.load(open(log, encoding='utf-8'))['plan']['text']['info'][0]) * fps))
            return f if fps <= f < a - fps else None
        except Exception:
            pass
    lo, hi = int(1.2 * fps), min(int(5.5 * fps), a - fps)
    if hi - lo < fps:
        return None
    feld = G[:, 59:72, 2:46]; d = np.abs(feld[lo:hi] - feld[lo - 1:hi - 1]).mean(axis=(1, 2)); k = int(np.argmax(d)); f = lo + k
    # Echt ist der Wechsel nur, wenn das Feld DANACH dauerhaft dunkler/anders bleibt und oben (Film) weniger passiert als im Feld
    vor, nach = float(feld[f - 3:f].mean()), float(feld[f:f + 8].mean())
    return f if d[k] >= 10 and d[k] >= 4 * max(1.0, float(np.median(d))) and abs(vor - nach) >= 8 else None


def legen(reel, quellen, titel, preis, out, log=None, ab=None, crf=19):
    preis = (preis or '').strip()
    if preis and not PREIS_FORMAT.fullmatch(preis):
        raise ValueError(f'Preis «{preis}» nicht im Format «CHF 19.90» / «ab CHF 19.90»')
    i = _ffinfo(reel)
    if (i['w'], i['h']) != (W, H):
        raise ValueError(f"Reel ist {i['w']}x{i['h']}, erwartet {W}x{H}")
    fps = int(round(i['fps'])); G = _klein(reel); n = len(G)
    if n < 6 * fps:
        raise ValueError(f'Reel zu kurz ({n / fps:.1f} s)')
    with tempfile.TemporaryDirectory(prefix='karte_') as tmp:
        bild, q = bild_waehlen(quellen, tmp, titel)
        if bild is None:
            return dict(ok=False, code=3, grund='kein geeignetes Shopbild: ' + ' | '.join(q))
        K = Karte(bild, titel, preis)
        if not K.zone_ok():
            raise RuntimeError('Kartentext ausserhalb der sicheren Zone')
        a, woher = (int(round(ab * fps)), 'vorgegeben') if ab is not None else beginn(G, fps, log)
        # Die Karte steht bis zum LETZTEN Bild. Erst blieben bei nahtlosen Loops die letzten zwei Bilder frei — dann blitzte nach der Karte
        # für 0,08 s das alte dunkle Preisfeld auf (gesehen 27.12. am Seifenspender). Karte → Hook ist ein sauberer harter Schnitt.
        e = n; m = e - a
        if m < int(1.2 * fps):
            raise RuntimeError(f'nur {m / fps:.2f} s Platz für die Karte')
        lf = beginn_leiste(G, fps, a, log); lz = max(3, int(round(0.28 * fps))); lpng = os.path.join(tmp, 'leiste.png')
        if lf is not None:
            K.leiste.save(lpng)
            f0 = max(0, lf - lz + 1)               # steht ganz, wenn das alte Infofeld erschiene
        # concat statt overlay: mit «setpts=PTS+a» meldet ffmpeg 6.1 das Ende der Karten-Spur ohne den Versatz, der Film kam
        # 5 Bilder zu früh zurück (gemessen 27.12. am Schmuckset-Reel: 36 von 41 Kartenbildern sichtbar).
        teile = f"[0:v]split=2[x][y];[x]trim=end_frame={a},setpts=PTS-STARTPTS[A];[y]trim=start_frame={e},setpts=PTS-STARTPTS[C];" if e < n else \
                f"[0:v]trim=end_frame={a},setpts=PTS-STARTPTS[A];"
        if lf is not None:
            # Leiste gleitet weich ein (kubisch) und steht bis zur Karte; n zählt im getrimmten Teil ab 0. KEIN format=auto: das
            # rechnet den ganzen Film über RGB und schneidet helle Stellen über 235 ab (gemessen 27.12. im Selbsttest: 30 Stufen).
            teile = teile.replace('[A];', '[A0];', 1) + (f"[2:v]format=rgba[L];[A0][L]overlay=x=0:y='if(lt(n,{f0 + lz}),{UNTEN - LEISTE_Y}*pow(1-(n-{f0}+1)/{lz},3),0)'"
                                                         f":enable='gte(n,{f0})',format=yuv420p[A];")
        kette = teile + f"[1:v]format=yuv420p,setsar=1,setpts=PTS-STARTPTS[K];[A][K]{'[C]' if e < n else ''}concat=n={3 if e < n else 2}:v=1:a=0,fps={fps},setsar=1,format=yuv420p[v]"
        args = [FF, '-y', '-v', 'error', '-i', reel, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-framerate', str(fps), '-i', '-',
                *(['-i', lpng] if lf is not None else []), '-filter_complex', kette,
                '-map', '[v]', '-map', '0:a?', '-c:a', 'copy', '-frames:v', str(n), '-r', str(fps),
                '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
        fehler = tempfile.TemporaryFile()
        p = subprocess.Popen(args, stdin=subprocess.PIPE, stderr=fehler)
        wisch = max(1, int(round(0.24 * fps)))
        rohes = None
        try:
            for j in range(m):
                t = j / fps; im = K.bild_bei(t, m / fps)
                if j < wisch:                                   # Fläche wischt von unten ein: darüber läuft der Film weiter
                    kante = int(round(H * (1 - aus((j + 1) / wisch))))
                    if kante > 0:
                        if rohes is None:
                            rohes = _vollbilder(reel, a, wisch, fps)
                        f = Image.fromarray(rohes[min(j, len(rohes) - 1)])
                        if lf is not None:
                            f.paste(K.leiste, (0, 0), K.leiste)
                        f.paste(im.crop((0, 0, W, H - kante)), (0, kante)); im = f
                p.stdin.write(im.tobytes())
            p.stdin.close()
        except BrokenPipeError:
            pass
        rc = p.wait(); fehler.seek(0)
        if rc:
            raise RuntimeError('ffmpeg: ' + fehler.read().decode('utf8', 'ignore')[-300:])
        pr = pruefen(reel, out, G, a, e, K, m, fps, f0 if lf is not None else None, lz)
    pr.update(bild=q, beginn_s=round(a / fps, 2), dauer_s=round(m / fps, 2), beginn_aus=woher, fps=fps,
              leiste_ab_s=round(lf / fps, 2) if lf is not None else None, cover_s=round((a + min(m - 1, int(1.05 * fps))) / fps, 2),
              schrift='Fontshare' if schriften.pfad('anzeige', 700) else 'Inter')
    if not pr['ok']:
        os.remove(out)
    return pr


def _vollbilder(p, a, n, fps):
    r = subprocess.run([FF, '-v', 'error', '-i', p, '-an', '-vf', f"select='between(n,{a},{a + n - 1})',format=rgb24", '-vsync', '0',
                        '-f', 'rawvideo', '-'], capture_output=True)
    return np.frombuffer(r.stdout[: len(r.stdout) // (W * H * 3) * W * H * 3], np.uint8).reshape(-1, H, W, 3)


def pruefen(alt, neu, G, a, e, K, m, fps, f0=None, lz=0):
    """Misst am Ergebnis: Bildzahl, Ton, Film davor unverändert, Karte wirklich sichtbar bis zum letzten Bild."""
    N = _klein(neu); ver = []
    if len(N) != len(G):
        ver.append(f'Bildzahl {len(N)} statt {len(G)}')
    else:
        g = f0 if f0 is not None else a
        davor = float(np.abs(N[:g] - G[:g]).mean()) if g else 0.0
        if davor > 2.5:
            ver.append(f'Film vor der Karte verändert (Abweichung {davor:.1f})')
        if f0 is not None:
            oben = float(np.abs(N[f0:a, :57] - G[f0:a, :57]).mean())
            if oben > 2.5:
                ver.append(f'Film über der Leiste verändert (Abweichung {oben:.1f})')
            soll = np.asarray(K.leiste.convert('RGB').convert('L').resize((54, 96), Image.BOX)).astype(np.float32)[59:71]
            for j in (f0 + lz, a - 1):
                ist = float(np.abs(N[j, 59:71] - soll).mean())
                if ist > 6:
                    ver.append(f'Leiste nicht wie gezeichnet in Bild {j} (Abweichung {ist:.1f})')
        for j in (min(m - 1, int(0.9 * fps)), m - 1):          # Mitte UND letztes Kartenbild (27.12.: Karte endete 5 Bilder zu früh)
            soll = np.asarray(K.bild_bei(j / fps, m / fps).convert('L').resize((54, 96), Image.BOX)).astype(np.float32)
            ist = float(np.abs(N[a + j] - soll).mean())
            if ist > 6:
                ver.append(f'Karte nicht wie gezeichnet im Bild {j + 1}/{m} (Abweichung {ist:.1f})')
    if _ton_md5(alt) != _ton_md5(neu):
        ver.append('Tonspur verändert')
    return dict(ok=not ver, verstoesse=ver)


# ------------------------------------------------------------------------------------------------ Selbsttest
def selbsttest():
    n = 0

    def ok(b, was):
        nonlocal n
        if not b:
            raise SystemExit('SELBSTTEST FEHLER: ' + was)
        n += 1
    global bildurteil, URTEIL_LEDGER                         # kein Netz im Selbsttest: Urteil vorgeben
    fragen = []; antwort = {}
    def bildurteil(kand, titel):
        fragen.append(len(kand)); return antwort.get('u', {i: {'marke': '', 'text': False, 'produkt': True, 'note': 7} for i in range(len(kand))})
    ok(aus(0) == 0 and aus(1) == 1 and aus(0.5) > 0.8, 'Ease-out')
    ok(abs(feder(1) - 1) < 1e-9 and 1.0 < max(feder(x / 50) for x in range(51)) < 1.08, 'Überschwinger klein')
    with tempfile.TemporaryDirectory() as t:
        URTEIL_LEDGER = os.path.join(t, 'u.jsonl')
        fs = []
        for i, farbe in enumerate(((200, 30, 30), (30, 160, 30), (30, 30, 200), (90, 90, 90))):
            fs.append(os.path.join(t, f'w{i}.png')); Image.new('RGB', (700, 700), farbe).save(fs[-1])
        gut = lambda note, **k: {'marke': '', 'text': False, 'produkt': True, 'note': note, **k}
        antwort['u'] = {0: gut(9, marke='balenciaga'), 1: gut(9, text=True), 2: gut(6), 3: gut(8)}
        ok(bild_waehlen(fs, t, 'A')[1] == fs[3], 'ohne Fremdmarke, ohne Text, höchste Note')
        k = len(fragen); ok(bild_waehlen(fs, t, 'A')[1] == fs[3] and len(fragen) == k, 'Urteil wird nicht zweimal gekauft')
        antwort['u'] = {0: gut(9, marke='balenciaga'), 1: gut(9, text=True), 2: gut(9, produkt=False), 3: gut(3)}
        b0, g0 = bild_waehlen(fs, t, 'B'); ok(b0 is None and any('balenciaga' in x for x in g0) and any('Note 3' in x for x in g0), f'kein brauchbares Bild: {g0}')
        antwort['u'] = {i: gut(8, marke='LUXESTYLE') for i in range(4)}
        ok(bild_waehlen(fs, t, 'C')[1] == fs[0], 'eigener Name ist keine Fremdmarke; Gleichstand = Reihenfolge im Shop')
        antwort['u'] = None
        ok(bild_waehlen(fs, t, 'D')[0] is None, 'ohne Urteil kein Bild'); os.environ['BILD_OHNE_URTEIL'] = '1'
        ok(bild_waehlen(fs, t, 'D')[1] == fs[0], 'BILD_OHNE_URTEIL=1 erlaubt es'); del os.environ['BILD_OHNE_URTEIL']; del antwort['u']
        v = os.path.join(t, 'v.mp4')
        subprocess.run([FF, '-y', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=1080x1920:r=25:d=8', '-f', 'lavfi', '-i',
                        'sine=f=330:r=48000:d=8', '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ac', '2', v], check=True)
        rng = np.random.default_rng(3); yy, xx = np.mgrid[0:900, 0:900]
        foto = np.stack([120 + 90 * np.sin(xx / 70), 90 + 60 * np.cos(yy / 50), 60 + 40 * np.sin((xx + yy) / 90)], -1) + rng.normal(0, 4, (900, 900, 3))
        b = os.path.join(t, 'b.png'); Image.fromarray(np.clip(foto, 0, 255).astype(np.uint8)).save(b)
        klein = os.path.join(t, 'k.png'); Image.open(b).resize((300, 300)).save(klein)
        o = os.path.join(t, 'o.mp4')
        r = legen(v, [klein, b], 'Schmuckset: Zirkon-Halskette, Ohrringe, Ring', 'CHF 15.90', o)
        ok(r['ok'] and r['bild'] == b, f'zu kleines Bild übersprungen, zweites genommen: {r}')
        ok(1.2 <= r['dauer_s'] <= DAUER_MAX and _ffinfo(o)['ton'], f'Dauer/Ton: {r}')
        ok(r['leiste_ab_s'] is None, f'ohne Infofeld im Film keine Leiste erfinden: {r}')
        vi = os.path.join(t, 'vi.mp4')           # dunkles Infofeld ab 3,0 s wie im Motor
        subprocess.run([FF, '-y', '-v', 'error', '-i', v, '-vf', "eq=brightness=0.25,drawbox=x=0:y=1170:w=1080:h=270:color=black@0.7:t=fill:enable='gte(t,3)'",
                        '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-c:a', 'copy', vi], check=True)
        r2 = legen(vi, [b], 'Schmuckset: Zirkon-Halskette, Ohrringe, Ring', 'CHF 15.90', o)
        ok(r2['ok'] and r2['leiste_ab_s'] is not None and abs(r2['leiste_ab_s'] - 3.0) <= 0.08, f'Leiste genau ab dem Infofeld: {r2}')
        ok(r2['beginn_s'] < r2['cover_s'] < r2['beginn_s'] + r2['dauer_s'], f'Titelbild liegt in der Karte: {r2}')
        Gi = _klein(vi); Ki = Karte(Image.open(b).convert('RGB'), 'X', 'CHF 15.90')
        ok(any('Leiste nicht' in x for x in pruefen(vi, vi, Gi, 150, 200, Ki, 50, 25, 70, 7)['verstoesse']), 'fehlende Leiste muss auffallen')
        r3 = legen(v, [klein], 'X', 'CHF 15.90', o)
        ok(not r3['ok'] and r3['code'] == 3, 'nur zu kleines Bild → Exit 3')
        try:
            legen(v, [b], 'X', '15.90 Fr.', o); ok(False, 'falsches Preisformat muss scheitern')
        except ValueError:
            ok(True, '')
        # Gegenprobe des Messgeräts: ein Reel OHNE Karte darf die Prüfung nicht bestehen
        G = _klein(v); K = Karte(Image.open(b).convert('RGB'), 'X', 'CHF 15.90')
        g = pruefen(v, v, G, 150, 200, K, 50, 25)
        ok(not g['ok'] and any('Karte nicht' in x for x in g['verstoesse']), f'fehlende Karte muss auffallen: {g}')
        # Gegenprobe Ton: andere Tonspur fällt auf
        v2 = os.path.join(t, 'v2.mp4')
        subprocess.run([FF, '-y', '-v', 'error', '-i', v, '-af', 'volume=0.5', '-c:v', 'copy', '-c:a', 'aac', v2], check=True)
        ok('Tonspur verändert' in pruefen(v, v2, G, 150, 200, K, 50, 25)['verstoesse'], 'veränderte Tonspur muss auffallen')
    d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    z, _ = _zeilen(d, 'Herren Hemdjacke mit Brusttaschen, langen Ärmeln, Stehkragen, Knopfleiste und seitlichen Taschen für den Übergang', KASTEN)
    ok(1 <= len(z) <= 2 and '…' not in ''.join(z), f'langer Name gekürzt ohne Auslassungspunkte: {z}')
    for ti, pr_ in (('Kleid', 'ab CHF 1229.90'), ('Diamond Painting Geburtstagskarte zum Selbermachen', 'CHF 16.90'), ('Übergrösse: Ärmelloses Kleid mit Pailletten und Gürtel', 'ab CHF 25.90')):
        for gr in ((800, 1200), (800, 800), (1200, 800)):
            K = Karte(Image.new('RGB', gr), ti, pr_)
            ok(K.zone_ok(), f'Zone/Überlappung bei «{ti}» {gr}: {K.boxen}')
    K.boxen[1][1] = K.boxen[0][3] - 20
    ok(not K.zone_ok(), 'überlappende Zeilen müssen auffallen')
    print(f'produktkarte.py Selbsttest: {n}/{n} ok')


def main():
    ap = argparse.ArgumentParser(description='Karte mit dem echten Produktbild ans Ende eines Reels legen')
    ap.add_argument('--reel'); ap.add_argument('--bild', action='append', default=[]); ap.add_argument('--titel', default='')
    ap.add_argument('--preis', default=''); ap.add_argument('--out'); ap.add_argument('--log'); ap.add_argument('--ab', type=float)
    ap.add_argument('--selbsttest', action='store_true')
    a = ap.parse_args()
    if a.selbsttest:
        selbsttest(); return 0
    if not (a.reel and a.bild and a.out):
        ap.error('--reel, --bild und --out sind nötig')
    try:
        r = legen(a.reel, a.bild, a.titel, a.preis, a.out, log=a.log, ab=a.ab)
    except Exception as e:
        print(json.dumps(dict(ok=False, code=1, grund=f'{type(e).__name__}: {e}'[:300]), ensure_ascii=False)); return 1
    print(json.dumps(r, ensure_ascii=False))
    return 0 if r['ok'] else r.get('code', 4)


if __name__ == '__main__':
    sys.exit(main())
