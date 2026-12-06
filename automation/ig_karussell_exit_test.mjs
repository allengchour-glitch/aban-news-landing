#!/usr/bin/env node
/* ig_karussell_exit_test.mjs — Ausgang des Karussell-Posters (06.12.2026)
 *
 * KLASSE: «Kein postbares Karussell» endete mit Exit 0, der Autopilot setzte die 24-h-Marke (social_autopilot.sh: Exit 0 → touch) — 1 Karussell in
 * 3,5 Tagen statt täglich. Ein Set, das nur WARTET (Warengruppen-Pause 72 h, Jury ohne Urteil, Bild-URL noch nicht abrufbar), muss Exit 3 liefern
 * (→ Marke «22 hours ago» → Wiederholung in 2 h); ein Ausgang ohne wartendes Set bleibt Exit 0.
 *
 * Der Poster läuft hier ECHT (Kindprozess) in einem Wegwerf-Ordner (cwd = Attrappen-Repo: social/ig_karussell.csv, dropship/_posted_familien.txt) —
 * die echten Queue-/Ledger-Dateien werden nie berührt, es gibt kein Netz und DRY=1. Die zwei Zweige, die Netz brauchen (Jury, Bild-URL), prüft eine
 * Quellregel: JEDE Zeile mit «→ bleibt ready» und jede Bild-URL-Zeile muss `vormerken(` tragen — auch ein künftig neuer Warte-Zweig fällt hier auf.
 *
 *   node automation/ig_karussell_exit_test.mjs               → Test (Exit 1 bei Fehler)
 *   node automation/ig_karussell_exit_test.mjs --mutationen  → jede Schutzbedingung einzeln ausgebaut; der Test MUSS jedes Mal rot werden
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const ECHTER_POSTER = path.join(HIER, 'ig_karussell_post.mjs');
const NODE = process.execPath;

const KOPF = 'slug,modus,slides,ordner,produkte,caption,status,posted_at,post_url';
const SLUG = 'luvo-schleckmatte-fur-hunde-94ebc1';
const CAPTION = '"Luvo Schleckmatte für Hunde · CHF 12.90\nKleiner Schweizer Shop aus Belp.\n#luxestyle"';
const zeile = status => `${SLUG},produkt,7,social/instagram/${SLUG},${SLUG},${CAPTION},${status},,`;
const vorStunden = h => new Date(Date.now() - h * 3600e3).toISOString();

/** Attrappen-Repo + Lauf des Posters (Pfad `poster`) → {rc, aus}. */
function lauf(poster, { status = 'ready', familieVorH = null }) {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'ikp_test_'));
  try {
    fs.mkdirSync(path.join(d, 'social'), { recursive: true });
    fs.mkdirSync(path.join(d, 'dropship'), { recursive: true });
    fs.writeFileSync(path.join(d, 'social', 'ig_karussell.csv'), KOPF + '\n' + zeile(status) + '\n');
    if (familieVorH !== null) fs.writeFileSync(path.join(d, 'dropship', '_posted_familien.txt'), `${vorStunden(familieVorH)}\tfutter-haustier\tkarussell\n`);
    const env = { ...process.env, WEG: 'metricool', DRY: '1' };
    for (const k of ['META_ACCESS_TOKEN', 'IG_USER_ID', 'METRICOOL_USER_TOKEN', 'SHOPIFY_ADMIN_TOKEN']) delete env[k];
    const r = spawnSync(NODE, [poster], { cwd: d, env, encoding: 'utf8', timeout: 60000 });
    return { rc: r.status, aus: (r.stdout || '') + (r.stderr || '') };
  } finally { fs.rmSync(d, { recursive: true, force: true }); }
}

function pruefen(poster) {
  const fehler = []; let n = 0;
  const gleich = (name, ist, soll) => { n++; if (JSON.stringify(ist) !== JSON.stringify(soll)) fehler.push(`${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); };
  const quelle = fs.readFileSync(poster, 'utf8');

  // 1. Echter Lauf: das einzige ready-Set wartet (Warengruppe vor 10 h gepostet) → Exit 3, Grund im Text
  const a = lauf(poster, { familieVorH: 10 });
  gleich('Warengruppen-Pause: Exit 3 (Wiederholung in 2 h)', a.rc, 3);
  gleich('Warengruppen-Pause: «Kein postbares Karussell.» (Vorlauf-Muster «kein postbares»)', /Kein postbares Karussell\./.test(a.aus), true);
  gleich('Warengruppen-Pause: Grund steht im Text', /Warengruppen-Pause → Exit 3, Wiederholung in 2 h/.test(a.aus), true);
  gleich('Warengruppen-Pause: Set bleibt unverändert ready (Zeile «bleibt ready»)', /bleibt ready/.test(a.aus), true);
  // 2. Gegenprobe: Pause abgelaufen (100 h) → das Set wird weiter geprüft; ohne Preisbeleg übersprungen = dauerhafter Grund, KEIN Exit 3
  const b = lauf(poster, { familieVorH: 100 });
  gleich('Pause abgelaufen, Beleg fehlt: Exit 0 (kein Warten, 24-h-Marke bleibt)', b.rc, 0);
  gleich('Pause abgelaufen: kein Wiederholungs-Hinweis im Text', /Exit 3/.test(b.aus), false);
  // 3. Nichts bereit → Exit 0 wie bisher
  const c = lauf(poster, { status: 'posted-ig' });
  gleich('kein ready-Set: Exit 0', c.rc, 0);
  gleich('kein ready-Set: «Nichts faellig»', /Nichts faellig: kein ready-Karussell/.test(c.aus), true);
  // 4. Quellregel: jeder Warte-Zweig trägt vormerken(
  const warte = quelle.split('\n').filter(z => /→ bleibt ready/.test(z) && /console\.log/.test(z));
  gleich('Quelle: es gibt Warte-Zweige (Pause + Jury)', warte.length >= 2, true);
  gleich('Quelle: jede «→ bleibt ready»-Zeile ruft vormerken(', warte.filter(z => !/vormerken\(/.test(z)).length, 0);
  const url = quelle.split('\n').filter(z => /stand\.nachPushPruefen\) /.test(z) && /continue/.test(z));
  gleich('Quelle: Bild-URL-Zweig ruft vormerken(', url.length === 1 && /vormerken\(/.test(url[0]), true);
  gleich('Quelle: Jury-Zweig nennt den Grund «Jury ohne Urteil»', warte.some(z => /vormerken\('Jury ohne Urteil'\)/.test(z)), true);
  gleich('Quelle: vormerken setzt wiederholen = true', /const vormerken = grund => \{ wiederholen = true;/.test(quelle), true);
  gleich('Quelle: Ausgang process.exit(wiederholen ? 3 : 0) genau einmal', (quelle.match(/process\.exit\(wiederholen \? 3 : 0\)/g) || []).length, 1);
  return { fehler, n };
}

// Jede Schutzbedingung einzeln ausgebaut (Skill messgeraet-zuerst). Der Poster liegt als Kopie in einem Ordner mit Symlinks auf lib/, data/, post_guard.mjs.
const MUTATIONEN = [
  ['Warengruppen-Pause ohne vormerken', "vormerken('Warengruppen-Pause'); continue;", 'continue;'],
  ['Jury-Zweig ohne vormerken', "vormerken('Jury ohne Urteil'); continue;", 'continue;'],
  ['Bild-URL-Zweig ohne vormerken', "if (stand.nachPushPruefen) vormerken('Bild-URL noch nicht abrufbar'); continue;", 'continue;'],
  ['Ausgang immer 0', 'process.exit(wiederholen ? 3 : 0)', 'process.exit(0)'],
  ['Ausgang vertauscht (3/0)', 'process.exit(wiederholen ? 3 : 0)', 'process.exit(wiederholen ? 0 : 3)'],
  ['vormerken setzt wiederholen nicht', 'const vormerken = grund => { wiederholen = true; wiederholGruende.add(grund); };', 'const vormerken = grund => { wiederholGruende.add(grund); };'],
  ['Grund fehlt im Text', "(${[...wiederholGruende].join(' + ')} → Exit 3, Wiederholung in 2 h statt 24 h)", '(→ Exit 3)'],
  ['«Kein postbares Karussell.» umbenannt (Vorlauf-Muster)', "console.log('Kein postbares Karussell.' +", "console.log('Keine Auswahl.' +"],
  ['Pause-Zweig fehlt ganz (Set wird nie gewartet)', "if (fk) { console.log(`   ⏸️ Warengruppe", "if (false) { console.log(`   ⏸️ Warengruppe"],
];

function mutationen() {
  const orig = fs.readFileSync(ECHTER_POSTER, 'utf8');
  const ungefangen = [];
  for (const [name, alt, neu] of MUTATIONEN) {
    const anzahl = orig.split(alt).length - 1;
    if (anzahl !== 1) { ungefangen.push(`${name}: Ersetzungsstelle kommt ${anzahl}× vor (muss genau 1× stehen — die Probe ist selbst kaputt)`); continue; }
    const d = fs.mkdtempSync(path.join(os.tmpdir(), 'ikp_mut_'));
    try {
      fs.mkdirSync(path.join(d, 'automation'));
      for (const e of ['lib', 'data', 'post_guard.mjs']) fs.symlinkSync(path.join(HIER, e), path.join(d, 'automation', e));
      const kopie = path.join(d, 'automation', 'ig_karussell_post.mjs');
      fs.writeFileSync(kopie, orig.replace(alt, neu));
      const { fehler } = pruefen(kopie);
      console.log((fehler.length ? '  gefangen   ' : '  UNGEFANGEN ') + name + (fehler.length ? `  (${fehler[0].slice(0, 80)})` : ''));
      if (!fehler.length) ungefangen.push(name);
    } finally { fs.rmSync(d, { recursive: true, force: true }); }
  }
  console.log(`MUTATIONEN: ${MUTATIONEN.length - ungefangen.length}/${MUTATIONEN.length} gefangen` + (ungefangen.length ? ' — UNGEFANGEN: ' + ungefangen.join('; ') : ''));
  return ungefangen.length ? 1 : 0;
}

if (process.argv.includes('--mutationen')) process.exit(mutationen());
const { fehler, n } = pruefen(ECHTER_POSTER);
console.log(fehler.length ? `TEST FEHLER (${n} Prüfungen):\n  ` + fehler.join('\n  ') : `TEST BESTANDEN (${n} Prüfungen)`);
process.exit(fehler.length ? 1 : 0);
