// Wer ist online, und kurze Post zwischen Spielern (Einladung, Gruss, Antwort).
// Nur ausdrücklich freigegebene Spielnamen. Getrennter Namensraum ohne Spielstände.
// Privater Text nur nach beidseitiger Zustimmung. Die öffentliche Liste enthält keine Chatdaten.
const CHAT = "arcade:dialog:v1:", DAUER = 1800;
const CHATART = ["chatfrage", "chatja", "chatnein", "chat", "chatende"];
const DA = "arcade:live:v2:", POST = "arcade:post:v1:";
/* Der KV-Speicher erlaubt je nach Tarif nur rund 1000 Schreibvorgänge am Tag, für die ganze Website zusammen.
   Darum steht das Lebenszeichen vor allem im Zwischenspeicher am Standort; KV bekommt es nur alle zehn Minuten. */
const KV_TAKT = 600, KV_FRIST = 900;
const POST_FRIST = 180; // so lange wartet eine Einladung
const ARTEN = ["freund","einladung", "gruss", "ja", "nein", "gleich", ...CHATART];
const SPIEL = /^[a-z]{2,16}$/;
const RAUM = /^(?:[A-HJ-NP-Z]{4}|[A-HJ-NP-Z]{6}|[a-z0-9]{20})$/; // Raumcode oder Nummer eines Zweierteams
// Eine zeitlich begrenzte Suche pro Online-Profil. Keine Raumcodes im öffentlichen Verzeichnis.
const SPIELE = ["schnippkick","tischkicker","kaefigkick","cityempire","versteck","kritzelblitz","minigolf","menschheit","kaltfront","wacht","rallye","jump","tempel","rift","lebenspfad","flug","orbital","survivor","traumhaus","minis","wort","bruecke","racer","sprung","park","wildnis","dungeon","zusammen",
  "drei-gewinnt","vier-gewinnt","memory","schere-stein-papier","reaktions-duell","tap-duell","pong","tauziehen","mathe-duell","farb-klick","elfmeter","hoch-tief","simon","schlange-duell","ballon-pump","auto-rennen","maulwurf","quiz-buzzer","stapel-turm","punkte-jagd"];
const STILE = ["locker","lernen","rekord"];
const kosten = { pushInfo:3, entfernen:6, bestaetigen:8, pushKey: 12, pushOn: 12, pushOff: 3, platz: 1, schreiben: 18, suche: 9, list: 1, holen: 1, join: 3, leave: 3, post: 6 };
const clients = new Map();
let minute = 0;

function reply(body, status = 200) {
  return Response.json(body, { status, headers: { "Cache-Control": "no-store" } });
}
async function digest(value) {
  const bytes = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(value));
  return Array.from(new Uint8Array(bytes), b => b.toString(16).padStart(2, "0")).join("");
}
const nameOk = name => typeof name === "string" && !!name.trim() &&
  Array.from(name).length <= 20 && !/[<>&"'`\p{Cc}\p{Cf}]/u.test(name);
const bildOk = bild => Number.isInteger(bild) && bild >= 0 && bild < 24 ? bild : 0;

/* KV braucht bis zu einer Minute, bis ein anderer Standort einen neuen Eintrag sieht. Der Zwischenspeicher am
   gleichen Cloudflare-Standort ist sofort aktuell. Darum wird beides gelesen und zusammengelegt. */
function ablage(origin) {
  const lager = globalThis.caches?.default;
  const adresse = was => new Request(origin + "/api/arcade-online?ablage=" + was);
  return {
    async lies(was) {
      try { return await (await lager?.match(adresse(was)))?.json() ?? null; } catch { return null; }
    },
    async leg(was, wert, sekunden) {
      try {
        await lager?.put(adresse(was), Response.json(wert, { headers: { "Cache-Control": "public, max-age=" + sekunden } }));
      } catch { /* ohne Zwischenspeicher dauert es nur länger */ }
    },
  };
}

async function anwesende(kv, lager) {
  const jetzt = Date.now(), alle = new Map();
  let liste = await lager.lies("liste");
  if (!liste) {
    liste = [];
    let cursor;
    do {
      const seite = await kv.list({ prefix: DA, cursor, limit: 1000 }).catch(() => null);
      if (!seite) break; // Tagesgrenze erreicht: dann gilt, was der Standort selbst weiss
      for (const key of seite.keys) if (key.metadata) liste.push({ ...key.metadata, id: key.name.slice(DA.length, DA.length + 16) });
      if (seite.list_complete) break;
      cursor = seite.cursor;
    } while (cursor && liste.length < 3000);
    await lager.leg("liste", liste, 90); // KV zählt jedes Auflisten, darum gilt eine Liste anderthalb Minuten
  }
  // Wer sich gerade erst angemeldet hat, steht hier schon, bevor KV es weiss.
  for (const p of [...liste, ...Object.values(await lager.lies("neu") || {})]) {
    if (!(p.seen > jetzt - KV_FRIST * 1000)) continue;
    if (!(alle.get(p.id)?.seen > p.seen)) alle.set(p.id, p);
  }
  // Überall dieselbe Frist von 15 Minuten. Ein explizites Abmelden hat keinen Namen.
  return [...alle.values()].filter(p => p.name);
}
// Parallele Anmeldungen am selben Standort dürfen sich in der Liste nicht überschreiben.
let speichern = Promise.resolve();
function merke(lager, person) {
  speichern = speichern.catch(() => {}).then(() => eintragen(lager, person));
  return speichern;
}
async function eintragen(lager, person) {
  const neu = await lager.lies("neu") || {}, alt = Date.now() - KV_FRIST * 1000;
  for (const id in neu) if (neu[id].seen < alt) delete neu[id];
  neu[person.id] = person;
  await lager.leg("neu", neu, KV_FRIST);
}

async function warteAufSchreibfenster(zeit) {
  const pause = 1100 - (Date.now() - zeit);
  if (pause > 0) await new Promise(r => setTimeout(r, Math.min(1100,pause)));
}

function briefe(...listen) {
  const jetzt = Date.now(), alle = new Map();
  for (const liste of listen) for (const b of Array.isArray(liste) ? liste : [])
    if (b?.id && b.zeit > jetzt - POST_FRIST * 1000) alle.set(b.id, b);
  const neu = [...alle.values()].sort((a, b) => b.zeit - a.zeit);
  let post = 0, chat = 0;
  return neu.filter(b => CHATART.includes(b.art) ? ++chat <= 24 : ++post <= 10).reverse();
}
async function kasten(kv, lager, wer) {
  const [nah, eben] = await Promise.all([lager.lies("post-" + wer), lager.lies("geholt-" + wer)]);
  if (eben) return briefe(nah);
  const fern = await kv.get(POST + wer, "json").catch(() => null), alle = briefe(fern, nah);
  await Promise.all([lager.leg("geholt-" + wer, 1, 20), alle.length && lager.leg("post-" + wer, alle, POST_FRIST)]);
  return alle;
}

// Eigenes Fach für bewusst veröffentlichte Beiträge. Private Post bleibt getrennt.
// Ein Schlüssel pro Nachricht verhindert verlorene Beiträge bei gleichzeitigem Senden.
const PLATZ = "arcade:platz:v1:", WOCHE = 7 * 86400;
function zusammen(...listen) {
  const neu = new Map();
  for (const m of listen.flat()) {
    if (m?.id && m.zeit > Date.now() - WOCHE * 1000) neu.set(m.id, m);
  }
  return [...neu.values()].sort((a,b)=>a.zeit-b.zeit || b.id.localeCompare(a.id)).slice(-100);
}
async function platzLesen(kv, lager) {
  let liste = await lager.lies("platz-liste");
  if (!liste) {
    liste = [];
    let cursor;
    do {
      const seite = await kv.list({prefix:PLATZ, limit:100, cursor});
      for (const key of seite.keys) if (key.metadata) liste.push(key.metadata);
      if (seite.list_complete) break;
      cursor = seite.cursor;
    } while (cursor && liste.length < 100);
    await lager.leg("platz-liste",liste,60);
  }
  return zusammen(liste,await lager.lies("platz-neu") || []);
}
let platzSchreiben = Promise.resolve();
async function platzSenden(kv,lager,person,ich,text) {
  const zeit = Date.now();
  const beitrag = {id:crypto.randomUUID(),von:ich,name:person.name,bild:bildOk(person.bild),zeit,text};
  const key = PLATZ + String(9999999999999-zeit).padStart(13,"0") + ":" + beitrag.id;
  await kv.put(key,"1",{metadata:beitrag,expirationTtl:WOCHE});
  platzSchreiben = platzSchreiben.catch(()=>{}).then(async()=>{
    const neu = await lager.lies("platz-neu") || [];
    await lager.leg("platz-neu",zusammen(neu,[beitrag]).filter(m=>m.zeit>Date.now()-120000),120);
  });
  await platzSchreiben;
  return beitrag;
}

export async function onRequest({ request, env, waitUntil }) {
  const h = request.headers;
  if (request.method !== "POST") return reply({}, 405);
  const origin = new URL(request.url).origin;
  if (h.get("Origin") !== origin ||
      (h.has("Sec-Fetch-Site") && h.get("Sec-Fetch-Site") !== "same-origin")) return reply({}, 403);
  if (h.get("Content-Type") !== "application/json" || h.has("Content-Encoding")) return reply({}, 415);
  if (!request.body || Number(h.get("Content-Length")) > 512) return reply({}, 413);
  const reader = request.body.getReader();
  const buf = new Uint8Array(512);
  let length = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    if (length + value.length > buf.length) {
      reader.cancel().catch(() => {});
      return reply({}, 413);
    }
    buf.set(value, length);
    length += value.length;
  }
  let data;
  try { data = JSON.parse(new TextDecoder().decode(buf.subarray(0, length))); }
  catch { return reply({}, 400); }
  const { action, token, name, bild, spiel, an, art, raum } = data || {};
  if (action === "suche" && !(spiel === "" || ((spiel==="offen" || SPIELE.includes(spiel)) && STILE.includes(art)))) return reply({}, 400);
  if (typeof action !== "string" || !Object.hasOwn(kosten, action) ||
      (!((action === "list" || action === "platz") && token === undefined) &&
       (typeof token !== "string" || !/^[0-9a-f]{64}$/.test(token)))) return reply({}, 400);
  if ((action === "join" || (action === "post" && !CHATART.includes(art))) && !nameOk(name)) return reply({}, 400);
  const gruppe=typeof spiel==="string" && spiel.startsWith("gruppe") &&
    spiel!=="gruppeminis" && SPIELE.includes(spiel.slice(6));
  if (spiel !== undefined && spiel !== "" && (typeof spiel !== "string" || (!gruppe && !SPIEL.test(spiel) && !SPIELE.includes(spiel)))) return reply({}, 400);
  if (action === "post" && (typeof an !== "string" || !/^[0-9a-f]{16}$/.test(an) || !ARTEN.includes(art) ||
      (raum !== undefined && (typeof raum !== "string" || !(spiel === "menschheit" ? /^[a-f0-9]{64}$/ : gruppe ? /^[a-f0-9]{32}$/ : RAUM).test(raum))) ||
      (art === "einladung" && !(spiel && raum)))) return reply({}, 400);

  const dialog = action === "post" && CHATART.includes(art);
  if (dialog && (raum || spiel ||
      (art !== "chatfrage" && (typeof data.kanal !== "string" || !/^[a-f0-9-]{36}$/.test(data.kanal))) ||
      (art === "chat" && (typeof data.text !== "string" || !data.text.trim() ||
        data.text.length > 96 || /[\p{Cc}\u202a-\u202e\u2066-\u2069]/u.test(data.text))))) return reply({}, 400);
  const kv = env.RIFT_KV;
  if (!kv) return reply({}, 503);
  try {
    const slot = Math.floor(Date.now() / 60000);
    if (slot !== minute) { clients.clear(); minute = slot; }
    const id = await digest(slot + ":" + h.get("CF-Connecting-IP"));
    if (!clients.has(id) && clients.size >= 4096) return reply({}, 429);
    const cost = (clients.get(id) || 0) + kosten[action];
    if (cost > 150) return reply({}, 429);
    clients.set(id, cost);

    // Nur die Briefnummer zum leeren Push. Die Adresse bleibt beim Push-Dienst.
    if(action==="pushInfo"){
      const hinweis=await kv.get("arcade:hinweis:"+token,"json");
      return reply(hinweis?.bis>Date.now()?hinweis:{});
    }
    const lager = ablage(origin);
    const lang = token && await digest(token), ich = lang && lang.slice(0, 16);
    if (action === "platz") return reply({beitraege:await platzLesen(kv,lager),ich:ich || ""});
    const freunde=async wer=>(await kv.get(FREUNDE+wer,"json")||[]).filter(p=>p.bis>Date.now());
    if (action === "list") return reply({
      ...(ich && data.freunde===true?{freunde:await freunde(ich).catch(()=>[])}:{}),
      players: (await anwesende(kv, lager)).map(p => ({
        id: p.id, name: p.name, bild: bildOk(p.bild), spiel: p.spiel || "", self: p.id === ich,
        stadt: p.stadt || undefined,
        // Ein Lebenszeichen kommt etwa alle zwei Minuten. Keine präzisen Zeiten veröffentlichen.
        inaktiv: p.seen < Date.now()-180000 || undefined,
        lobby: p.lobby==="frei"&&p.seen<Date.now()-180000 ? undefined : p.lobby || undefined,
        auto: p.auto || undefined, suche: p.suche?.bis > Date.now() ? p.suche : null,
      })),
    });
    if (action === "holen") return reply({ post: await kasten(kv, lager, ich) });
    if (action === "leave") {
      if (await kv.get(PUSH + ich).catch(()=>null)) await kv.delete(PUSH + ich);
      await kv.delete(DA + lang).catch(() => {});
      await merke(lager, { id: ich, name: "", seen: Date.now(), kv: 1 });
      return reply({ ok: true });
    }
    const profil = async () => (await lager.lies("neu"))?.[ich] ||
      (await kv.getWithMetadata?.(DA + lang).catch(() => null))?.metadata;
    if (action === "pushKey" || action === "pushOn" || action === "pushOff") {
      if (action !== "pushOff" && !(await profil())?.name) return reply({},409);
      return await pushEinstellung(kv, ich, action, data.endpoint);
    }
    if(action==="bestaetigen"||action==="entfernen"){
      if(typeof an!=="string"||!/^[a-f0-9]{16}$/.test(an)||an===ich)return reply({},400);
      const [meine,andere]=await Promise.all([freunde(ich),freunde(an)]);
      const neu=meine.filter(p=>p.id!==an),gegen=andere.filter(p=>p.id!==ich);
      if(action==="bestaetigen"){
        const frage=(await kasten(kv,lager,ich)).find(b=>b.art==="freund"&&b.von===an&&b.id===data.brief);
        const person=await profil();
        if(!frage||!person?.name||neu.length>=40||gegen.length>=40)return reply({},409);
        // Eine frühere Zustimmung darf nach dem Entfernen nicht erneut gelten.
        const verbraucht=FREUNDE+"frage:"+ich+":"+frage.id;
        if(await kv.get(verbraucht))return reply({},409);
        await kv.put(verbraucht,"1",{expirationTtl:POST_FRIST});
        const bis=Date.now()+PUSH_TTL*1000;
        neu.push({id:an,name:frage.name,bild:frage.bild,bis});
        gegen.push({id:ich,name:person.name,bild:bildOk(person.bild),bis});
      }else if(neu.length===meine.length)return reply({},409);
      await Promise.all([[ich,neu],[an,gegen]].map(([id,liste])=>
        kv.put(FREUNDE+id,JSON.stringify(liste),{expirationTtl:PUSH_TTL})));
      return reply({ok:true,freunde:neu});
    }
    if (action === "schreiben") {
      if (data.oeffentlich !== true || typeof data.text !== "string" || !data.text.trim() ||
          data.text.length > 96 || /[\p{Cc}\u202a-\u202e\u2066-\u2069]/u.test(data.text)) return reply({},400);
      const person = await profil();
      if (!person?.name || person.seen <= Date.now()-KV_FRIST*1000) return reply({},409);
      return reply({beitrag:await platzSenden(kv,lager,person,ich,data.text.trim())});
    }
    async function gesuch(alt, suche) {
      const person = {name:alt.name, bild:alt.bild, stadt:alt.stadt, spiel:alt.spiel, seen:Date.now(), suche};
      // KV erlaubt nur einen Schreibzugriff pro Schlüssel und Sekunde.
      const pause = 1100 - (Date.now() - (alt.kv || alt.seen));
      if (pause > 0) await new Promise(r => setTimeout(r, Math.min(1100,pause)));
      await kv.put(DA + lang,"1",{expirationTtl: KV_FRIST, metadata:person});
      await merke(lager,{...person,id:ich,kv:Date.now()});
    }
    if (action === "suche" || action === "join") {
      const alt = await profil();
      if (action === "suche") {
        if (!alt?.name) return reply({},409);
        const suche = spiel ? {spiel, art, bis: Date.now() + 600000} : null;
        await gesuch(alt,suche);
        return reply({ok:true, suche});
      }
      const person = { name: name.trim(), bild: bildOk(bild), spiel: spiel || "", seen: Date.now() };
      // Die kurzlebige WebRTC-Adresse gehört nur zum aktuellen Besuch auf /spiele.
      if (typeof data.stadt==="string" && /^[a-f0-9]{32}$/.test(data.stadt)) person.stadt=data.stadt;
      if (data.lobby === "aus" && !alt?.lobby && alt?.stadt===person.stadt) return reply({ok:true,id:ich});
      // Die Zweierlobby gilt für die ganze Anwesenheit, unabhängig von zeitlich begrenzten Spielgesuchen.
      if (data.lobby === "frei" || data.lobby === "voll") person.lobby = data.lobby;
      else if (data.lobby !== "aus" && alt?.lobby && alt.seen > Date.now() - KV_FRIST*1000) person.lobby = alt.lobby;
      if (data.lobby === "frei" && data.auto === true) person.auto = true;
      if (alt?.suche?.bis > Date.now() && !(data.lobby && alt.suche.spiel === "offen")) person.suche = alt.suche;
      let stand = alt?.name === person.name && alt.bild === person.bild ? alt.kv : 0;
      if ((person.stadt && alt?.stadt!==person.stadt) || alt?.lobby !== person.lobby || alt?.auto !== person.auto || (person.lobby === "frei" && alt?.spiel !== person.spiel)) {
        await warteAufSchreibfenster(alt?.kv || alt?.seen);
        stand = 0;
      }
      if (!(stand > Date.now() - KV_TAKT * 1000)) {
        await kv.put(DA + lang, "1", { expirationTtl: KV_FRIST, metadata: person }).then(() => { stand = Date.now(); }).catch(() => { stand = 0; });
      }
      await merke(lager, { ...person, id: ich, kv: stand });
      return reply({ ok: true, id: ich });
    }
    if (an === ich) return reply({}, 400);
    // Eine neue Nachricht derselben Art vom selben Absender ersetzt die alte.
    const brief = { id: crypto.randomUUID().slice(0, 13), von: ich, name: dialog ? "" : name.trim(), bild: bildOk(bild), art,
      spiel: spiel || "", raum: raum || "", zeit: Date.now() };
    if(art==="freund"||data.freund===true){
      const person=await profil();
      if(!person?.name || !(person.seen>Date.now()-KV_FRIST*1000))return reply({},409);
      brief.name=person.name;
      brief.bild=bildOk(person.bild);
      if(art==="freund"){
        if(raum||spiel||!(await anwesende(kv,lager)).some(p=>p.id===an))return reply({},409);
      }else{
        if(art!=="einladung"||spiel!=="spielraum"||!/^[a-f0-9]{20}$/.test(raum))return reply({},400);
        const [a,b]=await Promise.all([freunde(ich),freunde(an)]);
        if(!a.some(p=>p.id===an)||!b.some(p=>p.id===ich))return reply({},403);
        brief.freund=true;
      }
    }
    if (dialog) {
      const profilDaten = await profil();
      if (!profilDaten?.name) return reply({}, 409);
      brief.name = profilDaten.name;
      brief.bild = bildOk(profilDaten.bild);
      brief.kanal = art === "chatfrage" ? crypto.randomUUID() : data.kanal;
      const paar = [ich, an].sort().join("-");
      const key = CHAT + paar + ":" + brief.kanal;
      const zustimmung = art === "chatfrage" ? null : await lager.lies(key) || await kv.get(key, "json");
      if (art === "chatja" || art === "chatnein") {
        if (zustimmung?.bis === 0) return reply({},403);
        const eingang = await kasten(kv, lager, ich);
        if (!eingang.some(b => b.von === an && b.art === "chatfrage" && b.kanal === data.kanal)) return reply({},409);
      }
      if (art === "chat" || art === "chatende") {
        if (zustimmung?.kanal !== data.kanal || zustimmung.bis <= Date.now()) return reply({},403);
        if (art === "chat") brief.text = data.text.trim();
      }
      if (art === "chatja" || art === "chatende" || art === "chatnein") {
        if (zustimmung) await warteAufSchreibfenster(zustimmung.zeit);
        const eintrag = {kanal:data.kanal, zeit: Date.now(), bis:art === "chatja" ? Date.now() + DAUER * 1000 : 0};
        await kv.put(key, JSON.stringify(eintrag), {expirationTtl:DAUER});
        await lager.leg(key, eintrag, 20);
      }
    }
    // Nur das eigene Gesuch zum angenommenen Spiel beenden, nie das des Einladenden.
    if (art === "ja" && spiel) {
      const alt = await profil();
      if (alt?.suche?.spiel === spiel && alt.suche.bis > Date.now()) {
        // Auch wenn KV gerade drosselt, muss die private Antwort ankommen.
        await gesuch(alt, null).catch(() => merke(lager, {...alt,id:ich,suche:null,seen:Date.now(),kv:0}));
      }
    }
    const vorher = await kasten(kv, lager, an);
    const neu = briefe(vorher.filter(b => art === "chat" || b.von !== ich || b.art !== art), [brief]);
    if (dialog) {
      // Ein Datensatz pro Postfach. Bei einer Drosselung keine erfolgreiche Zustellung vortäuschen.
      await warteAufSchreibfenster(vorher.at(-1)?.zeit);
      await kv.put(POST + an, JSON.stringify(neu), {expirationTtl:POST_FRIST});
      await lager.leg("post-" + an, neu, POST_FRIST);
      return reply({ok:true, kanal:brief.kanal, zeit:brief.zeit});
    }
    // Standortübergreifende Einladungen brauchen den gemeinsamen Speicher.
    // Bei einem Schreibfehler darf der Gastgeber nicht allein ins Spiel wechseln.
    if (art === "einladung") await warteAufSchreibfenster(vorher.at(-1)?.zeit);
    try {
      await kv.put(POST + an, JSON.stringify(neu), { expirationTtl: POST_FRIST });
    } catch (e) {
      // Der lokale Briefkasten erreicht nur Spieler an diesem Standort.
      if (art === "einladung") {
        const ziel = (await lager.lies("neu"))?.[an];
        if (!ziel?.name || ziel.seen <= Date.now() - KV_FRIST * 1000) throw e;
      }
    }
    await lager.leg("post-" + an, neu, POST_FRIST);
    // Nur bestätigte Online-Absender. Ein Push trägt keinerlei Spieler- oder Raumdaten.
    if (waitUntil && (art==="einladung" || (art==="ja" && ["offen","spielraum"].includes(spiel)))) {
      waitUntil((async()=>{
        const sender=await profil();
        if (!sender?.name || sender.seen < Date.now()-KV_FRIST*1000) return;
        await benachrichtige(kv,lager,an,brief);
      })().catch(()=>{}));
    }
    return reply({ ok: true });
  } catch { return reply({}, 503); }
}

// Pro Gerät ein VAPID-Schlüssel. Der private Teil bleibt im bestehenden KV.
// Die Browser erhalten einen leeren Web Push (RFC 8030), der Service Worker zeigt einen festen Text.
const FREUNDE="arcade:freunde:v1:";
const PUSH="arcade:push:v1:", PUSH_TTL=30*86400;
function url64(bytes) {
  return btoa(String.fromCharCode(...new Uint8Array(bytes))).replace(/=/g,"").replace(/\+/g,"-").replace(/\//g,"_");
}
function pushZiel(endpoint) {
  if(typeof endpoint!=="string" || endpoint.length>360) return null;
  try {
    const u=new URL(endpoint);
    if(u.protocol!=="https:" || u.port || u.username || u.password || u.hash || u.search) return null;
    if(u.hostname==="fcm.googleapis.com" && /^\/(fcm|wp)\/[^/]+/.test(u.pathname)) return u;
    if(u.hostname==="updates.push.services.mozilla.com" && u.pathname.startsWith("/wpush/")) return u;
    if(u.hostname==="web.push.apple.com" && u.pathname.length>12) return u;
  } catch {}
  return null;
}
async function pushEinstellung(kv, ich, art, endpoint) {
  const key=PUSH+ich;
  if(art==="pushOff") {await kv.delete(key);return reply({ok:true})}
  let record=await kv.get(key,"json");
  if(art==="pushKey") {
    if(!record){
      const pair=await crypto.subtle.generateKey({name:"ECDSA",namedCurve:"P-256"},true,["sign","verify"]);
      record={pub:url64(await crypto.subtle.exportKey("raw",pair.publicKey)),priv:await crypto.subtle.exportKey("jwk",pair.privateKey),zeit:Date.now()};
      await kv.put(key,JSON.stringify(record),{expirationTtl:600});
    }
    return reply({key:record.pub});
  }
  const target=pushZiel(endpoint);
  if(!target || !record) return reply({},400);
  await warteAufSchreibfenster(record.zeit);
  record.endpoint=target.href;
  record.zeit=Date.now();
  await kv.put(key,JSON.stringify(record),{expirationTtl:PUSH_TTL});
  return reply({ok:true});
}
async function benachrichtige(kv,lager,an,brief) {
  const sperre="push-pause-"+an;
  if(await lager.lies(sperre))return;
  const record=await kv.get(PUSH+an,"json");
  const u=pushZiel(record?.endpoint);
  if(!u)return;
  await lager.leg(sperre,true,25);
  // Eine konkrete Einladung pro Benachrichtigung. Normale Zusagen leeren die Zuordnung.
  const ziel="arcade:hinweis:"+await digest(u.href);
  await kv.put(ziel,JSON.stringify(brief.freund?{id:brief.id,bis:brief.zeit+POST_FRIST*1000}:{}),{expirationTtl:POST_FRIST}).catch(()=>{});
  const enc=new TextEncoder();
  const json=value=>url64(enc.encode(JSON.stringify(value)));
  const unsigned=json({typ:"JWT",alg:"ES256"})+"."+json({aud:u.origin,exp:Math.floor(Date.now()/1000)+3600,sub:"https://abannews.com/impressum"});
  const key=await crypto.subtle.importKey("jwk",record.priv,{name:"ECDSA",namedCurve:"P-256"},false,["sign"]);
  const sig=await crypto.subtle.sign({name:"ECDSA",hash:"SHA-256"},key,enc.encode(unsigned));
  const res=await fetch(u.href,{method:"POST",redirect:"error",headers:{
    Authorization:"vapid t="+unsigned+"."+url64(sig)+", k="+record.pub,TTL:"150",Urgency:"high"
  }});
  if(res.status===404 || res.status===410)await kv.delete(PUSH+an);
}
