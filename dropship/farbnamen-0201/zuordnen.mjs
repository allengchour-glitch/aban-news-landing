#!/usr/bin/env node
/**
 * Das richtige Foto an die richtige Farbe hängen.
 *
 * Gegenstück zu doppelbild.mjs: das misst, wo zwei Farben ein Bild teilen, dieses setzt die
 * Korrektur — aber nur für Fälle, die jemand am Bild geprüft hat. Jeder Eintrag im Plan
 * nennt darum `grund`, und der Lauf bricht ohne ihn ab.
 *
 * 🚨 Vor dem Schreiben wird der Ist-Stand gegen `altesBild` gehalten. Stimmt er nicht mehr,
 * hat jemand anders das Bild schon geändert: dieses Produkt wird übersprungen, nie
 * überschrieben. Im Shop arbeiten mehrere Sitzungen.
 *
 * Aufruf:
 *   node dropship/farbnamen-0201/zuordnen.mjs pruefen|schreiben|zurueck [plan.json]
 */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';

const MODUS = process.argv[2] || 'pruefen';
const PLAN = process.argv[3] || 'dropship/farbnamen-0201/plan-bilder.json';
const SICHER = 'dropship/farbnamen-0201/sicherung-bilder.json';
if (!['pruefen', 'schreiben', 'zurueck'].includes(MODUS)) { console.error('Modus: pruefen|schreiben|zurueck'); process.exit(1); }
const SHOP = process.env.SHOPIFY_SHOP;

const rr = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET), grant_type: 'client_credentials' }),
});
const tok = (await rr.json()).access_token;
if (!tok) { console.error('FEHLER: kein Shopify-Token'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b);

const plan = JSON.parse(readFileSync(PLAN, 'utf8')).zuordnen;
if (!Array.isArray(plan) || !plan.length) { console.error('Plan ist leer'); process.exit(1); }
for (const e of plan) {
  for (const f of ['handle', 'produkt', 'variante', 'farbe', 'neuesMedium', 'grund']) {
    if (!e[f]) { console.error(`Eintrag ohne ${f}: ${e.handle || '?'}`); process.exit(1); }
  }
}

const LESEN = `query($h:String!){ productByHandle(handle:$h){ id
  media(first:60){ nodes{ id ... on MediaImage { image{ url } } } }
  variants(first:60){ nodes{ id title image{ url } } } } }`;
const SETZEN = `mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){
  productVariantsBulkUpdate(productId:$p, variants:$v){ userErrors{ field message } } }`;
const ohneV = (u) => String(u || '').split('?')[0];

const sicherung = existsSync(SICHER) ? JSON.parse(readFileSync(SICHER, 'utf8')) : {};
let ok = 0; let schon = 0; let ueber = 0; let fehler = 0;

for (const e of plan) {
  const p = (await q(LESEN, { h: e.handle })).productByHandle;
  if (!p) { console.log(`  ? ${e.handle}: nicht gefunden`); fehler += 1; continue; }
  const v = p.variants.nodes.find((x) => x.id === e.variante);
  if (!v) { console.log(`  ? ${e.handle}: Ausführung ${e.farbe} gibt es nicht mehr`); ueber += 1; continue; }

  const zielMedium = MODUS === 'zurueck' ? null : e.neuesMedium;
  const zielUrl = MODUS === 'zurueck' ? (sicherung[e.variante]?.url ?? null) : e.neueUrl;
  if (MODUS === 'zurueck' && !sicherung[e.variante]) { console.log(`  ? ${e.handle}: keine Sicherung`); ueber += 1; continue; }

  const ist = ohneV(v.image?.url);
  if (ist === ohneV(zielUrl)) { console.log(`  = ${e.handle} · ${e.farbe}: steht schon richtig`); schon += 1; continue; }
  // Im Shop arbeiten mehrere Sitzungen: nur schreiben, wenn der Ist-Stand der erwartete ist.
  const erwartet = MODUS === 'zurueck' ? ohneV(e.neueUrl) : ohneV(e.altesBild);
  if (erwartet && ist !== erwartet) {
    console.log(`  ! ${e.handle} · ${e.farbe}: Bild hat sich inzwischen geändert — übersprungen`);
    ueber += 1; continue;
  }
  if (MODUS === 'pruefen') { console.log(`  → ${e.handle} · ${e.farbe}: würde auf ${String(zielMedium || sicherung[e.variante].medium).split('/').pop()} zeigen`); ok += 1; continue; }

  const mid = MODUS === 'zurueck' ? sicherung[e.variante].medium : zielMedium;
  const r = (await q(SETZEN, { p: e.produkt, v: [{ id: e.variante, mediaId: mid }] })).productVariantsBulkUpdate;
  if (r.userErrors?.length) { console.log(`  ✗ ${e.handle} · ${e.farbe}: ${JSON.stringify(r.userErrors)}`); fehler += 1; continue; }

  // Zurücklesen, nicht glauben.
  await new Promise((s) => setTimeout(s, 1500));
  const n = (await q(LESEN, { h: e.handle })).productByHandle.variants.nodes.find((x) => x.id === e.variante);
  if (ohneV(n.image?.url) !== ohneV(zielUrl)) { console.log(`  ✗ ${e.handle} · ${e.farbe}: zurückgelesen steht etwas anderes`); fehler += 1; continue; }
  if (MODUS === 'schreiben') {
    const altesMedium = p.media.nodes.find((m) => ohneV(m.image?.url) === ist)?.id || null;
    sicherung[e.variante] = { handle: e.handle, farbe: e.farbe, medium: altesMedium, url: ist };
  }
  console.log(`  ✓ ${e.handle} · ${e.farbe}`);
  ok += 1;
}

if (MODUS === 'schreiben') writeFileSync(SICHER, JSON.stringify(sicherung, null, 1));
console.log(`\n${MODUS}: ${ok} ok · ${schon} schon richtig · ${ueber} übersprungen · ${fehler} Fehler`);
if (fehler) process.exit(1);
