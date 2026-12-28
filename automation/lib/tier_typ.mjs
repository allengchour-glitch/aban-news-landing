// tier_typ.mjs — Tierartikel bekommen die Warengruppe «Haustierbedarf» (28.12.2026)
// Regel, Ausnahmen und Kanarien: data/tier_typ_regel.json (dieselbe Datei liest tier_typ_heilen.py für den Bestand).
// Anlass: «Plüschtier mit Sound für Hunde» stand unter «Spielzeug & Spiele» und damit beim Kinderspielzeug, «Trinkbrunnen für Katzen» unter Sport.
import { readFileSync } from 'node:fs';
const R = JSON.parse(readFileSync(new URL('../data/tier_typ_regel.json', import.meta.url), 'utf8'));
const TIER = R.tier.map(x => new RegExp(x));
const NICHT = new RegExp(R.nicht);
export const istTierartikel = t => TIER.some(r => r.test(String(t || ''))) && !NICHT.test(String(t || ''));
const S = R.aus_spielzeug;
const ECHT = new RegExp(S.echt), ZEILEN = S.zeilen.map(([a, b]) => [new RegExp(a), b]);
/** «plüsch» allein macht kein Spielzeug: → richtige Gruppe oder null, wenn es ein Spielzeug ist */
export function ausSpielzeug(title, tags = []) {
  const t = String(title || '');
  if (ECHT.test(t)) return null;
  const z = (ZEILEN.find(([r]) => r.test(t)) || [])[1] || null;
  const s = tags.filter(x => String(x).startsWith('sort-'));
  return z === 'Damenmode' && s.some(x => x.startsWith('sort-herren-')) && !s.some(x => x.startsWith('sort-damen-')) ? 'Herrenmode' : z;
}
const A = R.aus_tier, A_ZEILEN = A.zeilen.map(([a, b]) => [new RegExp(a), b]), A_WEG = new RegExp(A.tags_weg, 'i');
/** Tiermotiv ist kein Tierartikel: → richtige Gruppe oder null, wenn der Titel ein Tier als Nutzer nennt */
export const ausTier = title => TIER.some(r => r.test(String(title || ''))) ? null : (A_ZEILEN.find(([r]) => r.test(String(title || ''))) || [])[1] || null;
/** → {type, tags}: unverändert, wenn der Titel keinen Tierartikel nennt oder die Gruppe schon stimmt. */
export function tierTyp(title, type, tags) {
  if (type === R.typ) {
    const z = ausTier(title);
    if (!z) return { type, tags };
    const neu = (tags || []).filter(t => !A_WEG.test(String(t)));
    for (const t of A.tags_dazu[z] || []) if (!neu.some(x => String(x).toLowerCase() === t)) neu.push(t);
    return { type: z, tags: neu };
  }
  if (!istTierartikel(title)) {
    const z = type === S.von ? ausSpielzeug(title, tags || []) : null;
    return z ? { type: z, tags: (tags || []).filter(t => !S.tags_weg.includes(String(t).toLowerCase())) } : { type, tags };
  }
  const weg = new Set(R.tags_weg[type] || []);
  const neu = (tags || []).filter(t => !weg.has(String(t).toLowerCase()));
  for (const t of R.tags_dazu) if (!neu.some(x => String(x).toLowerCase() === t)) neu.push(t);
  return { type: R.typ, tags: neu };
}
export const KANARIEN = R.kanarien, KANARIEN_SPIELZEUG = S.kanarien, KANARIEN_AUS_TIER = A.kanarien;
