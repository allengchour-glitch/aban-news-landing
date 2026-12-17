// 📏 17.12.2026 — Grösse mit Punkt im CJ-Variantenschlüssel (dropship/NEUIMPORT-QUALITAET-1712.md)
// CJ liefert «White-41» neben «Yellow-36.» und «Black-50.». isSize('36.') ist falsch → der ganze Schlüssel wurde zur
// FARBE («Yellow-36.»), die Option Grösse bekam sizes[0] — die Kundin sah «Yellow-38. / 36» und bestellte blind.
// EINE Regel: data/punktgroesse_regel.json = automation/punktgroesse.py (Bestand + Wächter PUNKTGROESSE).
// Eingehängt in parseVar von cj_category_fill.mjs, cj_trending_import.mjs und cj_variant_backfill.mjs.
import fs from 'node:fs';

export const REGEL = JSON.parse(fs.readFileSync(new URL('../data/punktgroesse_regel.json', import.meta.url), 'utf8'));
const KEY_PUNKT = new RegExp(REGEL.key_punkt, 'g');
const KEY_KOMMA = new RegExp(REGEL.key_komma);
const WERT_PUNKT = new RegExp(REGEL.wert_punkt);

/** Roher CJ-variantKey → derselbe Schlüssel ohne Grössen-Punkt («Yellow-36.» → «Yellow-36», «Pink, 34.» → «Pink-34»). */
export function keyNorm(k = '') {
  let t = String(k ?? '').trim();
  const m = t.match(KEY_KOMMA);
  if (m) t = `${m[1].trim()}-${m[2]}`;
  return t.replace(KEY_PUNKT, '$1');
}

/** Shop-Optionswert (Farbe) mit eingebackener Punkt-Grösse → [farbe, grösse] oder null. */
export function wertPunkt(w = '') {
  const m = String(w ?? '').trim().match(WERT_PUNKT);
  return m ? [m[1].trim(), m[2]] : null;
}

export function kanarienGruen() {
  const a = REGEL.kanarien_key.every(([ein, aus]) => keyNorm(ein) === aus);
  const b = REGEL.kanarien_wert.every(([ein, aus]) => JSON.stringify(wertPunkt(ein)) === JSON.stringify(aus));
  return a && b;
}

// 📏 17.12.2026 Reste — DREISTELLIGE Grösse («Lila-200.», «Grau-100», «Schwarz-175»): nur reine Zahl 100–249 UND
// Produktname mit Kleidung/Schuh/Baby/Kind (REGEL.drei). Kanarien: «V100», «200ml», «Modell 300», «Lamp-200» bleiben keine Grösse.
const DREI_ZAHL = new RegExp(REGEL.drei.zahl);
const DREI_KONTEXT = new RegExp(REGEL.drei.kontext, 'i');
export function dreiGroesse(teil = '', name = '') {
  return DREI_ZAHL.test(String(teil ?? '').trim()) && DREI_KONTEXT.test(String(name ?? ''));
}
export function dreiKanarienGruen() {
  return REGEL.drei.kanarien.every(([t, n, soll]) => dreiGroesse(t, n) === soll);
}
