import assert from 'node:assert/strict'; import fs from 'node:fs'; import os from 'node:os';
import { baueStand, pushe, schwaerze, BOTS, ZWEIG, PFAD, MAXTAGE } from './dashboard_push.mjs';
const d = fs.mkdtempSync(os.tmpdir() + '/dp-');
const hist = Array.from({ length: 200 }, (_, i) => ({ date: 'd' + i, equity: 1000 + i, reason: 'x'.repeat(400) }));
fs.writeFileSync(d + '/ledger-korb.json', JSON.stringify({ start: 1000, cash: 5, hold: { ETHUSDT: 1 }, trades: 3, fees: 2, history: hist, geheim: 'nein' }));
fs.writeFileSync(d + '/ledger-btc-trend.json', JSON.stringify({ start: 1000, cash: 0, btc: 0.1, trades: 1, fees: 1, history: [] }));
fs.writeFileSync(d + '/steuerung.json', JSON.stringify({ pausiert: ['korb'], reset: { bot: 'x' } }));
const s = baueStand(d, Date.parse('2026-11-29T12:00:00Z'));
assert.equal(s.stand, '2026-11-29T12:00:00.000Z'); assert.deepEqual(Object.keys(s.ledgers).sort(), ['btc-trend', 'korb']);
assert.equal(s.ledgers.korb.history.length, MAXTAGE); assert.equal(s.ledgers.korb.history.at(-1).date, 'd199', 'neueste Tage bleiben');
assert.equal(s.ledgers.korb.history[0].reason.length, 160); assert.ok(!('geheim' in s.ledgers.korb), 'nur bekannte Felder'); assert.deepEqual(s.pausiert, ['korb']); assert.ok(!('reset' in s));
assert.equal(s.paperOnly, true); assert.equal(s.ledgers.korb.start, 1000); assert.equal(s.ledgers.korb.cash, 5); assert.equal(s.ledgers['btc-trend'].btc, 0.1);
assert.equal(schwaerze('Fehler abc123 und abc123', 'abc123'), 'Fehler *** und ***');
// Netzablauf mit Attrappe
function attrappe(zustand) { const log = []; const f = async (url, o) => { const m = o.method, p = url.replace('https://api.github.com/repos/R', ''); log.push(m + ' ' + p);
  assert.equal(o.headers.authorization, 'Bearer TOK');
  const R = (s, j) => ({ status: s, json: async () => j });
  if (m === 'GET' && p === `/git/ref/heads/${ZWEIG}`) return zustand.zweig ? R(200, { object: { sha: 'z' } }) : R(404, {});
  if (m === 'GET' && p === '/git/ref/heads/main') return R(200, { object: { sha: 'mainsha' } });
  if (m === 'POST' && p === '/git/refs') { const b = JSON.parse(o.body); assert.equal(b.sha, 'mainsha'); assert.equal(b.ref, 'refs/heads/' + ZWEIG); zustand.zweig = true; return R(201, {}); }
  if (m === 'GET' && p.startsWith(`/contents/${PFAD}`)) { assert.ok(p.endsWith('?ref=' + ZWEIG)); return zustand.datei ? R(200, { sha: 'dsha' }) : R(404, {}); }
  if (m === 'PUT' && p === `/contents/${PFAD}`) { const b = JSON.parse(o.body); assert.equal(b.branch, ZWEIG); if (zustand.datei) assert.equal(b.sha, 'dsha'); else assert.ok(!('sha' in b)); assert.equal(JSON.parse(Buffer.from(b.content, 'base64')).paperOnly, true); zustand.datei = true; return R(zustand.neu ? 200 : 201, {}); }
  throw Error('unerwartet ' + m + ' ' + p); }; return { f, log }; }
let z = { zweig: false, datei: false }, a = attrappe(z);
assert.equal(await pushe(s, { token: 'TOK', repo: 'R', fetchFn: a.f }), 201); assert.ok(a.log.includes('POST /git/refs'), 'Zweig angelegt');
z.neu = true; a = attrappe(z); assert.equal(await pushe(s, { token: 'TOK', repo: 'R', fetchFn: a.f }), 200); assert.ok(!a.log.some(l => l.startsWith('POST')), 'zweiter Lauf legt nichts an');
// unveraendert: nichts schreiben; nach 6 Stunden trotzdem
const alt = { ...s, stand: '2026-11-29T10:00:00.000Z' }; const mitInhalt = (st) => attrappe({ zweig: true, datei: true, neu: true }); 
const f2 = async (u, o) => { if (o.method === 'GET' && u.includes('/contents/')) return { status: 200, json: async () => ({ sha: 'dsha', content: Buffer.from(JSON.stringify(alt)).toString('base64') }) }; if (o.method === 'PUT') return { status: 200, json: async () => ({}) }; return { status: 200, json: async () => ({ object: { sha: 'z' } }) }; };
assert.equal(await pushe(s, { token: 'TOK', repo: 'R', fetchFn: f2 }), 'unveraendert');
assert.equal(await pushe({ ...s, stand: '2026-11-29T17:00:00.000Z' }, { token: 'TOK', repo: 'R', fetchFn: f2 }), 200, 'nach 6 Stunden wieder schreiben');
assert.equal(await pushe({ ...s, pausiert: [] }, { token: 'TOK', repo: 'R', fetchFn: f2 }), 200, 'Aenderung wird geschrieben');
await assert.rejects(pushe(s, { token: 'TOK', repo: 'R', fetchFn: async () => ({ status: 401, json: async () => ({}) }) }), /HTTP 401/);
await assert.rejects(pushe(s, { token: 'TOK', repo: 'R', fetchFn: async (u, o) => o.method === 'PUT' ? { status: 403, json: async () => ({}) } : attrappe({ zweig: true, datei: false }).f(u, o) }), /Schreiben fehlgeschlagen: HTTP 403/);
console.log('ok Pruefungen Dashboard-Push');
