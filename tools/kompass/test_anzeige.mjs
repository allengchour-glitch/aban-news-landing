// Gleicher Testhaushalt in der Vorschau und in der frisch gebauten Offline-App.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

process.env.TZ = 'Europe/Zurich';
class TestDatum extends Date {
  constructor(...args) {
    super(...(args.length ? args : ['2027-01-01T00:30:00+01:00']));
  }
}

function laden(html, plan, werte = {}) {
  const felder = {};
  const app = vm.createContext({
    Date: TestDatum,
    document: {
      getElementById(id) {
        return felder[id] ??= { value: werte[id], addEventListener(typ, fn) { this[typ] = fn; } };
      },
      addEventListener() {}
    },
    localStorage: { getItem: () => JSON.stringify(plan) }
  });
  app.window = app;
  for (const [, code] of html.matchAll(/<script(?: id="engine")?>([\s\S]*?)<\/script>/g)) {
    vm.runInContext(code, app);
  }
  return felder;
}

const html = readFileSync(0, 'utf8');
function ergebnis(schulden, bedarf = 3000) {
  const plan = {
    ein: [{ betrag: 4000, takt: 'monat' }],
    aus: [{ betrag: bedarf, takt: 'monat', gruppe: 'bedarf' }],
    miete: {}, schulden, start: '2027-01', reserve: 0
  };
  return laden(html, plan)['p-out'].innerHTML;
}
const mix = ergebnis([{ name: 'Kurz', betrag: 200, zins: 12, rate: 150 },
  { name: 'Lang', betrag: 5000, zins: 4, rate: 250 }]);
assert.match(mix, /Juni 2027 bis September 2027.*Schulden tilgen.*Lang/);
assert.doesNotMatch(mix, /Kurz/);
const kurz = ergebnis([{ name: 'Rechnung', betrag: 900, zins: 0, rate: 900 }]);
assert.match(kurz, /Ab Februar 2027.*CHF 1[’']?000/);
assert.match(kurz, /Alles im Lot.*Oktober 2027/);
const sprung = ergebnis([{ name: 'Rechnung', betrag: 3000, zins: 0, rate: 3000 }], 1000);
assert.match(sprung, /Alles im Lot.*Februar 2027/);
assert.match(sprung, /class="ach"><span>Januar 2027<\/span><span>Februar 2027<\/span>/);

const seite = readFileSync(new URL('../../finanz-kompass-schweiz.html', import.meta.url), 'utf8');
const v = laden(seite, null, { lohn: 4000, fix: 3900, sparen: 0, schuld: 900, zins: 0, rate: 900 });
assert.match(v.out.innerHTML, /Schuldenfrei.*Januar 2027.*Alles im Lot.*Oktober 2027/);
v.schuld.value = 0;
v.fix.value = 3000;
v.schuld.input();
assert.equal(v.rate.value, 900);
assert.match(v.out.innerHTML, /CHF 1[’']?000.*September 2027.*CHF 9[’']?000/);
