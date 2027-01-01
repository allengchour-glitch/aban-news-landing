#!/usr/bin/env python3
"""Ältere Stand-Blöcke aus CLAUDE.md in dropship/STAND-ARCHIV.md verschieben (unverändert).

CLAUDE.md wird bei jedem Zug jeder Sitzung mitgeladen; lange Stand-Listen kosten darum bei jedem Schritt.
Aufruf im Repo-Wurzelordner:
    python3 tools/stand_archiv.py 2026-12-16            Trockenlauf: was würde verschoben
    python3 tools/stand_archiv.py 2026-12-16 --schreiben
Verschoben werden Blöcke, deren Datum höchstens so alt ist wie angegeben (also bis und mit diesem Tag).
Geprüft wird, dass jeder verschobene Block danach wörtlich im Archiv steht und keiner verloren geht.
"""
import re
import sys

CL, AR = 'CLAUDE.md', 'dropship/STAND-ARCHIV.md'
KOPF = re.compile(r'(?m)^(?=\*\*📌 )')
DATUM = re.compile(r'\*\*📌 (\d{4}-\d\d-\d\d)')
LISTE = '### Ältere Stand-Blöcke'


def zerlegen(text):
    """-> (Teil vor dem ersten Block, [Blöcke], Teil ab der Archivliste)"""
    a = text.index('\n## Stand') + 1
    i = text.index(LISTE)
    vor, mitte, rest = text[:a], text[a:i], text[i:]
    teile = KOPF.split(mitte)
    return vor + teile[0], teile[1:], rest


def titel(block, n=150):
    t = re.sub(r'\*\*', '', block.split('\n', 1)[0]).replace('📌 ', '').strip().rstrip(':')
    return t if len(t) <= n else t[:n].rstrip() + '…'


def verschieben(cl, ar, bis):
    vor, bloecke, rest = zerlegen(cl)
    alt = [b for b in bloecke if (m := DATUM.match(b)) and m.group(1) <= bis]
    neu = [b for b in bloecke if b not in alt]
    if not alt:
        return cl, ar, []
    kopf, strich, koerper = ar.partition('\n---\n')
    if not strich:
        raise SystemExit('Archiv: Trennlinie fehlt')
    tage = sorted(DATUM.match(b).group(1) for b in alt)
    kopf = kopf.rstrip('\n') + f'\n\nDazugekommen: {len(alt)} Blöcke vom {tage[0]} bis {tage[-1]}, unverändert (ganz oben).\n'
    ar2 = kopf + '\n---\n\n' + ''.join(b if b.endswith('\n') else b + '\n' for b in alt).rstrip('\n') + '\n' + koerper
    zeilen = rest.split('\n')
    j = next(k for k, z in enumerate(zeilen) if z.startswith('- 20'))
    zeilen[j:j] = ['- ' + titel(b) for b in alt]
    cl2 = vor + ''.join(neu) + '\n'.join(zeilen)
    for b in alt:
        if b.rstrip('\n') not in ar2:
            raise SystemExit('Block fehlt im Archiv: ' + titel(b))
    for b in neu:
        if b not in cl2:
            raise SystemExit('Block fehlt in CLAUDE.md: ' + titel(b))
    if koerper not in ar2:
        raise SystemExit('Altes Archiv verändert')
    return cl2, ar2, alt


if __name__ == '__main__':
    if len(sys.argv) < 2 or not re.fullmatch(r'\d{4}-\d\d-\d\d', sys.argv[1]):
        raise SystemExit(__doc__)
    cl, ar = open(CL, encoding='utf8').read(), open(AR, encoding='utf8').read()
    c2, a2, alt = verschieben(cl, ar, sys.argv[1])
    print(f'{len(alt)} Blöcke, CLAUDE.md {len(cl.encode())} -> {len(c2.encode())} Byte, Archiv {len(ar.encode())} -> {len(a2.encode())} Byte')
    if '--schreiben' in sys.argv and alt:
        open(CL, 'w', encoding='utf8').write(c2)
        open(AR, 'w', encoding='utf8').write(a2)
        print('geschrieben')
