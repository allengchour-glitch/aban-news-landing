/**
 * Regeln fuer «echte Kaeuferbewertung» — reine Funktionen, kein Netz.
 *
 * Hintergrund: Die Sperre LX-STERNE-0712 in `sections/product-information.liquid` haelt das
 * aggregateRating aus, bis **10 echte Kaeuferbewertungen** vorliegen (Entscheid des Besitzers
 * vom 7.12.2026, Grund: alle Sterne sind importierte Lieferanten-Bewertungen; Googles
 * Review-Richtlinien und UWG Art. 3). Dieses Werkzeug misst, wie viele es heute sind.
 *
 * QUELLE (gelesen 1.1.2027, judge.me/help/en/articles/8403775-verified-status-of-judge-me-reviews):
 * als verifiziert gelten `confirmed-buyer`, `buyer`, `verified-purchase`,
 * `semi-verified-purchase`, `admin`; dazu `customer-account` (Shopify Customer Accounts).
 * Nicht verifiziert: `nothing`, `not-yet`, `unconfirmed-buyer`.
 */

/** Die Werte, die Judge.me selbst als verifiziert fuehrt. */
export const VERIFIZIERT = new Set([
  'confirmed-buyer',
  'buyer',
  'verified-purchase',
  'semi-verified-purchase',
  'admin',
  'customer-account',
]);

/** Herkunftswerte, die eine eingespielte Lieferanten-Bewertung bedeuten. */
export const EINGESPIELT = new Set(['import', 'api']);

/**
 * Urteil ueber EINE Bewertung.
 * Drei Arten: `echt` (verifizierter Kaeufer, nicht eingespielt), `eingespielt`
 * (Lieferanten-Import), `unbestaetigt` (weder noch).
 *
 * 🚨 «admin» heisst von Judge.mes Leuten von Hand bestaetigt und gilt dort als verifiziert,
 * ist aber KEIN Kaeufernachweis aus einer Bestellung dieses Shops. Darum wird es getrennt
 * gezaehlt und NICHT auf die Schwelle von 10 angerechnet.
 */
export function urteil(r) {
  if (!r || typeof r !== 'object') return 'unbestaetigt';
  const q = String(r.source ?? '').toLowerCase().trim();
  const v = String(r.verified ?? '').toLowerCase().trim();
  // Die Herkunft geht vor: eine eingespielte Bewertung ist nie ein Kaeufernachweis,
  // auch wenn das Feld `verified` etwas anderes behauptet (die API kann beim Import
  // einen Wert mitbekommen haben).
  if (EINGESPIELT.has(q)) return 'eingespielt';
  if (v === 'admin') return 'von-hand';
  return VERIFIZIERT.has(v) ? 'echt' : 'unbestaetigt';
}

/** Zaehlt eine Liste von Bewertungen nach Urteilsart. */
export function zaehlen(liste) {
  const z = { echt: 0, eingespielt: 0, 'von-hand': 0, unbestaetigt: 0, gesamt: 0 };
  for (const r of liste ?? []) {
    z[urteil(r)] += 1;
    z.gesamt += 1;
  }
  return z;
}

/**
 * Ist die Schwelle erreicht, ab der die Sperre fallen darf?
 * Nur `echt` zaehlt — nicht `von-hand`, nicht `eingespielt`.
 */
export const SCHWELLE = 10;
export function schwelleErreicht(z) {
  return Number(z?.echt ?? 0) >= SCHWELLE;
}
