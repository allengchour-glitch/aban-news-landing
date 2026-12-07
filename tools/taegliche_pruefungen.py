#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""taegliche_pruefungen.py — die Nur-lesen-Prüfungen der Aufgaben-Wellen vom 06./07.12.2026 an EINER Stelle (Aufseher, täglich).

WARUM: Jede behobene Klasse braucht einen Wächter, der auch NEUE Daten erfasst (Dauerauftrag 05.10.). Die Wellen haben fünf Prüfmodi gebaut
(Article-JSON-LD, Datenschutz-Kontaktsatz, Puppen/Kinderkanäle, Importer-Preisspanne, Uhren-Datenblatt) — keiner stand in einer Startliste
(«wer startet DICH?», Lehre 19.08.). Dieser Lauf startet sie, wertet nur Exit-Code und Schlusszeile aus und druckt EINE Zeile je Prüfung.
Er schreibt nichts (jede Prüfung ist ein Lesemodus; der Selbsttest prüft, dass der Befehl den Lesemodus nennt und das Werkzeug existiert).

  python3 tools/taegliche_pruefungen.py              alle Prüfungen (≈ 1 min); Exit 1, wenn eine Zeile mit ⚠️ beginnt
  python3 tools/taegliche_pruefungen.py --selbsttest Gegenprobe (kein Netz, schreibt nichts)

Auswertungsarten (Spalte «art»):
  exit     Exit 0 = ok, alles andere ⚠️
  puppen   Exit 0 = ok, 1 = «nur die Kollektion hinkt» (ok, Smart-Kollektionen brauchen Minuten), 2 = ⚠️
  zeile    die Ausgabe trägt «<NAME>: ok» und weder ⚠️ noch «unklar»
  info     nur eine Kennzahl (Uhren-Datenblatt), ⚠️ nur bei Exit ≠ 0
"""
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NODE = "/opt/node22/bin/node"

# (Name, Befehl relativ zum Repo, Art, Lesemodus-Merkmal im Befehl)
PRUEFUNGEN = [
    ("ARTICLE-LD", ["python3", "automation/ratgeber_article_ld_streichen.py", "--pruefen"], "exit", "--pruefen"),
    ("DATENSCHUTZ-KONTAKT", ["python3", "dropship/alle-aufgaben-0612/datenschutz_kontaktabsatz/kontaktabsatz_streichen.py", "--pruefen"], "zeile", "--pruefen"),
    ("PUPPEN-KINDERKANAL", ["python3", "automation/kinder_erwachsenenpuppen_0612.py", "--pruefen"], "puppen", "--pruefen"),
    ("PREISSPANNE-FILTER", [NODE, "automation/cj_preis_spanne_test.mjs"], "exit", "_test.mjs"),
    ("UHREN-DATENBLATT", ["python3", "automation/uhren_specs_vorn.py", "--fortschritt"], "info", "--fortschritt"),
]
ZEIT = 300  # Sekunden je Prüfung


def letzte_zeile(out, n=170):
    zeilen = [z.strip() for z in (out or "").splitlines() if z.strip()]
    return (zeilen[-1] if zeilen else "(keine Ausgabe)")[:n]


def bewerte(name, art, rc, out):
    """(ok, text) — rein, ohne Prozess. ok False = ⚠️."""
    if rc is None:
        return False, "Zeitüberschreitung"
    if art == "exit":
        return rc == 0, letzte_zeile(out)
    if art == "puppen":
        if rc == 0:
            return True, letzte_zeile(out)
        if rc == 1:
            return True, "nur die Kollektion hinkt (Smart-Kollektion zieht nach)"
        return False, letzte_zeile(out)
    if art == "zeile":
        ok = bool(re.search(re.escape(name) + r":\s*ok", out or "")) and "⚠️" not in (out or "") and "unklar" not in (out or "")
        return ok, letzte_zeile(out)
    if art == "info":
        if rc != 0:
            return False, letzte_zeile(out)
        erste = [z.strip() for z in (out or "").splitlines() if z.strip()]
        return True, (erste[0] if erste else "(keine Ausgabe)")[:200]
    return False, f"unbekannte Art {art}"


def lauf():
    schlecht = 0
    for name, cmd, art, _modus in PRUEFUNGEN:
        pfad = cmd[1]
        if not os.path.exists(os.path.join(REPO, pfad)):
            print(f"⚠️ {name}: Werkzeug fehlt ({pfad})")
            schlecht += 1
            continue
        try:
            p = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=ZEIT)
            rc, out = p.returncode, (p.stdout or "") + (p.stderr or "")
        except subprocess.TimeoutExpired:
            rc, out = None, ""
        ok, text = bewerte(name, art, rc, out)
        print(f"{'✅' if ok else '⚠️'} {name}: {text}")
        schlecht += 0 if ok else 1
    print(f"TÄGLICHE PRÜFUNGEN: {len(PRUEFUNGEN) - schlecht} von {len(PRUEFUNGEN)} in Ordnung")
    return 1 if schlecht else 0


def selbsttest():
    fehler = []

    def gleich(name, ist, soll):
        if ist != soll:
            fehler.append(f"{name}: {ist!r} ≠ {soll!r}")
    # Köder (müssen ⚠️ geben) und echte Fälle (dürfen nicht)
    gleich("exit 0", bewerte("A", "exit", 0, "alles gut\n")[0], True)
    gleich("exit 1 → ⚠️", bewerte("A", "exit", 1, "Befund\n")[0], False)
    gleich("Zeitüberschreitung → ⚠️", bewerte("A", "exit", None, "")[0], False)
    gleich("puppen 0", bewerte("P", "puppen", 0, "SAUBER ✓\n")[0], True)
    gleich("puppen 1 (Kollektion hinkt) bleibt ok", bewerte("P", "puppen", 1, "x\n")[0], True)
    gleich("puppen 2 → ⚠️", bewerte("P", "puppen", 2, "Kinder-Tags\n")[0], False)
    gleich("zeile ok", bewerte("DATENSCHUTZ-KONTAKT", "zeile", 0, "DATENSCHUTZ-KONTAKT: ok (DE+FR)\n")[0], True)
    gleich("zeile ⚠️", bewerte("DATENSCHUTZ-KONTAKT", "zeile", 0, "DATENSCHUTZ-KONTAKT: ⚠️ leere Telefonangabe\n")[0], False)
    gleich("zeile unklar", bewerte("DATENSCHUTZ-KONTAKT", "zeile", 0, "DATENSCHUTZ-KONTAKT: unklar (Abruf)\n")[0], False)
    gleich("zeile fremde Ausgabe", bewerte("DATENSCHUTZ-KONTAKT", "zeile", 0, "Traceback\n")[0], False)
    gleich("info ok", bewerte("U", "info", 0, "Faktenblock «Uhren»: ohne Block 2151 (72.0 %)\n")[0], True)
    gleich("info Exit ≠ 0 → ⚠️", bewerte("U", "info", 1, "Fehler\n")[0], False)
    gleich("unbekannte Art → ⚠️", bewerte("X", "gibtsnicht", 0, "")[0], False)
    gleich("letzte Zeile", letzte_zeile("a\n\nb  \n"), "b")
    # Jede Prüfung nennt ihren Lesemodus und das Werkzeug liegt im Repo (Umbenennung würde sonst still alles abschalten)
    for name, cmd, art, modus in PRUEFUNGEN:
        gleich(f"{name}: Lesemodus «{modus}» im Befehl", any(modus in teil for teil in cmd), True)
        gleich(f"{name}: Werkzeug vorhanden ({cmd[1]})", os.path.exists(os.path.join(REPO, cmd[1])), True)
    if fehler:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(fehler))
        return 1
    print(f"SELBSTTEST OK ({14 + 2 * len(PRUEFUNGEN)} Prüfungen)")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selbsttest"]:
        sys.exit(selbsttest())
    if a:
        print("Unbekanntes Argument — nichts gestartet.", file=sys.stderr)
        sys.exit(2)
    sys.exit(lauf())
