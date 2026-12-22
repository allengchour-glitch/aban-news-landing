// Selbsttest + Mutationsprobe zum Grammatik-Tor (gleiche Kanarien wie die Python-Seite). /opt/node22/bin/node automation/lib/titel_grammatik_tor_test.mjs
import fs from 'node:fs';
import os from 'node:os';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { dirname, join } from 'node:path';
import * as tor from './titel_grammatik_tor.mjs';

const HIER = dirname(fileURLToPath(import.meta.url));
const F = JSON.parse(fs.readFileSync(join(HIER, 'titel_grammatik_faelle.json'), 'utf8'));
const abweichungen = (m) => F.filter(([ein, soll, engl]) => m.korrigieren(m.englisch(ein).length ? m.ersetzenEnglisch(ein) : ein) !== soll || JSON.stringify(m.englisch(ein)) !== JSON.stringify(engl));
let n = 0, rot = 0;
const ok = (name, x) => { n++; if (!x) { rot++; console.log('✗', name); } };

for (const f of F) ok('Kanarie ' + f[0], !abweichungen(tor).includes(f));
const still = { log: () => {} };
const g = { title: 'Linenshirt für Damen', html: '<p>x</p>' };
let r = await tor.grammatikTor({ g, erzeugen: async () => ({ title: 'Weisser Leinen-Rock', html: '<p>y</p>' }), ...still });
ok('englisch → zweiter Versuch übernommen und gebeugt', r.title === 'Weisser Leinen-Rock' && r.html === '<p>y</p>');
r = await tor.grammatikTor({ g, erzeugen: async () => null, ...still });
ok('zweiter Versuch leer → Ersatzwort, nie verworfen', r.title === 'Leinen-Shirt für Damen' && r.html === '<p>x</p>');
r = await tor.grammatikTor({ g, erzeugen: async () => { throw new Error('429'); }, ...still });
ok('Text-KI wirft → trotzdem ein g', r.title === 'Leinen-Shirt für Damen');
r = await tor.grammatikTor({ g, erzeugen: async () => ({ title: 'Linen Dress', html: '<p>y</p>' }), ...still });
ok('schlechterer Versuch verworfen', r.title === 'Leinen-Shirt für Damen');
r = await tor.grammatikTor({ g, erzeugen: async () => ({ title: 'Shirt', html: '<p>y</p>' }), gut: (t) => t.includes(' '), ...still });
ok('Ein-Wort-Versuch verworfen', r.title === 'Leinen-Shirt für Damen');
let rufe = 0;
r = await tor.grammatikTor({ g: { title: 'Grosses Reisetasche', html: 'h' }, erzeugen: async () => { rufe++; return null; }, ...still });
ok('Genusfehler ohne Text-KI korrigiert', r.title === 'Grosse Reisetasche' && rufe === 0);
ok('ohne Titel unverändert', (await tor.grammatikTor({ g: null })) === null);

for (const f of ['cj_category_fill', 'cj_sku_import', 'cj_trending_import']) {
  const s = fs.readFileSync(join(HIER, '..', f + '.mjs'), 'utf8'), i = s.indexOf('await grammatikTor({'), j = s.search(/let title ?= ?titelMitMenge/), k = s.indexOf('title = grammatikKorrigieren(title);'), a = s.search(/descriptionHtml:/);
  ok(f + ': Tor vor dem Titel, Korrektur danach, vor dem Anlegen', /from '\.\/lib\/titel_grammatik_tor\.mjs'/.test(s) && i > 0 && i < j && j < k && k < a);
}
const MUT = [
  ["const NOMINATIV = { m: 'er', f: 'e', n: 'es', pl: 'e' }", "const NOMINATIV = { m: 'es', f: 'e', n: 'er', pl: 'e' }"],
  ["DATIV = { m: 'em', f: 'er'", "DATIV = { m: 'er', f: 'em'"],
  ["if (z && (fall === 'nom' || !gross(kern)) &&", 'if (z &&'],
  [' || zweitesNomen(toks, i)', ''],
  ['st.length < 3 || ADJ_NIE.has(st) ||', 'st.length < 3 ||'],
  [' || ADJ_NIE_ENDE.some(x => st.endsWith(x))', ''],
  ["const last = t.split('-').pop();", "const last = t.split('-')[0];"],
  [' || erlaubt.size !== 1', ''],
  ["if (fall === 'dat' && g.has('pl')", "if (false && g.has('pl')"],
  ['if (!adj.length && i === start && toks[i] === kern', 'if (false && toks[i] === kern'],
  ["if (kern.toLowerCase() === 'und' && adj.length)", 'if (false)'],
  ["R.kleidung_endstueck.some(x => k.endsWith(x)) ? a + '-' : m", "a + '-'"],
  ['const t = koppeln(titel);', 'const t = String(titel);'],
  [`.replace(/«[^»]*»|"[^"]*"|„[^“]*“/g, ' ')`, ''],
  ["((k.startsWith('linen') || k.startsWith('bambuslin')) && k.length > 7 && linenTextil(k))", 'false'],
  [' && linenTextil(k)', ''],
  ['toks[i] === kern && ', ''],
  ["'Leinen-' + c.toUpperCase()", "'Leinen' + c"],
  ['!gross(toks[i]) || ', ''],
  [' && !(gross(tok) && kopf(tok))', ''],
];
const quelle = fs.readFileSync(join(HIER, 'titel_grammatik_tor.mjs'), 'utf8');
const tmp = fs.mkdtempSync(join(os.tmpdir(), 'tgm-'));
fs.mkdirSync(join(tmp, 'lib')); fs.mkdirSync(join(tmp, 'data'));
fs.copyFileSync(join(HIER, '..', 'data', 'titel_grammatik_regel.json'), join(tmp, 'data', 'titel_grammatik_regel.json'));
let tot = 0;
for (const [i, [alt, neu]] of MUT.entries()) {
  if (quelle.split(alt).length !== 2) { console.log('⛔ Mutation passt nicht:', alt); continue; }
  const p = join(tmp, 'lib', `m${i}.mjs`);
  fs.writeFileSync(p, quelle.replace(alt, () => neu));
  if (abweichungen(await import(pathToFileURL(p).href)).length) tot++; else console.log('✗ überlebt:', alt);
}
fs.rmSync(tmp, { recursive: true, force: true });
console.log(`titel_grammatik_tor_test: ${n - rot}/${n} · Mutation ${tot}/${MUT.length}`);
process.exit(rot || tot !== MUT.length ? 1 : 0);
