#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""datei_gewicht_wache.py — keine Datei in git darf die GitHub-Grenze von 100 MiB erreichen (02.12.2026).

ANLASS: Der Preislauf (mindest_stueckgewinn.py) hängt jede Preisanhebung an dropship/_mindest_stueckgewinn.tsv an. GEMESSEN 02.12. 16:39 UTC: 53,8 MB,
+2,4 MB/h — gegen Mittag des 03.12. hätte GitHub JEDEN Push abgelehnt (Autocommit, Turn-Ende, Neustart-Sicherung). Aufgefallen ist es nur an der
Push-Warnung «File … is 51.43 MB»; der Aufseher kannte keine Dateigrösse. Hausregel 05.10.: jede behobene Klasse = Regel + Wächter, der auch NEUE Fälle erfasst.

REGEL: beobachtet werden alle Dateien ≥ 20 MiB, die git kennt (verfolgt oder noch nicht eingecheckt). ⚠️, wenn
  · eine Datei ≥ 80 MiB ist, ODER
  · sie bei dem Zuwachs der letzten 6–72 Stunden (Verlauf dropship/_datei_gewicht.tsv, höchstens alle 6 h eine Zeile je Datei) in weniger als 3 Tagen 100 MiB erreicht.
Gemeldet wird eine Zeile «DATEI-GEWICHT: …»; bei ⚠️ steht das Vorbild dabei (mindest_stueckgewinn.ledger_rotieren: gz-Archiv + Meldung an das Ledger-Schrumpf-Tor
in dropship/_ledger_schrumpf_erlaubt.txt VOR dem Kürzen — sonst heilt das Tor die Kürzung binnen Sekunden zurück).

  python3 automation/datei_gewicht_wache.py
  python3 automation/datei_gewicht_wache.py --selbsttest
"""
import datetime as dt, os, subprocess, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERLAUF = os.path.join(REPO, "dropship", "_datei_gewicht.tsv")
MIB = 1024 * 1024
MIN_BYTES = 20 * MIB          # ab hier beobachten
GRENZE = 100 * MIB            # GitHub lehnt grössere Dateien ab
WARN_ABSOLUT = 80 * MIB
WARN_TAGE = 3.0               # ⚠️, wenn die Grenze bei heutigem Zuwachs in weniger Tagen erreicht wird
BASIS_MIN_H, BASIS_MAX_H = 6, 72
ABSTAND_H = 6                 # höchstens eine Verlaufszeile je Datei und 6 Stunden
VERLAUF_TAGE = 14


def mb(b):
    return f"{b / MIB:.1f} MB"


def prognose(verlauf, jetzt, groesse):
    """verlauf = [(zeit, bytes)] einer Datei, jetzt = Zeitpunkt (datetime), groesse = Bytes jetzt.
    Basis = die älteste Zeile, die 6–72 Stunden alt ist. → (Zuwachs in Bytes/Tag, Tage bis GRENZE) oder (None, None)."""
    basis = None
    for t, b in sorted(verlauf):
        alter_h = (jetzt - t).total_seconds() / 3600.0
        if BASIS_MIN_H <= alter_h <= BASIS_MAX_H:
            basis = (t, b)
            break
    if basis is None:
        return None, None
    tage = (jetzt - basis[0]).total_seconds() / 86400.0
    rate = (groesse - basis[1]) / tage
    if rate <= 0:
        return None, None
    return rate, max(0.0, (GRENZE - groesse) / rate)


def bewerten(groesse, rate, tage):
    """→ Grund-Text bei Gefahr, sonst ''."""
    if groesse >= WARN_ABSOLUT:
        return f"schon {mb(groesse)} (⚠️ ab {WARN_ABSOLUT // MIB} MiB)"
    if tage is not None and tage < WARN_TAGE:
        return f"+{mb(rate)}/Tag → 100 MiB in {tage:.1f} Tagen"
    return ""


def grosse_dateien(repo=REPO, min_bytes=MIN_BYTES):
    """[(pfad, bytes)] absteigend: verfolgte UND noch nicht eingecheckte (nicht ignorierte) Dateien ≥ min_bytes."""
    r = subprocess.run(["git", "-C", repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True)
    out = []
    for p in r.stdout.split(b"\0"):
        if not p:
            continue
        pfad = p.decode("utf-8", "replace")
        try:
            g = os.path.getsize(os.path.join(repo, pfad))
        except OSError:
            continue
        if g >= min_bytes:
            out.append((pfad, g))
    return sorted(out, key=lambda x: -x[1])


def verlauf_lesen(pfad=VERLAUF):
    je = {}
    if os.path.exists(pfad):
        for z in open(pfad, encoding="utf-8", errors="replace"):
            t = z.rstrip("\n").split("\t")
            if len(t) == 3:
                try:
                    je.setdefault(t[1], []).append((dt.datetime.strptime(t[0], "%Y-%m-%dT%H:%M:%S"), int(t[2])))
                except ValueError:
                    pass
    return je


def verlauf_schreiben(dateien, jetzt, pfad=VERLAUF):
    """Höchstens alle ABSTAND_H eine Zeile je Datei; Zeilen älter als VERLAUF_TAGE fallen heraus (die Datei bleibt klein). → Zahl neuer Zeilen."""
    je = verlauf_lesen(pfad)
    neu = [(jetzt, p, g) for p, g in dateien if not je.get(p) or (jetzt - max(t for t, _ in je[p])).total_seconds() >= ABSTAND_H * 3600]
    grenze = jetzt - dt.timedelta(days=VERLAUF_TAGE)
    zeilen = [(t, p, b) for p, v in je.items() for t, b in v if t >= grenze] + neu
    if not neu and len(zeilen) == sum(len(v) for v in je.values()):
        return 0
    zeilen.sort()
    tmp = pfad + ".neu"
    with open(tmp, "w", encoding="utf-8") as f:
        for t, p, b in zeilen:
            f.write(f"{t.strftime('%Y-%m-%dT%H:%M:%S')}\t{p}\t{b}\n")
    os.replace(tmp, pfad)
    return len(neu)


def zeile(dateien, gefahren):
    """dateien = [(pfad, bytes, rate|None)], gefahren = [(pfad, grund)]."""
    if not dateien:
        return f"DATEI-GEWICHT: ✅ keine Datei ≥ {MIN_BYTES // MIB} MiB"
    kopf = ", ".join(f"{p} {mb(g)}" + (f" (+{mb(r)}/Tag)" if r else "") for p, g, r in dateien[:3])
    if gefahren:
        gr = "; ".join(f"{p}: {t}" for p, t in gefahren)
        return (f"DATEI-GEWICHT: ⚠️ {gr} — Ledger rotieren (Vorbild mindest_stueckgewinn.ledger_rotieren + Erlaubnis im Schrumpf-Tor) · "
                f"{len(dateien)} Dateien ≥ {MIN_BYTES // MIB} MiB, grösste: {kopf}")
    return f"DATEI-GEWICHT: ✅ {len(dateien)} Dateien ≥ {MIN_BYTES // MIB} MiB, grösste: {kopf} — keine nahe 100 MiB oder auf Kurs dorthin"


def pruefung(jetzt=None, repo=REPO, verlauf_pfad=VERLAUF, schreiben=True):
    jetzt = jetzt or dt.datetime.utcnow().replace(microsecond=0)
    gross = grosse_dateien(repo)
    je = verlauf_lesen(verlauf_pfad)
    angaben, gefahren = [], []
    for p, g in gross:
        rate, tage = prognose(je.get(p, []), jetzt, g)
        angaben.append((p, g, rate))
        grund = bewerten(g, rate, tage)
        if grund:
            gefahren.append((p, grund))
    if schreiben and gross:
        verlauf_schreiben(gross, jetzt, verlauf_pfad)
    return zeile(angaben, gefahren), bool(gefahren)


def selbsttest():
    f = n = 0

    def soll(x, y, t):
        nonlocal f, n
        n += 1
        if x != y:
            f += 1
            print(f"FALSCH {t}: {x!r} ≠ {y!r}")

    jetzt = dt.datetime(2026, 12, 2, 18, 0, 0)
    h = lambda std: jetzt - dt.timedelta(hours=std)
    soll(prognose([], jetzt, 60 * MIB), (None, None), "ohne Verlauf keine Prognose")
    soll(prognose([(h(2), 50 * MIB)], jetzt, 60 * MIB), (None, None), "Basis jünger als 6 h zählt nicht")
    soll(prognose([(h(100), 10 * MIB)], jetzt, 60 * MIB), (None, None), "Basis älter als 72 h zählt nicht")
    rate, tage = prognose([(h(24), 40 * MIB)], jetzt, 60 * MIB)
    soll((round(rate / MIB, 3), round(tage, 3)), (20.0, 2.0), "+20 MiB in 24 h → 2 Tage bis 100 MiB")
    soll(prognose([(h(24), 60 * MIB)], jetzt, 40 * MIB), (None, None), "geschrumpft → keine Gefahr")
    r2, t2 = prognose([(h(100), 1 * MIB), (h(30), 50 * MIB), (h(8), 55 * MIB)], jetzt, 60 * MIB)
    soll(round(r2 / MIB, 2), round(10 / 1.25, 2), "älteste Zeile im 6–72-h-Fenster ist die Basis")
    soll(bewerten(85 * MIB, None, None) != "", True, "≥ 80 MiB → ⚠️")
    soll(bewerten(79 * MIB, None, None), "", "79 MiB ohne Zuwachs → ruhig")
    soll(bewerten(80 * MIB, None, None) != "", True, "genau 80 MiB → ⚠️ (Grenze eingeschlossen)")
    soll(prognose([(h(6), 50 * MIB)], jetzt, 56 * MIB)[0] is not None, True, "Basis genau 6 h alt zählt")
    soll(prognose([(h(72), 50 * MIB)], jetzt, 56 * MIB)[0] is not None, True, "Basis genau 72 h alt zählt")
    soll(bewerten(50 * MIB, 20 * MIB, 2.5) != "", True, "100 MiB in 2,5 Tagen → ⚠️")
    soll(bewerten(50 * MIB, 2 * MIB, 25.0), "", "100 MiB in 25 Tagen → ruhig")
    soll(bewerten(50 * MIB, 20 * MIB, 3.0), "", "genau 3 Tage → noch ruhig (strikt kleiner)")
    soll("⚠️" in zeile([("a", 85 * MIB, None)], [("a", "x")]), True, "Zeile: Gefahr trägt ⚠️")
    soll("⚠️" in zeile([("a", 30 * MIB, 1 * MIB)], []), False, "Zeile: ruhig ohne ⚠️")
    soll(zeile([], []).startswith("DATEI-GEWICHT: ✅"), True, "Zeile: nichts Grosses")
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        v = os.path.join(d, "v.tsv")
        soll(verlauf_schreiben([("a", 30 * MIB)], jetzt, v), 1, "Verlauf: erste Zeile")
        soll(verlauf_schreiben([("a", 31 * MIB)], jetzt + dt.timedelta(hours=1), v), 0, "Verlauf: innerhalb von 6 h keine zweite")
        soll(verlauf_schreiben([("a", 33 * MIB)], jetzt + dt.timedelta(hours=7), v), 1, "Verlauf: nach 7 h die nächste")
        soll(verlauf_schreiben([("a", 34 * MIB)], jetzt + dt.timedelta(hours=13), v), 1, "Verlauf: genau 6 h nach der letzten Zeile schreibt wieder")
        soll(sorted(b for _, b in verlauf_lesen(v)["a"]), [30 * MIB, 33 * MIB, 34 * MIB], "Verlauf: lesen")
        verlauf_schreiben([("a", 40 * MIB)], jetzt + dt.timedelta(days=VERLAUF_TAGE + 2), v)
        soll([b for _, b in verlauf_lesen(v)["a"]], [40 * MIB], "Verlauf: alte Zeilen fallen heraus")
        # Wegwerf-Repo: eine 21-MiB-Datei und eine kleine
        r = os.path.join(d, "repo"); os.makedirs(r)
        subprocess.run(["git", "-C", r, "init", "-q"], check=True)
        open(os.path.join(r, "gross.tsv"), "wb").write(b"x" * (21 * MIB))
        open(os.path.join(r, "klein.tsv"), "wb").write(b"x" * 100)
        soll(grosse_dateien(r), [("gross.tsv", 21 * MIB)], "grosse_dateien: findet nicht eingecheckte Datei ≥ 20 MiB")
        z, gef = pruefung(jetzt, r, os.path.join(d, "v2.tsv"))
        soll((gef, z.startswith("DATEI-GEWICHT: ✅")), (False, True), "pruefung: 21 MiB ohne Verlauf ist ruhig")
        open(os.path.join(r, "gross.tsv"), "wb").write(b"x" * (85 * MIB))
        z, gef = pruefung(jetzt, r, os.path.join(d, "v2.tsv"))
        soll((gef, "⚠️" in z), (True, True), "pruefung: 85 MiB meldet ⚠️")
    print(f"SELBSTTEST {'OK' if not f else 'FEHLER'}: {n - f}/{n}")
    return 1 if f else 0


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    print(f"START datei_gewicht_wache {dt.datetime.utcnow().strftime('%H:%M')}Z")
    try:
        z, gefahr = pruefung()
    except Exception as e:
        z, gefahr = f"DATEI-GEWICHT: unklar ({type(e).__name__}: {str(e)[:80]})", False
    print(z)
    print(f"FERTIG rc={1 if gefahr else 0} datei_gewicht_wache")
    return 0


if __name__ == "__main__":
    sys.exit(main())
