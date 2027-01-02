#!/usr/bin/env node
/**
 * Wie viele Barcodes stehen im Shop, und wie viele davon sind echte GTINs?
 *
 * NUR LESEN. Bulk-Abfrage über alle aktiven Produkte (Muster: automation/katalog_bulk.mjs) —
 * eine Stichprobe taugt hier nicht, weil Shopifys Standard-Sortierung die zuletzt geänderten
 * Produkte nach vorn schiebt und neu Importiertes damit überrepräsentiert wäre.
 *
 * Geprüft wird mit gtinGueltig() aus automation/lib/gmc_feed_item.mjs — derselben Funktion,
 * die der Google-Feed benutzt. So misst dieses Werkzeug genau das, was draussen wirkt.
 *
 * Aufruf: node dropship/gtin-pruefung-0201/messen.mjs [ziel.json]
 */
import { writeFileSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';
import { gtinGueltig } from '../../automation/lib/gmc_feed_item.mjs';

const AUS = process.argv[2] || '/tmp/gtin_messung.json';
const schlaf = (ms) => new Promise((r) => setTimeout(r, ms));
const SHOP = process.env.SHOPIFY_SHOP;
const CS = shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET);

const r = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: CS, grant_type: 'client_credentials' }),
});
const tok = (await r.json()).access_token;
if (!tok) { console.error('FEHLER: kein Shopify-Token'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b);

const lauf = (await q('{currentBulkOperation(type:QUERY){status}}')).currentBulkOperation;
if (lauf && ['CREATED', 'RUNNING'].includes(lauf.status)) {
  console.error('Es läuft schon eine Bulk-Abfrage — abwarten'); process.exit(1);
}

const inner = '{ products(query:"status:active") { edges { node { id handle title vendor variants { edges { node { sku barcode } } } } } } }';
const m = (await q('mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}', { q: inner })).bulkOperationRunQuery;
if (m.userErrors?.length) { console.error(JSON.stringify(m.userErrors)); process.exit(1); }

let text = null; let objekte = 0;
for (let i = 0; i < 240; i += 1) {
  await schlaf(10000);
  const s = (await q('{currentBulkOperation(type:QUERY){status errorCode objectCount url}}')).currentBulkOperation;
  if (s.status === 'COMPLETED') { text = await (await fetch(s.url)).text(); objekte = Number(s.objectCount); break; }
  if (['FAILED', 'CANCELED', 'EXPIRED'].includes(s.status)) { console.error('Bulk', s.status, s.errorCode); process.exit(1); }
}
if (text === null) { console.error('Bulk-Abfrage dauert zu lange'); process.exit(1); }

// Bulk liefert Produkte und Varianten als eigene Zeilen; Varianten tragen __parentId.
const produkte = new Map();
const varianten = [];
for (const z of text.split('\n')) {
  if (!z) continue;
  let o; try { o = JSON.parse(z); } catch { continue; }
  if (o.handle) produkte.set(o.id, { handle: o.handle, titel: o.title, vendor: o.vendor || '' });
  else if (Object.prototype.hasOwnProperty.call(o, 'barcode')) varianten.push(o);
}

let mitCode = 0; let gueltig = 0;
const schlechte = [];
const praefixe = new Map();
for (const v of varianten) {
  const c = String(v.barcode ?? '').replace(/\s/g, '');
  if (!c) continue;
  mitCode += 1;
  const p = produkte.get(v.__parentId) || {};
  if (gtinGueltig(c)) {
    gueltig += 1;
  } else {
    const k = c.slice(0, 3);
    praefixe.set(k, (praefixe.get(k) || 0) + 1);
    if (schlechte.length < 200) schlechte.push({ code: c, sku: v.sku || '', handle: p.handle || '', titel: p.titel || '', vendor: p.vendor || '' });
  }
}

const bericht = {
  gelesen: { produkte: produkte.size, varianten: varianten.length, objekte },
  vollstaendig: produkte.size + varianten.length === objekte,
  barcodes: { mitCode, ohneCode: varianten.length - mitCode, gueltig, ungueltig: mitCode - gueltig },
  ungueltigePraefixe: [...praefixe.entries()].sort((a, b) => b[1] - a[1]).slice(0, 12),
  beispieleUngueltig: schlechte.slice(0, 40),
};
writeFileSync(AUS, JSON.stringify(bericht, null, 1));

console.log('=== Barcodes im Shop, gemessen mit derselben Regel wie der Google-Feed ===');
console.log(`Produkte gelesen: ${produkte.size} · Varianten: ${varianten.length} · vollständig: ${bericht.vollstaendig ? 'ja' : 'NEIN'}`);
console.log(`Varianten mit Barcode: ${mitCode} (${varianten.length ? (100 * mitCode / varianten.length).toFixed(1) : '0'} %)`);
console.log(`  davon echte GTIN: ${gueltig}`);
console.log(`  davon KEINE GTIN: ${mitCode - gueltig}`);
if (praefixe.size) console.log('Präfixe der ungültigen:', JSON.stringify(bericht.ungueltigePraefixe));
for (const s of schlechte.slice(0, 15)) console.log(`  ✗ ${s.code}  ${s.handle}  (${s.vendor || 'ohne Marke'})`);
console.log(`\nBericht: ${AUS}`);
