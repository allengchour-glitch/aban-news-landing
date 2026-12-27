// ⚖️ Rechts- und Namens-Tor für Neuware (27.12.2026). Die Regeln gehören der zweiten Sitzung auf main und liegen hier WORTGLEICH: recht_sperre.mjs, text_sauber.mjs, text_vokabular.mjs
// (Änderungen nur dort; automation/lib/neuware_tore_test.mjs --main meldet, wenn unsere Kopien abweichen). Anlass, SHARED-MEMORY.md auf main: 72 aktive Artikel gehörten nicht in den Verkauf
// (Radarwarner, Laserpointer, Funkgeräte, IPL, farbige Kontaktlinsen, Helme ohne Norm …), rund 6'650 Namen trugen englische Wörter («Silk-Schal», «Chunky Heel Sandalen») — alles aus unseren Importern.
import { rechtSperre } from './recht_sperre.mjs';
import { titelEnglisch, titelWirkung, saeubern } from './text_sauber.mjs';

/** Darf die Ware gar nicht angelegt werden? → «kennung: Grund» oder ''. Fällt die Regel aus, wird NICHT angelegt (rechtlich heikel ist teurer als ein verlorener Import). */
export function rechtTor({ titel = '', text = '' } = {}) {
  try { const t = rechtSperre({ title: titel, description: text }); return t.length ? `${t[0].kennung}: ${t[0].grund}` : ''; } catch (e) { return 'regel-fehler: ' + String(e?.message || e).slice(0, 80); }
}
/** Was am Namen stört → [Text …], leer = gut. Wirft nie. */
export function namensMaengel(titel) {
  try { const w = titelEnglisch(titel); return [...(w.length ? [`englische Wörter: ${[...new Set(w)].join(', ')}`] : []), ...(titelWirkung(titel) ? ['Wirkversprechen im Titel'] : [])]; } catch { return []; }
}
/** Lieferantentext säubern (Wort-für-Wort-Übersetzungen, englischer Name am Satzanfang, doppelte Blöcke). Bei einem Fehler oder leerem Ergebnis bleibt der Text, wie er war. */
export function textSauber(html, { typ = '', kategorie = '', kind = false } = {}) {
  try { const neu = saeubern(html, { typ, kategorie, kind }); return neu && neu.replace(/<[^>]+>/g, '').trim() ? neu : html; } catch { return html; }
}
