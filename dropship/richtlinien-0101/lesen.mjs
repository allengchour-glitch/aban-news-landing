// Liest die Produktdaten der Produkte, die Google wegen einer Richtlinie aus den
// KOSTENLOSEN Einträgen nimmt (Tabak, lebende Tiere, Drogen, Alkohol). Nur lesend.
// Zweck: messen, ob die Google-Produktkategorie der Auslöser ist — nicht raten.
import { readFileSync, writeFileSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';

// Kopie von automation/lib/shopify_secret.mjs: in der Umgebung kommt
// SHOPIFY_CLIENT_SECRET teils als "shpss_<32 hex>=SHOPIFY_CLIENT_SECRET" an; ohne den
// Schnitt antwortet der Client-Credentials-Grant HTTP 400 (sieht aus wie ein fehlender Zugang).
function clientSecret() {
  const s = String(process.env.SHOPIFY_CLIENT_SECRET || '').trim();
  const m = s.match(/^shpss_[0-9a-f]{32}/);
  return m ? m[0] : s;
}

const SHOP = process.env.SHOPIFY_SHOP || 'au3j0y-hq.myshopify.com';
const ZIELE = JSON.parse(readFileSync(new URL('./ziele.json', import.meta.url), 'utf8'));
const AUS = process.env.AUS || 'richtlinien-daten.json';

const r0 = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'content-type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: clientSecret(), grant_type: 'client_credentials' }),
});
const tok = (await r0.json()).access_token;
if (!tok) { console.error('Kein Shopify-Token'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b, { maxWarteMs: 20000 });

const FRAGE = `query($id:ID!){ product(id:$id){
  id title handle status productType tags vendor descriptionHtml
  category { id fullName }
  seo { title description }
  mf: metafields(first:20, namespace:"mm-google-shopping"){ nodes{ key value } }
  options { name values }
}}`;

const raus = [];
for (const z of ZIELE) {
  let p = null;
  try { p = (await q(FRAGE, { id: `gid://shopify/Product/${z.produkt}` }))?.product; }
  catch (e) { console.error(`! ${z.produkt}: ${e.message}`); }
  if (!p) { console.error(`✗ ${z.produkt} nicht gefunden (${z.titel})`); continue; }
  const txt = String(p.descriptionHtml || '').replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim();
  const e = {
    produkt: z.produkt, codes: z.codes, titel: p.title, handle: p.handle, status: p.status,
    produktart: p.productType, kategorie: p.category?.fullName || null, tags: p.tags,
    mf: Object.fromEntries((p.mf?.nodes || []).map((n) => [n.key, n.value])),
    optionen: p.options, seo: p.seo, text: txt,
  };
  raus.push(e);
  console.log(`\n== ${p.title}  [${z.codes.map((c) => c.replace('_policy_violation', '')).join(', ')}]`);
  console.log(`   ${p.status} · Art: ${p.productType || '—'} · Google-Kategorie: ${e.kategorie || '—'}`);
  console.log(`   Metafelder: ${JSON.stringify(e.mf)}`);
  console.log(`   Tags: ${p.tags.join(', ')}`);
  console.log(`   Optionen: ${(p.options || []).map((o) => `${o.name}=${o.values.join('/')}`).join(' | ').slice(0, 200)}`);
  console.log(`   SEO: ${p.seo?.title || '—'} // ${(p.seo?.description || '—').slice(0, 160)}`);
  console.log(`   Text: ${txt.slice(0, 700)}`);
}
writeFileSync(AUS, JSON.stringify({ gelesen: new Date().toISOString(), lauf: process.env.GITHUB_RUN_ID || null, produkte: raus }, null, 1));
console.log(`\nERGEBNIS: ${raus.length} von ${ZIELE.length} gelesen`);
