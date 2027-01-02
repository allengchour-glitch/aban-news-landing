#!/usr/bin/env node
/**
 * Setzt die deutschen Titel aus plan.json. Modi: pruefen | schreiben | zurueck
 *
 * Vor jedem Schreiben läuft `kategorie_pruefen.mjs`: ein neuer Titel darf kein Produkt aus
 * seiner Kategorie werfen (Lehre vom 27.12.2026, «Trägertop» flog aus «Tops»).
 *
 * 🚨 Der SEO-Titel wird mitgezogen, wenn er den ALTEN Produkttitel enthält — sonst stünde in
 * Googles Trefferliste weiter der englische Name. `ProductInput.seo` ist ein ERSETZEN, darum
 * gehen Titel und Beschreibung immer zusammen raus.
 */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';
import { seoTitel, titelDeutschGenug } from '../../automation/lib/seo_titel.mjs';

const MODUS = process.argv[2] || 'pruefen';
const PLAN = 'dropship/titel-deutsch-0201/plan.json';
const SICHER = 'dropship/titel-deutsch-0201/sicherung.json';
const SHOP = process.env.SHOPIFY_SHOP;
const schlaf = (ms) => new Promise((r) => setTimeout(r, ms));

const rr = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET), grant_type: 'client_credentials' }),
});
const tok = (await rr.json()).access_token;
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b);

const LESEN = `query($h:String!){ productByHandle(handle:$h){ id title seo{ title description } } }`;
const SETZEN = `mutation($p:ProductUpdateInput!){ productUpdate(product:$p){
  product{ title seo{ title description } } userErrors{ field message } } }`;

const plan = JSON.parse(readFileSync(PLAN, 'utf8'));
const sicherung = existsSync(SICHER) ? JSON.parse(readFileSync(SICHER, 'utf8')) : {};
let ok = 0; let schon = 0; let abweichung = 0; let fehler = 0;

for (const e of plan) {
  const von = MODUS === 'zurueck' ? e.neu : e.alt;
  const nach = MODUS === 'zurueck' ? e.alt : e.neu;
  const p = (await q(LESEN, { h: e.handle })).productByHandle;
  if (!p) { console.log(`?  ${e.handle}: nicht gefunden`); fehler += 1; continue; }
  if (p.title === nach) { schon += 1; console.log(`=  steht schon: «${nach}»`); continue; }
  // Eine andere Sitzung arbeitet im selben Katalog: nur anfassen, was noch so heisst wie geplant.
  if (p.title !== von) { abweichung += 1; console.log(`⚠  ${e.handle} heisst «${p.title}», erwartet «${von}» — nicht angefasst`); continue; }

  const patch = { id: p.id, title: nach };
  // SEO nur dann, wenn der alte Produkttitel darin steckt; sonst bleibt ein gepflegter Text stehen.
  if (p.seo?.title && p.seo.title.includes(von)) {
    const neu = titelDeutschGenug(nach).ok ? seoTitel(nach) : null;
    const t = neu?.title && neu.title !== nach ? neu.title : p.seo.title.split(von).join(nach);
    patch.seo = { title: t, description: p.seo.description || (neu?.description ?? '') };
  }
  if (MODUS === 'pruefen') { console.log(`→  «${von}»\n   «${nach}»${patch.seo ? `\n   SEO: ${patch.seo.title}` : ''}`); ok += 1; continue; }

  sicherung[e.handle] = { titel: p.title, seo: p.seo };
  const a = (await q(SETZEN, { p: patch })).productUpdate;
  if (a.userErrors?.length) { console.log(`✗  ${e.handle}: ${JSON.stringify(a.userErrors)}`); fehler += 1; continue; }
  await schlaf(1500);
  const frisch = (await q(LESEN, { h: e.handle })).productByHandle;
  if (frisch?.title !== nach) { console.log(`✗  ${e.handle}: zurückgelesen steht «${frisch?.title}»`); fehler += 1; continue; }
  ok += 1;
  console.log(`✓  «${nach}»`);
  await schlaf(300);
}
if (MODUS !== 'pruefen') writeFileSync(SICHER, JSON.stringify(sicherung, null, 1));
console.log(`\n${MODUS}: ${ok} ok · ${schon} stand schon richtig · ${abweichung} inzwischen anders benannt · ${fehler} Fehler`);
if (fehler) process.exit(1);
