/* Nur für /gitarrenstudio. Das Installieren lädt keine Kursmedien.
   Die Datei-Liste wird erst nach erfolgreichem Download ausgetauscht.
   So bleibt das letzte vollständige Paket auch bei einem Abbruch erhalten. */
'use strict';
const CACHE = 'aban-gitarrenstudio-v1';
const INDEX = '/gitarrenstudio-assets/offline.json';
const PAGE = /^\/gitarrenstudio(?:-song)?(?:\.html)?$/;
const ASSET = /^\/gitarrenstudio-(?:assets|kurs)\/(?:(?:tipps|ue5|material|downloads)\/)?[a-zA-Z0-9_][a-zA-Z0-9_.-]*\.(?:js|css|json|webmanifest|woff2|webp|png|jpg|svg|mp3|mp4|pdf|txt)$/;
const originURL = path => new URL(path, self.location.origin).href;
const keyFor = file => originURL(file.url + '?studio=' + file.sha256);
let job = null;

self.addEventListener('install', e => e.waitUntil(self.skipWaiting()));
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));

function validate(data) {
  if (!Array.isArray(data?.files) || data.count !== data.files.length ||
      data.count > 2500 || !/^[a-f0-9]{20}$/.test(data.version)) return false;
  let bytes = 0;
  const seen = new Set();
  for (const f of data.files) {
    if (typeof f?.url !== 'string' || (!ASSET.test(f.url) && !PAGE.test(f.url)) ||
        f.url === INDEX || seen.has(f.url) || !/^[a-f0-9]{64}$/.test(f.sha256) ||
        !Number.isInteger(f.bytes) || f.bytes <= 0 || f.bytes > 25 * 1024 * 1024) return false;
    bytes += f.bytes;
    seen.add(f.url);
  }
  return seen.has('/gitarrenstudio') && seen.has('/gitarrenstudio-song') && bytes === data.bytes;
}

async function readIndex(cache) {
  const response = await cache.match(INDEX);
  if (!response) return null;
  const data = await response.json();
  return validate(data) ? data : null;
}

async function info() {
  if (!await caches.has(CACHE)) return null;
  const cache = await caches.open(CACHE);
  const data = await readIndex(cache);
  if (!data) return null;
  // Nach einer Speicherbereinigung keine unvollständige Version als bereit melden.
  const existing = new Set((await cache.keys()).map(r => r.url));
  return data.files.every(f => existing.has(keyFor(f))) ? data : null;
}

function progress(port, type, saved, message = '', task = job) {
  port.postMessage({
    type, saved: !!saved, busy: !!job, message,
    version: saved?.version || '', bytes: saved?.bytes || 0, count: saved?.count || 0,
    done: task?.done || 0, totalCount: task?.data?.count || 0,
    loaded: task?.loaded || 0, total: task?.data?.bytes || 0
  });
}

async function download(path, signal) {
  const options = {cache:'no-store', credentials:'omit', redirect:'error', signal};
  let response = await fetch(path, options);
  if (PAGE.test(path) && response.status === 404) response = await fetch(path + '.html', options);
  if (response.status !== 200) throw Error('Datei fehlt · ' + path);
  return response;
}

async function saveFile(cache, file, signal) {
  const response = await download(file.url, signal);
  const bytes = await response.arrayBuffer();
  if (PAGE.test(file.url)) {
    // Der Server ergänzt Seiteninhalte nach dem Build, etwa die Navigation.
    const html = new TextDecoder().decode(bytes);
    if (!response.headers.get('Content-Type')?.includes('text/html') ||
        !html.includes(file.url.endsWith('-song') ? 'gitarrenstudio-kurs/' : 'gitarrenstudio-assets/studio.js')) {
      throw Error('Kursseite wurde durch eine andere Seite ersetzt.');
    }
  } else {
    const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
    const digest = Array.from(hash, n => n.toString(16).padStart(2,'0')).join('');
    if (file.bytes !== bytes.byteLength || digest !== file.sha256) throw Error('Versionen weichen ab · ' + file.url);
  }
  // arrayBuffer() liefert bereits dekomprimierte Daten.
  const headers = new Headers(response.headers);
  for (const name of ['Content-Encoding','Vary','Content-Range','Transfer-Encoding']) headers.delete(name);
  headers.set('Content-Length', String(bytes.byteLength));
  await cache.put(keyFor(file), new Response(bytes, {headers}));
}

async function cleanup(cache, keep) {
  const wanted = new Set([originURL(INDEX), ...(keep?.files || []).map(keyFor)]);
  for (const old of await cache.keys()) if (!wanted.has(old.url)) await cache.delete(old);
}

async function save(port, task) {
  const {controller} = task;
  const {signal} = controller;
  let cache, previous, committed = false, writing = false;
  try {
    cache = await caches.open(CACHE);
    previous = await readIndex(cache);
    const data = await (await download(INDEX, signal)).json();
    if (!validate(data)) throw Error('Ungültige Kursliste.');
    task.data = data;
    const existing = new Set((await cache.keys()).map(r => r.url));
    const queue = data.files.slice();
    writing = true;
    progress(port, 'progress', previous);
    async function copy() {
      while (queue.length && !signal.aborted) {
        const file = queue.shift();
        if (!existing.has(keyFor(file))) await saveFile(cache, file, signal);
        if (signal.aborted) return;
        task.done++;
        task.loaded += file.bytes;
        progress(port, 'progress', previous);
      }
    }
    // Bei einem Fehler alle Schreibvorgänge vor dem Aufräumen beenden.
    let failure;
    await Promise.all(Array.from({length:4}, () => copy().catch(error => {
      if (!signal.aborted) { failure = error; controller.abort(); }
    })));
    if (failure) throw failure;
    if (signal.aborted) throw new DOMException('Abbruch', 'AbortError');
    task.committing = true;
    await cache.put(INDEX, new Response(JSON.stringify(data), {
      headers:{'Content-Type':'application/json; charset=utf-8'}
    }));
    committed = true;
    await cleanup(cache, data).catch(() => {});
    job = null;
    progress(port, 'done', data, '', task);
  } catch (error) {
    if (writing && !committed) await cleanup(cache, previous).catch(() => {});
    job = null;
    const aborted = error.name === 'AbortError';
    const message = aborted ? 'Speichern abgebrochen.' : error.name === 'QuotaExceededError' ?
      'Nicht genug freier Speicher.' : 'Speichern fehlgeschlagen. Prüfe die Verbindung und versuche es erneut.';
    const retained = await info().catch(() => previous);
    progress(port, aborted ? 'cancelled' : 'error', retained, message, task);
  }
}

async function handle(type, port) {
  if (type === 'status') return progress(port, 'status', await info());
  if (type === 'cancel') {
    if (job && !job.committing) job.controller.abort();
    await job?.pending;
    return progress(port, 'status', await info());
  }
  if (job) return progress(port, 'error', await info(), 'Ein Vorgang läuft bereits.');
  if (type === 'remove') {
    job = {committing:true};
    try {
      job.pending = caches.delete(CACHE);
      await job.pending;
    } finally { job = null; }
    return progress(port, 'done', null);
  }
  if (type === 'save') {
    job = {controller:new AbortController(),done:0,loaded:0};
    job.pending = save(port, job);
    await job.pending;
  }
}

self.addEventListener('message', event => {
  const port = event.ports[0];
  if (!port || !event.source?.url) return;
  const client = new URL(event.source.url);
  if (client.origin !== self.location.origin || !PAGE.test(client.pathname)) return;
  event.waitUntil(handle(event.data?.type, port).catch(() =>
    progress(port, 'error', null, 'Der Browser hat keinen Zugriff auf den Offline-Speicher.')));
});

async function slice(response, range) {
  const match = /^bytes=(\d*)-(\d*)$/i.exec(range);
  if (!match || !match[1] && !match[2]) return response;
  const blob = await response.blob(), size = blob.size;
  const first = match[1] ? Number(match[1]) : Math.max(0, size - Number(match[2]));
  const last = match[1] && match[2] ? Math.min(size-1, Number(match[2])) : size-1;
  if (first > last || first >= size) return new Response(null, {
    status:416,headers:{'Content-Range':'bytes */' + size}
  });
  const headers = new Headers(response.headers);
  headers.set('Content-Range','bytes ' + first + '-' + last + '/' + size);
  headers.set('Content-Length',String(last-first+1));
  headers.set('Accept-Ranges','bytes');
  return new Response(blob.slice(first,last+1), {status:206,headers});
}

async function serve(request, path) {
  let result;
  try {
    result = await fetch(request);
    if (result.status < 500) return result;
  } catch (_) {}
  const fallback = () => result || Response.error();
  if (!await caches.has(CACHE)) return fallback();
  const cache = await caches.open(CACHE);
  if (path === INDEX) return await cache.match(INDEX) || fallback();
  const data = await readIndex(cache);
  const file = data?.files.find(f => f.url === path);
  if (!file) return fallback();
  const response = await cache.match(keyFor(file));
  if (!response) return fallback();
  const range = request.headers.get('Range');
  return range ? slice(response, range) : response;
}

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET' || req.headers.has('Authorization')) return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin || !PAGE.test(url.pathname) && !ASSET.test(url.pathname)) return;
  event.respondWith(serve(req, url.pathname.replace(/\.html$/,'')));
});
