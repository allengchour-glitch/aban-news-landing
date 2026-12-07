#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""taegliche_pruefungen.py — die Nur-lesen-Prüfungen der Aufgaben-Wellen vom 06./07.12.2026 an EINER Stelle (Aufseher, täglich).

WARUM: Jede behobene Klasse braucht einen Wächter, der auch NEUE Daten erfasst (Dauerauftrag 05.10.). Die Wellen haben fünf Prüfmodi gebaut
(Article-JSON-LD, Datenschutz-Kontaktsatz, Puppen/Kinderkanäle, Importer-Preisspanne, Uhren-Datenblatt) — keiner stand in einer Startliste
(«wer startet DICH?», Lehre 19.08.). Dieser Lauf startet sie, wertet nur Exit-Code und Schlusszeile aus und druckt EINE Zeile je Prüfung.
Er schreibt nichts in den Shop (jede Prüfung ist ein Lesemodus; der Selbsttest prüft, dass der Befehl den Lesemodus nennt und das Werkzeug existiert).
Einzige Schreibstelle: WEARABLE-BILDER legt neue Handles als Zeilen in dropship/_bild_heilversprechen_wearable.txt ab (Repo-Datei, DRY-Modus des Werkzeugs);
dafür bekommt jede Prüfung eine bereinigte Umgebung (`umgebung()`: SCHARF/LIVE/HEIL_* aus dem Aufseher fliegen raus, sonst schriebe ein vergessener Schalter).

  python3 tools/taegliche_pruefungen.py              alle Prüfungen (≈ 1 min); Exit 1, wenn eine Zeile mit ⚠️ beginnt
  python3 tools/taegliche_pruefungen.py --selbsttest Gegenprobe (kein Netz, schreibt nichts)

Auswertungsarten (Spalte «art»):
  exit     Exit 0 = ok, alles andere ⚠️
  puppen   Exit 0 = ok, 1 = «nur die Kollektion hinkt» (ok, Smart-Kollektionen brauchen Minuten), 2 = ⚠️
  zeile    die Ausgabe trägt «<NAME>: ok» und weder ⚠️ noch «unklar»
  info     nur eine Kennzahl (Uhren-Datenblatt), ⚠️ nur bei Exit ≠ 0
  heil     Wearable-Hauptbilder: Exit 0 UND eine «FERTIG: … Befunde 0»-Zeile = ok; Befunde > 0, Exit ≠ 0 (3 = Kandidatenliste unvollständig)
           oder keine FERTIG-Zeile («kein Shop-Token → No-op» ist KEIN Befund «sauber») = ⚠️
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
    # DRY ist der Standard des Werkzeugs; es schreibt nur Ledgerzeilen. Ein Treffer bleibt ⚠️, bis er gesichtet und per SCHARF/von Hand erledigt ist.
    ("WEARABLE-BILDER", ["python3", "automation/bild_heilversprechen.py"], "heil", "bild_heilversprechen.py"),
]
UMGEBUNG = {"WEARABLE-BILDER": {"HEIL_KANDIDATEN": "wearable"}}
ZEIT = 300  # Sekunden je Prüfung
ZEIT_JE = {"WEARABLE-BILDER": 600}  # Tesseract liest je neuem Handle bis zu mehrere Bilder
SCHALTER_RAUS = ("SCHARF", "LIVE", "DRY", "CAP")  # + alles mit Präfix HEIL_


def umgebung(name, basis):
    """Rein: Umgebung der Prüfung. Schreibschalter und HEIL_* des Aufsehers fliegen raus (ein vergessenes SCHARF=1 liesse das Werkzeug schreiben),
    danach kommen die eigenen Werte der Prüfung (z. B. HEIL_KANDIDATEN=wearable)."""
    env = {k: v for k, v in basis.items() if k not in SCHALTER_RAUS and not k.startswith("HEIL_")}
    env.update(UMGEBUNG.get(name, {}))
    return env


def letzte_zeile(out, n=170):
    zeilen = [z.strip() for z in (out or "").splitlines() if z.strip()]
    return (zeilen[-1] if zeilen else "(keine Ausgabe)")[:n]


def bewerte(name, art, rc, out):
    """(ok, text) — rein, ohne Prozess. ok False = ⚠️."""
    if rc is None:
        return False, "Zeitüberschreitung"
    if art == "exit":
        if rc == 0 and not (out or "").strip():
            return True, "still (der Wächter schweigt, wenn nichts zu melden ist)"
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
    if art == "heil":
        fertig = [z.strip() for z in (out or "").splitlines() if z.strip().startswith("FERTIG:")]
        if rc != 0:
            return False, letzte_zeile(out)           # Exit 3 = «Kandidatenliste unvollständig» (Tor gegen die Kollektion)
        if not fertig:
            return False, "keine FERTIG-Zeile (kein Token? Lauf unklar): " + letzte_zeile(out, 120)
        m = re.search(r"Befunde (\d+)", fertig[-1])
        if not m:
            return False, "FERTIG-Zeile ohne Befunde-Zahl: " + fertig[-1][:120]
        if int(m.group(1)) > 0:
            return False, (f"{m.group(1)} neue Wearable-Hauptbilder mit Mess-/Gesundheitsversprechen — erst sichten (Kontaktbogen), dann "
                           "HEIL_KANDIDATEN=wearable SCHARF=1 HEIL_HANDLES=… python3 automation/bild_heilversprechen.py; Bericht dropship/BILD-HEILVERSPRECHEN-WEARABLE.md")
        return True, fertig[-1][:160]
    return False, f"unbekannte Art {art}"


def _start(name, cmd):
    """Startet EINE Prüfung mit bereinigter Umgebung. (rc, Ausgabe); rc None = Zeitüberschreitung. Der Selbsttest ruft genau diese Funktion mit einem Probe-Befehl."""
    try:
        p = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=ZEIT_JE.get(name, ZEIT),
                           env=umgebung(name, dict(os.environ)))
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return None, ""


def lauf():
    schlecht = 0
    for name, cmd, art, _modus in PRUEFUNGEN:
        pfad = cmd[1]
        if not os.path.exists(os.path.join(REPO, pfad)):
            print(f"⚠️ {name}: Werkzeug fehlt ({pfad})")
            schlecht += 1
            continue
        rc, out = _start(name, cmd)
        ok, text = bewerte(name, art, rc, out)
        print(f"{'✅' if ok else '⚠️'} {name}: {text}")
        schlecht += 0 if ok else 1
    print(f"TÄGLICHE PRÜFUNGEN: {len(PRUEFUNGEN) - schlecht} von {len(PRUEFUNGEN)} in Ordnung")
    return 1 if schlecht else 0


def selbsttest():
    fehler = []
    zaehler = [0]

    def gleich(name, ist, soll):
        zaehler[0] += 1
        if ist != soll:
            fehler.append(f"{name}: {ist!r} ≠ {soll!r}")
    # Köder (müssen ⚠️ geben) und echte Fälle (dürfen nicht)
    gleich("exit 0", bewerte("A", "exit", 0, "alles gut\n")[0], True)
    gleich("exit 1 → ⚠️", bewerte("A", "exit", 1, "Befund\n")[0], False)
    gleich("exit 0 ohne Ausgabe = still sauber, sagt das", bewerte("A", "exit", 0, "")[1].startswith("still"), True)
    gleich("exit 1 ohne Ausgabe bleibt ⚠️", bewerte("A", "exit", 1, "")[0], False)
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
    # Wearable-Bilder (Art «heil»): jede Schutzbedingung hat einen Fall, in dem NUR sie entscheidet
    fertig0 = "Kandidaten offen: 0 (bereits geprüft 953)\nFERTIG: 0 geprüft · Befunde 0 · DRY · Wörter {} · Eimer-Etikette: 0x gewartet\n"
    gleich("heil sauber", bewerte("W", "heil", 0, fertig0)[0], True)
    gleich("heil Treffer → ⚠️", bewerte("W", "heil", 0, fertig0.replace("Befunde 0", "Befunde 2"))[0], False)
    gleich("heil Treffer zweistellig → ⚠️", bewerte("W", "heil", 0, fertig0.replace("Befunde 0", "Befunde 12"))[0], False)
    gleich("heil Exit 3 (Liste unvollständig) → ⚠️", bewerte("W", "heil", 3, "⛔ Kandidatenliste unvollständig (10 von 1053) — Abbruch\n")[0], False)
    gleich("heil ohne FERTIG-Zeile (kein Token) → ⚠️", bewerte("W", "heil", 0, "kein Shop-Token → No-op\n")[0], False)
    gleich("heil FERTIG ohne Zahl → ⚠️", bewerte("W", "heil", 0, "FERTIG: ?\n")[0], False)
    gleich("heil Zeitüberschreitung → ⚠️", bewerte("W", "heil", None, "")[0], False)
    gleich("heil Exit ≠ 0 trotz FERTIG → ⚠️", bewerte("W", "heil", 1, fertig0)[0], False)
    gleich("heil Exit 3 trotz FERTIG-Zeile → ⚠️ (nur der Exit-Code entscheidet)", bewerte("W", "heil", 3, fertig0)[0], False)
    # Umgebung: Schreibschalter und HEIL_* fliegen raus, die eigenen Werte kommen dazu, Fremdes bleibt
    roh = {"SCHARF": "1", "LIVE": "1", "DRY": "1", "CAP": "5", "HEIL_HANDLES": "x", "HEIL_LEDGER": "/tmp/x", "HEIL_KANDIDATEN": "andere", "PATH": "/usr/bin"}
    env = umgebung("WEARABLE-BILDER", roh)
    gleich("umgebung: SCHARF/LIVE/DRY/CAP raus", [k for k in ("SCHARF", "LIVE", "DRY", "CAP") if k in env], [])
    gleich("umgebung: fremde HEIL_* raus, eigener Wert gesetzt", sorted(k for k in env if k.startswith("HEIL_")), ["HEIL_KANDIDATEN"])
    gleich("umgebung: eigener Wert gewinnt", env.get("HEIL_KANDIDATEN"), "wearable")
    gleich("umgebung: PATH bleibt", env.get("PATH"), "/usr/bin")
    gleich("umgebung: Prüfung ohne eigene Werte bekommt keine HEIL_*", sorted(k for k in umgebung("ARTICLE-LD", roh) if k.startswith("HEIL_")), [])
    gleich("kein Eintrag setzt SCHARF/LIVE selbst", [n for n, w in UMGEBUNG.items() if set(w) & set(SCHALTER_RAUS)], [])
    # Echter Startweg (_start, den auch lauf() nimmt): ein Probe-Prozess meldet, was er von SCHARF/HEIL_* sieht — das fängt «umgebung() wird gar nicht benutzt»
    probe = ["python3", "-c", "import os; print(os.environ.get('SCHARF', '-'), os.environ.get('HEIL_HANDLES', '-'), os.environ.get('HEIL_KANDIDATEN', '-'))"]
    alt = {k: os.environ.get(k) for k in ("SCHARF", "HEIL_HANDLES")}
    os.environ["SCHARF"], os.environ["HEIL_HANDLES"] = "1", "x"
    try:
        rc, out = _start("WEARABLE-BILDER", probe)
    finally:
        for k, v in alt.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    gleich("Startweg: Probe-Prozess sieht kein SCHARF/HEIL_HANDLES, aber HEIL_KANDIDATEN", (rc, out.strip()), (0, "- - wearable"))
    # Jede Prüfung nennt ihren Lesemodus und das Werkzeug liegt im Repo (Umbenennung würde sonst still alles abschalten)
    for name, cmd, art, modus in PRUEFUNGEN:
        gleich(f"{name}: Lesemodus «{modus}» im Befehl", any(modus in teil for teil in cmd), True)
        gleich(f"{name}: Werkzeug vorhanden ({cmd[1]})", os.path.exists(os.path.join(REPO, cmd[1])), True)
    if fehler:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(fehler))
        return 1
    print(f"SELBSTTEST OK ({zaehler[0]} Prüfungen)")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selbsttest"]:
        sys.exit(selbsttest())
    if a:
        print("Unbekanntes Argument — nichts gestartet.", file=sys.stderr)
        sys.exit(2)
    sys.exit(lauf())
