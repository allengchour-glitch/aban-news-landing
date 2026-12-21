#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""musik_reicht_test.py — kein Reel mit stillem Schluss (21.12.2026, Suno «Licht auf Gold» dauert 16,4 s).

Prüft die Regel «ein Stück wird nur gewählt/benutzt, wenn es ab dem Start bis zum Reel-Ende reicht» über ALLE Schichten:
  A Auswahl   automation/lib/musik_wahl.mjs (reichtFilter, musikWahlV3 mit bedarf) und automation/bild_reel_auswahl.py (reicht_filter,
              musik_waehle) — je 300 Ziehungen: Reel 20 s + Stück 16,4 s → das Stück kommt NIE; Reel 12 s → es kommt, immer mit einem
              Start, ab dem es reicht; Stille am Dateiende zählt nicht als Musik; JS und Python antworten gleich (200 Zufallsfälle)
  B Senke     automation/reel/make_reel.sh (über musik_reicht.py): Reel 20 s + Stück 16,4 s → Exit 6, KEINE Datei; Start zu spät →
              korrigiert, die letzten 2 s des fertigen Reels sind nicht still (beide Zweige: mit und ohne LAUTHEIT_2PASS).
              Gegenprobe: dieselbe make_reel.sh OHNE die neue Zeile erzeugt den stillen Schluss — das Messgerät schlägt aus.
  C Verdrahtung  jede Stelle, die Musik wählt oder unter ein Reel legt, benutzt Filter bzw. musik_reicht (Reel-Motor, Bild-Reels,
              Neu-Rendern, Foto-Reel, Anzeige, Montage, Anzeigen-Studio, Ton-Tausch); gesperrte Stücke sind in tiktok_video.py/promo_montage.py
              nicht wählbar; einstiege.py (ausgeführt auf einer Kopie) schreibt «nutzbar» und legt keinen Einstieg in den stillen Schwanz
              (Teil B zusätzlich: musik_tauschen.py weicht einem Einstieg im stillen Schwanz aus und bricht bei zu kurzem Stück ab)
  D Tabellen  die echten Musik-Tabellen: in jedem Warengruppen-Pool bleiben bei 11 s und bei 12 s Bedarf mindestens 3 Stücke wählbar

  python3 automation/musik_reicht_test.py              alles (≈ 60 s, kein Netz; arbeitet auf Kopien in einem Wegwerf-Ordner)
  python3 automation/musik_reicht_test.py --ohne-render   ohne Teil B (≈ 5 s)
  python3 automation/musik_reicht_test.py --mutation   je Schutzbedingung eine Kopie ohne sie — der Test MUSS rot werden
Umlenkung: MUSIK_REICHT_WURZEL=<repo-kopie> (die Mutationsprobe legt dort veränderte Quellen ab).
"""
import json
import os
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import time

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
WURZEL = os.environ.get("MUSIK_REICHT_WURZEL") or REPO
NODE = "/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else (shutil.which("node") or "node")
FF = shutil.which("ffmpeg") or "ffmpeg"
QUELLEN = ["automation/lib/musik_wahl.mjs", "automation/bild_reel_auswahl.py", "automation/cj_video_reel_engine.mjs",
           "automation/reel/make_reel.sh", "automation/reel/musik_reicht.py", "automation/reel/overlay.py",
           "automation/reel/fotos_reel.py", "automation/reel/anzeige_bauen.py", "automation/reel/promo_montage.py",
           "automation/reel/reel_neu_rendern.py", "automation/reel/bild_reel.py", "automation/ads/anzeigen_studio.py", "automation/tiktok_video.py",
           "automation/reel/musik_tauschen.py", "automation/music/einstiege.py"]


def _wav(pfad, sek_ton, sek_stille=0.0, sr=16000):
    t = np.arange(int(sek_ton * sr)) / sr
    x = np.concatenate([0.3 * np.sin(2 * np.pi * 330 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 2 * t)), np.zeros(int(sek_stille * sr))])
    pcm = np.round(x * 32767).astype("<i2").tobytes()
    fmt = struct.pack("<HHIIHH", 1, 1, sr, sr * 2, 2, 16)
    rumpf = b"WAVE" + b"fmt " + struct.pack("<I", 16) + fmt + b"data" + struct.pack("<I", len(pcm)) + pcm
    with open(pfad, "wb") as f:
        f.write(b"RIFF" + struct.pack("<I", len(rumpf)) + rumpf)


def _baum(td):
    """Kleines Repo in td: Kopien der Quellen aus WURZEL + künstliche Musik (kurz 16,4 s · lang1/lang2 40 s · schwanz 14 s Ton + 16 s Stille)."""
    for q in QUELLEN:
        ziel = os.path.join(td, q)
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
        shutil.copy2(os.path.join(WURZEL, q), ziel)
    fonts = os.path.join(REPO, "automation", "reel", "fonts")
    if os.path.isdir(fonts):
        shutil.copytree(fonts, os.path.join(td, "automation", "reel", "fonts"), dirs_exist_ok=True)
    md = os.path.join(td, "automation", "music")
    os.makedirs(md, exist_ok=True)   # einstiege.py liegt schon dort (Kopie aus QUELLEN)
    os.makedirs(os.path.join(td, "social"))
    _wav(os.path.join(md, "kurz.wav"), 16.4)
    _wav(os.path.join(md, "lang1.wav"), 40.0)
    _wav(os.path.join(md, "lang2.wav"), 40.0)
    _wav(os.path.join(md, "schwanz.wav"), 14.0, 16.0)
    _wav(os.path.join(md, "schwanz10.wav"), 14.0, 16.0)
    _wav(os.path.join(md, "kurz10.wav"), 10.0)
    _wav(os.path.join(md, "ton6.wav"), 6.0, 10.0)
    # schwanz10.wav = alter Eintrag OHNE «nutzbar», Einstieg 10 s: nach Dateilänge (30 s) passt ein 12-s-Reel, hörbar sind ab dort nur 4 s
    json.dump({"kurz.wav": {"dauer": 16.4, "nutzbar": 16.4, "einstiege": [0.0]}, "lang1.wav": {"dauer": 40.0, "einstiege": [5.0]},
               "lang2.wav": {"dauer": 40.0, "einstiege": [3.0]}, "schwanz.wav": {"dauer": 30.0, "nutzbar": 14.0, "einstiege": [1.0]},
               "schwanz10.wav": {"dauer": 30.0, "einstiege": [10.0]}, "kurz10.wav": {"dauer": 10.0, "einstiege": [1.0]}},
              open(os.path.join(md, "_einstiege.json"), "w"))
    json.dump({"kurz.wav": [0.0, 8.0], "lang1.wav": [5.0, 20.0], "lang2.wav": [3.0, 25.0], "schwanz.wav": [1.0, 4.0]}, open(os.path.join(md, "_fenster.json"), "w"))
    json.dump({"pools": {"test": ["kurz.wav", "lang1.wav", "lang2.wav"], "ende": ["schwanz.wav", "lang1.wav", "lang2.wav"]}}, open(os.path.join(md, "_stimmung.json"), "w"))
    open(os.path.join(md, "_gesperrt.txt"), "w").write("# Test\n")
    open(os.path.join(md, "CREDITS.txt"), "w").write("— ORIGINAL (Test)\n- kurz.wav (~120 BPM)\n- lang1.wav (~120 BPM)\n- lang2.wav (~120 BPM)\n- schwanz.wav (~120 BPM)\n- kurz10.wav (~120 BPM)\n")
    open(os.path.join(td, "social", "_musik_verlauf.txt"), "w").close()
    return md


JS_ZIEHEN = r"""
import fs from 'node:fs';
const { musikWahlV3, reichtFilter } = await import(process.argv[2]);
const a = JSON.parse(process.argv[3]);
if (a.art === 'ziehen') {
  const T = 1790000000000, aus = [];
  fs.writeFileSync(a.verlauf, '');
  for (let i = 0; i < a.n; i++) {
    const jetzt = T + i * 3.6e6, w = musikWahlV3(a.pool, 'pid' + i, { verlaufPfad: a.verlauf, dir: a.dir, jetztMs: jetzt, bedarf: a.bedarf });
    aus.push([w.datei, w.start]);
    if (w.datei) fs.appendFileSync(a.verlauf, `${new Date(jetzt).toISOString()}\t${w.datei}\t${w.start}\ttest\tid${i}\n`);
  }
  console.log(JSON.stringify(aus));
} else {
  console.log(JSON.stringify(a.faelle.map(f => { const r = reichtFilter(f.pool, f.fenster, f.dauern, f.bedarf); return [r.pool, f.pool.map(m => r.fenster[m] ?? null)]; })));
}
"""

PY_ZIEHEN = r"""
import json, sys, time, os
sys.path.insert(0, sys.argv[1])
import bild_reel_auswahl as b
a = json.loads(sys.argv[2])
if a["art"] == "ziehen":
    vp = os.path.join(os.path.dirname(sys.argv[1]), "social", "_musik_verlauf.txt")
    open(vp, "w").close()
    jetzt, aus = time.time(), []
    for i in range(a["n"]):
        m, st = b.musik_waehle("pid%d" % i, a["thema"], bedarf=a["bedarf"]) if a["bedarf"] is not None else b.musik_waehle("pid%d" % i, a["thema"])
        aus.append([m, st])
        if m:
            t = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(jetzt - (a["n"] - i) * 3600))
            open(vp, "a").write("%s\t%s\t%s\ttest\tid%d\n" % (t, m, st, i))
    print(json.dumps(aus))
else:
    out = []
    for f in a["faelle"]:
        p, fe = b.reicht_filter(f["pool"], f["fenster"], f["dauern"], f["bedarf"])
        out.append([p, [fe.get(m) for m in f["pool"]]])
    print(json.dumps(out))
"""


# ---------------------------------------------------------------- E Nebenwege (21.12.2026, Prüfer-Befund 2)
# Stück: (Dateilänge, hörbares Ende, Einstiege, Fenster). Platzhalter-Dateien genügen: die Auswahl liest Namen und Tabellen, keinen Ton.
E_STUECKE = {
    "luxe-a1.wav": (40.0, 40.0, [2.0], [2.0, 20.0]), "luxe-a2.wav": (40.0, 40.0, [3.0], [3.0, 22.0]),
    "suno-a3.wav": (40.0, 40.0, [1.0], [1.0]), "kurz-a4.wav": (16.4, 16.35, [0.25], [0.25, 6.0]),
    "luxe-s1.wav": (40.0, 40.0, [2.0], [2.0]), "luxe-s2.wav": (40.0, 40.0, [2.0], [2.0]), "suno-s3.wav": (16.4, 16.35, [0.25], [0.25]),
    "luxe-ruht1.wav": (40.0, 40.0, [2.0], [2.0]), "luxe-ruht2.wav": (40.0, 40.0, [2.0], [2.0]), "luxe-gesperrt.wav": (40.0, 40.0, [2.0], [2.0]),
    "luxe-epic-herbst.wav": (40.0, 40.0, [2.0], [2.0]),   # steht in EPISCH (Rückfall von Reel-Motor und Bild-Reels) UND unter «ruht»
    "luxe-epic-warm.wav": (40.0, 40.0, [2.0], [2.0]),     # steht in EPISCH, in keinem Test-Pool: der Rückfall darf es nehmen (sonst wäre er leer)
}
E_POOLS = {"allgemein": ["luxe-a1.wav", "luxe-a2.wav", "suno-a3.wav", "kurz-a4.wav"], "schmuck": ["luxe-s1.wav", "luxe-s2.wav", "suno-s3.wav"]}
E_RUHT = {"luxe-ruht1.wav": "Test", "luxe-ruht2.wav": "Test", "luxe-epic-herbst.wav": "Saison (Test)"}


def _baum_nebenwege(te):
    """Zweites Wegwerf-Repo für Teil E: Quellen aus WURZEL, eigene Musik-Tabellen mit Pools, «ruht» und einem gesperrten Stück."""
    for q in QUELLEN:
        ziel = os.path.join(te, q)
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
        shutil.copy2(os.path.join(WURZEL, q), ziel)
    md = os.path.join(te, "automation", "music")
    os.makedirs(os.path.join(te, "social"), exist_ok=True)
    os.makedirs(os.path.join(te, "dropship"), exist_ok=True)
    for n in E_STUECKE:
        open(os.path.join(md, n), "wb").write(b"RIFF")
    json.dump({n: {"dauer": d, "nutzbar": h, "einstiege": e} for n, (d, h, e, _) in E_STUECKE.items()}, open(os.path.join(md, "_einstiege.json"), "w"))
    json.dump({n: f for n, (_, _, _, f) in E_STUECKE.items()}, open(os.path.join(md, "_fenster.json"), "w"))
    json.dump({"pools": E_POOLS, "ruht": E_RUHT}, open(os.path.join(md, "_stimmung.json"), "w"))
    open(os.path.join(md, "_gesperrt.txt"), "w").write("# Test\nluxe-gesperrt.wav\t2026-12-21\tTest\n")
    open(os.path.join(md, "CREDITS.txt"), "w").write("— ORIGINAL (Test)\n" + "".join(f"- {n} (~120 BPM)\n" for n in E_STUECKE))
    open(os.path.join(te, "social", "_musik_verlauf.txt"), "w").close()


PY_NEBENWEG = r"""
import importlib.util, json, os, sys, time
te, a = sys.argv[1], json.loads(sys.argv[2])
def lade(rel, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(te, rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
if a["art"] == "rueckfall":
    sys.path.insert(0, os.path.join(te, "automation"))
    import bild_reel_auswahl as b
    print(json.dumps(b._musik_pool(None)))
    sys.exit(0)
mod = lade("automation/tiktok_video.py", "tv") if a["weg"] == "tiktok" else lade("automation/ads/anzeigen_studio.py", "ads")
vp = os.path.join(te, "social", "_musik_verlauf.txt")
T, aus = 1790000000000, []
iso = lambda ms: time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(ms / 1000))
for i in range(a["n"]):
    jetzt = T + i * 3600e3
    pid = a.get("pid") or ("id%d" % i)
    if a["weg"] == "tiktok":
        m, st = mod.musik_waehlen(pid, titel=a["titel"], dauer=a["bedarf"], jetzt_ms=jetzt)
    else:
        m, st = mod.musik_waehlen(pid, titel=a["titel"], jetzt_ms=jetzt)
    aus.append([m, st])
    if a.get("paar") and m in a["paar"]:   # der Reel-Motor nimmt gleich danach das ANDERE Stück des Paares (Verlauf der Reels)
        anderes = [x for x in a["paar"] if x != m][0]
        open(vp, "a").write("%s\t%s\t2.0\ttest\tmotor%d\n" % (iso(jetzt + 1800e3), anderes, i))
print(json.dumps(aus))
"""

JS_RUECKFALL = r"""
import fs from 'node:fs';
const src = fs.readFileSync('automation/cj_video_reel_engine.mjs', 'utf8');
const a = src.indexOf('const MUSIC = ['), b = src.indexOf("const VERLAUF = 'social/_musik_verlauf.txt';");
const r = new Function('fs', src.slice(a, b) + '\nreturn { MUSIC, STIMMUNG };')(fs);
console.log(JSON.stringify({ rueckfall: r.MUSIC.filter(m => fs.existsSync('automation/music/' + m)), pools: r.STIMMUNG }));
"""


def _nebenweg(te, auftrag, env=None):
    r = subprocess.run([sys.executable, "-c", PY_NEBENWEG, te, json.dumps(auftrag)], capture_output=True, text=True, cwd=te, timeout=180,
                       env=env if env is not None else os.environ)
    if r.returncode != 0:
        raise RuntimeError("nebenweg: " + r.stderr.strip()[-400:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def teil_e(pr):
    """E Nebenwege: tiktok_video.py und anzeigen_studio.py wählen nach derselben Regel wie Reel-Motor und Bild-Reels (Warengruppen-Pool ohne
    «ruht» und ohne gesperrte, Fenster reicht, am längsten nicht benutzt, nie zweimal hintereinander) — AUSGEFÜHRT in einer Kopie."""
    te = tempfile.mkdtemp(prefix="_musik_nebenwege_test_")
    echt = [os.path.join(REPO, "social", "_musik_verlauf.txt"), os.path.join(REPO, "dropship", "_musik_nebenwege.tsv")]
    vorher = [(os.path.getsize(p), os.path.getmtime(p)) if os.path.exists(p) else None for p in echt]
    try:
        _baum_nebenwege(te)
        sperre_ruht = set(E_RUHT) | {"luxe-gesperrt.wav"}
        hoerbar = {n: h for n, (_, h, _, _) in E_STUECKE.items()}
        for weg, bedarf in (("tiktok", 12.0), ("anzeigen", 12.0)):
            for titel, th in (("Ohrring aus Gold", "schmuck"), ("Gartenschere mit Griff", "allgemein")):
                env = dict(os.environ, MUSIK_NEBENWEG_VERLAUF=os.path.join(te, f"nw_{weg}_{th}.tsv"))
                open(os.path.join(te, "social", "_musik_verlauf.txt"), "w").close()
                z = _nebenweg(te, dict(art="ziehen", weg=weg, titel=titel, bedarf=bedarf, n=60), env)
                pool = E_POOLS[th]
                fremd = sorted({m for m, _ in z if m not in pool})
                pr(f"E {weg}/{th}: 60 Ziehungen nur aus dem Warengruppen-Pool — kein «ruht», kein gesperrtes, keins aus anderem Pool"
                   + (f" (gezogen: {fremd})" if fremd else ""), not fremd and all(m for m, _ in z))
                doppelt = sum(1 for a, b in zip(z, z[1:]) if a[0] == b[0])
                pr(f"E {weg}/{th}: nie zweimal hintereinander dasselbe Stück ({doppelt}× gleich)", doppelt == 0)
                nie = [m for m in pool if not any(x == m for x, _ in z)]
                pr(f"E {weg}/{th}: jedes Pool-Stück kommt vor, auch die neuen (suno-/kurz-)" + (f" — nie: {nie}" if nie else ""), not nie)
                kurz = [(m, st) for m, st in z if m and st + bedarf > hoerbar[m] + 1e-9]
                pr(f"E {weg}/{th}: jedes gewählte Fenster lässt {bedarf:.0f} s Musik (hörbares Ende)" + (f" — zu kurz: {kurz[:3]}" if kurz else ""), not kurz)
        # Bedarf 20 s (langes Karussell): Stücke mit 16,4 s fallen heraus; Paar-Fall: der Reel-Motor nimmt nach jedem Karussell das andere
        # Stück des Paares — ohne «nie dasselbe wie beim letzten Mal auf diesem Weg» wäre das eigene letzte Stück wieder das älteste.
        env = dict(os.environ, MUSIK_NEBENWEG_VERLAUF=os.path.join(te, "nw_paar.tsv"))
        open(os.path.join(te, "social", "_musik_verlauf.txt"), "w").close()
        z = _nebenweg(te, dict(art="ziehen", weg="tiktok", titel="Ohrring aus Gold", bedarf=20.0, n=40, paar=["luxe-s1.wav", "luxe-s2.wav"]), env)
        pr("E tiktok Bedarf 20 s: das 16,4-s-Stück kommt nie", all(m in ("luxe-s1.wav", "luxe-s2.wav") for m, _ in z))
        pr(f"E tiktok Paar-Fall (Reel-Motor nimmt dazwischen das andere Stück): nie zweimal hintereinander ({sum(1 for a, b in zip(z, z[1:]) if a[0] == b[0])}× gleich)",
           all(a[0] != b[0] for a, b in zip(z, z[1:])))
        # erste Wahl eines Nebenwegs = das Stück, das auch die Reels am längsten nicht benutzt haben (Verlauf der Reels wird mitgelesen)
        env = dict(os.environ, MUSIK_NEBENWEG_VERLAUF=os.path.join(te, "nw_global.tsv"))
        iso = lambda ms: time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(ms / 1000))
        open(os.path.join(te, "social", "_musik_verlauf.txt"), "w").write(
            f"{iso(1790000000000 - 2 * 3600e3)}\tluxe-s1.wav\t2.0\tschmuck\tcjreel-a\n{iso(1790000000000 - 3600e3)}\tluxe-s2.wav\t2.0\tschmuck\tcjreel-b\n")
        z = _nebenweg(te, dict(art="ziehen", weg="anzeigen", titel="Ohrring aus Gold", bedarf=12.0, n=1), env)
        pr(f"E erste Wahl: die Reels spielten s1 und s2 zuletzt → der Nebenweg nimmt das dritte Stück (gewählt: {z[0][0]})", z[0][0] == "suno-s3.wav")
        # MUSIK=<datei> erzwingt ein Stück — ein gesperrtes nie
        open(os.path.join(te, "social", "_musik_verlauf.txt"), "w").close()
        env = dict(os.environ, MUSIK_NEBENWEG_VERLAUF=os.path.join(te, "nw_wunsch.tsv"), MUSIK="luxe-gesperrt.wav")
        zg = _nebenweg(te, dict(art="ziehen", weg="tiktok", titel="Ohrring aus Gold", bedarf=12.0, n=5), env)
        env["MUSIK"] = "luxe-a1.wav"
        zw = _nebenweg(te, dict(art="ziehen", weg="tiktok", titel="Ohrring aus Gold", bedarf=12.0, n=2), env)
        pr("E tiktok MUSIK=…: ein gesperrtes Stück wird nie genommen, ein erlaubtes schon",
           all(m and m != "luxe-gesperrt.wav" for m, _ in zg) and all(m == "luxe-a1.wav" for m, _ in zw))
        # dieselbe ID noch einmal (Neubau desselben Karussells): dasselbe Stück, keine zweite Zeile
        nw = os.path.join(te, "nw_idem.tsv")
        env = dict(os.environ, MUSIK_NEBENWEG_VERLAUF=nw)
        open(os.path.join(te, "social", "_musik_verlauf.txt"), "w").close()
        z1 = _nebenweg(te, dict(art="ziehen", weg="tiktok", titel="Gartenschere mit Griff", bedarf=12.0, n=3, pid="karussell-x"), env)
        zeilen = sum(1 for z_ in open(nw, encoding="utf-8")) if os.path.exists(nw) else 0
        pr(f"E tiktok: dieselbe ID dreimal → dasselbe Stück, eine Zeile im eigenen Verlauf ({zeilen})", len({m for m, _ in z1}) == 1 and z1[0][0] and zeilen == 1)
        # ohne Umlenkung: der eigene Verlauf liegt im Repo der KOPIE (dropship/_musik_nebenwege.tsv), nie im echten
        env = {k: v for k, v in os.environ.items() if k != "MUSIK_NEBENWEG_VERLAUF"}
        _nebenweg(te, dict(art="ziehen", weg="anzeigen", titel="Gartenschere mit Griff", bedarf=12.0, n=2), env)
        st = os.path.join(te, "dropship", "_musik_nebenwege.tsv")
        pr("E ohne Umlenkung: eigener Verlauf = dropship/_musik_nebenwege.tsv des Repos, mit Weg und ID je Zeile",
           os.path.exists(st) and all(len(z_.rstrip("\n").split("\t")) >= 5 and z_.split("\t")[3] == "anzeigen-studio" for z_ in open(st, encoding="utf-8")))
        # Rückfall-Pools (Warengruppe ohne Pool): Bild-Reels (Python) und Reel-Motor (JS) lassen «ruht» und gesperrte weg
        py = _nebenweg(te, dict(art="rueckfall"))
        pr(f"E Rückfall Bild-Reels (_musik_pool ohne Warengruppe): kein «ruht», kein gesperrtes ({sorted(set(py) & sperre_ruht)})", py and not set(py) & sperre_ruht)
        skript = os.path.join(te, "_rueckfall.mjs")
        open(skript, "w").write(JS_RUECKFALL)
        r = subprocess.run([NODE, skript], capture_output=True, text=True, cwd=te, timeout=60)
        js = json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 else {"rueckfall": ["(node: " + r.stderr.strip()[-80:] + ")"], "pools": {}}
        pr(f"E Rückfall Reel-Motor (MUSIC): kein «ruht», kein gesperrtes ({sorted(set(js['rueckfall']) & sperre_ruht)})",
           r.returncode == 0 and js["rueckfall"] and not set(js["rueckfall"]) & sperre_ruht)
        ohne_pool = {k: v for k, v in js["pools"].items() if k not in E_POOLS}
        treffer = sorted({m for v in ohne_pool.values() for m in v} & sperre_ruht)
        pr(f"E Reel-Motor: Warengruppen ohne Pool ({len(ohne_pool)}) bekommen den Rückfall ohne «ruht» ({treffer})",
           r.returncode == 0 and len(ohne_pool) >= 5 and all(ohne_pool.values()) and not treffer)
    finally:
        shutil.rmtree(te, ignore_errors=True)
    nachher = [(os.path.getsize(p), os.path.getmtime(p)) if os.path.exists(p) else None for p in echt]
    pr("E hermetisch: der echte Musik-Verlauf und der echte Nebenwege-Verlauf sind unverändert", vorher == nachher)


def _js(td, auftrag):
    skript = os.path.join(td, "_ziehen.mjs")
    open(skript, "w").write(JS_ZIEHEN)
    r = subprocess.run([NODE, skript, os.path.join(td, "automation", "lib", "musik_wahl.mjs"), json.dumps(auftrag)], capture_output=True, text=True, cwd=td, timeout=120)
    if r.returncode != 0:
        raise RuntimeError("node: " + r.stderr.strip()[-300:])
    return json.loads(r.stdout)


def _py(td, auftrag):
    r = subprocess.run([sys.executable, "-c", PY_ZIEHEN, os.path.join(td, "automation"), json.dumps(auftrag)], capture_output=True, text=True, cwd=td, timeout=120)
    if r.returncode != 0:
        raise RuntimeError("python: " + r.stderr.strip()[-300:])
    return json.loads(r.stdout)


def _ton(mp4):
    """(Dauer der Tonspur s, RMS der letzten 2 s in dBFS, Dauer des Bildes s)."""
    r = subprocess.run([FF, "-v", "error", "-i", mp4, "-vn", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, dtype=np.float32)
    ende = x[-16000:] if len(x) >= 16000 else x
    rms = 20 * np.log10(float(np.sqrt(np.mean(ende.astype(np.float64) ** 2))) + 1e-12) if len(ende) else -120.0
    e = subprocess.run([FF, "-hide_banner", "-i", mp4, "-map", "0:v:0", "-c", "copy", "-f", "null", "-"], capture_output=True, text=True).stderr
    import re
    zeiten = re.findall(r"time=(\d+):(\d+):([\d.]+)", e)
    bild = (int(zeiten[-1][0]) * 3600 + int(zeiten[-1][1]) * 60 + float(zeiten[-1][2])) if zeiten else 0.0
    return len(x) / 8000.0, rms, bild


def _make_reel(td, skript, out, musik, dur, start, zweipass):
    env = dict(os.environ, DUR=str(dur), MUSIK_START=str(start), SCHLUSSKARTE="0")
    env.pop("STIMME", None)
    env.pop("FPS", None)
    if zweipass:
        env["LAUTHEIT_2PASS"] = "1"
    else:
        env.pop("LAUTHEIT_2PASS", None)
    if os.path.exists(out):
        os.unlink(out)
    r = subprocess.run(["bash", skript, os.path.join(td, "quelle.mp4"), out, "Testtitel", "Zeile zwei", "CHF 19.90", "Testhook", musik],
                       capture_output=True, text=True, env=env, timeout=600)
    return r.returncode, r.stderr.strip()[-300:]


def pruefen(mit_render=True):
    import re
    ok, rot = 0, []

    def pr(name, bedingung):
        nonlocal ok
        ok += bool(bedingung)
        if not bedingung:
            rot.append(name)
        print(f"  {'OK ' if bedingung else 'ROT'}  {name}")

    td = tempfile.mkdtemp(prefix="_musik_reicht_test_")
    try:
        md = _baum(td)
        vl = os.path.join(td, "verlauf_js.txt")
        pool = ["kurz.wav", "lang1.wav", "lang2.wav"]
        print(f"MUSIK-REICHT-TEST (Kopien aus {WURZEL} in {td})")
        # ---------------------------------------------------------------- A Auswahl
        z20 = _js(td, dict(art="ziehen", n=300, pool=pool, bedarf=20, verlauf=vl, dir="automation/music/"))
        pr("A JS: Reel 20 s + Stück 16,4 s — in 300 Ziehungen nie gewählt", sum(1 for m, _ in z20 if m == "kurz.wav") == 0 and all(m for m, _ in z20))
        z12 = _js(td, dict(art="ziehen", n=300, pool=pool, bedarf=12, verlauf=vl, dir="automation/music/"))
        k12 = [st for m, st in z12 if m == "kurz.wav"]
        pr(f"A JS: Reel 12 s — das kurze Stück kommt ({len(k12)}×), nur mit Start 0 (Fenster 8 s fällt weg)", len(k12) >= 50 and all(st == 0 for st in k12))
        z0 = _js(td, dict(art="ziehen", n=300, pool=pool, bedarf=0, verlauf=vl, dir="automation/music/"))
        pr("A JS Gegenprobe: ohne Bedarf (altes Verhalten) wird das Fenster 8 s gewählt — der Filter ist es, der es verhindert", any(m == "kurz.wav" and st == 8 for m, st in z0))
        pr("A JS: nie zweimal hintereinander dasselbe Stück (300 Ziehungen, Reel 12 s)", all(a[0] != b[0] for a, b in zip(z12, z12[1:])))
        ze = _js(td, dict(art="ziehen", n=300, pool=["schwanz.wav", "lang1.wav", "lang2.wav"], bedarf=12, verlauf=vl, dir="automation/music/"))
        pr("A JS: Stille am Dateiende zählt nicht (30-s-Datei, hörbar bis 14 s: Fenster 4 s fällt weg, Fenster 1 s bleibt)",
           {st for m, st in ze if m == "schwanz.wav"} == {1})
        p20 = _py(td, dict(art="ziehen", n=300, thema="test", bedarf=20))
        pr("A Python: Reel 20 s + Stück 16,4 s — in 300 Ziehungen nie gewählt", sum(1 for m, _ in p20 if m == "kurz.wav") == 0 and all(m for m, _ in p20))
        p11 = _py(td, dict(art="ziehen", n=300, thema="test", bedarf=None))
        k11 = [st for m, st in p11 if m == "kurz.wav"]
        pr(f"A Python: Standard-Bedarf der Bild-Reels (11 s) — das kurze Stück kommt ({len(k11)}×), nur mit Start 0", len(k11) >= 50 and all(st == 0 for st in k11))
        pr("A Python: nie zweimal hintereinander dasselbe Stück", all(a[0] != b[0] for a, b in zip(p11, p11[1:])))
        pe = _py(td, dict(art="ziehen", n=300, thema="ende", bedarf=12))
        pr("A Python: Stille am Dateiende zählt nicht (Fenster 4 s fällt weg, Fenster 1 s bleibt)", {st for m, st in pe if m == "schwanz.wav"} == {1})
        rng = random.Random(2112)
        faelle = []
        for _ in range(200):
            namen = [f"s{k}.wav" for k in range(rng.randint(0, 6))]
            faelle.append(dict(pool=namen, bedarf=rng.choice([0, 8, 11, 12, 20, 12.5]),
                               fenster={m: sorted(round(rng.uniform(0, 60), 2) for _ in range(rng.randint(0, 4))) for m in namen if rng.random() < 0.8},
                               dauern={m: round(rng.uniform(5, 70), 1) for m in namen if rng.random() < 0.9}))
        fj, fp = _js(td, dict(art="filter", faelle=faelle)), _py(td, dict(art="filter", faelle=faelle))
        pr("A Parität: reichtFilter (JS) = reicht_filter (Python) in 200 Zufallsfällen", fj == fp and len(fj) == 200)
        pr("A Parität: die Zufallsfälle enthalten beides — Stücke, die bleiben, und Stücke, die herausfallen",
           any(len(a[0]) < len(f["pool"]) for a, f in zip(fj, faelle)) and any(a[0] for a in fj))
        # ---------------------------------------------------------------- B Senke
        if mit_render:
            subprocess.run([FF, "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=540x960:rate=25", "-t", "3", "-pix_fmt", "yuv420p",
                            "-c:v", "libx264", "-preset", "ultrafast", os.path.join(td, "quelle.mp4")], check=True)
            mr = os.path.join(td, "automation", "reel", "make_reel.sh")
            rc, err = _make_reel(td, mr, os.path.join(td, "r20.mp4"), os.path.join(md, "kurz.wav"), 20, 0, True)
            pr(f"B make_reel: Reel 20 s + Stück 16,4 s → Exit 6, keine Datei («{err[-70:]}»)", rc == 6 and not os.path.exists(os.path.join(td, "r20.mp4")))
            rc, err = _make_reel(td, mr, os.path.join(td, "rs.mp4"), os.path.join(md, "ton6.wav"), 8, 0, True)
            pr("B make_reel: 16-s-Datei mit nur 6 s Ton, Reel 8 s → Exit 6 (Stille am Ende zählt nicht als Musik)", rc == 6 and not os.path.exists(os.path.join(td, "rs.mp4")))
            for zweipass in (True, False):
                out = os.path.join(td, f"r8_{int(zweipass)}.mp4")
                rc, err = _make_reel(td, mr, out, os.path.join(md, "kurz10.wav"), 8, 5, zweipass)
                d, rms, bild = _ton(out) if rc == 0 and os.path.exists(out) else (0, -120, 0)
                pr(f"B make_reel ({'zweistufig' if zweipass else 'einstufig'}): Start 5 s im 10-s-Stück, Reel 8 s → Start korrigiert, Bild {bild:.1f} s, "
                   f"Ton {d:.1f} s, letzte 2 s {rms:.0f} dBFS (nicht still)", rc == 0 and bild >= 7.7 and d >= 7.7 and rms > -45)
            # Gegenprobe: dieselbe Datei OHNE die neue Zeile — der stille Schluss entsteht und wird gemessen
            alt = os.path.join(td, "automation", "reel", "make_reel_alt.sh")
            text = open(mr, encoding="utf-8").read()
            zeilen = [z for z in text.split("\n") if 'musik_reicht.py" "$MUSIC"' not in z]
            open(alt, "w", encoding="utf-8").write("\n".join(zeilen))
            pr("B Gegenprobe vorbereitet: genau eine Zeile entfernt", len(zeilen) == len(text.split("\n")) - 1)
            out = os.path.join(td, "alt.mp4")
            rc, err = _make_reel(td, alt, out, os.path.join(md, "kurz10.wav"), 8, 5, True)
            d, rms, bild = _ton(out) if rc == 0 and os.path.exists(out) else (0, 0, 0)
            pr(f"B Gegenprobe: ohne die neue Zeile entsteht der stille Schluss (letzte 2 s {rms:.0f} dBFS) — das Messgerät schlägt aus", rc == 0 and rms < -60)
            # musik_tauschen.py (Ton eines fertigen Reels ersetzen): alter Eintrag ohne «nutzbar», Einstieg 10 s in einer 30-s-Datei mit nur 14 s Ton —
            # nach Dateilänge passt das 12-s-Reel (10 + 12 ≤ 29,5), hörbar wären ab 10 s nur 4 s → muss auf Start 0 ausweichen
            r12, out = os.path.join(td, "r12.mp4"), os.path.join(td, "getauscht.mp4")
            subprocess.run([FF, "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=360x640:rate=25", "-t", "12", "-pix_fmt", "yuv420p",
                            "-c:v", "libx264", "-preset", "ultrafast", r12], check=True)
            r = subprocess.run([sys.executable, os.path.join(td, "automation", "reel", "musik_tauschen.py"), r12, "schwanz10.wav", out],
                               capture_output=True, text=True, timeout=300)
            d, rms, bild = _ton(out) if r.returncode == 0 and os.path.exists(out) else (0, -120, 0)
            pr(f"B musik_tauschen: Einstieg im stillen Schwanz → Start 0, letzte 2 s {rms:.0f} dBFS (nicht still), Bild {bild:.1f} s («{(r.stdout + r.stderr).strip()[-60:]}»)",
               r.returncode == 0 and rms > -45 and bild >= 11.7 and "ab 0.00 s" in r.stdout)
            r = subprocess.run([sys.executable, os.path.join(td, "automation", "reel", "musik_tauschen.py"), r12, "kurz10.wav", os.path.join(td, "zukurz.mp4")],
                               capture_output=True, text=True, timeout=300)
            pr("B musik_tauschen: Stück (10 s) kürzer als das Reel (12 s) → Abbruch, keine Datei", r.returncode != 0 and not os.path.exists(os.path.join(td, "zukurz.mp4")))
        # ---------------------------------------------------------------- C Verdrahtung (an den Quellen aus WURZEL)
        def q(rel):
            return open(os.path.join(WURZEL, rel), encoding="utf-8").read()
        eng = q("automation/cj_video_reel_engine.mjs")
        m = re.search(r"function musikWahl\(th, pid, title = ''\) \{[\s\S]*?\n\}", eng)
        bedarf_js = re.search(r"const REEL_BEDARF_S = (\d+(?:\.\d+)?);", eng)
        pr("C Reel-Motor: musikWahl() gibt jeder Wahl den Bedarf mit (kein musikWahlV3 ohne bedarf), Bedarf ≥ 12 s (Ziel von schnitt.py)",
           bool(m) and bool(bedarf_js) and float(bedarf_js[1]) >= 12 and len(re.findall(r"musikWahlV3\(", m[0])) >= 1
           and all("bedarf: REEL_BEDARF_S" in z for z in m[0].split("\n") if "musikWahlV3(" in z))
        bra = q("automation/bild_reel_auswahl.py")
        mw = re.search(r"def musik_waehle\(handle, th=None, bedarf=BILD_REEL_BEDARF_S\):[\s\S]*?\n\n", bra)
        bb = re.search(r"BILD_REEL_BEDARF_S = ([\d.]+)", bra)
        br = q("automation/reel/bild_reel.py")
        dm = re.search(r"def dauer_fuer\(n, wunsch=(\d+)\)", br)
        pr("C Bild-Reels: musik_waehle() filtert mit reicht_filter, Bedarf ≥ längstes Bild-Reel (dauer_fuer)",
           bool(mw) and "reicht_filter(_musik_pool(th), _fenster_lesen(), _dauern_lesen(), bedarf)" in mw[0] and bool(bb) and bool(dm) and float(bb[1]) >= float(dm[1]))
        rn = q("automation/reel/reel_neu_rendern.py")
        mp = re.search(r"def musik_pruefen\([\s\S]*?\n\n\n", rn)
        pr("C Neu-Rendern: musik_pruefen() filtert mit bra.reicht_filter vor bra.waehle",
           bool(mp) and "bra.reicht_filter(pool, bra._fenster_lesen(), bra._dauern_lesen(), bra.BILD_REEL_BEDARF_S)" in mp[0]
           and mp[0].index("bra.reicht_filter(") < mp[0].index("bra.waehle("))
        mk = q("automation/reel/make_reel.sh")
        pr("C make_reel.sh: MUSIK_START läuft durch musik_reicht.py, Fehlschlag = exit 6, vor dem ersten ffmpeg-Aufruf",
           'MUSIK_START="$(python3 "$HERE/musik_reicht.py" "$MUSIC" "$MUSIK_START" "$DUR")" ||' in mk and "exit 6; }" in mk
           and mk.index('musik_reicht.py" "$MUSIC"') < mk.index("ffmpeg -y"))
        for rel, muster in (("automation/reel/fotos_reel.py", "ein = start_der_reicht(musik, ein, dauer)[0]"),
                            ("automation/reel/anzeige_bauen.py", "ein = start_der_reicht(musik, ein, dauer)[0]"),
                            ("automation/reel/promo_montage.py", "start = start_der_reicht(datei, start, DAUER, einstiege=starts)[0]")):
            t = q(rel)
            pr(f"C {os.path.basename(rel)}: Start läuft durch start_der_reicht, MusikZuKurz beendet das Skript",
               muster in t and re.search(r"except MusikZuKurz as e:\n\s+sys\.exit\(", t) is not None and "from musik_reicht import start_der_reicht, MusikZuKurz" in t)
        ads = q("automation/ads/anzeigen_studio.py")
        pr("C Anzeigen-Studio: musik_waehlen() wählt über musik_nebenweg mit Bedarf ≥ 12 s, video_bauen gibt den Titel mit und bricht ohne Musik ab",
           'bra.musik_nebenweg("anzeigen-studio", saat, titel=titel, bedarf=ADS_VIDEO_BEDARF_S, **kw)' in ads
           and re.search(r"ADS_VIDEO_BEDARF_S = (1[2-9]|[2-9]\d)", ads) is not None
           and 'musik_waehlen(f["handle"], titel=f.get("titel")' in ads and re.search(r"if not musik:\n\s+return \{\"fehler\"", ads) is not None)
        tv = q("automation/tiktok_video.py")
        pr("C tiktok_video.py: wählt über musik_nebenweg mit der gemessenen Videolänge als Bedarf und legt die Musik ab dem gewählten Fenster an",
           'bra.musik_nebenweg("tiktok-video", slug, titel=titel, bedarf=dauer, **kw)' in tv
           and "musik_waehlen(slug, titel=titel or slug.replace(\"-\", \" \"), dauer=dauer)" in tv
           and '"-ss", f"{start:.2f}", "-i", stueck,' in tv)
        pm = q("automation/reel/promo_montage.py")
        pr("C promo_montage.py: ein gesperrtes Stück beendet den Lauf", re.search(r"if var\[\"musik\"\] in sperre:\n\s+sys\.exit\(", pm) is not None)
        mt = q("automation/reel/musik_tauschen.py")
        pr("C musik_tauschen.py: Start läuft durch start_der_reicht (hörbares Ende), MusikZuKurz beendet das Skript",
           "start = start_der_reicht(pfad, (ein or [0.0])[0], d, einstiege=ein)[0]" in mt and "from musik_reicht import start_der_reicht, MusikZuKurz" in mt
           and re.search(r"except MusikZuKurz as e:\n\s+sys\.exit\(", mt) is not None)
        # einstiege.py (Handlauf, misst alle Stücke neu): schreibt «nutzbar» und legt keinen Einstieg in den stillen Schwanz — ausgeführt auf einer Kopie
        ep = os.path.join(td, "einstiege_probe")
        os.makedirs(ep)
        shutil.copy2(os.path.join(td, "automation", "music", "einstiege.py"), ep)
        _wav(os.path.join(ep, "schwanz.wav"), 14.0, 16.0)
        _wav(os.path.join(ep, "lang.wav"), 40.0)
        _wav(os.path.join(ep, "kurz9.wav"), 9.0)
        r = subprocess.run([sys.executable, os.path.join(ep, "einstiege.py")], capture_output=True, text=True, timeout=300, env=dict(os.environ, REEL="11"))
        try:
            ej = json.load(open(os.path.join(ep, "_einstiege.json")))
        except (OSError, ValueError):
            ej = {}
        s_ = ej.get("schwanz.wav") or {}
        pr(f"C einstiege.py: «nutzbar» = hörbares Ende (schwanz: {s_.get('nutzbar')} von {s_.get('dauer')} s), Einstiege {s_.get('einstiege')} lassen je ≥ 11 s Ton",
           r.returncode == 0 and abs((s_.get("nutzbar") or 0) - 14.0) <= 0.1 and bool(s_.get("einstiege"))
           and all(e + 11 <= s_["nutzbar"] + 0.05 for e in s_["einstiege"]) and abs((ej.get("lang.wav") or {}).get("nutzbar", 0) - 40.0) <= 0.1
           and (ej.get("kurz9.wav") or {}).get("einstiege") == [0.0])
        # ---------------------------------------------------------------- D echte Tabellen
        emd = os.path.join(REPO, "automation", "music")
        st = json.load(open(os.path.join(emd, "_stimmung.json"), encoding="utf-8"))
        fe = json.load(open(os.path.join(emd, "_fenster.json"), encoding="utf-8"))
        ei = json.load(open(os.path.join(emd, "_einstiege.json"), encoding="utf-8"))
        sperre = {z.split("\t")[0].strip() for z in open(os.path.join(emd, "_gesperrt.txt"), encoding="utf-8") if z.strip() and not z.startswith("#")}
        dauern = {k: (v.get("nutzbar") if v.get("nutzbar") is not None else v.get("dauer")) or 0 for k, v in ei.items()}
        knapp = []
        for th, stuecke in st["pools"].items():
            for bedarf in (11, 12):
                bleibt = [s for s in stuecke if s not in sperre and any(dauern.get(s, 0) - w >= bedarf - 1e-9 for w in (fe.get(s) or [0]))]
                if len(bleibt) < 3:
                    knapp.append(f"{th}@{bedarf}s:{len(bleibt)}")
        pr(f"D echte Tabellen: in jedem der {len(st['pools'])} Pools bleiben bei 11 s und 12 s Bedarf ≥ 3 Stücke wählbar" + (f" — knapp: {knapp}" if knapp else ""), not knapp)
        ohne = sorted(s for v in st["pools"].values() for s in v if s not in ei)
        pr("D echte Tabellen: jedes Pool-Stück hat eine Länge in _einstiege.json (sonst fiele es still aus der Rotation)" + (f" — fehlt: {ohne}" if ohne else ""), not ohne)
        # ---------------------------------------------------------------- E Nebenwege (tiktok_video.py, anzeigen_studio.py, Rückfall-Pools)
        teil_e(pr)
    finally:
        shutil.rmtree(td, ignore_errors=True)
    if rot:
        print(f"MUSIK-REICHT-TEST: ROT — {len(rot)} von {ok + len(rot)} Prüfungen: " + " · ".join(rot)[:700])
        return 1
    print(f"MUSIK-REICHT-TEST: {ok} von {ok} Prüfungen grün" + ("" if mit_render else " (ohne Render-Teil B)"))
    return 0


# (Name, Datei, alt, neu, braucht den Render-Teil) — alt kommt in der Datei genau einmal vor
MUTANTEN = [
    ("JS-Filter lässt jedes Fenster durch", "automation/lib/musik_wahl.mjs", "filter(w => d > 0 && d - w >= bedarf - 1e-9)", "filter(w => true)", False),
    ("JS musikWahlV3 ignoriert den Bedarf", "automation/lib/musik_wahl.mjs", "const r = reichtFilter(pool, fensterLesen(dir), dauernLesen(dir), bedarf);", "const r = reichtFilter(pool, fensterLesen(dir), dauernLesen(dir), 0);", False),
    ("JS nimmt die Dateilänge statt des hörbaren Endes", "automation/lib/musik_wahl.mjs", "(v.nutzbar ?? v.dauer)", "(v.dauer)", False),
    ("JS: unbekannte Länge bleibt im Pool", "automation/lib/musik_wahl.mjs", "const d = dauern[m] || 0;", "const d = dauern[m] || 1e9;", False),
    ("Python-Filter lässt jedes Fenster durch", "automation/bild_reel_auswahl.py", "if d > 0 and d - w >= bedarf - 1e-9]", "if True]", False),
    ("Python musik_waehle ignoriert den Bedarf", "automation/bild_reel_auswahl.py", "reicht_filter(_musik_pool(th), _fenster_lesen(), _dauern_lesen(), bedarf)", "reicht_filter(_musik_pool(th), _fenster_lesen(), _dauern_lesen(), 0)", False),
    ("Python nimmt die Dateilänge statt des hörbaren Endes", "automation/bild_reel_auswahl.py", '((v or {}).get("nutzbar") if (v or {}).get("nutzbar") is not None else (v or {}).get("dauer"))', '((v or {}).get("dauer"))', False),
    ("Bedarf der Bild-Reels zu klein (5 s)", "automation/bild_reel_auswahl.py", "BILD_REEL_BEDARF_S = 11.0", "BILD_REEL_BEDARF_S = 5.0", False),
    ("Reel-Motor ruft die Wahl ohne Bedarf", "automation/cj_video_reel_engine.mjs", "let mw = musikWahlV3(pool.length ? pool : MUSIC, pid, { verlaufPfad: VERLAUF, bedarf: REEL_BEDARF_S });", "let mw = musikWahlV3(pool.length ? pool : MUSIC, pid, { verlaufPfad: VERLAUF });", False),
    ("Reel-Motor: Bedarf 6 s", "automation/cj_video_reel_engine.mjs", "const REEL_BEDARF_S = 12;", "const REEL_BEDARF_S = 6;", False),
    ("Neu-Rendern ohne Filter", "automation/reel/reel_neu_rendern.py", "pool, fenster = bra.reicht_filter(pool, bra._fenster_lesen(), bra._dauern_lesen(), bra.BILD_REEL_BEDARF_S)", "fenster = bra._fenster_lesen()", False),
    ("make_reel.sh ohne die Längenprüfung", "automation/reel/make_reel.sh", 'MUSIK_START="$(python3 "$HERE/musik_reicht.py" "$MUSIC" "$MUSIK_START" "$DUR")" ||', 'true ||', True),
    ("make_reel.sh: Fehlschlag der Prüfung bricht nicht ab", "automation/reel/make_reel.sh", "- Abbruch statt stillem Schluss\" >&2; exit 6; }", "- Abbruch statt stillem Schluss\" >&2; MUSIK_START=0; }", True),
    ("musik_reicht: jeder Start «passt»", "automation/reel/musik_reicht.py", "    if start + reel_s <= ende + TOLERANZ:\n        return start, ende, \"passt\"", "    if True:\n        return start, ende, \"passt\"", True),
    ("musik_reicht: Start 0 auch für ein zu kurzes Stück", "automation/reel/musik_reicht.py", "    if reel_s <= ende + TOLERANZ:\n        return 0.0, ende, \"Start 0\"", "    if True:\n        return 0.0, ende, \"Start 0\"", True),
    ("musik_reicht: Stille am Ende zählt als Musik", "automation/reel/musik_reicht.py", "laut = np.flatnonzero(20 * np.log10(rms + 1e-12) > GRENZE_DB)", "laut = np.flatnonzero(rms > -1)", True),
    ("Foto-Reel ohne Längenprüfung", "automation/reel/fotos_reel.py", "        ein = start_der_reicht(musik, ein, dauer)[0]", "        pass", False),
    ("Anzeige ohne Längenprüfung", "automation/reel/anzeige_bauen.py", "        ein = start_der_reicht(musik, ein, dauer)[0]", "        pass", False),
    ("Montage ohne Längenprüfung", "automation/reel/promo_montage.py", "        start = start_der_reicht(datei, start, DAUER, einstiege=starts)[0]", "        pass", False),
    ("Montage rendert gesperrte Stücke", "automation/reel/promo_montage.py", '    if var["musik"] in sperre:', "    if False:", False),
    ("Anzeigen-Studio ohne Längenprüfung", "automation/ads/anzeigen_studio.py", "bedarf=ADS_VIDEO_BEDARF_S, **kw)", "bedarf=0, **kw)", False),
    ("Anzeigen-Studio: ohne Musik kein Abbruch", "automation/ads/anzeigen_studio.py", "    if not musik:\n        return {\"fehler\"", "    if False:\n        return {\"fehler\"", False),
    ("tiktok_video.py: MUSIK= erzwingt auch gesperrte", "automation/tiktok_video.py", "if wunsch and wunsch not in gesperrt and os.path.exists(", "if wunsch and os.path.exists(", False),
    ("tiktok_video.py ohne Längenprüfung", "automation/tiktok_video.py", "titel=titel, bedarf=dauer, **kw)", "titel=titel, bedarf=0, **kw)", False),
    ("tiktok_video.py: Musik ab 0 s statt ab dem Fenster", "automation/tiktok_video.py", '"-ss", f"{start:.2f}", "-i", stueck,', '"-i", stueck,', False),
    ("Nebenweg: dasselbe Stück wie beim letzten Mal erlaubt", "automation/bild_reel_auswahl.py", "kand = [m for m in pool if m != letztes] or pool", "kand = list(pool)", False),
    ("Nebenweg: dieselbe ID bekommt ein neues Stück", "automation/bild_reel_auswahl.py",
     "            if m in pool and any(abs(st - x) < 1e-6 for x in (fenster.get(m) or [0.0])):\n                return m, st",
     "            if False:\n                return m, st", False),
    ("Nebenweg ignoriert den Verlauf der Reels", "automation/bild_reel_auswahl.py", "verlauf = sorted(_verlauf_zeit() + [(t, m, st) for t, m, st, _, _ in eigen])",
     "verlauf = sorted([(t, m, st) for t, m, st, _, _ in eigen])", False),
    ("Nebenweg ohne Längenfilter", "automation/bild_reel_auswahl.py", "titel or \"\")), _fenster_lesen(), _dauern_lesen(), bedarf)", "titel or \"\")), _fenster_lesen(), _dauern_lesen(), 0)", False),
    ("Nebenweg ohne Warengruppe (Rückfall-Pool)", "automation/bild_reel_auswahl.py", "pool, fenster = reicht_filter(_musik_pool(musik_thema(thema(titel or \"\"), titel or \"\"))",
     "pool, fenster = reicht_filter(_musik_pool(None)", False),
    ("Nebenweg schreibt keinen eigenen Verlauf", "automation/bild_reel_auswahl.py", "    if m and schreiben:", "    if False:", False),
    ("Nebenweg: Standardpfad nicht dropship/_musik_nebenwege.tsv", "automation/bild_reel_auswahl.py",
     'NEBENWEG_VERLAUF = os.path.join(REPO, "dropship", "_musik_nebenwege.tsv")', 'NEBENWEG_VERLAUF = os.path.join(REPO, "dropship", "_musik_nebenwege_x.tsv")', False),
    ("Bild-Reels-Rückfall nimmt «ruht»-Stücke", "automation/bild_reel_auswahl.py", "        pool = [x for x in pool if x not in ruht]\n", "", False),
    ("Reel-Motor-Rückfall (MUSIC) nimmt «ruht»-Stücke", "automation/cj_video_reel_engine.mjs", "MUSIC.splice(0, MUSIC.length, ...EPISCH.filter(m => !RUHT.has(m)));",
     "MUSIC.splice(0, MUSIC.length, ...EPISCH);", False),
    ("Reel-Motor: Warengruppe ohne Pool nimmt «ruht»-Stücke", "automation/cj_video_reel_engine.mjs", "STIMMUNG[k] = pool.length ? pool : EPISCH.filter(m => !RUHT.has(m));",
     "STIMMUNG[k] = pool.length ? pool : [...EPISCH];", False),
    ("musik_tauschen: Dateilänge statt hörbarem Ende (alte Regel)", "automation/reel/musik_tauschen.py",
     "        start = start_der_reicht(pfad, (ein or [0.0])[0], d, einstiege=ein)[0]", "        start = next((e for e in ein if e + d <= lang - 0.5), 0.0)", True),
    ("einstiege.py: Fenster laufen in den stillen Schwanz", "automation/music/einstiege.py", "        wert = (kum / fenster + kopf / 6)[:letzter + 1]", "        wert = (kum / fenster + kopf / 6)", False),
    ("einstiege.py schreibt kein «nutzbar»", "automation/music/einstiege.py", ', "nutzbar": nutzbar}', "}", False),
    ("einstiege.py: hörbares Ende = Dateiende", "automation/music/einstiege.py", "    nutzbar = hoerbar_bis(x)", "    nutzbar = round(dauer, 2)", False),
]


def mutation():
    from concurrent.futures import ThreadPoolExecutor
    td = tempfile.mkdtemp(prefix="_musik_reicht_mut_")

    def lauf(i, name, rel, alt, neu, render):
        w = os.path.join(td, f"m{i}")
        for q in QUELLEN:
            ziel = os.path.join(w, q)
            os.makedirs(os.path.dirname(ziel), exist_ok=True)
            shutil.copy2(os.path.join(REPO, q), ziel)
        if rel:
            p = os.path.join(w, rel)
            text = open(p, encoding="utf-8").read()
            if text.count(alt) != 1:
                return name, None, f"Stelle kommt {text.count(alt)}× vor (erwartet 1)"
            open(p, "w", encoding="utf-8").write(text.replace(alt, neu))
        r = subprocess.run([sys.executable, os.path.abspath(__file__)] + ([] if render else ["--ohne-render"]), capture_output=True, text=True,
                           env=dict(os.environ, MUSIK_REICHT_WURZEL=w), timeout=1200)
        return name, r.returncode, (r.stdout.strip().splitlines() or [""])[-1][:260]
    try:
        name, rc, zeile = lauf("ohne", "unverändert", None, None, None, True)
        print(f"Kopie der Quellen an anderem Pfad, unverändert: {'GRÜN' if rc == 0 else 'ROT'} — {zeile}")
        if rc != 0:
            print("MUSIK-REICHT-MUTATION: ROT — schon die unveränderte Kopie besteht nicht")
            return 1
        with ThreadPoolExecutor(max_workers=4) as ex:
            erg = list(ex.map(lambda t: lauf(t[0], *t[1]), enumerate(MUTANTEN)))
        schlecht = []
        for name, rc, zeile in erg:
            gut = rc not in (0, None)
            print(f"  {'ROT (gut)      ' if gut else 'GRÜN (schlecht)' if rc == 0 else 'UNGÜLTIG       '} {name} — {zeile[:170]}")
            if not gut:
                schlecht.append(name)
        if schlecht:
            print(f"MUSIK-REICHT-MUTATION: ROT — nicht erkannt/ungültig: {schlecht}")
            return 1
        print(f"MUSIK-REICHT-MUTATION: {len(erg)} von {len(MUTANTEN)} Mutanten rot (jede Schutzbedingung wird vom Test gebraucht)")
        return 0
    finally:
        shutil.rmtree(td, ignore_errors=True)


if __name__ == "__main__":
    if "--mutation" in sys.argv:
        sys.exit(mutation())
    sys.exit(pruefen(mit_render="--ohne-render" not in sys.argv))
