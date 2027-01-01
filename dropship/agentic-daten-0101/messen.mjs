/**
 * Datenqualität der Produkte, die wirklich verkaufen — NUR LESEN, schreibt nichts am Shop.
 *
 * ChatGPT/Agentic ist der beste Kanal (rund 37 % des Umsatzes bei 0,2 % der Sitzungen).
 * Agentic und Google lesen dieselben Produktfelder. Dieser Lauf misst, was den
 * meistverkauften Produkten davon fehlt — statt es für 68 000 Produkte zu raten.
 */
import { writeFileSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';
import { verkaufsZahl, topListe, luecken, luckenZaehlen } from './lib.mjs';

const GRENZE = Number(process.env.GRENZE || 40);
const TAGE = Number(process.env.TAGE || 180);
const AUS = process.env.AUS || 'messung.json';

const SHOP = process.env.SHOPIFY_SHOP;
const r0 = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET), grant_type: 'client_credentials' }),
});
const tok = (await r0.json()).access_token;
if (!tok) { console.error('Kein Shopify-Token — Zugangsdaten prüfen'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b, { maxWarteMs: 20000 });

const seit = new Date(Date.now() - TAGE * 86400000).toISOString().slice(0, 10);
const BESTELLUNGEN = `query($c:String){orders(first:100,after:$c,query:"financial_status:paid created_at:>=${seit}"){
  pageInfo{hasNextPage endCursor}
  nodes{ id name lineItems(first:50){nodes{quantity product{id}}} }
}}`;

const PRODUKT = `query($id:ID!){node(id:$id){... on Product{
  id title handle status vendor productType descriptionHtml
  category{name} seo{description}
  media(first:10){nodes{id}}
  variants(first:50){nodes{ sku barcode availableForSale
    inventoryItem{measurement{weight{value unit}}} }}
}}}`;

console.log(`=== Datenqualität der meistverkauften Produkte (seit ${seit}) ===\n`);
const bestellungen = [];
let c = null;
for (let s = 0; s < 20; s++) {
  const d = (await q(BESTELLUNGEN, { c })).orders;
  bestellungen.push(...d.nodes);
  if (!d.pageInfo.hasNextPage) break;
  c = d.pageInfo.endCursor;
}
console.log(`${bestellungen.length} bezahlte Bestellungen gelesen`);

const zahl = verkaufsZahl(bestellungen);
const top = topListe(zahl, GRENZE);
console.log(`${zahl.size} verschiedene Produkte verkauft, die ${top.length} meistverkauften werden geprüft\n`);

const zeilen = [];
for (const t of top) {
  const p = (await q(PRODUKT, { id: t.id })).node;
  const f = luecken(p);
  zeilen.push({ id: t.id, stueck: t.stueck, titel: p?.title || '(gelöscht)', handle: p?.handle || '', status: p?.status || '-', luecken: f });
  console.log(`${String(t.stueck).padStart(3)}× ${(p?.title || '(gelöscht)').slice(0, 58).padEnd(58)} ${p?.status || '-'}  ${f.join(' ') || 'vollständig'}`);
}

console.log('\n--- Was am häufigsten fehlt ---');
for (const [was, wie] of luckenZaehlen(zeilen)) console.log(`${String(wie).padStart(3)} von ${zeilen.length}  ${was}`);
console.log(`\nOhne jede Lücke: ${zeilen.filter((z) => z.luecken.length === 0).length} von ${zeilen.length}`);

writeFileSync(AUS, JSON.stringify({ seit, bestellungen: bestellungen.length, produkteVerkauft: zahl.size, zeilen }, null, 1));
console.log(`\nGeschrieben: ${AUS}`);
