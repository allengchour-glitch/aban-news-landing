// Mutationsprobe für tools/pod_kaufleiste_wache.mjs (07.12.2026, Skill messgeraet-zuerst: «jede Schutzbedingung ausgebaut muss den Selbsttest fällen»).
//   node dropship/pod-kaufleiste-0712/mutation_wache.mjs                 alle Mutanten (≈ 5 Minuten, 2 gleichzeitig)
//   node dropship/pod-kaufleiste-0712/mutation_wache.mjs --nur <Teil>   nur Mutanten, deren Name <Teil> enthält
//   node dropship/pod-kaufleiste-0712/mutation_wache.mjs --liste        Mutanten nennen, nichts starten
// Wie es arbeitet: das Werkzeug wird samt tools/browser.mjs in ein Wegwerf-Verzeichnis KOPIERT (anderer Pfad); zuerst muss die UNVERÄNDERTE Kopie den Selbsttest bestehen
// (sonst zählt kein «erkannt»). Dann bricht je Mutant genau EINE Schutzbedingung in einer weiteren Kopie (das Muster muss genau 1× im Quelltext stehen, der Mutant muss
// kompilieren), und der Selbsttest dieser Kopie MUSS scheitern (Exit ≠ 0, Absturz oder Zeitüberschreitung zählen als erkannt). Das Repo bleibt unberührt, es entsteht nichts ausser
// dem Wegwerf-Verzeichnis (am Ende gelöscht), und es geht nichts ins Netz (der Selbsttest nutzt nur einen lokalen Server).
// Rekursionssperre (Zwischenfall 07.12.2026): eine Mutationsprobe startet NIE eine Mutationsprobe — die Kinder bekommen POD_WACHE_MUTATION_EBENE=1 und laufen in eigener
// Prozessgruppe, die bei Zeitüberschreitung stirbt; ist die Variable gesetzt, verweigert dieses Skript den Start (Exit 2).
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { spawn, spawnSync } from 'node:child_process'; import { fileURLToPath } from 'node:url';

if (process.env.POD_WACHE_MUTATION_EBENE) { console.log('MUTATIONSPROBE ABGELEHNT: verschachtelter Aufruf (POD_WACHE_MUTATION_EBENE ist gesetzt) — nichts gestartet'); process.exit(2); }
const hier = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(hier, '..', '..');
const WERKZEUG = path.join(REPO, 'tools', 'pod_kaufleiste_wache.mjs');
const BROWSER = path.join(REPO, 'tools', 'browser.mjs');
const NODE = process.execPath;
const GLEICHZEITIG = 2; const FRIST_MS = 180000;

// [Name, Muster (muss genau 1× im Quelltext stehen), Ersatz]
const MUTANTEN = [
  ['display:none-Prüfung ausgebaut', "if (c.display === 'none') g.push('display:none');", "if (false) g.push('display:none');"],
  ['visibility-Prüfung ausgebaut', "else if (c.visibility && c.visibility !== 'visible') g.push(`visibility:${c.visibility}`);", "else if (false) g.push(`visibility:${c.visibility}`);"],
  ['Deckkraft-Prüfung ausgebaut (Leiste und Vorfahren)', 'else if (Number.isFinite(opa) && opa < 0.5) g.push(', 'else if (false) g.push('],
  ['checkVisibility-Prüfung (Vorfahr ausgeblendet) ausgebaut', "else if (m.cv === false) g.push('unsichtbar (Vorfahr ausgeblendet)');", "else if (false) g.push('unsichtbar (Vorfahr ausgeblendet)');"],
  ['Bildanteil-Prüfung ausgebaut (ausserhalb des Bildes)', 'if (anteil < 0.98) g.push(', 'if (false) g.push('],
  ['Bildanteil-Schwelle 0.98 → 0.3', 'if (anteil < 0.98) g.push(', 'if (anteil < 0.3) g.push('],
  ['Preis-Prüfung ausgebaut (leer / ohne Zahl)', "if (m.preis == null || !/\\d/.test(m.preis) || Number.isNaN(zahl)) g.push('Preis fehlt');", "if (false) g.push('Preis fehlt');"],
  ['«Preis 0» gilt als Preis', "else if (!(zahl > 0)) g.push('Preis 0');", "else if (false) g.push('Preis 0');"],
  ['fehlender Knopf nicht geprüft', "if (!k) g.push('Knopf fehlt');", "if (false) g.push('Knopf fehlt');"],
  ['Knopf-Grösse nicht geprüft', 'if (!(k.w >= 60 && k.h >= 36)) g.push(', 'if (false) g.push('],
  ['Knopf ohne Text nicht geprüft', "if (!m.knopfText) g.push('Knopf ohne Text');", "if (false) g.push('Knopf ohne Text');"],
  ['Sprungziel href nicht geprüft', "if (m.knopfHref !== '#lspod-start') g.push(", 'if (false) g.push('],
  ['Sprungziel im Dokument nicht geprüft', "else if (!m.ziel) g.push('Sprungziel #lspod-start fehlt auf der Seite');", "else if (false) g.push('Sprungziel #lspod-start fehlt auf der Seite');"],
  ['Überdeckung des Knopfes nicht geprüft', "if (m.treffer !== 'knopf') g.push(", 'if (false) g.push('],
  ['Trefferprüfung in der Seite meldet immer «knopf»', "treffer = !t ? 'nichts' : (t.closest('.lspod-leiste__button') ? 'knopf' : beschreibe(t));", "treffer = 'knopf';"],
  ['doppelte Leiste nicht gemeldet', 'if (m.anzahl > 1) g.push(', 'if (false) g.push('],
  ['«keine Leiste» gilt als sichtbar', "if (!m || !m.anzahl) return { ok: false, gruende: ['Leiste fehlt'] };", "if (!m || !m.anzahl) return { ok: true, gruende: ['Leiste fehlt'] };"],
  ['Normalseite: .lspod-leiste nicht geprüft', 'if (m && m.lspod > 0) g.push(', 'if (false) g.push('],
  ['Normalseite: stuck≠true nicht geprüft', "else if (s !== 'true') g.push(", 'else if (false) g.push('],
  ['Normalseite: fehlende Theme-Leiste nicht gemeldet', "if (s === 'keine-leiste') g.push(", 'if (false) g.push('],
  ['Schlusszeile: Befund endet mit Exit 0', 'return { exit: 1, zeile: `${WARN} ${NAME}: ${gut.length}', 'return { exit: 0, zeile: `${WARN} ${NAME}: ${gut.length}'],
  ['Schlusszeile: Gegenprobe zählt nicht', 'if (!gegen.ok) probleme.push(', 'if (false) probleme.push('],
  ['Schlusszeile: unklare Seite gilt als sauber', "else if (p.status !== 'ok') probleme.push(", 'else if (false) probleme.push('],
  ['Schlusszeile: weggefallene Seite wird nicht als solche gemeldet', "else if (p.status === 'weg') probleme.push(", 'else if (false) probleme.push('],
  ['Schlusszeile: leere Liste gilt als sauber', "if (!n) probleme.push('keine Adressen in der Liste');", "if (false) probleme.push('keine Adressen in der Liste');"],
  ['Eichprobe: Abweichung der Leisten-Fälle ignoriert', "if (u.ok !== f.ok) abw.push(`«${f.n}» meldet ${u.ok ? 'SICHTBAR'", "if (false) abw.push(`«${f.n}» meldet ${u.ok ? 'SICHTBAR'"],
  ['Eichprobe: Abweichung der Normalseiten-Fälle ignoriert', "if (u.ok !== f.ok) abw.push(`«${f.n}» meldet ${u.ok ? 'ok'", "if (false) abw.push(`«${f.n}» meldet ${u.ok ? 'ok'"],
  ['Eichprobe: Gerät gilt trotz Abweichung als in Ordnung', 'if (abw.length) return ende(1,', 'if (false) return ende(1,'],
  ['Gegenprobe: durchgeschlagene .lspod-leiste → Ausweichen auf die nächste Seite', 'if (r.m && r.m.lspod > 0) return { ok: false, grund };', 'if (false) return { ok: false, grund };'],
  ['Gegenprobe wird übersprungen', 'const gegen = await gegenprobe(browser, o, z, aus);', "const gegen = { ok: true, kurz: 'x' };"],
  ['404 wird nicht als «weg» erkannt', 'if (status === 404 || status === 410) return {', 'if (false) return {'],
  ['kein zweiter Versuch bei 429', 'for (let versuch = 1; versuch <= 2; versuch++) {', 'for (let versuch = 1; versuch <= 1; versuch++) {'],
  ['jeder Status ausser «keine Antwort» wird gemessen', 'if (status === 200) {', 'if (status !== null) {'],
  ['Zeitbudget wird ignoriert', 'if (z.rest() < o.minRestMs) return {', 'if (false) return {'],
  ['eine einzige gute Messung genügt (keine Stabilität)', 'if (folge >= 2) break;', 'if (folge >= 1) break;'],
  ['Adressliste: Kommentarzeilen gelten als Adresse', "if (!z || z.startsWith('#')) return;", 'if (!z) return;'],
  ['Aufruf: unbekanntes Argument endet mit Exit 0', 'Kopf von tools/pod_kaufleiste_wache.mjs`); return 2; }', 'Kopf von tools/pod_kaufleiste_wache.mjs`); return 0; }'],
  ['Aufruf: nicht lesbare Adressliste endet mit Exit 0', '${erste(e)})`); return 1; }', '${erste(e)})`); return 0; }'],
  ['Aufruf: fehlerhafte Adressliste wird nicht gemeldet', 'if (l.fehler.length) { console.log(', 'if (false) { console.log('],
];

const argv = process.argv.slice(2);
if (argv.includes('--liste')) { MUTANTEN.forEach((m, i) => console.log(`${String(i + 1).padStart(2)}. ${m[0]}`)); process.exit(0); }
const nur = argv.includes('--nur') ? argv[argv.indexOf('--nur') + 1] : null;
const quelle = fs.readFileSync(WERKZEUG, 'utf8');
const zaehle = (t, teil) => t.split(teil).length - 1;

function selbsttest(datei) {   // eigene Prozessgruppe; bei Zeitüberschreitung stirbt die ganze Gruppe
  return new Promise((resolve) => {
    const kind = spawn('nice', ['-n', '15', NODE, datei, '--selbsttest'], { stdio: 'ignore', detached: true, env: { ...process.env, POD_WACHE_MUTATION_EBENE: '1' } });
    const uhr = setTimeout(() => { try { process.kill(-kind.pid, 'SIGKILL'); } catch { /* weg */ } }, FRIST_MS);
    kind.on('exit', (code, signal) => { clearTimeout(uhr); resolve(signal ? 124 : code); });
    kind.on('error', () => { clearTimeout(uhr); resolve(125); });
  });
}

const td = fs.mkdtempSync(path.join(os.tmpdir(), 'pod-wache-mut-'));
let erkannt = 0; const ueber = []; const ungueltig = [];
try {
  const kontrolle = path.join(td, 'kontrolle', 'anderer', 'pfad'); fs.mkdirSync(kontrolle, { recursive: true });
  fs.copyFileSync(BROWSER, path.join(kontrolle, 'browser.mjs')); fs.writeFileSync(path.join(kontrolle, 'pod_kaufleiste_wache.mjs'), quelle);
  const rcK = await selbsttest(path.join(kontrolle, 'pod_kaufleiste_wache.mjs'));
  if (rcK !== 0) { console.log(`KONTROLLE ROT: die unveränderte Kopie an einem anderen Pfad besteht den Selbsttest nicht (Exit ${rcK}) — Probe wertlos, kein Mutant wird gezählt`); process.exit(1); }
  console.log('Kontrolle: die unveränderte Kopie an einem anderen Pfad besteht den Selbsttest.');
  const liste = MUTANTEN.map((m, i) => ({ nr: i + 1, name: m[0], alt: m[1], neu: m[2] })).filter((m) => !nur || m.name.includes(nur));
  let naechster = 0;
  const arbeiter = async () => {
    while (naechster < liste.length) {
      const m = liste[naechster++];
      const n = zaehle(quelle, m.alt);
      if (n !== 1) { ungueltig.push(`${m.nr}. ${m.name}: Muster steht ${n}× im Quelltext (muss genau 1× stehen)`); console.log(`  ? UNGÜLTIG ${m.nr}. ${m.name} (Muster ${n}×)`); continue; }
      const pos = quelle.indexOf(m.alt); const mutiert = quelle.slice(0, pos) + m.neu + quelle.slice(pos + m.alt.length);
      const dir = path.join(td, `m${m.nr}`, 'anderer', 'pfad'); fs.mkdirSync(dir, { recursive: true });
      fs.copyFileSync(BROWSER, path.join(dir, 'browser.mjs')); const datei = path.join(dir, 'pod_kaufleiste_wache.mjs'); fs.writeFileSync(datei, mutiert);
      if (spawnSync(NODE, ['--check', datei]).status !== 0) { ungueltig.push(`${m.nr}. ${m.name}: Mutant kompiliert nicht`); console.log(`  ? UNGÜLTIG ${m.nr}. ${m.name} (kompiliert nicht)`); continue; }
      const rc = await selbsttest(datei);
      if (rc !== 0) { erkannt++; console.log(`  ✓ erkannt  ${String(m.nr).padStart(2)}. ${m.name}  (Exit ${rc})`); } else { ueber.push(`${m.nr}. ${m.name}`); console.log(`  ✗ ÜBERLEBT ${String(m.nr).padStart(2)}. ${m.name}`); }
      fs.rmSync(path.join(td, `m${m.nr}`), { recursive: true, force: true });
    }
  };
  await Promise.all(Array.from({ length: Math.min(GLEICHZEITIG, liste.length) }, arbeiter));
  console.log(`\nMUTATIONSPROBE: ${erkannt} von ${liste.length} erkannt · unveränderte Kopie an anderem Pfad grün`);
  if (ueber.length) console.log('ÜBERLEBT:\n  ' + ueber.join('\n  '));
  if (ungueltig.length) console.log('UNGÜLTIG (kein Befund, Muster/Mutant reparieren):\n  ' + ungueltig.join('\n  '));
  process.exitCode = ueber.length || ungueltig.length ? 1 : 0;
} finally { fs.rmSync(td, { recursive: true, force: true }); }
