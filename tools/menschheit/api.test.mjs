// node --test tools/menschheit/api.test.mjs — ausschließlich lokales Test-KV
import test from "node:test";
import assert from "node:assert/strict";
import { randomBytes } from "node:crypto";
import { onRequest } from "../../functions/api/menschheit.js";

const origin = "https://spiel.test";
const code = () => randomBytes(32).toString("hex");
const blob = (n = 256) => randomBytes(n).toString("base64");
const read = key => ({ action: "read", key });
const create = (key, data = blob()) => ({ action: "create", key, data });
const save = (key, version, data = blob()) => ({ action: "save", key, version, data });
const remove = (key, version) => ({ action: "delete", key, version });

let num = 0;
function spiel() {
  const ip = "192.0.2." + ++num;
  const db = new Map();
  const kv = {
    async put(k, v) { db.set(k, v); },
    async get(k) { return db.get(k) ?? null; },
    async delete(k) { db.delete(k); }
  };
  const call = async (data, status, { method = "POST", headers = {}, env = { RIFT_KV: kv } } = {}) => {
    const body = method !== "POST" ? undefined : typeof data === "string" || data instanceof ReadableStream
      ? data : JSON.stringify(data);
    const request = new Request(origin + "/api/menschheit", {
      method, duplex: "half", body,
      headers: { Origin: origin, "Content-Type": "application/json", "CF-Connecting-IP": ip, ...headers }
    });
    const response = await onRequest({ request, env });
    const result = await response.json();
    assert.equal(response.status, status, result.reason);
    assert.equal(result.ok, status === 200);
    assert.equal(response.headers.get("Cache-Control"), "no-store");
    if (status === 429) assert.ok(+response.headers.get("Retry-After") > 0);
    return result;
  };
  return { call, kv, db };
}

test("Ein Stand je Inhaber, getrennt von Rift. Neuladen, Version, Konflikt und Löschen", async t => {
  let now = Date.now();
  t.mock.method(Date, "now", () => now);
  const { db, call } = spiel(), key = code(), one = blob(), two = blob();
  await call(read(key), 404);
  assert.deepEqual(await call(create(key, one), 200), { ok: true, version: 1 });
  const [address] = db.keys();
  assert.match(address, /^menschheit:save:v1:[a-f0-9]{64}$/);
  assert.ok(!address.includes(key) && !db.get(address).includes(key));
  assert.deepEqual(JSON.parse(db.get(address)), { version: 1, data: one });
  const rift = address.replace("menschheit:", "rr:");
  db.set(rift, "anderes Spiel");
  await call(create(key), 409);
  await call(read(code()), 404);
  await call(save(code(), 1), 404);
  await call(remove(code(), 1), 404);
  await call(save(key, 1), 429);
  now += 1100;
  assert.deepEqual(await call(save(key, 1, two), 200), { ok: true, version: 2 });
  now += 1100;
  await call(save(key, 1), 409);
  await call(remove(key, 1), 409);
  assert.deepEqual(await call(read(key), 200), { ok: true, version: 2, data: two });
  assert.deepEqual(await call(remove(key, 2), 200), { ok: true });
  await call(read(key), 404);
  assert.deepEqual([...db], [[rift, "anderes Spiel"]]);
});

test("3 MiB verschlüsselt passen exakt. Größere und gestückelte Eingaben werden abgewiesen", async () => {
  const { call, db } = spiel(), key = code(), data = blob(3 * 1024 * 1024);
  assert.equal(data.length, 4 * 1024 * 1024);
  await call(create(key, data), 200);
  assert.equal((await call(read(key), 200)).data, data);
  await call(create(code(), data + "abcd"), 413);
  await call(create(code()), 413, { headers: { "Content-Length": "9999999" } });
  const stream = new ReadableStream({
    start(c) { c.enqueue(new Uint8Array(data.length)); c.enqueue(new Uint8Array(257)); c.close(); }
  });
  await call(stream, 413);
  assert.equal(db.size, 1);
});

test("Nur same-origin POST mit eigenem Schema und gültigem Base64 zugelassen", async () => {
  const { call, db } = spiel(), key = code();
  await call(null, 405, { method: "GET" });
  for (const headers of [{ Origin: "null" }, { Origin: "https://fremd.test" }, { "Sec-Fetch-Site": "same-site" }]) {
    await call(read(key), 403, { headers });
  }
  for (const headers of [{ "Content-Type": "text/plain" }, { "Content-Encoding": "gzip" }]) {
    await call(read(key), 415, { headers });
  }
  for (const bad of ["{", null, [], 1, read(key.slice(1)), read("x".repeat(64)), read([key]),
    { ...read(key), name: "Beispiel" }, { ...read(key), action: "list" }, remove(key, 0), save(key, 2.5),
    save(key, "1"), create(key, "Klartext"), create(key, "!".repeat(40)), create(key, "A".repeat(36) + "AB=="),
    create(key, "AAAA".repeat(10) + "A"), create(key, "AA==" + "AAAA".repeat(10))]) await call(bad, 400);
  assert.equal(db.size, 0);
});

test("Defekte Daten und fehlender Speicher erzeugen keinen falschen Erfolg", async () => {
  const { call, kv, db } = spiel(), key = code();
  await call(read(key), 503, { env: {} });
  await call(create(key), 200);
  const [address] = db.keys();
  for (const bad of ["{", "null", JSON.stringify({ version: 1, data: "" })]) {
    db.set(address, bad);
    await call(read(key), 503);
    await call(save(key, 1), 503);
    assert.equal(db.get(address), bad);
  }
  kv.get = async () => { throw Object.assign(new Error("Speicher"), { status: 429 }); };
  await call(read(key), 429);
});

test("Im selben Worker wird nur eine gleichzeitige Erstanlage angenommen", async () => {
  const { call, kv, db } = spiel(), key = code();
  const { promise, resolve } = Promise.withResolvers();
  const start = Promise.withResolvers();
  kv.get = async () => { start.resolve(); await promise; return null; };
  const first = call(create(key), 200);
  await start.promise;
  try { await call(create(key), 409); } finally { resolve(); }
  await first;
  assert.equal(db.size, 1);
});

test("Zu viele neue Speicher pro Minute werden vor dem Schreiben begrenzt", async t => {
  const now = Date.now();
  t.mock.method(Date, "now", () => now);
  const { call, db } = spiel();
  for (let i = 0; i < 4; i++) await call(create(code()), 200);
  await call(create(code()), 429);
  assert.equal(db.size, 4);
});
