#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mutationsprobe der Theme-Marken-Wache für die Kaufleisten-Änderungen vom 08.12.2026 (Rizinus «Schwarz» + zweiter Tipp).

Frage: schlägt `automation/theme_marken_wache.py` an, wenn eine dieser Marken im Live-Theme fehlt?
  Positivprobe : die echten Live-Dateien (nur lesen)                                  → 0 Befunde zu diesen Marken
  Mutant 1     : blocks/buy-buttons.liquid = Sicherung VOR dem Rizinus-Block            → Befunde für LX-RIZINUS-SCHWARZ-0712 und data-lx-rz-varianten (und NUR die)
  Mutant 2     : assets/sticky-add-to-cart.js = Sicherung VOR dem zweiten Tipp         → Befunde für alle vier ZWEITER-TIPP-Marken (und NUR die)
  Mutant 3     : blocks/buy-buttons.liquid = Live-Datei ohne die POD-Leiste             → Befunde für LX-KAUFLEISTE-POD-0712 und lspod-leiste__button
Die Sicherungen liegen im Repo (dropship/rizinus-schwarz-0712/sicherung, dropship/zweiter-tipp-0712/sicherung). Schreibt nichts, Ausstieg 1 bei jeder Abweichung.

  python3 dropship/zweiter-tipp-0712/mutation_marken.py            # mit Live-Lesen (Admin-API, nur lesen)
  python3 dropship/zweiter-tipp-0712/mutation_marken.py --offline  # ohne Netz: Positivprobe entfällt, die Mutanten laufen gegen die Sicherungen
"""
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "automation"))
import theme_marken_wache as w  # noqa: E402

BUY = "blocks/buy-buttons.liquid"
STICKY = "assets/sticky-add-to-cart.js"
S_BUY = os.path.join(REPO, "dropship", "rizinus-schwarz-0712", "sicherung", "buy-buttons.liquid.vor-rizinus-0712")
S_JS = os.path.join(HIER, "sicherung", "sticky-add-to-cart.js.vor-zweiter-tipp-0712")

RIZINUS = ("LX-RIZINUS-SCHWARZ-0712", "data-lx-rz-varianten")
ZWEITER = ("LX-KAUFLEISTE-ZWEITER-TIPP-0712", "#lxBereitZeigen(an) {", "this.#lxBereitSeit < 700) return;", "lx-kaufleiste-zweiter-tipp-0712")
POD = ("LX-KAUFLEISTE-POD-0712", "lspod-leiste__button")


def lies(pfad):
    with open(pfad, encoding="utf-8") as f:
        return f.read()


def ohne_pod(text):
    """Live-Datei ohne den POD-Block (von der Anfangs- bis zur Schlussmarke)."""
    i = text.find("LX-KAUFLEISTE-POD-0712")
    j = text.rfind("/LX-KAUFLEISTE-POD-0712")
    assert i >= 0 and j > i, "POD-Block nicht gefunden"
    a = text.rfind("{%-", 0, i)            # der Kommentar-Tag davor
    b = text.find("-%}", j)                # und sein schliessendes endcomment
    return text[:a] + text[b + 3:]


def main():
    offline = "--offline" in sys.argv
    fehler = []

    def pruefe(name, ok):
        print(("OK     " if ok else "FEHLER ") + name)
        if not ok:
            fehler.append(name)

    eigene = [m for m in w.MARKEN if m[1] in RIZINUS + ZWEITER + POD]
    pruefe("alle neun Kaufleisten-Marken stehen in MARKEN", {m[1] for m in eigene} == set(RIZINUS + ZWEITER + POD))
    if len({m[1] for m in eigene}) != 9:
        print("Marken fehlen in automation/theme_marken_wache.py — Abbruch")
        return 1

    if not offline:
        live = w.live_lesen()
        dateien = {BUY: live(BUY), STICKY: live(STICKY)}
        pruefe("Live-Dateien lesbar", all(isinstance(v, str) and v for v in dateien.values()))
        b = w.befunde(dateien.get, eigene)
        pruefe(f"Positivprobe: echte Live-Dateien → 0 Befunde zu den Kaufleisten-Marken ({b[:2]})", b == [])
        mut3 = dict(dateien, **{BUY: ohne_pod(dateien[BUY])})
        b3 = w.befunde(mut3.get, eigene)
        pruefe(f"Mutant 3 (POD-Leiste raus): Befunde genau für {POD} ({len(b3)})", len(b3) == 2 and all(any(m in x for m in POD) for x in b3))
        basis = dateien
    else:
        basis = {BUY: lies(S_BUY), STICKY: lies(S_JS)}

    # Mutant 1: Sicherung vor dem Rizinus-Block
    m1 = dict(basis, **{BUY: lies(S_BUY)})
    b1 = w.befunde(m1.get, eigene)
    pruefe(f"Mutant 1 (Rizinus-Block raus): Befunde genau für {RIZINUS} ({len(b1)})", len(b1) == 2 and all(any(m in x for m in RIZINUS) for x in b1))
    # Mutant 2: Sicherung vor dem zweiten Tipp
    m2 = dict(basis, **{STICKY: lies(S_JS)})
    b2 = w.befunde(m2.get, eigene)
    pruefe(f"Mutant 2 (zweiter Tipp raus): Befunde genau für die vier ZWEITER-TIPP-Marken ({len(b2)})", len(b2) == 4 and all(any(m in x for m in ZWEITER) for x in b2))
    # Einzel-Mutanten des zweiten Tipps: jede der vier Marken einzeln aus der Live-Datei streichen → genau EIN Befund
    if not offline:
        for marke in ZWEITER:
            mut = dict(dateien, **{STICKY: dateien[STICKY].replace(marke, "")})
            bm = w.befunde(mut.get, eigene)
            pruefe(f"Einzel-Mutant: «{marke}» gestrichen → mindestens ein Befund, der sie nennt", any(marke in x for x in bm))
        for marke in RIZINUS:
            mut = dict(dateien, **{BUY: dateien[BUY].replace(marke, "")})
            bm = w.befunde(mut.get, eigene)
            pruefe(f"Einzel-Mutant: «{marke}» gestrichen → mindestens ein Befund, der sie nennt", any(marke in x for x in bm))
    print(f"\n{'ALLE GRÜN' if not fehler else str(len(fehler)) + ' ROT'}")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
