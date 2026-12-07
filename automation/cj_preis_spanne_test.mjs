// cj_preis_spanne_test.mjs — Selbsttest des Preis-Ausreisser-Filters (07.12.2026, Auftrag preis_ausreisser_importer_filter).
//
// Was der Filter schützt: chf() preist eine CJ-Preisspanne («3.2 -- 390») mit der OBEREN Zahl, die Gruppenfilter der Importer lasen nur die
// UNTERE → Standardvariante CHF 441.90 / 4'245.90 (Kissenbezug, Drehfutter). Jetzt überspringen cj_category_fill.mjs und cj_trending_import.mjs
// Ware ab Faktor SPANNE_MAX (Standard 5, «0» = aus) VOR dem teuren product/query.
//
// Geprüft wird:
//   1. spannenFaktor / spannenMax / spanneZuWeit gegen Köder (MUSS auslösen) und Gegenköder (darf NICHT auslösen),
//   2. die Verdrahtung im Quelltext beider Importer (Import, Aufruf nach dem Preisfenster und vor dem nächsten product/query),
//   3. dass jeder Name, den ein Importer aus cj_preis.mjs holt, dort auch exportiert wird (sonst bricht er erst beim Start ab),
//   4. SPANNE_MAX im echten Kindprozess (unset → 5, «0» → aus, «2» → strenger, «abc» → 5),
//   5. Mutationsprobe: jede Schutzbedingung wird einzeln zerstört, und mindestens eine Prüfung MUSS dann ausschlagen.
// Schreibt NUR in ein eigenes mkdtemp-Verzeichnis (am Ende gelöscht), nie in echte /tmp-Dateien. Kein Netz, keine CJ-Punkte.
//   node automation/cj_preis_spanne_test.mjs
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const QUELLE = path.join(HIER, 'cj_preis.mjs');
delete process.env.SPANNE_MAX;   // der Test misst den Standard, nicht die Umgebung des Aufrufers

const nahe = (a, b, eps = 1e-6) => Math.abs(a - b) < eps;

// ── 1 + 4: Funktions- und Umgebungsprüfungen, auf JEDES Modul anwendbar (echt oder Mutante) ────────────────────────────────────────────────
function kindProzess(datei, spanneMax) {
  const code = `import(${JSON.stringify(pathToFileURL(datei).href)}).then(m => console.log(JSON.stringify({ max: m.SPANNE_MAX, weit: m.spanneZuWeit('4.41-12.22'), riesig: m.spanneZuWeit('3.2 -- 390') })))`;
  const env = { ...process.env };
  if (spanneMax === undefined) delete env.SPANNE_MAX; else env.SPANNE_MAX = spanneMax;
  const r = spawnSync(process.execPath, ['--input-type=module', '-e', code], { env, encoding: 'utf8', timeout: 20000 });
  try { return JSON.parse((r.stdout || '').trim().split('\n').pop()); } catch { return { fehler: (r.stderr || r.stdout || 'kein Ergebnis').slice(0, 200) }; }
}

async function pruefungen(datei) {
  const fehler = [];
  let n = 0;
  const t = (name, ok) => { n++; if (!ok) fehler.push(name); };
  const m = await import(pathToFileURL(datei).href + '?v=' + Math.random().toString(36).slice(2));

  // Köder: diese Spannen MÜSSEN erkannt werden
  t('3.2 -- 390 = 121.875 (Auftrag)', nahe(m.spannenFaktor('3.2 -- 390'), 121.875));
  t('«4.41-12.22» (ein Bindestrich) = 2.77 (Auftrag)', m.spannenFaktor('4.41-12.22').toFixed(2) === '2.77');
  t('Gedankenstrich «3.2 – 390»', nahe(m.spannenFaktor('3.2 – 390'), 121.875));
  t('Geviertstrich «3.2 — 390»', nahe(m.spannenFaktor('3.2 — 390'), 121.875));
  t('Drehfutter 33.17-1888.06 = 56.9x', m.spannenFaktor('33.17-1888.06').toFixed(1) === '56.9');
  t('Uhrenbeweger 28.94-342.72 = 11.8x', m.spannenFaktor('28.94-342.72').toFixed(1) === '11.8');
  t('Kissenbezug 37.33-210.94 = 5.7x', m.spannenFaktor('37.33-210.94').toFixed(1) === '5.7');
  t('gleiche Zahl «5.00-5.00» = 1', m.spannenFaktor('5.00-5.00') === 1);

  // Gegenköder: das ist KEINE Spanne → 0
  t('«12.5» = 0 (Auftrag)', m.spannenFaktor('12.5') === 0);
  t('«» = 0 (Auftrag)', m.spannenFaktor('') === 0);
  t('null / undefined / Müll = 0', [null, undefined, 'abc', ' ', '--', '-5', '0', '0 -- 0'].every(w => m.spannenFaktor(w) === 0));
  t('Zahl 12.5 = 0', m.spannenFaktor(12.5) === 0);
  t('Zahl 1e-7 = 0 (zerfiel sonst am «-» des Exponenten)', m.spannenFaktor(1e-7) === 0);
  t('untere Zahl 0 zählt nicht: «0.00-5.00» = 0', m.spannenFaktor('0.00-5.00') === 0);

  // Entscheidung mit Schwelle
  t('Standard 5: 121.9x löst aus', m.spanneZuWeit('3.2 -- 390', 5) > 0);
  t('Standard 5: Kissenbezug 5.7x löst aus', m.spanneZuWeit('37.33-210.94', 5) > 0);
  t('Standard 5: 2.77x löst NICHT aus', m.spanneZuWeit('4.41-12.22', 5) === 0);
  t('Grenze: Faktor genau 5 löst aus', m.spanneZuWeit('1-5', 5) === 5);
  t('Grenze: 4.99 löst nicht aus', m.spanneZuWeit('1-4.99', 5) === 0);
  t('SPANNE_MAX=0 schaltet aus (Auftrag)', m.spanneZuWeit('3.2 -- 390', 0) === 0);
  t('SPANNE_MAX=2: 2.77x löst aus (Auftrag)', m.spanneZuWeit('4.41-12.22', 2) > 0);

  // Umgebungswert lesen: leer/Müll fällt auf 5 zurück (ein Tippfehler schaltet den Schutz nicht ab), «0» ist ausdrücklich AUS
  t('spannenMax leer / null / undefined = 5', m.spannenMax('') === 5 && m.spannenMax(null) === 5 && m.spannenMax(undefined) === 5);
  t('spannenMax «0» = 0', m.spannenMax('0') === 0);
  t('spannenMax «2» = 2, « 7 » = 7', m.spannenMax('2') === 2 && m.spannenMax(' 7 ') === 7);
  t('spannenMax Müll («abc», «-3», «Infinity») = 5', m.spannenMax('abc') === 5 && m.spannenMax('-3') === 5 && m.spannenMax('Infinity') === 5);

  // Ursache bleibt belegt: chf() preist die Spanne mit der OBEREN Zahl — genau das fängt der Filter ab
  const hoch = parseFloat(m.chf('3.2 -- 390', 200));
  t('chf(«3.2 -- 390») preist wie chf(«390») und über CHF 300', hoch > 300 && hoch === parseFloat(m.chf('390', 200)));
  t('derselbe Wert wird vom Filter erkannt', m.spanneZuWeit('3.2 -- 390', 5) > 0);

  // Kindprozess: die Umgebungsvariable erreicht SPANNE_MAX wirklich (Import-Zeit)
  const k0 = kindProzess(datei, undefined), k1 = kindProzess(datei, '0'), k2 = kindProzess(datei, '2'), k3 = kindProzess(datei, 'abc');
  t('Kind unset: Standard 5, 2.77x frei, 121.9x gesperrt', k0.max === 5 && k0.weit === 0 && nahe(k0.riesig, 121.875));
  t('Kind SPANNE_MAX=0: nichts gesperrt', k1.max === 0 && k1.weit === 0 && k1.riesig === 0);
  t('Kind SPANNE_MAX=2: 2.77x gesperrt', k2.max === 2 && k2.weit > 2.7 && k2.weit < 2.8);
  t('Kind SPANNE_MAX=abc: fällt auf 5 zurück', k3.max === 5 && k3.weit === 0 && nahe(k3.riesig, 121.875));
  return { fehler, n };
}

// ── 2: Verdrahtung im Quelltext der Importer ─────────────────────────────────────────────────────────────────────────────────────────────
// Der Aufruf muss NACH dem Preisfenster stehen und VOR dem nächsten product/query (das kostet 10 CJ-Punkte), ausserdem im Import stehen.
function verdrahtung(src, fensterMarke) {
  const f = [];
  if (!/import\s*\{[^}]*\bspanneZuWeit\b[^}]*\}\s*from\s*'\.\/cj_preis\.mjs'/.test(src)) f.push('Import von spanneZuWeit fehlt');
  const iFenster = src.indexOf(fensterMarke);
  const iFilter = src.indexOf('spanneZuWeit(p.sellPrice)');
  if (iFenster < 0) f.push('Preisfenster nicht gefunden');
  if (iFilter < 0) f.push('Aufruf spanneZuWeit(p.sellPrice) fehlt');
  if (iFenster >= 0 && iFilter >= 0) {
    if (iFilter < iFenster) f.push('Filter steht VOR dem Preisfenster');
    const iQuery = src.indexOf('/product/query?pid=', iFenster);
    if (iQuery >= 0 && iQuery < iFilter) f.push('Filter steht NACH product/query (kostet dann schon Punkte)');
  }
  if (!/spanneZuWeit\(p\.sellPrice\);\s*if\(sp\)\{console\.log\('  skip\(preisspanne\)'[^}]*continue;\}/.test(src)) f.push('Zeile «skip(preisspanne)» + continue fehlt');
  return f;
}
const IMPORTER = [
  ['cj_category_fill.mjs', 'if(pr<grp.minP||pr>grp.maxP)continue;'],
  ['cj_trending_import.mjs', 'if(_hi<1.5||_lo>90)continue;'],
];

// ── 3: Jeder Name, den ein Importer aus cj_preis.mjs holt, wird dort exportiert ──────────────────────────────────────────────────────────
function importierteNamen(src) {
  const namen = [];
  for (const mt of src.matchAll(/import\s*\{([^}]*)\}\s*from\s*'\.\/cj_preis\.mjs'/g))
    for (const roh of mt[1].split(',')) { const n = roh.trim().split(/\s+as\s+/)[0].trim(); if (n) namen.push(n); }
  return namen;
}

// ── 5: Mutationsprobe ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
// [Name, Funktion Quelltext → Quelltext]. Jede Mutante MUSS mindestens eine Prüfung zum Ausschlag bringen, sonst ist der Test zu schwach.
// Ersetzt die ERSTE Stelle `von` hinter `marke` — und nur, wenn dazwischen kein weiteres «export const» liegt (die Stelle gehört also
// wirklich zur Funktion hinter der Marke, nicht zu einer späteren).
const nachMarke = (marke, von, nach) => s => {
  const i = s.indexOf(marke);
  if (i < 0) throw new Error('Marke fehlt: ' + marke);
  const j = s.indexOf(von, i);
  if (j < 0) throw new Error('Mutationsstelle fehlt: ' + von);
  if (s.slice(i + marke.length, j).includes('export const ')) throw new Error('Mutationsstelle liegt nicht in «' + marke + '»: ' + von);
  return s.slice(0, j) + nach + s.slice(j + von.length);
};
const MUTANTEN = [
  ['Ausschalter «max > 0» entfernt', nachMarke('export const spanneZuWeit', 'max > 0 && f >= max', 'f >= max')],
  ['Grenze «>=» zu «>»', nachMarke('export const spanneZuWeit', 'f >= max', 'f > max')],
  ['Zahlen-Wache «typeof» entfernt', nachMarke('export const spannenFaktor', "if (typeof w === 'number') return 0;", '')],
  ['Null-Filter «x > 0» entfernt', nachMarke('export const spannenFaktor', '&& x > 0', '')],
  ['Standard bei Müll zu 0 (stilles Abschalten)', nachMarke('export const spannenMax', ': SPANNE_MAX_STANDARD;\n};', ': 0;\n};')],
  ['Gedankenstrich-Trenner entfernt', nachMarke('export const spannenFaktor', '[-–—]', '[-]')],
  ['«t.length > 1» zu «> 0» (Einzelzahl wird Spanne)', nachMarke('export const spannenFaktor', 't.length > 1', 't.length > 0')],
  ['max/min vertauscht', nachMarke('export const spannenFaktor', 'Math.max(...t) / Math.min(...t)', 'Math.min(...t) / Math.max(...t)')],
  ['Umgebung ignoriert (SPANNE_MAX fest 5)', nachMarke('export const SPANNE_MAX =', 'spannenMax();', '5;')],
];

// ── Lauf ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
let alleFehler = 0;
const melde = (kopf, liste) => { for (const x of liste) { alleFehler++; console.log(`  ✗ ${kopf}: ${x}`); } };

const echt = await pruefungen(QUELLE);
melde('cj_preis.mjs', echt.fehler);
console.log(`Funktion + Umgebung: ${echt.n - echt.fehler.length}/${echt.n} Prüfungen ok`);

// 2 Verdrahtung (echt) + Köder
let verdrahtungOk = 0, verdrahtungN = 0;
const quellen = {};
for (const [datei, marke] of IMPORTER) {
  quellen[datei] = fs.readFileSync(path.join(HIER, datei), 'utf8');
  const f = verdrahtung(quellen[datei], marke);
  verdrahtungN++; if (!f.length) verdrahtungOk++;
  melde(datei, f);
  // Köder: ohne den Aufruf MUSS die Verdrahtungsprüfung ausschlagen
  const koeder = verdrahtung(quellen[datei].replace('spanneZuWeit(p.sellPrice)', 'nichts(p.sellPrice)'), marke);
  verdrahtungN++; if (koeder.length) verdrahtungOk++; else { alleFehler++; console.log(`  ✗ ${datei}: Köder «Aufruf entfernt» schlug nicht aus`); }
  // Köder: Filter hinter product/query verschoben (nur im Prüf-Text, nie in der Datei)
  const iF = quellen[datei].indexOf('spanneZuWeit(p.sellPrice)');
  const hinten = quellen[datei].replace('spanneZuWeit(p.sellPrice)', 'nichts(p.sellPrice)') + '\n/product/query?pid=\n' + 'spanneZuWeit(p.sellPrice); if(sp){console.log(\'  skip(preisspanne)\',1);continue;}';
  const f3 = verdrahtung(hinten, marke);
  verdrahtungN++; if (f3.some(x => /NACH product\/query/.test(x)) || iF < 0) verdrahtungOk++; else { alleFehler++; console.log(`  ✗ ${datei}: Köder «Filter nach product/query» schlug nicht aus (${f3.join('; ') || 'keine Meldung'})`); }
}
console.log(`Verdrahtung (Quelltext, mit Köder): ${verdrahtungOk}/${verdrahtungN} ok`);

// 3 Link: jeder importierte Name wird exportiert (alle fünf Nutzer von cj_preis.mjs)
const echtModul = await import(pathToFileURL(QUELLE).href);
const nutzer = fs.readdirSync(HIER).filter(x => /\.mjs$/.test(x) && x !== 'cj_preis.mjs');
let linkN = 0, linkOk = 0;
for (const datei of nutzer) {
  const namen = importierteNamen(fs.readFileSync(path.join(HIER, datei), 'utf8'));
  for (const n of namen) { linkN++; if (n in echtModul) linkOk++; else { alleFehler++; console.log(`  ✗ ${datei} importiert «${n}», cj_preis.mjs exportiert es nicht`); } }
}
console.log(`Link (Import = Export): ${linkOk}/${linkN} Namen in ${nutzer.filter(d => importierteNamen(fs.readFileSync(path.join(HIER, d), 'utf8')).length).length} Dateien ok`);

// 5 Mutationsprobe
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'spanne-test-'));
let erkannt = 0;
try {
  const orig = fs.readFileSync(QUELLE, 'utf8');
  let i = 0;
  for (const [name, mutiere] of MUTANTEN) {
    let neu;
    try { neu = mutiere(orig); } catch (e) { alleFehler++; console.log(`  ✗ Mutante «${name}» nicht anwendbar: ${e.message}`); continue; }
    if (neu === orig) { alleFehler++; console.log(`  ✗ Mutante «${name}» ändert nichts`); continue; }
    const datei = path.join(tmp, `mutante${++i}.mjs`);
    fs.writeFileSync(datei, neu);
    let r;
    try { r = await pruefungen(datei); } catch (e) { r = { fehler: ['Modul ladet nicht: ' + e.message.slice(0, 80)] }; }
    if (r.fehler.length) erkannt++; else { alleFehler++; console.log(`  ✗ Mutante «${name}» ÜBERLEBT — der Test ist an dieser Stelle zu schwach`); }
  }
} finally { fs.rmSync(tmp, { recursive: true, force: true }); }
console.log(`Mutationsprobe: ${erkannt}/${MUTANTEN.length} Mutanten erkannt`);

console.log(alleFehler ? `\n✗ ${alleFehler} Fehler` : '\n✓ Preis-Spanne-Selbsttest: alles ok');
process.exit(alleFehler ? 1 : 0);
