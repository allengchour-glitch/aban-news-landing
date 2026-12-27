import assert from 'node:assert/strict';
import { goldText, goldHtml, goldAngabe, massivGold, istSchmuck, VERBOTEN } from './gold_angaben.mjs';
let n = 0; const gl = (a, b, t) => { n++; assert.deepEqual(a, b, t); }, ok = (a, t) => { n++; assert.ok(a, t); };
const S = { fullName: 'Apparel & Accessories > Jewelry > Bracelets' }, P = (x) => ({ category: S, title: 'Armband', descriptionHtml: '', seo: {}, options: [], ...x });
// Wendungen aus den Texten vom 27.12.2026
gl(goldText('Sie besteht aus einer Legierung, die silber- und goldplattiert ist.'), 'Sie besteht aus einer Legierung, die silber- und goldfarben beschichtet ist.');
gl(goldText('aus Legierung mit Silber- oder Goldplattierung.'), 'aus Legierung mit silber- oder goldfarbener Beschichtung.');
gl(goldText('Die Kette besitzt einen Anhänger aus 18k-Gold.'), 'Die Kette besitzt einen Anhänger aus goldfarbenem Metall.');
gl(goldText('Es besteht aus 18K Weissgold und ist 17 cm lang.'), 'Es besteht aus silberfarbenem Metall und ist 17 cm lang.');
gl(goldText('Sie besteht aus Edelstahl und 18k Gold.'), 'Sie besteht aus Edelstahl mit goldfarbener Beschichtung.');
gl(goldText('aus Kupfer mit echtvergoldeter Oberfläche'), 'aus Kupfer mit vergoldeter Oberfläche');
gl(goldText('Armband aus Titanstahl mit 18K-Vergoldung'), 'Armband aus Titanstahl mit Vergoldung'); gl(goldText('Mit 18 Karat Gold beschichtet'), 'Vergoldet');
gl(goldText('Kupfer, mit Goldplattierung versehen'), 'Kupfer, vergoldet'); gl(goldText('Es besteht aus Goldplattierung.'), 'Es ist goldfarben beschichtet.');
gl(goldHtml('<ul><li>Silber- oder Goldplattierung</li><li>18K-Vergoldung</li></ul>'), '<ul><li>Silber- oder goldfarben beschichtet</li><li>Vergoldung</li></ul>');
gl(goldHtml('<a href="/products/ring-18k-gold">Ring</a>'), '<a href="/products/ring-18k-gold">Ring</a>', 'Adressen bleiben');
gl(goldText('Perlenarmband 14 K Gold'), 'Perlenarmband, goldfarben');
gl(goldText('Die Brosche besteht aus mit echtem Gold plattiertem Kupfer.'), 'Die Brosche besteht aus vergoldetem Kupfer.'); gl(goldText('Mit echtem Gold plattiert'), 'Vergoldet');
gl(goldText('Kette aus 18K Gold plattiertem Messing'), 'Kette aus vergoldetem Messing', 'Beschichtung bleibt Beschichtung');
// Was kein Fall ist
const trifft = (t) => { VERBOTEN.lastIndex = 0; return VERBOTEN.test(t); };
for (const t of ['Ring mit 14 mm Stein', 'Kupfer mit einer Reinheit von 99,99 %', 'Moissanit mit 3 Karat', 'Goldfarben', 'Vergoldet', '24 künstliche Nägel', 'Grösse 18 cm', 'Kette, goldfarben beschichtet']) ok(!trifft(t), t);
for (const t of ['18K Gold', '18K-Vergoldung', '14 Karat Gold', 'goldplattiert', 'Gold filled', 'Echtgold', 'echtes Gold', 'mit 18-karätiger Vergoldung', 'NMSE-18K', '24K Weiss', 'Feingold']) ok(trifft(t), t);
// Ganzer Artikel
gl(goldAngabe(P({ title: 'Armreif mit Emaille und 24K-Vergoldung' })), { werte: [], title: 'Armreif mit Emaille und Vergoldung' });
gl(goldAngabe(P({ title: 'Goldplattierter Ring', seo: { title: null, description: 'Ring mit 18K-Vergoldung.' } })), { werte: [], title: 'Vergoldeter Ring', seo: { title: undefined, description: 'Ring mit Vergoldung.' } });
gl(goldAngabe(P({ options: [{ name: 'Farbe', values: ['18K Gold', 'Silber', '24K Weiss', 'Weiss'] }] })).werte, [{ option: 'Farbe', alt: '18K Gold', neu: 'Goldfarben' }], '«Weiss» gibt es schon');
gl(goldAngabe(P({ options: [{ name: 'Farbe', values: ['18K Rot', '14K Rot'] }] }))?.werte ?? null, null, 'Farbe ohne Goldwort: kein Fall');
gl(goldAngabe(P({ descriptionHtml: '<p>Schlichtes Armband.</p><p>🛡️ Sorglos</p><a>18K-Vergoldung</a>' })), null, 'Verweise unter dem Text zählen nicht');
gl(goldAngabe(P({ title: 'Armband, vergoldet' })), null); gl(goldAngabe({ ...P({ title: 'Serum 24K Gold' }), category: { fullName: 'Health & Beauty > Skin Care' } }), null, 'nur Schmuck und Uhren');
ok(istSchmuck({ productType: 'Schmuck' })); ok(istSchmuck({ category: { fullName: 'Apparel & Accessories > Jewelry > Watches' } })); ok(!istSchmuck({ productType: 'Haushalt', category: { fullName: 'Home & Garden' } })); ok(!istSchmuck({}));
{ const x = goldAngabe(P({ title: 'Kette', descriptionHtml: '<p>Kette mit 18K-Vergoldung.</p>' })); gl(x.descriptionHtml, '<p>Kette mit Vergoldung.</p>'); gl(goldAngabe(P({ title: 'Kette', descriptionHtml: x.descriptionHtml })), null, 'zweiter Lauf ändert nichts'); }
// Ganzes Gold behauptet
ok(massivGold(P({ title: 'Moissanit-Armband mit 18K Weissgold', descriptionHtml: '<p>Es besteht aus 18K Weissgold.</p>' }))); ok(massivGold(P({ title: 'Ring', descriptionHtml: '<p>Ring aus 14 Karat Gold.</p>' })));
ok(!massivGold(P({ descriptionHtml: '<p>Edelstahl mit Anhänger aus 18k-Gold.</p>' })), 'anderes Metall genannt'); ok(!massivGold(P({ descriptionHtml: '<p>Mit 18K Gold beschichtet.</p>' }))); ok(!massivGold(P({ title: 'Armband in Gold' })));
ok(!massivGold({ ...P({ title: 'Maske mit 24K Gold' }), category: { fullName: 'Health & Beauty' } }));
console.log(`gold_angaben: ${n} Prüfungen ok`);
