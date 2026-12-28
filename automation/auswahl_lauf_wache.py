#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""auswahl_lauf_wache.py — schreibt der nächtliche Auswahl-Lauf auf GitHub noch Farb- und Grössenwahlen? (28.12.2026)

ANLASS (gemessen 28.12.2026): `auswahl-lauf.yml` auf `main` gibt CJ-Produkten jede Nacht ihre Farb- und Grössenwahl. Seit dem 24.12. ist die Übersetzungs-KI
ohne Guthaben; der Lauf übersprang jede Nacht rund 300 Artikel («vorläufig: KI-Dienst nicht erreichbar»), schrieb 46 statt rund 340 und meldete «success».

REGEL: jüngster Lauftag im Ledger auf main (`dropship/cj_varianten_ledger.txt`). ⚠️, wenn mindestens 25 Artikel wegen der KI übersprungen wurden und das mehr
als ein Drittel der bearbeiteten ist (ohne «kein Auswahlproblem»), oder wenn der letzte Eintrag älter als 50 Stunden ist. Liest nur, schreibt nie.

  python3 automation/auswahl_lauf_wache.py               eine Zeile (Exit 0 ruhig, 1 ⚠️, 2 unklar)
  python3 automation/auswahl_lauf_wache.py --zeile       dieselbe Zeile, immer Exit 0 (Ampel in engine_keepalive.sh)
  python3 automation/auswahl_lauf_wache.py --selbsttest
"""
import collections, datetime as dt, os, re, subprocess, sys
REPO = os.environ.get("REPO") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATEI = "dropship/cj_varianten_ledger.txt"
ZEIT = re.compile(r"^(20\d\d-\d\d-\d\d)T(\d\d):(\d\d)")


def lesen(text):
    """{Tag: Counter}, letzter Zeitpunkt — nur Zeilen «handle · Zeit · STATUS · Grund» mit echter Jahreszahl."""
    tage, letzter = collections.defaultdict(collections.Counter), None
    for l in text.splitlines():
        t = l.split(" · ", 3)
        m = ZEIT.match(t[1]) if len(t) >= 3 else None
        if not m:
            continue
        grund = t[3] if len(t) > 3 else ""
        art = ("geschrieben" if t[2].startswith("GESCHRIEBEN") else "ki" if "KI-Dienst nicht erreichbar" in grund
               else "egal" if "kein Auswahlproblem" in grund else "rest")
        tage[m[1]][art] += 1
        z = dt.datetime.fromisoformat(f"{m[1]}T{m[2]}:{m[3]}")
        letzter = max(letzter, z) if letzter else z
    return tage, letzter


def urteil(tage, letzter, jetzt):
    """(Exit, Zeile)"""
    if not letzter:
        return 2, "AUSWAHL-LAUF: unklar (Ledger auf main nicht lesbar)"
    alter = (jetzt - letzter).total_seconds() / 3600
    if alter > 50:
        return 1, f"AUSWAHL-LAUF: ⚠️ seit {alter / 24:.0f} Tagen keine Farb-/Grössenwahl mehr geschrieben (GitHub auswahl-lauf)"
    tag = max(tage); c = tage[tag]; arbeit = c["geschrieben"] + c["ki"] + c["rest"]
    d = f"{tag[8:]}.{tag[5:7]}."
    if c["ki"] >= 25 and c["ki"] * 3 > arbeit:
        n = 0
        for t in sorted(tage, reverse=True):
            if tage[t]["ki"] < 25:
                break
            n += 1
        return 1, (f"AUSWAHL-LAUF: ⚠️ {d} {c['geschrieben']} geschrieben, {c['ki']} ohne Übersetzungs-KI übersprungen ({n} Läufe in Folge) → "
                   "Etiketten von Hand: dropship/auswahl-etiketten-2812/LIESMICH.md")
    return 0, f"AUSWAHL-LAUF: {d} {c['geschrieben']} geschrieben, {c['ki']} ohne KI übersprungen"


def holen():
    subprocess.run(["git", "-C", REPO, "fetch", "-q", "origin", "main"], capture_output=True, timeout=60)
    r = subprocess.run(["git", "-C", REPO, "show", f"origin/main:{DATEI}"], capture_output=True, timeout=60)
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else ""


def selbsttest():
    F = 0

    def ok(n, ist, soll):
        nonlocal F
        if ist != soll:
            F += 1; print("FEHLER", n, "\n  ist ", ist, "\n  soll", soll)
    z = lambda h, tag, st, gr="": f"{h} · {tag}T05:54:11.559Z · {st} · {gr}"
    jetzt = dt.datetime(2026, 12, 28, 2, 30)
    gut = "\n".join([z(f"a{i}", "2026-12-27", "GESCHRIEBEN", "4 Varianten") for i in range(300)] + [z("b", "2026-12-27", "UEBERSPRUNGEN", "vorläufig: KI-Dienst nicht erreichbar")])
    ok("ruhig", urteil(*lesen(gut), jetzt), (0, "AUSWAHL-LAUF: 27.12. 300 geschrieben, 1 ohne KI übersprungen"))
    weg = [z(f"k{t}{i}", f"2026-12-{t}", "UEBERSPRUNGEN", "vorläufig: KI-Dienst nicht erreichbar") for t in (25, 26, 27) for i in range(290)] + \
          [z(f"g{i}", "2026-12-27", "GESCHRIEBEN", "3 Varianten") for i in range(46)] + [z(f"e{i}", "2026-12-27", "UEBERSPRUNGEN", "CJ führt nur 1 Variante — kein Auswahlproblem") for i in range(900)]
    e, t = urteil(*lesen("\n".join(weg)), jetzt); ok("KI weg", (e, "290 ohne" in t, "3 Läufe" in t), (1, True, True))
    wenig = "\n".join([z(f"g{i}", "2026-12-27", "GESCHRIEBEN", "3") for i in range(200)] + [z(f"k{i}", "2026-12-27", "UEBERSPRUNGEN", "vorläufig: KI-Dienst nicht erreichbar") for i in range(30)])
    ok("wenige Ausfälle sind ruhig", urteil(*lesen(wenig), jetzt)[0], 0)
    klein = "\n".join([z(f"k{i}", "2026-12-27", "UEBERSPRUNGEN", "vorläufig: KI-Dienst nicht erreichbar") for i in range(24)])
    ok("unter 25 ruhig", urteil(*lesen(klein), jetzt)[0], 0)
    ok("Lauf tot", urteil(*lesen(z("a", "2026-12-24", "GESCHRIEBEN", "3")), jetzt)[0], 1)
    ok("eine Nacht Pause ist kein Alarm", urteil(*lesen(z("a", "2026-12-26", "GESCHRIEBEN", "3")), jetzt)[0], 0)
    ok("leer = unklar", urteil(*lesen("kaputt"), jetzt)[0], 2)
    ok("fremde Jahreszahl im Handle zählt nicht", urteil(*lesen(z("uhr-4801-02-03", "2026-12-27", "GESCHRIEBEN", "3")), jetzt)[1], "AUSWAHL-LAUF: 27.12. 1 geschrieben, 0 ohne KI übersprungen")
    print("AUSWAHL-LAUF-SELBSTTEST", "OK (8 Fälle)" if not F else f"{F} FEHLER"); return F


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(1 if selbsttest() else 0)
    try:
        code, zeile = urteil(*lesen(holen()), dt.datetime.now(dt.timezone.utc).replace(tzinfo=None))
    except Exception as e:  # noqa: BLE001 — eine Ampel darf nie den Aufseher stoppen
        code, zeile = 2, f"AUSWAHL-LAUF: unklar ({type(e).__name__})"
    print(zeile); sys.exit(0 if "--zeile" in sys.argv else code)
