// teil_als_geraet_gleichlauf_test.mjs — Importer (teil_als_geraet.mjs) und Wächter (teil_als_geraet.py)
// entscheiden gleich (16.12.2026). NUR LESEN.
//   node automation/teil_als_geraet_gleichlauf_test.mjs                    Kanarien JS + Probe gegen Python
//   PROBE=<datei.json> node automation/teil_als_geraet_gleichlauf_test.mjs  zusätzlich [[titel,en,kat,gramm,beschreibung],…]
// Exit 0 nur bei 0 falschen Kanarien UND 0 Abweichungen js≠py (Stufe UND Grund).
import { teilAlsGeraet, KANARIEN, kanarienFehler } from './teil_als_geraet.mjs';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const f = kanarienFehler();
for (const k of f) console.log(`  ✗ Kanarie «${k[0]}» / «${k[1]}» soll «${k[4]}», JS sagt «${teilAlsGeraet(k[0], k[1], k[2], k[3], k[5]).stufe}»`);
console.log(`JS-Kanarien ${KANARIEN.length - f.length}/${KANARIEN.length}`);
const proben = KANARIEN.map(k => [k[0], k[1], k[2], k[3], k[5]]);
if (process.env.PROBE && fs.existsSync(process.env.PROBE)) proben.push(...JSON.parse(fs.readFileSync(process.env.PROBE, 'utf8')));
const tmp = path.join(os.tmpdir(), `teil_gleichlauf_${process.pid}.json`);
fs.writeFileSync(tmp, JSON.stringify(proben));
const hier = path.dirname(new URL(import.meta.url).pathname);
const py = JSON.parse(execFileSync('python3', ['-c', `
import json,sys
sys.path.insert(0, ${JSON.stringify(hier)})
from teil_als_geraet import teil_als_geraet
P=json.load(open(${JSON.stringify(tmp)}))
print(json.dumps([teil_als_geraet(*p) for p in P]))`], { maxBuffer: 1 << 28 }).toString());
fs.unlinkSync(tmp);
let ab = 0;
proben.forEach((p, i) => {
  const j = teilAlsGeraet(...p);
  if (j.stufe !== py[i].stufe || j.grund !== py[i].grund || (j.klasse || null) !== (py[i].klasse || null)) {
    ab++; if (ab <= 10) console.log(`  ≠ «${p[0]}» / «${p[1]}» JS ${j.stufe}|${j.grund} PY ${py[i].stufe}|${py[i].grund}`);
  }
});
console.log(`Gleichlauf ${proben.length - ab}/${proben.length} (Abweichungen ${ab})`);
process.exit(f.length || ab ? 1 : 0);
