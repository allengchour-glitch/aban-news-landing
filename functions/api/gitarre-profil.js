// Daniel verschlüsselt im Browser. Hier liegen nur Chiffretext und Versionsdaten.
const PROFILE = "daniel:profil:v1:", INVITES = "daniel:einladung:v1:";
const DAYS = 180 * 86400, TEN_MINUTES = 600;
const MAX_DATA = 49152, MAX_INVITE = 512, MAX_GOOGLE = 196608;

function response(status, body, headers = {}) {
  return new Response(JSON.stringify(body), { status, headers: {
    "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff", ...headers
  } });
}
const success = fields => response(200, { ok: true, ...fields });
const fail = (status, reason, headers) => response(status, { ok: false, reason }, headers);
const limited = seconds => fail(429, "rate_limit", { "Retry-After": String(seconds) });
const conflict = () => fail(409, "conflict");
const missing = () => fail(404, "not_found");

async function hash(text) {
  const bytes = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return Array.from(new Uint8Array(bytes), n => n.toString(16).padStart(2, "0")).join("");
}

// Lokales Budget je Worker und Minute. IP-Adressen kommen nicht in den Speicher.
const clients = new Map();
let minute = -1;
async function budget(request) {
  const now = Math.floor(Date.now() / 60000);
  const id = await hash(now + ":" + (request.headers.get("CF-Connecting-IP") || "lokal"));
  if (now > minute) { clients.clear(); minute = now; }
  if (!clients.has(id)) {
    if (clients.size >= 4096) return null;
    clients.set(id, { requests: 0, creates: 0, writes: 0, joins: 0 });
  }
  const entry = clients.get(id);
  return ++entry.requests <= 120 ? entry : null;
}

async function readBody(request, limit) {
  if (!request.body) return null;
  const reader = request.body.getReader(), bytes = new Uint8Array(limit);
  let offset = 0;
  try {
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      if (value.byteLength > limit - offset) {
        reader.cancel().catch(() => {});
        return undefined;
      }
      bytes.set(value, offset);
      offset += value.byteLength;
    }
    return JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(bytes.subarray(0, offset)));
  } catch {
    return null;
  } finally {
    reader.releaseLock();
  }
}

function ciphertext(data, max) {
  // 12 Byte IV, mindestens 1 Byte Inhalt, 16 Byte Authentifizierung.
  if (typeof data !== "string" || data.length < 40 || data.length > max || data.length % 4) return false;
  if (/[^A-Za-z0-9+/]/.test(data.slice(0, -4))) return false;
  const last = data.slice(-4);
  if (data.length === 40 && last.endsWith("==")) return false;
  return /^[A-Za-z0-9+/]{2,4}={0,2}$/.test(last) && btoa(atob(last)) === last;
}
const tagOk = tag => typeof tag === "string" && /^[0-9a-f]{32}$/.test(tag);
const versionOk = n => Number.isSafeInteger(n) && n > 0;
function valid(body, max) {
  if (!body || typeof body !== "object" || Array.isArray(body)) return false;
  const { key, action, data, version, previous, tag } = body;
  if (typeof key !== "string" || !/^[0-9a-f]{64}(?:[0-9a-f]{64})?$/.test(key)) return false;
  if (key.length === 128 && !["create", "save", "read", "delete"].includes(action)) return false;
  const count = Object.keys(body).length;
  switch (action) {
    case "join":
    case "cancel":
    case "read":   return count === 2;
    case "invite": return count === 3 && ciphertext(data, MAX_INVITE);
    case "create": return count === 4 && tagOk(tag) && ciphertext(data, max);
    case "delete": return count === 4 && versionOk(version) && tagOk(previous);
    case "save":   return count === 6 && versionOk(version) && tagOk(previous) &&
      tagOk(tag) && previous !== tag && ciphertext(data, max);
    default: return false;
  }
}

// KV prüft Änderungen zwischen Standorten nicht atomar. Die Kennung erkennt
// auch unterschiedliche Stände derselben Versionsnummer. Die Sperre gilt lokal.
const pending = new Set(), cooldown = new Map();
async function store(kv, body) {
  const { key, action, data, version, previous, tag } = body;
  const invite = ["invite", "join", "cancel"].includes(action);
  const google = key.length === 128;
  const address = google ? "daniel:google:v1:" + key.slice(0, 64) : (invite ? INVITES : PROFILE) + await hash(key);
  const writing = action !== "read" && action !== "join";
  if (writing && pending.has(address)) return limited(1);
  if (writing) pending.add(address);
  try {
    let current, zugang = {};
    // Ein negatives get kann bei KV zwischengespeichert werden. Den neuen
    // Einladungscode direkt schreiben, ein neues Profil per Präfix prüfen.
    if (google) {
      const raw = await kv.get(address);
      const record = raw && JSON.parse(raw);
      if (!record || record.until <= Date.now() || record.nachweis !== await hash(key.slice(64))) return missing();
      zugang = { salz: record.salz, nachweis: record.nachweis };
      if (record.version) current = record;
      else if (action !== "create") return missing();
    } else if (!invite && action === "create") {
      const { keys } = await kv.list({ prefix: address, limit: 1 });
      if (keys.some(k => k.name === address)) {
        const raw = await kv.get(address);
        if (raw === null) return conflict();
        current = JSON.parse(raw);
      }
    } else if (!invite || action === "join") {
      const raw = await kv.get(address);
      if (raw === null) return missing();
      current = JSON.parse(raw);
    }
    if (current !== undefined) {
      if (!Number.isSafeInteger(current?.until) || !ciphertext(current?.data, invite ? MAX_INVITE : google ? MAX_GOOGLE : MAX_DATA))
        return fail(503, "storage");
      if (current.until <= Date.now()) return missing();
      if (invite) return success({ data: current.data });
      if (!versionOk(current.version) || !tagOk(current.tag)) return fail(503, "storage");
      const state = { version: current.version, tag: current.tag };
      if (!writing) return success({ ...state, data: current.data });
      if (tag === current.tag && data === current.data && current.version === (action === "create" ? 1 : version + 1))
        return success(state);
      if (action === "create" || current.version !== version || current.tag !== previous) return conflict();
    }

    const now = Date.now();
    for (const [k, until] of cooldown) {
      if (until > now) break;
      cooldown.delete(k);
    }
    if (cooldown.get(address) > now || cooldown.size >= 4096) return limited(1);
    let state = {};
    if (action === "cancel" || action === "delete") {
      await kv.delete(address);
    } else {
      if (!invite) {
        state = { tag, version: action === "create" ? 1 : version + 1 };
        if (!versionOk(state.version)) return conflict();
      }
      const ttl = invite ? TEN_MINUTES : DAYS;
      await kv.put(address, JSON.stringify({ ...zugang, ...state, data, until: now + ttl * 1000 }), { expirationTtl: ttl });
    }
    cooldown.set(address, Date.now() + 1000);
    return success(state);
  } finally {
    if (writing) pending.delete(address);
  }
}

export async function onRequest({ request, env }) {
  const url = new URL(request.url);
  if (url.pathname !== "/api/gitarre-profil" || url.search) return missing();
  if (request.method !== "POST") return fail(405, "method", { Allow: "POST" });
  const headers = request.headers, site = headers.get("Sec-Fetch-Site");
  const local = url.protocol === "http:" && ["localhost", "127.0.0.1", "[::1]"].includes(url.hostname);
  if ((!local && url.protocol !== "https:") || headers.get("Origin") !== url.origin || (site && site !== "same-origin"))
    return fail(403, "origin");
  if (!/^application\/json(?:\s*;\s*charset\s*=\s*(?:utf-8|"utf-8"))?$/i.test(headers.get("Content-Type") || "") ||
      !/^identity$/i.test(headers.get("Content-Encoding") || "identity")) return fail(415, "content_type");
  // Grosse Anfragen für umfangreiche Google-Lernstände annehmen. Das
  // Kennzeichen ändert weder den Kontonachweis noch die Grenze für Codes.
  const gross = headers.get("X-Daniel-Profil") === "gross";
  const limit = (gross ? MAX_GOOGLE : MAX_DATA) + 1024;
  const length = headers.get("Content-Length");
  if (length !== null && (!/^\d+$/.test(length) || Number(length) > limit)) return fail(413, "too_large");
  try {
    const client = await budget(request);
    const wait = 60 - Math.floor(Date.now() / 1000) % 60;
    if (!client) return limited(wait);
    const body = await readBody(request, limit);
    const max = body?.action === "invite" ? MAX_INVITE : gross && body?.key?.length === 128 ? MAX_GOOGLE : MAX_DATA;
    if (body === undefined || (typeof body?.data === "string" && body.data.length > max)) return fail(413, "too_large");
    if (!valid(body, max)) return fail(400, "invalid");
    if (body.action === "join" && ++client.joins > 24) return limited(wait);
    if (["create", "invite"].includes(body.action) && ++client.creates > 12) return limited(wait);
    if (!["read", "join"].includes(body.action) && ++client.writes > 60) return limited(wait);
    if (!env?.RIFT_KV) return fail(503, "storage");
    return await store(env.RIFT_KV, body);
  } catch (e) {
    if (e?.status === 429 || e?.code === 429 || /\b429\b|rate limit|too many requests/i.test(e?.message))
      return limited(1);
    return fail(503, "storage");
  }
}
