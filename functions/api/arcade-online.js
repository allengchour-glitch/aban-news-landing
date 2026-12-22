// Nur ausdrücklich freigegebene Spielnamen. Getrennter Namensraum ohne Spielstände.
const prefix = "arcade:live:v1:";
const ttl = 120;
const clients = new Map();
let minute = 0;
function reply(body, status = 200) {
  return Response.json(body, {status, headers: {"Cache-Control":"no-store"}});
}
async function digest(value) {
  const bytes = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(value));
  return Array.from(new Uint8Array(bytes), b => b.toString(16).padStart(2,"0")).join("");
}
async function roster(kv, own) {
  const players = [];
  let cursor;
  do {
    const page = await kv.list({prefix, cursor, limit:1000});
    for (const key of page.keys) {
      const meta = key.metadata;
      if (meta && meta.seen > Date.now() - ttl * 1000) {
        players.push({name:meta.name, self:key.name === own});
      }
    }
    if (page.list_complete) break;
    cursor = page.cursor;
  } while (cursor);
  return reply({players});
}
export async function onRequest({request, env}) {
  const h = request.headers;
  if (request.method !== "POST") return reply({},405);
  if (h.get("Origin") !== new URL(request.url).origin ||
      (h.has("Sec-Fetch-Site") && h.get("Sec-Fetch-Site") !== "same-origin")) return reply({},403);
  if (h.get("Content-Type") !== "application/json" || h.has("Content-Encoding")) return reply({},415);
  if (!request.body || Number(h.get("Content-Length")) > 512) return reply({},413);
  const reader = request.body.getReader();
  const buf = new Uint8Array(512);
  let length = 0;
  for (;;) {
    const {done,value} = await reader.read();
    if (done) break;
    if (length + value.length > buf.length) {
      reader.cancel().catch(()=>{});
      return reply({},413);
    }
    buf.set(value,length);
    length += value.length;
  }
  let data;
  try { data = JSON.parse(new TextDecoder().decode(buf.subarray(0,length))); }
  catch { return reply({},400); }
  const {action, token, name} = data || {};
  if (!["list","join","leave"].includes(action) ||
      (!(action === "list" && token === undefined) &&
       (typeof token !== "string" || !/^[0-9a-f]{64}$/.test(token)))) return reply({},400);
  if (action === "join" && (typeof name !== "string" || !name.trim() ||
      Array.from(name).length > 20 || /[<>&"'`\p{Cc}\p{Cf}]/u.test(name))) return reply({},400);

  const kv = env.RIFT_KV;
  if (!kv) return reply({},503);
  try {
    const slot = Math.floor(Date.now()/60000);
    if (slot !== minute) { clients.clear(); minute = slot; }
    const id = await digest(slot + ":" + h.get("CF-Connecting-IP"));
    if (!clients.has(id) && clients.size >= 4096) return reply({},429);
    const cost = (clients.get(id) || 0) + (action === "list" ? 1 : 3);
    if (cost > 90) return reply({},429);
    clients.set(id,cost);
    const key = token && prefix + await digest(token);
    if (action === "list") return await roster(kv,key);
    if (action === "leave") await kv.delete(key);
    else await kv.put(key,"1",{expirationTtl:ttl,metadata:{name:name.trim(),seen:Date.now()}});
    return reply({ok:true});
  } catch { return reply({},503); }
}
