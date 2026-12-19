// Gleichlauf py=js der Rauchzubehör-Regel (19.12.2026): Kanarien in JS, dann EIN python3-Aufruf über Kanarien + Titel-Korpus
// (/tmp/export.jsonl, falls vorhanden) und Vergleich Treffer für Treffer. Exit 0 nur bei 0 Abweichungen.
import { readFileSync, existsSync, writeFileSync, mkdtempSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { istRauchzubehoer, kanarienFehler, KANARIEN } from './rauchzubehoer.mjs';

const HIER = path.dirname(fileURLToPath(import.meta.url));
let fehler = 0;
const kf = kanarienFehler();
for (const k of kf) { console.log(`  FEHLER JS-Kanarie «${k[0]}» erwartet ${k[2]}`); fehler++; }
console.log(`JS-Kanarien: ${KANARIEN.length}, falsch: ${kf.length}`);

const proben = KANARIEN.map(([t, ty]) => [t, ty]);
const exp = process.env.EXPORT || '/tmp/export.jsonl';
if (existsSync(exp)) {
  for (const z of readFileSync(exp, 'utf8').split('\n')) {
    if (!z) continue;
    try { const x = JSON.parse(z); proben.push([x.title || '', x.productType || '']); } catch { /* Zeile überspringen */ }
  }
} else console.log(`⚠️ kein Korpus (${exp}) — nur Kanarien`);

const dir = mkdtempSync(path.join(tmpdir(), 'rauchgl-'));
const inp = path.join(dir, 'in.json');
writeFileSync(inp, JSON.stringify(proben));
const py = `import json,sys\nsys.path.insert(0,${JSON.stringify(HIER)})\nimport google_sperrliste as g\n` +
  `p=json.load(open(${JSON.stringify(inp)}))\nprint(json.dumps([g.ist_rauchzubehoer(t,ty) for t,ty in p]))`;
const r = spawnSync('python3', ['-I', '-c', py], { encoding: 'utf8', maxBuffer: 1 << 28 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:', (r.stderr || '').slice(0, 300)); process.exit(1); }
const pyOut = JSON.parse(r.stdout);
let abw = 0;
proben.forEach(([t, ty], i) => {
  const js = istRauchzubehoer(t, ty);
  if (js !== pyOut[i]) { abw++; if (abw <= 10) console.log(`  ABWEICHUNG «${t}»: js=${JSON.stringify(js)} py=${JSON.stringify(pyOut[i])}`); }
});
console.log(`Proben: ${proben.length}, Abweichungen py/js: ${abw}`);
fehler += abw;
// Verdrahtung (Modultest ≠ Verdrahtungstest): jeder Importer ruft die Regel auf UND stellt die Ware nur in den Laden.
for (const [f, muster] of [['cj_sku_import.mjs', [/istRauchzubehoer\(title\)/, /\.\.\.\(rauch \? RAUCH_TAGS/, /desinf \|\| !!rauch/]],
  ['cj_category_fill.mjs', [/istRauchzubehoer\(title\)/, /\.\.\.RAUCH_TAGS/, /includes\(RAUCH_TAGS\[1\]\)/]],
  ['cj_trending_import.mjs', [/istRauchzubehoer\(title\)/, /\.\.\.rauchTags\]/, /rauchTags\.length > 0/]]]) {
  const q = readFileSync(path.join(HIER, f), 'utf8');
  for (const m of muster) if (!m.test(q)) { fehler++; console.log(`  VERDRAHTUNG ${f}: ${m} fehlt`); }
}
console.log(fehler ? `FERTIG: ${fehler} Fehler` : 'FERTIG: OK');
process.exit(fehler ? 1 : 0);
