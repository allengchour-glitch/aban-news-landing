// Die öffentliche Vorschau und die Lieferkopie mit denselben Testposten prüfen.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const app = readFileSync(0, 'utf8');
const vorschau = readFileSync(process.argv[2], 'utf8');
// Beim ersten Klick löst das vorherige Eingabefeld noch ein change aus.
assert.match(app, /<button id="csv">[\s\S]*?<script>/);
class TestDatum extends Date {
  constructor(...werte) { super(...(werte.length ? werte : [2026, 11, 31, 23, 59])); }
}
function starten(html, plan) {
  const felder = {};
  let csv;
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
    document: { getElementById: feld, querySelectorAll: () => [], addEventListener: anmelden,
      createElement: () => ({ click() {} }) },
    Date: TestDatum, Blob, URL: { createObjectURL(blob) { csv = blob; } },
    localStorage: { getItem: () => JSON.stringify(plan), setItem() {} }
  });
  kontext.window = kontext;
  for (const [, code] of html.matchAll(/<script(?: id="engine")?>([\s\S]*?)<\/script>/g)) {
    if (code.includes('HochzeitEngine')) vm.runInContext(code, kontext);
  }
  const ergebnis = () => feld(html === app ? 'ergebnis' : 'out').innerHTML.replace(/<[^>]*>/g, '');
  return { feld, ergebnis, eingabe, exportieren: () => { feld('csv').onclick(); return csv.text(); } };
}

const datum = '2027-12-15';
assert.equal(starten(app).feld('datum').value, '2027-11-15');
for (const html of [vorschau, app]) {
  const { feld, ergebnis, eingabe } = starten(html, { gaeste: 20, budget: 900, datum, posten: [
    { name: 'Saal', betrag: 1000 }, { name: 'Menü', betrag: 49.95, proGast: true }
  ] });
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

const gratis = starten(vorschau);
assert.equal(gratis.feld('datum').value, datum);
for (const [id, wert] of Object.entries({ gaeste: 0, fix: 16.01, gespart: 4.01, datum })) {
  gratis.feld(id).value = wert;
}
gratis.eingabe({ target: gratis.feld('gespart') });
assert.match(gratis.ergebnis(), /12 Monate.* 1 pro Monat/);

const bezahlt = starten(app, { datum, gespart: 500, budget: 500, sparen: 0, posten:
  [230.02, 100.18, 169.80].map(betrag => ({ betrag, anzahlung: 1, anzahlungMonate: 13 })) });
assert.doesNotMatch(bezahlt.ergebnis(), /das Ersparte übersteigen/);
assert.match(bezahlt.ergebnis(), /0 pro Monat reicht es/);
bezahlt.feld('gespart').value = 499.99;
bezahlt.eingabe({ target: bezahlt.feld('gespart') });
assert.match(bezahlt.ergebnis(), /das Ersparte übersteigen.*Euch fehlen 0\.01/);

const halb = starten(app, { datum, gespart: 500.01, budget: 1000.01, sparen: 41.67, posten:
  [{ name: 'Saal', betrag: 1000.01, anzahlung: 0.5, anzahlungMonate: 13 }] });
const tabelle = halb.feld('ergebnis').innerHTML;
assert.match(tabelle, /Anzahlung<\/td><td>500\.01<\/td><td>500\.01</);
assert.match(tabelle, /Rest<\/td><td>500<\/td><td>1['’]000\.01</);
assert.match(halb.ergebnis(), /41\.67 pro Monat/);
assert.doesNotMatch(tabelle, /id="csv"/);
const csv = await halb.exportieren();
assert.match(csv, /"Saal";"Anzahlung";"500\.01"/);
assert.match(csv, /"Saal";"Rest";"500\.00"/);

const anteil = starten(app, { datum, gespart: 20.04, budget: 20.04, sparen: 0, posten:
  [{ name: 'Probe', betrag: 20.04, anzahlung: 0.125, anzahlungMonate: 13 }] });
assert.match(anteil.feld('posten').innerHTML, /data-k="anzahlung"[^>]*value="12[.]5"/);
const anteilCsv = await anteil.exportieren();
assert.match(anteilCsv, /"20[.]04";"12[.]5";"13"/);
assert.match(anteilCsv, /"Anzahlung";"2[.]51"/);
assert.match(anteilCsv, /"Rest";"17[.]53"/);
