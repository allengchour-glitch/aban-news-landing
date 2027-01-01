#!/usr/bin/env node
/**
 * NUR LESEN. Zählt, wie viele aktive Produkte echte Bewertungen tragen, und prüft an einer
 * Stichprobe, ob deren Produktseite das Rating strukturiert ausgibt (JSON-LD).
 *
 * Regeln: lib.mjs (getestet). Schreibt nichts, weder Shop noch Repo.
 * Aufruf: GRENZE=25 node dropship/bewertungen-0101/messen.mjs
 */
import { existsSync, readFileSync, writeFileSync, statSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';
import { bewertung, seitenBefund, urteil, sterneMetafeld, feldUrteil } from './lib.mjs';

const GRENZE = Number(process.env.GRENZE || 25);
const CACHE = process.env.BULK_CACHE || '/tmp/bewertungen_bulk.jsonl';
// Die oeffentliche Adresse des Ladens — der Kunde und Google sehen diese Seite, nicht die myshopify-Adresse.
const LADEN = process.env.LADEN || 'luxestyle.ch';
const schlaf = (ms) => new Promise((r) => setTimeout(r, ms));

async function bulk(q) {
  if (process.env.NEU !== '1' && existsSync(CACHE) && Date.now() - statSync(CACHE).mtimeMs < 6 * 3600 * 1000) {
    console.log('Bulk-Datei aus dem Zwischenspeicher (< 6 h)');
    return readFileSync(CACHE, 'utf8');
  }
  const lauf = (await q(`{currentBulkOperation(type:QUERY){status}}`)).currentBulkOperation;
  if (lauf && ['CREATED', 'RUNNING'].includes(lauf.status)) throw new Error('Es läuft schon eine Bulk-Abfrage — abwarten');
  const inner = `{ products(query:"status:active") { edges { node { id handle title jm: metafield(namespace:"judgeme", key:"review_widget_data"){ value } std: metafield(namespace:"reviews", key:"rating"){ value } stdc: metafield(namespace:"reviews", key:"rating_count"){ value } } } } }`;
  const m = (await q(`mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}`, { q: inner })).bulkOperationRunQuery;
  if (m.userErrors?.length) throw new Error(JSON.stringify(m.userErrors));
  for (let i = 0; i < 120; i++) {
    await schlaf(15000);
    const s = (await q(`{currentBulkOperation(type:QUERY){status errorCode objectCount url}}`)).currentBulkOperation;
    if (i % 4 === 0) console.log(`  Bulk: ${s.status} ${s.objectCount}`);
    if (s.status === 'COMPLETED') { const t = await (await fetch(s.url)).text(); writeFileSync(CACHE, t); return t; }
    if (['FAILED', 'CANCELED', 'EXPIRED'].includes(s.status)) throw new Error(`Bulk ${s.status} ${s.errorCode || ''}`);
  }
  throw new Error('Bulk-Abfrage dauert zu lange');
}

async function main() {
  const SHOP = process.env.SHOPIFY_SHOP, CS = shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET);
  const r = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: CS, grant_type: 'client_credentials' }),
  });
  const tok = (await r.json()).access_token;
  if (!tok) { console.error('Kein Shopify-Token'); process.exit(1); }
  const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b);

  const jsonl = await bulk(q);
  const mit = [];
  let aktiv = 0;
  for (const z of jsonl.split('\n')) {
    if (!z) continue;
    const o = JSON.parse(z);
    if (!o.id || !o.id.includes('/Product/')) continue;
    aktiv++;
    const b = bewertung(o.jm?.value);
    if (b) mit.push({ handle: o.handle, title: o.title, ...b, std: sterneMetafeld(o.std?.value, o.stdc?.value) });
  }
  mit.sort((a, b) => b.c - a.c);
  const summe = mit.reduce((s, x) => s + x.c, 0);
  console.log(`\nAktive Produkte: ${aktiv}`);
  console.log(`Mit mindestens einer Bewertung: ${mit.length}`);
  console.log(`Bewertungen insgesamt: ${summe}`);
  console.log(`Davon mit 4 Sternen oder mehr: ${mit.filter((x) => x.a >= 4).length}`);
  console.log(`Mit mindestens 3 Bewertungen: ${mit.filter((x) => x.c >= 3).length}`);

  // 🚨 Die eigentliche Ursache: Shopifys `structured_data`-Filter baut `aggregateRating` aus
  // den Standard-Metafeldern `reviews.rating` und `reviews.rating_count`, nicht aus Judge.mes
  // eigenem Feld. Darum je Produkt beides vergleichen.
  const felder = new Map();
  for (const x of mit) felder.set(feldUrteil(x, x.std), (felder.get(feldUrteil(x, x.std)) || 0) + 1);
  console.log('\nShopify-Standardfelder `reviews.rating` / `reviews.rating_count`:');
  for (const [k, v] of [...felder].sort((a, b) => b[1] - a[1])) console.log(`  ${v} ${k}`);

  const probe = mit.slice(0, GRENZE);
  console.log(`\nStichprobe der ${probe.length} meistbewerteten Produkte (Seite gelesen):`);
  const zahl = new Map();
  for (const p of probe) {
    let html = null, http = 0;
    try {
      const a = await fetch(`https://${LADEN}/products/${p.handle}`, {
        headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36' },
      });
      http = a.status;
      if (a.ok) html = await a.text();
    } catch (e) { console.log(`  ${p.handle}: Seite nicht lesbar (${e.message})`); }
    const s = html ? seitenBefund(html) : null;
    const u = urteil(p, s);
    zahl.set(u.art, (zahl.get(u.art) || 0) + 1);
    const badge = s?.badge ? `Badge ${s.badge.a}/${s.badge.c}` : (http === 200 ? 'kein Badge' : `HTTP ${http}`);
    const diag = s ? `${s.echt ? 'echt' : 'KEINE-SEITE'} ${s.bytes}B` : `http ${http}`;
    console.log(`  ${u.art.padEnd(14)} ${String(p.c).padStart(3)} Bew. ${String(p.a).padStart(5)} ★  ${badge.padEnd(18)} ${diag.padEnd(16)} ${p.handle}`);
    await schlaf(1500);
  }
  console.log('\nZusammenfassung der Stichprobe:');
  for (const [k, v] of [...zahl].sort((a, b) => b[1] - a[1])) console.log(`  ${v} ${k}`);
  console.log(`\nHINWEIS: «befund» heisst, die Sterne stehen auf der Seite, aber nicht im strukturierten Block — Google und KI-Einkaufshilfen sehen sie nicht.`);
}

main().catch((e) => { console.error('FEHLER', e.message); process.exit(1); });
