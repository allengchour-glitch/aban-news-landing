// shopify_takt.mjs — Node-Seite des gemeinsamen Shopify-Eimers (13.12.2026). Begruendung und Regeln: shopify_takt.py.
// Absichtlich KEINE eigene Buchfuehrung: Node hat kein flock, und zwei Implementierungen wuerden auseinanderlaufen.
// Jeder Aufruf fragt die Python-CLI (~40 ms, klein gegen eine Shopify-Antwort) und schlaeft dann asynchron.
// Nutzung:  import { takt, melden } from './shopify_takt.mjs';
//           await takt(query);  const j = await r.json();  const w = await melden(j, query);  // w>0 = gedrosselt, so lange warten
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
const PY = fileURLToPath(new URL('./shopify_takt.py', import.meta.url));
const AUS = process.env.SHOPIFY_TAKT_AUS === '1';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const skript = () => (process.argv[1] || '?').split('/').pop();
export const abfrageHash = q => (q ? createHash('sha1').update(q).digest('hex').slice(0, 12) : '');
export const bilanz = { n: 0, s: 0 };

function cli(args, input) {
  // Fehler der Buchfuehrung duerfen den Shopify-Aufruf nie verhindern -> 0 (die Eimer-Etikette bleibt als Netz).
  try {
    const r = spawnSync('python3', [PY, ...args, '--skript', skript()], { input, encoding: 'utf8', timeout: 15000 });
    const w = parseFloat((r.stdout || '').trim());
    return Number.isFinite(w) ? w : 0;
  } catch { return 0; }
}

export function reservieren(query, { kosten, vorrang } = {}) {
  if (AUS) return 0;
  const a = ['--reservieren', kosten == null ? '-' : String(kosten)];
  const h = abfrageHash(query); if (h) a.push('--abfrage-hash', h);
  if (vorrang) a.push('--vorrang');
  return cli(a);
}

export async function takt(query, opts = {}) {
  const w = reservieren(query, opts);
  if (w > 0) { bilanz.n++; bilanz.s += w; await sleep(w * 1000); }
  return w;
}

export async function melden(j, query) {
  if (AUS || !j || typeof j !== 'object') return 0;
  const a = ['--melden']; const h = abfrageHash(query); if (h) a.push('--abfrage-hash', h);
  // nur extensions + errors weitergeben (Antworten koennen gross sein)
  return cli(a, JSON.stringify({ extensions: j.extensions, errors: j.errors }));
}
