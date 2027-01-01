import { verkaufsZahl, topListe, luecken, luckenZaehlen } from './lib.mjs';
let n = 0, schlecht = 0;
const gleich = (a, b, was) => { n++; const x = JSON.stringify(a), y = JSON.stringify(b);
  if (x !== y) { schlecht++; console.error(`FEHLER ${was}: ${x} statt ${y}`); } };

const b = (...zeilen) => ({ lineItems: { nodes: zeilen.map(([id, q]) => ({ product: id ? { id } : null, quantity: q })) } });
const z = verkaufsZahl([b(['a', 2], ['b', 1]), b(['a', 3], [null, 9])]);
gleich([...z.entries()], [['a', 5], ['b', 1]], 'verkaufsZahl summiert und lässt gelöschte aus');
gleich([...verkaufsZahl().entries()], [], 'verkaufsZahl ohne Argument');
gleich([...verkaufsZahl([{}, null]).entries()], [], 'verkaufsZahl mit leeren Bestellungen');
gleich(topListe(z, 1), [{ id: 'a', stueck: 5 }], 'topListe nimmt den grössten');
gleich(topListe(z, 9).length, 2, 'topListe über den Bestand hinaus');
gleich(topListe(z, 0), [], 'topListe Grenze 0');
gleich(topListe(new Map([['b', 1], ['a', 1]])), [{ id: 'a', stueck: 1 }, { id: 'b', stueck: 1 }], 'topListe bei Gleichstand nach Kennung');

const gut = {
  vendor: 'SKMEI', productType: 'Armbanduhr', category: { name: 'Watches' },
  descriptionHtml: '<p>' + 'x'.repeat(250) + '</p>', seo: { description: 'kurz' },
  variants: { nodes: [{ barcode: '123', sku: 'S1', availableForSale: true, inventoryItem: { measurement: { weight: { value: 0.3 } } } }] },
  media: { nodes: [1, 2, 3] },
};
gleich(luecken(gut), [], 'vollständiges Produkt hat keine Lücke');
gleich(luecken(null), ['produkt-fehlt'], 'fehlendes Produkt');
gleich(luecken({ ...gut, vendor: '' }), ['marke'], 'leere Marke');
gleich(luecken({ ...gut, vendor: ' LuxeStyle ' }), ['marke'], 'eigener Name ist keine Marke');
gleich(luecken({ ...gut, productType: '  ' }), ['art'], 'leere Art');
gleich(luecken({ ...gut, category: null }), ['google-kategorie'], 'fehlende Google-Kategorie');
gleich(luecken({ ...gut, descriptionHtml: '<p>kurz</p>' }), ['text-zu-kurz'], 'kurzer Text');
gleich(luecken({ ...gut, descriptionHtml: '<p>' + '<b></b>'.repeat(400) + '</p>' }), ['text-zu-kurz'], 'nur Auszeichnung zählt nicht als Text');
gleich(luecken({ ...gut, seo: {} }), ['seo-text'], 'fehlender SEO-Text');
gleich(luecken({ ...gut, variants: { nodes: [] } }), ['keine-ausfuehrung', 'wenig-bilder'].slice(0, 1).concat([]), 'ohne Ausführung');
gleich(luecken({ ...gut, variants: { nodes: [{ ...gut.variants.nodes[0], barcode: '' }] } }), ['gtin'], 'fehlender GTIN');
gleich(luecken({ ...gut, variants: { nodes: [gut.variants.nodes[0], { barcode: '9', sku: '', availableForSale: true, inventoryItem: { measurement: { weight: { value: 1 } } } }] } }), ['sku'], 'eine Ausführung ohne SKU reicht');
gleich(luecken({ ...gut, variants: { nodes: [{ ...gut.variants.nodes[0], inventoryItem: { measurement: { weight: { value: 0 } } } }] } }), ['gewicht'], 'Gewicht 0 zählt als fehlend');
gleich(luecken({ ...gut, variants: { nodes: [{ ...gut.variants.nodes[0], availableForSale: false }] } }), ['nicht-kaufbar'], 'keine kaufbare Ausführung');
gleich(luecken({ ...gut, media: { nodes: [1, 2] } }), ['wenig-bilder'], 'unter drei Bildern');
gleich(luecken({ ...gut, media: {} }), ['wenig-bilder'], 'ohne Bilder');
gleich(luecken({ vendor: '', productType: '', category: null, descriptionHtml: '', seo: {}, variants: { nodes: [] }, media: { nodes: [] } }),
  ['marke', 'art', 'google-kategorie', 'text-zu-kurz', 'seo-text', 'keine-ausfuehrung', 'wenig-bilder'], 'alles fehlt');

gleich(luckenZaehlen([{ luecken: ['gtin', 'marke'] }, { luecken: ['gtin'] }, {}]), [['gtin', 2], ['marke', 1]], 'luckenZaehlen');
gleich(luckenZaehlen(), [], 'luckenZaehlen ohne Argument');

console.log(`${n} Prüfungen, ${schlecht} Fehler`);
process.exit(schlecht ? 1 : 0);
