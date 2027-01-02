// Ordnet falsch kategorisierte Produkte richtig ein (Google-Kategorie, Shopify-Kategorie,
// Produktart, Tags). Modi: referenz (liest Vergleichsprodukte), pruefen (Trockenlauf),
// schreiben, zurueck. Sicherung je Produkt im Repo, sonst ist zurueck nicht moeglich.
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';

// Kopie von automation/lib/shopify_secret.mjs (Sparse-Checkout holt automation/lib zwar,
// aber der Schnitt ist der Grund, warum der Grant sonst HTTP 400 gibt).
function clientSecret() {
  const s = String(process.env.SHOPIFY_CLIENT_SECRET || '').trim();
  const m = s.match(/^shpss_[0-9a-f]{32}/);
  return m ? m[0] : s;
}

const SHOP = process.env.SHOPIFY_SHOP || 'au3j0y-hq.myshopify.com';
const MODUS = process.env.MODUS || 'pruefen';
const LIVE = MODUS === 'schreiben' || MODUS === 'zurueck';
const SICHERUNG = new URL('./sicherung-kategorie.json', import.meta.url);

const r0 = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'content-type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: clientSecret(), grant_type: 'client_credentials' }),
});
const tok = (await r0.json()).access_token;
if (!tok) { console.error('Kein Shopify-Token'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b, { maxWarteMs: 20000 });

const LESEN = `query($id:ID!){ product(id:$id){
  id title status productType tags category{ id fullName }
  mf: metafields(first:20, namespace:"mm-google-shopping"){ nodes{ key value type } }
}}`;

async function lies(pid) {
  const p = (await q(LESEN, { id: `gid://shopify/Product/${pid}` }))?.product;
  if (!p) return null;
  return {
    produkt: pid, titel: p.title, status: p.status, produktart: p.productType, tags: p.tags,
    kategorie: p.category?.id || null, kategorieName: p.category?.fullName || null,
    gpc: (p.mf?.nodes || []).find((n) => n.key === 'google_product_category')?.value || null,
  };
}

// --- Modus referenz: wie sehen richtig eingeordnete Produkte aus? -------------------
if (MODUS === 'referenz') {
  const TAG = process.env.TAG || 'sort-rucksaecke';
  const d = await q(`query($s:String!){ products(first:6, query:$s){ nodes{
    id title productType category{ id fullName }
    mf: metafields(first:20, namespace:"mm-google-shopping"){ nodes{ key value } } } } }`,
    { s: `tag:${TAG} AND status:active` });
  for (const p of d?.products?.nodes || []) {
    const gpc = (p.mf?.nodes || []).find((n) => n.key === 'google_product_category')?.value;
    console.log(`-- ${p.title}\n   Art: ${p.productType} · Shopify-Kategorie: ${p.category?.fullName} (${p.category?.id})\n   Google: ${gpc}`);
  }
  console.log(`ERGEBNIS referenz: Tag ${TAG}`);
  process.exit(0);
}

// --- Plan ---------------------------------------------------------------------------
const PLAN = JSON.parse(readFileSync(new URL(`./${process.env.PLAN || 'plan-kategorie.json'}`, import.meta.url), 'utf8'));
let sicher = existsSync(SICHERUNG) ? JSON.parse(readFileSync(SICHERUNG, 'utf8')) : [];
if (process.env.SICHERUNG_START && existsSync(process.env.SICHERUNG_START)) {
  sicher = JSON.parse(readFileSync(process.env.SICHERUNG_START, 'utf8'));
}

const SCHREIBEN = `mutation($in:ProductUpdateInput!){ productUpdate(product:$in){
  product{ id productType tags category{ id fullName } }
  userErrors{ field message } } }`;
const MF = `mutation($mf:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$mf){
  userErrors{ field message } } }`;

let getan = 0; let schon = 0; let fehler = 0;
for (const z of PLAN.produkte) {
  const jetzt = await lies(z.produkt);
  if (!jetzt) { console.error(`✗ ${z.produkt} nicht gefunden`); fehler++; continue; }
  const alt = sicher.find((s) => s.produkt === z.produkt);

  let soll;
  if (MODUS === 'zurueck') {
    if (!alt) { console.error(`✗ ${z.produkt}: keine Sicherung, Ruecknahme nicht moeglich`); fehler++; continue; }
    soll = { produktart: alt.produktart, tags: alt.tags, kategorie: alt.kategorie, gpc: alt.gpc };
  } else {
    const raus = new Set(z.tags_raus || []);
    const tags = [...new Set([...jetzt.tags.filter((t) => !raus.has(t)), ...(z.tags_rein || [])])].sort();
    soll = { produktart: z.produktart, tags, kategorie: z.kategorie, gpc: z.gpc };
  }

  const gleich = jetzt.produktart === soll.produktart
    && JSON.stringify([...jetzt.tags].sort()) === JSON.stringify([...soll.tags].sort())
    && jetzt.kategorie === soll.kategorie && jetzt.gpc === soll.gpc;
  if (gleich) { console.log(`= ${jetzt.titel}: schon im Soll`); schon++; continue; }

  console.log(`\n-- ${jetzt.titel} (${z.produkt})`);
  console.log(`   Art:      ${jetzt.produktart}  ->  ${soll.produktart}`);
  console.log(`   Google:   ${jetzt.gpc}  ->  ${soll.gpc}`);
  console.log(`   Shopify:  ${jetzt.kategorieName}  ->  ${soll.kategorie}`);
  const weg = jetzt.tags.filter((t) => !soll.tags.includes(t));
  const neu = soll.tags.filter((t) => !jetzt.tags.includes(t));
  console.log(`   Tags weg: ${weg.join(', ') || '—'}`);
  console.log(`   Tags neu: ${neu.join(', ') || '—'}`);
  if (!LIVE) { getan++; continue; }

  if (MODUS !== 'zurueck' && !alt) { sicher.push(jetzt); writeFileSync(SICHERUNG, JSON.stringify(sicher, null, 1)); }

  const d = await q(SCHREIBEN, { in: { id: `gid://shopify/Product/${z.produkt}`, productType: soll.produktart, tags: soll.tags, category: soll.kategorie } });
  const ue = d?.productUpdate?.userErrors || [];
  if (ue.length) { console.error(`   ! ${JSON.stringify(ue)}`); fehler++; continue; }
  const d2 = await q(MF, { mf: [{ ownerId: `gid://shopify/Product/${z.produkt}`, namespace: 'mm-google-shopping', key: 'google_product_category', type: 'single_line_text_field', value: soll.gpc }] });
  const ue2 = d2?.metafieldsSet?.userErrors || [];
  if (ue2.length) { console.error(`   ! Metafeld ${JSON.stringify(ue2)}`); fehler++; continue; }

  const nach = await lies(z.produkt);
  const ok = nach && nach.produktart === soll.produktart && nach.gpc === soll.gpc
    && nach.kategorie === soll.kategorie
    && JSON.stringify([...nach.tags].sort()) === JSON.stringify([...soll.tags].sort());
  console.log(ok ? '   ✓ geschrieben und zurueckgelesen (GLEICH)' : `   ! ABWEICHUNG nach dem Schreiben: ${JSON.stringify(nach)}`);
  if (!ok) { fehler++; continue; }
  getan++;
}
console.log(`\nERGEBNIS ${MODUS}: ${getan} geaendert, ${schon} schon im Soll, ${fehler} Fehler`);
process.exit(fehler ? 4 : 0);
