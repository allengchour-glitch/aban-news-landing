// Die frisch gebaute Offline-App mit Testwerten und ohne Dateidownload prüfen.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const html = readFileSync(0, 'utf8');
const elemente = Object.fromEntries([...html.matchAll(/ id="([\w-]+)"/g)]
  .map(([, id]) => [id, { querySelectorAll: () => [] }]));
const ereignisse = {};
let speicher, datei;
const app = vm.createContext({
  document: {
    getElementById: id => elemente[id],
    addEventListener: (typ, fn) => { ereignisse[typ] = fn; },
    createElement: () => ({ click() { datei = this.href; } }),
  },
  localStorage: { getItem: () => null, setItem: (_, wert) => { speicher = JSON.parse(wert); } },
  Blob, URL: { createObjectURL: blob => blob, revokeObjectURL() {} }, setTimeout: fn => fn(),
});
app.window = app;
for (const [, code] of html.matchAll(/<script>([\s\S]*?)<\/script>/g)) vm.runInContext(code, app);

const { liste, plan, csv, leeren, beispiel, neu } = elemente;
function eingabe(feld, value) {
  ereignisse.input({ target: { value, getAttribute: k => ({ 'data-i': '0', 'data-k': feld })[k] } });
}
async function exportieren() {
  datei = null;
  csv.onclick();
  if (!datei) return null;
  assert.equal(datei.type, 'text/csv;charset=utf-8');
  return datei.text();
}
async function leer() {
  assert.equal(plan.innerHTML, '');
  assert.equal(csv.disabled, true);
  assert.equal(await exportieren(), null);
}

const original = liste.innerHTML;
eingabe('name', 'TEST-ALT');
assert.match(await exportieren(), /TEST-ALT/);
leeren.onclick();
await leer();
assert.equal(speicher.schulden.length, 0);
beispiel.onclick();
assert.equal(liste.innerHTML, original);
assert.doesNotMatch(await exportieren(), /TEST-ALT/);
leeren.onclick();
neu.onclick();
eingabe('name', 'TEST-POSTEN');
for (const betrag of ['0', '']) {
  eingabe('betrag', betrag);
  await leer();
  eingabe('betrag', '600');
  assert.equal(csv.disabled, false);
  assert.match(await exportieren(), /TEST-POSTEN/);
}
ereignisse.click({ target: { getAttribute: k => k === 'data-weg' ? '0' : null } });
await leer();
neu.onclick();
eingabe('name', 'TEST-NEU');
const aktuell = await exportieren();
assert.match(aktuell, /TEST-NEU/);
assert.doesNotMatch(aktuell, /TEST-POSTEN|TEST-ALT/);
