// groq_text_kimi_test.mjs — Selbsttest der KIMI-RESERVE in groq_text.mjs (06.12.2026).
//   node automation/groq_text_kimi_test.mjs                 (Exit 0 = ok, 1 = Fehler)
//   node automation/groq_text_kimi_test.mjs --mutationen    jede Schutzbedingung einzeln ausbauen (Kopie in /tmp, Symlinks auf die Nachbardateien): der Test MUSS rot werden
// Kimi k2.6 ist die BEZAHLTE letzte Reserve der Textkette (Groq → Gemini gratis → DeepSeek → Kimi → Gemini bezahlt). Geprüft wird: ohne Schlüssel alles wie zuvor; Anfrage-Form (Modell, Denkmodus aus,
// Temperatur 0.6, JSON-Format); Kosten je Aufruf und Logzeile; Tagesdeckel (UTC-Tag, gestern zählt nicht); Boden (Guthaben < 8 → keine Anfrage, 1 h zu); Schlüssel/Guthaben/Störung sperren verschieden
// lange; Guthaben höchstens alle 10 min lesen; erfundene Zahlen (eine zweite Anfrage mit Hinweis, sonst verworfen); Reihenfolge der Kette; kontingentFrei(); Attrappen-Schutz (ersetzter fetch ohne
// umgelenkte Datei → Stufe aus); der Schlüssel gelangt nie in die Ausgabe. Jeder Fall läuft in einem eigenen Prozess mit sauberer Umgebung, Dateien in einem Wegwerf-Ordner, fetch/setTimeout sind Attrappen.
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const QUELLE = path.join(HIER, 'groq_text.mjs');

if (process.argv.includes('--mutationen')) {
  const text = fs.readFileSync(QUELLE, 'utf8');
  const MUT = [
    ['Tagesdeckel ausgebaut', 'return kimiHeute(jetzt).usd < KIMI_TAG_MAX;', 'return true;'],
    ['Denkmodus nicht ausgeschaltet', "thinking: { type: 'disabled' }, ", ''],
    ['Temperatur 1.0 statt 0.6', 'temperature: 0.6, max_tokens: 1500, thinking', 'temperature: 1.0, max_tokens: 1500, thinking'],
    ['Boden ausgebaut', "if (Number.isFinite(g) && g < KIMI_BODEN) { kimiSperren('boden', undefined, { guthaben: g, guthabenT: jetzt }); return false; }", ''],
    ['Schlüssel-Fehler sperrt nicht', "if (a.fehler) { kimiSperren(a.fehler); return null; }", "if (a.fehler) { return null; }"],
    ['erfundene Zahlen werden nicht geprüft', 'const falsch = erfundeneZahlen(a.o, quelle);', 'const falsch = [];'],
    ['kein Hinweis in der zweiten Anfrage', 'p = prompt + zahlenHinweis(falsch);', 'p = prompt;'],
    ['kontingentFrei kennt Kimi nicht', "  if (kimiOffen()) return true;            // 06.12.2026", "  if (false) return true;            // 06.12.2026"],
    ['Kimi vor Gemini bezahlt entfernt', "  const k = await kimiText(prompt); if (k) { k._modell = 'kimi'; ersatzSeit = Date.now(); return k; }\n", ''],
    ['Guthaben bei jedem Aufruf neu gelesen', 'jetzt - gt < 600e3 &&', 'false &&'],
    ['Attrappen-Schutz weg', 'const kimiDateiOk = () => schreibenErlaubt(process.env.KIMI_LOG_DATEI);', 'const kimiDateiOk = () => true;'],
    ['Gestern zählt zum Tag', "const tag = new Date(jetzt).toISOString().slice(0, 10);\n  let usd = 0, n = 0;", "const tag = '20';\n  let usd = 0, n = 0;"],
  ];
  let erkannt = 0;
  for (const [name, von, nach] of MUT) {
    const treffer = text.split(von).length - 1;
    if (treffer !== 1) { console.log(`MUTATION UNGÜLTIG «${name}»: Anker kommt ${treffer}× vor`); continue; }
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'kimi_mut_'));
    fs.writeFileSync(path.join(dir, 'groq_text.mjs'), text.replace(von, nach));
    for (const f of ['cj_copy_prompt.mjs', 'nagel_titel.mjs', 'haendlerwort.mjs', 'data', 'lib']) fs.symlinkSync(path.join(HIER, f), path.join(dir, f));
    const r = spawnSync(process.execPath, [fileURLToPath(import.meta.url)], { env: { ...process.env, GROQ_TEXT_MOD: path.join(dir, 'groq_text.mjs') }, encoding: 'utf8' });
    if (r.status === 1) erkannt++; else console.log(`MUTATION NICHT ERKANNT: ${name}`);
    fs.rmSync(dir, { recursive: true, force: true });
  }
  console.log(`Mutationsprobe: ${erkannt}/${MUT.length} erkannt`);
  process.exit(erkannt === MUT.length ? 0 : 1);
}

const MOD = pathToFileURL(process.env.GROQ_TEXT_MOD || QUELLE).href;
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'kimi_test_'));
const K5 = { GROQ_API_KEY: 'k1', GROQ_API_KEY2: 'k2', GROQ_API_KEY3: 'k3', GROQ_API_KEY4: 'k4', GROQ_API_KEY5: 'k5' };
const KIMI = { KIMI_API_KEY: 'KIMI-GEHEIM-321' };
const DS = { DEEPSEEK_API_KEY: 'ds-GEHEIM-456' };
const BEZ = { GEMINI_API_KEY: 'GBEZ-GEHEIM-789' };
let n = 0, fehler = 0, nr = 0;
function pruefe(name, ist, soll) {
  n++;
  if (JSON.stringify(ist) !== JSON.stringify(soll)) { fehler++; console.log(`FEHLER ${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); }
}
const nahe = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol;

function lauf(env, code, pre, opt = {}) {
  const dir = path.join(TMP, 'f' + (++nr)); fs.mkdirSync(dir);
  const p = { dir, tpd: path.join(dir, 'tpd.json'), kont: path.join(dir, 'kont.json'), frei: path.join(dir, 'frei.json'), log: path.join(dir, 'kimi.tsv'), sperre: path.join(dir, 'kimi_sperre.json') };
  if (pre) pre(p);
  const e = { PATH: process.env.PATH || '', HOME: process.env.HOME || '', BILD_FRAGE: '0', KIMI_TMP_DIR: dir, GROQ_ORG_DATEI: path.join(dir, 'karte.json'), GROQ_TMP_DIR: dir, ...(opt.ohneUmleitung ? {} : { GROQ_TPD_DATEI: p.tpd, GROQ_KONTINGENT_DATEI: p.kont, GEMINI_FREI_DATEI: p.frei, KIMI_LOG_DATEI: p.log, KIMI_SPERRE_DATEI: p.sperre }), ...env };
  const r = spawnSync(process.execPath, ['--input-type=module', '-e', `import * as m from ${JSON.stringify(MOD)};\nimport fs from 'node:fs';\n${code}`],
    { env: e, encoding: 'utf8', timeout: Number(process.env.GROQ_TEST_FALL_TIMEOUT_MS || 90000) });
  const alles = (r.stdout || '') + (r.stderr || '');
  const geheim = /GEHEIM/.test(alles);
  if (r.status !== 0) { n++; fehler++; console.log('FEHLER Prozess:', (r.stderr || r.error || '').toString().slice(0, 400)); return { ...p, out: null, geheim }; }
  try { return { ...p, out: JSON.parse(r.stdout.trim().split('\n').pop()), geheim }; } catch { n++; fehler++; console.log('FEHLER Ausgabe:', r.stdout.slice(0, 200)); return { ...p, out: null, geheim }; }
}

// Prompt mit Produktdaten GANZ HINTEN (so baut cj_copy_prompt.mjs ihn) — die Quelle für die Zahlenprüfung
const PROMPT = JSON.stringify('Regeln: 70–120 Wörter.\nPRODUKTDATEN (nur daraus schreibst du):\nKategorie: Fernbedienung\nName (EN): Garage Remote 300-390MHz\nFeatures (EN): Working voltage: DC3V Working current: 12mA\nAntworte jetzt mit dem JSON für dieses Produkt.');

// Attrappe: Groq am Tageslimit (alles), DeepSeek (ds: 'gut' | 'leer'), Gemini bezahlt (generativelanguage), Kimi (kimiPlan(n, body) → { status, json }), Guthaben (balance).
const KOPF = `
const calls = { groq: 0, ds: 0, gem: 0, kimi: [], balance: 0 };
const GUT = JSON.stringify({ title: 'Garagentor-Fernbedienung', html: '<p>Kopiert Signale bei DC 3 V und 12 mA.</p>' });
const ERFUNDEN = JSON.stringify({ title: 'Garagentor-Fernbedienung', html: '<p>Läuft mit einer CR2032-Knopfzelle (DC 3 V).</p>' });
const KIMI_OK = (inhalt = GUT) => ({ status: 200, json: { choices: [{ message: { content: inhalt } }], usage: { prompt_tokens: 2200, completion_tokens: 220, cached_tokens: 2048, prompt_tokens_details: { cached_tokens: 2048 } } } });
let dsOk = false, guthaben = 15.8;
let kimiPlan = () => KIMI_OK();
globalThis.__schlaf = [];
const st = globalThis.setTimeout; globalThis.setTimeout = (f, ms, ...a) => { if (ms > 100) globalThis.__schlaf.push(ms); return st(f, ms > 100 ? 1 : ms, ...a); };
const mockAntwort = (status, json, hdr = {}) => ({ status, headers: { get: (nm) => hdr[nm.toLowerCase()] ?? null }, text: async () => (typeof json === 'string' ? json : JSON.stringify(json)), json: async () => json });
globalThis.fetch = async (url, opt) => {
  url = String(url);
  if (url.includes('api.groq.com')) { calls.groq++; return mockAntwort(429, 'Rate limit reached for model \`x\` in organization \`org_AAA\` on tokens per day (TPD): Limit 200000, Used 200000', { 'retry-after': '864' }); }
  if (url.includes('deepseek')) { calls.ds++; return dsOk ? mockAntwort(200, { choices: [{ message: { content: GUT } }] }) : mockAntwort(402, { error: { message: 'Insufficient Balance' } }); }
  if (url.includes('generativelanguage.googleapis.com')) { calls.gem++; return mockAntwort(200, { candidates: [{ content: { parts: [{ text: GUT }] } }] }); }
  if (url.includes('moonshot.ai/v1/users/me/balance')) { calls.balance++; return mockAntwort(200, { code: 0, data: { available_balance: guthaben } }); }
  if (url.includes('moonshot.ai/v1/chat/completions')) {
    const body = JSON.parse(opt.body); calls.kimi.push({ body, auth: opt.headers.Authorization === 'Bearer KIMI-GEHEIM-321' });
    const a = kimiPlan(calls.kimi.length, body); return mockAntwort(a.status, a.json);
  }
  throw new Error('unerwartete Adresse ' + url);
};
const lies = (f) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return null; } };
const zeilen = (f) => { try { return fs.readFileSync(f, 'utf8').split('\\n').filter(Boolean); } catch { return []; } };
const P = ${PROMPT};
`;

// ── 1) ohne Schlüssel bleibt alles wie zuvor: Kimi nie gefragt, keine Datei, nicht frei ───────────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, ...DS }, KOPF + `
const r = await m.textErzeugen(P);
console.log(JSON.stringify({ r, kimi: calls.kimi.length, balance: calls.balance, offen: m.kimiOffen(), frei: m.kontingentFrei(), log: fs.existsSync(process.env.KIMI_LOG_DATEI) }));`);
  pruefe('1 ohne Schlüssel: kein Text, kein Kimi-Aufruf', [t.out?.r, t.out?.kimi, t.out?.balance, t.out?.offen, t.out?.frei, t.out?.log], [null, 0, 0, false, false, false]);
}
// ── 2) mit Schlüssel: Groq leer, DeepSeek leer → Kimi liefert; Anfrage-Form, Kosten, Logzeile, Schlüssel nie in der Ausgabe ───────────────────────────────────────
{
  const t = lauf({ ...K5, ...DS, ...KIMI }, KOPF + `
const r = await m.textErzeugen(P);
const k = calls.kimi[0];
console.log(JSON.stringify({ modell: r && r._modell, titel: r && r.title, n: calls.kimi.length, balance: calls.balance, model: k.body.model, denken: k.body.thinking, temp: k.body.temperature, json: k.body.response_format, auth: k.auth, log: zeilen(process.env.KIMI_LOG_DATEI) }));`);
  pruefe('2 Kimi liefert, _modell=kimi', [t.out?.modell, t.out?.titel, t.out?.n], ['kimi', 'Garagentor-Fernbedienung', 1]);
  pruefe('2 Anfrage-Form (k2.6, Denkmodus aus, 0.6, JSON, Bearer)', [t.out?.model, t.out?.denken, t.out?.temp, t.out?.json, t.out?.auth], ['kimi-k2.6', { type: 'disabled' }, 0.6, { type: 'json_object' }, true]);
  const z = (t.out?.log || [])[0]?.split('\t') || [];
  pruefe('2 Logzeile: UTC-Tag, USD, Tokens', [/^\d{4}-\d{2}-\d{2}T/.test(z[0] || ''), nahe(Number(z[1]), (152 * 0.95 + 2048 * 0.16 + 220 * 4) / 1e6, 1e-6), z[2], z[3], z[4], z[6]], [true, true, '2200', '2048', '220', 'ok']);
  pruefe('2 Guthaben einmal gelesen', t.out?.balance, 1);
  pruefe('2 Schlüssel nie in der Ausgabe', t.geheim, false);
}
// ── 3) Kosten ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...KIMI }, `console.log(JSON.stringify({ a: m.kimiKosten({ prompt_tokens: 2200, completion_tokens: 220, cached_tokens: 2048 }), b: m.kimiKosten({ prompt_tokens: 2000, completion_tokens: 0, prompt_tokens_details: { cached_tokens: 0 } }), c: m.kimiKosten({}), d: m.kimiKosten({ prompt_tokens: 100, cached_tokens: 500, completion_tokens: 0 }) }));`);
  pruefe('3 Kosten gecacht/ungecacht/leer/Cache > Eingabe', [nahe(t.out?.a, 0.00135208, 1e-9), nahe(t.out?.b, 0.0019, 1e-9), t.out?.c, nahe(t.out?.d, 100 * 0.16 / 1e6, 1e-12)], [true, true, 0, true]);
}
// ── 4) Tagesdeckel: heutige Zeilen ≥ Deckel → keine Anfrage, nicht frei; gestern zählt nicht; Deckel per Umgebung ─────────────────────────────────────────────────────
{
  const heute = new Date().toISOString(), gestern = new Date(Date.now() - 86400e3).toISOString();
  const voll = (p) => fs.writeFileSync(p.log, `${heute}\t0.600000\t2200\t2048\t220\tkimi-k2.6\tok\n${heute}\t0.400000\t2200\t2048\t220\tkimi-k2.6\tok\n`);
  const t1 = lauf({ ...K5, ...DS, ...KIMI }, KOPF + `
const r = await m.textErzeugen(P);
console.log(JSON.stringify({ r, kimi: calls.kimi.length, offen: m.kimiOffen(), frei: m.kontingentFrei(), heute: m.kimiHeute() }));`, voll);
  pruefe('4 Deckel erreicht (1.00): keine Anfrage', [t1.out?.r, t1.out?.kimi, t1.out?.offen, t1.out?.frei, nahe(t1.out?.heute?.usd, 1.0, 1e-9), t1.out?.heute?.n], [null, 0, false, false, true, 2]);
  const t2 = lauf({ ...K5, ...DS, ...KIMI }, KOPF + `
const r = await m.textErzeugen(P);
console.log(JSON.stringify({ modell: r && r._modell, offen: m.kimiOffen(), heute: m.kimiHeute().usd }));`, (p) => fs.writeFileSync(p.log, `${gestern}\t5.000000\t2200\t2048\t220\tkimi-k2.6\tok\n`));
  pruefe('4 gestern zählt nicht zum Tag', [t2.out?.modell, t2.out?.heute < 0.1], ['kimi', true]);
  const t3 = lauf({ ...K5, ...DS, ...KIMI, KIMI_TAG_MAX_USD: '0.0005' }, KOPF + `
const a = await m.textErzeugen(P); const b = await m.textErzeugen(P);
console.log(JSON.stringify({ a: a && a._modell, b: b && b._modell, kimi: calls.kimi.length }));`);
  pruefe('4 Deckel per KIMI_TAG_MAX_USD: der erste Aufruf darf, danach zu', [t3.out?.a, t3.out?.b, t3.out?.kimi], ['kimi', null, 1]);
}
// ── 5) Boden: Guthaben < 8 → keine Anfrage, Sperre «boden»; ≥ 8 → frei ───────────────────────────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, ...DS, ...KIMI }, KOPF + `
guthaben = 5.0;
const r = await m.textErzeugen(P);
console.log(JSON.stringify({ r, kimi: calls.kimi.length, balance: calls.balance, offen: m.kimiOffen(), sperre: lies(process.env.KIMI_SPERRE_DATEI) }));`);
  pruefe('5 Boden unterschritten: keine Chat-Anfrage, danach zu', [t.out?.r, t.out?.kimi, t.out?.balance, t.out?.offen, t.out?.sperre?.grund], [null, 0, 1, false, 'boden']);
  const t2 = lauf({ ...K5, ...DS, ...KIMI, KIMI_MIN_GUTHABEN_USD: '3' }, KOPF + `
guthaben = 5.0;
const r = await m.textErzeugen(P);
console.log(JSON.stringify({ modell: r && r._modell }));`);
  pruefe('5 Boden per KIMI_MIN_GUTHABEN_USD', t2.out?.modell, 'kimi');
}
// ── 6) Fehler sperren unterschiedlich lang; ein gesperrter Prozess fragt nicht mehr ──────────────────────────────────────────────────────────────────────────────────────
for (const [name, plan, grund, minSek, maxSek] of [
  ['401 Schlüssel', `() => ({ status: 401, json: { error: { message: 'Invalid Authentication' } } })`, 'schluessel', 7100, 7300],
  ['429 Guthaben', `() => ({ status: 429, json: { error: { type: 'exceeded_current_quota_error', message: 'Your account is suspended due to insufficient balance' } } })`, 'guthaben', 3500, 3700],
  ['429 Takt', `() => ({ status: 429, json: { error: { type: 'rate_limit_reached_error', message: 'Too many requests' } } })`, 'stoerung', 500, 700],
  ['500 Störung', `() => ({ status: 500, json: { error: { message: 'internal' } } })`, 'stoerung', 500, 700],
]) {
  const t = lauf({ ...K5, ...DS, ...KIMI }, KOPF + `
kimiPlan = ${plan};
const r = await m.textErzeugen(P); const r2 = await m.textErzeugen(P);
const s = lies(process.env.KIMI_SPERRE_DATEI);
console.log(JSON.stringify({ r, r2, kimi: calls.kimi.length, grund: s && s.grund, sek: s && Math.round((s.bis - Date.now()) / 1000), offen: m.kimiOffen(), frei: m.kontingentFrei() }));`);
  pruefe(`6 ${name}: ein Aufruf, dann gesperrt`, [t.out?.r, t.out?.r2, t.out?.kimi, t.out?.grund, t.out?.offen, t.out?.frei], [null, null, 1, grund, false, false]);
  pruefe(`6 ${name}: Sperrdauer`, t.out?.sek >= minSek && t.out?.sek <= maxSek, true);
}
// ── 7) Guthaben höchstens alle 10 min gelesen ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, ...DS, ...KIMI }, KOPF + `
await m.textErzeugen(P); await m.textErzeugen(P); await m.textErzeugen(P);
console.log(JSON.stringify({ kimi: calls.kimi.length, balance: calls.balance }));`);
  pruefe('7 drei Texte, ein Guthaben-Abruf', [t.out?.kimi, t.out?.balance], [3, 1]);
}
// ── 8) erfundene Zahlen: zweite Anfrage mit Hinweis; sonst verworfen; Zusatzzahlen aus der Quelle sind erlaubt ─────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, ...DS, ...KIMI }, KOPF + `
kimiPlan = (nr) => KIMI_OK(nr === 1 ? ERFUNDEN : GUT);
const r = await m.textErzeugen(P);
const log = zeilen(process.env.KIMI_LOG_DATEI);
console.log(JSON.stringify({ modell: r && r._modell, html: r && r.html, n: calls.kimi.length, hinweis: /2032/.test(calls.kimi[1].body.messages[0].content) && /ACHTUNG/.test(calls.kimi[1].body.messages[0].content), erste: /ACHTUNG/.test(calls.kimi[0].body.messages[0].content), log: log.map(z => z.split('\\t').pop()) }));`);
  pruefe('8 erste Fassung erfindet 2032 → zweite mit Hinweis wird genommen', [t.out?.modell, /CR2032/.test(t.out?.html || ''), t.out?.n, t.out?.hinweis, t.out?.erste], ['kimi', false, 2, true, false]);
  pruefe('8 Log: bezahlter Aufruf, Vermerk der erfundenen Zahl samt Produktname und Textstelle, bezahlte Wiederholung', [t.out?.log?.length, t.out?.log?.[0], /^erfundene-zahlen:2032 \| Garage Remote 300-390MHz \| ….*CR2032-Knopfzelle.*…$/.test(t.out?.log?.[1] || ''), t.out?.log?.[2]], [3, 'ok', true, 'ok']);
  const t2 = lauf({ ...K5, ...DS, ...KIMI }, KOPF + `
kimiPlan = () => KIMI_OK(ERFUNDEN);
const r = await m.textErzeugen(P);
console.log(JSON.stringify({ r, n: calls.kimi.length, sperre: lies(process.env.KIMI_SPERRE_DATEI)?.grund || null, log: zeilen(process.env.KIMI_LOG_DATEI).map(z => z.split('\\t').pop()) }));`);
  pruefe('8 beide Fassungen erfinden → verworfen, keine dritte Anfrage, keine Sperre', [t2.out?.r, t2.out?.n, t2.out?.sperre], [null, 2, null]);
  pruefe('8 Log: zweite Fassung erfindet wieder → «verworfen-zahlen»', [t2.out?.log?.length, t2.out?.log?.[0], /^erfundene-zahlen:2032 \|/.test(t2.out?.log?.[1] || ''), t2.out?.log?.[2], /^verworfen-zahlen:2032 \| Garage Remote 300-390MHz \| ….*CR2032.*…$/.test(t2.out?.log?.[3] || '')], [4, 'ok', true, 'ok', true]);
  const t3 = lauf({ ...K5, ...DS, ...KIMI }, KOPF + `
kimiPlan = () => KIMI_OK(JSON.stringify({ title: 'Fernbedienung', html: '<p>12 mA bei 3 V.</p>' }));
const r = await m.textErzeugen(P);
console.log(JSON.stringify({ modell: r && r._modell, n: calls.kimi.length }));`);
  pruefe('8 Zahlen aus der Quelle (12, 3) sind erlaubt', [t3.out?.modell, t3.out?.n], ['kimi', 1]);
}
// ── 9) kein JSON: zweite Anfrage, dann verworfen, keine Sperre ───────────────────────────────────────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, ...DS, ...KIMI }, KOPF + `
kimiPlan = () => KIMI_OK('Hier ist dein Text ohne JSON');
const r = await m.textErzeugen(P);
console.log(JSON.stringify({ r, n: calls.kimi.length, sperre: lies(process.env.KIMI_SPERRE_DATEI)?.grund || null }));`);
  pruefe('9 kein JSON: zwei Anfragen, null, keine Sperre', [t.out?.r, t.out?.n, t.out?.sperre], [null, 2, null]);
}
// ── 10) Reihenfolge der Kette: DeepSeek vor Kimi; Kimi vor Gemini bezahlt ────────────────────────────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, ...DS, ...KIMI, ...BEZ }, KOPF + `
dsOk = true;
const r = await m.textErzeugen(P);
console.log(JSON.stringify({ modell: r && r._modell, kimi: calls.kimi.length, gem: calls.gem }));`);
  pruefe('10 DeepSeek liefert → Kimi nicht gefragt', [t.out?.modell, t.out?.kimi, t.out?.gem], ['deepseek', 0, 0]);
  const t2 = lauf({ ...K5, ...DS, ...KIMI, ...BEZ }, KOPF + `
const r = await m.textErzeugen(P);
console.log(JSON.stringify({ modell: r && r._modell, kimi: calls.kimi.length, gem: calls.gem }));`);
  pruefe('10 DeepSeek leer → Kimi vor Gemini bezahlt', [t2.out?.modell, t2.out?.kimi, t2.out?.gem], ['kimi', 1, 0]);
  const t3 = lauf({ ...K5, ...DS, ...KIMI, ...BEZ }, KOPF + `
kimiPlan = () => ({ status: 401, json: { error: { message: 'x' } } });
const r = await m.textErzeugen(P);
console.log(JSON.stringify({ modell: r && r._modell, kimi: calls.kimi.length, gem: calls.gem }));`);
  pruefe('10 Kimi gesperrt → Gemini bezahlt fängt auf', [t3.out?.modell, t3.out?.kimi, t3.out?.gem], ['gemini', 1, 1]);
}
// ── 11) kontingentFrei(): Kimi offen → frei, obwohl Groq leer ───────────────────────────────────────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, ...DS, ...KIMI }, KOPF + `
const g = await m.groqText(P);      // alle Groq-Paare am Tageslimit → Merker; Kimi wird hier NICHT gefragt (kein textErzeugen, kein ersatzSeit)
console.log(JSON.stringify({ g, kimi: calls.kimi.length, frei: m.kontingentFrei(), offen: m.kimiOffen() }));`);
  pruefe('11 Groq leer, Kimi offen → kontingentFrei', [t.out?.g, t.out?.kimi, t.out?.frei, t.out?.offen], [null, 0, true, true]);
  const t2 = lauf({ ...K5, ...DS }, KOPF + `
const g = await m.groqText(P);
console.log(JSON.stringify({ g, frei: m.kontingentFrei() }));`);
  pruefe('11 Groq leer, ohne Kimi → nicht frei', [t2.out?.g, t2.out?.frei], [null, false]);
}
// ── 12) Attrappen-Schutz: fetch ersetzt UND Datei nicht umgelenkt → Stufe aus, keine Datei in /tmp angefasst ─────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, ...DS, ...KIMI }, KOPF + `
const r = await m.textErzeugen(P);
console.log(JSON.stringify({ r, kimi: calls.kimi.length, offen: m.kimiOffen(), frei: m.kontingentFrei() }));`, null, { ohneUmleitung: true });
  pruefe('12 ohne umgelenkte Datei bleibt die Stufe aus', [t.out?.r, t.out?.kimi, t.out?.offen, t.out?.frei], [null, 0, false, false]);
  pruefe('12 und nichts wird geschrieben (weder Log noch Sperre)', [fs.existsSync(path.join(t.dir, 'kimi_text_log.tsv')), fs.existsSync(path.join(t.dir, 'kimi_text_sperre.json'))], [false, false]);
}

console.log(fehler ? `❌ ${fehler} von ${n} Prüfungen fehlgeschlagen` : `✅ groq_text_kimi: ${n}/${n} Prüfungen ok`);
fs.rmSync(TMP, { recursive: true, force: true });
process.exit(fehler ? 1 : 0);
