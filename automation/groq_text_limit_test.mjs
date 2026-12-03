// groq_text_limit_test.mjs — Selbsttest der GROQ-VORSORGE in groq_text.mjs (03.12.2026).
//   node automation/groq_text_limit_test.mjs          (Exit 0 = ok, 1 = Fehler)
// Anlass: Groq stellt den Gratis-Tarif ab 14.12.2026 auf 100 Anfragen/Tag und 10/Minute je Modell und Organisation um (heute 1'000/Tag,
// 200'000 Tokens/Tag). Die Textkette erkannte nur «tokens per day» als Tageslimit — «requests per day (RPD)» galt als Minutengrenze (20 s warten,
// zwei Runden wiederholen, KEINE Marke), die Importer gaben weiter CJ-Punkte für Produkte aus, die danach verworfen wurden. Dazu: Schlüssel
// derselben Organisation wurden nach dem ersten 429 trotzdem alle durchprobiert, niemand sah den Füllstand des Tageseimers, und die
// Nachbesserung (zweite Anfrage je Produkt) lief auch bei fast leerem Eimer.
// Das Modul liest Schlüssel und Dateipfade beim Laden aus der Umgebung → jeder Fall läuft in einem eigenen Prozess mit sauberer Umgebung,
// Merker- und Kontingent-Datei zeigen auf einen Wegwerf-Ordner (die echten /tmp-Dateien bleiben unberührt). `fetch` ist eine Attrappe.
// GROQ_TEXT_MOD=<Pfad> prüft eine andere Fassung des Moduls, GROQ_TEST_SRC=<Ordner> eine andere Fassung der Importer (Mutationsprobe).
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const MOD = pathToFileURL(process.env.GROQ_TEXT_MOD || path.join(HIER, 'groq_text.mjs')).href;
const SRC = process.env.GROQ_TEST_SRC || HIER;
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'groq_limit_test_'));
const K5 = { GROQ_API_KEY: 'k1', GROQ_API_KEY2: 'k2', GROQ_API_KEY3: 'k3', GROQ_API_KEY4: 'k4', GROQ_API_KEY5: 'k5' };
const M20 = 'openai/gpt-oss-20b', M120 = 'openai/gpt-oss-120b', QWEN = 'qwen/qwen3.8-27b';
const sidVon = (k) => crypto.createHash('sha1').update(k).digest('hex').slice(0, 6);
let n = 0, fehler = 0, nr = 0;

function pruefe(name, ist, soll) {
  n++;
  if (JSON.stringify(ist) !== JSON.stringify(soll)) { fehler++; console.log(`FEHLER ${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); }
}

// Ein Fall = ein Prozess. pre(p) bereitet Dateien vor; Rückgabe: { out (letzte stdout-Zeile als JSON), tpd, kont }.
function lauf(env, code, pre) {
  const dir = path.join(TMP, 'f' + (++nr)); fs.mkdirSync(dir);
  const p = { dir, tpd: path.join(dir, 'tpd.json'), kont: path.join(dir, 'kont.json') };
  if (pre) pre(p);
  const e = { PATH: process.env.PATH || '', HOME: process.env.HOME || '', GROQ_TPD_DATEI: p.tpd, GROQ_KONTINGENT_DATEI: p.kont, ...env };
  const r = spawnSync(process.execPath, ['--input-type=module', '-e', `import * as m from ${JSON.stringify(MOD)};\nimport fs from 'node:fs';\n${code}`],
    { env: e, encoding: 'utf8', timeout: 90000 });
  if (r.status !== 0) { n++; fehler++; console.log('FEHLER Prozess:', (r.stderr || r.error || '').toString().slice(0, 400)); return { ...p, out: null }; }
  try { return { ...p, out: JSON.parse(r.stdout.trim().split('\n').pop()) }; } catch { n++; fehler++; console.log('FEHLER Ausgabe:', r.stdout.slice(0, 200)); return { ...p, out: null }; }
}

// Attrappe für fetch: plan(model, key) liefert { status, hdr, text, json }; calls sammelt (Modell, Schlüssel).
const KOPF = `
const calls = [];
const ORG = { k1: 'org_AAA', k2: 'org_AAA', k3: 'org_BBB', k4: 'org_AAA', k5: 'org_AAA' };
const GUT = JSON.stringify({ title: 'Gepolsterte Jacke', html: '<p>Wärmt an kalten Tagen und lässt sich leicht verstauen.</p>' });
const FLOSKEL = JSON.stringify({ title: 'Rucksack', html: '<p>Dieser Rucksack sorgt für hochwertigen Komfort im Alltag.</p>' });
const ART = { rpd: 'requests per day (RPD)', tpd: 'tokens per day (TPD)', rpm: 'requests per minute (RPM)', tpm: 'tokens per minute (TPM)' };
const sperrText = (art, model, key) => 'Rate limit reached for model \`' + model + '\` in organization \`' + (ORG[key] || 'org_ZZZ') + '\` service tier \`on_demand\` on ' + ART[art] + ': Limit 100, Used 100, Requested 1. Please try again in 14m24s. Need more tokens? Upgrade to Dev Tier today.';
const sperr = (art, model, key, retry = '864') => ({ status: 429, hdr: { 'retry-after': retry }, text: sperrText(art, model, key) });
const ok = (inhalt, hdr) => ({ status: 200, hdr: hdr || {}, json: { choices: [{ message: { content: inhalt } }] } });
const eimer = (rest, lim = 100) => ({ 'x-ratelimit-limit-requests': String(lim), 'x-ratelimit-remaining-requests': String(rest) });
let plan = () => ({ status: 429, hdr: {}, text: '' });
globalThis.fetch = async (url, opt) => {
  const model = JSON.parse(opt.body).model, key = String(opt.headers.Authorization).replace('Bearer ', '');
  calls.push([model, key]);
  const p = plan(model, key), hdr = p.hdr || {};
  return { status: p.status, headers: { get: (nm) => hdr[nm.toLowerCase()] ?? null }, text: async () => p.text ?? '', json: async () => p.json ?? {} };
};
`;

// ── 1) reine Hilfsfunktionen ─────────────────────────────────────────────────────────────────────────────────────────────────
const h = lauf({}, `console.log(JSON.stringify({
  a: m.tageslimit('Rate limit reached ... on tokens per day (TPD): Limit 200000, Used 199900'),
  b: m.tageslimit('Rate limit reached ... on requests per day (RPD): Limit 100, Used 100'),
  c: m.tageslimit('Rate limit reached ... on tokens per minute (TPM): Limit 8000, Used 7900'),
  d: m.tageslimit('Rate limit reached ... on requests per minute (RPM): Limit 10, Used 10'),
  e: m.tageslimit(''), f: m.tageslimit(undefined), g: m.tageslimit('ON REQUESTS PER DAY'), h2: m.tageslimit('nur TPD'),
  o1: m.orgAusText('in organization \`org_01kAbC9\` service tier'), o2: m.orgAusText('in organization org_BBB service'),
  o3: m.orgAusText('keine Angabe'), o4: m.orgAusText(''), o5: m.orgAusText(null),
  a1: m.anteilJetzt({ rest: 15, lim: 100, t: 1000 }, 1000),
  a2: Math.round(m.anteilJetzt({ rest: 15, lim: 100, t: 1000 }, 1000 + 864000) * 1e4) / 1e4,
  a3: m.anteilJetzt({ rest: 99, lim: 100, t: 0 }, 86400e3), a4: m.anteilJetzt(null), a5: m.anteilJetzt({ rest: 3, lim: 0, t: 0 }, 5),
  a6: m.anteilJetzt({ rest: 15, lim: 100, t: 5000 }, 1000),
}))`).out || {};
pruefe('tageslimit: tokens per day', h.a, true);
pruefe('tageslimit: requests per day (RPD)', h.b, true);
pruefe('tageslimit: tokens per minute ist KEIN Tageslimit', h.c, false);
pruefe('tageslimit: requests per minute ist KEIN Tageslimit', h.d, false);
pruefe('tageslimit: leer/undefined', [h.e, h.f], [false, false]);
pruefe('tageslimit: Grossschreibung', h.g, true);
pruefe('tageslimit: Kürzel TPD allein', h.h2, true);
pruefe('orgAusText: mit Backticks', h.o1, 'org_01kAbC9');
pruefe('orgAusText: ohne Backticks', h.o2, 'org_BBB');
pruefe('orgAusText: keine Angabe/leer/null', [h.o3, h.o4, h.o5], [null, null, null]);
pruefe('anteilJetzt: Stand zur Beobachtung', h.a1, 0.15);
pruefe('anteilJetzt: nach 864 s +1 Anfrage (lim 100)', h.a2, 0.16);
pruefe('anteilJetzt: nie über 1', h.a3, 1);
pruefe('anteilJetzt: unbekannt/Limit 0 = voll', [h.a4, h.a5], [1, 1]);
pruefe('anteilJetzt: Zukunftszeit rechnet nicht rückwärts', h.a6, 0.15);

// ── 2) Merker (kontingentFrei) ───────────────────────────────────────────────────────────────────────────────────────────────
const frei = `console.log(JSON.stringify(m.kontingentFrei()))`;
pruefe('kein Merker → frei', lauf({}, frei).out, true);
pruefe('Merker in der Zukunft → nicht frei', lauf({}, frei, (p) => fs.writeFileSync(p.tpd, JSON.stringify({ bis: Date.now() + 600e3, gesetzt: Date.now() }))).out, false);
pruefe('Merker abgelaufen → frei', lauf({}, frei, (p) => fs.writeFileSync(p.tpd, JSON.stringify({ bis: Date.now() - 1000, gesetzt: Date.now() - 2000 }))).out, true);

// ── 3) Tageslimit auf allem (RPD und TPD): kein Warten, Merker, Organisationen werden gelernt, die zweite Runde fragt gar nicht mehr ──
for (const art of ['rpd', 'tpd']) {
  const t = lauf(K5, KOPF + `
plan = (model, key) => sperr('${art}', model, key);
const t0 = Date.now();
const r1 = await m.groqText('x'); const n1 = calls.length; const dauer = Date.now() - t0;
fs.rmSync(process.env.GROQ_TPD_DATEI, { force: true });      // Merker weg → die zweite Runde muss ihn OHNE einen einzigen Versuch neu setzen
const r2 = await m.groqText('x');
console.log(JSON.stringify({ r1, r2, n1, n2: calls.length - n1, dauer, frei: m.kontingentFrei(), calls1: calls.slice(0, n1) }));`);
  const o = t.out || {};
  pruefe(`${art}: beide Runden null`, [o.r1, o.r2], [null, null]);
  pruefe(`${art}: keine Wartezeit (kein 20-s-Schlaf)`, o.dauer < 5000, true);
  pruefe(`${art}: erste Runde 8 Versuche (Organisationen werden gelernt: 5 + 2 + 1)`, o.n1, 8);
  pruefe(`${art}: erste Runde — 120b fragt nur k1 und k3, qwen nur k1`, (o.calls1 || []).slice(5).map(([mo, k]) => mo.split('/')[1] + ':' + k), ['gpt-oss-120b:k1', 'gpt-oss-120b:k3', 'qwen3.8-27b:k1']);
  pruefe(`${art}: zweite Runde ohne einen einzigen Versuch`, o.n2, 0);
  pruefe(`${art}: nicht mehr frei`, o.frei, false);
  const mk = fs.existsSync(t.tpd) ? JSON.parse(fs.readFileSync(t.tpd, 'utf8')) : null;
  pruefe(`${art}: Merker nach der zweiten Runde neu gesetzt (nur Übersprungene)`, !!mk && mk.bis - mk.gesetzt >= 1800e3, true);
}

// ── 3b) Die Sperre läuft ab: retry-after wird auf 60..600 s begrenzt (Uhr im Prozess vorgestellt, kein echtes Warten) ─────────────
for (const [retry, bleibt, lauf2, erwartet] of [['864', 599, 601, 5], ['5', 59, 61, 5]]) {
  const t = lauf(K5, KOPF + `
plan = (model, key) => sperr('rpd', model, key, '${retry}');
const jetzt = Date.now.bind(Date); let versatz = 0; Date.now = () => jetzt() + versatz;
await m.groqText('x'); const n1 = calls.length;       // lernt die Organisationen, setzt die Sperren
versatz = ${bleibt} * 1000; await m.groqText('x'); const nBleibt = calls.length - n1;
versatz = ${lauf2} * 1000; await m.groqText('x'); const nAbgelaufen = calls.length - n1 - nBleibt;
console.log(JSON.stringify({ n1, nBleibt, nAbgelaufen }));`);
  const o = t.out || {};
  pruefe(`Sperre (retry-after ${retry} s): nach ${bleibt} s noch gesperrt, kein Versuch`, o.nBleibt, 0);
  pruefe(`Sperre (retry-after ${retry} s): nach ${lauf2} s abgelaufen → ${erwartet} Versuche (je Modell und Organisation einer)`, o.nAbgelaufen, erwartet);
}

// ── 3c) Merker trägt «erstmals»: Dauer der Not ohne längere Lücke (2 h) — die Ampel meldet erst dauerhafte Not ───────────────────────
{
  const t = lauf(K5, KOPF + `
plan = (model, key) => sperr('rpd', model, key);
const jetzt = Date.now.bind(Date); let versatz = 0; Date.now = () => jetzt() + versatz;
const lies = () => JSON.parse(fs.readFileSync(process.env.GROQ_TPD_DATEI, 'utf8'));
await m.groqText('x'); const a = lies();
versatz = 3600e3; await m.groqText('x'); const b = lies();          // eine Stunde später, Sperren abgelaufen, wieder am Limit
versatz = 3600e3 * 5; await m.groqText('x'); const c = lies();      // fünf Stunden später: Lücke > 2 h seit Ablauf der Marke → neu gezählt
console.log(JSON.stringify({ a, b, c, t0: jetzt() }));`);
  const o = t.out || {};
  const a = o.a || {}, b = o.b || {}, c = o.c || {};
  pruefe('erstmals: erste Marke = jetzt', a.erstmals === a.gesetzt, true);
  pruefe('erstmals: eine Stunde später unverändert (kein Bruch, Not hält an)', b.erstmals === a.erstmals && b.gesetzt - a.gesetzt >= 3590e3, true);
  pruefe('erstmals: nach Lücke > 2 h neu gezählt', c.erstmals === c.gesetzt && c.erstmals > b.erstmals, true);
}

// ── 4) Minutengrenze (RPM/TPM) ist KEIN Tageslimit: wiederholen, kein Merker, keine Sperre der Nachbarschlüssel ───────────────────
for (const art of ['rpm', 'tpm']) {
  const t = lauf(K5, KOPF + `
plan = (model, key) => sperr('${art}', model, key, '1');
const r = await m.groqText('x');
console.log(JSON.stringify({ r, n: calls.length, frei: m.kontingentFrei() }));`);
  const o = t.out || {};
  pruefe(`${art}: null nach drei Runden à 14 Versuche`, [o.r, o.n], [null, 42]);
  pruefe(`${art}: weiter frei, kein Merker`, [o.frei, fs.existsSync(t.tpd)], [true, false]);
}

// ── 5) Gemischt: 20b am Tageslimit, 120b liefert → Text kommt, kein Merker; die zweite Runde meidet 20b ───────────────────────────
{
  const t = lauf(K5, KOPF + `
plan = (model, key) => model === '${M20}' ? sperr('rpd', model, key) : ok(GUT, eimer(90));
const r1 = await m.groqText('x'); const n1 = calls.length;
const r2 = await m.groqText('x');
console.log(JSON.stringify({ t1: r1 && r1.title, t2: r2 && r2.title, n1, n2: calls.length - n1, zweite: calls.slice(n1), frei: m.kontingentFrei() }));`);
  const o = t.out || {};
  pruefe('gemischt: Text kommt (beide Runden)', [o.t1, o.t2], ['Gepolsterte Jacke', 'Gepolsterte Jacke']);
  pruefe('gemischt: erste Runde 5 × 20b + 1 × 120b', o.n1, 6);
  pruefe('gemischt: zweite Runde fragt 20b nicht mehr, nur 120b k1', o.zweite, [[M120, 'k1']]);
  pruefe('gemischt: kein Merker', [o.frei, fs.existsSync(t.tpd)], [true, false]);
}

// ── 6) Beobachter: Füllstand in die Datei, nie der Schlüssel ──────────────────────────────────────────────────────────────────────
{
  const t = lauf({ GROQ_API_KEY: 'gsk_GEHEIM12345' }, KOPF + `
plan = () => ok(GUT, eimer(994, 1000));
const r = await m.groqText('x');
console.log(JSON.stringify({ r: !!r, d: JSON.parse(fs.readFileSync(process.env.GROQ_KONTINGENT_DATEI, 'utf8')), roh: fs.readFileSync(process.env.GROQ_KONTINGENT_DATEI, 'utf8') }));`);
  const o = t.out || {};
  const e = o.d && o.d[`${M20}|${sidVon('gsk_GEHEIM12345')}`];
  pruefe('Beobachter: Eintrag je Modell und Schlüssel-Kennung', [e && e.rest, e && e.lim], [994, 1000]);
  pruefe('Beobachter: genau ein Eintrag', Object.keys(o.d || {}).length, 1);
  pruefe('Beobachter: Schlüsseltext steht nie in der Datei', /GEHEIM/.test(o.roh || ''), false);
}

// ── 7) Bulk-Reserve: unter 20 % lassen die Importer den Schlüssel stehen ─────────────────────────────────────────────────────────
const zweiteRunde = (rest) => KOPF + `
plan = () => ok(GUT, eimer(${rest}));
await m.groqText('x'); const n1 = calls.length; await m.groqText('x');
console.log(JSON.stringify({ n1, zweite: calls.slice(n1) }));`;
pruefe('Reserve: erste Runde ein Versuch', (lauf(K5, zweiteRunde(15)).out || {}).n1, 1);
pruefe('Reserve: bei 15 % bleibt k1 stehen → k2', (lauf(K5, zweiteRunde(15)).out || {}).zweite, [[M20, 'k2']]);
pruefe('Reserve: bei 25 % darf k1 weiter', (lauf(K5, zweiteRunde(25)).out || {}).zweite, [[M20, 'k1']]);
pruefe('Reserve: GROQ_BULK_RESERVE_PROZENT=0 hebt sie auf', (lauf({ ...K5, GROQ_BULK_RESERVE_PROZENT: '0' }, zweiteRunde(15)).out || {}).zweite, [[M20, 'k1']]);
pruefe('Reserve: GROQ_VORRANG=1 hebt sie auf', (lauf({ ...K5, GROQ_VORRANG: '1' }, zweiteRunde(15)).out || {}).zweite, [[M20, 'k1']]);
pruefe('Reserve: GROQ_BULK_RESERVE_PROZENT=30 → 25 % bleiben stehen', (lauf({ ...K5, GROQ_BULK_RESERVE_PROZENT: '30' }, zweiteRunde(25)).out || {}).zweite, [[M20, 'k2']]);

// Stand anderer Prozesse (Datei): ein neuer Prozess verbraucht nicht blind bis unter die Reserve
const eintrag = (rest, t, lim = 100) => ({ rest, lim, t });
const ersteRunde = KOPF + `
plan = () => ok(GUT, eimer(90));
const r = await m.groqText('x');
console.log(JSON.stringify({ r: !!r, calls }));`;
{
  const o = (lauf(K5, ersteRunde, (p) => fs.writeFileSync(p.kont, JSON.stringify({ [`${M20}|${sidVon('k1')}`]: eintrag(10, Date.now()) }))).out || {});
  pruefe('Datei: k1 steht bei 10 % → neuer Prozess fragt k2', o.calls, [[M20, 'k2']]);
}
{
  const o = (lauf(K5, ersteRunde, (p) => fs.writeFileSync(p.kont, JSON.stringify({ [`${M20}|${sidVon('k1')}`]: eintrag(5, Date.now() - 25 * 3600e3) }))).out || {});
  pruefe('Datei: 25 h alter Eintrag ist längst nachgefüllt → k1 darf', o.calls, [[M20, 'k1']]);
}
{
  const alle = {};
  for (const mo of [M20, M120, QWEN]) for (const k of ['k1', 'k2', 'k3', 'k4', 'k5']) alle[`${mo}|${sidVon(k)}`] = eintrag(5, Date.now());
  const t = lauf(K5, KOPF + `
plan = () => ok(GUT, eimer(90));
const r = await m.groqText('x');
console.log(JSON.stringify({ r, n: calls.length, frei: m.kontingentFrei() }));`, (p) => fs.writeFileSync(p.kont, JSON.stringify(alle)));
  const o = t.out || {};
  pruefe('Datei: alles unter der Reserve → null ohne einen Versuch', [o.r, o.n], [null, 0]);
  pruefe('Datei: alles unter der Reserve → Merker, Importer halten vor der CJ-Abfrage an', [o.frei, fs.existsSync(t.tpd)], [false, true]);
}

// ── 8) Nachbesserung nur bei mindestens halbvollem Eimer ──────────────────────────────────────────────────────────────────────────
const floskel = (hdr) => KOPF + `
plan = () => ok(FLOSKEL, ${hdr});
const r = await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, titel: r && r.title }));`;
pruefe('Nachbesserung: Eimer 90 % → zweite Anfrage', (lauf(K5, floskel('eimer(90)')).out || {}).n, 2);
pruefe('Nachbesserung: Eimer 40 % → keine zweite Anfrage, Text wird trotzdem genommen', lauf(K5, floskel('eimer(40)')).out, { n: 1, titel: 'Rucksack' });
pruefe('Nachbesserung: Eimer unbekannt (keine Kopfzeilen) → wie bisher', (lauf(K5, floskel('{}')).out || {}).n, 2);

// ── 9) Verdrahtung der Importer: Kontingent VOR der ersten CJ-Abfrage, die Punkte kostet ─────────────────────────────────────────
const quelle = (f) => fs.readFileSync(path.join(SRC, f), 'utf8');
{
  const s = quelle('cj_sku_import.mjs');
  pruefe('cj_sku_import importiert kontingentFrei', /import\s*\{[^}]*\bkontingentFrei\b[^}]*\}\s*from\s*'\.\/groq_text\.mjs'/.test(s), true);
  const a = s.indexOf('for (let ji = 0;'), b = s.indexOf('/product/list?', a);
  pruefe('cj_sku_import prüft vor der CJ-Suche und -Detailabfrage (Kopf der Auftragsschleife)', a > 0 && b > a && s.slice(a, b).includes('kontingentFrei()'), true);
  pruefe('cj_sku_import endet bei leerer KI mit Exit 3 (lebendiger Zweig, kein toter Code)', /if \(kiLeer\)\s*\{[^\n]*process\.exit\(3\)/.test(s), true);
  pruefe('cj_sku_import setzt kiLeer nur über den Wächter', /if \(!kontingentFrei\(\)\)\s*\{\s*kiLeer = true;/.test(s), true);
}
{
  const s = quelle('cj_trending_import.mjs');
  pruefe('cj_trending_import importiert kontingentFrei', /import\s*\{[^}]*\bkontingentFrei\b[^}]*\}\s*from\s*'\.\/groq_text\.mjs'/.test(s), true);
  const w = s.indexOf('/product/list?pageSize=50');
  pruefe('cj_trending_import startet keine Welle bei leerer KI', w > 0 && s.slice(0, w).includes('kontingentFrei()'), true);
  const a = s.indexOf('for(const p of cand){'), b = s.indexOf('/product/query?pid=', a);
  pruefe('cj_trending_import prüft je Produkt vor der Detailabfrage', a > 0 && b > a && s.slice(a, b).includes('kontingentFrei()'), true);
}

fs.rmSync(TMP, { recursive: true, force: true });
if (fehler) { console.log(`SELBSTTEST FEHLER: ${fehler} von ${n}`); process.exit(1); }
console.log(`SELBSTTEST OK (groq_text Tageslimit/Reserve/Beobachter, ${n} Prüfungen)`);
