// Test + Mutationsprobe für lib/akku_einzeln.mjs (07.12.2026). Läuft IM Prozess (dynamischer Import von Kopien in einem Wegwerf-Ordner) —
// startet keinen Kindprozess, kann sich also nicht selbst aufrufen. Aufruf: node automation/lib/akku_einzeln_test.mjs
// 1. Der unveränderte Quelltext, an einen ANDEREN Pfad kopiert, muss alle Fälle bestehen (Gegenprobe gegen feste Pfade).
// 2. Jede Schutzbedingung wird einzeln ausgebaut; mindestens ein Fall der Tabelle FAELLE muss dann kippen.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const QUELLE = path.join(HIER, 'akku_einzeln.mjs');
const src = fs.readFileSync(QUELLE, 'utf8');
const orig = await import(pathToFileURL(QUELLE).href);
const FAELLE = orig.FAELLE;

const MUTANTEN = [
  ['Kategorie «Batteries» erkennen', 'batteries\\s*$/i;', 'batterie\\s*$/i;'],
  ['Knopfzellen-Ausnahme', '\\b(?:cr|br|dl|lir)\\s?\\d{4}\\b', '\\b(?:zz)\\s?\\d{4}\\b'],
  ['Charger-Kit ist kein reines Ladegerät', 'chargers?(?!\\s+(?:kit|set|combo|bundle)\\b)', 'chargers?'],
  ['Nicht-Lithium-Ausnahme (Alkaline)', 'alkaline|zinc|carbon', 'alkalinX|zincX|carbonX'],
  ['KIT: Zelle vor Charger', 'const KIT = [\n  new RegExp(String.raw`\\b${ZELLCODE}\\b[^]*\\bcharger\\b`, \'i\'),', 'const KIT = [\n  new RegExp(String.raw`\\b${ZELLCODE}\\b[^]*\\bchargerX\\b`, \'i\'),'],
  ['KIT: Charger mit Zellen', '\\bcharger\\b[^,.;]{0,25}\\bwith\\b', '\\bchargerX\\b[^,.;]{0,25}\\bwith\\b'],
  ['Ausnahme «built-in»', '(with|w\\/|includ\\w*|built-?in|powered|operated)', '(with|w\\/|includ\\w*|powered|operated)'],
  ['Name: «Drone Battery» ohne Anker', '/\\b(?:drone|fpv|uav|', '/\\b(?:drX|fpv|uav|'],
  ['Name: «Lithium Battery For …»', 'pack\\b|cells?\\b|set\\b|for\\b|compatible\\b', 'pack\\b|cells?\\b|set\\b|forX\\b|compatible\\b'],
  ['Name-Wege nur bei Elektronik-Kategorie', '(!cat || KAT_ELEKTRO.test(cat))', 'true'],
  ['Zubehör «Tester»', 'testers?|checkers?', 'testerZ|checkers?'],
  ['Zubehör «Halter»', 'holders?|boxe?s?', 'holderZ|boxe?s?'],
  ['Zubehör-Prüfung in der Kategorie', "if (KAT_ZUBEHOER.test(nm)) return null;", ''],
  ['Kategorie-Sperre selbst', "return 'kategorie';", "return null;"],
  ['Weiche: Kategorie vor Name', 'if (KAT_BATT.test(cat)) {', 'if (false) {'],
  ['Altregel LEGACY wirkt', 'if (LEGACY.test(nm) && !MIT.test(nm)) return \'name\';', ''],
];

function pruefe(mod) {
  const bad = [];
  for (const [nm, cat, soll] of FAELLE) if (mod.akkuEinzeln(nm, cat) !== soll) bad.push(nm.slice(0, 50));
  return bad;
}

const td = fs.mkdtempSync(path.join(os.tmpdir(), 'akku_mut_'));
let fehler = 0;
try {
  // 1. unveränderte Kopie an anderem Pfad
  const p0 = path.join(td, 'kontrolle', 'akku_einzeln.mjs');
  fs.mkdirSync(path.dirname(p0), { recursive: true });
  fs.writeFileSync(p0, src);
  const m0 = await import(pathToFileURL(p0).href + '?k=0');
  const b0 = pruefe(m0);
  if (b0.length) { fehler++; console.log('✗ Kopie an anderem Pfad besteht die Fälle nicht:', b0.join(' | ')); } else console.log(`✓ Kopie an anderem Pfad: ${FAELLE.length} Fälle`);
  // 2. Mutanten
  let erkannt = 0;
  for (const [i, [name, alt, neu]] of MUTANTEN.entries()) {
    const n = src.split(alt).length - 1;
    if (n !== 1) { fehler++; console.log(`✗ Mutant «${name}»: Muster kommt ${n}× vor (muss genau 1× im Quelltext stehen)`); continue; }
    const p = path.join(td, 'm' + i, 'akku_einzeln.mjs');
    fs.mkdirSync(path.dirname(p), { recursive: true });
    fs.writeFileSync(p, src.replace(alt, neu));
    let kipptt = false;
    try { const m = await import(pathToFileURL(p).href + '?m=' + i); kipptt = pruefe(m).length > 0; } catch { kipptt = true; }
    if (kipptt) erkannt++; else { fehler++; console.log(`✗ Mutant «${name}» blieb unentdeckt (alle Fälle grün)`); }
  }
  console.log(`${erkannt}/${MUTANTEN.length} Mutanten erkannt`);
} finally {
  fs.rmSync(td, { recursive: true, force: true });
}
console.log(fehler ? `${fehler} FEHLER` : 'OK');
process.exit(fehler ? 1 : 0);
