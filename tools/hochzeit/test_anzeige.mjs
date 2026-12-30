// Die öffentliche Vorschau und die Lieferkopie mit denselben Testposten prüfen.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const app = readFileSync(0, 'utf8');
const vorschau = readFileSync(process.argv[2], 'utf8');
for (const html of [vorschau, app]) {
  const felder = {};
  const plan = { gaeste: 20, budget: 900, posten: [
    { name: 'Saal', betrag: 1000 }, { name: 'Menü', betrag: 49.95, proGast: true }
  ] };
  let eingabe;
  function anmelden(typ, fn) {
    if (typ === 'input') eingabe = fn;
  }
  function feld(id) {
    return felder[id] ??= { id, getAttribute: () => null, addEventListener: anmelden };
  }
  for (const [id, wert] of Object.entries({ gaeste: 20, budget: 900, fix: 1000, progast: 49.95 })) {
    feld(id).value = wert;
  }
  const kontext = vm.createContext({
    document: { getElementById: feld, querySelectorAll: () => [], addEventListener: anmelden },
    localStorage: { getItem: () => JSON.stringify(plan), setItem() {} }
  });
  kontext.window = kontext;
  for (const [, code] of html.matchAll(/<script(?: id="engine")?>([\s\S]*?)<\/script>/g)) {
    if (code.includes('HochzeitEngine')) vm.runInContext(code, kontext);
  }
  const ergebnis = () => feld(html === app ? 'ergebnis' : 'out').innerHTML.replace(/<[^>]*>/g, '');
  assert.match(ergebnis(), /Pauschalen allein übersteigen euer Budget um 100\./);
  assert.doesNotMatch(ergebnis(), /Gäste weniger|höchstens 0 Gäste/);
  feld('budget').value = 1949.05;
  eingabe({ target: feld('budget') });
  assert.match(ergebnis(), /Ein Gast weniger reicht/);
  assert.doesNotMatch(ergebnis(), /Pauschalen allein/);
  feld('gaeste').value = 19;
  eingabe({ target: feld('gaeste') });
  assert.doesNotMatch(ergebnis(), /Gast weniger|Gäste weniger|Über dem Budget/);
}
