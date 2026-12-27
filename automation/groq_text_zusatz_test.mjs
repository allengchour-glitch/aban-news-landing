// groq_text_zusatz_test.mjs — Zusatzprüfungen zur GROQ-VORSORGE (Gegenlesung 03.12.2026, Mutationsjagd): Anfragekörper/Adresse, Wartezeiten der Minutengrenze, Neufassung,
// Schlüssel mit Leerraum, nicht beschreibbare Dateien, Wächter-Rümpfe der Importer, Merker-/Eimer-Grenzen. Gegenstück zu groq_text_limit_test.mjs.
//   node automation/groq_text_zusatz_test.mjs                       (Exit 0 = alle grün)
//   GROQ_TEXT_MOD=<Pfad> node automation/groq_text_zusatz_test.mjs   (andere Fassung des Moduls; die Prüfungen tragen [hNN] = Kennung der Mutation, die sie töten)
// Gleiche Bauart wie der Originaltest: jeder Fall = eigener Prozess mit sauberer Umgebung, fetch ist eine Attrappe, Dateien im Wegwerf-Ordner (die echten /tmp-Dateien bleiben unberührt).
// Dazu: Anfragekörper/Adressen werden aufgezeichnet, die Uhr ist künstlich (zeit.versatz / zeit.eingefroren) und setTimeout() ≥ 100 ms wird nicht abgewartet, sondern
// aufgezeichnet (delays) und auf die künstliche Uhr gerechnet.
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const AUTOMATION = process.env.GROQ_AUTOMATION || HIER;
const MOD = pathToFileURL(process.env.GROQ_TEXT_MOD || path.join(AUTOMATION, 'groq_text.mjs')).href;
const SRC = process.env.GROQ_TEST_SRC || AUTOMATION;
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'groq_zusatz_'));
const K5 = { GROQ_API_KEY: 'k1', GROQ_API_KEY2: 'k2', GROQ_API_KEY3: 'k3', GROQ_API_KEY4: 'k4', GROQ_API_KEY5: 'k5' };
const GELERNT = { GROQ_ORG_GRUPPEN: '' };
const M20 = 'openai/gpt-oss-20b', M120 = 'openai/gpt-oss-120b', QWEN = 'qwen/qwen3.8-27b';
const sidVon = (k) => crypto.createHash('sha1').update(k).digest('hex').slice(0, 6);
const ZEITLIMIT = Number(process.env.GROQ_TEST_FALL_TIMEOUT_MS || 60000);
let n = 0, fehler = 0, nr = 0;
const gefehlt = [];

function pruefe(name, ist, soll) {
  n++;
  if (JSON.stringify(ist) !== JSON.stringify(soll)) { fehler++; gefehlt.push(name); console.log(`FEHLER ${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); }
}

function lauf(env, code, pre) {
  const dir = path.join(TMP, 'f' + (++nr)); fs.mkdirSync(dir);
  const p = { dir, tpd: path.join(dir, 'tpd.json'), kont: path.join(dir, 'kont.json') };
  if (pre) pre(p);
  const e = { PATH: process.env.PATH || '', HOME: process.env.HOME || '', BILD_FRAGE: '0', ...(process.env.NODE_OPTIONS ? { NODE_OPTIONS: process.env.NODE_OPTIONS } : {}), GROQ_TPD_DATEI: p.tpd, GROQ_KONTINGENT_DATEI: p.kont, GEMINI_FREI_DATEI: path.join(dir, 'frei.json'), GROQ_ORG_DATEI: path.join(dir, 'karte.json'), GROQ_TMP_DIR: dir, ...env };
  const r = spawnSync(process.execPath, ['--input-type=module', '-e', `import * as m from ${JSON.stringify(MOD)};\nimport fs from 'node:fs';\nimport path from 'node:path';\n${code}`],
    { env: e, encoding: 'utf8', timeout: ZEITLIMIT });
  if (r.status !== 0) { n++; fehler++; gefehlt.push('Prozess#' + nr); console.log('FEHLER Prozess#' + nr + ':', (r.stderr || r.error || '').toString().slice(0, 300)); return { ...p, out: null }; }
  try { return { ...p, out: JSON.parse(r.stdout.trim().split('\n').pop()), stderr: r.stderr }; } catch { n++; fehler++; gefehlt.push('Ausgabe#' + nr); console.log('FEHLER Ausgabe:', r.stdout.slice(0, 200)); return { ...p, out: null }; }
}

const KOPF = `
const calls = [], bodies = [], urls = [];
let ORG = { k1: 'org_AAA', k2: 'org_AAA', k3: 'org_BBB', k4: 'org_AAA', k5: 'org_AAA' };
const GUT = JSON.stringify({ title: 'Gepolsterte Jacke', html: '<p>Wärmt an kalten Tagen und lässt sich leicht verstauen.</p>' });
const FLOSKEL = JSON.stringify({ title: 'Rucksack', html: '<p>Dieser Rucksack sorgt für hochwertigen Komfort im Alltag.</p>' });
const ART = { rpd: 'requests per day (RPD)', tpd: 'tokens per day (TPD)', rpm: 'requests per minute (RPM)', tpm: 'tokens per minute (TPM)' };
const sperrText = (art, model, key) => 'Rate limit reached for model \`' + model + '\` in organization \`' + (ORG[key] || 'org_ZZZ') + '\` service tier \`on_demand\` on ' + ART[art] + ': Limit 100, Used 100, Requested 1. Please try again in 14m24s. Need more tokens? Upgrade to Dev Tier today.';
const sperr = (art, model, key, retry = '864') => ({ status: 429, hdr: { 'retry-after': retry }, text: sperrText(art, model, key) });
const ok = (inhalt, hdr) => ({ status: 200, hdr: hdr || {}, json: { choices: [{ message: { content: inhalt } }] } });
const eimer = (rest, lim = 100, reset) => { const h = { 'x-ratelimit-limit-requests': String(lim), 'x-ratelimit-remaining-requests': String(rest) }; if (reset) h['x-ratelimit-reset-requests'] = reset; return h; };
let plan = () => ({ status: 429, hdr: {}, text: '' });
// künstliche Uhr: versatz verschiebt, eingefroren hält an (und wird von setTimeout vorgerückt)
const jetztReal = Date.now.bind(Date); const zeit = { versatz: 0, eingefroren: null };
Date.now = () => zeit.eingefroren !== null ? zeit.eingefroren : jetztReal() + zeit.versatz;
const delays = []; const stReal = globalThis.setTimeout;
globalThis.setTimeout = (fn, ms, ...a) => { if (ms >= 100) { delays.push(ms); if (zeit.eingefroren !== null) zeit.eingefroren += ms; else zeit.versatz += ms; return stReal(fn, 0, ...a); } return stReal(fn, ms, ...a); };
globalThis.fetch = async (url, opt) => {
  const u = String(url);
  if (u.includes('deepseek')) { await new Promise(r => stReal(r, 5)); globalThis.dsN = (globalThis.dsN || 0) + 1; (globalThis.dsPrompts = globalThis.dsPrompts || []).push(JSON.parse(opt.body).messages[0].content);
    if (globalThis.dsAus) return { status: 402, headers: { get: () => null }, text: async () => '', json: async () => ({ error: { message: 'Insufficient Balance' } }) };
    const inhalt = globalThis.dsPlan ? globalThis.dsPlan(globalThis.dsN) : GUT;
    if (inhalt === 'FEHLER') return { status: 402, headers: { get: () => null }, text: async () => '', json: async () => ({ error: { message: 'x' } }) };
    return { status: 200, headers: { get: () => null }, text: async () => '', json: async () => ({ choices: [{ message: { content: inhalt } }] }) }; }
  if (u.includes('generativelanguage')) { await new Promise(r => stReal(r, 5)); return { status: 200, headers: { get: () => null }, text: async () => '', json: async () => ({ candidates: [{ content: { parts: [{ text: GUT }] } }] }) }; }
  const b = JSON.parse(opt.body), model = b.model, key = String(opt.headers.Authorization).replace('Bearer ', '');
  calls.push([model, key]); bodies.push(b); urls.push(u);
  const p = plan(model, key, calls.length), hdr = p.hdr || {};
  return { status: p.status, headers: { get: (nm) => hdr[nm.toLowerCase()] ?? null }, text: async () => { if (p.textFehler) throw new Error('boom'); return p.text ?? ''; }, json: async () => p.json ?? {} };
};
const kurz = (cs) => cs.map(([mo, k]) => mo.split('/')[1] + ':' + k);
const eintrag = (rest, t, lim = 100, extra = {}) => ({ rest, lim, t, ...extra });
const lies = (f) => JSON.parse(fs.readFileSync(f, 'utf8'));
`;
const BEZUG = `const M20 = ${JSON.stringify(M20)}, M120 = ${JSON.stringify(M120)}, QWEN = ${JSON.stringify(QWEN)};\n`;
const K = BEZUG + KOPF;

// ── Z1) Anfragekörper und Adresse: Modell-Parameter (Reasoning-Aufwand, max_tokens), temperature, Prompt ─────────────────────────────────
{
  const t = lauf(K5, K + `
plan = (model, key) => sperr('rpd', model, key);
await m.groqText('PROMPT-X');
const erste = {}; bodies.forEach((b, i) => { if (!erste[b.model]) erste[b.model] = { b, url: urls[i] }; });
console.log(JSON.stringify(erste));`);
  const o = t.out || {};
  const URL = 'https://api.groq.com/openai/v1/chat/completions';
  pruefe('[h60] Groq-Adresse', Object.values(o).map(x => x.url), [URL, URL, URL]);
  for (const [mo, re, mt] of [[M20, 'low', 1500], [M120, 'low', 2500], [QWEN, 'none', 1400]]) {
    const b = (o[mo] || {}).b || {};
    pruefe(`[h54][h55][h58][h59] Anfragekörper ${mo}`, [b.model, b.temperature, b.messages && b.messages[0].content, b.reasoning_effort, b.max_tokens], [mo, 0.5, 'PROMPT-X', re, mt]);
  }
}

// ── Z2) 429 ohne retry-after: 5 s warten und wiederholen (nicht verwerfen, nicht 20 s) ───────────────────────────────────────────────
{
  const t = lauf(K5, K + `
plan = (model, key, nn) => nn <= 5 ? { status: 429, hdr: {}, text: sperrText('rpm', model, key) } : ok(GUT, eimer(90));
const r = await m.groqText('x');
console.log(JSON.stringify({ r: r && r.title, n: calls.length, delays }));`);
  pruefe('[h30][h31] 429 ohne retry-after: 5 s warten, dann Text', t.out, { r: 'Gepolsterte Jacke', n: 6, delays: [5000] });
}

// ── Z3) Wartezeit je Runde höchstens 20 s (retry-after 100 s) ─────────────────────────────────────────────────────────────────────────
{
  const t = lauf(K5, K + `
plan = (model, key) => sperr('rpm', model, key, '100');
const r = await m.groqText('x');
console.log(JSON.stringify({ r, n: calls.length, delays }));`);
  pruefe('[h32][h33] Wartezeit auf 20 s begrenzt, zwei Wartezeiten, drei Runden', t.out, { r: null, n: 15, delays: [20000, 20000] });
}

// ── Z4) Minutensperre mit Rest < 1 s aus dem Vorlauf: aufrunden, warten, wiederholen (sonst geht das Produkt verloren) ─────────────────────────
{
  const t = lauf(K5, K + `
plan = (model, key, nn) => nn <= 5 ? sperr('rpm', model, key, '1') : ok(GUT, eimer(90));
zeit.eingefroren = jetztReal();
await m.groqText('x', { runde: 2 });          // setzt die Minutensperren (1 s), wartet nicht
zeit.eingefroren += 400;                      // 0,4 s später: Rest 0,6 s
const r = await m.groqText('x');
console.log(JSON.stringify({ r: r && r.title, n: calls.length, delays }));`);
  pruefe('[h17][h18] Minutenrest 0,6 s: auf 1 s aufrunden, warten, Text kommt', t.out, { r: 'Gepolsterte Jacke', n: 6, delays: [1000] });
}

// ── Z5) «erstmals»: Lücke 1 h 59 min bleibt eine Not, 2 h 01 min nicht ────────────────────────────────────────────────────────────────────
{
  const t = lauf(K5, K + `
plan = (model, key) => sperr('rpd', model, key);
const f = process.env.GROQ_TPD_DATEI;
await m.groqText('x'); const a = lies(f);
zeit.versatz += 1800e3 + 119 * 60e3;          // 119 min nach Ablauf der Marke
await m.groqText('x'); const b = lies(f);
zeit.versatz += 1800e3 + 121 * 60e3;          // 121 min nach Ablauf von b
await m.groqText('x'); const c = lies(f);
console.log(JSON.stringify({ bleibt: b.erstmals === a.erstmals, neu: c.erstmals === c.gesetzt && c.erstmals !== b.erstmals }));`);
  pruefe('[h20] Lücke 119 min: «erstmals» bleibt', (t.out || {}).bleibt, true);
  pruefe('[h21] Lücke 121 min: «erstmals» neu', (t.out || {}).neu, true);
}
// Altformat (ohne «erstmals») trägt seine «gesetzt»-Zeit weiter
{
  const t = lauf(K5, K + `
plan = (model, key) => sperr('rpd', model, key);
const f = process.env.GROQ_TPD_DATEI; const alt = lies(f);
await m.groqText('x'); const mk = lies(f);
console.log(JSON.stringify({ gleich: mk.erstmals === alt.gesetzt, erstmals: mk.erstmals, gesetzt: alt.gesetzt }));`,
    (p) => fs.writeFileSync(p.tpd, JSON.stringify({ bis: Date.now() - 600e3, gesetzt: Date.now() - 2400e3 })));
  pruefe('[h22] Marke im Altformat ohne «erstmals»: «gesetzt» wird übernommen', (t.out || {}).gleich, true);
}

// ── Z6) Zwischendateien: Name mit pid, atomares Umbenennen (Merker UND Kontingent), Aufräumen bei Fehlschlag ───────────────────────────────
{
  const code = (plan) => K + `
const ren = []; const rr = fs.renameSync; fs.renameSync = (a, b) => { ren.push([path.basename(String(a)), path.basename(String(b))]); return rr(a, b); };
const wr = []; const ww = fs.writeFileSync; fs.writeFileSync = (p, ...r) => { wr.push(path.basename(String(p))); return ww(p, ...r); };
plan = ${plan};
await m.groqText('x');
console.log(JSON.stringify({ ren, wr, pid: process.pid }));`;
  const a = (lauf(K5, code(`(model, key) => sperr('rpd', model, key)`)).out || {});
  const ohneKarte = (x) => (x || []).filter(e => !/^karte\.json/.test(Array.isArray(e) ? e[1] : e));      // die Konten-Karte (K4, Wegwerf-Ordner) hat eigene Zwischendateien
  pruefe('[h24] Merker: Zwischendatei trägt die pid und wird umbenannt', [ohneKarte(a.ren), ohneKarte(a.wr)], [[['tpd.json.' + a.pid, 'tpd.json']], ['tpd.json.' + a.pid]]);
  const b = (lauf(K5, code(`() => ok(GUT, eimer(90))`)).out || {});
  pruefe('[h94][h95] Kontingent: Zwischendatei trägt die pid, atomar umbenannt, nie direkt in die Zieldatei', [ohneKarte(b.ren), ohneKarte(b.wr)], [[['kont.json.' + b.pid, 'kont.json']], ['kont.json.' + b.pid]]);
}
{
  const t = lauf(K5, K + `
plan = (model, key) => sperr('rpd', model, key);
await m.groqText('x');
console.log(JSON.stringify({ dateien: fs.readdirSync(path.dirname(process.env.GROQ_TPD_DATEI)).sort() }));`,
    (p) => { fs.mkdirSync(p.tpd); fs.writeFileSync(path.join(p.tpd, 'x'), '1'); });      // Ziel ist ein gefülltes Verzeichnis → rename scheitert
  pruefe('[h25] scheitert das Umbenennen, bleibt keine Zwischendatei liegen', ((t.out || {}).dateien || []).filter(f => !/^karte\.json/.test(f)), ['tpd.json']);
}

// ── Z7) Merker nur bei REINEM Tageslimit; nie ohne Schlüssel ────────────────────────────────────────────────────────────────────────────
{
  const t = lauf({}, K + `
const r = await m.groqText('x');
console.log(JSON.stringify({ r, merker: fs.existsSync(process.env.GROQ_TPD_DATEI), frei: m.kontingentFrei(), n: calls.length }));`);
  pruefe('[h37] ohne Schlüssel: null, KEIN Merker (die Ersatzanbieter entscheiden), frei', t.out, { r: null, merker: false, frei: true, n: 0 });
}
{
  const t = lauf(K5, K + `
plan = (model, key) => model === M120 ? { status: 500, hdr: {}, text: '', json: { error: { message: 'boom' } } } : sperr('rpd', model, key);
const r = await m.groqText('x');
console.log(JSON.stringify({ r, merker: fs.existsSync(process.env.GROQ_TPD_DATEI), frei: m.kontingentFrei() }));`);
  // seit der Gegenlesung: alles Versuchte scheiterte am Tageslimit ODER fiel aus (120b: 5xx) → Warten hilft, ein Produkt zu kaufen hilft nicht → Merker, nicht frei (Wiederholung nach ≥ 30 min)
  pruefe('[h38] Tageslimit auf 20b/qwen, 500er auf 120b: Merker (der Rest fiel aus), nicht frei', t.out, { r: null, merker: true, frei: false });
}
// letzter Tageslimit-retry-after gewinnt nicht: das höchste zählt (Merker so lange wie das längste Limit)
{
  const t = lauf(K5, K + `
plan = (model, key) => model === M20 ? sperr('rpd', model, key, '7000') : sperr('rpd', model, key, '100');
await m.groqText('x');
const mk = lies(process.env.GROQ_TPD_DATEI);
console.log(JSON.stringify({ dauer: (mk.bis - mk.gesetzt) / 1000 }));`);
  pruefe('[h41] Merker folgt dem HÖCHSTEN Tageslimit-retry-after (7000 s), nicht dem letzten (100 s)', (t.out || {}).dauer, 7000);
}

// ── Z8) Neufassung (zweite Anfrage): nur die bessere nehmen, Original-Prompt mitschicken, Wiederholungsrunde behält das Flag ─────────────────
{
  const SCHLECHT = `JSON.stringify({ title: 'Erste', html: '<p>Dieser Rucksack sorgt für hochwertigen Komfort.</p>' })`;     // Mangel 3
  const EINS = `JSON.stringify({ title: 'Erste', html: '<p>Dieser Rucksack wiegt 300 g.</p>' })`;                                // Mangel 1 (nur «Dieser»)
  const BESSER = `JSON.stringify({ title: 'Zweite', html: '<p>Wärmt an kalten Tagen.</p>' })`;                                   // Mangel 0
  const ZWEI_SCHLECHT = `JSON.stringify({ title: 'Zweite', html: '<p>Dieser Rucksack sorgt für hochwertigen Komfort.</p>' })`;  // Mangel 3
  const a = lauf(K5, K + `
plan = (model, key, nn) => ok(nn === 1 ? ${SCHLECHT} : ${BESSER}, eimer(90));
const r = await m.groqText('PROMPT-ORIG');
console.log(JSON.stringify({ t: r && r.title, n: calls.length, zweiter: bodies[1] && bodies[1].messages[0].content }));`).out || {};
  pruefe('[h46] bessere Neufassung wird genommen', [a.t, a.n], ['Zweite', 2]);
  pruefe('[h49] Neufassung trägt den ORIGINAL-Prompt und die Aufforderung', [(a.zweiter || '').startsWith('PROMPT-ORIG'), /ACHTUNG/.test(a.zweiter || '')], [true, true]);
  const b = lauf(K5, K + `
plan = (model, key, nn) => ok(nn === 1 ? ${EINS} : ${ZWEI_SCHLECHT}, eimer(90));
const r = await m.groqText('PROMPT-ORIG');
console.log(JSON.stringify({ t: r && r.title, n: calls.length }));`).out || {};
  pruefe('[h51] ein einziger Mangel («Dieser…») löst die Neufassung aus', b.n, 2);
  pruefe('[h48] schlechtere Neufassung wird NICHT genommen', b.t, 'Erste');
  const c = lauf(K5, K + `
plan = (model, key, nn) => ok(nn === 1 ? ${SCHLECHT} : ${ZWEI_SCHLECHT}, eimer(90));
const r = await m.groqText('PROMPT-ORIG');
console.log(JSON.stringify({ t: r && r.title, n: calls.length }));`).out || {};
  pruefe('[h47] gleich schlechte Neufassung wird NICHT genommen (nur messbar besser)', [c.t, c.n], ['Erste', 2]);
  // Wiederholungsrunde der Neufassung darf keine dritte Anfrage auslösen: 1 Original + 5 gedrosselte + 1 Wiederholung = 7
  const d = lauf(K5, K + `
plan = (model, key, nn) => nn === 1 ? ok(${SCHLECHT}, eimer(90)) : nn <= 6 ? sperr('rpm', model, key, '1') : ok(${SCHLECHT}, eimer(90));
const r = await m.groqText('PROMPT-ORIG');
console.log(JSON.stringify({ t: r && r.title, n: calls.length }));`).out || {};
  pruefe('[h35] Wiederholungsrunde der Neufassung bleibt eine Neufassung (kein dritter Text, 7 Anfragen)', [d.t, d.n], ['Erste', 7]);
}

// ── Z9) Beobachter: auch die 429-Antwort trägt den Füllstand ────────────────────────────────────────────────────────────────────────────
{
  const t = lauf(K5, K + `
plan = (model, key) => ({ ...sperr('rpd', model, key), hdr: { 'retry-after': '864', ...eimer(0) } });
await m.groqText('x');
const d = lies(process.env.GROQ_KONTINGENT_DATEI);
console.log(JSON.stringify({ e: d[M20 + '|org:g0'] && [d[M20 + '|org:g0'].rest, d[M20 + '|org:g0'].lim] }));`);
  pruefe('[h45] 429-Antwort mit Kopfzeilen: Füllstand 0 von 100 wird geteilt', (t.out || {}).e, [0, 100]);
}

// ── Z10) Stand anderer Prozesse: Zwischenspeicher läuft nach 20 s ab, der FRISCHERE Eintrag gewinnt ──────────────────────────────────────────
{
  const t = lauf(K5, K + `
plan = () => ok(GUT, eimer(90));
await m.groqText('x');                                                                    // Prozess beobachtet 90 %
fs.writeFileSync(process.env.GROQ_KONTINGENT_DATEI, JSON.stringify({ [M20 + '|org:g0']: eintrag(5, Date.now() + 1000) }));   // anderer Prozess: 5 %, frischer
zeit.versatz += 25000;                                                                    // Zwischenspeicher (20 s) abgelaufen
const n1 = calls.length; await m.groqText('x');
console.log(JSON.stringify({ zweite: calls.slice(n1) }));`);
  pruefe('[h81][h83][h84] frischerer Dateistand (5 %) nach 25 s berücksichtigt → Organisation A bleibt stehen → k3', (t.out || {}).zweite, [[M20, 'k3']]);
}

// ── Z11) Drossel des Schreibens: 15 s, knapp (< 50 %) sofort ────────────────────────────────────────────────────────────────────────────
{
  const t = lauf(K5, K + `
let rest = 95; plan = () => ok(GUT, eimer(rest));
const f = process.env.GROQ_KONTINGENT_DATEI; const w = [];
const gelesen = () => (lies(f)[M20 + '|org:g0'] || {}).rest;
zeit.eingefroren = jetztReal();
await m.groqText('x'); w.push(gelesen());                                          // t=0: erste Beobachtung wird immer geschrieben
zeit.eingefroren += 1000;  rest = 85; await m.groqText('x'); w.push(gelesen());    // +1 s, Eimer ≥ 50 % → gedrosselt
zeit.eingefroren += 1000;  rest = 40; await m.groqText('x'); w.push(gelesen());    // +2 s, knapp → sofort
zeit.eingefroren += 10000; rest = 70; await m.groqText('x'); w.push(gelesen());    // 10 s nach dem Schreiben (< 15 s), ≥ 50 % → gedrosselt
zeit.eingefroren += 2000;  rest = 55; await m.groqText('x'); w.push(gelesen());    // 12 s nach dem Schreiben, 55 % (≥ 50 %) → gedrosselt
zeit.eingefroren += 4000;  rest = 60; await m.groqText('x'); w.push(gelesen());    // 16 s nach dem Schreiben → geschrieben
console.log(JSON.stringify({ w }));`);
  pruefe('[h88][h89][h90][h193][a189][a190] Schreib-Drossel: 15 s, «knapp» ab < 50 % sofort', (t.out || {}).w, [95, 95, 40, 40, 40, 60]);
}

// ── Z12) Datei: Einträge bis 48 h bleiben, neuerer eigener Stand ersetzt älteren Dateieintrag derselben Organisation ─────────────────────────
{
  const t = lauf(K5, K + `
plan = () => ok(GUT, eimer(90));
await m.groqText('x');
const d = lies(process.env.GROQ_KONTINGENT_DATEI);
console.log(JSON.stringify({ alt30h: d[M120 + '|org:g1'] && d[M120 + '|org:g1'].rest, eigen: d[M20 + '|org:g0'] && d[M20 + '|org:g0'].rest }));`,
    (p) => fs.writeFileSync(p.kont, JSON.stringify({ ['openai/gpt-oss-120b|org:g1']: { rest: 70, lim: 100, t: Date.now() - 30 * 3600e3 }, ['openai/gpt-oss-20b|org:g0']: { rest: 50, lim: 100, t: Date.now() - 600e3 } })));
  pruefe('[h91] 30 h alter Eintrag bleibt (Ampel liest bis 36 h)', (t.out || {}).alt30h, 70);
  pruefe('[h92] neuerer eigener Stand ersetzt den älteren Dateieintrag derselben Organisation', (t.out || {}).eigen, 90);
}

// ── Z13) Kopfzeilen unvollständig oder unlesbar → keine Beobachtung ─────────────────────────────────────────────────────────────────────
{
  const a = lauf(K5, K + `
plan = () => ok(GUT, { 'x-ratelimit-limit-requests': '100' });
await m.groqText('x'); const n1 = calls.length; await m.groqText('x');
console.log(JSON.stringify({ zweite: calls.slice(n1), datei: fs.existsSync(process.env.GROQ_KONTINGENT_DATEI) }));`).out || {};
  pruefe('[h86] nur «limit»-Kopfzeile: keine Beobachtung (nicht «0 von 100»)', a, { zweite: [[M20, 'k1']], datei: false });
  const b = lauf(K5, K + `
plan = () => ok(FLOSKEL, { 'x-ratelimit-limit-requests': '100', 'x-ratelimit-remaining-requests': 'abc' });
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length }));`).out || {};
  pruefe('[h87] unlesbarer Restwert: keine Beobachtung → Neufassung bleibt erlaubt (2 Anfragen)', b.n, 2);
}

// ── Z14) Reserve-Einstellung und Schwellen ──────────────────────────────────────────────────────────────────────────────────────────────
const zweiteRunde = (rest, vor = '') => K + `
${vor}
plan = () => ok(GUT, eimer(${rest}));
await m.groqText('x'); const n1 = calls.length; await m.groqText('x');
console.log(JSON.stringify({ zweite: calls.slice(n1) }));`;
pruefe('[h70] GROQ_BULK_RESERVE_PROZENT=100 wird auf 90 % begrenzt (95 % Eimer → k1 darf)', (lauf({ ...K5, GROQ_BULK_RESERVE_PROZENT: '100' }, zweiteRunde(95)).out || {}).zweite, [[M20, 'k1']]);
pruefe('[h71] GROQ_BULK_RESERVE_PROZENT=abc: Standard 20 % gilt (15 % → k3)', (lauf({ ...K5, GROQ_BULK_RESERVE_PROZENT: 'abc' }, zweiteRunde(15)).out || {}).zweite, [[M20, 'k3']]);
pruefe('[h73] Neufassung bei 60 % Eimer (≥ 50 %) erlaubt', (lauf(K5, K + `plan = () => ok(FLOSKEL, eimer(60)); await m.groqText('x'); console.log(JSON.stringify({ n: calls.length }));`).out || {}).n, 2);
pruefe('[h75] genau 50 % (Uhr eingefroren): Neufassung erlaubt (>=)', (lauf(K5, K + `zeit.eingefroren = jetztReal(); plan = () => ok(FLOSKEL, eimer(50)); await m.groqText('x'); console.log(JSON.stringify({ n: calls.length }));`).out || {}).n, 2);
pruefe('[h76] genau 20 % (Uhr eingefroren): Reserve noch nicht erreicht (<) → k1', (lauf(K5, zweiteRunde(20, 'zeit.eingefroren = jetztReal();')).out || {}).zweite, [[M20, 'k1']]);

// ── Z15) Ersatzanbieter: Gemini zählt wie DeepSeek; das Fenster «hat vor Kurzem geliefert» endet nach 30 min ────────────────────────────────
{
  const t = lauf({ ...K5, GEMINI_API_KEY: 'g' }, K + `
plan = (model, key) => sperr('rpd', model, key);
const t1 = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: t1 && t1._modell, frei: m.kontingentFrei() }));`);
  pruefe('[h112] Gemini hat geliefert → frei trotz Merker', t.out, { modell: 'gemini', frei: true });
  const beide = {}; const jetzt = Date.now();
  for (const mo of [M20, M120, QWEN]) { beide[`${mo}|org:g0`] = { rest: 5, lim: 100, t: jetzt }; beide[`${mo}|org:g1`] = { rest: 5, lim: 100, t: jetzt }; }
  const u = lauf({ ...K5, DEEPSEEK_API_KEY: 'ds' }, K + `
const t1 = await m.textErzeugen('x');                      // alle Paare an der Reserve → null von Groq, DeepSeek liefert
const frei0 = m.kontingentFrei();
zeit.versatz += 29 * 60e3; const frei29 = m.kontingentFrei();
zeit.versatz += 2 * 60e3; const frei31 = m.kontingentFrei();
console.log(JSON.stringify({ modell: t1 && t1._modell, frei0, frei29, frei31 }));`, (p) => fs.writeFileSync(p.kont, JSON.stringify(beide)));
  pruefe('[h111] Ersatzanbieter-Fenster: nach 29 min frei, nach 31 min nicht mehr', u.out, { modell: 'deepseek', frei0: true, frei29: true, frei31: false });
}

// ── Z15b) Ein früher Ersatzanbieter-Erfolg hebt einen SPÄTEREN Merker nicht auf ────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, DEEPSEEK_API_KEY: 'ds' }, K + `
plan = (model, key) => sperr('rpd', model, key);
const t1 = await m.textErzeugen('x');                      // Tageslimit; DeepSeek liefert → frei
const frei1 = m.kontingentFrei();
globalThis.dsAus = true;                                    // DeepSeek ist danach leer (402)
zeit.versatz += 3 * 3600e3;                                 // Marke und Sperren sind längst abgelaufen
const t2 = await m.textErzeugen('x');                      // Tageslimit wieder, kein Ersatz mehr → Merker NACH dem alten Erfolg
const frei2 = m.kontingentFrei();
zeit.versatz += 15 * 60e3;                                  // 15 min später: Tagessperren (≤ 10 min) abgelaufen, Merker (30 min) noch nicht
console.log(JSON.stringify({ m1: t1 && t1._modell, frei1, t2, frei2, frei3: m.kontingentFrei() }));`);
  pruefe('[h196] DeepSeek-Erfolg VOR dem Merker hebt ihn nicht auf (auch nicht, wenn die Sperren schon abgelaufen sind)', t.out, { m1: 'deepseek', frei1: true, t2: null, frei2: false, frei3: false });
}

// ── Z15c) Fallback-Meldung «Groq liefert nichts» nur einmal je Prozess ────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, DEEPSEEK_API_KEY: 'ds' }, K + `
const zeilen = []; const cl = console.log; console.log = (...a) => { zeilen.push(a.join(' ')); };
plan = (model, key) => sperr('rpd', model, key);
await m.textErzeugen('x'); zeit.versatz += 3600e3; await m.textErzeugen('x');
console.log = cl;
console.log(JSON.stringify({ meldungen: zeilen.filter(z => /Groq liefert nichts/.test(z)).length }));`);
  pruefe('[h144] Fallback-Meldung «Groq liefert nichts» höchstens einmal je Prozess', (t.out || {}).meldungen, 1);
}

// ── Z14b) Reserve-Standard genau 20 %; Rückfall bei unlesbarem Wert 20 %; «0» schaltet wirklich ab ───────────────────────────────────────────
pruefe('[a005] Standard-Reserve ist 20 %: 19 % gesperrt (→ k3)', (lauf(K5, zweiteRunde(19)).out || {}).zweite, [[M20, 'k3']]);
pruefe('[a005] Standard-Reserve ist 20 %: 21 % frei (→ k1)', (lauf(K5, zweiteRunde(21)).out || {}).zweite, [[M20, 'k1']]);
pruefe('[a011] unlesbarer Wert: Rückfall 20 % (25 % → k1)', (lauf({ ...K5, GROQ_BULK_RESERVE_PROZENT: 'abc' }, zweiteRunde(25)).out || {}).zweite, [[M20, 'k1']]);
pruefe('[a008] GROQ_BULK_RESERVE_PROZENT=0 schaltet die Reserve auch bei leerem Eimer ab (0 % → k1)', (lauf({ ...K5, GROQ_BULK_RESERVE_PROZENT: '0' }, zweiteRunde(0)).out || {}).zweite, [[M20, 'k1']]);

// ── Z4b) Rest einer Minutensperre in Sekunden (Einheit) und Aufrunden: 12,5 s → 13 s ──────────────────────────────────────────────────────────
{
  const t = lauf(K5, K + `
plan = (model, key, nn) => nn <= 5 ? sperr('rpm', model, key, '15') : ok(GUT, eimer(90));
zeit.eingefroren = jetztReal();
await m.groqText('x', { runde: 2 });          // Minutensperren 15 s
zeit.eingefroren += 2500;                     // Rest 12,5 s
const r = await m.groqText('x');
console.log(JSON.stringify({ r: r && r.title, delays }));`);
  pruefe('[a103] Minutenrest 12,5 s → 13 s warten (Einheit Sekunden, aufgerundet)', t.out, { r: 'Gepolsterte Jacke', delays: [13000] });
}

// ── Z4c) Nur EIN Schlüssel: gedrosselte Anfragen werden trotzdem wiederholt (kein Überspringen, das den Rest rettet) ─────────────────────────
{
  const t = lauf({ GROQ_API_KEY: 'k1' }, K + `
plan = (model, key) => sperr('rpm', model, key, '1');
const r = await m.groqText('x');
console.log(JSON.stringify({ r, n: calls.length, delays }));`);
  pruefe('[a262] ein Schlüssel, alles gedrosselt: drei Runden zu je drei Modellen, zwei Wartezeiten', t.out, { r: null, n: 9, delays: [1000, 1000] });
}

// ── Z4d) Fehlerantwort (JSON-Fehler) auf Schlüssel 1: die übrigen Schlüssel desselben Modells werden trotzdem probiert ─────────────────────────
{
  const t = lauf(K5, K + `
plan = (model, key) => model === M20 && key === 'k1' ? { status: 401, hdr: {}, json: { error: { message: 'Invalid API Key' } } } : ok(GUT, eimer(90));
const r = await m.groqText('x');
console.log(JSON.stringify({ t: r && r.title, calls: kurz(calls) }));`);
  pruefe('[a265] ungültiger Schlüssel 1 lähmt die Kette nicht: gpt-oss-20b probiert danach Schlüssel 2', t.out, { t: 'Gepolsterte Jacke', calls: ['gpt-oss-20b:k1', 'gpt-oss-20b:k2'] });
}

// ── Z15d) Nachbesserung der Ersatzanbieter (mitNachbesserung): nur bei Mangel, nur die messbar bessere, Original-Prompt, Fehler schlucken ─────
{
  const SCHLECHT = `JSON.stringify({ title: 'Erste', html: '<p>Dieser Rucksack sorgt für hochwertigen Komfort.</p>' })`;     // Mangel 3
  const BESSER = `JSON.stringify({ title: 'Zweite', html: '<p>Wärmt an kalten Tagen.</p>' })`;                                   // Mangel 0
  const DIES1 = `JSON.stringify({ title: 'Erste', html: '<p>Dieser Rucksack wiegt 300 g.</p>' })`;                               // Mangel 1 (nur «Dieser»)
  const FL1 = `JSON.stringify({ title: 'Zweite', html: '<p>Rucksack aus Nylon, 300 g, perfekt im Alltag.</p>' })`;               // Mangel 1 (nur «perfekt»)
  const ds = (plan) => lauf({ ...K5, DEEPSEEK_API_KEY: 'ds' }, K + `
globalThis.dsPlan = ${plan};
plan = (model, key) => sperr('rpd', model, key);
const r = await m.textErzeugen('PROMPT-ORIG');
console.log(JSON.stringify({ t: r && r.title, modell: r && r._modell, ds: globalThis.dsN, zweiter: (globalThis.dsPrompts || [])[1] || '' }));`).out || {};
  const a = ds(`(n) => n === 1 ? ${SCHLECHT} : ${BESSER}`);
  pruefe('[a310][a312][a314][a318] DeepSeek: schlechter Text → Neufassung genommen', [a.t, a.modell, a.ds], ['Zweite', 'deepseek', 2]);
  pruefe('[a314] DeepSeek-Neufassung trägt den Original-Prompt und die Aufforderung', [a.zweiter.startsWith('PROMPT-ORIG'), /ACHTUNG/.test(a.zweiter)], [true, true]);
  const b = ds(`(n) => ${BESSER}`);
  pruefe('[a307][a312] DeepSeek: mangelfreier Text → keine zweite Anfrage', [b.t, b.ds], ['Zweite', 1]);
  const c = ds(`(n) => n === 1 ? ${DIES1} : ${SCHLECHT}`);
  pruefe('[a305][a313] DeepSeek: ein einziger Mangel löst die Neufassung aus; schlechtere wird nicht genommen', [c.t, c.ds], ['Erste', 2]);
  const d = ds(`(n) => n === 1 ? ${SCHLECHT} : ${SCHLECHT}.replace('Erste', 'Zweite')`);
  pruefe('[a318] DeepSeek: gleich schlechte Neufassung wird nicht genommen', [d.t, d.ds], ['Erste', 2]);
  const e = ds(`(n) => n === 1 ? ${SCHLECHT} : 'FEHLER'`);
  pruefe('[a315][a316][a317] DeepSeek: Neufassung scheitert → Original bleibt (kein Absturz)', [e.t, e.ds], ['Erste', 2]);
  const f = ds(`(n) => n === 1 ? ${DIES1} : ${FL1}`);
  pruefe('[a306][a308] DeepSeek: «Dieser…» zählt gleich viel wie eine Floskel (1 gegen 1 = Gleichstand → Original)', [f.t, f.ds], ['Erste', 2]);
}

// ── Z10b) Zwischenspeicher des Dateistands hält 20 s (nach 15 s ist die fremde Meldung noch nicht gelesen) ───────────────────────────────────
{
  const t = lauf(K5, K + `
plan = () => ok(GUT, eimer(90));
await m.groqText('x');
fs.writeFileSync(process.env.GROQ_KONTINGENT_DATEI, JSON.stringify({ [M20 + '|org:g0']: eintrag(5, Date.now() + 1000) }));
zeit.versatz += 15000;                                       // 15 s < 20 s: Zwischenspeicher gilt noch
const n1 = calls.length; await m.groqText('x');
console.log(JSON.stringify({ zweite: calls.slice(n1) }));`);
  pruefe('[a153] Dateistand wird höchstens alle 20 s neu gelesen (nach 15 s noch nicht → k1)', (t.out || {}).zweite, [[M20, 'k1']]);
}
// ── Z8b) «Dieser…» zählt in der Groq-Neufassung genau 1 (Gleichstand mit einer Floskel → Original bleibt) ───────────────────────────────────
{
  const DIES1 = `JSON.stringify({ title: 'Erste', html: '<p>Dieser Rucksack wiegt 300 g.</p>' })`;
  const FL1 = `JSON.stringify({ title: 'Zweite', html: '<p>Rucksack aus Nylon, 300 g, perfekt im Alltag.</p>' })`;
  const t = lauf(K5, K + `
plan = (model, key, nn) => ok(nn === 1 ? ${DIES1} : ${FL1}, eimer(90));
const r = await m.groqText('x');
console.log(JSON.stringify({ t: r && r.title, n: calls.length }));`);
  pruefe('[a270] Groq-Neufassung: «Dieser…» (1) gegen eine Floskel (1) = Gleichstand → Original', t.out, { t: 'Erste', n: 2 });
}

// ── Z16) reine Hilfsfunktionen: Anker, Kürzel, Gross-/Kleinschreibung ───────────────────────────────────────────────────────────────────
{
  const h = lauf({}, `console.log(JSON.stringify({
    d1: m.dauerSek('abc5m'), d2: m.dauerSek('5m extra'), d3: m.dauerSek('5m3s;'), d4: m.dauerSek('659ms'),
    t1: m.tageslimit('on requests per day: Limit 100, Used 100'), t2: m.tageslimit('xtpdx'), t3: m.tageslimit('Rate limit … per DAY'),
    o1: m.orgAusText('in Organization \`org_AAA\` service'),
  }))`).out || {};
  pruefe('[h120] dauerSek: Vorspann vor der Zahl → null', h.d1, null);
  pruefe('[h121] dauerSek: Nachsatz hinter der Einheit → null', [h.d2, h.d3], [null, null]);
  pruefe('[h122] dauerSek: 659ms = 0,659 s', h.d4, 0.659);
  pruefe('[h125] tageslimit: «requests per day» ohne Kürzel', h.t1, true);
  pruefe('[h126] tageslimit: Kürzel TPD/RPD nur als ganzes Wort', h.t2, false);
  pruefe('[h127] orgAusText: «Organization» gross geschrieben', h.o1, 'org_AAA');
}

// ── Z17) Schlüssel-Plätze: Leerraum, Dubletten, Alias GROQ_API_KEY_3, Reserve-Schlüssel mit Leerraum ───────────────────────────────────────
{
  const liste = (mo) => `console.log(JSON.stringify(m.schluesselFuer(${JSON.stringify(mo)})))`;
  const { GROQ_API_KEY3: _, ...ohne3 } = K5;
  pruefe('[h01] Schlüssel mit Leerraum/Zeilenumbruch werden getrimmt', lauf({ ...K5, GROQ_API_KEY: ' k1\n' }, liste(M20)).out, ['k1', 'k2', 'k3', 'k4', 'k5']);
  pruefe('[h02] gleicher Schlüsseltext auf zwei Plätzen: nur einmal', lauf({ ...K5, GROQ_API_KEY4: 'k1' }, liste(M20)).out, ['k1', 'k2', 'k3', 'k5']);
  pruefe('[h03] Alias GROQ_API_KEY_3 zählt als Platz 3', lauf({ ...ohne3, GROQ_API_KEY_3: 'k3' }, liste(M20)).out, ['k1', 'k2', 'k3', 'k4', 'k5']);
  pruefe('[h06] Reserve-Schlüssel mit Leerraum: qwen bleibt trotzdem davon fern', lauf({ ...K5, GROQ_API_KEY3: ' k3 ' }, liste(QWEN)).out, ['k1', 'k2', 'k4', 'k5']);
  const e = lauf({ ...K5, GROQ_API_KEY: ' k1 ' }, K + `
plan = (model, key) => sperr('rpd', model, key);
await m.groqText('x');
console.log(JSON.stringify({ calls: kurz(calls) }));`).out || {};
  pruefe('[h05] PLAETZE getrimmt: Schlüssel 1 mit Leerraum gehört trotzdem zur Gruppe g0 (5 Versuche)', e.calls, ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-120b:k1', 'gpt-oss-120b:k3', 'qwen3.8-27b:k1']);
  const f = lauf({ GROQ_API_KEY_3: 'k3' }, K + `
plan = () => ok(GUT, eimer(90));
await m.groqText('x');
console.log(JSON.stringify({ keys: Object.keys(lies(process.env.GROQ_KONTINGENT_DATEI)) }));`).out || {};
  pruefe('[h04] Alias GROQ_API_KEY_3 gehört zur Gruppe g1 (Eintrag je Organisation, nicht je Schlüssel)', f.keys, [M20 + '|org:g1']);
}

// ── Z18) Gegenprobe der Vorgabe: beide Richtungen, Schlüssel ohne Vorgabe-Gruppe ──────────────────────────────────────────────────────────
{
  // gleiche Gruppe, andere Organisation: Schlüssel 1 (org_AAA) und 2 (org_ZZZ) in g0; qwen darf k1 nicht (Reserve = Platz 1) → k2 fragt als Erster
  const a = lauf({ ...K5, GROQ_RESERVE_SCHLUESSEL: '1' }, K + `
ORG = { k1: 'org_AAA', k2: 'org_ZZZ', k3: 'org_BBB', k4: 'org_AAA', k5: 'org_AAA' };
plan = (model, key) => sperr('rpd', model, key);
await m.groqText('x');
console.log(JSON.stringify({ calls: kurz(calls) }));`);
  pruefe('[h10] Widerspruch «gleiche Gruppe, andere Organisation» wird gemeldet', /widersprechen/.test(a.stderr || ''), true);
  // Schlüssel ohne Gruppe (Vorgabe «1,2|3»): Schlüssel 4 nennt dieselbe Organisation wie Schlüssel 1 → KEIN Widerspruch
  const b = lauf({ ...K5, GROQ_ORG_GRUPPEN: '1,2|3' }, K + `
plan = (model, key) => sperr('rpd', model, key);
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length }));`);
  pruefe('[h08] Schlüssel ohne Vorgabe-Gruppe löst keinen Scheinwiderspruch aus', /widersprechen/.test(b.stderr || ''), false);
  // erster gelernter Schlüssel ohne Gruppe, danach ein Schlüssel mit Gruppe und gleicher Organisation → KEIN Widerspruch
  const c = lauf({ ...K5, GROQ_ORG_GRUPPEN: '2|3' }, K + `
plan = (model, key) => sperr('rpd', model, key);
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length }));`);
  pruefe('[h09] gelernter Schlüssel ohne Gruppe zählt in der Gegenprobe nicht', /widersprechen/.test(c.stderr || ''), false);
}

// ── Z19) Sperren verkürzen sich nicht (zwei gleichzeitige Anfragen), 429-Text unlesbar, Teilantworten ────────────────────────────────────
{
  const t = lauf(K5, K + `
plan = (model, key, nn) => model === M20 ? sperr('rpd', model, key, key === 'k1' && nn !== 1 ? '5' : '864') : { status: 500, hdr: {}, json: { error: { message: 'x' } } };
await Promise.all([m.groqText('x', { runde: 2 }), m.groqText('x', { runde: 2 })]);       // beide fragen 20b:k1, bevor eine Antwort da ist
zeit.versatz += 300e3;                                                                      // 5 min später: die lange Sperre (600 s) gilt noch
const n1 = calls.length; await m.groqText('x', { runde: 2 });
console.log(JSON.stringify({ neu20b: calls.slice(n1).filter(([mo]) => mo === M20).length }));`);
  pruefe('[h15] kürzere Sperre überschreibt die längere nicht', (t.out || {}).neu20b, 0);
}
{
  const t = lauf(K5, K + `
plan = (model, key, nn) => nn <= 5 ? { status: 429, hdr: { 'retry-after': '1' }, textFehler: true } : ok(GUT, eimer(90));
const r = await m.groqText('x');
console.log(JSON.stringify({ r: r && r.title, n: calls.length, delays }));`);
  pruefe('[h57] 429 mit unlesbarem Text zählt als Minutengrenze: warten, wiederholen', t.out, { r: 'Gepolsterte Jacke', n: 6, delays: [1000] });
}
{
  const t = lauf(K5, K + `
plan = (model, key) => model === M20 ? ok(JSON.stringify({ title: 'nur Titel' }), eimer(90)) : ok(GUT, eimer(90));
const r = await m.groqText('x');
console.log(JSON.stringify({ t: r && r.title }));`);
  pruefe('[h53] Antwort ohne Text (nur Titel) wird verworfen, das nächste Modell antwortet', (t.out || {}).t, 'Gepolsterte Jacke');
}
{
  const t = lauf(K5, K + `
plan = (model, key, nn) => nn <= 5 ? sperr('rpm', model, key, '1') : ok(GUT, eimer(90));
await m.groqText('x', { temperature: 0.9 });
console.log(JSON.stringify({ temps: bodies.map(b => b.temperature).filter((x, i, a) => a.indexOf(x) === i) }));`);
  pruefe('[h36] temperature bleibt in der Wiederholungsrunde erhalten', (t.out || {}).temps, [0.9]);
}

// ── Z19b) Fehlerpfade: nicht beschreibbare Merker-/Kontingent-Dateien kosten nie einen Text und werfen nie ──────────────────────────────────
{
  const a = lauf({ ...K5, GROQ_KONTINGENT_DATEI: '/nonexistent_dir_zz/kont.json' }, K + `
plan = () => ok(GUT, eimer(90));
const r = await m.groqText('x');
console.log(JSON.stringify({ t: r && r.title, n: calls.length }));`);
  pruefe('[h164] Kontingent-Datei nicht beschreibbar: der Text kommt trotzdem (1 Anfrage)', a.out, { t: 'Gepolsterte Jacke', n: 1 });
  const b = lauf({ ...K5, GROQ_TPD_DATEI: '/nonexistent_dir_zz/tpd.json' }, K + `
plan = (model, key) => sperr('rpd', model, key);
let r = 'x'; try { r = await m.groqText('x'); } catch (e) { r = 'WURF ' + e.code; }
console.log(JSON.stringify({ r }));`);
  pruefe('[h165] Merker-Datei nicht beschreibbar: groqText gibt null zurück, wirft nicht', b.out, { r: null });
}

// ── Z20) Importer-Wächter: Rumpf der Wächter (Abbruch/Exit), nicht nur der Aufruf ───────────────────────────────────────────────────────────
const quelle = (f) => fs.readFileSync(path.join(SRC, f), 'utf8');
{
  const s = quelle('cj_sku_import.mjs');
  const g = [...s.matchAll(/if \((?:!\w+(?:\([^)]*\))? && )?!kontingentFrei\(\)\) \{([^}]*)\}/g)].map(x => x[1]);      // 06.12.2026: Wächter mit vorgeschalteter Sitzungs-Text-Vorgabe (seit 04.12.)
  pruefe('[s5][s6][s8] cj_sku_import: beide Wächter brechen die Schleife ab (break)', [g.length, g.every(b => /\bbreak;/.test(b))], [2, true]);
  pruefe('[s7] cj_sku_import: der zweite Wächter markiert den Suchauftrag als «Texte fehlen» (bleibt offen)', /st\.textFehlt = true/.test(g[1] || ''), true);
}
{
  const s = quelle('cj_trending_import.mjs');
  const g = [...s.matchAll(/if\(!kontingentFrei\(\)\)\{([^}]*)\}/g)].map(x => x[1]);
  pruefe('[t4][t6][t8] cj_trending_import: Wellen-Wächter negiert und beendet mit Exit 0', [g.length >= 1 && /process\.exit\(0\);$/.test(g[0].trim())], [true]);
  pruefe('[t5][t7] cj_trending_import: Produkt-Wächter negiert und bricht ab (break)', [g.length === 2 && /\bbreak;$/.test(g[1].trim())], [true]);
}

fs.rmSync(TMP, { recursive: true, force: true });
console.log(JSON.stringify({ gefehlt }));
if (fehler) { console.log(`ZUSATZ FEHLER: ${fehler} von ${n}`); process.exit(1); }
console.log(`ZUSATZ OK (${n} Prüfungen)`);
