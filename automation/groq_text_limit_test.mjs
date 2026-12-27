// groq_text_limit_test.mjs — Selbsttest der GROQ-VORSORGE in groq_text.mjs (03.12.2026).
//   node automation/groq_text_limit_test.mjs          (Exit 0 = ok, 1 = Fehler)
// Anlass: Groq stellt den Gratis-Tarif ab 14.12.2026 auf 100 Anfragen/Tag und 10/Minute je Modell und Organisation um (heute 1'000/Tag, 200'000 Tokens/Tag).
// Die Textkette erkannte nur «tokens per day» als Tageslimit — «requests per day (RPD)» galt als Minutengrenze (20 s warten, zwei Runden wiederholen, KEINE
// Marke), die Importer gaben weiter CJ-Punkte für Produkte aus, die danach verworfen wurden. Dazu: Schlüssel derselben Organisation wurden nach dem ersten 429
// trotzdem alle durchprobiert (Tages- UND Minutengrenze), niemand sah den Füllstand des Tageseimers, die Nachbesserung (zweite Anfrage je Produkt) lief auch bei
// fast leerem Eimer, und kontingentFrei() reagierte erst NACH einem gescheiterten Text (also nach den bezahlten CJ-Abfragen).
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
const GELERNT = { GROQ_ORG_GRUPPEN: '' };      // keine Vorgabe der Schlüssel-Gruppen: nur, was aus den 429-Texten gelernt wird
const M20 = 'openai/gpt-oss-20b', M120 = 'openai/gpt-oss-120b', QWEN = 'qwen/qwen3.8-27b';
const sidVon = (k) => crypto.createHash('sha1').update(k).digest('hex').slice(0, 6);
let n = 0, fehler = 0, nr = 0;

function pruefe(name, ist, soll) {
  n++;
  if (JSON.stringify(ist) !== JSON.stringify(soll)) { fehler++; console.log(`FEHLER ${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); }
}

// Ein Fall = ein Prozess. pre(p) bereitet Dateien vor; Rückgabe: { out (letzte stdout-Zeile als JSON), tpd, kont, dir, stderr }.
function lauf(env, code, pre, opt = {}) {
  const dir = path.join(TMP, 'f' + (++nr)); fs.mkdirSync(dir);
  const p = { dir, tpd: path.join(dir, 'tpd.json'), kont: path.join(dir, 'kont.json') };
  if (pre) pre(p);
  const e = { PATH: process.env.PATH || '', HOME: process.env.HOME || '', BILD_FRAGE: '0', ...(opt.ohneUmleitung ? {} : { GROQ_TPD_DATEI: p.tpd, GROQ_KONTINGENT_DATEI: p.kont }), GROQ_ORG_DATEI: path.join(dir, 'karte.json'), GROQ_TMP_DIR: dir, ...env };      // K4 (06.12.): die Konten-Karte nie aus /tmp lesen — sonst hängt jeder Fall am Inhalt der ECHTEN Karte      // ohneUmleitung: nur für den Attrappen-Schutz (3f), fs-Aufrufe werden dort aufgezeichnet
  const r = spawnSync(process.execPath, ['--input-type=module', '-e', `import * as m from ${JSON.stringify(MOD)};\nimport fs from 'node:fs';\n${code}`],
    { env: e, encoding: 'utf8', timeout: Number(process.env.GROQ_TEST_FALL_TIMEOUT_MS || 90000) });      // je Fall; die Mutationsprobe setzt weniger
  if (r.status !== 0) { n++; fehler++; console.log('FEHLER Prozess:', (r.stderr || r.error || '').toString().slice(0, 400)); return { ...p, out: null }; }
  try { return { ...p, out: JSON.parse(r.stdout.trim().split('\n').pop()), stderr: r.stderr }; } catch { n++; fehler++; console.log('FEHLER Ausgabe:', r.stdout.slice(0, 200)); return { ...p, out: null }; }
}

// Attrappe für fetch: plan(model, key) liefert { status, hdr, text, json }; calls sammelt (Modell, Schlüssel). DeepSeek-Adresse: liefert nach 5 ms einen guten Text.
const KOPF = `
const calls = [];
let ORG = { k1: 'org_AAA', k2: 'org_AAA', k3: 'org_BBB', k4: 'org_AAA', k5: 'org_AAA' };
const GUT = JSON.stringify({ title: 'Gepolsterte Jacke', html: '<p>Wärmt an kalten Tagen und lässt sich leicht verstauen.</p>' });
const FLOSKEL = JSON.stringify({ title: 'Rucksack', html: '<p>Dieser Rucksack sorgt für hochwertigen Komfort im Alltag.</p>' });
const ART = { rpd: 'requests per day (RPD)', tpd: 'tokens per day (TPD)', rpm: 'requests per minute (RPM)', tpm: 'tokens per minute (TPM)' };
const sperrText = (art, model, key) => 'Rate limit reached for model \`' + model + '\` in organization \`' + (ORG[key] || 'org_ZZZ') + '\` service tier \`on_demand\` on ' + ART[art] + ': Limit 100, Used 100, Requested 1. Please try again in 14m24s. Need more tokens? Upgrade to Dev Tier today.';
const sperr = (art, model, key, retry = '864') => ({ status: 429, hdr: { 'retry-after': retry }, text: sperrText(art, model, key) });
const ok = (inhalt, hdr) => ({ status: 200, hdr: hdr || {}, json: { choices: [{ message: { content: inhalt } }] } });
const eimer = (rest, lim = 100, reset) => { const h = { 'x-ratelimit-limit-requests': String(lim), 'x-ratelimit-remaining-requests': String(rest) }; if (reset) h['x-ratelimit-reset-requests'] = reset; return h; };
let plan = () => ({ status: 429, hdr: {}, text: '' });
globalThis.fetch = async (url, opt) => {
  if (String(url).includes('deepseek')) { await new Promise(r => setTimeout(r, 5)); return { status: 200, headers: { get: () => null }, text: async () => '', json: async () => ({ choices: [{ message: { content: GUT } }] }) }; }
  const model = JSON.parse(opt.body).model, key = String(opt.headers.Authorization).replace('Bearer ', '');
  calls.push([model, key]);
  const p = plan(model, key), hdr = p.hdr || {};
  return { status: p.status, headers: { get: (nm) => hdr[nm.toLowerCase()] ?? null }, text: async () => p.text ?? '', json: async () => p.json ?? {} };
};
const kurz = (cs) => cs.map(([mo, k]) => mo.split('/')[1] + ':' + k);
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
  r1: Math.round(m.anteilJetzt({ rest: 15, lim: 100, t: 0, reset: 100 }, 50e3) * 1e4) / 1e4,
  r2: m.anteilJetzt({ rest: 15, lim: 100, t: 0, reset: 100 }, 100e3), r3: m.anteilJetzt({ rest: 15, lim: 100, t: 0, reset: 100 }, 900e3),
  r4: Math.round(m.anteilJetzt({ rest: 15, lim: 100, t: 0, reset: 10000 }, 5000e3) * 1e4) / 1e4,
  r5: m.anteilJetzt({ rest: 15, lim: 100, t: 0, reset: 0 }, 0), r6: Math.round(m.anteilJetzt({ rest: 15, lim: 100, t: 0, reset: 0 }, 864e3) * 1e4) / 1e4,
  d1: m.dauerSek('8m38.4s'), d2: m.dauerSek('3h47m31.2s'), d3: m.dauerSek('659ms'), d4: m.dauerSek('2m59.56s'), d5: m.dauerSek('1d2h'), d6: m.dauerSek('14.4s'),
  d7: m.dauerSek(''), d8: m.dauerSek('abc'), d9: m.dauerSek(null), d10: m.dauerSek('5 Minuten'), d11: m.dauerSek('5m3s'),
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
pruefe('anteilJetzt: mit reset (100 s) nach 50 s halb aufgefüllt', h.r1, 0.575);
pruefe('anteilJetzt: mit reset nach 100 s und danach voll', [h.r2, h.r3], [1, 1]);
pruefe('anteilJetzt: reset folgt der Kopfzeile, nicht dem 24-h-Takt (festes Fenster 10\'000 s, nach 5\'000 s halb)', h.r4, 0.575);
pruefe('anteilJetzt: reset 0 gilt als unbekannt → 24-h-Takt', [h.r5, h.r6], [0.15, 0.16]);
pruefe('dauerSek: Minuten/Sekunden', [h.d1, h.d4, h.d6, h.d11], [518.4, 179.56, 14.4, 303]);
pruefe('dauerSek: Stunden', h.d2, 13651.2);
pruefe('dauerSek: Millisekunden', h.d3, 0.659);
pruefe('dauerSek: Tag + Stunde', h.d5, 93600);
pruefe('dauerSek: leer/Text/null/unlesbar → null', [h.d7, h.d8, h.d9, h.d10], [null, null, null, null]);

// ── 2) Merker (kontingentFrei) ───────────────────────────────────────────────────────────────────────────────────────────────
const frei = `console.log(JSON.stringify(m.kontingentFrei()))`;
pruefe('kein Merker → frei', lauf({}, frei).out, true);
pruefe('Merker in der Zukunft → nicht frei', lauf({}, frei, (p) => fs.writeFileSync(p.tpd, JSON.stringify({ bis: Date.now() + 600e3, gesetzt: Date.now() }))).out, false);
pruefe('Merker abgelaufen → frei', lauf({}, frei, (p) => fs.writeFileSync(p.tpd, JSON.stringify({ bis: Date.now() - 1000, gesetzt: Date.now() - 2000 }))).out, true);
pruefe('kaputter Merker → frei (kein Absturz)', lauf({}, frei, (p) => fs.writeFileSync(p.tpd, '{kaputt')).out, true);

// ── 3) Tageslimit auf allem (RPD und TPD): kein Warten, Merker, die zweite Runde fragt gar nicht mehr, vorausschauend nicht mehr frei ────────────
for (const art of ['rpd', 'tpd']) {
  // mit der Vorgabe der Schlüssel-Gruppen (1,2,4,5 | 3): je Modell fragt nur der erste Schlüssel jeder Organisation
  for (const [titel, env, n1Soll, folge] of [
    ['Vorgabe', K5, 5, ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-120b:k1', 'gpt-oss-120b:k3', 'qwen3.8-27b:k1']],
    ['gelernt', { ...K5, ...GELERNT }, 8, ['gpt-oss-20b:k1', 'gpt-oss-20b:k2', 'gpt-oss-20b:k3', 'gpt-oss-20b:k4', 'gpt-oss-20b:k5', 'gpt-oss-120b:k1', 'gpt-oss-120b:k3', 'qwen3.8-27b:k1']],
  ]) {
    const t = lauf(env, KOPF + `
plan = (model, key) => sperr('${art}', model, key);
const t0 = Date.now();
const r1 = await m.groqText('x'); const n1 = calls.length; const dauer = Date.now() - t0;
fs.rmSync(process.env.GROQ_TPD_DATEI, { force: true });      // Merker weg → die Vorschau allein (alle Paare gesperrt) muss «nicht frei» sagen …
const freiOhneMerker = m.kontingentFrei();
const r2 = await m.groqText('x');                           // … und die zweite Runde muss den Merker OHNE einen einzigen Versuch neu setzen
console.log(JSON.stringify({ r1, r2, n1, n2: calls.length - n1, dauer, frei: m.kontingentFrei(), freiOhneMerker, calls1: kurz(calls.slice(0, n1)) }));`);
    const o = t.out || {};
    pruefe(`${art}/${titel}: beide Runden null`, [o.r1, o.r2], [null, null]);
    pruefe(`${art}/${titel}: keine Wartezeit (kein 20-s-Schlaf)`, o.dauer < 5000, true);
    pruefe(`${art}/${titel}: erste Runde ${n1Soll} Versuche, in dieser Reihenfolge`, [o.n1, o.calls1], [n1Soll, folge]);
    pruefe(`${art}/${titel}: zweite Runde ohne einen einzigen Versuch`, o.n2, 0);
    pruefe(`${art}/${titel}: ohne Merker vorausschauend nicht frei (alle Paare gesperrt)`, o.freiOhneMerker, false);
    pruefe(`${art}/${titel}: nicht mehr frei`, o.frei, false);
    const mk = fs.existsSync(t.tpd) ? JSON.parse(fs.readFileSync(t.tpd, 'utf8')) : null;
    pruefe(`${art}/${titel}: Merker nach der zweiten Runde neu gesetzt (nur Übersprungene), mindestens 30 min`, !!mk && mk.bis - mk.gesetzt >= 1800e3, true);
  }
}

// ── 3b) Die Sperren laufen ab (Uhr im Prozess vorgestellt, kein echtes Warten) ─────────────────────────────────────────────────────
// Tageslimit: retry-after wird auf 60..600 s begrenzt. Minutengrenze: retry-after, höchstens 20 s (runde: 2 → keine Wiederholungsrunden, kein Schlaf).
for (const [art, retry, bleibt, lauf2, erwartet] of [['rpd', '864', 599, 601, 5], ['rpd', '5', 59, 61, 5], ['rpm', '100', 19, 21, 5], ['rpm', '5', 4, 6, 5]]) {
  const t = lauf(K5, KOPF + `
plan = (model, key) => sperr('${art}', model, key, '${retry}');
const jetzt = Date.now.bind(Date); let versatz = 0; Date.now = () => jetzt() + versatz;
await m.groqText('x', { runde: 2 }); const n1 = calls.length;       // setzt die Sperren
versatz = ${bleibt} * 1000; await m.groqText('x', { runde: 2 }); const nBleibt = calls.length - n1;
versatz = ${lauf2} * 1000; await m.groqText('x', { runde: 2 }); const nAbgelaufen = calls.length - n1 - nBleibt;
console.log(JSON.stringify({ n1, nBleibt, nAbgelaufen }));`);
  const o = t.out || {};
  pruefe(`Sperre ${art} (retry-after ${retry} s): nach ${bleibt} s noch gesperrt, kein Versuch`, o.nBleibt, 0);
  pruefe(`Sperre ${art} (retry-after ${retry} s): nach ${lauf2} s abgelaufen → ${erwartet} Versuche (je Modell und Organisation einer)`, o.nAbgelaufen, erwartet);
}

// ── 3c) Merker trägt «erstmals», ist auf 2 h begrenzt und wird atomar geschrieben ──────────────────────────────────────────────────
{
  const t = lauf(K5, KOPF + `
plan = (model, key) => sperr('rpd', model, key);
const jetzt = Date.now.bind(Date); let versatz = 0; Date.now = () => jetzt() + versatz;
const lies = () => JSON.parse(fs.readFileSync(process.env.GROQ_TPD_DATEI, 'utf8'));
await m.groqText('x'); const a = lies();
versatz = 3600e3; await m.groqText('x'); const b = lies();          // eine Stunde später, Sperren abgelaufen, wieder am Limit
versatz = 3600e3 * 5; await m.groqText('x'); const c = lies();      // fünf Stunden später: Lücke > 2 h seit Ablauf der Marke → neu gezählt
console.log(JSON.stringify({ a, b, c, dateien: fs.readdirSync(process.env.GROQ_TPD_DATEI.replace(/[^/]*$/, '')).sort() }));`);
  const o = t.out || {};
  const a = o.a || {}, b = o.b || {}, c = o.c || {};
  pruefe('erstmals: erste Marke = jetzt', a.erstmals === a.gesetzt, true);
  pruefe('erstmals: eine Stunde später unverändert (kein Bruch, Not hält an)', b.erstmals === a.erstmals && b.gesetzt - a.gesetzt >= 3590e3, true);
  pruefe('erstmals: nach Lücke > 2 h neu gezählt', c.erstmals === c.gesetzt && c.erstmals > b.erstmals, true);
  pruefe('Merker atomar geschrieben: keine Zwischendatei bleibt liegen', (o.dateien || []).filter(f => !/^karte\.json/.test(f)), ['tpd.json']);      // karte.json = die Konten-Karte im Wegwerf-Ordner (K4)
}
{
  const t = lauf(K5, KOPF + `
plan = (model, key) => sperr('tpd', model, key, '86400');          // retry-after 24 h
await m.groqText('x');
const mk = JSON.parse(fs.readFileSync(process.env.GROQ_TPD_DATEI, 'utf8'));
console.log(JSON.stringify({ dauer: (mk.bis - mk.gesetzt) / 1000 }));`);
  pruefe('Merker höchstens 2 h, auch bei retry-after 24 h', (t.out || {}).dauer, 7200);
}

// ── 3d) Zeitstempel aus der Zukunft (Uhrsprung / fremder Schreiber; 03.12.2026 schrieb ein Prüflauf mit vorgestellter Uhr «erstmals» 161 min voraus in die ECHTE Merker-Datei) ──
{
  const t = lauf(K5, KOPF + `
plan = (model, key) => sperr('rpd', model, key);
await m.groqText('x');
const mk = JSON.parse(fs.readFileSync(process.env.GROQ_TPD_DATEI, 'utf8'));
console.log(JSON.stringify({ ok: mk.erstmals <= mk.gesetzt, gleich: mk.erstmals === mk.gesetzt }));`,
    (p) => fs.writeFileSync(p.tpd, JSON.stringify({ bis: Date.now() + 60e3, gesetzt: Date.now() - 60e3, erstmals: Date.now() + 9000e3 })));
  pruefe('Merker: «erstmals» aus der Zukunft wird beim nächsten Setzen auf jetzt gekappt', [(t.out || {}).ok, (t.out || {}).gleich], [true, true]);
}
for (const [titel, merker, soll] of [
  ['bis 24 h voraus (Uhrsprung/fremder Schreiber) wird ignoriert', () => ({ bis: Date.now() + 24 * 3600e3, gesetzt: Date.now() }), true],
  ['bis genau 2 h voraus (Obergrenze der Marke) gilt', () => ({ bis: Date.now() + 7200e3, gesetzt: Date.now() }), false],
  ['bis 2 h + 1 min voraus (Toleranz) gilt noch', () => ({ bis: Date.now() + 7260e3, gesetzt: Date.now() }), false],
  ['bis 3 h voraus wird ignoriert', () => ({ bis: Date.now() + 3 * 3600e3, gesetzt: Date.now() }), true],
  ['gesetzt in der Zukunft wird ignoriert', () => ({ bis: Date.now() + 1800e3, gesetzt: Date.now() + 3600e3 }), true],
  ['bis keine Zahl wird ignoriert', () => ({ bis: 'bald', gesetzt: Date.now() }), true],
  ['bis als Text statt Zahl wird ignoriert', () => ({ bis: String(Date.now() + 600e3), gesetzt: Date.now() }), true],
  ['gültig (10 min) gilt', () => ({ bis: Date.now() + 600e3, gesetzt: Date.now() - 1000 }), false],
]) pruefe(`Merker ${titel}`, lauf({}, frei, (p) => fs.writeFileSync(p.tpd, JSON.stringify(merker()))).out, soll);
{
  // Eintrag «leer» mit Zeitstempel aus der Zukunft darf den Eimer nicht bis dahin sperren (sonst Reserve voll → 20b wird übersprungen)
  const futur = Date.now() + 3 * 3600e3;
  const t = lauf(K5, KOPF + `
plan = () => ({ status: 200, hdr: {}, json: { choices: [{ message: { content: GUT } }] } });
const r = await m.groqText('x');
console.log(JSON.stringify({ ok: !!r, calls: kurz(calls) }));`,
    (p) => fs.writeFileSync(p.kont, JSON.stringify({ [M20 + '|org:g0']: { rest: 0, lim: 100, t: futur }, [M20 + '|org:g1']: { rest: 0, lim: 100, t: futur } })));
  pruefe('Beobachter-Datei: «leer» aus der Zukunft sperrt das Modell nicht (erster Versuch geht an gpt-oss-20b)', [(t.out || {}).ok, ((t.out || {}).calls || [])[0]], [true, 'gpt-oss-20b:k1']);
}
{
  const t = lauf(K5, KOPF + `
plan = () => ({ status: 200, hdr: eimer(60), json: { choices: [{ message: { content: GUT } }] } });
await m.groqText('x');
const d = JSON.parse(fs.readFileSync(process.env.GROQ_KONTINGENT_DATEI, 'utf8'));
console.log(JSON.stringify({ keys: Object.keys(d).sort() }));`,
    (p) => fs.writeFileSync(p.kont, JSON.stringify({
      'zukunft|org:g0': { rest: 0, lim: 100, t: Date.now() + 3 * 3600e3 },
      'gueltig|org:g0': { rest: 50, lim: 100, t: Date.now() - 3600e3 },
      'uralt|org:g0': { rest: 50, lim: 100, t: Date.now() - 49 * 3600e3 },
      'kaputt|org:g0': { rest: 'x', lim: 100, t: Date.now() },
    })));
  pruefe('Beobachter-Datei beim Schreiben: Zukunft, uralt und kaputt fliegen raus, gültige bleiben', (t.out || {}).keys, ['gueltig|org:g0', M20 + '|org:g0']);
}

// ── 3e) Ausfall statt Kontingent (Gegenlesung 03.12.2026): Schlüssel widerrufen (401/403), Modell weg (404/«model_decommissioned»), Dienst gestört (5xx), Netz weg ──
// Früher: weder Merker noch Vorschau reagierten (nur reine Tageslimit-429 zählten) → ein widerrufener Schlüssel kostete in der Simulation 332'260 CJ-Punkte am Tag.
const AUSFAELLE = [
  ['401 überall (Schlüssel widerrufen)', `plan = () => ({ status: 401, hdr: {}, text: '', json: { error: { message: 'Invalid API Key', code: 'invalid_api_key' } } });`],
  ['403 überall', `plan = () => ({ status: 403, hdr: {}, text: '', json: {} });`],
  ['404 überall (Modell weg, Statuscode allein)', `plan = () => ({ status: 404, hdr: {}, text: '', json: { error: { code: 'not_found' } } });`],
  ['500 überall (Dienst gestört)', `plan = () => ({ status: 500, hdr: {}, text: '', json: {} });`],
  ['503 überall (Dienst gestört)', `plan = () => ({ status: 503, hdr: {}, text: '', json: {} });`],
  ['400 «model_decommissioned» überall', `plan = () => ({ status: 400, hdr: {}, text: '', json: { error: { code: 'model_decommissioned', message: 'The model has been decommissioned' } } });`],
  ['Netz weg (fetch wirft) überall', `globalThis.fetch = async () => { calls.push(['netz', 'x']); throw new Error('getaddrinfo ENOTFOUND api.groq.com'); };`],
];
for (const [titel, planCode] of AUSFAELLE) {
  const t = lauf(K5, KOPF + `
${planCode}
const r = await m.groqText('x', { runde: 2 });
console.log(JSON.stringify({ r, n: calls.length, frei: m.kontingentFrei() }));`);
  const o = t.out || {}, mk = fs.existsSync(t.tpd) ? JSON.parse(fs.readFileSync(t.tpd, 'utf8')) : {};
  pruefe(`Ausfall ${titel}: null, alle 14 Paare gefragt, nicht mehr frei`, [o.r, o.n, o.frei], [null, 14, false]);
  pruefe(`Ausfall ${titel}: Merker «ausfall», Stufe 0, 10 min`, [mk.art, mk.stufe, (mk.bis - mk.gesetzt) / 1000], ['ausfall', 0, 600]);
}
// KEIN Ausfall: Anfrage-Fehler des Produkts (400 ohne Modellbezug), Antwort ohne brauchbaren Text, Minutengrenze → kein Merker (jedes dieser Produkte kann einzeln scheitern)
for (const [titel, planCode] of [
  ['400 ohne Modellbezug (Anfrage des Produkts)', `plan = () => ({ status: 400, hdr: {}, text: '', json: { error: { code: 'invalid_request_error', message: 'bad prompt' } } });`],
  ['200 ohne JSON im Inhalt', `plan = () => ok('Entschuldigung, das kann ich nicht.');`],
  ['200 mit leerem Inhalt', `plan = () => ok('');`],
]) {
  const t = lauf(K5, KOPF + `
${planCode}
const r = await m.groqText('x', { runde: 2 });
console.log(JSON.stringify({ r, n: calls.length, frei: m.kontingentFrei() }));`);
  const o = t.out || {};
  pruefe(`kein Ausfall: ${titel} → null, 14 Versuche, KEIN Merker, weiter frei`, [o.r, o.n, fs.existsSync(t.tpd), o.frei], [null, 14, false, true]);
}
{
  // Minutengrenze (RPM) auf der ersten Organisation + 503 sonst: Minutensperre im Spiel → kein Merker (die Wiederholungsrunden regeln das)
  const t = lauf(K5, KOPF + `
plan = (model, key) => (model.includes('20b') && key === 'k1') ? sperr('rpm', model, key, '1') : { status: 503, hdr: {}, text: '', json: {} };
const r = await m.groqText('x', { runde: 2 });
console.log(JSON.stringify({ r }));`);
  pruefe('Minutengrenze + 503: KEIN Merker', [(t.out || {}).r, fs.existsSync(t.tpd)], [null, false]);
}
{
  // Tageslimit der Organisation A + widerrufener Schlüssel 3 (Organisation B): Tageslimit-Merker (≥ 30 min, ohne Stufe), nicht der kurze Ausfall-Merker
  const t = lauf(K5, KOPF + `
plan = (model, key) => key === 'k3' ? { status: 401, hdr: {}, text: '', json: { error: { code: 'invalid_api_key' } } } : sperr('rpd', model, key);
const r = await m.groqText('x', { runde: 2 });
console.log(JSON.stringify({ r, n: calls.length, calls: kurz(calls), frei: m.kontingentFrei() }));`);
  const o = t.out || {}, mk = fs.existsSync(t.tpd) ? JSON.parse(fs.readFileSync(t.tpd, 'utf8')) : {};
  pruefe('Tageslimit A + Schlüssel 3 widerrufen: null, 5 Versuche (je Organisation und Modell einer), nicht frei', [o.r, o.n, o.frei], [null, 5, false]);
  pruefe('Tageslimit A + Schlüssel 3 widerrufen: Merker «tag» (≥ 30 min), ohne Stufe', [mk.art, (mk.bis - mk.gesetzt) / 1000 >= 1800, 'stufe' in mk], ['tag', true, false]);
}
{
  // ein gesunder Schlüssel rettet die Runde: Text da, kein Merker
  const t = lauf(K5, KOPF + `
plan = (model, key) => key === 'k1' ? { status: 401, hdr: {}, text: '', json: { error: { code: 'invalid_api_key' } } } : ok(GUT);
const r = await m.groqText('x');
console.log(JSON.stringify({ ok: !!(r && r.title), n: calls.length, frei: m.kontingentFrei() }));`);
  const o = t.out || {};
  pruefe('ein Schlüssel widerrufen, der nächste liefert: Text, 2 Versuche, KEIN Merker, frei', [o.ok, o.n, fs.existsSync(t.tpd), o.frei], [true, 2, false, true]);
}
{
  // Verdopplung 10 → 20 → 40 → 80 → 120 min (Deckel), gleichzeitig scheiternde Prozesse steigern nicht, nach > 2 h Lücke wieder von vorn (Uhr vorgestellt, kein echtes Warten)
  const t = lauf(K5, KOPF + `
const jetzt = Date.now.bind(Date); let versatz = 0; Date.now = () => jetzt() + versatz;
const lies = () => JSON.parse(fs.readFileSync(process.env.GROQ_TPD_DATEI, 'utf8'));
plan = () => ({ status: 503, hdr: {}, text: '', json: {} });
const folge = []; let frei4 = null;
for (const dt of [0, 30, 660, 1260, 2460, 4860, 7260, 7260, 14460]) {
  versatz += dt * 1000; await m.groqText('x', { runde: 2 }); const k = lies(); folge.push([k.stufe, (k.bis - k.gesetzt) / 1000]);
  if (dt === 4860) frei4 = m.kontingentFrei();         // Deckel 7200 s: liegt noch innerhalb der Plausibilitätsgrenze (2 h + 2 min) → gilt
}
console.log(JSON.stringify({ folge, frei4 }));`);
  const o = t.out || {};
  pruefe('Ausfall-Stufen: 10 min (aktiv: gleiche Stufe), 20, 40, 80, 120 (Deckel), Stufe höchstens 5, nach Lücke > 2 h wieder 10',
    o.folge, [[0, 600], [0, 600], [1, 1200], [2, 2400], [3, 4800], [4, 7200], [5, 7200], [5, 7200], [0, 600]]);
  pruefe('Ausfall-Merker mit Deckel 2 h gilt (kontingentFrei = false)', o.frei4, false);
}
{
  // Ausfall → später Tageslimit: der Tageslimit-Merker trägt keine Ausfall-Stufe, die Dauer der Not («erstmals») läuft weiter
  const t = lauf(K5, KOPF + `
const jetzt = Date.now.bind(Date); let versatz = 0; Date.now = () => jetzt() + versatz;
const lies = () => JSON.parse(fs.readFileSync(process.env.GROQ_TPD_DATEI, 'utf8'));
plan = () => ({ status: 503, hdr: {}, text: '', json: {} });
await m.groqText('x', { runde: 2 }); const a = lies();
versatz = 700e3; plan = (model, key) => sperr('rpd', model, key);
await m.groqText('x', { runde: 2 }); const b = lies();
console.log(JSON.stringify({ a: [a.art, a.stufe], b: [b.art, 'stufe' in b], gleich: b.erstmals === a.erstmals }));`);
  const o = t.out || {};
  pruefe('Ausfall → Tageslimit: Art wechselt, keine Stufe mehr, «erstmals» bleibt (dieselbe Not)', [o.a, o.b, o.gleich], [['ausfall', 0], ['tag', false], true]);
}

{
  // abgelaufener Tageslimit-Merker, danach Ausfall: die Ausfall-Stufe beginnt bei 0 (10 min) — sie erbt nichts vom Tageslimit; «erstmals» läuft weiter (dieselbe Not)
  const t = lauf(K5, KOPF + `
const jetzt = Date.now.bind(Date); let versatz = 0; Date.now = () => jetzt() + versatz;
const lies = () => JSON.parse(fs.readFileSync(process.env.GROQ_TPD_DATEI, 'utf8'));
plan = (model, key) => sperr('rpd', model, key);
await m.groqText('x', { runde: 2 }); const a = lies();
versatz = 2000e3; plan = () => ({ status: 503, hdr: {}, text: '', json: {} });
await m.groqText('x', { runde: 2 }); const b = lies();
console.log(JSON.stringify({ a: a.art, b: [b.art, b.stufe, (b.bis - b.gesetzt) / 1000], gleich: b.erstmals === a.erstmals }));`);
  const o = t.out || {};
  pruefe('Tageslimit (abgelaufen) → Ausfall: Stufe 0 (10 min), «erstmals» läuft weiter', [o.a, o.b, o.gleich], ['tag', ['ausfall', 0, 600], true]);
}

// ── 3f) Attrappen-Schutz: mit ERSETZTEM fetch und NICHT umgelenkten Dateien wird weder in die echten /tmp-Dateien geschrieben noch aus ihnen gelesen ────────────────
// (03.12.2026: Prüfläufe der Gegenleser mit Attrappe schrieben in /tmp/groq_tpd_leer.json und /tmp/groq_kontingent.json — «erstmals» 161 min voraus, Einträge «org_AAA», «lim 100».)
// Die fs-Aufrufe werden im Kindprozess aufgezeichnet, NICHTS wird echt geschrieben — auch eine kaputte Fassung des Schutzes (Mutationsprobe) kann die echten Dateien nicht anfassen.
const FS_AUFZEICHNEN = `
const rf = fs.readFileSync, wf0 = fs.writeFileSync, rn0 = fs.renameSync, ul0 = fs.unlinkSync, schreib = [], lese = [];
const karte = (p) => /karte\.json/.test(String(p));      // die Konten-Karte liegt im Wegwerf-Ordner (K4, 06.12.): echt durchlassen (samt Sperrdatei), nicht mitzählen — die Dateien dieses Tests sind Merker und Eimer
fs.writeFileSync = (p, ...a) => { if (karte(p)) return wf0(p, ...a); schreib.push(String(p)); };
fs.renameSync = (a, b) => { if (karte(b)) return rn0(a, b); schreib.push('mv ' + b); };
fs.unlinkSync = (p, ...a) => { if (karte(p)) return ul0(p, ...a); };
fs.readFileSync = (p, ...a) => { const s = String(p); if (/^\\/tmp\\/(groq_|gemini_frei)/.test(s) && !karte(s)) { lese.push(s); throw new Error('ENOENT'); } return rf(p, ...a); };
`;
{
  const t = lauf(K5, FS_AUFZEICHNEN + KOPF + `
plan = (model, key) => sperr('rpd', model, key);                      // Tageslimit auf allem: würde den Merker schreiben
const r = await m.groqText('x');
console.log(JSON.stringify({ r, schreib, lese }));`, null, { ohneUmleitung: true });
  const o = t.out || {};
  pruefe('Attrappe ohne Umleitung: Tageslimit-Lauf schreibt und liest KEINE echte Datei', [o.r, o.schreib, o.lese], [null, [], []]);
}
{
  // frischer Prozess (keine Sperren im Prozess): kontingentFrei() fragt den echten Merker gar nicht erst und meldet «frei»
  const t = lauf(K5, FS_AUFZEICHNEN + KOPF + `
console.log(JSON.stringify({ frei: m.kontingentFrei(), lese }));`, null, { ohneUmleitung: true });
  const o = t.out || {};
  pruefe('Attrappe ohne Umleitung: kontingentFrei() liest den echten Merker nicht (frei)', [o.frei, o.lese], [true, []]);
}
{
  const t = lauf(K5, FS_AUFZEICHNEN + KOPF + `
plan = () => ({ status: 200, hdr: eimer(40), json: { choices: [{ message: { content: GUT } }] } });
const r = await m.groqText('x');
console.log(JSON.stringify({ ok: !!(r && r.title), schreib, lese }));`, null, { ohneUmleitung: true });
  const o = t.out || {};
  pruefe('Attrappe ohne Umleitung: Eimer-Beobachtung schreibt und liest KEINE echte Datei', [o.ok, o.schreib, o.lese], [true, [], []]);
}
{
  // dasselbe MIT Umleitung: geschrieben wird (die Selbsttests sind darauf angewiesen)
  const t = lauf(K5, FS_AUFZEICHNEN + KOPF + `
plan = (model, key) => sperr('rpd', model, key);
await m.groqText('x');
console.log(JSON.stringify({ n: schreib.length, mv: schreib.filter(s => s.startsWith('mv ')).map(s => s.slice(3) === process.env.GROQ_TPD_DATEI) }));`);
  const o = t.out || {};
  pruefe('Attrappe MIT Umleitung: der Merker wird in die umgelenkte Datei geschrieben', [o.n > 0, o.mv], [true, [true]]);
}
{
  const t = lauf(K5, `
const vorher = m.schreibenErlaubt(undefined);                         // fetch noch das eingebaute
` + KOPF + `
console.log(JSON.stringify({ vorher, nachher: m.schreibenErlaubt(undefined), umgelenkt: m.schreibenErlaubt('/irgendwo') }));`, null, { ohneUmleitung: true });
  const o = t.out || {};
  pruefe('schreibenErlaubt: echtes fetch → ja; ersetztes fetch → nein; umgelenkte Datei → ja', [o.vorher, o.nachher, o.umgelenkt], [true, false, true]);
}

// ── 4) Minutengrenze (RPM/TPM) ist KEIN Tageslimit: wiederholen, kein Merker; die Schlüssel derselben Organisation werden bis retry-after gemieden ────────
for (const art of ['rpm', 'tpm']) {
  for (const [titel, env, nSoll] of [['Vorgabe', K5, 15], ['gelernt', { ...K5, ...GELERNT }, 18]]) {   // gelernt: Runde 1 = 8 (jeder Schlüssel lernt seine Organisation), danach je 5
    const t = lauf(env, KOPF + `
plan = (model, key) => sperr('${art}', model, key, '1');
const r = await m.groqText('x');
console.log(JSON.stringify({ r, n: calls.length, frei: m.kontingentFrei() }));`);
    const o = t.out || {};
    pruefe(`${art}/${titel}: null nach drei Runden (je Runde fragt nur der erste Schlüssel jeder Organisation und Modell)`, [o.r, o.n], [null, nSoll]);
    pruefe(`${art}/${titel}: weiter frei, kein Merker`, [o.frei, fs.existsSync(t.tpd)], [true, false]);
  }
}

// ── 4b) Gemischt Tages- und Minutengrenze: es wird nur so lange gewartet, wie die MINUTENgrenze verlangt (nicht retry-after des Tageslimits) ─────────────
{
  const t = lauf(K5, KOPF + `
plan = (model, key) => model === '${M20}' ? sperr('rpd', model, key, '864') : sperr('rpm', model, key, '1');
const t0 = Date.now();
const r = await m.groqText('x');
console.log(JSON.stringify({ r, n: calls.length, dauer: Date.now() - t0 }));`);
  const o = t.out || {};
  pruefe('Tag + Minute: null, 5 + 3 + 3 Versuche in drei Runden', [o.r, o.n], [null, 11]);
  pruefe('Tag + Minute: wartet ~1 s je Runde, nicht 20 s (retry-after des Tageslimits zählt nicht)', o.dauer > 1500 && o.dauer < 8000, true);
  pruefe('Tag + Minute: kein Tageslimit-Merker (die Minutensperre wird bald frei)', fs.existsSync(t.tpd), false);
}

// ── 4c) Ist ein Paar nur kurz (Minute) gesperrt, ist die Text-KI NICHT leer: kein Tageslimit-Merker, auch wenn alle übrigen Paare am Tageslimit hängen ──────────
{
  const t = lauf(K5, KOPF + `
plan = (model, key) => model === '${M120}' ? sperr('rpm', model, key, '20') : sperr('rpd', model, key);
await m.groqText('x', { runde: 2 });                  // Tageslimit auf 20b und qwen, Minutengrenze (20 s) auf 120b
const n1 = calls.length; const merker1 = fs.existsSync(process.env.GROQ_TPD_DATEI);
const r2 = await m.groqText('x', { runde: 2 });       // jetzt ist jedes Paar gesperrt, 120b aber nur für Sekunden
console.log(JSON.stringify({ n1, merker1, n2: calls.length - n1, r2, merker2: fs.existsSync(process.env.GROQ_TPD_DATEI), frei: m.kontingentFrei() }));`);
  const o = t.out || {};
  pruefe('Minute + Tag: erste Runde ohne Merker (120b war nur gedrosselt)', [o.n1, o.merker1], [5, false]);
  pruefe('Minute + Tag: zweite Runde fragt nichts, setzt aber KEINEN Merker (120b wird in Sekunden frei)', [o.n2, o.r2, o.merker2], [0, null, false]);
  pruefe('Minute + Tag: kontingentFrei() bleibt wahr (Minutensperren zählen nicht)', o.frei, true);
}

// ── 5) Gemischt: 20b am Tageslimit, 120b liefert → Text kommt, kein Merker; die zweite Runde meidet 20b ───────────────────────────
for (const [titel, env, n1Soll] of [['Vorgabe', K5, 3], ['gelernt', { ...K5, ...GELERNT }, 6]]) {
  const t = lauf(env, KOPF + `
plan = (model, key) => model === '${M20}' ? sperr('rpd', model, key) : ok(GUT, eimer(90));
const r1 = await m.groqText('x'); const n1 = calls.length;
const r2 = await m.groqText('x');
console.log(JSON.stringify({ t1: r1 && r1.title, t2: r2 && r2.title, n1, n2: calls.length - n1, zweite: calls.slice(n1), frei: m.kontingentFrei() }));`);
  const o = t.out || {};
  pruefe(`gemischt/${titel}: Text kommt (beide Runden)`, [o.t1, o.t2], ['Gepolsterte Jacke', 'Gepolsterte Jacke']);
  pruefe(`gemischt/${titel}: erste Runde ${n1Soll} Versuche`, o.n1, n1Soll);
  pruefe(`gemischt/${titel}: zweite Runde fragt 20b nicht mehr, nur 120b k1`, o.zweite, [[M120, 'k1']]);
  pruefe(`gemischt/${titel}: kein Merker, weiter frei`, [o.frei, fs.existsSync(t.tpd)], [true, false]);
}

// ── 5b) Vorgabe der Schlüssel-Gruppen widerspricht den 429-Texten → gilt nicht mehr (hier: k3 nennt dieselbe Organisation wie k1) ───────────────
{
  const t = lauf(K5, KOPF + `
ORG = { k1: 'org_AAA', k2: 'org_AAA', k3: 'org_AAA', k4: 'org_AAA', k5: 'org_AAA' };
plan = (model, key) => sperr('rpd', model, key);
const r = await m.groqText('x');
console.log(JSON.stringify({ r, n: calls.length, calls: kurz(calls) }));`);
  const o = t.out || {};
  pruefe('Widerspruch: ab k3 gilt nur noch das Gelernte (7 statt 5 Versuche)', [o.r, o.n], [null, 7]);
  pruefe('Widerspruch: Reihenfolge der Versuche', o.calls, ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-20b:k4', 'gpt-oss-20b:k5', 'gpt-oss-120b:k1', 'gpt-oss-120b:k2', 'qwen3.8-27b:k1']);
  pruefe('Widerspruch: wird gemeldet', /widersprechen/.test(t.stderr || ''), true);
}
{
  // Gegenprobe: stimmen die 429-Texte mit der Vorgabe überein, bleibt sie und es gibt keine Meldung
  const t = lauf(K5, KOPF + `plan = (model, key) => sperr('rpd', model, key); await m.groqText('x'); console.log(JSON.stringify({ n: calls.length }));`);
  pruefe('Kein Widerspruch: 5 Versuche und keine Meldung', [(t.out || {}).n, /widersprechen/.test(t.stderr || '')], [5, false]);
}

// ── 6) Beobachter: Füllstand in die Datei (je Modell und Organisation), nie der Schlüssel ──────────────────────────────────────────────
{
  const t = lauf({ GROQ_API_KEY: 'gsk_GEHEIM12345' }, KOPF + `
plan = () => ok(GUT, eimer(994, 1000, '8m38.4s'));
const r = await m.groqText('x');
console.log(JSON.stringify({ r: !!r, d: JSON.parse(fs.readFileSync(process.env.GROQ_KONTINGENT_DATEI, 'utf8')), roh: fs.readFileSync(process.env.GROQ_KONTINGENT_DATEI, 'utf8') }));`);
  const o = t.out || {};
  const e = o.d && o.d[`${M20}|org:g0`];
  pruefe('Beobachter: ein Eintrag je Modell und Organisation (Schlüssel 1 = Gruppe g0), mit reset', [e && e.rest, e && e.lim, e && e.reset], [994, 1000, 518.4]);
  pruefe('Beobachter: genau ein Eintrag', Object.keys(o.d || {}).length, 1);
  pruefe('Beobachter: Schlüsseltext steht nie in der Datei', /GEHEIM/.test(o.roh || ''), false);
  const g = lauf({ GROQ_API_KEY: 'gsk_GEHEIM12345', ...GELERNT }, KOPF + `
plan = () => ok(GUT, eimer(994, 1000));
await m.groqText('x');
console.log(JSON.stringify({ d: JSON.parse(fs.readFileSync(process.env.GROQ_KONTINGENT_DATEI, 'utf8')) }));`);
  const e2 = ((g.out || {}).d || {})[`${M20}|${sidVon('gsk_GEHEIM12345')}`];
  pruefe('Beobachter ohne Gruppen-Vorgabe: Eintrag je Modell und Schlüssel-Kennung', [e2 && e2.rest, e2 && e2.lim], [994, 1000]);
}
{
  // Knapper Eimer (< 50 %) wird SOFORT geteilt, nicht erst nach der 15-s-Drossel
  const t = lauf(K5, KOPF + `
let rest = 90; plan = () => ok(GUT, eimer(rest));
await m.groqText('x'); rest = 15; await m.groqText('x');       // zweite Beobachtung binnen 15 s, aber knapp
const d = JSON.parse(fs.readFileSync(process.env.GROQ_KONTINGENT_DATEI, 'utf8'));
console.log(JSON.stringify({ rest: d['${M20}|org:g0'] && d['${M20}|org:g0'].rest }));`);
  pruefe('Beobachter: knapper Stand wird sofort geschrieben', (t.out || {}).rest, 15);
}

// ── 7) Bulk-Reserve: unter 20 % lassen die Importer den Eimer stehen — alle Schlüssel derselben Organisation teilen EINEN Eimer ──────────────────────
const zweiteRunde = (rest) => KOPF + `
plan = () => ok(GUT, eimer(${rest}));
await m.groqText('x'); const n1 = calls.length; await m.groqText('x');
console.log(JSON.stringify({ n1, zweite: calls.slice(n1) }));`;
pruefe('Reserve: erste Runde ein Versuch', (lauf(K5, zweiteRunde(15)).out || {}).n1, 1);
pruefe('Reserve: bei 15 % bleibt die ganze Organisation A stehen (k1, k2) → k3', (lauf(K5, zweiteRunde(15)).out || {}).zweite, [[M20, 'k3']]);
pruefe('Reserve ohne Gruppen-Vorgabe: bei 15 % bleibt nur k1 stehen → k2', (lauf({ ...K5, ...GELERNT }, zweiteRunde(15)).out || {}).zweite, [[M20, 'k2']]);
pruefe('Reserve: bei 25 % darf k1 weiter', (lauf(K5, zweiteRunde(25)).out || {}).zweite, [[M20, 'k1']]);
pruefe('Reserve: GROQ_BULK_RESERVE_PROZENT=0 hebt sie auf', (lauf({ ...K5, GROQ_BULK_RESERVE_PROZENT: '0' }, zweiteRunde(15)).out || {}).zweite, [[M20, 'k1']]);
pruefe('Reserve: GROQ_VORRANG=1 hebt sie auf', (lauf({ ...K5, GROQ_VORRANG: '1' }, zweiteRunde(15)).out || {}).zweite, [[M20, 'k1']]);
pruefe('Reserve: GROQ_BULK_RESERVE_PROZENT=30 → 25 % bleiben stehen', (lauf({ ...K5, GROQ_BULK_RESERVE_PROZENT: '30' }, zweiteRunde(25)).out || {}).zweite, [[M20, 'k3']]);

// Stand anderer Prozesse (Datei): ein neuer Prozess verbraucht nicht blind bis unter die Reserve
const eintrag = (rest, t, lim = 100, extra = {}) => ({ rest, lim, t, ...extra });
const ersteRunde = KOPF + `
plan = () => ok(GUT, eimer(90));
const r = await m.groqText('x');
console.log(JSON.stringify({ r: !!r, calls }));`;
{
  // Schreiben führt zusammen: Einträge anderer Prozesse bleiben, solche über 48 h fallen heraus, der eigene kommt dazu
  const t = lauf(K5, KOPF + `plan = () => ok(GUT, eimer(90)); await m.groqText('x'); console.log(JSON.stringify({ d: JSON.parse(fs.readFileSync(process.env.GROQ_KONTINGENT_DATEI, 'utf8')) }));`,
    (p) => fs.writeFileSync(p.kont, JSON.stringify({ [`${M120}|org:g1`]: eintrag(70, Date.now() - 60e3), [`${QWEN}|org:g0`]: eintrag(33, Date.now() - 49 * 3600e3) })));
  const d = (t.out || {}).d || {};
  pruefe('Beobachter: Einträge anderer Prozesse bleiben beim Schreiben erhalten', d[`${M120}|org:g1`] && d[`${M120}|org:g1`].rest, 70);
  pruefe('Beobachter: Einträge älter als 48 h fallen heraus', d[`${QWEN}|org:g0`], undefined);
  pruefe('Beobachter: der neue Eintrag steht daneben', d[`${M20}|org:g0`] && d[`${M20}|org:g0`].rest, 90);
}
{
  const o = (lauf(K5, ersteRunde, (p) => fs.writeFileSync(p.kont, JSON.stringify({ [`${M20}|${sidVon('k1')}`]: eintrag(10, Date.now()) }))).out || {});
  pruefe('Datei (je Schlüssel): k1 steht bei 10 % → neuer Prozess fragt k2', o.calls, [[M20, 'k2']]);
}
{
  const o = (lauf(K5, ersteRunde, (p) => fs.writeFileSync(p.kont, JSON.stringify({ [`${M20}|org:g0`]: eintrag(10, Date.now()) }))).out || {});
  pruefe('Datei (je Organisation): Organisation A steht bei 10 % → k1 und k2 bleiben stehen → k3', o.calls, [[M20, 'k3']]);
}
{
  const o = (lauf(K5, ersteRunde, (p) => fs.writeFileSync(p.kont, JSON.stringify({ [`${M20}|${sidVon('k1')}`]: eintrag(5, Date.now() - 25 * 3600e3) }))).out || {});
  pruefe('Datei: 25 h alter Eintrag ist längst nachgefüllt → k1 darf', o.calls, [[M20, 'k1']]);
}
{
  // Kopfzeile «reset» gewinnt gegen den 24-h-Takt: vor 1 h bei 5 % und «reset 2 h» (festes Fenster) → 5 + 95 · 0,5 = 52,5 % → über der Reserve
  const a = (lauf(K5, ersteRunde, (p) => fs.writeFileSync(p.kont, JSON.stringify({ [`${M20}|org:g0`]: eintrag(5, Date.now() - 3600e3, 100, { reset: 7200 }) }))).out || {});
  pruefe('Datei mit reset: nach halber Fensterzeit wieder über der Reserve → k1 darf', a.calls, [[M20, 'k1']]);
  // 5 min alt: 5 + 95 · (300/7200) = 8,96 % → unter der Reserve (der 24-h-Takt schätzte bei lim 100 nur +0,35 Punkte)
  const b = (lauf(K5, ersteRunde, (p) => fs.writeFileSync(p.kont, JSON.stringify({ [`${M20}|org:g0`]: eintrag(5, Date.now() - 300e3, 100, { reset: 7200 }) }))).out || {});
  pruefe('Datei mit reset: nach 5 min noch unter der Reserve → k3', b.calls, [[M20, 'k3']]);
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

// ── 7b) kontingentFrei() ist vorausschauend: alle Paare an der Reserve → nicht frei, OHNE dass ein Text erst scheitern muss ──────────────────────────
{
  const orgA = {}, beide = {};
  for (const mo of [M20, M120, QWEN]) { orgA[`${mo}|org:g0`] = eintrag(5, Date.now()); beide[`${mo}|org:g0`] = eintrag(5, Date.now()); beide[`${mo}|org:g1`] = eintrag(5, Date.now()); }
  pruefe('vorausschauend: beide Organisationen an der Reserve → nicht frei, kein Merker nötig', (lauf(K5, frei, (p) => fs.writeFileSync(p.kont, JSON.stringify(beide))).out), false);
  pruefe('vorausschauend: nur Organisation A an der Reserve → frei (k3 darf für 20b/120b)', (lauf(K5, frei, (p) => fs.writeFileSync(p.kont, JSON.stringify(orgA))).out), true);
  pruefe('vorausschauend: keine Beobachtung → frei', (lauf(K5, frei, (p) => fs.writeFileSync(p.kont, '{}')).out), true);
  pruefe('vorausschauend: ohne Schlüssel → frei (die Ersatzanbieter entscheiden)', (lauf({}, frei, (p) => fs.writeFileSync(p.kont, JSON.stringify(beide))).out), true);
  pruefe('vorausschauend: Reserve 0 % → frei', (lauf({ ...K5, GROQ_BULK_RESERVE_PROZENT: '0' }, frei, (p) => fs.writeFileSync(p.kont, JSON.stringify(beide))).out), true);
  // Ersatzanbieter hat vor Kurzem geliefert → die Sperre von Groq ist kein Hindernis (heute mit leerem Guthaben folgenlos)
  const mitDs = lauf({ ...K5, DEEPSEEK_API_KEY: 'ds' }, KOPF + `
plan = (model, key) => sperr('rpd', model, key);
const t1 = await m.textErzeugen('x');
console.log(JSON.stringify({ modell: t1 && t1._modell, frei: m.kontingentFrei() }));`);
  pruefe('Ersatzanbieter hat geliefert → frei trotz gesperrter Paare und älterem Merker', mitDs.out, { modell: 'deepseek', frei: true });
  const ohneDs = lauf(K5, KOPF + `
plan = (model, key) => sperr('rpd', model, key);
const t1 = await m.textErzeugen('x');
console.log(JSON.stringify({ t1, frei: m.kontingentFrei() }));`);
  pruefe('Ohne Ersatzanbieter → null und nicht frei', ohneDs.out, { t1: null, frei: false });
}

// ── 8) Nachbesserung nur bei mindestens halbvollem Eimer ──────────────────────────────────────────────────────────────────────────
const floskel = (hdr) => KOPF + `
plan = () => ok(FLOSKEL, ${hdr});
const r = await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, titel: r && r.title }));`;
pruefe('Nachbesserung: Eimer 90 % → zweite Anfrage', (lauf(K5, floskel('eimer(90)')).out || {}).n, 2);
pruefe('Nachbesserung: Eimer 40 % → keine zweite Anfrage, Text wird trotzdem genommen', lauf(K5, floskel('eimer(40)')).out, { n: 1, titel: 'Rucksack' });
pruefe('Nachbesserung: Eimer unbekannt (keine Kopfzeilen) → wie bisher', (lauf(K5, floskel('{}')).out || {}).n, 2);

// ── 9) Verdrahtung der Importer: Kontingent VOR jeder CJ-Abfrage, die Punkte kostet ───────────────────────────────────────────────
const quelle = (f) => fs.readFileSync(path.join(SRC, f), 'utf8');
{
  const s = quelle('cj_sku_import.mjs');
  pruefe('cj_sku_import importiert kontingentFrei', /import\s*\{[^}]*\bkontingentFrei\b[^}]*\}\s*from\s*'\.\/groq_text\.mjs'/.test(s), true);
  const a = s.indexOf('for (let ji = 0;'), b = s.indexOf('/product/list?', a);
  pruefe('cj_sku_import prüft vor der CJ-Suche (Kopf der Auftragsschleife)', a > 0 && b > a && s.slice(a, b).includes('kontingentFrei()'), true);
  const c = s.lastIndexOf('/product/list?'), d = s.indexOf('/product/query?pid=', c);
  pruefe('cj_sku_import prüft ein zweites Mal direkt vor der Detailabfrage (nach bis zu 5 Listenabrufen)', c > 0 && d > c && s.slice(c, d).includes('kontingentFrei()'), true);
  pruefe('cj_sku_import endet bei leerer KI mit Exit 3 (lebendiger Zweig, kein toter Code)', /if \(kiLeer\)\s*\{[^\n]*process\.exit\(3\)/.test(s), true);
  pruefe('cj_sku_import setzt kiLeer nur über den Wächter (an beiden Stellen)', (s.match(/if \((?:!\w+(?:\([^)]*\))? && )?!kontingentFrei\(\)\)\s*\{\s*kiLeer = true;/g) || []).length, 2);      // 06.12.2026: seit dem 04.12. steht vor dem Wächter eine Sitzungs-Text-Vorgabe («!mitVorgabe && …», «!hatVorgabe(pid) && …»)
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
