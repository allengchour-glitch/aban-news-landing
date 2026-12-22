// erotik_gleichlauf_test.mjs — Test der Erotik-Regel (21.12.2026, dropship/EROTIK-TOR-2112.md). NUR LESEN, kein Netz.
//  1. JS-Kanarien (data/erotik_kanarien.json: alle Korpus-Urteile vom 21.12. + Schutz-Kanarien aus echten Titeln/CJ-Namen)
//  2. Gleichlauf py=js: EIN python3-Aufruf (erotik_regel.ist_erotik) über Kanarien + Titel-Korpus; verglichen wird die TREFFER-ZEICHENKETTE
//     («klasse:wort»), nicht nur ja/nein. Korpus: EXPORT (Komma-Liste jsonl mit title/productType/tags; Standard /tmp/export.jsonl)
//     und NAMEN (Textdatei, ein Name je Zeile, z. B. englische CJ-Namen). Fehlt der Export, laufen nur die Kanarien (Meldung).
//  3. Python-Selbsttest (Kanarien + Mutationsprobe je Schutzbedingung) als Unterprozess.
//  4. Verdrahtung (Modultest ≠ Verdrahtungstest): jeder der drei CJ-Importer importiert die Regel, fragt sie an der LISTE (englischer Name,
//     vor der Detailabfrage) und vor dem Anlegen (deutscher Titel + CJ-Name), überspringt mit Protokoll «erotik-tor» + CJ-pid, Ledger,
//     `continue`; cj_category_fill/cj_trending_import: Tor VOR dem DRY-Ausstieg, Ledger nur scharf; cj_sku_import: Kanarien im --selbsttest.
//  5. NACHBESSERUNG RUNDE 1 (Prüfer R1): VERHALTEN der drei Importer mit Attrappen (erotik_importer_verhalten_test.mjs: die echten Importer laufen
//     ohne Netz; Listen-Tor ohne Detailabfrage, Anlege-Tor ohne Anlage, Gegenprobe normale Ware + Mode), Selbsttest und Mutationsprobe des
//     Durchsetzers (inkl. lauf()/zurueck() ganz) und Mutationsprobe der Wache. Gleichlauf jetzt für BEIDE Funktionen: ist_erotik (mit gid) und
//     ist_erotik_cj (Importer-Tor am englischen Namen).
// Exit 0 nur bei 0 Fehlern.   node automation/erotik_gleichlauf_test.mjs
import { readFileSync, existsSync, writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { istErotik, istErotikCj, istErotikText, textKanarien, textKanarienFehler, erotikTor, kanarienFehler, kanarien, norm } from './erotik_regel.mjs';

const HIER = path.dirname(fileURLToPath(import.meta.url));
let fehler = 0;
const f = (m) => { fehler++; console.log('  FEHLER ' + m); };

// 1. Kanarien (JS)
const kf = kanarienFehler();
for (const k of kf.slice(0, 15)) f(`JS-Kanarie «${k[0]}» [${k[1]}] erwartet ${k[3]} (${k[4]})`);
console.log(`JS-Kanarien: ${kanarien().length}, falsch: ${kf.length}`);

// 22.12.2026 Textregel: Kanarien (JS) + Gleichlauf py=js je Treffer-Zeichenkette (TEXTE=jsonl mit title/productType/descriptionHtml = zusätzlicher Korpus)
for (const k of textKanarienFehler()) f(`Text-Kanarie «${k.t || k.n}» erwartet ${k.soll} (${k.q})`);
{
  const tp = textKanarien().map((k) => [k.t || '', k.x, k.typ || '', k.n || '']);
  tp.push(['Body', 'OFFENER&nbsp;Schritt\u00a0beim SLIP', '', ''], ['Body', null, '', ''], [null, 'Slip, offene<b>r</b> Schritt', null, null], ['Set', 'Slip mit offenem\u2011Schritt', '', '']);
  if (process.env.TEXTE && existsSync(process.env.TEXTE)) for (const z of readFileSync(process.env.TEXTE, 'utf8').split('\n')) if (z) { const x = JSON.parse(z); tp.push([x.title, x.descriptionHtml, x.productType, '']); }
  const d = mkdtempSync(path.join(tmpdir(), 'erotiktx-')), i = path.join(d, 'in.json');
  writeFileSync(i, JSON.stringify(tp));
  const p = spawnSync('python3', ['-I', '-c', `import json,sys\nsys.path.insert(0,${JSON.stringify(HIER)})\nimport erotik_regel as e\nprint(json.dumps([e.ist_erotik_text(*x) for x in json.load(open(${JSON.stringify(i)},encoding='utf-8'))]))`], { encoding: 'utf8', maxBuffer: 1 << 28 });
  rmSync(d, { recursive: true, force: true });
  if (p.status !== 0) f('Textregel python3: ' + (p.stderr || '').slice(-300));
  else {
    const o = JSON.parse(p.stdout); let abw = 0, tr = 0;
    tp.forEach(([titel, text, typ, name], n) => { const js = istErotikText({ titel, typ, name, text }); if (js) tr++; if (js !== o[n]) { abw++; if (abw < 6) f(`Textregel py≠js «${String(titel).slice(0, 50)}»: js=${js} py=${o[n]}`); } });
    console.log(`Textregel: ${tp.length} Proben, Treffer ${tr}, Abweichungen py/js: ${abw}`);
  }
}
// Kleine Bauform-Proben des Importer-Tors (deutsch ODER englisch; leere Felder = kein Treffer)
const tor = [
  [{ titel: 'Elektrischer Bondage-Timer mit USB-Ladung' }, true],
  [{ titel: 'Leder-Gürtel mit Schnalle', cjName: 'Faux Leather Pet Collar With Metal Chain - Adult Role Play Choker For BDSM Training' }, true],
  [{ titel: 'Sinnliches Abendkleid', cjName: 'Sexy Lingerie Ultra-thin Lace Bra Set' }, false],
  [{ titel: '', cjName: '', cjKategorie: '' }, false],
  // Nachbesserung Runde 1: zerlegte Wörter und die breitere Liste NUR am englischen Namen / an der CJ-Kategorie
  [{ titel: 'Alien-Figur aus Flüssigsilikon', cjName: 'Alien-shaped Masturb Ation Device Liquid Silicone Toy' }, true],
  [{ titel: 'Massagestab aus Silikon', cjName: 'Soft Silicone Massage Wand', cjKategorie: 'Sex Toys' }, true],
  [{ titel: 'Ring aus Edelstahl', cjName: 'Stainless Steel Cock Ring For Men' }, true],
  [{ titel: 'Pfauen-Ring verstellbar', cjName: 'Vintage Peacock Ring Adjustable Enamel' }, false],
  [{ titel: 'Unisex-Hoodie', cjName: 'Unisex Hoodie Analog Print' }, false],
  [{ titel: 'Stainless Steel Cock Ring For Men' }, false],   // die breite Liste gilt NICHT für den Titel (Bestand): nur cjName/cjKategorie
  [{}, false],
  [{ titel: 'Schlafanzug-Set mit Rock', cjName: "Women's Sheer Sleepwear Set", cjText: '<p>Style: Thong, String Bikini, Open-Crotch</p>' }, true],   // 22.12.2026: nur der CJ-Text sagt es
  [{ titel: 'Schlafanzug-Set mit Rock', text: '<p>Der Slip ist mit offenem Schritt gestaltet</p>' }, true],
  [{ titel: 'Nahtloser Body Shaper für Damen', cjText: 'Open crotch design is convenient for bathroom, no panties needed' }, false],
];
for (const [a, soll] of tor) if (Boolean(erotikTor(a)) !== soll) f(`erotikTor(${JSON.stringify(a).slice(0, 80)}) ≠ ${soll}`);
if (istErotik(null) !== '' || istErotik(undefined, undefined, undefined) !== '') f('istErotik(null/undefined) ≠ ""');

// 2. Gleichlauf py=js
// Probe = [titel, typ, tags, fkt ('' = ist_erotik, 'cj' = ist_erotik_cj), gid]
const proben = kanarien().map(([t, ty, tg, , , fk, gid]) => [t, ty, tg, fk, gid]);
proben.push(['PENISPUMPE', '', [], '', null], ['Massageöl für Intimpflege', '', [], '', null], ['MASSAGEÖL FÜR INTIMPFLEGE', '', [], '', null], ['Strasse Gleitmittel ß', '', null, '', null],
  ['İstanbul Vibrator', '', [], '', null], ['Fuss- und Handschellen Set', 'EROTIK', [], '', null], ['x', '', 'erotik,18plus', '', null], [12345, 67, null, '', null],
  ['x', '', [], '', 'gid://shopify/Product/15447929979265'], ['x', '', [], '', '15447929979265'], ['x', '', [], '', 15447929979265], ['x', '', [], '', 'gid://shopify/Product/1'],
  ['MASTURB-ATION Cup', '', null, 'cj', null], ['Peacock-Ring', 'Sex-Toys', null, 'cj', null], ['A  Nal', '', null, 'cj', null], ['G - Spot', '', null, 'cj', null], [null, null, null, 'cj', null],
  // Runde 2: Schutz-Ausnahmen und Sonderzeichen der erweiterten CJ-Liste (py=js)
  ['Men’s Energy Care Oil', '', null, 'cj', null], ['MENS VITALITY-SPRAY', '', null, 'cj', null], ['Baby Bottle Nipple Sucker', '', null, 'cj', null], ['Bottle-Nipple Clamps', '', null, 'cj', null],
  ['Love Eggs For Easter', '', null, 'cj', null], ['Hand Cuffs', 'Bondage', null, 'cj', null], ['Acrylic Lit Or', '', null, 'cj', null], ['C-Lit-Or', '', null, 'cj', null], ['Betonvibrator', '', [], '', null]);
let korpus = 0;
for (const exp of (process.env.EXPORT || '/tmp/export.jsonl').split(',').filter(Boolean)) {
  if (!existsSync(exp)) { console.log(`⚠️ kein Korpus ${exp} — nur Kanarien`); continue; }
  for (const z of readFileSync(exp, 'utf8').split('\n')) {
    if (!z) continue;
    try {
      const x = JSON.parse(z);
      proben.push([x.title ?? '', x.productType ?? '', x.tags ?? [], '', x.id ?? null], [x.title ?? '', x.productType ?? '', null, 'cj', null]); korpus++;
    } catch { /* Zeile überspringen */ }
  }
}
if (process.env.NAMEN && existsSync(process.env.NAMEN)) {
  for (const z of readFileSync(process.env.NAMEN, 'utf8').split('\n')) if (z.trim()) { proben.push([z, '', [], '', null], [z, '', null, 'cj', null]); korpus++; }
}
const dir = mkdtempSync(path.join(tmpdir(), 'erotikgl-'));
const inp = path.join(dir, 'in.json');
writeFileSync(inp, JSON.stringify(proben));
const py = `import json,sys\nsys.path.insert(0,${JSON.stringify(HIER)})\nimport erotik_regel as e\n` +
  `p=json.load(open(${JSON.stringify(inp)},encoding='utf-8'))\n` +
  `print(json.dumps([(e.ist_erotik_cj(t,ty) if fk=='cj' else e.ist_erotik(t,ty,tg,None,g)) for t,ty,tg,fk,g in p]))`;
const r = spawnSync('python3', ['-I', '-c', py], { encoding: 'utf8', maxBuffer: 1 << 28 });
rmSync(dir, { recursive: true, force: true });
if (r.status !== 0) { f('python3 fehlgeschlagen: ' + (r.stderr || '').slice(0, 300)); }
else {
  const pyOut = JSON.parse(r.stdout);
  let abw = 0, treffer = 0;
  proben.forEach(([t, ty, tg, fk, g], i) => {
    const js = fk === 'cj' ? istErotikCj(t, ty) : istErotik(t, ty, tg, undefined, g);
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
console.log('PY-Selbsttest: ' + stZeilen.filter((z) => /^(KANARIEN|Mutationen|FERTIG|WACHE-SELBSTTEST)/.test(z)).join(' · '));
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
  if (!/import \{[^}]*\bistErotikCj\b[^}]*\berotikTor\b[^}]*\} from '\.\/erotik_regel\.mjs'/.test(q)) v.push('Import istErotikCj/erotikTor aus ./erotik_regel.mjs fehlt');
  const iListe = q.search(/istErotikCj\((?:cand\.productNameEn|nm)\b/);   // Listen-Tor mit der breiteren CJ-Namens-Liste (zerlegte Wörter)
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
    if (!/cjText:\s*d\??\.description/.test(block)) v.push('Anlege-Tor übergibt die CJ-Beschreibung nicht');
    if (!/[ ,]text:\s*g\.html/.test(block)) v.push('Anlege-Tor übergibt den Shop-Text nicht');
    if (!/titel:\s*title/.test(block)) v.push('Anlege-Tor übergibt den deutschen Titel nicht');
    if (!/cjName:[^)]*\bd\??\.productNameEn/.test(block)) v.push('Anlege-Tor übergibt den englischen CJ-Namen der Detailabfrage nicht');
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

// 4b. NACHBESSERUNG RUNDE 2 (Prüfer R2): die übrigen Anlegepfade (cj_gaps_import und cj_autopilot = CJ, in .github/workflows verdrahtet; premium_import = BigBuy).
// Nur Verdrahtung (Muster + Reihenfolge) — kein Verhaltenslauf: cj_gaps_import liest/schreibt die echte Token-Datei /tmp/cj_token.json, cj_autopilot
// spricht über node:https (die fetch-Attrappe greift nicht). cj_real_luecke.py legt nichts an (setzt nur den Tag cj-real an Bestandsware).
const WEITERE = [
  // [Pfad ab Repo, Import-Muster, Listen-Tor-Muster (oder null), Tor vor dem Anlegen, Anlege-Muster]
  ['automation/cj_gaps_import.mjs', /import \{ istErotikCj, erotikTor \} from '\.\/erotik_regel\.mjs'/, /istErotikCj\(p\.productNameEn[^)]*\); if \(eg\) \{ console\.log\(`  erotik-tor pid=\$\{p\.pid\}[^\n]*return false/,
    /erotikTor\(\{ titel: title, typ: cfg\.type, tags, cjName: p\.nameEn \}\); if \(eg\) \{ console\.log\('  skip\(erotik-tor\) pid='[^\n]*appendFileSync\(LEDGER[^\n]*continue;/, /sgql\(stok, SET, \{ input \}\)/],
  ['dropship/cj_autopilot.mjs', /import \{ istErotikCj, erotikTor \} from '\.\.\/automation\/erotik_regel\.mjs'/, /istErotikCj\(p\.productNameEn[^)]*\); if \(eg\) \{ console\.log\(`  erotik-tor pid=\$\{p\.pid\}[^\n]*return false/,
    /erotikTor\(\{ titel: title, typ: '', tags, cjName: name, cjKategorie: d\.categoryName \|\| '' \}\); if \(eg\) \{ console\.log\('  skip\(erotik-tor\) pid='[^\n]*continue;/, /productSet\(synchronous:true,input:\$in\)/],
  ['automation/premium_import.mjs', /import \{ istErotik \} from '\.\/erotik_regel\.mjs'/, null,
    /istErotik\(name, 'Premium'\); if \(eg\) \{ console\.log\(`  skip\(erotik-tor\) id \$\{c\.id\}[^\n]*continue;/, /gql\(t, SET, \{ input \}\)/],
];
for (const [datei, imp, liste, tor, anlegen] of WEITERE) {
  if (!existsSync(path.join(HIER, '..', datei))) { console.log(`Verdrahtung ${datei}: übersprungen (Datei fehlt in dieser Kopie)`); continue; }
  const q = readFileSync(path.join(HIER, '..', datei), 'utf8');
  const v = [];
  if (!imp.test(q)) v.push('Import aus erotik_regel.mjs fehlt');
  if (liste) {
    const iL = q.search(liste), iD = q.search(/'\/product\/query'/);
    if (iL < 0) v.push('Listen-Tor (englischer Name, Protokoll «erotik-tor pid=…», return false) fehlt');
    else if (iD < 0 || iL > iD) v.push('Listen-Tor steht nicht VOR der Detailabfrage');
    const iDetail = q.search(/istErotikCj\((?:d\.productNameEn|name)\b[^;\n]*\); if \(eg\) \{ console\.log\('  skip\(erotik-tor\) pid='[^\n]*continue;/);
    if (iDetail < 0 || iDetail < iD) v.push('Tor am Detail-Namen (nach der Detailabfrage) fehlt');
  }
  const iT = q.search(tor), iS = q.search(anlegen);
  if (iT < 0) v.push('Tor vor dem Anlegen fehlt (Protokoll «skip(erotik-tor)», continue)');
  else if (iS < 0 || iT > iS) v.push('Tor steht nicht VOR dem Anlegen (productSet)');
  const nk = spawnSync(process.execPath, ['--check', path.join(HIER, '..', datei)], { encoding: 'utf8' });
  if (nk.status !== 0) v.push('node --check rot');
  for (const x of v) f(`VERDRAHTUNG ${datei}: ${x}`);
  console.log(`Verdrahtung ${datei}: ${v.length ? v.length + ' Lücke(n)' : 'ok'}`);
}
// Bauform-Proben Runde 2: die drei echten Log-Namen, die vorher angelegt wurden, und ihre Gegenproben
for (const [a, soll] of [
  [{ titel: 'Pflegeöl für Männer · 10 ml', cjName: "Men's Energy Care Oil", cjKategorie: 'Health Care' }, true],
  [{ titel: 'Pflegeöl für Männer · 10 ml', cjName: 'Men’s Energy Care Oil' }, true],   // typografischer Apostroph
  [{ titel: 'Körperschmuck-Clip', cjName: "Non-Piercing Fake Nipple Ring Clip-On Body Jewelry - Women's Bell Chain Breast Ornament" }, true],
  [{ titel: 'Manschetten-Set für Paare', cjName: 'Leather Handcuffs Ankle Cuffs Bed Restraints Set For Couples' }, true],
  [{ titel: 'Fussschlaufen für den Kabelzug', cjName: 'Ankle Cuff Straps For Cable Machine Gym' }, false],
  [{ titel: 'Polizei-Handschellen für Kinder', cjName: 'Kids Police Handcuffs Toy With Keys' }, false],
  [{ titel: 'Acryl-Organizer mit Licht', cjName: 'Acrylic Lit Organizer' }, false],
  [{ titel: 'Leuchtkugel', cjName: 'Magic Lit Orb' }, false],
  [{ titel: 'Flaschensauger-Reiniger', cjName: 'Baby Bottle Nipple Sucker Cleaner' }, false],
  [{ titel: 'Intim-Pflegeserum für Frauen', typ: 'Hautpflege', tags: ['intimpflege', 'nicht-bewerben'] }, true],   // Einzelurteil (Prüfer R2, blockierend)
  [{ titel: 'Intim-Pflegeserum für Frauen', typ: 'Hautpflege', tags: ['cj-real'] }, false],                          // fremdes Produkt, gleicher Titel, normale Tags
  [{ titel: 'Betonvibrator mit Rüttelflasche 1500 W', typ: 'Werkzeug & Heimwerken' }, false],
]) if (Boolean(erotikTor(a)) !== soll) f(`R2 erotikTor(${JSON.stringify(a).slice(0, 90)}) ≠ ${soll}`);
if (!istErotik('x', '', [], undefined, 'gid://shopify/Product/15448824807809')) f('R2 Einzelurteil 15448824807809 trifft nicht über die gid');

// 5. Verhalten der Importer + Durchsetzer + Wache (Nachbesserung Runde 1)
function unter(name, cmd, args, zeilen) {
  const r = spawnSync(cmd, args, { encoding: 'utf8', maxBuffer: 1 << 26, timeout: 240000 });
  const z = ((r.stdout || '') + (r.stderr || '')).trim().split('\n');
  console.log(name + ': ' + (z.filter((x) => zeilen.test(x)).join(' · ') || z.slice(-1)[0]));
  if (r.status !== 0) f(`${name} rot: ` + z.filter((x) => /FEHLER|NICHT ERKANNT|ANKER|Error/.test(x)).slice(0, 3).concat(z.slice(-1)).join(' | ').slice(0, 400));
}
unter('Importer-Verhalten', process.execPath, [path.join(HIER, 'erotik_importer_verhalten_test.mjs')], /^(Verhalten|FERTIG)/);
unter('Durchsetzer-Selbsttest', 'python3', [path.join(HIER, 'erotik_durchsetzen.py'), '--selbsttest'], /^SELBSTTEST/);
unter('Durchsetzer-Mutation', 'python3', [path.join(HIER, 'erotik_durchsetzen.py'), '--mutation'], /^MUTATION/);
unter('Wache-Mutation', 'python3', [path.join(HIER, 'erotik_regel.py'), '--wache-mutation'], /^WACHE-MUTATION/);
console.log(fehler ? `FERTIG: ${fehler} Fehler` : 'FERTIG: OK');
process.exit(fehler ? 1 : 0);
