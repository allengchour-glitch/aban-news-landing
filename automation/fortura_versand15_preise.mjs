#!/usr/bin/env node
// Fortura-Versandpauschale: CHF 9.50 -> 15.00 (exkl. MwSt.) ab 01.04.2027. Auftrag des Inhabers vom 24.12.2026: Preise «ab 1. April» anpassen.
// Trockenlauf ist Vorgabe. LIVE=1 schreibt (nicht vor dem 01.04.2027). ZURUECK=1 LIVE=1 stellt Preis und Einkauf aus dem Metafeld wieder her.
// Je aktive Variante mit SKU fortura-*: Preis + Mehrkosten (aufgerundet auf x.90); wer dabei über die Gratisversand-Grenze CHF 50 käme,
// bleibt bei 49.90; Einkauf (unitCost, enthält Versand und MwSt.) + 5.95. Das Metafeld luxestyle.versand15 verhindert doppeltes Erhöhen.
import { shopifyClientSecret } from './lib/shopify_secret.mjs';

const MEHR = Math.round((15.00 - 9.50) * 1.081 * 100) / 100;
const AB = Date.parse('2027-03-31T22:00:00Z'); // 01.04. 00:00 Schweizer Zeit
const LIVE = process.env.LIVE === '1', ZURUECK = process.env.ZURUECK === '1';

const roh = p => Math.round((Math.ceil(p + MEHR / 0.971 - 0.9 - 1e-9) + 0.9) * 100) / 100;
const ueberGrenze = p => p < 50 && roh(p) >= 50;
export function neuerPreis(p) { return ueberGrenze(p) ? Math.max(p, 49.9) : roh(p); }

if (LIVE && !ZURUECK && Date.now() < AB) { console.error('Abbruch: erst ab 01.04.2027 (Schweizer Zeit).'); process.exit(2); }

const S = 'au3j0y-hq.myshopify.com';
const tok = (await (await fetch(`https://${S}/admin/oauth/access_token`, { method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID.trim(), client_secret: shopifyClientSecret(), grant_type: 'client_credentials' }) })).json()).access_token;
async function gql(query, variables) {
  for (let i = 0; ; i++) {
    const r = await (await fetch(`https://${S}/admin/api/2025-01/graphql.json`, { method: 'POST',
      headers: { 'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json' }, body: JSON.stringify({ query, variables }) })).json();
    if (i < 20 && r.errors?.some(e => e.extensions?.code === 'THROTTLED')) { await new Promise(z => setTimeout(z, 3000)); continue; }
    if (r.errors) throw new Error(JSON.stringify(r.errors));
    return r.data;
  }
}

const rows = [];
for (let c = null; ;) {
  const d = await gql(`query($c:String){productVariants(first:250,after:$c,query:"sku:fortura-*"){pageInfo{hasNextPage endCursor}
    nodes{id sku price compareAtPrice product{id status} inventoryItem{unitCost{amount}} metafield(namespace:"luxestyle",key:"versand15"){value}}}}`, { c });
  rows.push(...d.productVariants.nodes);
  if (!d.productVariants.pageInfo.hasNextPage) break;
  c = d.productVariants.pageInfo.endCursor;
}

const jeProdukt = new Map();
let ohneEk = 0, schon = 0, gedeckelt = 0, anzahl = 0;
for (const v of rows) {
  if (!/^fortura-/.test(v.sku || '')) continue;
  const marke = v.metafield?.value ? JSON.parse(v.metafield.value) : null;
  let eingabe;
  if (ZURUECK) {
    if (!marke || marke.zurueck) continue;
    eingabe = { id: v.id, price: marke.preis, compareAtPrice: marke.vergleich, inventoryItem: { cost: marke.ek },
      metafields: [{ namespace: 'luxestyle', key: 'versand15', type: 'json', value: JSON.stringify({ ...marke, zurueck: true }) }] };
  } else {
    if (v.product.status !== 'ACTIVE') continue;
    if (marke && !marke.zurueck) { schon++; continue; }
    const ek = Number(v.inventoryItem?.unitCost?.amount);
    if (!(ek > 0)) { ohneEk++; continue; }
    const p = Number(v.price), n = neuerPreis(p);
    if (ueberGrenze(p)) gedeckelt++;
    eingabe = { id: v.id, price: n.toFixed(2), inventoryItem: { cost: (ek + MEHR).toFixed(2) },
      metafields: [{ namespace: 'luxestyle', key: 'versand15', type: 'json',
        value: JSON.stringify({ preis: v.price, vergleich: v.compareAtPrice, ek: ek.toFixed(2) }) }] };
    if (v.compareAtPrice && Number(v.compareAtPrice) <= n) eingabe.compareAtPrice = null;
  }
  anzahl++;
  if (!jeProdukt.has(v.product.id)) jeProdukt.set(v.product.id, []);
  jeProdukt.get(v.product.id).push(eingabe);
}
console.log({ gelesen: rows.length, zuAendern: anzahl, produkte: jeProdukt.size, gedeckelt, schonAngepasst: schon, ohneEinkauf: ohneEk, mehrkosten: MEHR, live: LIVE, zurueck: ZURUECK });

if (LIVE) {
  let ok = 0, fehler = 0;
  for (const [productId, variants] of jeProdukt) {
    try {
      const d = await gql(`mutation($productId:ID!,$variants:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$productId,variants:$variants){userErrors{field message}}}`, { productId, variants });
      const e = d.productVariantsBulkUpdate.userErrors;
      if (e.length) { fehler++; console.error(productId, JSON.stringify(e)); } else ok++;
    } catch (err) { fehler++; console.error(productId, err.message); }
  }
  console.log({ produkteGeschrieben: ok, fehler });
  if (fehler) process.exit(1);
}
