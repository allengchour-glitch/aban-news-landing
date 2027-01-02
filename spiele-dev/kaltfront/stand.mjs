// Prüfzahl je Spieldatei. /assets wird ein Jahr lang fest zwischengespeichert, darum hängt an jeder Adresse ?v=<Prüfzahl>:
// Ändert sich eine Datei, lädt das Handy genau diese neu. Nach jeder Änderung an assets/kaltfront laufen lassen.
//   node spiele-dev/kaltfront/stand.mjs          schreibt js/kaltfront/stand.js
//   node spiele-dev/kaltfront/stand.mjs pruefen  meldet, wenn etwas nicht mehr stimmt
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import {fileURLToPath} from 'node:url';
const W = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), A = path.join(W, 'assets/kaltfront'), Z = path.join(W, 'js/kaltfront/stand.js'), L = [];
const gang = d => { for (const e of fs.readdirSync(d, {withFileTypes: true}).sort((a, b) => a.name < b.name ? -1 : 1)) { const p = path.join(d, e.name); if (e.isDirectory()) gang(p); else if (!e.name.startsWith('.') && !e.name.endsWith('.json')) L.push([path.relative(A, p).split(path.sep).join('/'), crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex').slice(0, 8)]); } };
gang(A);
const neu = `// Erzeugt von spiele-dev/kaltfront/stand.mjs, nicht von Hand ändern.
export const STAND = {
${L.map(([p, h]) => `  ${JSON.stringify(p)}: '${h}'`).join(',\n')}
};
/** Adresse einer Spieldatei mit ihrer Prüfzahl. Fremde Adressen bleiben, wie sie sind. */
export const stand = url => { const i = url.indexOf('/assets/kaltfront/'), h = i < 0 ? '' : STAND[url.slice(i + 18)]; return h ? url + '?v=' + h : url; };
`;
if (process.argv[2] === 'pruefen') { const ok = fs.existsSync(Z) && fs.readFileSync(Z, 'utf8') === neu; console.log(ok ? `Prüfzahlen stimmen (${L.length} Dateien)` : 'Prüfzahlen veraltet: node spiele-dev/kaltfront/stand.mjs'); process.exit(ok ? 0 : 1); }
fs.writeFileSync(Z, neu); console.log(L.length, 'Dateien,', (L.reduce((a, [p]) => a + fs.statSync(path.join(A, p)).size, 0) / 1e6).toFixed(1), 'MB');
