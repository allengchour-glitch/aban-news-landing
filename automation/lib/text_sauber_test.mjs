import assert from 'node:assert/strict';
import { putzen, ersetzen, saeubern, titelEnglisch } from './text_sauber.mjs';
let n = 0; const gleich = (a, b, w) => { n++; assert.equal(a, b, w); }; const wahr = (x, w) => { n++; assert.ok(x, w); };
const P = '<p>Ein gepolstertes Kissen für Stühle in Küche und Esszimmer. Der Bezug aus Cord ist fein gerippt.</p>';
const VOR = '<h3><h3>Deine Vorteile</h3></h3><ul><li>Bezug aus Cord</li></ul>';
const BLOCK = '<div class="ls-produktdetails"><h3>Details auf einen Blick</h3><ul><li>Ein gepolstertes Kissen für Stühle in Küche und Esszimmer</li><li>Der Bezug aus Cord ist fein gerippt</li></ul><h3>Versand &amp; Lieferung</h3><p>Lieferung 10–20 Werktage. 30 Tage Rückgaberecht gemäss Shop-Angaben.</p> ';
const BOX = '<div style="background:#f7faf7"><strong>🛡️ Sorglos shoppen:</strong> 🚚 Lieferung 10–20 Werktage</div>';
// Doppelter Block weg, Kasten zu, Lieferzeile bleibt genau einmal
gleich(putzen(P + VOR + BLOCK), P + '<h3>Deine Vorteile</h3><ul><li>Bezug aus Cord</li></ul><h3>Versand &amp; Lieferung</h3><p>Lieferung 10–20 Werktage. 30 Tage Rückgabe.</p>');
gleich(putzen(P + VOR + BOX + BLOCK), P + '<h3>Deine Vorteile</h3><ul><li>Bezug aus Cord</li></ul>' + BOX);
// Neues im Block bleibt stehen
wahr(putzen(P + BLOCK.replace('</ul>', '<li>Füllung aus Schaumstoff</li></ul>')).includes('<h3>Details auf einen Blick</h3><ul><li>Füllung aus Schaumstoff</li></ul>'));
// Andere Lieferzeiten bleiben, nur der Nachsatz geht
wahr(putzen(P + '<p>Lieferung 2–4 Werktage. 30 Tage Rückgaberecht gemäss Shop-Angaben.</p>' + BOX).includes('Lieferung 2–4 Werktage. 30 Tage Rückgabe.'));
// Ein geschlossener Kasten mit Datentabelle bleibt unberührt
const TAB = P + '<div class="ls-feed-details"><ul><li><strong>Gewicht:</strong> 200 g</li></ul></div>'; gleich(putzen(TAB), TAB);
gleich(putzen(putzen(P + VOR + BLOCK)), putzen(P + VOR + BLOCK), 'zweimal putzen ändert nichts mehr');
wahr(!/Lieferanten/.test(putzen(P + '<p>Nutze es nur wie vom Lieferanten beschrieben. Angaben aus dem Datenblatt des Lieferanten.</p>')));
// Englischer Name als Satzanfang
gleich(ersetzen('<p>Das Printed Lace-Patchwork V-Neck Long-Sleeve Dress ist ein elegantes Kleid.</p>', 'Damenmode')[0], '<p>Dieses Modell ist ein elegantes Kleid.</p>');
gleich(ersetzen('<p>Die Shell-toe Non-Slip Toddler Shoes sind bequem.</p>', 'Kinderschuhe')[0], '<p>Diese Schuhe sind bequem.</p>');
gleich(ersetzen('<p>Das Men\'s Thick Cowhide Commuter Leather Handbag ist eine Tasche.</p>', '')[0], '<p>Dieses Produkt ist eine Tasche.</p>');
gleich(ersetzen('<p>Mit dem Portable Four-in-one Car Charger wird dein Handy geladen.</p>', '')[0], '<p>Damit wird dein Handy geladen.</p>');
for (const t of ['<p>Das Design in Off-White passt zu allem.</p>', '<p>Das Design in Striped Velvet Look passt zu allem.</p>', '<p>Das Kleid mit V-Ausschnitt ist leicht.</p>', '<p>Der Yoga Pullover ist weich.</p>', '<p>Die Bluetooth Smartwatch bietet viele Funktionen.</p>', '<p>Dieses 12-teilige Make-up Pinselset ist handlich.</p>', '<p>Das Baby Set bietet alles für den Start.</p>']) gleich(ersetzen(t, 'Damenmode')[0], t);
// Zusammenspiel mit den Wortregeln
const z = saeubern('<p>Das Womens Long-sleeved Striped Lace-up Shirt Dress ist weich.</p><ul><li>Fischmaul</li><li>Elektroplattierung</li></ul>', { typ: 'Damenschuhe' });
wahr(z.startsWith('<p>Diese') || z.startsWith('<p>Dieses')); wahr(z.includes('Peeptoe') && z.includes('Metallbeschichtung') && !z.includes('Fischmaul'));
gleich(saeubern(''), ''); gleich(saeubern(null), '');
// Titelwörter
for (const t of ['Suede Pumps', 'Striped Hoodie · Herren', 'Grosses Laptop-Backpack', 'Blumen-Dress lang', 'Herz-Bracelet', 'Cotton-Kissenbezug', 'Kinder Coconut Sneakers']) wahr(titelEnglisch(t).length > 0, t);
for (const t of ['Damen-Pumps in Wildleder-Optik', 'Herren-Shirt mit Print', 'Smartwatch mit Pulsmesser', 'Silikonhülle für Magic Keyboard', 'Lidschatten-Palette «Autumn Cherry»', 'High-Waist-Jeans', 'Boots mit Fell', 'Baby-Set, 3-teilig', 'Hundeleine «Purple Leather»']) assert.deepEqual(titelEnglisch(t), [], t), n++;
// gelernt aus 6 655 berichtigten Namen (27.12.2026); Lehnwörter der Mode bleiben erlaubt
for (const t of ['Oversized Fishmouth Sandalen mit Metall-Wedge', 'Silk-Schal 53 cm', 'Sandalen mit Chunky Heel und Riemchen', 'Elegante Mid-Heel Pumps', 'Polka-Dot Shirt', 'Breathable Wanderschuhe', 'Vintage Camisole mit Wellenmuster']) { n++; assert.ok(titelEnglisch(t).length, `muss auffallen: ${t}`); }
for (const t of ['High Heels mit spitzer Zehe', 'Chunky-Sneaker mit dicker Sohle', 'Oversized-Shirt für Herren', 'Lidschattenpalette «Milky Way», 30 Farben', 'Softshell-Jacke für Damen', 'Powerbank mit Kabel', 'Hülle mit Ständer für Magic Keyboard', 'Blockabsatz-Pumps in Wildleder-Optik']) { n++; assert.deepEqual(titelEnglisch(t), [], `darf nicht auffallen: ${t}`); }
console.log(`text_sauber: ${n} Prüfungen ok`);
