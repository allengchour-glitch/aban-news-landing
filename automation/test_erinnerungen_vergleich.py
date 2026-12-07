"""Gegenprobe für tools/erinnerungen_vergleich.py (reminder_session_bindung, 06.12.2026).
Köder, die ausschlagen MÜSSEN (fehlende, abgeschaltete, an eine andere Sitzung gebundene, ID-abweichende, überfällige, neue ungesicherte Einträge, Sitzungsende mit
allen gekippt), Rauschen, das schweigen MUSS (fremde und abgeschaltete Einträge, gefeuerte Termine, Zustellfenster), Eingabefehler (Exit 2, nie «alles gut»),
Aufbau der echten Sicherung und eine Mutationsprobe: 15 absichtlich kaputt gemachte Fassungen des Werkzeugs müssen alle an mindestens einem Fall scheitern.
Der Fall «gefeuert und sichtbar» stammt aus einer Messung: am 07.12.2026 01:40:27Z feuerte die Erinnerung trig_014ZcYYJ…, get_trigger zeigte danach enabled=false, ended_reason=run_once_fired.
Aufruf: python3 automation/test_erinnerungen_vergleich.py   (Exit 0 = alles grün). Schreibt nur in Wegwerf-Ordner, nie in echte Dateien, fasst keine Plattform an."""
import contextlib
import importlib.util
import io
import os
import sys
import tempfile

REAL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUELLE = os.path.join(REAL, "tools", "erinnerungen_vergleich.py")
ECHTE_SICHERUNG = os.path.join(REAL, "dropship", "ERINNERUNGEN-SICHERUNG.tsv")

JETZT = "2026-12-06T23:55:00Z"
SITZ = "session_01TESTSITZUNGAAAAAAAAAAA"
ANDERE = "session_01ANDEREANDEREANDEREANDE"


def kid(tag):
    return "trig_" + (tag + "x" * 24)[:24]


A1, A2, A3, A4, R1, R2 = (kid(t) for t in ("A1", "A2", "A3", "A4", "R1", "R2"))
ZEILEN = [
    (A1, "einmal", "2026-12-07T01:40:00Z", "Erster Test Powerbank Lauf nach Punkte-Reset…"),
    (A2, "einmal", "2026-12-07T08:00:00Z", "Zweiter Test Meta-Anzeige"),
    (A3, "einmal", "2026-12-09T10:00:00Z", "Dritter Test Fortura-Antwort"),
    (A4, "einmal", "2027-01-28T07:30:00Z", "Vierter Test AHV-Aufstellung"),
    (R1, "cron", "25 */4 * * *", "Routine Verbesserungsrunde"),
    (R2, "cron", "CRON_TZ=Europe/Zurich 42 7-22/3 * * *", "Routine Zahlungswache"),
]
RAUSCHEN = [
    (kid("N1"), "true", "CRON_TZ=Europe/Zurich 16 7 * * *", "", "", "Fremde Routine ohne Sitzung"),
    (kid("N2"), "false", "2026-10-06T07:40:00Z", "", SITZ, "Altes abgeschaltetes Ding"),
    (kid("N3"), "false", "2026-11-10T09:30:00Z", "auto_disabled_session_gone", "", "Fremde tote Erinnerung"),
]


def lade(pfad, name):
    spec = importlib.util.spec_from_file_location(name, pfad)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def tsv_text(zeilen=ZEILEN, sitz=SITZ):
    t = "# Testsicherung\n" + (f"# SITZUNG: {sitz}\n" if sitz else "")
    return t + "".join("\t".join([i, typ, ter, n, "luxestyle-erinnerungen-sicherung-t1"]) + "\n" for i, typ, ter, n in zeilen)


def live(zeilen=ZEILEN):
    return [(i, "true", ter, "", SITZ, n) for i, typ, ter, n in zeilen]


def ohne(eintraege, *ids):
    return [e for e in eintraege if e[0] not in ids]


def aendere(eintraege, i, **kw):
    spalten = ["id", "enabled", "termin", "ended", "sitzung", "name"]
    ergebnis = []
    for e in eintraege:
        if e[0] == i:
            d = dict(zip(spalten, e))
            d.update(kw)
            e = tuple(d[s] for s in spalten)
        ergebnis.append(e)
    return ergebnis


def snap_text(eintraege):
    return "".join("\t".join(e) + "\n" for e in eintraege)


def lauf(m, tsv, snap, jetzt=JETZT, modus="--pruefen", stdin=None):
    d = tempfile.mkdtemp(prefix="erinn_test_")
    tp = os.path.join(d, "sicherung.tsv")
    sp = os.path.join(d, "auszug.tsv")
    open(tp, "w", encoding="utf-8").write(tsv)
    open(sp, "w", encoding="utf-8").write(snap)
    argv = [modus, sp if stdin is None else "-", "--jetzt", jetzt, "--sicherung", tp] if modus == "--pruefen" else [modus, "--jetzt", jetzt, "--sicherung", tp]
    out, err = io.StringIO(), io.StringIO()
    alt_stdin = sys.stdin
    try:
        if stdin is not None:
            sys.stdin = io.StringIO(stdin)
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                rc = m.main(argv)
            except SystemExit as e:
                rc = e.code
    finally:
        sys.stdin = alt_stdin
    return rc, out.getvalue(), err.getvalue()


def faelle(m, still=False):
    """Alle Fälle gegen das Modul m (echte oder absichtlich kaputt gemachte Fassung). Rückgabe: Liste der gescheiterten Fälle."""
    fehler = []

    def pruefe(name, bed, info=""):
        if not bed:
            fehler.append(name)
        if not still:
            print(f"  {'ok  ' if bed else 'FEHL'} {name}" + ("" if bed else f"\n        → {info}"))

    T = tsv_text()
    rc, out, _ = lauf(m, T, snap_text(live() + RAUSCHEN))
    pruefe("alles da, Rauschen (fremd/abgeschaltet) schweigt: Exit 0", rc == 0, (rc, out))
    pruefe("Satz «4 von 4 Einmal-Erinnerungen vorhanden» und «2 von 2 Routinen»", "4 von 4 Einmal-Erinnerungen vorhanden" in out and "2 von 2 Routinen" in out, out)

    rc, out, _ = lauf(m, T, snap_text(ohne(live(), A3)))
    pruefe("KÖDER fehlende Erinnerung: Exit 1, BEFUND FEHLT (1), 3 von 4", rc == 1 and "BEFUND FEHLT (1)" in out and A3 in out and "3 von 4" in out, (rc, out))

    rc, out, _ = lauf(m, T, snap_text(aendere(live(), A2, enabled="false", ended="auto_disabled_session_gone", sitzung="")))
    pruefe("KÖDER abgeschaltet mit auto_disabled_session_gone: Exit 1, BEFUND AUS", rc == 1 and "BEFUND AUS (1)" in out and "auto_disabled_session_gone" in out, (rc, out))

    rc, out, _ = lauf(m, T, snap_text(aendere(live(), A2, sitzung="")))
    pruefe("KÖDER Bindung verloren (Sitzung leer): Exit 1", rc == 1 and "NICHT AN DIE SITZUNG GEBUNDEN (1)" in out, (rc, out))
    rc, out, _ = lauf(m, T, snap_text(aendere(live(), A2, sitzung=ANDERE)))
    pruefe("KÖDER an andere Sitzung gebunden: Exit 1", rc == 1 and "NICHT AN DIE SITZUNG GEBUNDEN (1)" in out, (rc, out))

    rc, out, _ = lauf(m, T, snap_text(aendere(live(), A3, id=kid("A3NEU"))))
    pruefe("KÖDER gleiche Erinnerung, andere ID: Exit 1, ID ABWEICHEND statt FEHLT, trotzdem 4 von 4 gefunden",
           rc == 1 and "BEFUND ID ABWEICHEND (1)" in out and "BEFUND FEHLT" not in out and "4 von 4" in out, (rc, out))

    neu = live() + [(kid("Z9"), "true", "2026-12-20T08:00:00Z", "", SITZ, "Brandneue Erinnerung ohne Sicherung")]
    rc, out, _ = lauf(m, T, snap_text(neu))
    pruefe("KÖDER neue Erinnerung nicht gesichert: Exit 1, NEU NICHT GESICHERT", rc == 1 and "BEFUND NEU NICHT GESICHERT (1)" in out, (rc, out))

    rc, out, _ = lauf(m, T, snap_text(ohne(live(), A1)), jetzt="2026-12-07T05:00:00Z")
    pruefe("gefeuert (Termin vorbei, nicht mehr gelistet) ist kein Fehlen: Exit 0, 1 schon gefeuert, 3 von 3",
           rc == 0 and "1 schon gefeuert" in out and "3 von 3" in out and "BEFUND" not in out, (rc, out))

    rc, out, _ = lauf(m, T, snap_text(live()), jetzt="2026-12-07T09:00:00Z")
    pruefe("KÖDER Termin vor 7 h, noch nicht gefeuert: Exit 1, UEBERFAELLIG (1) (A1); A2 vor 1 h ist nur Hinweis",
           rc == 1 and "BEFUND UEBERFAELLIG (1)" in out and A1 in out.split("UEBERFAELLIG")[1], (rc, out))
    rc, out, _ = lauf(m, T, snap_text(live()), jetzt="2026-12-07T03:00:00Z")
    pruefe("Termin vor 1,3 h, wartet auf Zustellung: kein Befund (Exit 0)", rc == 0 and "wartet auf Zustellung" in out and "BEFUND" not in out, (rc, out))

    rc, out, _ = lauf(m, T, snap_text(aendere(live(), R1, enabled="false", ended="auto_disabled_session_gone", sitzung="")))
    pruefe("KÖDER Routine abgeschaltet: Exit 1, BEFUND AUS, 1 von 2 Routinen", rc == 1 and "BEFUND AUS (1)" in out and "1 von 2 Routinen" in out, (rc, out))

    alle = [(i, "false", ter, "auto_disabled_session_gone", "", n) for i, typ, ter, n in ZEILEN]
    rc, out, _ = lauf(m, T, snap_text(alle))
    pruefe("KÖDER Sitzungsende, alle gekippt: Exit 1, BEFUND AUS (6), 0 von 4 / 0 von 2", rc == 1 and "BEFUND AUS (6)" in out and "0 von 4" in out and "0 von 2" in out, (rc, out))

    rc, out, _ = lauf(m, T, snap_text(aendere(live(), A1, enabled="false", ended="auto_disabled_session_gone", sitzung="")), jetzt="2026-12-07T05:00:00Z")
    pruefe("KÖDER Termin vorbei, aber tot abgeschaltet (nicht gefeuert): Exit 1, BEFUND AUS, nicht als gefeuert versteckt", rc == 1 and "BEFUND AUS (1)" in out, (rc, out))

    rc, out, _ = lauf(m, T, snap_text(aendere(live(), A1, enabled="false", ended="run_once_fired")), jetzt="2026-12-07T05:00:00Z")
    pruefe("gefeuert und sichtbar (enabled=false, run_once_fired, gemessen 07.12.): kein Befund, zählt als gefeuert", rc == 0 and "1 schon gefeuert" in out and "3 von 3" in out and "BEFUND" not in out, (rc, out))
    rc, out, _ = lauf(m, T, snap_text(aendere(live(), A1, enabled="false", ended="")), jetzt="2026-12-07T05:00:00Z")
    pruefe("KÖDER Termin vorbei, abgeschaltet ohne Grund (nicht gefeuert): Exit 1, BEFUND AUS, nicht still als gefeuert verbucht", rc == 1 and "BEFUND AUS (1)" in out, (rc, out))

    rc, out, _ = lauf(m, T, "", )
    pruefe("Eingabefehler leerer Auszug: Exit 2", rc == 2, (rc, out))
    rc, out, err = lauf(m, T, "\t".join(live()[0][:5]) + "\n")
    pruefe("Eingabefehler 5 statt 6 Spalten: Exit 2", rc == 2 and "6 Tab-Spalten" in err, (rc, err))
    rc, out, _ = lauf(m, T, snap_text([("trig_zuKurz", "true", "x", "", SITZ, "y")]))
    pruefe("Eingabefehler kaputte ID im Auszug: Exit 2", rc == 2, (rc, out))
    rc, out, _ = lauf(m, T, snap_text(aendere(live(), A1, enabled="ja")))
    pruefe("Eingabefehler enabled ist nicht true/false: Exit 2", rc == 2, (rc, out))
    rc, out, _ = lauf(m, T.replace("Zweiter Test Meta-Anzeige", "Zweiter Test an wer@example.org"), snap_text(live()))
    pruefe("Eingabefehler Mailadresse in der Sicherung (öffentliches Repo): Exit 2", rc == 2, (rc, out))
    rc, out, _ = lauf(m, tsv_text(ZEILEN + [(A1, "einmal", "2026-12-30T08:00:00Z", "Doppelte ID")]), snap_text(live()))
    pruefe("Eingabefehler doppelte ID in der Sicherung: Exit 2", rc == 2, (rc, out))
    rc, out, _ = lauf(m, tsv_text(sitz=""), snap_text(live()))
    pruefe("Eingabefehler Sicherung ohne SITZUNG-Zeile: Exit 2", rc == 2, (rc, out))
    rc, out, _ = lauf(m, tsv_text([(A1, "einmal", "2026-13-45T25:00:00Z", "Kaputtes Datum")]), snap_text(live()))
    pruefe("Eingabefehler unmögliches Datum in der Sicherung: Exit 2", rc == 2, (rc, out))

    rc, out, _ = lauf(m, T, "", stdin=snap_text(live()))
    pruefe("Auszug über stdin (-): Exit 0", rc == 0 and "4 von 4" in out, (rc, out))

    rc, out, _ = lauf(m, T, "", modus="--erwartet")
    pruefe("--erwartet: 4 offene, Probe nennt spätesten Termin (A4) und erste Routine (R1), Exit 0",
           rc == 0 and "4 offene Einmal-Erinnerungen" in out and A4 in out and R1 in out and "Billige Probe" in out, (rc, out))
    rc, out, _ = lauf(m, T, "", modus="--erwartet", jetzt="2027-02-01T00:00:00Z")
    pruefe("--erwartet nach dem letzten Termin: «Keine offenen Einmal-Erinnerungen», Probe nennt weiter die Routine (R1), nicht A4, Exit 0",
           rc == 0 and "Keine offenen Einmal-Erinnerungen" in out and R1 in out and A4 not in out, (rc, out))

    # Aufbau der ECHTEN Sicherung (nur Form, keine Zahlen: die Liste wächst und wird nach dem Neuanlegen neu gefüllt)
    try:
        s = m.lade_sicherung(ECHTE_SICHERUNG)
        einmal = [z for z in s["zeilen"] if z["typ"] == "einmal"]
        cron = [z for z in s["zeilen"] if z["typ"] == "cron"]
        pruefe("echte Sicherung lädt, hat Einmal-Erinnerungen und Routinen, Termine aufsteigend, prompt_in zeigt auf die Notizen",
               len(einmal) > 0 and len(cron) > 0 and [z["termin"] for z in einmal] == sorted(z["termin"] for z in einmal)
               and all(z["notiz"].startswith("luxestyle-erinnerungen-sicherung-t") for z in s["zeilen"]), s["sitzung"])
    except Exception as e:  # noqa: BLE001
        pruefe("echte Sicherung lädt", False, repr(e))
    return fehler


# (Name, altes Muster — muss GENAU 1× im Werkzeug stehen, neues Muster)
MUTANTEN = [
    ("M1 FEHLT wird nie gemeldet", 'r["gefeuert" if faellig else "fehlt"].append(z)', 'r["gefeuert"].append(z)'),
    ("M2 abgeschaltete Einträge zählen als da", 'if not e["enabled"]:', "if False:"),
    ("M3 Sitzungsbindung wird nicht geprüft", 'if e["sitzung"] != sitz:', "if False:"),
    ("M4 ID-Abweichung wird nicht gemeldet", 'r["id_abweichend"].append((z, e))', "pass"),
    ("M5 neue ungesicherte Einträge werden nicht gemeldet", 'r["neu"].append(e)', "pass"),
    ("M6 Überfälligkeits-Schwelle 6000 h", "UEBERFAELLIG_STUNDEN = 6\n", "UEBERFAELLIG_STUNDEN = 6000\n"),
    ("M7 Exit-Code immer 0", "return 1 if probleme else 0", "return 0"),
    ("M8 leerer Auszug wird zugelassen", "if not eintraege:", "if False:"),
    ("M9 Mailadressen-Wache aus", 'if "@" in roh:', "if False:"),
    ("M10 nichts ist je fällig", 'faellig = z["typ"] == "einmal" and zeit(z["termin"]) <= jetzt', "faellig = False"),
    ("M11 jede ended_reason gilt als gefeuert (auto_disabled_session_gone versteckt)", 'if e["ended"] == GEFEUERT:', 'if e["ended"]:'),
    ("M15 sichtbare gefeuerte Erinnerungen werden als AUS gemeldet", 'GEFEUERT = "run_once_fired"', 'GEFEUERT = "nie"'),
    ("M12 doppelte ID in der Sicherung erlaubt", "if i in ids:", "if False:"),
    ("M13 SITZUNG-Zeile nicht verlangt", "if not SITZUNG_RE.match(sitzung):", "if False:"),
    ("M14 Überfälligkeit nie gemeldet", '"ueberfaellig" if std > UEBERFAELLIG_STUNDEN else "wartet"', '"wartet"'),
]


def mutationsprobe():
    quelle = open(QUELLE, encoding="utf-8").read()
    ueberlebt, kaputt = [], []
    for name, alt, neu in MUTANTEN:
        if quelle.count(alt) != 1:
            kaputt.append(f"{name}: Muster kommt {quelle.count(alt)}x vor (muss genau 1x vorkommen)")
            continue
        d = tempfile.mkdtemp(prefix="erinn_mutant_")
        pfad = os.path.join(d, "mutant.py")
        open(pfad, "w", encoding="utf-8").write(quelle.replace(alt, neu, 1))
        try:
            fehler = faelle(lade(pfad, "mutant"), still=True)
        except Exception as e:  # noqa: BLE001  (Absturz = Mutante getötet)
            fehler = [f"Absturz {type(e).__name__}"]
        print(f"  {'getötet  ' if fehler else 'ÜBERLEBT '} {name}" + (f"  ← {fehler[0][:70]}" if fehler else ""))
        if not fehler:
            ueberlebt.append(name)
    return not ueberlebt and not kaputt, ueberlebt + kaputt


if __name__ == "__main__":
    print("Fälle gegen das echte Werkzeug:")
    echt = lade(QUELLE, "erinnerungen_vergleich")
    gescheitert = faelle(echt)
    print("Mutationsprobe (jede Mutante muss an mindestens einem Fall scheitern):")
    ok_m, probleme = mutationsprobe()
    ok = not gescheitert and ok_m
    print(f"\n{'ALLES GRÜN' if ok else 'ROT'}: {len(gescheitert)} Fälle gescheitert, {len(MUTANTEN)} Mutanten, {len(probleme)} überlebt/kaputt")
    sys.exit(0 if ok else 1)
