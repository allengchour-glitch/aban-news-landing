/** Selbsttest Datenblatt-Tor (22.12.2026): Kanarien aus automation/data/datenblatt_regel.json, Textaufbereitung, Meldung, --stdin-Leser, Verdrahtung der drei Importer.
 *  Lauf: /opt/node22/bin/node automation/lib/datenblatt_tor_test.mjs [--mutation]
 *  --mutation: jedes einzelne Muster der Regeldatei wird entfernt → mindestens eine Kanarie MUSS kippen; dazu Code- und Verdrahtungs-Mutationen auf Kopien. */
import fs from 'node:fs';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { execFileSync } from 'node:child_process';

const HIER = dirname(fileURLToPath(import.meta.url)), WURZEL = join(HIER, '..');
const T = await import('./datenblatt_tor.mjs');
const IMPORTER = ['cj_category_fill', 'cj_sku_import', 'cj_trending_import'];
const kanarienFehler = (k) => T.REGEL.kanarien.filter(([n, t, soll]) => (T.datenblattTor({ name: n, text: t }, k)?.regel ?? null) !== soll);

if (process.argv.includes('--mutation')) {
  let n = 0, schlecht = 0;
  const pruef = (name, rot) => { n++; if (!rot) { schlecht++; console.log('✗ Mutation ohne Wirkung: ' + name); } };
  T.REGEL.regeln.forEach((r, i) => {
    const mit = (aendern) => { const kopie = structuredClone(T.REGEL.regeln); aendern(kopie[i]); return kanarienFehler(T.baue(kopie)).length > 0; };
    r.alle.forEach((g, a) => g.forEach((m, b) => pruef(`${r.n}#${i} alle[${a}] ${m.slice(0, 60)}`, mit(x => { x.alle[a].splice(b, 1); }))));
    for (const feld of ['nicht', 'nicht_name', 'streichen']) (r[feld] || []).forEach((m, b) => pruef(`${r.n}#${i} ${feld} ${m.slice(0, 60)}`, mit(x => { x[feld].splice(b, 1); })));
    if (r.wo) pruef(`${r.n}#${i} wo`, mit(x => { delete x.wo; }));
  });
  const lib = fs.readFileSync(join(HIER, 'datenblatt_tor.mjs'), 'utf8');
  const M = [['unverändert', 'lib/datenblatt_tor.mjs', '', ''], ['Tags entfernen', 'lib/datenblatt_tor.mjs', "s.replace(/<[^>]+>/g, ' ')", 's'], ['Entities', 'lib/datenblatt_tor.mjs', "if (e[0] !== '#') return ENT[e.toLowerCase()] ?? ' ';", "if (e[0] !== '#') return m;"],
    ['Kleinschreibung', 'lib/datenblatt_tor.mjs', '.trim().toLowerCase()', '.trim()'], ['Striche', 'lib/datenblatt_tor.mjs', "replace(/[‐‑‒–−]/g, '-')", "replace(/#/g, '-')"], ['alle Gruppen nötig', 'lib/datenblatt_tor.mjs', 'm.every(Boolean)', 'm.some(Boolean)'],
    ['Meldung', 'lib/datenblatt_tor.mjs', 'fs.appendFileSync(datei', 'void (datei'], ['Fehler der Meldung gefangen', 'lib/datenblatt_tor.mjs', 'catch { return false; }', 'catch (e) { throw e; }'], ['Leser meldet Anzahl', 'lib/datenblatt_tor.mjs', '{ geprueft: n }', '{ x: n }'],
    ...IMPORTER.flatMap(f => [[f + ': Aufruf weg', f + '.mjs', 'datenblattTor({', 'nichts({'], [f + ': kein continue', f + '.mjs', /(datenblattMelden\([^\n]*?)continue;/, '$1'], [f + ': keine Quittung', f + '.mjs', /(⛔ skip\(datenblatt\)[^\n]*?)fs\.appendFileSync\(LEDGER/, '$1void (LEDGER'], [f + ': keine Meldung', f + '.mjs', /datenblattMelden\('/, "nichts('"],
      [f + ': ohne chinesischen Namen', f + '.mjs', /(datenblattTor\(\{[^\n]*?), ?d\.productName\]/, '$1]'],
      [f + ': ohne Beschreibung', f + '.mjs', /(datenblattTor\(\{[^\n]*?)text: ?d\.description/, "$1text:''"]])];
  for (const [name, datei, a, b] of M) {
    const d = fs.mkdtempSync(join(os.tmpdir(), 'datenblatt_')); fs.mkdirSync(join(d, 'lib')); fs.cpSync(join(WURZEL, 'data', 'datenblatt_regel.json'), join(d, 'data', 'datenblatt_regel.json'));
    for (const f of ['lib/datenblatt_tor.mjs', 'lib/datenblatt_tor_test.mjs', ...IMPORTER.map(x => x + '.mjs')]) fs.copyFileSync(join(WURZEL, f), join(d, f));
    if (a) { const alt = fs.readFileSync(join(d, datei), 'utf8'), neu = alt.replace(a, b); if (alt === neu) { n++; schlecht++; console.log('✗ Muster fehlt: ' + name); fs.rmSync(d, { recursive: true }); continue; } fs.writeFileSync(join(d, datei), neu); }
    let rot = false; try { execFileSync(process.execPath, [join(d, 'lib', 'datenblatt_tor_test.mjs')], { stdio: 'pipe' }); } catch { rot = true; }
    n++; if (rot !== !!a) { schlecht++; console.log(`✗ Mutation «${name}»: ${rot ? 'rot' : 'grün'}`); }
    fs.rmSync(d, { recursive: true });
  }
  console.log(`Mutationsprobe Datenblatt-Tor: ${n - schlecht}/${n} ok`); process.exit(schlecht ? 1 : 0);
}

let n = 0, fehler = 0; const ok = (name, x) => { n++; if (!x) { fehler++; console.log('✗ ' + name); } };
const falsch = new Set(kanarienFehler().map(k => k[0] + k[1]));
for (const [a, b, soll] of T.REGEL.kanarien) ok(`Kanarie ${soll ?? 'durch'}: ${a} | ${b.slice(0, 80)} → ${T.datenblattTor({ name: a, text: b })?.regel ?? 'durch'}`, !falsch.has(a + b));
for (const r of new Set(T.REGEL.regeln.map(x => x.n))) ok(`${r}: mindestens eine Kanarie`, T.REGEL.kanarien.some(k => k[2] === r));
ok('jedes Muster ist klein geschrieben', T.REGEL.regeln.every(r => [...r.alle.flat(), ...(r.nicht || []), ...(r.nicht_name || []), ...(r.streichen || [])].every(m => !/[A-ZÄÖÜ]/.test(m.replace(/\\[A-Za-z]/g, '')))));
ok('leere Eingabe → durch', T.datenblattTor() === null && T.datenblattTor({ name: null, text: undefined }) === null);
const h = T.datenblattTor({ name: 'Strip', text: '<p>TEETH&nbsp;whitening</p><ul><li>Hydrogen<b> Peroxide</b> 6%</li></ul>' });
ok('HTML, Entity, Grossschreibung', h?.regel === 'zahn-peroxid'); ok('Textstelle aus beiden Gruppen', /teeth whitening/.test(h?.stelle) && /peroxide 6%/.test(h?.stelle)); ok('Grund dabei', /Peroxid/.test(h?.grund || ''));
ok('Tag trennt Wörter', T.datenblattTor({ name: 'x', text: 'angle<br>grinder with saw<br>blade' })?.regel === 'winkelschleifer-saege');
ok('typografischer Strich', T.datenblattTor({ name: 'Anti‑hair‑loss Serum' })?.regel === 'haarwuchs'); ok('doppelt kodiertes HTML', T.klar('a&amp;nbsp;b &lt;br&gt; C') === 'a b c');
{ const d = fs.mkdtempSync(join(os.tmpdir(), 'datenblattm_')), f = join(d, 'l.tsv'); const r = T.melden('test', '77', { regel: 'mithoeren', stelle: 'a\tb\nc' }, 'Name', f), z = fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : '';
  ok('Meldung: eine Zeile mit 6 Spalten', r === true && z.split('\n').length === 2 && z.trim().split('\t').length === 6 && /^\d{4}-\d\d-\d\dT/.test(z) && z.includes('\t77\tmithoeren\tName\ta b c'));
  let still = null; try { still = T.melden('t', '1', {}, 'n', '/gibt/es/nicht'); } catch { still = 'geworfen'; } ok('unschreibbar stört den Import nicht', still === false); fs.rmSync(d, { recursive: true }); }
{ const aus = execFileSync(process.execPath, [join(HIER, 'datenblatt_tor.mjs'), '--stdin'], { input: '{"id":"a","name":"Lung Cleanse Drops","text":""}\n{"id":"b","name":"Tasse","text":"x"}\n' }).toString().trim().split('\n').map(z => JSON.parse(z));
  ok('--stdin: Treffer + Anzahl', aus.length === 2 && aus[0].id === 'a' && aus[0].regel === 'lungenmittel' && aus[1].geprueft === 2); }
for (const f of IMPORTER) {
  const s = fs.readFileSync(join(WURZEL, f + '.mjs'), 'utf8'), i = s.indexOf('datenblattTor({'), zeile = s.split('\n').filter(z => /skip\(datenblatt\)/.test(z)).join('\n');
  ok(f + ': Import', /import \{ datenblattTor, melden as datenblattMelden \} from '\.\/lib\/datenblatt_tor\.mjs'/.test(s));
  ok(f + ': nach der Detailabfrage, vor der Text-KI und vor dem Anlegen', i > s.indexOf('const feats') && i < s.search(/\bg ?= ?await (?:gemini|groq)\(/) && i < s.search(/descriptionHtml:/));
  ok(f + ': Name und Beschreibung', /datenblattTor\(\{ ?name:[^\n]*productNameEn[^\n]*text: ?d\.description/.test(s));
  ok(f + ': chinesischer Name dabei', /datenblattTor\(\{ ?name: ?\[[^\]\n]*\bd\.productName\]/.test(s));   // 28.12.2026: «P链», «止吠器», «甲油胶» stehen nur dort
  ok(f + ': Ledger, Meldung, continue', /fs\.appendFileSync\(LEDGER/.test(zeile) && new RegExp(`datenblattMelden\\('${f}'`).test(zeile) && /continue;/.test(zeile));
}
console.log(`Datenblatt-Tor-Selbsttest: ${n - fehler}/${n} ok`); process.exit(fehler ? 1 : 0);
