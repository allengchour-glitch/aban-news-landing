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
    // Gegenlesung 06.12.2026
    ['Zusatzplätze 6–20 ohne gsk_-Filter', "for (let i = 5; i < 20; i++) if (PLAETZE[i] && !GSK_RE.test(PLAETZE[i])) { PLAETZE[i] = ''; verworfen++; }", ''],
    ['EXTRA-Liste ohne gsk_-Filter', 'for (const k of PLAETZE.splice(20)) { if (GSK_RE.test(k)) PLAETZE.push(k); else verworfen++; }', 'for (const k of PLAETZE.splice(20)) { PLAETZE.push(k); }'],
    ['Reserve-Warnung fehlt', 'if (RESERVE_LEER) console.warn(', 'if (false) console.warn('],
    ['Gruppenname trotz bekannter Organisation (K2)', 'for (const [k2, g2] of ORG_VORGABE) if (g2 === g) { const o = orgGelernt.get(k2); if (o) return o; }', ''],
    ['Konto-Fehler (organization_restricted) zählt nicht als Ausfall (K1)', "if (KONTO_CODE_RE.test(code)) { if (/organization_restricted|invalid_api_key/i.test(code)) ungueltigMelden(key); ausfall++; ausfallMelden(r.status, code); }", 'if (false) { }'],
    ['429 ohne Limit-Text zählt nicht als Ausfall (K1)', "else if (text.trim() && !minutenGrenze(text)) { ausfall++; ausfallMelden(429, 'ohne Limit-Text'); }", ''],
    ['403 meldet den Schlüssel ungültig', 'if (r.status === 401) ungueltigMelden(key);', 'ungueltigMelden(key);'],
    ['Ungültig-Meldung schreibt nicht in die Karte', "try { karteMischen(ORG_KARTE_DATEI, { ungueltig: { [sid(key)]: Date.now() } }); } catch { /* die Karte ist Beiwerk */ }", ''],
    ['Folgezähler macht nie «ausgefallen»', 'const UNKLAR_BIS_TOT = 3, TOT_SEK = 600;', 'const UNKLAR_BIS_TOT = 99999, TOT_SEK = 600;'],
    ['Erfolg setzt den Folgezähler nicht zurück', 'folgeFehler.delete(key); return o;', 'return o;'],
    ['tote Schlüssel zählen nicht zum Merker', 'if (versuche + uebersprungenTag + uebersprungenTot > 0 &&', 'if (versuche + uebersprungenTag > 0 &&'],
    ['tote Schlüssel fehlen in der Vorschau kontingentFrei()', '&& !reserveVoll(model, key) && !schluesselTot(key)) return false; }', '&& !reserveVoll(model, key)) return false; }'],
    ['Folgezähler zählt auch Konto-Fehler/Limits mit', 'if (e.n > 0 && e.u === e.n) {', 'if (e.n > 0) {'],
    // Gegenlesung 06.12.2026 (Werkzeug und Tests): Kennungs-Formel, Plätze, Gruppen, 413, Kartenpfad
    ['Kennung hat eine zweite Formel-Kopie (sid)', 'const sid = schluesselKennung;', "const sid = (key) => crypto.createHash('sha1').update(String(key)).digest('hex').slice(0, 6);"],
    ['schluesselPlaetze ohne Entdopplung', 'if (k && !gesehen.has(k)) { gesehen.add(k); aus.push({ platz: i + 1, key: k }); }', 'if (k) { gesehen.add(k); aus.push({ platz: i + 1, key: k }); }'],
    ['schluesselPlaetze zählt 0-basiert', 'aus.push({ platz: i + 1, key: k })', 'aus.push({ platz: i, key: k })'],
    ['vorgabeGruppe liefert nie eine Gruppe', 'export const vorgabeGruppe = (key) => ORG_VORGABE.get(key) || null;', 'export const vorgabeGruppe = (key) => null;'],
    ['413 zählt als ungeklärter Fehler', 'if (r.status === 413) continue;      // Anfrage zu gross', '      // Anfrage zu gross'],
    ['Kartenpfad ohne GROQ_TMP_DIR', "(process.env.GROQ_TMP_DIR || '/tmp') + '/groq_org_karte.json'", "'/tmp/groq_org_karte.json'"],
  ];
  let erkannt = 0;
  const nur = (process.argv.find(a => a.startsWith('--nur=')) || '').slice(6);
  for (const [name, von, nach, libDatei] of MUT) {
    if (nur && !name.includes(nur)) continue;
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
  const soll = nur ? MUT.filter(m => m[0].includes(nur)).length : MUT.length;
  console.log(`Mutationsprobe: ${erkannt}/${soll} erkannt`);
  process.exit(erkannt === soll ? 0 : 1);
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
// Kurzname → Schlüsseltext der Umgebung: Plätze 1–5 unverändert («k1»), Zusatzplätze 6+ und EXTRA im echten Format («gsk_k6»)
const voll = (k) => (Number((/^k(\d+)/.exec(k) || [])[1]) >= 6 ? 'gsk_' + k : k);
// lauf(env, code, { vorab, karte }): vorab = Code VOR dem Laden des Moduls (z. B. fs-Spione), karte = { Schlüsseltext: Organisation } wird als Konten-Karte vorgelegt (Kennungen, nie Schlüssel).
// Gibt auch die Karte NACH dem Lauf zurück (karteDatei: Rohtext). Die Karte liegt im Wegwerf-Ordner (GROQ_ORG_DATEI), nie unter /tmp.
function lauf(env, code, { vorab = '', karte = null } = {}) {
  const dir = path.join(TMP, 'f' + (++nr)); fs.mkdirSync(dir);
  const kd = path.join(dir, 'karte.json');
  if (karte) fs.writeFileSync(kd, JSON.stringify({ orgs: Object.fromEntries(Object.entries(karte).map(([k, o]) => [kennung(voll(k)), o])) }));
  const e = { PATH: process.env.PATH || '', HOME: process.env.HOME || '', BILD_FRAGE: '0', GROQ_TPD_DATEI: path.join(dir, 'tpd.json'), GROQ_KONTINGENT_DATEI: path.join(dir, 'kont.json'), GROQ_ORG_DATEI: kd, GROQ_TMP_DIR: dir,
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
  const model = JSON.parse(opt.body).model, key = String(opt.headers.Authorization).replace('Bearer ', '').replace(/^gsk_/, '');      // Zusatzplätze 6+ und EXTRA tragen das echte Format gsk_… (SEC-7); die Fälle rechnen mit den Kurznamen k6, k7 …
  calls.push([model, key]);
  const p = plan(model, key), hdr = p.hdr || {};
  return { status: p.status, headers: { get: (nm) => hdr[nm.toLowerCase()] ?? null }, text: async () => p.text ?? '', json: async () => p.json ?? {} };
};
const kurz = (cs) => cs.map(([mo, k]) => mo.split('/')[1] + ':' + k);
`;

// ── 1) Zusatzschlüssel 6 wird benutzt, wenn die Organisationen davor am Tageslimit sind ───────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'gsk_k6' }, KOPF + `
ORG.k6 = 'org_CCC';
plan = (model, key) => key === 'k6' ? ok() : sperr(model, key);
const r = await m.groqText('x');
console.log(JSON.stringify({ t: r && r.title, calls: kurz(calls) }));`);
  pruefe('1 Schlüssel 6 liefert den Text, k2/k4/k5 (gleiche Organisation wie k1) werden übersprungen', [t.out?.t, t.out?.calls], ['Gepolsterte Jacke', ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-20b:k6']]);
}
// ── 2) vier Organisationen, alles am Tageslimit: je Modell ein Versuch je Organisation (qwen ohne den Reserve-Platz 3) ────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'gsk_k6', GROQ_API_KEY7: 'gsk_k7' }, KOPF + `
ORG.k6 = 'org_CCC'; ORG.k7 = 'org_DDD';
const r = await m.groqText('x');
console.log(JSON.stringify({ r, n: calls.length, calls: kurz(calls) }));`);
  pruefe('2 elf Versuche statt fünfzehn: 20b k1,k3,k6,k7 · 120b k1,k3,k6,k7 · qwen k1,k6,k7', [t.out?.r, t.out?.n, t.out?.calls], [null, 11, ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-20b:k6', 'gpt-oss-20b:k7', 'gpt-oss-120b:k1', 'gpt-oss-120b:k3', 'gpt-oss-120b:k6', 'gpt-oss-120b:k7', 'qwen3.8-27b:k1', 'qwen3.8-27b:k6', 'qwen3.8-27b:k7']]);
}
// ── 3) zwei Zusatzschlüssel desselben Kontos: der zweite kostet nur einen Versuch auf dem ersten Modell, danach gilt EIN Kontingent ─────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'gsk_k6', GROQ_API_KEY7: 'gsk_k7' }, KOPF + `
ORG.k6 = 'org_EEE'; ORG.k7 = 'org_EEE';
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, calls: kurz(calls) }));`);
  pruefe('3 neun Versuche: 20b k1,k3,k6,k7 · 120b k1,k3,k6 (k7 gelernt: gleiche Organisation) · qwen k1,k6', [t.out?.n, t.out?.calls], [9, ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-20b:k6', 'gpt-oss-20b:k7', 'gpt-oss-120b:k1', 'gpt-oss-120b:k3', 'gpt-oss-120b:k6', 'qwen3.8-27b:k1', 'qwen3.8-27b:k6']]);
}
// ── 4) GROQ_API_KEYS_EXTRA: Komma, Semikolon, Leerzeichen, Zeilenumbruch; ein Duplikat von Platz 1 zählt einmal; Plätze über 20 gibt es nur hier ─────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY: 'gsk_k1', GROQ_API_KEYS_EXTRA: 'gsk_k6, gsk_k7;gsk_k8\ngsk_k9 gsk_k1' }, KOPF + `
ORG.k6 = 'org_C'; ORG.k7 = 'org_D'; ORG.k8 = 'org_E'; ORG.k9 = 'org_F';
plan = (model, key) => key === 'k9' ? ok() : sperr(model, key);
const r = await m.groqText('x');
console.log(JSON.stringify({ t: r && r.title, calls: kurz(calls) }));`);
  pruefe('4 EXTRA-Liste: k6…k9 werden der Reihe nach probiert, k1 nur einmal', [t.out?.t, t.out?.calls], ['Gepolsterte Jacke', ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-20b:k6', 'gpt-oss-20b:k7', 'gpt-oss-20b:k8', 'gpt-oss-20b:k9']]);
}
// ── 5) Platz = Zahl der Variable (7 ohne 6), Alias GROQ_API_KEY_8, GROQ_ORG_GRUPPEN nennt Plätze über 5 ────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY7: 'gsk_k7', GROQ_API_KEY_8: 'gsk_k8', GROQ_ORG_GRUPPEN: '1,2,4,5|3|7,8' }, KOPF + `
ORG.k7 = 'org_CCC'; ORG.k8 = 'org_CCC';
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, calls: kurz(calls) }));`);
  pruefe('5 Gruppe «7,8»: k8 wird übersprungen, solange k7 am Limit ist (8 statt 10 Versuche)', [t.out?.n, t.out?.calls, /widersprechen/.test(t.stderr)], [8, ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-20b:k7', 'gpt-oss-120b:k1', 'gpt-oss-120b:k3', 'gpt-oss-120b:k7', 'qwen3.8-27b:k1', 'qwen3.8-27b:k7'], false]);
  // Eine FALSCH erklärte Gruppe («7,8», obwohl k7/k8 zwei Konten sind) kostet nur Kapazität: k8 wird nie gefragt, solange k7 am Limit ist, also gibt es nichts zu widerlegen (kein Absturz, keine
  // Meldung). Darum gilt: GROQ_ORG_GRUPPEN nur für Plätze eintragen, die nachweislich ein Konto teilen — oder gar nicht (der Code lernt es aus dem ersten 429-Text).
  const w = lauf({ ...K5, GROQ_API_KEY7: 'gsk_k7', GROQ_API_KEY_8: 'gsk_k8', GROQ_ORG_GRUPPEN: '1,2,4,5|3|7,8' }, KOPF + `
ORG.k7 = 'org_CCC'; ORG.k8 = 'org_DDD';
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, k8: kurz(calls).filter(c => c.endsWith(':k8')) }));`);
  pruefe('5 falsch erklärte Gruppe «7,8»: k8 bleibt ungefragt, kein Absturz', [w.out?.n, w.out?.k8], [8, []]);
  const l = lauf({ ...K5, GROQ_API_KEY7: 'gsk_k7', GROQ_API_KEY_8: 'gsk_k8' }, KOPF + `
ORG.k7 = 'org_CCC'; ORG.k8 = 'org_DDD';
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, k8: kurz(calls).filter(c => c.endsWith(':k8')) }));`);
  pruefe('5 ohne Erklärung lernt der Code beide Konten (k7 ≠ k8): k8 wird gefragt (elf Versuche)', [l.out?.n, l.out?.k8.length > 0], [11, true]);
}
// ── 6) Reserve-Platz wählbar: GROQ_RESERVE_SCHLUESSEL=7 sperrt qwen NUR für Platz 7 (Platz 3 ist dann frei) ──────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'gsk_k6', GROQ_API_KEY7: 'gsk_k7', GROQ_RESERVE_SCHLUESSEL: '7' }, KOPF + `
ORG.k6 = 'org_CCC'; ORG.k7 = 'org_DDD';
await m.groqText('x');
console.log(JSON.stringify({ qwen: kurz(calls).filter(c => c.startsWith('qwen')) }));`);
  pruefe('6 Reserve Platz 7: qwen fragt k1, k3, k6 — nie k7', t.out?.qwen, ['qwen3.8-27b:k1', 'qwen3.8-27b:k3', 'qwen3.8-27b:k6']);
}
// ── 7) derselbe Schlüsseltext auf zwei Plätzen zählt einmal; Plätze 20 ja, 21 nur über EXTRA ─────────────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY: 'gsk_k1', GROQ_API_KEY6: 'gsk_k1' }, KOPF + `await m.groqText('x'); console.log(JSON.stringify({ n: calls.length }));`);
  pruefe('7 Duplikat auf Platz 6: weiter 5 Versuche', t.out?.n, 5);
  // Ohne Organisation im 429-Text kann der Code zwei gleiche Schlüssel nicht über die Organisation zusammenführen — nur die Entdopplung verhindert den zweiten Versuch.
  const v = lauf({ ...K5, GROQ_API_KEY7: 'gsk_k7', GROQ_API_KEYS_EXTRA: 'gsk_k7' }, KOPF + `
plan = (model, key) => key === 'k7' ? { status: 429, hdr: { 'retry-after': '864' }, text: 'Rate limit reached for model ' + model + ' on tokens per day (TPD): Limit 200000, Used 200000.' } : sperr(model, key);
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, k7: kurz(calls).filter(c => c.endsWith(':k7')) }));`);
  pruefe('7 gleicher Schlüssel auf Platz 7 und in EXTRA, 429-Text ohne Organisation: je Modell ein Versuch (8 statt 11)', [v.out?.n, v.out?.k7], [8, ['gpt-oss-20b:k7', 'gpt-oss-120b:k7', 'qwen3.8-27b:k7']]);
  const u = lauf({ ...K5, GROQ_API_KEY20: 'gsk_k20', GROQ_API_KEY21: 'gsk_k21' }, KOPF + `
ORG.k20 = 'org_T';
plan = (model, key) => key === 'k20' ? ok() : sperr(model, key);
const r = await m.groqText('x');
console.log(JSON.stringify({ t: r && r.title, calls: kurz(calls).filter(c => c.endsWith('k20') || c.endsWith('k21')) }));`);
  pruefe('7 Platz 20 wird benutzt, GROQ_API_KEY21 (ohne EXTRA) nie', [u.out?.t, u.out?.calls], ['Gepolsterte Jacke', ['gpt-oss-20b:k20']]);
}
// ── 8) Schlüssel gelangen nie in die Ausgabe ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'gsk_k6GEHEIMZUSATZ', GROQ_API_KEYS_EXTRA: 'gsk_k7GEHEIMEXTRA' }, KOPF + `
ORG['k6GEHEIMZUSATZ'] = 'org_CCC'; ORG['k7GEHEIMEXTRA'] = 'org_DDD';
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
  const t = lauf({ ...K5, GROQ_API_KEY6: 'gsk_k6', GROQ_API_KEY7: 'gsk_k7' }, KOPF + `
ORG.k6 = 'org_EEE'; ORG.k7 = 'org_EEE';
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length, calls: kurz(calls) }));`, { karte: { k6: 'org_EEE', k7: 'org_EEE' } });
  pruefe('10 Karte: k7 (= Konto von k6) wird nie gefragt — 8 Versuche statt 9', [t.out?.n, t.out?.calls.filter(c => c.endsWith(':k7'))], [8, []]);
}
// ── 11) Lernen schreibt in die Karte: nur Kennungen und Organisationen, nie ein Schlüssel; zweiter Lauf liest sie ──────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'gsk_k6GEHEIMSECHS', GROQ_API_KEY7: 'gsk_k7GEHEIMSIEBEN' }, KOPF + `
ORG['k6GEHEIMSECHS'] = 'org_EEE'; ORG['k7GEHEIMSIEBEN'] = 'org_EEE';
await m.groqText('x');
console.log(JSON.stringify({ n: calls.length }));`);
  let k = {}; try { k = JSON.parse(t.karteDatei); } catch {}
  pruefe('11 Karte nach dem Lauf: Kennungen von k1, k3, k6, k7 mit ihren Organisationen', [k.orgs?.[kennung('k1')], k.orgs?.[kennung('k3')], k.orgs?.[kennung('gsk_k6GEHEIMSECHS')], k.orgs?.[kennung('gsk_k7GEHEIMSIEBEN')]], ['org_AAA', 'org_BBB', 'org_EEE', 'org_EEE']);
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
  for (const [name, inhalt] of [['kein JSON', '{{{ nicht json'], ['Müll-Einträge', JSON.stringify({ orgs: { [kennung('gsk_k6')]: 'kein-org', [kennung('gsk_k7')]: 'kein-org', zzzzzz: 'org_ABC', [kennung('k1')]: 123 }, ungueltig: { [kennung('k3')]: 'x' } })], ['leere Datei', '']]) {
    const f = path.join(dir, 'k.json'); fs.writeFileSync(f, inhalt);
    const t = lauf({ ...K5, GROQ_API_KEY6: 'gsk_k6', GROQ_API_KEY7: 'gsk_k7', GROQ_ORG_DATEI: f }, KOPF + `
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

// ── 16) Gegenlesung K1/SEC-2 (06.12.2026): dauerhafte Fehler eines EINZELNEN Schlüssels dürfen nicht still CJ-Punkte kosten ───────────────────────────────────────────────────────────────────
// Vorher zählten nur 429-Tageslimit, 401/403/404 und 5xx: ein «400 organization_restricted» (gesperrte Organisation) oder ein 429 ohne Limit-Text («spend limit») setzte nie einen Merker — kontingentFrei() blieb true.
{
  const nur6 = (antwort) => `plan = (model, key) => key === 'k6' ? ${antwort} : sperr(model, key);`;
  const fall = (antwort) => lauf({ ...K5, GROQ_API_KEY6: 'gsk_k6' }, KOPF + `
${nur6(antwort)}
const r = await m.groqText('x', { runde: 2 });
console.log(JSON.stringify({ r, frei: m.kontingentFrei(), tpd: fs.existsSync(process.env.GROQ_TPD_DATEI) }));`);
  const a = fall(`{ status: 400, hdr: {}, text: '', json: { error: { code: 'organization_restricted', message: 'x' } } }`);
  pruefe('16a 400 «organization_restricted» auf k6, alle anderen am Tageslimit: Merker gesetzt, nicht mehr frei', [a.out?.r, a.out?.tpd, a.out?.frei], [null, true, false]);
  let ka = {}; try { ka = JSON.parse(a.karteDatei); } catch {}
  pruefe('16a … und k6 steht in der Karte als ungültig/gesperrt (nur Kennung)', [kennung('gsk_k6') in (ka.ungueltig || {}), /gsk_k6/.test(a.karteDatei)], [true, false]);
  const b = fall(`{ status: 429, hdr: { 'retry-after': '30' }, text: 'Your organization has exceeded its spend limit.', json: {} }`);
  pruefe('16b 429 ohne Limit-Text («spend limit») auf k6: Ausfall statt Minuten-Wartezeit → Merker gesetzt, nicht mehr frei', [b.out?.r, b.out?.tpd, b.out?.frei], [null, true, false]);
  const c = fall(`{ status: 429, hdr: { 'retry-after': '3' }, text: 'Rate limit reached for model x in organization org_CCC on tokens per minute (TPM): Limit 8000.', json: {} }`);
  pruefe('16c Minutengrenze (TPM) auf k6: KEIN Ausfall — kein Merker (Warten hilft)', [c.out?.tpd], [false]);
  const d = fall(`{ status: 401, hdr: {}, text: '', json: { error: { code: 'invalid_api_key' } } }`);
  let kd = {}; try { kd = JSON.parse(d.karteDatei); } catch {}
  pruefe('16d 401 auf k6: Merker (wie bisher) und Karte meldet den Schlüssel ungültig', [d.out?.tpd, kennung('gsk_k6') in (kd.ungueltig || {})], [true, true]);
  const e = fall(`{ status: 403, hdr: {}, text: '', json: {} }`);
  let ke = {}; try { ke = JSON.parse(e.karteDatei); } catch {}
  pruefe('16e 403 auf k6: Ausfall (Merker), aber KEINE Ungültig-Meldung (403 kommt auch von Schutzdiensten, träfe alle Schlüssel)', [e.out?.tpd, kennung('gsk_k6') in (ke.ungueltig || {})], [true, false]);
}
// ── 17) Unbekannter Dauerfehler (kein bekannter Code): erst die WIEDERHOLUNG macht ihn zum Ausfall — drei Produkte in Folge, Erfolg setzt den Zähler zurück ─────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'gsk_k6' }, KOPF + `
ORG.k6 = 'org_CCC';
const komisch = { status: 400, hdr: {}, text: '', json: { error: { code: 'weird_new_error', message: 'unbekannt' } } };
plan = (model, key) => key === 'k6' ? komisch : sperr(model, key);
const spur = [], k6 = () => calls.filter(c => c[1] === 'k6').length;
for (let i = 1; i <= 3; i++) { await m.groqText('x', { runde: 2 }); spur.push({ i, merker: fs.existsSync(process.env.GROQ_TPD_DATEI), k6: k6() }); }
const frei3 = m.kontingentFrei();
const vor = k6(); await m.groqText('x', { runde: 2 });
console.log(JSON.stringify({ spur, frei3, k6Neu: k6() - vor, merker4: fs.existsSync(process.env.GROQ_TPD_DATEI), frei4: m.kontingentFrei() }));`);
  pruefe('17 Produkte 1–3: k6 wird gefragt (je 3 Modelle), KEIN Merker (eine Anfrage-Eigenheit setzt keinen)', t.out?.spur?.map(x => [x.merker, x.k6]), [[false, 3], [false, 6], [false, 9]]);
  pruefe('17 nach drei Produkten in Folge gilt k6 als ausgefallen: kontingentFrei() = false (alle Paare gesperrt oder tot)', t.out?.frei3, false);
  pruefe('17 Produkt 4: k6 wird nicht mehr gefragt, Merker gesetzt, nicht mehr frei', [t.out?.k6Neu, t.out?.merker4, t.out?.frei4], [0, true, false]);
  // Erfolg dazwischen setzt den Zähler zurück: nach dem Erfolg braucht es wieder drei ungeklärte Produkte
  const u = lauf({ ...K5, GROQ_API_KEY6: 'gsk_k6' }, KOPF + `
ORG.k6 = 'org_CCC';
const komisch = { status: 400, hdr: {}, text: '', json: { error: { code: 'weird_new_error' } } };
let ruf = 0;
plan = (model, key) => key === 'k6' ? (ruf === 3 ? ok() : komisch) : sperr(model, key);
const k6 = () => calls.filter(c => c[1] === 'k6').length;
let letzte = 0;
for (ruf = 1; ruf <= 6; ruf++) { const vor = k6(); await m.groqText('x', { runde: 2 }); letzte = k6() - vor; }
console.log(JSON.stringify({ letzte, merker: fs.existsSync(process.env.GROQ_TPD_DATEI) }));`);
  pruefe('17 Erfolg bei Produkt 3 setzt den Zähler zurück: Produkt 6 fragt k6 noch (3 Anfragen), kein Merker', [u.out?.letzte, u.out?.merker], [3, false]);
  // Sind ALLE Schlüssel so ausgefallen (kein Tageslimit im Spiel), entscheidet allein die Zahl der toten Schlüssel über den Merker: ohne sie bliebe die Kette «frei» und die Importer zahlten weiter
  const alle = lauf({ ...K5 }, KOPF + `
plan = () => ({ status: 400, hdr: {}, text: '', json: { error: { code: 'weird_new_error' } } });
const spur = [];
for (let i = 1; i <= 3; i++) { await m.groqText('x', { runde: 2 }); spur.push(fs.existsSync(process.env.GROQ_TPD_DATEI)); }
const vor = calls.length; await m.groqText('x', { runde: 2 });
let mk = {}; try { mk = JSON.parse(fs.readFileSync(process.env.GROQ_TPD_DATEI, 'utf8')); } catch {}
console.log(JSON.stringify({ spur, neu: calls.length - vor, art: mk.art, frei: m.kontingentFrei() }));`);
  pruefe('17 alle Schlüssel mit ungeklärtem Dauerfehler: Produkte 1–3 ohne Merker, Produkt 4 fragt niemanden mehr und setzt den kurzen Ausfall-Merker (nicht mehr frei)', [alle.out?.spur, alle.out?.neu, alle.out?.art, alle.out?.frei], [[false, false, false], 0, 'ausfall', false]);
  // 503 ist ein BEKANNTER Ausfall (Merker-Weg), kein «ungeklärter» Fehler: k6 wird auch nach vier Produkten weiter gefragt (der Folgezähler zählt nur Ungeklärtes)
  const dienst = lauf({ ...K5, GROQ_API_KEY6: 'gsk_k6' }, KOPF + `
ORG.k6 = 'org_CCC';
plan = (model, key) => key === 'k6' ? { status: 503, hdr: {}, text: '', json: {} } : sperr(model, key);
const k6 = () => calls.filter(c => c[1] === 'k6').length;
for (let i = 1; i <= 4; i++) await m.groqText('x', { runde: 2 });
console.log(JSON.stringify({ k6: k6() }));`);
  pruefe('17 k6 antwortet 503 (bekannter Ausfall): nach vier Produkten 12 Anfragen — der Folgezähler macht daraus keinen toten Schlüssel', dienst.out?.k6, 12);
}
// ── 18) Gegenlesung K2: ein Zusatzschlüssel im Konto der Standardgruppe teilt Sperre UND Eimer (vorher «g0» gegen «org_…» = zwei Schlüssel für EIN Limit: 8 statt 5 Anfragen) ───────────────────────
{
  const KARTE6 = { k1: 'org_AAA', k2: 'org_AAA', k3: 'org_BBB', k4: 'org_AAA', k5: 'org_AAA', k6: 'org_AAA' };
  const a = lauf({ ...K5, GROQ_API_KEY6: 'gsk_k6' }, KOPF + `
ORG.k6 = 'org_AAA';
await m.groqText('x', { runde: 2 });
console.log(JSON.stringify({ n: calls.length, calls: kurz(calls) }));`, { karte: KARTE6 });
  pruefe('18a Karte kennt k6 im Konto von k1: 5 Anfragen (20b k1,k3 · 120b k1,k3 · qwen k1), k6 nie', [a.out?.n, a.out?.calls], [5, ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-120b:k1', 'gpt-oss-120b:k3', 'qwen3.8-27b:k1']]);
  const b = lauf({ ...K5, GROQ_API_KEY6: 'gsk_k6' }, KOPF + `
ORG.k6 = 'org_AAA';
await m.groqText('x', { runde: 2 });
console.log(JSON.stringify({ n: calls.length, calls: kurz(calls) }));`);
  pruefe('18b ohne Karte: k6 kostet EINEN Versuch (lernt das Konto im 429-Text), danach teilt er das Limit — 6 statt 8 Anfragen', [b.out?.n, b.out?.calls], [6, ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-20b:k6', 'gpt-oss-120b:k1', 'gpt-oss-120b:k3', 'qwen3.8-27b:k1']]);
  // Bulk-Reserve (20 %): k1 meldet «5 von 100 übrig» → alle Schlüssel DESSELBEN Kontos (auch k6) werden übersprungen, nicht nur die der Vorgabe-Gruppe
  const c = lauf({ ...K5, GROQ_API_KEY6: 'gsk_k6' }, KOPF + `
ORG.k6 = 'org_AAA';
const leerOhneText = { status: 200, hdr: { 'x-ratelimit-limit-requests': '100', 'x-ratelimit-remaining-requests': '5' }, json: { choices: [{ message: { content: 'kein json' } }] } };
plan = (model, key) => key === 'k1' ? leerOhneText : sperr(model, key);
await m.groqText('x', { runde: 2 });
console.log(JSON.stringify({ k6: kurz(calls).filter(x => x.endsWith(':k6')).length, k2: kurz(calls).filter(x => x.endsWith(':k2')).length, n: calls.length }));`, { karte: KARTE6 });
  pruefe('18c Bulk-Reserve: k1 fast leer → k2 UND k6 (gleiches Konto) werden übersprungen', [c.out?.k6, c.out?.k2], [0, 0]);
}
// ── 19) Gegenlesung SEC-7: nur echte Groq-Schlüssel (gsk_…) auf den Zusatzplätzen und in der EXTRA-Liste; Müll wird nicht gesendet, die Warnung nennt nur die Zahl ───────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_API_KEY6: 'nicht-ein-key', GROQ_API_KEYS_EXTRA: '"gsk_q1","gsk_q2" # kommentar, gsk_ok1' }, KOPF + `
plan = (model, key) => key === 'ok1' ? ok() : sperr(model, key);
const r = await m.groqText('x', { runde: 2 });
console.log(JSON.stringify({ t: r && r.title, calls: kurz(calls), roh: calls.map(c => c[1]) }));`);
  pruefe('19 nur gsk_ok1 kommt zu den Schlüsseln 1 und 3 dazu; Anführungszeichen, Kommentar und «nicht-ein-key» werden nie gesendet', [t.out?.t, t.out?.calls], ['Gepolsterte Jacke', ['gpt-oss-20b:k1', 'gpt-oss-20b:k3', 'gpt-oss-20b:ok1']]);
  pruefe('19 Warnung nennt die Zahl (5 Zusatz-Token), aber keinen Tokentext', [/5 Zusatz-Token/.test(t.stderr), /nicht-ein-key|gsk_q1|kommentar/.test(t.stderr)], [true, false]);
  const ok6 = lauf({ ...K5, GROQ_API_KEY6: 'gsk_ok6' }, KOPF + `await m.groqText('x', { runde: 2 }); console.log(JSON.stringify({ k6: kurz(calls).some(x => x.endsWith(':ok6')), warn: 0 }));`);
  pruefe('19 ein gültig geformter Zusatzschlüssel (gsk_ok6) bleibt dabei, ohne Warnung', [ok6.out?.k6, /Zusatz-Token/.test(ok6.stderr)], [true, false]);
}
// ── 20) Gegenlesung K5: ein ausdrücklich gesetzter Reserve-Platz OHNE Schlüssel meldet sich (vorher fiel die Vorrang-Reserve still weg) ─────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_RESERVE_SCHLUESSEL: '7' }, KOPF + `
await m.groqText('x', { runde: 2 });
console.log(JSON.stringify({ leer: m.RESERVE_LEER, qwen: kurz(calls).filter(c => c.startsWith('qwen')) }));`);
  pruefe('20 Reserve-Platz 7 ohne Schlüssel: Warnung, RESERVE_LEER = true, qwen läuft auf k1 UND k3 (Reserve entfällt)', [/zeigt auf keinen belegten Platz/.test(t.stderr), t.out?.leer, t.out?.qwen], [true, true, ['qwen3.8-27b:k1', 'qwen3.8-27b:k3']]);
  const o = lauf({ ...K5 }, KOPF + `console.log(JSON.stringify({ leer: m.RESERVE_LEER }));`);
  pruefe('20 ohne die Variable und mit Schlüssel 3: keine Warnung', [/zeigt auf keinen belegten Platz/.test(o.stderr), o.out?.leer], [false, false]);
  const e = lauf({ GROQ_API_KEY: 'k1' }, KOPF + `console.log(JSON.stringify({ leer: m.RESERVE_LEER }));`);
  pruefe('20 ohne die Variable und ohne Schlüssel 3 (ein Konto): keine Warnung — das ist gewollt', [/zeigt auf keinen belegten Platz/.test(e.stderr), e.out?.leer], [false, false]);
}

// ── 21) Gegenlesung T1/T4: Plätze (1-basiert, entdoppelt, Zusatzplätze, EXTRA ab 21), Vorgabe-Gruppen und EINE Kennungs-Formel (das Statuswerkzeug schreibt mit schluesselKennung, groq_text liest mit sid) ───────────────
{
  const t = lauf({ GROQ_API_KEY: 'k1', GROQ_API_KEY2: 'k1', GROQ_API_KEY3: 'k3', GROQ_API_KEY6: 'gsk_k6', GROQ_API_KEYS_EXTRA: 'gsk_x1 gsk_x2' }, KOPF + `
console.log(JSON.stringify({ plaetze: m.schluesselPlaetze().map(p => [p.platz, p.key]), kenn: m.schluesselKennung('k1'), g: ['k1', 'k3', 'gsk_k6', 'unbekannt'].map(k => m.vorgabeGruppe(k)) }));`);
  pruefe('21 schluesselPlaetze: 1-basiert, derselbe Schlüssel nur einmal, Platz 6, EXTRA ab Platz 21', t.out?.plaetze, [[1, 'k1'], [3, 'k3'], [6, 'gsk_k6'], [21, 'gsk_x1'], [22, 'gsk_x2']]);
  pruefe('21 schluesselKennung = unabhängig gerechnetes sha1-Kürzel (die Formel, mit der die Karte liest und das Statuswerkzeug schreibt)', t.out?.kenn, kennung('k1'));
  pruefe('21 vorgabeGruppe: Platz 1 → g0, Platz 3 → g1, Zusatzplatz und Unbekannter → null', t.out?.g, ['g0', 'g1', null, null]);
  pruefe('21 EINE Kennungs-Formel in groq_text.mjs (keine zweite Kopie neben schluesselKennung)', (fs.readFileSync(fileURLToPath(MOD), 'utf8').match(/createHash\('sha1'\)/g) || []).length, 1);
}
// ── 22) Gegenlesung T4: «413 Anfrage zu gross» gilt je Anfrage — viermal hintereinander auf allen Schlüsseln setzt weder Ausfall noch Merker (sonst pausieren die Importer und zahlen keine CJ-Abfragen mehr) ────────────
{
  const t = lauf({ ...K5 }, KOPF + `
plan = () => ({ status: 413, hdr: {}, text: 'Request too large for model on tokens per minute (TPM): Limit 8000, Requested 20001, please reduce your message size' });
const frei = [];
for (let i = 0; i < 4; i++) { const r = await m.groqText('x'); frei.push([r === null, m.kontingentFrei()]); }
console.log(JSON.stringify({ frei }));`);
  pruefe('22 viermal 413 auf allen Schlüsseln: kein Text, aber kontingentFrei() bleibt jedes Mal wahr (kein Ausfall-Merker)', t.out?.frei, [[true, true], [true, true], [true, true], [true, true]]);
}
// ── 23) Gegenlesung T4: der Kartenpfad folgt GROQ_TMP_DIR (Schutz gegen Prüfläufe, die die ECHTE /tmp-Karte beschrieben — Vorfall 06.12.) ───────────────────────────────────────────────────────────────────────────
{
  const t = lauf({ ...K5, GROQ_ORG_DATEI: '' }, KOPF + `console.log(JSON.stringify({ ok: m.ORG_KARTE_DATEI === process.env.GROQ_TMP_DIR + '/groq_org_karte.json', echt: m.ORG_KARTE_DATEI === '/tmp/groq_org_karte.json' }));`);
  pruefe('23 ohne GROQ_ORG_DATEI liegt die Karte in GROQ_TMP_DIR, nicht in der echten /tmp-Datei', [t.out?.ok, t.out?.echt], [true, false]);
}

console.log(fehler ? `❌ ${fehler} von ${n} Prüfungen fehlgeschlagen` : `✅ groq_text_schluessel: ${n}/${n} Prüfungen ok`);
fs.rmSync(TMP, { recursive: true, force: true });
process.exit(fehler ? 1 : 0);
