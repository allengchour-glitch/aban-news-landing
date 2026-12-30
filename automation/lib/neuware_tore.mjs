// ⚖️ Rechts- und Namens-Tor für Neuware (27.12.2026). Die Regeln gehören der zweiten Sitzung auf main und liegen hier WORTGLEICH: recht_sperre.mjs, text_sauber.mjs, text_vokabular.mjs
// (Änderungen nur dort; automation/lib/neuware_tore_test.mjs --main meldet, wenn unsere Kopien abweichen). Anlass, SHARED-MEMORY.md auf main: 72 aktive Artikel gehörten nicht in den Verkauf
// (Radarwarner, Laserpointer, Funkgeräte, IPL, farbige Kontaktlinsen, Helme ohne Norm …), rund 6'650 Namen trugen englische Wörter («Silk-Schal», «Chunky Heel Sandalen») — alles aus unseren Importern.
import { rechtSperre } from './recht_sperre.mjs';
import fs from 'node:fs';
import { titelEnglisch, titelWirkung, saeubern } from './text_sauber.mjs';
import { figur } from './figuren.mjs';

// Eigene Ergänzung (28.12.2026): Baby- und Kleinkindware ohne Prüfbericht (Beissring, Schnullerkette, Babytrage, Badesitz, Schwimmsitz, Babyflasche …). Regel data/baby_sicherheit_regel.json = automation/baby_sicherheit.py (Bestand).
let BABY = null;
/** → «baby-kennung: Grund» oder ''. Prüft nur den Titel. */
export function babyTor(titel) {
  BABY ||= JSON.parse(fs.readFileSync(new URL('../data/baby_sicherheit_regel.json', import.meta.url), 'utf8')).klassen.map(([k, g, ja, nein]) => [k, g, new RegExp(ja, 'i'), new RegExp(nein, 'i')]);
  const t = String(titel ?? ''), x = BABY.find(([, , ja, nein]) => ja.test(t) && !nein.test(t));
  return x ? `baby-${x[0]}: ${x[1]}` : '';
}
let BABY_CJ = null;
/** Lieferantenname (englisch, chinesisch) verrät Babyware, die der deutsche Titel verschweigt → «baby-cjname: Grund» oder ''. (30.12.2026) */
export function babyCjTor(namen) {
  BABY_CJ ||= (r => Object.fromEntries(['immer', 'ja', 'nein'].map(k => [k, new RegExp(r[k], 'i')])))(JSON.parse(fs.readFileSync(new URL('../data/baby_sicherheit_regel.json', import.meta.url), 'utf8')).cj_namen);
  const t = [namen].flat(2).map(x => String(x ?? '')).join(' | '), x = t.match(BABY_CJ.immer) || (!BABY_CJ.nein.test(t) && t.match(BABY_CJ.ja));
  return x ? `baby-cjname: Babyware ohne Prüfbericht laut Lieferantenname (${x[0].slice(0, 40)})` : '';
}

// Eigene Ergänzung (28.12.2026): Geschirr und Küchenware aus Kunststoff mit Bambus-, Weizen-, Reis- oder Maisfasern ist in der Schweiz nicht verkehrsfähig (BLV-Informationsschreiben 2021/5). Regel data/fuellstoff_regel.json = automation/fuellstoff_wache.py (Bestand).
let FUELL = null;
/** → gefundener Füllstoff oder ''. Ware aus dem Titel, Füllstoff aus Titel oder Text (deutsch und CJ). */
export function fuellstoffTor(titel, text) {
  FUELL ||= (r => ({ stoff: new RegExp(r.fuellstoff, 'i'), ware: new RegExp(r.ware, 'i'), frei: new RegExp(r.frei, 'i') }))(JSON.parse(fs.readFileSync(new URL('../data/fuellstoff_regel.json', import.meta.url), 'utf8')));
  const t = String(titel ?? '');
  return FUELL.ware.test(t) && !FUELL.frei.test(t) ? (`${t} | ${String(text ?? '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ')}`.match(FUELL.stoff)?.[0] || '') : '';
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

// Eigene Ergänzung (28.12.2026): Artikel, den es NUR mit geschützten Figuren gibt (jede Ausführung heisst Snoopy, Stitch, Doraemon …). Einzelne solche Ausführungen nimmt lib/stecker_ch.mjs heraus.
/** → «figur: Name» oder ''. */
export function figurTor(varianten) {
  const v = (varianten || []).map(x => String(x ?? '')).filter(Boolean);
  return v.length && v.every(x => figur(x)) ? `figur: nur mit geschützter Figur lieferbar (${v[0].slice(0, 60)})` : '';
}

// Eigene Ergänzung (28.12.2026): Geräte mit eigener SIM-Karte, die nur 2G/3G können. 2G ist in der Schweiz abgeschaltet, 3G bei Swisscom und Sunrise auch. Regel data/mobilfunk_regel.json = automation/mobilfunk_wache.py (Bestand)
let FUNK = null;
/** → «nur GSM» / «reine China-Fassung (Alipay)» / «SIM-Karte ohne Netzangabe» oder ''. Titel und Text (deutsch und CJ), Gross- und Kleinschreibung zählt («180 GSM» ist Stoff, «3 g» ein Gewicht). */
export function mobilfunkTor(titel, text) {
  FUNK ||= (r => ({ tv: new RegExp(r.tv, 'i'), tvFrei: new RegExp(r.tv_frei, 'i'), neu: new RegExp(r.neu), alt: new RegExp(r.alt), sim: new RegExp(r.sim), frei: new RegExp(r.frei, 'i'), china: new RegExp(r.china), ausland: new RegExp(r.ausland, 'i'), geraet: new RegExp(r.geraet, 'i') }))(JSON.parse(fs.readFileSync(new URL('../data/mobilfunk_regel.json', import.meta.url), 'utf8')));
  const t = String(titel ?? ''), x = `${t} | ${String(text ?? '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim()}`;
  if (FUNK.frei.test(t)) return '';
  const tv = t.match(FUNK.tv); if (tv && !FUNK.tvFrei.test(x)) return `nur TV-Empfang über Antenne (${tv[0]})`;
  const c = FUNK.geraet.test(t) && !FUNK.ausland.test(x) && x.match(FUNK.china); if (c) return `reine China-Fassung (${c[0]})`;
  if (FUNK.neu.test(x)) return '';
  const a = x.match(FUNK.alt), s = x.match(FUNK.sim);
  return a ? `nur ${a[0]}` : s ? `${s[0]} ohne Netzangabe` : '';
}

// Eigene Ergänzung (28.12.2026): Netzgeräte, die nur 110–127 V vertragen oder nur einen fremden Stecker haben (Schweiz: 230 V). Regel data/netzspannung_regel.json = automation/netzspannung_wache.py (Bestand)
let VOLT = null;
/** → «nur 110V» / «nur US plug» oder ''. Titel und Text (deutsch und CJ), Ausführungen. Mit EU-Ausführung, Akku, USB oder Fahrzeugstrom frei. */
export function netzspannungTor(titel, text, varianten = []) {
  VOLT ||= (r => Object.fromEntries(['v110', 'v220', 'eu', 'ohne_netz', 'fremdstecker'].map(k => [k, new RegExp(r[k], 'i')])))(JSON.parse(fs.readFileSync(new URL('../data/netzspannung_regel.json', import.meta.url), 'utf8')));
  const strich = (x) => x.replace(/[‐‑‒–−]/g, '-'), t = strich(`${titel ?? ''} | ${String(text ?? '').replace(/<[^>]+>/g, ' ').replace(/&nbsp;|\s+/g, ' ').trim()}`), alles = t + ' | ' + strich((varianten || []).join(' | '));
  const v = t.match(VOLT.v110), f = t.match(VOLT.fremdstecker);
  if (v && !VOLT.v220.test(t)) return VOLT.eu.test(alles) || VOLT.ohne_netz.test(alles) ? '' : `nur ${v[0]}`;
  if (f && !v && !VOLT.eu.test(alles.replace(/1[0-2]0\s*v?\s*-?\s*2[2-6]0\s*v?/gi, '')) && !/batterie|akku|batter(?:y|ies)|\busb-kabel/i.test(t)) return `nur ${f[0]}`;
  return '';
}

// Eigene Ergänzung (30.12.2026): Lernware, die nur mit chinesischen Büchern spricht oder chinesische Schriftzeichen lehrt (Lesestift «Little Oxford», Lerncomputer mit Pinyin-Karten; 3 Artikel waren im Verkauf).
// Geprüft werden nur die NAMEN (Titel, CJ englisch, CJ chinesisch): «Anleitung chinesisch und englisch» im Text macht aus einem Baukasten keine Chinesisch-Lernware.
const LESESTIFT = /\b(?:point[- ]?reading|reading (?:pen|machine))\b|点读[笔机]/i, CHINESISCH = /\b(?:pinyin|hanzi|chinese (?:characters?|literacy)|chinese[- ](?:and[- ])?english|english[- ](?:and[- ])?chinese|bilingual)\b|拼音|汉字|识字|双语|国学|唐诗/i;
const LERNWARE = /\b(?:learning|education(?:al)?|reading|story|literacy|flash ?cards?|(?:sound|talking) book)\b|学习|早教|故事|有声/i, LERN_FREI = /multi-?langu|multilingual|\b(?:german|deutsch)\b|\b(?:lamp|light|glasses|pillow)\b|lampe|leuchte|多语言/i;
/** → «lernware-chinesisch: Grund» oder ''. */
export function lernwareTor({ titel = '', cjName = '', cjChinesisch = '' } = {}) {
  const n = [titel, cjName, cjChinesisch].flat().map(x => String(x ?? '')).join(' | '); if (LERN_FREI.test(n)) return '';
  const a = n.match(LESESTIFT), b = LERNWARE.test(n) && n.match(CHINESISCH);
  return a || b ? `lernware-chinesisch: taugt nur für chinesische Bücher oder Schriftzeichen (${(a || b)[0]})` : '';
}

/** Darf die Ware gar nicht angelegt werden? → «kennung: Grund» oder ''. Fällt die Regel aus, wird NICHT angelegt (rechtlich heikel ist teurer als ein verlorener Import). */
export function rechtTor({ titel = '', text = '', cjName = '', cjText = '', varianten = [], cjChinesisch = '' } = {}) {
  try { const t = rechtSperre({ title: titel, description: text }); return t.length ? `${t[0].kennung}: ${t[0].grund}` : babyTor(titel) || babyCjTor([cjName, cjChinesisch]) || layoutTor({ titel, cjName, varianten }) || figurTor(varianten) || lernwareTor({ titel, cjName, cjChinesisch }) || (f => f && `fuellstoff: Kunststoff mit ${f} darf kein Lebensmittel berühren (BLV 2021/5)`)(fuellstoffTor(titel, `${text} ${cjName} ${cjText}`)) || (f => f && `mobilfunk: ${f}, in der Schweiz nicht nutzbar`)(mobilfunkTor(titel, `${text} ${cjName} ${cjText}`)) || (f => f && `netzspannung: ${f}, in der Schweiz sind es 230 V`)(netzspannungTor(titel, `${text} ${cjName} ${cjText}`, varianten)); } catch (e) { return 'regel-fehler: ' + String(e?.message || e).slice(0, 80); }
}
/** Was am Namen stört → [Text …], leer = gut. Wirft nie. */
export function namensMaengel(titel) {
  try { const w = titelEnglisch(titel); return [...(w.length ? [`englische Wörter: ${[...new Set(w)].join(', ')}`] : []), ...(titelWirkung(titel) ? ['Wirkversprechen im Titel'] : [])]; } catch { return []; }
}
/** Lieferantentext säubern (Wort-für-Wort-Übersetzungen, englischer Name am Satzanfang, doppelte Blöcke). Bei einem Fehler oder leerem Ergebnis bleibt der Text, wie er war. */
export function textSauber(html, { typ = '', kategorie = '', kind = false } = {}) {
  try { const neu = saeubern(html, { typ, kategorie, kind }); return neu && neu.replace(/<[^>]+>/g, '').trim() ? neu : html; } catch { return html; }
}
