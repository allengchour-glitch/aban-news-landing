#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""aufseher_wahrheit_0812.py — Eigentests + Mutationsprobe der drei «Aufseher sagt die Wahrheit»-Änderungen vom 08.12.2026 (Bauer C3a).

ANLASS (Messrunde 08.12., dropship/automation-verbessern-0812/KRITIK-RANGLISTE.md, Rang 4, Befunde AR-05/AR-06): drei Zeilen des Aufsehers sagten nicht, was sie wussten.
  reel_kadenz_wache.py   «REEL-KADENZ: YouTube 23.6 h … 26.4 h (Takt 8 h)» stand vier Läufe lang OHNE Warnzeichen im Rauschen. Jetzt: «⚠️ » ab 2 × Takt (oder nie gepostet), «ℹ️ » dazwischen.
  reel_vorrat_wache.py   «Bedarf 12 h 5 ✓» stand auch bei 24-h-Ist unter Soll (80 von 120 Stunden), 14-mal sogar in einer ⚠️-Zeile. Jetzt: Haken nur bei erreichtem Soll UND ohne Warnung.
  lux_assistent.py       «ASSISTENT: Richtlinie nennt nicht mehr «7–14 Werktage»» in jedem Lauf seit 07.12. (die Druck-Lieferzeit lautet jetzt «7–14 oder 10–20 Werktage»).

  python3 automation/aufseher_wahrheit_0812.py --selbsttest    kein Netz, schreibt nur in ein tempfile-Verzeichnis; Exit 0 = alles wie erwartet, 1 = Befund

WAS DER SELBSTTEST TUT (Hausregel «Köder UND echter Fall» + Mutationsprobe):
  1. Kopie: die drei Dateien samt Helfern in ein Wegwerf-Verzeichnis (anderer Pfad — die Eigentests dürfen keinen festen Pfad voraussetzen).
  2. Kontrolle: der Eigentest jeder UNVERÄNDERTEN Kopie ist grün; eine NEUTRALE Änderung (angehängte Kommentarzeile) bleibt grün — sonst wäre «rot» in Schritt 3 kein Beweis.
     Dazu (08.12.2026, Prüfer-Mangel 3): der Kadenz-Eigentest ist auch OHNE librosa grün (find_spec-Attrappe «Paket nicht installiert», OHNE_LIBROSA) — er darf nicht davon abhängen, was in diesem Container installiert ist.
  3. Mutationsprobe: je Mutant EINE Schutzbedingung ausgebaut oder verfälscht (Muster steht genau 1× im Quelltext, der Mutant ist lauffähig); der Eigentest der Kopie MUSS rot werden.
     «Rot» heisst: eine PRÜFUNG schlägt an (Ausgabe «GESCHEITERT»/«❌»). Ein Absturz mit Traceback zählt NICHT (ein Mutant, der den Eigentest nur zum Stürzen bringt, beweist die Bedingung nicht;
     08.12.2026 eingebaut — alle 24 älteren Mutanten starben schon vorher an einer Prüfung; Kontrolle 3 prüft die Regel mit einem Absturz-Köder). Mutanten mit fünftem Eintrag True laufen unter der find_spec-Attrappe
     (Paket fehlt), sonst in der echten Umgebung.
     Ein überlebender Mutant heisst: diese Bedingung schützt kein Test — dann zuerst den Test ergänzen, nicht den Mutanten streichen.
Wer startet es: tools/taegliche_pruefungen.py (Aufseher, täglich), Eintrag «AUFSEHER-WAHRHEIT-TEST». Ändert jemand eine der drei Dateien so, dass ein Muster nicht mehr genau 1× steht,
meldet der Lauf «Muster steht n×» — dann das Muster hier nachziehen.

08.12.2026, Folgepunkt «Test-Lücken» (Prüfer-Mängel 3–5 zu reel_kadenz_wache.py): K11–K21 sind neu — unlesbarer Zeitstempel (K11/K12), Warnzeichen im Nachschub-Teil hebt den Präfix (K13–K15), Eigentest ohne librosa (K16/K17), eine stille Zeile bleibt still (K18),
die echte Zeile trägt Netz-Stand, Vorrat/Diagnose und Logs-Hinweis (K19–K21, Fall 40/41 über den echten Prozesslauf).
"""
import os
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
# Schlüssel → (Datei, Eigentest-Schalter)
DATEIEN = {"kadenz": ("reel_kadenz_wache.py", "--test"), "vorrat": ("reel_vorrat_wache.py", "--test"), "assistent": ("lux_assistent.py", "--selbsttest")}
HELFER = ("autopilot_takt.py", "bild_reel_auswahl.py")        # reel_vorrat_wache importiert beide
LIQUID = os.path.join("theme", "lux-assistent.liquid")        # lux_assistent.selbsttest liest den Quelltext des Assistenten
FRIST = 45                                                     # Sekunden je Eigentest (er dauert < 1 s; das Register bricht den ganzen Lauf nach 300 s ab)
# Umgebung OHNE librosa (Prüfer-Mangel 3, 08.12.2026): reel_kadenz_wache.nachschub_diagnose() fragt importlib.util.find_spec("librosa"). Ohne das Paket stand «librosa FEHLT …» in der Zeile, Fall 16/17 des
# Eigentests (erwartet genau «ready 2») scheiterten, und die Kontrolle unten meldete «unveränderte Kopie nicht grün» mit irreführender Ursache. Der Starter ersetzt find_spec für «librosa» durch «nicht da» und
# führt das Skript unverändert als __main__ aus (Aufruf: python3 -I -c OHNE_LIBROSA <skript> <schalter>; sys.argv[0] ist dann '-c', darum der Schnitt).
OHNE_LIBROSA = ("import importlib.util as u, runpy, sys\n"
                "echt = u.find_spec\n"
                "u.find_spec = lambda n, *a, **k: None if n.split('.')[0] == 'librosa' else echt(n, *a, **k)\n"
                "sys.argv = sys.argv[1:]\n"
                "runpy.run_path(sys.argv[0], run_name='__main__')\n")

# (Name, Schlüssel, Muster, Ersatz[, ohne_librosa]). Das Muster muss GENAU 1× im Quelltext der Datei stehen; ohne_librosa=True: der Eigentest läuft unter der find_spec-Attrappe (OHNE_LIBROSA).
MUTANTEN = [
    # --- REEL-KADENZ: Warnzeichen nach Schweregrad ---
    ("K1 Alarmstufe nie erreichbar (WARN_FAKTOR 99)", "kadenz", "WARN_FAKTOR = 2.0", "WARN_FAKTOR = 99.0"),
    ("K2 Alarm schon ab 1 × Takt (WARN_FAKTOR 1)", "kadenz", "WARN_FAKTOR = 2.0", "WARN_FAKTOR = 1.0"),
    ("K3 genau doppelter Takt schon Alarm (≥ statt >)", "kadenz", '("warn" if h > WARN_FAKTOR * takt else "info")', '("warn" if h >= WARN_FAKTOR * takt else "info")'),
    ("K4 «nie gepostet» nur Hinweis", "kadenz", 'zeilen.append((f"{k} nie{naechster}", "warn"))', 'zeilen.append((f"{k} nie{naechster}", "info"))'),
    ("K5 im Takt zählt als Hinweis (--alle trägt Zeichen)", "kadenz", 'if h > schwelle else "ok"', 'if h > schwelle else "info"'),
    ("K6 Vorlauf-Toleranz ignoriert (planmässige Lücke = Befund)", "kadenz", "if alle or h > schwelle:", "if alle or h > FAKTOR * takt:"),
    ("K7 Alarm-Zeichen fehlt", "kadenz", '        return "⚠️ "\n', '        return ""\n'),
    ("K8 Hinweis-Zeichen fehlt", "kadenz", '        return "ℹ️ "\n', '        return ""\n'),
    ("K9 schlimmster Kanal gewinnt nicht (Alarm nur, wenn ALLE Alarm)", "kadenz", 'if "warn" in s:', 'if s == {"warn"}:'),
    ("K10 Hinweisstufe verschluckt", "kadenz", 'if "info" in s:', "if False:"),
    # --- REEL-KADENZ, Prüfer-Mängel 3–5 (08.12.2026): unlesbarer Zeitstempel, Warnzeichen im Nachschub-Teil, Eigentest ohne librosa ---
    ("K11 «nie» nur bei leerem Zeitstempel (ein unlesbarer stürzt ab)", "kadenz", "if h is None:", "if not iso:"),
    ("K12 unlesbarer Zeitstempel wird nicht abgefangen (alter_h wirft)", "kadenz", "except ValueError:", "except KeyError:"),
    ("K13 Warnzeichen im Nachschub-Teil hebt den Präfix nicht", "kadenz", 'if "\\u26a0" in nachschub:', "if False:"),
    ("K14 Warnzeichen im Nachschub-Teil hebt nur auf die Hinweisstufe", "kadenz", 'stufen.append("warn")', 'stufen.append("info")'),
    ("K15 Präfix wird auch ohne Warnzeichen im Nachschub-Teil gehoben", "kadenz", 'if "\\u26a0" in nachschub:', "if True:"),
    ("K16 Fall 16 ohne librosa_da=True (Eigentest hängt am Container)", "kadenz", '"/nicht/da.log", librosa_da=True)', '"/nicht/da.log")', True),
    ("K17 Fall 17 ohne librosa_da=True (Eigentest hängt am Container)", "kadenz", '".gibtsnicht"), librosa_da=True)', '".gibtsnicht"))', True),
    ("K18 stille Zeile bleibt nicht still (Frühausstieg ausgebaut)", "kadenz", "if not st:", "if False:"),
    ("K19 Netz-Stand fehlt in der echten Zeile (Nachschub ohne bild_netze_zeile)", "kadenz", ' + " · " + bild_netze_zeile() + LOGS_HINWEIS', " + LOGS_HINWEIS"),
    ("K20 Vorrat/Diagnose fehlt in der echten Zeile (Nachschub ohne nachschub_diagnose)", "kadenz", 'nachschub = nachschub_diagnose(rows) + " · " + bild_netze_zeile()', "nachschub = bild_netze_zeile()"),
    ("K21 Logs-Hinweis fehlt in der echten Zeile", "kadenz", " + bild_netze_zeile() + LOGS_HINWEIS", " + bild_netze_zeile()"),
    # --- REEL-VORRAT: Haken nur dort, wo er stimmt ---
    ("V1 Haken ohne Soll-Prüfung", "vorrat", "haken = not warn and ist24 >= soll24", "haken = not warn"),
    ("V2 Haken auch in einer ⚠️-Zeile", "vorrat", "haken = not warn and ist24 >= soll24", "haken = ist24 >= soll24"),
    ("V3 Marker «unter 60 %» fehlt", "vorrat", 'if zu_wenig else ""', 'if False else ""'),
    ("V4 Verbrauchs-Alarm ausgebaut", "vorrat", "warn = fehl > 0 or zu_wenig", "warn = fehl > 0"),
    ("V5 Vorrats-Alarm ausgebaut", "vorrat", "warn = fehl > 0 or zu_wenig", "warn = zu_wenig"),
    ("V6 alter Haken hinter «Bedarf»", "vorrat", 'else " gedeckt" + (" (Planer)" if planer else "")', 'else " ✓" + (" (Planer)" if planer else "")'),
    ("V7 60-%-Schwelle auf 0 (nie warnen)", "vorrat", "MIN_ANTEIL = 0.6", "MIN_ANTEIL = 0.0"),
    # --- ASSISTENT: Doppelangabe der Druck-Lieferzeit ---
    ("L1 Richtlinien-Wendung zurück auf die Einzelangabe", "assistent", '("SHIPPING_POLICY", "7–14 oder 10–20 Werktage", "7–14 oder 10–20 Werktage"),',
     '("SHIPPING_POLICY", "7–14 Werktage", "7–14 oder 10–20 Werktage"),'),
    ("L2 «Personalisiert»-Antwort: falsche Wendung erwartet", "assistent", '("SHIPPING_POLICY", "7–14 oder 10–20 Werktage", "7–14 oder 10–20 Werktage"),',
     '("SHIPPING_POLICY", "7–14 oder 10–20 Werktage", "7–14 oder 10–25 Werktage"),'),
    ("L3 «Lieferzeit»-Antwort nicht mehr bewacht", "assistent", '    ("SHIPPING_POLICY", "7–14 oder 10–20 Werktage", "7–14 Werktage oder 10–20 Werktage"),\n', ""),
    ("L4 «Personalisiert»-Antwort nicht mehr bewacht", "assistent", '    ("SHIPPING_POLICY", "7–14 oder 10–20 Werktage", "7–14 oder 10–20 Werktage"),\n', ""),
    ("L5 gleiche Richtlinien-Meldung doppelt", "assistent", "if b not in befunde:", "if True:"),
    ("L6 Richtlinien-Prüfung ausgebaut", "assistent", 'if in_pol not in richtlinien.get(pol, ""):', "if False:"),
    ("L7 Antwort-Prüfung ausgebaut", "assistent", "if in_ant not in quelle_text:", "if False:"),
]


def umgebung(heim):
    """Schlanke Umgebung: kein Token, kein Netz-Schalter, kein Skript-Schalter des Aufsehers (SCHARF, LIVE, DRY …) kommt durch."""
    return {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": heim, "LANG": "C.UTF-8", "PYTHONIOENCODING": "utf-8"}


def kopieren(ziel):
    """Die drei Dateien + Helfer + Assistenten-Quelltext nach <ziel>/automation/ (anderer Pfad als das Repo)."""
    auto = os.path.join(ziel, "automation")
    os.makedirs(os.path.join(auto, "theme"))
    for f in [d for d, _ in DATEIEN.values()] + list(HELFER):
        shutil.copy2(os.path.join(HIER, f), os.path.join(auto, f))
    shutil.copy2(os.path.join(HIER, LIQUID), os.path.join(auto, LIQUID))
    return auto


def eigentest(auto, datei, schalter, heim, ohne_librosa=False):
    """(Exit-Code oder None bei Zeitüberschreitung, letzte Ausgabezeile, Absturz) des Eigentests einer Kopie; isolierter Modus, kein Skriptordner im Suchpfad.
    Absturz = die Ausgabe trägt einen Traceback (eine Ausnahme statt einer gescheiterten Prüfung). ohne_librosa: unter der find_spec-Attrappe OHNE_LIBROSA."""
    kommando = [sys.executable, "-I"] + (["-c", OHNE_LIBROSA] if ohne_librosa else []) + [os.path.join(auto, datei), schalter]
    try:
        r = subprocess.run(kommando, capture_output=True, text=True, timeout=FRIST, env=umgebung(heim), stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return None, f"Zeitüberschreitung > {FRIST} s", False
    ausgabe = r.stdout + r.stderr
    zeilen = ausgabe.strip().splitlines()
    return r.returncode, (zeilen[-1][:140] if zeilen else "(keine Ausgabe)"), "Traceback (most recent call last)" in ausgabe


def mutant(name, schluessel, muster, ersatz, ohne_librosa=False):
    """('tot'|'ueberlebt'|'fehler', Text): eine Kopie mit EINER Änderung; der Eigentest muss durch eine gescheiterte PRÜFUNG rot werden (kein Absturz). ohne_librosa: unter der find_spec-Attrappe."""
    datei, schalter = DATEIEN[schluessel]
    with tempfile.TemporaryDirectory(prefix="wahrheit_") as d:
        auto = kopieren(d)
        pfad = os.path.join(auto, datei)
        quelle = open(pfad, encoding="utf-8").read()
        n = quelle.count(muster)
        if n != 1:
            return "fehler", f"{name}: Muster steht {n}× in {datei} (muss genau 1× stehen) — Muster nachziehen"
        neu = quelle.replace(muster, ersatz)
        try:
            compile(neu, pfad, "exec")
        except SyntaxError as e:
            return "fehler", f"{name}: Mutant nicht lauffähig ({e.msg}, Zeile {e.lineno}) — kein gültiger Beweis"
        with open(pfad, "w", encoding="utf-8") as f:
            f.write(neu)
        rc, letzte, absturz = eigentest(auto, datei, schalter, d, ohne_librosa)
        if rc is None:
            return "fehler", f"{name}: {letzte}"
        if rc == 0:
            return "ueberlebt", f"{name}: ÜBERLEBT — der Eigentest von {datei} bleibt grün, die Bedingung ist ungeschützt"
        if absturz:
            return "fehler", f"{name}: Eigentest von {datei} STÜRZT AB (Exit {rc}, Traceback) statt dass eine Prüfung anschlägt — das beweist die Bedingung nicht: {letzte}"
        return "tot", f"{name}: rot (Exit {rc}): {letzte}"


def selbsttest():
    probleme, tot = [], 0
    # Kontrolle 1: unveränderte Kopie → grün (an einem anderen Pfad als das Repo)
    with tempfile.TemporaryDirectory(prefix="wahrheit_") as d:
        auto = kopieren(d)
        for schluessel, (datei, schalter) in DATEIEN.items():
            rc, letzte, _ = eigentest(auto, datei, schalter, d)
            if rc != 0:
                probleme.append(f"Kontrolle {datei}: Eigentest der unveränderten Kopie ist NICHT grün (Exit {rc}): {letzte}")
    # Kontrolle 2: neutrale Änderung → grün (sonst beweist «rot» nichts) — und zwar durch dieselbe Funktion mutant(), die unten die echten Mutanten auswertet:
    # ein Mutant ohne Wirkung MUSS als «ueberlebt» herauskommen, sonst würde die Auswertung jeden Mutanten «töten».
    # Für den Kadenz-Eigentest zusätzlich unter der find_spec-Attrappe (Prüfer-Mangel 3): er muss auch OHNE librosa grün sein, sonst hinge jedes «grün» an dem, was in diesem Container installiert ist —
    # und die Mutanten K16/K17, die dort laufen, wären «rot» aus dem falschen Grund.
    for schluessel, (datei, schalter) in DATEIEN.items():
        for ohne in ((False, True) if schluessel == "kadenz" else (False,)):
            art, text = mutant(f"N {datei} (neutral{', ohne librosa' if ohne else ''})", schluessel, "#!/usr/bin/env python3",
                               "#!/usr/bin/env python3\n# neutrale Änderung (Kontrolle der Mutationsprobe)", ohne)
            if art != "ueberlebt":
                probleme.append(f"Kontrolle neutral {datei}{' ohne librosa' if ohne else ''}: erwartet «überlebt» (grün), war «{art}» — {text}")
    # Kontrolle 3 (08.12.2026): ein Eigentest, der nur ABSTÜRZT, ist kein «rot» — mutant() muss ihn als Fehler melden und nicht als toten Mutanten zählen (Absturz-Köder: Ausnahme beim Laden der Kopie).
    art, text = mutant("N reel_kadenz_wache.py (Absturz-Köder)", "kadenz", "def nachschub_diagnose(", "raise RuntimeError('Absturz-Köder')\n\n\ndef nachschub_diagnose(")
    if art != "fehler" or "STÜRZT AB" not in text:
        probleme.append(f"Kontrolle Absturz: erwartet «fehler … STÜRZT AB» (ein Absturz beweist keine Bedingung), war «{art}» — {text}")
    if probleme:                     # ohne grüne Kontrolle ist jede Mutationsprobe wertlos
        print("\n".join("  " + p for p in probleme))
        print(f"AUFSEHER-WAHRHEIT: FEHLER — Kontrolle gescheitert ({len(probleme)}), Mutationsprobe nicht ausgewertet: {probleme[0][:110]}")
        return 1
    for m in MUTANTEN:
        art, text = mutant(*m)
        if art == "tot":
            tot += 1
        else:
            probleme.append(text)
    if probleme:
        print("\n".join("  " + p for p in probleme))
        print(f"AUFSEHER-WAHRHEIT: FEHLER — {tot} von {len(MUTANTEN)} Mutanten rot, {len(probleme)} Befund(e): {probleme[0][:110]}")
        return 1
    print(f"AUFSEHER-WAHRHEIT: ok — 3 Eigentests grün (Kopie an anderem Pfad), Kadenz auch ohne librosa grün, neutrale Änderung grün, {tot} von {len(MUTANTEN)} Mutanten rot")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selbsttest"]:
        sys.exit(selbsttest())
    print(__doc__)
    sys.exit(2)
