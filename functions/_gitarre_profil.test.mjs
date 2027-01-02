// Lokale Prüfung mit synthetischen Daten. Kein Netz und kein echter Speicher.
import test from "node:test";
import assert from "node:assert/strict";
import { onRequest } from "./api/gitarre-profil.js";

const url = "https://studio.example/api/gitarre-profil";
const key = "a".repeat(64), tag = "1".repeat(32), next = "2".repeat(32);
const data = btoa("n".repeat(50)), changed = btoa("b".repeat(53));
const create = { action: "create", key, data, tag };
const read = { action: "read", key };
const save = { action: "save", key, version: 1, previous: tag, tag: next, data: changed };
const remove = { action: "delete", key, version: 2, previous: next };
const invite = { action: "invite", key, data };
const join = { action: "join", key };
const cancel = { action: "cancel", key };

function mock() {
  const values = new Map(), ttl = new Map(), reads = [];
  return {
    values, ttl, reads,
    async list({ prefix, limit }) {
      return { keys: [...values.keys()].filter(k => k.startsWith(prefix)).slice(0, limit).map(name => ({ name })) };
    },
    async get(k) { reads.push(k); return values.get(k) ?? null; },
    async put(k, v, opts) { ttl.set(k, opts.expirationTtl); values.set(k, v); },
    async delete(k) { values.delete(k); }
  };
}

async function send(kv, body, expected = 200, opts = {}) {
  const headers = {
    Origin: new URL(opts.url || url).origin,
    "Content-Type": "application/json",
    "CF-Connecting-IP": "192.0.2.1",
    ...opts.headers
  };
  const method = opts.method || "POST";
  const request = new Request(opts.url || url, {
    method, headers,
    body: method === "GET" ? undefined : typeof body === "string" ? body : JSON.stringify(body)
  });
  const result = await onRequest({ request, env: { RIFT_KV: kv } });
  const value = await result.json();
  assert.equal(result.status, expected, JSON.stringify(value));
  assert.equal(result.headers.get("Cache-Control"), "no-store");
  assert.match(result.headers.get("Content-Type"), /^application\/json/);
  assert.equal(value.ok, expected === 200);
  if (expected !== 200) {
    assert.deepEqual(Object.keys(value).sort(), ["ok", "reason"]);
    if (expected === 429) assert.ok(Number(result.headers.get("Retry-After")) >= 1);
  }
  return value;
}

// Je Test eine neue Adresse. Die Sperren der Function leben über Anfragen hinweg.
function clock(t) {
  let now = Math.floor(Date.now() / 60000) * 60000 + 1000;
  t.mock.method(Date, "now", () => now);
  return seconds => { now += seconds * 1000; };
}

test("Anlegen, Versionsprüfung, Wiederholung, fremder Stand und Löschen", async t => {
  const kv = mock(), advance = clock(t);
  const one = { ok: true, version: 1, tag };
  assert.deepEqual(await send(kv, create), one);
  assert.deepEqual(kv.reads, []);
  const [address] = kv.values.keys();
  assert.match(address, /^daniel:profil:v1:[\da-f]{64}$/);
  assert.ok(!address.includes(key));
  assert.ok(!kv.values.get(address).includes(key));
  assert.equal(kv.ttl.get(address), 180 * 86400);
  assert.deepEqual(await send(kv, create), one);
  assert.deepEqual(await send(kv, read), { ...one, data });
  await send(kv, { ...create, data: changed }, 409);
  await send(kv, { ...save, previous: "9".repeat(32) }, 409);
  await send(kv, save, 429);
  advance(2);
  const two = { ok: true, version: 2, tag: next };
  assert.deepEqual(await send(kv, save), two);
  assert.deepEqual(await send(kv, save), two);
  assert.deepEqual(await send(kv, read), { ...two, data: changed });
  await send(kv, { ...save, data }, 409);
  await send(kv, { ...save, tag: "9".repeat(32) }, 409);
  await send(kv, { ...remove, version: 1 }, 409);
  await send(kv, { ...remove, previous: tag }, 409);
  advance(2);
  assert.deepEqual(await send(kv, remove), { ok: true });
  assert.equal(kv.values.size, 0);
  for (const command of [read, save, remove]) await send(kv, command, 404);
});

test("Einladungen sind getrennt, widerrufbar und verfallen selbst bei alten KV-Antworten", async t => {
  const advance = clock(t), kv = mock(), key = "b".repeat(64);
  const request = (o, status) => send(kv, { ...o, key }, status);
  assert.deepEqual(await request(invite), { ok: true });
  assert.deepEqual(kv.reads, []);
  const [address] = kv.values.keys();
  assert.match(address, /^daniel:einladung:v1:[\da-f]{64}$/);
  assert.equal(kv.ttl.get(address), 600);
  await request(read, 404);
  await request(create);
  assert.equal(kv.values.size, 2);
  for (let i = 0; i < 2; i++) assert.deepEqual(await request(join), { ok: true, data });
  advance(2);
  await request(cancel);
  await request(join, 404);
  assert.equal(kv.values.size, 1);
  advance(2);
  await request(invite);
  advance(600);
  await request(join, 404);
  await request(read);
  advance(180 * 86400);
  await request(read, 404);
  await request(save, 404);
});

test("Paralleles Schreiben im selben Worker verliert keinen Stand", async () => {
  const kv = mock(), key = "c".repeat(64);
  let resume, entered;
  const pending = new Promise(ok => { resume = ok; });
  const busy = new Promise(ok => { entered = ok; });
  const put = kv.put;
  kv.put = async (...args) => { entered(); await pending; return put(...args); };
  const writing = send(kv, { ...create, key });
  await busy;
  await send(kv, { ...create, key, data: changed }, 429);
  resume();
  await writing;
  assert.equal((await send(kv, { ...read, key })).data, data);
});

test("JSON-Anfragen von der eigenen HTTPS-Seite und lokale Tests", async () => {
  const kv = mock();
  await send(kv, read, 405, { method: "GET" });
  await send(kv, read, 404, { url: url + "?x=1" });
  await send(kv, read, 404, { url: url + "/abc" });
  await send(kv, read, 403, { url: url.replace("https:", "http:") });
  await send(kv, read, 403, { headers: { Origin: "https://fremd.example" } });
  await send(kv, read, 403, { headers: { "Sec-Fetch-Site": "cross-site" } });
  await send(kv, read, 415, { headers: { "Content-Type": "text/plain" } });
  await send(kv, read, 415, { headers: { "Content-Encoding": "gzip" } });
  await send(kv, read, 413, { headers: { "Content-Length": "80000" } });
  assert.deepEqual(kv.reads, []);
  await send(kv, read, 404, { url: "http://127.0.0.1:7890/api/gitarre-profil" });
  assert.equal(kv.reads.length, 1);
});

test("Grenzen von Nutzdaten, Version, Kennung und Anfrage", async () => {
  const kv = mock();
  for (const bad of [
    "{", null, [], { action: "fehlend", key }, { ...read, key: key.toUpperCase() },
    { ...read, key: "a" }, { ...read, profilname: "fremd" }, { ...save, version: 0 },
    { ...save, version: 1.5 }, { ...save, tag }, { ...save, previous: "a" },
    { ...create, tag: "abc" }, { ...invite, data: "a".repeat(39) }, { ...create, data: btoa("a".repeat(28)) },
    { ...create, data: "a".repeat(40) + "====" }, { ...invite, data: "a".repeat(38) + "B=" },
    { ...create, data: "!".repeat(48) }, { ...join, data }, { ...remove, data }
  ]) await send(kv, bad, 400);
  await send(kv, { ...create, data: "a".repeat(49156) }, 413);
  await send(kv, { ...invite, data: "a".repeat(516) }, 413);
  await send(kv, "a".repeat(50177), 413);
  assert.equal(kv.values.size, 0);
  await send(kv, { ...create, key: "d".repeat(64), data: "a".repeat(49152) });
  await send(kv, { ...invite, key: "e".repeat(64), data: "b".repeat(512) });
});

test("Speicherfehler, Drosselung und Einladungsbudget", async t => {
  clock(t);
  await send(undefined, read, 503);
  await send({ get() { throw Error("interne Ursache"); } }, read, 503);
  await send({ get() { return "kaputt"; } }, read, 503);
  await send({ get() { throw Object.assign(Error("zu viel"), { status: 429 }); } }, read, 429);
  const kv = mock(), opts = { headers: { "CF-Connecting-IP": "192.0.2.2" } };
  for (let n = 0; n < 24; n++) await send(kv, join, 404, opts);
  await send(kv, join, 429, opts);
  assert.equal(kv.reads.length, 24);
});
