"""Gegenprobe für die Eimer-Sonde + Wache (04.12.2026, Aufgabe #42): Phase (Neustart-Stoss / Dauerzustand), Urteil, Zeilenform (Rundlauf),
Wache («⚠️ EIMER» nur bei drei tiefen Messungen im DAUERZUSTAND, sonst Schweigen — Fälle in BEIDE Richtungen, auch an den Grenzen),
Verlauf kürzen, Aufruf von der Kommandozeile und Einbau im Aufseher.
Aufruf: python3 automation/test_eimer_probe.py   (Exit 0 = alle grün). Fasst weder Shopify noch die echte Verlaufsdatei an."""
import datetime as dt
import importlib.util
import os
import subprocess
import sys
import tempfile

REAL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("eimer_probe", os.path.join(REAL, "automation", "eimer_probe.py"))
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)

UTC = dt.timezone.utc
JETZT = dt.datetime(2026, 12, 4, 9, 0, 0, tzinfo=UTC)
ok = True


def pruefe(name, ist, soll):
    global ok
    gut = ist == soll
    ok &= gut
    print(f"  {'ok  ' if gut else 'FEHL'} {name}" + ("" if gut else f"\n        → {ist!r} ≠ {soll!r}"))


def zeile(minuten_vor_jetzt, up, med, namen=("preis_verlustschutz",), jetzt=JETZT):
    """Eine Verlaufszeile, gebaut mit der echten zeile_bauen (Rundlauf-Test)."""
    t = (jetzt - dt.timedelta(minutes=minuten_vor_jetzt)).strftime(p.ZEIT)
    return p.zeile_bauen(t, up, [med - 10, med, med + 10], 2000.0, list(namen), "test")[0] + "\n"


def ledger(zeilen):
    d = tempfile.mkdtemp(prefix="eimer_probe_test_")
    pfad = os.path.join(d, "verlauf.tsv")
    with open(pfad, "w", encoding="utf-8") as f:
        f.write(p.KOPF)
        f.writelines(zeilen)
    return pfad


def w(zeilen, jetzt=JETZT, **kw):
    return p.wache(ledger(zeilen), jetzt, **kw)


print("Phase und Urteil")
for up, soll in ((-1, "unbekannt"), (0, "NEUSTART-STOSS"), (14, "NEUSTART-STOSS"), (15, "anlaufend"), (29, "anlaufend"), (30, "DAUERZUSTAND"), (600, "DAUERZUSTAND")):
    pruefe(f"phase_von({up}) = {soll}", p.phase_von(up), soll)
for med, soll in ((1999, "frei"), (1000, "frei"), (999, "Etikette arbeitet (Boden)"), (400, "Etikette arbeitet (Boden)"), (399, "TIEF"), (40, "TIEF")):
    pruefe(f"urteil_von({med}) = {soll}", p.urteil_von(med), soll)

print("Zeilenform (Rundlauf)")
tsv, konsole = p.zeile_bauen("2026-12-04T09:00:00Z", 65, [100, 200, 300, 400], 2000.0, ["a", "b"], "vormittag dauer")
felder = tsv.split("\t")
pruefe("11 Felder", len(felder), 11)
pruefe("Phase im Feld 3", felder[2], "DAUERZUSTAND")
pruefe("Median = Wert an Stelle n//2 (300)", felder[4], "med300")
pruefe("Marke mit Leerzeichen bleibt ein Feld", felder[10], "vormittag dauer")
pruefe("keine Schreiber -> «-»", p.zeile_bauen("2026-12-04T09:00:00Z", 5, [1999.0], 2000.0, [], "")[0].split("\t")[9:], ["-", "-"])
pruefe("Konsolenzeile nennt Betriebszeit und Phase", ("up 65 min" in konsole, "DAUERZUSTAND" in konsole), (True, True))
pruefe("Rundlauf: wache liest die selbst gebaute Zeile", p.wache(ledger([zeile(40, 120, 100), zeile(20, 140, 90), zeile(1, 160, 80)]), JETZT) != "", True)

print("Wache — Alarm nur im Dauerzustand")
alarm = w([zeile(40, 120, 180, ("preis_verlustschutz", "kosten_neu_runner")), zeile(20, 140, 210, ("preis_verlustschutz",)), zeile(1, 160, 160, ("kategorien_verzeichnis",))])
pruefe("drei tiefe Dauerzustand-Messungen -> Alarm", alarm.startswith("⚠️ EIMER:"), True)
pruefe("Alarm nennt die drei Mediane", "180/210/160" in alarm, True)
pruefe("Alarm nennt Zeitfenster 08:20–08:59 (älteste bis jüngste Messung)", "08:20–08:59" in alarm, True)
pruefe("Alarm nennt die Schreiber aller drei Zeilen", all(n in alarm for n in ("preis_verlustschutz", "kosten_neu_runner", "kategorien_verzeichnis")), True)
pruefe("Alarm ist EINE Zeile", "\n" not in alarm, True)
pruefe("eine Messung >= 250 dazwischen -> still", w([zeile(40, 120, 180), zeile(20, 140, 260), zeile(1, 160, 160)]), "")
pruefe("Neustart-Stoss unter den letzten drei -> still", w([zeile(40, 5, 100), zeile(20, 45, 150), zeile(1, 65, 140)]), "")
pruefe("«anlaufend» unter den letzten drei -> still", w([zeile(40, 20, 100), zeile(20, 45, 150), zeile(1, 65, 140)]), "")
pruefe("nur die zwei jüngsten tief, die dritte frei -> still", w([zeile(40, 100, 900), zeile(20, 120, 150), zeile(1, 140, 140)]), "")
pruefe("vier Zeilen, die jüngste frei -> still", w([zeile(60, 100, 150), zeile(40, 120, 150), zeile(20, 140, 150), zeile(1, 160, 900)]), "")
pruefe("fünf Zeilen, die letzten drei tief -> Alarm", w([zeile(80, 100, 900), zeile(60, 120, 900), zeile(40, 140, 150), zeile(20, 160, 150), zeile(1, 180, 150)]).startswith("⚠️"), True)
pruefe("Unbekannte Betriebszeit (-1) zählt nie als Dauerzustand", w([zeile(40, -1, 100), zeile(20, -1, 100), zeile(1, -1, 100)]), "")

print("Wache — Grenzen")
pruefe("Median 250 = noch in Ordnung (Boden des Preislaufs)", w([zeile(40, 100, 250), zeile(20, 120, 250), zeile(1, 140, 250)]), "")
pruefe("Median 249 -> Alarm", w([zeile(40, 100, 249), zeile(20, 120, 249), zeile(1, 140, 249)]).startswith("⚠️"), True)
pruefe("Spanne genau 100 min -> Alarm", w([zeile(101, 100, 100), zeile(51, 150, 100), zeile(1, 200, 100)]).startswith("⚠️"), True)
pruefe("Spanne 101 min -> still", w([zeile(102, 100, 100), zeile(52, 150, 100), zeile(1, 200, 100)]), "")
pruefe("jüngste Zeile genau 45 min alt -> Alarm", w([zeile(85, 100, 100), zeile(65, 150, 100), zeile(45, 200, 100)]).startswith("⚠️"), True)
pruefe("jüngste Zeile 46 min alt -> still (veralteter Alarm verfällt)", w([zeile(86, 100, 100), zeile(66, 150, 100), zeile(46, 200, 100)]), "")
pruefe("Drei Messungen gestern, jetzt 24 h später -> still", w([zeile(1500, 100, 100), zeile(1480, 120, 100), zeile(1460, 140, 100)]), "")

print("Wache — kaputte oder fehlende Datei schweigt")
pruefe("Datei fehlt", p.wache(os.path.join(tempfile.mkdtemp(), "gibt_es_nicht.tsv"), JETZT), "")
pruefe("nur Kopfzeile", w([]), "")
pruefe("weniger als drei Zeilen", w([zeile(20, 120, 100), zeile(1, 140, 100)]), "")
pruefe("Müllzeilen werden übersprungen (kein Absturz, kein Alarm)", w(["foo\tbar\n", "\n", "x\ty\tz\tq\tmedabc\t1\t2\t3\t4\t5\n", "2026-13-99T00:00:00Z\ta\tb\tc\tmed1\td\te\tf\tg\th\n"]), "")
pruefe("Müll zwischen drei guten Zeilen stört nicht", w([zeile(40, 120, 100), "kaputt\n", zeile(20, 140, 100), zeile(1, 160, 100)]).startswith("⚠️"), True)

print("Verlauf kürzen")
d = tempfile.mkdtemp(prefix="eimer_probe_test_")
gross = os.path.join(d, "gross.tsv")
with open(gross, "w", encoding="utf-8") as f:
    f.write(p.KOPF)
    f.writelines(f"2026-12-04T00:00:00Z\tup1min\tNEUSTART-STOSS\tmin1\tmed{i}\tmax1\tvon2000\tTIEF\t0Skripte\t-\tx\n" for i in range(3100))
pruefe("über 3000 Zeilen -> gekürzt", p.ledger_kuerzen(gross), True)
zeilen = open(gross, encoding="utf-8").read().splitlines()
pruefe("danach Kopf + 2000 Zeilen", len(zeilen), 2001)
pruefe("Kopf bleibt erste Zeile", zeilen[0].startswith("# Zeit"), True)
pruefe("behalten werden die JÜNGSTEN (letzte = med3099)", zeilen[-1].split("\t")[4], "med3099")
pruefe("unter der Grenze -> nichts getan", p.ledger_kuerzen(ledger([zeile(1, 100, 100)])), False)
pruefe("fehlende Datei -> False, kein Absturz", p.ledger_kuerzen(os.path.join(d, "nix.tsv")), False)

print("Kommandozeile")
jetzt_echt = dt.datetime.now(UTC)
pfad = ledger([zeile(40, 120, 150, jetzt=jetzt_echt), zeile(20, 140, 150, jetzt=jetzt_echt), zeile(1, 160, 150, jetzt=jetzt_echt)])
env = dict(os.environ, EIMER_VERLAUF=pfad)
r = subprocess.run([sys.executable, os.path.join(REAL, "automation", "eimer_probe.py"), "--wache"], capture_output=True, text=True, env=env, timeout=30)
pruefe("--wache mit frischen tiefen Zeilen: Exit 0 und ⚠️-Zeile", (r.returncode, r.stdout.startswith("⚠️ EIMER:")), (0, True))
pfad2 = ledger([zeile(40, 120, 900, jetzt=jetzt_echt), zeile(20, 140, 900, jetzt=jetzt_echt), zeile(1, 160, 900, jetzt=jetzt_echt)])
r = subprocess.run([sys.executable, os.path.join(REAL, "automation", "eimer_probe.py"), "--wache"], capture_output=True, text=True, env=dict(os.environ, EIMER_VERLAUF=pfad2), timeout=30)
pruefe("--wache bei freiem Eimer: Exit 0 und KEINE Ausgabe", (r.returncode, r.stdout), (0, ""))
pruefe("--wache ohne Datei: Exit 0 und KEINE Ausgabe",
       (lambda x: (x.returncode, x.stdout))(subprocess.run([sys.executable, os.path.join(REAL, "automation", "eimer_probe.py"), "--wache"], capture_output=True, text=True,
                                                             env=dict(os.environ, EIMER_VERLAUF=os.path.join(d, "fehlt.tsv")), timeout=30)), (0, ""))

print("Einbau im Aufseher")
quelle = open(os.path.join(REAL, "automation", "fixer_keepalive.sh"), encoding="utf-8").read()
pruefe("Aufseher ruft die Messung (eimer_probe.py aufseher)", "eimer_probe.py aufseher" in quelle, True)
pruefe("Aufseher ruft die Wache (eimer_probe.py --wache)", "eimer_probe.py --wache" in quelle, True)
pruefe("Aufseher hat die 20-Minuten-Marke /tmp/eimer_probe.stamp", "/tmp/eimer_probe.stamp" in quelle, True)
zeilen_a = quelle.split("\n")
start = next(i for i, z in enumerate(zeilen_a) if z.startswith("while true; do"))
ende = max(i for i, z in enumerate(zeilen_a) if z == "done")
einbau = next((i for i, z in enumerate(zeilen_a) if "eimer_probe.py aufseher" in z), -1)
pruefe("Einbau steht INNERHALB der Hauptschleife (while … done)", start < einbau < ende, True)
r = subprocess.run(["bash", "-n", os.path.join(REAL, "automation", "fixer_keepalive.sh")], capture_output=True, text=True, timeout=60)
pruefe("bash -n fixer_keepalive.sh ohne Fehler", (r.returncode, r.stderr.strip()), (0, ""))

print("Ampel (betreiber_ampel.eimer_tief — damit die Meldung im Keepalive SICHTBAR wird)")
sys.path.insert(0, os.path.join(REAL, "automation"))
import importlib  # noqa: E402
b = importlib.import_module("betreiber_ampel")
alt_env = os.environ.get("EIMER_VERLAUF")


def ampel(pfad):
    os.environ["EIMER_VERLAUF"] = pfad
    try:
        return b.eimer_tief()
    finally:
        if alt_env is None:
            os.environ.pop("EIMER_VERLAUF", None)
        else:
            os.environ["EIMER_VERLAUF"] = alt_env


pruefe("frische tiefe Dauerzustand-Messungen -> Ampelteil «⚠️ EIMER:»",
       ampel(ledger([zeile(40, 120, 150, jetzt=jetzt_echt), zeile(20, 140, 150, jetzt=jetzt_echt), zeile(1, 160, 150, jetzt=jetzt_echt)])).startswith("⚠️ EIMER:"), True)
pruefe("freier Eimer -> still", ampel(ledger([zeile(40, 120, 900, jetzt=jetzt_echt), zeile(20, 140, 900, jetzt=jetzt_echt), zeile(1, 160, 900, jetzt=jetzt_echt)])), "")
pruefe("tief, aber Neustart-Stoss -> still", ampel(ledger([zeile(40, 2, 100, jetzt=jetzt_echt), zeile(20, 4, 100, jetzt=jetzt_echt), zeile(1, 6, 100, jetzt=jetzt_echt)])), "")
pruefe("Verlaufsdatei fehlt -> still", ampel(os.path.join(d, "gibt_es_nicht.tsv")), "")
quelle_a = open(os.path.join(REAL, "automation", "betreiber_ampel.py"), encoding="utf-8").read()
m = __import__("re").search(r"pruefungen = \(([^)]*)\)", quelle_a)
pruefe("eimer_tief steht in main().pruefungen (sonst schweigt die Meldung für immer)", bool(m) and "eimer_tief" in [x.strip() for x in m.group(1).split(",")], True)
pruefe("eimer_tief ist NICHT an den Token gebunden (liest nur eine Datei)", "eimer_tief" not in getattr(b, "MIT_TOKEN", ()) and "eimer_tief" not in str(getattr(b, "MIT_TOKEN", "")), True)

print("ALLE GRUEN" if ok else "FEHLSCHLAG")
sys.exit(0 if ok else 1)
