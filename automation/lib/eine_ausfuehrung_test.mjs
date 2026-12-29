// node automation/lib/eine_ausfuehrung_test.mjs
import { ausfuehrungZuerst as z, gelieferteFarbe as f, mitFarbe as m, bildStamm as b, geliefertZeile as g } from './eine_ausfuehrung.mjs';
const V = (k, i) => [{ variantKey: k, variantImage: i }], A = 'https://x/a.jpg', B = 'https://x/b.jpg', C = 'https://x/c.jpg', G = [A, B, C]; let ok = 0, n = 0;
const p = (name, ist, soll) => { n++; if (JSON.stringify(ist) === JSON.stringify(soll)) ok++; else console.log('✗', name, JSON.stringify(ist), 'soll', JSON.stringify(soll)); };
p('Stelle 3 nach vorn', z(G, V('Gold', 'https://y/c_trans.jpeg?x=1'.replace('c_trans', 'c'))), [C, A, B]); p('schon vorn', z(G, V('Gold', A)), G); p('fehlt: davor', z(G, V('Gold', 'https://x/z.jpg')), ['https://x/z.jpg', A, B, C]);
p('Deckel', z(G, V('Gold', 'https://x/z.jpg'), 3), ['https://x/z.jpg', A, B]); p('mehrere Ausführungen', z(G, [...V('Rot', C), ...V('Blau', B)]), G); p('ohne Bild', z(G, V('Gold', '')), G); p('keine', z(G, []), G);
p('Stamm UUID', b('https://cdn/s/3c7b2775-1111-2222-3333-444455556666_trans.jpeg?v=1'), '3c7b2775-1111-2222-3333-444455556666');
for (const [k, s] of [['Gold', 'Gold'], ['Black-EU', 'Schwarz'], ['Dark brown', 'Dunkelbraun'], ['Light Blue-USB', 'Hellblau'], ['Black-USB Charging', 'Schwarz'], ['Green-17cm', 'Grün'], ['Beige-210x80', 'Beige'], ['Style 1', ''], ['Photo Color', ''], ['Set', ''], ['Black And Red', ''], ['Warm Light-Black', ''], ['Dark black', ''], ['Colorful', ''], ['Rose gold', 'Roségold']]) p('Farbe ' + k, f(V(k)), s);
p('zwei Ausführungen ohne Farbe', f([...V('Red'), ...V('Blue')]), ''); const D = '<div class="ls-produktdetails"><h4>Produktdetails</h4><ul><li><strong>Gewicht:</strong> 1 kg</li></ul></div>';
p('Zeile', m(D, 'Gold'), D.replace('<ul>', '<ul><li><strong>Farbe:</strong> Gold</li>')); p('ohne Farbe', m(D, ''), D); p('ohne Block', m('', 'Gold'), ''); p('schon da', m(m(D, 'Rot'), 'Gold'), m(D, 'Rot'));
p('Zeile Ledger', g('gid://shopify/Product/5', V('Dark  brown', C), '2026-12-29'), '5\tDark brown\tc\t1\t2026-12-29\n'); p('Ledger mehrere', g('gid://x/5', [...V('a'), ...V('b')]), '');
console.log(`eine_ausfuehrung: ${ok}/${n}`); process.exit(ok === n ? 0 : 1);
