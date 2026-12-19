#!/usr/bin/env python3
"""rauchzubehoer_mutationsprobe.py — Selbsttest der Rauchzubehör-Regel (19.12.2026).

1. Kanarien aus data/rauchzubehoer_regel.json (alle muessen stimmen).
2. Mutationsprobe JE BEDINGUNG: jede Alternative von `treffer` und `nicht` wird einzeln ausgebaut ((?!) bzw. Lookaround weg);
   mindestens ein Kanarienvogel MUSS kippen, sonst entscheidet diese Bedingung nie allein (= ungeprueft).
Die Probe arbeitet auf kompilierten Kopien im Speicher (monkeypatch), schreibt keine Datei.
Aufruf: python3 automation/rauchzubehoer_mutationsprobe.py   Exit 0 nur bei 0 Fehlern."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import google_sperrliste as gs


def top_alternativen(p):
    teile, tiefe, cur, esc = [], 0, "", False
    for ch in p:
        if esc:
            cur += ch; esc = False; continue
        if ch == "\\":
            cur += ch; esc = True; continue
        if ch == "(":
            tiefe += 1
        elif ch == ")":
            tiefe -= 1
        if ch == "|" and tiefe == 0:
            teile.append(cur); cur = ""
        else:
            cur += ch
    teile.append(cur)
    return teile


def fehler_mit(treffer, nicht):
    a, b = gs.RAUCH_TREFFER, gs.RAUCH_NICHT
    gs.RAUCH_TREFFER, gs.RAUCH_NICHT = re.compile(treffer), re.compile(nicht)
    try:
        return [t for t, ty, e in gs.RAUCH_KANARIEN if bool(gs.ist_rauchzubehoer(t, ty)) != e]
    finally:
        gs.RAUCH_TREFFER, gs.RAUCH_NICHT = a, b


def main():
    n, f = gs.rauch_kanarien()
    print(f"Kanarien: {n}, falsch: {len(f)}")
    for t, e in f:
        print(f"  FEHLER «{t}» erwartet {e}")
    fehl = len(f)
    T, N = gs._RAUCH["treffer"], gs._RAUCH["nicht"]
    ta, na = top_alternativen(T), top_alternativen(N)
    mut = 0
    for i, alt in enumerate(ta):
        # a) ganze Alternative aus
        m = "|".join("(?!)" if j == i else x for j, x in enumerate(ta))
        k = fehler_mit(m, N); mut += 1
        if not k:
            fehl += 1; print(f"  NICHT ERKANNT (treffer aus): {alt}")
        # b) Wortgrenzen (Lookaround) dieser Alternative ausbauen
        if "(?<!" in alt or re.search(r"\(\?![^)]*\]\)", alt):
            ohne = re.sub(r"\(\?<![^)]*\)|\(\?![^)]*\)", "", alt).replace("(?:", "(?:")
            if ohne != alt:
                m = "|".join(ohne if j == i else x for j, x in enumerate(ta))
                k = fehler_mit(m, N); mut += 1
                if not k:
                    fehl += 1; print(f"  NICHT ERKANNT (Wortgrenze aus): {alt}")
    for i, alt in enumerate(na):
        m = "|".join("(?!)" if j == i else x for j, x in enumerate(na))
        k = fehler_mit(T, m); mut += 1
        if not k:
            fehl += 1; print(f"  NICHT ERKANNT (nicht aus): {alt}")
    print(f"Mutationen: {mut}, nicht erkannt: {fehl - len(f)}")
    # Gegenprobe der Probe: eine absichtlich kaputte Regel MUSS auffallen
    if not fehler_mit("(?!)", N):
        fehl += 1; print("  SELBSTTEST DER PROBE: leere Trefferregel blieb unbemerkt")
    print("FERTIG:", "OK" if not fehl else f"{fehl} Fehler")
    return 1 if fehl else 0


if __name__ == "__main__":
    sys.exit(main())
