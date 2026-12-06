#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mutationsprobe E7 (06.12.2026): jede Schutzbedingung von automation/ohrclip_titel_0612.py wird in einer KOPIE (Wegwerf-Ordner) gebrochen;
der Selbsttest MUSS dann ausschlagen (Exit != 0 oder Zeitüberschreitung = hängt statt zu warnen). Vorher läuft die unveränderte Kopie und MUSS bestehen (Grundlinie).
Schreibt nie in echte Dateien und nie in echte /tmp-Dateien (nur ein tempfile-Ordner, am Ende gelöscht).
  python3 dropship/alle-aufgaben-0612/qa_e7_ohrclip_titel/mutationsprobe.py      Exit 0 = alle Mutanten erkannt
"""
import os
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HIER, "..", "..", ".."))
S = "ohrclip_titel_0612.py"
QUELLE = os.path.join(REPO, "automation", S)
zeilen, rot = [], []


def lauf(tmp):
    try:
        r = subprocess.run([sys.executable, S, "--selbsttest"], cwd=tmp, capture_output=True, text=True, timeout=40)
    except subprocess.TimeoutExpired:
        return 124, "Zeitüberschreitung (hängt)"
    letzte = (r.stdout + r.stderr).strip().splitlines()[-1:] or [""]
    return r.returncode, letzte[0][:80]


def kopie():
    tmp = tempfile.mkdtemp(prefix="e7mut_")
    shutil.copy(QUELLE, tmp)
    return tmp


def mutant(name, alt, neu):
    tmp = kopie()
    p = os.path.join(tmp, S)
    s = open(p, encoding="utf-8").read()
    assert s.count(alt) == 1, f"{name}: Mutationsanker {alt[:60]!r} kommt {s.count(alt)}x vor"
    open(p, "w", encoding="utf-8").write(s.replace(alt, neu))
    rc, letzte = lauf(tmp)
    shutil.rmtree(tmp, ignore_errors=True)
    erkannt = rc != 0
    zeilen.append(f"MUTANT {name}: rc={rc} {'erkannt ✓' if erkannt else 'NICHT ERKANNT ✗'}" + ("" if rc in (0, 1) else f" ({letzte})"))
    if not erkannt:
        rot.append(name)


tmp = kopie()
rc, letzte = lauf(tmp)
shutil.rmtree(tmp, ignore_errors=True)
zeilen.append(f"GRUNDLINIE Selbsttest: rc={rc} {'✓' if rc == 0 else '✗'} {letzte}")
if rc != 0:
    rot.append("Grundlinie")

mutant("Fundstelle darf mehrfach vorkommen (n < 1 statt n != 1)", "    if n != 1:\n        raise ValueError", "    if n < 1:\n        raise ValueError")
mutant("Fundstelle darf fehlen (n > 1 statt n != 1)", "    if n != 1:\n        raise ValueError", "    if n > 1:\n        raise ValueError")
mutant("Titel-Abweichung wird nicht geprüft", '    if live.get("title") != spec["titel_alt"]:', "    if False:")
mutant("falscher Handle wird nicht geprüft", '    if live.get("handle") != spec["handle"]:', "    if False:")
mutant("Rest-Zählung «Ohrclip» aus", "    if rest != 1:", "    if rest < 0:")
mutant("Behauptung «ohne Ohrloch» wird nicht geprüft", '    if re.search(r"ohne ohrl(?:ö|oe)cher|keine ohrl(?:ö|oe)cher erforderlich|ohne ohrloch getragen werden", text, re.I):', "    if False:")
mutant("Titel-Länge wird nicht geprüft", "    if len(neu_t) > TITEL_MAX:", "    if False:")
mutant("neuer Titel mit «Ohrclip»/ohne Ohrring-Wort wird nicht geprüft", '    if re.search(r"ohr-?clip", neu_t, re.I) or not KATEGORIE_WORT.search(neu_t):', "    if False:")
mutant("unplausible Text-Länge wird nicht geprüft", '    if len(text) > len(live.get("descriptionHtml") or "") + 1200:', "    if False:")
mutant("Idempotenz: zweiter Lauf meldet nicht «schon neu»", '        return "schon_neu", None', '        return "abbruch", "x"')
mutant("Marker ls-var-v1 bleibt nicht vorn", "    if text.startswith(MARKER):", "    if False:")
mutant("SEO-Titel: Wort darf fehlen/mehrfach stehen", '        seo_t = ersetze_einmal(seo.get("title") or "", sa, sn)', '        seo_t = (seo.get("title") or "").replace(sa, sn)')
mutant("SEO-Beschreibung: Wort darf fehlen/mehrfach stehen", '        seo_d = ersetze_einmal(seo.get("description") or "", sa, sn)', '        seo_d = (seo.get("description") or "").replace(sa, sn)')
mutant("Rückweg: fremde Änderung wird überschrieben", "    if cur != nach:", "    if False:")
mutant("Sicherung vorher.json wird überschrieben", "    if os.path.exists(VORHER):\n        return False\n", "    if False:\n        return False\n")
mutant("Klarstellungssatz verändert (nicht mehr wörtlich aus dem Auftrag)", 'KLARSTELLUNG = "Ein Artikel mit der Bezeichnung Ohrclip ist nicht automatisch', 'KLARSTELLUNG = "Ein Artikel mit der Bezeichnung Ohrclip ist automatisch')
mutant("Einleitung Vintage-Set nennt das Ohrloch nicht mehr", '         extra="Diese Huggie-Creolen trägst du durch das Ohrloch.",\n         text=[("Dieses stilvolle', '         extra="Diese Huggie-Creolen sind schön.",\n         text=[("Dieses stilvolle')
mutant("Schmetterling-Ear-Cuff nicht mehr als «unverändert» geführt", '    "schmetterling-ohrclip-ohrhaken-486336":\n        "Fotos', '    "anderes-produkt-123456":\n        "Fotos')
mutant("Rücklesen: Beschreibung wird nicht verglichen", '        for k in ("title", "descriptionHtml"):', '        for k in ("title",):')
mutant("Rücklesen: SEO wird nicht verglichen", '        for k in ("title", "description"):', '        for k in ("title",):')
mutant("Rücklesen: fehlendes Produkt wird nicht gemeldet", '            ab.append((i, "fehlt"))', "            pass")
mutant("Text-Schloss: keine Frist (hängt ewig)", "    signal.alarm(sekunden)\n", "    pass\n")

print("\n".join(zeilen))
mutanten = [z for z in zeilen if z.startswith("MUTANT")]
erkannt = [z for z in mutanten if "erkannt ✓" in z]
print(f"MUTATIONSPROBE: {len(erkannt)}/{len(mutanten)} Mutanten erkannt — " + ("alle erkannt" if not rot else "NICHT erkannt: " + "; ".join(rot)))
sys.exit(1 if rot else 0)
