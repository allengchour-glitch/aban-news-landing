#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""musik_inventar.py — Wächter über die Reel-Musik (21.12.2026): ist jedes Stück belegt, und ist kein gesperrtes wählbar?

  python3 tools/musik_inventar.py                 eine Zeile «MUSIK: n Stücke (davon s Suno, m Mixkit, e eigene, …), g gesperrt, alles belegt» (Exit 0)
                                                  oder «⚠️ MUSIK: …» mit den Befunden (Exit 1). Liest nur.
  python3 tools/musik_inventar.py --rotation [N]  Trockenlauf der Auswahlfunktionen (Reel-Motor in JS, Bild-Reels in Python), N Ziehungen
                                                  je Warengruppe (Standard 300) gegen eine KOPIE des Verlaufs: jedes Pool-Stück kommt vor,
                                                  gesperrte nie, nie zweimal hintereinander dasselbe. Exit 1 bei Verstoss.
  python3 tools/musik_inventar.py --selbsttest    Kopie an anderem Pfad, je Regel ein Köder
  python3 tools/musik_inventar.py --mutation      je Regel eine Kopie des Werkzeugs ohne sie — der Selbsttest MUSS rot werden

REGELN (jede Audiodatei direkt in automation/music/, ohne die Unterordner _probe und produce):
  R1 CREDITS  eine Zeile «- <datei>» in CREDITS.txt, in einem Abschnitt, der Quelle/Lizenz nennt (ORIGINAL = Eigenproduktion,
              LIZENZIERT, «Lizenz», «royalty-free», Creative Commons) — oder die Zeile nennt sie selbst («Quelle: …; Lizenz: …»)
  R2 Stimmung ein Eintrag in _stimmung.json: in einem Pool, als Winterstück, unter «ruht» (mit Grund) — oder das Stück ist gesperrt
  R3 Sperre   ein Stück aus _gesperrt.txt steht in keinem Pool und ist nicht das Winterstück; die Auswahlfunktionen (Reel-Motor,
              Bild-Reels) liefern es in keiner Warengruppe (ausgeführt, nicht nur gelesen); JS- und Python-Pool sind je Warengruppe gleich
  R4 Rotation jedes Pool-Stück gibt es als Datei, es hat eine CREDITS-Zeile mit Tempo (sonst weist schnitt.py es ab), eine Länge in
              _einstiege.json und mindestens ein Fenster, ab dem es noch 12 s reicht (sonst fällt es still aus der Auswahl); jeder Pool ≥ 3 Stücke
  R5 Ordnung  «ruht» nennt nur vorhandene Dateien mit Grund und kein Stück, das zugleich in einem Pool steht; keine liegengebliebene «.neu»-Datei

Umlenkung für Tests: LUXE_MUSIK_DIR=<ordner>, LUXE_REPO=<repo>. Stücke aufnehmen: tools/musik_aufnehmen.py.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("LUXE_REPO") or os.path.dirname(HIER)
NODE = "/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else (shutil.which("node") or "node")
AUDIO = (".wav", ".mp3", ".m4a", ".flac")
REEL_S = 12.0
POOL_MIN = 3
WARN = "\u26a0\ufe0f"
BPM_RUECKFALL = {"luxe-cinematic-house.wav", "luxe-liquid-dnb-electronic.wav"}   # automation/reel/schnitt.py BPM_RUECKFALL


def musik_dir():
    return os.environ.get("LUXE_MUSIK_DIR") or os.path.join(REPO, "automation", "music")


def umgelenkt():
    return bool(os.environ.get("LUXE_MUSIK_DIR"))


def _lies(name):
    with open(os.path.join(musik_dir(), name), encoding="utf-8") as f:
        return f.read()


def audiodateien():
    d = musik_dir()
    return sorted(n for n in os.listdir(d) if n.lower().endswith(AUDIO) and os.path.isfile(os.path.join(d, n)))


def gesperrt():
    return [z.split("\t")[0].strip() for z in _lies("_gesperrt.txt").splitlines() if z.strip() and not z.startswith("#")]


def credits_lesen():
    """→ {datei: (art, belegt, block)}. art = suno | mixkit | eigen | ki | ccby | unklar (nach dem Abschnitt, in dem die Zeile steht)."""
    txt = _lies("CREDITS.txt")
    out, kopf, vorspann = {}, None, []
    zeilen = txt.split("\n")
    for i, z in enumerate(zeilen):
        if z.startswith("—"):
            kopf = z
            continue
        if kopf is None:
            vorspann.append(z)
        m = re.match(r"\s*-\s+([\w.-]+\.(?:wav|mp3|m4a|flac))(?![\w.-])", z)
        if not m:
            continue
        block = z
        j = i + 1
        while j < len(zeilen) and zeilen[j].startswith(" ") and not re.match(r"\s*-\s", zeilen[j]):   # eingerückte Fortsetzungszeilen
            block += "\n" + zeilen[j]
            j += 1
        rahmen = kopf if kopf is not None else "\n".join(vorspann)
        if kopf is None:
            art = "ccby" if re.search(r"Creative Commons|CC BY", rahmen) else "unklar"
        elif "SUNO" in kopf.upper():
            art = "suno"
        elif "MIXKIT" in kopf.upper():
            art = "mixkit"
        elif "LIZENZIERT" in kopf:
            art = "ki"
        elif "ORIGINAL" in kopf:
            art = "eigen"
        else:
            art = "unklar"
        belegt = bool(re.search(r"ORIGINAL|LIZENZIERT|Lizenz|lizenz|royalty-free|Creative Commons", rahmen)) or ("Quelle:" in z and "Lizenz:" in z)
        if m[1] not in out:
            out[m[1]] = (art, belegt, block)
        else:
            # 21.12.2026 (Prüfer-Befund 6): dieselbe Datei in zwei Abschnitten — nach dem Merge mit main stehen die Mixkit-Stücke zweimal da
            # (main: «— MIXKIT» ohne Tempo und ohne «Lizenz» im Kopf, dieser Zweig: mit beidem). Zusammenlegen statt «erste Zeile gewinnt»,
            # sonst meldet R1/R4 «ohne Quelle/Lizenz» und «kein Tempo», obwohl die zweite Zeile beides nennt (schnitt.py liest alle Blöcke).
            a0, b0, bl0 = out[m[1]]
            out[m[1]] = (a0 if a0 != "unklar" else art, b0 or belegt, bl0 + "\n" + block)
    return out


def befunde():
    """→ (liste der Befunde, zahlen). Liest nur die Tabellen (R1, R2, R3 statisch, R4, R5)."""
    b = []
    d = musik_dir()
    dateien = audiodateien()
    cr = credits_lesen()
    st = json.loads(_lies("_stimmung.json"))
    pools = st.get("pools") or {}
    winter = (st.get("winter") or {}).get("datei")
    ruht = st.get("ruht") or {}
    sperre = gesperrt()
    im_pool = {s for v in pools.values() for s in v}
    ei = json.loads(_lies("_einstiege.json"))
    fe = json.loads(_lies("_fenster.json"))
    # R1
    for n in dateien:
        if n not in cr:
            b.append(f"{n}: keine CREDITS-Zeile")
        elif not cr[n][1]:
            b.append(f"{n}: CREDITS-Zeile ohne Quelle/Lizenz")
    # R2
    for n in dateien:
        if not (n in im_pool or n == winter or (n in ruht) or n in sperre):
            b.append(f"{n}: ohne Stimmungs-Eintrag (kein Pool, nicht «ruht», nicht gesperrt)")
    # R3 (Tabelle)
    for n in sperre:
        wo = [k for k, v in pools.items() if n in v]
        if wo:
            b.append(f"{n}: GESPERRT, steht aber im Pool {','.join(wo)}")
        if n == winter:
            b.append(f"{n}: GESPERRT, ist aber das Winterstück")
    # R4
    for th, stuecke in pools.items():
        frei = [s for s in stuecke if s not in sperre]
        if len(frei) < POOL_MIN:
            b.append(f"Pool {th}: nur {len(frei)} wählbare Stücke (mindestens {POOL_MIN}, sonst wiederholt sich die Musik)")
    for n in sorted(im_pool | ({winter} if winter else set())):
        if n in sperre:
            continue
        if not os.path.isfile(os.path.join(d, n)):
            b.append(f"{n}: steht in der Rotation, die Datei fehlt")
            continue
        if n in cr and not (re.search(r"\d{2,3}\s*BPM", cr[n][2]) or n in BPM_RUECKFALL):
            b.append(f"{n}: steht in der Rotation, CREDITS nennt kein Tempo (schnitt.py weist es ab)")
        e = ei.get(n) or {}
        laenge = e.get("nutzbar") if e.get("nutzbar") is not None else e.get("dauer")
        if not laenge:
            b.append(f"{n}: steht in der Rotation, hat aber keine Länge in _einstiege.json (fällt still aus der Auswahl)")
        elif not any(laenge - w >= REEL_S - 1e-9 for w in (fe.get(n) or [0])):
            b.append(f"{n}: steht in der Rotation, aber kein Fenster lässt {REEL_S:.0f} s Musik übrig (fällt still aus der Auswahl)")
    # R5
    for n, grund in ruht.items():
        if not os.path.isfile(os.path.join(d, n)):
            b.append(f"{n}: steht unter «ruht», die Datei fehlt")
        if not str(grund or "").strip():
            b.append(f"{n}: steht unter «ruht» ohne Grund")
        if n in im_pool or n == winter:
            b.append(f"{n}: steht unter «ruht» UND in der Rotation")
    for n in sorted(os.listdir(d)):
        if n.endswith(".neu"):
            b.append(f"{n}: liegengebliebene Nachbar-Datei einer abgebrochenen Aufnahme")
    arten = {}
    for n in dateien:
        a = cr[n][0] if n in cr else "unklar"
        arten[a] = arten.get(a, 0) + 1
    zahlen = dict(stuecke=len(dateien), arten=arten, gesperrt=len(sperre), gesperrt_im_ordner=sum(1 for n in sperre if n in dateien),
                  rotation=len([n for n in dateien if (n in im_pool or n == winter) and n not in sperre]),
                  ruhen=len([n for n in dateien if n in ruht and n not in sperre]))
    return b, zahlen


# ------------------------------------------------------------------------------------------------ Auswahlfunktionen ausführen
JS_POOLS = r"""
import fs from 'node:fs';
const src = fs.readFileSync('automation/cj_video_reel_engine.mjs', 'utf8');
const a = src.indexOf('const MUSIC = ['), b = src.indexOf("const VERLAUF = 'social/_musik_verlauf.txt';");
if (a < 0 || b < a) { console.log(JSON.stringify({ fehler: 'Pool-Block im Reel-Motor nicht gefunden' })); process.exit(0); }
const f = new Function('fs', src.slice(a, b) + '\nreturn { STIMMUNG, MUSIC, ALLE_EIGENEN, GESPERRT: [...GESPERRT] };');
const r = f(fs);
const da = m => fs.existsSync('automation/music/' + m);
console.log(JSON.stringify({ pools: Object.fromEntries(Object.entries(r.STIMMUNG).map(([k, v]) => [k, v.filter(da)])), rueckfall: r.MUSIC.filter(da), alle: r.ALLE_EIGENEN.filter(da) }));
"""

JS_ROTATION = r"""
import fs from 'node:fs';
const { musikWahlV3 } = await import(process.cwd() + '/automation/lib/musik_wahl.mjs');
const a = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const aus = {};
for (const [th, pool] of Object.entries(a.pools)) {
  fs.copyFileSync(a.verlauf_quelle, a.verlauf);
  const z = [];
  for (let i = 0; i < a.n; i++) {
    const jetzt = a.jetzt + i * a.schritt_ms;
    const w = musikWahlV3(pool, th + '-' + i, { verlaufPfad: a.verlauf, jetztMs: jetzt, bedarf: a.bedarf });
    z.push([w.datei, w.start]);
    if (w.datei) fs.appendFileSync(a.verlauf, `${new Date(jetzt).toISOString()}\t${w.datei}\t${w.start}\t${th}\ttrocken-${i}\n`);
  }
  aus[th] = z;
}
console.log(JSON.stringify(aus));
"""

PY_POOLS = r"""
import json, sys
sys.path.insert(0, "automation")
import bild_reel_auswahl as b
print(json.dumps({"pools": {th: b._musik_pool(th) for th in json.loads(sys.argv[1])}, "alle": b._musik_pool(None)}))
"""

PY_ROTATION = r"""
import json, sys
sys.path.insert(0, "automation")
import bild_reel_auswahl as b
a = json.load(open(sys.argv[1]))
start = b._verlauf_zeit()
aus = {}
for th in a["themen"]:
    pool, fenster = b.reicht_filter(b._musik_pool(th), b._fenster_lesen(), b._dauern_lesen(), a["bedarf"])
    verlauf, z = list(start), []
    for i in range(a["n"]):
        jetzt = a["jetzt"] + i * a["schritt_ms"]
        m, st = b.waehle(pool, "%s-%d" % (th, i), verlauf, fenster, jetzt)
        z.append([m, st])
        if m:
            verlauf.append((jetzt, m, st))
    aus[th] = z
print(json.dumps(aus))
"""


# 21.12.2026 (Prüfer-Befund 2): die Nebenwege tiktok_video.py und ads/anzeigen_studio.py AUSGEFÜHRT — je Warengruppe ein Titel, den thema()
# dorthin legt, NEBEN_ZUEGE Ziehungen gegen einen Wegwerf-Verlauf (der echte dropship/_musik_nebenwege.tsv wird nie beschrieben, der Verlauf der
# Reels nur gelesen). Ergebnis je Weg und Warengruppe: die Menge der gezogenen Stücke.
THEMA_TITEL = {"haustier": "Hundeleine aus Nylon", "fitness": "Yogamatte rutschfest", "kueche": "Küchenmixer mit Glas", "kinder": "Babyspielzeug aus Holz",
               "home": "LED Stehlampe", "gadget": "Bluetooth Kopfhörer", "beauty": "Haarpflege Serum", "schmuck": "Ohrring aus Gold",
               "mode": "Damen Kleid aus Satin", "allgemein": "Gartenschere mit Griff"}
NEBEN_ZUEGE = 12

PY_NEBEN = r"""
import importlib.util, json, os, sys, tempfile
sys.path.insert(0, "automation")
import bild_reel_auswahl as b
a = json.loads(sys.argv[1])
def lade(rel, name):
    spec = importlib.util.spec_from_file_location(name, rel)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
os.environ.pop("MUSIK", None)
wege = {"tiktok-video": lade("automation/tiktok_video.py", "_tv"), "anzeigen-studio": lade("automation/ads/anzeigen_studio.py", "_ads")}
aus = {}
with tempfile.TemporaryDirectory(prefix="_musik_inv_neben_") as td:
    for weg, mod in wege.items():
        aus[weg] = {}
        for th, titel in a["titel"].items():
            if b.musik_thema(b.thema(titel), titel) != th:
                aus[weg][th] = {"fehler": "Titel %r landet nicht in %s" % (titel, th)}
                continue
            vp, gez, folge = os.path.join(td, "%s-%s.tsv" % (weg, th)), set(), []
            for i in range(a["n"]):
                kw = dict(titel=titel, verlauf_pfad=vp, jetzt_ms=a["jetzt"] + i * a.get("schritt_ms", 3600e3))
                m, st = mod.musik_waehlen("inventar-%s-%d" % (th, i), dauer=a.get("dauer", 12.0), **kw) if weg == "tiktok-video" else mod.musik_waehlen("inventar-%s-%d" % (th, i), **kw)
                folge.append([m, st])
                if m:
                    gez.add(m)
            aus[weg][th] = folge if a.get("folge") else sorted(gez)
print(json.dumps(aus))
"""


def _lauf(cmd, eingabe=None):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO, timeout=300)
    if r.returncode != 0:
        raise RuntimeError((r.stderr.strip() or r.stdout.strip())[-300:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def pools_ausfuehren():
    """Die Pools so, wie die Auswahlwege sie wirklich bilden: {'js': {...}, 'py': {...}, 'neben': {weg: {th: [gezogene Stücke]}}}."""
    themen = list((json.loads(_lies("_stimmung.json")).get("pools") or {}).keys())
    with tempfile.TemporaryDirectory(prefix="_musik_inv_") as td:
        skript = os.path.join(td, "pools.mjs")
        with open(skript, "w", encoding="utf-8") as f:
            f.write(JS_POOLS)
        js = _lauf([NODE, skript])
    py = _lauf([sys.executable, "-c", PY_POOLS, json.dumps(themen)])
    neben = _lauf([sys.executable, "-c", PY_NEBEN, json.dumps(dict(titel={th: THEMA_TITEL[th] for th in themen if th in THEMA_TITEL},
                                                                    n=NEBEN_ZUEGE, jetzt=int(time.time() * 1000)))])
    return dict(js=js, py=py, neben=neben)


def befunde_auswahl(p=None, sperre=None, ruht=None):
    """R3 an den AUSGEFÜHRTEN Auswahlwegen (pruefen() nur im echten Repo: die Wege lesen automation/music/ fest; der Selbsttest gibt p, sperre,
    ruht vor). Gesperrte UND «ruht»-Stücke sind in keinem Pool, auch nicht im Rückfall; JS- und Python-Pool sind je Warengruppe gleich; die
    Nebenwege (tiktok_video.py, anzeigen_studio.py) ziehen nur aus dem Bild-Reel-Pool derselben Warengruppe."""
    b = []
    if p is None:
        try:
            p = pools_ausfuehren()
        except Exception as e:   # noqa: BLE001 — unklar ist ein Befund, nie «sauber»
            return [f"Auswahlwege nicht ausführbar (unklar): {str(e)[:160]}"]
    if p["js"].get("fehler"):
        return [f"Reel-Motor: {p['js']['fehler']} (unklar)"]
    sperre = set(gesperrt()) if sperre is None else set(sperre)
    ruht = set(json.loads(_lies("_stimmung.json")).get("ruht") or {}) if ruht is None else set(ruht)
    neben = p.get("neben") or {}
    wege = [("Reel-Motor", p["js"]), ("Bild-Reels", p["py"])] + [(f"Nebenweg {w}", {"pools": {th: v for th, v in d.items() if isinstance(v, list)}})
                                                                 for w, d in sorted(neben.items())]
    for weg, daten in wege:
        for th, pool in list(daten["pools"].items()) + [("alle", daten.get("alle") or []), ("rueckfall", daten.get("rueckfall") or [])]:
            treffer = sorted(set(pool) & sperre)
            if treffer:
                b.append(f"{weg}, Pool {th}: gesperrt und trotzdem wählbar — {', '.join(treffer)}")
            treffer = sorted(set(pool) & ruht)
            if treffer:
                b.append(f"{weg}, Pool {th}: «ruht» und trotzdem wählbar — {', '.join(treffer)}")
    for th in p["py"]["pools"]:
        if sorted(p["js"]["pools"].get(th) or []) != sorted(p["py"]["pools"][th]):
            b.append(f"Pool {th}: Reel-Motor und Bild-Reels wählen aus verschiedenen Stücken (nur Motor: "
                     f"{sorted(set(p['js']['pools'].get(th) or []) - set(p['py']['pools'][th]))}, nur Bild-Reels: {sorted(set(p['py']['pools'][th]) - set(p['js']['pools'].get(th) or []))})")
    for w, d in sorted(neben.items()):
        for th, gez in sorted(d.items()):
            if not isinstance(gez, list):
                b.append(f"Nebenweg {w}, Warengruppe {th}: {gez.get('fehler', gez)} (unklar)")
            elif not gez:
                b.append(f"Nebenweg {w}, Warengruppe {th}: zieht kein Stück")
            elif set(gez) - set(p["py"]["pools"].get(th) or []):
                b.append(f"Nebenweg {w}, Warengruppe {th}: zieht ausserhalb des Pools — {', '.join(sorted(set(gez) - set(p['py']['pools'].get(th) or [])))}")
    return b


# R6 (21.12.2026, Prüfer-Befund 1): die Werkzeuge der täglichen MUSIK-Prüfungen und die Tabellen, die sie lesen, liegen eingecheckt und ohne
# offene Änderung — der gepushte Zweig führte die MUSIK-Prüfungen schon, die Werkzeuge lagen nur im Arbeitsbaum (eine saubere Kopie fiel beim
# Register-Selbsttest durch, ein Rücksprung auf origin hätte die Stufe verloren). Audiodateien zählen bewusst NICHT: ob sie ins öffentliche Repo
# gehören, entscheidet der Betreiber (Mixkit-Bedingungen, Suno); fehlt eine, meldet R4 «die Datei fehlt».
EINGECHECKT = ["tools/musik_inventar.py", "tools/musik_aufnehmen.py", "automation/musik_reicht_test.py", "automation/reel/musik_reicht.py",
               "automation/reel/make_reel.sh", "automation/lib/musik_wahl.mjs", "automation/music/_stimmung.json", "automation/music/_einstiege.json",
               "automation/music/_fenster.json", "automation/music/_gesperrt.txt", "automation/music/CREDITS.txt", "automation/music/einstiege.py"]


def befunde_eingecheckt(repo=None, pfade=None):
    """R6 → Befunde. git status über genau diese Pfade: «??» nicht eingecheckt, «!!» von .gitignore verdeckt, sonst offene Änderung; fehlt eine
    Datei → Befund; git nicht ausführbar oder kein Repo → «unklar» (nie «sauber»)."""
    repo = repo or REPO
    pfade = list(pfade or EINGECHECKT)
    b = [f"{p}: fehlt im Arbeitsbaum" for p in pfade if not os.path.isfile(os.path.join(repo, p))]
    try:
        r = subprocess.run(["git", "-C", repo, "status", "--porcelain", "--untracked-files=all", "--ignored=matching", "--"] + pfade,
                           capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        return b + [f"git status nicht ausführbar (unklar): {str(e)[:120]}"]
    if r.returncode != 0:
        return b + [f"git status gescheitert (unklar): {(r.stderr or r.stdout).strip()[:120]}"]
    for z in r.stdout.splitlines():
        code, pfad = z[:2], z[3:].strip().strip('"')
        if code == "??":
            b.append(f"{pfad}: nicht eingecheckt (ein Rücksprung auf origin verlöre die Datei)")
        elif code == "!!":
            b.append(f"{pfad}: von .gitignore verdeckt, nicht eingecheckt")
        elif code.strip():
            b.append(f"{pfad}: Änderung nicht eingecheckt ({code.strip()})")
    return b


def zeile(b, z):
    a = z["arten"]
    davon = f"davon {a.get('suno', 0)} Suno, {a.get('mixkit', 0)} Mixkit, {a.get('eigen', 0)} eigene"
    rest = [f"{a[k]} {name}" for k, name in (("ki", "KI-lizenziert"), ("ccby", "CC BY"), ("unklar", "unklar")) if a.get(k)]
    kopf = (f"MUSIK: {z['stuecke']} Stücke ({davon}{'; dazu ' + ', '.join(rest) if rest else ''}), {z['gesperrt']} gesperrt"
            f"{'' if z['gesperrt'] == z['gesperrt_im_ordner'] else ' (' + str(z['gesperrt_im_ordner']) + ' davon im Ordner)'}, "
            f"{z['rotation']} in der Rotation, {z['ruhen']} ruhen")
    if b:
        return f"{WARN} {kopf} — {len(b)} Befund{'e' if len(b) != 1 else ''}: " + " · ".join(b[:8]) + (f" · … (+{len(b) - 8})" if len(b) > 8 else "")
    return kopf + ", alles belegt"


def pruefen():
    try:
        b, z = befunde()
        if not umgelenkt():
            b += befunde_auswahl()
            b += befunde_eingecheckt()
    except Exception as e:   # noqa: BLE001 — eine unlesbare Tabelle ist ein Befund
        print(f"{WARN} MUSIK: Tabellen nicht lesbar (unklar) — {type(e).__name__}: {str(e)[:200]}")
        return 1
    print(zeile(b, z))
    return 1 if b else 0


# ------------------------------------------------------------------------------------------------ Rotation (Trockenlauf)
def rotation(n=300):
    """N Ziehungen je Warengruppe über beide Auswahlwege, gegen eine Kopie des Verlaufs (der echte wird nie beschrieben)."""
    st = json.loads(_lies("_stimmung.json"))
    sperre = set(gesperrt())
    p = pools_ausfuehren()
    jetzt = int(time.time() * 1000)
    verlauf_echt = os.path.join(REPO, "social", "_musik_verlauf.txt")
    fehler = []
    with tempfile.TemporaryDirectory(prefix="_musik_rot_") as td:
        quelle = os.path.join(td, "verlauf_quelle.txt")
        if os.path.exists(verlauf_echt):
            shutil.copyfile(verlauf_echt, quelle)
        else:
            open(quelle, "w").close()
        auftrag = os.path.join(td, "auftrag.json")
        json.dump(dict(pools=p["js"]["pools"], n=n, jetzt=jetzt, schritt_ms=2 * 3600 * 1000, bedarf=12, verlauf=os.path.join(td, "verlauf.txt"), verlauf_quelle=quelle),
                  open(auftrag, "w"))
        skript = os.path.join(td, "rot.mjs")
        open(skript, "w", encoding="utf-8").write(JS_ROTATION)
        js = _lauf([NODE, skript, auftrag])
        auftrag_py = os.path.join(td, "auftrag_py.json")
        json.dump(dict(themen=list(p["py"]["pools"]), n=n, jetzt=jetzt, schritt_ms=2 * 3600 * 1000, bedarf=11), open(auftrag_py, "w"))
        py = _lauf([sys.executable, "-c", PY_ROTATION, auftrag_py])
    print(f"MUSIK-ROTATION: {n} Ziehungen je Warengruppe, alle 2 h eine, Start = Kopie des echten Verlaufs")
    for weg, daten, pools, bedarf in (("Reel-Motor (JS, Bedarf 12 s)", js, p["js"]["pools"], 12), ("Bild-Reels (Python, Bedarf 11 s)", py, p["py"]["pools"], 11)):
        print(f"\n{weg}")
        for th, z in daten.items():
            pool = pools[th]
            zahl = {m: sum(1 for x, _ in z if x == m) for m in pool}
            doppelt = sum(1 for a, c in zip(z, z[1:]) if a[0] == c[0])
            ges = sum(1 for m, _ in z if m in sperre)
            leer = sum(1 for m, _ in z if not m)
            fehlt = [m for m in pool if not zahl[m]]
            fremd = sorted({m for m, _ in z if m and m not in pool})
            fenster = {}
            for m, s in z:
                fenster.setdefault(m, set()).add(s)
            ok = not doppelt and not ges and not leer and not fehlt and not fremd
            if not ok:
                fehler.append(f"{weg.split(' ')[0]}/{th}: doppelt {doppelt}, gesperrt {ges}, leer {leer}, nie gezogen {fehlt}, fremd {fremd}")
            neu = [m for m in pool if m.startswith(("suno-", "mixkit-"))]
            print(f"  {th:10} {len(pool)} Stücke · je Stück {min(zahl.values())}–{max(zahl.values())}× · hintereinander gleich {doppelt} · gesperrt {ges} · "
                  + (" · ".join(f"{m} {zahl[m]}× (Start {sorted(fenster.get(m, []))})" for m in neu) if neu else "kein neues Stück im Pool"))
    if fehler:
        print(f"{WARN} MUSIK-ROTATION: " + " · ".join(fehler))
        return 1
    print(f"\nMUSIK-ROTATION: ok — {len(js)} Warengruppen × 2 Auswahlwege × {n} Ziehungen: jedes Pool-Stück kommt vor, gesperrte 0, nie zweimal hintereinander dasselbe")
    return 0


# ------------------------------------------------------------------------------------------------ Selbsttest
def _ordner(td, aendern=None, md=None):
    """Musikordner-Attrappe (leere Audiodateien genügen: das Inventar liest Namen und Tabellen, keinen Ton)."""
    md = md or os.path.join(td, "musik")
    if os.path.isdir(md):
        shutil.rmtree(md)
    os.makedirs(os.path.join(md, "_probe"))
    os.makedirs(os.path.join(md, "produce"))
    dateien = ["voltaic.mp3", "luxe-alt.wav", "luxe-epic-a.wav", "luxe-epic-b.wav", "luxe-epic-c.wav", "luxe-epic-winter.wav", "luxe-gesperrt.wav",
               "suno-gold.wav", "mixkit-ruhe-1.mp3"]
    credits = ("Techno-Tracks. Quelle: Kevin MacLeod · Lizenz: Creative Commons BY 4.0\n\n- voltaic.mp3          → \"Voltaic\" by Kevin MacLeod\n\n"
               "— ORIGINAL (selbst synthetisiert) — 100% royalty-free:\n- luxe-alt.wav  (House, 124 BPM)\n- luxe-gesperrt.wav  (88 BPM)\n\n"
               "— LIZENZIERT (KI-Produktion, lizenzfrei laut Anbieter):\n- luxe-epic-a.wav  (episch, ~120 BPM)\n- luxe-epic-b.wav  (episch, ~110 BPM;\n  zweite Zeile)\n"
               "- luxe-epic-c.wav  (episch, ~100 BPM)\n- luxe-epic-winter.wav  (Winter, ~136 BPM)\n\n"
               "— LIZENZIERT · SUNO (Suno-Pro-Abo):\n- suno-gold.wav  (elegant, ~157 BPM; Quelle: suno; Lizenz: Suno Pro https://suno.com/terms)\n\n"
               "— LIZENZIERT · MIXKIT (Mixkit Stock Music Free License):\n- mixkit-ruhe-1.mp3  (ruhig, ~118 BPM; Quelle: mixkit; Lizenz: https://mixkit.co/license/)\n")
    stimmung = {"_doku": "Test", "pools": {"schmuck": ["luxe-epic-a.wav", "luxe-epic-b.wav", "suno-gold.wav"], "home": ["luxe-epic-a.wav", "luxe-epic-b.wav", "luxe-epic-c.wav"]},
                "winter": {"datei": "luxe-epic-winter.wav", "ab": "11-15", "bis": "01-10", "gilt_fuer": ["home"]},
                "ruht": {"voltaic.mp3": "CC BY", "luxe-alt.wav": "alt", "mixkit-ruhe-1.mp3": "wartet auf Freigabe"}}
    einstiege = {n: {"dauer": 60.0, "einstiege": [5.0]} for n in dateien}
    einstiege["suno-gold.wav"] = {"dauer": 16.4, "nutzbar": 16.35, "einstiege": [0.25]}
    fenster = {"luxe-epic-a.wav": [5.0, 30.0], "suno-gold.wav": [0.25]}
    gesp = "# Kopf\nluxe-gesperrt.wav\t2026-12-15\tTest\nmixkit-weg-2.mp3\t2026-11-10\tBetreiber\n"
    extra = {"_probe/probe.wav": b"x", "produce/render.sh": b"x", "STIMME.md": b"x", "einstiege.py": b"x"}
    zustand = dict(dateien=dateien, credits=credits, stimmung=stimmung, einstiege=einstiege, fenster=fenster, gesperrt=gesp, extra=extra)
    if aendern:
        aendern(zustand)
    for n in zustand["dateien"]:
        open(os.path.join(md, n), "wb").write(b"RIFF")
    for n, inhalt in zustand["extra"].items():
        open(os.path.join(md, n), "wb").write(inhalt)
    open(os.path.join(md, "CREDITS.txt"), "w", encoding="utf-8").write(zustand["credits"])
    open(os.path.join(md, "_gesperrt.txt"), "w", encoding="utf-8").write(zustand["gesperrt"])
    for name, key in (("_stimmung.json", "stimmung"), ("_einstiege.json", "einstiege"), ("_fenster.json", "fenster")):
        json.dump(zustand[key], open(os.path.join(md, name), "w", encoding="utf-8"), ensure_ascii=False)
    return md


def selbsttest():
    alt_env = os.environ.get("LUXE_MUSIK_DIR")
    td = tempfile.mkdtemp(prefix="_musik_inventar_test_")
    ok_n, rot = 0, []

    def pr(name, bedingung):
        nonlocal ok_n
        ok_n += bool(bedingung)
        if not bedingung:
            rot.append(name)
        print(f"  {'OK ' if bedingung else 'ROT'}  {name}")

    def fall(name, aendern, wort, genau=1):
        """Der Köder MUSS einen Befund mit wort auslösen — und zwar genau `genau` Befunde (kein zweiter Alarm aus anderem Grund)."""
        os.environ["LUXE_MUSIK_DIR"] = _ordner(td, aendern)
        b, _ = befunde()
        pr(f"Köder: {name} → «{(b[0] if b else 'kein Befund')[:90]}»", len(b) == genau and all(wort in x for x in b))
    try:
        print("SELBSTTEST musik_inventar (Attrappe in", td + ")")
        os.environ["LUXE_MUSIK_DIR"] = _ordner(td)
        b, z = befunde()
        pr("Gutfall: kein Befund", b == [])
        pr("Gutfall: Zahlen (9 Stücke: 1 Suno, 1 Mixkit, 2 eigene, 4 KI, 1 CC BY; 2 gesperrt, 1 davon im Ordner; 5 in der Rotation, 3 ruhen)",
           z == dict(stuecke=9, arten={"ccby": 1, "eigen": 2, "ki": 4, "suno": 1, "mixkit": 1}, gesperrt=2, gesperrt_im_ordner=1, rotation=5, ruhen=3))
        zl = zeile(b, z)
        pr(f"Gutfall: Zeile «{zl}»", zl == "MUSIK: 9 Stücke (davon 1 Suno, 1 Mixkit, 2 eigene; dazu 4 KI-lizenziert, 1 CC BY), 2 gesperrt (1 davon im Ordner), 5 in der Rotation, 3 ruhen, alles belegt")
        r = subprocess.run([sys.executable, os.path.abspath(__file__)], capture_output=True, text=True, env=dict(os.environ, LUXE_REPO=REPO))
        pr("Aufruf am Gutfall: Exit 0, eine Zeile, kein ⚠️", r.returncode == 0 and r.stdout.strip() == zl)
        pr("Unterordner _probe/produce und Nicht-Audio (STIMME.md, einstiege.py, Tabellen) zählen nicht", "probe.wav" not in audiodateien() and len(audiodateien()) == 9)

        fall("R1 Audiodatei ohne CREDITS-Zeile", lambda s: s["dateien"].append("neu-ohne.wav") or s["stimmung"]["ruht"].update({"neu-ohne.wav": "x"}), "keine CREDITS-Zeile")
        fall("R1 CREDITS-Zeile in einem Abschnitt ohne Quelle/Lizenz",
             lambda s: (s["dateien"].append("fremd.wav"), s["stimmung"]["ruht"].update({"fremd.wav": "x"}),
                        s.update(credits=s["credits"] + "\n— SAMMLUNG (irgendwoher):\n- fremd.wav  (unklar, 100 BPM)\n")), "ohne Quelle/Lizenz")
        fall("R1 Präfix eines belegten Namens zählt nicht als Zeile (luxe-al.wav neben «- luxe-alt.wav»)",
             lambda s: (s["dateien"].append("luxe-al.wav"), s["stimmung"]["ruht"].update({"luxe-al.wav": "x"})), "keine CREDITS-Zeile")
        fall("R1 Zeile «- luxe-neu.wav.bak» / «- luxe-neu.wav2» ist keine Zeile für luxe-neu.wav (nur der Lookahead entscheidet)",
             lambda s: (s["dateien"].append("luxe-neu.wav"), s["stimmung"]["ruht"].update({"luxe-neu.wav": "x"}),
                        s.update(credits=s["credits"] + "- luxe-neu.wav.bak  (alte Sicherung, ~100 BPM)\n- luxe-neu.wav2  (Zweitfassung, ~100 BPM)\n")), "keine CREDITS-Zeile")
        fall("R2 Audiodatei ohne Stimmungs-Eintrag", lambda s: s["stimmung"]["ruht"].pop("luxe-alt.wav"), "ohne Stimmungs-Eintrag")
        fall("R3 gesperrtes Stück steht in einem Pool", lambda s: s["stimmung"]["pools"]["home"].append("luxe-gesperrt.wav"), "GESPERRT, steht aber im Pool")
        fall("R3 gesperrtes Stück ist das Winterstück", lambda s: s.update(gesperrt=s["gesperrt"] + "luxe-epic-winter.wav\t2026-12-21\tTest\n"), "GESPERRT, ist aber das Winterstück")
        fall("R4 Pool-Stück ohne Datei", lambda s: s["dateien"].remove("luxe-epic-c.wav"), "die Datei fehlt")
        fall("R4 Pool-Stück ohne Tempo in CREDITS", lambda s: s.update(credits=s["credits"].replace("(episch, ~100 BPM)", "(episch)")), "kein Tempo")
        fall("R4 Pool-Stück ohne Länge in _einstiege.json", lambda s: s["einstiege"].pop("luxe-epic-c.wav"), "keine Länge")
        fall("R4 Pool-Stück, dessen einziges Fenster keine 12 s lässt", lambda s: s["fenster"].update({"suno-gold.wav": [6.0]}), "kein Fenster lässt")
        fall("R4 hörbares Ende zählt, nicht die Dateilänge (Datei 60 s, hörbar 20 s, Fenster 30 s)",
             lambda s: s["einstiege"]["luxe-epic-a.wav"].update(nutzbar=20.0) or s["fenster"].update({"luxe-epic-a.wav": [30.0]}), "kein Fenster lässt")
        fall("R4 Pool mit nur 2 wählbaren Stücken", lambda s: s["stimmung"]["pools"]["schmuck"].remove("suno-gold.wav") or s["stimmung"]["ruht"].update({"suno-gold.wav": "x"}), "nur 2 wählbare")
        # R4 «gesperrt zählt im Pool nicht mit»: 3 Einträge, einer gesperrt → zwei Befunde (R3 «steht im Pool» + R4 «nur 2 wählbare»); nur der Filter
        # «frei = … if s not in sperre» macht aus dem zweiten Befund einen (eigene Mutante unten)
        os.environ["LUXE_MUSIK_DIR"] = _ordner(td, lambda s: s.update(gesperrt=s["gesperrt"] + "luxe-epic-c.wav\t2026-12-21\tTest\n"))
        b, _ = befunde()
        pr(f"Köder: R4 gesperrtes Stück zählt im Pool nicht mit (home: 3 Einträge, einer gesperrt) → {len(b)} Befunde",
           len(b) == 2 and any("GESPERRT, steht aber im Pool home" in x for x in b) and any("Pool home: nur 2 wählbare" in x for x in b))
        fall("R5 «ruht» ohne Grund", lambda s: s["stimmung"]["ruht"].update({"luxe-alt.wav": "  "}), "ohne Grund")
        fall("R5 «ruht» und zugleich im Pool", lambda s: s["stimmung"]["ruht"].update({"luxe-epic-c.wav": "x"}), "UND in der Rotation")
        fall("R5 «ruht» nennt eine Datei, die es nicht gibt", lambda s: s["stimmung"]["ruht"].update({"weg.wav": "x"}), "die Datei fehlt")
        fall("R5 liegengebliebene .neu-Datei", lambda s: s["extra"].update({"_stimmung.json.neu": b"{}"}), "liegengebliebene")
        # zwei Befunde zugleich werden beide gemeldet; die Zeile beginnt mit ⚠️ + U+FE0F, Exit 1
        os.environ["LUXE_MUSIK_DIR"] = _ordner(td, lambda s: (s["stimmung"]["ruht"].pop("luxe-alt.wav"), s["stimmung"]["pools"]["home"].append("luxe-gesperrt.wav")))
        b, z = befunde()
        zl = zeile(b, z)
        pr("zwei Befunde: beide in der Zeile, Zeile beginnt mit ⚠️ (U+26A0 U+FE0F) + « MUSIK:»", len(b) == 2 and zl.startswith("\u26a0\ufe0f MUSIK: ") and "2 Befunde" in zl)
        r = subprocess.run([sys.executable, os.path.abspath(__file__)], capture_output=True, text=True, env=dict(os.environ, LUXE_REPO=REPO))
        pr("Aufruf mit Befund: Exit 1 und die ⚠️-Zeile", r.returncode == 1 and r.stdout.strip() == zl)
        open(os.path.join(os.environ["LUXE_MUSIK_DIR"], "_stimmung.json"), "w").write("{kaputt")
        r = subprocess.run([sys.executable, os.path.abspath(__file__)], capture_output=True, text=True, env=dict(os.environ, LUXE_REPO=REPO))
        pr("kaputte Tabelle: ⚠️ «nicht lesbar (unklar)», Exit 1 — nie «alles belegt»", r.returncode == 1 and "nicht lesbar" in r.stdout and r.stdout.startswith("\u26a0\ufe0f"))

        # ---- 21.12.2026 (Prüfer-Befunde 3 und 6): Köder für Regeln, die der Selbsttest bisher nie ausführte
        fall("R1 blosse Erwähnung «… - luxe-mitte.wav …» mitten in einer Zeile ist keine CREDITS-Zeile (nur re.match am Zeilenanfang entscheidet)",
             lambda s: (s["dateien"].append("luxe-mitte.wav"), s["stimmung"]["ruht"].update({"luxe-mitte.wav": "x"}),
                        s.update(credits=s["credits"] + "Hinweis: früher stand hier - luxe-mitte.wav (~100 BPM), jetzt gelöscht\n")), "keine CREDITS-Zeile")

        def doppelt(s):   # main führt dieselbe Datei zuerst in «— MIXKIT» ohne Tempo und ohne «Lizenz» im Kopf, dieser Zweig danach mit beidem
            s["credits"] = s["credits"].replace("— LIZENZIERT · MIXKIT", "— MIXKIT (fremde Stücke, seit 2.11.2026):\n- mixkit-ruhe-1.mp3   (Nr. 1, ab ca. 16 s)\n\n— LIZENZIERT · MIXKIT")
            s["stimmung"]["ruht"].pop("mixkit-ruhe-1.mp3")
            s["stimmung"]["pools"]["home"].append("mixkit-ruhe-1.mp3")
        os.environ["LUXE_MUSIK_DIR"] = _ordner(td, doppelt)
        b, _ = befunde()
        pr(f"Köder: Befund 6 doppelte CREDITS-Zeile (erste ohne Tempo/Lizenz, zweite mit) → zusammengelegt, kein Befund ({b[:2]})", b == [])
        # R3 an den AUSGEFÜHRTEN Wegen, mit vorgegebenen Pools (pruefen() führt sie nur im echten Repo aus) — je Bedingung ein Köder, der nur sie trifft
        A, B_, C, S_, W = "luxe-epic-a.wav", "luxe-epic-b.wav", "luxe-epic-c.wav", "suno-gold.wav", "luxe-epic-winter.wav"

        def p_gut():
            pools = {"home": [A, B_, C], "schmuck": [A, B_, S_]}
            return {"js": {"pools": json.loads(json.dumps(pools)), "alle": [A, B_, C, S_], "rueckfall": [A, B_, W]},
                    "py": {"pools": json.loads(json.dumps(pools)), "alle": [A, B_, W]},
                    "neben": {w: {"home": [A, B_, C], "schmuck": [A, B_, S_]} for w in ("tiktok-video", "anzeigen-studio")}}
        sp, ru = {"luxe-gesperrt.wav"}, {"voltaic.mp3", "luxe-alt.wav", "mixkit-ruhe-1.mp3"}
        pr("R3 ausgeführt: Gutfall (Pools ohne gesperrte und «ruht», JS = Python, Nebenwege im Pool) → kein Befund", befunde_auswahl(p_gut(), sp, ru) == [])

        def r3(name, aendern, wort, genau=1):
            p = p_gut()
            aendern(p)
            b = befunde_auswahl(p, sp, ru)
            pr(f"Köder: {name} → «{(b[0] if b else 'kein Befund')[:100]}»", len(b) == genau and all(wort in x for x in b))
        r3("R3 ausgeführt: gesperrtes Stück im Rückfall des Reel-Motors", lambda p: p["js"]["rueckfall"].append("luxe-gesperrt.wav"), "gesperrt und trotzdem wählbar")
        r3("R3 ausgeführt: «ruht»-Stück im Rückfall der Bild-Reels", lambda p: p["py"]["alle"].append("luxe-alt.wav"), "«ruht» und trotzdem wählbar")
        r3("R3 ausgeführt: Nebenweg zieht ein «ruht»-Stück, das auch im Bild-Reel-Pool steht (zwei Befunde: Bild-Reels und Nebenweg)",
           lambda p: (p["py"]["pools"]["home"].append("luxe-alt.wav"), p["js"]["pools"]["home"].append("luxe-alt.wav"),
                      p["neben"]["tiktok-video"]["home"].append("luxe-alt.wav")), "«ruht» und trotzdem wählbar", genau=3)
        r3("R3 Gleichlauf: Bild-Reels wählen in «home» ein Stück mehr als der Reel-Motor", lambda p: p["py"]["pools"]["home"].append(S_), "verschiedenen Stücken")
        r3("R3 Nebenweg zieht ein Stück ausserhalb des Pools seiner Warengruppe", lambda p: p["neben"]["anzeigen-studio"]["schmuck"].append(C), "ausserhalb des Pools")
        r3("R3 Nebenweg zieht gar nichts", lambda p: p["neben"]["tiktok-video"].update(home=[]), "zieht kein Stück")
        r3("R3 Nebenweg nicht ausführbar → unklar", lambda p: p["neben"]["tiktok-video"].update(home={"fehler": "Titel landet woanders"}), "(unklar)")
        r3("R3 Reel-Motor-Block nicht gefunden → unklar", lambda p: p["js"].update(fehler="Pool-Block im Reel-Motor nicht gefunden"), "(unklar)")

        # R6 eingecheckt — in einem Wegwerf-Git-Repo (GIT_CEILING_DIRECTORIES: nie das Repo darüber finden)
        gr = os.path.join(td, "git")
        alt_ceil = os.environ.get("GIT_CEILING_DIRECTORIES")
        os.environ["GIT_CEILING_DIRECTORIES"] = td
        git = ["git", "-c", "user.email=t@t", "-c", "user.name=t", "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", "-C", gr]
        try:
            def neu_repo(dateien):
                if os.path.isdir(gr):
                    shutil.rmtree(gr)
                os.makedirs(gr)
                subprocess.run(git + ["init", "-q"], check=True)
                for rel, inhalt in dateien.items():
                    os.makedirs(os.path.dirname(os.path.join(gr, rel)), exist_ok=True)
                    open(os.path.join(gr, rel), "w").write(inhalt)
                subprocess.run(git + ["add", "-A"], check=True)
                subprocess.run(git + ["commit", "-qm", "test"], check=True)
            pf = ["tools/a.py", "automation/music/t.json", "automation/music/c.txt"]
            basis = {"tools/a.py": "x\n", "automation/music/t.json": "{}\n", "automation/music/c.txt": "c\n", ".gitignore": "*.ign\n"}
            neu_repo(basis)
            pr("R6 Gutfall: alles eingecheckt, nichts offen → kein Befund", befunde_eingecheckt(gr, pf) == [])

            def r6(name, vorbereiten, pfade, wort):
                neu_repo(basis)
                vorbereiten()
                b = befunde_eingecheckt(gr, pfade)
                pr(f"Köder: {name} → «{(b[0] if b else 'kein Befund')[:100]}»", len(b) == 1 and wort in b[0])
            r6("R6 Tabelle geändert, nicht eingecheckt", lambda: open(os.path.join(gr, "automation/music/t.json"), "a").write("{}\n"), pf, "Änderung nicht eingecheckt")
            r6("R6 Werkzeug neu, nie eingecheckt", lambda: open(os.path.join(gr, "tools/neu.py"), "w").write("x\n"), pf + ["tools/neu.py"], "Rücksprung")
            r6("R6 Werkzeug fehlt ganz", lambda: None, pf + ["tools/weg.py"], "fehlt im Arbeitsbaum")
            r6("R6 Werkzeug von .gitignore verdeckt", lambda: open(os.path.join(gr, "tools/b.ign"), "w").write("x\n"), pf + ["tools/b.ign"], ".gitignore")
            nicht = os.path.join(td, "kein_repo")
            os.makedirs(os.path.join(nicht, "tools"), exist_ok=True)
            open(os.path.join(nicht, "tools/a.py"), "w").write("x\n")
            b = befunde_eingecheckt(nicht, ["tools/a.py"])
            pr(f"Köder: R6 kein Git-Repo → «unklar», nie sauber («{(b[0] if b else 'kein Befund')[:80]}»)", len(b) == 1 and "unklar" in b[0])

            # Ende-zu-Ende: pruefen() OHNE Umlenkung in einem Wegwerf-Repo (LUXE_REPO) — beweist, dass R3-ausgeführt und R6 wirklich laufen
            er = os.path.join(td, "e2e")
            os.makedirs(er)
            for rel in ("automation/cj_video_reel_engine.mjs", "automation/bild_reel_auswahl.py", "automation/tiktok_video.py", "automation/ads/anzeigen_studio.py"):
                os.makedirs(os.path.dirname(os.path.join(er, rel)), exist_ok=True)
                shutil.copy2(os.path.join(REPO, rel), os.path.join(er, rel))
            _ordner(td, md=os.path.join(er, "automation", "music"))
            for rel in EINGECHECKT:
                if not os.path.exists(os.path.join(er, rel)):
                    os.makedirs(os.path.dirname(os.path.join(er, rel)), exist_ok=True)
                    open(os.path.join(er, rel), "w").write("# Platzhalter\n")
            ge = ["git", "-c", "user.email=t@t", "-c", "user.name=t", "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", "-C", er]
            subprocess.run(ge + ["init", "-q"], check=True)
            subprocess.run(ge + ["add", "-A"], check=True)
            subprocess.run(ge + ["commit", "-qm", "test"], check=True)
            env = {k: v for k, v in os.environ.items() if k not in ("LUXE_MUSIK_DIR", "MUSIK", "MUSIK_NEBENWEG_VERLAUF")}
            env["LUXE_REPO"] = er
            r = subprocess.run([sys.executable, os.path.abspath(__file__)], capture_output=True, text=True, env=env, timeout=300)
            pr(f"Ende-zu-Ende Gutfall ohne Umlenkung: Exit 0, «alles belegt» («{r.stdout.strip()[-60:]}»)", r.returncode == 0 and r.stdout.strip().endswith("alles belegt"))
            open(os.path.join(er, "automation", "music", "_gesperrt.txt"), "a").write("# Notiz, nicht eingecheckt\n")
            r = subprocess.run([sys.executable, os.path.abspath(__file__)], capture_output=True, text=True, env=env, timeout=300)
            pr("Ende-zu-Ende: offene Änderung an _gesperrt.txt → Exit 1, R6-Befund (pruefen ruft befunde_eingecheckt)",
               r.returncode == 1 and "_gesperrt.txt: Änderung nicht eingecheckt" in r.stdout)
            subprocess.run(ge + ["checkout", "-q", "--", "automation/music/_gesperrt.txt"], check=True)
            os.unlink(os.path.join(er, "automation", "cj_video_reel_engine.mjs"))
            r = subprocess.run([sys.executable, os.path.abspath(__file__)], capture_output=True, text=True, env=env, timeout=300)
            pr("Ende-zu-Ende: Reel-Motor fehlt → Exit 1, «nicht ausführbar (unklar)» (pruefen ruft befunde_auswahl)",
               r.returncode == 1 and "nicht ausführbar (unklar)" in r.stdout)
        finally:
            if alt_ceil is None:
                os.environ.pop("GIT_CEILING_DIRECTORIES", None)
            else:
                os.environ["GIT_CEILING_DIRECTORIES"] = alt_ceil
    finally:
        if alt_env is None:
            os.environ.pop("LUXE_MUSIK_DIR", None)
        else:
            os.environ["LUXE_MUSIK_DIR"] = alt_env
        shutil.rmtree(td, ignore_errors=True)
    if rot:
        print(f"MUSIK-INVENTAR-TEST: ROT — {len(rot)} von {ok_n + len(rot)} Prüfungen: " + " · ".join(rot)[:600])
        return 1
    print(f"MUSIK-INVENTAR-TEST: {ok_n} von {ok_n} Prüfungen grün")
    return 0


MUTANTEN = [
    ("R1: fehlende CREDITS-Zeile nicht gemeldet", '        if n not in cr:\n            b.append(f"{n}: keine CREDITS-Zeile")', '        if False:\n            b.append(f"{n}: keine CREDITS-Zeile")'),
    ("R1: Abschnitt ohne Quelle/Lizenz gilt als belegt", "        elif not cr[n][1]:", "        elif False:"),
    ("R1: «- X.wav.bak» gilt als Zeile für X.wav (Lookahead aus)", r'm = re.match(r"\s*-\s+([\w.-]+\.(?:wav|mp3|m4a|flac))(?![\w.-])", z)',
     r'm = re.match(r"\s*-\s+([\w.-]+\.(?:wav|mp3|m4a|flac))", z)'),
    ("R2: fehlender Stimmungs-Eintrag nicht gemeldet", "        if not (n in im_pool or n == winter or (n in ruht) or n in sperre):", "        if False:"),
    ("R3: gesperrtes Stück im Pool nicht gemeldet", "        if wo:", "        if False:"),
    ("R3: gesperrtes Winterstück nicht gemeldet", "        if n == winter:\n            b.append(f\"{n}: GESPERRT, ist aber das Winterstück\")", "        if False:\n            b.append(f\"{n}: GESPERRT, ist aber das Winterstück\")"),
    ("R4: fehlende Datei eines Pool-Stücks nicht gemeldet", "        if not os.path.isfile(os.path.join(d, n)):\n            b.append(f\"{n}: steht in der Rotation, die Datei fehlt\")\n            continue", "        if not os.path.isfile(os.path.join(d, n)):\n            continue"),
    ("R4: fehlendes Tempo nicht gemeldet", '        if n in cr and not (re.search(r"\\d{2,3}\\s*BPM", cr[n][2]) or n in BPM_RUECKFALL):', "        if False:"),
    ("R4: fehlende Länge nicht gemeldet", "        if not laenge:", "        if False:"),
    ("R4: Fenster ohne 12 s Rest nicht gemeldet", "        elif not any(laenge - w >= REEL_S - 1e-9 for w in (fe.get(n) or [0])):", "        elif False:"),
    ("R4: Dateilänge statt hörbarem Ende", '        laenge = e.get("nutzbar") if e.get("nutzbar") is not None else e.get("dauer")', '        laenge = e.get("dauer")'),
    ("R4: kleiner Pool nicht gemeldet", "        if len(frei) < POOL_MIN:", "        if False:"),
    ("R4: gesperrte Stücke zählen im Pool mit", "        frei = [s for s in stuecke if s not in sperre]", "        frei = list(stuecke)"),
    ("R5: «ruht» ohne Grund nicht gemeldet", "        if not str(grund or \"\").strip():", "        if False:"),
    ("R5: «ruht» und Pool zugleich nicht gemeldet", "        if n in im_pool or n == winter:\n            b.append(f\"{n}: steht unter «ruht» UND in der Rotation\")", "        if False:\n            b.append(f\"{n}: steht unter «ruht» UND in der Rotation\")"),
    ("R5: «ruht» mit fehlender Datei nicht gemeldet", "        if not os.path.isfile(os.path.join(d, n)):\n            b.append(f\"{n}: steht unter «ruht», die Datei fehlt\")", "        if False:\n            b.append(f\"{n}: steht unter «ruht», die Datei fehlt\")"),
    ("R5: .neu-Datei nicht gemeldet", '        if n.endswith(".neu"):', "        if False:"),
    ("Befund ohne Exit 1", "    return 1 if b else 0", "    return 0"),
    ("kaputte Tabelle gilt als sauber", '        print(f"{WARN} MUSIK: Tabellen nicht lesbar (unklar) — {type(e).__name__}: {str(e)[:200]}")\n        return 1', '        print("MUSIK: alles belegt")\n        return 0'),
    ("Unterordner zählen mit", "and os.path.isfile(os.path.join(d, n)))", "or n in ('_probe', 'produce'))"),
    # 21.12.2026 (Prüfer-Befunde 1, 2, 3, 6)
    ("R1: Erwähnung mitten in der Zeile zählt als CREDITS-Zeile (re.search)", r'm = re.match(r"\s*-\s+([\w.-]+\.(?:wav|mp3|m4a|flac))(?![\w.-])", z)',
     r'm = re.search(r"\s*-\s+([\w.-]+\.(?:wav|mp3|m4a|flac))(?![\w.-])", z)'),
    ("Befund 6: doppelte CREDITS-Zeile — die erste gewinnt", "            out[m[1]] = (a0 if a0 != \"unklar\" else art, b0 or belegt, bl0 + \"\\n\" + block)", "            pass"),
    ("R3 ausgeführt: gesperrtes Stück nicht gemeldet", "            treffer = sorted(set(pool) & sperre)", "            treffer = []"),
    ("R3 ausgeführt: «ruht»-Stück nicht gemeldet", "            treffer = sorted(set(pool) & ruht)", "            treffer = []"),
    ("R3 ausgeführt: Nebenwege nicht in der Sperr-/Ruht-Prüfung", "                                                                 for w, d in sorted(neben.items())]",
     "                                                                 for w, d in sorted(neben.items()) if False]"),
    ("R3 Gleichlauf JS/Python aus", '        if sorted(p["js"]["pools"].get(th) or []) != sorted(p["py"]["pools"][th]):', "        if False:"),
    ("R3 Nebenweg ausserhalb des Pools nicht gemeldet", '            elif set(gez) - set(p["py"]["pools"].get(th) or []):', "            elif False:"),
    ("R3 Nebenweg ohne Ziehung nicht gemeldet", "            elif not gez:", "            elif False:"),
    ("R3 Nebenweg-Fehler nicht als unklar gemeldet", "            if not isinstance(gez, list):\n                b.append(f\"Nebenweg {w}, Warengruppe {th}: {gez.get('fehler', gez)} (unklar)\")",
     "            if not isinstance(gez, list):\n                pass"),
    ("R6: fehlende Datei nicht gemeldet", '    b = [f"{p}: fehlt im Arbeitsbaum" for p in pfade if not os.path.isfile(os.path.join(repo, p))]', "    b = []"),
    ("R6: nie eingecheckte Datei nur als «Änderung» gemeldet", '        if code == "??":', "        if False:"),
    ("R6: von .gitignore verdeckte Datei nicht erkannt", '        elif code == "!!":', "        elif False:"),
    ("R6: git status ohne --ignored", '"--untracked-files=all", "--ignored=matching", "--"]', '"--untracked-files=all", "--"]'),
    ("R6: offene Änderung nicht gemeldet", "        elif code.strip():", "        elif False:"),
    ("R6: git-Fehler gilt als sauber", "    if r.returncode != 0:\n        return b + [f\"git status gescheitert (unklar)", "    if False:\n        return b + [f\"git status gescheitert (unklar)"),
    ("pruefen ruft die ausgeführten Wege nicht auf", "            b += befunde_auswahl()", "            pass"),
    ("pruefen ruft R6 nicht auf", "            b += befunde_eingecheckt()", "            pass"),
]


def mutation():
    from concurrent.futures import ThreadPoolExecutor
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    kopf, _, rest = quelle.partition("\nMUTANTEN = [")
    td = tempfile.mkdtemp(prefix="_musik_inventar_mut_")
    env = dict(os.environ, LUXE_REPO=REPO)
    env.pop("LUXE_MUSIK_DIR", None)

    def lauf(i, text):
        d = os.path.join(td, f"m{i}")
        os.makedirs(d)
        p = os.path.join(d, "musik_inventar.py")
        open(p, "w", encoding="utf-8").write(text)
        c = subprocess.run([sys.executable, "-m", "py_compile", p], capture_output=True, text=True)
        if c.returncode != 0:
            return None, "kompiliert nicht: " + c.stderr.strip()[-160:]
        r = subprocess.run([sys.executable, p, "--selbsttest"], capture_output=True, text=True, env=env, timeout=300)
        return r.returncode, (r.stdout.strip().splitlines() or [""])[-1][:220]
    try:
        rc, zl = lauf("ohne", quelle)
        print(f"Kopie an anderem Pfad, unverändert: {'GRÜN' if rc == 0 else 'ROT'} — {zl}")
        if rc != 0:
            print("MUSIK-INVENTAR-MUTATION: ROT — schon die unveränderte Kopie besteht nicht")
            return 1
        auftraege, schlecht = [], []
        for i, (name, alt, neu) in enumerate(MUTANTEN):
            if kopf.count(alt) != 1:
                schlecht.append(f"{name}: Stelle kommt {kopf.count(alt)}× vor")
                continue
            auftraege.append((i, name, kopf.replace(alt, neu) + "\nMUTANTEN = [" + rest))
        with ThreadPoolExecutor(max_workers=4) as ex:
            erg = list(ex.map(lambda t: (t[1], lauf(t[0], t[2])), auftraege))
        for name, (rc, zl) in erg:
            gut = rc not in (0, None)
            print(f"  {'ROT (gut)      ' if gut else 'GRÜN (schlecht)' if rc == 0 else 'UNGÜLTIG       '} {name} — {zl[:150]}")
            if not gut:
                schlecht.append(name)
        if schlecht:
            print(f"MUSIK-INVENTAR-MUTATION: ROT — nicht erkannt/ungültig: {schlecht}")
            return 1
        print(f"MUSIK-INVENTAR-MUTATION: {len(erg)} von {len(MUTANTEN)} Mutanten rot (jede Regel wird vom Selbsttest gebraucht)")
        return 0
    finally:
        shutil.rmtree(td, ignore_errors=True)


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--mutation" in sys.argv:
        sys.exit(mutation())
    if "--rotation" in sys.argv:
        i = sys.argv.index("--rotation")
        sys.exit(rotation(int(sys.argv[i + 1]) if len(sys.argv) > i + 1 and sys.argv[i + 1].isdigit() else 300))
    sys.exit(pruefen())
