/** Selbsttest Einwort-Tor (22.12.2026): Regel (= Fälle in automation/data/einwort_regel.json, dieselben wie einwort_titel.py --selbsttest),
 *  Ablauf mit Attrappen, Meldung, Verdrahtung der drei Importer. Lauf: /opt/node22/bin/node automation/lib/einwort_tor_test.mjs [--mutation] */
import fs from 'node:fs';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { execFileSync } from 'node:child_process';

const HIER = dirname(fileURLToPath(import.meta.url)), WURZEL = join(HIER, '..');
if (process.argv.includes('--mutation')) {
  const M = [["Platzhalter-Regel", "!t || RX_PLATZ.test(t)", "!t"], ["Mengenzusatz", ".replace(RX_MENGE, '')", ""], ["Bindestrich", ".includes('-') && ", ".includes('#') && "],
    ["zweiter Versuch geprüft", " && !istEinwort(g2.title)", ""], ["Text vorhanden", " && g2.html", ""], ["Wachen des Importers", "if (g2) g2 = saeubern(g2);", ""],
    ["Hinweis an die KI", "kat + hinweis(g?.title)", "kat"], ["Datenblatt an die KI", "datenblatt(d, feats)", "feats"], ["Fehler gefangen", "catch { g2 = null; }", "catch (e) { throw e; }"], ["Versuchszähler", ">= VERSUCHE", ">= 99"]];
  const src = fs.readFileSync(join(HIER, 'einwort_tor.mjs'), 'utf8'); let schlecht = 0;
  for (const [name, a, b] of [["unverändert", "", ""], ...M]) {
    const d = fs.mkdtempSync(join(os.tmpdir(), 'einwort_')); fs.mkdirSync(join(d, 'lib')); fs.cpSync(join(WURZEL, 'data', 'einwort_regel.json'), join(d, 'data', 'einwort_regel.json'));
    if (a && !src.includes(a)) { console.log('✗ Muster fehlt: ' + name); schlecht++; continue; }
    fs.writeFileSync(join(d, 'lib', 'einwort_tor.mjs'), src.replace(a, b)); fs.copyFileSync(join(HIER, 'einwort_tor_test.mjs'), join(d, 'lib', 'einwort_tor_test.mjs'));
    for (const f of ['cj_category_fill', 'cj_sku_import', 'cj_trending_import']) fs.copyFileSync(join(WURZEL, f + '.mjs'), join(d, f + '.mjs'));
    let rot = false; try { execFileSync(process.execPath, [join(d, 'lib', 'einwort_tor_test.mjs')], { stdio: 'pipe' }); } catch { rot = true; }
    if (rot !== !!a) { console.log(`✗ Mutation «${name}»: ${rot ? 'rot' : 'grün'}`); schlecht++; }
    fs.rmSync(d, { recursive: true });
  }
  console.log(`Mutationsprobe: ${M.length + 1 - schlecht}/${M.length + 1} ok`); process.exit(schlecht ? 1 : 0);
}
const T = await import('./einwort_tor.mjs');
const REGEL = JSON.parse(fs.readFileSync(join(WURZEL, 'data', 'einwort_regel.json'), 'utf8'));
let n = 0, fehler = 0; const ok = (name, x) => { n++; if (!x) { fehler++; console.log('✗ ' + name); } };
for (const t of REGEL.faelle_ja) ok('Einwort: ' + JSON.stringify(t), T.istEinwort(t));
for (const t of REGEL.faelle_nein) ok('kein Einwort: ' + t, !T.istEinwort(t));
const gut = { title: 'Wanderschuhe für Herren mit Profilsohle', html: '<p>x</p>' };
let ruf = [];
const lauf = (g, antwort, saeubern) => { ruf = []; return T.einwortTor({ g, nameEn: 'Hiking Shoes', d: { materialNameEnSet: ['Rubber'], variants: [{ variantKey: 'Black-41' }] }, feats: 'Style: sport', kat: 'Shoes', saeubern,
  erzeugen: async (...a) => { ruf.push(a); if (antwort instanceof Error) throw antwort; return antwort; } }); };
let r = await lauf(gut, null); ok('guter Titel: durch, kein KI-Aufruf', r.ok && r.g === gut && !ruf.length);
r = await lauf({ title: 'Schuhe', html: 'a' }, gut); ok('nachgebessert', r.ok && r.nachgebessert && r.g.title === gut.title && ruf.length === 1);
ok('Hinweis nennt alten Titel', ruf[0][2].startsWith('Shoes') && ruf[0][2].includes('«Schuhe»')); ok('Datenblatt: Material + Variante + Text', /Rubber/.test(ruf[0][1]) && /Black-41/.test(ruf[0][1]) && /Style: sport/.test(ruf[0][1]));
r = await lauf({ title: 'Schuhe', html: 'a' }, { title: 'Sneaker', html: 'b' }); ok('zweiter Versuch auch ein Wort → überspringen, nur EIN Versuch', !r.ok && r.titel === 'Schuhe' && ruf.length === 1);
r = await lauf({ title: 'Schuhe', html: 'a' }, { title: gut.title }); ok('zweiter Versuch ohne Text → überspringen', !r.ok);
r = await lauf({ title: 'Schuhe', html: 'a' }, null); ok('KI leer → überspringen', !r.ok);
r = await lauf({ title: 'Schuhe', html: 'a' }, new Error('x')).catch(() => ({ ok: 'geworfen' })); ok('KI wirft → überspringen statt Abbruch', r.ok === false);
r = await lauf({ title: 'Schuhe', html: 'a' }, gut, () => null); ok('Importer-Wache lehnt ab → überspringen', !r.ok);
{ const d = fs.mkdtempSync(join(os.tmpdir(), 'einwortm_')), f = join(d, 'l.tsv'); const e = [1, 2, 3].map(() => T.melden('77', 'Schuhe', 'Shoes', f));
  ok('Meldung: erst beim 3. Mal endgültig', e.join() === 'false,false,true'); ok('andere pid zählt nicht mit', T.melden('7', 'a', 'b', f) === false); ok('unschreibbar stört nicht', T.melden('1', 'a', 'b', '/gibt/es/nicht') === false); fs.rmSync(d, { recursive: true }); }
for (const f of ['cj_category_fill', 'cj_sku_import', 'cj_trending_import']) {
  const s = fs.readFileSync(join(WURZEL, f + '.mjs'), 'utf8'), i = s.indexOf('await einwortTor({'), j = s.search(/if ?\(istEinwort\(title\)\)/), anl = s.search(/descriptionHtml:/);
  ok(f + ': Import', /from '\.\/lib\/einwort_tor\.mjs'/.test(s)); ok(f + ': Tor vor titelMitMenge', i > 0 && i < s.search(/let title ?= ?titelMitMenge/));
  ok(f + ': Schlussprüfung nach Technik-Wache, vor dem Anlegen', j > s.search(/title ?= ?tw\.title/) && j < anl); ok(f + ': Ablehnung → continue', /if ?\(!et\.ok\)[^\n]*continue;/.test(s) && /if ?\(istEinwort\(title\)\)[^\n]*continue;/.test(s));
}
console.log(`Einwort-Tor-Selbsttest: ${n - fehler}/${n} ok`); process.exit(fehler ? 1 : 0);
