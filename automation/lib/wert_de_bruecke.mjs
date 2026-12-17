// 🇩🇪 17.12.2026 Reste (dropship/NEUIMPORT-QUALITAET-1712.md «Reste 17.12.»): englische Farbphrasen schon beim Import übersetzen.
// Die Importer kannten nur ganze Werte (farben_de.json); «Black Sleeve», «Green Floral» blieben englisch, bis der Katalog-Lauf
// (variant_value_clean, Cursor über 51k Produkte) oder die KI (60/Tag) Tage später vorbeikam. Diese Brücke fragt EINMAL je
// Produkt denselben Tabellen-Übersetzer mit denselben Toren (automation/wert_de_cli.py → variant_value_clean.option_plan).
// Jeder Fehler, Zeitüberschreitung oder rote Kanarien → Werte unverändert (Import läuft wie bisher).
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const CLI = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'wert_de_cli.py');
let OK = null;
export function brueckeOk() {
  if (OK === null) {
    try { const r = spawnSync('python3', [CLI, '--selbsttest'], { encoding: 'utf8', timeout: 30000 }); OK = r.status === 0; }
    catch { OK = false; }
    if (!OK) console.error('wert_de_bruecke: Kanarien rot — Farbwerte bleiben wie bisher (nur farben_de.json)');
  }
  return OK;
}
/** werte (Array) → gleich lange Liste, übersetzt wo die Tabelle jedes Wort kennt; sonst die Eingabe. */
export function wertDeListe(werte, titel = '') {
  if (!Array.isArray(werte) || !werte.length || !brueckeOk()) return werte;
  try {
    const r = spawnSync('python3', [CLI], { input: JSON.stringify({ titel, werte }), encoding: 'utf8', timeout: 20000 });
    const out = JSON.parse(r.stdout || '{}').werte;
    if (!Array.isArray(out) || out.length !== werte.length) return werte;
    if (new Set(out.map(x => String(x).trim().toLowerCase())).size !== new Set(werte.map(x => String(x).trim().toLowerCase())).size) return werte;
    return out.map(String);
  } catch { return werte; }
}
