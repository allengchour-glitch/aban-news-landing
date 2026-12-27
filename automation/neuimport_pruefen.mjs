#!/usr/bin/env node
/**
 * Neue Artikel prüfen, egal welcher Importer sie angelegt hat: rechtlich Heikles auf Entwurf, englische Namen markieren.
 *
 * Anlass (27.12.2026): Neben grind_freigabe.mjs legen weitere Läufer Artikel an und schalten sie direkt frei. Deren Namen und Rechte prüfte niemand
 * («Oversized Fishmouth Sandalen mit Metall-Wedge», «Silk-Schal»). Die Regeln stehen in lib/recht_sperre.mjs und lib/text_sauber.mjs.
 *
 * TROCKENLAUF IST VORGABE. LIVE=1 schreibt, aber nur mit der Datei dropship/NEUIMPORT-PRUEFEN-FREI.txt (löschen = Stopp).
 * Schalter: TAGE=4 (angelegt in dieser Zeit; an vollen Tagen kommen 800 dazu) · MAX=4000 Artikel je Lauf, neueste zuerst · HOECHSTENS=25 Entwürfe je Lauf (mehr = nichts schreiben, Exit 2: erst ansehen)
 * Rechtliches: Status Entwurf und Tag «recht-<gruppe>-nicht-live». Name: nur der Tag «name-pruefen», der Artikel bleibt im Verkauf.
 * Exit 0 = gut, 1 = Fehler, 2 = zu viele Treffer.
 */
import { existsSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { rechtSperre } from './lib/recht_sperre.mjs';
import { titelEnglisch } from './lib/text_sauber.mjs';

export const TAG_NAME = 'name-pruefen';
const Q = `query($q:String!,$c:String){products(first:50,after:$c,query:$q,sortKey:CREATED_AT,reverse:true){pageInfo{hasNextPage endCursor} nodes{id handle title descriptionHtml tags}}}`;
const SETZEN = `mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id status} userErrors{message}}}`;
const TAGS = `mutation($i:ID!,$t:[String!]!){tagsAdd(id:$i,tags:$t){userErrors{message}}}`;

/** Urteil zu einem Artikel: {recht:[kennung…], name:true|false}. Schon geprüfte Namen und von Hand freigegebene Gruppen bleiben in Ruhe. */
export function urteil(p) {
  const tags = p.tags || [];
  return {
    recht: rechtSperre({ title: p.title, description: p.descriptionHtml }).map(x => x.kennung).filter(k => !tags.includes(`recht-${k}-geprueft`)),
    name: !tags.includes(TAG_NAME) && !tags.includes('name-geprueft') && titelEnglisch(p.title).length > 0,
  };
}

export async function lauf({ gql, live = false, frei = true, tage = 4, max = 4000, hoechstens = 25, jetzt = new Date(), log = console.log }) {
  if (live && !frei) { log('Freigabedatei fehlt: kein Schreiblauf.'); return { code: 0, entwurf: 0, name: 0 }; }
  const seit = new Date(jetzt.getTime() - tage * 864e5).toISOString().slice(0, 10), P = [];
  let c = null, weiter = true;
  while (weiter && P.length < max) {
    const r = (await gql(Q, { q: `status:active created_at:>=${seit}`, c })).products;
    P.push(...r.nodes); weiter = r.pageInfo.hasNextPage; c = r.pageInfo.endCursor;
  }
  const L = P.slice(0, max).map(p => ({ p, u: urteil(p) })), R = L.filter(x => x.u.recht.length), N = L.filter(x => !x.u.recht.length && x.u.name);
  log(`Neue Artikel seit ${seit}: ${L.length}, rechtlich heikel: ${R.length}, Name englisch oder falsch: ${N.length}`);
  for (const x of R) log(`  ENTWURF ${x.u.recht.join(',')}: ${x.p.title.slice(0, 70)}`);
  for (const x of N.slice(0, 40)) log(`  NAME: ${x.p.title.slice(0, 70)}`);
  if (R.length > hoechstens) { log(`Mehr als ${hoechstens} Treffer: es wird nichts geschrieben, zuerst die Regel ansehen.`); return { code: 2, entwurf: 0, name: 0 }; }
  if (!live) return { code: 0, entwurf: 0, name: 0, treffer: R.length, namen: N.length };
  let entwurf = 0, name = 0, fehler = 0;
  for (const { p, u } of R) {
    const e = (await gql(SETZEN, { p: { id: p.id, status: 'DRAFT', tags: [...new Set([...p.tags, ...u.recht.map(k => `recht-${k}-nicht-live`)])] } }))?.productUpdate;
    if (!e || e.userErrors.length || e.product?.status !== 'DRAFT') { fehler++; log(`FEHLER ${p.handle}: ${e?.userErrors?.[0]?.message ?? 'keine Antwort'}`); } else entwurf++;
  }
  for (const { p } of N) {
    const e = (await gql(TAGS, { i: p.id, t: [TAG_NAME] }))?.tagsAdd;
    if (!e || e.userErrors.length) { fehler++; log(`FEHLER ${p.handle}: ${e?.userErrors?.[0]?.message ?? 'keine Antwort'}`); } else name++;
  }
  log(`Auf Entwurf: ${entwurf}, Name markiert: ${name}, Fehler: ${fehler}`);
  return { code: fehler ? 1 : 0, entwurf, name };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) {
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
    const r = await lauf({ gql: (q, v) => shopifyGql(shop, '2025-10', tok, q, v), live: process.env.LIVE === '1', frei: existsSync(resolve(wurzel, 'dropship/NEUIMPORT-PRUEFEN-FREI.txt')), tage: Number(process.env.TAGE || 4), max: Number(process.env.MAX || 4000), hoechstens: Number(process.env.HOECHSTENS || 25) });
    process.exit(r.code);
  } catch (e) { console.error('ABBRUCH', String(e.message).slice(0, 300)); process.exit(1); }
}
