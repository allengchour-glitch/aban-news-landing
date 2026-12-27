// groq_text_gemini_test.mjs — Selbsttest des GEMINI-GRATIS-Anbieters in groq_text.mjs (03.12.2026).
//   node automation/groq_text_gemini_test.mjs          (Exit 0 = ok, 1 = Fehler)
// Anlass: Groq stellt den Gratis-Tarif ab 14.12.2026 auf 100 Anfragen/Tag und Modell je Organisation um. Als zweiter Gratis-Anbieter ist Google AI Studio vorbereitet
// (GEMINI_API_KEY_TEXT = Schlüssel aus einem Projekt OHNE Abrechnung; Modell per GEMINI_TEXT_MODEL). Ohne diesen Schlüssel muss alles bleiben wie zuvor.
// Geprüft wird: Reihenfolge der Kette (Groq → Gemini gratis → DeepSeek → Gemini bezahlt), Modell/URL, Tageslimit (Datei-Merker 30 min, ohne Warten), falscher Schlüssel
// (2 h), Minutenlimit/Serverfehler (kein Merker), Merker der anderen Prozesse und unplausible Merker, keine Nachbesserung, kontingentFrei() und dass der Schlüssel nie in
// die Ausgabe gelangt. Jeder Fall läuft in einem eigenen Prozess mit sauberer Umgebung; Merker-Dateien liegen in einem Wegwerf-Ordner (die echten /tmp-Dateien bleiben
// unberührt), `fetch` und `setTimeout` sind Attrappen (kein echtes Warten). GROQ_TEXT_MOD=<Pfad> prüft eine andere Fassung des Moduls (Mutationsprobe).
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const MOD = pathToFileURL(process.env.GROQ_TEXT_MOD || path.join(HIER, 'groq_text.mjs')).href;
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'gemini_frei_test_'));
const K5 = { GROQ_API_KEY: 'k1', GROQ_API_KEY2: 'k2', GROQ_API_KEY3: 'k3', GROQ_API_KEY4: 'k4', GROQ_API_KEY5: 'k5' };
const FREI = { GEMINI_API_KEY_TEXT: 'GFREI-GEHEIM-123' };
const DS = { DEEPSEEK_API_KEY: 'ds-GEHEIM-456' };
const BEZ = { GEMINI_API_KEY: 'GBEZ-GEHEIM-789' };
let n = 0, fehler = 0, nr = 0;

function pruefe(name, ist, soll) {
  n++;
  if (JSON.stringify(ist) !== JSON.stringify(soll)) { fehler++; console.log(`FEHLER ${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); }
}

// Ein Fall = ein Prozess. pre(p) bereitet Dateien vor; Rückgabe: { out (letzte stdout-Zeile als JSON), tpd, frei, geheim (kam ein Schlüssel in die Ausgabe?) }.
function lauf(env, code, pre, opt = {}) {
  const dir = path.join(TMP, 'f' + (++nr)); fs.mkdirSync(dir);
  const p = { dir, tpd: path.join(dir, 'tpd.json'), kont: path.join(dir, 'kont.json'), frei: path.join(dir, 'frei.json') };
  if (pre) pre(p);
  const e = { PATH: process.env.PATH || '', HOME: process.env.HOME || '', BILD_FRAGE: '0', ...(opt.ohneUmleitung ? {} : { GROQ_TPD_DATEI: p.tpd, GROQ_KONTINGENT_DATEI: p.kont, GEMINI_FREI_DATEI: p.frei }), GROQ_ORG_DATEI: path.join(p.dir || os.tmpdir(), 'karte.json'), GROQ_TMP_DIR: p.dir || os.tmpdir(), ...env };      // ohneUmleitung: nur für den Attrappen-Schutz
  const r = spawnSync(process.execPath, ['--input-type=module', '-e', `import * as m from ${JSON.stringify(MOD)};\nimport fs from 'node:fs';\n${code}`],
    { env: e, encoding: 'utf8', timeout: Number(process.env.GROQ_TEST_FALL_TIMEOUT_MS || 90000) });
  const alles = (r.stdout || '') + (r.stderr || '');
  const geheim = /GEHEIM/.test(alles.replace(/"keyNachAussen":"[^"]*"/g, ''));
  if (r.status !== 0) { n++; fehler++; console.log('FEHLER Prozess:', (r.stderr || r.error || '').toString().slice(0, 400)); return { ...p, out: null, geheim }; }
  try { return { ...p, out: JSON.parse(r.stdout.trim().split('\n').pop()), geheim }; } catch { n++; fehler++; console.log('FEHLER Ausgabe:', r.stdout.slice(0, 200)); return { ...p, out: null, geheim }; }
}

// Attrappe: Groq (Tageslimit auf allem, ausser groqOk), DeepSeek (guter Text nach 5 ms), Gemini (generativelanguage; fplan(url, key, modell) → { json }).
const KOPF = `
const calls = { groq: 0, ds: 0, gem: [] };
const GUT = JSON.stringify({ title: 'Gepolsterte Jacke', html: '<p>Wärmt an kalten Tagen und lässt sich leicht verstauen.</p>' });
const FLOSKEL = JSON.stringify({ title: 'Rucksack', html: '<p>Dieser Rucksack sorgt für hochwertigen Komfort im Alltag.</p>' });
const TAGESFEHLER = { error: { code: 429, message: 'You exceeded your current quota', status: 'RESOURCE_EXHAUSTED', details: [{ '@type': 'type.googleapis.com/google.rpc.QuotaFailure', violations: [{ quotaMetric: 'generativelanguage.googleapis.com/generate_content_free_tier_requests', quotaId: 'GenerateRequestsPerDayPerProjectPerModel-FreeTier' }] }] } };
const MINUTENFEHLER = { error: { code: 429, message: 'You exceeded your current quota', status: 'RESOURCE_EXHAUSTED', details: [{ '@type': 'type.googleapis.com/google.rpc.QuotaFailure', violations: [{ quotaId: 'GenerateRequestsPerMinutePerProjectPerModel-FreeTier' }] }] } };
let groqOk = false;
let fplan = () => ({ candidates: [{ content: { parts: [{ text: GUT }] } }] });
globalThis.__schlaf = [];       // die verlangten Wartezeiten (ms) — echt gewartet wird nicht (15-s-Pausen, 20-s-Runden)
const st = globalThis.setTimeout; globalThis.setTimeout = (f, ms, ...a) => { if (ms > 100) globalThis.__schlaf.push(ms); return st(f, ms > 100 ? 1 : ms, ...a); };
const mitRetry = (sek) => ({ error: { code: 429, message: 'quota', status: 'RESOURCE_EXHAUSTED', details: [{ '@type': 'type.googleapis.com/google.rpc.QuotaFailure', violations: [{ quotaId: 'GenerateRequestsPerMinutePerProjectPerModel-FreeTier' }] }, { '@type': 'type.googleapis.com/google.rpc.RetryInfo', retryDelay: sek + 's' }] } });
const mockAntwort = (status, json, hdr = {}) => ({ status, headers: { get: (nm) => hdr[nm.toLowerCase()] ?? null }, text: async () => (typeof json === 'string' ? json : JSON.stringify(json)), json: async () => json });
globalThis.fetch = async (url, opt) => {
  url = String(url);
  if (url.includes('api.groq.com')) {
    calls.groq++;
    if (groqOk) return mockAntwort(200, { choices: [{ message: { content: GUT } }] });
    return mockAntwort(429, 'Rate limit reached for model \`x\` in organization \`org_AAA\` on requests per day (RPD): Limit 100, Used 100', { 'retry-after': '864' });
  }
  if (url.includes('deepseek')) { calls.ds++; await new Promise(r => setTimeout(r, 5)); return mockAntwort(200, { choices: [{ message: { content: GUT } }] }); }
  if (url.includes('generativelanguage.googleapis.com')) {
    const mo = /models\\/([^:]+):generateContent\\?key=(.*)$/.exec(url) || [];
    calls.gem.push({ modell: mo[1], key: mo[2], body: JSON.parse(opt.body) });
    await new Promise(r => setTimeout(r, 5));
    return mockAntwort(200, fplan(url, mo[2], mo[1]));
  }
  throw new Error('unerwartete Adresse ' + url);
};
const gemKurz = () => calls.gem.map(c => c.modell + ':' + (c.key === 'GFREI-GEHEIM-123' ? 'FREI' : c.key === 'GBEZ-GEHEIM-789' ? 'BEZ' : '?'));      // nie den Schlüssel selbst ausgeben
const lies = (f) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return null; } };
`;

// ── 1) ohne Gratis-Schlüssel bleibt alles wie zuvor: Groq → DeepSeek, kein einziger Gemini-Aufruf, keine Datei ───────────────────────────────────────
{
  const t = lauf({ ...K5, ...DS }, KOPF + `
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: r && r._modell, ds: calls.ds, gem: calls.gem.length, frei: m.kontingentFrei(), datei: fs.existsSync(process.env.GEMINI_FREI_DATEI) }));`);
  const o = t.out || {};
  pruefe('ohne Schlüssel: DeepSeek liefert, kein Gemini-Aufruf, keine Gratis-Datei', [o.modell, o.ds, o.gem, o.datei], ['deepseek', 1, 0, false]);
  pruefe('ohne Schlüssel: kein Schlüssel in der Ausgabe', t.geheim, false);
}
{
  const t = lauf({ ...K5, ...BEZ }, KOPF + `
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: r && r._modell, gem: gemKurz() }));`);
  const o = t.out || {};
  pruefe('nur bezahltes Gemini: unverändert (Modell gemini-2.5-flash, bezahlter Schlüssel)', [o.modell, o.gem], ['gemini', ['gemini-2.5-flash:BEZ']]);
}
{
  const t = lauf({ ...K5, ...BEZ }, KOPF + `
fplan = () => TAGESFEHLER;       // bezahlter Weg: ein 429 wird WIE BISHER dreimal wiederholt (kein Gratis-Merker)
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ r, gem: calls.gem.length, datei: fs.existsSync(process.env.GEMINI_FREI_DATEI) }));`);
  const o = t.out || {};
  pruefe('bezahltes Gemini mit 429: dreimal versucht, null, keine Gratis-Datei', [o.r, o.gem, o.datei], [null, 3, false]);
}

// ── 2) mit Gratis-Schlüssel: Reihenfolge Groq → Gemini gratis → DeepSeek → Gemini bezahlt ────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, ...FREI, ...DS, ...BEZ }, KOPF + `
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: r && r._modell, ds: calls.ds, gem: gemKurz(), frei: m.kontingentFrei(), tpd: fs.existsSync(process.env.GROQ_TPD_DATEI) }));`);
  const o = t.out || {};
  pruefe('Groq leer: Gemini gratis liefert (Vorgabemodell, Gratis-Schlüssel), DeepSeek und bezahltes Gemini unberührt', [o.modell, o.ds, o.gem], ['gemini-gratis', 0, ['gemini-flash-latest:FREI']]);
  pruefe('Groq leer + Gratis-Gemini: kontingentFrei() frei (trotz Groq-Merker)', [o.tpd, o.frei], [true, true]);
  pruefe('Gratis-Gemini: Schlüssel nie in der Ausgabe', t.geheim, false);
}
{
  const t = lauf({ ...K5, ...FREI, GEMINI_TEXT_MODEL: 'gemini-2.5-flash-lite' }, KOPF + `
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: r && r._modell, gem: gemKurz() }));`);
  pruefe('GEMINI_TEXT_MODEL bestimmt das Modell in der Adresse', (t.out || {}).gem, ['gemini-2.5-flash-lite:FREI']);
}
{
  const t = lauf({ ...K5, ...FREI, ...DS }, KOPF + `
groqOk = true;
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: r && r._modell, gem: calls.gem.length, ds: calls.ds }));`);
  const o = t.out || {};
  pruefe('Groq liefert: Gemini und DeepSeek bleiben unberührt', [o.modell, o.gem, o.ds], ['groq', 0, 0]);
}
{
  const t = lauf({ ...K5, ...FREI }, KOPF + `
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ body: calls.gem[0] && calls.gem[0].body.generationConfig }));`);
  const g = (t.out || {}).body || {};
  pruefe('Gratis-Gemini: gleiche Anfrage-Form wie bisher (JSON, kein Nachdenken, 1500 Tokens)', [g.responseMimeType, g.maxOutputTokens, g.thinkingConfig], ['application/json', 1500, { thinkingBudget: 0 }]);
}

// ── 3) Tageslimit der Gratis-Stufe: nicht warten, Datei-Merker 30 min, zweite Runde fragt nicht mehr, DeepSeek übernimmt ───────────────────────────
{
  const t = lauf({ ...K5, ...FREI, ...DS }, KOPF + `
fplan = () => TAGESFEHLER;
const r1 = await m.textErzeugen('x'); const n1 = calls.gem.length;
const r2 = await m.textErzeugen('y');
console.log(JSON.stringify({ m1: r1 && r1._modell, m2: r2 && r2._modell, n1, n2: calls.gem.length - n1, ds: calls.ds, datei: lies(process.env.GEMINI_FREI_DATEI) }));`);
  const o = t.out || {}, d = o.datei || {};
  pruefe('Tageslimit (PerDay): ein Aufruf, ohne Wiederholung, DeepSeek übernimmt', [o.m1, o.n1], ['deepseek', 1]);
  pruefe('Tageslimit: die zweite Runde fragt Gemini nicht mehr (Merker im Prozess)', [o.m2, o.n2, o.ds], ['deepseek', 0, 2]);
  pruefe('Tageslimit: Datei-Merker 30 min (gesetzt, bis, kein Rest)', [d.bis - d.gesetzt, Object.keys(d).sort()], [1800e3, ['bis', 'gesetzt']]);
}
{
  const t = lauf({ ...K5, ...FREI, ...DS }, KOPF + `
fplan = () => TAGESFEHLER;
await m.textErzeugen('x');
console.log(JSON.stringify({ dateien: fs.readdirSync(process.env.GEMINI_FREI_DATEI.replace(/[^/]*$/, '')).filter(f => f.startsWith('frei')).sort() }));`);
  pruefe('Gratis-Merker atomar geschrieben: keine Zwischendatei bleibt liegen', (t.out || {}).dateien, ['frei.json']);
}
{
  // die Datei lässt sich nicht schreiben (Ordner fehlt): die Sperre gilt trotzdem für den Rest dieses Prozesses
  const t = lauf({ ...K5, ...FREI, ...DS, GEMINI_FREI_DATEI: '/gibt/es/nicht/frei.json' }, KOPF + `
fplan = () => TAGESFEHLER;
await m.textErzeugen('x'); const n1 = calls.gem.length;
await m.textErzeugen('y');
console.log(JSON.stringify({ n1, n2: calls.gem.length - n1 }));`);
  pruefe('Gratis-Datei nicht schreibbar: erste Runde fragt, zweite Runde nicht mehr (Sperre im Prozess)', [(t.out || {}).n1, (t.out || {}).n2], [1, 0]);
}
{
  const t = lauf({ ...K5, ...FREI, ...DS }, KOPF + `
fplan = () => TAGESFEHLER;
await m.textErzeugen('x');
console.log(JSON.stringify({ frei: m.kontingentFrei() }));`);
  pruefe('Gratis-Tageslimit erreicht UND Groq leer: kontingentFrei() = frei erst wieder mit DeepSeek-Lieferung, hier ja (DeepSeek hat nach dem Merker geliefert)', (t.out || {}).frei, true);
}
{
  const t = lauf({ ...K5, ...FREI }, KOPF + `
fplan = () => TAGESFEHLER;
const r = await m.textErzeugen('x');      // kein DeepSeek, kein bezahltes Gemini: nichts liefert
console.log(JSON.stringify({ r, frei: m.kontingentFrei(), datei: !!lies(process.env.GEMINI_FREI_DATEI) }));`);
  const o = t.out || {};
  pruefe('Gratis-Tageslimit, sonst nichts: null, Gratis-Datei da, kontingentFrei() NICHT frei (Groq-Merker gilt wieder)', [o.r, o.datei, o.frei], [null, true, false]);
}

{
  // der Gratis-Anbieter hat geliefert und wird dann (von einem anderen Prozess) gesperrt, Groq ist leer: NICHT frei (eine Gratis-Lieferung hebt den Groq-Merker nicht auf)
  const t = lauf({ ...K5, ...FREI }, KOPF + `
const r = await m.textErzeugen('x');
fs.writeFileSync(process.env.GEMINI_FREI_DATEI, JSON.stringify({ bis: Date.now() + 900e3, gesetzt: Date.now() }));
console.log(JSON.stringify({ modell: r && r._modell, frei: m.kontingentFrei() }));`);
  const o = t.out || {};
  pruefe('Gratis-Lieferung, dann Gratis-Sperre durch einen anderen Prozess, Groq leer: nicht frei', [o.modell, o.frei], ['gemini-gratis', false]);
}

// ── 3b) Wartezeit bei Minutenlimit: Gemini nennt sie selbst («retryDelay»), mindestens 5, höchstens 45 s, sonst 15 s; nach dem letzten Versuch wird nicht mehr gewartet ──
for (const [titel, fehler, erwartet] of [
  ['retryDelay 23 s → 24 s', 'mitRetry(23)', [24000]],
  ['retryDelay 120 s → gedeckelt auf 45 s', 'mitRetry(120)', [45000]],
  ['retryDelay 1 s → mindestens 5 s', 'mitRetry(1)', [5000]],
  ['retryDelay 4.5 s (Bruchteil) → 5,5 s', 'mitRetry(4.5)', [5500]],
  ['kein retryDelay → 15 s', 'MINUTENFEHLER', [15000]],
]) {
  const t = lauf({ ...K5, ...FREI, ...DS }, KOPF + `
fplan = () => ${fehler};
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: r && r._modell, n: calls.gem.length, schlaf: globalThis.__schlaf }));`);
  const o = t.out || {};
  pruefe(`Gratis, Minutenlimit, ${titel}: 2 Versuche, genau eine Pause dazwischen`, [o.modell, o.n, o.schlaf], ['deepseek', 2, erwartet]);
}
{
  const t = lauf({ ...K5, ...BEZ }, KOPF + `
fplan = () => MINUTENFEHLER;
await m.textErzeugen('x');
console.log(JSON.stringify({ n: calls.gem.length, schlaf: globalThis.__schlaf }));`);
  pruefe('bezahltes Gemini, Minutenlimit: 3 Versuche, 2 Pausen à 15 s (nicht nach dem letzten)', [(t.out || {}).n, (t.out || {}).schlaf], [3, [15000, 15000]]);
}

{
  // scheitert das Umbenennen der Sperr-Datei (das Ziel ist ein nicht leerer Ordner), bleibt keine Zwischendatei liegen — und die Sperre gilt trotzdem im Prozess
  const t = lauf({ ...K5, ...FREI, ...DS }, KOPF + `
fplan = () => TAGESFEHLER;
await m.textErzeugen('x'); const n1 = calls.gem.length;
await m.textErzeugen('y');
const dir = process.env.GEMINI_FREI_DATEI.replace(/[^/]*$/, '');
console.log(JSON.stringify({ n1, n2: calls.gem.length - n1, reste: fs.readdirSync(dir).filter(f => /^frei\\.json\\./.test(f)) }));`,
    (p) => { fs.mkdirSync(p.frei); fs.writeFileSync(path.join(p.frei, 'x'), '1'); });
  const o = t.out || {};
  pruefe('Gratis-Merker: Umbenennen scheitert → keine Zwischendatei, Sperre gilt im Prozess', [o.reste, o.n1, o.n2], [[], 1, 0]);
}

// ── 4) falscher Schlüssel/Modell (400/401/403/404): Konfiguration, kein Zufall → 2 h; Minutenlimit und Serverfehler: kein Merker ─────────────────
for (const code of [400, 401, 403, 404]) {
  const t = lauf({ ...K5, ...FREI, ...DS }, KOPF + `
fplan = () => ({ error: { code: ${code}, message: 'API key not valid. Please pass a valid API key.', status: 'INVALID_ARGUMENT' } });
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: r && r._modell, n: calls.gem.length, datei: lies(process.env.GEMINI_FREI_DATEI) }));`);
  const o = t.out || {}, d = o.datei || {};
  pruefe(`Fehler ${code}: ein Aufruf, DeepSeek übernimmt, Merker 2 h`, [o.modell, o.n, d.bis - d.gesetzt], ['deepseek', 1, 7200e3]);
}
{
  const t = lauf({ ...K5, ...FREI, ...DS }, KOPF + `
fplan = () => MINUTENFEHLER;
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: r && r._modell, n: calls.gem.length, datei: fs.existsSync(process.env.GEMINI_FREI_DATEI) }));`);
  const o = t.out || {};
  pruefe('Minutenlimit (PerMinute): zweimal versucht (Gratis: 2 Versuche), KEIN Merker, DeepSeek übernimmt', [o.modell, o.n, o.datei], ['deepseek', 2, false]);
}
{
  // Dienst gestört (5xx): einmal nach 5 s wiederholen, scheitert auch das → Sperre 10 min (sonst bezahlt der Importer die CJ-Abfragen für Produkte ohne Text); DeepSeek übernimmt
  const t = lauf({ ...K5, ...FREI, ...DS }, KOPF + `
fplan = () => ({ error: { code: 503, message: 'The model is overloaded', status: 'UNAVAILABLE' } });
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: r && r._modell, n: calls.gem.length, datei: lies(process.env.GEMINI_FREI_DATEI), schlaf: globalThis.__schlaf }));`);
  const o = t.out || {}, d = o.datei || {};
  pruefe('Serverfehler 503: zweiter Versuch nach 5 s, dann Merker 10 min, DeepSeek übernimmt', [o.modell, o.n, d.bis - d.gesetzt, o.schlaf], ['deepseek', 2, 600e3, [5000]]);
}
{
  // ein einzelner 503, dann Erfolg: Text von Gemini gratis, KEIN Merker
  const t = lauf({ ...K5, ...FREI, ...DS }, KOPF + `
let nn = 0; fplan = () => ++nn === 1 ? ({ error: { code: 503, message: 'overloaded', status: 'UNAVAILABLE' } }) : ({ candidates: [{ content: { parts: [{ text: GUT }] } }] });
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: r && r._modell, n: calls.gem.length, datei: fs.existsSync(process.env.GEMINI_FREI_DATEI), schlaf: globalThis.__schlaf }));`);
  const o = t.out || {};
  pruefe('einzelner 503, dann Text: Gemini gratis liefert, KEIN Merker', [o.modell, o.n, o.datei, o.schlaf], ['gemini-gratis', 2, false, [5000]]);
}
{
  // Netz weg (fetch wirft) nur für Gemini: wie ein gestörter Dienst — zweiter Versuch nach 5 s, dann Merker 10 min
  const t = lauf({ ...K5, ...FREI, ...DS }, KOPF + `
fplan = () => { throw new Error('getaddrinfo ENOTFOUND generativelanguage.googleapis.com'); };
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: r && r._modell, datei: lies(process.env.GEMINI_FREI_DATEI), schlaf: globalThis.__schlaf }));`);
  const o = t.out || {}, d = o.datei || {};
  pruefe('Netz weg (Gemini): Merker 10 min, eine Pause von 5 s, DeepSeek übernimmt', [o.modell, d.bis - d.gesetzt, o.schlaf], ['deepseek', 600e3, [5000]]);
}
{
  const t = lauf({ ...K5, ...FREI, ...DS }, KOPF + `
fplan = () => ({ candidates: [{ content: { parts: [{ text: 'Entschuldigung, das kann ich nicht.' }] } }] });
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: r && r._modell, n: calls.gem.length, datei: fs.existsSync(process.env.GEMINI_FREI_DATEI) }));`);
  const o = t.out || {};
  pruefe('Antwort ohne JSON: zweimal versucht, kein Merker, DeepSeek übernimmt', [o.modell, o.n, o.datei], ['deepseek', 2, false]);
}

// ── 5) Merker der anderen Prozesse: gültig → kein Aufruf; abgelaufen, aus der Zukunft oder viel zu lang → ignoriert ─────────────────────────────────
for (const [titel, merker, gefragt] of [
  ['gültig (15 min)', () => ({ bis: Date.now() + 900e3, gesetzt: Date.now() - 900e3 }), 0],
  ['abgelaufen', () => ({ bis: Date.now() - 1000, gesetzt: Date.now() - 1800e3 }), 1],
  ['unplausibel lang (5 h voraus)', () => ({ bis: Date.now() + 5 * 3600e3, gesetzt: Date.now() }), 1],
  ['bis als Text statt Zahl', () => ({ bis: String(Date.now() + 900e3), gesetzt: Date.now() }), 1],
  ['aus der Zukunft gesetzt', () => ({ bis: Date.now() + 1800e3, gesetzt: Date.now() + 3600e3 }), 1],
  ['genau 2 h voraus (Obergrenze) gilt', () => ({ bis: Date.now() + 7200e3, gesetzt: Date.now() }), 0],
]) {
  const t = lauf({ ...K5, ...FREI, ...DS }, KOPF + `
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: r && r._modell, n: calls.gem.length }));`, (p) => fs.writeFileSync(p.frei, JSON.stringify(merker())));
  const o = t.out || {};
  pruefe(`fremder Gratis-Merker ${titel}: ${gefragt} Aufruf(e) an Gemini`, [o.n, o.modell], [gefragt, gefragt ? 'gemini-gratis' : 'deepseek']);
}
{
  const t = lauf({ ...K5, ...FREI, ...DS }, KOPF + `
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ n: calls.gem.length, modell: r && r._modell }));`, (p) => fs.writeFileSync(p.frei, '{kaputt'));
  const o = t.out || {};
  pruefe('kaputte Gratis-Datei: kein Absturz, Gemini wird gefragt', [o.n, o.modell], [1, 'gemini-gratis']);
}

// ── 6) keine Nachbesserung bei der Gratis-Stufe (jede Anfrage zählt) ───────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, ...FREI, ...DS }, KOPF + `
fplan = () => ({ candidates: [{ content: { parts: [{ text: FLOSKEL }] } }] });
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: r && r._modell, n: calls.gem.length, html: r && r.html }));`);
  const o = t.out || {};
  pruefe('Floskel-Text der Gratis-Stufe: genommen, KEINE zweite Anfrage', [o.modell, o.n], ['gemini-gratis', 1]);
}
{
  const t = lauf({ ...K5, ...DS }, KOPF + `
const r = await m.textErzeugen('x');
console.log(JSON.stringify({ n: calls.ds }));`);
  pruefe('DeepSeek: gute Texte brauchen weiter nur EINE Anfrage', (t.out || {}).n, 1);
}

// ── 7) kontingentFrei(): Gratis-Anbieter eingerichtet → frei trotz Groq-Merker; sonst gilt der Groq-Merker ───────────────────────────────────────────
const MERKER = (p) => fs.writeFileSync(p.tpd, JSON.stringify({ bis: Date.now() + 600e3, gesetzt: Date.now() - 1000 }));
pruefe('ohne Schlüssel + Groq-Merker: nicht frei', lauf({ ...K5 }, KOPF + `console.log(JSON.stringify(m.kontingentFrei()))`, MERKER).out, false);
pruefe('mit Schlüssel + Groq-Merker: frei', lauf({ ...K5, ...FREI }, KOPF + `console.log(JSON.stringify(m.kontingentFrei()))`, MERKER).out, true);
pruefe('mit Schlüssel, aber Gratis-Merker (15 min) + Groq-Merker: nicht frei',
  lauf({ ...K5, ...FREI }, KOPF + `console.log(JSON.stringify(m.kontingentFrei()))`, (p) => { MERKER(p); fs.writeFileSync(p.frei, JSON.stringify({ bis: Date.now() + 900e3, gesetzt: Date.now() })); }).out, false);
pruefe('mit Schlüssel, Gratis-Merker abgelaufen + Groq-Merker: frei',
  lauf({ ...K5, ...FREI }, KOPF + `console.log(JSON.stringify(m.kontingentFrei()))`, (p) => { MERKER(p); fs.writeFileSync(p.frei, JSON.stringify({ bis: Date.now() - 5000, gesetzt: Date.now() - 1800e3 })); }).out, true);
pruefe('ohne Schlüssel, ohne Merker: frei (wie zuvor)', lauf({ ...K5 }, KOPF + `console.log(JSON.stringify(m.kontingentFrei()))`).out, true);
pruefe('leerer Schlüssel (nur Leerraum) zählt als nicht eingerichtet', lauf({ ...K5, GEMINI_API_KEY_TEXT: '   ' }, KOPF + `console.log(JSON.stringify(m.kontingentFrei()))`, MERKER).out, false);

// ── 7b) Attrappen-Schutz: ersetztes fetch, Dateien NICHT umgelenkt → die echten /tmp-Dateien werden weder gelesen noch geschrieben; die Sperre gilt trotzdem im Prozess ──────
// (die fs-Aufrufe werden aufgezeichnet, nichts wird echt geschrieben)
{
  const t = lauf({ ...K5, ...FREI, ...DS }, `
const rf = fs.readFileSync, schreib = [], lese = [];
const karte = (p) => /karte\\.json/.test(String(p)), wf0 = fs.writeFileSync, rn0 = fs.renameSync, ul0 = fs.unlinkSync;      // die Konten-Karte liegt im Wegwerf-Ordner (K4, 06.12.): echt durchlassen, nicht mitzählen
fs.writeFileSync = (p, ...a) => { if (karte(p)) return wf0(p, ...a); schreib.push(String(p)); }; fs.renameSync = (a, b) => { if (karte(b)) return rn0(a, b); schreib.push('mv ' + b); }; fs.unlinkSync = (p, ...a) => { if (karte(p)) return ul0(p, ...a); };
fs.readFileSync = (p, ...a) => { const s = String(p); if (/^\\/tmp\\/(groq_|gemini_frei)/.test(s) && !karte(s)) { lese.push(s); throw new Error('ENOENT'); } return rf(p, ...a); };
` + KOPF + `
fplan = () => TAGESFEHLER;
await m.textErzeugen('x'); const n1 = calls.gem.length;
await m.textErzeugen('y');
console.log(JSON.stringify({ n1, n2: calls.gem.length - n1, schreib, lese }));`, null, { ohneUmleitung: true });
  const o = t.out || {};
  pruefe('Attrappe ohne Umleitung: Gratis-Tageslimit schreibt und liest KEINE echte Datei', [o.schreib, o.lese], [[], []]);
  pruefe('Attrappe ohne Umleitung: die Sperre gilt trotzdem im Prozess (zweite Runde fragt Gemini nicht mehr)', [o.n1, o.n2], [1, 0]);
}

// ── 8) Verdrahtung: die Importer fragen kontingentFrei() und drucken das Modell, sobald es nicht «groq» ist ──────────────────────────────────────────
{
  const src = (f) => fs.readFileSync(path.join(HIER, f), 'utf8');
  for (const f of ['cj_sku_import.mjs', 'cj_category_fill.mjs', 'cj_trending_import.mjs']) {
    const s = src(f);
    pruefe(`${f}: fragt kontingentFrei() vor der CJ-Abfrage`, /kontingentFrei\(\)/.test(s), true);
    pruefe(`${f}: druckt das Modell, wenn es nicht groq ist`, /_modell\s*!==\s*'groq'/.test(s), true);
  }
}

fs.rmSync(TMP, { recursive: true, force: true });
if (fehler) { console.log(`\n${fehler} FEHLER von ${n} Prüfungen`); process.exit(1); }
console.log(`SELBSTTEST OK (Gemini-Gratis-Anbieter in groq_text, ${n} Prüfungen)`);
