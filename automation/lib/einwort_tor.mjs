// 🏷️ Einwort-Tor für die CJ-Importer (22.12.2026, dropship/einwort-titel-2212/).
// Anlass: rund 490 aktive Produkte hiessen «Schuhe», «Kleidungsstück», «Regenachtstrasse» — die Text-KI lieferte ein einziges Wort und kein Importer
// fragte nach. Google-Gratis-Einträge (wichtigster Kanal) finden solche Titel kaum. Regel: automation/data/einwort_regel.json, gemeinsam mit
// automation/einwort_titel.py (Wache/Schreiber). Ablauf: Titel = ein Wort/Platzhalter → EIN zweiter Text-Versuch mit dem Datenblatt →
// bleibt er schlecht: Produkt überspringen, Zeile in dropship/_einwort_tor.tsv (die Wache zählt sie); nach VERSUCHE Anläufen «endgueltig» (Aufrufer quittiert).
// Selbsttest: /opt/node22/bin/node automation/lib/einwort_tor_test.mjs
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const HIER = dirname(fileURLToPath(import.meta.url));
const REGEL = JSON.parse(fs.readFileSync(join(HIER, '..', 'data', 'einwort_regel.json'), 'utf8'));
const RX_PLATZ = new RegExp(REGEL.platzhalter, 'i');
const RX_MENGE = /\s*(?:·\s*\d+\s*(?:Stück|Stk\.?)|\(\s*\d+\s*(?:Stück|Stk\.?)\s*\))\s*$/i;
export const MELDUNG = process.env.EINWORT_LEDGER || join(HIER, '..', '..', 'dropship', '_einwort_tor.tsv');
export const VERSUCHE = 3;

/** Zwilling von einwort_titel.ist_einwort (Python). */
export function istEinwort(titel) {
  let t = String(titel || '').replace(/[‐‑‒⁃]/g, '-').replace(/\s+/g, ' ').trim().replace(RX_MENGE, '');
  t = t.replace(/^[ .,;:!·–|-]+|[ .,;:!·–|-]+$/g, '');
  if (!t || RX_PLATZ.test(t)) return true;
  if (t.includes(' ')) return false;
  return !(REGEL.neutral_bindestrich[t.toLowerCase()] ?? t).includes('-') && !t.includes('/');
}

/** Datenblatt für den zweiten Versuch: Material, Varianten, dann die Beschreibung (die Prompt-Kappe schneidet hinten ab). */
export function datenblatt(d = {}, feats = '') {
  const liste = (x) => (Array.isArray(x) ? x : [x]).filter(Boolean).join(', ');
  const varianten = (d?.variants || []).map(v => v?.variantKey || v?.variantNameEn || '').filter(Boolean).slice(0, 6).join(' | ');
  return [liste(d?.materialNameEnSet || d?.materialNameEn) && 'Material: ' + liste(d.materialNameEnSet || d.materialNameEn),
    varianten && 'Variants: ' + varianten, feats].filter(Boolean).join('\n');
}

export function hinweis(titel) {
  return ` · WICHTIG: Der vorige Titel «${String(titel || '').slice(0, 60)}» war unbrauchbar (nur ein Wort). Der Titel braucht 25 bis 60 Zeichen: zuerst das gängige deutsche Warenwort, dann ein bis zwei Merkmale, die in Name oder Features stehen (Material, Form, Funktion, Zielgruppe, Mass).`;
}

/** Meldet einen Übersprung; Rückgabe true = schon VERSUCHE-mal gescheitert (Aufrufer quittiert im Import-Ledger). Fehler stören den Import nie. */
export function melden(pid, titel, nameEn, datei = MELDUNG) {
  try {
    const sauber = (s) => String(s || '').replace(/\s+/g, ' ').slice(0, 120);
    fs.appendFileSync(datei, [new Date().toISOString(), sauber(pid), sauber(titel), sauber(nameEn)].join('\t') + '\n');
    return fs.readFileSync(datei, 'utf8').split('\n').filter(z => z.split('\t')[1] === String(pid)).length >= VERSUCHE;
  } catch { return false; }
}

/** erzeugen(nameEn, feats, kat) = Textfunktion des Importers; saeubern(g2) = seine Wachen (Marke, Sprache) → g oder null.
 *  → {ok:true, g, nachgebessert} oder {ok:false, titel}. Wirft nie. */
export async function einwortTor({ g, nameEn = '', d = {}, feats = '', kat = '', erzeugen, saeubern = (x) => x }) {
  if (!istEinwort(g?.title)) return { ok: true, g, nachgebessert: false };
  let g2 = null;
  try { g2 = await erzeugen(nameEn, datenblatt(d, feats), kat + hinweis(g?.title)); if (g2) g2 = saeubern(g2); } catch { g2 = null; }
  if (g2 && g2.title && g2.html && !istEinwort(g2.title)) return { ok: true, g: g2, nachgebessert: true };
  return { ok: false, titel: String(g?.title || '') };
}
