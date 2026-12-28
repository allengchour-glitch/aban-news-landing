// beleg_tor.mjs — Eigenschaften ohne Beleg im CJ-Text fallen aus der Beschreibung (28.12.2026).
// Anlass: Neuimporte vom 28.12. versprachen «100 % Seide», «maschinenwaschbar», «Leiser Betrieb»; der Lieferantentext sagte nur «Silk» bzw. nichts. Regel: data/beleg_regel.json.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HIER = path.dirname(fileURLToPath(import.meta.url));
const R = JSON.parse(fs.readFileSync(path.join(HIER, '..', 'data', 'beleg_regel.json'), 'utf8'));
const KLASSEN = R.klassen.map(([n, d, e]) => [n, new RegExp(d, 'i'), new RegExp(e, 'i')]);
const HUNDERT = new RegExp(`(?:100\\s*%\\s*(?:ige[rnms]?\\s+|(?:aus\\s+)?rein(?:e[rnms]?)\\s+)?|(?<![A-Za-zÄÖÜäöüß])rein(?:e[rnms]?)\\s+)(?=(?:${R.stoffe})(?![a-zäöü]))`, 'gi');
const STOFF_BELEG = new RegExp(R.stoff_beleg, 'i');
const nackt = h => String(h || '').replace(/<[^>]+>/g, ' ').replace(/&[a-z]+;/g, ' ').replace(/\s+/g, ' ').trim();
const MIN = 90;
/** Welche Klassen behauptet dieser Text ohne Beleg? */
export function unbelegt(text, quelle) {
  const t = nackt(text), q = String(quelle || '');
  const aus = KLASSEN.filter(([, d, e]) => d.test(t) && !e.test(q)).map(([n]) => n);
  if (!STOFF_BELEG.test(q) && t.search(HUNDERT) >= 0) aus.push('100 %');
  return aus;
}
/** o = {title, html}; nameEn + quelle = englischer Lieferantentext. Ohne Quelle (< 25 Zeichen) wird nichts geprüft. */
export function belegSicher(o, nameEn, quelle) {
  if (!o || typeof o.html !== 'string') return o;
  const q = `${nameEn || ''} ${quelle || ''}`.replace(/\s+/g, ' ').trim();
  if (String(quelle || '').trim().length < 25) return o;
  const weg = [];
  const pruef = t => KLASSEN.filter(([, d, e]) => d.test(t) && !e.test(q)).map(([n]) => n);
  let h = o.html;
  if (!STOFF_BELEG.test(q)) {
    const v = h.split(/(<[^>]*>)/).map(t => t.startsWith('<') ? t : t.replace(HUNDERT, '')).join('');
    if (v !== h) { weg.push('100 %'); h = v; }
  }
  h = h.replace(/<li>([\s\S]*?)<\/li>\s*/gi, (m, i) => { const k = pruef(nackt(i)); if (!k.length) return m; weg.push(...k); return ''; });
  h = h.replace(/<p>([\s\S]*?)<\/p>/gi, (m, i) => {
    if (/<[a-z]/i.test(i)) return m;
    const st = i.split(/(?<=[.!?])(?!\d)\s+/), gut = [];
    for (const s of st) { const k = pruef(s); if (k.length) weg.push(...k); else gut.push(s); }
    if (gut.length === st.length) return m;
    return gut.join(' ').trim().length ? `<p>${gut.join(' ').trim()}</p>` : '';
  });
  h = h.replace(/<h3>[^<]*<\/h3>\s*<ul>\s*<\/ul>/gi, '').replace(/<ul>\s*<\/ul>/gi, '');
  if (!weg.length) return o;
  if (nackt(h).length < MIN) { o.belegOffen = [...new Set(weg)]; return o; }
  o.html = h; o.beleg = [...new Set(weg)];
  return o;
}
