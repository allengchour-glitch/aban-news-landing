#!/usr/bin/env python3
"""sommerware.py — Python-Zwilling von automation/lib/sommerware.mjs (16.12.2026): Sommerware Okt–Feb nicht bewerben.

EINE Regel: automation/lib/sommerware_regeln.json; Fälle: automation/lib/sommerware_faelle.json (echte Shop-Titel 16.12.).
  from sommerware import ist_sommerware          # '' = bewerbbar, sonst Grund
  python3 automation/sommerware.py --selbsttest  # Fälle in Python UND (Gleichlauf) in Node
  python3 automation/sommerware.py "Titel" ["Beschreibung"]
"""
import json, os, re, subprocess, sys
from datetime import datetime, timezone
try:
    from zoneinfo import ZoneInfo
    _TZ = ZoneInfo("Europe/Zurich")
except Exception:  # pragma: no cover
    _TZ = timezone.utc

HIER = os.path.dirname(os.path.abspath(__file__))
_R = json.load(open(os.path.join(HIER, "lib", "sommerware_regeln.json"), encoding="utf-8"))
# JS-\w ist ASCII; Python-\w ist Unicode — für die Muster hier gleichwertig (Treffer beginnen ASCII, Fälle prüfen es).
_C = lambda q: re.compile(q, re.I)
TITEL, AUSNAHME, WINTER, BESCHR = _C(_R["titel"]), _C(_R["titel_ausnahme"]), _C(_R["winter"]), _C(_R["beschreibung"])


def saison_aus(datum=None):
    d = (datum or datetime.now(timezone.utc)).astimezone(_TZ)
    return d.month in _R["monate"]


def sommer_grund(titel="", beschreibung=""):
    t = str(titel or "")
    b = re.sub(r"<[^>]+>", " ", str(beschreibung or ""))[: _R["beschreibung_zeichen"]]
    mt = TITEL.search(t)
    if mt and not AUSNAHME.search(t) and not WINTER.search(t):
        return f"Titel «{mt.group(0)}»"
    if WINTER.search(t):
        return ""
    mb = BESCHR.search(b)
    if mb and not WINTER.search(b) and not AUSNAHME.search(t):
        return f"Beschreibung «{mb.group(0)}»"
    return ""


def ist_sommerware(titel, beschreibung="", datum=None):
    return sommer_grund(titel, beschreibung) if saison_aus(datum) else ""


def selbsttest():
    F = json.load(open(os.path.join(HIER, "lib", "sommerware_faelle.json"), encoding="utf-8"))
    f = 0
    for t, b, soll in F["faelle"]:
        if bool(sommer_grund(t, b)) != soll:
            f += 1; print(f"FEHLER «{t}»: {not soll} ≠ {soll}")
    for d, soll in F["monate"]:
        if saison_aus(datetime.fromisoformat(d.replace("Z", "+00:00"))) != soll:
            f += 1; print(f"FEHLER Monat {d}")
    if ist_sommerware("Hawaii-Hemd", "", datetime(2026, 7, 1, 12, tzinfo=timezone.utc)):
        f += 1; print("FEHLER: Juli")
    # Mutationsprobe: ohne Winter-Ausnahme muss ein Fall kippen
    global WINTER
    alt = WINTER; WINTER = re.compile(r"(?!x)x")
    if not sommer_grund("Retro Sonnenhut für Herbst und Winter"):
        f += 1; print("FEHLER: Mutant «Winter-Ausnahme aus» nicht erkannt")
    WINTER = alt
    node = "/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else "node"
    r = subprocess.run([node, os.path.join(HIER, "lib", "sommerware.mjs"), "--selbsttest"], capture_output=True, text=True)
    if r.returncode != 0:
        f += 1; print("FEHLER Node-Zwilling:", (r.stdout + r.stderr).strip()[-300:])
    print(f"{f} Fehler" if f else f"ok — {len(F['faelle'])} Fälle, {len(F['monate'])} Monate, Mutant erkannt, Node-Zwilling gleich")
    return 1 if f else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if len(sys.argv) > 1:
        print(sommer_grund(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "") or "bewerbbar")
