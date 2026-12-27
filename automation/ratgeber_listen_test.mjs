#!/usr/bin/env node
/** Test ohne Netz: Auswahl, Sperren, Block deutsch und franzoesisch, Text ausserhalb bleibt unberuehrt. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { leseBlock, taugt, warenart, waehle, baueBlock, ersetze, gleich, wochentag, ANFANG, ENDE } from './lib/ratgeber_listen.mjs';

let n = 0;
const ok = (b, t) => { assert.ok(b, t); n++; };
const p = (h, t, x = {}) => ({ h, t, fr: '', a: 20, b: 20, aktiv: true, kaufbar: true, tags: [], sterne: 0, anzahl: 0, ...x });

// Block lesen
const html = `<p>Vorher</p>\n${ANFANG}\n<h2>Passend dazu im Shop</h2><ul>\n<li>\n<a href="/products/a-1">A</a> – CHF 1.00</li>\n<li>\n<a href="/products/b%C3%A4r?variant=3">B</a></li>\n</ul><p><a href="/collections/x">Mehr</a></p>\n${ENDE}\n<p>Nachher</p>`;
const b = leseBlock(html);
ok(b.handles.join() === 'a-1,bär', 'Handles gelesen, Varianten abgetrennt, Umlaute entschluesselt');
ok(leseBlock('<p>ohne</p>') === null && leseBlock(ANFANG + 'offen') === null && leseBlock(undefined) === null, 'ohne vollstaendige Marke kein Block');

// Beurteilung
ok(taugt(p('a', 'Yogamatte')), 'guter Artikel');
ok(!taugt(undefined) && !taugt(p('a', 'X', { aktiv: false })) && !taugt(p('a', 'X', { kaufbar: false })) && !taugt(p('a', 'X', { a: 0 })), 'Entwurf, ausverkauft, ohne Preis');
for (const t of ['nicht-bewerben', '18plus', 'raucher-zubehoer', 'grind-nicht-live', 'google-policy', 'verdeckte-ueberwachung']) ok(!taugt(p('a', 'X', { tags: ['x', t] })), `Sperr-Tag ${t}`);
ok(!taugt(p('a', 'Faltbare Drohne mit Kamera')) && !taugt(p('a', 'Velohelm für Kinder')) && taugt(p('a', 'Bild von Helmut')), 'Drohnen und Helme nie, Helmut schon');
ok(taugt(p('a', 'Seidenkissenbezug'), { passt: 'seide|satin' }) && !taugt(p('a', 'Leinenkissen'), { passt: 'seide|satin' }), 'Muster passt');
ok(!taugt(p('a', 'Digitale Sonnenbrille'), { nicht: 'digital' }), 'Muster nicht, ohne Gross und Klein');
ok(!taugt(p('a', 'X', { a: 50 }), { max: 30 }) && taugt(p('a', 'X', { a: 30 }), { max: 30 }), 'Preisgrenze');
ok(!taugt(p('a', 'X', { a: 180 })) && taugt(p('a', 'X', { a: 180 }), {}, { neu: false }), 'Teures wird nicht neu vorgeschlagen, bleibt aber stehen');

// Warenart
ok(warenart('Herren Quarz-Armbanduhr') === 'uhr' && warenart('Damenuhr') === 'uhr' && warenart('Leder-Armband') === 'armband', 'Uhr geht vor Armband');
ok(warenart('Automatisches Uhrwerk') !== 'uhr' && warenart('Yogamatte') === '', 'Uhrwerk ist keine Uhr');

// Auswahl
const K1 = [p('k1', 'Diffuser Holz rund'), p('k2', 'Diffuser Flamme gross'), p('k3', 'Lampe Mond klein'), p('k4', 'Kerze Soja weiss')];
const K2 = [p('m1', 'Matte Kork natur'), p('m2', 'Matte Gummi schwarz'), p('m3', 'Block Kork hell')];
ok(waehle([], [K1, K2]).map((x) => x.h).join() === 'k1,k2,m1,m2', 'zwei aus jeder Kategorie');
ok(waehle([], [K1]).length === 4 && waehle([], [K1.slice(0, 1), K2]).length === 4, 'duenne Kategorie wird aus der zweiten aufgefuellt');
ok(waehle([p('alt', 'Alter Liebling')], [K1]).map((x) => x.h).join() === 'alt,k1,k2,k3', 'guter Bestand bleibt vorn');
ok(waehle([p('teuer', 'Sofa Cord grau', { a: 400 })], [K1])[0].h === 'teuer', 'teurer Bestand bleibt stehen');
ok(waehle([p('alt', 'Alt', { aktiv: false }), p('k3', 'Lampe Mond klein')], [K1]).map((x) => x.h).join() === 'k3,k1,k2,k4', 'Entwurf faellt weg, nichts doppelt');
ok(waehle([], [[p('a', 'Diffuser Holz rund'), p('b', 'Diffuser Holz rund, 200 ml'), ...K2]]).filter((x) => /Diffuser/.test(x.t)).length === 1, 'fast gleiche Namen nur einmal');
const UHR = [p('u1', 'Damenuhr Gold'), p('u2', 'Damenuhr Silber mit Strass'), p('s', 'Hausschuhe Plüsch'), p('k', 'Kette Herz')];
ok(waehle([], [UHR], { geschenk: true }).map((x) => x.h).join() === 'u1,s,k' && waehle([], [UHR]).length === 4, 'Geschenkliste ohne zweite Uhr');
const STERN = [...K1.slice(0, 3), p('top', 'Tasse Berg blau', { sterne: 4.8, anzahl: 40 })];
ok(waehle([], [STERN])[0].h === 'top' && waehle([], [[...K1.slice(0, 3), p('flop', 'Tasse Tal rot', { sterne: 3, anzahl: 90 })]])[0].h === 'k1', 'gut bewertet zuerst, schlecht bewertet nicht');
ok(waehle(Array.from({ length: 9 }, (_, i) => p(`z${i}`, `Artikel ${'abcdefghi'[i]}aaaaaa`)), [], {}, 6).length === 6, 'nie mehr als gewollt');

// Block bauen
const de = baueBlock([p('a-1', 'Topf & Deckel', { fr: 'Casserole & couvercle', a: 16.9, b: 24.9 }), p('b', 'Pfanne')], { h: 'kueche', t: 'Küche & Kochen', fr: 'Cuisine' });
ok(de.startsWith(ANFANG) && de.endsWith(ENDE) && de.includes('>Topf &amp; Deckel</a> – ab CHF 16.90</li>') && de.includes('>Pfanne</a> – CHF 20.00</li>'), 'deutsch: Preis, «ab» nur bei Spanne, & maskiert');
ok(de.includes('Mehr Auswahl: <a href="/collections/kueche">Küche &amp; Kochen</a>'), 'deutsch: Link zur Kategorie');
const fr = baueBlock([p('a-1', 'Topf', { fr: 'Casserole', a: 16.9, b: 24.9 }), p('b', 'Pfanne')], { h: 'kueche', t: 'Küche', fr: 'Cuisine' }, 'fr');
ok(fr.includes('href="/fr/products/a-1">Casserole</a> – dès CHF 16.90') && fr.includes('>Pfanne</a>') && fr.includes('<a href="/fr/collections/kueche">Cuisine</a>') && fr.includes('À découvrir'), 'franzoesisch mit Rueckfall auf den deutschen Namen');
ok(!baueBlock([p('a', 'A')], null).includes('/collections/') && baueBlock([p('a', 'A &amp; B')], null).includes('A &amp; B<') && baueBlock([p('a', '<b>x')], null).includes('&lt;b&gt;x'), 'ohne Kategorie kein Link, nichts doppelt maskiert, kein HTML im Namen');

// Ersetzen
const e = ersetze(html, de);
ok(e.startsWith('<p>Vorher</p>\n') && e.endsWith('\n<p>Nachher</p>') && e.includes('Topf') && !e.includes('b%C3%A4r'), 'nur der Block wird ersetzt');
ok(ersetze('<p>ohne Marke</p>', de) === '<p>ohne Marke</p>', 'ohne Marke unveraendert');
ok(gleich('<ul>\n<li> A &amp; B</li>', '<ul><li>A & B</li>') && !gleich('CHF 10.00', 'CHF 10.90'), 'Vergleich ohne Leerraum, Preis zaehlt');

// Zuordnung
const Z = JSON.parse(fs.readFileSync(new URL('../dropship/ratgeber-listen/zuordnung.json', import.meta.url), 'utf8'));
ok(Object.keys(Z).length >= 150, 'Zuordnung vollstaendig'); // stillgelegte Ratgeber duerfen fehlen
for (const [h, r] of Object.entries(Z)) {
  assert.ok(Array.isArray(r.kategorien) && r.kategorien.length && r.kategorien.every((k) => /^[a-z0-9-]+$/.test(k)), `${h}: Kategorien`);
  for (const f of ['passt', 'nicht']) if (r[f]) new RegExp(r[f], 'i');
}
n++;
const TAGE = Object.keys(Z).reduce((o, h) => { o[wochentag(h)] = (o[wochentag(h)] || 0) + 1; return o; }, {});
ok(Object.keys(TAGE).length === 7 && Math.max(...Object.values(TAGE)) <= 45 && Math.min(...Object.values(TAGE)) >= 10, `ueber die Woche verteilt: ${JSON.stringify(TAGE)}`);
console.log(`ratgeber_listen: ${n} Prüfungen in Ordnung`);
