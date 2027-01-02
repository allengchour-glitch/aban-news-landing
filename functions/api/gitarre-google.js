// Google Identity Services. Die öffentliche Web-ID ist kein Client-Secret.
// Im Gegensatz zum Desktop-Client für YouTube gilt sie für https://abannews.com.
import { pruefeGoogle } from "../_gitarre_google.mjs";

const WEB_ID = "392921573891-miiie3lev8v07ftvra5fq37u401kvd4f.apps.googleusercontent.com";
const COOKIE = "__Host-daniel-login";
const PREFIX = "daniel:google:v1:";
const bytes = new TextEncoder();
const hex = data => Array.from(new Uint8Array(data), b => b.toString(16).padStart(2, "0")).join("");
const zufall = () => hex(crypto.getRandomValues(new Uint8Array(32)));
const hash = async text => hex(await crypto.subtle.digest("SHA-256", bytes.encode(text)));
const code = s => typeof s === "string" && /^[a-f0-9]{64}$/.test(s);
const cookie = wert => COOKIE + "=" + wert + "; Path=/; Secure; HttpOnly; SameSite=Strict; Max-Age=" + (wert ? 600 : 0);

function antwort(status, daten = {}, setzen) {
  const headers = {
    "Content-Type": "application/json", "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer"
  };
  if (setzen !== undefined) headers["Set-Cookie"] = cookie(setzen);
  return new Response(JSON.stringify({ ok: status === 200, ...daten }), { status, headers });
}

async function lesen(request) {
  const max = 17500;
  if (!request.body || Number(request.headers.get("Content-Length")) > max) return null;
  const reader = request.body.getReader(), data = new Uint8Array(max);
  let position = 0;
  try {
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      if (position + value.length > max) { reader.cancel().catch(() => {}); return null; }
      data.set(value, position);
      position += value.length;
    }
    return JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(data.subarray(0, position)));
  } catch { return null; }
  finally { reader.releaseLock(); }
}

// Die Speicheradresse hängt nur von der verifizierten Konto-ID ab. Eine
// Neuanlage nach dem Löschen erhält immer einen neuen Gerätezugang.
// Weder Google-ID noch Mailadresse, Name oder ID-Token werden abgelegt.
const belegt = new Set();
async function anmelden(kv, sub) {
  const ort = await hash("Daniel-v1/google/konto/" + sub);
  const adresse = PREFIX + ort;
  if (belegt.has(adresse)) return antwort(409, {}, "");
  belegt.add(adresse);
  try {
    // list vermeidet einen negativ zwischengespeicherten Erstaufruf.
    const vorhanden = (await kv.list({ prefix: adresse, limit: 1 })).keys.some(k => k.name === adresse);
    const alt = vorhanden ? JSON.parse(await kv.get(adresse)) : null;
    if (vorhanden && (!code(alt?.salz) || !code(alt?.nachweis) || !(alt.until > Date.now()))) {
      return antwort(503, {}, "");
    }
    const salz = alt?.salz || zufall();
    const seed = ort + await hash("Daniel-v1/google/geraet/" + salz + "/" + sub);
    const nachweis = await hash(await hash("Daniel-v1/profil/adresse/" + seed));
    if (alt && nachweis !== alt.nachweis) return antwort(503, {}, "");
    if (!alt) {
      // Eine unterbrochene Ersteinrichtung verfällt automatisch nach 10 Minuten.
      await kv.put(adresse, JSON.stringify({ salz, nachweis, until: Date.now() + 600000 }),
        { expirationTtl: 600 });
    }
    return antwort(200, { seed, neu: !alt?.version }, "");
  } finally { belegt.delete(adresse); }
}

const verwendet = new Map(), zugriffe = new Map();
let minute = -1;
export async function onRequest({ request, env }) {
  const url = new URL(request.url), h = request.headers;
  const lokal = ["localhost", "127.0.0.1", "[::1]"].includes(url.hostname);
  if (url.pathname !== "/api/gitarre-google" || url.search) return antwort(404);
  if (request.method !== "POST") return antwort(405);
  if ((!lokal && url.origin !== "https://abannews.com") || h.get("Origin") !== url.origin ||
      (h.has("Sec-Fetch-Site") && h.get("Sec-Fetch-Site") !== "same-origin")) return antwort(403);
  if (h.get("Content-Type") !== "application/json" || h.has("Content-Encoding")) return antwort(415);
  if (!env.RIFT_KV) return antwort(503);
  try {
    const jetzt = Date.now(), m = Math.floor(jetzt / 60000);
    if (m !== minute) { zugriffe.clear(); minute = m; }
    const ip = await hash(m + "/" + (h.get("CF-Connecting-IP") || "lokal"));
    if (zugriffe.size >= 4096 || zugriffe.set(ip, (zugriffe.get(ip) || 0) + 1).get(ip) > 40) return antwort(429);
    const body = await lesen(request);
    const clientId = (env.GOOGLE_WEB_CLIENT_ID || (lokal ? "" : WEB_ID)).trim();
    const bereit = /^[0-9]+-[a-zA-Z0-9_-]+\.apps\.googleusercontent\.com$/.test(clientId);
    if (body?.action === "status" && Object.keys(body).length === 1) return antwort(200, { bereit });
    if (!bereit) return antwort(503, { grund: "einrichtung" });
    if (body?.action === "start" && Object.keys(body).length === 1) {
      const wert = zufall();
      const nonce = (await hash(wert)).slice(0, 32);
      return antwort(200, { clientId, nonce }, wert);
    }
    if (body?.action !== "login" || typeof body.credential !== "string" || Object.keys(body).length !== 2) return antwort(400);
    const wert = (h.get("Cookie") || "").split(/;\s*/).find(t => t.startsWith(COOKIE + "="))?.slice(COOKIE.length + 1);
    if (!code(wert)) return antwort(401, {}, "");
    const nonce = (await hash(wert)).slice(0, 32);
    for (const [n, bis] of verwendet) if (bis < jetzt) verwendet.delete(n);
    if (verwendet.has(nonce)) return antwort(401, {}, "");
    if (verwendet.size >= 4096) return antwort(429);
    verwendet.set(nonce, jetzt + 600000);
    const sub = await pruefeGoogle(body.credential, clientId, nonce);
    return sub ? await anmelden(env.RIFT_KV, sub) : antwort(401, {}, "");
  } catch { return antwort(503, {}, ""); }
}
