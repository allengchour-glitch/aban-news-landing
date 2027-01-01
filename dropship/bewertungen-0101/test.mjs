#!/usr/bin/env node
/** Prüfungen für dropship/bewertungen-0101/lib.mjs — reine Rechnung, kein Netz. */
import { bewertung, seitenBefund, urteil } from './lib.mjs';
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

// --- urteil()
gl(urteil(null, { badge: null, aggregateRating: false }).art, 'ohne-bewertung', 'ohne Bewertung');
gl(urteil({ a: 4, c: 2 }, null).art, 'ungemessen', 'Seite nicht gelesen');
gl(urteil({ a: 4, c: 2 }, { badge: { a: 4, c: 2 }, aggregateRating: true }).art, 'in-ordnung', 'Rating vorhanden');
gl(urteil({ a: 4, c: 2 }, { badge: { a: 4, c: 2 }, aggregateRating: false }).art, 'befund', 'Badge ohne Rating = Befund');
gl(urteil({ a: 4, c: 2 }, { badge: null, aggregateRating: false }).art, 'badge-fehlt', 'kein Badge = eigene Art');
// Das Rating geht dem fehlenden Badge vor: steht es strukturiert da, ist alles gut.
gl(urteil({ a: 4, c: 2 }, { badge: null, aggregateRating: true }).art, 'in-ordnung', 'Rating ohne Badge ist in Ordnung');
ok(urteil({ a: 4.25, c: 8 }, { badge: { a: 4.25, c: 8 }, aggregateRating: false }).text.includes('8'), 'Text nennt die Anzahl');

console.log(`${n} Prüfungen, ${f} Fehler`);
process.exit(f ? 1 : 0);
