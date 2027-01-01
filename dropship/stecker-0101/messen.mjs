/**
 * NUR LESEN. Misst für Produkte mit Steckerbefund, welche Ausführungen CJ führt und ob darunter
 * eine europäische ist. Schreibt nichts in den Shop und nichts zu CJ.
 *
 * Hintergrund: ChatGPT meldete bei 28 aktiven Produkten einen Fremdstecker. Bei elf davon ist er
 * am eigenen Produktbild bestätigt (dropship/bilder-0101/README.md), bei dreien war die Meldung
 * falsch. Ob die Schweiz wirklich ein US-Gerät bekommt, entscheidet aber nicht das Bild, sondern
 * was der Lieferant liefert — darum diese Messung.
 *
 * Erkennung: automation/lib/stecker_cj.mjs am CJ-VARIANTENSCHLÜSSEL (nicht am Shop-Text).
 * Ausgabe: dropship/stecker-0101/messung.json + lesbares Protokoll.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';
import { cjToken } from '../../automation/lib/cj_token.mjs';
import { cjFetch, WEICHE_CODES } from '../../automation/lib/cj_fetch.mjs';
import { steckerUrteil } from '../../automation/lib/stecker_cj.mjs';
import { istCj, cjNummer, istPid } from '../../automation/lib/cj_wache.mjs';

const ZIELE = JSON.parse(readFileSync(process.env.ZIELE || new URL('./ziele.json', import.meta.url), 'utf8'));

// Eine nackte Zahl ist für Shopify keine Kennung: sie braucht das Präfix.
export function kennung(z) {
  const t = String(z ?? '').trim();
  if (!t) throw new Error('leere Produktkennung in der Zielliste');
  if (t.startsWith('gid://shopify/Product/')) return t;
  if (/^\d+$/.test(t)) return `gid://shopify/Product/${t}`;
  throw new Error(`Produktkennung nicht lesbar: ${t}`);
}
const AUS = process.env.AUSGABE || new URL('./messung.json', import.meta.url).pathname;
const CJ = 'https://developers.cjdropshipping.com/api2.0/v1/';
const PAUSE = 1200;
const pause = (ms) => new Promise((r) => setTimeout(r, ms));

const SHOP = process.env.SHOPIFY_SHOP;
const r0 = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET), grant_type: 'client_credentials' }),
});
const tok = (await r0.json()).access_token;
if (!tok) { console.error('Kein Shopify-Token'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b, { maxWarteMs: 20000 });

const cj = await cjToken();
if (!cj) { console.error('Kein CJ-Token'); process.exit(1); }
let letzter = 0;
const cjRuf = async (weg) => {
  const w = letzter + PAUSE - Date.now(); if (w > 0) await pause(w);
  letzter = Date.now();
  return cjFetch(CJ + weg, { headers: { 'CJ-Access-Token': cj }, context: weg.split('?')[0], weicheCodes: WEICHE_CODES });
};

const LESEN = `query($id:ID!){node(id:$id){... on Product{
  id title handle status
  options{name values}
  variants(first:40){nodes{id title sku availableForSale}}
}}}`;

const aus = [];
for (const roh of ZIELE) {
  const id = kennung(roh);
  const p = (await q(LESEN, { id })).node;
  if (!p) { console.error(`✗ ${id} nicht gefunden`); continue; }
  const vs = (p.variants?.nodes || []).map((v) => ({ id: v.id, sku: v.sku || '', titel: v.title, kaufbar: v.availableForSale }));
  const weg = (() => { const v = vs.find((x) => istCj(x.sku)); if (!v) return null;
    const s = cjNummer(v.sku); return istPid(s) ? `product/query?pid=${encodeURIComponent(s)}` : `product/query?variantSku=${encodeURIComponent(s)}`; })();

  const zeile = { id: p.id, handle: p.handle, titel: p.title, status: p.status,
    optionen: (p.options || []).map((o) => `${o.name}: ${o.values.join(' | ')}`),
    shop_varianten: vs.map((v) => `${v.titel} [${v.sku}]${v.kaufbar ? '' : ' (nicht kaufbar)'}`),
    cj: null, cj_schluessel: [], urteil: null, eu_vorhanden: null, hinweis: '' };

  if (!weg) { zeile.hinweis = 'keine CJ-Ausführungsnummer im Shop — nicht messbar'; aus.push(zeile); continue; }
  let a; try { a = await cjRuf(weg); } catch (e) { zeile.hinweis = `CJ-Abfrage gescheitert: ${e.message}`; aus.push(zeile); continue; }
  const d = a?.data;
  if (!d) { zeile.hinweis = `CJ kennt das Produkt nicht (${a?.message || 'ohne Angabe'})`; aus.push(zeile); continue; }

  const cjVs = d.variants || [];
  zeile.cj = { name: d.productNameEn || d.productName || '', varianten: cjVs.length };
  zeile.cj_schluessel = cjVs.map((v) => `${v.variantKey || '—'} [${v.variantSku || ''}]`);
  const karte = Object.fromEntries(cjVs.map((v) => [v.variantSku, String(v.variantKey || '')]));
  const u = steckerUrteil(vs.map((v) => ({ id: v.id, sku: cjNummer(v.sku) })), karte);
  zeile.urteil = { fremd: u.fremd, euro: u.euro, unbekannt: u.unbekannt, grund: u.grund };
  zeile.eu_vorhanden = cjVs.some((v) => /\b(eu|eur|european)\b/i.test(String(v.variantKey || '')));
  aus.push(zeile);
  console.log(`\n-- ${p.title}`);
  console.log(`   Shop: ${zeile.shop_varianten.join(' · ')}`);
  console.log(`   CJ (${cjVs.length}): ${zeile.cj_schluessel.slice(0, 12).join(' · ')}${cjVs.length > 12 ? ' …' : ''}`);
  console.log(`   Fremdstecker im Shop: ${u.fremd} · europäisch: ${u.euro} · unklar: ${u.unbekannt} · CJ führt EU-Ausführung: ${zeile.eu_vorhanden ? 'JA' : 'nein'}`);
}
writeFileSync(AUS, JSON.stringify(aus, null, 1));

const messbar = aus.filter((z) => z.cj);
console.log(`\n═══ ${aus.length} Produkte, ${messbar.length} bei CJ lesbar ═══`);
console.log(`Mit EU-Ausführung bei CJ: ${messbar.filter((z) => z.eu_vorhanden).length}`);
console.log(`Fremdstecker-Variante im Shop: ${messbar.filter((z) => z.urteil.fremd > 0).length}`);
for (const z of aus.filter((z) => z.hinweis)) console.log(`  ? ${z.titel}: ${z.hinweis}`);
