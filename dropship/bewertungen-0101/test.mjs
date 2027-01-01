#!/usr/bin/env node
/** Prüfungen für dropship/bewertungen-0101/lib.mjs — reine Rechnung, kein Netz. */
import { bewertung, seitenBefund, urteil, sterneMetafeld, feldUrteil } from './lib.mjs';
let n = 0, f = 0;
const ok = (b, t) => { n++; if (!b) { f++; console.error('FEHLER', t); } };
const gl = (a, b, t) => ok(JSON.stringify(a) === JSON.stringify(b), `${t}: ${JSON.stringify(a)} statt ${JSON.stringify(b)}`);

// --- bewertung()
gl(bewertung('{"number_of_reviews":8,"average_rating":4.25}'), { a: 4.25, c: 8 }, 'Text wird gelesen');
gl(bewertung({ number_of_reviews: 3, average_rating: 5 }), { a: 5, c: 3 }, 'Objekt wird gelesen');
ok(bewertung('{"number_of_reviews":0,"average_rating":0}') === null, 'null Bewertungen = keine');
ok(bewertung('{"number_of_reviews":5,"average_rating":0}') === null, 'Schnitt 0 = keine');
ok(bewertung('{"number_of_reviews":0,"average_rating":4.5}') === null, 'Anzahl 0 = keine');
ok(bewertung('kaputt') === null, 'unlesbar = keine');
ok(bewertung(null) === null, 'null = keine');
ok(bewertung('{}') === null, 'leer = keine');
ok(bewertung('{"number_of_reviews":"x","average_rating":"y"}') === null, 'keine Zahl = keine');
gl(bewertung('{"number_of_reviews":"8","average_rating":"4.25"}'), { a: 4.25, c: 8 }, 'Zahl als Text zählt');

// --- seitenBefund(): das Badge steht auch in einer CSS-Regel
const css = '.jdgm-prev-badge[data-average-rating="0.00"] { display: none !important; }';
gl(seitenBefund(css).badge, null, 'CSS-Regel ist kein Badge');
const echt = css + '<div class="jdgm-prev-badge" data-average-rating="4.25" data-number-of-reviews="8">';
gl(seitenBefund(echt).badge, { a: 4.25, c: 8 }, 'echtes Badge wird gefunden');
ok(seitenBefund(echt).aggregateRating === false, 'ohne JSON-LD kein Rating');
gl(seitenBefund('').badge, null, 'leere Seite: kein Badge');

const ld = (o) => `<script type="application/ld+json">${JSON.stringify(o)}</script>`;
ok(seitenBefund(ld({ '@type': 'ProductGroup', aggregateRating: { ratingValue: 4.2 } })).aggregateRating === true, 'Rating im ProductGroup');
ok(seitenBefund(ld({ '@type': 'Product', aggregateRating: { ratingValue: 4 } })).aggregateRating === true, 'Rating im Product');
ok(seitenBefund(ld({ '@type': 'ProductGroup', hasVariant: [{ aggregateRating: { ratingValue: 4 } }] })).aggregateRating === true, 'Rating an einer Variante zählt');
ok(seitenBefund(ld({ '@type': 'ProductGroup', name: 'x' })).aggregateRating === false, 'ProductGroup ohne Rating');
ok(seitenBefund(ld({ '@type': 'Organization', aggregateRating: { ratingValue: 5 } })).aggregateRating === false, 'Rating am Unternehmen zaehlt nicht');
ok(seitenBefund(ld([{ '@type': 'BreadcrumbList' }, { '@type': 'Product', aggregateRating: {} }])).aggregateRating === false, 'leeres Rating-Objekt zaehlt nicht');
ok(seitenBefund(ld([{ '@type': 'BreadcrumbList' }, { '@type': 'Product', aggregateRating: { ratingValue: 4 } }])).aggregateRating === true, 'Liste wird durchsucht');
ok(seitenBefund('<script type="application/ld+json">{kaputt</script>').aggregateRating === false, 'unlesbares JSON-LD bricht nicht ab');
ok(seitenBefund(ld(null)).aggregateRating === false, 'null im JSON-LD bricht nicht ab');

// --- seitenBefund(): ist es ueberhaupt eine echte Produktseite?
const gross = 'judge.me<script type="application/ld+json">{}</script>' + 'x'.repeat(50001);
ok(seitenBefund(gross).echt === true, 'grosse Seite mit Judge.me und JSON-LD gilt als echt');
ok(seitenBefund('judge.me<script type="application/ld+json">{}</script>').echt === false, 'zu kleine Seite gilt nicht als echt');
ok(seitenBefund('x'.repeat(60000) + '<script type="application/ld+json">{}</script>').echt === false, 'ohne Judge.me nicht echt');
ok(seitenBefund('judge.me' + 'x'.repeat(60000)).echt === false, 'ohne JSON-LD nicht echt');
gl(seitenBefund('abc').bytes, 3, 'Byte-Zahl wird gemeldet');

// --- urteil()
gl(urteil(null, { badge: null, aggregateRating: false }).art, 'ohne-bewertung', 'ohne Bewertung');
gl(urteil({ a: 4, c: 2 }, null).art, 'ungemessen', 'Seite nicht gelesen');
gl(urteil({ a: 4, c: 2 }, { echt: false, bytes: 700, badge: null, aggregateRating: false }).art, 'ungemessen', 'keine echte Seite = ungemessen, kein Befund');
ok(urteil({ a: 4, c: 2 }, { echt: false, bytes: 700, badge: null, aggregateRating: false }).text.includes('700'), 'Text nennt die Byte-Zahl');
gl(urteil({ a: 4, c: 2 }, { echt: true, badge: null, aggregateRating: false }).art, 'badge-fehlt', 'echte Seite ohne Badge bleibt Befund');
gl(urteil({ a: 4, c: 2 }, { badge: { a: 4, c: 2 }, aggregateRating: true }).art, 'in-ordnung', 'Rating vorhanden');
gl(urteil({ a: 4, c: 2 }, { badge: { a: 4, c: 2 }, aggregateRating: false }).art, 'befund', 'Badge ohne Rating = Befund');
gl(urteil({ a: 4, c: 2 }, { badge: null, aggregateRating: false }).art, 'badge-fehlt', 'kein Badge = eigene Art');
// Das Rating geht dem fehlenden Badge vor: steht es strukturiert da, ist alles gut.
gl(urteil({ a: 4, c: 2 }, { badge: null, aggregateRating: true }).art, 'in-ordnung', 'Rating ohne Badge ist in Ordnung');
ok(urteil({ a: 4.25, c: 8 }, { badge: { a: 4.25, c: 8 }, aggregateRating: false }).text.includes('8'), 'Text nennt die Anzahl');


// --- sterneMetafeld(): Shopifys Standardfelder
gl(sterneMetafeld('{"value":"4.75","scale_min":"1.0","scale_max":"5.0"}', 16)?.a, 4.75, 'Rating-Metafeld wird gelesen');
gl(sterneMetafeld('{"value":"4.75"}', 16)?.c, 16, 'Anzahl wird uebernommen');
gl(sterneMetafeld('4.5', 3)?.a, 4.5, 'reine Zahl ohne JSON-Huelle zaehlt auch');
gl(sterneMetafeld(null, 16), null, 'ohne Rating kein Ergebnis');
gl(sterneMetafeld('{"value":"4.75"}', 0), null, 'Anzahl 0 zaehlt nicht');
gl(sterneMetafeld('{"value":"0"}', 16), null, 'Rating 0 zaehlt nicht');
gl(sterneMetafeld('kaputt{', 5), null, 'unlesbarer Wert ergibt nichts');

// --- feldUrteil(): der Vergleich, der die Ursache zeigt
gl(feldUrteil(null, null), 'ohne-bewertung', 'kein Judge.me-Wert');
gl(feldUrteil({ a: 4.75, c: 16 }, null), 'standardfeld-leer', 'Judge.me hat Sterne, Shopify-Feld leer');
gl(feldUrteil({ a: 4.75, c: 16 }, { a: 4.75, c: 16 }), 'standardfeld-gesetzt', 'beide gleich');
gl(feldUrteil({ a: 4.75, c: 16 }, { a: 4.5, c: 12 }), 'standardfeld-veraltet', 'Anzahl weicht ab');

console.log(`${n} Prüfungen, ${f} Fehler`);
process.exit(f ? 1 : 0);