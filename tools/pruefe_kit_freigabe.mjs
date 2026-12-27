// Nur aus den privaten Lieferprüfungen mit einem lokalen Testpaket starten.
import assert from 'node:assert/strict';
import {readFileSync, readdirSync, statSync} from 'node:fs';

async function laden(pfad) {
  const code = readFileSync(new URL('../functions/' + pfad, import.meta.url));
  return import('data:text/javascript;base64,' + code.toString('base64'));
}

const intern = await laden('produkt-imperium/[[datei]].js');
const gesperrt = await intern.onRequest();
assert.equal(gesperrt.status, 404);
assert.equal(gesperrt.headers.get('Cache-Control'), 'no-store');
assert.equal(gesperrt.body, null);

const {onRequestGet} = await laden('api/kit-download.js');
const [datei] = readdirSync('downloads/kits');
assert.match(datei, /^[a-f0-9]{24}\.zip$/);
const pfad = '/downloads/kits/' + datei;
const id = 'cs_test_demo';
const slug = process.argv[2];
assert.ok(['notfall-ordner', 'ki-sichtbarkeit-buch'].includes(slug));
const host = 'https://demo.invalid';
for (const [zahlung, produkt, erwartet, fehlt] of [
  ['unpaid', slug, 402], ['paid', 'ki-sichtbarkeit-audit', 409],
  ['paid', slug, 503, true], ['paid', slug, 200],
]) {
  globalThis.fetch = async url => {
    assert.equal(url, 'https://api.stripe.com/v1/checkout/sessions/' + id);
    return Response.json({id, payment_status: zahlung, metadata: {slug: produkt}});
  };
  let aufrufe = 0;
  const ASSETS = {fetch: async req => {
    aufrufe++;
    assert.equal(req.method, 'HEAD');
    assert.equal(req.url, host + pfad);
    if (fehlt) return new Response(null, {status: 404});
    return new Response(null, {headers: {
      'Content-Type': 'application/zip', 'Content-Length': String(statSync('.' + pfad).size),
    }});
  }};
  const request = new Request(host + '/api/kit-download?session_id=' + id + '&slug=' + slug);
  const env = {ASSETS, STRIPE_API_KEY: 'test', DOWNLOAD_SALT: 'nur-lokaler-test'};
  const antwort = await onRequestGet({request, env});
  assert.equal(antwort.status, erwartet);
  assert.equal(aufrufe, fehlt || erwartet === 200 ? 1 : 0);
  assert.equal((await antwort.json()).url, erwartet === 200 ? pfad : undefined);
}
console.log('Freigabe mit simulierten Zahlungsantworten und lokaler Datei geprüft.');
