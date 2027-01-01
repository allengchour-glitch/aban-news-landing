/**
 * «Google kann die Produktseite nicht laden» (landing_page_error) — NUR LESEN.
 *
 * GEMESSEN 1.1.2027 (Merchant-Lauf 53193953110): 131 Angebote in 80 Produkten.
 * Eine solche Sperre ist richtig, solange das Produkt nicht mehr verkauft wird
 * (Entwurf, archiviert, nicht veröffentlicht) — dann räumt Google von selbst auf.
 * Sie kostet Umsatz, wenn das Produkt aktiv, veröffentlicht und kaufbar ist.
 * Dieser Lauf trennt beides, statt es zu raten.
 */
import { writeFileSync } from 'node:fs';
import { readFile } from 'node:fs/promises';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';
import { kennung, urteil, zaehlen } from './lib.mjs';

const AUS = process.env.AUS || 'messung.json';
const SEITE = process.env.SEITE !== '0';   // Storefront-Abruf je Produkt
const ziele = JSON.parse(await readFile(new URL('./ziele.json', import.meta.url), 'utf8'));

const SHOP = process.env.SHOPIFY_SHOP;
const r0 = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET), grant_type: 'client_credentials' }),
});
const tok = (await r0.json()).access_token;
if (!tok) { console.error('Kein Shopify-Token — Zugangsdaten prüfen'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b, { maxWarteMs: 20000 });

const LESEN = `query($id:ID!){node(id:$id){... on Product{
  id title handle status onlineStoreUrl publishedAt
  variants(first:50){nodes{availableForSale}}
}}}`;

const warten = (ms) => new Promise((r) => setTimeout(r, ms));
async function seite(url) {
  try {
    const r = await fetch(url, { redirect: 'manual', headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)' } });
    return r.status;
  } catch { return 0; }
}

console.log(`=== Landing-Page-Sperren: ${ziele.produkte.length} Produkte (${ziele.quelle}) ===\n`);
const zeilen = [];
for (const z of ziele.produkte) {
  const p = (await q(LESEN, { id: kennung(z.produkt) })).node;
  let http = 0;
  if (SEITE && p?.onlineStoreUrl) { http = await seite(p.onlineStoreUrl); await warten(1500); }
  const u = urteil(p, http);
  zeilen.push({ produkt: z.produkt, titel: p?.title || z.titel, handle: p?.handle || '', status: p?.status || '-', http, ...u });
  console.log(`${(p?.title || z.titel).slice(0, 52).padEnd(52)} ${(p?.status || '-').padEnd(8)} ${http || '--'}  ${u.art}`);
}

console.log('\n--- Urteil ---');
for (const [art, wie] of zaehlen(zeilen)) console.log(`${String(wie).padStart(3)} von ${zeilen.length}  ${art}`);

const b = zeilen.filter((z) => z.art === 'befund' || z.art === 'seite-fehler');
if (b.length) {
  console.log(`\n--- ${b.length} Produkte, bei denen die Sperre Umsatz kostet ---`);
  for (const z of b) console.log(`  ${z.produkt}  ${z.titel.slice(0, 56)}  (${z.text})`);
}
writeFileSync(AUS, JSON.stringify({ gemessen: new Date().toISOString(), quelle: ziele.quelle, zeilen }, null, 1));
console.log(`\nGeschrieben: ${AUS}`);
