// Frisch gebaute Offline-App mit einem gespeicherten Testplan öffnen.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const html = readFileSync(0, 'utf8');
const plan = {
  einnahmen: [{ betrag: 3000, takt: 'monat' }],
  ausgaben: [
    { betrag: 3500, takt: 'monat', gruppe: 'bedarf' },
    { betrag: 500, takt: 'monat', gruppe: 'sparen' }
  ],
  reserve: 0
};
const felder = { ein: {}, aus: {}, reserve: {}, ergebnis: {}, csv: {} };
const ereignis = {};
const app = vm.createContext({
  document: {
    getElementById: id => felder[id],
    addEventListener: (typ, fn) => { ereignis[typ] = fn; }
  },
  localStorage: { getItem: () => JSON.stringify(plan), setItem() {} }
});
app.window = app;
for (const [, code] of html.matchAll(/<script>([\s\S]*?)<\/script>/g)) vm.runInContext(code, app);

function reserve() {
  return felder.ergebnis.innerHTML.split('7 · Notreserve</h2>')[1].split('</p>')[0];
}
assert.match(reserve(), /nichts für den Aufbau/);
assert.doesNotMatch(reserve(), /\d+ Monat/);
for (const [betrag, sparrate, monate] of [[2900, 100, 87], [2400, 600, 12]]) {
  ereignis.input({ target: { value: betrag, getAttribute: k =>
    ({ 'data-l': 'aus', 'data-i': '0', 'data-k': 'betrag' })[k] } });
  assert.ok(reserve().includes('CHF ' + sparrate + ' pro Monat'));
  assert.ok(reserve().includes(monate + ' Monate'));
}
