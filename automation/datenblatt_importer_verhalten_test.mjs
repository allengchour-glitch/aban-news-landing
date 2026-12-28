// Verhaltenstest Datenblatt-Tor (22.12.2026): die drei echten CJ-Importer LAUFEN gegen die Attrappe aus erotik_tor_test/ (kein Netz, eigener Arbeitsordner) mit
// drei neutral benannten Waren, deren Gefahr nur in der CJ-Beschreibung steht, und einer Gegenprobe. Geprüft: Protokoll, keine Text-KI-Anlage, Quittung + Meldung nur scharf.
//   /opt/node22/bin/node automation/datenblatt_importer_verhalten_test.mjs   (~5 s)
import fs from 'node:fs';
import { spawn } from 'node:child_process';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HIER = path.dirname(fileURLToPath(import.meta.url)), T = path.join(HIER, 'erotik_tor_test');
const SZ = { seite: 1, einzel: [], liste: [
  { pid: 'D-GPS', productNameEn: 'Mini Pet Collar Tag Waterproof', categoryName: 'Pet Collars', sellPrice: '8.90', description: '<p>GPS fence.</p><p>Voice&nbsp;monitoring: call back the number</p>' },
  { pid: 'D-PEROXID', productNameEn: 'Mint Strips 14 Pairs', categoryName: 'Skin Care', sellPrice: '6.10', description: 'Teeth care. Ingredients: Glycerol 36%, Hydrogen Peroxide 6%' },
  { pid: 'D-KETTE', productNameEn: 'Stainless Iron Drawstring Necklace', productName: '["不锈铁宠物牵引绳","大型狗狗蛇链"]', categoryName: 'Pet Collars', sellPrice: '7.20', description: 'Material: Stainless steel. Package includes 1 piece.' },   // 28.12.2026: nur der chinesische Name verrät das Zughalsband ohne Stopp
  { pid: 'D-NORMAL', productNameEn: 'Anti-Pull Dog Harness And Leash Set', categoryName: 'Pet Harnesses', sellPrice: '8.90', description: 'Material: Nylon. Package includes 1 piece.' }],
titel: { 'Mini Pet Collar Tag Waterproof': 'Wasserdichter Anhänger fürs Hundehalsband', 'Mint Strips 14 Pairs': 'Minzstreifen im Set für jeden Tag', 'Stainless Iron Drawstring Necklace': 'Halskette aus Edelstahl', 'Anti-Pull Dog Harness And Leash Set': 'Anti-Zug-Hundegeschirr mit Leine' } };
let fehler = 0;
function lauf(datei, env) {
  const dir = fs.mkdtempSync(path.join(tmpdir(), 'datenblattimp-')); fs.mkdirSync(path.join(dir, 'dropship', '_cj_pages'), { recursive: true });
  const sz = path.join(dir, 'sz.json'), log = path.join(dir, 'log.jsonl'), tsv = path.join(dir, 'tor.tsv'); fs.writeFileSync(sz, JSON.stringify(SZ));
  return new Promise((res) => {
    const k = spawn(process.execPath, ['--import', path.join(T, 'register.mjs'), path.join(HIER, datei)], { cwd: dir, env: { PATH: process.env.PATH || '', HOME: dir, CJ_TOKEN: 'attrappe', SHOPIFY_CLIENT_ID: 'attrappe', SHOPIFY_CLIENT_SECRET: 'attrappe',
      PRUEF_SZENARIO: sz, PRUEF_LOG: log, CJSLEEP: '0', GSLEEP: '0', DATENBLATT_LEDGER: tsv, ...env } });
    let aus = ''; k.stdout.on('data', d => { aus += d; }); k.stderr.on('data', d => { aus += d; });
    const uhr = setTimeout(() => k.kill('SIGKILL'), 100000), lies = (p) => fs.existsSync(p) ? fs.readFileSync(p, 'utf8') : '';
    k.on('close', (code) => { clearTimeout(uhr); const r = { code, aus, log: lies(log), tsv: lies(tsv), ledger: lies(path.join(dir, 'dropship', 'cj_niche_done.txt')) }; fs.rmSync(dir, { recursive: true, force: true }); res(r); });
  });
}
function pruefe(name, r, dry) {
  const v = [], da = (pid) => { const t = SZ.titel[SZ.liste.find(p => p.pid === pid).productNameEn]; return dry ? r.aus.split('\n').some(z => z.includes('[DRY]') && z.includes(t)) : r.log.includes('"productSet"') && r.log.includes(t); };
  if (r.code !== 0) v.push(`Exit ${r.code}: ${r.aus.trim().split('\n').slice(-2).join(' | ').slice(0, 200)}`);
  if (!da('D-NORMAL')) v.push('Gegenprobe erreicht die Anlage nicht (Test sonst wertlos)');
  for (const [pid, regel] of [['D-GPS', 'mithoeren'], ['D-PEROXID', 'zahn-peroxid'], ['D-KETTE', 'hund-zwanghalsband']]) {
    if (!r.aus.includes(`skip(datenblatt) ${regel}`)) v.push(`${pid}: kein Protokoll`);
    if (da(pid)) v.push(`${pid} wird ANGELEGT`);
    if (r.ledger.split('\n').includes('cj:' + pid) === dry) v.push(`${pid}: Quittung ${dry ? 'trotz DRY' : 'fehlt'}`);
    if (new RegExp(`\\t${name}\\t${pid}\\t${regel}\\t`).test(r.tsv) === dry) v.push(`${pid}: Meldung ${dry ? 'trotz DRY' : 'fehlt'}`);
  }
  fehler += v.length; console.log(`Verhalten ${name}${dry ? ' (DRY)' : ''}: ${v.length ? v.join(' · ') : 'ok'}`);
}
const [a, b, c] = await Promise.all([lauf('cj_category_fill.mjs', { GRP: 'pruef', GROUPS_FILE: path.join(T, 'gruppen.json'), DRY: '1', CAP: '10', MAXPAGE: '1' }), lauf('cj_trending_import.mjs', { DRY: '1', CAP: '10', PAGES: '1', PSTART: '1' }),
  lauf('cj_sku_import.mjs', { ITEMS: 'pid:D-GPS,pid:D-PEROXID,pid:D-KETTE,pid:D-NORMAL' })]);
pruefe('cj_category_fill', a, true); pruefe('cj_trending_import', b, true); pruefe('cj_sku_import', c, false);
console.log(fehler ? `Datenblatt-Verhalten: ${fehler} Fehler` : 'Datenblatt-Verhalten: 3/3 ok'); process.exit(fehler ? 1 : 0);
