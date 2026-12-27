#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""termine_lauf_gegenprobe.py — Selbsttest für termine_lauf.py mit Gegenprobe je Schutzbedingung (27.12.2026).

  python3 automation/termine_lauf_gegenprobe.py [pfad/zu/termine_lauf.py]              # Fälle + Mutanten
  python3 automation/termine_lauf_gegenprobe.py [pfad] --nur-faelle
Jeder Mutant ist eine KOPIE an einem fremden Pfad, in der genau eine Schutzbedingung S1–S10 fehlt; die Fälle müssen ihn finden. Findet
ihn keiner, ist der Test blind → Exit 1. Kein Netz, keine Repo-Datei wird angefasst (eigenes Wegwerf-Repo je Lauf).
"""
import datetime as dt
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
T0 = dt.datetime(2027, 1, 2, 9, 0, tzinfo=dt.timezone.utc)
MIN = dt.timedelta(minutes=1)

ZAEHL = """import os,sys
d=os.path.dirname(os.path.abspath(__file__)); open(os.path.join(d,'rufe'),'a').write('x')
"""
SKRIPTE = {
    "gut.py": ZAEHL + "open(os.path.join(d,'ziel'),'w').write('1')\n",
    "luegt.py": ZAEHL + "print('fertig')\n",                                  # Exit 0, erreicht nichts
    "kaputt.py": ZAEHL + "sys.exit(7)\n",
    "misst.py": "import os,sys\nd=os.path.dirname(os.path.abspath(__file__)); sys.exit(0 if os.path.exists(os.path.join(d,'ziel')) else 1)\n",
    "langsam.py": ZAEHL + "import time,subprocess\nsubprocess.Popen([sys.executable,'-c','import time,sys;time.sleep(3);open(sys.argv[1],\"w\").write(\"1\")',os.path.join(d,'enkel')])\ntime.sleep(30)\n",
    "mittel.py": ZAEHL + "import time\ntime.sleep(4)\nopen(os.path.join(d,'ziel'),'w').write('1')\n",
    "x_ads_start.py": ZAEHL,
    "harmlos.py": ZAEHL + "URL='https://example.invalid/shopping/pay/payBalance'\n",   # Name unauffällig, Quelltext zahlt
    "cj_fulfill_engine.py": ZAEHL,
}


def eintrag(**k):
    e = {"id": "probe-eins", "titel": "Probe", "ab": "2027-01-02T08:00Z", "bis": "2027-01-10T08:00Z", "art": "befehl", "befehl": ["python3", "automation/gut.py"],
         "pruefen": ["python3", "automation/misst.py"], "hinweis": "h", "quelle": "q"}
    e.update(k)
    return {a: b for a, b in e.items() if b is not None}


class Welt:
    def __init__(self, skript, termine):
        self.d = tempfile.mkdtemp(prefix="termine_")
        self.a = os.path.join(self.d, "automation")
        os.makedirs(self.a)
        os.makedirs(os.path.join(self.d, "dropship"))
        for n, c in SKRIPTE.items():
            open(os.path.join(self.a, n), "w").write(c)
        self.liste = os.path.join(self.a, "termine.json")
        json.dump({"termine": termine}, open(self.liste, "w"))
        self.stand_pfad = os.path.join(self.d, "dropship", "_termine_stand.json")
        self.env = {**os.environ, "TERMINE_REPO": self.d, "TERMINE_LISTE": self.liste, "TERMINE_STAND": self.stand_pfad, "TERMINE_SPERRE": os.path.join(self.d, "sperre")}
        self.skript = skript
        spec = importlib.util.spec_from_file_location("tl_" + os.path.basename(self.d), skript)
        self.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.m)
        self.m.REPO, self.m.LISTE, self.m.STAND, self.m.SPERRE = self.d, self.liste, self.stand_pfad, os.path.join(self.d, "sperre")

    def lauf(self, minuten=0, **k):
        self.still(lambda: self.m.lauf(T0 + minuten * MIN, **k))

    def still(self, f):   # Ausgabe des Laufs (und seiner Kinder) wegwerfen
        sys.stdout.flush()
        alt, null = os.dup(1), os.open(os.devnull, os.O_WRONLY)
        os.dup2(null, 1)
        try:
            return f()
        finally:
            sys.stdout.flush()
            os.dup2(alt, 1)
            os.close(null)
            os.close(alt)

    def zeile(self, minuten=0):
        return self.m.zeile(T0 + minuten * MIN)

    def rufe(self):
        p = os.path.join(self.a, "rufe")
        return len(open(p).read()) if os.path.exists(p) else 0

    def s(self):
        return json.load(open(self.stand_pfad)).get("probe-eins", {}) if os.path.exists(self.stand_pfad) else {}

    def weg(self, name):
        p = os.path.join(self.a, name)
        if os.path.exists(p):
            os.remove(p)


def faelle(skript):
    f = []

    def ok(name, wahr):
        f.append((name, bool(wahr)))

    # Gutfall + S1
    w = Welt(skript, [eintrag()])
    w.lauf(-120)
    ok("vor «ab» läuft nichts", w.rufe() == 0 and not w.s())
    ok("vor «ab»: Zeile ohne Warnung, nennt den nächsten Termin", "⚠️" not in w.zeile(-120) and "probe-eins" in w.zeile(-120))
    w.lauf(0, trocken=True)
    ok("Trockenlauf führt nichts aus und schreibt nichts", w.rufe() == 0 and not os.path.exists(w.stand_pfad))
    w.lauf()
    ok("fällig: ausgeführt und gemessen erledigt", w.rufe() == 1 and w.s().get("erledigt") and "Messung danach" in w.s().get("beleg", ""))
    ok("erledigt: Zeile ohne Warnung", w.zeile() == "TERMINE: nichts fällig · kein weiterer Termin eingetragen")
    w.weg("ziel")
    w.lauf(600)
    ok("S1 nach Erfolg nie wieder, auch wenn die Messung später anders ausfällt", w.rufe() == 1)
    # S2
    w = Welt(skript, [eintrag()])
    open(os.path.join(w.a, "ziel"), "w").write("1")
    w.lauf()
    ok("S2 Ziel schon erreicht → erledigt ohne Befehl", w.rufe() == 0 and w.s().get("erledigt"))
    # S3 + S4
    w = Welt(skript, [eintrag(befehl=["python3", "automation/luegt.py"])])
    w.lauf()
    ok("S3 Exit 0 ohne Wirkung gilt nicht als erledigt", w.rufe() == 1 and not w.s().get("erledigt"))
    ok("ein Fehlversuch warnt noch nicht", "⚠️" not in w.zeile())
    w.lauf(30)
    ok("S4 Abstand: nach 30 min kein neuer Versuch", w.rufe() == 1)
    w.lauf(61)
    w.lauf(122)
    w.lauf(183)
    w.lauf(244)
    ok("S4 höchstens drei Versuche", w.rufe() == 3)
    ok("S4 danach ⚠️ GESCHEITERT", w.zeile(300).startswith("⚠️ TERMINE") and "GESCHEITERT probe-eins (3× versucht, Exit 0)" in w.zeile(300))
    w = Welt(skript, [eintrag(befehl=["python3", "automation/kaputt.py"])])
    w.lauf()
    ok("Exit-Code steht im Stand", w.s().get("exit") == 7)
    # S5: Lauf stirbt mittendrin
    w = Welt(skript, [eintrag()])
    json.dump({"probe-eins": {"laeuft": "2027-01-02T08:59Z"}}, open(w.stand_pfad, "w"))
    w.lauf()
    ok("S5 abgebrochener Lauf: sofort wieder dran", w.rufe() == 1 and w.s().get("erledigt") and w.s().get("abbrueche") == 1)
    w = Welt(skript, [eintrag()])
    json.dump({"probe-eins": {"laeuft": "2027-01-02T08:59Z", "abbrueche": 5}}, open(w.stand_pfad, "w"))
    w.lauf()
    w.lauf(200)
    ok("S5 nach dem sechsten Abbruch Schluss und ⚠️", w.rufe() == 0 and "6× abgebrochen" in w.zeile(200))
    # S6
    w = Welt(skript, [eintrag(bis="2027-01-02T08:30Z")])
    w.lauf()
    ok("S6 verfallen: nicht ausgeführt, gemeldet", w.rufe() == 0 and "VERFALLEN probe-eins" in w.zeile() and w.zeile().startswith("⚠️"))
    # Grenzen auf die Minute: genau «ab» und genau «bis» zählen noch, eine Minute daneben nicht
    for name, ab, bis, soll in (("genau «ab»", "2027-01-02T09:00Z", "2027-01-03T09:00Z", 1), ("eine Minute vor «ab»", "2027-01-02T09:01Z", "2027-01-03T09:00Z", 0),
                                ("genau «bis»", "2027-01-01T09:00Z", "2027-01-02T09:00Z", 1), ("eine Minute nach «bis»", "2027-01-01T09:00Z", "2027-01-02T08:59Z", 0)):
        g = Welt(skript, [eintrag(ab=ab, bis=bis)])
        g.lauf()
        ok(f"Grenze {name}: {'läuft' if soll else 'läuft nicht'}", g.rufe() == soll)
    g = Welt(skript, [eintrag(bis="2027-01-02T09:30Z", befehl=["python3", "automation/luegt.py"])])
    g.lauf()
    ok("S6 verfallen nach einem Versuch: die Zeile sagt nicht «nicht ausgeführt»", "1× versucht" in g.zeile(31) and "nicht ausgeführt" not in g.zeile(31))
    w.still(lambda: w.m.erledigt("probe-eins", "von Hand"))
    ok("S6 verfallener Termin lässt sich quittieren", "⚠️" not in w.zeile())
    # S7: Lauf per SIGKILL weg, sein Befehl lebt weiter → kein zweiter daneben
    jetzt = dt.datetime.now(dt.timezone.utc)
    frist = {"ab": (jetzt - 60 * MIN).strftime("%Y-%m-%dT%H:%MZ"), "bis": (jetzt + 6000 * MIN).strftime("%Y-%m-%dT%H:%MZ")}
    w = Welt(skript, [eintrag(befehl=["python3", "automation/mittel.py"], **frist)])
    p = subprocess.Popen([sys.executable, skript, "--lauf"], env=w.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(80):
        if w.rufe():
            break
        time.sleep(0.05)
    zweiter = subprocess.run([sys.executable, skript, "--lauf"], env=w.env, capture_output=True, text=True)
    ok("S7 zweiter Lauf neben dem ersten tut nichts", w.rufe() == 1 and "noch dabei" in zweiter.stdout)
    p.kill()
    p.wait()
    subprocess.run([sys.executable, skript, "--lauf"], env=w.env, capture_output=True)
    ok("S7 Lauf getötet, Befehl lebt noch → kein zweiter Befehl", w.rufe() == 1)
    time.sleep(4.2)
    subprocess.run([sys.executable, skript, "--lauf"], env=w.env, capture_output=True)
    ok("S7 danach: gemessen erledigt, Befehl lief genau einmal", w.rufe() == 1 and w.s().get("erledigt"))
    # S8
    w = Welt(skript, [eintrag(befehl=["python3", "automation/langsam.py"], zeitlimit_s=1)])
    t = time.time()
    w.lauf()
    dauer = time.time() - t
    time.sleep(3.2)
    ok("S8 Zeitlimit greift und wird vermerkt", dauer < 8 and w.s().get("exit") == "Zeitlimit")
    ok("S8 auch Enkelprozesse sind weg", not os.path.exists(os.path.join(w.a, "enkel")))
    # S9
    for name, inhalt in (("kaputtes JSON", "{kaputt"), ("falsche Form", "[]"), ("falsche Werte", '{"probe-fremd": "ja"}')):
        w = Welt(skript, [eintrag()])
        open(w.stand_pfad, "w").write(inhalt)
        r = subprocess.run([sys.executable, skript, "--lauf"], env=w.env, capture_output=True, text=True)
        z = subprocess.run([sys.executable, skript, "--zeile"], env=w.env, capture_output=True, text=True)
        ok(f"S9 Stand {name}: nichts ausgeführt, ⚠️ unklar, Datei unberührt",
           w.rufe() == 0 and "unklar" in r.stdout and z.stdout.startswith("⚠️ TERMINE: unklar") and open(w.stand_pfad).read() == inhalt)
    w = Welt(skript, [])
    os.remove(w.liste)
    z = subprocess.run([sys.executable, skript, "--zeile"], env=w.env, capture_output=True, text=True)
    ok("S9 Liste fehlt → ⚠️ unklar", z.stdout.startswith("⚠️ TERMINE: unklar"))
    # S10 + Formprüfung
    schlecht = {
        "S10 Werbe-Skript": eintrag(befehl=["python3", "automation/x_ads_start.py"]), "S10 Inhalt zahlt": eintrag(befehl=["python3", "automation/harmlos.py"]),
        "S10 Fulfill-Skript": eintrag(befehl=["python3", "automation/cj_fulfill_engine.py"]), "Zeitlimit als Text": eintrag(zeitlimit_s="lang"), "Befehl ohne Messung": eintrag(pruefen=None),
        "absoluter Pfad": eintrag(befehl=["python3", "/tmp/x.py"]), "Pfad aus dem Repo heraus": eintrag(befehl=["python3", "automation/../../x.py"]),
        "fremdes Programm": eintrag(befehl=["bash", "automation/gut.py"]), "Skript fehlt": eintrag(befehl=["python3", "automation/gibtsnicht.py"]),
        "ohne Fundstelle": eintrag(quelle=""), "bis vor ab": eintrag(bis="2027-01-01T00:00Z"), "Datum ohne Z": eintrag(ab="2027-01-02 08:00"),
        "Befehl als Text": eintrag(befehl="python3 automation/gut.py"), "Sitzung mit Befehl": eintrag(art="sitzung")}
    for name, e in schlecht.items():
        w = Welt(skript, [e])
        w.lauf()
        ok(f"ungültig ({name}): nie ausgeführt und ⚠️", w.rufe() == 0 and "ungültige" in w.zeile())
    w = Welt(skript, [eintrag(), eintrag(befehl=["python3", "automation/luegt.py"])])
    w.lauf()
    ok("doppelte id: nur der erste gilt, ⚠️", w.rufe() == 1 and "id doppelt" in w.zeile())
    # Sitzung/Betreiber
    w = Welt(skript, [eintrag(art="sitzung", befehl=None, pruefen=None), eintrag(id="probe-zwei", art="betreiber", titel="Einreichen", befehl=None, pruefen=None)])
    w.lauf()
    z = w.zeile()
    ok("Sitzung und Betreiber stehen mit ⚠️ da, Betreiber zuerst", z.startswith("⚠️ TERMINE: 2 offen") and 0 < z.find("Betreiber: Einreichen") < z.find("Sitzung: Probe"))
    ok("Quittung ohne Beleg wird abgelehnt", w.still(lambda: w.m.erledigt("probe-eins", " ")) == 2 and not w.s().get("erledigt"))
    w.still(lambda: w.m.erledigt("probe-eins", "Journal 02.01."))
    ok("Quittung wirkt nur auf ihren Termin", "Sitzung" not in w.zeile() and "Einreichen" in w.zeile())
    w = Welt(skript, [eintrag(art="sitzung", befehl=None)])
    w.lauf()
    ok("Sitzung mit Messung, nicht erfüllt → bleibt offen", "⚠️" in w.zeile() and w.s().get("gemessen"))
    open(os.path.join(w.a, "ziel"), "w").write("1")
    w.lauf(30)
    ok("Messabstand hält (30 min)", not w.s().get("erledigt"))
    w.lauf(181)
    ok("Sitzung mit Messung, erfüllt → von selbst erledigt", "⚠️" not in w.zeile(181) and w.s().get("erledigt"))
    # Aufseher tot
    w = Welt(skript, [eintrag()])
    ok("fälliger Befehl, 7 h nie versucht → ⚠️ Aufseher prüfen", "Aufseher prüfen" in w.zeile(360) and "⚠️" not in w.zeile(60))
    w = Welt(skript, [eintrag(befehl=["python3", "automation/luegt.py"])])
    w.lauf()
    ok("ein Versuch, danach 7 h Stille → ⚠️ Aufseher prüfen", "Aufseher prüfen" in w.zeile(420) and "⚠️" not in w.zeile(300))
    w = Welt(skript, [eintrag()])
    json.dump({"probe-eins": {"laeuft": "2027-01-02T09:00Z"}}, open(w.stand_pfad, "w"))
    ok("Befehl hängt seit 7 h → ⚠️ Aufseher prüfen", "Aufseher prüfen" in w.zeile(420) and "⚠️" not in w.zeile(30))
    # eine Zeile mit falschem Zeitlimit macht nicht die ganze Liste unlesbar
    w = Welt(skript, [eintrag(id="probe-null", zeitlimit_s="lang"), eintrag()])
    w.lauf()
    ok("ungültiger Nachbar hält den gültigen Termin nicht auf", w.s().get("erledigt"))
    # ein kaputter Termin hält die anderen nicht auf
    w = Welt(skript, [eintrag(id="probe-null", befehl=["python3", "automation/kaputt.py"], pruefen=["python3", "automation/kaputt.py"]), eintrag()])
    w.lauf()
    ok("Fehler in einem Termin hält den nächsten nicht auf", w.s().get("erledigt"))
    return f


MUTANTEN = [   # (Schutz, alt, neu)
    ("S1", '    if s.get("erledigt"):\n        return "erledigt"\n    if jetzt < ', '    if jetzt < '),
    ("S2", 'gemessen = e.get("pruefen") and ausfuehren(', 'gemessen = e["art"] != "befehl" and e.get("pruefen") and ausfuehren('),
    ("S3", "if danach == 0:", "if rc == 0:"),
    ("S4 Zahl", 's.get("versuche", 0) >= MAX_VERSUCHE or', "False or"),
    ("S4 Abstand", "dt.timedelta(minutes=ABSTAND_MIN)", "dt.timedelta(minutes=0)"),
    ("S5 wieder dran", 'if s.get("letzter") and not s.get("laeuft")', 'if s.get("laeuft") or s.get("letzter")'),
    ("S5 Deckel", 'if s["abbrueche"] >= MAX_ABBRUECHE:', "if False:"),
    ("S6", '    if jetzt > zeit(e["bis"]):\n        return "verfallen"\n', ""),
    ("S7 Sperre", "fcntl.LOCK_EX | fcntl.LOCK_NB", "fcntl.LOCK_SH | fcntl.LOCK_NB"),
    ("S7 Erbe", "pass_fds=tuple(erbe)", "pass_fds=()"),
    ("S8", "os.killpg(p.pid, signal.SIGKILL)", "p.kill()"),
    ("S9", '    except FileNotFoundError:\n        return {}\n    if not isinstance(s, dict)', '    except (FileNotFoundError, ValueError):\n        return {}\n    if not isinstance(s, dict)'),
    ("S9 Form", 'or not all(isinstance(v, dict) for v in s.values())', ""),
    ("S10", "if befehl and VERBOTEN.search", "if False and VERBOTEN.search"),
    ("S10 Inhalt", "        if tr:\n", "        if False:\n"),
    ("Grenze ab", 'if jetzt < zeit(e["ab"]):', 'if jetzt <= zeit(e["ab"]):'),
    ("Grenze bis", 'if jetzt > zeit(e["bis"]):', 'if jetzt >= zeit(e["bis"]):'),
    ("Stille", "elif jetzt - max(zeit(x)", "elif not s and jetzt - max(zeit(x)"),
]


def main(a):
    pos = [x for x in a if not x.startswith("--")]
    skript = os.path.abspath(pos[0]) if pos else os.path.join(HIER, "termine_lauf.py")
    tempfile.tempdir = tempfile.mkdtemp(prefix="termine_test_")   # alles Wegwerfbare liegt darunter
    try:
        erg = faelle(skript)
        rot = [n for n, o in erg if not o]
        for n in rot:
            print("ROT:", n)
        print(f"Fälle: {len(erg) - len(rot)}/{len(erg)} grün")
        if "--nur-faelle" in a:
            return 1 if rot else 0
        quelle, blind = open(skript, encoding="utf-8").read(), []
        for name, alt, neu in MUTANTEN:
            if quelle.count(alt) != 1:
                blind.append(f"{name}: Stelle {quelle.count(alt)}× gefunden (Mutant anpassen)")
                continue
            p = os.path.join(tempfile.mkdtemp(prefix="mutant_"), "termine_lauf.py")
            open(p, "w", encoding="utf-8").write(quelle.replace(alt, neu))
            try:
                gefunden = [n for n, o in faelle(p) if not o]
            except Exception as x:  # noqa: BLE001 — ein Absturz ist auch ein Fund
                gefunden = [f"Absturz {type(x).__name__}"]
            print(f"Mutant {name:<14} {'gefunden: ' + gefunden[0] if gefunden else 'ÜBERLEBT'}")
            if not gefunden:
                blind.append(name)
        for b in blind:
            print("BLIND:", b)
        print(f"SELBSTTEST {'OK' if not rot and not blind else 'FEHLER'} ({len(erg)} Fälle, {len(MUTANTEN) - len(blind)}/{len(MUTANTEN)} Mutanten gefunden)")
        return 1 if rot or blind else 0
    finally:
        shutil.rmtree(tempfile.tempdir, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
