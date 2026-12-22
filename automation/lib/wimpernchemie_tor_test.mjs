// wimpernchemie_tor_test.mjs — VERHALTENSTEST (22.12.2026): die drei echten CJ-Importer laufen ohne Netz gegen Attrappen (../erotik_tor_test/register.mjs, eigenes Szenario).
// Listen-Tor: Protokoll, keine Detailabfrage, keine Anlage. Anlege-Tor: Protokoll, keine Anlage, Ledger nur scharf. Gegenprobe: Augenbrauenfarbe, Mascara und falsche Wimpern
// ERREICHEN die Anlage. --mutation: je Importer eine Kopie ohne das Tor MUSS rot werden.   node automation/lib/wimpernchemie_tor_test.mjs [--mutation]
import { readFileSync, writeFileSync, existsSync, mkdtempSync, mkdirSync, rmSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const AUTO = path.dirname(path.dirname(fileURLToPath(import.meta.url))), T = path.join(AUTO, 'erotik_tor_test');
const SZP = path.join(T, 'szenario_wimpern.json'), SZ = JSON.parse(readFileSync(SZP, 'utf8'));
const titel = (pid) => { const p = SZ.liste.find((x) => x.pid === pid); return SZ.titel[p.detailName || p.productNameEn]; };

function lauf(datei, env) {
  const dir = mkdtempSync(path.join(tmpdir(), 'wimpernimp-')), log = path.join(dir, 'aufrufe.jsonl');
  mkdirSync(path.join(dir, 'dropship', '_cj_pages'), { recursive: true });
  return new Promise((res) => {
    const k = spawn(process.execPath, ['--import', path.join(T, 'register.mjs'), datei], { cwd: dir, env: { PATH: process.env.PATH || '', HOME: dir, CJ_TOKEN: 'attrappe', SHOPIFY_CLIENT_ID: 'attrappe',
      SHOPIFY_CLIENT_SECRET: 'attrappe', PRUEF_SZENARIO: SZP, PRUEF_LOG: log, CJSLEEP: '0', GSLEEP: '0', LIEFERUMFANG_LEDGER: path.join(dir, 'l.tsv'), ...env } });
    let aus = ''; k.stdout.on('data', (d) => { aus += d; }); k.stderr.on('data', (d) => { aus += d; });
    const uhr = setTimeout(() => k.kill('SIGKILL'), 150000);
    k.on('close', (code) => {
      clearTimeout(uhr);
      const lies = (p) => (existsSync(p) ? readFileSync(p, 'utf8') : '');
      const r = { code, aus, aufrufe: lies(log).split('\n').filter(Boolean).map((z) => JSON.parse(z)), ledger: lies(path.join(dir, 'dropship', 'cj_niche_done.txt')).split('\n') };
      rmSync(dir, { recursive: true, force: true }); res(r);
    });
  });
}
function pruefe(r, dry, listen, anlege, angelegt) {
  const v = [], detail = new Set(r.aufrufe.filter((a) => a.art === 'cj-detail').map((a) => a.pid));
  const gesetzt = r.aufrufe.filter((a) => a.art === 'shopify-mutation' && a.name === 'productSet').map((a) => a.titel);
  const da = (pid) => (dry ? r.aus.split('\n').some((z) => z.includes('[DRY]') && z.includes(titel(pid))) : gesetzt.includes(titel(pid)));
  if (r.code !== 0) v.push(`Exit ${r.code}: ${r.aus.trim().split('\n').slice(-2).join(' | ').slice(0, 200)}`);
  for (const p of angelegt) if (!da(p)) v.push(`Gegenprobe ${p} erreicht die Anlage nicht`);
  for (const p of listen) { if (!r.aus.includes(`wimpernchemie pid=${p} `)) v.push(`Listen-Tor ohne Protokoll ${p}`); if (detail.has(p)) v.push(`Detailabfrage trotz Listen-Tor ${p}`); if (da(p)) v.push(`${p} ANGELEGT`); }
  for (const p of anlege) {
    if (!r.aus.includes(`skip(wimpernchemie) pid=${p} `)) v.push(`Anlege-Tor ohne Protokoll ${p}`);
    if (da(p)) v.push(`${p} ANGELEGT`);
    if (r.ledger.includes('cj:' + p) === dry) v.push(`Ledger ${p}: ${dry ? 'steht trotz DRY' : 'fehlt'}`);
  }
  return v;
}
const FAELLE = [
  ['cj_category_fill', { GRP: 'pruef', GROUPS_FILE: path.join(T, 'gruppen.json'), DRY: '1', CAP: '10', MAXPAGE: '1' }, true, SZ.listen, SZ.anlege, SZ.angelegt],
  ['cj_trending_import', { DRY: '1', CAP: '10', PAGES: '1', PSTART: '1' }, true, SZ.listen, SZ.anlege, SZ.angelegt],
  ['cj_sku_import', { ITEMS: 'search:eyelash perming kit,' + [...SZ.anlege, SZ.angelegt[0]].map((p) => 'pid:' + p).join(',') }, false, ['W-LISTE-WELLE'], SZ.anlege, [SZ.angelegt[0]]],
];
let fehler = 0;
const mut = process.argv.includes('--mutation');
await Promise.all(FAELLE.map(async ([n, env, dry, ...soll]) => {
  if (!mut) { const v = pruefe(await lauf(path.join(AUTO, n + '.mjs'), env), dry, ...soll); fehler += v.length; for (const x of v) console.log(`  FEHLER ${n}: ${x}`); console.log(`Verhalten ${n}: ${v.length || 'ok'}`); return; }
  // Mutant: das Tor im Anlege- bzw. Listen-Zweig nie wahr; die Kopie liegt neben dem Original (relative Importe) und wird immer entfernt
  const q = readFileSync(path.join(AUTO, n + '.mjs'), 'utf8');
  for (const [name, re] of [['Listen-Tor', /wimpernTor\(\{\s*cjName:/], ['Anlege-Tor', /wimpernTor\(\{\s*titel:/]]) {
    const kopie = path.join(AUTO, `.mut_wimpern_${process.pid}_${name[0]}_${n}.mjs`);
    try {
      if (!re.test(q)) { fehler++; console.log(`  ANKER FEHLT ${n} ${name}`); continue; }
      writeFileSync(kopie, q.replace(re, (m) => "''&&" + m));
      const v = pruefe(await lauf(kopie, env), dry, ...soll), an = v.some((x) => /ANGELEGT|Detailabfrage|ohne Protokoll/.test(x));
      if (!an) fehler++; console.log(`  ${an ? 'erkannt' : 'ÜBERLEBT'}: ${n} ohne ${name}`);
    } finally { rmSync(kopie, { force: true }); }
  }
}));
console.log(fehler ? `FERTIG: ${fehler} Fehler` : 'FERTIG: OK');
process.exit(fehler ? 1 : 0);
