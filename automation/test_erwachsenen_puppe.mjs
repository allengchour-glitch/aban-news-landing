#!/usr/bin/env node
// Selbsttest «Erwachsenen-Puppe ist kein Kinderspielzeug» (06.12.2026, Landeseiten-QA E9). Ohne Netz, schreibt nichts.
//   node automation/test_erwachsenen_puppe.mjs
// Prüft die gemeinsame Regeldatei erwachsenen_puppe.regex UND dass forturaType() in BEIDEN Importern sie vor der Spielzeug-Regel anwendet
// (die Funktion wird aus dem Quelltext gelesen und in einer Hülle ausgeführt — die Importer selbst starten nicht). Exit 1 bei einem Fehler.
import fs from 'node:fs';
const HIER = new URL('.', import.meta.url).pathname;
const SRC = fs.readFileSync(HIER + 'erwachsenen_puppe.regex', 'utf8').trim();
const RE = new RegExp(SRC, 'i');
let n = 0; const fehler = [];
const gleich = (name, ist, soll) => { n++; if (JSON.stringify(ist) !== JSON.stringify(soll)) fehler.push(`${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); };

const ERW = ['Aufblasbare Frauenpuppe', 'Aufblasbare Männerpuppe', 'Aufblasbare Maennerpuppe', 'Sexpuppe XXL', 'Liebespuppe 165 cm', 'Erwachsenen-Puppe', 'Love Doll'];
const KIND = ['Puppenhaus Sofa für Kinder', 'Stoffpuppe 30 cm', 'Gruselpuppe 50 cm weiss', 'Weiche Puppe für Kinder', 'Baby Puppe mit Schlafsack', 'Plüsch Kuscheltier Hase', 'Aufblasbarer Schwimmring XL'];
gleich('Regel: Erwachsenen-Köder treffen', ERW.filter(t => !RE.test(t)), []);
gleich('Regel: Kinder-Köder treffen NICHT', KIND.filter(t => RE.test(t)), []);

function holeFunktion(datei) {
  const s = fs.readFileSync(HIER + datei, 'utf8');
  const start = s.indexOf('function forturaType(t){');
  if (start < 0) throw new Error(datei + ': function forturaType nicht gefunden');
  let tiefe = 0, ende = -1;
  for (let i = s.indexOf('{', start); i < s.length; i++) {
    if (s[i] === '{') tiefe++;
    else if (s[i] === '}') { tiefe--; if (tiefe === 0) { ende = i + 1; break; } }
  }
  if (ende < 0) throw new Error(datei + ': Funktionsende nicht gefunden');
  // Die Quelle muss die Regel selbst benutzen (Mutationsschutz: eine Funktion ohne ERWACHSENEN_PUPPE darf nicht durchgehen)
  const text = s.slice(start, ende);
  gleich(datei + ': Funktion benutzt ERWACHSENEN_PUPPE', /ERWACHSENEN_PUPPE\.test\(tl\)/.test(text), true);
  gleich(datei + ': Regeldatei wird gelesen', /erwachsenen_puppe\.regex/.test(s), true);
  return new Function('ERWACHSENEN_PUPPE', text + '\nreturn forturaType;')(RE);
}
for (const datei of ['fortura_import.mjs', 'fortura_import_grouped.mjs']) {
  const ft = holeFunktion(datei);
  for (const t of ERW) gleich(`${datei}: «${t}» ist kein Spielzeug`, ft(t) === 'Spielzeug & Spiele', false);
  gleich(`${datei}: Erwachsenen-Puppe → Kostüm-Rückfall`, ft('Aufblasbare Frauenpuppe'), 'Kostüme & Verkleidung');
  // Gegenprobe: normale Spielwaren bleiben Spielzeug (kein Kollateralschaden)
  for (const t of ['Stoffpuppe 30 cm', 'Gruselpuppe 50 cm weiss', 'Weiche Puppe für Kinder', 'Plüsch Kuscheltier Hase', 'Kinder Puzzle 100 Teile'])
    gleich(`${datei}: «${t}» bleibt Spielzeug`, ft(t), 'Spielzeug & Spiele');
}
console.log('SELBSTTEST ' + (fehler.length ? 'FEHLER:\n  ' + fehler.join('\n  ') : `OK (${n} Prüfungen)`));
process.exit(fehler.length ? 1 : 0);
