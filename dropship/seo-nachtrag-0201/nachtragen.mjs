#!/usr/bin/env node
/**
 * SEO-Titel und -Beschreibung dort nachtragen, wo sie wirklich fehlen.
 *
 * Warum nicht `automation/seo-optimizer.mjs`? Der blättert den Katalog Seite für Seite durch
 * und braucht für 9 334 Treffer rund 66 000 gelesene Produkte. Dieser Lauf liest die Lücke
 * EINMAL per Bulk und schreibt dann gezielt.
 *
 * 🚨 Die Entscheidung, ob etwas offen ist, und die erzeugten Texte kommen unverändert aus
 * `automation/lib/seo_titel.mjs` (`seoOffen`, `seoNachtrag`). Sie werden hier NICHT nachgebaut:
 * genau das hat am 23.10.2026 dazu geführt, dass 3 009 fertige Produkte als Lücke galten —
 * Shopify speichert einen SEO-Titel nicht, der dem Produkttitel gleicht.
 *
 * `ProductInput.seo` ist ein ERSETZEN, kein Zusammenführen: `seoNachtrag` gibt darum immer
 * beide Felder zurück. Und `productUpdate` nimmt `ProductUpdateInput` (API 2025-01).
 *
 * Aufruf:
 *   node dropship/seo-nachtrag-0201/nachtragen.mjs messen
 *   node dropship/seo-nachtrag-0201/nachtragen.mjs schreiben [anzahl] [ab]
 */
import { writeFileSync, readFileSync, existsSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';
import { seoOffen, seoNachtrag, titelDeutschGenug } from '../../automation/lib/seo_titel.mjs';

const MODUS = process.argv[2] || 'messen';
const ANZAHL = Number(process.argv[3] || 0) || Infinity;
// Fortschrittszeiger: ein zweiter Lauf soll nicht bei null anfangen und schon Gesetztes
// noch einmal schreiben. Die Liste bleibt unveraendert, nur der Einstieg verschiebt sich.
const ZEIGER = '/tmp/seo_zeiger.txt';
// Ohne Angabe dort weitermachen, wo der letzte Lauf aufgehoert hat. Ein Lauf ueber 9 334
// Produkte passt in kein einzelnes Zeitfenster; ohne Zeiger schreibt jeder Neustart die
// ersten Tausend noch einmal.
const AB = Number(process.argv[4] ?? (existsSync(ZEIGER) ? readFileSync(ZEIGER, 'utf8').trim() : 0)) || 0;
const LISTE = '/tmp/seo_luecke.json';
const schlaf = (ms) => new Promise((r) => setTimeout(r, ms));
const SHOP = process.env.SHOPIFY_SHOP;

const rr = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET), grant_type: 'client_credentials' }),
});
const tok = (await rr.json()).access_token;
if (!tok) { console.error('FEHLER: kein Shopify-Token'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b);

async function luecke() {
  const l = (await q('{currentBulkOperation(type:QUERY){status}}')).currentBulkOperation;
  if (l && ['CREATED', 'RUNNING'].includes(l.status)) { console.error('Es läuft schon eine Bulk-Abfrage'); process.exit(1); }
  const inner = '{ products(query:"status:active") { edges { node { id handle title seo { title description } } } } }';
  const m = (await q('mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}', { q: inner })).bulkOperationRunQuery;
  if (m.userErrors?.length) { console.error(JSON.stringify(m.userErrors)); process.exit(1); }
  let text = null; let objekte = 0;
  for (let i = 0; i < 240; i += 1) {
    await schlaf(10000);
    const s = (await q('{currentBulkOperation(type:QUERY){status errorCode objectCount url}}')).currentBulkOperation;
    if (s.status === 'COMPLETED') { text = await (await fetch(s.url)).text(); objekte = Number(s.objectCount); break; }
    if (['FAILED', 'CANCELED', 'EXPIRED'].includes(s.status)) { console.error('Bulk', s.status, s.errorCode); process.exit(1); }
  }
  if (text === null) { console.error('Bulk-Abfrage dauert zu lange'); process.exit(1); }
  let gelesen = 0; const offen = []; const blockiert = [];
  for (const z of text.split('\n')) {
    if (!z) continue;
    let o; try { o = JSON.parse(z); } catch { continue; }
    if (!o.handle) continue;
    gelesen += 1;
    const d = titelDeutschGenug(o.title);
    if (!d.ok) { blockiert.push({ handle: o.handle, titel: o.title, woerter: d.treffer }); continue; }
    if (seoOffen(o.title, o.seo)) offen.push({ id: o.id, handle: o.handle, titel: o.title, seo: o.seo });
  }
  return { gelesen, objekte, vollstaendig: gelesen === objekte, offen, blockiert };
}

if (MODUS === 'messen') {
  const r = await luecke();
  writeFileSync(LISTE, JSON.stringify(r, null, 1));
  console.log(`Gelesen: ${r.gelesen} · vollständig: ${r.vollstaendig ? 'ja' : 'NEIN'}`);
  console.log(`Offen nach seoOffen(): ${r.offen.length}`);
  console.log(`Vom Deutsch-Wächter blockiert: ${r.blockiert.length}`);
  console.log(`Liste: ${LISTE}`);
  process.exit(0);
}

if (MODUS !== 'schreiben') { console.error('Modus: messen|schreiben'); process.exit(1); }
const r = existsSync(LISTE) ? JSON.parse(readFileSync(LISTE, 'utf8')) : await luecke();
const SETZEN = 'mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id seo{ title description } } userErrors{ field message } } }';
let ok = 0; let leer = 0; let fehler = 0; let i = 0;
for (const p of r.offen.slice(AB)) {
  if (i >= ANZAHL) break;
  i += 1;
  const patch = seoNachtrag(p.titel, p.seo);
  if (!patch.title && !patch.description) { leer += 1; continue; }
  let a;
  try { a = (await q(SETZEN, { p: { id: p.id, seo: patch } })).productUpdate; }
  catch (e) { console.log(`  ✗ ${p.handle}: ${e.message.slice(0, 90)}`); fehler += 1; continue; }
  if (a.userErrors?.length) { console.log(`  ✗ ${p.handle}: ${JSON.stringify(a.userErrors)}`); fehler += 1; continue; }
  // Die Antwort trägt den neuen Stand: mitlesen, nicht glauben.
  const n = a.product?.seo || {};
  if (patch.description && n.description !== patch.description) { console.log(`  ✗ ${p.handle}: Beschreibung steht nicht`); fehler += 1; continue; }
  ok += 1;
  if (ok % 50 === 0) writeFileSync(ZEIGER, String(AB + i));
  if (ok % 250 === 0) console.log(`  … ${ok} geschrieben (Zeiger ${AB + i})`);
}
writeFileSync(ZEIGER, String(AB + i));
console.log(`\nschreiben: ab ${AB}, ${ok} ok · ${leer} nichts zu setzen · ${fehler} Fehler (von ${i} versucht)`);
if (fehler > i * 0.02) process.exit(1);
