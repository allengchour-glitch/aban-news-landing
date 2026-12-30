// Selbsttest zu lib/neuware_tore.mjs (27.12.2026) und Abgleich der drei gemeinsamen Regeldateien mit main.
//   /opt/node22/bin/node automation/lib/neuware_tore_test.mjs            Selbsttest (kein Netz)
//   /opt/node22/bin/node automation/lib/neuware_tore_test.mjs --main     eine Zeile: sind unsere Kopien wortgleich mit origin/main? Exit 1 = nein (liest git, schreibt nichts)
//   /opt/node22/bin/node automation/lib/neuware_tore_test.mjs --holen    neue Fassung von main übernehmen, NUR wenn deren eigene Tests und unser Selbsttest mit ihr grün sind
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const LIB = path.dirname(fileURLToPath(import.meta.url)), REPO = path.join(LIB, '..', '..');
const DATEIEN = ['recht_sperre.mjs', 'recht_sperre_test.mjs', 'text_sauber.mjs', 'text_sauber_test.mjs', 'text_vokabular.mjs'];
const vonMain = (f) => execFileSync('git', ['show', 'origin/main:automation/lib/' + f], { cwd: REPO, encoding: 'utf8', maxBuffer: 2e7, stdio: ['ignore', 'pipe', 'ignore'] });

async function selbsttest(modul) {
  const { rechtTor, namensMaengel, textSauber, babyTor, babyCjTor, layoutTor, fuellstoffTor, figurTor, mobilfunkTor } = await import(modul), rot = []; let n = 0;
  const ok = (name, x) => { n++; if (!x) rot.push(name); };
  ok('verbotene Ware mit Kennung und Grund', /^laserpointer: /.test(rechtTor({ titel: 'Laserpointer mit USB-Ladefunktion' })) && /^helm: /.test(rechtTor({ titel: 'Velohelm für Erwachsene' })) && /^ipl: /.test(rechtTor({ titel: 'IPL-Haarentfernungsgerät für Damen' })));
  ok('eindeutiges Wort im Text zählt auch', /^radarwarner: /.test(rechtTor({ titel: 'Anzeige fürs Auto', text: '<p>Funktioniert als Radarwarner.</p>' })));
  ok('Zubehör und normale Ware bleiben frei', ['Motorradhelm-Rucksack mit Carbon-Muster', 'Behälter für Kontaktlinsen', 'Wasserpistole für Kinder', 'Kleid mit Blumenmuster', ''].every(t => rechtTor({ titel: t }) === '') && rechtTor() === '');
  {
    const K = JSON.parse(fs.readFileSync(path.join(REPO, 'automation', 'data', 'baby_sicherheit_regel.json'), 'utf8')).kanarien;
    ok('Babyware ohne Prüfbericht gesperrt, mit Kennung', K.sperre.every(x => /^baby-[a-z]+: /.test(babyTor(x)) && rechtTor({ titel: x }) !== '') && /^baby-schnuller: /.test(rechtTor({ titel: 'Schnullerkette mit Holzperlen' })));
    ok('Lieferantenname verrät Babyware', K.cj_sperre.every(x => /^baby-cjname: /.test(babyCjTor(x))) && /^baby-cjname: /.test(rechtTor({ titel: 'Geknotetes Kissen · 4 m', cjName: 'Baby crib bumper braided' })) && /^baby-cjname: /.test(rechtTor({ titel: 'Geflochtenes Kissen', cjChinesisch: '婴儿床围' })));
    ok('harmlose Lieferantennamen bleiben frei', K.cj_frei.every(x => babyCjTor(x) === '') && babyCjTor() === '' && babyCjTor([null, undefined]) === '');
    ok('Babyzubehör, Tier- und Puppenware bleiben frei', K.frei.every(x => babyTor(x) === '') && rechtTor({ titel: 'Babyflaschenbürste 7-in-1' }) === '' && babyTor() === '' && babyTor(null) === '');
  }
  {
    const l = (cjName, varianten = [], titel = 'Gaming-Tastatur') => layoutTor({ titel, cjName, varianten });
    ok('Tastatur nur mit fremden Tasten gesperrt', /^layout-fremd: /.test(l('AK-600 gaming keyboard', ['AK-600 Russian Version'])) && l('colorful luminous gaming mouse keyboard Russian keyboard', ['B']) !== '' && l('Wireless Keyboard Arabic Letters', ['Black', 'White']) !== '' && l('Keyboard, Russian', ['Black']) !== '' && l('Mini keyboard', ['Black Hebrew', 'White Hebrew']) !== '');
    ok('… auch über rechtTor', /^layout-fremd: /.test(rechtTor({ titel: 'Gaming-Tastatur mit Licht', cjName: 'Gaming keyboard', varianten: ['Russian Version'] })));
    ok('eine rein lateinische Ausführung genügt', l('Gaming keyboard', ['Black Russian', 'Black English']) === '' && l('Russian keyboard', ['Black Russian', 'Black US']) === '');
    ok('beide Schriften auf den Tasten = fremd', l('English Russian Keyboard', ['Black']) !== '' && l('Gaming keyboard', ['Black English Russian', 'White English Russian']) !== '' && l('Russian keyboard', ['English Russian black', 'white']) !== '');
    ok('Ausführungen ohne Sprache bleiben', l('Gaming keyboard', ['Black', 'White Russian']) === '' && l('Gaming keyboard', []) === '');
    ok('Stil ist keine Beschriftung', l('Japanese style keyboard pad', ['Japanese style A', 'Japanese cherry B']) === '');
    ok('nur Tastaturen', layoutTor({ titel: 'Lesebuch', cjName: 'Russian version book', varianten: ['Russian'] }) === '' && layoutTor() === '' && layoutTor({ titel: 'Tastatur', varianten: [null, undefined] }) === '');
  }
  {
    const K = JSON.parse(fs.readFileSync(path.join(REPO, 'automation', 'data', 'fuellstoff_regel.json'), 'utf8')).kanarien;
    ok('Geschirr mit Pflanzenfüllstoff gesperrt', K.sperre.every(([x, y]) => fuellstoffTor(x, y) !== '' && /^fuellstoff: /.test(rechtTor({ titel: x, text: y }))));
    ok('… auch wenn nur CJ den Stoff nennt', /^fuellstoff: /.test(rechtTor({ titel: 'Lunchbox mit Fächern', text: '<p>Praktisch</p>', cjText: 'Material: <b>wheat straw</b>' })) && /^fuellstoff: /.test(rechtTor({ titel: 'Lunchbox mit Fächern', cjName: 'Wheat Straw Lunch Box' })));
    ok('Bambusholz, Bagasse, Tiernapf und Stoff bleiben frei', K.frei.every(([x, y]) => fuellstoffTor(x, y) === '') && fuellstoffTor() === '' && fuellstoffTor(null, null) === '');
  }
  {
    const K = JSON.parse(fs.readFileSync(path.join(REPO, 'automation', 'data', 'mobilfunk_regel.json'), 'utf8')).kanarien;
    ok('nur 2G/3G gesperrt, Netz genannt', K.alt.every(([x, y]) => /^nur /.test(mobilfunkTor(x, y)) && /^mobilfunk: nur /.test(rechtTor({ titel: x, text: y }))));
    ok('reine China-Fassung gesperrt', K.china.every(([x, y]) => /^reine China-Fassung/.test(mobilfunkTor(x, y)) && /^mobilfunk: /.test(rechtTor({ titel: x, text: y }))));
    ok('SIM-Karte ohne Netzangabe gesperrt', K.unbekannt.every(([x, y]) => / ohne Netzangabe$/.test(mobilfunkTor(x, y)) && /^mobilfunk: /.test(rechtTor({ titel: x, text: y }))));
    ok('4G, Bluetooth, Stoffgewicht und Zubehör bleiben frei', K.frei.every(([x, y]) => mobilfunkTor(x, y) === '') && mobilfunkTor() === '' && mobilfunkTor(null, null) === '');
    ok('… auch wenn nur CJ das Netz nennt', /^mobilfunk: nur GSM/.test(rechtTor({ titel: 'Kinderuhr mit Kamera', text: '<p>Schön</p>', cjText: '<p>Call function <b>GSM</b>850/900/1800/1900</p>' })) && rechtTor({ titel: 'Kinderuhr', text: '<p>mit SIM-Karte</p>', cjName: '4G Kids Watch' }) === '');
  }
  ok('nur geschützte Figuren → gesperrt', /^figur: /.test(rechtTor({ titel: 'Kuscheldecke', varianten: ['Travel Snoopy', 'Blue Stitch'] })));
  ok('eine neutrale Ausführung oder keine Angabe → frei', rechtTor({ titel: 'Kuscheldecke', varianten: ['Travel Snoopy', 'Camping'] }) === '' && figurTor([]) === '' && figurTor() === '' && figurTor([null]) === '' && rechtTor({ titel: 'Kuscheldecke' }) === '');
  ok('Regel fällt aus → Sperre statt Durchlass', /^regel-fehler/.test(rechtTor({ titel: { toString() { throw new Error('kaputt'); } } })));
  ok('englische Wörter genannt, jedes einmal', namensMaengel('Silk-Schal aus Silk').join() === 'englische Wörter: Silk' && namensMaengel('Sandalen mit Chunky Heel')[0]?.startsWith('englische Wörter: '));
  { const L = m => rechtTor({ varianten: [], ...m }).startsWith('lernware-chinesisch');
    ok('Lernware nur für Chinesisch gesperrt', [{ cjName: 'Little Oxford Chinese-English Bilingual Reading Pen Universal English Reading Machine For Young Children' }, { cjName: 'Universal Reading Pen English Learning Machine Translation Artifact' },
      { cjName: 'Educational Bilingual Card Early Education Learning Machine' }, { titel: 'Holzkarten', cjName: 'Wooden Toy', cjChinesisch: '["幼儿识字卡片早教"]' }, { titel: 'Hörstift', cjName: 'Kids Pen', cjChinesisch: '儿童点读笔' }].every(L));
    ok('andere Lese- und Lernware frei', [{ cjName: 'X2 International Multi-language English Reading Offline Talking Pen' }, { cjName: 'LED Book Reading Pen Light' }, { cjName: 'English Talking Flash Cards Early Education Machine' }, { cjName: 'Montessori Wooden Puzzle Educational Toy', cjChinesisch: '蒙氏早教玩具' },
      { cjName: 'Women Chinese Characters Print Hoodie' }, { cjName: 'Reading Glasses' }, { titel: 'Lesekissen', cjName: 'Reading Pillow' }, { titel: 'Baukasten', cjName: 'Hand Crank Generator Educational Kit', cjText: 'manual Chinese and English' }].every(m => !L(m))); }
  ok('Wirkversprechen genannt', namensMaengel('Maske gegen Falten').includes('Wirkversprechen im Titel'));
  ok('Lehnwörter und deutsche Namen sind gut', ['Herren-Shirt mit Print', 'Smartwatch mit Pulsmesser', 'Minikleid mit Stehkragen', '', null, undefined].every(t => namensMaengel(t).length === 0));
  const t = textSauber('<p>Das Printed Lace-Patchwork V-Neck Long-Sleeve Dress ist ein elegantes Kleid.</p><ul><li>Fischmaul</li></ul>', { typ: 'Damenmode' });
  ok('Text gesäubert', !/Printed|V-Neck/.test(t) && !/Fischmaul/.test(t) && /<ul>/.test(t));
  ok('leerer oder fehlender Text bleibt unverändert', textSauber('') === '' && textSauber(null) === null && textSauber('<p>Ein Kissen aus Leinen für das Sofa.</p>') === '<p>Ein Kissen aus Leinen für das Sofa.</p>');
  for (const f of ['cj_category_fill.mjs', 'cj_sku_import.mjs', 'cj_trending_import.mjs']) { const q = fs.readFileSync(path.join(REPO, 'automation', f), 'utf8'); ok(f + ' gibt CJ-Name und Ausführungen ans Tor', /rechtTor\(\{ ?titel: ?title, [^;]*cjName: ?[^;]*productNameEn[^;]*cjText: ?\[[^;]*description[^;]*materialNameEn[^;]*varianten: ?\([^;]*variants[^;]*\}\)/.test(q)); ok(f + ' ruft Tor und Reinigung auf', /if\s?\(rg\)\s?\{ console\.log\('  ⛔ skip\(recht-tor\) pid='/.test(q) && /textSauber\(g\.html/.test(q)); }
  // 28.12.2026: die zwei Reserve-Importer (Handstart). Tor eingebaut, wirksam (continue) und VOR dem Anlegen
  for (const [f, anlegen] of [['cj_gaps_import.mjs', 'sgql(stok, SET, { input })'], ['premium_import.mjs', "SET, { input }"]]) {
    const q = fs.readFileSync(path.join(REPO, 'automation', f), 'utf8'), tor = q.search(/const rg = rechtTor\(\{ titel: (title|name), text: [^;]+\}\); if \(rg\) \{ console\.log\([^\n]*skip\(recht-tor\)[^\n]*continue; \} \}/);
    ok(f + ' (Reserve) prüft das Recht vor dem Anlegen', /import \{ rechtTor \} from '\.\/lib\/neuware_tore\.mjs'/.test(q) && tor > 0 && q.lastIndexOf(anlegen) > tor);
  }
  return { rot, n };
}
function abweichung() {
  try { execFileSync('git', ['fetch', '-q', 'origin', 'main'], { cwd: REPO, timeout: 60000, stdio: 'ignore' }); } catch { /* dann gilt der letzte bekannte Stand */ }
  return DATEIEN.filter(f => vonMain(f) !== fs.readFileSync(path.join(LIB, f), 'utf8'));
}
if (process.argv.includes('--main')) {
  try { const a = abweichung(); console.log(a.length ? `⚠️ NEUWARE-REGELN: ${a.join(', ')} auf main geändert → node automation/lib/neuware_tore_test.mjs --holen` : `NEUWARE-REGELN: ${DATEIEN.length} gemeinsame Dateien wortgleich mit main`); process.exit(a.length ? 1 : 0); } catch (e) { console.log('⚠️ NEUWARE-REGELN: nicht messbar — ' + String(e?.message || e).slice(0, 120)); process.exit(1); }
}
if (process.argv.includes('--holen')) {
  const a = abweichung(); if (!a.length) { console.log('nichts zu holen'); process.exit(0); }
  const d0 = fs.mkdtempSync(path.join(os.tmpdir(), 'neuware-')), d = path.join(d0, 'lib'); fs.mkdirSync(d); fs.symlinkSync(path.join(REPO, 'automation', 'data'), path.join(d0, 'data')); for (const f of DATEIEN) fs.writeFileSync(path.join(d, f), vonMain(f)); for (const f of ['neuware_tore.mjs', 'figuren.mjs']) fs.copyFileSync(path.join(LIB, f), path.join(d, f));
  const gut = ['recht_sperre_test.mjs', 'text_sauber_test.mjs'].every(f => spawnSync(process.execPath, [path.join(d, f)], { stdio: 'ignore', timeout: 60000 }).status === 0), { rot } = await selbsttest(path.join(d, 'neuware_tore.mjs'));
  if (!gut || rot.length) { console.log('⚠️ neue Fassung NICHT übernommen: ' + (gut ? rot.join('; ') : 'ihre eigenen Tests sind rot')); fs.rmSync(d0, { recursive: true, force: true }); process.exit(1); }
  for (const f of a) fs.copyFileSync(path.join(d, f), path.join(LIB, f)); fs.rmSync(d0, { recursive: true, force: true }); console.log('übernommen: ' + a.join(', ')); process.exit(0);
}
const { rot, n } = await selbsttest(path.join(LIB, 'neuware_tore.mjs'));
for (const x of rot) console.log('✗', x);
console.log(`NEUWARE-TORE-SELBSTTEST ${n - rot.length}/${n}`); process.exit(rot.length ? 1 : 0);
