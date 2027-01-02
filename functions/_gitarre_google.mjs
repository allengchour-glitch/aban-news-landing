// Wir rufen ausschliesslich die öffentliche Google-Schlüsselliste ab.
// Das ID-Token und seine Daten bleiben hier. Der Aufrufer verwaltet die Challenge.
const JWKS = "https://www.googleapis.com/oauth2/v3/certs";
const RSA = { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" };
const kidOk = kid => typeof kid === "string" && /^[A-Za-z0-9_-]{1,128}$/.test(kid);
const objekt = value => value !== null && typeof value === "object" && !Array.isArray(value);
const ausfall = () => new Error("Google-Schlüssel sind vorübergehend nicht verfügbar.");

function bytes(text) {
  if (!/^[A-Za-z0-9_-]+$/.test(text) || text.length % 4 === 1) throw Error();
  const base64 = text.replace(/-/g, "+").replace(/_/g, "/");
  const raw = atob(base64.padEnd(Math.ceil(base64.length / 4) * 4, "="));
  if (btoa(raw).replace(/=+$/, "") !== base64) throw Error();
  return Uint8Array.from(raw, c => c.charCodeAt(0));
}

function teil(text) {
  return JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(bytes(text)));
}

function gueltig(d, clientId, nonce) {
  const jetzt = Math.floor(Date.now() / 1000);
  return objekt(d) && (d.iss === "https://accounts.google.com" || d.iss === "accounts.google.com") &&
    d.aud === clientId && (d.azp === undefined || d.azp === clientId) && d.nonce === nonce &&
    typeof d.sub === "string" && /^[!-~]{1,255}$/.test(d.sub) &&
    // Google Identity Services stellt das ID-Token für eine Stunde aus.
    Number.isSafeInteger(d.iat) && d.iat > 0 && d.iat <= jetzt + 60 &&
    Number.isSafeInteger(d.exp) && d.exp > jetzt && d.exp > d.iat && d.exp - d.iat <= 3660 &&
    (d.nbf === undefined || (Number.isSafeInteger(d.nbf) && d.nbf >= 0 && d.nbf <= jetzt));
}

// Kurzer Speicher pro Worker. Auch bei vielen unbekannten Kennungen höchstens
// eine vorgezogene Aktualisierung in 30 Sekunden für den Schlüsselwechsel.
let schluessel = new Map(), frischBis = 0, wechselAb = 0, gesperrtBis = 0, laufend;
function dauer(headers) {
  const vorgabe = headers.get("cache-control") || "";
  if (/\b(no-store|no-cache)\b/i.test(vorgabe)) return 0;
  const max = /(?:^|,)\s*max-age\s*=\s*"?(\d+)"?\s*(?:,|$)/i.exec(vorgabe);
  const alter = Number(headers.get("age")) || 0;
  return 1000 * Math.max(0, Math.min(3600, (max ? Number(max[1]) : 300) - Math.max(0, alter)));
}

async function laden() {
  try {
    const antwort = await fetch(JWKS, {
      redirect: "error", credentials: "omit", signal: AbortSignal.timeout(5000)
    });
    if (antwort.status === 429 || antwort.status === 503) {
      const warte = antwort.headers.get("retry-after") || "";
      const bis = /^\d+$/.test(warte) ? Date.now() + 1000 * Number(warte) : Date.parse(warte);
      gesperrtBis = Math.max(Date.now() + 30000, bis || 0);
    }
    if (!antwort.ok || antwort.redirected) throw ausfall();
    const daten = await antwort.json();
    if (!Array.isArray(daten?.keys) || daten.keys.length > 32) throw ausfall();
    const liste = new Map();
    for (const jwk of daten.keys) {
      if (!kidOk(jwk?.kid) || jwk.kty !== "RSA" || jwk.alg !== "RS256" || jwk.use !== "sig") continue;
      if (liste.has(jwk.kid) || jwk.d !== undefined) throw ausfall();
      const key = await crypto.subtle.importKey("jwk", jwk, RSA, false, ["verify"]);
      if (key.algorithm.modulusLength < 2048) throw ausfall();
      liste.set(jwk.kid, key);
    }
    if (!liste.size) throw ausfall();
    const ttl = dauer(antwort.headers);
    schluessel = ttl ? liste : new Map();
    frischBis = Date.now() + ttl;
    wechselAb = Date.now() + 30000;
    return liste;
  } catch {
    gesperrtBis = Math.max(gesperrtBis, Date.now() + 10000);
    throw ausfall();
  }
}

async function googleKey(kid) {
  const jetzt = Date.now();
  if (jetzt < frischBis && schluessel.has(kid)) return schluessel.get(kid);
  if (jetzt < gesperrtBis) throw ausfall();
  if (!laufend) {
    if (jetzt < frischBis && jetzt < wechselAb) return null;
    laufend = laden().finally(() => { laufend = null; });
  }
  return (await laufend).get(kid) || null;
}

// Ungültige Anmeldung ergibt null. Fehler beim Laden der Schlüssel propagieren,
// damit der Aufrufer einen vorübergehenden Ausfall gesondert melden kann.
export async function pruefeGoogle(credential, clientId, nonce) {
  if (typeof credential !== "string" || credential.length > 16384 ||
      typeof clientId !== "string" || !clientId.trim() ||
      typeof nonce !== "string" || !/^[0-9a-f]{32}$/i.test(nonce)) return null;
  const teile = credential.split(".");
  if (teile.length !== 3) return null;
  let kopf, daten, signatur;
  try {
    kopf = teil(teile[0]);
    if (!objekt(kopf) || kopf.alg !== "RS256" || !kidOk(kopf.kid) ||
        (kopf.typ !== undefined && kopf.typ !== "JWT") || kopf.crit !== undefined || kopf.b64 !== undefined)
      return null;
    daten = teil(teile[1]);
    if (!gueltig(daten, clientId, nonce)) return null;
    signatur = bytes(teile[2]);
  } catch { return null; }
  const key = await googleKey(kopf.kid);
  if (!key || signatur.length * 8 !== key.algorithm.modulusLength) return null;
  const inhalt = new TextEncoder().encode(teile[0] + "." + teile[1]);
  const stimmt = await crypto.subtle.verify(RSA.name, key, signatur, inhalt);
  return stimmt && gueltig(daten, clientId, nonce) ? daten.sub : null;
}
