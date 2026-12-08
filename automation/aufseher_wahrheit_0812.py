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
  3. Mutationsprobe: je Mutant EINE Schutzbedingung ausgebaut oder verfälscht (Muster steht genau 1× im Quelltext, der Mutant ist lauffähig); der Eigentest der Kopie MUSS rot werden.
     Ein überlebender Mutant heisst: diese Bedingung schützt kein Test — dann zuerst den Test ergänzen, nicht den Mutanten streichen.
Wer startet es: tools/taegliche_pruefungen.py (Aufseher, täglich), Eintrag «AUFSEHER-WAHRHEIT-TEST». Ändert jemand eine der drei Dateien so, dass ein Muster nicht mehr genau 1× steht,
meldet der Lauf «Muster steht n×» — dann das Muster hier nachziehen.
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

# (Name, Schlüssel, Muster, Ersatz). Das Muster muss GENAU 1× im Quelltext der Datei stehen.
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
    # --- REEL-VORRAT: Haken nur dort, wo er stimmt ---
    ("V1 Haken ohne Soll-Prüfung", "vorrat", "haken = not warn and ist24 >= soll24", "haken = not warn"),
    ("V2 Haken auch in einer ⚠️-Zeile", "vorrat", "haken = not warn and ist24 >= soll24", "haken = ist24 >= soll24"),
    ("V3 Marker «unter 60 %» fehlt", "vorrat", 'if zu_wenig else ""', 'if False else ""'),
    ("V4 Verbrauchs-Alarm ausgebaut", "vorrat", "warn = fehl > 0 or zu_wenig", "warn = fehl > 0"),
    ("V5 Vorrats-Alarm ausgebaut", "vorrat", "warn = fehl > 0 or zu_wenig", "warn = zu_wenig"),
    ("V6 alter Haken hinter «Bedarf»", "vorrat", '(f" → Lücke {fehl}" if fehl else " gedeckt")', '(f" → Lücke {fehl}" if fehl else " ✓")'),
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


def eigentest(auto, datei, schalter, heim):
    """(Exit-Code oder None bei Zeitüberschreitung, letzte Ausgabezeile) des Eigentests einer Kopie; isolierter Modus, kein Skriptordner im Suchpfad."""
    try:
        r = subprocess.run([sys.executable, "-I", os.path.join(auto, datei), schalter], capture_output=True, text=True, timeout=FRIST,
                           env=umgebung(heim), stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return None, f"Zeitüberschreitung > {FRIST} s"
    zeilen = (r.stdout + r.stderr).strip().splitlines()
    return r.returncode, (zeilen[-1][:140] if zeilen else "(keine Ausgabe)")


def mutant(name, schluessel, muster, ersatz):
    """('tot'|'ueberlebt'|'fehler', Text): eine Kopie mit EINER Änderung; der Eigentest muss rot werden."""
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
        rc, letzte = eigentest(auto, datei, schalter, d)
        if rc is None:
            return "fehler", f"{name}: {letzte}"
        return ("tot", f"{name}: rot (Exit {rc})") if rc != 0 else ("ueberlebt", f"{name}: ÜBERLEBT — der Eigentest von {datei} bleibt grün, die Bedingung ist ungeschützt")


def selbsttest():
    probleme, tot = [], 0
    # Kontrolle 1: unveränderte Kopie → grün (an einem anderen Pfad als das Repo)
    with tempfile.TemporaryDirectory(prefix="wahrheit_") as d:
        auto = kopieren(d)
        for schluessel, (datei, schalter) in DATEIEN.items():
            rc, letzte = eigentest(auto, datei, schalter, d)
            if rc != 0:
                probleme.append(f"Kontrolle {datei}: Eigentest der unveränderten Kopie ist NICHT grün (Exit {rc}): {letzte}")
    # Kontrolle 2: neutrale Änderung → grün (sonst beweist «rot» nichts) — und zwar durch dieselbe Funktion mutant(), die unten die echten Mutanten auswertet:
    # ein Mutant ohne Wirkung MUSS als «ueberlebt» herauskommen, sonst würde die Auswertung jeden Mutanten «töten».
    for schluessel, (datei, schalter) in DATEIEN.items():
        art, text = mutant(f"N {datei} (neutral)", schluessel, "#!/usr/bin/env python3", "#!/usr/bin/env python3\n# neutrale Änderung (Kontrolle der Mutationsprobe)")
        if art != "ueberlebt":
            probleme.append(f"Kontrolle neutral {datei}: erwartet «überlebt» (grün), war «{art}» — {text}")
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
    print(f"AUFSEHER-WAHRHEIT: ok — 3 Eigentests grün (Kopie an anderem Pfad), neutrale Änderung grün, {tot} von {len(MUTANTEN)} Mutanten rot")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selbsttest"]:
        sys.exit(selbsttest())
    print(__doc__)
    sys.exit(2)
