// Umleitungsserver (TURN) für die Online-Spiele: gibt kurzlebige Zugänge zu Cloudflare Realtime TURN heraus.
// Ohne TURN_KEY_ID und TURN_KEY_API_TOKEN im Pages-Projekt bleibt die Liste leer, die Spiele verbinden dann nur direkt.
// Schlüssel löschen = Umleitung aus. Anleitung: spiele-dev/koop-team/README.md
const LAUFZEIT = 6 * 3600;   // so lange gilt ein Zugang
const TEILEN = 1800;         // so lange teilen sich Besucher am gleichen Cloudflare-Standort einen Zugang
const ERLAUBT = /^turns?:turn\.cloudflare\.com:(3478\?transport=udp|80\?transport=tcp|443\?transport=tcp)$/;

const antwort = (iceServers, status = 200) => Response.json({ iceServers }, {
  status, headers: { 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' },
});

// Fremde Seiten sollen unsere Umleitung nicht einbinden. Skripte ausserhalb des Browsers hält das nicht auf.
// Direktaufrufe sind kein Einbinden: Die Adresszeile meldet «none» statt «same-origin», und Prüfungen
// ohne Browser senden gar keine Herkunft. Beides wurde bisher mit 403 abgewiesen – dadurch sah jede
// Kontrolle von aussen einen kaputten Endpunkt, auch wenn Schlüssel und Cloudflare-Aufruf stimmten.
function eigeneSeite(request) {
  const seite = request.headers.get('Sec-Fetch-Site');
  if (seite) return seite === 'same-origin' || seite === 'none';
  const referer = request.headers.get('Referer');
  if (!referer) return true;
  try {
    return new URL(referer).host === new URL(request.url).host;
  } catch {
    return false;
  }
}

// Drei Wege genügen: UDP, TCP und TLS über 443. Mehr Adressen machen die Suche im Browser langsamer.
export function auswahl(daten) {
  if (!Array.isArray(daten?.iceServers)) return [];
  return daten.iceServers.flatMap(s => {
    const urls = [].concat(s?.urls || []).filter(u => typeof u === 'string' && ERLAUBT.test(u));
    return urls.length && typeof s.username === 'string' && typeof s.credential === 'string'
      ? [{ urls, username: s.username, credential: s.credential }] : [];
  });
}

export async function onRequestGet({ request, env, waitUntil }) {
  if (!eigeneSeite(request)) return antwort([], 403);
  if (!env.TURN_KEY_ID || !env.TURN_KEY_API_TOKEN) return antwort([]);
  const key = new Request(new URL('/api/umleitung?ablage=1', request.url));
  const cache = globalThis.caches?.default;
  const hit = await cache?.match(key).catch(() => null);
  if (hit) return antwort((await hit.json()).iceServers);
  let liste = [];
  try {
    const r = await fetch('https://rtc.live.cloudflare.com/v1/turn/keys/' + encodeURIComponent(env.TURN_KEY_ID.trim())
      + '/credentials/generate-ice-servers', {
      method: 'POST', signal: AbortSignal.timeout(4000),
      headers: { Authorization: 'Bearer ' + env.TURN_KEY_API_TOKEN.trim(), 'Content-Type': 'application/json' },
      body: JSON.stringify({ ttl: LAUFZEIT }),
    });
    if (r.ok) liste = auswahl(await r.json());
    else console.error('umleitung: Cloudflare antwortet mit', r.status);
  } catch (e) {
    console.error('umleitung:', e?.name);
  }
  if (liste.length && cache) {
    waitUntil(cache.put(key, Response.json({ iceServers: liste }, {
      headers: { 'Cache-Control': 'public, max-age=' + TEILEN },
    })).catch(() => {}));
  }
  return antwort(liste);
}
