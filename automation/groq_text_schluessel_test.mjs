// groq_text_schluessel_test.mjs — Selbsttest «MEHR GROQ-SCHLÜSSEL» in groq_text.mjs (06.12.2026, Betreiber «habe doch mehrere groq api»).
//   node automation/groq_text_schluessel_test.mjs                 (Exit 0 = ok, 1 = Fehler)
//   node automation/groq_text_schluessel_test.mjs --mutationen    jede Schutzbedingung einzeln ausbauen (Kopie in /tmp mit Symlinks): der Test MUSS dann rot werden
// Gemessen am 06.12.: fünf Schlüssel, aber nur ZWEI Groq-Organisationen (1, 2, 4, 5 teilen einen Zähler, 3 ist die zweite). Ein Limit gilt je Organisation — mehr Kontingent bringen nur Schlüssel aus
// ANDEREN Konten (⚠️ die Groq-AUP verbietet weitere Konten gegen die Limits — der Code kann es, die Sitzung lädt nicht dazu ein; sauber ist der Tarif «Developer»). Geprüft wird: Plätze 6–20 (GROQ_API_KEY6 …, Alias GROQ_API_KEY_6 …) und GROQ_API_KEYS_EXTRA (Komma/Semikolon/Leerzeichen/Zeilen) werden benutzt, sobald die Organisationen davor am
// Limit sind; ihre Organisation lernt der Code aus dem ersten 429-Text (zwei Zusatzschlüssel desselben Kontos kosten nur einen Versuch je Modell); GROQ_ORG_GRUPPEN kennt Plätze über 5; der Reserve-Platz
// (qwen für die Bild-Jury) ist wählbar; derselbe Schlüssel auf zwei Plätzen zählt einmal; Plätze über 20 gibt es nur über GROQ_API_KEYS_EXTRA; Schlüssel gelangen nie in die Ausgabe.
// Jeder Fall läuft in einem eigenen Prozess mit sauberer Umgebung (Dateien in einem Wegwerf-Ordner), `fetch` ist eine Attrappe.
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import crypto from 'node:crypto';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const QUELLE = path.join(HIER, 'groq_text.mjs');

if (process.argv.includes('--mutationen')) {
  const text = fs.readFileSync(QUELLE, 'utf8');
  const LIBDIR = path.join(HIER, 'lib');
  const MUT = [
    ['Plätze 6–20 werden nicht gelesen', "for (let n = 6; n <= 20; n++) PLAETZE.push(envKey('GROQ_API_KEY' + n) || envKey('GROQ_API_KEY_' + n));", ''],
    ['Alias GROQ_API_KEY_6… fehlt', "envKey('GROQ_API_KEY' + n) || envKey('GROQ_API_KEY_' + n)", "envKey('GROQ_API_KEY' + n)"],
    ['Plätze nur bis 10', 'for (let n = 6; n <= 20; n++)', 'for (let n = 6; n <= 10; n++)'],
    ['GROQ_API_KEYS_EXTRA wird nicht gelesen', "PLAETZE.push(...String(process.env.GROQ_API_KEYS_EXTRA || '').split(/[\\s,;]+/).map(s => s.trim()).filter(Boolean));", ''],
    ['GROQ_ORG_GRUPPEN kennt nur Plätze bis 5', "if (nr >= 1 && PLAETZE[nr - 1]) ORG_VORGABE.set", "if (nr >= 1 && nr <= 5 && PLAETZE[nr - 1]) ORG_VORGABE.set"],
    ['Reserve-Platz nur aus den ersten fünf', "const RESERVE_KEY = (PLAETZE[RESERVE_NR - 1] || '').trim();", "const RESERVE_KEY = (PLAETZE.slice(0, 5)[RESERVE_NR - 1] || '').trim();"],
    ['gleicher Schlüssel zählt doppelt', 'const KEYS = [...new Set(PLAETZE.filter(Boolean))];', 'const KEYS = PLAETZE.filter(Boolean);'],
    ['Karte wird beim Laden nicht gelesen', '\norgKarteLaden();\n', '\n'],
    ['Gegenprobe nach dem Laden fehlt', 'for (const key of KEYS) if (orgGelernt.has(key)) orgGegenprobe(key);', ''],
    ['Lernen schreibt nicht in die Karte', "karteMischen(ORG_KARTE_DATEI, { orgs: { [sid(key)]: org } }); kartenKennungen.add(sid(key) + org);", "kartenKennungen.add(sid(key) + org);"],
    ['Attrappen-Schutz der Karte fehlt (Schreiben)', "if (!kartenKennungen.has(sid(key) + org) && schreibenErlaubt(process.env.GROQ_ORG_DATEI))", "if (!kartenKennungen.has(sid(key) + org))"],
    ['Karte lässt ungültige Organisation zu', 'export const ORG_RE = /^org_[A-Za-z0-9]{3,80}$/;', 'export const ORG_RE = /^.*$/;', 'groq_org_karte.mjs'],
    ['Karte lässt fremde Kennungen zu', 'const KENNUNG_RE = /^[0-9a-f]{6}$/;', 'const KENNUNG_RE = /^.*$/;', 'groq_org_karte.mjs'],
  ];
  let erkannt = 0;
  for (const [name, von, nach, libDatei] of MUT) {
    const quelle = libDatei ? fs.readFileSync(path.join(LIBDIR, libDatei), 'utf8') : text;
    const treffer = quelle.split(von).length - 1;
    if (treffer !== 1) { console.log(`MUTATION UNGÜLTIG «${name}»: Anker kommt ${treffer}× vor`); continue; }
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'schluessel_mut_'));
    fs.writeFileSync(path.join(dir, 'groq_text.mjs'), libDatei ? text : text.replace(von, nach));
    for (const f of ['cj_copy_prompt.mjs', 'nagel_titel.mjs', 'haendlerwort.mjs', 'data']) fs.symlinkSync(path.join(HIER, f), path.join(dir, f));
    if (libDatei) {   // Lib-Mutation: Ordner lib einzeln verlinken, nur die mutierte Datei als Kopie
      fs.mkdirSync(path.join(dir, 'lib'));
      for (const f of fs.readdirSync(LIBDIR)) if (f !== libDatei) fs.symlinkSync(path.join(LIBDIR, f), path.join(dir, 'lib', f));
      fs.writeFileSync(path.join(dir, 'lib', libDatei), quelle.replace(von, nach));
    } else fs.symlinkSync(LIBDIR, path.join(dir, 'lib'));
    const r = spawnSync(process.execPath, [fileURLToPath(import.meta.url)], { env: { ...process.env, GROQ_TEXT_MOD: path.join(dir, 'groq_text.mjs') }, encoding: 'utf8' });
    if (r.status === 1) erkannt++; else console.log(`MUTATION NICHT ERKANNT: ${name}`);
    fs.rmSync(dir, { recursive: true, force: true });
  }
  console.log(`Mutationsprobe: ${erkannt}/${MUT.length} erkannt`);
  process.exit(erkannt === MUT.length ? 0 : 1);
}

const MOD = pathToFileURL(process.env.GROQ_TEXT_MOD || QUELLE).href;
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'groq_schluessel_test_'));
const K5 = { GROQ_API_KEY: 'k1', GROQ_API_KEY2: 'k2', GROQ_API_KEY3: 'k3', GROQ_API_KEY4: 'k4', GROQ_API_KEY5: 'k5' };
let n = 0, fehler = 0, nr = 0;
function pruefe(name, ist, soll) {
  n++;
  if (JSON.stringify(ist) !== JSON.stringify(soll)) { fehler++; console.log(`FEHLER ${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); }
}

const kennung = (k) => crypto.createHash('sha1').update(k).digest('hex').slice(0, 6);
// lauf(env, code, { vorab, karte }): vorab = Code VOR dem Laden des Moduls (z. B. fs-Spione), karte = { Schlüsseltext: Organisation } wird als Konten-Karte vorgelegt (Kennungen, nie Schlüssel).
// Gibt auch die Karte NACH dem Lauf zurück (karteDatei: Rohtext). Die Karte liegt im Wegwerf-Ordner (GROQ_ORG_DATEI), nie unter /tmp.
function lauf(env, code, { vorab = '', karte = null } = {}) {
  const dir = path.join(TMP, 'f' + (++nr)); fs.mkdirSync(dir);
  const kd = path.join(dir, 'karte.json');
  if (karte) fs.writeFileSync(kd, JSON.stringify({ orgs: Object.fromEntries(Object.entries(karte).map(([k, o]) => [kennung(k), o])) }));
  const e = { PATH: process.env.PATH || '', HOME: process.env.HOME || '', GROQ_TPD_DATEI: path.join(dir, 'tpd.json'), GROQ_KONTINGENT_DATEI: path.join(dir, 'kont.json'), GROQ_ORG_DATEI: kd, GROQ_TMP_DIR: dir,
    GEMINI_FREI_DATEI: path.join(dir, 'frei.json'), KIMI_LOG_DATEI: path.join(dir, 'kimi.tsv'), KIMI_SPERRE_DATEI: path.join(dir, 'kimi_sperre.json'), KIMI_TMP_DIR: dir, ...env };
  const r = spawnSync(process.execPath, ['--input-type=module', '-e', `import fs from 'node:fs';\n${vorab}\nconst m = await import(${JSON.stringify(MOD)});\n${code}`],
    { env: e, encoding: 'utf8', timeout: Number(process.env.GROQ_TEST_FALL_TIMEOUT_MS || 90000) });
  const alles = (r.stdout || '') + (r.stderr || '');
  const geheim = /GEHEIM/.test(alles);
  let karteDatei = ''; try { karteDatei = fs.readFileSync(kd, 'utf8'); } catch {}
  if (r.status !== 0) { n++; fehler++; console.log('FEHLER Prozess:', (r.stderr || r.error || '').toString().slice(0, 400)); return { out: null, stderr: r.stderr || '', geheim, karteDatei }; }
  try { return { out: JSON.parse(r.stdout.trim().split('\n').pop()), stderr: r.stderr || '', geheim, karteDatei }; } catch { n++; fehler++; console.log('FEHLER Ausgabe:', r.stdout.slice(0, 200)); return { out: null, stderr: r.stderr || '', geheim, karteDatei }; }
}

// Attrappe: plan(model, key) liefert { status, hdr, text, json }; ORG ordnet jedem Schlüssel seine Organisation zu (steht im 429-Text); calls sammelt (Modell, Schlüssel).
const KOPF = `
const calls = [];
let ORG = { k1: 'org_AAA', k2: 'org_AAA', k3: 'org_BBB', k4: 'org_AAA', k5: 'org_AAA' };
const GUT = JSON.stringify({ title: 'Gepolsterte Jacke', html: '<p>Wärmt an kalten Tagen und lässt sich leicht verstauen.</p>' });
const sperrText = (model, key) => 'Rate limit reached for model \`' + model + '\` in organization \`' + (ORG[key] || 'org_ZZZ') + '\` service tier \`on_demand\` on tokens per day (TPD): Limit 200000, Used 200000, Requested 1900. Please try again in 14m24s.';
const sperr = (model, key) => ({ status: 429, hdr: { 'retry-after': '864' }, text: sperrText(model, key) });
const ok = () => ({ status: 200, hdr: {}, json: { choices: [{ message: { content: GUT } }] } });
let plan = (model, key) => sperr(model, key);
globalThis.fetch = async (url, opt) => {
  if (String(url).includes('deepseek')) { return { status: 402, headers: { get: () => null }, text: async () => '', json: async () => ({ error: { message: 'Insufficient Balance' } }) }; }
  const model = JSON.parse(opt.body).model, key = String(opt.headers.Authorization).replace('Bearer ', '');
  calls.push([model, key]);
  const p = plan(model, key), hdr = p.hdr || {};
  return { status: p.status, headers: { get: (nm) => hdr[nm.toLowerCase()] ?? null }, text: async () => p.text ?? '', json: async () => p.json ?? {} };
};
const kurz = (cs) => cs.map(([mo, k]) => mo.split('/')[1] + ':' + k);
`;

// ── 1) Zusatzschlüssel 6 wird benutzt, wenn die Organisationen davor am Tageslimit sind ───────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'k6' }, KOPF + `
ORG.k6 = 'org_CCC';
plan = (model, key) => key === 'k6' ? ok() : sperr(model, key);
const r = await m.groqText('x');
console.log(JSON.stringify({ t: r && r.title, calls: kurz(calls) }));`);
  pruefe('1 Schlüssel 6 liefert den Text, k2/k4/k5 (gleiche Organisation wie k1) werden übersprungen', [t.out?.t, t.out?.calls], ['Gepolsterte Jacke', ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-20b:k6']]);
}
// ── 2) vier Organisationen, alles am Tageslimit: je Modell ein Versuch je Organisation (qwen ohne den Reserve-Platz 3) ────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'k6', GROQ_API_KEY7: 'k7' }, KOPF + `
ORG.k6 = 'org_CCC'; ORG.k7 = 'org_DDD';
const r = await m.groqText('x');
console.log(JSON.stringify({ r, n: calls.length, calls: kurz(calls) }));`);
  pruefe('2 elf Versuche statt fünfzehn: 20b k1,k3,k6,k7 · 120b k1,k3,k6,k7 · qwen k1,k6,k7', [t.out?.r, t.out?.n, t.out?.calls], [null, 11, ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-20b:k6', 'gpt-oss-20b:k7', 'gpt-oss-120b:k1', 'gpt-oss-120b:k3', 'gpt-oss-120b:k6', 'gpt-oss-120b:k7', 'qwen3.8-27b:k1', 'qwen3.8-27b:k6', 'qwen3.8-27b:k7']]);
}
// ── 3) zwei Zusatzschlüssel desselben Kontos: der zweite kostet nur einen Versuch auf dem ersten Modell, danach gilt EIN Kontingent ─────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'k6', GROQ_API_KEY7: 'k7' }, KOPF + `
ORG.k6 = 'org_EEE'; ORG.k7 = 'org_EEE';
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, calls: kurz(calls) }));`);
  pruefe('3 neun Versuche: 20b k1,k3,k6,k7 · 120b k1,k3,k6 (k7 gelernt: gleiche Organisation) · qwen k1,k6', [t.out?.n, t.out?.calls], [9, ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-20b:k6', 'gpt-oss-20b:k7', 'gpt-oss-120b:k1', 'gpt-oss-120b:k3', 'gpt-oss-120b:k6', 'qwen3.8-27b:k1', 'qwen3.8-27b:k6']]);
}
// ── 4) GROQ_API_KEYS_EXTRA: Komma, Semikolon, Leerzeichen, Zeilenumbruch; ein Duplikat von Platz 1 zählt einmal; Plätze über 20 gibt es nur hier ─────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEYS_EXTRA: 'k6, k7;k8\nk9 k1' }, KOPF + `
ORG.k6 = 'org_C'; ORG.k7 = 'org_D'; ORG.k8 = 'org_E'; ORG.k9 = 'org_F';
plan = (model, key) => key === 'k9' ? ok() : sperr(model, key);
const r = await m.groqText('x');
console.log(JSON.stringify({ t: r && r.title, calls: kurz(calls) }));`);
  pruefe('4 EXTRA-Liste: k6…k9 werden der Reihe nach probiert, k1 nur einmal', [t.out?.t, t.out?.calls], ['Gepolsterte Jacke', ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-20b:k6', 'gpt-oss-20b:k7', 'gpt-oss-20b:k8', 'gpt-oss-20b:k9']]);
}
// ── 5) Platz = Zahl der Variable (7 ohne 6), Alias GROQ_API_KEY_8, GROQ_ORG_GRUPPEN nennt Plätze über 5 ────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY7: 'k7', GROQ_API_KEY_8: 'k8', GROQ_ORG_GRUPPEN: '1,2,4,5|3|7,8' }, KOPF + `
ORG.k7 = 'org_CCC'; ORG.k8 = 'org_CCC';
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, calls: kurz(calls) }));`);
  pruefe('5 Gruppe «7,8»: k8 wird übersprungen, solange k7 am Limit ist (8 statt 10 Versuche)', [t.out?.n, t.out?.calls, /widersprechen/.test(t.stderr)], [8, ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-20b:k7', 'gpt-oss-120b:k1', 'gpt-oss-120b:k3', 'gpt-oss-120b:k7', 'qwen3.8-27b:k1', 'qwen3.8-27b:k7'], false]);
  // Eine FALSCH erklärte Gruppe («7,8», obwohl k7/k8 zwei Konten sind) kostet nur Kapazität: k8 wird nie gefragt, solange k7 am Limit ist, also gibt es nichts zu widerlegen (kein Absturz, keine
  // Meldung). Darum gilt: GROQ_ORG_GRUPPEN nur für Plätze eintragen, die nachweislich ein Konto teilen — oder gar nicht (der Code lernt es aus dem ersten 429-Text).
  const w = lauf({ ...K5, GROQ_API_KEY7: 'k7', GROQ_API_KEY_8: 'k8', GROQ_ORG_GRUPPEN: '1,2,4,5|3|7,8' }, KOPF + `
ORG.k7 = 'org_CCC'; ORG.k8 = 'org_DDD';
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, k8: kurz(calls).filter(c => c.endsWith(':k8')) }));`);
  pruefe('5 falsch erklärte Gruppe «7,8»: k8 bleibt ungefragt, kein Absturz', [w.out?.n, w.out?.k8], [8, []]);
  const l = lauf({ ...K5, GROQ_API_KEY7: 'k7', GROQ_API_KEY_8: 'k8' }, KOPF + `
ORG.k7 = 'org_CCC'; ORG.k8 = 'org_DDD';
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, k8: kurz(calls).filter(c => c.endsWith(':k8')) }));`);
  pruefe('5 ohne Erklärung lernt der Code beide Konten (k7 ≠ k8): k8 wird gefragt (elf Versuche)', [l.out?.n, l.out?.k8.length > 0], [11, true]);
}
// ── 6) Reserve-Platz wählbar: GROQ_RESERVE_SCHLUESSEL=7 sperrt qwen NUR für Platz 7 (Platz 3 ist dann frei) ──────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'k6', GROQ_API_KEY7: 'k7', GROQ_RESERVE_SCHLUESSEL: '7' }, KOPF + `
ORG.k6 = 'org_CCC'; ORG.k7 = 'org_DDD';
await m.groqText('x');
console.log(JSON.stringify({ qwen: kurz(calls).filter(c => c.startsWith('qwen')) }));`);
  pruefe('6 Reserve Platz 7: qwen fragt k1, k3, k6 — nie k7', t.out?.qwen, ['qwen3.8-27b:k1', 'qwen3.8-27b:k3', 'qwen3.8-27b:k6']);
}
// ── 7) derselbe Schlüsseltext auf zwei Plätzen zählt einmal; Plätze 20 ja, 21 nur über EXTRA ─────────────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'k1' }, KOPF + `await m.groqText('x'); console.log(JSON.stringify({ n: calls.length }));`);
  pruefe('7 Duplikat auf Platz 6: weiter 5 Versuche', t.out?.n, 5);
  // Ohne Organisation im 429-Text kann der Code zwei gleiche Schlüssel nicht über die Organisation zusammenführen — nur die Entdopplung verhindert den zweiten Versuch.
  const v = lauf({ ...K5, GROQ_API_KEY7: 'k7', GROQ_API_KEYS_EXTRA: 'k7' }, KOPF + `
plan = (model, key) => key === 'k7' ? { status: 429, hdr: { 'retry-after': '864' }, text: 'Rate limit reached for model ' + model + ' on tokens per day (TPD): Limit 200000, Used 200000.' } : sperr(model, key);
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, k7: kurz(calls).filter(c => c.endsWith(':k7')) }));`);
  pruefe('7 gleicher Schlüssel auf Platz 7 und in EXTRA, 429-Text ohne Organisation: je Modell ein Versuch (8 statt 11)', [v.out?.n, v.out?.k7], [8, ['gpt-oss-20b:k7', 'gpt-oss-120b:k7', 'qwen3.8-27b:k7']]);
  const u = lauf({ ...K5, GROQ_API_KEY20: 'k20', GROQ_API_KEY21: 'k21' }, KOPF + `
ORG.k20 = 'org_T';
plan = (model, key) => key === 'k20' ? ok() : sperr(model, key);
const r = await m.groqText('x');
console.log(JSON.stringify({ t: r && r.title, calls: kurz(calls).filter(c => c.endsWith('k20') || c.endsWith('k21')) }));`);
  pruefe('7 Platz 20 wird benutzt, GROQ_API_KEY21 (ohne EXTRA) nie', [u.out?.t, u.out?.calls], ['Gepolsterte Jacke', ['gpt-oss-20b:k20']]);
}
// ── 8) Schlüssel gelangen nie in die Ausgabe ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'k6-GEHEIM-ZUSATZ', GROQ_API_KEYS_EXTRA: 'k7-GEHEIM-EXTRA' }, KOPF + `
ORG['k6-GEHEIM-ZUSATZ'] = 'org_CCC'; ORG['k7-GEHEIM-EXTRA'] = 'org_DDD';
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length }));`);
  pruefe('8 Zusatzschlüssel stehen nicht in stdout/stderr', [t.out?.n, t.geheim], [11, false]);
}
// ── 9) ohne Zusatzschlüssel bleibt alles wie zuvor ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5 }, KOPF + `await m.groqText('x'); console.log(JSON.stringify({ n: calls.length, calls: kurz(calls) }));`);
  pruefe('9 nur fünf Schlüssel: 5 Versuche (20b k1,k3 · 120b k1,k3 · qwen k1)', [t.out?.n, t.out?.calls], [5, ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-120b:k1', 'gpt-oss-120b:k3', 'qwen3.8-27b:k1']]);
}

// ── 10) Konten-Karte wird beim Laden gelesen: die Organisation der Zusatzschlüssel ist sofort bekannt (Test 3 kostete dort 9 Versuche, hier 8) ──────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'k6', GROQ_API_KEY7: 'k7' }, KOPF + `
ORG.k6 = 'org_EEE'; ORG.k7 = 'org_EEE';
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, calls: kurz(calls) }));`, { karte: { k6: 'org_EEE', k7: 'org_EEE' } });
  pruefe('10 Karte: k7 (= Konto von k6) wird nie gefragt — 8 Versuche statt 9', [t.out?.n, t.out?.calls.filter(c => c.endsWith(':k7'))], [8, []]);
}
// ── 11) Lernen schreibt in die Karte: nur Kennungen und Organisationen, nie ein Schlüssel; zweiter Lauf liest sie ──────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'k6-GEHEIM-SECHS', GROQ_API_KEY7: 'k7-GEHEIM-SIEBEN' }, KOPF + `
ORG['k6-GEHEIM-SECHS'] = 'org_EEE'; ORG['k7-GEHEIM-SIEBEN'] = 'org_EEE';
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length }));`);
  let k = {}; try { k = JSON.parse(t.karteDatei); } catch {}
  pruefe('11 Karte nach dem Lauf: Kennungen von k1, k3, k6, k7 mit ihren Organisationen', [k.orgs?.[kennung('k1')], k.orgs?.[kennung('k3')], k.orgs?.[kennung('k6-GEHEIM-SECHS')], k.orgs?.[kennung('k7-GEHEIM-SIEBEN')]], ['org_AAA', 'org_BBB', 'org_EEE', 'org_EEE']);
  pruefe('11 Karte enthält keinen Schlüsseltext, Ausgabe auch nicht', [/GEHEIM|k6|k7/.test(t.karteDatei), t.geheim], [false, false]);
}
// ── 12) Karte widerspricht der Vorgabe (Schlüssel 2 liegt in einem anderen Konto — z. B. nach einem Schlüsseltausch): Vorgabe fällt beim Start, Schlüssel 2 wird gefragt ──────────────────────────
{
  const t = lauf({ ...K5 }, KOPF + `
ORG.k2 = 'org_OTHER';
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, k2: kurz(calls).filter(c => c.endsWith(':k2')) }));`, { karte: { k1: 'org_AAA', k2: 'org_OTHER' } });
  pruefe('12 Karte widerlegt Vorgabe 1,2,4,5: Warnung, k2 wird gefragt (3 Modelle ⇒ 2 Aufrufe: 20b, 120b … plus qwen)', [/widersprechen/.test(t.stderr), t.out?.k2.length], [true, 3]);
  const o = lauf({ ...K5 }, KOPF + `
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, k2: kurz(calls).filter(c => c.endsWith(':k2')) }));`, { karte: { k1: 'org_AAA', k2: 'org_AAA' } });
  pruefe('12 Karte bestätigt die Vorgabe (k1 und k2 gleiches Konto): keine Warnung, k2 ungefragt', [/widersprechen/.test(o.stderr), o.out?.k2.length], [false, 0]);
  // Ohne ein einziges 429 (der erste Schlüssel liefert gleich): die Widerlegung muss schon beim Laden auffallen, nicht erst nach dem ersten Limit
  const f = lauf({ ...K5 }, KOPF + `
ORG.k2 = 'org_OTHER';
plan = () => ok();
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length }));`, { karte: { k1: 'org_AAA', k2: 'org_OTHER' } });
  pruefe('12 Widerlegung der Vorgabe fällt beim Laden auf — auch ohne 429 (1 Versuch, Warnung)', [f.out?.n, /widersprechen/.test(f.stderr)], [1, true]);
}
// ── 13) kaputte oder unsinnige Karte wird ignoriert (kein Absturz, Verhalten wie ohne Karte) ────────────────────────────────────────────────────────────────────────────────────────────────────
{
  const dir = path.join(TMP, 'kaputt'); fs.mkdirSync(dir);
  // Mit der Müll-Organisation «kein-org» für k6 UND k7 (zwei verschiedene Konten) würfe eine Karte ohne Prüfung beide zusammen und k7 bliebe ungefragt
  for (const [name, inhalt] of [['kein JSON', '{{{ nicht json'], ['Müll-Einträge', JSON.stringify({ orgs: { [kennung('k6')]: 'kein-org', [kennung('k7')]: 'kein-org', zzzzzz: 'org_ABC', [kennung('k1')]: 123 }, ungueltig: { [kennung('k3')]: 'x' } })], ['leere Datei', '']]) {
    const f = path.join(dir, 'k.json'); fs.writeFileSync(f, inhalt);
    const t = lauf({ ...K5, GROQ_API_KEY6: 'k6', GROQ_API_KEY7: 'k7', GROQ_ORG_DATEI: f }, KOPF + `
ORG.k6 = 'org_EEE'; ORG.k7 = 'org_FFF';
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, k7: kurz(calls).filter(c => c.endsWith(':k7')).length }));`);
    pruefe(`13 Karte «${name}»: wie ohne Karte (11 Versuche, k7 in drei Modellen gefragt)`, [t.out?.n, t.out?.k7], [11, 3]);
  }
}
// ── 14) Attrappen-Schutz: fetch ersetzt und Karte NICHT umgelenkt → die echte Karte wird nie geschrieben ─────────────────────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_ORG_DATEI: '' }, KOPF + `
await m.groqText('x');
console.log(JSON.stringify({ geschrieben: SCHREIB }));`, { vorab: `
const SCHREIB = [];
for (const fn of ['writeFileSync', 'renameSync']) { const orig = fs[fn]; fs[fn] = (...a) => { if (/groq_org_karte/.test(String(a[0]) + String(a[1] ?? ''))) SCHREIB.push(fn); return orig(...a); }; }
globalThis.SCHREIB = SCHREIB;` });
  pruefe('14 ohne Umlenkung kein Schreiben in /tmp/groq_org_karte.json', t.out?.geschrieben ?? null, []);
}

// ── 15) Lib groq_org_karte.mjs (im Prozess, aus dem Ordner des geprüften Moduls): Lesen filtert, Mischen ist atomar, nur bei Änderung, Modus 600 ─────────────────────────────────────────────
{
  const lib = await import(pathToFileURL(path.join(path.dirname(process.env.GROQ_TEXT_MOD || QUELLE), 'lib', 'groq_org_karte.mjs')).href);
  const f = path.join(TMP, 'unit.json');
  fs.writeFileSync(f, JSON.stringify({ orgs: { zzzzzz: 'org_ABC123', abcdef: 'org_GOOD1', '123456': 'kein-org', abc: 'org_X' }, ungueltig: { abcdef: 5, '1234567': 7, xyzxyz: 'x' }, geprueft: { abcdef: -3, fedcba: 9 } }));
  const k = lib.karteLesen(f);
  pruefe('15 karteLesen: nur sechsstellige Hex-Kennungen mit org_-ID; Müll fällt weg', [k.orgs, k.ungueltig, k.geprueft], [{ abcdef: 'org_GOOD1' }, { abcdef: 5 }, { fedcba: 9 }]);
  const g = path.join(TMP, 'misch.json');
  const a = lib.karteMischen(g, { orgs: { '0a1b2c': 'org_AAA111', 'XYZXYZ': 'org_NO', '3d4e5f': 'kein' }, ungueltig: { '0a1b2c': 1000 } }, 1000);
  const modus = fs.statSync(g).mode & 0o777, reste = fs.readdirSync(TMP).filter(x => x.startsWith('misch.json.'));
  pruefe('15 karteMischen: nimmt nur Gültiges, Stand gesetzt, Modus 600, keine Temp-Reste', [a.orgs, a.ungueltig, a.stand, modus.toString(8), reste], [{ '0a1b2c': 'org_AAA111' }, { '0a1b2c': 1000 }, 1000, '600', []]);
  const b = lib.karteMischen(g, { orgs: { '0a1b2c': 'org_AAA111' } }, 2000);
  pruefe('15 karteMischen: gleiche Angabe schreibt nicht neu (Stand bleibt 1000)', b.stand, 1000);
  const c = lib.karteMischen(g, { gueltig: ['0a1b2c'], orgs: { '0a1b2c': 'org_BBB222' } }, 3000);
  pruefe('15 karteMischen: gültig streicht «ungültig», neue Organisation ersetzt die alte', [c.ungueltig, c.orgs['0a1b2c'], c.stand], [{}, 'org_BBB222', 3000]);
  pruefe('15 Organisation aus 413-/429-Text lesen', [lib.orgAusText("Request too large for model `x` in organization `org_01abcXYZ` service tier"), lib.orgAusText('nichts')], ['org_01abcXYZ', null]);
}

console.log(fehler ? `❌ ${fehler} von ${n} Prüfungen fehlgeschlagen` : `✅ groq_text_schluessel: ${n}/${n} Prüfungen ok`);
fs.rmSync(TMP, { recursive: true, force: true });
process.exit(fehler ? 1 : 0);
