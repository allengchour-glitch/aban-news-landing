#!/usr/bin/env node
/**
 * Neue Artikel in die richtigen Kategorien: setzt fehlende sort-Tags nach den Regeln in lib/kategorien.mjs.
 *
 * Anlass (27.12.2026): Importe setzen keine Kategorie-Tags. Seit dem letzten Lauf über den ganzen Katalog fehlten 24 215 Zuordnungen
 * bei 12 781 Artikeln, in «Leinen, Halsbänder & Geschirre» stand nur jeder dritte.
 *
 * TROCKENLAUF IST VORGABE. LIVE=1 schreibt, aber nur mit der Datei dropship/KATEGORIEN-NACHZIEHEN-FREI.txt (löschen = Stopp).
 * Schalter: TAGE=5 (nur Artikel, die in dieser Zeit angelegt wurden) · MAX=6000 Artikel je Lauf, neueste zuerst · PRAEFIX=r- (nur Kategorien mit dieser Kennung)
 * Die Regeln für Mode und Schmuck hängen an der Umgebung: MODE_BEREICHE, SCHMUCK (siehe lib/kategorien.mjs). BEREICHE=alle nimmt stattdessen die
 * Bereichsdateien (Beauty, Wohnen, Tiere, Spielzeug, Sport, Auto, Handy, Computer …); darum zwei Aufrufe im Workflow.
 * Exit 0 = gut, 1 = Fehler beim Lesen oder Schreiben.
 */
import { existsSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { KATEGORIEN, gehoertIn } from './lib/kategorien.mjs';
import { plusTags } from './lib/kategorien_nachziehen.mjs';
import { baueBereich, ladeBereich } from './lib/bereich_taxonomie.mjs';

const Q = `query($q:String!,$c:String){products(first:100,after:$c,query:$q,sortKey:CREATED_AT,reverse:true){pageInfo{hasNextPage endCursor} nodes{id handle title productType tags g:metafield(namespace:"mm-google-shopping",key:"google_product_category"){value}}}}`;

/** Alle Bereiche ausser Schmuck & Uhren (den deckt der Aufruf mit SCHMUCK=1 ab; dort gibt es Kategorien ohne Sammlung) */
export const BEREICHE = ['auto', 'beauty', 'computer', 'handy', 'haus-bau', 'hobby-party', 'rucksaecke', 'spielzeug', 'sport', 'sportschuhe', 'tiere', 'unterhaltung', 'wohnen'];
export const bereichKategorien = (namen = BEREICHE) => namen.flatMap(datei => baueBereich({ datei, gruppen: ladeBereich(datei).gruppen.map(g => g.handle), praefix: 'b-' }));

export async function lauf({ gql, live = false, tage = 5, max = 6000, praefix = '', jetzt = new Date(), kategorien = KATEGORIEN, frei = true, log = console.log }) {
  if (live && !frei) { log('Freigabedatei fehlt: kein Schreiblauf.'); return { ok: true, artikel: 0, gesetzt: 0, fehler: 0, gestoppt: true }; }
  const seit = new Date(jetzt.getTime() - tage * 864e5).toISOString().slice(0, 10), P = [];
  let c = null, weiter = true;
  while (weiter && P.length < max) {
    const r = (await gql(Q, { q: `status:active created_at:>=${seit}`, c })).products;
    P.push(...r.nodes.map(n => ({ ...n, g: n.g?.value ?? null })));
    weiter = r.pageInfo.hasNextPage; c = r.pageInfo.endCursor;
  }
  const L = plusTags(P.slice(0, max), kategorien.filter(k => !praefix || String(k.id).startsWith(praefix)), gehoertIn);
  const n = L.reduce((a, x) => a + x.plus.length, 0);
  log(`Artikel seit ${seit}: ${Math.min(P.length, max)}${weiter ? ' (Grenze erreicht)' : ''}, ohne passende Kategorie: ${L.length}, fehlende Zuordnungen: ${n}`);
  if (!live) { for (const x of L.slice(0, 15)) log(`  ${x.title.slice(0, 60)} + ${x.plus.join(' ')}`); return { ok: true, artikel: L.length, gesetzt: 0, fehler: 0 }; }
  let gesetzt = 0, fehler = 0;
  for (let i = 0; i < L.length; i += 15) {
    const b = L.slice(i, i + 15), v = {};
    b.forEach((x, k) => { v['i' + k] = x.id; v['t' + k] = x.plus; });
    try {
      const r = await gql(`mutation(${b.map((_, k) => `$i${k}:ID!,$t${k}:[String!]!`).join(',')}){${b.map((_, k) => `a${k}:tagsAdd(id:$i${k},tags:$t${k}){userErrors{message}}`).join(' ')}}`, v);
      b.forEach((x, k) => { const e = r?.['a' + k]?.userErrors; if (!e || e.length) { fehler++; log(`FEHLER ${x.handle}: ${e?.[0]?.message ?? 'keine Antwort'}`); } else gesetzt += x.plus.length; });
    } catch (e) { fehler += b.length; log(`FEHLER Block ${i}: ${String(e.message).slice(0, 160)}`); }
  }
  log(`Gesetzt: ${gesetzt} Zuordnungen, Fehler: ${fehler}`);
  return { ok: fehler === 0, artikel: L.length, gesetzt, fehler };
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
    const r = await lauf({ gql: (q, v) => shopifyGql(shop, '2025-10', tok, q, v), live: process.env.LIVE === '1', tage: Number(process.env.TAGE || 5), max: Number(process.env.MAX || 6000), kategorien: process.env.BEREICHE ? bereichKategorien(process.env.BEREICHE === 'alle' ? BEREICHE : process.env.BEREICHE.split(',')) : KATEGORIEN, praefix: process.env.PRAEFIX || '', frei: existsSync(resolve(wurzel, 'dropship/KATEGORIEN-NACHZIEHEN-FREI.txt')) });
    process.exit(r.ok ? 0 : 1);
  } catch (e) { console.error('ABBRUCH', String(e.message).slice(0, 300)); process.exit(1); }
}
