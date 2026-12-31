// Prüft den echten, für die ganze Website registrierten Worker ohne Netzwerk.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const origin = 'https://demo.invalid';
const workbook = ['/ki-sichtbarkeit-audit', '/ki-sichtbarkeit-audit/', '/ki-sichtbarkeit-audit.html'];
const kaufweg = [
  '/shop', '/shop.html#kit-demo', '/en/shop/', '/en/shop.html',
  ...workbook, '/notfall-ordner.html', '/emergency-binder', '/emergency-binder/', '/emergency-binder.html',
  '/data/shop-products.json', '/data/shop-products-en.json?stand=neu',
  '/js/shop-config.js', '/js/shop-config-en.js', '/js/kit-preis.js', '/js/kit-download.js', '/js/checkout-config.js',
];
const lieferung = [
  '/danke-kit', '/en/danke-kit.html', '/danke-kit.html?session_id=cs_test_demo',
  '/en/danke-kit?slug=demo&session_id=cs_test_demo', '/danke-kit/',
  '/api/kit-download?session_id=cs_test_demo', '/api/kit-download',
  '/downloads/kits/demo.zip', '/downloads/kits/demo.zip?erneut=1',
];
const spiel = '/spiele.html';
// Im HTTP-Cache müssen die Kaufdaten trotz der allgemeinen Tagesfrist
// vor jeder Wiederverwendung mit dem Server abgeglichen werden.
const regeln = readFileSync(new URL('../_headers', import.meta.url), 'utf8').split(/\r?\n/);
for (const pfad of kaufweg.filter(p => p.startsWith('/data/') || p.startsWith('/js/') || workbook.includes(p))) {
  const datei = new URL(pfad, origin).pathname;
  let i = regeln.indexOf(datei);
  assert.ok(i >= 0, datei);
  if (datei.startsWith('/data/')) {
    assert.ok(i > regeln.indexOf('/data/*'));
    assert.equal(regeln[++i].trim(), '! Cache-Control', datei);
    assert.equal(regeln[++i].trim(), 'Cache-Control: no-cache, must-revalidate', datei);
  } else {
    // Die öffentliche Checkout-Konfiguration steht beim Workbook direkt im HTML.
    if (workbook.includes(datei)) {
      assert.ok(i > regeln.indexOf('/*.html'));
      assert.equal(regeln[++i].trim(), '! Cache-Control', datei);
    }
    assert.equal(regeln[++i].trim(), 'Cache-Control: private, no-store', datei);
    assert.equal(regeln[++i].trim(), 'Cloudflare-CDN-Cache-Control: no-store', datei);
  }
}

const events = {};
const alt = new Map([...lieferung, ...kaufweg, spiel].map(p => [origin+p, new Request(origin+p)]));
const namen = new Set(['aban-cockpit-v5','aban-gitarrenstudio-test']);
const cache = {
  async keys() { return [...alt.values()]; },
  async delete(req) { return alt.delete(req.url); },
  async put() {},
};
const caches = {
  async keys() { return [...namen]; },
  async open(name) { assert.equal(name,worker.VERSION); return cache; },
  async delete(name) { return namen.delete(name); },
  async match() { return new Response('alt'); },
};
let uebernommen = false;
const self = {
  location:{origin},
  addEventListener(name, fn) { events[name] = fn; },
  clients:{claim() { uebernommen = true; }},
};
const worker = {self, caches, URL, fetch:async () => new Response('Netz')};
vm.runInNewContext(readFileSync(new URL('../sw.js',import.meta.url),'utf8'), worker);
assert.match(worker.VERSION,/^aban-arcade-/);
namen.add(worker.VERSION);

// Auch wenn noch alte Einträge da sind, darf der Worker die Anfrage nicht beantworten.
function antwort(pfad, html) {
  let antwort;
  const request = new Request(origin+pfad,{headers:{accept:html?'text/html':'*/*'}});
  events.fetch({request, respondWith(p) { antwort = p; }});
  return antwort;
}
for (const pfad of [...lieferung, ...kaufweg]) {
  for (const html of [false,true]) assert.equal(antwort(pfad,html),undefined,pfad);
}
let fertig;
events.activate({waitUntil(p) { fertig = p; }});
await fertig;
assert.equal(uebernommen,true);
assert.deepEqual([...alt.keys()],[origin+spiel]);
assert.ok(namen.has('aban-cockpit-v5') && namen.has('aban-gitarrenstudio-test'));
assert.equal(await (await antwort(spiel,true)).text(),'Netz');
assert.equal(await (await antwort('/js/arcade.js',false)).text(),'alt');
assert.equal(await (await antwort('/data/spiel.json',false)).text(),'alt');
console.log('Kaufziele und Lieferweg ohne Spielespeicher, Offline-Spiel und fremde Speicher erhalten');
