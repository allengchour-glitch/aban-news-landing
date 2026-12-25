#!/usr/bin/env node
// Geräusche und Musik mit ElevenLabs aufnehmen, für Spiele und Videos (Workflow «Klänge aufnehmen», nur Handstart).
//
// Die Liste kommt aus der Datei LISTE oder aus der Eingabe «liste» des Handstarts. Diese wird aus der Ereignisdatei gelesen:
// Protokolle und Artefakte dieses Repos sind öffentlich, darum stehen Namen und Texte nie im Protokoll. Mit einem öffentlichen
// Schlüssel (Eingabe «schluessel») verlässt nur ein verschlüsseltes Paket den Läufer.
//
//   Geräusch:         {"name":"wind","text":"soft winter wind","sekunden":20,"schleife":true,"treue":0.4}
//   Musik:            {"name":"thema","art":"musik","text":"solo harmonica waltz, instrumental only","sekunden":60}
//   Musik in Teilen:  {"name":"thema","art":"musik","teile":[{"text":"[Intro]","sekunden":8,"mit":["solo harmonica"],"ohne":["drums"]}]}
//
// Preise laut elevenlabs.io/pricing/api (gelesen 25.12.2026): Geräusche 0,12 $ und Musik 0,15 $ je Minute. Geräusche ziehen
// laut Doku 40 Credits je Sekunde ab, Musik ist hier mit 50 geschätzt; der Lauf nennt am Ende, was wirklich abging.
// MAX_SEKUNDEN deckelt die bestellte Länge (Vorgabe 300). TROCKEN=true prüft und rechnet nur.
//
//   node automation/klang_aufnahme.mjs schluessel <ordner>                          Schlüsselpaar für einen Lauf anlegen
//   node automation/klang_aufnahme.mjs auspacken <paket> <geheim.pem> <ordner>      Paket entschlüsseln
import fs from 'node:fs';
import path from 'node:path';
import { createCipheriv, createDecipheriv, generateKeyPairSync, privateDecrypt, publicEncrypt, randomBytes } from 'node:crypto';
import { pathToFileURL } from 'node:url';

const API = 'https://api.elevenlabs.io';
export const MODELLE = {klang: 'eleven_text_to_sound_v3', musik: 'music_v2_5'};
const FORMAT = 'mp3_44100_128', KOPF = 'KLANG1\n', JE_SEKUNDE = {klang: 40, musik: 50};
const zahl = x => typeof x === 'number' && Number.isFinite(x);
export const art = e => e.art ?? 'klang';
export const sekunden = e => e.teile ? e.teile.reduce((n, t) => n + t.sekunden, 0) : e.sekunden;
export const credits = liste => Math.ceil(liste.reduce((n, e) => n + sekunden(e) * JE_SEKUNDE[art(e)], 0));

// Gibt die Fehler einer Liste zurück; leer heisst: darf aufgenommen werden. Nennt nur Nummern, nie Texte.
export function pruefe(liste, max = 300) {
  const f = [];
  if (!Array.isArray(liste) || !liste.length || liste.length > 60) return ['Liste braucht 1 bis 60 Einträge'];
  const namen = new Set();
  liste.forEach((e, i) => {
    const nr = `Eintrag ${i + 1}: `, sag = (bed, t) => { if (!bed) f.push(nr + t); };
    if (!e || typeof e !== 'object') { f.push(nr + 'kein Objekt'); return; }
    sag(typeof e.name === 'string' && /^[a-z0-9][a-z0-9-]{1,39}$/.test(e.name), 'Name nur a-z, 0-9 und Bindestrich, 2 bis 40 Zeichen');
    sag(!namen.has(e.name), 'Name kommt doppelt vor');
    namen.add(e.name);
    if (!Object.hasOwn(JE_SEKUNDE, art(e))) { f.push(nr + 'Art ist klang oder musik'); return; }
    const musik = art(e) === 'musik';
    if (musik && e.teile) {
      sag(Array.isArray(e.teile) && e.teile.length > 0 && e.teile.length <= 30, '1 bis 30 Teile');
      sag(e.text === undefined && e.sekunden === undefined, 'entweder Teile oder Text mit Sekunden');
      for (const t of Array.isArray(e.teile) ? e.teile : []) {
        sag(zahl(t?.sekunden) && t.sekunden >= 3 && t.sekunden <= 120, 'ein Teil dauert 3 bis 120 Sekunden');
        sag(typeof t?.text === 'string', 'ein Teil braucht Text (Abschnitt, Laute, Anweisungen)');
        sag(Array.isArray(t?.mit) && t.mit.length > 0 && t.mit.length <= 50, 'ein Teil braucht 1 bis 50 Stile');
        sag(t?.ohne === undefined || Array.isArray(t.ohne) && t.ohne.length <= 50, 'höchstens 50 Stile ausschliessen');
      }
    } else {
      sag(!e.teile, 'Teile gibt es nur bei Musik');
      sag(typeof e.text === 'string' && e.text.trim().length >= 5 && e.text.length <= (musik ? 4000 : 450), 'Text fehlt oder ist zu lang');
      sag(zahl(e.sekunden) && (musik ? e.sekunden >= 3 && e.sekunden <= 600 : e.sekunden >= .5 && e.sekunden <= 30), musik ? 'Musik dauert 3 bis 600 Sekunden' : 'ein Geräusch dauert 0,5 bis 30 Sekunden');
    }
    sag(e.schleife === undefined || !musik && typeof e.schleife === 'boolean', 'Schleife nur bei Geräuschen');
    sag(e.treue === undefined || !musik && zahl(e.treue) && e.treue >= 0 && e.treue <= 1, 'Treue 0 bis 1, nur bei Geräuschen');
  });
  if (!f.length) {
    const s = liste.reduce((n, e) => n + sekunden(e), 0);
    if (s > max) f.push(`${Math.ceil(s)} Sekunden bestellt, der Deckel liegt bei ${max}`);
  }
  return f;
}

// Adresse und Körper der Anfrage zu einem Eintrag.
export function anfrage(e) {
  if (art(e) === 'klang') return {url: `${API}/v1/sound-generation?output_format=${FORMAT}`, body: {text: e.text, duration_seconds: e.sekunden, loop: e.schleife === true, prompt_influence: e.treue ?? .3, model_id: MODELLE.klang}};
  const url = `${API}/v1/music?output_format=${FORMAT}`;
  if (!e.teile) return {url, body: {prompt: e.text, music_length_ms: Math.round(e.sekunden * 1000), model_id: MODELLE.musik}};
  return {url, body: {model_id: MODELLE.musik, composition_plan: {chunks: e.teile.map(t => ({text: t.text, duration_ms: Math.round(t.sekunden * 1000), positive_styles: t.mit, negative_styles: t.ohne ?? [], context_adherence: 'high'}))}}};
}

// Der Schlüssel darf nie in einer Meldung stehen, auch wenn ihn eine fremde Antwort zurückschickt.
export const sauber = (t, key) => (key ? String(t).split(key).join('***') : String(t)).replace(/sk_[A-Za-z0-9_-]{8,}/g, '***');

// Verschlüsselt {dateiname: Buffer}: ein Zufallsschlüssel (AES-256-GCM) für die Daten, er selbst mit RSA-OAEP für den Empfänger.
export function verpacken(dateien, oeffentlich) {
  const k = randomBytes(32), iv = randomBytes(12), c = createCipheriv('aes-256-gcm', k, iv);
  const klar = Buffer.from(JSON.stringify(Object.fromEntries(Object.entries(dateien).map(([n, b]) => [n, Buffer.from(b).toString('base64')]))));
  const d = Buffer.concat([c.update(klar), c.final()]);
  const kopf = {k: publicEncrypt({key: oeffentlich, oaepHash: 'sha256'}, k).toString('base64'), iv: iv.toString('base64'), tag: c.getAuthTag().toString('base64')};
  return Buffer.concat([Buffer.from(KOPF + JSON.stringify(kopf) + '\n'), d]);
}
export function auspacken(paket, geheim) {
  if (paket.subarray(0, KOPF.length).toString() !== KOPF) throw new Error('kein Klang-Paket');
  const ende = paket.indexOf(10, KOPF.length), kopf = JSON.parse(paket.subarray(KOPF.length, ende).toString());
  const d = createDecipheriv('aes-256-gcm', privateDecrypt({key: geheim, oaepHash: 'sha256'}, Buffer.from(kopf.k, 'base64')), Buffer.from(kopf.iv, 'base64'));
  d.setAuthTag(Buffer.from(kopf.tag, 'base64'));
  const j = JSON.parse(Buffer.concat([d.update(paket.subarray(ende + 1)), d.final()]).toString()), aus = {};
  for (const [n, b] of Object.entries(j)) {
    if (!/^[a-z0-9][a-z0-9-]*\.(mp3|json)$/.test(n)) throw new Error('unerlaubter Dateiname im Paket');
    aus[n] = Buffer.from(b, 'base64');
  }
  return aus;
}

export function eingabe(env) {
  if (env.LISTE) return {liste: JSON.parse(fs.readFileSync(env.LISTE, 'utf8')), schluessel: env.SCHLUESSEL ? fs.readFileSync(env.SCHLUESSEL, 'utf8') : ''};
  const i = JSON.parse(fs.readFileSync(env.GITHUB_EVENT_PATH, 'utf8')).inputs ?? {};
  return {liste: JSON.parse(i.liste), schluessel: (i.schluessel ?? '').trim()};
}

async function hole(e, key, holen, warte) {
  const {url, body} = anfrage(e);
  for (let versuch = 0; ; versuch++) {
    const r = await holen(url, {method: 'POST', headers: {'xi-api-key': key, 'content-type': 'application/json'}, body: JSON.stringify(body)});
    if (r.ok) {
      const b = Buffer.from(await r.arrayBuffer());
      if (b.length < 1500) throw new Error('Antwort zu kurz');
      return b;
    }
    const t = sauber((await r.text()).slice(0, 300), key);
    // Nur «zu viele Anfragen» wiederholen: Bei anderen Fehlern könnte ein zweiter Versuch doppelt kosten.
    if (r.status === 429 && versuch < 5) { await warte(4000 * (versuch + 1)); continue; }
    throw Object.assign(new Error(`HTTP ${r.status}`), {antwort: t, status: r.status});
  }
}

export async function lauf(env, {holen = fetch, warte = ms => new Promise(ok => setTimeout(ok, ms)), sag = console.log} = {}) {
  const key = (env.ELEVENLABS_API_KEY ?? '').trim(), max = Number(env.MAX_SEKUNDEN || 300), aus = env.AUS || 'klang-paket';
  let ein;
  try { ein = eingabe(env); } catch { sag('ABBRUCH: Liste nicht lesbar (kein gültiges JSON)'); return 2; }
  if (!zahl(max) || max <= 0) { sag('ABBRUCH: MAX_SEKUNDEN ist keine Zahl'); return 2; }
  const f = pruefe(ein.liste, max);
  if (f.length) { for (const t of f) sag('FEHLER ' + t); return 2; }
  if (ein.schluessel) try { publicEncrypt({key: ein.schluessel, oaepHash: 'sha256'}, Buffer.from('probe')); } catch { sag('ABBRUCH: öffentlicher Schlüssel nicht lesbar'); return 2; }
  const {liste} = ein, s = liste.reduce((n, e) => n + sekunden(e), 0);
  sag(`${liste.length} Aufnahmen, ${s.toFixed(1)} Sekunden, geschätzt ${credits(liste)} Credits`);
  if (/^(1|true)$/.test(env.TROCKEN ?? '')) return 0;
  if (!key) { sag('FEHLT: ELEVENLABS_API_KEY'); return 3; }
  const stand = async () => { const r = await holen(API + '/v1/user/subscription', {headers: {'xi-api-key': key}}); return r.ok ? r.json() : null; };
  const vor = await stand();
  if (!vor) { sag('ABBRUCH: Guthaben nicht lesbar'); return 5; }
  const frei = vor.character_limit - vor.character_count;
  sag(`Guthaben ${frei} von ${vor.character_limit}, Tarif ${vor.tier}`);
  if (frei < credits(liste)) { sag('ABBRUCH: Guthaben reicht nicht'); return 6; }
  const dateien = {}, bericht = [];
  for (const [i, e] of liste.entries()) {
    try {
      const b = await hole(e, key, holen, warte);
      dateien[e.name + '.mp3'] = b;
      bericht.push({...e, bytes: b.length});
      sag(`${i + 1}/${liste.length} ${art(e)} ${sekunden(e)} s, ${Math.round(b.length / 1024)} KB`);
    } catch (x) {
      bericht.push({...e, fehler: x.message, antwort: x.antwort});
      sag(`${i + 1}/${liste.length} FEHLER ${sauber(x.message, key)}`);
      // Kein Recht oder kein Guthaben: Jeder weitere Versuch scheitert gleich.
      if (x.status === 401 || x.status === 402 || x.status === 403) break;
    }
  }
  const nach = await stand();
  if (nach) sag(`Verbraucht ${nach.character_count - vor.character_count} Credits, frei ${nach.character_limit - nach.character_count}`);
  dateien['bericht.json'] = Buffer.from(JSON.stringify(bericht, null, 1));
  fs.mkdirSync(aus, {recursive: true});
  if (ein.schluessel) fs.writeFileSync(path.join(aus, 'klaenge.bin'), verpacken(dateien, ein.schluessel));
  else for (const [n, b] of Object.entries(dateien)) fs.writeFileSync(path.join(aus, n), b);
  const gut = bericht.filter(b => !b.fehler).length;
  sag(`${gut} von ${liste.length} aufgenommen`);
  return gut === liste.length ? 0 : 4;
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  const [was, a, b, c] = process.argv.slice(2);
  if (was === 'schluessel') {
    const p = generateKeyPairSync('rsa', {modulusLength: 3072, publicKeyEncoding: {type: 'spki', format: 'pem'}, privateKeyEncoding: {type: 'pkcs8', format: 'pem'}});
    fs.mkdirSync(a, {recursive: true});
    fs.writeFileSync(path.join(a, 'oeffentlich.pem'), p.publicKey);
    fs.writeFileSync(path.join(a, 'geheim.pem'), p.privateKey, {mode: 0o600});
  } else if (was === 'auspacken') {
    const d = auspacken(fs.readFileSync(a), fs.readFileSync(b, 'utf8'));
    fs.mkdirSync(c, {recursive: true});
    for (const [n, x] of Object.entries(d)) fs.writeFileSync(path.join(c, n), x);
    console.log(Object.keys(d).length + ' Dateien');
  } else process.exit(await lauf(process.env));
}
