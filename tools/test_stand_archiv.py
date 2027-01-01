#!/usr/bin/env python3
"""Ohne Netz: python3 tools/test_stand_archiv.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stand_archiv as s

N = 0


def ok(b, was):
    global N
    N += 1
    if not b:
        raise SystemExit('ROT: ' + was)


CL = ('# Kopf\nRegeln\n\n## Stand\n**📌 2027-01-02 (neu):**\n- a\n**📌 2026-12-16 abends (alt eins; «x»):**\n- b\n  - c\n'
      '**📌 2026-12-20 (bleibt):**\n- d\n**📌 2026-11-11 (alt zwei):**\n- e\n\n### Ältere Stand-Blöcke → Datei\nText\n\n- 2026-11-10 (frueher)\n')
AR = '# Archiv\nHinweis\n\n---\n\n**📌 2026-11-10 (frueher):**\n- z\n'
c, a, alt = s.verschieben(CL, AR, '2026-12-16')
ok(len(alt) == 2, 'zwei Blöcke verschoben')
ok('- b\n  - c' not in c and '- e' not in c, 'weg aus CLAUDE.md')
ok('- a' in c and '- d' in c, 'neue Blöcke bleiben')
ok(c.index('2027-01-02') < c.index('2026-12-20'), 'Reihenfolge bleibt')
ok('- 2026-12-16 abends (alt eins; «x»)' in c and '- 2026-11-11 (alt zwei)' in c, 'Überschriften in der Liste')
ok(c.index('- 2026-12-16') < c.index('- 2026-11-10 (frueher)'), 'neue Überschriften vor den alten')
ok('**📌 2026-12-16 abends (alt eins; «x»):**\n- b\n  - c\n' in a, 'Block wörtlich im Archiv')
ok(a.index('2026-12-16 abends') < a.index('2026-11-11 (alt zwei)') < a.index('2026-11-10 (frueher)'), 'neueste zuerst')
ok(a.endswith('**📌 2026-11-10 (frueher):**\n- z\n'), 'altes Archiv unverändert')
ok('2 Blöcke vom 2026-11-11 bis 2026-12-16' in a, 'Kopf nennt Zahl und Zeitraum')
ok(c.startswith('# Kopf\nRegeln\n\n## Stand\n'), 'Kopf unverändert')
c2, a2, alt2 = s.verschieben(c, a, '2026-12-16')
ok((c2, a2, alt2) == (c, a, []), 'zweiter Lauf ändert nichts')
ok(s.verschieben(CL, AR, '2026-01-01')[2] == [], 'nichts alt genug')
ok(len(s.titel('**📌 2026-12-16 ' + 'x' * 400 + ':**\n')) <= 151, 'lange Überschrift gekürzt')
try:
    s.verschieben(CL, 'ohne Strich', '2026-12-16')
    ok(False, 'fehlende Trennlinie fällt auf')
except SystemExit as e:
    ok('Trennlinie' in str(e), 'fehlende Trennlinie fällt auf')
print(N, 'bestanden')
