#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""musik_aufnehmen.py — nimmt EIN Stück in die Reel-Musik auf (21.12.2026, Betreiber «codex hat suno musik für dich»).

  python3 tools/musik_aufnehmen.py <datei> --name <kebab-name> --quelle <suno|mixkit|eigen> --lizenz "<Text>" \
          --stimmung <pool[,pool…]|ruht> [--beschreibung "…"] [--bpm N] [--einstieg S[,S…]] [--stimme "<Befund>"]
          [--grund "…"] [--trocken]
  python3 tools/musik_aufnehmen.py --messen <datei> [<datei> …] [--json]   Messwerte (nichts wird geschrieben)
  python3 tools/musik_aufnehmen.py --stimme-pruefen <datei> […] [--json]   Groq-Whisper: wird gesprochen/gesungen? (gratis, braucht GROQ_API_KEY)
  python3 tools/musik_aufnehmen.py --selbsttest                            Kopie an anderem Pfad, Gegenproben, zweiter Aufruf ändert nichts
  python3 tools/musik_aufnehmen.py --mutation                              je Schutzbedingung eine Kopie ohne sie — der Selbsttest MUSS rot werden

WAS ES TUT (Reihenfolge = Reihenfolge der Schreibschritte; der Pool-Eintrag kommt ZULETZT, weil ihn der laufende Reel-Motor sofort liest):
  1 prüfen    Name (kebab), Quelle, Lizenzangabe (Pflicht; bei suno/mixkit mit Link), Sperrliste _gesperrt.txt (Name mit jeder Endung),
              Stimmung = Schlüssel aus _stimmung.json oder «ruht», Format (WAV/MP3, dekodierbar), Dauer ≥ 8 s, nicht still, kein Clipping
  2 messen    Dauer, hörbares Ende, LUFS, True Peak, Helligkeit (8/16 kHz gegen 500–2000 Hz), Tempo, Einstiege und Fenster. Jedes Fenster
              lässt ≥ 12 s Musik bis zum hörbaren Ende übrig (sonst gäbe es ein Reel mit stillem Schluss); bevorzugt Starts, bei denen
              der erste starke Akzent 0,8–3,0 s nach dem Start liegt (Befund 15.12.2026)
  3 kopieren  automation/music/<name>.<endung> — ORIGINALBYTES (sha256 vorher = nachher; ein C2PA-/LIST-Block bleibt erhalten, nichts wird umkodiert)
  4 eintragen CREDITS.txt (EINE Zeile «- <datei>  (…, ~N BPM; Quelle; Lizenz; …)» — so lesen sie schnitt.py, promo_montage.py und
              bild_reel_auswahl.py), _einstiege.json (mit «nutzbar» = hörbares Ende), _fenster.json, _stimmung.json
              (Pool je Warengruppe ODER «ruht» = liegt bereit, rotiert nicht)
  5 abnehmen  schnitt.py (der Verbraucher) muss das Stück annehmen: musik_pfad(), bpm_hinweis(), einstiege()
Zweiter Aufruf mit denselben Angaben ändert nichts (idempotent). Ein erneuter Aufruf mit Pools holt ein «ruht»-Stück in die Rotation.
Aus der Rotation nimmt man ein Stück über die Sperrliste (_gesperrt.txt), nie durch Löschen.

Umlenkung für Tests: LUXE_MUSIK_DIR=<ordner> (Standard automation/music), LUXE_REPO=<repo> (für Kopien dieses Werkzeugs an anderem Pfad).
Exit: 0 ok · 2 verweigert (Grund auf stderr als «VERWEIGERT: …») · 1 Fehler.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("LUXE_REPO") or os.path.dirname(HIER)
FF = shutil.which("ffmpeg") or "ffmpeg"

DAUER_MIN = 8.0          # s — kürzer taugt für kein Reel (schnitt.py braucht ≥ 6 s ab Einstieg, Bild-Reels ≥ 8 s)
REEL_S = 12.0            # s — längstes Reel der Automatik (schnitt.py --ziel 12; Bild-Reels ≤ 11 s): so viel Musik lässt jedes Fenster übrig
FENSTER_ABSTAND = 9.0    # s — wie automation/lib/musik_wahl.mjs (zwei Starts näher als 9 s sind dasselbe Fenster)
EINSTIEG_ABSTAND = 3.0   # s — wie automation/music/einstiege.py
FENSTER_MAX = 5
STILL_LUFS = -35.0       # leiser = «still» (die Rotation liegt bei −9 … −18 LUFS)
STILL_ANTEIL_MAX = 0.5   # Anteil der 50-ms-Stücke unter −50 dBFS
CLIP_LAUF = 4            # so viele GLEICHE Abtastwerte am Anschlag hintereinander = eine abgeschnittene Kuppe (WAV)
CLIP_MAX_JE_S = 1.0      # mehr abgeschnittene Kuppen je Sekunde = Clipping (gemessen 21.12.: sauber 0/s, +3 dB übersteuert 34/s)
CLIP_ANTEIL_MAX = 0.0015  # Anteil der Abtastwerte ≥ 98 % Vollausschlag (MP3 hat keine gleichen Werte): sauber ≤ 0,06 %, übersteuert ≥ 0,22 %
AKZENT_VON, AKZENT_BIS, AKZENT_HORIZONT = 0.8, 3.0, 6.0   # wie tools/musik_einstieg_pruefen.py
QUELLEN = ("suno", "mixkit", "eigen")
RUHT = "ruht"
ENDUNGEN = (".wav", ".mp3")
KOPF = {"suno": "— LIZENZIERT · SUNO (KI-Produktion über das Suno-Pro-Abo des Betreibers; Stücke unverändert übernommen, tools/musik_aufnehmen.py):",
        "mixkit": "— LIZENZIERT · MIXKIT (fremde Stücke, Mixkit Stock Music Free License; unverändert übernommen, tools/musik_aufnehmen.py):",
        "eigen": "— ORIGINAL · EIGEN (selbst produziert; unverändert übernommen, tools/musik_aufnehmen.py):"}


class Verweigert(Exception):
    """Das Stück wird nicht aufgenommen (Exit 2). Der Text nennt die Schutzbedingung."""


# ------------------------------------------------------------------------------------------------ Pfade und Dateien
def musik_dir():
    return os.environ.get("LUXE_MUSIK_DIR") or os.path.join(REPO, "automation", "music")


def _pfad(name):
    return os.path.join(musik_dir(), name)


def _lies(name, leer=None):
    try:
        with open(_pfad(name), encoding="utf-8") as f:
            return f.read()
    except OSError:
        return leer


def _schreibe(name, text):
    """Atomar (Nachbar-Datei + rename): ein laufender Reel-Motor liest nie eine halbe Datei."""
    ziel = _pfad(name)
    tmp = ziel + ".neu"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    try:
        os.replace(tmp, ziel)
    except OSError:
        os.unlink(tmp)
        raise


def sha256(pfad):
    h = hashlib.sha256()
    with open(pfad, "rb") as f:
        for teil in iter(lambda: f.read(1 << 20), b""):
            h.update(teil)
    return h.hexdigest()


def gesperrt():
    """Namen aus _gesperrt.txt (erste Spalte), dazu derselbe Name ohne Endung — eine Sperre gilt für jede Dateiform des Stücks."""
    out = set()
    for z in (_lies("_gesperrt.txt", "") or "").splitlines():
        z = z.strip()
        if z and not z.startswith("#"):
            n = z.split("\t")[0].strip()
            out.add(n)
            out.add(os.path.splitext(n)[0])
    return out


def stimmung_lesen():
    roh = _lies("_stimmung.json")
    if roh is None:
        raise Verweigert("_stimmung.json fehlt — ohne sie kennt die Rotation keine Warengruppen")
    return json.loads(roh)


def _json_text(obj):
    """Schreibweise der vorhandenen Dateien (indent=1, Umlaute lesbar, kein Zeilenende am Schluss)."""
    return json.dumps(obj, indent=1, ensure_ascii=False)


# ------------------------------------------------------------------------------------------------ Ton lesen
def stream_info(pfad):
    """Codec, Abtastrate, Kanäle aus der ffmpeg-Kopfzeile (ffprobe ist in manchen Containern nur ein Ersatzprogramm)."""
    e = subprocess.run([FF, "-hide_banner", "-i", pfad], capture_output=True, text=True, errors="replace").stderr
    m = re.search(r"Stream #\d+:\d+.*?: Audio: (\w+)[^,]*, (\d+) Hz, ([^,\n]+)(?:, (\w+))?", e)
    if not m:
        return None
    kan = {"mono": 1, "stereo": 2}.get(m[3].strip(), None)
    if kan is None:
        k = re.match(r"(\d+) channels", m[3].strip())
        kan = int(k[1]) if k else 2
    return dict(codec=m[1], sr=int(m[2]), kanaele=kan, sampleformat=m[4] or "")


def dekodieren(pfad, sr=None, mono=False):
    """→ (float32-Feld (n, kanäle), Rate, info). Fehler beim Dekodieren = Verweigert."""
    info = stream_info(pfad)
    if not info:
        raise Verweigert(f"Format: {os.path.basename(pfad)} hat keine lesbare Tonspur")
    kan = 1 if mono else info["kanaele"]
    cmd = [FF, "-v", "error", "-i", pfad, "-vn", "-ac", str(kan)] + (["-ar", str(sr)] if sr else []) + ["-f", "f32le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise Verweigert(f"Format: {os.path.basename(pfad)} lässt sich nicht dekodieren ({r.stderr.decode('utf-8', 'replace').strip()[:120]})")
    x = np.frombuffer(r.stdout, dtype=np.float32)
    return x[:len(x) // kan * kan].reshape(-1, kan), (sr or info["sr"]), info


def behaelter(pfad):
    """«wav» / «mp3» nach dem INHALT (nicht nach der Endung), sonst None."""
    with open(pfad, "rb") as f:
        kopf = f.read(12)
    if kopf[:4] == b"RIFF" and kopf[8:12] == b"WAVE":
        return "wav"
    if kopf[:3] == b"ID3" or (len(kopf) > 1 and kopf[0] == 0xFF and (kopf[1] & 0xE0) == 0xE0):
        return "mp3"
    return None


def riff_bloecke(pfad):
    """[(kennung, länge)] einer WAV-Datei — zeigt, ob ein Herkunftsblock (C2PA) oder ein LIST-Block dabei ist."""
    out = []
    with open(pfad, "rb") as f:
        b = f.read()
    if b[:4] != b"RIFF":
        return out
    i = 12
    while i + 8 <= len(b):
        cid, sz = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        out.append((cid.decode("latin-1"), sz))
        i += 8 + sz + (sz & 1)
    return out


def herkunft(pfad):
    """Lesbare Herkunftsangaben aus der Datei selbst (Suno schreibt einen LIST-Kommentar und einen C2PA-Block mit Erzeugungszeit)."""
    out = {}
    try:
        with open(pfad, "rb") as f:
            b = f.read()
    except OSError:
        return out
    m = re.search(rb"made with suno; created=([0-9TZ:\-]+); id=([0-9a-f\-]{36})", b)
    if m:
        out["suno_datei"] = m[1].decode()
        out["suno_id"] = m[2].decode()
    m = re.search(rb"createdAtt([0-9TZ:\-]{20})", b)
    if m:
        out["suno_erzeugt"] = m[1].decode()
    m = re.search(rb"systemVersion[a-z](v[0-9.]+)", b)
    if m:
        out["suno_version"] = m[1].decode()
    if b"c2pa.claim" in b:
        out["c2pa"] = True
    return out


# ------------------------------------------------------------------------------------------------ Messen
def _ebur128(pfad):
    e = subprocess.run([FF, "-hide_banner", "-nostats", "-i", pfad, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, errors="replace").stderr
    t = e[e.rfind("Summary"):] if "Summary" in e else ""
    i = re.search(r"I:\s+(-?[\d.]+|-?inf|nan)\s+LUFS", t)
    tp = re.findall(r"Peak:\s+(-?[\d.]+|-?inf)\s+dBFS", t)

    def zahl(s):
        try:
            v = float(s)
            return v if np.isfinite(v) else None
        except (TypeError, ValueError):
            return None
    return (zahl(i[1]) if i else None), (zahl(tp[-1]) if tp else None)


def clip_laeufe(x):
    """Zahl der abgeschnittenen Kuppen: ≥ CLIP_LAUF aufeinanderfolgende Abtastwerte eines Kanals, die GLEICH sind und am Anschlag
    (|x| ≥ 0,999 des Vollausschlags) liegen. Ein sauber begrenztes Stück berührt den Anschlag, bleibt dort aber nicht stehen."""
    n = 0
    for k in range(x.shape[1]):
        a = x[:, k]
        oben = np.abs(a) >= 0.999
        if not oben.any():
            continue
        gleich = np.zeros(len(a), dtype=bool)
        gleich[1:] = (a[1:] == a[:-1])
        lauf = oben & gleich
        d = np.diff(np.concatenate(([0], lauf.astype(np.int8), [0])))
        start, ende = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
        n += int(((ende - start) + 1 >= CLIP_LAUF).sum())   # ein Lauf von L gleichen Folgewerten = L+1 gleiche Abtastwerte
    return n


def helligkeit(mono, sr):
    """Pegel bei 8 kHz und 16 kHz gegen die Mitte (500–2000 Hz), in dB — nachgebaut wie die Sperr-Messung vom 15.12.2026
    (Welch-Leistungsdichte, 1-kHz-Band um 8/16 kHz). Eichung: luxe-orchestra.wav ergibt −41/−65 (notiert am 15.12.: −42/−64)."""
    from scipy import signal
    if len(mono) < 8192 or sr < 34000:
        return None, None
    f, p = signal.welch(mono, sr, nperseg=4096)

    def band(lo, hi):
        m = (f >= lo) & (f < hi)
        return 10 * np.log10(float(p[m].mean()) + 1e-30) if m.any() else None
    mitte = band(500, 2000)
    h8, h16 = band(7500, 8500), band(15500, 16500)
    return (round(h8 - mitte, 1) if h8 is not None else None), (round(h16 - mitte, 1) if h16 is not None else None)


def stille(mono, sr, grenze_db=-50.0, stueck=0.05):
    """(Stille am Anfang s, Stille am Ende s, Anteil stiller 50-ms-Stücke)."""
    n = int(sr * stueck)
    k = len(mono) // n
    if k == 0:
        return 0.0, 0.0, 1.0
    rms = np.sqrt((mono[:k * n].reshape(k, n).astype(np.float64) ** 2).mean(axis=1))
    laut = 20 * np.log10(rms + 1e-12) > grenze_db
    if not laut.any():
        return round(k * stueck, 2), round(k * stueck, 2), 1.0
    erst, letzt = int(np.argmax(laut)), int(len(laut) - 1 - np.argmax(laut[::-1]))
    return round(erst * stueck, 2), round((k - 1 - letzt) * stueck, 2), round(float((~laut).mean()), 3)


def _onset(mono22, sr=22050, hop=512):
    import librosa
    return librosa.onset.onset_strength(y=mono22, sr=sr, hop_length=hop)


def tempo(mono22, sr=22050):
    """→ (bpm, sicher, details). Kamm-Filter über die Einsatz-Hüllkurve (wie schnitt.beat_raster die Phase sucht), bestes Raster in
    80–180 BPM. «sicher» nur, wenn (a) der Kamm deutlich über dem Mittel aller Raster liegt (≥ 1,25×) und (b) librosa.beat_track dasselbe
    Tempo, dessen Hälfte oder dessen Doppeltes auf ±4 % findet. Unsicher = der Aufrufer muss --bpm angeben (ein falsches Tempo legt in
    schnitt.py jeden Schnitt neben den Schlag). Gemessen 21.12.2026 an 6 Stücken mit bekanntem Tempo: 6 von 6 auf ±1 BPM."""
    import librosa
    hop = 256
    env = librosa.onset.onset_strength(y=mono22, sr=sr, hop_length=hop)
    if len(env) < 200 or float(env.max()) <= 0:
        return None, False, dict(grund="kein Einsatz messbar")
    t = librosa.times_like(env, sr=sr, hop_length=hop)
    e = (env - env.min()) / max(1e-9, float(env.max() - env.min()))
    beste = []
    for bpm in np.arange(60.0, 200.01, 0.5):
        p = 60.0 / bpm
        phis = np.arange(0, p, 0.01)
        ks = np.arange(0, int((t[-1] - 0.05) / p) + 1)
        pts = phis[:, None] + ks[None, :] * p
        ok = pts < t[-1]
        sc = (np.interp(pts, t, e) * ok).sum(axis=1) / np.maximum(1, ok.sum(axis=1))
        beste.append((float(sc.max()), float(bpm)))
    wert, bpm = max(b for b in beste if 80.0 <= b[1] < 180.0)
    tl, _ = librosa.beat.beat_track(onset_envelope=env, sr=sr, hop_length=hop)
    tl = float(np.atleast_1d(tl)[0]) if np.size(tl) else 0.0
    gleich = tl > 0 and any(abs(bpm - tl * v) / bpm <= 0.04 for v in (1.0, 0.5, 2.0))
    mittel = float(np.mean([b[0] for b in beste]))
    return round(bpm, 1), bool(gleich and wert >= 1.25 * mittel), dict(kamm=round(wert, 3), kamm_mittel=round(mittel, 3), librosa=round(tl, 1))


def _fenster_werte(mono22, sr=22050):
    """Fensterwert je 0,25-s-Start (mittlere Energie über REEL_S + Bonus für die ersten 1,5 s) — Methode aus automation/music/einstiege.py."""
    hop = int(sr * 0.25)
    rms = np.array([np.sqrt(np.mean(mono22[i:i + hop].astype(np.float64) ** 2) + 1e-12) for i in range(0, len(mono22) - hop, hop)])
    fl = int(REEL_S / 0.25)
    if len(rms) <= fl:
        return np.zeros(0)
    kum = np.convolve(rms, np.ones(fl), "valid")
    kopf = np.convolve(rms, np.ones(6), "valid")[:len(kum)]
    return kum / fl + kopf / 6


def akzent(env, s, sr=22050, hop=512):
    """Sekunden vom Start s bis zum stärksten Einsatz in [s, s + 6 s] (tools/musik_einstieg_pruefen.py: ok = 0,8–3,0 s)."""
    a, b = max(0, int(round(s * sr / hop))), min(len(env), int(round((s + AKZENT_HORIZONT) * sr / hop)))
    if b <= a:
        return None
    return round((a + int(np.argmax(env[a:b]))) * hop / sr - s, 2)


def fenster_waehlen(mono22, nutzbar, stille_anfang=0.0, wunsch=(), sr=22050):
    """→ (einstiege, fenster, hinweise). Jeder Start s erfüllt s + REEL_S ≤ nutzbar (hörbares Ende) — kein stiller Schluss — und
    liegt nicht in der Stille am Anfang. Ein Stück kürzer als REEL_S hat KEIN Fenster (Einstieg 0): die Rotation wählt es dann nicht.
    wunsch = vom Aufrufer genannte Starts (z. B. «Hauptteil ab 16 s»): sie kommen zuerst, sofern sie die Längenregel erfüllen."""
    hinweise = []
    letzter = nutzbar - REEL_S
    if letzter < 0:
        return [0.0], [], [f"Stück (hörbar bis {nutzbar:.1f} s) ist kürzer als ein Reel ({REEL_S:.0f} s): kein Fenster, nicht in der Rotation wählbar"]
    wert = _fenster_werte(mono22, sr)
    env = _onset(mono22, sr)
    erster = max(0.0, stille_anfang - 0.2)
    kand = [round(i * 0.25, 2) for i in range(int(letzter / 0.25) + 1) if erster <= i * 0.25 <= letzter + 1e-9]
    if not kand:
        kand = [round(min(letzter, erster), 2)]
    w = {s: (float(wert[min(len(wert) - 1, int(round(s / 0.25)))]) if len(wert) else 0.0) for s in kand}

    def gut(s):
        r = akzent(env, s)
        return r is not None and AKZENT_VON <= r <= AKZENT_BIS

    def waehle(abstand, n):
        gew = []
        for s in wunsch:
            if 0 <= s <= letzter + 1e-9 and all(abs(s - g) >= abstand - 1e-9 for g in gew):
                gew.append(round(float(s), 2))
            else:
                h = (f"Wunsch-Start {s:g} s verworfen (ab dort bleiben {max(0.0, nutzbar - s):.1f} s — weniger als {REEL_S:.0f} s — "
                     "oder zu nah am Nachbarn)")
                if h not in hinweise:
                    hinweise.append(h)
        # zuerst Starts mit Akzent bei 0,8–3,0 s (Zuschauer gehen im Median nach 1,8 s), dann der Rest — je nach Fensterenergie
        for menge in ([s for s in kand if gut(s)], kand):
            for s in sorted(menge, key=lambda s: (-w[s], s)):
                if len(gew) >= n:
                    break
                if all(abs(s - g) >= abstand - 1e-9 for g in gew):
                    gew.append(s)
        return gew[:n]
    return waehle(EINSTIEG_ABSTAND, 3), sorted(waehle(FENSTER_ABSTAND, FENSTER_MAX)), hinweise


def messen(pfad, mit_tempo=True):
    """Alle Messwerte eines Stücks (schreibt nichts). → (dict, Mono-Signal bei 22,05 kHz). mit_tempo=False spart die Tempo-Suche
    (aufnehmen() prüft erst Format, Stille und Clipping und misst das Tempo danach)."""
    x, sr, info = dekodieren(pfad)
    mono = x.mean(axis=1)
    dauer = len(mono) / sr
    lufs, tp = _ebur128(pfad)
    spitze = float(np.abs(x).max()) if len(x) else 0.0
    h8, h16 = helligkeit(mono, sr)
    s_an, s_end, s_anteil = stille(mono, sr)
    m = dict(datei=os.path.basename(pfad), behaelter=behaelter(pfad), codec=info["codec"], sr=sr, kanaele=info["kanaele"],
             bytes=os.path.getsize(pfad), sha256=sha256(pfad), dauer=round(dauer, 3), nutzbar=round(max(0.0, dauer - s_end), 2),
             lufs=lufs, true_peak=tp, spitze_dbfs=round(20 * np.log10(spitze + 1e-12), 2), clip_laeufe=clip_laeufe(x),
             clip_anteil=round(float((np.abs(x) >= 0.98).mean()), 6) if len(x) else 0.0, hell_8k=h8, hell_16k=h16,
             stille_anfang=s_an, stille_ende=s_end, still_anteil=s_anteil, herkunft=herkunft(pfad))
    if m["behaelter"] == "wav":
        m["riff"] = [k for k, _ in riff_bloecke(pfad)]
    y22 = dekodieren(pfad, sr=22050, mono=True)[0][:, 0]
    if mit_tempo:
        tempo_messen(m, y22)
    return m, y22


def tempo_messen(m, y22):
    bpm, sicher, det = tempo(y22) if m["dauer"] >= 4 else (None, False, {})
    m.update(bpm=bpm, bpm_sicher=sicher, bpm_details=det)


# ------------------------------------------------------------------------------------------------ Stimme (Groq-Whisper, gratis)
def stimme_urteil(antwort):
    """Rein: Whisper-Antwort (verbose_json) → dict(urteil, text, sekunden). Whisper erfindet auf Instrumentalmusik kurze Texte
    («you», Silbenketten in fremder Schrift) — die tragen hohe no_speech_prob und niedrige avg_logprob. Als Stimme zählt ein
    Abschnitt nur mit no_speech_prob < 0,3 UND avg_logprob > −0,6 UND mindestens zwei Wörtern; Urteil «stimme» ab 1,5 s solcher
    Abschnitte. Wortloser Gesang (Chor-Vokalisen, Summen) wird so NICHT erkannt."""
    seg = [s for s in (antwort.get("segments") or [])
           if s.get("no_speech_prob", 1.0) < 0.3
           and s.get("avg_logprob", -9.0) > -0.6
           and len(re.findall(r"\w{2,}", s.get("text", ""))) >= 2]
    sek = sum(max(0.0, float(s.get("end", 0)) - float(s.get("start", 0))) for s in seg)
    return dict(urteil="stimme" if sek >= 1.5 else "keine", sekunden=round(sek, 1),
                text=" ".join(s.get("text", "").strip() for s in seg)[:200], abschnitte=len(antwort.get("segments") or []))


def stimme_pruefen(pfad, schluessel=None, max_s=180):
    """Schickt bis zu max_s Sekunden (16 kHz mono, 48 kbit) an Groq-Whisper (whisper-large-v3, Gratis-Tarif). Ohne Schlüssel oder bei
    Netzfehler: urteil «ungeprüft» mit Grund — nie «keine» raten."""
    schluessel = schluessel or next((os.environ[k] for k in sorted(os.environ) if k.startswith("GROQ_API_KEY") and os.environ[k].strip()), "")
    if not schluessel:
        return dict(urteil="ungeprüft", grund="kein GROQ_API_KEY")
    with tempfile.TemporaryDirectory(prefix="_musik_stimme_") as td:
        mp3 = os.path.join(td, "probe.mp3")
        r = subprocess.run([FF, "-v", "error", "-y", "-i", pfad, "-vn", "-t", str(max_s), "-ac", "1", "-ar", "16000", "-b:a", "48k", mp3], capture_output=True)
        if r.returncode != 0 or not os.path.exists(mp3):
            return dict(urteil="ungeprüft", grund="Ausschnitt nicht erzeugbar")
        aus = os.path.join(td, "antwort.json")
        c = subprocess.run(["curl", "-sS", "--max-time", "240", "https://api.groq.com/openai/v1/audio/transcriptions",
                            "-H", "Authorization: Bearer " + schluessel, "-H", "User-Agent: luxe-musik-pruefung",
                            "-F", "model=whisper-large-v3", "-F", "response_format=verbose_json", "-F", "temperature=0",
                            "-F", "file=@" + mp3, "-o", aus, "-w", "%{http_code}"], capture_output=True, text=True)
        code = c.stdout.strip()[-3:]
        try:
            with open(aus, encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError):
            return dict(urteil="ungeprüft", grund=f"keine Antwort (HTTP {code or '?'})")
        if code != "200" or "segments" not in d:
            return dict(urteil="ungeprüft", grund=f"HTTP {code}: {str(d.get('error', d))[:120]}")
        u = stimme_urteil(d)
        u["sprache_geraten"] = d.get("language")
        u["geprueft_s"] = round(float(d.get("duration") or 0), 1)
        return u


# ------------------------------------------------------------------------------------------------ Prüfen (Schutzbedingungen)
def name_pruefen(name):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name or ""):
        raise Verweigert(f"Name «{name}» ist kein kebab-Name (klein, Ziffern, Bindestriche, ohne Endung)")


def lizenz_pruefen(quelle, lizenz):
    if quelle not in QUELLEN:
        raise Verweigert(f"Quelle «{quelle}» unbekannt ({'|'.join(QUELLEN)})")
    text = (lizenz or "").strip()
    if len(text) < 15:
        raise Verweigert("Lizenzangabe fehlt (--lizenz \"<Lizenz, Quelle, Abrufdatum>\") — ohne belegte Lizenz kommt nichts in die Reels")
    if quelle != "eigen" and "http" not in text:
        raise Verweigert("Lizenzangabe ohne Link zur Quelle (bei suno/mixkit gehört die Adresse der Lizenzseite dazu)")
    if "\n" in text or "BPM" in text:
        raise Verweigert("Lizenzangabe: eine Zeile, ohne das Wort «BPM» (schnitt.py liest das Tempo aus derselben Zeile)")
    return text


def sperre_pruefen(name, endung):
    sp = gesperrt()
    if name in sp or name + endung in sp:
        raise Verweigert(f"«{name}» steht in _gesperrt.txt — gesperrte Stücke werden nicht aufgenommen")


def stimmung_pruefen(stimmung, st):
    """→ Liste der Pool-Schlüssel ([] = ruht)."""
    teile = [t.strip() for t in (stimmung or "").split(",") if t.strip()]
    if not teile:
        raise Verweigert("--stimmung fehlt (Warengruppen aus _stimmung.json, z. B. schmuck,beauty — oder «ruht»)")
    if teile == [RUHT]:
        return []
    fremd = [t for t in teile if t not in (st.get("pools") or {})]
    if fremd:
        raise Verweigert(f"Stimmung {fremd} gibt es nicht — Schlüssel aus _stimmung.json: {', '.join(st.get('pools') or {})} (oder nur «ruht»)")
    return teile


def ton_pruefen(pfad, m):
    """Format, Dauer, Stille, Clipping — an den Messwerten m."""
    end = os.path.splitext(pfad)[1].lower()
    if m["behaelter"] != end[1:]:
        raise Verweigert(f"Format: Inhalt ist {m['behaelter'] or 'kein WAV/MP3'}, die Endung sagt {end}")
    if m["dauer"] < DAUER_MIN:
        raise Verweigert(f"Dauer {m['dauer']:.1f} s < {DAUER_MIN:.0f} s — zu kurz für ein Reel")
    if m["lufs"] is None:
        raise Verweigert("still: keine Lautheit messbar")
    if m["lufs"] < STILL_LUFS:
        raise Verweigert(f"still: {m['lufs']} LUFS (leiser als {STILL_LUFS:.0f})")
    if m["still_anteil"] > STILL_ANTEIL_MAX:
        raise Verweigert(f"still: {m['still_anteil']:.0%} der Zeit unter −50 dBFS")
    if m["clip_laeufe"] > CLIP_MAX_JE_S * m["dauer"]:
        raise Verweigert(f"Clipping: {m['clip_laeufe']} abgeschnittene Kuppen in {m['dauer']:.0f} s")
    if m["clip_anteil"] > CLIP_ANTEIL_MAX:
        raise Verweigert(f"Clipping: {m['clip_anteil']:.2%} der Abtastwerte am Anschlag")


# ------------------------------------------------------------------------------------------------ Eintragen
def credits_zeile(datei, beschreibung, bpm, quelle, lizenz, m, stimme, datum):
    tp = f"{m['true_peak']:+.1f} dBTP" if m.get("true_peak") is not None else "TP nicht gemessen"
    teile = [f"{beschreibung}, ~{int(round(bpm))} BPM" if beschreibung else f"~{int(round(bpm))} BPM",
             f"Quelle: {quelle}", f"Lizenz: {lizenz}", f"Stimme: {stimme}",
             f"{m['dauer']:.1f} s, {m['lufs']:.1f} LUFS / {tp}, unverändert übernommen (sha256 {m['sha256'][:12]}…)",
             f"aufgenommen mit tools/musik_aufnehmen.py am {datum}"]
    return f"- {datei}  ({'; '.join(teile)})"


def credits_eintragen(datei, zeile, quelle, trocken):
    """Eine Zeile je Stück; steht schon eine Zeile «- <datei>», bleibt CREDITS.txt unberührt. Der Abschnittskopf wird einmal angelegt,
    neue Zeilen kommen hinter die letzte Zeile IHRES Abschnitts (auch wenn danach andere Abschnitte folgen)."""
    txt = _lies("CREDITS.txt", "") or ""
    if re.search(r"(?m)^\s*-\s+" + re.escape(datei) + r"(?![\w.-])", txt):
        return "vorhanden"
    kopf = KOPF[quelle]
    marke = kopf.split(" (")[0]
    zeilen = txt.split("\n")
    while zeilen and not zeilen[-1].strip():
        zeilen.pop()
    if not any(z.startswith(marke) for z in zeilen):
        zeilen += ["", kopf, zeile]
    else:
        i = next(k for k, z in enumerate(zeilen) if z.startswith(marke))
        j = i + 1
        while j < len(zeilen) and not zeilen[j].startswith("—"):
            j += 1
        while j > i + 1 and not zeilen[j - 1].strip():
            j -= 1
        zeilen.insert(j, zeile)
    if not trocken:
        _schreibe("CREDITS.txt", "\n".join(zeilen) + "\n")
    return "neu"


def json_eintragen(name, aendern, trocken):
    """aendern(obj) → True, wenn sich etwas geändert hat. Schreibt nur dann."""
    roh = _lies(name)
    obj = json.loads(roh) if roh else {}
    if not aendern(obj):
        return "vorhanden"
    if not trocken:
        _schreibe(name, _json_text(obj))
    return "neu"


def stimmung_eintragen(datei, pools, grund, trocken):
    def aendern(st):
        geaendert = False
        st.setdefault("pools", {})
        ruht = st.get(RUHT) or {}
        if pools:
            for p in pools:
                if datei not in st["pools"][p]:
                    st["pools"][p].append(datei)
                    geaendert = True
            if datei in ruht:
                del ruht[datei]
                st[RUHT] = ruht
                geaendert = True
        else:
            in_pool = any(datei in v for v in st["pools"].values()) or (st.get("winter") or {}).get("datei") == datei
            if not in_pool and ruht.get(datei) != grund:
                ruht[datei] = grund
                st[RUHT] = ruht
                geaendert = True
        return geaendert
    return json_eintragen("_stimmung.json", aendern, trocken)


def abnahme_schnitt(datei):
    """Der Verbraucher entscheidet: schnitt.py muss das Stück annehmen (Lizenzzeile im ORIGINAL-Teil, Tempo, Einstieg)."""
    reel = os.path.join(REPO, "automation", "reel")
    if reel not in sys.path:
        sys.path.insert(0, reel)
    import schnitt
    alt = schnitt.MUSIK_DIR
    schnitt.MUSIK_DIR = musik_dir()
    try:
        schnitt.musik_pfad(datei)
        bpm, _ = schnitt.bpm_hinweis(datei)
        ein = schnitt.einstiege(datei)
    finally:
        schnitt.MUSIK_DIR = alt
    if not bpm:
        raise RuntimeError(f"schnitt.py findet kein Tempo für {datei} in CREDITS.txt")
    if not ein:
        raise RuntimeError(f"schnitt.py findet keinen Einstieg für {datei} in _einstiege.json")
    return bpm, ein


def aufnehmen(a):
    """Ein Stück aufnehmen. a = Namensraum (datei, name, quelle, lizenz, stimmung, beschreibung, bpm, einstieg, stimme, grund, trocken)."""
    quelle_datei = os.path.abspath(a.datei)
    if not os.path.isfile(quelle_datei):
        raise Verweigert(f"Datei fehlt: {a.datei}")
    # 1 prüfen — das Billige zuerst (kein Dekodieren, wenn schon der Name oder die Lizenz nicht stimmt)
    name_pruefen(a.name)
    lizenz = lizenz_pruefen(a.quelle, a.lizenz)
    endung = os.path.splitext(quelle_datei)[1].lower()
    sperre_pruefen(a.name, endung)
    pools = stimmung_pruefen(a.stimmung, stimmung_lesen())
    grund = (a.grund or "liegt bereit, noch nicht in der Rotation").strip()
    stimme = (a.stimme or "nicht maschinell geprüft").strip()
    beschreibung = (a.beschreibung or "").strip()
    if any("BPM" in t or "\n" in t for t in (beschreibung, stimme)):
        raise Verweigert("Beschreibung/Stimme: eine Zeile, ohne das Wort «BPM» (schnitt.py liest das Tempo aus derselben Zeile)")
    if endung not in ENDUNGEN:
        raise Verweigert(f"Format: Endung «{endung}» — nur WAV oder MP3")
    # 2 messen
    m, y22 = messen(quelle_datei, mit_tempo=False)
    ton_pruefen(quelle_datei, m)
    tempo_messen(m, y22)
    datei = a.name + endung
    ziel = _pfad(datei)
    if os.path.exists(ziel) and sha256(ziel) != m["sha256"]:
        raise Verweigert(f"{datei} liegt schon mit anderem Inhalt in der Musik — anderer Name oder die alte Datei zuerst prüfen")
    bpm = float(a.bpm) if a.bpm else m["bpm"]
    if not a.bpm and not m["bpm_sicher"]:
        raise Verweigert(f"Tempo unsicher (Kamm {m['bpm']} BPM, librosa {m['bpm_details'].get('librosa')}) — mit --bpm N festlegen "
                         "(ein falsches Tempo legt in schnitt.py jeden Schnitt neben den Schlag)")
    wunsch = [float(s) for s in str(a.einstieg or "").split(",") if s.strip()]
    einstiege, fenster, hinweise = fenster_waehlen(y22, m["nutzbar"], m["stille_anfang"], wunsch)
    if pools and not fenster:
        raise Verweigert(f"Stück (hörbar bis {m['nutzbar']:.1f} s) ist kürzer als ein Reel ({REEL_S:.0f} s): in keinem Pool wählbar — höchstens «--stimmung ruht»")
    datum = os.environ.get("LUXE_MUSIK_DATUM") or dt.datetime.now(dt.timezone.utc).strftime("%d.%m.%Y")
    zeile = credits_zeile(datei, beschreibung, bpm, a.quelle, lizenz, m, stimme, datum)
    schritte = {}
    # 3 kopieren (Originalbytes)
    if os.path.exists(ziel):
        schritte["datei"] = "vorhanden"
    else:
        schritte["datei"] = "neu"
        if not a.trocken:
            tmp = ziel + ".neu"
            shutil.copyfile(quelle_datei, tmp)
            if sha256(tmp) != m["sha256"]:
                os.unlink(tmp)
                raise RuntimeError("Kopie weicht vom Original ab — nichts aufgenommen")
            os.replace(tmp, ziel)
    # 4 eintragen — der Pool-Eintrag zuletzt
    schritte["credits"] = credits_eintragen(datei, zeile, a.quelle, a.trocken)

    def ein_aendern(e):
        if datei in e:
            return False
        e[datei] = {"dauer": round(m["dauer"], 1), "lufs": m["lufs"], "einstiege": einstiege, "nutzbar": m["nutzbar"]}
        return True

    def fen_aendern(f):
        if datei in f or not fenster:
            return False
        f[datei] = fenster
        return True
    schritte["einstiege"] = json_eintragen("_einstiege.json", ein_aendern, a.trocken)
    schritte["fenster"] = json_eintragen("_fenster.json", fen_aendern, a.trocken)
    schritte["stimmung"] = stimmung_eintragen(datei, pools, grund, a.trocken)
    # 5 abnehmen
    abnahme = None
    if not a.trocken:
        if sha256(ziel) != m["sha256"]:
            raise RuntimeError("Datei in der Musik weicht vom Original ab")
        abnahme = abnahme_schnitt(datei)
    return dict(datei=datei, schritte=schritte, pools=pools or RUHT, bpm=bpm, einstiege=einstiege, fenster=fenster, hinweise=hinweise,
                messwerte=m, abnahme=abnahme, trocken=bool(a.trocken), zeile=zeile)


# ------------------------------------------------------------------------------------------------ Selbsttest
def _wav_schreiben(pfad, x, sr=48000, extra=()):
    """16-Bit-PCM-WAV aus float (n, kanäle) in [-1, 1]; extra = [(kennung, bytes)] zusätzliche RIFF-Blöcke hinter den Daten."""
    pcm = np.clip(np.round(x * 32767.0), -32768, 32767).astype("<i2").tobytes()
    kan = x.shape[1]
    fmt = struct.pack("<HHIIHH", 1, kan, sr, sr * kan * 2, kan * 2, 16)
    teile = [b"fmt " + struct.pack("<I", len(fmt)) + fmt, b"data" + struct.pack("<I", len(pcm)) + pcm]
    for cid, body in extra:
        teile.append(cid + struct.pack("<I", len(body)) + body + (b"\x00" if len(body) & 1 else b""))
    rumpf = b"WAVE" + b"".join(teile)
    with open(pfad, "wb") as f:
        f.write(b"RIFF" + struct.pack("<I", len(rumpf)) + rumpf)


def _musik_attrappe(dauer=20.0, bpm=120.0, sr=48000, pegel=0.5, seed=1):
    """Kick auf jedem Schlag (abklingender tiefer Sinus), Hi-Hat auf den Zwischenschlägen (Rauschen), leiser Akkord dazu."""
    rng = np.random.default_rng(seed)
    n = int(dauer * sr)
    t = np.arange(n) / sr
    y = 0.06 * np.sin(2 * np.pi * 220 * t) + 0.05 * np.sin(2 * np.pi * 277.18 * t) + 0.04 * np.sin(2 * np.pi * 329.63 * t)
    p = 60.0 / bpm
    for k in range(int(dauer / p) + 1):
        i = int(k * p * sr)
        mm = min(n - i, int(0.16 * sr))
        if mm > 0:
            tt = np.arange(mm) / sr
            y[i:i + mm] += 0.8 * np.sin(2 * np.pi * (55 + 70 * np.exp(-tt * 45)) * tt) * np.exp(-tt * 20)
        j = int((k + 0.5) * p * sr)
        hh = min(n - j, int(0.03 * sr))
        if hh > 0:
            y[j:j + hh] += 0.12 * rng.standard_normal(hh) * np.exp(-np.arange(hh) / (0.008 * sr))
    y *= pegel / float(np.max(np.abs(y)))
    return np.stack([y, 0.97 * y], axis=1).astype(np.float32)


def _dir_abdruck(d):
    """Zustand eines Ordners (Name → sha256) — zum Vergleich «ändert nichts»."""
    return {n: sha256(os.path.join(d, n)) for n in sorted(os.listdir(d)) if os.path.isfile(os.path.join(d, n))}


def _ns(**kw):
    basis = dict(datei="", name="", quelle="eigen", lizenz="Eigenproduktion der Sitzung, frei für Werbung", stimmung="schmuck",
                 beschreibung="Test", bpm=None, einstieg="", stimme="", grund="", trocken=False)
    basis.update(kw)
    return argparse.Namespace(**basis)


def selbsttest():
    echt = os.path.join(REPO, "automation", "music")
    meta = ("CREDITS.txt", "_gesperrt.txt", "_stimmung.json", "_einstiege.json", "_fenster.json")
    echt_vorher = {n: sha256(os.path.join(echt, n)) for n in meta}
    echt_liste = sorted(os.listdir(echt))
    alt_env = os.environ.get("LUXE_MUSIK_DIR")
    td = tempfile.mkdtemp(prefix="_musik_aufnehmen_test_")
    md, qd = os.path.join(td, "musik"), os.path.join(td, "quellen")
    os.makedirs(md)
    os.makedirs(qd)
    for n in meta:
        shutil.copyfile(os.path.join(echt, n), os.path.join(md, n))
    with open(os.path.join(md, "_gesperrt.txt"), "a", encoding="utf-8") as f:
        f.write("test-gesperrt.wav\t2026-12-21\tKöder des Selbsttests\n")
    os.environ["LUXE_MUSIK_DIR"] = md
    os.environ["LUXE_MUSIK_DATUM"] = "21.12.2026"
    ok_n, rot = 0, []

    def pr(name, bedingung):
        nonlocal ok_n
        if bedingung:
            ok_n += 1
        else:
            rot.append(name)
        print(f"  {'OK ' if bedingung else 'ROT'}  {name}")

    def verweigert(titel, wort, **kw):
        """Der Aufruf MUSS mit Verweigert enden, der Grund MUSS wort enthalten, und der Musikordner bleibt unverändert."""
        vor = _dir_abdruck(md)
        try:
            aufnehmen(_ns(**kw))
            pr(f"verweigert: {titel}", False)
        except Verweigert as e:
            pr(f"verweigert: {titel} («{str(e)[:60]}»)", wort in str(e) and _dir_abdruck(md) == vor)
        except Exception as e:   # noqa: BLE001 — ein Absturz ist keine Verweigerung
            pr(f"verweigert: {titel} (Absturz {type(e).__name__}: {e})", False)

    try:
        gut = _musik_attrappe(20.0)
        q = lambda n: os.path.join(qd, n)   # noqa: E731
        _wav_schreiben(q("gut.wav"), gut)
        _wav_schreiben(q("gut_c2pa.wav"), gut * 0.9, extra=[(b"LIST", b"INFOICMT\x10\x00\x00\x00made with test\x00\x00"), (b"C2PA", b"\x00\x01jumbf-attrappe-c2pa.claim\x02")])
        _wav_schreiben(q("kurz16.wav"), _musik_attrappe(16.4))
        _wav_schreiben(q("kurz10.wav"), _musik_attrappe(10.0))
        _wav_schreiben(q("zukurz.wav"), _musik_attrappe(5.0))
        _wav_schreiben(q("still.wav"), np.zeros((48000 * 20, 2), np.float32))
        rng = np.random.default_rng(7)
        _wav_schreiben(q("leise.wav"), (rng.standard_normal((48000 * 20, 2)) * 0.004).astype(np.float32))      # ≈ −48 dBFS: nie unter −50, aber < −35 LUFS
        luecken = gut.copy()
        for k in range(20):
            luecken[int((k + 0.3) * 48000):int((k + 1) * 48000)] = 0.0                                          # 70 % jeder Sekunde stumm, der Rest laut
        _wav_schreiben(q("luecken.wav"), luecken)
        _wav_schreiben(q("clip.wav"), np.clip(gut * 6.0, -1.0, 1.0))                                            # harte Übersteuerung: flache Kuppen
        ca = gut.copy()                                                                                         # NUR der Anteil: viele Werte bei 0,98–0,99, nie gleich, nie ≥ 0,999
        idx = rng.choice(len(ca), size=int(len(ca) * 0.01), replace=False)
        ca[idx, 0] = 0.98 + 0.009 * rng.random(len(idx))
        _wav_schreiben(q("clip_anteil.wav"), ca)
        cl = gut.copy()                                                                                         # NUR die Läufe: 3 kurze flache Kuppen je Sekunde (Anteil 0,04 %)
        for k in range(60):
            cl[int(k / 3 * 48000) + 100:int(k / 3 * 48000) + 106, :] = 1.0
        _wav_schreiben(q("clip_laeufe.wav"), cl)
        t = np.arange(48000 * 20) / 48000
        dr = (0.3 * np.sin(2 * np.pi * 110 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t))).astype(np.float32)   # Fläche ohne Schlag
        _wav_schreiben(q("ohne_schlag.wav"), np.stack([dr, dr], axis=1))
        with open(q("kein_ton.wav"), "wb") as f:
            f.write(b"das ist kein Ton, nur Text\n" * 400)
        shutil.copyfile(q("gut.wav"), q("falsch.mp3"))
        shutil.copyfile(q("gut.wav"), q("gut.ogg"))
        subprocess.run([FF, "-v", "error", "-y", "-i", q("gut.wav"), "-b:a", "192k", q("gut.mp3")], check=True)
        st_vor = json.loads(_lies("_stimmung.json"))
        pool_namen = list(st_vor["pools"])
        echte_sperre = next(z.split("\t")[0] for z in open(os.path.join(echt, "_gesperrt.txt"), encoding="utf-8") if z.strip() and not z.startswith("#"))

        print("SELBSTTEST musik_aufnehmen (Kopie der Musik-Tabellen in", md + ")")
        # ---- Verweigerungen (jede lässt den Ordner unberührt)
        verweigert("stilles Stück (digitale Stille)", "still", datei=q("still.wav"), name="test-still")
        verweigert("leises Stück (−48 dBFS Rauschen: nur die LUFS-Grenze greift)", "LUFS", datei=q("leise.wav"), name="test-leise")
        verweigert("Stück mit 70 % Lücken (nur der Stille-Anteil greift)", "der Zeit unter", datei=q("luecken.wav"), name="test-luecken")
        verweigert("zu kurzes Stück (5 s)", "Dauer", datei=q("zukurz.wav"), name="test-zukurz")
        verweigert("gesperrter Name (Köder)", "_gesperrt.txt", datei=q("gut.wav"), name="test-gesperrt")
        verweigert("gesperrter Name, andere Endung (MP3 statt WAV)", "_gesperrt.txt", datei=q("gut.mp3"), name="test-gesperrt")
        verweigert(f"gesperrter Name aus der echten Liste ({echte_sperre})", "_gesperrt.txt", datei=q("gut.wav"), name=os.path.splitext(echte_sperre)[0])
        verweigert("fehlende Lizenz (leer)", "Lizenzangabe fehlt", datei=q("gut.wav"), name="test-a", lizenz="")
        verweigert("fehlende Lizenz (None)", "Lizenzangabe fehlt", datei=q("gut.wav"), name="test-a", lizenz=None)
        verweigert("fehlende Lizenz (nur «frei»)", "Lizenzangabe fehlt", datei=q("gut.wav"), name="test-a", lizenz="   frei   ")
        verweigert("Lizenz ohne Link bei Quelle suno", "ohne Link", datei=q("gut.wav"), name="test-a", quelle="suno", lizenz="Suno Pro, Quittung vom 20.12.2026")
        verweigert("Lizenz ohne Link bei Quelle mixkit", "ohne Link", datei=q("gut.wav"), name="test-a", quelle="mixkit", lizenz="Mixkit Stock Music Free License")
        verweigert("unbekannte Quelle", "unbekannt", datei=q("gut.wav"), name="test-a", quelle="youtube")
        verweigert("Clipping (harte Übersteuerung)", "Clipping", datei=q("clip.wav"), name="test-clip")
        verweigert("Clipping (nur Anteil am Anschlag, keine gleichen Werte)", "am Anschlag", datei=q("clip_anteil.wav"), name="test-clip")
        verweigert("Clipping (nur flache Kuppen, Anteil klein)", "Kuppen", datei=q("clip_laeufe.wav"), name="test-clip")
        verweigert("kein Ton (Text mit Endung .wav)", "Format", datei=q("kein_ton.wav"), name="test-keinton")
        verweigert("Inhalt WAV, Endung .mp3", "Inhalt ist", datei=q("falsch.mp3"), name="test-falsch")
        verweigert("Endung .ogg", "nur WAV oder MP3", datei=q("gut.ogg"), name="test-ogg")
        verweigert("unbekannte Stimmung", "gibt es nicht", datei=q("gut.wav"), name="test-a", stimmung="gibtsnicht")
        verweigert("Stimmung leer", "--stimmung fehlt", datei=q("gut.wav"), name="test-a", stimmung="")
        verweigert("Name mit Grossbuchstaben", "kebab", datei=q("gut.wav"), name="Test-Gut")
        verweigert("Name mit Endung", "kebab", datei=q("gut.wav"), name="test-gut.wav")
        verweigert("Tempo unsicher ohne --bpm (Fläche ohne Schlag)", "Tempo unsicher", datei=q("ohne_schlag.wav"), name="test-flaeche")
        verweigert("Stück kürzer als ein Reel (10 s) in einen Pool", "kürzer als ein Reel", datei=q("kurz10.wav"), name="test-kurz10")
        verweigert("«BPM» in der Beschreibung", "BPM", datei=q("gut.wav"), name="test-a", beschreibung="Majestic 85 BPM")
        verweigert("Datei fehlt", "Datei fehlt", datei=q("gibtsnicht.wav"), name="test-a")

        # Lautheit nicht messbar (die Messung liefert keine Zahl): saubere Verweigerung statt Absturz oder stiller Annahme
        echt_ebur = globals()["_ebur128"]
        globals()["_ebur128"] = lambda pfad: (None, None)
        try:
            verweigert("Lautheit nicht messbar (Messung liefert nichts)", "keine Lautheit messbar", datei=q("gut.wav"), name="test-ohnelufs")
        finally:
            globals()["_ebur128"] = echt_ebur

        # ---- trocken schreibt nichts
        vor = _dir_abdruck(md)
        r = aufnehmen(_ns(datei=q("gut.wav"), name="test-gut", stimmung=pool_namen[0], trocken=True))
        pr("--trocken: meldet «neu», schreibt nichts", r["schritte"]["datei"] == "neu" and r["schritte"]["stimmung"] == "neu" and _dir_abdruck(md) == vor)

        # ---- Gutfall WAV mit Herkunftsblöcken
        p0, p1 = pool_namen[0], pool_namen[-1]
        r = aufnehmen(_ns(datei=q("gut_c2pa.wav"), name="test-gut", stimmung=f"{p0},{p1}", beschreibung="Attrappe elegant"))
        ziel = os.path.join(md, "test-gut.wav")
        pr("Gutfall: alle fünf Schritte «neu»", all(v == "neu" for v in r["schritte"].values()))
        pr("Originalbytes: sha256 der Kopie = sha256 der Quelle", os.path.exists(ziel) and sha256(ziel) == sha256(q("gut_c2pa.wav")))
        pr("Herkunftsblöcke C2PA und LIST stehen in der Kopie", {"C2PA", "LIST"} <= {k for k, _ in riff_bloecke(ziel)})
        cr = _lies("CREDITS.txt")
        zl = [z for z in cr.splitlines() if z.startswith("- test-gut.wav")]
        pr("CREDITS: genau eine Zeile mit Tempo, Quelle, Lizenz, Stimme", len(zl) == 1 and "~120 BPM" in zl[0] and "Quelle: eigen" in zl[0]
           and "Lizenz: Eigenproduktion" in zl[0] and "Stimme: nicht maschinell geprüft" in zl[0] and "sha256" in zl[0])
        pr("CREDITS: Abschnittskopf angelegt, Zeile hinter dem ersten «— ORIGINAL» (schnitt.py liest nur dort)",
           KOPF["eigen"] in cr and cr.index("- test-gut.wav") > cr.index("— ORIGINAL"))
        pr("CREDITS: alte Zeilen unverändert (alter Text ist Anfang des neuen)", cr.startswith(open(os.path.join(echt, "CREDITS.txt"), encoding="utf-8").read().rstrip("\n")))
        pr("Abnahme: schnitt.py nimmt das Stück an (Tempo 120, Einstieg vorhanden)", r["abnahme"] is not None and abs(r["abnahme"][0] - 120) < 0.5 and len(r["abnahme"][1]) >= 1)
        st = json.loads(_lies("_stimmung.json"))
        pr("Stimmung: in genau den zwei genannten Pools, sonst nirgends", [k for k, v in st["pools"].items() if "test-gut.wav" in v] == sorted([p0, p1], key=pool_namen.index))
        pr("Stimmung: alle anderen Einträge unverändert",
           all([x for x in st["pools"][k] if x != "test-gut.wav"] == st_vor["pools"][k] for k in st_vor["pools"]) and st.get("winter") == st_vor.get("winter"))
        e = json.loads(_lies("_einstiege.json"))["test-gut.wav"]
        f = json.loads(_lies("_fenster.json"))["test-gut.wav"]
        pr("Einstiege: Dauer 20,0, hörbares Ende ≤ Dauer, jeder Einstieg lässt ≥ 12 s", e["dauer"] == 20.0 and e["nutzbar"] <= 20.0
           and all(s + REEL_S <= e["nutzbar"] + 1e-9 for s in e["einstiege"]) and len(e["einstiege"]) >= 1)
        pr("Fenster: ≥ 1, jedes lässt ≥ 12 s, Abstand ≥ 9 s", len(f) >= 1 and all(s + REEL_S <= e["nutzbar"] + 1e-9 for s in f)
           and all(b - a >= FENSTER_ABSTAND - 1e-9 for a, b in zip(f, f[1:])))

        # ---- zweiter Aufruf ändert nichts
        vor = _dir_abdruck(md)
        r2 = aufnehmen(_ns(datei=q("gut_c2pa.wav"), name="test-gut", stimmung=f"{p0},{p1}", beschreibung="Attrappe elegant"))
        pr("zweiter Aufruf: alle Schritte «vorhanden», Ordner bytegleich", all(v == "vorhanden" for v in r2["schritte"].values()) and _dir_abdruck(md) == vor)
        verweigert("gleicher Name, anderer Inhalt", "anderem Inhalt", datei=q("gut.wav"), name="test-gut")

        # ---- MP3, kurzes Stück (16,4 s), ruht → Pool, Wunsch-Einstieg, --bpm
        r = aufnehmen(_ns(datei=q("gut.mp3"), name="test-mp3", stimmung=p0))
        pr("MP3: aufgenommen, Bytes gleich", sha256(os.path.join(md, "test-mp3.mp3")) == sha256(q("gut.mp3")) and r["abnahme"] is not None)
        r = aufnehmen(_ns(datei=q("kurz16.wav"), name="test-kurz16", stimmung=p0))
        nb = r["messwerte"]["nutzbar"]
        pr(f"16,4-s-Stück: genau ein Fenster, Start + 12 s ≤ hörbares Ende ({r['fenster']}, Ende {nb})",
           len(r["fenster"]) == 1 and r["fenster"][0] + REEL_S <= nb + 1e-9 and all(s + REEL_S <= nb + 1e-9 for s in r["einstiege"]))
        r = aufnehmen(_ns(datei=q("kurz10.wav"), name="test-kurz10", stimmung=RUHT, grund="kürzer als ein Reel"))
        st = json.loads(_lies("_stimmung.json"))
        pr("10-s-Stück als «ruht»: aufgenommen, in keinem Pool, kein Fenster, Grund notiert", r["fenster"] == [] and st[RUHT].get("test-kurz10.wav") == "kürzer als ein Reel"
           and not any("test-kurz10.wav" in v for v in st["pools"].values()) and "test-kurz10.wav" not in json.loads(_lies("_fenster.json")))
        r = aufnehmen(_ns(datei=q("gut.wav"), name="test-ruht", stimmung=RUHT, grund="wartet auf Freigabe"))
        st = json.loads(_lies("_stimmung.json"))
        pr("«ruht»: steht mit Grund unter ruht, in keinem Pool", st[RUHT].get("test-ruht.wav") == "wartet auf Freigabe" and not any("test-ruht.wav" in v for v in st["pools"].values()))
        vor_cr = _lies("CREDITS.txt")
        r = aufnehmen(_ns(datei=q("gut.wav"), name="test-ruht", stimmung=p1))
        st = json.loads(_lies("_stimmung.json"))
        pr("Freigabe: erneuter Aufruf mit Pool holt das Stück aus «ruht» in den Pool, sonst ändert sich nichts",
           "test-ruht.wav" in st["pools"][p1] and "test-ruht.wav" not in st.get(RUHT, {}) and r["schritte"]["datei"] == "vorhanden"
           and r["schritte"]["credits"] == "vorhanden" and _lies("CREDITS.txt") == vor_cr and r["schritte"]["stimmung"] == "neu")
        r = aufnehmen(_ns(datei=q("gut.wav"), name="test-ruht", stimmung=RUHT))
        st = json.loads(_lies("_stimmung.json"))
        pr("«ruht» für ein Stück, das schon im Pool steht, nimmt es NICHT heraus (dafür ist die Sperrliste da)", "test-ruht.wav" in st["pools"][p1] and r["schritte"]["stimmung"] == "vorhanden")
        gut2 = _musik_attrappe(40.0, seed=3)
        _wav_schreiben(q("lang.wav"), gut2)
        r = aufnehmen(_ns(datei=q("lang.wav"), name="test-wunsch", stimmung=p0, einstieg="5,35"))
        pr("Wunsch-Einstieg 5 s übernommen, 35 s verworfen (ab dort nur 5 s Musik) mit Hinweis", r["fenster"][0] == 5.0 and 35.0 not in r["fenster"] and 35.0 not in r["einstiege"]
           and any("35" in h for h in r["hinweise"]) and all(s + REEL_S <= r["messwerte"]["nutzbar"] + 1e-9 for s in r["fenster"] + r["einstiege"]))
        r = aufnehmen(_ns(datei=q("ohne_schlag.wav"), name="test-flaeche", stimmung=p0, bpm=96))
        pr("Tempo unsicher MIT --bpm 96: aufgenommen, CREDITS nennt ~96 BPM", "~96 BPM" in r["zeile"] and abs(r["abnahme"][0] - 96) < 0.5)
        # Stille am Ende zählt nicht als Musik: 18 s Musik + 8 s Stille → die Datei dauert 26 s, Fenster gibt es aber nur bis 6 s
        schwanz = np.concatenate([_musik_attrappe(18.0), np.zeros((48000 * 8, 2), np.float32)])
        _wav_schreiben(q("schwanz.wav"), schwanz)
        r = aufnehmen(_ns(datei=q("schwanz.wav"), name="test-schwanz", stimmung=p0))
        pr(f"26-s-Datei mit 8 s Stille am Ende: hörbares Ende ≈ 18 s, Fenster nur bis 6 s ({r['fenster']}, Ende {r['messwerte']['nutzbar']})",
           17.5 <= r["messwerte"]["nutzbar"] <= 18.3 and bool(r["fenster"]) and all(s <= 6.3 for s in r["fenster"] + r["einstiege"]))

        # ---- Fehler-Einspritzung: verfälschte Kopie wird bemerkt, es bleibt nichts liegen; ein Fehler vor dem Pool-Eintrag aktiviert nichts
        echtes_copy = shutil.copyfile

        def falsche_kopie(a_, b_):
            echtes_copy(a_, b_)
            with open(b_, "ab") as fh:
                fh.write(b"\x00")
        shutil.copyfile = falsche_kopie
        vor = _dir_abdruck(md)
        try:
            aufnehmen(_ns(datei=q("gut.wav"), name="test-kopie", stimmung=p0))
            pr("verfälschte Kopie wird bemerkt", False)
        except RuntimeError as ex:
            pr("verfälschte Kopie wird bemerkt, nichts bleibt liegen", "weicht" in str(ex) and _dir_abdruck(md) == vor)
        finally:
            shutil.copyfile = echtes_copy
        st_vorher = _lies("_stimmung.json")
        echtes_replace = os.replace

        def replace_scheitert(a_, b_):
            if b_.endswith("_fenster.json"):
                raise OSError("Platte voll (Attrappe)")
            return echtes_replace(a_, b_)
        os.replace = replace_scheitert
        try:
            aufnehmen(_ns(datei=q("gut.wav"), name="test-abbruch", stimmung=p0))
            pr("Abbruch vor dem Pool-Eintrag", False)
        except OSError:
            pr("Abbruch beim Fenster-Eintrag: _stimmung.json unverändert (der Pool-Eintrag kommt zuletzt), keine Nachbar-Datei bleibt liegen",
               _lies("_stimmung.json") == st_vorher and not any(n.endswith(".neu") for n in os.listdir(md)))
        finally:
            os.replace = echtes_replace
        r = aufnehmen(_ns(datei=q("gut.wav"), name="test-abbruch", stimmung=p0))
        pr("erneuter Aufruf nach dem Abbruch vervollständigt nur den Rest (Fenster + Pool neu, Datei/CREDITS/Einstiege vorhanden)",
           r["schritte"] == dict(datei="vorhanden", credits="vorhanden", einstiege="vorhanden", fenster="neu", stimmung="neu"))

        # ---- Stimme: Urteil an echten Whisper-Antworten (21.12.2026) und an Grenzfällen, in denen nur EINE Bedingung entscheidet
        def seg(nsp, lp, text, a_=0.0, b_=4.0):
            return {"segments": [{"start": a_, "end": b_, "no_speech_prob": nsp, "avg_logprob": lp, "text": text}]}
        pr("Stimme: echte Sprache («Halterung für Rückspiegel-Handy. Jetzt bei Luxestyle.», 0,011/−0,19) → stimme",
           stimme_urteil(seg(0.011, -0.19, " Halterung für Rückspiegel-Handy. Jetzt bei Luxestyle.", 0, 3.9))["urteil"] == "stimme")
        pr("Stimme: Erfindung auf Instrumental (« you», 0,472/−1,46) → keine", stimme_urteil(seg(0.472, -1.46, " you", 0, 0.5))["urteil"] == "keine")
        pr("Stimme: Silbenkette in fremder Schrift (0,795/−1,03) → keine", stimme_urteil(seg(0.795, -1.03, " ក្លាក់ថ្របង្រនុងរោយ, ទៅក្រសោយ"))["urteil"] == "keine")
        pr("Stimme: nur no_speech_prob entscheidet (0,4/−0,2, 5 Wörter, 4 s) → keine", stimme_urteil(seg(0.4, -0.2, " das ist ein ganzer Satz"))["urteil"] == "keine")
        pr("Stimme: nur avg_logprob entscheidet (0,05/−0,9, 5 Wörter, 4 s) → keine", stimme_urteil(seg(0.05, -0.9, " das ist ein ganzer Satz"))["urteil"] == "keine")
        pr("Stimme: nur die Wortzahl entscheidet (0,05/−0,2, ein Wort, 4 s) → keine", stimme_urteil(seg(0.05, -0.2, " Yeah"))["urteil"] == "keine")
        pr("Stimme: nur die Dauer entscheidet (0,05/−0,2, 5 Wörter, 1 s) → keine", stimme_urteil(seg(0.05, -0.2, " das ist ein ganzer Satz", 0, 1.0))["urteil"] == "keine")
        groq_alt = {k: os.environ.pop(k) for k in list(os.environ) if k.startswith("GROQ_API_KEY")}
        try:
            u = stimme_pruefen(q("gut.wav"))
        finally:
            os.environ.update(groq_alt)
        pr("Stimme: ohne Schlüssel → «ungeprüft», nie «keine»", u["urteil"] == "ungeprüft")

        # ---- der echte Musikordner ist unberührt
        echt_nachher = {n: sha256(os.path.join(echt, n)) for n in meta}
        pr("der echte Musikordner ist unberührt (Tabellen bytegleich, keine Testdatei)", echt_nachher == echt_vorher and sorted(os.listdir(echt)) == echt_liste
           and not any(n.startswith("test-") for n in os.listdir(echt)))
    finally:
        if alt_env is None:
            os.environ.pop("LUXE_MUSIK_DIR", None)
        else:
            os.environ["LUXE_MUSIK_DIR"] = alt_env
        os.environ.pop("LUXE_MUSIK_DATUM", None)
        shutil.rmtree(td, ignore_errors=True)
    if rot:
        print(f"MUSIK-AUFNEHMEN-TEST: ROT — {len(rot)} von {ok_n + len(rot)} Prüfungen: " + " · ".join(rot)[:600])
        return 1
    print(f"MUSIK-AUFNEHMEN-TEST: {ok_n} von {ok_n} Prüfungen grün")
    return 0


# Je Schutzbedingung EINE Kopie ohne sie (alt → neu, alt kommt genau einmal vor). Der Selbsttest der Kopie MUSS rot werden.
MUTANTEN = [
    ("Name: kebab-Prüfung aus", 'if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name or ""):', "if False:"),
    ("Quelle: unbekannte Quelle erlaubt", "if quelle not in QUELLEN:", "if False:"),
    ("Lizenz: leere Angabe erlaubt", "if len(text) < 15:", "if False:"),
    ("Lizenz: ohne Link erlaubt", 'if quelle != "eigen" and "http" not in text:', "if False:"),
    ("Sperrliste: nicht geprüft", "if name in sp or name + endung in sp:", "if False:"),
    ("Sperrliste: gilt nur für dieselbe Endung", "out.add(os.path.splitext(n)[0])", "pass"),
    ("Stimmung: unbekannter Pool erlaubt", "if fremd:", "if False:"),
    ("Stimmung: leer erlaubt", "if not teile:", "if False:"),
    ("Format: jede Endung erlaubt", "if endung not in ENDUNGEN:", "if False:"),
    ("Format: Inhalt nicht mit der Endung verglichen", 'if m["behaelter"] != end[1:]:', "if False:"),
    ("Dauer: Mindestdauer aus", 'if m["dauer"] < DAUER_MIN:', "if False:"),
    ("still: nicht messbare Lautheit erlaubt", 'if m["lufs"] is None:', "if False:"),
    ("still: LUFS-Grenze aus", 'if m["lufs"] < STILL_LUFS:', 'if m["lufs"] < -999:'),
    ("still: Stille-Anteil aus", 'if m["still_anteil"] > STILL_ANTEIL_MAX:', "if False:"),
    ("Clipping: flache Kuppen nicht gezählt", 'if m["clip_laeufe"] > CLIP_MAX_JE_S * m["dauer"]:', "if False:"),
    ("Clipping: Anteil am Anschlag nicht geprüft", 'if m["clip_anteil"] > CLIP_ANTEIL_MAX:', "if False:"),
    ("Kollision: gleicher Name, anderer Inhalt erlaubt", 'if os.path.exists(ziel) and sha256(ziel) != m["sha256"]:', "if False:"),
    ("Tempo: unsicheres Tempo ohne --bpm erlaubt", 'if not a.bpm and not m["bpm_sicher"]:', "if False:"),
    ("Länge: Stück ohne Fenster darf in einen Pool", "if pools and not fenster:", "if False:"),
    ("Länge: Fenster dürfen über das hörbare Ende laufen", "letzter = nutzbar - REEL_S", "letzter = nutzbar - 1.0"),
    ("Länge: Wunsch-Start ungeprüft übernommen", "if 0 <= s <= letzter + 1e-9 and all(abs(s - g) >= abstand - 1e-9 for g in gew):", "if True:"),
    ("Länge: Stille am Ende zählt als Musik", 'nutzbar=round(max(0.0, dauer - s_end), 2)', "nutzbar=round(dauer, 2)"),
    ("«BPM» in der Beschreibung erlaubt", 'if any("BPM" in t or "\\n" in t for t in (beschreibung, stimme)):', "if False:"),
    ("idempotent: CREDITS-Zeile doppelt", 'if re.search(r"(?m)^\\s*-\\s+" + re.escape(datei) + r"(?![\\w.-])", txt):', "if False:"),
    ("idempotent: Pool-Eintrag doppelt", 'if datei not in st["pools"][p]:', "if True:"),
    ("idempotent: Einstiege überschrieben", "if datei in e:", "if False:"),
    ("trocken: Datei wird trotzdem kopiert", '        schritte["datei"] = "neu"\n        if not a.trocken:', '        schritte["datei"] = "neu"\n        if True:'),
    ("trocken: Tabellen werden trotzdem geschrieben", "    if not aendern(obj):\n        return \"vorhanden\"\n    if not trocken:", "    if not aendern(obj):\n        return \"vorhanden\"\n    if True:"),
    ("Originalbytes: verfälschte Kopie nicht bemerkt", 'if sha256(tmp) != m["sha256"]:', "if False:"),
    ("Freigabe: Stück bleibt trotz Pool unter «ruht»", "                del ruht[datei]", "                pass"),
    ("«ruht» nimmt ein Pool-Stück aus der Übersicht", "if not in_pool and ruht.get(datei) != grund:", "if ruht.get(datei) != grund:"),
    ("Reihenfolge: Pool-Eintrag vor den Fenstern", '    schritte["einstiege"] = json_eintragen("_einstiege.json", ein_aendern, a.trocken)\n    schritte["fenster"] = json_eintragen("_fenster.json", fen_aendern, a.trocken)\n    schritte["stimmung"] = stimmung_eintragen(datei, pools, grund, a.trocken)',
     '    schritte["stimmung"] = stimmung_eintragen(datei, pools, grund, a.trocken)\n    schritte["einstiege"] = json_eintragen("_einstiege.json", ein_aendern, a.trocken)\n    schritte["fenster"] = json_eintragen("_fenster.json", fen_aendern, a.trocken)'),
    ("Stimme: no_speech_prob nicht geprüft", 'if s.get("no_speech_prob", 1.0) < 0.3', 'if s.get("no_speech_prob", 1.0) < 2.0'),
    ("Stimme: avg_logprob nicht geprüft", 'and s.get("avg_logprob", -9.0) > -0.6', 'and s.get("avg_logprob", -9.0) > -99.0'),
    ("Stimme: Wortzahl nicht geprüft", 'and len(re.findall(r"\\w{2,}", s.get("text", ""))) >= 2]', 'and len(re.findall(r"\\w{2,}", s.get("text", ""))) >= 0]'),
    ("Stimme: Dauer nicht geprüft", 'urteil="stimme" if sek >= 1.5 else "keine"', 'urteil="stimme" if sek >= 0.1 else "keine"'),
    ("Stimme: ohne Schlüssel «keine» geraten", 'return dict(urteil="ungeprüft", grund="kein GROQ_API_KEY")', 'return dict(urteil="keine", grund="kein GROQ_API_KEY")'),
]


def mutation():
    """Kopien dieses Werkzeugs an einem anderen Pfad: erst unverändert (muss grün sein), dann je Schutzbedingung eine Mutante (muss rot sein)."""
    from concurrent.futures import ThreadPoolExecutor
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    kopf, _, rest = quelle.partition("\nMUTANTEN = [")      # nur der Code VOR der Liste wird verändert
    td = tempfile.mkdtemp(prefix="_musik_aufnehmen_mut_")
    env = dict(os.environ, LUXE_REPO=REPO)
    env.pop("LUXE_MUSIK_DIR", None)

    def lauf(i, text):
        d = os.path.join(td, f"m{i}")
        os.makedirs(d)
        p = os.path.join(d, "musik_aufnehmen.py")
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        c = subprocess.run([sys.executable, "-m", "py_compile", p], capture_output=True, text=True)
        if c.returncode != 0:
            return None, "kompiliert nicht: " + c.stderr.strip()[-200:]
        r = subprocess.run([sys.executable, p, "--selbsttest"], capture_output=True, text=True, env=env, timeout=900)
        return r.returncode, (r.stdout.strip().splitlines() or [""])[-1][:300]
    try:
        rc, zeile = lauf("ohne", quelle)
        print(f"Kopie an anderem Pfad, unverändert: {'GRÜN' if rc == 0 else 'ROT'} — {zeile}")
        if rc != 0:
            print("MUSIK-AUFNEHMEN-MUTATION: ROT — schon die unveränderte Kopie besteht nicht")
            return 1
        fehler = []
        auftraege = []
        for i, (name, alt, neu) in enumerate(MUTANTEN):
            if kopf.count(alt) != 1:
                fehler.append(f"{name}: Stelle kommt {kopf.count(alt)}× vor (erwartet 1)")
                continue
            auftraege.append((i, name, kopf.replace(alt, neu) + "\nMUTANTEN = [" + rest))
        with ThreadPoolExecutor(max_workers=4) as ex:
            erg = list(ex.map(lambda t: (t[1], lauf(t[0], t[2])), auftraege))
        ueberlebt = []
        for name, (rc, zeile) in erg:
            if rc is None:
                fehler.append(f"{name}: {zeile}")
            elif rc == 0:
                ueberlebt.append(name)
            print(f"  {'ROT (gut)  ' if rc not in (0, None) else 'GRÜN (schlecht)' if rc == 0 else 'UNGÜLTIG   '} {name}" + (f" — {zeile[:150]}" if rc not in (0, None) else ""))
        if fehler or ueberlebt:
            print(f"MUSIK-AUFNEHMEN-MUTATION: ROT — überlebt: {ueberlebt} · ungültig: {fehler}")
            return 1
        print(f"MUSIK-AUFNEHMEN-MUTATION: {len(erg)} von {len(MUTANTEN)} Mutanten rot (jede Schutzbedingung wird vom Selbsttest gebraucht)")
        return 0
    finally:
        shutil.rmtree(td, ignore_errors=True)


# ------------------------------------------------------------------------------------------------ Ausgabe
def tabelle(zeilen):
    kopf = ["datei", "dauer", "nutzbar", "lufs", "true_peak", "clip_laeufe", "clip_anteil", "hell_8k", "hell_16k", "bpm", "bpm_sicher", "stille_anfang", "stille_ende"]
    print("\t".join(kopf))
    for m in zeilen:
        print("\t".join(str(m.get(k)) for k in kopf))


def main():
    ap = argparse.ArgumentParser(description="Ein Stück in die Reel-Musik aufnehmen (siehe Kopf der Datei)")
    ap.add_argument("datei", nargs="*")
    ap.add_argument("--name")
    ap.add_argument("--quelle")
    ap.add_argument("--lizenz")
    ap.add_argument("--stimmung")
    ap.add_argument("--beschreibung", default="")
    ap.add_argument("--bpm", type=float)
    ap.add_argument("--einstieg", default="")
    ap.add_argument("--stimme", default="")
    ap.add_argument("--grund", default="")
    ap.add_argument("--trocken", action="store_true")
    ap.add_argument("--messen", action="store_true")
    ap.add_argument("--stimme-pruefen", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selbsttest", action="store_true")
    ap.add_argument("--mutation", action="store_true")
    a = ap.parse_args()
    if a.selbsttest:
        return selbsttest()
    if a.mutation:
        return mutation()
    try:
        if a.messen:
            erg = [messen(p)[0] for p in a.datei]
            if a.json:
                print(json.dumps(erg, ensure_ascii=False, indent=1))
            else:
                tabelle(erg)
            return 0
        if a.stimme_pruefen:
            erg = {os.path.basename(p): stimme_pruefen(p) for p in a.datei}
            print(json.dumps(erg, ensure_ascii=False, indent=1) if a.json
                  else "\n".join(f"{k}\t{v['urteil']}\t{v.get('text') or v.get('grund') or ''}" for k, v in erg.items()))
            return 0
        if len(a.datei) != 1:
            print(__doc__)
            return 1
        a.datei = a.datei[0]
        r = aufnehmen(a)
    except Verweigert as e:
        print(f"VERWEIGERT: {e}", file=sys.stderr)
        return 2
    s = r["schritte"]
    for h in r["hinweise"]:
        print("Hinweis:", h)
    print(r["zeile"])
    print(f"{'TROCKEN — nichts geschrieben: ' if r['trocken'] else ''}{r['datei']}: Datei {s['datei']} · CREDITS {s['credits']} · Einstiege {s['einstiege']} "
          f"· Fenster {s['fenster']} · Stimmung {s['stimmung']} ({r['pools'] if r['pools'] == RUHT else ','.join(r['pools'])}) · ~{r['bpm']:.0f} BPM · "
          f"Fenster {r['fenster']} · Einstiege {r['einstiege']} · {r['messwerte']['dauer']:.1f} s (hörbar bis {r['messwerte']['nutzbar']} s), {r['messwerte']['lufs']} LUFS"
          + (f" · schnitt.py nimmt es an ({r['abnahme'][0]:.0f} BPM)" if r["abnahme"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
