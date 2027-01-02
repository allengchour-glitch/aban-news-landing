#!/usr/bin/env node
/**
 * Fehlt im Shop das Foto einer Farbe — hat der Lieferant eines?
 *
 * Hintergrund: `doppelbild.mjs` findet Ausführungen, die sich ein Foto teilen oder gar
 * keines haben. Die erste Runde liess 26 + 9 Fälle liegen, weil **in der Shop-Galerie**
 * kein Foto der zweiten Farbe lag. CJ führt aber zu jeder Variante ein eigenes
 * `variantImage` — oft ist es nie importiert worden.
 *
 * NUR LESEN. Das Skript schlägt vor, es lädt und setzt nichts:
 *   node dropship/farbnamen-0201/cjfarbbild.mjs <messung.json> [aus.json]
 * Ausgabe je Fall: Shop-Farbe, Shop-Bild (oder keines), CJ-Bild, CJ-Variantenname.
 * **Das Urteil gehört ans Bild** — erst ansehen, dann zuordnen.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { cjToken } from '../../automation/lib/cj_token.mjs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';

const QUELLE = process.argv[2];
const AUS = process.argv[3] || '/tmp/cjfarbbild.json';
if (!QUELLE) { console.error('FEHLER: Messdatei fehlt'); process.exit(1); }
const schlaf = (ms) => new Promise((r) => setTimeout(r, ms));
const SHOP = process.env.SHOPIFY_SHOP;

const rr = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID,
    client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET),
    grant_type: 'client_credentials' }),
});
const tok = (await rr.json()).access_token;
if (!tok) { console.error('FEHLER: kein Shopify-Token'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b);
const T = await cjToken();
if (!T) { console.error('FEHLER: keine CJ-Marke'); process.exit(1); }

const LESEN = `query($h:String!){ productByHandle(handle:$h){ title status
  variants(first:60){ nodes{ id title sku image{ url } selectedOptions{ name value } } } } }`;

// Die Artikelnummer des Lieferanten steckt in der SKU der Variante. CJ kennt zwei Wege;
// der erste Treffer gewinnt, 1602001 heisst «so nicht gefunden», nicht «gibt es nicht».
async function cjProdukt(sku) {
  const roh = String(sku || '').replace(/^CJ-(?=.)/i, '');
  if (!roh) return null;
  const wege = /^\d{15,}/.test(roh) ? ['pid=' + roh.match(/^\d+/)[0]]
    : ['variantSku=' + encodeURIComponent(roh),
       'productSku=' + encodeURIComponent(roh.split('-')[0])];
  for (const w of [...new Set(wege)]) {
    for (let i = 0; i < 6; i += 1) {
      const r = await fetch(`https://developers.cjdropshipping.com/api2.0/v1/product/query?${w}`,
        { headers: { 'CJ-Access-Token': T } }).then((x) => x.json()).catch(() => ({ code: -1 }));
      await schlaf(1100);
      if ([1600200, 1600201, 1601000, -1].includes(r.code)) { await schlaf(900); continue; }
      if (r.data) return r.data;
      break;
    }
  }
  return null;
}

const faelle = JSON.parse(readFileSync(QUELLE, 'utf8'));
const liste = faelle.doppelt || faelle.luecken || faelle.faelle || faelle;
const aus = [];
for (const f of Array.isArray(liste) ? liste : []) {
  const h = f.handle || f.h;
  const p = (await q(LESEN, { h })).productByHandle;
  if (!p || p.status !== 'ACTIVE') continue;
  const farbe = (v) => (v.selectedOptions.find((o) => /farbe|color/i.test(o.name)) || {}).value;
  // Eine Farbe gilt als versorgt, sobald ihr Bild keiner anderen Farbe gehört.
  const proFarbe = new Map();
  for (const v of p.variants.nodes) {
    const c = farbe(v); if (!c) continue;
    if (!proFarbe.has(c)) proFarbe.set(c, { farbe: c, sku: v.sku, bild: v.image?.url || null });
  }
  const zaehler = new Map();
  for (const e of proFarbe.values()) if (e.bild) zaehler.set(e.bild, (zaehler.get(e.bild) || 0) + 1);
  const offen = [...proFarbe.values()].filter((e) => !e.bild || zaehler.get(e.bild) > 1);
  if (!offen.length) continue;

  const d = await cjProdukt(p.variants.nodes[0]?.sku);
  const cjv = (d?.variants || []).map((v) => ({ sku: v.variantSku, name: v.variantNameEn || v.variantKey, bild: v.variantImage }));
  aus.push({ handle: h, titel: p.title, offen, cj: cjv.filter((v) => v.bild) });
  console.log(`\n${h}\n  ${p.titel || p.title}`);
  for (const e of offen) console.log(`  OFFEN ${e.farbe}  sku=${e.sku}  ${e.bild ? 'teilt Bild' : 'kein Bild'}`);
  for (const v of cjv) if (v.bild) console.log(`  CJ  ${v.sku}  ${String(v.name).slice(0, 40)}  ${v.bild}`);
}
writeFileSync(AUS, JSON.stringify(aus, null, 1));
console.log(`\n${aus.length} Produkte mit offenen Farben, Vorschläge in ${AUS}. Jetzt ANSEHEN.`);
