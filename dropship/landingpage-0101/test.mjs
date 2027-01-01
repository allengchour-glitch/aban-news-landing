import { kennung, urteil, zaehlen } from './lib.mjs';
let n = 0, schlecht = 0;
const gleich = (a, b, was) => { n++; const x = JSON.stringify(a), y = JSON.stringify(b);
  if (x !== y) { schlecht++; console.error(`FEHLER ${was}: ${x} statt ${y}`); } };
const wirft = (f, was, teil) => { n++;
  try { f(); schlecht++; console.error('FEHLER, hätte werfen müssen: ' + was); }
  catch (e) { if (teil && !e.message.includes(teil)) { schlecht++; console.error(`FEHLER, falsche Meldung bei ${was}: «${e.message}»`); } } };

gleich(kennung('123'), 'gid://shopify/Product/123', 'nackte Zahl');
gleich(kennung(' 123 '), 'gid://shopify/Product/123', 'Zahl mit Leerzeichen');
gleich(kennung('gid://shopify/Product/9'), 'gid://shopify/Product/9', 'volle Kennung bleibt');
wirft(() => kennung(''), 'leer', 'leere Kennung');
wirft(() => kennung(null), 'null', 'leere Kennung');
wirft(() => kennung('abc'), 'Text', 'nicht lesbar');
wirft(() => kennung('gid://shopify/ProductVariant/9'), 'Variante', 'nicht lesbar');

const kauf = { nodes: [{ availableForSale: true }] };
gleich(urteil(null).art, 'geloescht', 'gelöschtes Produkt');
gleich(urteil({ status: 'DRAFT', onlineStoreUrl: 'u', variants: kauf }).art, 'nicht-aktiv', 'Entwurf');
gleich(urteil({ status: 'ARCHIVED', onlineStoreUrl: 'u', variants: kauf }).art, 'nicht-aktiv', 'archiviert');
gleich(urteil({ status: 'DRAFT', onlineStoreUrl: 'u', variants: kauf }).text, 'Status DRAFT — Sperre ist richtig', 'Entwurf nennt den Status');
gleich(urteil({ status: 'ACTIVE', onlineStoreUrl: null, variants: kauf }).art, 'nicht-veroeffentlicht', 'nicht veröffentlicht');
gleich(urteil({ status: 'ACTIVE', onlineStoreUrl: 'u', variants: { nodes: [{ availableForSale: false }] } }).art, 'ausverkauft', 'nichts kaufbar');
gleich(urteil({ status: 'ACTIVE', onlineStoreUrl: 'u', variants: { nodes: [{ availableForSale: false }, { availableForSale: true }] } }, 200).art, 'befund', 'eine kaufbare reicht');
gleich(urteil({ status: 'ACTIVE', onlineStoreUrl: 'u', variants: kauf }, 404).art, 'seite-fehler', 'Seite 404');
gleich(urteil({ status: 'ACTIVE', onlineStoreUrl: 'u', variants: kauf }, 404).text, 'Seite antwortet HTTP 404', 'Seitenfehler nennt den Code');
gleich(urteil({ status: 'ACTIVE', onlineStoreUrl: 'u', variants: kauf }, 200).art, 'befund', 'alles in Ordnung ist ein Befund');
gleich(urteil({ status: 'ACTIVE', onlineStoreUrl: 'u', variants: kauf }, 429).art, 'befund', '429 ist Drosselung, kein Seitenfehler');
// Eine Weiterleitung ist kein Fehler: Google folgt ihr und landet auf der Seite.
gleich(urteil({ status: 'ACTIVE', onlineStoreUrl: 'u', variants: kauf }, 301).art, 'befund', '301 ist kein Seitenfehler');
gleich(urteil({ status: 'ACTIVE', onlineStoreUrl: 'u', variants: kauf }, 302).art, 'befund', '302 ist kein Seitenfehler');
gleich(urteil({ status: 'ACTIVE', onlineStoreUrl: 'u', variants: kauf }, 500).art, 'seite-fehler', '500 ist ein Seitenfehler');
gleich(urteil({ status: 'ACTIVE', onlineStoreUrl: 'u', variants: kauf }).art, 'befund', 'ohne HTTP-Messung');
gleich(urteil({ status: 'ACTIVE', onlineStoreUrl: 'u', variants: {} }, 200).art, 'befund', 'ohne Variantenfeld');
// Die Reihenfolge der Prüfungen zählt: ein Entwurf bleibt «nicht-aktiv», auch wenn die Seite 404 gibt.
gleich(urteil({ status: 'DRAFT', onlineStoreUrl: null, variants: kauf }, 404).art, 'nicht-aktiv', 'Status geht vor Seitenfehler');

gleich(zaehlen([{ art: 'befund' }, { art: 'nicht-aktiv' }, { art: 'befund' }]), [['befund', 2], ['nicht-aktiv', 1]], 'zaehlen');
gleich(zaehlen(), [], 'zaehlen ohne Argument');

console.log(`${n} Prüfungen, ${schlecht} Fehler`);
process.exit(schlecht ? 1 : 0);
