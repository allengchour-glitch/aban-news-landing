// cj_specs_reihenfolge_mutation.mjs — Mutationsprobe für cj_specs_reihenfolge_test.mjs (07.12.2026, Skill messgeraet-zuerst).
// Je Schutzbedingung baut dieses Skript eine KOPIE der Quelle (lib/specs_reihenfolge.mjs bzw. cj_specs_backfill.mjs) in einem frischen Wegwerf-Ordner,
// in der genau diese Bedingung ausgebaut ist, und verlangt, dass der Test dann ROT wird. Bleibt er grün, schützt kein Fall diese Bedingung.
// Schreibt NUR in den Wegwerf-Ordner (mkdtemp), nie in echte Dateien.
//   node automation/cj_specs_reihenfolge_mutation.mjs   → «MUTATIONSPROBE: n von n erkannt» (Exit 0) oder die Überlebenden (Exit 1)
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const LIB = fs.readFileSync(path.join(HIER, 'lib', 'specs_reihenfolge.mjs'), 'utf8');
const BF = fs.readFileSync(path.join(HIER, 'cj_specs_backfill.mjs'), 'utf8');
const MUT = [
  // [Name, Ziel ('lib'|'backfill'), alt, neu]
  ['Vorrang-Liste kommt NACH der Prio-Liste', 'lib', '[...handlesAusText(vornText), ...handlesAusText(prioText)]', '[...handlesAusText(prioText), ...handlesAusText(vornText)]'],
  ['Reihenfolge innerhalb der Vorrang-Liste umgedreht', 'lib', '[...handlesAusText(vornText), ...handlesAusText(prioText)]', '[...handlesAusText(vornText).reverse(), ...handlesAusText(prioText)]'],
  ['Quittierte Handles kommen wieder vor', 'lib', 'if (done.has(h) || gesehen.has(h)) continue;', 'if (gesehen.has(h)) continue;'],
  ['Dubletten bleiben', 'lib', 'if (done.has(h) || gesehen.has(h)) continue;', 'if (done.has(h)) continue;'],
  ['«#»-Zeilen werden zu Handles', 'lib', ".filter(h => h && !h.startsWith('#'))", '.filter(h => h)'],
  ['Zweite Spalte (Vermerk) wird mitgenommen', 'lib', "l.trim().split('\\t')[0]", 'l.trim()'],
  ['Zeilenenden werden nicht getrimmt (CRLF)', 'lib', "l.trim().split('\\t')[0]", "l.split('\\t')[0]"],
  ['HANDLES=… wird ignoriert', 'lib', "if (explizit.length) return [...explizit];", ''],
  ['HANDLES=… wird am Ledger gefiltert', 'lib', "if (explizit.length) return [...explizit];", "if (explizit.length) return explizit.filter(h => !done.has(h));"],
  ['vornOffen zählt Dubletten mit', 'lib', 'return new Set(handlesAusText(vornText).filter(h => !done.has(h))).size;', 'return handlesAusText(vornText).filter(h => !done.has(h)).length;'],
  ['vornOffen zählt Quittiertes mit', 'lib', 'return new Set(handlesAusText(vornText).filter(h => !done.has(h))).size;', 'return new Set(handlesAusText(vornText)).size;'],
  ['Nachtrag: Schalter VORN=0 fehlt', 'backfill', "const VORN_AN = process.env.VORN !== '0';", 'const VORN_AN = true;'],
  ['Nachtrag: Vorrang-Liste wird nie gelesen', 'backfill', "VORN_AN && fs.existsSync(VORN) ? fs.readFileSync(VORN, 'utf8') : ''", "''"],
  ['Nachtrag: Vorrang-Liste wird nicht an reihenfolge() übergeben', 'backfill', "reihenfolge({ vornText, prioText: fs.readFileSync(PRIO, 'utf8'), done })", "reihenfolge({ vornText: '', prioText: fs.readFileSync(PRIO, 'utf8'), done })"],
  ['Nachtrag: HANDLES=… hat keinen Vorrang mehr', 'backfill', '(HANDLES.length ? HANDLES : offen).filter(', 'offen.filter('],
  ['Nachtrag: alte Inline-Auswertung wieder da', 'backfill', "const offen = reihenfolge({ vornText, prioText: fs.readFileSync(PRIO, 'utf8'), done });", "const offen = fs.readFileSync(PRIO, 'utf8').split('\\n').map(l => l.trim().split('\\t')[0]).filter(h => h && !h.startsWith('#') && !done.has(h));"],
  ['Nachtrag: falscher Dateiname der Vorrang-Liste', 'backfill', "const VORN = 'dropship/_cj_specs_vorn.txt';", "const VORN = 'dropship/_cj_specs_vorne.txt';"],
];

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'cj_specs_reihe_mut_'));
let erkannt = 0; const ueberlebt = [];
for (const [name, ziel, alt, neu] of MUT) {
  const quelle = ziel === 'lib' ? LIB : BF;
  const n = quelle.split(alt).length - 1;
  if (n !== 1) { ueberlebt.push(`${name}: Muster steht ${n}× in der Quelle (muss genau 1× stehen — Quelle und Probe laufen auseinander)`); continue; }
  const kopie = path.join(tmp, ziel === 'lib' ? 'specs_reihenfolge_mut.mjs' : 'cj_specs_backfill_mut.mjs');
  fs.writeFileSync(kopie, quelle.replace(alt, () => neu));
  const env = { ...process.env }; delete env.REIHE; delete env.BACKFILL;
  env[ziel === 'lib' ? 'REIHE' : 'BACKFILL'] = kopie;
  const r = spawnSync(process.execPath, [path.join(HIER, 'cj_specs_reihenfolge_test.mjs')], { env, encoding: 'utf8' });
  if (r.status !== 0) { erkannt++; console.log('  ✓ erkannt:', name); }
  else { ueberlebt.push(name + ' (Test blieb grün)'); console.log('  ✗ ÜBERLEBT:', name); }
}
fs.rmSync(tmp, { recursive: true, force: true });
// Gegenprobe der Probe: die unveränderte Quelle muss GRÜN sein, sonst wäre «alles erkannt» wertlos (der Test wäre dann immer rot).
const g = spawnSync(process.execPath, [path.join(HIER, 'cj_specs_reihenfolge_test.mjs')], { env: { ...process.env, REIHE: '', BACKFILL: '' }, encoding: 'utf8' });
const gruen = g.status === 0;
console.log(`\nMUTATIONSPROBE: ${erkannt} von ${MUT.length} erkannt · unveränderte Quelle ${gruen ? 'grün' : 'ROT (Probe wertlos)'}`);
if (ueberlebt.length) console.log('ÜBERLEBT:\n  ' + ueberlebt.join('\n  '));
process.exit(ueberlebt.length || !gruen ? 1 : 0);
