// node --test spiele-dev/tools/arcade-net.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { EventEmitter } from 'node:events';
import vm from 'node:vm';
import { onRequestGet } from '../../functions/api/spielserver.js';

function browser() {
  const window = new EventTarget(), document = new EventTarget(), navigator = { onLine: true };
  const jobs = new Set();
  let closed = 0;
  class RTCPeerConnection {
    constructor() { if (window.rejectTCP) throw Error('WebKit'); }
    close() { ++closed; }
  }
  vm.runInNewContext(readFileSync(new URL('../../js/arcade-net.js', import.meta.url), 'utf8'), {
    window, document, navigator, RTCPeerConnection,
    setTimeout(fn) { jobs.add(fn); return fn; },
    clearTimeout(fn) { jobs.delete(fn); },
  });
  return { window, document, navigator, jobs, net: window.AbanNet, closed: () => closed };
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
  assert.equal(net.options({ config }).config, config);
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
