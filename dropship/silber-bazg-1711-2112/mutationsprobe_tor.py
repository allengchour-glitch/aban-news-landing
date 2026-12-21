#!/usr/bin/env python3
"""Mutationsprobe für das Silber-Tor der CJ-Importer (21.12.2026, dropship/SILBER-STAU-2112.md).
Kopiert Tor, Regel, Test und die drei Importer in ein Wegwerf-Verzeichnis unter /tmp, baut je EINE Schutzbedingung aus
und erwartet, dass automation/lib/silber_tor_test.mjs dann rot wird. Das Repo selbst wird nie verändert.
Lauf: python3 dropship/silber-bazg-1711-2112/mutationsprobe_tor.py   (Exit 0 = alle Mutanten erkannt)"""
import os, shutil, subprocess, sys, tempfile

WURZEL = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
NODE = '/opt/node22/bin/node'
DATEIEN = ['automation/lib/silber_tor.mjs', 'automation/lib/silber_feingehalt.mjs', 'automation/lib/silber_tor_test.mjs',
           'automation/cj_category_fill.mjs', 'automation/cj_trending_import.mjs', 'automation/cj_sku_import.mjs']
TOR = 'automation/lib/silber_tor.mjs'
CF, TR, SK = 'automation/cj_category_fill.mjs', 'automation/cj_trending_import.mjs', 'automation/cj_sku_import.mjs'

MUTANTEN = [
    # --- Tor: jede Quelle, jede Entscheidung, Rückgabe
    (TOR, 'deutscher Titel nicht geprüft', "silberFeingehalt({ title, description: html })", "silberFeingehalt({ description: html })"),
    (TOR, 'deutsche Beschreibung nicht geprüft', "silberFeingehalt({ title, description: html })", "silberFeingehalt({ title })"),
    (TOR, 'CJ-Name nicht geprüft', "title: quelleName,", "title: '',"),
    (TOR, 'CJ-Beschreibung nicht geprüft', "description: quelleText,", "description: '',"),
    (TOR, 'CJ-Varianten nicht geprüft', "options: (varianten", "options: undefined && (varianten"),
    (TOR, 'deutscher Treffer ignoriert', "if (deutsch.treffer)", "if (false)"),
    (TOR, 'CJ-Treffer ignoriert', "if (quelle.treffer)", "if (false)"),
    (TOR, 'Grund umbenannt', "SILBER_GRUND = 'silber-feingehalt'", "SILBER_GRUND = 'silber'"),
    (TOR, 'Beleg leer', "beleg: belegText(deutsch)", "beleg: ''"),
    (TOR, 'CJ-Präfix fehlt', "beleg: 'CJ ' + belegText(quelle)", "beleg: belegText(quelle)"),
    (TOR, 'immer durch', "  return null;\n}", "  return null;\n}\nexport const _x = 1;\n"),  # Kontrolle: gleichwertig, MUSS überleben (siehe unten)
]
for datei, kurz in ((CF, 'category_fill'), (TR, 'trending'), (SK, 'sku_import')):
    MUTANTEN += [
        (datei, f'{kurz}: kein import', "import { silberSperre } from './lib/silber_tor.mjs';", "import { silberSperre as _ss } from './lib/silber_tor.mjs'; const silberSperre=_ss;"),
        (datei, f'{kurz}: Treffer ohne continue', "'cj:'+p.pid+'\\n'); done.add(String(p.pid)); continue; } }" if datei == CF else
            ("'cj:'+p.pid+'\\n'); done.add(String(p.pid)); } continue; } }" if datei == TR else "'cj:' + pid + '\\n'); continue; } }"), None),
        (datei, f'{kurz}: Treffer ohne Ledger', 'LEDGER', None),
        (datei, f'{kurz}: Treffer nie wirksam', None, None),
        (datei, f'{kurz}: Titel nicht übergeben', None, None),
        (datei, f'{kurz}: CJ-Name nicht übergeben', None, None),
        (datei, f'{kurz}: CJ-Beschreibung nicht übergeben', None, None),
        (datei, f'{kurz}: Varianten nicht übergeben', None, None),
        (datei, f'{kurz}: Tor erst nach dem Anlegen', None, None),
    ]
MUTANTEN.append((CF, 'cjschmuck wieder mit «925 Silver»', "['2909669F-96C4-457A-A425-19799F2A47BF','Charms'],['84ED4B7F",
                 "['2909669F-96C4-457A-A425-19799F2A47BF','Charms'],['552F095A-904C-40E4-A43B-0CD1CE15D29F','925 Silver'],['84ED4B7F"))
GLEICHWERTIG = {'immer durch'}  # bewusst gleichwertige Kontrolle: zeigt, dass die Probe nicht alles «erkennt»


def tor_block(src):
    a = src.index('silberSperre({')
    return a, src.index('} }', a) + 3


def mutiere(datei, name, alt, neu, src):
    if alt is not None and neu is not None:
        if src.count(alt) != 1:
            raise SystemExit(f'Mutant «{name}»: Stelle nicht eindeutig ({src.count(alt)}×)')
        return src.replace(alt, neu, 1)
    a, e = tor_block(src)
    block = src[a:e]
    if 'ohne continue' in name:
        b2 = block.replace('continue;', '', 1)
    elif 'ohne Ledger' in name:
        b2 = block.replace('fs.appendFileSync(LEDGER', 'void (0', 1)
    elif 'nie wirksam' in name:
        b2 = block.replace('if(sv)', 'if(false&&sv)', 1).replace('if (sv)', 'if (false && sv)', 1)
    elif 'Titel nicht' in name:
        b2 = block.replace('silberSperre({title, ', 'silberSperre({', 1).replace('silberSperre({ title, ', 'silberSperre({ ', 1)
    elif 'CJ-Name' in name:
        import re
        b2 = re.sub(r"quelleName\s*:[^,]*(\|\|[^,]*)*,", '', block, count=1)
    elif 'CJ-Beschreibung' in name:
        b2 = block.replace("d.description||''", "''", 1).replace("d.description || ''", "''", 1).replace("d?.description||''", "''", 1)
    elif 'Varianten nicht' in name:
        import re
        b2 = re.sub(r"varianten\s*:\s*\([^)]*\)\.map\([^)]*\)", 'varianten:[]', block, count=1)
    elif 'nach dem Anlegen' in name:
        # Block hinter die Stelle verschieben, an der angelegt wird
        rest = src[:a] + src[e:]
        ziel = rest.index('descriptionHtml:', a)
        zeilenende = rest.index('\n', ziel)
        return rest[:zeilenende + 1] + block + '\n' + rest[zeilenende + 1:]
    else:
        raise SystemExit('unbekannter Mutant ' + name)
    if b2 == block:
        raise SystemExit(f'Mutant «{name}» ändert nichts')
    return src[:a] + b2 + src[e:]


def lauf(tmp):
    r = subprocess.run([NODE, os.path.join(tmp, 'automation/lib/silber_tor_test.mjs')], env={**os.environ, 'TOR_WURZEL': tmp},
                       capture_output=True, text=True, timeout=60)
    return r.returncode


def main():
    tmp = tempfile.mkdtemp(prefix='silber_tor_mut_', dir='/tmp')
    try:
        for d in DATEIEN:
            os.makedirs(os.path.dirname(os.path.join(tmp, d)), exist_ok=True)
            shutil.copy(os.path.join(WURZEL, d), os.path.join(tmp, d))
        orig = {d: open(os.path.join(tmp, d), encoding='utf8').read() for d in DATEIEN}
        if lauf(tmp) != 0:
            print('Grundlauf ROT: Test schlägt schon ohne Mutation fehl'); return 2
        erkannt, ueberlebt, gleich_ok = 0, [], 0
        for datei, name, alt, neu in MUTANTEN:
            open(os.path.join(tmp, datei), 'w', encoding='utf8').write(mutiere(datei, name, alt, neu, orig[datei]))
            rc = lauf(tmp)
            open(os.path.join(tmp, datei), 'w', encoding='utf8').write(orig[datei])
            if name in GLEICHWERTIG:
                if rc == 0: gleich_ok += 1
                else: ueberlebt.append(name + ' (Kontrolle schlug an)')
                continue
            if rc != 0: erkannt += 1
            else: ueberlebt.append(name)
        echt = len(MUTANTEN) - len(GLEICHWERTIG)
        print(f'Mutanten erkannt: {erkannt} von {echt}; Kontrolle (gleichwertig) überlebt wie erwartet: {gleich_ok} von {len(GLEICHWERTIG)}')
        for u in ueberlebt: print('  ÜBERLEBT: ' + u)
        return 0 if not ueberlebt else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())
