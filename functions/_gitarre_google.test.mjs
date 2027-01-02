// Synthetische Identitäten und lokale Schlüssel. Kein Netz und kein Google-Konto.
import assert from "node:assert/strict";
import test from "node:test";

const id = "123-beispiel.apps.googleusercontent.com";
const nonce = "0123456789abcdef".repeat(2);
const start = 1800000000;
const claims = { sub: "123456789012345678901", aud: id, iss: "https://accounts.google.com",
  nonce, iat: start, exp: start + 3600 };
const algorithmus = { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256",
  modulusLength: 2048, publicExponent: new Uint8Array([1, 0, 1]) };
const json = x => Buffer.from(JSON.stringify(x)).toString("base64url");

async function paar(kid) {
  const keys = await crypto.subtle.generateKey(algorithmus, true, ["sign", "verify"]);
  const jwk = { ...await crypto.subtle.exportKey("jwk", keys.publicKey), kid, use: "sig" };
  async function token(daten = {}, kopf = {}) {
    const inhalt = json({ kid, alg: "RS256", typ: "JWT", ...kopf }) + "." + json({ ...claims, ...daten });
    const sig = await crypto.subtle.sign(algorithmus.name, keys.privateKey, Buffer.from(inhalt));
    return inhalt + "." + Buffer.from(sig).toString("base64url");
  }
  return { jwk, token };
}
const [a, b] = await Promise.all([paar("erstes"), paar("zweites")]);
const gueltig = await a.token();

let nr = 0;
async function pruefstand(t) {
  // Eigener Modulzustand je Test für die simulierte Zeit und die Schlüsselliste.
  const { pruefeGoogle } = await import("./_gitarre_google.mjs?test=" + ++nr);
  let zeit = start, keys = [a.jwk], headers = { "cache-control": "max-age=3600" };
  let antwort = () => Response.json({ keys }, { headers });
  t.mock.method(Date, "now", () => zeit * 1000);
  const fetch = t.mock.method(globalThis, "fetch", async (...args) => antwort(...args));
  return {
    pruefen: (token = gueltig, audience = id, challenge = nonce) => pruefeGoogle(token, audience, challenge),
    anzahl: () => fetch.mock.callCount(),
    aufruf: () => fetch.mock.calls[0].arguments,
    weiter: sekunden => { zeit += sekunden; },
    liste: neu => { keys = neu; },
    header: neu => { headers = neu; },
    dienst: neu => { antwort = neu; }
  };
}

test("Google-Nutzerkennung nur aus gültiger Signatur und passenden Claims", async t => {
  const p = await pruefstand(t);
  assert.equal(await p.pruefen(), claims.sub);
  const andere = await a.token({ azp: id, iss: "accounts.google.com", nbf: start, sub: "anderes-profil",
    name: "Beispiel", email: "person@example.invalid", email_verified: false }, { typ: undefined });
  assert.equal(await p.pruefen(andere), "anderes-profil");
  assert.equal(await p.pruefen(await b.token({}, { kid: a.jwk.kid })), null);
  assert.equal(await p.pruefen(await b.token()), null);
  assert.equal(p.anzahl(), 1);
  const [url, optionen] = p.aufruf();
  assert.equal(url, "https://www.googleapis.com/oauth2/v3/certs");
  assert.equal(optionen.redirect, "error");
  assert.equal(optionen.credentials, "omit");
  assert.equal(optionen.body, undefined);
  assert.equal(optionen.headers, undefined);
});

test("Falsche Claims, Algorithmus, Format und Nonce werden vor dem Abruf abgewiesen", async t => {
  const p = await pruefstand(t);
  for (const falsch of [
    { iss: "https://accounts.google.com.example.invalid" }, { iss: undefined }, { aud: "fremd" }, { aud: [id] },
    { azp: "fremd" }, { azp: null }, { aud: undefined }, { nonce: undefined }, { nonce: "0".repeat(32) },
    { sub: " " }, { sub: 12 }, { sub: undefined }, { sub: "a".repeat(256) },
    { exp: start }, { exp: start - 1 }, { exp: undefined }, { exp: String(start + 1) },
    { iat: start + 61 }, { iat: start + 2, exp: start + 2 }, { iat: start - 100 }, { iat: null },
    { nbf: start + 1 }, { nbf: "gestern" }, { nbf: null }
  ]) assert.equal(await p.pruefen(await a.token(falsch)), null);
  for (const falsch of [
    { alg: "none" }, { alg: "HS256" }, { kid: "" }, { kid: null }, { typ: "anderes" },
    { crit: ["xyz"] }, { b64: false }
  ]) assert.equal(await p.pruefen(await a.token({}, falsch)), null);
  for (const falsch of [null, 1, "", "x".repeat(16385), "a.b.c", gueltig + ".", gueltig + "=", "e30.e30."])
    assert.equal(await p.pruefen(falsch), null);
  assert.equal(await p.pruefen(gueltig, "anderer-client"), null);
  assert.equal(await p.pruefen(gueltig, id, "f".repeat(32)), null);
  assert.equal(await p.pruefen(await a.token({ nonce: "kurz" }), id, "kurz"), null);
  assert.equal(await p.pruefen(await a.token({ aud: "" }), ""), null);
  assert.equal(p.anzahl(), 0);
});

test("Ein gemeinsamer Abruf, Wechsel vor Ablauf, Drosselung unbekannter Kennungen", async t => {
  const p = await pruefstand(t);
  const neu = await b.token();
  assert.deepEqual(await Promise.all([p.pruefen(), p.pruefen(), p.pruefen()]), Array(3).fill(claims.sub));
  p.liste([b.jwk]);
  assert.equal(await p.pruefen(neu), null);
  assert.equal(p.anzahl(), 1);
  p.weiter(31);
  assert.equal(await p.pruefen(neu), claims.sub);
  assert.equal(await p.pruefen(), null);
  assert.equal(p.anzahl(), 2);
});

test("Cache-Laufzeit, Alter und no-store werden berücksichtigt", async t => {
  const p = await pruefstand(t);
  p.header({ "Cache-Control": "public, max-age=60, must-revalidate", Age: "56" });
  assert.equal(await p.pruefen(), claims.sub);
  p.weiter(3);
  assert.equal(await p.pruefen(), claims.sub);
  assert.equal(p.anzahl(), 1);
  p.weiter(1);
  p.header({ "Cache-Control": "no-store" });
  assert.equal(await p.pruefen(), claims.sub);
  assert.equal(await p.pruefen(), claims.sub);
  assert.equal(p.anzahl(), 3);
});

test("Dienstfehler ohne Token im Fehlertext, Retry-After und Erholung", async t => {
  const p = await pruefstand(t);
  const fehler = { message: "Google-Schlüssel sind vorübergehend nicht verfügbar." };
  p.dienst(() => new Response("", { status: 429, headers: { "Retry-After": "90" } }));
  await assert.rejects(p.pruefen(), fehler);
  p.weiter(89);
  await assert.rejects(p.pruefen(), fehler);
  assert.equal(p.anzahl(), 1);
  p.weiter(1);
  p.dienst(() => { throw new Error(gueltig); });
  await assert.rejects(p.pruefen(), fehler);
  p.weiter(10);
  p.dienst(() => Response.json({ keys: [a.jwk, a.jwk] }));
  await assert.rejects(p.pruefen(), fehler);
  p.weiter(10);
  p.dienst(() => Response.json({ keys: [a.jwk] }));
  assert.equal(await p.pruefen(), claims.sub);
});

test("Ein während des Schlüsselabrufs abgelaufenes Token bleibt gesperrt", async t => {
  const p = await pruefstand(t);
  p.dienst(() => { p.weiter(2); return Response.json({ keys: [a.jwk] }); });
  assert.equal(await p.pruefen(await a.token({ exp: start + 1 })), null);
});

// Anmeldung und Speicher nutzen dieselbe lokale KV-Attrappe.
async function dienste(t) {
  const uhr = await pruefstand(t);
  const { onRequest: google } = await import("./api/gitarre-google.js");
  const { onRequest: profil } = await import("./api/gitarre-profil.js");
  const daten = new Map(), fristen = new Map();
  const env = { GOOGLE_WEB_CLIENT_ID: id, RIFT_KV: {
    async list({ prefix, limit }) {
      return { keys: [...daten.keys()].filter(k => k.startsWith(prefix)).slice(0, limit).map(name => ({ name })) };
    },
    async get(k) { return daten.get(k) ?? null; },
    async put(k, v, opts) { daten.set(k, v); fristen.set(k, opts.expirationTtl); },
    async delete(k) { daten.delete(k); }
  } };
  const origin = "https://abannews.com";
  async function senden(aktion, status = 200, cookie = "", gross = false) {
    const konto = ["start", "login", "status"].includes(aktion.action);
    const request = new Request(origin + "/api/gitarre-" + (konto ? "google" : "profil"), {
      method: "POST", headers: { Origin: origin, "Content-Type": "application/json", Cookie: cookie, ...(gross ? { "X-Daniel-Profil": "gross" } : {}) },
      body: JSON.stringify(aktion)
    });
    const antwort = await (konto ? google : profil)({ request, env });
    assert.equal(antwort.status, status);
    assert.equal(antwort.headers.get("cache-control"), "no-store");
    const body = await antwort.json();
    assert.equal(body.ok, status === 200);
    if (!body.ok) assert.ok(!("seed" in body || "data" in body));
    return { body, cookie: antwort.headers.get("set-cookie") };
  }
  async function beginn(sub = claims.sub) {
    const { body, cookie } = await senden({ action: "start" });
    assert.equal(body.clientId, id);
    assert.match(body.nonce, /^[0-9a-f]{32}$/);
    assert.match(cookie, /^__Host-daniel-login=[a-f0-9]{64}; Path=\/; Secure; HttpOnly; SameSite=Strict; Max-Age=600$/);
    const credential = await a.token({ nonce: body.nonce, sub, email: "nur-test@example.invalid" });
    return { login: { action: "login", credential }, cookie: cookie.split(";")[0] };
  }
  async function anmelden(sub) {
    const { login, cookie } = await beginn(sub);
    const antwort = await senden(login, 200, cookie);
    assert.match(antwort.cookie, /Max-Age=0$/);
    assert.match(antwort.body.seed, /^[0-9a-f]{128}$/);
    const { seed, neu } = antwort.body;
    const adresse = new TextEncoder().encode("Daniel-v1/profil/adresse/" + seed);
    const key = seed.slice(0, 64) + Buffer.from(await crypto.subtle.digest("SHA-256", adresse)).toString("hex");
    return { seed, neu, key, login, cookie };
  }
  return { uhr, env, daten, fristen, senden, beginn, anmelden };
}

test("Handy und PC öffnen denselben Stand, zweites Google-Konto bleibt getrennt", async t => {
  const { senden, anmelden, daten, fristen, uhr } = await dienste(t);
  const handy = await anmelden();
  assert.equal(handy.neu, true);
  assert.deepEqual([...fristen.values()], [600]);
  await senden(handy.login, 401, handy.cookie);
  const key = handy.key, tag = "1".repeat(32), data = btoa("p".repeat(64));
  const falsch = key.slice(0, 64) + "0".repeat(64);
  await senden({ action: "create", key: falsch, tag, data }, 404);
  await senden({ action: "create", key, tag, data });
  assert.deepEqual([...fristen.values()], [180 * 86400]);
  const pc = await anmelden();
  assert.equal(pc.neu, false);
  assert.equal(pc.seed, handy.seed);
  assert.deepEqual((await senden({ action: "read", key: pc.key })).body, { ok: true, version: 1, tag, data });
  const anderes = await anmelden("234567890123456789012");
  assert.equal(anderes.neu, true);
  assert.notEqual(anderes.seed, pc.seed);
  await senden({ action: "read", key: anderes.key }, 404);
  await senden({ action: "read", key: key.slice(0, 64) + anderes.key.slice(64) }, 404);
  await senden({ action: "read", key: falsch }, 404);
  await senden({ action: "delete", key: falsch, version: 1, previous: tag }, 404);
  await senden({ action: "invite", key, data }, 400);
  await senden({ action: "create", key: anderes.key, tag, data: btoa("s".repeat(64)) });
  assert.equal((await senden({ action: "read", key })).body.data, data);
  assert.equal(daten.size, 2);
  const speicher = JSON.stringify([...daten]);
  for (const wert of [claims.sub, "nur-test@example.invalid", handy.login.credential, handy.seed, key])
    assert.ok(!speicher.includes(wert));
  uhr.weiter(2);
  const zweiterTag = "2".repeat(32), fortschritt = btoa("q".repeat(72));
  await senden({ action: "save", key, version: 1, previous: tag, tag: zweiterTag, data: fortschritt });
  const retour = await anmelden();
  assert.equal(retour.neu, false);
  assert.deepEqual((await senden({ action: "read", key: retour.key })).body,
    { ok: true, version: 2, tag: zweiterTag, data: fortschritt });
  uhr.weiter(2);
  await senden({ action: "delete", key, version: 2, previous: zweiterTag });
  const neu = await anmelden();
  assert.equal(neu.neu, true);
  assert.notEqual(neu.seed, handy.seed);
  await senden({ action: "create", key, tag, data }, 404);
});

test("Ohne Anmeldedaten, gültiges Cookie und passende Nonce kein Profilzugriff", async t => {
  const { senden, beginn, daten, env } = await dienste(t);
  assert.deepEqual((await senden({ action: "status" })).body, { ok: true, bereit: true });
  const hier = await beginn(), dort = await beginn();
  await senden({ action: "login" }, 400, hier.cookie);
  await senden(hier.login, 401);
  await senden(hier.login, 401, dort.cookie);
  await senden({ action: "login", credential: "" }, 401, hier.cookie);
  assert.equal(daten.size, 0);
  env.GOOGLE_WEB_CLIENT_ID = " ";
  assert.deepEqual((await senden({ action: "status" })).body, { ok: true, bereit: false });
  await senden({ action: "start" }, 503);
});

test("Web-ID auf der Hauptseite und grosse Lernstände nur mit Kontonachweis", async t => {
  const { senden, anmelden, env } = await dienste(t);
  const { key } = await anmelden("345678901234567890123");
  const paket = { action: "create", key, data: btoa("p".repeat(140000)), tag: "d".repeat(32) };
  await senden(paket, 413);
  await senden({ ...paket, key: key.slice(0, 64) }, 413, "", true);
  await senden({ ...paket, key: "f".repeat(128) }, 404, "", true);
  await senden({ ...paket, data: "a".repeat(196612) }, 413, "", true);
  await senden(paket, 200, "", true);
  assert.equal((await senden({ action: "read", key })).body.data, paket.data);
  delete env.GOOGLE_WEB_CLIENT_ID;
  assert.equal((await senden({ action: "status" })).body.bereit, true);
  assert.match((await senden({ action: "start" })).body.clientId, /^\d+-[a-z0-9_-]+\.apps\.googleusercontent\.com$/i);
});
