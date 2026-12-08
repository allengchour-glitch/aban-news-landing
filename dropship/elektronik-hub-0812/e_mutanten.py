#!/usr/bin/env python3
"""e_mutanten.py — Prüfung E (08.12.2026), NUR LESEN am Repo: eigene Mutationsprobe der Selbsttests der drei Hub-Werkzeuge.
Je Mutant wird eine KOPIE der Datei im Scratchpad verändert (Geschwister per Symlink), deren --selbsttest läuft; erwartet: Exit ≠ 0 (Mutant erkannt).
Nichts im Repo wird verändert, kein Netz. Ergebnis: e_belege/e7b_mutanten.json."""
import json, os, shutil, subprocess, sys, time
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
SCR = "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/e0812/mut"

MUT = [
 # (datei im Repo, Name, alt, neu)
 ("automation/filtergrenze_reparieren.py", "A1 NICHT-Bedingung sort-smartebrillen aus HUB_REGELN gestrichen", '    ("TAG", "NOT_EQUALS", "sort-smartebrillen"),\n]', ']'),
 ("automation/filtergrenze_reparieren.py", "A2 Erwartete Spanne aufgeweicht", "ERWARTET_SPANNE = {HUB: (3300, 3700)}", "ERWARTET_SPANNE = {HUB: (0, 99999)}"),
 ("automation/filtergrenze_reparieren.py", "A3 Grenze 5000 -> 9000", "GRENZE = 5000\n", "GRENZE = 9000\n"),
 ("automation/filtergrenze_reparieren.py", "A5 Stabilität 3 -> 1", "STABIL = 3\n", "STABIL = 1\n"),
 ("automation/filtergrenze_reparieren.py", "A6 Rückweg schreibt auch ohne SCHARF", "        if not SCHARF:\n            print(f\"[TROCKEN] {h}: würde Stand", "        if False:\n            print(f\"[TROCKEN] {h}: würde Stand"),
 ("automation/filtergrenze_reparieren.py", "A7 Vorarbeit-Tag gilt immer als gesetzt", "        if tag.lower() not in [t.lower() for t in p[\"tags\"]]:\n            fehlt.append((pid, tag))", "        if False:\n            fehlt.append((pid, tag))"),
 ("automation/filtergrenze_reparieren.py", "A8 hub_waisen meldet immer 0", "    return len(w), [\"%s (%s)\" % (p[\"title\"][:50], p[\"id\"].split(\"/\")[-1]) for p in w[:5]], len(produkte)", "    return 0, [], len(produkte)"),
 ("automation/filtergrenze_reparieren.py", "A9 Regel nur bei ODER-Hub als 'schon wie geplant'", "            noetig = not gleich(neu, satz)", "            noetig = False"),
 ("automation/filtergrenze_wache.py", "B1 Hub-⚠️-Schwelle 4300 -> 4800", 'SCHWELLE = {"elektronik-technik": (4000, 4300)}', 'SCHWELLE = {"elektronik-technik": (4000, 4800)}'),
 ("automation/filtergrenze_wache.py", "B2 Veraltete Messung erst nach 360 h", "STAND_ALT_H = 36", "STAND_ALT_H = 360"),
 ("automation/filtergrenze_wache.py", "B3 Regel-Abweichung des Hubs wird nicht gemeldet", "    if not gleich(live_satz, plan_satz):\n", "    if False:\n"),
 ("automation/filtergrenze_wache.py", "B4 Regel-Drift wird in bewerte() ignoriert", "    drift = {h: b for h, b in (stand.get(\"regel_drift\") or {}).items() if b}\n", "    drift = {}\n"),
 ("tools/elektronik_filter_wache.py", "C1 Hub-⚠️ 4300 -> 4800", "WARN_HUB = 4300 ", "WARN_HUB = 4800 "),
 ("tools/elektronik_filter_wache.py", "C2 Hub-ℹ️ 4000 -> 4500", "INFO_HUB = 4000 ", "INFO_HUB = 4500 "),
 ("tools/elektronik_filter_wache.py", "C3 Werte-Deckel 100 -> 120", "WERTE_MAX = 100 ", "WERTE_MAX = 120 "),
 ("tools/elektronik_filter_wache.py", "C4 Filter ganz weg wird nicht gemeldet", "        if not x[\"filter\"] and not x[\"leer\"]:", "        if False:"),
]

def vorbereiten():
    shutil.rmtree(SCR, ignore_errors=True)
    for sub in ("automation", "tools"):
        os.makedirs(os.path.join(SCR, sub))
        for f in os.listdir(os.path.join(REPO, sub)):
            q = os.path.join(REPO, sub, f)
            if os.path.isfile(q): os.symlink(q, os.path.join(SCR, sub, f))
    os.makedirs(os.path.join(SCR, "dropship"), exist_ok=True)

def lauf(rel, alt, neu):
    vorbereiten()
    q = os.path.join(REPO, rel)
    txt = open(q, encoding="utf-8").read()
    if txt.count(alt) < 1: return None, "Stelle nicht gefunden"
    ziel = os.path.join(SCR, rel); os.remove(ziel)
    open(ziel, "w", encoding="utf-8").write(txt.replace(alt, neu, 1))
    env = dict(os.environ); env.pop("SCHARF", None)
    r = subprocess.run([sys.executable, ziel, "--selbsttest"], capture_output=True, text=True, timeout=120, env=env, cwd=SCR)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1][:160] if (r.stdout + r.stderr).strip() else ""

erg = {"gelesen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "mutanten": []}
# Grundprobe: unveränderte Kopien müssen grün sein
for rel in ("automation/filtergrenze_reparieren.py", "automation/filtergrenze_wache.py", "tools/elektronik_filter_wache.py"):
    rc, last = lauf(rel, open(os.path.join(REPO, rel), encoding="utf-8").read()[:40], open(os.path.join(REPO, rel), encoding="utf-8").read()[:40])
    erg["mutanten"].append({"name": "Grundprobe unverändert " + rel, "exit": rc, "erkannt": None, "letzte_zeile": last})
for rel, name, alt, neu in MUT:
    rc, last = lauf(rel, alt, neu)
    erg["mutanten"].append({"name": name, "datei": rel, "exit": rc, "erkannt": (rc not in (0, None)) if rc is not None else None, "letzte_zeile": last})
shutil.rmtree(SCR, ignore_errors=True)
echte = [m for m in erg["mutanten"] if m.get("erkannt") is not None]
erg["zusammenfassung"] = {"mutanten": len(echte), "erkannt": sum(1 for m in echte if m["erkannt"]), "nicht_erkannt": [m["name"] for m in echte if not m["erkannt"]],
                          "stelle_fehlt": [m["name"] for m in erg["mutanten"] if m.get("exit") is None]}
json.dump(erg, open(os.path.join(HIER, "e_belege", "e7b_mutanten.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(erg["zusammenfassung"], ensure_ascii=False, indent=1))
for m in erg["mutanten"]: print(("  ✓ erkannt " if m.get("erkannt") else "  ✗ NICHT erkannt " if m.get("erkannt") is False else "  · ").ljust(20), m["name"][:70], "| exit", m["exit"], "|", m["letzte_zeile"][:70])
