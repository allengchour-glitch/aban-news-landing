// node --test spiele-dev/tools/arcade-net.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { EventEmitter } from 'node:events';
import vm from 'node:vm';
import { onRequestGet } from '../../functions/api/spielserver.js';
import { onRequestGet as umleitung } from '../../functions/api/umleitung.js';

function browser(antwort) {
  const window = new EventTarget(), document = new EventTarget(), navigator = { onLine: true };
  const jobs = new Set(), abrufe = [], uhr = { jetzt: 1e12 };
  let closed = 0;
  class RTCPeerConnection {
    constructor() { if (window.rejectTCP) throw Error('WebKit'); }
    close() { ++closed; }
  }
  vm.runInNewContext(readFileSync(new URL('../../js/arcade-net.js', import.meta.url), 'utf8'), {
    window, document, navigator, RTCPeerConnection, Date: { now: () => uhr.jetzt },
    fetch: async url => { abrufe.push(url); if (!antwort) throw Error('offline'); return antwort(); },
    setTimeout(fn) { jobs.add(fn); return fn; },
    clearTimeout(fn) { jobs.delete(fn); },
  });
  return { window, document, navigator, jobs, abrufe, uhr, net: window.AbanNet, closed: () => closed };
}

test('TCP nur einmal ergänzen und bei Ablehnung die ursprüngliche Konfiguration behalten', () => {
  const { net, window, closed } = browser();
  const config = { iceServers: [{ urls: ['turn:relay:443', 'stun:example:3478'] }] };
  window.peerjs = { util: { defaultConfig: config } };
  const options = net.options({ secure: true });
  assert.equal(options.secure, true);
  assert.equal(config.iceServers[0].urls.length, 2);
  assert.deepEqual([...options.config.iceServers[0].urls], [...config.iceServers[0].urls, 'turn:relay:443?transport=tcp']);
  assert.equal(net.options(options), options);
  assert.equal(closed(), 1);
  window.rejectTCP = true;
  assert.deepEqual([...net.options({ config }).config.iceServers], config.iceServers);
});

test('App-Wechsel, Wiederanmeldung und Verlassen eines Raums', () => {
  const { net, window, document, navigator, jobs } = browser();
  const peer = new EventEmitter(), messages = [];
  let attempts = 0;
  peer.reconnect = () => { ++attempts; peer.disconnected = false; };
  net.watch(peer, { status: online => messages.push(online) });
  peer.emit('disconnected');
  assert.equal(jobs.size, 0);
  peer.emit('open');
  peer.disconnected = document.hidden = true;
  peer.emit('disconnected');
  peer.emit('disconnected');
  assert.equal(jobs.size, 1);
  [...jobs][0]();
  document.hidden = navigator.onLine = false;
  document.dispatchEvent(new Event('visibilitychange'));
  assert.equal(attempts, 0);
  navigator.onLine = true;
  window.dispatchEvent(new Event('online'));
  window.dispatchEvent(new Event('pageshow'));
  assert.equal(attempts, 1);
  peer.emit('open');
  assert.deepEqual(messages, [false, true]);
  peer.disconnected = true;
  peer.emit('disconnected');
  peer.emit('close');
  window.dispatchEvent(new Event('online'));
  assert.equal(attempts, 1);
  assert.equal(jobs.size, 0);
  assert.equal(peer.listenerCount('disconnected'), 0);
});

test('Serverprüfung ruft nur die beiden festen Adressen auf und gibt keine Kennungen weiter', async t => {
  const { net } = browser();
  const hosts = [];
  const id = 'abcdef12-1234-1234-1234-123456789abc';
  t.mock.method(globalThis, 'fetch', async (url, init) => {
    const target = new URL(url);
    assert.equal(target.pathname, '/peerjs/id');
    assert.equal(target.protocol, 'https:');
    assert.equal(init.redirect, 'error');
    assert.equal(init.headers, undefined);
    hosts.push(target.hostname);
    return new Response(hosts.length === 1 ? id : '<html>Offline</html>');
  });
  const cache = new Map(), tasks = [];
  const old = globalThis.caches;
  globalThis.caches = { default: {
    async match(key) { return cache.get(key.url); },
    async put(key, value) { cache.set(key.url, value); },
  } };
  t.after(() => { globalThis.caches = old; });
  for (const query of ['?host=example.org', '?host=example.net']) {
    const request = new Request('https://abannews.com/api/spielserver' + query, { headers: { cookie: 'private' } });
    const response = await onRequestGet({ request, waitUntil: job => tasks.push(job) });
    await Promise.all(tasks);
    const data = await response.json();
    assert.deepEqual(data.servers, [true, false]);
    assert.deepEqual(Object.keys(data).sort(), ['checkedAt', 'servers']);
  }
  assert.deepEqual(hosts, [...net.servers]);
  assert.equal(cache.size, 1);
});

const warte = () => new Promise(r => setTimeout(r, 5));
const relay = n => ({ urls: ['turns:turn.cloudflare.com:443?transport=tcp'], username: 'u' + n, credential: 'c' + n });

test('Umleitung: erst beim Online-Spielen geholt, in laufende Listen ergänzt, nach 30 Minuten erneuert', async () => {
  let n = 0;
  const b = browser(() => Response.json({ iceServers: [relay(++n)] }));
  await warte();
  assert.equal(b.abrufe.length, 0, 'kein Abruf beim blossen Öffnen der Seite');
  const stun = [{ urls: 'stun:example:3478' }];
  const a = b.net.options({ config: { iceServers: stun, x: 1 } });
  assert.equal(a.config.iceServers.length, 1);
  await warte();
  assert.deepEqual(b.abrufe, ['/api/umleitung']);
  assert.equal(a.config.x, 1);
  assert.equal(a.config.iceServers[1].username, 'u1');
  assert.equal(stun.length, 1, 'Vorgabe bleibt unverändert');
  const c = b.net.options({ config: { iceServers: stun } });
  assert.equal(c.config.iceServers[1].username, 'u1', 'nächste Verbindung hat sie sofort');
  await warte();
  assert.equal(b.abrufe.length, 1);
  b.uhr.jetzt += 1801e3;
  b.net.options(a);
  await warte();
  assert.equal(a.config.iceServers.length, 2, 'alter Zugang ersetzt, nicht angehängt');
  assert.equal(a.config.iceServers[1].username, 'u2');
});

test('Umleitung: Ausfall und lokale Tests lassen die Verbindung unberührt', async () => {
  const b = browser();
  const a = b.net.options({ config: { iceServers: [{ urls: 'stun:example:3478' }] } });
  await warte();
  assert.equal(a.config.iceServers.length, 1);
  const lokal = { config: { iceServers: [] } };
  assert.equal(b.net.options(lokal), lokal);
  assert.equal(b.abrufe.length, 1);
});

test('Umleitungs-Zugang: nur eigene Seite, nur mit Schlüssel, geteilt, nie der Schlüssel in der Antwort', async t => {
  const rufe = [], ablage = new Map(), tasks = [];
  let status = 201;
  t.mock.method(globalThis, 'fetch', async (url, init) => {
    rufe.push({ url: String(url), init });
    return Response.json({ iceServers: [
      { urls: ['stun:stun.cloudflare.com:3478'] },
      { urls: ['turn:turn.cloudflare.com:3478?transport=udp', 'turn:turn.cloudflare.com:3478?transport=tcp',
        'turn:turn.cloudflare.com:80?transport=tcp', 'turns:turn.cloudflare.com:443?transport=tcp', 'turn:boese.example:1'],
      username: 'nutzer', credential: 'kurz' }] }, { status });
  });
  t.mock.method(console, 'error', () => {});
  const old = globalThis.caches;
  globalThis.caches = { default: {
    async match(k) { return ablage.get(k.url)?.clone(); },
    async put(k, v) { ablage.set(k.url, v); },
  } };
  t.after(() => { globalThis.caches = old; });
  const gruende = [];
  const env = { TURN_KEY_ID: 'kennung', TURN_KEY_API_TOKEN: 'geheim' };
  const hol = async (headers, e = env) => {
    const r = await umleitung({ request: new Request('https://abannews.com/api/umleitung', { headers }), env: e, waitUntil: j => tasks.push(j) });
    await Promise.all(tasks);
    const text = await r.text();
    assert.ok(!text.includes('geheim'));
    assert.equal(r.headers.get('cache-control'), 'no-store');
    const { iceServers: liste, grund } = JSON.parse(text);
    gruende.push(grund);
    return { status: r.status, liste };
  };
  const eigen = { 'sec-fetch-site': 'same-origin' };
  assert.equal((await hol({})).status, 403);
  assert.equal((await hol({ 'sec-fetch-site': 'cross-site', referer: 'https://abannews.com/' })).status, 403);
  assert.equal((await hol({ referer: 'https://fremd.example/' })).status, 403);
  assert.deepEqual(await hol(eigen, {}), { status: 200, liste: [] });
  assert.equal(rufe.length, 0);
  status = 500;
  assert.deepEqual(await hol(eigen), { status: 200, liste: [] });
  assert.equal(ablage.size, 0, 'Fehler nicht merken');
  status = 201;
  const erste = await hol({ referer: 'https://abannews.com/spiele' });
  assert.deepEqual(erste.liste, [{ urls: ['turn:turn.cloudflare.com:3478?transport=udp', 'turn:turn.cloudflare.com:80?transport=tcp',
    'turns:turn.cloudflare.com:443?transport=tcp'], username: 'nutzer', credential: 'kurz' }]);
  assert.equal(rufe[1].url, 'https://rtc.live.cloudflare.com/v1/turn/keys/kennung/credentials/generate-ice-servers');
  assert.equal(rufe[1].init.headers.Authorization, 'Bearer geheim');
  assert.equal(JSON.parse(rufe[1].init.body).ttl, 21600);
  assert.deepEqual((await hol(eigen)).liste, erste.liste);
  assert.equal(rufe.length, 2, 'zweiter Besucher nutzt denselben Zugang');
  assert.deepEqual(gruende, ['fremd', 'fremd', 'fremd', 'schluessel-fehlt', 'cloudflare-500', 'ok', 'ok']);
  ablage.clear();
  t.mock.method(globalThis, 'fetch', async () => { throw new TypeError('weg'); });
  assert.deepEqual((await hol(eigen)).liste, []);
  t.mock.method(globalThis, 'fetch', async () => Response.json({ iceServers: [] }));
  assert.deepEqual((await hol(eigen)).liste, []);
  assert.deepEqual(gruende.slice(-2), ['netz', 'leer']);
});
