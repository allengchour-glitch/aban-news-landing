// Nimmt die Lehrertipps (tipps-kurs/percussion/meister/reise.json, je Lektion sechs) mit der Stimme Daniel auf.
// Ausgabe: AUS/tipps/t<basis>.js je Lektion (window.Lehrertipps[id] = {audio, lip}),
//          AUS/clips/<id>.json je Aufnahme (Zwischenstand, damit nichts doppelt bezahlt wird), AUS/uebersicht.txt
// Kennung: 10000 + Kurs·1000 + Lektion·10 + Tipp (Kurs 0 Gitarre, 1 Percussion, 2 Profi, 3 Reise, 4 Stücke in Dateireihenfolge).
// Kostet Credits (ein Credit je Zeichen). Prüft vorher das Guthaben. TROCKEN=1 rechnet nur. NUR_IDS=10001,10002 nur diese.
import fs from 'node:fs';
import path from 'node:path';
import { sprechtext, lippen, sauber } from './gitarre_daniel_bauen.mjs';

const KEY = process.env.ELEVENLABS_API_KEY || '';
const AUS = process.env.AUS || 'daniel-tipps';
const MAX = Number(process.env.MAX_ZEICHEN || 75300);
const TROCKEN = process.env.TROCKEN === '1';
const NUR_IDS = new Set((process.env.NUR_IDS || '').split(',').filter(Boolean).map(Number));
const API = 'https://api.elevenlabs.io';
const DANIEL = 'onwK4e9ZLuTAKqWW03F9';
const BITRATE = 64000;
const SETTINGS = {stability: .5, similarity_boost: .75, style: 0, use_speaker_boost: true};
export const KURSE = ['kurs', 'percussion', 'meister', 'reise', 'stuecke'];

const ZAHL = {1: 'eins', 2: 'zwei', 3: 'drei', 4: 'vier', 5: 'Fünfer', 6: 'Sechser'};
// Was die Seite als Zeichen schreibt, spricht Daniel als Wort.
export function sprechTipp(t) {
  return sprechtext(String(t)
    .replace(/\b(\d+) BPM\b/g, 'Tempo $1').replace(/\bBPM\b/g, 'Schläge pro Minute')
    .replace(/\b3[-+]3[-+]2\b/g, 'drei, drei, zwei')
    .replace(/\b([56])er-Schritten/g, (_, n) => ZAHL[n] + 'schritten')
    .replace(/\b([1-4]) tri o\b/g, (_, n) => ZAHL[n] + ' tri o')
    .replace(/\b([A-H])([1-5])\b/g, '$1 $2'));
}

export const tippId = (kurs, lektion, i) => 10000 + kurs * 1000 + lektion * 10 + i;
export const basis = (kurs, lektion) => tippId(kurs, lektion, 0);

export function auftraege(daten) {
  const out = [];
  // Stücke tragen Namen statt Nummern: dort zählt die Reihenfolge in der Datei.
  daten.forEach((j, k) => Object.entries(j).forEach(([l, arr], pos) => arr.forEach((t, i) => {
    const nr = /^\d+$/.test(l) ? Number(l) : pos;
    out.push({id: tippId(k, nr, i), basis: basis(k, nr), text: sprechTipp(t.text)});
  })));
  return out;
}

export const paketText = (b, clips) => `/* Daniel · ElevenLabs · Lehrertipps ${b}. Sprachaufnahmen mit Lippenkurve. */\n` +
  `Object.assign(window.Lehrertipps=window.Lehrertipps||{},${JSON.stringify(clips)});\n`;

function lade() {
  return KURSE.map(k => JSON.parse(fs.readFileSync(new URL(`../gitarrenstudio-assets/tipps-${k}.json`, import.meta.url), 'utf8')));
}

async function aufnahme(text) {
  for (let versuch = 0; ; versuch++) {
    const r = await fetch(`${API}/v1/text-to-speech/${DANIEL}/with-timestamps?output_format=mp3_44100_64`, {method: 'POST',
      headers: {'xi-api-key': KEY, 'content-type': 'application/json'},
      body: JSON.stringify({text, model_id: 'eleven_multilingual_v2', voice_settings: SETTINGS})});
    if (r.ok) return r.json();
    const t = sauber((await r.text()).slice(0, 240), KEY);
    // Nur bei «zu viele Anfragen» neu versuchen: eine abgelehnte Anfrage kostet nichts.
    if (r.status === 429 && versuch < 6) { await new Promise(ok => setTimeout(ok, 3000 * (versuch + 1))); continue; }
    throw new Error(`HTTP ${r.status} ${t}`);
  }
}

async function main() {
  let liste = auftraege(lade());
  if (NUR_IDS.size) liste = liste.filter(a => NUR_IDS.has(a.id));
  const summe = liste.reduce((n, a) => n + a.text.length, 0);
  console.log(`${liste.length} Aufnahmen, ${summe} Zeichen, Deckel ${MAX}`);
  if (summe > MAX) { console.log('ABBRUCH: über dem Deckel'); process.exit(3); }
  if (TROCKEN) return;
  if (!KEY) { console.log('FEHLT: ELEVENLABS_API_KEY'); process.exit(2); }
  const s = await fetch(API + '/v1/user/subscription', {headers: {'xi-api-key': KEY}});
  if (!s.ok) { console.log(`ABBRUCH: Guthaben nicht lesbar (HTTP ${s.status})`); process.exit(5); }
  const sub = await s.json(), frei = sub.character_limit - sub.character_count;
  console.log(`Guthaben: ${frei} von ${sub.character_limit} frei, Tarif ${sub.tier}`);
  if (frei < summe + 20) { console.log('ABBRUCH: Guthaben reicht nicht'); process.exit(6); }
  fs.mkdirSync(path.join(AUS, 'clips'), {recursive: true});
  fs.mkdirSync(path.join(AUS, 'tipps'), {recursive: true});
  const zeilen = [];
  let fehler = 0;
  for (const a of liste) {
    const datei = path.join(AUS, 'clips', a.id + '.json');
    if (fs.existsSync(datei)) continue;
    try {
      const j = await aufnahme(a.text), al = j.alignment || j.normalized_alignment;
      const mp3 = Buffer.from(j.audio_base64, 'base64'), dauer = mp3.length * 8 / BITRATE;
      if (!al || mp3.length < 2000) throw new Error('Antwort ohne Zeitmarken oder zu kurz');
      const lip = lippen(al.characters, al.character_start_times_seconds, al.character_end_times_seconds, dauer);
      fs.writeFileSync(datei, JSON.stringify({audio: j.audio_base64, lip}));
      zeilen.push(`${a.id}\t${dauer.toFixed(1)} s\t${a.text}`);
      console.log(`ok ${a.id} · ${a.text.length} Zeichen · ${dauer.toFixed(1)} s`);
    } catch (e) {
      fehler++;
      console.log(`FEHLER ${a.id}: ${sauber(e.message, KEY)}`);
      if (fehler > 3) { console.log('ABBRUCH: zu viele Fehler'); break; }
    }
  }
  // Je Lektion ein Paket, nur wenn alle sechs Tipps da sind.
  for (const b of [...new Set(liste.map(a => a.basis))]) {
    const ids = liste.filter(a => a.basis === b).map(a => a.id), clips = {};
    for (const id of ids) { const f = path.join(AUS, 'clips', id + '.json'); if (fs.existsSync(f)) clips[id] = JSON.parse(fs.readFileSync(f, 'utf8')); }
    if (Object.keys(clips).length === ids.length) fs.writeFileSync(path.join(AUS, 'tipps', `t${b}.js`), paketText(b, clips));
    else console.log(`UNVOLLSTÄNDIG t${b}: ${Object.keys(clips).length} von ${ids.length}`);
  }
  fs.writeFileSync(path.join(AUS, 'uebersicht.txt'), zeilen.join('\n') + '\n');
  if (fehler) process.exit(4);
}

if (import.meta.url === `file://${process.argv[1]}`) main().catch(e => { console.log('FEHLER ' + sauber(e.message, KEY)); process.exit(1); });
