/**
 * Produkt wegen eines Rechtsrisikos auf ENTWURF stellen — 1.1.2027.
 *
 * Gelöscht wird nie. Status und Tags von vorher liegen in der Sicherung,
 * der Schritt ist mit ZURUECK=1 LIVE=1 vollständig umkehrbar.
 * TROCKENLAUF IST VORGABE. Der Lauf geht nur über GitHub Actions.
 */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';
import { zug, nachPruefen, zugZurueck } from './lib.mjs';

const LIVE = process.env.LIVE === '1';
const ZURUECK = process.env.ZURUECK === '1';
const PLAN = JSON.parse(readFileSync(process.env.PLAN || new URL('./plan.json', import.meta.url), 'utf8'));
const SICHERUNG = process.env.SICHERUNG || new URL('./sicherung.json', import.meta.url).pathname;

const SHOP = process.env.SHOPIFY_SHOP;
const r0 = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET), grant_type: 'client_credentials' }),
});
const tok = (await r0.json()).access_token;
if (!tok) { console.error('Kein Shopify-Token — Zugangsdaten prüfen'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b, { maxWarteMs: 20000 });

let sich = existsSync(SICHERUNG) ? JSON.parse(readFileSync(SICHERUNG, 'utf8')) : {};
const merken = (k, v) => { if (!(k in sich)) { sich[k] = v; writeFileSync(SICHERUNG, JSON.stringify(sich, null, 1)); } };

const LESEN = `query($id:ID!){node(id:$id){... on Product{id title status tags}}}`;
const SETZEN = `mutation($p:ProductInput!){productUpdate(input:$p){product{id status tags} userErrors{field message}}}`;
const lesen = async (id) => (await q(LESEN, { id })).node;

console.log(`=== Rechtsrisiko auf Entwurf — ${ZURUECK ? 'RÜCKNAHME' : 'vorwärts'}, ${LIVE ? 'LIVE' : 'Trockenlauf'} ===\n`);
const TAG = PLAN.tag;
let getan = 0, fertig = 0;

for (const e of PLAN.produkte) {
  const p = await lesen(e.id);
  console.log(`• ${p?.title || e.titel} (${p?.status || '?'})`);
  let eingabe;
  try { eingabe = ZURUECK ? zugZurueck(p, sich[e.id], TAG) : zug(p, TAG); }
  catch (err) { console.error(`   ✗ ${err.message}`); process.exitCode = 3; continue; }
  if (eingabe === null) { console.log('   ✓ schon erledigt'); fertig++; continue; }
  if (!ZURUECK) console.log(`   Grund: ${e.grund}`);
  if (!LIVE) { console.log(`   [Trockenlauf] würde auf ${eingabe.status} gesetzt`); getan++; continue; }

  if (!ZURUECK) merken(e.id, { titel: p.title, status: p.status, tags: p.tags || [] });
  const a = await q(SETZEN, { p: { id: e.id, ...eingabe } });
  const fehler = a.productUpdate?.userErrors;
  if (fehler?.length) { console.error(`   ✗ ${JSON.stringify(fehler)}`); process.exitCode = 3; continue; }
  const neu = await lesen(e.id);
  const schlecht = ZURUECK
    ? (neu?.status === eingabe.status ? null : `Status ist ${neu?.status}, nicht ${eingabe.status}`)
    : nachPruefen(neu, TAG);
  if (schlecht) { console.error(`   ✗ ${schlecht}`); process.exitCode = 3; continue; }
  console.log(`   ✓ auf ${neu.status} gesetzt und zurückgelesen`); getan++;
}
console.log(`\n${LIVE ? 'Geschrieben' : 'Zu tun'}: ${getan}, schon in Ordnung: ${fertig}, von ${PLAN.produkte.length}`);
