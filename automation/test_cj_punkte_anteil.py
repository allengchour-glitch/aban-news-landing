#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_cj_punkte_anteil.py — Gegenprobe des CJ-Punkte-Messgeräts (Verbesserung C6, 08.12.2026): Selbsttest am Original UND an einer Kopie an anderem Pfad,
danach die Mutationsprobe.

Die Mutationsprobe baut je Schutzbedingung eine KAPUTTE Kopie (ein Textersatz in einer Kopie von cj_punkte_anteil.py, nie im Original), lässt dort `--test` laufen und
verlangt ROT. Wird ein Mutant nicht rot, schützt der Selbsttest die Bedingung nicht («ÜBERLEBT»); findet der Ersatz seinen Anker nicht genau 1×, wurde der Quelltext
umgebaut und die Probe muss nachgezogen werden (ebenfalls Fehler — lieber ein lauter Kanarienvogel als eine Probe, die stillschweigend nichts mehr mutiert).
Das Messgerät selbst macht KEINEN CJ-Aufruf und liest nur lokale Logs; dieser Test auch nicht: alles läuft im Wegwerf-Verzeichnis mit Attrappenlogs (mit und ohne
Meldung 16900500, mit Tages- und Mitternachtswechsel), die echten Logs in /tmp werden nicht angefasst.
  python3 automation/test_cj_punkte_anteil.py      # Exit 0 = Original + Kopie grün und jeder Mutant rot (≈ 5 s)
"""
import os
import py_compile
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
MESSGERAET = "cj_punkte_anteil.py"

# (Name, Anker = EXAKT einmal im Quelltext, Ersatz)
MUTANTEN = [
    # ── 1. Gewicht und Gratis-Sonde (Sweep: 1 Sonde + 1 Abfrage + 1 Fracht je Handle = 20 Punkte ÷ 3 Aufrufe)
    ("Gewicht: der Sweep zählt wieder 10 je Aufruf", '("cj_versand_ch_sichtbar", SWEEP_GEWICHT),  # MUT gewicht', '("cj_versand_ch_sichtbar", 10),  # MUT gewicht'),
    ("Sonde kostet 10 statt 0 Punkte", "SONDE = 0        #", "SONDE = 10       #"),
    ("Mischpreis durch 2 statt 3 Aufrufe je Handle", "SWEEP_GEWICHT = (SONDE + ABFRAGE + FRACHT) / 3", "SWEEP_GEWICHT = (SONDE + ABFRAGE + FRACHT) / 2"),
    # ── 2. Schnitt = erste Meldung des UTC-Tages
    ("Schnitt = LETZTE statt erste Meldung", "erste = min(lis)", "erste = max(lis)"),
    ("Tagesfilter aus (Meldungen anderer Tage zählen)", "if t0 <= e < t0 + 86400]  # MUT tagesfilter", "if True]  # MUT tagesfilter"),
    ("Meldung gilt am Marker DAVOR statt am Folgemarker", "out += [(_zeit_nach(marke, ep), v) for v in offen]  # MUT folgemarker", "out += [(marke, v) for v in offen]  # MUT folgemarker"),
    ("Tageswechsel-Wache ausgebaut (23:59 wird 00:20 des nächsten Tages)", "if ep // 86400 != marke // 86400:  # MUT tageswechsel", "if False:  # MUT tageswechsel"),
    ("Zeitgrenze 45 min ausgebaut (Folgemarker nach der Pause datiert die Meldung)", "if not 0 <= ep - marke <= ZEIT_MAX_S:  # MUT zeit_max", "if False:  # MUT zeit_max"),
    ("Mitternachts-Rücksprung der Uhrzeit ausgebaut", "if t < uhr - 3600:  # MUT mitternacht", "if False:  # MUT mitternacht"),
    ("Meldung vor dem ersten datierten Marker wird datiert statt verworfen", "if m and marke is not None:", "if m:"),
    # ── 3. Topf und Nachfluss
    ("Fenster Topf/Nachfluss ausgebaut (beide zählen alles)", "if (von is not None and ep < von) or (bis is not None and ep >= bis):  # MUT fenster", "if False:  # MUT fenster"),
    ("Schnitt-Sekunde gehört zum Topf statt zum Nachfluss", "ep < von", "ep <= von"),
    ("Topf = Gesamtsumme statt Rest (Topf + Nachfluss ≠ Zeilensumme)", "return gesamt - nach, nach, bis  # MUT topf_rest", "return gesamt, nach, bis  # MUT topf_rest"),
    ("ohne Meldung wird trotzdem ein Nachfluss ausgewiesen", "if hz is None:  # MUT ohne_meldung", "if False:  # MUT ohne_meldung"),
    # ── 4. Zähler, Abweichung, Kapazität
    ("Zähler = kleinster statt grösster Wert", "letzte = max(lis, key=lambda x: (x[1], x[0]))", "letzte = min(lis)"),
    ("Zähler am Schnitt ist der letzte Wert", "return erste[0], erste[1], letzte[0], letzte[1]", "return erste[0], letzte[1], letzte[0], letzte[1]"),
    ("Abweichung mit falschem Vorzeichen", "{100 * (bis - hz[3]) / hz[3]:+.0f} %", "{100 * (hz[3] - bis) / hz[3]:+.0f} %"),
    ("Kapazität 2×Total fehlt in der Zeile", 'tb = f" von 2×Total {_k(2 * total)}" if total else ""   # MUT kapazitaet', 'tb = ""   # MUT kapazitaet'),
    # ── 5. Fangnetz und Grenzen des Messgeräts
    ("Fangnetz ausgebaut (ein Logfehler schluckt die ganze Zeile)", "except Exception as ex:  # noqa: BLE001 — Messzeile ohne Aktion: lieber sagen «unklar» als schweigen  # MUT fangnetz",
     "except ZeroDivisionError as ex:  # MUT fangnetz"),
    ("Netz/Prozess im Messgerät (kein CJ-Aufruf erlaubt)", "import calendar, collections, glob, os, re, sys, time", "import calendar, collections, glob, os, re, subprocess, sys, time"),
]


def kopie(wurzel, mutant=None):
    """Legt <wurzel>/automation/cj_punkte_anteil.py an (Kopie, ggf. mutiert). → (Pfad, Fehlertext|None)"""
    ordner = os.path.join(wurzel, "automation")
    os.makedirs(ordner)
    ziel = os.path.join(ordner, MESSGERAET)
    shutil.copy(os.path.join(HIER, MESSGERAET), ziel)
    if mutant:
        _, alt, neu = mutant
        src = open(ziel, encoding="utf-8").read()
        if src.count(alt) != 1:
            return None, f"Anker {alt[:60]!r} kommt {src.count(alt)}× vor (nicht genau 1×) — Mutationsprobe nachziehen"
        mutiert = src.replace(alt, neu, 1)
        try:
            compile(mutiert, "<mutant>", "exec")  # ein Mutant, der nur an einem Syntaxfehler stirbt, bewiese nichts
        except SyntaxError as ex:
            return None, f"Mutant ist kein gültiger Python-Code ({ex.msg}) — Ersatztext prüfen"
        open(ziel, "w", encoding="utf-8").write(mutiert)
    return ziel, None


def selbsttest(pfad):
    r = subprocess.run([sys.executable, pfad, "--test"], capture_output=True, text=True, timeout=120, cwd=os.path.dirname(pfad))
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    fehler, rot = [], []
    wurzel = tempfile.mkdtemp(prefix="cj_punkte_kopie_")
    try:
        for d in (MESSGERAET, os.path.basename(__file__)):
            try:
                py_compile.compile(os.path.join(HIER, d), cfile=os.path.join(wurzel, "pyc", d + "c"), doraise=True)  # Syntaxprüfung ohne Spuren im Repo
            except py_compile.PyCompileError as ex:
                fehler.append(f"Syntax {d}: {str(ex)[:160]}")
        rc, out = selbsttest(os.path.join(HIER, MESSGERAET))
        if rc != 0:
            fehler.append("Selbsttest am Original rot: " + out[-300:])
        pfad, f0 = kopie(os.path.join(wurzel, "gruen"))
        rc, out = selbsttest(pfad)
        if rc != 0:
            fehler.append("Selbsttest an der Kopie (anderer Pfad) rot — fest verdrahteter Pfad? " + out[-300:])
        for i, m in enumerate(MUTANTEN):
            pfad, f = kopie(os.path.join(wurzel, f"m{i}"), m)
            if f:
                fehler.append(f"Mutant «{m[0]}»: {f}")
                continue
            rc, out = selbsttest(pfad)
            if rc == 0:
                fehler.append(f"Mutant ÜBERLEBT: «{m[0]}» — der Selbsttest bleibt grün, obwohl die Bedingung fehlt")
            else:
                rot.append(m[0])
    finally:
        shutil.rmtree(wurzel, ignore_errors=True)
    if fehler:
        print("\n".join("  rot erkannt: " + n for n in rot))
        print("TEST FEHLER (cj_punkte_anteil):\n  " + "\n  ".join(fehler))
        print(f"MUTATIONSPROBE: {len(rot)} von {len(MUTANTEN)} Mutanten rot")
        return 1
    print(f"TEST OK (cj_punkte_anteil): Selbsttest am Original und an einer Kopie grün · MUTATIONSPROBE: {len(rot)} von {len(MUTANTEN)} Mutanten rot")
    return 0


if __name__ == "__main__":
    sys.exit(main())
