// groq_text_reserve_test.mjs — Selbsttest der VORRANG-RESERVE in groq_text.mjs (01.12.2026).
//   node automation/groq_text_reserve_test.mjs          (Exit 0 = ok, 1 = Fehler)
// Warum: Die Importer-Kette fiel bei leeren gpt-oss-Kontingenten auf qwen/qwen3.8-27b zurück — über ALLE Schlüssel — und leerte damit auch das
// Kontingent des Reserve-Schlüssels (Nr. 3, eigene Organisation), das der Social-Jury gehört (zweitmodell.reserviert). Gemessen 01.12. 20:20–21:02 UTC:
// Jury «Groq-Tageskontingent leer (Schlüssel [1, 2, 3])», YouTube/IG/TikTok stundenlang ohne Post.
// Das Modul liest die Schlüssel beim Laden aus der Umgebung → jeder Fall läuft in einem eigenen Prozess mit sauberer Umgebung.
// Die Verdrahtungs-Fälle ersetzen `fetch` durch eine Attrappe (200 ohne JSON → alle Versuche laufen, kein 429, KEINE Marke in /tmp).
// GROQ_TEXT_MOD=<Pfad> prüft eine andere Fassung des Moduls (Mutationsprobe).
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';
import os from 'node:os';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const MOD = pathToFileURL(process.env.GROQ_TEXT_MOD || path.join(HIER, 'groq_text.mjs')).href;
const QWEN = 'qwen/qwen3.8-27b';
const K5 = { GROQ_API_KEY: 'k1', GROQ_API_KEY2: 'k2', GROQ_API_KEY3: 'k3', GROQ_API_KEY4: 'k4', GROQ_API_KEY5: 'k5' };
let n = 0, fehler = 0;
// 03.12.2026: hermetisch — das Modul liest seit der Groq-Vorsorge den Eimerstand (/tmp/groq_kontingent.json) und den Merker (/tmp/groq_tpd_leer.json); ein echter, knapper Stand
// der laufenden Importer machte «Verdrahtung» zufällig rot (Gegenlesung). Beide Dateien zeigen auf einen Wegwerf-Ordner (leer = kein Merker, kein Stand).
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'groq_reserve_test_'));
process.on('exit', () => { try { fs.rmSync(TMP, { recursive: true, force: true }); } catch {} });

function pruefe(name, ist, soll) {
  n++;
  if (JSON.stringify(ist) !== JSON.stringify(soll)) { fehler++; console.log(`FEHLER ${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); }
}

function lauf(env, code) {
  const e = { PATH: process.env.PATH || '', HOME: process.env.HOME || '', BILD_FRAGE: '0', GROQ_TPD_DATEI: path.join(TMP, 'tpd.json'), GROQ_KONTINGENT_DATEI: path.join(TMP, 'kont.json'), GROQ_ORG_DATEI: path.join(TMP, 'karte.json'), GROQ_TMP_DIR: TMP, ...env };
  const r = spawnSync(process.execPath, ['--input-type=module', '-e', `import * as m from ${JSON.stringify(MOD)};\n${code}`],
    { env: e, encoding: 'utf8', timeout: 60000 });
  if (r.status !== 0) { n++; fehler++; console.log('FEHLER Prozess:', (r.stderr || r.error || '').toString().slice(0, 300)); return null; }
  try { return JSON.parse(r.stdout.trim().split('\n').pop()); } catch { n++; fehler++; console.log('FEHLER Ausgabe:', r.stdout.slice(0, 200)); return null; }
}

const liste = (modell) => `console.log(JSON.stringify(m.schluesselFuer(${JSON.stringify(modell)})))`;
// Attrappe: jeder Versuch «gelingt» ohne brauchbaren Inhalt → die Kette probiert alle (Modell, Schlüssel) durch und gibt null zurück.
const verdrahtung = `const calls = [];
globalThis.fetch = async (url, opt) => { calls.push([JSON.parse(opt.body).model, String(opt.headers.Authorization).replace('Bearer ', '')]);
  return { status: 200, headers: { get: () => null }, text: async () => '', json: async () => ({ choices: [{ message: { content: 'kein json' } }] }) }; };
const r = await m.groqText('x'); console.log(JSON.stringify({ r, calls }));`;

// 1) Hilfsfunktionen
pruefe('qwen ohne Reserve-Schlüssel', lauf(K5, liste(QWEN)), ['k1', 'k2', 'k4', 'k5']);
pruefe('gpt-oss behält alle fünf', lauf(K5, liste('openai/gpt-oss-20b')), ['k1', 'k2', 'k3', 'k4', 'k5']);
pruefe('gpt-oss-120b behält alle fünf', lauf(K5, liste('openai/gpt-oss-120b')), ['k1', 'k2', 'k3', 'k4', 'k5']);
pruefe('reserviert(qwen, k3)', lauf(K5, `console.log(JSON.stringify(m.reserviert(${JSON.stringify(QWEN)}, 'k3')))`), true);
pruefe('reserviert(qwen, k1)', lauf(K5, `console.log(JSON.stringify(m.reserviert(${JSON.stringify(QWEN)}, 'k1')))`), false);
pruefe('reserviert(gpt-oss, k3)', lauf(K5, `console.log(JSON.stringify(m.reserviert('openai/gpt-oss-20b', 'k3')))`), false);
// 1b) 27.12.2026: ist bei Google kein Bildmodell offen, prüft dasselbe Groq-Modell die Importbilder (lib/bild_frage.mjs) → kein Text läuft darüber; gpt-oss bleibt unberührt, GROQ_VORRANG=1 hebt es auf
const ZU = path.join(TMP, 'bild_zu.json'), OFFEN = path.join(TMP, 'bild_offen.json');
fs.writeFileSync(ZU, JSON.stringify({ tage: {}, zu: Object.fromEntries(['gemini-a', 'gemini-b'].map(k => [k, { bis: Date.now() + 9e6, grund: 'guthaben leer (HTTP 402)' }])) }));
fs.writeFileSync(OFFEN, JSON.stringify({ tage: {}, zu: { 'gemini-a': { bis: Date.now() + 9e6, grund: 'x' } } }));
const BILD = { BILD_FRAGE: '', GEMINI_API_KEY_TEXT: 'g1', BILD_FRAGE_MODELLE: 'gemini-a:5,gemini-b:5,groq/qwen/qwen3.8-27b:5', BILD_FRAGE_AUS_DATEI: path.join(TMP, 'aus.txt') };
pruefe('Google zu → qwen gehört den Bildern', lauf({ ...K5, ...BILD, BILD_FRAGE_ZUSTAND: ZU }, liste(QWEN)), []);
pruefe('Google zu → gpt-oss unverändert', lauf({ ...K5, ...BILD, BILD_FRAGE_ZUSTAND: ZU }, liste('openai/gpt-oss-20b')), ['k1', 'k2', 'k3', 'k4', 'k5']);
pruefe('ein Google-Modell offen → qwen wieder für Texte', lauf({ ...K5, ...BILD, BILD_FRAGE_ZUSTAND: OFFEN }, liste(QWEN)), ['k1', 'k2', 'k4', 'k5']);
pruefe('Bildfrage ohne Groq-Stufe → qwen für Texte', lauf({ ...K5, ...BILD, BILD_FRAGE_MODELLE: 'gemini-a:5', BILD_FRAGE_ZUSTAND: ZU }, liste(QWEN)), ['k1', 'k2', 'k4', 'k5']);
pruefe('Vorrang-Lauf darf trotzdem', lauf({ ...K5, ...BILD, BILD_FRAGE_ZUSTAND: ZU, GROQ_VORRANG: '1' }, liste(QWEN)), ['k1', 'k2', 'k3', 'k4', 'k5']);
// 2) Vorrang-Lauf hebt die Reserve auf
pruefe('GROQ_VORRANG=1', lauf({ ...K5, GROQ_VORRANG: '1' }, liste(QWEN)), ['k1', 'k2', 'k3', 'k4', 'k5']);
// 3) Alternative Schreibweise des Schlüssel-3-Namens
const { GROQ_API_KEY3: _, ...ohne3 } = K5;
pruefe('GROQ_API_KEY_3', lauf({ ...ohne3, GROQ_API_KEY_3: 'k3' }, liste(QWEN)), ['k1', 'k2', 'k4', 'k5']);
// 4) Anderer Reserve-Schlüssel per Umgebung (wie zweitmodell: GROQ_RESERVE_SCHLUESSEL)
pruefe('GROQ_RESERVE_SCHLUESSEL=5', lauf({ ...K5, GROQ_RESERVE_SCHLUESSEL: '5' }, liste(QWEN)), ['k1', 'k2', 'k3', 'k4']);
pruefe('GROQ_RESERVE_SCHLUESSEL=unsinn → keine Reserve', lauf({ ...K5, GROQ_RESERVE_SCHLUESSEL: 'x' }, liste(QWEN)), ['k1', 'k2', 'k3', 'k4', 'k5']);
// 5) Randfälle: keine Schlüssel / Reserve-Schlüssel fehlt
pruefe('ohne Schlüssel', lauf({}, liste(QWEN)), []);
pruefe('nur Schlüssel 1+2 (Reserve fehlt) → nichts gesperrt', lauf({ GROQ_API_KEY: 'k1', GROQ_API_KEY2: 'k2' }, liste(QWEN)), ['k1', 'k2']);
pruefe('gleicher Schlüsseltext auf 3 und 4 → beide tabu (eine Organisation, ein Kontingent)', lauf({ ...K5, GROQ_API_KEY4: 'k3' }, liste(QWEN)), ['k1', 'k2', 'k5']);
// 6) Verdrahtung: groqText() selbst darf qwen NIE mit dem Reserve-Schlüssel anfragen, gpt-oss schon
const v = lauf(K5, verdrahtung);
pruefe('groqText gibt null zurück', v && v.r, null);
const calls = (v && v.calls) || [];
pruefe('Verdrahtung: kein Versuch qwen + k3', calls.filter(([mo, k]) => mo === QWEN && k === 'k3').length, 0);
pruefe('Verdrahtung: qwen läuft auf k1,k2,k4,k5', calls.filter(([mo]) => mo === QWEN).map(([, k]) => k), ['k1', 'k2', 'k4', 'k5']);
pruefe('Verdrahtung: gpt-oss-20b probiert auch k3', calls.filter(([mo, k]) => mo === 'openai/gpt-oss-20b' && k === 'k3').length >= 1, true);
const v2 = lauf({ ...K5, GROQ_VORRANG: '1' }, verdrahtung);
pruefe('Verdrahtung mit GROQ_VORRANG=1: qwen darf k3', ((v2 && v2.calls) || []).filter(([mo, k]) => mo === QWEN && k === 'k3').length >= 1, true);

if (fehler) { console.log(`SELBSTTEST FEHLER: ${fehler} von ${n}`); process.exit(1); }
console.log(`SELBSTTEST OK (groq_text Vorrang-Reserve, ${n} Prüfungen)`);
