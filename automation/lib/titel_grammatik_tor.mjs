// 🔤 Grammatik-Tor für die CJ-Importer (22.12.2026, dropship/neuimport-titel-2212/). Zwilling von automation/titel_grammatik.py, Regel
// automation/data/titel_grammatik_regel.json. Anlass: «Weisser A-Linien-Strandkleid», «Wickelkleid mit langer Bleistiftrock», «Linenlangarmshirt».
// Sichere Genus-/Kasusfehler werden regelbasiert korrigiert; englischer Rest → EIN zweiter Text-Versuch des Importers, sonst eindeutige Ersatzwörter.
// Der Import wird NIE verworfen. Selbsttest: /opt/node22/bin/node automation/lib/titel_grammatik_tor_test.mjs
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const HIER = dirname(fileURLToPath(import.meta.url));
const R = JSON.parse(fs.readFileSync(join(HIER, '..', 'data', 'titel_grammatik_regel.json'), 'utf8'));
const NOMEN = new Map();
for (const g of ['m', 'f', 'n', 'pl']) for (const w of R[g]) NOMEN.set(w, new Set([...(NOMEN.get(w) || []), g]));
for (const [w, gs] of Object.entries(R.amb)) NOMEN.set(w, new Set(gs.split(',')));
const SUFFIXE = [...NOMEN.keys()].sort((a, b) => b.length - a.length);
const ADJ_STAMM = new Set(R.adj_stamm), ADJ_NIE = new Set(R.adj_nie), AUSNAHMEN = new Set(R.ausnahmen), ADJ_NIE_ENDE = R.adj_nie_endstueck;
const RX_ENDUNG = new RegExp(R.adj_endung, 'u'), RX_PARTIZIP = new RegExp(R.adj_partizip, 'u');
const NOMINATIV = { m: 'er', f: 'e', n: 'es', pl: 'e' }, DATIV = { m: 'em', f: 'er', n: 'em', pl: 'en' };
const DANACH = new Set(['mit', 'für', 'aus', 'in', 'von', 'zum', 'zur', 'im', 'am', 'an', 'auf', 'bei', 'und', 'oder', 'als', 'bis', 'ohne', '·', '–', '-', '|', '&', '+']);
const PRAEP = new Set(['mit', 'aus', 'von', 'bei']);
const ENDUNGEN = ['er', 'es', 'em', 'en', 'e'];
const gross = (s) => !!s && s[0] !== s[0].toLowerCase();

export function adjZerlegen(tok) {
  const k = tok.toLowerCase();
  if (ADJ_NIE.has(k) || !/^[A-Za-zÄÖÜäöüß]{3,}$/.test(tok)) return null;
  for (const e of ENDUNGEN) {
    if (!k.endsWith(e)) continue;
    const st = k.slice(0, -e.length);
    if (st.length < 3 || ADJ_NIE.has(st) || ADJ_NIE_ENDE.some(x => st.endsWith(x))) continue;
    if (ADJ_STAMM.has(st) || (st.length >= 5 && (RX_ENDUNG.test(st) || RX_PARTIZIP.test(st)) && !(gross(tok) && kopf(tok)))) return [tok.slice(0, -e.length), e];
  }
  return null;
}
function adverb(tok) {
  const k = tok.toLowerCase();
  return ADJ_STAMM.has(k) || (k.length >= 6 && (RX_ENDUNG.test(k) || RX_PARTIZIP.test(k))) || ['extra', 'sehr', 'leicht'].includes(k);
}
export function kopf(tok) {
  const t = tok.replace(/^[«»„“"'(),.:;!?]+|[«»„“"'(),.:;!?]+$/g, '').toLowerCase();
  if (!t) return null;
  const last = t.split('-').pop();
  if (!last || AUSNAHMEN.has(last)) return null;
  for (const s of SUFFIXE) if (last.endsWith(s) && (last === s || last.length - s.length >= 2)) return NOMEN.get(s);
  return null;
}
function zweitesNomen(toks, i) {
  if (/[,;:)]$/.test(toks[i]) || i + 1 >= toks.length) return false;
  const n = toks[i + 1];
  return !(DANACH.has(n.toLowerCase()) || !gross(n));
}

/** → [[index, alt, neu, grund]] — nur sichere Fälle. */
export function pruefen(titel) {
  const toks = String(titel || '').split(/\s+/).filter(Boolean);
  const funde = [], starts = toks.length ? [[0, 'nom']] : [];
  toks.forEach((t, i) => { if (PRAEP.has(t.toLowerCase()) && i + 1 < toks.length) starts.push([i + 1, 'dat']); });
  for (const [start, fall] of starts) {
    let i = start; const adj = [];
    while (i < toks.length) {
      const kern = toks[i].replace(/,+$/, '');
      const z = adjZerlegen(kern);
      if (z && (fall === 'nom' || !gross(kern)) && !(!gross(kern) && fall === 'nom' && i === 0)) { adj.push([i, kern, z]); i++; continue; }
      if (kern.toLowerCase() === 'und' && adj.length) { i++; continue; }
      if (!adj.length && i === start && toks[i] === kern && (fall === 'nom' || !gross(kern)) && adverb(kern) && i + 1 < toks.length && adjZerlegen(toks[i + 1].replace(/,+$/, ''))) { i++; continue; }
      break;
    }
    if (!adj.length || i >= toks.length) continue;
    const g = kopf(toks[i]);
    if (!g || !gross(toks[i]) || zweitesNomen(toks, i)) continue;
    const tabelle = fall === 'nom' ? NOMINATIV : DATIV;
    const erlaubt = new Set([...g].map(x => tabelle[x]));
    if (fall === 'dat' && g.has('pl') && g.size === 1 && !/[ns]$/i.test(toks[i].replace(/[,.]+$/, ''))) continue;
    for (const [j, kern, [stamm, end]] of adj) {
      if (erlaubt.has(end) || erlaubt.size !== 1) continue;
      funde.push([j, kern, stamm + [...erlaubt][0], `${fall}/${[...g].sort().join('+')} «${toks[i].replace(/[,.]+$/, '')}»`]);
    }
  }
  return funde;
}

const RX_AUSSCHNITT = /(?<![\wÄÖÜäöüß-])([A-Za-zÄÖÜäöüß-]*[Aa]usschnitt) (?=([A-ZÄÖÜ][A-Za-zÄÖÜäöüß-]*))/g;
export function koppeln(titel) {
  return String(titel || '').replace(RX_AUSSCHNITT, (m, a, n) => {
    const k = n.split('-').pop().toLowerCase();
    return R.kleidung_endstueck.some(x => k.endsWith(x)) ? a + '-' : m;
  });
}
export function korrigieren(titel) {
  const t = koppeln(titel);
  const toks = t.split(/\s+/).filter(Boolean);
  for (const [j, alt, neu] of pruefen(t)) toks[j] = neu + toks[j].slice(alt.length);
  return toks.length ? toks.join(' ') : t;
}

const ENGL = new Set(R.englisch_melden);
const linenTextil = (k) => { const r = k.slice(k.indexOf('lin') + 3).replace(/^[en]+/, ''); return R.linen_danach.some(x => r.startsWith(x)); };
const rxEsc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const ERSATZ = R.englisch_ersatz.map(([a, b]) => [new RegExp(`(?<![A-Za-zÄÖÜäöüß])${rxEsc(a)}(?=$|[\\s\\-,·]|Langarm|Kurzarm)`, 'gi'), b]);
export function englisch(titel) {
  const t = String(titel || '').replace(/«[^»]*»|"[^"]*"|„[^“]*“/g, ' ');
  return (t.match(/[A-Za-zÄÖÜäöüß’']+/g) || []).filter(w => {
    const k = w.toLowerCase().replace(/’/g, "'");
    return ENGL.has(k) || ((k.startsWith('linen') || k.startsWith('bambuslin')) && k.length > 7 && linenTextil(k));
  });
}
export function ersetzenEnglisch(titel) {
  let t = String(titel || '').replace(/\b[Ll]apel-/g, 'Revers-').replace(new RegExp(`\\b[Ll]inen(?=(?:${R.linen_danach.join('|')}))([a-zäöü])`, 'g'), (m, c) => 'Leinen-' + c.toUpperCase());
  for (const [rx, neu] of ERSATZ) t = t.replace(rx, neu);
  return t.replace(/\s+/g, ' ').trim();
}

export function hinweis(titel, woerter) {
  return ` · WICHTIG: Der vorige Titel «${String(titel || '').slice(0, 70)}» enthielt Englisch (${woerter.join(', ')}). Titel komplett auf Deutsch mit dem gängigen deutschen Warenwort; Adjektive richtig beugen (das Kleid: «Weisses Kleid», «mit langem Rock»).`;
}

/** erzeugen(nameEn, feats, kat) = Textfunktion des Importers; saeubern(g2) = seine Wachen → g oder null. Gibt IMMER ein g zurück, wirft nie. */
export async function grammatikTor({ g, nameEn = '', feats = '', kat = '', erzeugen, saeubern = (x) => x, gut = () => true, log = console.log }) {
  try {
    if (!g?.title) return g;
    let neu = g;
    const rest = englisch(g.title);
    if (rest.length && erzeugen) {
      let g2 = null;
      try { g2 = await erzeugen(nameEn, feats, kat + hinweis(g.title, rest)); if (g2) g2 = saeubern(g2); } catch { g2 = null; }
      if (g2?.title && g2.html && gut(g2.title) && englisch(g2.title).length < rest.length) neu = g2;
    }
    const titel = korrigieren(englisch(neu.title).length ? ersetzenEnglisch(neu.title) : neu.title);
    if (titel !== g.title) log('  🔤 titel-grammatik:', String(g.title).slice(0, 60), '→', titel.slice(0, 60));
    return titel === neu.title ? neu : { ...neu, title: titel };
  } catch { return g; }
}
