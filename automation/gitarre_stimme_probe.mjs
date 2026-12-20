// Probe-Aufnahmen für das Gitarrenstudio: Daniel in drei Sprecharten, zum Anhören.
// Schreibt MP3-Dateien nach AUS (Vorgabe ./stimme-probe) und eine uebersicht.txt.
// Kostet ElevenLabs-Credits (ein Credit je Zeichen). Deckel: MAX_ZEICHEN (Vorgabe 1500).
// TROCKEN=1 rechnet nur. Der Schlüssel erscheint in keiner Ausgabe.
import fs from 'node:fs';
import path from 'node:path';

const KEY = process.env.ELEVENLABS_API_KEY || process.env.XI || '';
const AUS = process.env.AUS || 'stimme-probe';
const MAX = Number(process.env.MAX_ZEICHEN || 1500);
const TROCKEN = process.env.TROCKEN === '1';
const API = 'https://api.elevenlabs.io';
const DANIEL = 'onwK4e9ZLuTAKqWW03F9'; // Standardstimme «Daniel», falls die Stimmenliste nicht lesbar ist

export function plan(saetze, modelle) {
  const hat = id => modelle.includes(id);
  const regie = ['eleven_v4', 'eleven_v3'].find(hat) || null;
  const out = [];
  for (const s of saetze) {
    out.push({datei: `${s.id}-1-wie-bisher.mp3`, text: s.alt, model: 'eleven_multilingual_v2',
      settings: {stability: .5, similarity_boost: .75, style: 0, use_speaker_boost: true}});
    out.push({datei: `${s.id}-2-lebendig.mp3`, text: s.neu, model: 'eleven_multilingual_v2',
      settings: {stability: .32, similarity_boost: .8, style: .45, use_speaker_boost: true}});
    if (regie) out.push({datei: `${s.id}-3-mit-regie.mp3`, text: s.regie, model: regie, sprache: 'de'});
  }
  return out;
}

export const zeichen = liste => liste.reduce((n, a) => n + a.text.length, 0);
export const sauber = (text, key) => key ? String(text).split(key).join('***') : String(text);

async function hole(pfad, init = {}) {
  const r = await fetch(API + pfad, {...init, headers: {'xi-api-key': KEY, ...(init.headers || {})}});
  return r;
}

async function main() {
  const {saetze} = JSON.parse(fs.readFileSync(new URL('./gitarre_stimme_probe.json', import.meta.url), 'utf8'));
  let modelle = ['eleven_multilingual_v2'], stimme = DANIEL, zeilen = [];
  if (!TROCKEN) {
    if (!KEY) { console.log('FEHLT: ELEVENLABS_API_KEY'); process.exit(2); }
    const m = await hole('/v1/models');
    if (m.ok) modelle = (await m.json()).filter(x => x.can_do_text_to_speech).map(x => x.model_id);
    else console.log(`Modelle nicht lesbar (HTTP ${m.status}), nehme eleven_multilingual_v2`);
    const v = await hole('/v1/voices');
    if (v.ok) {
      const treffer = ((await v.json()).voices || []).find(x => /^daniel\b/i.test(x.name || ''));
      if (treffer) stimme = treffer.voice_id;
      console.log(treffer ? `Stimme: ${treffer.name}` : 'Stimme Daniel nicht in der Liste, nehme die Standard-Kennung');
    } else console.log(`Stimmen nicht lesbar (HTTP ${v.status}), nehme die Standard-Kennung`);
    const u = await hole('/v1/user/subscription');
    if (u.ok) {
      const s = await u.json();
      zeilen.push(`Tarif: ${s.tier} · verbraucht ${s.character_count} von ${s.character_limit} Credits`);
      console.log(zeilen[0]);
    } else console.log(`Guthaben nicht lesbar (HTTP ${u.status})`);
  } else modelle = ['eleven_multilingual_v2', 'eleven_v3'];
  const auftraege = plan(saetze, modelle), summe = zeichen(auftraege);
  console.log(`${auftraege.length} Aufnahmen, ${summe} Zeichen, Deckel ${MAX}`);
  if (summe > MAX) { console.log('ABBRUCH: über dem Deckel'); process.exit(3); }
  if (TROCKEN) { for (const a of auftraege) console.log(`${a.datei} · ${a.model} · ${a.text.length}`); return; }
  fs.mkdirSync(AUS, {recursive: true});
  let fehler = 0;
  for (const a of auftraege) {
    const body = {text: a.text, model_id: a.model};
    if (a.settings) body.voice_settings = a.settings;
    if (a.sprache) body.language_code = a.sprache;
    const r = await hole(`/v1/text-to-speech/${stimme}?output_format=mp3_44100_128`, {method: 'POST',
      headers: {'content-type': 'application/json'}, body: JSON.stringify(body)});
    if (!r.ok) {
      fehler++;
      const t = sauber((await r.text()).slice(0, 300), KEY);
      console.log(`FEHLER ${a.datei}: HTTP ${r.status} ${t}`);
      zeilen.push(`${a.datei}: nicht erzeugt (HTTP ${r.status})`);
      continue;
    }
    const buf = Buffer.from(await r.arrayBuffer());
    fs.writeFileSync(path.join(AUS, a.datei), buf);
    console.log(`ok ${a.datei} · ${a.model} · ${a.text.length} Zeichen · ${buf.length} Byte`);
    zeilen.push(`${a.datei} · ${a.model} · «${a.text}»`);
  }
  fs.writeFileSync(path.join(AUS, 'uebersicht.txt'), zeilen.join('\n') + '\n');
  if (fehler === auftraege.length) process.exit(4);
}

if (import.meta.url === `file://${process.argv[1]}`) main().catch(e => { console.log('FEHLER ' + sauber(e.message, KEY)); process.exit(1); });
