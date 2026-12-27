/**
 * Reine Rechnung fuer die Produktlisten in den Ratgebern («Passend dazu im Shop»): Block lesen,
 * Artikel beurteilen, auswaehlen, Block bauen. Kein Netz, kein Schreiben. Siehe ../ratgeber_listen.mjs.
 */
export const ANFANG = '<!-- lx-produkte -->';
export const ENDE = '<!-- /lx-produkte -->';
/** Diese Artikel empfehlen wir in keinem Ratgeber (Sperr-Tags, Drohnen und Helme ohne Pruefnachweis). */
const TAG_SPERRE = /nicht-bewerben|18plus|raucher|smoke|nicht-live|google-policy|verdeckte-ueberwachung|ausverkauft-lieferant/i;
const TITEL_SPERRE = /drohne|quadrocopter|helm(?!ut)|ß/i;

export function leseBlock(html) {
  const a = (html || '').indexOf(ANFANG);
  if (a < 0) return null;
  const e = html.indexOf(ENDE, a);
  if (e < 0) return null;
  const inhalt = html.slice(a, e + ENDE.length);
  const handles = [...inhalt.matchAll(/\/products\/([^"?#/]+)/g)].map((m) => { try { return decodeURIComponent(m[1]); } catch { return m[1]; } });
  return { a, e: e + ENDE.length, inhalt, handles: [...new Set(handles)] };
}

const muster = (regel, feld) => (regel?.[feld] ? new RegExp(regel[feld], 'i') : null);

/** Darf der Artikel in dieser Liste stehen? p = {h, t, a, b, aktiv, kaufbar, tags} */
export function taugt(p, regel = {}, { neu = true } = {}) {
  if (!p || !p.aktiv || !p.kaufbar || !(p.a > 0)) return false;
  if ((p.tags || []).some((t) => TAG_SPERRE.test(t)) || TITEL_SPERRE.test(p.t)) return false;
  const ja = muster(regel, 'passt'), nein = muster(regel, 'nicht');
  if (ja && !ja.test(p.t)) return false;
  if (nein && nein.test(p.t)) return false;
  if (regel.max && p.a > regel.max) return false;
  return !(neu && p.a > 130);                       // neue Vorschlaege: nichts Teures ungefragt
}

/** Warenart fuer Geschenk-Ratgeber: keine zwei Uhren, keine zwei Portemonnaies nebeneinander. */
export function warenart(t) {
  if (/uhr(?!werk)/i.test(t)) return 'uhr';
  const m = t.match(/hausschuh|slipper|portemonnaie|geldb|rucksack|kette|anhänger|armband|ohrring|tasche|spiegel|tasse/i);
  return (m ? m[0] : '').toLowerCase().replace('slipper', 'hausschuh').replace('geldb', 'portemonnaie').replace('anhänger', 'kette');
}
const woerter = (t) => t.toLowerCase().replace(/[^a-zäöü ]/g, ' ').split(/\s+/).filter((w) => w.length > 4).slice(0, 3).join(' ');

/** Bewertete Artikel zuerst, sonst die Reihenfolge der Kategorie. */
export const rang = (p, i) => (p.sterne >= 4 ? Math.min(3, Math.log2(1 + (p.anzahl || 0))) : 0) - i * 0.08;

/** Bis zu `soll` Artikel: gute bleiben stehen, Luecken fuellt der Reihe nach jede Kategorie. */
export function waehle(vorhanden, kategorien, regel = {}, soll = 4) {
  const L = vorhanden.filter((p) => taugt(p, regel, { neu: false })).slice(0, soll);
  const passtDazu = (p) => !L.some((x) => x.h === p.h || woerter(x.t) === woerter(p.t))
    && !(regel.geschenk && warenart(p.t) && L.some((x) => warenart(x.t) === warenart(p.t)));
  const K = kategorien.map((k) => k.map((p, i) => ({ p, w: rang(p, i) })).filter((x) => taugt(x.p, regel)).sort((x, y) => y.w - x.w).map((x) => x.p));
  const je = K.length > 1 ? Math.ceil(soll / K.length) : soll;
  const aus = (k, n) => { let z = L.filter((x) => k.some((p) => p.h === x.h)).length; for (const p of k) { if (L.length >= soll || z >= n) break; if (passtDazu(p)) { L.push(p); z++; } } };
  for (const k of K) aus(k, je);
  for (const k of K) aus(k, soll);
  return L;
}

const esc = (s) => String(s).replace(/&(?!amp;|lt;|gt;|quot;)/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const TEXT = {
  de: { h: 'Passend dazu im Shop', ab: 'ab ', mehr: 'Mehr Auswahl: ', pfad: '' },
  fr: { h: 'À découvrir dans la boutique', ab: 'dès ', mehr: 'Plus de choix : ', pfad: '/fr' },
};
export function baueBlock(L, link, sprache = 'de') {
  const s = TEXT[sprache];
  const li = L.map((p) => `<li>\n<a href="${s.pfad}/products/${p.h}">${esc((sprache === 'fr' && p.fr) || p.t)}</a> – ${p.b > p.a ? s.ab : ''}CHF ${p.a.toFixed(2)}</li>\n`).join('');
  const mehr = link ? `<p>${s.mehr}<a href="${s.pfad}/collections/${link.h}">${esc((sprache === 'fr' && link.fr) || link.t)}</a></p>\n` : '';
  return `${ANFANG}\n<h2>${s.h}</h2><ul>\n${li}</ul>${mehr}${ENDE}`;
}
export function ersetze(html, block) {
  const b = leseBlock(html);
  return b ? html.slice(0, b.a) + block + html.slice(b.e) : html;
}
/** Vergleich ohne Leerraum: Shopify formatiert HTML beim Speichern um. */
export const gleich = (x, y) => { const n = (s) => (s || '').replace(/\s+/g, '').replace(/&amp;/g, '&').replace(/&quot;/g, '"'); return n(x) === n(y); };
/** Fester Wochentag (0 bis 6) je Ratgeber, damit jeder einmal pro Woche geprueft wird. */
export const wochentag = (h) => [...h].reduce((z, c) => (z * 31 + c.charCodeAt(0)) % 100003, 7) % 7;
