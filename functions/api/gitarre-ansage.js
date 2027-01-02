// Nur feste Unterrichtssätze. An ElevenLabs gehen weder Mikrofonton noch Eingaben.
import { json, sha } from "../_helfer.mjs";
import { texte } from "../_gitarre_sprache.mjs";
import { stimme, sprechtext, STIMME_IP, STIMME_TAG, zaehlenUm } from "./gitarre-frage.js";

const laufend = new Map();
const limit = 256;
const fehler = status => json({ ok: false }, status);
const eingerichtet = env => Boolean(env.HELFER_KV && env.ELEVENLABS_API_KEY?.trim());

export function onRequestGet({ env }) {
  // Reine Konfigurationsauskunft ohne Testaufnahme oder Guthabenabfrage.
  return json({ ok: true, bereit: eingerichtet(env) });
}

async function lesen(request) {
  if (!request.body) return null;
  const bytes = new Uint8Array(limit);
  let n = 0;
  for await (const teil of request.body) {
    if (n + teil.byteLength > limit) return undefined;
    bytes.set(teil, n);
    n += teil.byteLength;
  }
  return JSON.parse(new TextDecoder().decode(bytes.subarray(0, n)));
}

// Auch verschiedene Sätze können parallel eintreffen. Im selben Worker erst
// die Zähler von «Frag Daniel» fortschreiben, dann die nächste Prüfung beginnen.
// KV bietet über mehrere Standorte hinweg keine atomaren Zähler.
let frei = Promise.resolve();
async function reservieren(env, ip, n) {
  const vorher = frei;
  let weiter;
  frei = new Promise(ok => { weiter = ok; });
  await vorher;
  const tag = new Date().toISOString().slice(0, 10);
  try {
    return await zaehlenUm(env, `gitstimme:${ip}:${tag}`, n, STIMME_IP, 90000) &&
           await zaehlenUm(env, `gitstimme:alle:${tag}`, n, STIMME_TAG, 90000);
  } finally { weiter(); }
}

async function laden(env, key, text, ip) {
  const kv = env.HELFER_KV;
  const clip = await kv.get(key);
  if (clip) return { ton: JSON.parse(clip) };
  if (!eingerichtet(env)) return { status: 503 };
  if (!(await reservieren(env, ip, text.length))) return { status: 429 };
  // Workers unterstützen für Weiterleitungen nur manual oder follow.
  // Niemals Zugangsdaten weiterreichen. stimme() verwirft HTTP 3xx.
  const ton = await stimme(env, text, (url, init) =>
    fetch(url, { ...init, redirect: "manual", signal: AbortSignal.timeout(10000) }));
  if (!ton) return { status: 503 };
  await kv.put(key, JSON.stringify(ton));
  return { ton };
}

export async function onRequestPost({ request, env }) {
  const h = request.headers;
  if (h.get("Origin") !== new URL(request.url).origin ||
      (h.has("Sec-Fetch-Site") && h.get("Sec-Fetch-Site") !== "same-origin")) return fehler(403);
  if (!/^application\/json(?:\s*;\s*charset=(?:utf-8|"utf-8"))?$/i.test(h.get("Content-Type") || "") ||
      !/^identity$/i.test(h.get("Content-Encoding") || "identity")) return fehler(415);
  if (Number(h.get("Content-Length")) > limit) return fehler(413);
  let body;
  try { body = await lesen(request); } catch { return fehler(400); }
  if (body === undefined) return fehler(413);
  if (typeof body?.id !== "string" || Object.keys(body).length !== 1 ||
      !Object.hasOwn(texte, body.id)) return fehler(400);
  if (!env.HELFER_KV) return fehler(503);

  try {
    // Version bei Stimmen- oder Modellwechsel erhöhen. Gleicher Wortlaut teilt
    // eine Aufnahme, auch wenn mehrere Unterrichtsschritte sie benutzen.
    const text = texte[body.id];
    const key = "gitansage:v1:" + await sha(sprechtext(text));
    // Gleichzeitige Anfragen im selben Worker teilen das Ergebnis, nie einen Stream.
    if (!laufend.has(key)) {
      const ip = h.get("CF-Connecting-IP") || "unbekannt";
      laufend.set(key, laden(env, key, text, ip).finally(() => laufend.delete(key)));
    }
    const { ton, status } = await laufend.get(key);
    return ton ? json({ ok: true, stimme: ton }) : fehler(status);
  } catch { return fehler(503); }
}
