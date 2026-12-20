// Kurzer Gegencheck vom Cloudflare-Standort. Keine Spiele, Codes oder Nutzer-IDs.
const brokers = ['0.peerjs.com', 'peerjs.92k.de'];

async function reachable(host) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 3200);
  try {
    const response = await fetch('https://' + host + '/peerjs/id?version=1.5.4&ts=' + Date.now(), {
      redirect: 'error', signal: controller.signal,
    });
    if (!response.ok || !response.body) return false;
    const reader = response.body.getReader();
    let id = '';
    const decoder = new TextDecoder();
    while (id.length <= 128) {
      const { done, value } = await reader.read();
      if (done) return /^[a-z0-9_-]{6,128}$/i.test(id.trim());
      if (value.byteLength > 128) break;
      id += decoder.decode(value);
    }
    return false;
  } catch {
    return false;
  } finally {
    clearTimeout(timeout);
    controller.abort();
  }
}

export async function onRequestGet({ request, waitUntil }) {
  // Gleicher Schlüssel für alle Anfragen am Standort, auch mit URL-Parametern.
  const key = new Request(new URL('/api/spielserver', request.url));
  const cache = globalThis.caches?.default;
  const hit = await cache?.match(key).catch(() => null);
  if (hit) return hit;
  const servers = await Promise.all(brokers.map(reachable));
  const response = Response.json({ servers, checkedAt: Date.now() }, {
    headers: { 'Cache-Control': 'public, max-age=60', 'X-Content-Type-Options': 'nosniff' },
  });
  if (cache) waitUntil(cache.put(key, response.clone()).catch(() => {}));
  return response;
}
