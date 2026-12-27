/**
 * cj_pid.mjs — EINE Lesestelle für «Artikelnummer → CJ-Produktnummer (pid)» (27.12.2026).
 *
 * Quellen, in dieser Rangfolge:
 *   dropship/_cj_pid_cache.json            bei CJ nachgeschlagen (cj_reviews_import, 10 Punkte je Nummer)
 *   dropship/_cj_pid_abgeleitet.json       gratis abgeleitet (automation/cj_pid_aufloesen.py): «belegt» = bewiesen, «abgeleitet» = ~99 %
 * Abgeleitete Nummern nur dort verwenden, wo danach noch ein Tor steht (Reel-Motor: Bildurteil «Film zeigt anderes Produkt»).
 * Bewertungen, Bestellungen, Preise und Lager lesen NUR bewiesene Nummern: pidSpeicher() ohne Option.
 *
 * pidNotieren(): Die Importer kennen beim Anlegen beide Nummern — sie schreiben sie hier mit, dann muss niemand mehr raten.
 * Schlüssel ist immer die ERSTE Varianten-Artikelnummer ohne «CJ-».
 */
import fs from 'node:fs';

const CACHE = 'dropship/_cj_pid_cache.json', ABGELEITET = 'dropship/_cj_pid_abgeleitet.json', NOTIZ = 'dropship/_cj_sku_pid.tsv';
const lesen = f => { try { return JSON.parse(fs.readFileSync(f, 'utf8')) || {}; } catch { return {}; } };

export const ohneVorsatz = sku => String(sku || '').trim().replace(/^CJ-/i, '').trim();
export const istPidForm = p => /^\d{15,}$/.test(String(p || '')) || /^[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}$/i.test(String(p || ''));

/** → { «Artikelnummer ohne CJ-»: pid }. abgeleitet:true nimmt die nicht bewiesenen dazu. */
export function pidSpeicher({ abgeleitet = false, cache = CACHE, datei = ABGELEITET } = {}) {
  const a = lesen(datei);
  return { ...(abgeleitet ? a.abgeleitet || {} : {}), ...(a.belegt || {}), ...lesen(cache) };
}

/** Beim Anlegen eines Produkts notieren; ein Fehler hier darf nie einen Import stoppen. */
export function pidNotieren(sku, pid, datei = NOTIZ) {
  const s = ohneVorsatz(sku), p = String(pid || '').trim();
  if (!s || istPidForm(s) || !istPidForm(p) || /[\t\n]/.test(s)) return false;
  try { fs.appendFileSync(datei, `${s}\t${p}\t${new Date().toISOString().slice(0, 10)}\n`); return true; } catch { return false; }
}
