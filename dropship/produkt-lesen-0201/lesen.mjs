#!/usr/bin/env node
// Liest beliebige Shop-Produkte nach Handle: Titel, Status, Kategorie, Tags, Ausfuehrungen mit
// SKU, Preis, Bestand. NUR LESEND - keine Mutation. Gebaut am 2.1.2027, weil der Shop die
// Abrufe der Sitzung dauerhaft mit HTTP 429 drosselt und Storefront-Daten sonst unerreichbar
// sind. Eingabe: HANDLES (Komma oder Zeilen getrennt) oder DATEI (eine Zeile je Handle).
// Doku: dropship/produkt-lesen-0201/README.md

import fs from 'node:fs';
// Die Herkunft einer SKU NICHT selbst erraten: eine eigene Regel (/^CJ..\d+AZ$/) erkannte 0 von
// 40 echten CJ-SKUs, weil die echten "CJ-" voranstellen und auf AZ, BY, CX ... durchzaehlen.
// Darum die bewaehrten Funktionen der CJ-Wache nutzen.
import { istCj, cjNummer, istPid } from '../../automation/lib/cj_wache.mjs';

const SHOP = process.env.SHOPIFY_SHOP;
const ID = process.env.SHOPIFY_CLIENT_ID;

// SHOPIFY_CLIENT_SECRET kommt teils als "shpss_<32 hex>=SHOPIFY_CLIENT_SECRET" statt nackt.
// Ohne den Schnitt antwortet der Grant HTTP 400 und es sieht aus wie ein fehlender Zugang.
function clientSecret() {
  const s = String(process.env.SHOPIFY_CLIENT_SECRET || '').trim();
  const m = s.match(/^shpss_[0-9a-f]{32}/);
  return m ? m[0] : s;
}

async function token() {
  const r = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ client_id: ID, client_secret: clientSecret(), grant_type: 'client_credentials' }),
  });
  const j = await r.json().catch(() => ({}));
  if (!j.access_token) throw new Error(`Token fehlt (HTTP ${r.status}): ${JSON.stringify(j).slice(0, 200)}`);
  return j.access_token;
}

async function gql(tok, query) {
  for (let versuch = 1; versuch <= 5; versuch++) {
    const r = await fetch(`https://${SHOP}/admin/api/2025-01/graphql.json`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': tok },
      body: JSON.stringify({ query }),
    });
    const j = await r.json().catch(() => ({}));
    if (j.errors) {
      const gedrosselt = JSON.stringify(j.errors).includes('THROTTLED');
      if (gedrosselt && versuch < 5) { await new Promise((w) => setTimeout(w, 2000 * versuch)); continue; }
      throw new Error('GraphQL: ' + JSON.stringify(j.errors).slice(0, 300));
    }
    return j.data;
  }
  throw new Error('GraphQL: nach 5 Versuchen gedrosselt');
}

function handles() {
  const roh = process.env.HANDLES || '';
  const datei = process.env.DATEI || '';
  let liste = [];
  if (datei) liste = fs.readFileSync(datei, 'utf8').split('\n');
  liste = liste.concat(roh.split(/[,\n]/));
  return [...new Set(liste.map((h) => h.trim()).filter((h) => h && !h.startsWith('#')))];
}

const FELDER = `handle title status productType totalInventory
  category{ fullName } tags
  variants(first:60){ nodes{ sku title price availableForSale inventoryQuantity } }`;

const alleHandles = handles();
if (!alleHandles.length) { console.error('FEHLER: weder HANDLES noch DATEI gesetzt.'); process.exit(1); }
console.log(`AUFTRAG: ${alleHandles.length} Handles\n`);

const tok = await token();
let gefunden = 0;
const fehlend = [];

for (let i = 0; i < alleHandles.length; i += 5) {
  const teil = alleHandles.slice(i, i + 5);
  const d = await gql(tok, '{' + teil.map((h, k) => `p${k}:productByHandle(handle:${JSON.stringify(h)}){${FELDER}}`).join(' ') + '}');
  teil.forEach((h, k) => {
    const p = d[`p${k}`];
    if (!p) { fehlend.push(h); return; }
    gefunden++;
    const vs = p.variants.nodes;
    const cj = vs.filter((v) => istCj(v.sku)).length;
    console.log(`== ${p.title}`);
    console.log(`   ${p.handle} · ${p.status} · Art: ${p.productType || '(keine)'} · Bestand gesamt: ${p.totalInventory}`);
    console.log(`   Kategorie: ${p.category?.fullName || '(keine)'}`);
    console.log(`   Tags: ${p.tags.join(', ') || '(keine)'}`);
    console.log(`   Ausfuehrungen: ${vs.length}, davon mit CJ-SKU: ${cj}`);
    for (const v of vs.slice(0, 40)) {
      const nr = istCj(v.sku) ? ` | CJ-Nummer ${cjNummer(v.sku)}${istPid(cjNummer(v.sku)) ? ' (Produkt)' : ' (Ausfuehrung)'}` : '';
      console.log(`     - ${v.title} | CHF ${v.price} | ${v.sku || '(ohne SKU)'} | Bestand ${v.inventoryQuantity} | kaufbar: ${v.availableForSale}${nr}`);
    }
    if (vs.length > 40) console.log(`     ... und ${vs.length - 40} weitere`);
    console.log('');
  });
  if (i + 5 < alleHandles.length) await new Promise((w) => setTimeout(w, 400));
}

console.log(`ERGEBNIS: ${gefunden} gelesen, ${fehlend.length} nicht gefunden`);
// Ein nicht gefundener Handle ist ein Befund, keine Stille: er kann geloescht, umbenannt oder
// nie angelegt worden sein.
for (const h of fehlend) console.log(`   NICHT GEFUNDEN: ${h}`);
