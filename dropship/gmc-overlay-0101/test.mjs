import { kennungen } from './lib.mjs';
let n = 0, schlecht = 0;
const ok = (b, was) => { n++; if (!b) { schlecht++; console.error('FEHLER: ' + was); } };
const wirft = (f, was, teil) => {
  n++;
  try { f(); schlecht++; console.error('FEHLER, hätte werfen müssen: ' + was); }
  catch (e) { if (teil && !e.message.includes(teil)) { schlecht++; console.error(`FEHLER, falsche Meldung bei ${was}: «${e.message}»`); } }
};

const k = kennungen('15447923917185');
ok(k.length === 2, 'zwei Formen aus einer nackten Zahl');
ok(k[0] === 'gid://shopify/ProductVariant/15447923917185', 'Variante zuerst');
ok(k[1] === 'gid://shopify/Product/15447923917185', 'Produkt als zweite Form');
ok(kennungen(' 123 ').length === 2, 'Leerzeichen rundherum stören nicht');
ok(kennungen('gid://shopify/Product/9')[0] === 'gid://shopify/Product/9', 'fertige Kennung bleibt');
ok(kennungen('gid://shopify/Product/9').length === 1, 'fertige Kennung wird nicht verdoppelt');
wirft(() => kennungen(''), 'leere Kennung', 'leere Kennung');
wirft(() => kennungen(null), 'null', 'leere Kennung');
wirft(() => kennungen(undefined), 'undefined', 'leere Kennung');
wirft(() => kennungen('abc'), 'Text statt Zahl', 'nicht lesbar');
wirft(() => kennungen('12a'), 'Zahl mit Buchstabe');
wirft(() => kennungen('1 2'), 'zwei Zahlen', 'nicht lesbar');
wirft(() => kennungen('   '), 'nur Leerzeichen', 'leere Kennung');

console.log(`${n} Prüfungen, ${schlecht} Fehler`);
process.exit(schlecht ? 1 : 0);
