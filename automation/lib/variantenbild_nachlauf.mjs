// variantenbild_nachlauf.mjs — zu kleine CJ-Variantenbilder gleich nach dem Import vergrössern (17.12.2026).
//
// BEFUND (Merchant «image_too_small», HYPD 17.12. 10:31 UTC): 65 lebende, aktive Angebote an 4 Bekleidungs-Importen vom selben
// Morgen (04:45–07:10 UTC) gesperrt — CJ liefert die Farbbilder mit 203–249 px, Google verlangt für Bekleidung 250×250 und ab
// 31.01.2027 für alle 500×500. variantenbild_500.py vergrösserte sie bisher erst im Tageslauf (~16:30 UTC, Bulk) — Merchant war
// schneller. Darum stösst der Importer nach dem Anhängen der Variantenbilder einen Nachlauf NUR für dieses Produkt an.
//
// Abgekoppelt (detached, eigener Prozess): der Import wartet nicht. VERZOEGERUNG, weil Shopify die eben angehängten Bilder erst
// verarbeitet (ohne Masse wählt waehlen() nichts). Was der Nachlauf verpasst, fängt `variantenbild_500.py --frisch` (stündlich,
// fixer_keepalive) und der Tageslauf. Ledger und Regel sind dieselben (dropship/_variantenbild_500.tsv, waehlen()).
import { spawn } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
export const VERZOEGERUNG_S = 150;

/** Shell-Befehl für den Nachlauf eines Produkts (rein, für den Test). Nur numerische IDs — nichts aus Lieferantentext in die Shell. */
export function nachlaufBefehl(productId, verzoegerung = VERZOEGERUNG_S) {
  const id = String(productId || '').split('/').pop();
  if (!/^\d{6,20}$/.test(id)) return null;
  return `sleep ${Number(verzoegerung) | 0}; SCHARF=1 WORKERS=2 timeout 900 python3 automation/variantenbild_500.py --produkt ${id} >> /tmp/variantenbild_500_import.log 2>&1`;
}

/** Startet den Nachlauf abgekoppelt; gibt true zurück, wenn gestartet. Wirft nie (Import darf daran nicht scheitern). */
export function starteNachlauf(productId) {
  try {
    if (process.env.VARIANTENBILD_NACHLAUF === '0') return false;
    const befehl = nachlaufBefehl(productId);
    if (!befehl) return false;
    const k = spawn('bash', ['-c', befehl], { cwd: REPO, detached: true, stdio: 'ignore' });
    k.unref();
    return true;
  } catch { return false; }
}
