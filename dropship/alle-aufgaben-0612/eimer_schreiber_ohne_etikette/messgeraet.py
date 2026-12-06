#!/usr/bin/env python3
"""Messgerät «Schleifen-Schreiber ohne Eimer-Etikette» (06.12.2026, Inventar eimer_schreiber_ohne_etikette). NUR LESEN.

Warum: das Inventar schätzte mit einer Regex über Wörter («mutation», «productUpdate» …) und kannte keine Helfer-Importe. Dieses Gerät liest den
Quelltext als Syntaxbaum und zählt je Skript
  stellen   = Aufrufe, deren Text-Argument eine GraphQL-«mutation» ist (auch über eine Namens-Konstante), Kommentare/Docstrings zählen NICHT
  schleife  = davon Stellen in einer Schleife/Comprehension, oder in einer Funktion, die irgendwo in einer Schleife (oder per map/submit) aufgerufen wird
  etikette  = direkt (eigener nachlauf-Aufruf) | huelle:<kette> (ein importiertes Modul bis Tiefe 3 ruft nachlauf) | keine
Ein Skript ist erst ein «Schleifen-Schreiber ohne Etikette», wenn schleife > 0 UND etikette == keine. «huelle» ist grob (ein Import beweist nicht,
dass der Schreibweg dort entlangläuft) — die Kernwege sind deshalb zusätzlich in automation/test_eimer_schreiber.py funktional belegt.
  python3 messgeraet.py            Tabelle für die 18 Kandidaten (TSV nach stdout)
  python3 messgeraet.py --selbsttest   Köder: muss ausschlagen UND schweigen (Gegenprobe in beide Richtungen)"""
import ast
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
AUTO = os.path.join(REPO, "automation")
MUT = re.compile(r"\bmutation\b\s*[({$]", re.I)
SCHLEIFE = (ast.For, ast.While, ast.AsyncFor, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
KANDIDATEN = ("merchant_sperre_durchsetzen bestseller_rotation headless_spiegel gruppenstempel_typ gender_aus_titel cj_stecker_eu_setzen "
              "bild_quadrat_auffuellen kosten_export_bauen aktiv_ohne_bild_wache bb_unrentabel_guard medizin_zweck_guard medizinprodukte_guard "
              "cj_ausgelistet_sichtbar faq_preise_nachziehen farbcode_rein_melden snippet_rankende_seiten tiktok_cowork_auftrag tresor").split()


def _eltern(baum):
    for k in ast.walk(baum):
        for c in ast.iter_child_nodes(k):
            c._eltern = k


def _texte(k):
    """Alle Text-Konstanten direkt in einem Argument (Konstante, f-String, a + b, Klammer) — nicht aus verschachtelten Aufrufen."""
    if isinstance(k, ast.Constant) and isinstance(k.value, str):
        yield k.value
    elif isinstance(k, ast.JoinedStr):
        for v in k.values:
            yield from _texte(v)
    elif isinstance(k, ast.BinOp):
        yield from _texte(k.left)
        yield from _texte(k.right)


def analysiere(quelle):
    baum = ast.parse(quelle)
    _eltern(baum)
    konst = {}                                   # NAME = "mutation(…" → Name zählt als Mutationstext
    for k in ast.walk(baum):
        if isinstance(k, ast.Assign) and len(k.targets) == 1 and isinstance(k.targets[0], ast.Name):
            if any(MUT.search(t) for t in _texte(k.value)):
                konst[k.targets[0].id] = True
    stellen = []
    for k in ast.walk(baum):
        if isinstance(k, ast.Call) and any(MUT.search(t) for a in k.args for t in _texte(a) if a is not None) or \
           isinstance(k, ast.Call) and any(isinstance(a, ast.Name) and a.id in konst for a in k.args):
            stellen.append(k)

    def umschliessend(k):
        while hasattr(k, "_eltern"):
            k = k._eltern
            if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef)):
                return k
        return None

    def in_schleife_lokal(k):
        while hasattr(k, "_eltern"):
            k = k._eltern
            if isinstance(k, SCHLEIFE):
                return True
            if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef)):
                return False
        return False

    def name_von(c):
        return c.func.id if isinstance(c.func, ast.Name) else c.func.attr if isinstance(c.func, ast.Attribute) else None

    funktionen = {k.name for k in ast.walk(baum) if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef))}
    laut = set()                                  # Funktionen, die irgendwo in einer Schleife (oder per map/submit) laufen
    for k in ast.walk(baum):
        if isinstance(k, ast.Call):
            n = name_von(k)
            if n in funktionen and in_schleife_lokal(k):
                laut.add(n)
            if n in ("map", "submit", "starmap"):
                laut.update(a.id for a in k.args if isinstance(a, ast.Name) and a.id in funktionen)
    for _ in range(4):                            # Fixpunkt: wer aus einer lauten Funktion gerufen wird, ist auch laut
        for k in ast.walk(baum):
            if isinstance(k, ast.Call) and name_von(k) in funktionen:
                f = umschliessend(k)
                if f is not None and f.name in laut:
                    laut.add(name_von(k))
    schleife = [k for k in stellen if in_schleife_lokal(k) or (umschliessend(k) is not None and umschliessend(k).name in laut)]
    direkt = any(isinstance(k, ast.Call) and name_von(k) in ("nachlauf", "_nachlauf") for k in ast.walk(baum))
    importe = {a.name.split(".")[0] for k in ast.walk(baum) if isinstance(k, ast.Import) for a in k.names}
    importe |= {k.module.split(".")[0] for k in ast.walk(baum) if isinstance(k, ast.ImportFrom) and k.module}
    return len(stellen), len(schleife), direkt, importe


def huelle(importe, tiefe=3, gesehen=None, kette=""):
    gesehen = gesehen if gesehen is not None else set()
    for m in sorted(importe):
        p = os.path.join(AUTO, m + ".py")
        if m in gesehen or not os.path.exists(p) or m == "eimer_etikette":
            continue
        gesehen.add(m)
        try:
            _, _, d, imp = analysiere(open(p, encoding="utf-8").read())
        except SyntaxError:
            continue
        if d:
            return kette + m
        if tiefe > 1:
            r = huelle(imp, tiefe - 1, gesehen, kette + m + ">")
            if r:
                return r
    return ""


def urteil(quelle):
    stellen, schleife, direkt, importe = analysiere(quelle)
    h = "" if direkt else huelle(importe)
    etikette = "direkt" if direkt else (f"huelle:{h}" if h else "keine")
    return stellen, schleife, etikette


def selbsttest():
    fehler = []
    ok = lambda b, t: b or fehler.append(t)
    # Köder 1: Mutation in einer Schleife, keine Etikette → MUSS ausschlagen
    ok(urteil("def g(q): pass\nfor p in ps:\n    g('mutation($i:ID!){productUpdate(id:$i){x}}')")[1:] == (1, "keine"), "Schleife ohne Etikette nicht erkannt")
    # Köder 2: dasselbe MIT nachlauf-Aufruf → MUSS schweigen (etikette direkt)
    ok(urteil("for p in ps:\n    d = g('mutation{x}')\n    nachlauf(d)")[1:] == (1, "direkt"), "direkte Etikette nicht erkannt")
    # Köder 3: einzelne Mutation ohne Schleife → keine Schleifen-Stelle
    ok(urteil("g('mutation($i:ID!){x}')")[:2] == (1, 0), "Einzelmutation fälschlich als Schleife")
    # Köder 4: «Mutation» nur in Kommentar/Docstring → 0 Stellen (die Regex des Inventars hätte hier gezählt)
    ok(urteil('"""eine geglückte mutation ohne userErrors"""\n# mutation(\nprint("fertig")')[:2] == (0, 0), "Docstring/Kommentar als Mutation gezählt")
    # Köder 5: Mutationstext in Namens-Konstante, Aufruf in Funktion, die in einer Schleife läuft → Schleife
    ok(urteil("M = 'mutation($i:ID!){x}'\ndef schreibe(p):\n    g(M, p)\nfor p in ps:\n    schreibe(p)")[:2] == (1, 1), "Konstante + Funktion in Schleife nicht erkannt")
    # Köder 6: Funktion per ThreadPool.map → Schleife
    ok(urteil("def paket(t):\n    g('mutation{a b}')\nex.map(paket, teile)")[:2] == (1, 1), "ex.map nicht als Schleife erkannt")
    # Köder 7: Funktion nur einmal aufgerufen → keine Schleife
    ok(urteil("def einmal():\n    g('mutation{a}')\neinmal()")[:2] == (1, 0), "Einmal-Funktion fälschlich als Schleife")
    # Köder 8: f-String und Verkettung zählen
    ok(urteil("for p in ps:\n    g('mutation(' + '$i:ID!){x}')")[:2] == (1, 1), "Verkettung nicht erkannt")
    if fehler:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(fehler))
        return 1
    print("SELBSTTEST OK (8 Köder: Schleife ohne/mit Etikette, Einzelaufruf, Docstring, Konstante, map, Einmal-Funktion, Verkettung)")
    return 0


def main():
    print("skript\tmutationsstellen\tdavon_in_schleife\tetikette\turteil")
    for n in KANDIDATEN:
        p = os.path.join(AUTO, n + ".py")
        stellen, schleife, etik = urteil(open(p, encoding="utf-8").read())
        if schleife and etik == "keine":
            u = "SCHLEIFEN-SCHREIBER OHNE ETIKETTE (Last je Lauf aus Log prüfen)"
        elif schleife:
            u = "Schleife, aber an der Etikette"
        elif stellen:
            u = "nur Einzelschreibungen (je Fund)"
        else:
            u = "keine Mutation im Code (nur Lesen/Bulk)"
        print(f"{n}\t{stellen}\t{schleife}\t{etik}\t{u}")


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main())
