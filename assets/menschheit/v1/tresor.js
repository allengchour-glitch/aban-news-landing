// Der Spielercode bleibt im Browser. Die lokale Kennung, der Zugriff beim
// Server und der Schlüssel für den Inhalt haben getrennte Verwendungszwecke.
const alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
const utf8 = new TextEncoder();
const klarMax = 16 * 1024 * 1024, paketMax = 3 * 1024 * 1024;
const versionOk = v => Number.isSafeInteger(v) && v > 0;
const hex = bytes => Array.from(new Uint8Array(bytes), b => b.toString(16).padStart(2, "0")).join("");

export function neuerCode() {
  const zufall = crypto.getRandomValues(new Uint8Array(24));
  return Array.from(zufall, n => alphabet[n & 31]).join("").match(/.{4}/g).join("-");
}

function fehler(status, text) {
  const meldung = {
    400: "Prüfe deinen Spielercode und den Spielstand.",
    403: "Öffne Menschheit direkt auf abannews.com.",
    404: "Zu diesem Spielercode wurde kein Profil gefunden.",
    409: "Der Online-Spielstand hat sich geändert. Lade ihn vor dem Speichern erneut.",
    413: "Dieser Spielstand ist zu gross für den Online-Speicher.",
    429: "Zu viele Anfragen. Bitte versuche es in einer Minute erneut.",
    503: "Der Online-Speicher ist zurzeit nicht verfügbar. Versuche es später erneut."
  };
  return Object.assign(new Error(text || meldung[status] || "Der Online-Speicher antwortet nicht. Prüfe deine Verbindung."), { status });
}

// Auch auf Geräten ohne die neuen Base64-Methoden keine riesigen Argumentlisten.
function kodieren(bytes) {
  if (bytes.toBase64) return bytes.toBase64();
  let text = "";
  for (let i = 0; i < bytes.length; i += 8192) text += String.fromCharCode(...bytes.subarray(i, i + 8192));
  return btoa(text);
}
function dekodieren(text) {
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(text);
  const raw = atob(text), bytes = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
  return bytes;
}

// Beim Entpacken schon während des Lesens abbrechen. Eine kleine komprimierte
// Datei kann sonst im Arbeitsspeicher des Handys zu gross werden.
async function umwandeln(blob, filter, max) {
  const reader = blob.stream().pipeThrough(filter).getReader();
  const teile = [];
  let n = 0;
  try {
    for (;;) {
      const {done, value} = await reader.read();
      if (done) break;
      n += value.byteLength;
      if (n > max) {
        reader.cancel().catch(() => {});
        throw fehler(413);
      }
      teile.push(value);
    }
    return new Blob(teile).arrayBuffer();
  } finally {
    reader.releaseLock();
  }
}

function pruefen(profil) {
  const s = profil?.stand;
  if (typeof profil?.name !== "string" || !profil.name.trim() ||
      (s !== null && (typeof s?.id !== "string" || !s.id || !s.world ||
        typeof s.world !== "object" || Array.isArray(s.world)))) throw fehler(400);
  return profil;
}

export async function anfrage(daten) {
  const body = JSON.stringify(daten);
  for (let versuch = 0; ; versuch++) {
    const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 20000);
    let antwort, pause;
    try {
      antwort = await fetch("/api/menschheit", {
        method: "POST", mode: "same-origin", credentials: "omit", redirect: "error",
        cache: "no-store", referrerPolicy: "strict-origin", signal: ctl.signal,
        headers: {"Content-Type":"application/json"}, body
      });
      if (antwort.ok) {
        const result = await antwort.json();
        if (result?.ok !== true || (daten.action !== "delete" && !versionOk(result.version))) throw fehler(503);
        return result;
      }
      const sekunden = Number(antwort.headers.get("Retry-After"));
      if (antwort.status !== 429 || versuch || !Number.isInteger(sekunden) || sekunden < 1 || sekunden > 60) {
        if (antwort.status === 409 && daten.action === "create") throw fehler(409, "Dieser Spielercode wird bereits verwendet.");
        throw fehler(antwort.status);
      }
      pause = sekunden * 1000;
    } catch (e) {
      if (e.status) throw e;
      throw fehler(0, ctl.signal.aborted ? "Der Online-Speicher hat zu lange gebraucht. Bitte prüfe den letzten Spielstand." : undefined);
    } finally {
      clearTimeout(timer);
    }
    await new Promise(resolve => setTimeout(resolve, pause));
  }
}

export async function zugang(code) {
  const roh = String(code ?? "").replace(/[\s-]/g, "");
  if (!/^[A-HJ-NP-Z2-9]{24}$/i.test(roh)) throw fehler(400, "Gib die sechs Vierergruppen deines Spielercodes ein.");
  if (!globalThis.crypto?.subtle || !globalThis.CompressionStream || !globalThis.DecompressionStream)
    throw fehler(0, "Öffne das Spiel über HTTPS in einem aktuellen Browser.");
  const digest = zweck => crypto.subtle.digest("SHA-256", utf8.encode("Menschheit/v1/" + zweck + "/" + roh.toUpperCase()));
  const kennung = hex(await digest("lokal")), key = hex(await digest("zugriff"));
  const aes = await crypto.subtle.importKey("raw", await digest("profil"), "AES-GCM", false, ["encrypt", "decrypt"]);
  const {packen, oeffnen} = pakete(aes, "Menschheit/v1/");

  async function schreiben(profil, version) {
    const neu = version === undefined, v = neu ? 1 : version + 1;
    if (!versionOk(v)) throw fehler(400);
    const data = await packen(pruefen(profil), v);
    const result = await anfrage({key, action:neu ? "create" : "save", data, version});
    if (result.version !== v) throw fehler(409);
    return result.version;
  }

  return {
    kennung,
    async lesen() {
      const {data, version} = await anfrage({key, action:"read"});
      if (typeof data !== "string" || data.length > paketMax * 4 / 3) throw fehler(503);
      try {
        const profil = pruefen(await oeffnen(data, version));
        return {profil, version};
      } catch (e) {
        if (e.status === 413) throw e;
        throw fehler(400, "Der gespeicherte Spielstand lässt sich nicht öffnen. Prüfe den Spielercode.");
      }
    },
    anlegen: profil => schreiben(profil),
    async speichern(profil, version) {
      if (!versionOk(version)) throw fehler(400);
      return schreiben(profil, version);
    },
    async loeschen(version) {
      if (!versionOk(version)) throw fehler(400);
      await anfrage({key, action:"delete", version});
    }
  };
}


// Gleiche Größenprüfung für die Dauerwelt, eigener Schlüssel und Kontext.
export function pakete(aes, kontext) {
  const verfahren = (iv, v) => ({name:"AES-GCM", iv, additionalData:utf8.encode(kontext + v)});

  async function packen(profil, v) {
    const klar = new Blob([JSON.stringify(profil)]);
    if (klar.size > klarMax) throw fehler(413);
    const gzip = await umwandeln(klar, new CompressionStream("gzip"), paketMax - 28);
    const iv = crypto.getRandomValues(new Uint8Array(12));
    const paket = new Uint8Array(12 + gzip.byteLength + 16);
    paket.set(iv);
    paket.set(new Uint8Array(await crypto.subtle.encrypt(verfahren(iv, v), aes, gzip)), 12);
    return kodieren(paket);
  }
  async function oeffnen(data, version) {
    if (typeof data !== "string" || data.length > paketMax * 4 / 3) throw fehler(503);
    const paket = dekodieren(data);
    const gzip = await crypto.subtle.decrypt(verfahren(paket.subarray(0, 12), version), aes, paket.subarray(12));
    const klar = await umwandeln(new Blob([gzip]), new DecompressionStream("gzip"), klarMax);
    return JSON.parse(new TextDecoder("utf-8", {fatal:true}).decode(klar));
  }
  return {packen, oeffnen};
}
