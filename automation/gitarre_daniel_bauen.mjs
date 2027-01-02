// Nimmt die Erklärungen und Tipps der Reiter Gitarre und Percussion mit der Stimme Daniel
// (ElevenLabs, Sprechart «wie bisher») auf und schreibt Sprachpakete für das Gitarrenstudio:
//   AUS/daniel-g1.js … daniel-g7.js (Gitarre, je sechs Lektionen), daniel-p1.js … daniel-p5.js (Percussion)
//   AUS/mp3/<id>.mp3 zum Anhören, AUS/uebersicht.txt
// Jedes Paket trägt je Aufnahme {audio, lip}: MP3 als Base64 und die Lippenkurve
// (vier Kanäle Kiefer, breit, rund, geschlossen bei 50 Hz), gerechnet aus den Zeitmarken der Buchstaben.
// Kostet Credits (ein Credit je Zeichen). Deckel MAX_ZEICHEN (Vorgabe 16000). TROCKEN=1 rechnet nur.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const KEY = process.env.ELEVENLABS_API_KEY || process.env.XI || '';
const AUS = process.env.AUS || 'daniel-kurs';
const MAX = Number(process.env.MAX_ZEICHEN || 16000);
const TROCKEN = process.env.TROCKEN === '1';
const NUR = (process.env.NUR || '').split(',').filter(Boolean); // z. B. NUR=g1,p2
const API = 'https://api.elevenlabs.io';
const DANIEL = 'onwK4e9ZLuTAKqWW03F9';
const BITRATE = 64000;
const SETTINGS = {stability: .5, similarity_boost: .75, style: 0, use_speaker_boost: true};

// Die Seite schreibt nach Schweizer Art «ss». Die Stimme braucht «ß», sonst spricht sie den Vokal kurz.
const ESZETT = [[/\bFuss(es|schlag|)\b/g, 'Fuß$1'], [/\b(S|s)chliess/g, '$1chließ'], [/\banschliessend\b/g, 'anschließend'],
  [/\bgleichmässig/g, 'gleichmäßig'], [/\b(G|g)ross/g, '$1roß']];
export const sprechtext = t => ESZETT.reduce((s, [a, b]) => s.replace(a, b), t).replace(/[«»]/g, '"');

// Gleiche Kennungen wie clip() in studio.js.
export function auftraege(K, T, S, P, N = []) {
  const out = [], neu = (paket, id, text) => out.push({paket, id, text: sprechtext(text)});
  K.forEach((l, nr) => {
    const paket = 'g' + (Math.floor(nr / 6) + 1);
    if (l.solo) { neu(paket, 73 + nr - 36, S[nr - 36].text); neu(paket, 77 + nr - 36, S[nr - 32].text); }
    else { neu(paket, nr, l.speech); if (nr >= 14) neu(paket, 46 + nr - 14, T[nr - 14].text); }
  });
  P.forEach((l, nr) => {
    if (l.slug && l.slug !== 'drumming') { neu('z', 133 + nr - 26, l.speech); neu('z', 137 + nr - 26, l.tip); return; }
    if (l.slug) return; // Drumming spricht Daniel schon (Reisestimme)
    const paket = 'p' + (Math.floor(nr / 6) + 1);
    neu(paket, 81 + nr, l.speech); neu(paket, 107 + nr, l.tip);
  });
  // Paket z: kurze Sätze, die alle Lektionen brauchen (Lob nach dem Takt-Test, Toncheck, Noten-Tipps).
  ZUSATZ.forEach(([id, text]) => neu('z', id, text));
  N.forEach((t, i) => neu('z', 68 + i, t));
  return out;
}

// Lob nach dem Takt-Test (studio.js, comment) und Hinweise des Tonchecks (toncheck.js, advice).
export const ZUSATZ = [
  [36, 'Das sitzt! Erhöhe das Tempo um fünf Schläge pro Minute.'],
  [37, 'Sehr gut. Spiele die Pausen noch einmal bewusst.'],
  [38, 'Etwas früh. Warte auf den Klick.'],
  [39, 'Etwas spät. Hol früher aus.'],
  [40, 'Übe einen Takt in Ruhe bei kleinerem Tempo.'],
  [42, 'Geschafft! Alle Töne sitzen sauber. Nimm dir jetzt die nächste Übung vor.'],
  [43, 'Zupf die Saite ruhig an und lass sie klingen. Halte den Ton einen Moment, dann höre ich ihn sauber.'],
  [44, 'Der Ton ist etwas zu tief. Drück die Saite fest und knapp hinter dem Bundstäbchen.'],
  [45, 'Der Ton ist etwas zu hoch. Drück weniger fest und zieh die Saite nicht zur Seite.'],
];

// Mundform je Buchstabe: [Kiefer, breit, rund, geschlossen].
const FORM = {a: [.9, .3, 0, 0], ä: [.75, .5, 0, 0], e: [.5, .7, 0, 0], i: [.25, .9, 0, 0], y: [.25, .9, 0, 0],
  o: [.55, 0, .8, 0], ö: [.5, .2, .7, 0], u: [.3, 0, .95, 0], ü: [.3, .2, .85, 0],
  m: [0, 0, 0, 1], b: [0, 0, 0, 1], p: [0, 0, 0, 1], f: [.12, .2, 0, .35], v: [.12, .2, 0, .35], w: [.12, 0, .4, .2]};
const KONSONANT = [.2, .3, 0, 0];
export function lippen(zeichen, start, ende, dauer) {
  const n = Math.max(2, Math.ceil(dauer * 50)), bytes = Buffer.alloc(n * 4);
  let k = 0;
  for (let i = 0; i < n; i++) {
    const t = (i + .5) / 50;
    while (k < zeichen.length - 1 && ende[k] <= t) k++;
    if (!(start[k] <= t && t < ende[k])) continue;
    const c = (zeichen[k] || '').toLowerCase();
    const f = FORM[c] || (/[a-zß]/.test(c) ? KONSONANT : null);
    if (f) for (let j = 0; j < 4; j++) bytes[i * 4 + j] = Math.round(f[j] * 255);
  }
  return bytes.toString('base64');
}

export const paketText = (name, clips) => `/* Daniel · ElevenLabs · Kurs ${name}. Sprachaufnahmen mit Lippenkurve. */\n` +
  `Object.assign(window.Danielkurs=window.Danielkurs||{},${JSON.stringify(clips)});\n`;
export const sauber = (text, key) => key ? String(text).split(key).join('***') : String(text);

// Die Noten-Tipps stehen in noten.js als Liste `tips` (Knöpfe «Tipp hören» = Stimme 68 bis 72).
export function notenTipps() {
  const q = fs.readFileSync(new URL('../gitarrenstudio-assets/noten.js', import.meta.url), 'utf8');
  const m = /const tips=\[([\s\S]*?)\];/.exec(q);
  if (!m) throw new Error('noten.js: Liste tips fehlt');
  return [...m[1].matchAll(/'([^']+)'/g)].map(x => x[1].replace(/\bkleine 8\b/, 'kleine Acht'));
}

function lade() {
  const req = createRequire(import.meta.url), W = globalThis.window = globalThis.window || {};
  for (const f of ['kurs', 'tipps', 'solo', 'percussion']) req('../gitarrenstudio-assets/' + f + '.js');
  return [W.KURS, W.TIPPS, W.SOLOSTIMME, W.PERCUSSION, notenTipps()];
}

async function aufnahme(stimme, text) {
  for (let versuch = 0; ; versuch++) {
    const r = await fetch(`${API}/v1/text-to-speech/${stimme}/with-timestamps?output_format=mp3_44100_64`, {method: 'POST',
      headers: {'xi-api-key': KEY, 'content-type': 'application/json'},
      body: JSON.stringify({text, model_id: 'eleven_multilingual_v2', voice_settings: SETTINGS})});
    if (r.ok) return r.json();
    const t = sauber((await r.text()).slice(0, 240), KEY);
    if ((r.status === 429 || r.status >= 500) && versuch < 4) { await new Promise(ok => setTimeout(ok, 2500 * (versuch + 1))); continue; }
    throw new Error(`HTTP ${r.status} ${t}`);
  }
}

// NUR=pruefen und MAX_ZEICHEN=0 prüfen den Tonzugang des Studios,
// auch wenn die separate Kontingentprüfung einen anderen Zugang nutzt.
// Nur die Betriebsbereitschaft melden. Keine Kontodaten oder API-Antworten.
export async function zugang(key, holen = fetch) {
  if (!key?.trim()) return 'Zugang nicht eingerichtet';
  const lese = pfad => holen(API + '/v1/' + pfad, {method:'GET', redirect:'error',
    headers: {'xi-api-key': key.trim()}, signal: AbortSignal.timeout(8000)});
  const abo = await lese('user/subscription');
  let kontingent = 'Kontingent nicht lesbar (HTTP ' + abo.status + ')';
  if (abo.ok) {
    const daten = await abo.json();
    const frei = daten.character_limit - daten.character_count;
    if (Number.isFinite(frei)) kontingent = frei >= 1500 ? 'Kontingent für kurze Unterrichtsansagen verfügbar' :
      frei >= 9 ? 'Kontingent knapp' : 'Kontingent erschöpft';
  }
  if (abo.status === 401) {
    const art = (await abo.json().catch(() => null))?.detail?.status;
    if (['invalid_api_key','missing_permissions','quota_exceeded','detected_unusual_activity','account_disabled'].includes(art))
      kontingent += ' · ' + art;
  }
  const stimme = await lese('voices/' + DANIEL);
  return kontingent + ' · ' + (stimme.ok ? 'Daniel verfügbar' : 'Stimmenabfrage HTTP ' + stimme.status);
}
async function main() {
  if (NUR.includes('pruefen')) {
    if (NUR.length !== 1 || MAX !== 0) throw Error('Zugang einzeln mit Deckel 0 prüfen');
    console.log('::notice::ElevenLabs · ' + await zugang(KEY).catch(() => 'Dienst nicht erreichbar'));
    return;
  }
  let liste = auftraege(...lade());
  if (NUR.length) liste = liste.filter(a => NUR.includes(a.paket));
  const summe = liste.reduce((n, a) => n + a.text.length, 0), pakete = [...new Set(liste.map(a => a.paket))];
  console.log(`${liste.length} Aufnahmen in ${pakete.length} Paketen, ${summe} Zeichen, Deckel ${MAX}`);
  if (summe > MAX) { console.log('ABBRUCH: über dem Deckel'); process.exit(3); }
  if (TROCKEN) { for (const p of pakete) console.log(p, liste.filter(a => a.paket === p).map(a => a.id).join(' ')); return; }
  if (!KEY) { console.log('FEHLT: ELEVENLABS_API_KEY'); process.exit(2); }
  let stimme = DANIEL;
  const v = await fetch(API + '/v1/voices', {headers: {'xi-api-key': KEY}});
  if (v.ok) { const t = ((await v.json()).voices || []).find(x => /^daniel\b/i.test(x.name || '')); if (t) { stimme = t.voice_id; console.log('Stimme: ' + t.name); } }
  fs.mkdirSync(path.join(AUS, 'mp3'), {recursive: true});
  const zeilen = [], fertig = {};
  let fehler = 0;
  for (const a of liste) {
    try {
      const j = await aufnahme(stimme, a.text), al = j.alignment || j.normalized_alignment;
      const mp3 = Buffer.from(j.audio_base64, 'base64'), dauer = mp3.length * 8 / BITRATE;
      if (!al || mp3.length < 2000) throw new Error('Antwort ohne Zeitmarken oder zu kurz');
      const lip = lippen(al.characters, al.character_start_times_seconds, al.character_end_times_seconds, dauer);
      (fertig[a.paket] = fertig[a.paket] || {})[a.id] = {audio: j.audio_base64, lip};
      fs.writeFileSync(path.join(AUS, 'mp3', a.id + '.mp3'), mp3);
      zeilen.push(`${a.paket}\t${a.id}\t${dauer.toFixed(1)} s\t${a.text}`);
      console.log(`ok ${a.paket} ${a.id} · ${a.text.length} Zeichen · ${dauer.toFixed(1)} s`);
    } catch (e) {
      fehler++;
      console.log(`FEHLER ${a.paket} ${a.id}: ${sauber(e.message, KEY)}`);
      if (fehler > 3) { console.log('ABBRUCH: zu viele Fehler'); break; }
    }
  }
  // Nur vollständige Pakete schreiben: ein halbes Paket liesse Lektionen ohne Daniel zurück.
  for (const p of pakete) {
    const soll = liste.filter(a => a.paket === p).length, ist = Object.keys(fertig[p] || {}).length;
    if (ist === soll) fs.writeFileSync(path.join(AUS, `daniel-${p}.js`), paketText(p, fertig[p]));
    else console.log(`UNVOLLSTÄNDIG ${p}: ${ist} von ${soll}, kein Paket geschrieben`);
  }
  fs.writeFileSync(path.join(AUS, 'uebersicht.txt'), zeilen.join('\n') + '\n');
  if (fehler) process.exit(4);
}

if (import.meta.url === `file://${process.argv[1]}`) main().catch(e => { console.log('FEHLER ' + sauber(e.message, KEY)); process.exit(1); });
