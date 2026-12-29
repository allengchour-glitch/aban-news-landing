#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""import_takt_wache.py — kommt noch neue Ware in den Shop? (28.12.2026)

ANLASS (gemessen 27.12.2026): Vom 24. bis 27.12. kamen 25, 10, 11 und 12 neue Produkte am Tag in den Shop, vorher 561 bis 951. Grund war die
Bildfrage vor dem Import (Google-Guthaben leer, HTTP 402). Ihre Notbremse liess 20 ungeprüfte Produkte am Tag durch, alle Runner liefen, jede
andere Zeile war ruhig. Vier Tage lang las niemand die einzige Zahl, die es zeigte.

REGEL: neue Produkte der letzten 24 Stunden (rollend) gegen den ÜBLICHEN Tag. Üblich = 75. Perzentil der 28 ganzen UTC-Tage davor; ein Median
würde nach zwei Wochen Ausfall mitsinken und verstummen. Unter 30 % davon: ⚠️. Ein gewollter Stillstand (Runner-Zahl 0 oder Pause auf Zuruf)
ist kein Alarm. Liefert Shopify auf die Gegenprobe (Datum im Jahr 2099) nicht 0, filtert das Zählfeld nicht: «unklar», nie eine erfundene Zahl.

  python3 automation/import_takt_wache.py                eine Zeile (Exit 0 ruhig, 1 ⚠️, 2 unklar)
  python3 automation/import_takt_wache.py --zeile        dieselbe Zeile, immer Exit 0 (Ampel in engine_keepalive.sh); höchstens eine Messung je 30 min
  python3 automation/import_takt_wache.py --selbsttest   ohne Netz, ohne echte Dateien
  python3 automation/import_takt_wache.py --mutation     jede Bedingung einzeln ausgebaut; dazu eine UNVERÄNDERTE Kopie, die grün sein muss
Schreibt nie in den Shop. Wer startet DICH? engine_keepalive.sh (Ampel, stündlich). Test: tools/taegliche_pruefungen.py (IMPORT-TAKT-TEST).
"""
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("IMPORT_TAKT_REPO") or os.path.dirname(HIER)
CACHE = os.environ.get("IMPORT_TAKT_CACHE") or "/tmp/import_takt_zeile.json"
TAGE = 28
ANTEIL = 0.30
CACHE_S = 1800
UTC = dt.timezone.utc


def ueblich(werte):
    """75. Perzentil (nächster Rang) der Tageszahlen; None ohne Werte."""
    w = sorted(v for v in werte if isinstance(v, int))
    if not w:
        return None
    rang = -(-75 * len(w) // 100)          # aufrunden
    return w[max(0, rang - 1)]


def pause(jetzt, repo=None):
    """Text, wenn der Import mit Absicht ruht; sonst ''."""
    d = os.path.join(repo or REPO, "dropship")

    def zahl(name):
        try:
            with open(os.path.join(d, name), encoding="utf-8") as f:
                z = re.sub(r"\D", "", f.read())
            return int(z) if z else None
        except OSError:
            return None

    if zahl("_GRIND_RUNNER_ZAHL") == 0:
        return "Runner-Zahl 0"
    bis = zahl("_GRIND_PAUSE_BIS")
    if bis and bis > jetzt.timestamp():
        return "Pause auf Zuruf bis " + dt.datetime.fromtimestamp(bis, UTC).strftime("%d.%m. %H:%M UTC")
    return ""


def urteil(letzte24, tage, kontrolle, pausentext="", grund=""):
    """(Exit, Zeile). letzte24 = neue Produkte der letzten 24 h, tage = Liste der ganzen Tage davor (jüngster zuletzt)."""
    if kontrolle != 0:
        return 2, f"IMPORT-TAKT: unklar (Gegenprobe zählte {kontrolle} statt 0, das Feld filtert nicht)"
    if not isinstance(letzte24, int):
        return 2, "IMPORT-TAKT: unklar (keine Zahl von Shopify)"
    u = ueblich(tage)
    if not u:
        return 2, "IMPORT-TAKT: unklar (kein Vergleichstag mit neuen Produkten)"
    text = f"{letzte24} neue Produkte in 24 h, üblich {u}"
    if pausentext:
        return 0, f"IMPORT-TAKT: {text} · gewollte Ruhe ({pausentext})"
    if letzte24 >= ANTEIL * u:
        return 0, f"IMPORT-TAKT: {text} ✓"
    seit = 0
    for v in reversed(tage):
        if isinstance(v, int) and v < ANTEIL * u:
            seit += 1
        else:
            break
    dauer = f", seit {seit} vollen Tagen zu wenig" if seit > 1 else (", seit einem vollen Tag zu wenig" if seit == 1 else "")
    return 1, f"⚠️ IMPORT-TAKT: {text}{dauer} · {grund or 'Bildfrage, Text-KI und CJ-Punkte prüfen'}"


def grund_lesen():
    """Kurzer Hinweis aus der Bildfrage (sie bremst als Erste); leer, wenn sie nichts Auffälliges sagt."""
    node = "/opt/node22/bin/node"
    skript = os.path.join(HIER, "lib", "bild_frage.mjs")
    try:
        aus = subprocess.run([node if os.path.exists(node) else "node", skript, "--stand"], capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.SubprocessError):
        return ""
    if "guthaben leer" in aus.lower():
        return "Google-Bildprüfung ohne Guthaben, Ersatz schafft rund 85 am Tag (Karte gemini_gratis_neu auf der Betreiber-Seite)"
    m = re.search(r"(\d+) ungeprüft angelegt, (\d+) vertagt", aus)
    return f"Bildfrage: {m.group(1)} ungeprüft angelegt, {m.group(2)} vertagt" if m and int(m.group(2)) > 0 else ""


def fragen(jetzt, heute):
    """Die Zählfragen. Zeitpunkte stehen in einfachen Anführungszeichen: ohne sie liest Shopify nur das Datum (29.12.2026 gemessen: 240 statt 92 in 24 h)."""
    def z(name, q):
        return f'{name}:productsCount(query:"{q}",limit:null){{count}}'

    f = "'%Y-%m-%dT%H:%M:%SZ'"
    teile = [z("r", f"created_at:>={(jetzt - dt.timedelta(hours=24)).strftime(f)}"), z("k", "created_at:>='2099-01-01T00:00:00Z'")]
    for i in range(1, TAGE + 1):
        a = heute - dt.timedelta(days=i)
        teile.append(z(f"t{i}", f"created_at:>={a.strftime(f)} created_at:<{(a + dt.timedelta(days=1)).strftime(f)}"))
    return teile


def messen(jetzt):
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql
    heute = dt.datetime(jetzt.year, jetzt.month, jetzt.day, tzinfo=UTC)

    d = gql("query{" + " ".join(fragen(jetzt, heute)) + "}")
    wert = lambda n: (d.get(n) or {}).get("count")  # noqa: E731
    return wert("r"), [wert(f"t{i}") for i in range(TAGE, 0, -1)], wert("k")


def lauf():
    jetzt = dt.datetime.now(UTC)
    try:
        r, tage, k = messen(jetzt)
    except Exception as e:  # noqa: BLE001 — Netz, Drossel, Rechte: sagen, nicht erfinden
        return 2, f"IMPORT-TAKT: unklar ({type(e).__name__}: {str(e)[:80]})"
    ruhe = pause(jetzt)
    code, zeile = urteil(r, tage, k, ruhe)
    if code == 1:
        code, zeile = urteil(r, tage, k, ruhe, grund_lesen())
    return code, zeile


def zeile_mit_cache():
    try:
        with open(CACHE, encoding="utf-8") as f:
            c = json.load(f)
        if 0 <= time.time() - c["t"] < CACHE_S:
            return c["zeile"]
    except (OSError, ValueError, KeyError, TypeError):
        pass
    code, zeile = lauf()
    if code != 2:
        try:
            with open(CACHE + ".neu", "w", encoding="utf-8") as f:
                json.dump({"t": time.time(), "zeile": zeile}, f, ensure_ascii=False)
            os.replace(CACHE + ".neu", CACHE)
        except OSError:
            pass
    return zeile


def selbsttest():
    n, rot = 0, []

    def p(name, ok):
        nonlocal n
        n += 1
        if not ok:
            rot.append(name)

    normal = [700, 951, 928, 574, 730, 773, 561, 703] * 3 + [640, 800, 610, 590]       # 28 Tage
    vier = normal[4:] + [25, 10, 11, 12]
    p("75. Perzentil, nächster Rang", ueblich([1, 2, 3, 4]) == 3 and ueblich([5]) == 5 and ueblich([1, 2, 3, 4, 5]) == 4)
    p("ohne Werte None", ueblich([]) is None and ueblich([None]) is None)
    c, z = urteil(680, normal, 0)
    p("normaler Tag ruhig", c == 0 and "✓" in z and "⚠️" not in z)
    c, z = urteil(12, vier, 0)
    p("Anlass 27.12.: 12 statt ~773, Warnung mit Dauer", c == 1 and z.startswith("⚠️ IMPORT-TAKT: 12 ") and "seit 4 vollen Tagen" in z)
    c, z = urteil(20, normal, 0)
    p("erster Tag des Ausfalls warnt schon", c == 1 and "seit" not in z)
    c, z = urteil(20, normal[1:] + [15], 0)
    p("ein voller Tag", c == 1 and "seit einem vollen Tag" in z)
    lang = normal[14:] + [12] * 14
    p("nach 14 Tagen Ausfall noch laut (Median wäre stumm)", urteil(12, lang, 0)[0] == 1 and sorted(lang)[len(lang) // 2] < 700)
    u = ueblich(normal)
    p("Grenze: genau 30 % ruhig, darunter laut", urteil(-(-30 * u // 100), normal, 0)[0] == 0 and urteil(30 * u // 100 - 1, normal, 0)[0] == 1)
    c, z = urteil(0, normal, 0)
    p("0 ist eine echte Zahl und warnt", c == 1 and "⚠️ IMPORT-TAKT: 0 neue" in z)
    p("Gegenprobe ≠ 0 → unklar", urteil(12, vier, 10000) [0] == 2 and urteil(700, normal, None)[0] == 2)
    p("keine Zahl → unklar", urteil(None, normal, 0)[0] == 2)
    p("nur Nulltage → unklar", urteil(5, [0] * 28, 0)[0] == 2)
    c, z = urteil(0, normal, 0, "Runner-Zahl 0")
    p("gewollte Ruhe ist kein Alarm", c == 0 and "gewollte Ruhe (Runner-Zahl 0)" in z and "⚠️" not in z)
    p("Grund steht in der Zeile", "Google-Test" in urteil(1, normal, 0, "", "Google-Test")[1])
    p("ohne Grund ein Prüfhinweis", "CJ-Punkte prüfen" in urteil(1, normal, 0)[1])
    j = dt.datetime(2026, 12, 29, 12, 30, tzinfo=UTC)
    fr = fragen(j, dt.datetime(2026, 12, 29, tzinfo=UTC))
    p("29.12.: jeder Zeitpunkt steht in Anführungszeichen", len(fr) == TAGE + 2 and all(re.findall(r"created_at:[<>]=?(.)", x) and set(re.findall(r"created_at:[<>]=?(.)", x)) == {"'"} for x in fr))
    p("24 Stunden zurück auf die Sekunde", "created_at:>='2026-12-28T12:30:00Z'" in fr[0])
    p("ganze Tage lückenlos", "created_at:>='2026-12-28T00:00:00Z' created_at:<'2026-12-29T00:00:00Z'" in fr[2])
    tmp = tempfile.mkdtemp(prefix="import_takt_")
    try:
        os.makedirs(os.path.join(tmp, "dropship"))
        jetzt = dt.datetime(2026, 12, 28, 1, 0, tzinfo=UTC)

        def setze(name, text):
            with open(os.path.join(tmp, "dropship", name), "w", encoding="utf-8") as f:
                f.write(text)

        p("ohne Dateien keine Pause", pause(jetzt, tmp) == "")
        setze("_GRIND_RUNNER_ZAHL", "4\n"); setze("_GRIND_PAUSE_BIS", "0\n")
        p("4 Runner, keine Pause", pause(jetzt, tmp) == "")
        setze("_GRIND_RUNNER_ZAHL", "0\n")
        p("Runner-Zahl 0 erkannt", pause(jetzt, tmp) == "Runner-Zahl 0")
        setze("_GRIND_RUNNER_ZAHL", "4\n"); setze("_GRIND_PAUSE_BIS", str(int(jetzt.timestamp()) + 3600))
        p("laufende Pause erkannt", pause(jetzt, tmp).startswith("Pause auf Zuruf bis 28.12. 02:00"))
        setze("_GRIND_PAUSE_BIS", str(int(jetzt.timestamp()) - 60))
        p("abgelaufene Pause zählt nicht", pause(jetzt, tmp) == "")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"SELBSTTEST {'OK' if not rot else 'ROT'} (import_takt_wache, {n} Prüfungen)" + ("" if not rot else ": " + "; ".join(rot)))
    return 0 if not rot else 1


MUTANTEN = [
    ("Median statt 75. Perzentil", "rang = -(-75 * len(w) // 100)", "rang = -(-50 * len(w) // 100)"),
    ("Gegenprobe ignoriert", "if kontrolle != 0:", "if False:"),
    ("fehlende Zahl ignoriert", "if not isinstance(letzte24, int):", "if False:"),
    ("Nulltage als üblich", "    if not u:\n", "    if u is None:\n"),
    ("gewollte Ruhe alarmiert", "    if pausentext:\n", "    if False:\n"),
    ("Schwelle vertauscht", "if letzte24 >= ANTEIL * u:", "if letzte24 > ANTEIL * u * 1.1:"),
    ("Schwelle zu tief", "ANTEIL = 0.30", "ANTEIL = 0.01"),
    ("Dauer fehlt", "            seit += 1\n", "            seit += 0\n"),
    ("Runner-Zahl ungelesen", 'if zahl("_GRIND_RUNNER_ZAHL") == 0:', "if False:"),
    ("abgelaufene Pause gilt", "if bis and bis > jetzt.timestamp():", "if bis:"),
    ("Grund geht verloren", "{grund or 'Bildfrage, Text-KI und CJ-Punkte prüfen'}", "{'Bildfrage, Text-KI und CJ-Punkte prüfen'}"),
]


def mutation():
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    kopf, rest = quelle.split("\nMUTANTEN = [", 1)
    tmp = tempfile.mkdtemp(prefix="import_takt_mut_")

    def lauf_kopie(text, name):
        d = os.path.join(tmp, name)
        os.makedirs(d)
        ziel = os.path.join(d, "import_takt_wache.py")
        with open(ziel, "w", encoding="utf-8") as f:
            f.write(text)
        return subprocess.run([sys.executable, ziel, "--selbsttest"], capture_output=True, text=True, timeout=60).returncode

    ok, schlecht = 0, []
    try:
        if lauf_kopie(quelle, "gleich") != 0:
            print("MUTATION ROT: schon die unveränderte Kopie fällt durch, die Probe beweist nichts")
            return 1
        for i, (name, alt, neu) in enumerate(MUTANTEN):
            if kopf.count(alt) != 1:
                schlecht.append(f"{name}: Stelle {kopf.count(alt)}x gefunden")
                continue
            if lauf_kopie(kopf.replace(alt, neu) + "\nMUTANTEN = [" + rest, f"m{i:02d}") == 0:
                schlecht.append(f"{name}: überlebt")
            else:
                ok += 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"MUTATION {'OK' if not schlecht else 'ROT'}: {ok} von {len(MUTANTEN)} erkannt, unveränderte Kopie grün" + ("" if not schlecht else " · " + "; ".join(schlecht)))
    return 0 if not schlecht else 1


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--mutation" in sys.argv:
        sys.exit(mutation())
    if "--zeile" in sys.argv:
        print(zeile_mit_cache())
        sys.exit(0)
    c_, z_ = lauf()
    print(z_)
    sys.exit(c_)
