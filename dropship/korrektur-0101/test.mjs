// Prüfungen der Korrekturrunde 1.1.2027: node dropship/korrektur-0101/test.mjs
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { NASS, nasseSaetze, nochNass, ersetzen, hinweisEinsetzen } from './lib.mjs';

let n = 0; const p = (b, was) => { n++; assert.ok(b, was); };

// — nochNass: findet die unbelegte Angabe in jedem Feld, auch in Zusammensetzungen
p(nochNass({ t: 'Wasserdichtes Armband' }).length === 1, 'Wasserdichtes im Titel');
p(nochNass({ t: 'wasserfeste Hülle' }).length === 1, 'wasserfest');
p(nochNass({ t: 'IP67 zertifiziert' }).length === 1, 'IP-Klasse gilt als Angabe');
p(nochNass({ t: 'waterproof band' }).length === 1, 'englisch');
p(nochNass({ t: 'Schrittzähler mit Farbdisplay' }).length === 0, 'sauberer Titel ist sauber');
p(nochNass({ a: 'trocken', b: 'wasserdicht', c: 'wasserdicht' }).join(',') === 'b,c', 'nennt alle Felder');
p(nochNass({ t: '' }).length === 0 && nochNass({}).length === 0, 'leer ist kein Befund');
// Das globale g-Flag darf den Zustand nicht über Aufrufe schleppen (lastIndex-Falle)
p(nochNass({ t: 'wasserdicht' }).length === 1 && nochNass({ t: 'wasserdicht' }).length === 1, 'zweimal derselbe Befund');

// — nasseSaetze: gibt ganze Sätze, nicht Wörter
const s = nasseSaetze('<p>Es zählt Schritte. Das Armband ist wasserdicht und leicht.</p><p>Akku 7 Tage.</p>');
p(s.length === 1, 'genau ein betroffener Satz');
p(s[0] === 'Das Armband ist wasserdicht und leicht.', 'ganzer Satz, ohne Tags: ' + s[0]);
p(nasseSaetze('<p>alles trocken</p>').length === 0, 'kein Treffer, keine Ausgabe');

// — ersetzen: jede Ersetzung muss genau einmal greifen
p(ersetzen('a b c', [{ alt: 'b', neu: 'x' }]).text === 'a x c', 'ersetzt');
p(ersetzen('a b c', [{ alt: 'z', neu: 'x' }]).fehler.length === 1, 'fehlender Text ist ein Fehler');
p(ersetzen('b a b', [{ alt: 'b', neu: 'x' }]).fehler.length === 1, 'mehrfacher Treffer ist ein Fehler');
p(ersetzen('b a b', [{ alt: 'b', neu: 'x' }]).text === 'b a b', 'bei Mehrfachtreffer unverändert');
p(ersetzen('a', []).fehler.length === 0, 'leere Liste ist kein Fehler');

// — hinweisEinsetzen: idempotent und an der richtigen Stelle
const A = '<p>Das Öl ist nicht im Lieferumfang.</p><h2>Schritt 1</h2>';
const e1 = hinweisEinsetzen(A, { marker: 'mk', block: '<p>H</p>', nach: 'nicht im Lieferumfang' });
p(e1.wo.startsWith('nach'), 'findet den Anker');
p(e1.text.indexOf('<p>H</p>') < e1.text.indexOf('<h2>'), 'steht vor der nächsten Überschrift');
p(e1.text.includes('<!-- mk -->'), 'Marker gesetzt');
p(hinweisEinsetzen(e1.text, { marker: 'mk', block: '<p>H</p>', nach: 'nicht im Lieferumfang' }).wo === 'schon da', 'zweiter Lauf tut nichts');
p(hinweisEinsetzen(e1.text, { marker: 'mk', block: '<p>H</p>', nach: 'x' }).text === e1.text, 'und ändert nichts');
const e2 = hinweisEinsetzen('<p>ohne Anker</p>', { marker: 'mk', block: '<p>H</p>', nach: 'nicht im Lieferumfang' });
p(e2.wo.includes('am Ende'), 'ohne Anker ans Ende, und sagt es');
// Ein kurzer Marker darf nicht zufällig im Fliesstext anschlagen
p(hinweisEinsetzen('<p>im Lieferumfang</p>', { marker: 'm', block: '<p>H</p>', nach: null }).wo !== 'schon da', 'Marker nur als Kommentar');

// — Plan: die Ziele sind gesetzt und der Plan verspricht nichts Unbelegtes
const plan = JSON.parse(readFileSync(new URL('./plan.json', import.meta.url), 'utf8'));
p(plan.produkt.handle && plan.artikel.handle, 'Handles gesetzt');
p(nochNass({ t: plan.produkt.titel_neu, s: plan.produkt.seo_titel, d: plan.produkt.seo_text }).length === 0, 'neuer Titel ohne Dichtheits-Angabe');
p(plan.produkt.seo_titel.length <= 60, 'SEO-Titel höchstens 60 Zeichen: ' + plan.produkt.seo_titel.length);
p(plan.produkt.seo_text.length <= 155, 'SEO-Text höchstens 155 Zeichen: ' + plan.produkt.seo_text.length);
p(!/ß/.test(JSON.stringify(plan)), 'kein ß');
p(!/vier Farben|4 Farben/.test(plan.artikel.block_mit_link), 'Farbzahl steht nicht im Ratgeber');
p(/sechs Farben/i.test(JSON.stringify(plan)) === false, 'nirgends «sechs Farben»');
p(plan.artikel.block_ohne_link.includes('führen wir derzeit nicht'), 'sagt ehrlich, dass das Öl fehlt');
p(plan.artikel.block_mit_link.includes('zu klein'), 'Roll-on wird nicht als Wickel-Öl verkauft');
p(plan.artikel.block_mit_link.includes('/products/PLATZHALTER'), 'Platzhalter für den geprüften Handle');
for (const [k, v] of Object.entries({ mit: plan.artikel.block_mit_link, ohne: plan.artikel.block_ohne_link }))
  p(!/heil|therap|medizin|garantiert|100 ?%/i.test(v), 'keine Heilaussage im Block ' + k);

console.log(`${n} Prüfungen bestanden.`);
