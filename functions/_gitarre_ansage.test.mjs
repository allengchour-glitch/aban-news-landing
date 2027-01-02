// Rein lokaler Test. KV und ElevenLabs sind Attrappen.
import assert from "node:assert/strict";
import { onRequestGet, onRequestPost } from "./api/gitarre-ansage.js";
import { sprechtext, STIMME_IP, STIMME_TAG } from "./api/gitarre-frage.js";
import { texte } from "./_gitarre_sprache.mjs";

const origin = "https://abannews.com";
const id = "jetzt", text = texte[id], ip = "192.0.2.55";
assert.ok(text);
let n = 0;
const gleich = (a, b) => { assert.deepEqual(a, b); n++; };
const daten = new Map();
const kv = {
  get: async k => daten.get(k)?.wert ?? null,
  put: async (k, wert, optionen) => { daten.set(k, { wert, optionen }); }
};
const env = { HELFER_KV: kv, ELEVENLABS_API_KEY: "lokale-attrappe" };
function post(body = { id }, header = {}, umgebung = env) {
  const request = new Request(origin + "/api/gitarre-ansage", {
    method: "POST", body: typeof body === "string" ? body : JSON.stringify(body),
    headers: { "Content-Type": "application/json; charset=utf-8", Origin: origin,
      "CF-Connecting-IP": ip, ...header }
  });
  return onRequestPost({ request, env: umgebung });
}
const original = globalThis.fetch;
let aufrufe = 0, stoerung = false;
globalThis.fetch = async (url, init) => {
  aufrufe++;
  gleich(new URL(url).origin, "https://api.elevenlabs.io");
  gleich(init.redirect, "manual");
  const satz = JSON.parse(init.body).text;
  assert.ok(satz === sprechtext(text) || satz === sprechtext(texte.einsatz));
  if (stoerung) return new Response("interner Fehler", { status: 429 });
  await new Promise(resolve => setTimeout(resolve, 10));
  return Response.json({
    audio_base64: "SUQz",
    alignment: { characters: ["a"], character_start_times_seconds: [0], character_end_times_seconds: [.1] }
  });
};

try {
  gleich(await onRequestGet({ env }).json(), { ok: true, bereit: true });
  gleich(await onRequestGet({ env: { HELFER_KV: kv } }).json(), { ok: true, bereit: false });
  gleich((await post({ id }, { Origin: "https://fremd.test" })).status, 403);
  gleich((await post({ id }, { "Sec-Fetch-Site": "same-site" })).status, 403);
  gleich((await post({ id }, { "Content-Type": "text/plain" })).status, 415);
  gleich((await post({ id }, { "Content-Encoding": "gzip" })).status, 415);
  gleich((await post({ id: "a".repeat(260) })).status, 413);
  gleich((await post({ id }, { "Content-Length": "512" })).status, 413);
  for (const body of ["{", null, {}, { id, text: "Frei" }, { id: ["jetzt"] }, { id: "__proto__" },
                      { id: "constructor" }, { id: "kein-satz" }]) {
    gleich((await post(body)).status, 400);
  }
  gleich((await post({ id }, {}, { HELFER_KV: kv })).status, 503);
  gleich((await post({ id }, {}, {})).status, 503);
  gleich(aufrufe, 0);
  gleich(daten.size, 0);

  const tag = new Date().toISOString().slice(0, 10);
  const geraet = `gitstimme:${ip}:${tag}`, alle = `gitstimme:alle:${tag}`;
  for (const [key, maximum] of [[geraet, STIMME_IP], [alle, STIMME_TAG]]) {
    await kv.put(key, String(maximum));
    gleich((await post()).status, 429);
    gleich(aufrufe, 0);
    daten.clear();
  }
  stoerung = true;
  gleich(await (await post()).json(), { ok: false });
  gleich(aufrufe, 1);
  gleich(daten.size, 2); // nur die beiden Zähler
  daten.clear();
  stoerung = false;
  const [a, b] = await Promise.all([post(), post()]);
  gleich(aufrufe, 2);
  const ergebnis = await a.json();
  gleich(ergebnis.ok, true);
  gleich(ergebnis.stimme.audio, "SUQz");
  assert.ok(ergebnis.stimme.lip);
  gleich(await b.json(), ergebnis);
  gleich(await kv.get(geraet), String(text.length));
  gleich(await kv.get(alle), String(text.length));
  const key = [...daten.keys()].find(k => k.startsWith("gitansage:"));
  assert.ok(key);
  gleich(daten.get(key).optionen, undefined);
  gleich(JSON.parse(await kv.get(key)), ergebnis.stimme);

  // Eine fertige Aufnahme bleibt nach Ausschöpfen des Tagesbudgets verfügbar.
  await kv.put(alle, String(STIMME_TAG));
  gleich(await (await post()).json(), ergebnis);
  gleich(await (await post({ id }, {}, { HELFER_KV: kv })).json(), ergebnis);
  gleich(aufrufe, 2);
  gleich(await kv.get(geraet), String(text.length));

  // Zwei verschiedene Sätze passen einzeln, zusammen übersteigen sie das Budget.
  daten.clear();
  await kv.put(alle, String(STIMME_TAG - Math.max(text.length, texte.einsatz.length)));
  const langsam = { ...env, HELFER_KV: { ...kv, async get(key) {
    const wert = await kv.get(key);
    await new Promise(resolve => setTimeout(resolve, 5));
    return wert;
  } } };
  const antworten = await Promise.all([id, "einsatz"].map(id => post({ id }, {}, langsam)));
  gleich(antworten.map(r => r.status).sort(), [200, 429]);
  gleich(aufrufe, 3);
} finally {
  globalThis.fetch = original;
}
console.log(`${n} ok, 0 Fehler`);
