// stecker_ch.mjs — Tor der Importer: Netzstecker, die in CH/LI nicht passen, gar nicht erst anlegen (22.12.2026).
// Gleiche Regeln wie automation/lib/stecker_ch.py: data/stecker_ch_regel.json; gleiche Fälle: data/stecker_ch_kanarien.json.
//   node automation/lib/stecker_ch.mjs --selbsttest | --mutation
import fs from 'node:fs';
import { figur } from './figuren.mjs';
const HIER = new URL('.', import.meta.url);
export const REGEL = JSON.parse(fs.readFileSync(new URL('../../data/stecker_ch_regel.json', HIER), 'utf8'));
const EDGE_L = '(?<![A-Za-zÄÖÜäöü0-9])';

function bauen(r) {
  return {
    fest: Object.entries(r.laender).map(([c, p]) => [c, new RegExp(`${EDGE_L}(?:${p})[\\s_-]*(?:${r.woerter_stecker})`, 'i')]),
    kurz: new RegExp(`(?<![A-Za-z0-9])(${r.kurzcodes_gross})(?![A-Za-z0-9])`, 'g'),
    grVor: new RegExp(r.groesse_davor, 'i'),
    grNach: new RegExp(r.groesse_danach),
    v110: new RegExp(r.spannung_110, 'i'), v220: new RegExp(r.spannung_220, 'i'),
    netz: new RegExp(r.netzgeraet, 'i'), keine: new RegExp(r.keine_netzware, 'i'), reise: new RegExp(r.reise, 'i'),
    ueb: r.uebersetzt.map(([c, p, nurEu]) => [c, new RegExp(p, 'i'), nurEu]),
  };
}
let R = bauen(REGEL);
const GEKLEBT = /(US|UK|AU|EU|CN|(?<![A-Za-z])U[sk](?=\d))(?=\s?(?:plug|Plug|PLUG|plus(?![a-z])|\d\s?[Pp][Cc][Ss]?(?![A-Za-z])))/g;   // 31.12.2026: auch «US2PC», «EU3PC» (Stecker + Stückzahl)
const WORT_CODE = /(?:[Ss][Tt][Ee][Cc][Kk][Ee][Rr]|[Pp][Ll][Uu][Gg])[\s_-]*(US|UK|AU|EU|CN|JP|KR)(?![A-Za-z])/g;
const VOLT_CODE = /(?<![A-Za-z])(US|UK|AU|EU|CN|JP|Us|Cn|USA(?= ))[\s_-]*\d{3}\s*V(?![a-z])|(?<![0-9])\d{3}\s*V[\s_-]*(US|UK|AU|EU|CN|JP)(?![A-Za-z])/g;
const GEKLEBT_GB = /(?<=\dGB)(US|UK|AU|EU)(?![A-Za-z])/g;
const LAND = [['US', '(?<![a-z])(?:u\\.\\s?s\\.(?:\\s?a\\.?)?|usa|america|american|amerikanisch[a-zäöü]*)'],
  ['UK', '(?<![a-z])(?:u\\.\\s?k\\.|british|britain|britisch[a-zäöü]*)'],
  ['AU', '(?<![a-z])(?:australia|australian|australien|australisch[a-zäöü]*)'],
  ['CN', '(?<![a-z])(?:china|chinese|chinesisch[a-zäöü]*|festland|mainland)'],
  ['JP', '(?<![a-z])(?:japan|japanese|japanisch[a-zäöü]*)'],
  ['KR', '(?<![a-z])(?:(?:s[üu]d)?korea|korean|(?:s[üu]d)?koreanisch[a-zäöü]*)'],
  ['TW', '(?<![a-z])taiwan[a-zäöü]*'],
  ['IL', '(?<![a-z])israel[a-zäöü]*'],
  ['EU', '(?<![a-z])(?:europ[a-zäöü]*|euro[\\s_-]*code|euro|swiss|schweiz[a-zäöü]*)']]
  .map(([c, p]) => [c, new RegExp(p + '(?![a-zäöü])(?![\\s_-]*(?:red|rot|blue|blau|green|size))', 'gi')]);
const LADE = /Ladeger[äa]t|Ladestation|Charger|Netzteil|Ladeadapter/i;
const RADIOVERSION = /(?:american|amerikanisch[a-zäöü]*|europ[a-zäöü]*)[\s_-]*version/gi;
const EU_GLEICH = new Set(['EU']);   // «CH» ist bei CJ China (Regeldatei ch_heisst_china)
const ZWILLING = /(?<![A-Za-z])(US|UK|AU|CN|JP|KR|CH|EU)(?![A-Za-z])/g;
const EUWORT = /(?<![a-z])euro(?:p[a-zäöü]*|[\s_-]*code)?(?![a-zäöü])/i;

export function fest(text) {
  const s = text || '', c = new Set();
  for (const [code, re] of R.fest) if (re.test(s)) c.add(code);
  for (const m of s.matchAll(GEKLEBT)) c.add(m[1].toUpperCase());
  for (const m of s.matchAll(WORT_CODE)) c.add(m[1].toUpperCase());
  if (!c.size && !EUWORT.test(s)) for (const m of s.matchAll(VOLT_CODE)) c.add((m[1] || m[2]).toUpperCase().replace('USA', 'US'));   // «220VUS-Eurocode»: Spannungs-Etikett
  return c;
}
const groesse = (s, a, b) => R.grVor.test(s.slice(0, a)) || R.grNach.test(s.slice(b));
export function lose(text, worte = true) {
  const s = text || '', c = new Set();
  for (const m of s.matchAll(R.kurz)) if (!groesse(s, m.index, m.index + m[0].length)) c.add({ AUS: 'AU', USA: 'US', Cn: 'CN', Eu: 'EU', CH: 'CN' }[m[1]] || m[1]);
  for (const m of s.matchAll(GEKLEBT_GB)) c.add(m[1]);
  if (worte) for (const [code, re] of LAND) for (const m of s.matchAll(re)) if (!groesse(s, m.index, m.index + m[0].length)) c.add(code);
  return c;
}
export function vereinen(codes) {
  if (!codes.size) return null;
  const c = new Set([...codes].map(x => EU_GLEICH.has(x) ? 'EU' : x));
  if (c.has('EU')) return c.size === 1 ? 'EU' : 'MEHRFACH';
  return [...c].sort().join('/');
}
export function istNetz(titel, typ = '') {
  const t = `${titel || ''} ${typ || ''}`;
  if (R.keine.test(t) && !LADE.test(t)) return false;
  return R.netz.test(t);
}
export const fremd = (c) => ![null, 'EU', 'MEHRFACH'].includes(c);

const knapp = (s) => String(s || '').replace(/[\s_-]+/g, '').toLowerCase();
/** «1.8US» neben «1.8EU», SKU «US 2PC» neben «EU 2PC»: gleicher Text, nur der Code anders → Stecker, auch wo der Grössenschutz greift. */
export function zwillinge(teile) {
  const alle = new Set(teile.flat().filter(Boolean).map(knapp));
  return teile.map(ts => {
    const c = new Set();
    for (const t of ts) {
      const m = String(t || '').match(ZWILLING) || [];
      if (m.length !== 1) continue;
      if (m[0] !== 'EU' && alle.has(knapp(t.replace(ZWILLING, 'EU')))) c.add(m[0] === 'CH' ? 'CN' : m[0]);
      else if (m[0] === 'EU' && ['US', 'UK', 'AU', 'CN', 'JP', 'KR', 'CH'].some(x => alle.has(knapp(t.replace(ZWILLING, x))))) c.add('EU');
    }
    return c;
  });
}

export function codesJeVariante(titel, teile, typ = '') {
  const text = `${titel || ''} ${typ || ''}`;
  if (R.reise.test(text)) return teile.map(() => null);
  const radio = /radio/i.test(text), netz = istNetz(titel, typ), keine = R.keine.test(text) && !LADE.test(text);
  const vereinigt = (sets) => new Set(sets.flatMap(s => [...s]));
  const f = teile.map(ts => vereinigt(ts.map(fest)));
  const loseAlle = (worte) => teile.map(ts => vereinigt(ts.map(t => lose(radio ? (t || '').replace(RADIOVERSION, ' ') : t, worte))));
  let l = loseAlle(true);
  let hatEu = f.some((x, i) => vereinen(new Set([...x, ...l[i]])) === 'EU');
  if (!hatEu) l = loseAlle(false);
  const loseZaehlt = !keine && (netz || hatEu);
  const out = f.map((x, i) => x.size ? vereinen(x) : (loseZaehlt ? vereinen(l[i]) : null));
  if (netz) zwillinge(teile).forEach((z, i) => { if (out[i] === null) out[i] = vereinen(z); });
  if (loseZaehlt) {
    hatEu = hatEu || out.includes('EU');
    teile.forEach((ts, i) => { if (out[i] === null) out[i] = vereinen(new Set(R.ueb.filter(([, p, nurEu]) => (hatEu || !nurEu) && ts.some(t => p.test(t || ''))).map(([c]) => c))); });
  }
  if (teile.some(ts => ts.some(t => R.v220.test(t || '')))) {
    teile.forEach((ts, i) => { if (out[i] === null && ts.some(t => R.v110.test(t || '')) && !ts.some(t => R.v220.test(t || ''))) out[i] = '110V'; });
  }
  return out;
}

export function skuRest(sku) {
  let s = String(sku || '').trim().replace(/^CJ-/i, '');
  s = s.replace(/^CJ[A-Z]{2,10}\d{3,}(?:\d{2}[A-Z]{2})?/, '').replace(/^[0-9A-Fa-f]{8}(-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}/, '').replace(/^\d{10,}/, '');
  return s.replace(/^[\s\-_]+|[\s\-_]+$/g, '');
}

/** Tor für CJ-Detaildaten. → {varianten (ohne fremde Stecker, EU zuerst), sperre: Grund|null, weg: n, einzelSku: EU-variantSku|null}
 *  Nur variantKey + variantSku zählen: variantNameEn beginnt mit dem Produktnamen («… With US-standard Plug …»). */
export function steckerTor(titel, varianten, typ = '') {
  const z = ohneChinesisch(varianten, titel);   // 23.12.2026: chinesische Sprachfassung neben englischer gar nicht anlegen
  const r = nurStecker(titel, z.varianten, typ);
  if (!z.weg) return r;
  return { ...r, weg: r.weg + z.weg, einzelSku: r.einzelSku || (r.varianten.length === 1 ? r.varianten[0].variantSku || null : null) };
}

// Zwillingsregel wie automation/chinesische_fassung.py: «Black-Chinese» fällt nur weg, wenn «Black-English»/«Black-Foreign …» dasteht.
const CN_WORT = /(?<![a-z])(?:pure\s+)?(?:china|chinese|cn)(?![a-z])/gi;
const FREMD_WORT = /(?<![a-z])(?:(?:pure|all)\s+)?(?:english|foreign(?:\s+language)?|overseas|international)(?![a-z])/gi;
// 28.12.2026: dieselbe Regel für russische, arabische, spanische, japanische, koreanische, asiatische, amerikanische und Inlands-Fassungen neben
// englischer/europäischer/globaler (Zwilling: automation/chinesische_fassung.py LAND/EUROPA/NIE/BUCH). Nie bei Flaggen, Tarnmustern, Stilen, Grössen, Büchern.
const LAND_WORT = /(?<![a-z])(?:russian?|arabic|spanish|japan(?:ese)?|korean?|thai(?:land)?|vietnam(?:ese)?|southeast\s+asian?|asia[ -]pacific|asian?|domestic|inland|mainland|american)(?![a-z])/gi;
const EUROPA_WORT = /(?<![a-z])(?:(?:pure|all)\s+)?(?:english|foreign(?:\s+language)?|overseas|international|european?|eu|global)(?![a-z])/gi;
const NIE_WORT = /flag|camo|pattern|design|\bsize|\bstyle|card\b|puzzle|\bmap\b|flower|hook/i;
const BUCH_TITEL = /schmuck|halskette|gravur|necklace|buch|planer|kalender|heft\b|tastenkappen|keycap|lernkarten|\bbook\b|planner/i;
const TASTATUR_TITEL = /tastatur|keyboard/i;
const nieFassung = t => t.split(/[/-]/).some(x => (x.match(LAND_WORT) || x.match(EUROPA_WORT)) && NIE_WORT.test(x));
const form = (t, re) => t.replace(re, '@').replace(/[\s,;/·-]+/g, ' ').trim().toLowerCase();
export function ohneChinesisch(varianten, titel = '') {
  const vs = (varianten || []).filter(v => v && typeof v === 'object');
  const k = vs.map(v => String(v.variantKey || ''));
  const n = (t, re) => (t.match(re) || []).length;
  const fremde = new Set(k.filter(t => n(t, FREMD_WORT) === 1 && !n(t, CN_WORT)).map(t => form(t, FREMD_WORT)));
  const hier = BUCH_TITEL.test(titel || '') ? new Set() : new Set(k.filter(t => n(t, EUROPA_WORT) === 1 && !n(t, LAND_WORT) && !nieFassung(t)).map(t => form(t, EUROPA_WORT)));
  // Tastatur: die Schrift steht auf den Tasten, «Black Spanish» fällt weg, sobald eine Ausführung ohne Sprachangabe dasteht
  const tasten = TASTATUR_TITEL.test(titel || '') && k.some(t => !n(t, LAND_WORT) && !n(t, CN_WORT));
  const bleibt = vs.filter((v, i) => !(tasten && n(k[i], LAND_WORT) && !n(k[i], EUROPA_WORT) && !nieFassung(k[i])) && !(n(k[i], CN_WORT) === 1 && !n(k[i], FREMD_WORT) && fremde.has(form(k[i], CN_WORT)))
    && !(n(k[i], LAND_WORT) === 1 && !n(k[i], EUROPA_WORT) && !nieFassung(k[i]) && hier.has(form(k[i], LAND_WORT))));
  // 28.12.2026: Ausführungen mit geschützten Figuren («Travel Snoopy», «Blue Stitch») nicht anlegen; Zwilling automation/figuren.py, Regel data/figuren_regel.json
  const ohneFigur = bleibt.filter(v => !figur(String(v.variantKey || ''))), ende = ohneFigur.length ? ohneFigur : bleibt;
  return ende.length === vs.length ? { varianten: varianten || [], weg: 0 } : { varianten: ende, weg: vs.length - ende.length };
}

function nurStecker(titel, varianten, typ = '') {
  const vs = (varianten || []).filter(v => v && typeof v === 'object');
  const nichts = { varianten: varianten || [], sperre: null, weg: 0, einzelSku: null };
  if (!vs.length) return nichts;
  const codes = codesJeVariante(titel, vs.map(v => [v.variantKey || '', skuRest(v.variantSku)]), typ);
  if (!codes.some(fremd)) return nichts;
  const rest = vs.map((v, i) => [v, codes[i], i]).filter(([, c]) => !fremd(c))
    .sort((a, b) => (a[1] === null) - (b[1] === null) || a[2] - b[2]);
  if (!rest.length) return { varianten: [], sperre: `nur Stecker ${[...new Set(codes.filter(fremd))].sort().join('/')} (passt nicht in CH/LI)`, weg: vs.length, einzelSku: null };
  const eu = rest.filter(([, c]) => c === 'EU' || c === 'MEHRFACH');
  return { varianten: rest.map(([v]) => v), sperre: null, weg: vs.length - rest.length, einzelSku: eu.length === 1 ? (eu[0][0].variantSku || null) : null };
}

// ── Kanarien + Mutationsprobe ────────────────────────────────────────────────────────────────
const V = (key, sku) => ({ variantKey: key, variantSku: sku || 'CJXX1234567-' + key });
const TOR_FAELLE = [ // echte CJ-Varianten (Abfragen 22.12.2026)
  ['Glätteisen 281472', 'Glätteisen für nasses Haar', [V('US', 'CJJF102555001AZ'), V('UK', 'CJJF102555002BY'), V('AU', 'CJJF102555003CX'), V('EU', 'CJJF102555004DW')], ['CJJF102555004DW'], null],
  ['Ozon nur UK', 'Ozon-Maschine zur Luftreinigung', [V('UK 5g Per H'), V('UK 58g Per H')], [], 'UK'],
  ['Heizmatte 220VUS', 'Beheizbare Schreibtischunterlage', [V('9style-220VUS'), V('3style-220VUS')], [], 'US'],
  ['Spiegel CN + Adapter', 'Dimmbarer Make-up-Spiegel', [V('43x50cm White Base-CN', 'CJYD376444801AZ'), V('43x50cm White Base-With conversion plug', 'CJYD376444809IR')], ['CJYD376444809IR'], null],
  ['Massage Chinese/EU', 'Elektrischer Massage-Schal', [V('Black-Chinese version', 'A'), V('Black-AU', 'B'), V('Black-EU', 'C'), V('Black-US', 'D')], ['C'], null],
  ['Aromadiffuser Eurocode', 'Aromadiffuser mit Bergmotiv', [V('Blue-220VUS-British rules', 'A'), V('Blue-220VUS-Eurocode', 'B')], ['B'], null],
  ['Crêpe-Pfanne «Spring Roll» ist kein Ring', 'EL5006C Maifan Stone Crepe Pan Spring Roll', [V('Green-CN', 'A'), V('Green-Four In One', 'B')], ['B'], null],
  ['Volumenbürste CN', 'Seamless Brush For Voluminous High-rise', [V('Purple-CN', 'A'), V('Purple-With conversion head', 'B')], ['B'], null],
  ['Kühlschrank National/Sundial', '6L Refrigerator Electric', [V('White-USB', 'A'), V('White-National Standard', 'B'), V('White-Sundial', 'C'), V('White-European Standard', 'D')], ['D', 'A'], null],
  ['Beamer Medium Gauge', 'Smart Home Projector', [V('Medium Gauge-Android', 'A'), V('European Standard-Android', 'B')], ['B'], null],
  ['Kochtopf 1.8US', 'Electric Cooker', [V('Green-1.8US', 'A'), V('Green-1.8EU', 'B')], ['B'], null],
  ['Takoyaki CH = China', 'Electric octopus ball machine', [V('Red-CH', 'A'), V('Red-EU', 'B')], ['B'], null],
  ['nur CH', 'Nano Facial Steamer Lamp', [V('White-CH'), V('Pink-CH')], [], 'CN'],
  ['Ringe nie', 'Vintage-Ring', [V('US No 7', 'A'), V('US No 8', 'B')], ['A', 'B'], null],
  ['Kleid nie', 'Maxikleid', [V('Black-US 6', 'A'), V('Black-EU 38', 'B')], ['A', 'B'], null],
  ['Uhr chinesisch/fremd', "E7 Children's Smart Watch", [V('Black blue-Chinese', 'A'), V('Black blue-Foreign language', 'B'), V('Grey-Chinese', 'C')], ['B', 'C'], null],
  ['Uhr chinesisch/englisch', "Children's phone watch", [V('Pink-Chinese', 'A'), V('Pink-English', 'B')], ['B'], null],
  ['Anleitung zweisprachig', 'Pumpkin Lamp', [V('Chinese And English Manual', 'A'), V('All English Manual', 'B')], ['A', 'B'], null],
  ['Tastatur russisch/englisch', 'Mechanical Gaming Keyboard', [V('Black Russian Version-Red shaft', 'A'), V('Black English Version-Red shaft', 'B'), V('Black Arabic Version-Red shaft', 'C')], ['B'], null],
  ['Kamera 4G Asien/Europa', '4G Solar Camera', [V('V360-4G Asian version', 'A'), V('V360-4G European version', 'B'), V('V360-WiFi', 'C')], ['B', 'C'], null],
  ['Flaggen bleiben', 'Patch', [V('American flag', 'A'), V('English flag', 'B')], ['A', 'B'], null],
  ['Buchsprache bleibt', 'Kinderbuch LUZ', [V('Spanish', 'A'), V('English', 'B')], ['A', 'B'], null],
  ['ohne Zwilling bleibt', 'Keyboard', [V('Black Russian', 'A'), V('White Russian', 'B')], ['A', 'B'], null],
  ['Tastatur: spanische Tasten neben neutralen', 'Faltbare Bluetooth-Tastatur', [V('Silvery white Spanish', 'A'), V('Black Spanish', 'B'), V('black', 'C')], ['C'], null],
  ['spanische Fassung eines Weckers bleibt', 'Reisewecker', [V('Silvery white Spanish', 'A'), V('black', 'C')], ['A', 'C'], null],
  ['geschützte Figur fällt weg', 'Kuscheldecke', [V('Travel Snoopy', 'A'), V('Camping', 'B'), V('Cross Stitch', 'C')], ['B', 'C'], null],
  ['nur Figuren: hier bleibt alles, das Rechts-Tor sperrt den Artikel', 'Kuscheldecke', [V('Travel Snoopy', 'A'), V('Blue Stitch', 'B')], ['A', 'B'], null],
  ['Tastatur: Stil ist keine Sprache', 'Keyboard', [V('Japanese style pink', 'A'), V('black', 'C')], ['A', 'C'], null],
  ['Farben nie', 'Elektrische Zahnbürste', [V('White', 'A'), V('China Red', 'B')], ['A', 'B'], null],
];
export function selbsttest(leise = false) {
  const fehler = [];
  for (const k of JSON.parse(fs.readFileSync(new URL('../../data/stecker_ch_kanarien.json', HIER), 'utf8'))) {
    const ist = codesJeVariante(k.titel, k.werte);
    if (JSON.stringify(ist) !== JSON.stringify(k.soll)) fehler.push(`${k.titel}: ${JSON.stringify(ist)} soll ${JSON.stringify(k.soll)}`);
  }
  for (const [name, titel, vs, soll, sperre] of TOR_FAELLE) {
    const r = steckerTor(titel, vs);
    const ist = r.varianten.map(v => v.variantSku.startsWith('CJXX') ? v.variantKey : v.variantSku);
    const sollIst = soll;
    if (JSON.stringify(ist) !== JSON.stringify(sollIst) || (sperre ? !(r.sperre || '').includes(sperre) : r.sperre)) fehler.push(`${name}: ${JSON.stringify(ist)} ${r.sperre}`);
  }
  for (const imp of ['cj_category_fill', 'cj_sku_import', 'cj_trending_import']) {   // Verdrahtung: Tor gerufen, Sperre führt zu «continue», Varianten ersetzt
    const q = fs.readFileSync(new URL(`../${imp}.mjs`, HIER), 'utf8');
    if (!/steckerTor\(/.test(q) || !/st\.sperre\)[^\n]*continue/.test(q) || !/d\.variants\s*=\s*st\.varianten/.test(q) || !/_steckerSku\s*\|\|/.test(q)) fehler.push(`Verdrahtung fehlt: ${imp}`);
  }
  if (!leise) { for (const f of fehler) console.log('❌', f); console.log(`stecker_ch.mjs: ${fehler.length ? fehler.length + ' Fehler' : 'alle Kanarien grün'}`); }
  return !fehler.length;
}
function mutation() {
  const orig = REGEL;
  const faelle = [['Stecker-Wort', { woerter_stecker: '(?:plugxx)' }], ['Grössenschutz davor', { groesse_davor: '(?!)' }], ['Grössenschutz danach', { groesse_danach: '(?!)' }],
    ['Netzgeräte-Wörter', { netzgeraet: '(?!)' }], ['Keine-Netzware', { keine_netzware: '(?!)' }], ['Kurzcodes', { kurzcodes_gross: 'XX' }],
    ['110-V-Regel', { spannung_110: '(?!)' }], ['Übersetzte Kürzel', { uebersetzt: [] }], ['nur neben EU', { uebersetzt: orig.uebersetzt.map(([c, p]) => [c, p, false]) }]];
  let ok = true;
  for (const [n, aenderung] of faelle) {
    R = bauen({ ...orig, ...aenderung });
    const gefangen = !selbsttest(true);
    console.log(gefangen ? '✅' : '❌', 'Mutant', n, gefangen ? 'gefangen' : 'ÜBERLEBT'); ok &&= gefangen;
  }
  R = bauen(orig);
  return ok && selbsttest(true);
}
if (process.argv[1] && import.meta.url.endsWith(process.argv[1].split('/').pop())) {
  if (process.argv.includes('--mutation')) process.exit(mutation() ? 0 : 1);
  if (process.argv.includes('--selbsttest')) process.exit(selbsttest() ? 0 : 1);
}
