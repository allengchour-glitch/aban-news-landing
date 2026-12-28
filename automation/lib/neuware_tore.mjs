// ⚖️ Rechts- und Namens-Tor für Neuware (27.12.2026). Die Regeln gehören der zweiten Sitzung auf main und liegen hier WORTGLEICH: recht_sperre.mjs, text_sauber.mjs, text_vokabular.mjs
// (Änderungen nur dort; automation/lib/neuware_tore_test.mjs --main meldet, wenn unsere Kopien abweichen). Anlass, SHARED-MEMORY.md auf main: 72 aktive Artikel gehörten nicht in den Verkauf
// (Radarwarner, Laserpointer, Funkgeräte, IPL, farbige Kontaktlinsen, Helme ohne Norm …), rund 6'650 Namen trugen englische Wörter («Silk-Schal», «Chunky Heel Sandalen») — alles aus unseren Importern.
import { rechtSperre } from './recht_sperre.mjs';
import fs from 'node:fs';
import { titelEnglisch, titelWirkung, saeubern } from './text_sauber.mjs';

// Eigene Ergänzung (28.12.2026): Baby- und Kleinkindware ohne Prüfbericht (Beissring, Schnullerkette, Babytrage, Badesitz, Schwimmsitz, Babyflasche …). Regel data/baby_sicherheit_regel.json = automation/baby_sicherheit.py (Bestand).
let BABY = null;
/** → «baby-kennung: Grund» oder ''. Prüft nur den Titel. */
export function babyTor(titel) {
  BABY ||= JSON.parse(fs.readFileSync(new URL('../data/baby_sicherheit_regel.json', import.meta.url), 'utf8')).klassen.map(([k, g, ja, nein]) => [k, g, new RegExp(ja, 'i'), new RegExp(nein, 'i')]);
  const t = String(titel ?? ''), x = BABY.find(([, , ja, nein]) => ja.test(t) && !nein.test(t));
  return x ? `baby-${x[0]}: ${x[1]}` : '';
}

// Eigene Ergänzung (28.12.2026): Tastatur mit fremder Beschriftung. AK-600 gab es bei CJ nur als «Russian Version», unser Text behauptete «US-Layout»; ein zweiter Fall zeigte kyrillische Tasten auf jedem Bild.
// Gesperrt wird nur, wenn CJ nichts anderes liefert (Name nennt die Sprache oder JEDE Ausführung). Einzelne fremde Ausführungen nimmt lib/stecker_ch.mjs ohneChinesisch() heraus.
const SPRACHE = '(?:russian|cyrillic|ukrainian|arabic|hebrew|persian|farsi|korean|thai|japanese|greek|turkish|spanish|french|azerty|portuguese|italian|nordic)', STIL = '(?!\\s+(?:style|design|anime|cherry|fries|bulldog))';
const TASTATUR = /\bkeyboards?\b|tastatur/i, EINE = new RegExp(`\\b${SPRACHE}\\b${STIL}`, 'i'), LATEIN = /\b(?:english|us|uk|usa|german|swiss|qwerty|qwertz)\b/i;
const NAME_FREMD = new RegExp(`\\b${SPRACHE}\\b${STIL}[^.;|]{0,30}?\\b(?:keyboards?|version|layout|letters?|keycaps?|keys?)\\b|\\b(?:keyboards?|version|layout|letters?)\\b[\\s,/()-]{0,3}(?:in\\s+)?${SPRACHE}\\b${STIL}`, 'i');
/** → «layout-fremd: Grund» oder ''. */
export function layoutTor({ titel = '', cjName = '', varianten = [] } = {}) {
  if (!TASTATUR.test(`${titel} ${cjName}`)) return '';
  const v = (varianten || []).map(x => String(x ?? '')).filter(Boolean), alle = v.length > 0 && v.every(x => EINE.test(x));      // «English Russian» trägt beide Schriften auf den Tasten, zählt also als fremd
  return alle || (NAME_FREMD.test(cjName) && !v.some(x => LATEIN.test(x) && !EINE.test(x))) ? `layout-fremd: Tasten nur fremd beschriftet (${(alle ? v[0] : cjName).slice(0, 60)})` : '';
}

/** Darf die Ware gar nicht angelegt werden? → «kennung: Grund» oder ''. Fällt die Regel aus, wird NICHT angelegt (rechtlich heikel ist teurer als ein verlorener Import). */
export function rechtTor({ titel = '', text = '', cjName = '', varianten = [] } = {}) {
  try { const t = rechtSperre({ title: titel, description: text }); return t.length ? `${t[0].kennung}: ${t[0].grund}` : babyTor(titel) || layoutTor({ titel, cjName, varianten }); } catch (e) { return 'regel-fehler: ' + String(e?.message || e).slice(0, 80); }
}
/** Was am Namen stört → [Text …], leer = gut. Wirft nie. */
export function namensMaengel(titel) {
  try { const w = titelEnglisch(titel); return [...(w.length ? [`englische Wörter: ${[...new Set(w)].join(', ')}`] : []), ...(titelWirkung(titel) ? ['Wirkversprechen im Titel'] : [])]; } catch { return []; }
}
/** Lieferantentext säubern (Wort-für-Wort-Übersetzungen, englischer Name am Satzanfang, doppelte Blöcke). Bei einem Fehler oder leerem Ergebnis bleibt der Text, wie er war. */
export function textSauber(html, { typ = '', kategorie = '', kind = false } = {}) {
  try { const neu = saeubern(html, { typ, kategorie, kind }); return neu && neu.replace(/<[^>]+>/g, '').trim() ? neu : html; } catch { return html; }
}
