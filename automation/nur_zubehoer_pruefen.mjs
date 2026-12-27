#!/usr/bin/env node
/**
 * Ist nur noch ein Zubehörteil kaufbar oder vorausgewählt? Einmal pro Woche über alle aktiven Artikel (Regel: lib/nur_zubehoer.mjs).
 *
 *   hauptware-weg  Hauptprodukt ausverkauft, kaufbar ist nur Pumpe, Bezug, Patrone … → Entwurf, Tag «hauptware-ausverkauft-nicht-live», Umleitung auf die Kategorie
 *   teil-zuerst    ein Teil ist vorausgewählt, das Hauptprodukt steht daneben → nur Tag «auswahl-pruefen», der Artikel bleibt im Verkauf
 *
 * TROCKENLAUF IST VORGABE. LIVE=1 schreibt, aber nur mit der Datei dropship/NUR-ZUBEHOER-FREI.txt (löschen = Stopp). Tag «auswahl-geprueft» am Artikel = in Ruhe lassen.
 * Schalter: NUR_MONTAG=1 (an anderen Tagen sofort Ende) · HOECHSTENS=15 Entwürfe je Lauf, mehr = nichts schreiben, Exit 2.
 * Jeder Artikel wird vor dem Schreiben frisch gelesen und neu beurteilt. Exit 0 = gut, 1 = Fehler, 2 = zu viele Treffer.
 */
import { existsSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { urteilTeile } from './lib/nur_zubehoer.mjs';

export const TAG_WEG = 'hauptware-ausverkauft-nicht-live', TAG_PRUEFEN = 'auswahl-pruefen', TAG_OK = 'auswahl-geprueft';
const FELDER = 'title price position availableForSale inventoryItem{measurement{weight{value unit}}}';
const BULK = `{products(query:"status:active"){edges{node{id handle title tags variants{edges{node{id ${FELDER}}}}}}}}`;
const START = 'mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id status} userErrors{message}}}';
const STAND = 'query($i:ID!){node(id:$i){... on BulkOperation{status url errorCode objectCount}}}';
const FRISCH = `query($i:ID!){product(id:$i){id handle title status tags variants(first:250){nodes{${FELDER}}}}}`;
const ENTWURF = 'mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id status} userErrors{message}}}';
const TAGS = 'mutation($i:ID!,$t:[String!]!){tagsAdd(id:$i,tags:$t){userErrors{message}}}';
const KATEGORIE = 'query($h:String!){collectionByHandle(handle:$h){productsCount{count}}}';
const UMLEITUNG = 'mutation($u:UrlRedirectInput!){urlRedirectCreate(urlRedirect:$u){userErrors{message}}}';
const EINHEIT = { KILOGRAMS: 1000, GRAMS: 1, POUNDS: 453.6, OUNCES: 28.35 };

export const mitGramm = (v) => { const w = v.inventoryItem?.measurement?.weight; return { ...v, gramm: w ? Number(w.value || 0) * (EINHEIT[w.unit] || 1) : 0 }; };
/** Zier- und Sofakissen verkaufen Bezug und Füllung getrennt, das steht in der Auswahl. */
const ausgenommen = (p) => (p.tags || []).includes(TAG_OK) || /kissen|bezug|hülle/i.test(p.title || '');
export const urteil = (p, V) => { const u = urteilTeile(V.map(mitGramm)); return u && (u.art === 'hauptware-weg' ? !(p.tags || []).includes(TAG_OK) : !ausgenommen(p)) ? u : null; };

/** Passende Kategorie für die Umleitung: die genaueste mit mindestens acht Artikeln. */
async function ziel(gql, tags) {
  for (const h of (tags || []).filter((t) => t.startsWith('sort-')).map((t) => t.slice(5)).sort((a, b) => b.length - a.length)) {
    const c = (await gql(KATEGORIE, { h }))?.collectionByHandle;
    if ((c?.productsCount?.count || 0) >= 8) return `/collections/${h}`;
  }
  return '/collections/all';
}

export async function lauf({ gql, zeilen, warte = (ms) => new Promise((r) => setTimeout(r, ms)), live = false, frei = true, nurMontag = false, hoechstens = 15, jetzt = new Date(), log = console.log }) {
  if (nurMontag && jetzt.getUTCDay() !== 1) { log('Heute nicht (nur montags).'); return { code: 0 }; }
  if (live && !frei) { log('Freigabedatei fehlt: kein Schreiblauf.'); return { code: 0 }; }
  let op = null;
  for (let i = 0; i < 40 && !op; i++) { // läuft schon ein Massenabruf (anderer Wächter), warten
    const r = (await gql(START, { q: BULK }))?.bulkOperationRunQuery, f = r?.userErrors?.[0]?.message;
    if (r?.bulkOperation?.id && !f) op = r.bulkOperation.id;
    else if (/already|in progress|läuft/i.test(f || '')) await warte(30000);
    else throw new Error(`Massenabruf: ${f || 'keine Antwort'}`);
  }
  if (!op) throw new Error('Massenabruf: seit 20 Minuten belegt');
  let url = null;
  for (let i = 0; i < 400; i++) {
    const n = (await gql(STAND, { i: op }))?.node;
    if (n?.status === 'COMPLETED') { url = n.url; break; }
    if (/FAILED|CANCEL|EXPIRED/.test(n?.status || '')) throw new Error(`Massenabruf ${n.status} ${n.errorCode || ''}`);
    await warte(5000);
  }
  if (!url) throw new Error('Massenabruf: nicht fertig geworden');
  const P = new Map(), V = new Map(); let n = 0;
  for await (const l of zeilen(url)) {
    if (!l.trim()) continue; n++;
    const d = JSON.parse(l);
    if (!d.__parentId) P.set(d.id, d); else { if (!V.has(d.__parentId)) V.set(d.__parentId, []); V.get(d.__parentId).push(d); }
  }
  const T = []; for (const [i, p] of P) { const u = urteil(p, V.get(i) || []); if (u) T.push({ p, u }); }
  const weg = T.filter((x) => x.u.art === 'hauptware-weg'), teil = T.filter((x) => x.u.art === 'teil-zuerst' && !(x.p.tags || []).includes(TAG_PRUEFEN));
  log(`Geprüft: ${P.size} Artikel, ${n - P.size} Ausführungen. Hauptprodukt ausverkauft: ${weg.length}, Teil vorausgewählt: ${teil.length}`);
  if (!P.size) { log('Keine Artikel gelesen: Abruf unvollständig.'); return { code: 1 }; }
  for (const x of weg) log(`  ENTWURF ${x.p.handle}: kaufbar nur ${x.u.kaufbar.slice(0, 3).join(' · ')} | ausverkauft ${x.u.weg.slice(0, 2).join(' · ')}`);
  for (const x of teil.slice(0, 40)) log(`  PRÜFEN ${x.p.handle}: zuerst ${x.u.erst} | daneben ${x.u.daneben.slice(0, 2).join(' · ')}`);
  if (weg.length > hoechstens) { log(`Mehr als ${hoechstens} Entwürfe: es wird nichts geschrieben, zuerst die Regel ansehen.`); return { code: 2, weg: weg.length, teil: teil.length }; }
  if (!live) return { code: 0, weg: weg.length, teil: teil.length };
  let entwurf = 0, markiert = 0, fehler = 0, anders = 0;
  for (const { p, u } of [...weg, ...teil]) {
    const f = (await gql(FRISCH, { i: p.id }))?.product, j = f && f.status === 'ACTIVE' ? urteil(f, f.variants.nodes) : null;
    if (!j || j.art !== u.art) { anders++; continue; }
    const e = [];
    if (u.art === 'hauptware-weg') {
      const r = (await gql(ENTWURF, { p: { id: p.id, status: 'DRAFT' } }))?.productUpdate;
      e.push(...(r ? r.userErrors : [{ message: 'keine Antwort' }])); if (!e.length && r.product?.status !== 'DRAFT') e.push({ message: 'nicht auf Entwurf' });
    }
    const t = (await gql(TAGS, { i: p.id, t: [u.art === 'hauptware-weg' ? TAG_WEG : TAG_PRUEFEN] }))?.tagsAdd; e.push(...(t ? t.userErrors : [{ message: 'keine Antwort' }]));
    if (e.length) { fehler++; log(`FEHLER ${p.handle}: ${e[0].message}`); continue; }
    if (u.art === 'hauptware-weg') { entwurf++; const r = (await gql(UMLEITUNG, { u: { path: `/products/${p.handle}`, target: await ziel(gql, f.tags) } }))?.urlRedirectCreate; if (r?.userErrors?.length) log(`  Umleitung ${p.handle}: ${r.userErrors[0].message}`); } else markiert++;
  }
  log(`Auf Entwurf: ${entwurf}, zum Prüfen markiert: ${markiert}, inzwischen anders: ${anders}, Fehler: ${fehler}`);
  return { code: fehler ? 1 : 0, entwurf, markiert, anders };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) {
  const { createInterface } = await import('node:readline'); const { Readable } = await import('node:stream');
  const { shopifyGql } = await import('./lib/shopify_gql.mjs');
  const { normalizeShopifyHost } = await import('./lib/shopify_host.mjs');
  const { shopifyClientSecret } = await import('./lib/shopify_secret.mjs');
  const wurzel = resolve(dirname(fileURLToPath(import.meta.url)), '..');
  try {
    const shop = normalizeShopifyHost(process.env.SHOPIFY_SHOP || '');
    if (!shop) throw new Error('SHOPIFY_SHOP fehlt');
    const a = await fetch(`https://${shop}/admin/oauth/access_token`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: AbortSignal.timeout(30000), body: JSON.stringify({ client_id: (process.env.SHOPIFY_CLIENT_ID || '').trim(), client_secret: shopifyClientSecret(), grant_type: 'client_credentials' }) });
    const tok = (await a.json().catch(() => ({}))).access_token;
    if (!tok) throw new Error(`Zugang zu Shopify: HTTP ${a.status}`);
    const zeilen = async function* (url) { const r = await fetch(url); if (!r.ok) throw new Error(`Datei: HTTP ${r.status}`); yield* createInterface({ input: Readable.fromWeb(r.body), crlfDelay: Infinity }); };
    const r = await lauf({ gql: (q, v) => shopifyGql(shop, '2025-10', tok, q, v), zeilen, live: process.env.LIVE === '1', frei: existsSync(resolve(wurzel, 'dropship/NUR-ZUBEHOER-FREI.txt')), nurMontag: process.env.NUR_MONTAG === '1', hoechstens: Number(process.env.HOECHSTENS || 15) });
    process.exit(r.code);
  } catch (e) { console.error('ABBRUCH', String(e.message).slice(0, 300)); process.exit(1); }
}
