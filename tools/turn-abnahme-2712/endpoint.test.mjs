// Keine Aussenanfragen: echte Pages-Funktion, künstliche Cloudflare-Antwort.
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { onRequestGet } from '../../functions/api/umleitung.js';
import { pruefeAntwort } from './abnahme.mjs';

const WEGE = [
  'turn:turn.cloudflare.com:3478?transport=udp',
  'turn:turn.cloudflare.com:80?transport=tcp',
  'turns:turn.cloudflare.com:443?transport=tcp',
];
const env = { TURN_KEY_ID: 'TEST-ID', TURN_KEY_API_TOKEN: 'TEST-TOKEN' };
const fake = {
  iceServers: [
    { urls: ['stun:stun.cloudflare.com:3478', 'stun:stun.cloudflare.com:443'] },
    { urls: [WEGE[0], 'turn:turn.cloudflare.com:3478?transport=tcp',
      'turns:turn.cloudflare.com:5349?transport=tcp', 'turn:turn.cloudflare.com:443?transport=udp',
      WEGE[1], WEGE[2]], username: 'TESTUSER', credential: 'TESTPASSWORD' },
  ],
};
function get(bindings = env, headers = {'Sec-Fetch-Site': 'same-origin'}) {
  return onRequestGet({
    request: new Request('https://abannews.com/api/umleitung', { headers }),
    env: bindings,
    waitUntil() {},
  });
}
function nieFetch(t) {
  return t.mock.method(globalThis, 'fetch', () => assert.fail('Unerwarteter Cloudflare-Abruf'));
}

test('ohne beide Secrets: reproduziert den leeren Produktionsbefund', async t => {
  const f = nieFetch(t);
  const r = await get({});
  assert.equal(r.status, 200);
  assert.deepEqual(await r.json(), {iceServers: []});
  assert.equal(f.mock.callCount(), 0);
});
test('jeweils nur ein Secret: leer und kein Provider-Aufruf', async t => {
  const f = nieFetch(t);
  for (const key of Object.keys(env)) {
    const r = await get({ [key]: env[key] });
    assert.deepEqual(await r.json(), {iceServers: []});
  }
  assert.equal(f.mock.callCount(), 0);
});
test('korrekte Konfiguration: drei Relay-Wege aus offizieller Antwortform', async t => {
  const f = t.mock.method(globalThis, 'fetch', async () => Response.json(fake, {status: 201}));
  const r = await get();
  assert.equal(r.status, 200);
  assert.equal(r.headers.get('Cache-Control'), 'no-store');
  const daten = await r.json();
  assert.deepEqual(daten, {iceServers: [{
    urls: WEGE, username: 'TESTUSER', credential: 'TESTPASSWORD',
  }]});
  assert.equal(f.mock.callCount(), 1);
  const [url, opt] = f.mock.calls[0].arguments;
  assert.equal(url, 'https://rtc.live.cloudflare.com/v1/turn/keys/TEST-ID/credentials/generate-ice-servers');
  assert.equal(opt.method, 'POST');
  assert.equal(opt.headers.Authorization, 'Bearer TEST-TOKEN');
  assert.deepEqual(JSON.parse(opt.body), {ttl: 21600});
  const befund = pruefeAntwort(r.status, daten);
  assert.equal(befund.ok, true);
  const bericht = JSON.stringify(befund);
  for (const geheim of ['TESTUSER','TESTPASSWORD','TEST-TOKEN']) assert.ok(!bericht.includes(geheim));
});
test('Fremdseite: 403 und kein Provider-Aufruf', async t => {
  const f = nieFetch(t);
  const r = await get(env, {'Sec-Fetch-Site':'cross-site'});
  assert.equal(r.status, 403);
  assert.deepEqual(await r.json(), {iceServers: []});
  assert.equal(f.mock.callCount(), 0);
});
test('Cloudflare 401: leer trotz vorhandener Secrets', async t => {
  t.mock.method(console, 'error', () => {});
  t.mock.method(globalThis, 'fetch', async () => new Response('', {status: 401}));
  const r = await get();
  assert.deepEqual(await r.json(), {iceServers: []});
});
test('Cloudflare-Ausfall: leer trotz vorhandener Secrets', async t => {
  t.mock.method(console, 'error', () => {});
  t.mock.method(globalThis, 'fetch', async () => { throw new Error('TEST'); });
  const r = await get();
  assert.deepEqual(await r.json(), {iceServers: []});
});
test('keine passenden Relay-Wege in der Cloudflare-Antwort: leer', async t => {
  t.mock.method(globalThis, 'fetch', async () => Response.json({iceServers: [{
    urls: ['turn:example.invalid:443?transport=tcp'], username: 'TESTUSER', credential: 'TESTPASSWORD',
  }]}));
  const r = await get();
  assert.deepEqual(await r.json(), {iceServers: []});
});
test('Abnahme: 200 leer, fehlendes TLS, fremder Server, leerer Zugang und HTTP 403 bleiben rot', () => {
  for (const [status, daten] of [
    [200, {iceServers:[]}],
    [200, {iceServers:[{urls:WEGE.slice(0,2),username:'TESTUSER',credential:'TESTPASSWORD'}]}],
    [200, {iceServers:[{urls:['turns:example.invalid:443?transport=tcp'],username:'TESTUSER',credential:'TESTPASSWORD'}]}],
    [200, {iceServers:[{urls:WEGE,username:'TESTUSER',credential:' '}]}],
    [403, {iceServers:[{urls:WEGE,username:'TESTUSER',credential:'TESTPASSWORD'}]}],
    [200, null],
  ]) assert.equal(pruefeAntwort(status,daten).ok, false);
});
