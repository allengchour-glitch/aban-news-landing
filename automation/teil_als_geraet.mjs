// teil_als_geraet.mjs — Importer-Zwilling von automation/teil_als_geraet.py (16.12.2026).
//
// ANLASS: «Tiger Power FPV Racing Drohne» (15481842729345) für CHF 113.90 als komplette Drohne «inklusive Akku»
// im Shop; CJ-Ware = T-Motor F7 Mini Flugsteuerung (5.1 g, CJ-Name «Flight Controller Tiger Power FPV Racing
// Drone …»). Die Text-KI nahm die Gerätewörter und liess das Teilwort weg. Regel + Kanarien EINMAL in
// automation/data/teil_als_geraet_regel.json; Gleichlauf: node automation/teil_als_geraet_gleichlauf_test.mjs.
// Folge im Importer: stufe «stark» → NICHT anlegen (Ledger-Eintrag, kommt nicht wieder);
//                    stufe «verdacht» → nur Log (Gewicht allein ist bei CJ zu oft falsch).
import { readFileSync } from 'node:fs';

const R = JSON.parse(readFileSync(new URL('./data/teil_als_geraet_regel.json', import.meta.url), 'utf8'));
// Python-re und JS-RegExp: alle Muster der Regeldatei nutzen nur die gemeinsame Teilmenge (\b, (?:), {m,n}).
const KL = Object.entries(R.klassen).map(([k, v]) => [k, new RegExp(v.de, 'i'), new RegExp(v.en, 'i'), v.min_g]);
const ZUB = new RegExp(R.zubehoer_de, 'gi');
const FUER = new RegExp(R.fuer_vor, 'i');
const MIT_DE = new RegExp(R.mit_kontext_de, 'i');
const TEIL = new RegExp(R.teil_en, 'gi');
const MIT = new RegExp(R.mit_kontext, 'i');
const NICHT = new RegExp(R.nicht_teil_en, 'gi');
const KAT = new RegExp(R.kat_teil, 'i');
const KOPF = R.kopf_woerter || 3;
const ENDE = new RegExp('^' + R.kompositum_ende, 'i');
const PACK = new RegExp(R.packliste, 'is');
const GENERISCH = new RegExp(R.geraet_generisch_en, 'i');
export const KANARIEN = R.kanarien;

export function geraeteKlasse(titel) {
  const t = String(titel || '').toLowerCase();
  for (const m of t.matchAll(ZUB)) {
    if (!MIT_DE.test(t.slice(Math.max(0, m.index - 40), m.index))) return null;
  }
  for (const [k, de] of KL) {
    const g = new RegExp(de.source, 'gi');
    for (const m of t.matchAll(g)) {
      if (!ENDE.test(t.slice(m.index + m[0].length))) continue;   // «Laptopfach»: Gerätewort nur Wortanfang
      if (FUER.test(t.slice(Math.max(0, m.index - 40), m.index))) continue;
      return k;
    }
  }
  return null;
}

export function teilTreffer(en, klasse) {
  let s = ' ' + String(en || '').toLowerCase().replace(/\s+/g, ' ') + ' ';
  s = s.replace(NICHT, x => ' '.repeat(x.length));
  const kl = KL.find(x => x[0] === klasse);
  const gen = kl ? kl[2] : null;
  const woerter = [...s.matchAll(/\S+/g)];
  const kopfEnde = woerter.length >= KOPF ? woerter[KOPF - 1].index + woerter[KOPF - 1][0].length : s.length;
  const raus = [];
  for (const m of s.matchAll(TEIL)) {
    const vor = s.slice(Math.max(0, m.index - 40), m.index);
    if (MIT.test(vor)) continue;
    const nach = s.slice(m.index + m[0].length, m.index + m[0].length + 6);
    const direkt = !!(gen && new RegExp('(?:' + gen.source + ')\\s*$', 'i').test(vor.trim()));
    let kopf = m.index < kopfEnde || direkt;   // («mount for home» am Namensende ist Merkmal, kein Teil — «for»-Regel 16.12. gestrichen)
    if (m[0].trim().startsWith('accessor') && m.index >= kopfEnde) kopf = false;   // CJ-Katalograuschen am Namensende
    raus.push([m[0].trim(), kopf]);
  }
  return raus;
}

const fmt = g => String(Number(g)).replace(/\.0+$/, '');
export function packlisteTeil(beschreibung, klasse) {
  const t = String(beschreibung || '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  const m = t.match(PACK);
  if (!m) return '';
  const liste = m[1].split(/product\s+image|\bnote\b/i)[0].toLowerCase();
  const kl = KL.find(x => x[0] === klasse);
  if ((kl && kl[2].test(liste)) || GENERISCH.test(liste)) return '';
  // NUR eine einzige Position zählt («Rack * 1») — siehe Python-Zwilling.
  const teile = liste.split(/[,+;/，]|\band\b|\*\s*\d+\s*\w*|\b[x×]\s*\d+\s*\w*|\b\d+\s*[x×*]/).filter(x => x && /[a-z]{3}/.test(x));
  if (teile.length !== 1 || teile[0].trim().split(/\s+/).length > 3) return '';
  const s = teile[0].replace(NICHT, ' ');
  const w = s.match(new RegExp(TEIL.source, 'i'));
  return w ? w[0].trim() : '';
}

export function teilAlsGeraet(titel, en = '', kat = '', gramm = null, beschreibung = '') {
  const k = geraeteKlasse(titel);
  if (!k) return { stufe: '', klasse: null, grund: '' };
  const pk = beschreibung ? packlisteTeil(beschreibung, k) : '';
  if (pk) return { stufe: 'stark', klasse: k, grund: 'packliste:' + pk };
  const minG = KL.find(x => x[0] === k)[3];
  const klein = gramm !== null && gramm !== undefined && Number(gramm) > 0 && Number(gramm) < minG;
  const tt = en ? teilTreffer(en, k) : [];
  const katTeil = KAT.test(kat || '');
  const gr = [];
  if (tt.length) gr.push('cj-teil:' + tt.slice(0, 3).map(x => x[0]).join('/'));
  if (klein) gr.push(`gewicht:${fmt(gramm)}<${minG}`);
  if (katTeil && tt.length) gr.push('kat-teil');
  if (tt.some(x => x[1]) || (tt.length && klein)) return { stufe: 'stark', klasse: k, grund: gr.join(' ') };
  if (klein || tt.length) return { stufe: 'verdacht', klasse: k, grund: gr.join(' ') };
  return { stufe: '', klasse: k, grund: '' };
}

export function kanarienFehler() {
  return KANARIEN.filter(([t, en, kat, g, soll, besch]) => teilAlsGeraet(t, en, kat, g, besch).stufe !== soll);
}
