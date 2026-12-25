#!/usr/bin/env node
// Prüft das Klang-Werkzeug ohne Netz und ohne Schlüssel: Listenregeln, Anfragen, Deckel, Protokoll, Paket.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { generateKeyPairSync } from 'node:crypto';
import { MODELLE, anfrage, auspacken, credits, eingabe, lauf, pruefe, sauber, sekunden, verpacken } from './klang_aufnahme.mjs';

let n = 0;
const fehler = [], ok = (bed, t) => { n++; if (!bed) fehler.push(t); };
const wind = {name: 'wind', text: 'soft winter wind', sekunden: 20, schleife: true, treue: .4};
const thema = {name: 'thema', art: 'musik', teile: [{text: '[Intro]', sekunden: 8, mit: ['solo harmonica'], ohne: ['drums']}, {text: '[Ende]', sekunden: 4.5, mit: ['soft']}]};
const lied = {name: 'lied', art: 'musik', text: 'solo harmonica, instrumental only', sekunden: 60};

// Listenregeln: gute Listen gehen durch, jede einzelne Verletzung wird gemeldet.
ok(!pruefe([wind, thema, lied]).length, 'gute Liste abgelehnt: ' + pruefe([wind, thema, lied]));
ok(sekunden(thema) === 12.5 && sekunden(wind) === 20, 'Sekunden falsch');
ok(credits([wind]) === 800 && credits([thema]) === 625, 'Schätzung der Credits falsch');
for (const [was, e] of Object.entries({
  'Name mit Pfad': {...wind, name: '../wind'}, 'Name gross': {...wind, name: 'Wind'}, 'Name fehlt': {...wind, name: undefined},
  'Name mit Umbruch': {...wind, name: 'wind\n'}, 'Art unbekannt': {...wind, art: 'stimme'}, 'Art aus dem Prototyp': {...wind, art: 'constructor'},
  'Text fehlt': {...wind, text: ''}, 'Text zu lang': {...wind, text: 'a'.repeat(451)},
  'zu kurz': {...wind, sekunden: .4}, 'zu lang': {...wind, sekunden: 31}, 'Sekunden als Text': {...wind, sekunden: '20'}, 'keine Zahl': {...wind, sekunden: NaN},
  'Treue über 1': {...wind, treue: 1.2}, 'Schleife als Text': {...wind, schleife: 'ja'}, 'Geräusch mit Teilen': {...wind, teile: thema.teile},
  'Musik zu kurz': {...lied, sekunden: 2}, 'Musik zu lang': {...lied, sekunden: 601}, 'Musik als Schleife': {...lied, schleife: true}, 'Musik mit Treue': {...lied, treue: .5},
  'Teile und Text': {...thema, text: 'zusätzlich'}, 'keine Teile': {...thema, teile: []}, 'Teil zu kurz': {...thema, teile: [{...thema.teile[0], sekunden: 2}]},
  'Teil zu lang': {...thema, teile: [{...thema.teile[0], sekunden: 121}]}, 'Teil ohne Stil': {...thema, teile: [{...thema.teile[0], mit: []}]},
  'Teil ohne Text': {...thema, teile: [{sekunden: 8, mit: ['a']}]}, 'Ohne ist Text': {...thema, teile: [{...thema.teile[0], ohne: 'drums'}]}, 'kein Objekt': null
})) ok(pruefe([e], 1000).length > 0, 'nicht gemeldet: ' + was);
ok(pruefe([wind, wind], 1000).length === 1, 'doppelter Name nicht gemeldet');
ok(pruefe([]).length && pruefe('x').length && pruefe(Array(61).fill(0).map((_, i) => ({...wind, name: 'w' + i, sekunden: 1}))).length, 'leere oder zu lange Liste nicht gemeldet');
ok(pruefe([wind, lied], 79).length === 1 && !pruefe([wind, lied], 80).length, 'Deckel greift nicht genau');
ok(!pruefe([{...wind, name: 'geheimer-name', text: 'x'}]).join().includes('geheim'), 'Fehlermeldung nennt den Namen');

// Anfragen: richtige Adresse, Modell und Felder.
const a = anfrage(wind), b = anfrage(thema), c = anfrage(lied);
ok(/\/v1\/sound-generation\?/.test(a.url) && a.body.model_id === MODELLE.klang && a.body.loop === true && a.body.duration_seconds === 20 && a.body.prompt_influence === .4, 'Anfrage Geräusch falsch');
ok(anfrage({...wind, schleife: undefined, treue: undefined}).body.loop === false && anfrage({...wind, treue: 0}).body.prompt_influence === 0 && anfrage({...wind, treue: undefined}).body.prompt_influence === .3, 'Vorgaben Geräusch falsch');
ok(/\/v1\/music\?/.test(b.url) && b.body.model_id === MODELLE.musik && b.body.composition_plan.chunks.length === 2 && b.body.composition_plan.chunks[1].duration_ms === 4500 && b.body.composition_plan.chunks[0].negative_styles[0] === 'drums' && b.body.composition_plan.chunks[1].negative_styles.length === 0 && !('prompt' in b.body), 'Anfrage Musikteile falsch');
ok(c.body.prompt === lied.text && c.body.music_length_ms === 60000 && !('composition_plan' in c.body), 'Anfrage Musik falsch');

// Schlüssel und Paket.
const key = 'sk_abcdefghijklmnop1234';
ok(sauber('x altmodisch99 y', 'altmodisch99') === 'x *** y' && !sauber('x sk_zzzzzzzzzzzz y', '').includes('zzzz'), 'Schlüssel bleibt in der Meldung');
const paar = () => generateKeyPairSync('rsa', {modulusLength: 2048, publicKeyEncoding: {type: 'spki', format: 'pem'}, privateKeyEncoding: {type: 'pkcs8', format: 'pem'}});
const p = paar(), q = paar(), ton = Buffer.from([0xff, 0xfb, 10, 0, 10, 255]), pk = verpacken({'wind.mp3': ton}, p.publicKey);
ok(auspacken(pk, p.privateKey)['wind.mp3'].equals(ton), 'Paket kommt nicht gleich zurück');
ok(!pk.toString('latin1').includes('wind') && !pk.includes(ton), 'Paket ist lesbar');
const wirft = f => { try { f(); return false; } catch { return true; } };
ok(wirft(() => auspacken(pk, q.privateKey)), 'fremder Schlüssel öffnet das Paket');
const krumm = Buffer.from(pk); krumm[krumm.length - 1] ^= 1;
ok(wirft(() => auspacken(krumm, p.privateKey)), 'verändertes Paket nicht erkannt');
ok(wirft(() => auspacken(verpacken({'../boese.mp3': ton}, p.publicKey), p.privateKey)), 'Paket darf aus dem Ordner schreiben');
let meldung = '';
try { auspacken(Buffer.from('etwas anderes'), p.privateKey); } catch (x) { meldung = x.message; }
ok(meldung === 'kein Klang-Paket', 'fremde Datei wird nicht benannt');

// Ganzer Lauf mit nachgestelltem Netz.
const ordner = fs.mkdtempSync(path.join(os.tmpdir(), 'klang-'));
let lfd = 0;
async function fahre(liste, {antworten = [], schluessel = '', env = {}, stand = [1000, 1800], limit = 90000} = {}) {
  const ev = path.join(ordner, `ev${++lfd}.json`), aus = path.join(ordner, 'aus' + lfd), zeilen = [], rufe = [];
  fs.writeFileSync(ev, JSON.stringify({inputs: {liste: typeof liste === 'string' ? liste : JSON.stringify(liste), schluessel}}));
  const holen = async (url, o) => {
    if (url.endsWith('/v1/user/subscription')) return stand.length ? {ok: true, json: async () => ({character_count: stand.shift(), character_limit: limit, tier: 'probe'})} : {ok: false};
    rufe.push({url, o});
    const [status, text] = antworten.shift() ?? [200];
    return status === 200 ? {ok: true, arrayBuffer: async () => new Uint8Array(text ? 10 : 4000).buffer} : {ok: false, status, text: async () => text ?? ''};
  };
  const code = await lauf({GITHUB_EVENT_PATH: ev, ELEVENLABS_API_KEY: key, AUS: aus, ...env}, {holen, warte: async () => {}, sag: t => zeilen.push(t)});
  return {code, rufe, log: zeilen.join('\n'), aus, dateien: fs.existsSync(aus) ? fs.readdirSync(aus).sort() : []};
}
let r = await fahre([wind, thema]);
ok(r.code === 0 && r.rufe.length === 2 && r.dateien.join() === 'bericht.json,thema.mp3,wind.mp3' && /Verbraucht 800 Credits/.test(r.log), 'guter Lauf: ' + r.log);
ok(r.rufe[0].o.headers['xi-api-key'] === key && JSON.parse(r.rufe[0].o.body).text === wind.text, 'Anfrage trägt Schlüssel oder Text nicht');
r = await fahre([{...wind, name: 'geheimer-ort', text: 'secret place description'}], {schluessel: p.publicKey});
ok(r.code === 0 && r.dateien.join() === 'klaenge.bin' && auspacken(fs.readFileSync(path.join(r.aus, 'klaenge.bin')), p.privateKey)['geheimer-ort.mp3'].length === 4000, 'verschlüsselter Lauf falsch');
ok(!/geheim|secret|sk_/.test(r.log), 'Protokoll verrät Name, Text oder Schlüssel');
r = await fahre([wind], {antworten: [[429, 'zu viele'], [429, ''], [200]]});
ok(r.code === 0 && r.rufe.length === 3, '429 wird nicht wiederholt');
r = await fahre([wind, lied], {antworten: [[500, `kaputt ${key}`], [200]]});
ok(r.code === 4 && r.rufe.length === 2 && r.dateien.includes('lied.mp3') && !r.dateien.includes('wind.mp3') && !fs.readFileSync(path.join(r.aus, 'bericht.json'), 'utf8').includes(key), '500 darf nicht wiederholt werden, der Rest läuft weiter, der Schlüssel bleibt geheim');
r = await fahre([wind, lied], {antworten: [[401, 'missing permission']]});
ok(r.code === 4 && r.rufe.length === 1, 'ohne Recht wird weiter versucht');
r = await fahre([wind], {antworten: [[200, 'kurz']]});
ok(r.code === 4, 'zu kurze Antwort gilt als Aufnahme');
r = await fahre([wind], {env: {TROCKEN: 'true'}});
ok(r.code === 0 && !r.rufe.length && !r.dateien.length, 'Trockenlauf ruft das Netz');
r = await fahre([wind], {env: {TROCKEN: 'false'}});
ok(r.code === 0 && r.rufe.length === 1, 'TROCKEN=false gilt als trocken');
r = await fahre([wind], {env: {MAX_SEKUNDEN: '10'}});
ok(r.code === 2 && !r.rufe.length, 'Deckel wirkt nicht');
r = await fahre([wind], {env: {MAX_SEKUNDEN: 'viel'}});
ok(r.code === 2 && !r.rufe.length, 'unlesbarer Deckel gilt als kein Deckel');
r = await fahre([wind], {stand: [89900, 89900]});
ok(r.code === 6 && !r.rufe.length, 'zu wenig Guthaben nicht erkannt');
r = await fahre([wind], {stand: []});
ok(r.code === 5 && !r.rufe.length, 'unlesbares Guthaben nicht erkannt');
r = await fahre([wind], {env: {ELEVENLABS_API_KEY: ''}});
ok(r.code === 3 && !r.rufe.length, 'fehlender Schlüssel nicht erkannt');
r = await fahre('kein json');
ok(r.code === 2 && !r.rufe.length, 'unlesbare Liste nicht erkannt');
r = await fahre([wind], {schluessel: 'kein pem'});
ok(r.code === 2 && !r.rufe.length, 'unlesbarer öffentlicher Schlüssel: Paket wäre verloren');
const datei = path.join(ordner, 'liste.json');
fs.writeFileSync(datei, JSON.stringify([wind]));
ok(eingabe({LISTE: datei}).liste[0].name === 'wind' && eingabe({LISTE: datei}).schluessel === '', 'Liste aus einer Datei geht nicht');
fs.rmSync(ordner, {recursive: true, force: true});

// Der Workflow: nur Handstart, Liste und Schlüssel nie im Skripttext oder in der Umgebung (beides stünde im Protokoll).
const wf = fs.readFileSync(new URL('../.github/workflows/klang-aufnahme.yml', import.meta.url), 'utf8');
ok(/workflow_dispatch:/.test(wf) && !/schedule:|\bpush:|pull_request/.test(wf), 'Workflow startet nicht nur von Hand');
ok(!/inputs\.(liste|schluessel)/.test(wf), 'Liste oder Schlüssel würde im Protokoll stehen');
ok(/default: true/.test(wf) && /permissions:\n\s+contents: read/.test(wf) && /timeout-minutes:/.test(wf) && /concurrency:/.test(wf), 'Vorgabe trocken, Rechte, Zeitgrenze oder concurrency fehlt');

if (fehler.length) { console.error(fehler.map(f => 'FEHLER ' + f).join('\n')); process.exit(1); }
console.log(`Klang-Werkzeug: ${n} Prüfungen ok`);
