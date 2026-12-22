// erotik_importer_verhalten_test.mjs — VERHALTENSTEST des Erotik-Tors in den drei CJ-Importern (21.12.2026, Nachbesserung Runde 1).
// Anlass (Prüfer R1): der Verdrahtungstest in erotik_gleichlauf_test.mjs prüft nur Textmuster (Import, Reihenfolge, Protokolltext, continue).
// Ein entschärftes Tor (Bedingung nie wahr, Text bleibt stehen) blieb grün. Hier LAUFEN die echten Importer — ohne Netz, ohne geteilten Zustand:
//   erotik_tor_test/register.mjs  ersetzt globalThis.fetch (CJ-Liste/-Detail und Shopify aus erotik_tor_test/szenario.json; alles andere 599)
//   erotik_tor_test/hooks.mjs     ersetzt groq_text.mjs / cj_takt.mjs / cj_claim.mjs durch Attrappen (Aufbau des Prüfers R1)
// Jeder Importer läuft in einem eigenen leeren Arbeitsordner (dropship/ dort), mit leerer Umgebung (nur PATH + Attrappen-Zugang).
// Geprüft wird das VERHALTEN:
//   Listen-Tor   Erwachsenen-Name an der Liste (Klasse, zerlegtes Wort «Masturb Ation», CJ-Kategorie «Sex Toys») → Protokoll «erotik-tor pid=…»,
//                KEINE Detailabfrage (keine CJ-Punkte), keine Anlage
//   Anlege-Tor   neutraler Listen-Name, aber deutscher Titel («…Bondage-Gürtel») bzw. abweichender Detail-Name («…Butt Plug…») → «skip(erotik-tor) pid=…»,
//                keine Anlage ([DRY]-Zeile bzw. productSet), Ledger nur im scharfen Lauf
//   Gegenprobe   normale Ware UND Mode («Sexy Spitzen-String») erreichen die Anlage — sonst wäre «nichts angelegt» kein Beweis
// cj_category_fill und cj_trending_import laufen mit DRY=1; cj_sku_import kennt kein DRY: sein productSet geht an die Attrappe (userErrors).
// Exit 0 nur bei 0 Fehlern.   node automation/erotik_importer_verhalten_test.mjs   (~15 s, cj_sku_import wartet 1,3 s je CJ-Aufruf)
import { readFileSync, existsSync, mkdtempSync, mkdirSync, rmSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const T = path.join(HIER, 'erotik_tor_test');
const SZ = JSON.parse(readFileSync(path.join(T, 'szenario.json'), 'utf8'));
const E = SZ.erwartet;
const P = Object.fromEntries(SZ.liste.map((p) => [p.pid, p]));
const titelVon = (pid) => SZ.titel[P[pid].detailName || P[pid].productNameEn];
let fehler = 0;
const f = (m) => { fehler++; console.log('  FEHLER ' + m); };

function lauf(datei, env) {
  const dir = mkdtempSync(path.join(tmpdir(), 'erotikimp-'));
  mkdirSync(path.join(dir, 'dropship', '_cj_pages'), { recursive: true });
  const log = path.join(dir, 'aufrufe.jsonl');
  return new Promise((res) => {
    const k = spawn(process.execPath, ['--import', path.join(T, 'register.mjs'), path.join(HIER, datei)], {
      cwd: dir,
      env: { PATH: process.env.PATH || '', HOME: dir, CJ_TOKEN: 'attrappe-kein-echter-zugang', SHOPIFY_CLIENT_ID: 'attrappe', SHOPIFY_CLIENT_SECRET: 'attrappe',
        PRUEF_SZENARIO: path.join(T, 'szenario.json'), PRUEF_LOG: log, CJSLEEP: '0', GSLEEP: '0', ...env },
    });
    let aus = '';
    k.stdout.on('data', (d) => { aus += d; });
    k.stderr.on('data', (d) => { aus += d; });
    const uhr = setTimeout(() => k.kill('SIGKILL'), 150000);
    k.on('close', (code) => {
      clearTimeout(uhr);
      const aufrufe = existsSync(log) ? readFileSync(log, 'utf8').split('\n').filter(Boolean).map((z) => JSON.parse(z)) : [];
      const ledgerPfad = path.join(dir, 'dropship', 'cj_niche_done.txt');
      const ledger = existsSync(ledgerPfad) ? readFileSync(ledgerPfad, 'utf8') : '';
      rmSync(dir, { recursive: true, force: true });
      res({ code, aus, aufrufe, ledger });
    });
  });
}

function pruefe(name, r, { dry, listen, anlege, angelegt }) {
  const v = [];
  const detail = new Set(r.aufrufe.filter((a) => a.art === 'cj-detail').map((a) => a.pid));
  const gesetzt = r.aufrufe.filter((a) => a.art === 'shopify-mutation' && a.name === 'productSet').map((a) => a.titel);
  const angelegtTitel = (t) => (dry ? new RegExp('\\[DRY\\][^\\n]*' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).test(r.aus) : gesetzt.includes(t));
  if (r.code !== 0) v.push(`Exit ${r.code}: ${r.aus.trim().split('\n').slice(-2).join(' | ').slice(0, 200)}`);
  const fremd = r.aufrufe.filter((a) => a.art === 'BLOCKIERT' && !/cjdropshipping\.com$/.test(a.host || ''));
  if (fremd.length) v.push('Netzaufruf ausserhalb der Attrappe: ' + [...new Set(fremd.map((a) => a.host))].join(', '));
  if (dry && r.aufrufe.some((a) => a.art === 'shopify-mutation')) v.push('schreibende Shopify-Abfrage im DRY-Lauf');
  for (const pid of angelegt) if (!angelegtTitel(titelVon(pid))) v.push(`Gegenprobe: ${pid} «${titelVon(pid)}» erreicht die Anlage NICHT (Test sonst wertlos)`);
  for (const pid of listen) {
    if (!r.aus.includes('erotik-tor pid=' + pid + ' ')) v.push(`Listen-Tor: kein Protokoll «erotik-tor pid=${pid}»`);
    if (detail.has(pid)) v.push(`Listen-Tor: ${pid} löst eine Detailabfrage aus (CJ-Punkte)`);
    if (angelegtTitel(titelVon(pid))) v.push(`Listen-Tor: ${pid} «${titelVon(pid)}» wird ANGELEGT`);
  }
  for (const pid of anlege) {
    if (!r.aus.includes('skip(erotik-tor) pid=' + pid + ' ')) v.push(`Anlege-Tor: kein Protokoll «skip(erotik-tor) pid=${pid}»`);
    if (!detail.has(pid)) v.push(`Anlege-Tor: ${pid} hatte keine Detailabfrage (Szenario greift nicht)`);
    if (angelegtTitel(titelVon(pid))) v.push(`Anlege-Tor: ${pid} «${titelVon(pid)}» wird ANGELEGT`);
    const imLedger = r.ledger.split('\n').includes('cj:' + pid);
    if (dry && imLedger) v.push(`Anlege-Tor: ${pid} steht im Ledger, obwohl DRY`);
    if (!dry && !imLedger) v.push(`Anlege-Tor: ${pid} fehlt im Ledger (käme bei jedem Lauf wieder)`);
  }
  for (const x of v) f(`VERHALTEN ${name}: ${x}`);
  console.log(`Verhalten ${name}: ${v.length ? v.length + ' Abweichung(en)' : 'ok'} (${angelegt.length} angelegt, ${listen.length} am Listen-Tor, ${anlege.length} am Anlege-Tor gestoppt)`);
}

const [fill, trend, sku] = await Promise.all([
  lauf('cj_category_fill.mjs', { GRP: 'pruef', GROUPS_FILE: path.join(T, 'gruppen.json'), DRY: '1', CAP: '10', MAXPAGE: '1' }),
  lauf('cj_trending_import.mjs', { DRY: '1', CAP: '10', PAGES: '1', PSTART: '1' }),
  // cj_sku_import: «search:silicone plug» macht «Alien Liquid Silicone Butt Plug» relevant (Listen-Tor); die pid:-Aufträge gehen ohne Liste direkt
  // ans Anlege-Tor — darum steht dort auch T-LISTE-ZERLEGT (englischer Detail-Name «Masturb Ation», deutscher Titel neutral).
  lauf('cj_sku_import.mjs', { ITEMS: 'search:silicone plug,search:dog harness leash,pid:T-LISTE-ZERLEGT,pid:T-ANLEGE-DETITEL,pid:T-ANLEGE-DETAILNAME,pid:T-ANLEGE-TEXT,pid:T-R2-POTENZOEL,pid:T-R2-NIPPELRING,pid:T-R2-FESSELN' }),   // Runde 2: die drei Log-Namen des Prüfers R2 direkt ans Anlege-Tor
]);
pruefe('cj_category_fill (DRY)', fill, { dry: true, listen: E.listen_tor, anlege: E.anlege_tor, angelegt: E.angelegt });
pruefe('cj_trending_import (DRY)', trend, { dry: true, listen: E.listen_tor, anlege: E.anlege_tor, angelegt: E.angelegt });
pruefe('cj_sku_import', sku, { dry: false, listen: ['T-LISTE-KLASSE'], anlege: ['T-LISTE-ZERLEGT', ...E.anlege_tor, 'T-R2-POTENZOEL', 'T-R2-NIPPELRING', 'T-R2-FESSELN'], angelegt: ['T-NORMAL-1'] });
console.log(fehler ? `FERTIG: ${fehler} Fehler` : 'FERTIG: OK');
process.exit(fehler ? 1 : 0);
