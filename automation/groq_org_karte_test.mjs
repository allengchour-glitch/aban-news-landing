#!/usr/bin/env node
/* groq_org_karte_test.mjs — Selbsttest der Konten-Karte lib/groq_org_karte.mjs (06.12.2026, Gegenlesung SEC-4/K6 des Groq-Schlüssel-Umbaus)
 *
 * KLASSE: «Lesen-Ändern-Schreiben ohne Sperre»: Die Karte wurde gelesen, ergänzt und per rename ersetzt. Der atomare rename schützt vor zerrissenen Dateien, aber NICHT vor verlorenen Einträgen —
 * gleichzeitige Schreiber (vier Runner lernen am selben Tageslimit zur selben Zeit, dazu das Statuswerkzeug) überschrieben einander (GEMESSEN von der Gegenlesung: 24 Prozesse → 14 von 24 Einträgen;
 * 8 Prozesse über 20 Runden → 103 von 160 verloren), und jeder hielt seinen Eintrag danach für geschrieben. Dazu eine vorhersehbare Zwischendatei «<datei>.<pid>» (ein untergeschobener Symlink wurde verfolgt).
 *
 *   node automation/groq_org_karte_test.mjs                 Test (Exit 0 = alles grün)
 *   node automation/groq_org_karte_test.mjs --mutationen    jede Schutzbedingung einzeln ausgebaut (Kopie in /tmp): der Test MUSS jedes Mal rot werden (oder hängen = Zeitüberschreitung)
 *   node automation/groq_org_karte_test.mjs --nur=<Teilname> nur Mutationen, deren Name den Text enthält
 * Alle Dateien liegen in Wegwerf-Ordnern; die echte /tmp/groq_org_karte.json wird nie berührt.
 */
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const LIB_ECHT = path.join(HIER, 'lib', 'groq_org_karte.mjs');
const LIB = process.env.KARTE_LIB || LIB_ECHT;
const kennung = (s) => crypto.createHash('sha1').update(String(s)).digest('hex').slice(0, 6);

// Kindprozess-Modus: wartet bis zum gemeinsamen Startzeitpunkt, mischt EINEN Eintrag
if (process.argv[2] === '--kind') {
  const [, , , datei, k, org, t0] = process.argv;
  const lib = await import(pathToFileURL(LIB).href);
  while (Date.now() < Number(t0)) { /* alle Kinder starten im selben Augenblick */ }
  lib.karteMischen(datei, { orgs: { [k]: org } });
  process.exit(0);
}

const lib = await import(pathToFileURL(LIB).href);
let n = 0; const fehler = [];
const pruefe = (name, ist, soll) => { n++; if (JSON.stringify(ist) !== JSON.stringify(soll)) fehler.push(`${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); };
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'karte_test_'));
let nr = 0; const neuerOrdner = () => { const d = path.join(TMP, 'd' + (++nr)); fs.mkdirSync(d); return d; };

// ── Mutationsprobe ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
const MUTATIONEN = [
  ['Sperre wird nicht genommen', 'const frei = sperreNehmen(datei);', 'const frei = () => {};'],
  ['verwaiste Sperre wird nicht entfernt', 'if (Date.now() - fs.statSync(lock).mtimeMs > SPERRE_ALT_MS)', 'if (false)'],
  ['jede Sperre gilt sofort als verwaist (kein Warten)', 'const SPERRE_MAX_MS = 3000, SPERRE_ALT_MS = 2000;', 'const SPERRE_MAX_MS = 3000, SPERRE_ALT_MS = 0;'],
  ['Frist fehlt (Dauerlauf bei nicht entfernbarer Sperre)', 'if (Date.now() > ende) return () => {};      // die Frist gilt', '/* ohne Frist */      // die Frist gilt'],
  ['Zwischendatei nicht exklusiv (wx)', "{ mode: 0o600, flag: 'wx' }", '{ mode: 0o600 }'],
  ['vorhersehbare Zwischendatei', "const tmp = datei + '.' + process.pid + '.' + Math.random().toString(36).slice(2, 10);", "const tmp = datei + '.' + process.pid;"],
  ['Sperre wird nach dem Schreiben nicht freigegeben', 'return () => { try { fs.unlinkSync(lock); } catch { /* schon weg */ } }; }', 'return () => {}; }'],
  ['gecheckt wird nicht gelesen', "for (const f of ['ungueltig', 'geprueft', 'gecheckt']) for", "for (const f of ['ungueltig', 'geprueft']) for"],
  ['gecheckt wird nicht gemischt', 'for (const [s, t] of Object.entries(gecheckt)) if (KENNUNG_RE.test(s) && Number.isFinite(t) && a.gecheckt[s] !== t) { a.gecheckt[s] = t; neu = true; }', ''],
];
async function mutationen() {
  const quelle = fs.readFileSync(LIB_ECHT, 'utf8'), nur = (process.argv.find(a => a.startsWith('--nur=')) || '').slice(6);
  let erkannt = 0, ungueltig = 0, soll = 0;
  for (const [name, von, nach] of MUTATIONEN) {
    if (nur && !name.includes(nur)) continue;
    soll++;
    const treffer = quelle.split(von).length - 1;
    if (treffer !== 1) { ungueltig++; console.log(`MUTATION UNGÜLTIG «${name}»: Anker kommt ${treffer}× vor`); continue; }
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'karte_mut_')), kopie = path.join(dir, 'groq_org_karte.mjs');
    fs.writeFileSync(kopie, quelle.replace(von, nach));
    if (spawnSync(process.execPath, ['--check', kopie], { encoding: 'utf8' }).status !== 0) { ungueltig++; console.log(`MUTATION UNGÜLTIG «${name}»: kompiliert nicht`); fs.rmSync(dir, { recursive: true, force: true }); continue; }
    const r = spawnSync(process.execPath, [fileURLToPath(import.meta.url)], { env: { ...process.env, KARTE_LIB: kopie }, encoding: 'utf8', timeout: 70000 });
    // rot (Exit 1 mit Prüfungs-Meldung) ODER hängt (Zeitüberschreitung) = die Probe hat die Mutante bemerkt
    if ((r.status === 1 && /Prüfungen fehlgeschlagen/.test(r.stdout || '')) || (r.status === null && r.signal)) erkannt++; else console.log(`MUTATION NICHT ERKANNT: ${name}`);
    fs.rmSync(dir, { recursive: true, force: true });
  }
  console.log(`Mutationsprobe: ${erkannt}/${soll} erkannt` + (ungueltig ? `, ${ungueltig} ungültig` : ''));
  return erkannt === soll && !ungueltig ? 0 : 1;
}

if (process.argv.includes('--mutationen')) { fs.rmSync(TMP, { recursive: true, force: true }); process.exit(await mutationen()); }

// 1) Gleichzeitige Schreiber: 8 Prozesse × 5 Runden, alle starten im selben Augenblick — kein Eintrag darf fehlen
{
  const N = 8, RUNDEN = 5; const vollstaendig = []; let reste = [];
  for (let r = 0; r < RUNDEN; r++) {
    const d = neuerOrdner(), datei = path.join(d, 'karte.json'), t0 = Date.now() + 700;
    const erwartet = {};
    const kinder = [...Array(N).keys()].map((i) => {
      const k = kennung('r' + r + 'p' + i), org = 'org_T' + r + 'P' + i; erwartet[k] = org;
      return new Promise((ok) => spawn(process.execPath, [fileURLToPath(import.meta.url), '--kind', datei, k, org, String(t0)], { env: { ...process.env, KARTE_LIB: LIB }, stdio: 'ignore' }).on('close', ok));
    });
    await Promise.all(kinder);
    const karte = lib.karteLesen(datei);
    vollstaendig.push(Object.keys(erwartet).filter(k => karte.orgs[k] === erwartet[k]).length);
    reste.push(...fs.readdirSync(d).filter(f => f !== 'karte.json'));
  }
  pruefe('1 acht gleichzeitige Schreiber, fünf Runden: jedes Mal alle 8 Einträge', vollstaendig, [8, 8, 8, 8, 8]);
  pruefe('1 danach liegen weder Sperrdatei noch Zwischendateien herum', reste, []);
}
// 2) Eine verwaiste Sperre (älter als 2 s, z. B. nach einem abgestürzten Prozess) blockiert nicht
{
  const d = neuerOrdner(), datei = path.join(d, 'karte.json'), lock = datei + '.lock';
  fs.writeFileSync(lock, ''); const alt = new Date(Date.now() - 10000); fs.utimesSync(lock, alt, alt);
  const t = Date.now(); const k = lib.karteMischen(datei, { orgs: { abcdef: 'org_AAA111' } }); const dauer = Date.now() - t;
  pruefe('2 verwaiste Sperre: Eintrag geschrieben, ohne zu warten (< 1,5 s; die Mutante «nicht entfernt» braucht 3 s), Sperre danach weg', [k.orgs.abcdef, dauer < 1500, fs.existsSync(lock)], ['org_AAA111', true, false]);
}
// 3) Eine FRISCHE Sperre wird respektiert: der Schreiber wartet, bis sie verwaist ist (~2 s), und nimmt sie dann
{
  const d = neuerOrdner(), datei = path.join(d, 'karte.json'), lock = datei + '.lock';
  fs.writeFileSync(lock, '');
  const t = Date.now(); const k = lib.karteMischen(datei, { orgs: { abcdef: 'org_BBB222' } }); const dauer = Date.now() - t;
  pruefe('3 frische Sperre: der Schreiber wartet (≥ 1,5 s, < 3 s), schreibt dann, Sperre weg', [k.orgs.abcdef, dauer >= 1500 && dauer < 3000, fs.existsSync(lock)], ['org_BBB222', true, false]);
}
// 4) Eine Sperre, die sich nicht entfernen lässt (hier ein Verzeichnis), hält nicht ewig auf: nach der Frist (3 s) läuft der Schreiber OHNE Sperre weiter
{
  const d = neuerOrdner(), datei = path.join(d, 'karte.json'), lock = datei + '.lock';
  fs.mkdirSync(lock); const alt = new Date(Date.now() - 10000); fs.utimesSync(lock, alt, alt);
  const t = Date.now(); const k = lib.karteMischen(datei, { orgs: { abcdef: 'org_CCC333' } }); const dauer = Date.now() - t;
  pruefe('4 nicht entfernbare Sperre: nach der Frist (2,5–6 s) trotzdem geschrieben — kein Dauerlauf', [k.orgs.abcdef, dauer >= 2500 && dauer < 6000], ['org_CCC333', true]);
}
// 5) Zwischendatei: Zufallsname, nie die vorhersehbare «<datei>.<pid>» — ein dort untergeschobener Symlink wird nicht verfolgt UND blockiert den Schreibvorgang nicht (der Eintrag steht danach in der Datei); Modus 600
{
  const d = neuerOrdner(), datei = path.join(d, 'karte.json'), opfer = path.join(d, 'opfer.txt');
  fs.writeFileSync(opfer, 'unberuehrt'); fs.symlinkSync(opfer, datei + '.' + process.pid);
  lib.karteMischen(datei, { orgs: { abcdef: 'org_DDD444' } });
  pruefe('5 Symlink auf dem vorhersehbaren Namen: Opfer-Datei unverändert, Eintrag steht trotzdem IN DER DATEI', [fs.readFileSync(opfer, 'utf8'), lib.karteLesen(datei).orgs.abcdef], ['unberuehrt', 'org_DDD444']);
  pruefe('5 Karte hat Modus 600', fs.existsSync(datei) ? (fs.statSync(datei).mode & 0o777).toString(8) : 'Datei fehlt', '600');
}
// 5b) Trifft der Zufallsname doch einmal auf eine vorhandene Datei (hier erzwungen: Zufallszahl fest), wird sie nie überschrieben oder durch einen Symlink hindurch beschrieben — die Zwischendatei ist exklusiv
{
  const d = neuerOrdner(), datei = path.join(d, 'karte.json'), opfer = path.join(d, 'opfer.txt'), zufall = Math.random;
  fs.writeFileSync(opfer, 'unberuehrt'); Math.random = () => 0.5;
  try { fs.symlinkSync(opfer, `${datei}.${process.pid}.${(0.5).toString(36).slice(2, 10)}`); lib.karteMischen(datei, { orgs: { abcdef: 'org_EEE555' } }); } finally { Math.random = zufall; }
  pruefe('5b Zufallsname trifft einen Symlink: die Opfer-Datei bleibt unverändert (exklusive Zwischendatei)', fs.readFileSync(opfer, 'utf8'), 'unberuehrt');
}
// 6) Feld «gecheckt» (Gültigkeitsprüfung, SEC-1): wird gelesen, gemischt, gefiltert; ändert sich nichts, wird nicht neu geschrieben
{
  const d = neuerOrdner(), datei = path.join(d, 'karte.json');
  const a = lib.karteMischen(datei, { gecheckt: { abcdef: 1234, 'zz': 5, '123456': 'x' } }, 7000);
  pruefe('6 gecheckt: nur gültige Kennung mit Zahl wird übernommen', a.gecheckt, { abcdef: 1234 });
  const b = lib.karteLesen(datei);
  pruefe('6 gecheckt wird beim Lesen zurückgegeben, Stand gesetzt', [b.gecheckt, b.stand], [{ abcdef: 1234 }, 7000]);
  const c = lib.karteMischen(datei, { gecheckt: { abcdef: 1234 } }, 9000);
  pruefe('6 gleiche Angabe schreibt nicht neu (Stand bleibt 7000)', c.stand, 7000);
}

fs.rmSync(TMP, { recursive: true, force: true });
console.log(fehler.length ? `❌ ${fehler.length} von ${n} Prüfungen fehlgeschlagen:\n  ` + fehler.join('\n  ') : `✅ groq_org_karte: ${n}/${n} Prüfungen ok`);
process.exit(fehler.length ? 1 : 0);
