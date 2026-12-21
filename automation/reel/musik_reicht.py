#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""musik_reicht.py — reicht ein Musikstück ab einem Start bis zum Ende des Reels? (21.12.2026)

ANLASS: Das Suno-Stück «Licht auf Gold» dauert 16,4 s. Wo die Musik früher endet als das Bild, füllte make_reel.sh den Rest mit
Stille (apad), fotos_reel.py/anzeige_bauen.py schrieben eine zu kurze Tonspur, und -shortest schnitt in anderen Wegen das Bild samt
Schlusskarte ab. Regel für ALLE Stellen, die ein Stück unter ein Reel legen (dieselbe wie in reel/musik_tauschen.py und
promo_montage.musik_plan): der gewünschte Start, sonst der erste gemessene Einstieg, bei dem es reicht, sonst Start 0 — reicht
auch das nicht, wird das Stück NICHT verwendet (MusikZuKurz / Exit 6). Gemessen wird das HÖRBARE Ende (letztes 50-ms-Stück über
−50 dBFS): Stille am Dateiende zählt nicht als Musik (mixkit-serene-view-443.mp3 endet 17 s vor dem Dateiende).

  python3 automation/reel/musik_reicht.py <stück> <start> <reel_sekunden>   → druckt den Start, bei dem es reicht (stderr: was geändert wurde)
                                                                             Exit 6: Stück kürzer als das Reel · Exit 1: nicht lesbar
  from musik_reicht import start_der_reicht, hoerbares_ende, MusikZuKurz    (Skripte in automation/reel/)
  python3 automation/reel/musik_reicht.py --selbsttest

Die Auswahl (automation/lib/musik_wahl.mjs reichtFilter, bild_reel_auswahl.reicht_filter) lässt solche Fenster gar nicht erst zu;
das hier ist die zweite Schicht an der Senke. Test über beide Schichten: automation/musik_reicht_test.py.
"""
import json
import os
import shutil
import subprocess
import sys

import numpy as np

FF = shutil.which("ffmpeg") or "ffmpeg"
TOLERANZ = 0.25      # s — so viel Ausklang darf am Reel-Ende fehlen (die Reels blenden die letzten 0,15–1,4 s ohnehin aus)
GRENZE_DB = -50.0
SR = 8000


class MusikZuKurz(ValueError):
    """Das Stück ist (ab jedem Start) kürzer als das Reel — nicht verwenden."""


def hoerbares_ende(pfad):
    """Sekunde, an der das letzte 50-ms-Stück über −50 dBFS endet (0.0 = ganz still). Fehler beim Lesen → OSError."""
    r = subprocess.run([FF, "-v", "error", "-i", pfad, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise OSError(f"{pfad}: nicht lesbar ({r.stderr.decode('utf-8', 'replace').strip()[:120]})")
    x = np.frombuffer(r.stdout, dtype=np.float32)
    n = int(SR * 0.05)
    k = len(x) // n
    if k == 0:
        return 0.0
    rms = np.sqrt((x[:k * n].reshape(k, n).astype(np.float64) ** 2).mean(axis=1))
    laut = np.flatnonzero(20 * np.log10(rms + 1e-12) > GRENZE_DB)
    return round(float((laut[-1] + 1) * 0.05), 2) if len(laut) else 0.0


def einstiege_von(pfad):
    """Gemessene Einstiege des Stücks aus _einstiege.json im selben Ordner ([] wenn keine)."""
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(pfad)), "_einstiege.json"), encoding="utf-8") as f:
            return [float(s) for s in (json.load(f).get(os.path.basename(pfad), {}).get("einstiege") or [])]
    except (OSError, ValueError, TypeError):
        return []


def start_der_reicht(pfad, start, reel_s, einstiege=None, ende=None):
    """→ (start, ende, grund). grund: «passt» | «Einstieg» | «Start 0». MusikZuKurz, wenn das Stück insgesamt kürzer als das Reel ist."""
    start, reel_s = max(0.0, float(start or 0)), float(reel_s)
    ende = hoerbares_ende(pfad) if ende is None else float(ende)
    if start + reel_s <= ende + TOLERANZ:
        return start, ende, "passt"
    for e in (einstiege_von(pfad) if einstiege is None else einstiege):
        if e + reel_s <= ende + TOLERANZ:
            return float(e), ende, "Einstieg"
    if reel_s <= ende + TOLERANZ:
        return 0.0, ende, "Start 0"
    raise MusikZuKurz(f"{os.path.basename(pfad)}: hörbar bis {ende:.1f} s — kürzer als das Reel ({reel_s:.1f} s)")


def selbsttest():
    import struct
    import tempfile
    td = tempfile.mkdtemp(prefix="_musik_reicht_")
    ok, rot = 0, []

    def pr(name, bedingung):
        nonlocal ok
        ok += bool(bedingung)
        if not bedingung:
            rot.append(name)
        print(f"  {'OK ' if bedingung else 'ROT'}  {name}")

    def wav(name, sek_ton, sek_stille=0.0):
        sr = 16000
        t = np.arange(int(sek_ton * sr)) / sr
        x = np.concatenate([0.3 * np.sin(2 * np.pi * 330 * t), np.zeros(int(sek_stille * sr))])
        pcm = np.round(x * 32767).astype("<i2").tobytes()
        fmt = struct.pack("<HHIIHH", 1, 1, sr, sr * 2, 2, 16)
        rumpf = b"WAVE" + b"fmt " + struct.pack("<I", 16) + fmt + b"data" + struct.pack("<I", len(pcm)) + pcm
        p = os.path.join(td, name)
        with open(p, "wb") as f:
            f.write(b"RIFF" + struct.pack("<I", len(rumpf)) + rumpf)
        return p
    try:
        print("SELBSTTEST musik_reicht")
        kurz = wav("kurz.wav", 16.4)
        lang = wav("lang.wav", 60.0)
        schwanz = wav("schwanz.wav", 20.0, 15.0)
        pr("hörbares Ende: 16,4-s-Stück → 16,4", abs(hoerbares_ende(kurz) - 16.4) < 0.06)
        pr("hörbares Ende: 20 s Ton + 15 s Stille → 20 (nicht 35)", abs(hoerbares_ende(schwanz) - 20.0) < 0.06)
        pr("hörbares Ende: reine Stille → 0", hoerbares_ende(wav("still.wav", 0.0, 5.0)) == 0.0)
        pr("passt: 16,4-s-Stück, Start 0, Reel 12 s", start_der_reicht(kurz, 0, 12)[::2] == (0.0, "passt"))
        pr("Start 8 s, Reel 12 s (nur 8,4 s Musik) → Start 0", start_der_reicht(kurz, 8, 12, einstiege=[])[::2] == (0.0, "Start 0"))
        pr("Start 8 s, Reel 12 s, gemessener Einstieg 3 s reicht → Einstieg 3", start_der_reicht(kurz, 8, 12, einstiege=[9.0, 3.0])[::2] == (3.0, "Einstieg"))
        try:
            start_der_reicht(kurz, 0, 20)
            pr("Reel 20 s + Stück 16,4 s → MusikZuKurz", False)
        except MusikZuKurz:
            pr("Reel 20 s + Stück 16,4 s → MusikZuKurz (das Stück wird nicht verwendet)", True)
        pr("Toleranz: Reel 16,6 s auf 16,4 s Musik geht (0,2 s Ausklang), 16,8 s nicht",
           start_der_reicht(kurz, 0, 16.6)[2] == "passt" and _zu_kurz(kurz, 0, 16.8))
        pr("Stille am Ende zählt nicht: Start 15 s, Reel 12 s im 35-s-Stück (hörbar bis 20) → nicht «passt»",
           start_der_reicht(schwanz, 15, 12, einstiege=[])[::2] == (0.0, "Start 0"))
        pr("langes Stück: Start 40 s, Reel 12 s → passt unverändert", start_der_reicht(lang, 40, 12)[::2] == (40.0, "passt"))
        with open(os.path.join(td, "_einstiege.json"), "w", encoding="utf-8") as f:
            json.dump({"kurz.wav": {"einstiege": [7.0, 2.0]}}, f)
        pr("Einstiege kommen aus _einstiege.json neben dem Stück", start_der_reicht(kurz, 8, 12)[::2] == (2.0, "Einstieg"))
        r = subprocess.run([sys.executable, os.path.abspath(__file__), kurz, "8", "12"], capture_output=True, text=True)
        pr("Aufruf: druckt den korrigierten Start, Exit 0, Hinweis auf stderr", r.returncode == 0 and r.stdout.strip() == "2.0" and "reicht" in r.stderr)
        r = subprocess.run([sys.executable, os.path.abspath(__file__), kurz, "0", "20"], capture_output=True, text=True)
        pr("Aufruf: Reel 20 s + Stück 16,4 s → Exit 6, keine Zahl auf stdout", r.returncode == 6 and not r.stdout.strip())
        r = subprocess.run([sys.executable, os.path.abspath(__file__), os.path.join(td, "gibtsnicht.wav"), "0", "11"], capture_output=True, text=True)
        pr("Aufruf: fehlende Datei → Exit 1 (nie still Start 0)", r.returncode == 1 and not r.stdout.strip())
    finally:
        shutil.rmtree(td, ignore_errors=True)
    print(f"MUSIK-REICHT-SELBSTTEST: {'ROT — ' + ' · '.join(rot) if rot else f'{ok} von {ok} Prüfungen grün'}")
    return 1 if rot else 0


def _zu_kurz(pfad, start, reel_s):
    try:
        start_der_reicht(pfad, start, reel_s, einstiege=[])
        return False
    except MusikZuKurz:
        return True


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 1
    pfad, start, reel_s = argv[0], float(argv[1]), float(argv[2])
    try:
        neu, ende, grund = start_der_reicht(pfad, start, reel_s)
    except MusikZuKurz as e:
        print(f"musik_reicht: {e}", file=sys.stderr)
        return 6
    except OSError as e:
        print(f"musik_reicht: {e}", file=sys.stderr)
        return 1
    if grund != "passt":
        print(f"musik_reicht: {os.path.basename(pfad)} reicht ab {start:g} s nicht für {reel_s:g} s (hörbar bis {ende:.1f} s) → {grund} {neu:g} s", file=sys.stderr)
    print(f"{neu:g}" if neu != int(neu) else f"{neu:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
