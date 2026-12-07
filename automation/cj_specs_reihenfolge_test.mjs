// cj_specs_reihenfolge_test.mjs — Testfälle für lib/specs_reihenfolge.mjs und die Verdrahtung in cj_specs_backfill.mjs (07.12.2026).
// Anlass: Auftrag uhren_datenblatt_tempo_entscheid. Rein und offline: kein Netz, kein Schreiben (die echte Prio-Liste und das Ledger werden NUR gelesen).
// Jede Schutzbedingung hat einen Fall, in dem NUR sie entscheidet; `node automation/cj_specs_reihenfolge_mutation.mjs` baut je Bedingung eine Kopie ohne sie
// und verlangt, dass dieser Test dann ROT wird.
//   node automation/cj_specs_reihenfolge_test.mjs
//   REIHE=/pfad/kopie.mjs BACKFILL=/pfad/kopie.mjs node automation/cj_specs_reihenfolge_test.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HIER = path.dirname(fileURLToPath(import.meta.url));
const M = await import('file://' + (process.env.REIHE || path.join(HIER, 'lib', 'specs_reihenfolge.mjs')));
const { reihenfolge, vornOffen, handlesAusText } = M;
const BACKFILL = process.env.BACKFILL || path.join(HIER, 'cj_specs_backfill.mjs');
let fehler = 0; const ok = (c, m) => { if (!c) { fehler++; console.log('  ✗', m); } else console.log('  ✓', m); };
const J = x => JSON.stringify(x);

console.log('Reihenfolge (rein):');
ok(J(reihenfolge({ vornText: 'u1\nu2\n', prioText: 'p1\np2\n' })) === J(['u1', 'u2', 'p1', 'p2']), 'Vorrang-Liste vor der Prio-Liste, jeweils in Dateireihenfolge');
ok(J(reihenfolge({ vornText: 'u1\nu2\n', prioText: 'p1\np2\n', done: new Set(['u1', 'p1']) })) === J(['u2', 'p2']), 'Quittierte Handles kommen aus BEIDEN Listen nie vor');
ok(J(reihenfolge({ vornText: 'u1\n', prioText: 'p1\nu1\np2\n' })) === J(['u1', 'p1', 'p2']), 'ein Handle in beiden Listen: nur einmal, an der frühesten Stelle (vorn)');
ok(J(reihenfolge({ prioText: 'p1\np2\np1\n' })) === J(['p1', 'p2']), 'Dublette innerhalb einer Liste: nur einmal');
ok(J(reihenfolge({ vornText: '# Kopf\nu1\tuhr-1-bestellt\n\n   \n#x\tu9\n\t\n', prioText: '# Kopf\n' })) === J(['u1']), 'Köder: «#»-Zeilen, Leerzeilen und reine Tab-Zeilen werden NIE zum Handle');
ok(J(reihenfolge({ vornText: 'u1\tuhr-1-bestellt\nu2\tuhr-2\n' })) === J(['u1', 'u2']), 'nur die erste Spalte zählt (der Vermerk «uhr-1-bestellt» ist kein Handle)');
ok(J(reihenfolge({ explizit: ['x', 'y'], vornText: 'u1\n', prioText: 'p1\n', done: new Set(['x']) })) === J(['x', 'y']), 'HANDLES=… bleibt wörtlich, am Ledger und an beiden Listen vorbei (wie vor der Änderung)');
ok(J(reihenfolge({ vornText: 'u1\r\nu2\r\n', prioText: 'p1\r\n' })) === J(['u1', 'u2', 'p1']), 'Windows-Zeilenenden (CRLF) ergeben saubere Handles ohne «\\r»');
ok(J(reihenfolge({ vornText: '', prioText: 'p1\np2\n' })) === J(['p1', 'p2']) && J(reihenfolge({ prioText: 'p1\np2\n' })) === J(['p1', 'p2']), 'ohne Vorrang-Liste (leer oder fehlend) ist es die Prio-Liste');
ok(vornOffen('u1\nu1\nu2\n#k\n', new Set(['u2'])) === 1, 'vornOffen zählt verschiedene, nicht quittierte Handles (Dublette und Quittiertes fallen weg)');
ok(vornOffen('', new Set()) === 0, 'vornOffen: leer = 0');
ok(J(handlesAusText('a\tb\n#c\n d \n')) === J(['a', 'd']), 'handlesAusText trimmt und lässt Kommentare weg');

console.log('Echte Prio-Liste (nur lesen):');
const prioPfad = path.join(HIER, '..', 'dropship', '_cj_specs_prio.txt'), ledgerPfad = path.join(HIER, '..', 'dropship', '_cj_specs_done.txt');
if (fs.existsSync(prioPfad)) {
  const prioText = fs.readFileSync(prioPfad, 'utf8');
  const done = new Set(fs.existsSync(ledgerPfad) ? fs.readFileSync(ledgerPfad, 'utf8').split('\n').map(l => l.split('\t')[0]).filter(Boolean) : []);
  // die alte Auswertung aus cj_specs_backfill.mjs vor dem 07.12.2026, wörtlich
  const alt = prioText.split('\n').map(l => l.trim().split('\t')[0]).filter(h => h && !h.startsWith('#') && !done.has(h));
  const altEinmalig = [...new Set(alt)];
  const neu = reihenfolge({ prioText, done });
  ok(J(neu) === J(altEinmalig), `ohne Vorrang-Liste bitgleich zur alten Auswertung (alt ${alt.length} Zeilen, ${alt.length - altEinmalig.length} Dubletten; neu ${neu.length})`);
  ok(neu.length > 0 && neu.every(h => !done.has(h) && !h.startsWith('#') && !/\s/.test(h)), 'kein Handle der echten Liste ist quittiert, kommentiert oder trägt Leerraum');
}

console.log('Verdrahtung in cj_specs_backfill.mjs (Quelltext):');
const Q = fs.readFileSync(BACKFILL, 'utf8');
ok(/import \{ reihenfolge, vornOffen \} from '\.\/lib\/specs_reihenfolge\.mjs';/.test(Q), 'der Nachtrag importiert reihenfolge() aus lib/specs_reihenfolge.mjs');
ok(/const VORN = 'dropship\/_cj_specs_vorn\.txt';/.test(Q), 'die Vorrang-Liste heisst dropship/_cj_specs_vorn.txt');
ok(/const VORN_AN = process\.env\.VORN !== '0';/.test(Q), 'Schalter VORN=0 schaltet die Vorrang-Liste ab (Rückweg ohne Dateilöschung)');
ok(/VORN_AN && fs\.existsSync\(VORN\) \? fs\.readFileSync\(VORN, 'utf8'\)/.test(Q), 'die Vorrang-Liste wird nur gelesen, wenn der Schalter an ist und die Datei existiert');
ok(/reihenfolge\(\{ vornText, prioText: fs\.readFileSync\(PRIO, 'utf8'\), done \}\)/.test(Q), 'offen = reihenfolge(Vorrang, Prio, Ledger)');
ok(/\(HANDLES\.length \? HANDLES : offen\)\.filter\(/.test(Q), 'HANDLES=… hat weiter Vorrang vor allem (und der Werbetest-Filter läuft danach)');
ok(!/\.map\(l => l\.trim\(\)\.split\('\\t'\)\[0\]\)\.filter\(h => h && !h\.startsWith\('#'\) && !done\.has\(h\)\)/.test(Q), 'die alte Inline-Auswertung ist weg (nur noch EINE Quelle für die Reihenfolge)');

console.log(fehler ? `\n${fehler} FEHLER` : '\nalle Faelle bestanden'); process.exit(fehler ? 1 : 0);
