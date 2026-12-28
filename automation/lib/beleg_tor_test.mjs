#!/usr/bin/env node
// Selbsttest + Mutationsprobe für beleg_tor.mjs (28.12.2026): Eigenschaften ohne Beleg im englischen CJ-Text fallen aus der Beschreibung.
//   node automation/lib/beleg_tor_test.mjs             Selbsttest
//   node automation/lib/beleg_tor_test.mjs --mutation  baut je einen Fehler ein; die unveränderte Kopie muss grün sein
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
const ICH = fileURLToPath(import.meta.url), LIB = path.dirname(ICH), REPO = path.join(LIB, '..', '..'), MODUL = path.join(LIB, 'beleg_tor.mjs');

async function kern(modul) {
  const B = await import(pathToFileURL(modul).href), rot = []; let n = 0;
  const ok = (name, x) => { n++; if (!x) rot.push(name); };
  const Q = 'Product information: Material: Silk Size: 53*53cm Suitable season: Summer Style: small square towel Packing list: Silk scarf * 1';
  const LANG = '<p>Kleines quadratisches Tuch mit Blumenmuster, das du um den Hals, ins Haar oder an die Tasche binden kannst. Es misst 53 × 53 cm.</p>';
  const o = (rest, q = Q, name = 'Crepe Satin Scarf For Women') => B.belegSicher({ title: 'Tuch', html: LANG + rest }, name, q);
  // ── Stichpunkte und Sätze
  let r = o('<h3>Das zeichnet es aus</h3><ul><li>Masse: 53 × 53 cm</li><li>Maschinenwaschbar bei 30 Grad</li></ul>');
  ok('unbelegter Stichpunkt fällt, belegter bleibt', !/waschbar/i.test(r.html) && /<li>Masse: 53 × 53 cm<\/li>/.test(r.html) && r.beleg.join() === 'waschbar');
  r = o('<h3>Das zeichnet es aus</h3><ul><li>Handgefertigt</li></ul>');
  ok('leere Liste fällt samt Überschrift', !/<h3>|<ul>/.test(r.html) && r.html === LANG);
  r = o('<p>Das Tuch ist atmungsaktiv. Es passt zum Sommerkleid.</p>');
  ok('unbelegter Satz fällt, der Rest des Absatzes bleibt', r.html.endsWith('<p>Es passt zum Sommerkleid.</p>'));
  r = o('<p>Das Tuch ist atmungsaktiv.</p>');
  ok('Absatz aus nur unbelegten Sätzen fällt ganz', r.html === LANG);
  r = o('<p>Das Tuch ist <strong>atmungsaktiv</strong>. Es passt zum Kleid.</p>');
  ok('Absatz mit Auszeichnung bleibt unberührt', /atmungsaktiv/.test(r.html));
  // ── 100 %
  r = o('<ul><li>Aus 100 % Seide</li><li>Rückseite aus reiner Seide</li><li>Baumwollmischung 100 % ohne Stoff</li></ul>');
  ok('«100 %» und «reine» vor einem Stoff fallen, das Wort Stoff bleibt', /<li>Aus Seide<\/li>/.test(r.html) && /<li>Rückseite aus Seide<\/li>/.test(r.html) && /100 % ohne/.test(r.html) && r.beleg.includes('100 %'));
  r = o('<ul><li>Aus 100 % Seide</li></ul>', 'Product information: Material: 100% Silk Size: 53*53cm');
  ok('«100 %» mit Beleg bleibt', /100 % Seide/.test(r.html) && !r.beleg);
  r = o('<ul><li>Feine Reinseide</li><li>Für den Verein Baumwolle</li></ul>');
  ok('Wortgrenze: «Verein Baumwolle» bleibt ganz', /Verein Baumwolle/.test(r.html));
  // ── Beleg im englischen Text oder im Namen
  const PAARE = [['Maschinenwaschbar', 'machine washable'], ['Spülmaschinenfest', 'dishwasher safe'], ['Atmungsaktiv', 'breathable mesh'], ['Handgefertigt', 'handmade'], ['Wieder aufladbar', 'rechargeable lithium battery'], ['Leiser Betrieb', 'low noise motor'],
    ['Hypoallergen', 'nickel free, skin friendly'], ['UV-Schutz', 'UV400 lens'], ['Rostfrei', 'stainless steel'], ['Kratzfest', 'scratch resistant'], ['Umweltfreundlich', 'environmental friendly'], ['BPA-frei', 'BPA free'], ['Hitzebeständig', 'high temperature resistant'],
    ['Rutschfest', 'non-slip sole'], ['Wasserdicht', 'waterproof'], ['Zusammenfaltbar', 'foldable'], ['Knitterfrei', 'wrinkle free'], ['Dehnbar', 'elastic waist'], ['In Geschenkbox', 'gift box']];
  for (const [de, en] of PAARE) {
    const ohne = o(`<ul><li>${de}</li><li>Farbe: Blau</li></ul>`, 'Product information: Color: blue, red, green, yellow'), mit = o(`<ul><li>${de}</li><li>Farbe: Blau</li></ul>`, `Product information: Color: blue, red. ${en}`), name = o(`<ul><li>${de}</li><li>Farbe: Blau</li></ul>`, 'Product information: Color: blue, red, green, yellow', `Blue Thing ${en}`);
    ok(`${de}: fällt ohne Beleg`, !ohne.html.includes(`<li>${de}</li>`) && ohne.html.includes('Farbe: Blau'));
    ok(`${de}: bleibt mit Beleg im Text`, mit.html.includes(`<li>${de}</li>`));
    ok(`${de}: bleibt mit Beleg im Namen`, name.html.includes(`<li>${de}</li>`));
  }
  // ── nichts anfassen, wenn nichts beweisbar ist
  r = o('<ul><li>Maschinenwaschbar</li></ul>', 'n/a');
  ok('kurze Quelle: nichts geprüft', /Maschinenwaschbar/.test(r.html) && !r.beleg && !r.belegOffen);
  r = B.belegSicher({ title: 'Tuch', html: '<p>Handgefertigt aus Garn.</p><ul><li>Handgemacht</li></ul>' }, 'Scarf', Q);
  ok('bliebe zu wenig Text, bleibt alles und wird gemeldet', /Handgefertigt aus Garn/.test(r.html) && r.belegOffen?.join() === 'handgefertigt' && !r.beleg);
  ok('sachliche Wörter und Klappen-/Faltenwörter bleiben', (() => { const x = '<ul><li>Weich und robust</li><li>Seitliche Klappe</li><li>Zweifaltiger Rock</li><li>Weicher Baumwollstoff</li></ul>'; return o(x).html === LANG + x; })());
  ok('kein Objekt, kein Text: unverändert', B.belegSicher(null, 'x', Q) === null && B.belegSicher({ title: 'x' }, 'x', Q).title === 'x');
  // ── Verdrahtung: alle drei Importer gehen mit dem ganzen CJ-Text durch fallenSicher (cj_copy_prompt.mjs)
  if (modul === MODUL) {
    const log = console.log; console.log = () => {}; const P = await import(pathToFileURL(path.join(REPO, 'automation', 'cj_copy_prompt.mjs')).href);
    const w = P.fallenSicher({ title: 'Tuch mit Blumen', html: LANG + '<ul><li>Maschinenwaschbar</li><li>Aus 100 % Seide</li></ul>' }, 'Crepe Satin Scarf', Q); console.log = log;
    ok('fallenSicher streicht unbelegte Eigenschaften', !/waschbar|100 %/.test(w.html) && /<li>Aus Seide<\/li>/.test(w.html));
    for (const d of ['cj_category_fill', 'cj_sku_import', 'cj_trending_import']) ok(`${d}: ganzer CJ-Text als Quelle`, (q => /fallenSicher\([^;]*,\s*feats\)/.test(q) && /const feats ?= ?\(d\.description ?\|\| ?''\)\.replace\(\/<\[\^>\]\+>\/g, ?' '\)\.replace\(\/\\s\+\/g, ?' '\)\.trim\(\);/.test(q))(fs.readFileSync(path.join(REPO, 'automation', d + '.mjs'), 'utf8')));
  }
  ok('unbelegt() nennt die Klassen', B.unbelegt('Maschinenwaschbar, aus 100 % Seide, wasserdicht', Q).join() === 'waschbar,wasser,100 %' && B.unbelegt('Kleines Tuch', Q).length === 0);
  return { rot, n };
}
const MUTATIONEN = [
  ['OHNE ÄNDERUNG (muss überleben)', 'const MIN = 90;', 'const MIN = 90;'],
  ['Beleg egal', "const pruef = t => KLASSEN.filter(([, d, e]) => d.test(t) && !e.test(q))", 'const pruef = t => KLASSEN.filter(([, d]) => d.test(t))'],
  ['nichts fällt', "const pruef = t => KLASSEN.filter(([, d, e]) => d.test(t) && !e.test(q))", 'const pruef = t => KLASSEN.filter(() => false)'],
  ['Name zählt nicht als Beleg', "`${nameEn || ''} ${quelle || ''}`", "`${quelle || ''}`"],
  ['Quelle zählt nicht als Beleg', "`${nameEn || ''} ${quelle || ''}`", "`${nameEn || ''}`"],
  ['kurze Quelle trotzdem geprüft', "if (String(quelle || '').trim().length < 25) return o;", ''],
  ['«100 %» ohne Beleg bleibt', '{ weg.push(\'100 %\'); h = v; }', '{ }'],
  ['«100 %» fällt trotz Beleg', "if (!STOFF_BELEG.test(q)) {", 'if (true) {'],
  ['Wortgrenze vor «rein» weg', '(?<![A-Za-zÄÖÜäöüß])rein(?:e[rnms]?)', 'rein(?:e[rnms]?)?'],
  ['Stoffwort nicht verlangt', "(?=(?:${R.stoffe})(?![a-zäöü]))", ''],
  ['Absatz mit Auszeichnung zerlegt', 'if (/<[a-z]/i.test(i)) return m;', ''],
  ['Restsätze gehen verloren', "return gut.join(' ').trim().length ? `<p>${gut.join(' ').trim()}</p>` : '';", "return '';"],
  ['leerer Absatz bleibt', "return gut.join(' ').trim().length ? `<p>${gut.join(' ').trim()}</p>` : '';", "return `<p>${gut.join(' ').trim()}</p>`;"],
  ['leere Liste bleibt', "h = h.replace(/<h3>[^<]*<\\/h3>\\s*<ul>\\s*<\\/ul>/gi, '').replace(/<ul>\\s*<\\/ul>/gi, '');", ''],
  ['Mindestlänge egal', 'if (nackt(h).length < MIN)', 'if (false)'],
  ['Meldung fehlt', 'o.html = h; o.beleg = [...new Set(weg)];', 'o.html = h;'],
  ['unbelegt() ohne 100 %', "aus.push('100 %');", ';'],
];
function mutation() {
  const quelle = fs.readFileSync(MODUL, 'utf8'), wurzel = fs.mkdtempSync(path.join(os.tmpdir(), 'belegmut-')); let schlecht = 0;
  MUTATIONEN.forEach(([name, alt, neu], nr) => {
    if (quelle.split(alt).length !== 2) { schlecht++; console.log('⛔ Mutation passt nicht zum Code:', name, quelle.split(alt).length - 1); return; }
    const w = path.join(wurzel, String(nr), 'automation', 'lib'); fs.mkdirSync(w, { recursive: true }); fs.symlinkSync(path.join(REPO, 'automation', 'data'), path.join(w, '..', 'data'));
    const m = path.join(w, 'beleg_tor.mjs'); fs.writeFileSync(m, quelle.replace(alt, () => neu));
    const tot = spawnSync(process.execPath, [ICH, '--kern', m], { stdio: 'ignore', timeout: 30000 }).status !== 0;
    if (/^OHNE ÄNDERUNG/.test(name)) { if (tot) { schlecht++; console.log('⛔ die unveränderte Kopie ist rot — die Mutationsprobe beweist nichts'); } } else if (!tot) { schlecht++; console.log('✗ überlebt:', name); }
  });
  fs.rmSync(wurzel, { recursive: true, force: true });
  console.log(`MUTATION ${MUTATIONEN.length - schlecht}/${MUTATIONEN.length} wie erwartet`); return schlecht ? 1 : 0;
}
if (process.argv.includes('--mutation')) process.exit(mutation());
const k = process.argv.indexOf('--kern'), { rot, n } = await kern(k > 0 ? process.argv[k + 1] : MODUL);
for (const x of rot) console.log('✗', x);
console.log(`BELEG-TOR-SELBSTTEST ${n - rot.length}/${n}`);
process.exit(rot.length ? 1 : 0);
