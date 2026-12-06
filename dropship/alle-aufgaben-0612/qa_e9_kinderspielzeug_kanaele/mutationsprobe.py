#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mutationsprobe E9 (06.12.2026): jede Schutzbedingung wird in einer KOPIE (Wegwerf-Ordner) gebrochen; der zugehörige Selbsttest MUSS dann ausschlagen.
Vorher läuft jede Datei unverändert und MUSS bestehen (Grundlinie). Schreibt nie in echte Dateien und nie nach /tmp (nur tempfile-Ordner, am Ende gelöscht).
  python3 dropship/alle-aufgaben-0612/qa_e9_kinderspielzeug_kanaele/mutationsprobe.py      Exit 0 = alle Mutanten erkannt
"""
import os
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HIER, "..", "..", ".."))
A = os.path.join(REPO, "automation")
NODE = "/opt/node22/bin/node"
zeilen, rot = [], []


def kopie(dateien):
    tmp = tempfile.mkdtemp(prefix="e9mut_")
    for d in dateien:
        shutil.copy(os.path.join(A, d), tmp)
    return tmp


def aendern(tmp, datei, alt, neu):
    p = os.path.join(tmp, datei)
    s = open(p, encoding="utf-8").read()
    assert s.count(alt) == 1, f"{datei}: Mutationsanker {alt[:50]!r} kommt {s.count(alt)}x vor"
    open(p, "w", encoding="utf-8").write(s.replace(alt, neu))


def lauf(tmp, kommando):
    r = subprocess.run(kommando, cwd=tmp, capture_output=True, text=True, timeout=300)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1:] or [""]


def grundlinie(name, dateien, kommando):
    tmp = kopie(dateien)
    rc, letzte = lauf(tmp, kommando)
    shutil.rmtree(tmp, ignore_errors=True)
    zeilen.append(f"GRUNDLINIE {name}: rc={rc} {'✓' if rc == 0 else '✗'} {letzte[0][:70]}")
    if rc != 0:
        rot.append("Grundlinie " + name)


def mutant(name, dateien, kommando, datei, alt, neu):
    tmp = kopie(dateien)
    aendern(tmp, datei, alt, neu)
    rc, letzte = lauf(tmp, kommando)
    shutil.rmtree(tmp, ignore_errors=True)
    erkannt = rc != 0
    zeilen.append(f"MUTANT {name}: rc={rc} {'erkannt ✓' if erkannt else 'NICHT ERKANNT ✗'}")
    if not erkannt:
        rot.append(name)


S = "kinder_erwachsenenpuppen_0612.py"
SK = ["kinder_erwachsenenpuppen_0612.py", "erwachsenen_puppe.regex"]
cmd_s = [sys.executable, S, "--selbsttest"]
grundlinie("Skript-Selbsttest", SK, cmd_s)
mutant("Skript: Online Store in KANAELE", SK, cmd_s, S, '"Shop": "gid://shopify/Publication/301971014017",', '"Shop": "gid://shopify/Publication/301971014017",\n    "Online Store": "gid://shopify/Publication/301970915713",')
mutant("Skript: Tag spielzeug-ch-front fehlt", SK, cmd_s, S, 'TAGS_WEG = ("kat-kinder-baby", "sort-kinder-baby", "spielzeug-ch-front")', 'TAGS_WEG = ("kat-kinder-baby", "sort-kinder-baby")')
mutant("Skript: Fremd-Tag kostuem-accessoire mit entfernt", SK, cmd_s, S, 'TAGS_WEG = ("kat-kinder-baby", "sort-kinder-baby", "spielzeug-ch-front")', 'TAGS_WEG = ("kat-kinder-baby", "sort-kinder-baby", "spielzeug-ch-front", "kostuem-accessoire")')
mutant("Skript: Sicherung überschreibt", SK, cmd_s, S, "    if os.path.exists(VORHER):\n        return False\n", "    if False:\n        return False\n")
mutant("Skript: Kanal-Name wird nicht geprüft", SK, cmd_s, S, "if pid in NIE_ANFASSEN or live.get(pid) != name:", "if pid in NIE_ANFASSEN:")
mutant("Skript: Regel erkennt Frauenpuppe nicht", SK, cmd_s, S, "ERWACHSENEN_PUPPE = re.compile(", "ERWACHSENEN_PUPPE = re.compile(r'sex-?puppe') or re.compile(")
# Regeldatei selbst gebrochen
tmp = kopie(SK)
open(os.path.join(tmp, "erwachsenen_puppe.regex"), "w").write("(?:sex|liebes|erwachsenen)-?puppe|love[ -]?doll\n")
rc, _ = lauf(tmp, cmd_s)
shutil.rmtree(tmp, ignore_errors=True)
zeilen.append(f"MUTANT Regeldatei ohne frauen/männer (Skript-Test): rc={rc} {'erkannt ✓' if rc else 'NICHT ERKANNT ✗'}")
if not rc:
    rot.append("Regeldatei ohne frauen/männer")

K = "kategorie_rein_2.py"
KK = ["kategorie_rein_2.py", "eimer_etikette.py", "erwachsenen_puppe.regex"]
cmd_k = [sys.executable, K, "--selbsttest"]
grundlinie("kategorie_rein_2 Kanarien", KK, cmd_k)
mutant("kategorie_rein_2: kern_ban ohne Erwachsenen-Regel", KK, cmd_k, K, 'kern_ban=R(ERWACHSENEN_PUPPE + "|" + r"für (ruhige )?', 'kern_ban=R(r"für (ruhige )?')
mutant("kategorie_rein_2: ban ohne Erwachsenen-Regel", KK, cmd_k, K, 'ban=R(ERWACHSENEN_PUPPE + "|" + r"babyliss|babydoll|', 'ban=R(r"babyliss|babydoll|')

J = "test_erwachsenen_puppe.mjs"
JJ = ["test_erwachsenen_puppe.mjs", "erwachsenen_puppe.regex", "fortura_import.mjs", "fortura_import_grouped.mjs"]
cmd_j = [NODE, J]
grundlinie("Importer-Test (beide forturaType)", JJ, cmd_j)
zeile = "  if(ERWACHSENEN_PUPPE.test(tl))return 'Kostüme & Verkleidung';   // gleicher Rückfall wie am Ende dieser Funktion (kein Spielzeug, kein Kinder-Kanal)\n"
mutant("fortura_import.mjs: Früh-Rückgabe fehlt", JJ, cmd_j, "fortura_import.mjs", zeile, "")
mutant("fortura_import_grouped.mjs: Früh-Rückgabe fehlt", JJ, cmd_j, "fortura_import_grouped.mjs", zeile, "")
tmp = kopie(JJ)                      # echte Reihenfolge-Mutante: die Früh-Rückgabe steht HINTER der Spielzeug-Regel (`puppe\b` greift zuerst)
p = os.path.join(tmp, "fortura_import.mjs")
s = open(p, encoding="utf-8").read()
assert s.count(zeile) == 1
s = s.replace(zeile, "")
i = s.index("return 'Spielzeug & Spiele';")
j = s.index("\n", i) + 1
open(p, "w", encoding="utf-8").write(s[:j] + zeile + s[j:])
rc, _ = lauf(tmp, cmd_j)
shutil.rmtree(tmp, ignore_errors=True)
zeilen.append(f"MUTANT fortura_import.mjs: Regel hinter der Spielzeug-Regel (falsche Reihenfolge): rc={rc} {'erkannt ✓' if rc else 'NICHT ERKANNT ✗'}")
if not rc:
    rot.append("Reihenfolge hinter Spielzeug-Regel")
tmp = kopie(JJ)
open(os.path.join(tmp, "erwachsenen_puppe.regex"), "w").write("(?:sex|liebes|erwachsenen)-?puppe\n")
rc, _ = lauf(tmp, cmd_j)
shutil.rmtree(tmp, ignore_errors=True)
zeilen.append(f"MUTANT Regeldatei ohne frauen/männer (Importer-Test): rc={rc} {'erkannt ✓' if rc else 'NICHT ERKANNT ✗'}")
if not rc:
    rot.append("Regeldatei ohne frauen/männer (JS)")

n = sum(1 for z in zeilen if z.startswith("MUTANT"))
zeilen.append(f"MUTATIONSPROBE: {n - len([r for r in rot if not r.startswith('Grundlinie')])}/{n} Mutanten erkannt" + (" — FEHLER: " + "; ".join(rot) if rot else " — alle erkannt"))
print("\n".join(zeilen))
sys.exit(1 if rot else 0)
