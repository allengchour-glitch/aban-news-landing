// Prüft den echten, für die ganze Website registrierten Worker ohne Netzwerk.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const origin = 'https://demo.invalid';
const lieferung = [
  '/danke-kit', '/en/danke-kit.html', '/danke-kit.html?session_id=cs_test_demo',
  '/en/danke-kit?slug=demo&session_id=cs_test_demo', '/danke-kit/',
  '/api/kit-download?session_id=cs_test_demo', '/api/kit-download',
  '/downloads/kits/demo.zip', '/downloads/kits/demo.zip?erneut=1',
];
const spiel = '/spiele.html';
const events = {};
const alt = new Map([...lieferung, spiel].map(p => [origin+p, new Request(origin+p)]));
const namen = new Set(['aban-arcade-v3','aban-cockpit-v5','aban-gitarrenstudio-test']);
const cache = {
  async keys() { return [...alt.values()]; },
  async delete(req) { return alt.delete(req.url); },
  async put() {},
};
const caches = {
  async keys() { return [...namen]; },
  async open(name) { assert.equal(name,'aban-arcade-v3'); return cache; },
  async delete(name) { return namen.delete(name); },
  async match() { return new Response('alt'); },
};
let uebernommen = false;
const self = {
  location:{origin},
  addEventListener(name, fn) { events[name] = fn; },
  clients:{claim() { uebernommen = true; }},
};
vm.runInNewContext(readFileSync(new URL('../sw.js',import.meta.url),'utf8'), {
  self, caches, URL, fetch:async () => new Response('Netz'),
});

// Auch wenn noch alte Einträge da sind, darf der Worker die Anfrage nicht beantworten.
function antwort(pfad, html) {
  let antwort;
  const request = new Request(origin+pfad,{headers:{accept:html?'text/html':'*/*'}});
  events.fetch({request, respondWith(p) { antwort = p; }});
  return antwort;
}
for (const pfad of lieferung) {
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
console.log('Lieferweg ohne Spielespeicher, Offline-Spiel und fremde Speicher erhalten');
