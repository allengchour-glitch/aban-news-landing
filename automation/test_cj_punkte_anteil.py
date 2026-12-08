#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_cj_punkte_anteil.py — Gegenprobe des CJ-Punkte-Messgeräts (Verbesserung C6, 08.12.2026): Selbsttest am Original UND an einer Kopie an anderem Pfad
(auch aus einem fremden Arbeitsverzeichnis gestartet), danach die Mutationsprobe.

Die Mutationsprobe baut je Schutzbedingung eine KAPUTTE Kopie (ein Textersatz in einer Kopie von cj_punkte_anteil.py, nie im Original), lässt dort `--test` laufen und
verlangt ROT — und zwar durch eine PRÜFUNG des Selbsttests («AssertionError: …», mit sichtbarer Ursache), nicht durch einen Absturz irgendwo. Wird ein Mutant nicht rot,
schützt der Selbsttest die Bedingung nicht («ÜBERLEBT»); findet der Ersatz seinen Anker nicht genau 1×, wurde der Quelltext umgebaut und die Probe muss nachgezogen werden
(ebenfalls Fehler — lieber ein lauter Kanarienvogel als eine Probe, die stillschweigend nichts mehr mutiert).
Das Messgerät selbst macht KEINEN CJ-Aufruf und liest nur lokale Logs; dieser Test auch nicht: alles läuft im Wegwerf-Verzeichnis mit Attrappenlogs (mit und ohne
Meldung 16900500, mit Tages- und Mitternachtswechsel, Log-Ende ohne Folgemarker, Zeilen vor dem ersten Datum, Tabelle 2 h über die letzte Meldung hinaus), die echten Logs
in /tmp werden nicht angefasst.
  python3 automation/test_cj_punkte_anteil.py             # Exit 0 = Original + Kopie grün und jeder Mutant rot (≈ 3 s)
  python3 automation/test_cj_punkte_anteil.py --ursachen  # zusätzlich je Mutant die Prüfung, die ihn erkannt hat
"""
import concurrent.futures
import os
import py_compile
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
MESSGERAET = "cj_punkte_anteil.py"

TF = "if t0 <= e < t0 + 86400]  # MUT tagesfilter"
FE = "if (von is not None and ep < von) or (bis is not None and ep >= bis):  # MUT fenster"
SF = "if (von is not None and ep < von) or (bis is not None and ep >= bis):  # MUT sweep_fenster"
EOF_ = "out += [(_zeit_nach(marke, mt), v) for v in offen]"
SL = "if abstand is None or abstand >= SONDE_LUECKE_S:  # MUT sonde_luecke"
MI = "if t < uhr - 3600:  # MUT mitternacht"
ZL = "letzte = max(lis, key=lambda x: (x[1], x[0]))"
FZ = "return hz[2] + 1  # MUT fenster_ende"
TR = "return gesamt - nach - danach, nach, danach, bis  # MUT topf_rest"
DA = "if danach:  # MUT danach"

# (Name, Anker = EXAKT einmal im Quelltext, Ersatz)
MUTANTEN = [
    # ── 1. Gewicht und Gratis-Sonde (Sweep: 1 Sonde + 1 Abfrage + 1 Fracht je Handle = 20 Punkte ÷ 3 Aufrufe)
    ("Gewicht: der Sweep zählt wieder 10 je Aufruf", '("cj_versand_ch_sichtbar", SWEEP_GEWICHT),  # MUT gewicht', '("cj_versand_ch_sichtbar", 10),  # MUT gewicht'),
    ("Sonde kostet 10 statt 0 Punkte", "SONDE = 0        #", "SONDE = 10       #"),
    ("Mischpreis durch 2 statt 3 Aufrufe je Handle", "SWEEP_GEWICHT = (SONDE + ABFRAGE + FRACHT) / 3", "SWEEP_GEWICHT = (SONDE + ABFRAGE + FRACHT) / 2"),
    # ── 2. Log-Leser: Schnitt = erste Meldung des UTC-Tages, Zeit der Meldung, Zähler
    ("Schnitt = LETZTE statt erste Meldung", "erste = min(lis)", "erste = max(lis)"),
    ("Tagesfilter aus (Meldungen anderer Tage zählen)", TF, "if True]  # MUT tagesfilter"),
    ("Tagesfilter ohne Obergrenze (Meldung von MORGEN zählt heute)", TF, "if t0 <= e]  # MUT tagesfilter"),
    ("Tagesfilter ohne Untergrenze (Meldung von GESTERN zählt heute)", TF, "if e < t0 + 86400]  # MUT tagesfilter"),
    ("Meldung gilt am Marker DAVOR statt am Folgemarker", "out += [(_zeit_nach(marke, ep), v) for v in offen]  # MUT folgemarker", "out += [(marke, v) for v in offen]  # MUT folgemarker"),
    ("Tageswechsel-Wache ausgebaut (23:59 wird 00:20 des nächsten Tages)", "if ep // 86400 != marke // 86400:  # MUT tageswechsel", "if False:  # MUT tageswechsel"),
    ("Zeitgrenze 45 min ausgebaut (Folgemarker nach der Pause datiert die Meldung)", "if not 0 <= ep - marke <= ZEIT_MAX_S:  # MUT zeit_max", "if False:  # MUT zeit_max"),
    ("Mitternachts-Rücksprung der Uhrzeit ausgebaut", MI, "if False:  # MUT mitternacht"),
    ("Rücksprung-Toleranz 0 (jeder kleine Rücksprung, z. B. −23 s, gilt als Mitternacht)", MI, "if t < uhr:  # MUT mitternacht"),
    ("Meldung vor dem ersten datierten Marker wird datiert statt verworfen", "if m and marke is not None:", "if m:"),
    ("Zeilen vor dem ersten datierten Marker werden ausgewertet (Uhrzeit ohne Datum)", "elif tag0 is not None:  # MUT erster_marker", "elif True:  # MUT erster_marker"),
    ("Log-Ende ohne Folgemarker: Meldung verworfen", EOF_, "out += []"),
    ("Log-Ende ohne Folgemarker: Meldung am Marker davor statt zur Änderungszeit", EOF_, "out += [(marke, v) for v in offen]"),
    ("Log-Ende ohne Folgemarker: Änderungszeit ohne Zeitgrenze", EOF_, "out += [(mt, v) for v in offen]"),
    ("Zähler = Meldung mit der spätesten Zeit statt dem grössten Wert", ZL, "letzte = max(lis, key=lambda x: (x[0], x[1]))"),
    ("Zähler = kleinster statt grösster Wert", ZL, "letzte = min(lis)"),
    ("Zähler am Schnitt ist der letzte Wert", "return erste[0], erste[1], letzte[0], letzte[1]", "return erste[0], letzte[1], letzte[0], letzte[1]"),
    # ── 3. Tabelle: Topf, Nachfluss (bis zur letzten Zähler-Meldung), danach
    ("Fenster Topf/Nachfluss ausgebaut (beide zählen alles)", FE, "if False:  # MUT fenster"),
    ("Schnitt-Sekunde gehört zum Topf statt zum Nachfluss", FE, "if (von is not None and ep <= von) or (bis is not None and ep >= bis):  # MUT fenster"),
    ("Sekunde nach der letzten Meldung gehört noch zum Nachfluss", FE, "if (von is not None and ep < von) or (bis is not None and ep > bis):  # MUT fenster"),
    ("Zeile ohne lesbare Epoche zählt im Fenster", "continue  # MUT epoche", "pass  # MUT epoche"),
    ("Nachfluss läuft bis zum Ende der Tabelle statt bis zur letzten Zähler-Meldung", FZ, "return 10 ** 12  # MUT fenster_ende"),
    ("Nachfluss endet eine Sekunde zu früh (Sekunde der letzten Meldung fehlt)", FZ, "return hz[2]  # MUT fenster_ende"),
    ("Topf = Gesamtsumme statt Rest", TR, "return gesamt, nach, danach, bis  # MUT topf_rest"),
    ("Topf ohne Abzug von danach (Topf + Nachfluss + danach ≠ Zeilensumme)", TR, "return gesamt - nach, nach, danach, bis  # MUT topf_rest"),
    ("Sweep-Seiten ohne Takt fehlen im Topf", "gesamt = sum(rechnen(zl, sweep_fehler)[0].values())", "gesamt = sum(rechnen(zl, 0)[0].values())"),
    ("Sweep-Seiten ohne Takt zählen auch im Nachfluss", "nach = sum(rechnen(zl, 0, von=hz[0], bis=ende)[0].values())", "nach = sum(rechnen(zl, sweep_fehler, von=hz[0], bis=ende)[0].values())"),
    ("danach zählt ab dem Schnitt statt ab der letzten Meldung (doppelt gezählt)", "danach = sum(rechnen(zl, 0, von=ende)[0].values())", "danach = sum(rechnen(zl, 0, von=hz[0])[0].values())"),
    ("Tabelle gegen Zähler läuft bis zum Tabellenende statt bis zur letzten Meldung", "bis = sum(rechnen(zl, 0, bis=ende)[0].values())", "bis = sum(rechnen(zl, 0)[0].values())"),
    # ── 4. Zeile: Text, danach, Abweichung, Kapazität
    ("ohne Meldung wird trotzdem ein Nachfluss ausgewiesen", "if hz is None:  # MUT ohne_meldung", "if False:  # MUT ohne_meldung"),
    ("Nachfluss ohne «bis hh:mm» (Ende des Fensters nicht genannt)", ' bis {hm(hz[2])} (Zähler +{_k(hz[3] - hz[1])})"  # MUT nachfluss_bis', ' (Zähler +{_k(hz[3] - hz[1])})"  # MUT nachfluss_bis'),
    ("danach wird nie ausgewiesen", DA, "if False:  # MUT danach"),
    ("danach wird auch bei 0 ausgewiesen", DA, "if True:  # MUT danach"),
    ("Abweichung mit falschem Vorzeichen", "{100 * (bis - hz[3]) / hz[3]:+.0f} %", "{100 * (hz[3] - bis) / hz[3]:+.0f} %"),
    ("Kapazität 2×Total fehlt in der Zeile", 'tb = f" von 2×Total {_k(2 * total)}" if total else ""   # MUT kapazitaet', 'tb = ""   # MUT kapazitaet'),
    # ── 5. Bericht
    ("Bericht: Nachfluss ohne Fenster-Ende (Tabelle bis «jetzt» gegen Zähler bis zur letzten Meldung)", '("Nachfluss", hz[0], fenster_ende(hz), hz[2])', '("Nachfluss", hz[0], None, hz[2])'),
    ("Bericht: Faktor mit dem Zählerstand statt mit dem Zuwachs", "{s / zuwachs:.1f}", "{s / hz[3]:.1f}"),
    ("Bericht: Faktor auch ohne Zuwachs (Division durch 0)", 'if zuwachs > 0 else "")  # MUT bericht_faktor', 'if True else "")  # MUT bericht_faktor'),
    ("Bericht: Sweep-Seiten ohne Takt zählen in jedem Block", 'sweeps if name == "Topf" else 0', "sweeps"),
    ("Bericht: leerer Block danach wird ausgegeben", 'if name == "danach" and not n:', "if False:"),
    ("Bericht: Auslastung gegen Total statt gegen 2×Total", "{100 * hz[3] / (2 * total):.0f} % der Kapazität", "{100 * hz[3] / total:.0f} % der Kapazität"),
    ("Bericht: Handles = alle kurzen Aufrufe (nicht ÷ 3)", "punkte = kurz / 3 * HANDLE_PUNKTE  # MUT handle_drittel", "punkte = kurz * HANDLE_PUNKTE  # MUT handle_drittel"),
    # ── 6. Sweep-Gegenprobe (Abstand zum vorigen Sweep-Aufruf: ≥ 14 s = gratis Sonde der Wartschleife)
    ("Sweep-Gegenprobe zählt alle Skripte", 'if not t[1].startswith("cj_versand_ch_sichtbar"):  # MUT sweep_name', 'if not t[1].startswith("cj_"):  # MUT sweep_name'),
    ("Sweep-Gegenprobe: Aufrufe anderer Skripte verkürzen den Abstand", "continue  # MUT sweep_skip", "vor = ep; continue  # MUT sweep_skip"),
    ("Sweep-Gegenprobe: Zeile ohne lesbare Epoche zählt", "continue  # MUT sweep_epoche", "pass  # MUT sweep_epoche"),
    ("Sweep-Gegenprobe: Abstand nur innerhalb des Fensters (Aufruf VOR dem Fenster vergessen)", "abstand = None if vor is None else ep - vor  # MUT sweep_abstand",
     "abstand = None if (vor is None or (von is not None and vor < von)) else ep - vor  # MUT sweep_abstand"),
    ("Sweep-Gegenprobe: Fenster ausgebaut", SF, "if False:  # MUT sweep_fenster"),
    ("Sweep-Gegenprobe: Schnitt-Sekunde gehört nicht zum Fenster", SF, "if (von is not None and ep <= von) or (bis is not None and ep >= bis):  # MUT sweep_fenster"),
    ("Sweep-Gegenprobe: Fenster-Ende gehört noch zum Fenster", SF, "if (von is not None and ep < von) or (bis is not None and ep > bis):  # MUT sweep_fenster"),
    ("Sweep-Gegenprobe: Sondenschleife erst ab 15 s", "SONDE_LUECKE_S = 14  #", "SONDE_LUECKE_S = 15  #"),
    ("Sweep-Gegenprobe: Sondenschleife schon ab 13 s", "SONDE_LUECKE_S = 14  #", "SONDE_LUECKE_S = 13  #"),
    ("Sweep-Gegenprobe: genau 14 s zählt noch als Handle-Aufruf", SL, "if abstand is None or abstand > SONDE_LUECKE_S:  # MUT sonde_luecke"),
    ("Sweep-Gegenprobe: der erste Aufruf (Sonde ohne Vorgänger) zählt als Handle-Aufruf", SL, "if abstand is not None and abstand >= SONDE_LUECKE_S:  # MUT sonde_luecke"),
    # ── 7. Fangnetz und Grenzen des Messgeräts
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


def selbsttest(pfad, cwd=None):
    r = subprocess.run([sys.executable, "-B", pfad, "--test"], capture_output=True, text=True, timeout=120, cwd=cwd or os.path.dirname(pfad))
    return r.returncode, (r.stdout + r.stderr).strip()


def ursache(out):
    """→ (True, «AssertionError: …») wenn eine PRÜFUNG des Selbsttests angeschlagen hat; sonst (False, letzte Zeile) = Absturz an anderer Stelle."""
    for zeile in out.splitlines():
        if zeile.startswith("AssertionError"):
            return True, zeile[:230]
    zeilen = out.splitlines()
    return False, (zeilen[-1] if zeilen else "(keine Ausgabe)")[:230]


def probe(i, m, wurzel):
    """Ein Mutant: → (Nummer, Name, Fehlertext|None, Ursache)"""
    pfad, f = kopie(os.path.join(wurzel, f"m{i}"), m)
    if f:
        return i, m[0], f"Mutant «{m[0]}»: {f}", ""
    rc, out = selbsttest(pfad)
    if rc == 0:
        return i, m[0], f"Mutant ÜBERLEBT: «{m[0]}» — der Selbsttest bleibt grün, obwohl die Bedingung fehlt", ""
    pruefung, text = ursache(out)
    if not pruefung:
        return i, m[0], f"Mutant «{m[0]}» ist rot durch einen ABSTURZ statt durch eine Prüfung ({text}) — den Selbsttest absturzsicher machen", text
    return i, m[0], None, text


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
        rc, out = selbsttest(pfad, cwd="/")
        if rc != 0:
            fehler.append("Selbsttest an der Kopie, aus einem fremden Arbeitsverzeichnis gestartet, rot — Pfad relativ zum Arbeitsverzeichnis? " + out[-300:])
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            ergebnisse = sorted(ex.map(lambda im: probe(im[0], im[1], wurzel), enumerate(MUTANTEN)))
        for i, name, fehltext, text in ergebnisse:
            if fehltext:
                fehler.append(fehltext)
            else:
                rot.append((name, text))
    finally:
        shutil.rmtree(wurzel, ignore_errors=True)
    if "--ursachen" in sys.argv:
        print("\n".join(f"  rot: {n}\n       ← {t}" for n, t in rot))
    if fehler:
        print("TEST FEHLER (cj_punkte_anteil):\n  " + "\n  ".join(fehler))
        print(f"MUTATIONSPROBE: {len(rot)} von {len(MUTANTEN)} Mutanten rot durch eine Prüfung")
        return 1
    print(f"TEST OK (cj_punkte_anteil): Selbsttest am Original und an einer Kopie grün · MUTATIONSPROBE: {len(rot)} von {len(MUTANTEN)} Mutanten rot, jeder durch eine Prüfung")
    return 0


if __name__ == "__main__":
    sys.exit(main())
