#!/usr/bin/env python3
"""Statischer Test: KI-Helfer-Workflows hängen am einen täglichen Cron (tages-update.yml), ohne eigenen Zeitplan.
Hintergrund: Regel des Repos «Crons nur einzeln und höchstens 1x täglich»; die eigenen Crons des Wächters (alle 3 Stunden)
und der Artikel (Di/Fr) haben am 03./04.12.2026 nie gefeuert. Ohne Netz, nur Textprüfung (kein PyYAML nötig)."""
import os, re, sys

WURZEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
WF = lambda n: open(os.path.join(WURZEL, ".github", "workflows", n + ".yml"), encoding="utf-8").read()
n = 0


def ok(c, m):
    global n
    assert c, m
    n += 1


def kopf(text):
    """Der `on:`-Block (bis zum nächsten Schlüssel ohne Einrückung)."""
    m = re.search(r"^on:\n((?:[ \t]+.*\n|\n)+)", text, re.M)
    return m.group(1) if m else ""


def eingaben(on_block, trigger):
    """Namen der Eingaben unter einem Trigger (workflow_call oder workflow_dispatch)."""
    m = re.search(rf"^  {trigger}:\n((?:    .*\n|\n)*)", on_block, re.M)
    if not m:
        return None
    return set(re.findall(r"^      (\w+):\s*$", m.group(1), re.M))


NAMEN = ["ki-helfer-waechter", "ki-helfer-bericht", "vorlagen-artikel", "buero-zentrale"]
tages = WF("tages-update")
for name in NAMEN:
    t = WF(name)
    on = kopf(t)
    ok("  workflow_call:" in on, f"{name}: workflow_call fehlt")
    ok("  workflow_dispatch:" in on, f"{name}: Handstart fehlt")
    ok("schedule:" not in on and not re.search(r"^\s*-?\s*cron:", t, re.M), f"{name}: eigener Zeitplan (Regel: nur tages-update.yml hat einen Cron)")
    ok(f"uses: ./.github/workflows/{name}.yml" in tages, f"{name}: wird in tages-update.yml nicht aufgerufen")
    # Aufruf-Job: eigener Block mit if: always() und secrets: inherit
    m = re.search(rf"^  ([\w-]+):\n((?:    .*\n|\n)*?    uses: \./\.github/workflows/{name}\.yml\n(?:    .*\n)*)", tages, re.M)
    ok(m is not None, f"{name}: Aufruf-Job nicht gefunden")
    block = m.group(2)
    ok("if: always()" in block, f"{name}: Aufruf muss mit if: always() laufen, damit ein Fehler davor ihn nicht verhindert")
    ok("secrets: inherit" in block, f"{name}: secrets: inherit fehlt")
    ok("needs:" not in block, f"{name}: soll von keinem anderen Job abhängen")
    # Jede benutzte Eingabe ist bei beiden Triggern deklariert
    benutzt = set(re.findall(r"\binputs\.(\w+)", t))
    for trigger in ("workflow_call", "workflow_dispatch"):
        deklariert = eingaben(on, trigger)
        ok(deklariert is not None, f"{name}: {trigger} ohne Eingaben-Block")
        ok(benutzt <= deklariert, f"{name}: {trigger} deklariert {sorted(benutzt - deklariert)} nicht")
    ok("github.event_name == 'workflow_dispatch' && inputs" not in t, f"{name}: Auswertung nur für den Handstart; aus dem Aufruf käme sie nie an")

# Berechtigungen des Aufrufers genügen für den schreibenden Artikel-Workflow
kopf_perm = re.search(r"^permissions:\n((?:  .*\n)+)", tages, re.M).group(1)
ok("contents: write" in kopf_perm and "actions: write" in kopf_perm, "tages-update.yml: contents und actions müssen write sein (Artikel committet und startet den Deploy)")
ok(re.search(r"^permissions:\n((?:  .*\n)+)", WF("vorlagen-artikel"), re.M).group(1).count("write") == 2, "vorlagen-artikel: genau contents und actions write")
# Der Takt steht im Skript, der Handstart kann ihn übergehen
v = WF("vorlagen-artikel")
ok("MIN_ABSTAND_TAGE: ${{ inputs.abstand_ignorieren && '0' || '3' }}" in v, "vorlagen-artikel: Takt (Abstand 3 Tage) nicht gesetzt")
# Der Wächter macht aus dem Aufruf die echte Demo-Anfrage
ok(re.search(r"ki-helfer-waechter\.yml\n    with:\n      echt: true", tages) is not None, "tages-update: Wächter ohne echte Demo-Anfrage")
# Der Deploy der Hauptseite hängt nicht mehr an der Büro-Zentrale (sie committet nichts: 4 blinde Deploys am Tag).
ok("workflow_run" not in WF("cf-deploy-mainsite"), "cf-deploy-mainsite: workflow_run-Auslöser ist zurück")
# Der Wächter-Job checkt nur eine feste Dateiliste aus: jede Datei, die dieser Test liest, muss darin stehen
# (05.12.2026: cf-deploy-mainsite.yml fehlte, der Test brach im Wächter-Job ab, der Wächter lief gar nicht).
def sparse_liste(text):
    m = re.search(r"sparse-checkout: \|\n((?:            .*\n)+)", text)
    return {z.strip() for z in m.group(1).splitlines()} if m else set()
liste = sparse_liste(WF("ki-helfer-waechter"))
# Die gelesenen Dateien kommen aus dem Quelltext dieses Tests (jeder WF("...")-Aufruf), nicht aus einer Handliste:
# am 07.12.2026 fehlte buero-tagespflege.yml, weil sie nur im Test, nicht in der Liste stand (Wächter rot).
_quelle = open(__file__, encoding="utf-8").read()
gelesen = {f".github/workflows/{n_}.yml" for n_ in NAMEN + re.findall(r'WF\("([\w-]+)"\)', _quelle)}
ok(gelesen <= liste, f"Sparse-Checkout des Wächters fehlt: {sorted(gelesen - liste)}")
ok("automation/ki_helfer_workflows_test.py" in liste, "Sparse-Checkout des Wächters ohne diesen Test")
# Ein roter KI-Helfer-Job muss gemeldet werden (auch wenn er vor dem Skript scheitert).
m = re.search(r"^  ki-helfer-melden:\n((?:    .*\n|\n)+)", tages, re.M)
ok(m is not None, "tages-update: Job ki-helfer-melden fehlt")
if m:
    b = m.group(1)
    for n_ in NAMEN:
        ok(n_ in b.split("steps:")[0], f"ki-helfer-melden: wartet nicht auf {n_}")
    ok("contains(needs.*.result, 'failure')" in b, "ki-helfer-melden: läuft nicht bei Fehler")
    ok("TELEGRAM_BOT_TOKEN" in b and "TELEGRAM_CHAT_ID" in b, "ki-helfer-melden: Telegram-Zugang fehlt")
# Büro-Pflege im Tages-Update: Tests laufen schon bei jedem PR, der tägliche Aufruf überspringt sie, der Pflege-Schritt läuft trotzdem.
bp = WF("buero-tagespflege")
ok("tests: 'nein'" in tages.split("buero-pflege:")[1].split("\n\n")[0], "tages-update: buero-pflege ohne tests: false")
ok("inputs.tests != 'nein'" in bp, "buero-tagespflege: tests-Job ist nicht abschaltbar")
ok("needs.tests.result != 'failure'" in bp and "if: always()" in bp, "buero-tagespflege: pflege läuft nicht, wenn tests übersprungen wird")
print(f"ok Prüfungen KI-Helfer-Workflows: {n}")
