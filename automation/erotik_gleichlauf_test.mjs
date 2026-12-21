// erotik_gleichlauf_test.mjs — Test der Erotik-Regel (21.12.2026, dropship/EROTIK-TOR-2112.md). NUR LESEN, kein Netz.
//  1. JS-Kanarien (data/erotik_kanarien.json: alle Korpus-Urteile vom 21.12. + Schutz-Kanarien aus echten Titeln/CJ-Namen)
//  2. Gleichlauf py=js: EIN python3-Aufruf (erotik_regel.ist_erotik) über Kanarien + Titel-Korpus; verglichen wird die TREFFER-ZEICHENKETTE
//     («klasse:wort»), nicht nur ja/nein. Korpus: EXPORT (Komma-Liste jsonl mit title/productType/tags; Standard /tmp/export.jsonl)
//     und NAMEN (Textdatei, ein Name je Zeile, z. B. englische CJ-Namen). Fehlt der Export, laufen nur die Kanarien (Meldung).
//  3. Python-Selbsttest (Kanarien + Mutationsprobe je Schutzbedingung) als Unterprozess.
//  4. Verdrahtung (Modultest ≠ Verdrahtungstest): jeder der drei CJ-Importer importiert die Regel, fragt sie an der LISTE (englischer Name,
//     vor der Detailabfrage) und vor dem Anlegen (deutscher Titel + CJ-Name), überspringt mit Protokoll «erotik-tor» + CJ-pid, Ledger,
//     `continue`; cj_category_fill/cj_trending_import: Tor VOR dem DRY-Ausstieg, Ledger nur scharf; cj_sku_import: Kanarien im --selbsttest.
// Exit 0 nur bei 0 Fehlern.   node automation/erotik_gleichlauf_test.mjs
import { readFileSync, existsSync, writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { istErotik, erotikTor, kanarienFehler, kanarien, norm } from './erotik_regel.mjs';

const HIER = path.dirname(fileURLToPath(import.meta.url));
let fehler = 0;
const f = (m) => { fehler++; console.log('  FEHLER ' + m); };

// 1. Kanarien (JS)
const kf = kanarienFehler();
for (const k of kf.slice(0, 15)) f(`JS-Kanarie «${k[0]}» [${k[1]}] erwartet ${k[3]} (${k[4]})`);
console.log(`JS-Kanarien: ${kanarien().length}, falsch: ${kf.length}`);

// Kleine Bauform-Proben des Importer-Tors (deutsch ODER englisch; leere Felder = kein Treffer)
const tor = [
  [{ titel: 'Elektrischer Bondage-Timer mit USB-Ladung' }, true],
  [{ titel: 'Leder-Gürtel mit Schnalle', cjName: 'Faux Leather Pet Collar With Metal Chain - Adult Role Play Choker For BDSM Training' }, true],
  [{ titel: 'Sinnliches Abendkleid', cjName: 'Sexy Lingerie Ultra-thin Lace Bra Set' }, false],
  [{ titel: '', cjName: '', cjKategorie: '' }, false],
  [{}, false],
];
for (const [a, soll] of tor) if (Boolean(erotikTor(a)) !== soll) f(`erotikTor(${JSON.stringify(a).slice(0, 80)}) ≠ ${soll}`);
if (istErotik(null) !== '' || istErotik(undefined, undefined, undefined) !== '') f('istErotik(null/undefined) ≠ ""');

// 2. Gleichlauf py=js
const proben = kanarien().map(([t, ty, tg]) => [t, ty, tg]);
proben.push(['PENISPUMPE', '', []], ['Massageöl für Intimpflege', '', []], ['MASSAGEÖL FÜR INTIMPFLEGE', '', []], ['Strasse Gleitmittel ß', '', null],
  ['İstanbul Vibrator', '', []], ['Fuss- und Handschellen Set', 'EROTIK', []], ['x', '', 'erotik,18plus'], [12345, 67, null]);
let korpus = 0;
for (const exp of (process.env.EXPORT || '/tmp/export.jsonl').split(',').filter(Boolean)) {
  if (!existsSync(exp)) { console.log(`⚠️ kein Korpus ${exp} — nur Kanarien`); continue; }
  for (const z of readFileSync(exp, 'utf8').split('\n')) {
    if (!z) continue;
    try { const x = JSON.parse(z); proben.push([x.title ?? '', x.productType ?? '', x.tags ?? []]); korpus++; } catch { /* Zeile überspringen */ }
  }
}
if (process.env.NAMEN && existsSync(process.env.NAMEN)) {
  for (const z of readFileSync(process.env.NAMEN, 'utf8').split('\n')) if (z.trim()) { proben.push([z, '', []]); korpus++; }
}
const dir = mkdtempSync(path.join(tmpdir(), 'erotikgl-'));
const inp = path.join(dir, 'in.json');
writeFileSync(inp, JSON.stringify(proben));
const py = `import json,sys\nsys.path.insert(0,${JSON.stringify(HIER)})\nimport erotik_regel as e\n` +
  `p=json.load(open(${JSON.stringify(inp)},encoding='utf-8'))\nprint(json.dumps([e.ist_erotik(t,ty,tg) for t,ty,tg in p]))`;
const r = spawnSync('python3', ['-I', '-c', py], { encoding: 'utf8', maxBuffer: 1 << 28 });
rmSync(dir, { recursive: true, force: true });
if (r.status !== 0) { f('python3 fehlgeschlagen: ' + (r.stderr || '').slice(0, 300)); }
else {
  const pyOut = JSON.parse(r.stdout);
  let abw = 0, treffer = 0;
  proben.forEach(([t, ty, tg], i) => {
    const js = istErotik(t, ty, tg);
    if (js) treffer++;
    if (js !== pyOut[i]) { abw++; if (abw <= 10) console.log(`  ABWEICHUNG «${String(t).slice(0, 60)}»: js=${JSON.stringify(js)} py=${JSON.stringify(pyOut[i])}`); }
  });
  console.log(`Gleichlauf: ${proben.length} Proben (davon Korpus ${korpus}), Treffer ${treffer}, Abweichungen py/js: ${abw}`);
  fehler += abw;
}
if (norm('ÄÖÜß') !== 'aeoeuess') f(`norm('ÄÖÜß') = ${norm('ÄÖÜß')}`);

// 3. Python-Selbsttest (Kanarien + Mutationsprobe)
const st = spawnSync('python3', [path.join(HIER, 'erotik_regel.py'), '--selbsttest'], { encoding: 'utf8', maxBuffer: 1 << 26 });
const stZeilen = (st.stdout || '').trim().split('\n');
console.log('PY-Selbsttest: ' + stZeilen.filter((z) => /^(KANARIEN|Mutationen|FERTIG)/.test(z)).join(' · '));
if (st.status !== 0) f('erotik_regel.py --selbsttest rot: ' + stZeilen.slice(-3).join(' | '));

// 4. Verdrahtung der drei Importer
const IMPORTER = [
  // [Datei, Listen-Anker (Tor muss DANACH und vor der Detailabfrage stehen), Anlege-Muster, DRY-Ausstieg (oder null), Ledger nur scharf?]
  ['cj_sku_import.mjs', /akkuGrund\(cand\.productNameEn/, /sgql\(t, SET, \{ i: input \}\)/, null, false],
  ['cj_category_fill.mjs', /waffenNachbildung\(nm\)/, /sgql\(st,SET,\{i:input\}\)/, /if\(DRY\)\{console\.log\(`  \[DRY\]/, true],
  ['cj_trending_import.mjs', /akkuEinzeln\(nm,p\.categoryName/, /sgql\(st,SET,\{i:input\}\)/, /if\(DRY\)\{console\.log\(`  \[DRY\]/, true],
];
for (const [datei, listAnker, anlegen, dryAus, nurScharf] of IMPORTER) {
  const q = readFileSync(path.join(HIER, datei), 'utf8');
  const v = [];
  if (!/import \{[^}]*\bistErotik\b[^}]*\berotikTor\b[^}]*\} from '\.\/erotik_regel\.mjs'/.test(q)) v.push('Import istErotik/erotikTor aus ./erotik_regel.mjs fehlt');
  const iListe = q.search(/istErotik\((?:cand\.productNameEn|nm)\b/);
  const iAnker = q.search(listAnker), iDetail = q.search(/\/product\/query\?pid=/);
  if (iListe < 0) v.push('Listen-Tor (englischer Name) fehlt');
  else {
    if (iAnker < 0 || iListe < iAnker) v.push('Listen-Tor steht nicht nach dem Listen-Anker');
    if (iDetail >= 0 && iListe > iDetail && datei !== 'cj_sku_import.mjs') v.push('Listen-Tor steht nach der Detailabfrage');
    const zl = q.slice(iListe, q.indexOf('\n', iListe));
    if (!/erotik-tor pid=\$\{(?:cand|p)\.pid\}/.test(zl)) v.push('Listen-Tor protokolliert nicht «erotik-tor pid=…»');
    if (!/continue;/.test(zl)) v.push('Listen-Tor ohne continue');
  }
  const iTor = q.search(/erotikTor\(\{/);
  const iSet = q.search(anlegen);
  if (iTor < 0) v.push('Anlege-Tor erotikTor({…}) fehlt');
  else {
    const block = q.slice(iTor, q.indexOf('} }', iTor) + 3);
    if (!/titel:\s*title/.test(block)) v.push('Anlege-Tor übergibt den deutschen Titel nicht');
    if (!/cjName:[^,]*productNameEn/.test(block)) v.push('Anlege-Tor übergibt den englischen CJ-Namen nicht');
    if (!/skip\(erotik-tor\) pid='\s*\+\s*(?:p\.)?pid/.test(block)) v.push('Anlege-Tor protokolliert nicht «skip(erotik-tor) pid=…»');
    if (!/appendFileSync\(\s*LEDGER/.test(block)) v.push('Anlege-Tor ohne Ledger');
    if (!/continue;/.test(block)) v.push('Anlege-Tor ohne continue');
    if (nurScharf && !/if\(!DRY\)\{\s*fs\.appendFileSync\(LEDGER/.test(block)) v.push('Ledger nicht nur scharf (if(!DRY))');
    if (iSet < 0 || iTor > iSet) v.push('Anlege-Tor steht nicht VOR dem Anlegen');
    if (dryAus) { const iDry = q.search(dryAus); if (iDry < 0 || iTor > iDry) v.push('Anlege-Tor steht nicht VOR dem DRY-Ausstieg'); }
  }
  if (datei === 'cj_sku_import.mjs' && !/eroKanarienFehler\(\)/.test(q.slice(q.indexOf("--selbsttest')"), q.indexOf("--stand')")))) v.push('--selbsttest ohne Erotik-Kanarien');
  for (const x of v) f(`VERDRAHTUNG ${datei}: ${x}`);
  console.log(`Verdrahtung ${datei}: ${v.length ? v.length + ' Lücke(n)' : 'ok'}`);
}
console.log(fehler ? `FERTIG: ${fehler} Fehler` : 'FERTIG: OK');
process.exit(fehler ? 1 : 0);
