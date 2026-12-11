// Stripe-Webhook (inaktiv bis STRIPE_WEBHOOK_SECRET gesetzt ist): Signatur, Doppelzustellung, Abgleich. Nur Attrappen, keine Netzaufrufe.
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { pathToFileURL, fileURLToPath } from 'node:url';
import path from 'node:path';
const here = path.dirname(fileURLToPath(import.meta.url));
const tmp = mkdtempSync(path.join(tmpdir(), 'whk-'));
const H = await import(pathToFileURL(path.join(here, '_helfer.mjs')).href);
const src = readFileSync(path.join(here, 'api', 'stripe-webhook.js'), 'utf8').replace('"../_helfer.mjs"', JSON.stringify(pathToFileURL(path.join(here, '_helfer.mjs')).href));
const f = path.join(tmp, 'stripe-webhook.mjs'); writeFileSync(f, src);
const W = await import(pathToFileURL(f).href);
let checks = 0; const ok = (c, m) => { assert.ok(c, m); checks++; };

function kv() { const m = new Map(); return { m, get: async (k) => m.has(k) ? m.get(k) : null, put: async (k, v) => { m.set(k, String(v)); }, delete: async (k) => { m.delete(k); } }; }
const SECRET = 'whsec_test';
const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('');
async function sign(body, t = Math.floor(Date.now() / 1000), secret = SECRET) {
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return `t=${t},v1=${hex(await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(`${t}.${body}`)))}`;
}
let stripeCalls = [], telegramCalls = [], stripeAntwort = [200, { id: 'sub_1', status: 'past_due', items: { data: [{ price: { lookup_key: 'ki_helfer_pro_monat' } }] } }];
globalThis.fetch = async (url, o = {}) => {
  url = String(url);
  if (url.startsWith('https://api.telegram.org/')) { telegramCalls.push(JSON.parse(o.body).text); return new Response('{}'); }
  assert.ok(url.startsWith('https://api.stripe.com/v1/subscriptions/'), url); stripeCalls.push(url);
  if (stripeAntwort === 'netz') throw new Error('netz');
  return new Response(JSON.stringify(stripeAntwort[1]), { status: stripeAntwort[0] });
};
const mk = async (extra = {}) => {
  const env = { HELFER_KV: kv(), STRIPE_API_KEY: 'sk_demo', STRIPE_WEBHOOK_SECRET: SECRET, TELEGRAM_BOT_TOKEN: 't', TELEGRAM_CHAT_ID: '1', ...extra };
  await H.kontoSchreiben(env, { kunde: 'cus_1', abo: 'sub_1', plan: 'starter', status: 'active', aboStand: Date.now(), tokHash: 'h', profil: {}, nutzung: { monat: '2026-12', n: 0 } });
  return env;
};
const ereignis = (o = {}) => JSON.stringify({ id: 'evt_1', type: 'customer.subscription.updated', data: { object: { id: 'sub_1', customer: 'cus_1', status: 'past_due' } }, ...o });
const post = (env, body, kopf) => W.onRequestPost({ env, request: new Request('https://x/api/stripe-webhook', { method: 'POST', body, headers: kopf === undefined ? {} : { 'Stripe-Signature': kopf } }) });
const reset = () => { stripeCalls = []; telegramCalls = []; stripeAntwort = [200, { id: 'sub_1', status: 'past_due', items: { data: [{ price: { lookup_key: 'ki_helfer_pro_monat' } }] } }]; };

// Ohne Secret: 503, nichts geschieht
{ reset(); const env = await mk({ STRIPE_WEBHOOK_SECRET: '' }); const b = ereignis(); const r = await post(env, b, await sign(b));
  ok(r.status === 503 && stripeCalls.length === 0 && (await H.kontoLesen(env, 'cus_1')).status === 'active', 'ohne Secret 503'); }
// Signatur: fehlt, falsch, fremdes Secret, verändert, zu alt, zu neu, kaputtes t
// HMAC-Erzeugung ist asynchron. Ein Sekundenwechsel darf aus +301 nicht
// zwischen Erzeugen und Prüfen die erlaubten +300 Sekunden machen.
const echteZeit = Date.now, pruefzeit = echteZeit();
try {
Date.now = () => pruefzeit;
for (const [name, mach] of [
  ['fehlt', async () => undefined], ['Müll', async () => 'abc'], ['fremdes Secret', async (b) => sign(b, undefined, 'whsec_anders')],
  ['veraltet', async (b) => sign(b, Math.floor(Date.now() / 1000) - 301)], ['aus der Zukunft', async (b) => sign(b, Math.floor(Date.now() / 1000) + 301)],
  ['ohne v1', async () => 't=' + Math.floor(Date.now() / 1000)], ['v1 leer', async () => 't=' + Math.floor(Date.now() / 1000) + ',v1='],
]) { reset(); const env = await mk(); const b = ereignis(); const r = await post(env, b, await mach(b));
  ok(r.status === 400 && stripeCalls.length === 0 && (await H.kontoLesen(env, 'cus_1')).status === 'active', 'Signatur ' + name + ' -> 400, nichts geändert'); }
} finally { Date.now = echteZeit; }
// Beide Grenzen mit expliziter Prüfzeit, unabhängig von der laufenden Uhr.
for (const [abstand, erwartet] of [[-301, false], [-300, true], [300, true], [301, false]]) {
  const jetztS = Math.floor(pruefzeit / 1000), b = ereignis();
  ok(await W.signaturPruefen(SECRET, await sign(b, jetztS + abstand), b, jetztS) === erwartet,
    'Signaturabstand ' + abstand + ' Sekunden: ' + (erwartet ? 'innerhalb' : 'ausserhalb') + ' der Toleranz');
}
{ reset(); const env = await mk(); const b = ereignis(); const k = await sign(b); const r = await post(env, b.replace('past_due', 'canceled'), k);
  ok(r.status === 400 && stripeCalls.length === 0, 'verändertes Ereignis -> 400'); }
// Ein Anfang der richtigen Signatur genügt nicht (Längenprüfung)
{ reset(); const env = await mk(); const b = ereignis(); const k = (await sign(b)).replace(/v1=([0-9a-f]{12})[0-9a-f]+/, 'v1=$1'); const r = await post(env, b, k);
  ok(r.status === 400 && stripeCalls.length === 0 && (await H.kontoLesen(env, 'cus_1')).status === 'active', 'abgeschnittene Signatur -> 400'); }
// Eine gültige unter mehreren v1 genügt
{ reset(); const env = await mk(); const b = ereignis(); const k = (await sign(b)) + ',v1=00'; const r = await post(env, b, k);
  ok(r.status === 200 && (await H.kontoLesen(env, 'cus_1')).status === 'past_due', 'mehrere v1: gültige zählt'); }
// Unbekannter Typ und kaputtes JSON
{ reset(); const env = await mk(); const b = ereignis({ type: 'invoice.paid' }); const r = await post(env, b, await sign(b)); const j = await r.json();
  ok(r.status === 200 && j.ignoriert && stripeCalls.length === 0 && !env.HELFER_KV.m.has('evt:evt_1'), 'anderer Typ ignoriert'); }
{ reset(); const env = await mk(); const b = '{kaputt'; const r = await post(env, b, await sign(b)); ok(r.status === 400, 'kaputtes JSON -> 400'); }
{ reset(); const env = await mk(); const b = JSON.stringify({ type: 'customer.subscription.updated', data: {} }); const r = await post(env, b, await sign(b)); ok((await r.json()).ignoriert && stripeCalls.length === 0, 'ohne Ereignis-ID ignoriert'); }
// Abgleich: frisch von Stripe lesen, Plan und Status übernehmen, genau eine Meldung
{ reset(); const env = await mk(); const b = ereignis(); const r = await post(env, b, await sign(b)); const k = await H.kontoLesen(env, 'cus_1');
  ok(r.status === 200 && stripeCalls.length === 1 && k.status === 'past_due' && k.plan === 'pro', 'Status und Plan aus Stripe');
  ok(telegramCalls.length === 1 && /active auf past_due|von active auf past_due/.test(telegramCalls[0]) && !/cus_1|sub_1/.test(telegramCalls[0]), 'eine Meldung ohne Kennungen');
  ok(env.HELFER_KV.m.has('evt:evt_1'), 'Ereignis-Marke gesetzt');
  // Doppelzustellung
  const r2 = await post(env, b, await sign(b)); const j2 = await r2.json();
  ok(r2.status === 200 && j2.doppelt && stripeCalls.length === 1 && telegramCalls.length === 1, 'Doppelzustellung tut nichts'); }
// Der Nutzlast wird nicht getraut: Stripe sagt active, Nutzlast past_due
{ reset(); stripeAntwort = [200, { id: 'sub_1', status: 'active', items: { data: [{ price: { lookup_key: 'ki_helfer_starter_monat' } }] } }];
  const env = await mk(); const b = ereignis(); await post(env, b, await sign(b)); const k = await H.kontoLesen(env, 'cus_1');
  ok(k.status === 'active' && k.plan === 'starter' && telegramCalls.length === 0, 'Stripe-Stand gilt, nicht die Nutzlast'); }
// Unbekannter Kunde / anderes Abo: nichts abfragen, Marke setzen
{ reset(); const env = await mk(); const b = ereignis({ data: { object: { id: 'sub_1', customer: 'cus_fremd', status: 'canceled' } } }); const r = await post(env, b, await sign(b));
  ok(r.status === 200 && stripeCalls.length === 0 && env.HELFER_KV.m.has('evt:evt_1') && (await H.kontoLesen(env, 'cus_1')).status === 'active', 'unbekannter Kunde'); }
{ reset(); const env = await mk(); const b = ereignis({ data: { object: { id: 'sub_zweit', customer: 'cus_1', status: 'canceled' } } }); const r = await post(env, b, await sign(b));
  ok(r.status === 200 && stripeCalls.length === 0 && (await H.kontoLesen(env, 'cus_1')).status === 'active', 'anderes Abo desselben Kunden'); }
// Stripe nicht erreichbar oder Fehler: 500, keine Marke, Konto unverändert -> Stripe stellt erneut zu
for (const [name, a] of [['Netzfehler', 'netz'], ['HTTP 500', [500, {}]], ['Antwort ohne Status', [200, {}]]]) {
  reset(); stripeAntwort = a; const env = await mk(); const b = ereignis(); const r = await post(env, b, await sign(b));
  ok(r.status === 500 && !env.HELFER_KV.m.has('evt:evt_1') && (await H.kontoLesen(env, 'cus_1')).status === 'active', 'Stripe ' + name + ' -> 500 ohne Marke'); }
// Abo bei Stripe gelöscht (404): gekündigt
{ reset(); stripeAntwort = [404, {}]; const env = await mk(); const b = ereignis({ type: 'customer.subscription.deleted' }); const r = await post(env, b, await sign(b));
  ok(r.status === 200 && (await H.kontoLesen(env, 'cus_1')).status === 'canceled' && env.HELFER_KV.m.has('evt:evt_1'), '404 -> canceled'); }
// Zu grosser Rumpf
{ reset(); const env = await mk(); const b = ereignis() + ' '.repeat(200001); const r = await post(env, b, await sign(b)); ok(r.status === 400 && stripeCalls.length === 0, 'zu gross -> 400'); }
console.log('ok Pruefungen Stripe-Webhook: ' + checks);
