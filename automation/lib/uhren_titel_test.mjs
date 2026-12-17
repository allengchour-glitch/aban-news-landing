// node automation/lib/uhren_titel_test.mjs — Kanarien aus data/uhren_titel_regel.json (dieselben wie uhren_titel_armband.py --selbsttest)
// + Verdrahtung: fallenSicher ruft titelAusCj, die Importer mit Uhren-Gruppe rufen uhrenTags (Mutationsprobe: Aufruf weg → rot).
import fs from 'node:fs';
import { REGEL, klasseTitel, cjArt, titelAusCj, uhrenTags, titelErlaubt } from './uhren_titel.mjs';

let f = 0, n = 0;
const ok = (b, was) => { n++; if (!b) { f++; console.log('  FEHLER:', was); } };

for (const [k, liste] of Object.entries(REGEL.kanarien_titel)) for (const t of liste) ok(klasseTitel(t) === k, `klasseTitel(${t}) = ${klasseTitel(t)}, erwartet ${k}`);
for (const [k, liste] of Object.entries(REGEL.kanarien_cj)) for (const t of liste) ok(cjArt(t) === (k === 'keine' ? null : k), `cjArt(${t}) = ${cjArt(t)}, erwartet ${k}`);
for (const [t, name, soll] of REGEL.kanarien_import) {
  const neu = titelAusCj(t, name);
  ok(neu === soll, `titelAusCj(${t}) = ${neu}, erwartet ${soll}`);
  ok(titelAusCj(neu, name) === neu, `nicht idempotent: ${neu}`);
}
// Tags beim Anlegen
let t = uhrenTags('Sports Silicone Watch Strap', ['uhren', 'accessoire'], 'Silikon-Uhrenarmband');
ok(!t.includes('uhren') && t.includes('sort-uhrenarmbaender-smartwatch'), `Band-Tags ${t}`);
t = uhrenTags('S02 Wooden Decoration Quartz Watch', ['uhren'], 'Quarzuhr mit Holzarmband');
ok(t.includes('uhren') && !t.includes('sort-uhrenarmbaender-smartwatch'), `Uhr-Tags ${t}`);
t = uhrenTags('Solid Wood Watch Box Display Box', ['uhren'], 'Uhrenbox aus Holz');
ok(!t.includes('uhren') && !t.includes('sort-uhrenarmbaender-smartwatch'), `Zubehör-Tags ${t}`);
// Rest 17.12.: «Strap For Smart Watch» ist ein Band (cj_smart griff vorher zuerst → uhren blieb), Tracker bleibt Gerät
t = uhrenTags('Silicone Strap For Smart Watch', ['uhren'], 'Silikonarmband für Smartwatch');
ok(!t.includes('uhren') && t.includes('sort-uhrenarmbaender-smartwatch'), `Band für Smartwatch ${t}`);
t = uhrenTags('Smart Band 8 Fitness Tracker', ['uhren'], 'Smart Band 8');
ok(t.includes('uhren'), `Tracker unverändert ${t}`);
t = uhrenTags('Wooden Wall Clock Living Room', ['uhren', 'kategorie-uhr', 'deko'], 'Runde Wanduhr aus Holz');
ok(t.join() === 'deko', `Raumuhr ohne uhren ${t}`);
ok(!titelErlaubt('Smartwatch mit EKG- und Temperaturmessung') && titelErlaubt('Smartwatch mit Hauttemperatur-Messung'), 'titelErlaubt');
t = uhrenTags('Sports Silicone Watch Strap', ['schmuck'], 'Silikon-Uhrenarmband');
ok(t.join() === 'schmuck', `ohne uhren unverändert ${t}`);

// Verdrahtung (Quelltext der Importer)
const q = (p) => fs.readFileSync(new URL('../' + p, import.meta.url), 'utf8');
const cp = q('cj_copy_prompt.mjs');
ok(/import\s*\{[^}]*titelAusCj[^}]*\}\s*from\s*'\.\/lib\/uhren_titel\.mjs'/.test(cp), 'cj_copy_prompt importiert titelAusCj nicht');
const fs1 = cp.slice(cp.indexOf('export function fallenSicher'), cp.indexOf('export function beginntMitDies'));
ok(/titelAusCj\(/.test(fs1), 'fallenSicher ruft titelAusCj nicht');
for (const imp of ['cj_category_fill.mjs']) {   // cj_trending_import setzt Trend-Tags, nie uhren
  const s = q(imp);
  ok(/uhrenTags\(/.test(s.replace(/\/\/.*$/gm, '')), `${imp} ruft uhrenTags nicht`);
}
console.log(`uhren_titel_test: ${n - f}/${n} ok${f ? ' — ' + f + ' FEHLER' : ''}`);
process.exit(f ? 1 : 0);
