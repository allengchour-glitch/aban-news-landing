// gefahrgut_regel_test.mjs — Kanarien, Mutationsprobe, Gleichlauf JS=PY und Verdrahtung der Gefahrgut-Regel (17.12.2026, Folgeaufgabe 34).
// NUR LESEN, kein Netz, schreibt nur eine Wegwerf-Datei im Temp-Ordner.
//   node automation/gefahrgut_regel_test.mjs                 alles
//   PROBE=<datei.json> node …                                zusätzlich [[titel, en, text], …] gegen Python
// Exit 0 nur bei 0 falschen Kanarien, jeder Bedingung bewacht (JS und PY), 0 Abweichungen JS≠PY und Tor in allen 4 Importern.
import { gefahrgut, KANARIEN, SCHUTZ, kanarienFehler } from './gefahrgut_regel.mjs';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const f = kanarienFehler();
for (const k of f) console.log(`  ✗ «${k[0]}» / «${k[1]}» soll ${k[2] || '-'}/${k[3] || '-'}, JS ${k[4] || '-'}/${k[5] || '-'}`);
console.log(`JS-Kanarien ${KANARIEN.length - f.length}/${KANARIEN.length}`);
const tot = f.length ? SCHUTZ : SCHUTZ.filter((s) => kanarienFehler(new Set([s])).length === 0);
console.log(`JS-Mutationsprobe ${SCHUTZ.length - tot.length}/${SCHUTZ.length}${tot.length ? ' — unbewacht: ' + tot.join(', ') : ''}`);

const proben = KANARIEN.map((k) => [k[0], k[1], k[2]]);
proben.push(   // Ränder: Umlaute an Wortgrenzen, Gross-/Kleinschreibung, HTML
  ['Öl-Feuerzeug', '', ''], ['FEUERZEUG BUTAN', '', ''], ['Feuerzeug', 'Lighter', '<p>Brennstoff: <b>Kerosin</b></p>'],
  ['Gastgeschenk Feuerzeug-Etui', '', ''], ['Lasergravur-Set', '', ''], ['Kettensäge Benzin 2-Takt', '', ''],
);
if (process.env.PROBE && fs.existsSync(process.env.PROBE)) proben.push(...JSON.parse(fs.readFileSync(process.env.PROBE, 'utf8')));
const tmp = path.join(os.tmpdir(), `gefahrgut_gleichlauf_${process.pid}.json`);
fs.writeFileSync(tmp, JSON.stringify(proben));
const hier = path.dirname(new URL(import.meta.url).pathname);
let py;
try {
  py = JSON.parse(execFileSync('python3', ['-c', `
import json,sys
sys.path.insert(0, ${JSON.stringify(hier)})
from gefahrgut_regel import gefahrgut, kanarien_fehler, SCHUTZ
P=json.load(open(${JSON.stringify(tmp)}, encoding='utf-8'))
out=[[gefahrgut(*p)[k] for k in ('klasse','stufe','aktion')] for p in P]
mut=[s for s in SCHUTZ if not kanarien_fehler(frozenset([s]))]
print(json.dumps({"out":out,"kan":len(kanarien_fehler()),"mut":mut}))`], { maxBuffer: 1 << 28 }).toString());
} finally { fs.unlinkSync(tmp); }
console.log(`PY-Kanarien ${KANARIEN.length - py.kan}/${KANARIEN.length} · PY-Mutationsprobe ${SCHUTZ.length - py.mut.length}/${SCHUTZ.length}`);
let ab = 0;
proben.forEach((p, i) => {
  const j = gefahrgut(...p);
  const s = [j.klasse, j.stufe, j.aktion];
  if (s.join('|') !== py.out[i].join('|')) { ab++; if (ab <= 10) console.log(`  ≠ «${p[0]}» JS ${s.join('|')} PY ${py.out[i].join('|')}`); }
});
console.log(`Gleichlauf ${proben.length - ab}/${proben.length} (Abweichungen ${ab})`);
// Verdrahtung: jedes Importer-Tor ruft die Regel VOR dem Anlegen auf (Text vor productSet).
const vFehl = [];
for (const datei of ['cj_category_fill.mjs', 'cj_trending_import.mjs', 'cj_sku_import.mjs', 'cj_gaps_import.mjs']) {
  const src = fs.readFileSync(path.join(hier, datei), 'utf8');
  const imp = /from '\.\/gefahrgut_regel\.mjs'/.test(src);
  const ruf = src.indexOf('gefahrgutSperre(');
  const set = Math.max(src.indexOf('sgql(st,SET,'), src.indexOf('sgql(t, SET,'), src.indexOf('sgql(stok, SET,'));
  if (!imp || ruf < 0) vFehl.push(`${datei}: Tor fehlt`);
  else if (set >= 0 && ruf > set) vFehl.push(`${datei}: Tor steht NACH dem Anlegen`);
}
console.log(`Verdrahtung ${4 - vFehl.length}/4${vFehl.length ? ' — ' + vFehl.join('; ') : ''}`);
process.exit(f.length || tot.length || py.kan || py.mut.length || ab || vFehl.length ? 1 : 0);
