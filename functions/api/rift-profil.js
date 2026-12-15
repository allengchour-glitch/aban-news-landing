// POST /api/rift-profil. Der Browser verschlüsselt die Daten vor dem Versand.
// KV sieht nur die abgeleitete Adresse, die Version und den verschlüsselten Inhalt.
const PREFIX = "rr:save:v1:";
const MAX_BYTES = 4608;
const encoder = new TextEncoder();

function json(status, body, headers = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
      ...headers
    }
  });
}
const error = (status, reason, headers) => json(status, { ok: false, reason }, headers);
const limit = seconds => error(429, "rate_limit", { "Retry-After": String(seconds) });

async function hash(text) {
  const bytes = await crypto.subtle.digest("SHA-256", encoder.encode(text));
  return Array.from(new Uint8Array(bytes), n => n.toString(16).padStart(2, "0")).join("");
}

// Nur minutenweise Zähler im aktuellen Worker. Keine IP-Adressen im Speicherstand.
const clients = new Map();
let minute = -1;
async function budget(request) {
  const now = Date.now();
  const slot = Math.floor(now / 60000);
  const id = await hash(slot + ":" + (request.headers.get("CF-Connecting-IP") || "lokal"));
  if (slot > minute) {
    clients.clear();
    minute = slot;
  }
  if (!clients.has(id)) {
    if (clients.size >= 4096) return null;
    clients.set(id, { requests: 0, creates: 0 });
  }
  const entry = clients.get(id);
  return ++entry.requests <= 120 ? entry : null;
}

// Auch bei gestückelten Anfragen wird nie mehr als dieses Limit gepuffert.
async function readBody(request) {
  if (!request.body) return null;
  const reader = request.body.getReader();
  const bytes = new Uint8Array(MAX_BYTES);
  let length = 0;
  try {
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      if (length + value.byteLength > MAX_BYTES) {
        reader.cancel().catch(() => {});
        return undefined;
      }
      bytes.set(value, length);
      length += value.byteLength;
    }
    return JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(bytes.subarray(0, length)));
  } catch {
    return null;
  } finally {
    reader.releaseLock();
  }
}

function ciphertext(data) {
  return typeof data === "string" && data.length >= 48 && data.length <= 4096 &&
    data.length % 4 === 0 && /^[A-Za-z0-9+/]+={0,2}$/.test(data) && btoa(atob(data)) === data;
}
const revision = n => Number.isSafeInteger(n) && n > 0;
function valid(body) {
  if (!body || typeof body !== "object" || Array.isArray(body)) return false;
  const { key, action, data, version } = body;
  if (typeof key !== "string" || !/^[0-9a-f]{64}$/.test(key)) return false;
  const fields = Object.keys(body).length;
  switch (action) {
    case "read": return fields === 2;
    case "create": return fields === 3 && ciphertext(data);
    case "save": return fields === 4 && revision(version) && ciphertext(data);
    case "delete": return fields === 3 && revision(version);
    default: return false;
  }
}

// KV bietet keine atomare Versionsprüfung zwischen Rechenzentren. Im selben
// Worker blockieren wir parallele Änderungen und warten nach jeder Mutation 1 s.
const pending = new Set();
const cooldown = new Map();
async function store(kv, body) {
  const { key, action, data, version } = body;
  const address = PREFIX + await hash(key);
  const writing = action !== "read";
  if (writing && pending.has(address)) return error(409, "conflict");
  if (writing) pending.add(address);
  try {
    const raw = await kv.get(address);
    if (raw !== null && action === "create") return error(409, "conflict");
    if (raw === null && action !== "create") return error(404, "not_found");
    if (raw !== null) {
      const current = JSON.parse(raw);
      if (!revision(current?.version) || !ciphertext(current.data)) return error(503, "storage");
      if (!writing) return json(200, { ok: true, version: current.version, data: current.data });
      if (current.version !== version) return error(409, "conflict");
    }
    const now = Date.now();
    for (const [name, until] of cooldown) {
      if (until > now) break;
      cooldown.delete(name);
    }
    if (cooldown.has(address) || cooldown.size >= 4096) return limit(1);
    const next = action === "create" ? 1 : version + 1;
    if (action === "delete") {
      await kv.delete(address);
    } else {
      if (!revision(next)) return error(409, "conflict");
      await kv.put(address, JSON.stringify({ version: next, data }));
    }
    cooldown.set(address, Date.now() + 1000);
    return json(200, action === "delete" ? { ok: true } : { ok: true, version: next });
  } finally {
    if (writing) pending.delete(address);
  }
}

export async function onRequest({ request, env }) {
  if (request.method !== "POST") return error(405, "method", { Allow: "POST" });
  const headers = request.headers;
  const site = headers.get("Sec-Fetch-Site");
  if (headers.get("Origin") !== new URL(request.url).origin || (site && site !== "same-origin")) {
    return error(403, "origin");
  }
  if (!/^application\/json(?:\s*;\s*charset\s*=\s*(?:utf-8|"utf-8"))?$/i.test(headers.get("Content-Type") || "") ||
      !/^identity$/i.test(headers.get("Content-Encoding") || "identity")) return error(415, "content_type");
  const length = headers.get("Content-Length");
  if (length !== null && (!/^\d+$/.test(length) || Number(length) > MAX_BYTES)) return error(413, "too_large");
  try {
    const client = await budget(request);
    const wait = 60 - Math.floor(Date.now() / 1000) % 60;
    if (!client) return limit(wait);
    const body = await readBody(request);
    if (body === undefined) return error(413, "too_large");
    if (!valid(body)) return error(400, "invalid");
    if (body.action === "create" && ++client.creates > 12) return limit(wait);
    if (!env?.RIFT_KV) return error(503, "storage");
    return await store(env.RIFT_KV, body);
  } catch (e) {
    if (e?.status === 429 || e?.code === 429 || /\b429\b|rate limit|too many requests/i.test(e?.message)) {
      return limit(1);
    }
    return error(503, "storage");
  }
}
