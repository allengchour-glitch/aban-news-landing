// 🥈 Silber-Tor für die CJ-Importer (21.12.2026, dropship/SILBER-STAU-2112.md).
// Anlass: Der Wächter `silber-waechter.yml` auf main hielt seit 12.12. täglich an (67 aktive Treffer > Obergrenze 25):
// die Importer dieses Zweigs (cj_category_fill, cj_sku_import) legten Silber mit Feingehaltsangabe («925», «S925», «Sterling» …)
// AKTIV an, weil ihnen das Tor fehlte, das main in `cj_import_guard.mjs` hat. Betreiber-Regel 17.11.2026: solche Produkte
// sind bis zur Antwort der Edelmetallkontrolle nicht im Verkauf → gar nicht erst anlegen.
// Die Regel selbst steht in `silber_feingehalt.mjs` (wörtliche Kopie von origin/main, dort getestet: 527 Prüfungen).
// Geprüft wird der deutsche Text (Titel, Beschreibung inkl. Faktenblock) UND die CJ-Quelle (englischer Name, Beschreibung,
// Material, Variantennamen): die Text-KI kann «925» weglassen, die Ware bleibt trotzdem Feingehalt-Silber.
import { silberFeingehalt, belegText } from './silber_feingehalt.mjs';

export const SILBER_GRUND = 'silber-feingehalt';

/** Rückgabe null (durch) oder {grund:'silber-feingehalt', beleg} (nicht anlegen). */
export function silberSperre({ title = '', html = '', quelleName = '', quelleText = '', varianten = [] } = {}) {
  const deutsch = silberFeingehalt({ title, description: html });
  const quelle = silberFeingehalt({
    title: quelleName,
    description: quelleText,
    options: (varianten || []).filter(Boolean).length ? [{ name: 'Variante', values: (varianten || []).filter(Boolean).map(String) }] : undefined,
  });
  if (deutsch.treffer) return { grund: SILBER_GRUND, beleg: belegText(deutsch) };
  if (quelle.treffer) return { grund: SILBER_GRUND, beleg: 'CJ ' + belegText(quelle) };
  return null;
}
