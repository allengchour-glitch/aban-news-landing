// POST /api/menschheit. Ein verschlüsselter Spielstand pro persönlichem Zugang.
// Der Browser behält Spielercode und Schlüssel zum Entschlüsseln. Als KV-Adresse
// dient nur der Hash des unabhängigen Zugriffsschlüssels, getrennt von Rift Rush.
const PREFIX = "menschheit:save:v1:";
const MAX_DATA = 4 * 1024 * 1024; // 3 MiB einschließlich IV und GCM-Tag als Base64
const MAX_BODY = MAX_DATA + 256;
const encoder = new TextEncoder();

function reply(status, body, headers = {}) {
  return Response.json(body, {
    status,
    headers: { "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", ...headers }
  });
}
const fail = (status, reason, headers) => reply(status, { ok: false, reason }, headers);
const limit = seconds => fail(429, "rate_limit", { "Retry-After": String(seconds) });
async function hash(text) {
  const bytes = await crypto.subtle.digest("SHA-256", encoder.encode(text));
  return Array.from(new Uint8Array(bytes), b => b.toString(16).padStart(2, "0")).join("");
}

// Nur für die laufende Minute und diesen Worker. Keine IP-Adressen im KV.
const clients = new Map();
let minute = -1;
async function budget(request) {
  const slot = Math.floor(Date.now() / 60000);
  const id = await hash(slot + ":" + (request.headers.get("CF-Connecting-IP") || "lokal"));
  if (slot > minute) {
    clients.clear();
    minute = slot;
  }
  if (!clients.has(id)) {
    if (clients.size >= 4096) return null;
    clients.set(id, { requests: 0, creates: 0, writes: 0 });
  }
  const client = clients.get(id);
  return ++client.requests <= 60 ? client : null;
}

// Content-Length kann fehlen. Auch bei stückweiser Lieferung die Grenze prüfen.
async function readBody(request) {
  if (!request.body) return null;
  const reader = request.body.getReader();
  const decoder = new TextDecoder("utf-8", { fatal: true });
  let bytes = 0, text = "";
  try {
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      bytes += value.byteLength;
      if (bytes > MAX_BODY) {
        reader.cancel().catch(() => {});
        return undefined;
      }
      text += decoder.decode(value, { stream: true });
    }
    return JSON.parse(text + decoder.decode());
  } catch {
    return null;
  } finally {
    reader.releaseLock();
  }
}

// Nur der letzte Viererblock kann Füllzeichen tragen. Den ganzen Stand hier
// zu dekodieren und neu zu kodieren würde unnötig mehrere MiB kopieren.
function ciphertext(data) {
  if (typeof data !== "string" || data.length < 40 || data.length > MAX_DATA || data.length % 4) return false;
  if (/[^A-Za-z0-9+/]/.test(data.slice(0, -4))) return false;
  const end = data.slice(-4);
  return /^[A-Za-z0-9+/]{2,4}={0,2}$/.test(end) && btoa(atob(end)) === end;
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

// Gleichzeitige Änderungen im selben Worker abweisen. Zwischen Standorten
// bietet KV keine atomare Versionsprüfung. Lokale Sicherungen bleiben wichtig.
const pending = new Set();
const cooldown = new Map();
async function store(kv, { key, action, version, data }) {
  const address = PREFIX + await hash(key);
  const writing = action !== "read";
  if (writing && pending.has(address)) return fail(409, "conflict");
  if (writing) pending.add(address);
  try {
    const raw = await kv.get(address);
    if (raw !== null && action === "create") return fail(409, "conflict");
    if (raw === null && action !== "create") return fail(404, "not_found");
    if (raw !== null) {
      const current = JSON.parse(raw);
      if (!revision(current?.version) || !ciphertext(current.data)) return fail(503, "storage");
      if (!writing) return reply(200, { ok: true, version: current.version, data: current.data });
      if (current.version !== version) return fail(409, "conflict");
    }
    const now = Date.now();
    for (const [k, until] of cooldown) {
      if (until > now) break;
      cooldown.delete(k);
    }
    if (cooldown.has(address) || cooldown.size >= 4096) return limit(1);
    const next = action === "create" ? 1 : version + 1;
    if (action === "delete") {
      await kv.delete(address);
    } else {
      if (!revision(next)) return fail(409, "conflict");
      await kv.put(address, JSON.stringify({ version: next, data }));
    }
    cooldown.set(address, Date.now() + 1000);
    return reply(200, action === "delete" ? { ok: true } : { ok: true, version: next });
  } finally {
    if (writing) pending.delete(address);
  }
}

export async function onRequest({ request, env }) {
  if (request.method !== "POST") return fail(405, "method", { Allow: "POST" });
  const h = request.headers, site = h.get("Sec-Fetch-Site");
  if (h.get("Origin") !== new URL(request.url).origin || (site && site !== "same-origin")) {
    return fail(403, "origin");
  }
  if (!/^application\/json(?:\s*;\s*charset\s*=\s*(?:utf-8|"utf-8"))?$/i.test(h.get("Content-Type") || "") ||
      !/^identity$/i.test(h.get("Content-Encoding") || "identity")) return fail(415, "content_type");
  const length = h.get("Content-Length");
  if (length !== null && (!/^\d+$/.test(length) || Number(length) > MAX_BODY)) return fail(413, "too_large");
  try {
    const client = await budget(request);
    const wait = 60 - Math.floor(Date.now() / 1000) % 60;
    if (!client) return limit(wait);
    const body = await readBody(request);
    if (body === undefined || (typeof body?.data === "string" && body.data.length > MAX_DATA)) {
      return fail(413, "too_large");
    }
    if (!valid(body)) return fail(400, "invalid");
    if (body.action === "create" && ++client.creates > 4) return limit(wait);
    if (body.action !== "read" && ++client.writes > 12) return limit(wait);
    if (!env?.RIFT_KV) return fail(503, "storage");
    return await store(env.RIFT_KV, body);
  } catch (e) {
    if (e?.status === 429 || e?.code === 429 || /\b429\b|rate limit|too many requests/i.test(e?.message)) {
      return limit(1);
    }
    return fail(503, "storage");
  }
}
