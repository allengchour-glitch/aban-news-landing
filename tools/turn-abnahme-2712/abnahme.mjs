// Manuelle Abnahme nach Freigabe und Deploy. Gibt niemals Zugangsdaten aus.
import { pathToFileURL } from 'node:url';

const URL = 'https://abannews.com/api/umleitung';
const WEGE = [
  'turn:turn.cloudflare.com:3478?transport=udp',
  'turn:turn.cloudflare.com:80?transport=tcp',
  'turns:turn.cloudflare.com:443?transport=tcp',
];

export function pruefeAntwort(status, daten) {
  const liste = Array.isArray(daten?.iceServers) ? daten.iceServers : [];
  const wege = WEGE.filter(weg => liste.some(s =>
    typeof s?.username === 'string' && s.username.trim().length > 0 &&
    typeof s?.credential === 'string' && s.credential.trim().length > 0 &&
    [].concat(s.urls ?? []).includes(weg)));
  return {
    status,
    anzahlIceServer: liste.length,
    wegeMitZugang: wege,
    fehlendeWege: WEGE.filter(w => !wege.includes(w)),
    // Strukturelle Prüfung, keine TURN-Authentifizierung und kein DataChannel.
    ok: status === 200 && wege.length === WEGE.length,
  };
}

async function live() {
  if (process.argv.length !== 3 || process.argv[2] !== '--live') {
    console.error('Nach Freigabe: node tools/turn-abnahme-2712/abnahme.mjs --live');
    process.exitCode = 2;
    return;
  }
  try {
    const r = await fetch(URL, {
      headers: { 'Sec-Fetch-Site': 'same-origin', Referer: 'https://abannews.com/spiele' },
      cache: 'no-store',
      redirect: 'error',
      signal: AbortSignal.timeout(10000),
    });
    let daten;
    try { daten = await r.json(); } catch { /* Keine Rohantwort ins Protokoll. */ }
    const ergebnis = pruefeAntwort(r.status, daten);
    console.log(JSON.stringify(ergebnis, null, 2));
    if (!ergebnis.ok) process.exitCode = 1;
  } catch {
    console.error('TURN-Abnahme: HTTP-Abruf nicht möglich (Netz, Timeout oder Redirect).');
    process.exitCode = 2;
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) await live();
