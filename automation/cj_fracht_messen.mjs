#!/usr/bin/env node
/* LuxeStyle — cj_fracht_messen.mjs (27.12.2026)
 * Fragt bei CJ die ECHTE Fracht China → Schweiz für einzelne Ausführungen ab und prüft, ob ein geplanter Preis sie trägt.
 *
 * Schreibt NUR das private Shop-Metafeld luxestyle.fracht_messung. Produkte, Preise und Bestände ändert es nie.
 * Im öffentlichen Protokoll stehen Handle, Gewicht, Urteil und das Verhältnis zum hinterlegten Einstand, keine Einkaufs- oder Frachtpreise.
 *
 * ENV: AUFTRAG=<Datei mit [{"v":"Variantennummer","preis":59.90}]>, SHOPIFY_SHOP, SHOPIFY_CLIENT_ID, SHOPIFY_CLIENT_SECRET, CJ_EMAIL, CJ_API_KEY,
 *      [RESERVE=3000 CJ-Punkte bleiben für andere Läufe], [MAX_TAGE=20], [CJ_PAUSE_MS=1200]
 * Exit 1 bei technischem Fehler oder wenn mehr als ein Viertel unbekannt bleibt.
 */
import { readFile } from 'node:fs/promises';
import { appendFileSync } from 'node:fs';
import { cjToken } from './lib/cj_token.mjs';
import { cjFetch, WEICHE_CODES } from './lib/cj_fetch.mjs';
import { CJ_BASE, USD_CHF, frachtFuerKosten, frachtHolen, punkteMerken } from './lib/cj_fracht.mjs';
import { shopifyGql } from './lib/shopify_gql.mjs';
import { shopifyClientSecret } from './lib/shopify_secret.mjs';
import { normalizeShopifyHost } from './lib/shopify_host.mjs';
import { abfrageWeg } from './lib/cj_wache.mjs';
import { auftragLesen, cjAusfuehrung, messgewichte, urteil } from './lib/fracht_messen.mjs';

const API = '2026-07', FELD = { namespace: 'luxestyle', key: 'fracht_messung' };
const RESERVE = Math.max(0, Number(process.env.RESERVE ?? 3000) || 0), MAX_TAGE = Number(process.env.MAX_TAGE ?? 20) || 20;
const PAUSE = Math.max(0, Number(process.env.CJ_PAUSE_MS ?? 1200) || 0), pause = (ms) => new Promise((r) => setTimeout(r, ms));
const SHOP = normalizeShopifyHost(process.env.SHOPIFY_SHOP || '');

async function shopToken() {
  const r = await fetch(`https://${SHOP}/admin/oauth/access_token`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: AbortSignal.timeout(30000),
    body: JSON.stringify({ client_id: (process.env.SHOPIFY_CLIENT_ID || '').trim(), client_secret: shopifyClientSecret(), grant_type: 'client_credentials' }) });
  const j = await r.json().catch(() => ({}));
  if (!j.access_token) throw new Error(`SHOPIFY_ZUGANG: HTTP ${r.status}`);
  return j.access_token;
}

async function main() {
  if (!SHOP) throw new Error('SHOPIFY_SHOP fehlt');
  const auftrag = auftragLesen(JSON.parse(await readFile(process.env.AUFTRAG || 'dropship/preise-2712/auftrag.json', 'utf8')));
  const st = await shopToken(), gql = (q, v) => shopifyGql(SHOP, API, st, q, v, { versuche: 9, maxWarteMs: 20000 });
  const plan = new Map(auftrag.map((x) => [x.v, x.preis])), je = new Map();
  for (let i = 0; i < auftrag.length; i += 50) {
    const n = (await gql('query($i:[ID!]!){nodes(ids:$i){... on ProductVariant{id sku title product{handle status} inventoryItem{unitCost{amount}}}}}',
      { i: auftrag.slice(i, i + 50).map((x) => 'gid://shopify/ProductVariant/' + x.v) })).nodes;
    for (const v of n) if (v) je.set(v.product.handle, [...(je.get(v.product.handle) || []), { v: v.id.split('/').pop(), sku: v.sku, titel: v.title, hinterlegt: Number(v.inventoryItem?.unitCost?.amount) || null }]);
  }
  const token = await cjToken(); if (!token) throw new Error('CJ_ZUGANG: keine Marke erhalten');
  const stand = {}, zeilen = []; let abbruch = '';
  for (const [handle, liste] of je) {
    try {
      if (abbruch) throw new Error(abbruch);
      const weg = abfrageWeg(liste); if (!weg) throw new Error('keine CJ-Nummer');
      const antwort = await cjFetch(`${CJ_BASE}/${weg}`, { headers: { 'CJ-Access-Token': token }, context: 'product/query', weicheCodes: WEICHE_CODES });
      punkteMerken(stand, antwort); await pause(PAUSE);
      const cj = antwort?.data?.variants || [];
      for (const z of liste) { const c = cjAusfuehrung(z.sku, cj); if (c) Object.assign(z, { vid: String(c.vid), wareUsd: Number(c.variantSellPrice) || null, gewichtG: Number(c.variantWeight) || null }); }
      const fracht = new Map();
      for (const [g, vid] of messgewichte(liste)) fracht.set(g, await frachtHolen({ vid, token, stand, reserve: RESERVE, pauseMs: PAUSE }));
      for (const z of liste) {
        const r = fracht.get(Number(z.gewichtG));
        const usd = r ? frachtFuerKosten(r, { maxTage: MAX_TAGE }) ?? frachtFuerKosten(r, { sensitivAlsAusweg: true }) : null;
        z.linie = r?.linien?.find((l) => l.preisUsd === usd); z.frachtUsd = usd; z.linien = r?.linien?.length ?? null;
        Object.assign(z, urteil({ preis: plan.get(z.v), wareUsd: z.wareUsd, frachtUsd: usd, kurs: USD_CHF, lieferbar: r ? (r.unbekannt ? undefined : r.lieferbar) : undefined, hinterlegt: z.hinterlegt }));
      }
    } catch (x) {
      const f = String(x.message || x).replace(/https?:\S+/g, '').slice(0, 120);
      if (/^CJ_(QUOTA|THROTTLED|RESERVE)/.test(f)) abbruch = f;
      for (const z of liste) if (!z.urteil) Object.assign(z, { urteil: 'unbekannt', fehler: f });
    }
    for (const z of liste) zeilen.push({ handle, preis: plan.get(z.v), ...z });
  }
  const zahl = {}; for (const z of zeilen) zahl[z.urteil] = (zahl[z.urteil] || 0) + 1;
  const text = JSON.stringify({ am: new Date().toISOString(), kurs: USD_CHF, maxTage: MAX_TAGE, zahl, zeilen });
  const feld = (await gql('query{shop{id}}')).shop;
  const s = (await gql('mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){metafields{updatedAt} userErrors{message}}}', { m: [{ ownerId: feld.id, ...FELD, type: 'json', value: text }] })).metafieldsSet;
  if (s.userErrors.length) throw new Error('METAFELD: ' + s.userErrors.map((u) => u.message).join('; ').slice(0, 200));
  const aus = [`Gemessen: ${zeilen.length} von ${auftrag.length} Ausführungen · ${Object.entries(zahl).map(([k, n]) => `${k} ${n}`).join(' · ')} · CJ-Punkte übrig: ${stand.remaining ?? '?'}`,
    ...zeilen.map((z) => `- ${z.handle} · ${z.titel} · ${z.gewichtG ?? '?'} g · ${z.urteil}${z.verhaeltnis ? ` · gemessen/hinterlegt ${z.verhaeltnis}` : ''}${z.linie ? ` · ${z.linie.tage ? z.linie.tage.min + '-' + z.linie.tage.max + ' Tage' : 'Laufzeit unbekannt'}` : ''}${z.fehler ? ` · ${z.fehler}` : ''}`)];
  console.log(aus.join('\n'));
  if (process.env.GITHUB_STEP_SUMMARY) appendFileSync(process.env.GITHUB_STEP_SUMMARY, aus.join('\n') + '\n');
  if (zeilen.length < auftrag.length || (zahl.unbekannt || 0) > auftrag.length / 4) throw new Error('Zu viele Ausführungen ohne Messung');
}
main().catch((e) => { console.error('::error::' + String(e.message || e).slice(0, 300)); process.exit(1); });
