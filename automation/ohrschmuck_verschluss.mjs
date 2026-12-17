// ohrschmuck_verschluss.mjs — Importer-Zwilling von automation/ohrschmuck_verschluss.py (17.12.2026).
//
// ANLASS (dropship/OHRSCHMUCK-QUELLE-1712.md): CJ nennt Ohrstecker, Haken und Huggie-Creolen «Ear Clip», «Ear Cuffs»,
// «Clip Earrings», «Ear Bone Clip». Die Text-KI machte daraus «Ohrclip/Ohrklemme» im Titel und «ohne Ohrloch/Piercing»
// im Text (06.12.: 5 Produkte; 17.12.: Old-Money-Set, Papillon, Herz-Huggie — alle per Foto widerlegt).
// REGEL (EINE Datei, automation/data/ohrschmuck_verschluss_regel.json): Klemm-/Clip-Wort und Ohrloch-Versprechen nur,
// wenn CJ-Name oder CJ-Beschreibung ein eindeutiges Verschlusswort tragen (clip-on, non-pierced, no piercing, magnetic
// ear/stud, screw clip, 无耳洞 …). Sonst: Titel «Ohrring(e)» (mit «Earring Type: Cuff» → «Ohr-Cuff»), Satz bzw. Stichpunkt
// mit dem Versprechen fällt weg. Eingehängt in cj_copy_prompt.fallenSicher → alle drei CJ-Importer.
// Gleichlauf JS=PY: node automation/ohrschmuck_verschluss_test.mjs (Kanarien + Mutationsprobe beider Seiten).
import { readFileSync } from 'node:fs';

const R = JSON.parse(readFileSync(new URL('./data/ohrschmuck_verschluss_regel.json', import.meta.url), 'utf8'));
const rx = (k, f = 'i') => new RegExp(R[k], f);
const OHR_DE = rx('ohrschmuck_de'), OHR_EN = rx('ohrschmuck_en'), KEIN = rx('kein_ohrschmuck');
const BELEG = rx('beleg_ohne_loch'), BELEG_CUFF = rx('beleg_cuff');
const VERNEINT = rx('verneint_vor');
const TITEL_WEG = rx('titel_versprechen_weg', 'gi');
const VERBOTEN_T = rx('titel_wort_verboten'), CUFF_T = rx('titel_cuff_wort');
const ERSATZ = R.wort_ersatz.map(([a, b, c]) => [new RegExp(a, 'gi'), b, c]);
const ARTIKEL = R.artikel_fem.map(([a, m]) => [new RegExp(a, 'g'), m]);
export const KANARIEN = R.kanarien;
const NICHT_NACH = rx('ersatz_nicht_nach');
export const SCHUTZ = ['gate', 'kein_ohrschmuck', 'beleg', 'beleg_magnet_eng', 'beleg_clip_eng', 'beleg_cuff', 'verneinung',
  'piercing', 'titel_ersatz', 'titel_versprechen', 'text_streichen', 'text_ersatz', 'artikel', 'kompositum', 'ersatz_verneint'];

const flach = (s) => String(s || '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();

export function istOhrschmuck(titel, nameEn, aus = new Set()) {
  const t = String(titel || ''), n = String(nameEn || '');
  if (!aus.has('kein_ohrschmuck') && (KEIN.test(t) || KEIN.test(n))) return false;
  if (aus.has('gate')) return true;
  return OHR_DE.test(t) || OHR_EN.test(n) || OHR_EN.test(t);
}

export function hatBeleg(nameEn, quelle, aus = new Set()) {
  const s = `${nameEn || ''} ${flach(quelle)}`;
  if (aus.has('beleg')) return false;
  if (aus.has('beleg_magnet_eng') && /magnet/i.test(s)) return true;
  if (aus.has('beleg_clip_eng') && /clip/i.test(s)) return true;
  return BELEG.test(s);
}

export function hatCuffBeleg(nameEn, quelle, aus = new Set()) {
  return !aus.has('beleg_cuff') && BELEG_CUFF.test(`${nameEn || ''} ${flach(quelle)}`);
}

function versprechenRx(aus) {
  return new RegExp(aus.has('piercing') ? R.versprechen.replace('|piercings?', '') : R.versprechen, 'gi');
}

function schlecht(seg, aus) {
  const t = flach(seg);
  for (const m of t.matchAll(versprechenRx(aus))) {
    if (aus.has('verneinung') || !VERNEINT.test(t.slice(Math.max(0, m.index - 30), m.index))) return true;
  }
  return false;
}

// Erste NICHT verneinte Ohrloch-/Piercing-Aussage oder null (Text darf HTML sein).
export function versprechen(text, aus = new Set()) {
  const t = flach(text);
  for (const m of t.matchAll(versprechenRx(aus))) {
    if (aus.has('verneinung') || !VERNEINT.test(t.slice(Math.max(0, m.index - 30), m.index))) return m[0];
  }
  return null;
}

function ersetzen(s, cuff, aus) {
  if (!aus.has('artikel')) for (const [r, mp] of ARTIKEL) s = s.replace(r, (m, a, ws) => (mp[a] ?? a) + ws);
  for (const [r, ohne, mit] of ERSATZ) {
    const ziel = cuff ? mit : ohne;
    s = s.replace(r, (m, ...rest) => {
      const off = rest[rest.length - 2], str = rest[rest.length - 1];
      if (!aus.has('ersatz_verneint') && NICHT_NACH.test(str.slice(Math.max(0, off - 40), off))) return m;   // «keine Ohrklemmen», «Bezeichnung Ohrclip»
      const vor = off > 0 ? str[off - 1] : '';
      if (!aus.has('kompositum') && /[a-zäöüß]/i.test(vor)) return ziel[0].toLowerCase() + ziel.slice(1);
      return ziel;
    });
  }
  return s;
}

function textSaeubern(html, cuff, aus) {
  let h = String(html || '');
  if (!aus.has('text_streichen')) {
    h = h.replace(/<li>([\s\S]*?)<\/li>/gi, (m, inner) => (schlecht(inner, aus) ? '' : m));
    h = h.replace(/<p>([\s\S]*?)<\/p>/gi, (m, inner) => {
      const teile = inner.split(/(?<=[.!?])(?!\d)\s+/), bleibt = teile.filter((x) => !schlecht(x, aus));
      if (bleibt.length === teile.length) return m;
      const neu = bleibt.join(' ').trim();
      return neu ? `<p>${neu}</p>` : '';
    });
    h = h.replace(/<ul>\s*<\/ul>/gi, '');
  }
  if (!aus.has('text_ersatz')) h = h.replace(/(<[^>]*>)|([^<]+)/g, (m, tag, txt) => tag || ersetzen(txt, cuff, aus));
  return h;
}

// → {title, html, gruende}. Ändert nur Ohrschmuck ohne Lieferanten-Beleg für «ohne Ohrloch».
export function ohrschmuckSicher(titel, html, nameEn = '', quelle = '', aus = new Set()) {
  if (!istOhrschmuck(titel, nameEn, aus) || hatBeleg(nameEn, quelle, aus)) return { title: titel, html, gruende: [] };
  const cuff = hatCuffBeleg(nameEn, quelle, aus);
  const gr = [];
  let t = String(titel || '');
  if (!aus.has('titel_ersatz')) { const t2 = ersetzen(t, cuff, aus); if (t2 !== t) gr.push('titel-wort'); t = t2; }
  if (!aus.has('titel_versprechen')) {
    const t2 = t.replace(TITEL_WEG, '').replace(/\s{2,}/g, ' ').replace(/^[ –—,-]+|[ –—,-]+$/g, '');
    if (t2 !== t) gr.push('titel-versprechen'); t = t2;
  }
  const h = textSaeubern(html, cuff, aus);
  if (h !== String(html || '')) gr.push('text');
  return { title: t, html: h, gruende: gr };
}

// Einhängepunkt für cj_copy_prompt.fallenSicher: o = {title, html}, in place.
export function ohrschmuckObjekt(o, nameEn = '', quelle = '') {
  if (!o || !o.title) return o;
  const r = ohrschmuckSicher(o.title, o.html || '', nameEn, quelle);
  if (r.gruende.length) {
    console.log(`  👂 ohrschmuck-verschluss (${r.gruende.join('+')}): «${String(o.title).slice(0, 40)}» → «${String(r.title).slice(0, 40)}»`);
    o.title = r.title; if (o.html) o.html = r.html;
  }
  return o;
}

export function eigenschaften(titel, html) {
  return { clip_titel: VERBOTEN_T.test(titel || ''), cuff_titel: CUFF_T.test(titel || ''),
    versprechen: !!(versprechen(titel) || versprechen(html)) };
}

export function kanarienFehler(aus = new Set()) {
  const fehl = [];
  for (const k of KANARIEN) {
    const r = ohrschmuckSicher(k.titel, k.html, k.name_en, k.quelle, aus);
    const e = eigenschaften(r.title, r.html);
    e.unveraendert = r.title === k.titel && r.html === k.html;
    const s = k.soll;
    const falsch = ['clip_titel', 'cuff_titel', 'versprechen', 'unveraendert'].filter((x) => e[x] !== s[x]);
    if ('titel' in s && r.title !== s.titel) falsch.push(`titel «${r.title}»`);
    if ('html_enthaelt' in s && !r.html.includes(s.html_enthaelt)) falsch.push(`html ohne «${s.html_enthaelt}»`);
    if (falsch.length) fehl.push([k.name, falsch, r.title, r.html]);
  }
  return fehl;
}
