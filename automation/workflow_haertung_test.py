#!/usr/bin/env python3
"""Statische Härtungsprüfung aller Workflows (nur lesend, ohne Netz).

Entstanden am 06.12.2026 aus einer Durchsicht von 217 Workflows. Vier Regeln, die dort Funde ergaben:
  R1 Zeitplan-Workflow hat `concurrency` (sonst überschneiden sich Zeitplan- und Handlauf, z. B. beim Merchant Center).
  R2 Zeitplan-Workflow mit `git push` wiederholt den Push (Helfer `git_push_retry.sh` oder eigene Schleife).
  R3 Kein Text aus Issues, Kommentaren oder Pull-Request-Titeln im Skripttext von `run:` (so kann ein Fremder Befehle
     einschleusen). Keine Ausnahmen.
  R5 Kein Text aus freien Eingaben (`inputs.<Text>`) im Skripttext von `run:`, sondern über `env:`. Eingaben vom Typ
     boolean, choice, number und environment sind eingeschränkt und erlaubt. Nur Schreibberechtigte starten Handläufe,
     darum sind 14 ältere Dateien als bekannte Schuld gelistet (BEKANNT_R5): neue Fälle schlagen an.
  R4 Zeitplan-Workflow hat `permissions` (oben oder in jedem Job).
Die Regeln selbst sind unten an erfundenen Workflows geprüft (gut und schlecht), danach gegen alle echten Dateien.
"""
import re
import sys
from pathlib import Path

import yaml

n = 0
fehler = []


def ok(bed, text):
    global n
    n += 1
    if not bed:
        fehler.append(text)


def lade(text):
    y = yaml.safe_load(text)
    on = y.get(True, y.get("on")) or {}
    if isinstance(on, str):
        on = {on: None}
    if isinstance(on, list):
        on = {k: None for k in on}
    return y, on


EINGESCHRAENKT = {"boolean", "choice", "number", "environment"}
RISKANT = re.compile(
    r"\$\{\{\s*(github\.event\.(issue|pull_request\.(title|body|head\.ref|head\.label)|comment|review|head_commit|pages|commits)[^}]*|github\.head_ref)\s*\}\}"
)


BEKANNT_R5 = {
    "aban-youtube.yml", "browser-action.yml", "daily-tool-reel.yml", "delay-dispatch.yml", "freegen-bot.yml",
    "gemini-content-engine.yml", "hero-image.yml", "pinterest-publish.yml", "pod-line.yml", "pr-merge-timer.yml",
    "product-packs.yml", "product-reel.yml", "site-images.yml", "youtube.yml",
}


def pruefe(text):
    """Gibt die Liste der verletzten Regeln (R1 bis R4) für einen Workflow-Text zurück."""
    y, on = lade(text)
    jobs = {k: v for k, v in (y.get("jobs") or {}).items() if isinstance(v, dict)}
    zeitplan = "schedule" in on and bool(on["schedule"])
    verletzt = []
    if zeitplan:
        if "concurrency" not in y and not all("concurrency" in j for j in jobs.values()):
            verletzt.append("R1")
        zeilen = text.splitlines()
        for i, z in enumerate(zeilen):
            if re.search(r"\bgit push\b", z) and not z.strip().startswith("#"):
                davor = "\n".join(zeilen[max(0, i - 8): i + 1])
                if "git_push_retry" not in text and not re.search(r"\b(for|while|until)\b", davor) and "||" not in z:
                    verletzt.append("R2")
                    break
        if "permissions" not in y and not all("permissions" in j for j in jobs.values()):
            verletzt.append("R4")
    typen = {}
    wd = on.get("workflow_dispatch") or {}
    for k, v in (wd.get("inputs") or {}).items() if isinstance(wd, dict) else []:
        typen[k] = (v or {}).get("type") or "string"
    wc = on.get("workflow_call") or {}
    for k, v in (wc.get("inputs") or {}).items() if isinstance(wc, dict) else []:
        typen.setdefault(k, (v or {}).get("type") or "string")
    for j in jobs.values():
        for s in j.get("steps") or []:
            r = s.get("run") or ""
            if RISKANT.search(r):
                verletzt.append("R3")
            for m in re.finditer(r"\$\{\{\s*(?:github\.event\.)?inputs\.([A-Za-z0-9_-]+)", r):
                if typen.get(m.group(1), "string") not in EINGESCHRAENKT:
                    verletzt.append("R5")
    return sorted(set(verletzt))


GUT = """
name: gut
on:
  schedule:
    - cron: '1 2 * * *'
  workflow_dispatch:
    inputs:
      modus: {type: choice, options: [a, b]}
      dry: {type: boolean}
permissions:
  contents: read
concurrency:
  group: gut
  cancel-in-progress: false
jobs:
  j:
    runs-on: ubuntu-latest
    steps:
      - run: echo "${{ inputs.modus }} ${{ inputs.dry }}"
      - env:
          H: ${{ inputs.freitext }}
        run: echo "$H"
      - run: |
          for i in 1 2 3; do git push && break; done
"""
ok(pruefe(GUT) == [], f"Test: guter Workflow wird beanstandet: {pruefe(GUT)}")
ok(pruefe(GUT.replace("concurrency:\n  group: gut\n  cancel-in-progress: false\n", "")) == ["R1"], "Test: R1 fehlt")
ok(pruefe(GUT.replace("for i in 1 2 3; do git push && break; done", "git push")) == ["R2"], "Test: R2 fehlt")
ok(pruefe(GUT.replace("permissions:\n  contents: read\n", "")) == ["R4"], "Test: R4 fehlt")
ok(pruefe(GUT.replace("      dry: {type: boolean}", "      dry: {type: boolean}\n      freitext: {type: string}").replace('echo "$H"', 'echo "${{ inputs.freitext }}"')) == ["R5"], "Test: R5 (Text) fehlt")
ok(pruefe(GUT.replace('echo "$H"', 'echo "${{ inputs.ohne_deklaration }}"')) == ["R5"], "Test: R5 (nicht deklariert) fehlt")
ok(pruefe(GUT.replace('echo "$H"', 'echo "${{ github.event.comment.body }}"')) == ["R3"], "Test: R3 (Kommentar) fehlt")
ok(pruefe(GUT.replace("git push && break", "git_push_retry.sh")) == [], "Test: Wiederholung per Helfer wird beanstandet")
ok(pruefe(GUT.replace("schedule:\n    - cron: '1 2 * * *'\n  ", "").replace("concurrency:\n  group: gut\n  cancel-in-progress: false\n", "")) == [], "Test: ohne Zeitplan darf concurrency fehlen")
ok(pruefe(GUT.replace("    - cron: '1 2 * * *'", "    # - cron: '1 2 * * *'").replace("  schedule:\n", "  # schedule:\n").replace("concurrency:\n  group: gut\n  cancel-in-progress: false\n", "")) == [], "Test: auskommentierter Zeitplan zählt nicht")

# Gegen alle echten Workflows
wurzel = Path(__file__).resolve().parent.parent
dateien = sorted((wurzel / ".github" / "workflows").glob("*.yml"))
ok(len(dateien) > 100, f"zu wenige Workflows gefunden: {len(dateien)}")
for d in dateien:
    try:
        v = pruefe(d.read_text(encoding="utf-8"))
        if d.name in BEKANNT_R5:
            ok("R5" in v, f"{d.name}: steht in BEKANNT_R5, hat die Schuld aber nicht mehr: Eintrag streichen")
            v = [x for x in v if x != "R5"]
    except Exception as e:  # unlesbare Datei ist selbst ein Fund
        v = [f"nicht lesbar: {e}"]
    ok(v == [], f"{d.name}: {', '.join(v)}")

def pruefe_stripe_shop(text):
    """Beide Lesemodi dürfen weder den Abgleich starten noch Schreibrechte erben."""
    workflow, on = lade(text)
    eingaben = (on.get("workflow_dispatch") or {}).get("inputs", {})
    modus = eingaben.get("modus", {})
    ok(set(on) == {"workflow_dispatch"} and set(eingaben) == {"modus"}, "Stripe-Shop nur mit manueller Moduswahl")
    ok(modus.get("type") == "choice" and modus.get("required") is True
       and modus.get("options") == ["workbook-pruefen", "kaufziele-pruefen", "shop-abgleichen"]
       and modus.get("default") == "workbook-pruefen", "Stripe-Shop muss standardmässig nur lesen")
    jobs = workflow["jobs"]
    ok(set(jobs) == {"pruefen", "shop"}, "Stripe-Shop braucht getrennte Lese- und Schreibjobs")
    ok(jobs["shop"].get("if") == "github.event_name == 'workflow_dispatch' && inputs.modus == 'shop-abgleichen'",
       "Stripe-Abgleich nur bei ausdrücklicher Wahl")
    if "pruefen" not in jobs:
        return
    lesen = jobs["pruefen"]
    ok(lesen.get("if") == "github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main' "
       "&& (inputs.modus == 'workbook-pruefen' || inputs.modus == 'kaufziele-pruefen')",
       "Kaufziele nur auf main prüfen")
    ok(workflow.get("permissions") == {"contents": "read"} and "permissions" not in lesen
       and "env" not in workflow and "env" not in lesen, "Lesetest darf keine Schreibrechte oder weiteren Zugänge erben")
    schritte = lesen["steps"]
    checkout = schritte[0].get("with", {})
    ok(len(schritte) == 3 and schritte[0].get("uses", "").startswith("actions/checkout@")
       and checkout.get("persist-credentials") is False and "env" not in schritte[0] and "ref" not in checkout,
       "Nur auschecken und prüfen, ohne gespeicherten Git-Zugang")
    dateien = {"/tools/shop_selfcheck.py", "/automation/stripe_sync.py", "/shop.html", "/notfall-ordner.html",
               "/danke-kit.html", "/functions/api/kit-download.js"}
    dateien.update(f"/data/{name}{sprache}.json" for name in ("kit-catalog", "shop-products", "stripe-state")
                   for sprache in ("", "-en"))
    ok(checkout.get("sparse-checkout-cone-mode") is False and set(checkout.get("sparse-checkout", "").split()) == dateien,
       "Lesetest braucht beide Kataloge, Exporte, Zuordnungen und die öffentliche Ordnerseite, keine Paketdateien")
    for auswahl, option in (("workbook-pruefen", "--stripe-link ki-sichtbarkeit-audit"),
                            ("kaufziele-pruefen", "--stripe-kaufziele")):
        treffer = [s for s in schritte[1:] if s.get("if") == f"inputs.modus == '{auswahl}'"]
        ok(len(treffer) == 1 and set(treffer[0]) == {"name", "if", "env", "run"}
           and treffer[0]["env"] == {"STRIPE_API_KEY": "${{ secrets.STRIPE_API_KEY }}"}
           and treffer[0]["run"] == "python3 -I -B tools/shop_selfcheck.py " + option
           and "continue-on-error" not in lesen, f"{auswahl} nur lesend ausführen, Fehler weitergeben")


pruefe_stripe_shop((wurzel / ".github/workflows/stripe-shop.yml").read_text(encoding="utf-8"))

if fehler:
    print("FEHLER:")
    for f in fehler:
        print(" -", f)
    print(f"{len(fehler)} von {n} Prüfungen fehlgeschlagen")
    sys.exit(1)
print(f"ok Prüfungen Workflow-Härtung: {n}")
