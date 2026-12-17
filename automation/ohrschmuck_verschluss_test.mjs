// ohrschmuck_verschluss_test.mjs — Kanarien, Mutationsprobe und Gleichlauf JS=PY der Ohrschmuck-Verschlussregel (17.12.2026).
// NUR LESEN, kein Netz, schreibt nur eine Wegwerf-Datei im Temp-Ordner.
//   node automation/ohrschmuck_verschluss_test.mjs              Kanarien JS + Mutationsprobe JS + Gleichlauf gegen Python
//   PROBE=<datei.json> node …                                    zusätzlich [[titel, html, name_en, quelle], …] gegen Python
// Exit 0 nur bei 0 falschen Kanarien, jeder Schutzbedingung bewacht UND 0 Abweichungen JS≠PY.
import { ohrschmuckSicher, KANARIEN, SCHUTZ, kanarienFehler } from './ohrschmuck_verschluss.mjs';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const f = kanarienFehler();
for (const [n, falsch, t] of f) console.log(`  ✗ ${n}: ${falsch.join(', ')} | ${t}`);
console.log(`JS-Kanarien ${KANARIEN.length - f.length}/${KANARIEN.length}`);

const tot = f.length ? SCHUTZ : SCHUTZ.filter((s) => kanarienFehler(new Set([s])).length === 0);
console.log(`JS-Mutationsprobe ${SCHUTZ.length - tot.length}/${SCHUTZ.length}${tot.length ? ' — unbewacht: ' + tot.join(', ') : ''}`);

// Zusatzproben für den Gleichlauf: Randfälle der Wortgrenzen (Python-\b ist Unicode, JS-\b ASCII).
const proben = KANARIEN.map((k) => [k.titel, k.html, k.name_en, k.quelle]);
proben.push(
  ['Ohrclips «Mond» – ohne Ohrloch', '<p>Die Ohrclips sind leicht. Keine Ohrlöcher nötig.</p>', 'Moon Ear Clip Earrings', ''],
  ['Elegante Ohrmanschette', '<p>Eine Ohrmanschette für jeden Tag.</p><ul><li>Ohrlöcher sind nicht nötig</li><li>Silber</li></ul>', 'Elegant Ear Cuff', 'Earring Type: Ear Cuffs'],
  ['Klemm-Ohrringe Perle', '<p>Für ungestochene Ohren.</p><p>Perle 8 mm.</p>', 'Pearl Clip Earrings', 'Closure: clip'],
  ['Haarclip mit Strass', '<p>Hält das Haar. Ohne Piercing.</p>', 'Rhinestone Hair Clip', ''],
  ['Ohrstecker Herz', '<p>Herz aus Edelstahl. Ohne Ohrloch? Nein, für gestochene Ohren.</p>', 'Heart Stud Earrings', ''],
);
if (process.env.PROBE && fs.existsSync(process.env.PROBE)) proben.push(...JSON.parse(fs.readFileSync(process.env.PROBE, 'utf8')));
const tmp = path.join(os.tmpdir(), `ohrschmuck_gleichlauf_${process.pid}.json`);
fs.writeFileSync(tmp, JSON.stringify(proben));
const hier = path.dirname(new URL(import.meta.url).pathname);
let py;
try {
  py = JSON.parse(execFileSync('python3', ['-c', `
import json,sys
sys.path.insert(0, ${JSON.stringify(hier)})
from ohrschmuck_verschluss import ohrschmuck_sicher, kanarien_fehler, SCHUTZ
P=json.load(open(${JSON.stringify(tmp)}, encoding='utf-8'))
out=[list(ohrschmuck_sicher(*p)[:2]) for p in P]
mut=[s for s in SCHUTZ if not kanarien_fehler(frozenset([s]))]
print(json.dumps({"out":out,"kan":len(kanarien_fehler()),"mut":mut}))`], { maxBuffer: 1 << 28 }).toString());
} finally { fs.unlinkSync(tmp); }
console.log(`PY-Kanarien ${KANARIEN.length - py.kan}/${KANARIEN.length} · PY-Mutationsprobe ${SCHUTZ.length - py.mut.length}/${SCHUTZ.length}`);
let ab = 0;
proben.forEach((p, i) => {
  const j = ohrschmuckSicher(...p);
  if (j.title !== py.out[i][0] || j.html !== py.out[i][1]) {
    ab++; if (ab <= 10) console.log(`  ≠ «${p[0]}» JS «${j.title}» | ${j.html.slice(0, 80)} PY «${py.out[i][0]}» | ${String(py.out[i][1]).slice(0, 80)}`);
  }
});
console.log(`Gleichlauf ${proben.length - ab}/${proben.length} (Abweichungen ${ab})`);
// Verdrahtung (Prüfer 17.12.): ohne diesen Teil blieb der Test grün, wenn fallenSicher die Regel nicht mehr aufruft
// oder ein Importer die CJ-Beschreibung (3. Wert = Beleg) nicht mehr mitgibt.
const { fallenSicher } = await import('./cj_copy_prompt.mjs');
const v1 = fallenSicher({ title: 'Ohrclip Mond – ohne Ohrloch', html: '<p>Ohne Ohrloch tragbar.</p><p>Gold.</p>' }, 'Moon Ear Clip Earrings', 'Material: Alloy');
const v2 = fallenSicher({ title: 'Clip-on Ohrringe Perle', html: '<p>Für Ohren ohne Ohrloch.</p>' }, 'Pearl Earrings', 'Clip-on earrings for non-pierced ears');
const vFehl = [];
if (/ohrclip|ohrloch/i.test(v1.title + v1.html)) vFehl.push('fallenSicher wendet die Regel nicht an');
if (v2.title !== 'Clip-on Ohrringe Perle' || !/ohne Ohrloch/.test(v2.html)) vFehl.push('fallenSicher übergeht den Beleg im 3. Wert');
for (const [datei, mind] of [['cj_category_fill.mjs', 1], ['cj_trending_import.mjs', 1], ['cj_sku_import.mjs', 2]]) {
  const n = (fs.readFileSync(path.join(hier, datei), 'utf8').match(/fallenSicher\([^\n]*,\s*feats\)/g) || []).length;
  if (n < mind) vFehl.push(`${datei}: ${n}/${mind} fallenSicher-Aufrufe mit feats`);
}
console.log(`Verdrahtung ${vFehl.length ? 'ROT: ' + vFehl.join('; ') : 'ok (fallenSicher + 3 Importer)'}`);
const ok = !f.length && !tot.length && !py.kan && !py.mut.length && !ab && !vFehl.length;
console.log(`OHRSCHMUCK-VERSCHLUSS-TEST: ${ok ? 'ok' : 'ROT'}`);
process.exit(ok ? 0 : 1);
