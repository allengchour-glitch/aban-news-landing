#!/usr/bin/env python3
"""Mutationsprobe zu zaehlen.py: jede Bedingung einzeln ausschalten, ein Kanarienvogel muss umfallen."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); Q = open(os.path.join(H, "zaehlen.py"), encoding="utf-8").read()
M = {"VOR (für/zum)": ("if VOR.search(vor) or", "if False or"), "NACH (Optik)": ("or NACH.search(nach)", ""), "TEIL (Griff/Armband)": ("or TEIL.search(nach)", ""),
     "mit-Angabe": ('if re.search(r"(\\bmit', 'if False and re.search(r"(\\bmit'), "PU vor Leder": ('if k == "leder" and re.search(r"(\\bpu[ -]?', 'if False and re.search(r"(\\bpu[ -]?'),
     "PU im Titel": ('if k == "leder" and re.search(r"\\bpu\\b|kunstleder|lederimitat', 'if False and re.search(r"\\bpu\\b|kunstleder|lederimitat'),
     "passendes Material": ("passt = True\n            else", "pass\n            else"), "Wert nennt Material": ("and IRGEND.search(wert)", ""), "Stoff allgemein": ("or (auch and re.search(ALLG[auch], wert, re.I))", ""),
     "Kunstwort vor Leder": ("(?<!kunst)(?<!kunst-)(?<!wild)(?<!f)leder(?!", "leder(?!"),
     "Wildlederimitat": ('if k == "kunstleder" and', 'if False and'), "holzig": ("holz(?!ig)", "holz"), "Bambusgrün": ("(?!-?(?:grün|stil))", ""),
     "Hundeleine": ("|streifen|halter|führ", ""), "Fliesen": ("|- und)|fliesen", "|- und)"), "Futter- und Trinkschüssel": ("dose|- und)", "dose)")}
rest = 0
for name, (a, b) in M.items():
    assert Q.count(a) == 1, (name, Q.count(a))
    ns = {"__name__": "m"}; exec(compile(Q.replace(a, b), "m", "exec"), ns)
    rot = [c[0] for c in ns["KANARIEN"] if bool(ns["widerspruch"](c[0], c[1])) != c[2]]
    rest += not rot; print(("ok   " if rot else "ÜBERLEBT ") + name, rot[:2])
print(f"{len(M) - rest}/{len(M)} Mutationen erkannt")
