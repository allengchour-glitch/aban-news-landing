/**
 * NUR LESEN. Holt zu jedem von Google wegen «Anzeigen-Overlay auf Bild» gesperrten Angebot
 * das zugehörige Shopify-Produkt samt allen Bildadressen. Schreibt nichts.
 *
 * Hintergrund: Der Merchant-Leser (automation/merchant_bildprobleme.py, Modus aktionen,
 * Lauf 53188947871) meldet 42 Angebote mit image_unwanted_overlays. Google schreibt dazu
 * «Beschränkt die Sichtbarkeit in Liechtenstein und Schweiz» — diese Produkte erscheinen
 * also nicht in Shopping. Die Angebots-Kennung ist bei LuxeStyle die Shopify-VARIANTEN-ID;
 * sie kann aber auch eine Produkt-ID sein, darum werden beide Formen probiert.
 *
 * Die Bilder sieht danach ein Mensch an (cdn.shopify.com drosselt nicht, die Storefront schon).
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';
import { kennungen } from './lib.mjs';

const ZIELE = JSON.parse(readFileSync(process.env.ZIELE || new URL('./ziele.json', import.meta.url), 'utf8'));
const AUS = process.env.AUSGABE || new URL('./messung.json', import.meta.url).pathname;


const SHOP = process.env.SHOPIFY_SHOP;
const r0 = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET), grant_type: 'client_credentials' }),
});
const tok = (await r0.json()).access_token;
if (!tok) { console.error('Kein Shopify-Token'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b, { maxWarteMs: 20000 });

const FRAGE = `query($id:ID!){ node(id:$id){
  __typename
  ... on ProductVariant { id title image{url} product{ id title status handle
      media(first:25){nodes{ ... on MediaImage { id image{url} } }} } }
  ... on Product { id title status handle
      media(first:25){nodes{ ... on MediaImage { id image{url} } }} }
}}`;

const raus = [];
let fehler = 0;
for (const z of ZIELE) {
  let n = null, art = '';
  for (const id of kennungen(z.angebot)) {
    try { const d = await q(FRAGE, { id }); if (d?.node) { n = d.node; art = d.node.__typename; break; } }
    catch (e) { console.error(`   ! ${id}: ${e.message}`); }
  }
  if (!n) { console.error(`✗ ${z.angebot} — in Shopify nicht gefunden (${z.titel})`); fehler++; continue; }
  const p = art === 'ProductVariant' ? n.product : n;
  const e = {
    angebot: z.angebot, art, gmcTitel: z.titel,
    produkt: p.id, titel: p.title, status: p.status, handle: p.handle,
    variantenbild: art === 'ProductVariant' ? (n.image?.url || null) : null,
    bilder: (p.media?.nodes || []).filter((m) => m?.image?.url).map((m) => ({ id: m.id, url: m.image.url })),
  };
  raus.push(e);
  console.log(`-- ${p.title} (${p.status}, ${e.bilder.length} Bilder, ${art})`);
  if (e.variantenbild) console.log(`   Variantenbild: ${e.variantenbild}`);
  for (const [i, b] of e.bilder.entries()) console.log(`   ${i + 1}. ${b.url}`);
}
writeFileSync(AUS, JSON.stringify({ gelesen: new Date().toISOString(), lauf: process.env.GITHUB_RUN_ID || null, produkte: raus }, null, 1));
console.log(`\nGelesen: ${raus.length} von ${ZIELE.length}${fehler ? `, nicht gefunden: ${fehler}` : ''}`);
if (fehler) process.exitCode = 3;
