#!/usr/bin/env python3
"""Mutationsprobe für automation/test_eimer_schreiber.py: Kopie der beteiligten Dateien in einen Wegwerf-Ordner, je Mutante EINE Änderung,
der Test muss ROT werden (Exit != 0); die unveränderte Kopie muss grün sein. Schreibt nichts ins Repo und nichts nach /tmp ausser dem Wegwerf-Ordner."""
import os, shutil, subprocess, sys, tempfile

REPO = "/home/user/aban-news-landing"
SCRATCH = os.environ.get("MUT_TMP") or tempfile.gettempdir()
DATEIEN = ["eimer_etikette.py", "snippet_rankende_seiten.py", "ch_lager_profil.py", "seo_autopilot.py", "headless_spiegel.py",
           "lux_assistent.py", "gruppenstempel_typ.py", "produkttyp_vereinheitlichen.py", "test_eimer_schreiber.py"]
VORHER = "dropship/alle-aufgaben-0612/eimer_schreiber_ohne_etikette/vorher.snippet_rankende_seiten.py"

SNIP_ALT = "        _nachlauf(j)   # Eimer-Etikette: erst NACH der Antwort (Schreibung ist durch), nie im Wiederhol-Zweig oben\n"
MUTANTEN = {
    "M01 Etikette: Boden-Vergleich >= -> >":            [("eimer_etikette.py", "avail >= BODEN", "avail > BODEN")],
    "M02 Etikette: Deckel min -> max":                  [("eimer_etikette.py", "min(DECKEL, max(1.0, (ZIEL - avail) / rate))", "max(DECKEL, max(1.0, (ZIEL - avail) / rate))")],
    "M03 Etikette: Mindestwartezeit max -> min":        [("eimer_etikette.py", "max(1.0, (ZIEL - avail) / rate)", "min(1.0, (ZIEL - avail) / rate)")],
    "M04 Etikette: rate<=0 -> rate<0 (Teilung durch 0)": [("eimer_etikette.py", "rate <= 0", "rate < 0")],
    "M05 Etikette: Nicht-dict-Schutz entfernt":         [("eimer_etikette.py", "if AUS or not isinstance(d, dict):", "if AUS:")],
    "M06 Etikette: Ziel 1000 -> 700":                   [("eimer_etikette.py", 'os.environ.get("EIMER_ZIEL", "1000")', 'os.environ.get("EIMER_ZIEL", "700")')],
    "M07 snippet: nachlauf-Zeile entfernt":             [("snippet_rankende_seiten.py", SNIP_ALT, "")],
    "M08 snippet: nachlauf auch im THROTTLED-Zweig":    [("snippet_rankende_seiten.py", SNIP_ALT, ""),
                                                          ("snippet_rankende_seiten.py", "        if 'errors' in j:\n            if any('hrottl'", "        _nachlauf(j)\n        if 'errors' in j:\n            if any('hrottl'")],
    "M09 snippet: Rueckfall-Import wirft statt no-op":  [("snippet_rankende_seiten.py", "    def _nachlauf(d):\n        return 0.0", "    def _nachlauf(d):\n        raise RuntimeError('x')")],
    "M10 ch_lager_profil.gql: nachlauf entfernt":       [("ch_lager_profil.py", "        nachlauf(d)\n        return d[\"data\"]", "        return d[\"data\"]")],
    "M11 seo_autopilot.gql: nachlauf entfernt":         [("seo_autopilot.py", "            nachlauf(j)\n", "")],
    "M12 lux_assistent._gql: anderer Helfer":           [("lux_assistent.py", "    from ch_lager_profil import gql\n    return gql", "    from seo_autopilot import gql as _x\n    return _x")],
    "M13 headless_spiegel: eigener gql statt lux":      [("headless_spiegel.py", "from lux_assistent import _gql", "from lux_assistent import _gql_eigen as _gql")],
    "M14 produkttyp_vereinheitlichen: anderer gql":     [("produkttyp_vereinheitlichen.py", "from seo_autopilot import gql", "from cj_stecker_pruefen import sgql as gql")],
}


def baue(mutationen):
    d = tempfile.mkdtemp(dir=SCRATCH, prefix="mut_")
    os.makedirs(f"{d}/automation")
    os.makedirs(f"{d}/dropship/alle-aufgaben-0612/eimer_schreiber_ohne_etikette")
    for f in DATEIEN:
        shutil.copy(f"{REPO}/automation/{f}", f"{d}/automation/{f}")
    shutil.copy(f"{REPO}/{VORHER}", f"{d}/{VORHER}")
    shutil.copytree(f"{REPO}/automation/data", f"{d}/automation/data")   # ch_lager_profil liest beim Import data/versand_transit_regel.json
    for datei, alt, neu in mutationen:
        p = f"{d}/automation/{datei}"
        t = open(p, encoding="utf-8").read()
        if t.count(alt) != 1:
            raise SystemExit(f"MUTANT UNGUELTIG: {datei}: {t.count(alt)}x gefunden fuer {alt[:60]!r}")
        open(p, "w", encoding="utf-8").write(t.replace(alt, neu))
    return d


def lauf(d):
    r = subprocess.run([sys.executable, f"{d}/automation/test_eimer_schreiber.py"], capture_output=True, text=True, timeout=180, cwd=d)
    return r.returncode, r.stdout.count("FEHL"), (r.stderr.strip().splitlines() or [""])[-1][:90]


def main():
    d = baue([])
    rc, fehl, err = lauf(d)
    print(f"BASIS (unveraenderte Kopie): Exit {rc}, {fehl} FEHL {err}")
    if rc != 0:
        print("Basis nicht gruen — Mutationsprobe wertlos"); return 2
    tot = 0
    for name, m in MUTANTEN.items():
        rc, fehl, err = lauf(baue(m))
        tot += rc != 0
        print(f"{'TOT   ' if rc != 0 else 'LEBT!!'} {name}: Exit {rc}, {fehl} FEHL-Zeilen {err}")
    print(f"\nMUTATIONSPROBE: {tot} von {len(MUTANTEN)} Mutanten erkannt")
    return 0 if tot == len(MUTANTEN) else 1


if __name__ == "__main__":
    sys.exit(main())
