#!/usr/bin/env node
/**
 * Ein Foto des Lieferanten in den Shop holen und an die richtige Farbe hängen.
 *
 * Gegenstück zu `cjfarbbild.mjs` (das schlägt vor) und `zuordnen.mjs` (das ordnet ein Bild
 * zu, das schon im Produkt liegt). Hier fehlt das Bild im Shop ganz: CJ führt zu jeder
 * Variante ein `variantImage`, das beim Import oft nicht mitkam.
 *
 * 🚨 Die Artikelnummer stimmt noch nicht heisst, dass das Bild die Farbe zeigt. Gemessen am
 * 2.1.2027: von 31 Vorschlägen mit passender Nummer waren 9 unbrauchbar — Werbegrafik mit
 * englischem Text, Gruppenbild aller Farben, Verpackungsfoto, oder schlicht die falsche
 * Farbe («Grau» zeigte eine schwarze Tasche mit aufgeschriebenem «Grey»).
 * Darum trägt jeder Planeintrag `grund`, und der Lauf bricht ohne ihn ab.
 *
 * Aufruf: node dropship/farbnamen-0201/cjbildladen.mjs pruefen|schreiben|zurueck [plan.json]
 */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';

const MODUS = process.argv[2] || 'pruefen';
const PLAN = process.argv[3] || 'dropship/farbnamen-0201/plan-cjbilder.json';
const SICHER = 'dropship/farbnamen-0201/sicherung-cjbilder.json';
if (!['pruefen', 'schreiben', 'zurueck'].includes(MODUS)) { console.error('Modus: pruefen|schreiben|zurueck'); process.exit(1); }
const schlaf = (ms) => new Promise((r) => setTimeout(r, ms));
const SHOP = process.env.SHOPIFY_SHOP;

const rr = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID,
    client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET), grant_type: 'client_credentials' }),
});
const tok = (await rr.json()).access_token;
if (!tok) { console.error('FEHLER: kein Shopify-Token'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b);

const LESEN = `query($h:String!){ productByHandle(handle:$h){ id status
  variants(first:60){ nodes{ id sku image{ url } selectedOptions{ name value } } } } }`;
const ANLEGEN = `mutation($p:ID!,$m:[CreateMediaInput!]!){ productCreateMedia(productId:$p, media:$m){
  media{ ... on MediaImage { id status image{ url } } } mediaUserErrors{ field message } } }`;
const STAND = `query($id:ID!){ node(id:$id){ ... on MediaImage { id status image{ url } } } }`;
const SETZEN = `mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){
  productVariantsBulkUpdate(productId:$p, variants:$v){ userErrors{ field message } } }`;

const plan = JSON.parse(readFileSync(PLAN, 'utf8')).zuordnen;
for (const e of plan) for (const f of ['handle', 'farbe', 'sku', 'url', 'grund']) {
  if (!e[f]) { console.error(`Eintrag ohne ${f}: ${e.handle || '?'}`); process.exit(1); }
}
const sicherung = existsSync(SICHER) ? JSON.parse(readFileSync(SICHER, 'utf8')) : {};
let ok = 0; let schon = 0; let ueber = 0; let fehler = 0;

const norm = (s) => String(s || '').replace(/^CJ-/i, '').toUpperCase();
for (const e of plan) {
  const p = (await q(LESEN, { h: e.handle })).productByHandle;
  if (!p) { console.log(`✗ ${e.handle}: nicht gefunden`); fehler += 1; continue; }
  const v = p.variants.nodes.find((x) => norm(x.sku) === norm(e.sku));
  if (!v) { console.log(`✗ ${e.handle} / ${e.farbe}: Artikelnummer ${e.sku} nicht mehr da`); fehler += 1; continue; }
  const schluessel = `${e.handle}|${e.farbe}`;

  if (MODUS === 'zurueck') {
    const alt = sicherung[schluessel];
    if (!alt) { console.log(`· ${schluessel}: keine Sicherung`); schon += 1; continue; }
    const r = await q(SETZEN, { p: p.id, v: [{ id: v.id, mediaId: alt.altesMedium || null }] });
    const u = r.productVariantsBulkUpdate.userErrors;
    if (u.length) { console.log(`✗ ${schluessel}: ${u[0].message}`); fehler += 1; continue; }
    console.log(`↩ ${schluessel}`); ok += 1; continue;
  }

  // Trägt die Farbe schon ein Bild, das keine andere Farbe trägt, ist hier nichts zu tun.
  const proFarbe = new Map();
  for (const x of p.variants.nodes) {
    const c = (x.selectedOptions.find((o) => /farbe|color/i.test(o.name)) || {}).value;
    if (c && !proFarbe.has(c)) proFarbe.set(c, x.image?.url || null);
  }
  const zaehler = new Map();
  for (const u of proFarbe.values()) if (u) zaehler.set(u, (zaehler.get(u) || 0) + 1);
  const jetzt = v.image?.url || null;
  // 🚨 «Trägt jetzt ein Bild allein» genügt NICHT. Teilten zwei Farben ein Bild und bekommt
  // die eine ein neues, bleibt der anderen das alte — und das zeigte vielleicht die erste
  // Farbe. Gemessen am 2.1.2027 genau so bei der Paar-Quarzuhr. Ein Planeintrag ist am Bild
  // geprüft, also wird sein Foto gesetzt; übersprungen wird nur, was schon daher stammt.
  if (sicherung[schluessel]?.quelle === e.url) { console.log(`✓ ${schluessel}: trägt schon dieses Foto`); schon += 1; continue; }
  if (zaehler.size === 0 && !jetzt) { /* gar keine Bilder: weiter */ }
  if (e.altesBild && jetzt && jetzt.split('?')[0] !== String(e.altesBild).split('?')[0]) {
    console.log(`⚠ ${schluessel}: Bild inzwischen geändert — übersprungen`); ueber += 1; continue;
  }
  if (MODUS === 'pruefen') { console.log(`→ ${schluessel}: würde das CJ-Foto laden und setzen`); ok += 1; continue; }

  const a = await q(ANLEGEN, { p: p.id, m: [{ mediaContentType: 'IMAGE', originalSource: e.url, alt: `${e.farbe}` }] });
  const af = a.productCreateMedia.mediaUserErrors;
  if (af.length) { console.log(`✗ ${schluessel}: ${af[0].message}`); fehler += 1; continue; }
  const mid = a.productCreateMedia.media[0]?.id;
  if (!mid) { console.log(`✗ ${schluessel}: kein Medium zurück`); fehler += 1; continue; }
  // Shopify lädt das Bild erst herunter; vorher lässt es sich nicht zuordnen.
  let bereit = false;
  for (let i = 0; i < 10 && !bereit; i += 1) {
    await schlaf(2000);
    const s = (await q(STAND, { id: mid })).node;
    if (s?.status === 'READY') bereit = true;
    if (s?.status === 'FAILED') { console.log(`✗ ${schluessel}: Shopify konnte das Bild nicht laden`); break; }
  }
  if (!bereit) { console.log(`✗ ${schluessel}: Bild nicht bereit`); fehler += 1; continue; }

  const r = await q(SETZEN, { p: p.id, v: [{ id: v.id, mediaId: mid }] });
  const u = r.productVariantsBulkUpdate.userErrors;
  if (u.length) { console.log(`✗ ${schluessel}: ${u[0].message}`); fehler += 1; continue; }
  await schlaf(1500);
  const nach = (await q(LESEN, { h: e.handle })).productByHandle.variants.nodes
    .find((x) => norm(x.sku) === norm(e.sku));
  if (!nach?.image?.url || nach.image.url === jetzt) { console.log(`✗ ${schluessel}: nicht übernommen`); fehler += 1; continue; }
  sicherung[schluessel] = { altesMedium: null, altesBild: jetzt, neuesMedium: mid, quelle: e.url };
  writeFileSync(SICHER, JSON.stringify(sicherung, null, 1));
  console.log(`✓ ${schluessel}  ${nach.image.url.slice(0, 70)}`);
  ok += 1;
}
console.log(`\n${MODUS}: ok ${ok} · schon gut ${schon} · übersprungen ${ueber} · Fehler ${fehler}`);
