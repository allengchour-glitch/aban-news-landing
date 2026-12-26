#!/usr/bin/env node
/* LuxeStyle — cj_wache.mjs (26.12.2026)
 * Prüft täglich die wichtigsten CJ-Produkte: Ist die Ware bei CJ noch da, ist sie auf Lager, ist der Einkauf teurer geworden?
 * Wichtig = beworben (dropship/cj-wache/beworben.txt), in 90 Tagen verkauft, in 30 Tagen am meisten besucht.
 *
 * Schreibt NUR das private Shop-Metafeld luxestyle.cj_wache (Ergebnis und Preisbasis). Produkte, Preise und Bestände ändert sie nie.
 * Ausgewertet wird das Feld von der Claude-Sitzung. Im öffentlichen Protokoll stehen Zahlen, Handles und die Art des Befunds, keine Einkaufspreise.
 *
 * ENV: SHOPIFY_SHOP, SHOPIFY_CLIENT_ID, SHOPIFY_CLIENT_SECRET, CJ_EMAIL, CJ_API_KEY, [TROCKEN=1 schreibt nichts], [NUR=handle,handle],
 *      [BESUCHT=150], [CJ_PAUSE_MS=1050], [CJ_TOKEN_CACHE]
 * Exit 1 bei technischem Fehler (kein Zugang, mehr als ein Viertel nicht lesbar, Metafeld nicht geschrieben). Befunde sind kein Fehler.
 */
import { readFile } from 'node:fs/promises';
import { appendFileSync } from 'node:fs';
import { cjToken } from './lib/cj_token.mjs';
import { cjFetch, WEICHE_CODES } from './lib/cj_fetch.mjs';
import { shopifyGql } from './lib/shopify_gql.mjs';
import { shopifyClientSecret } from './lib/shopify_secret.mjs';
import { normalizeShopifyHost } from './lib/shopify_host.mjs';
import { abfrageWeg, bestandJeVid, einpassen, istCj, neuerStand, pruefe } from './lib/cj_wache.mjs';

const API = '2026-07', CJ = 'https://developers.cjdropshipping.com/api2.0/v1/', FELD = { namespace: 'luxestyle', key: 'cj_wache' };
const TROCKEN = /^(1|true|ja)$/i.test(process.env.TROCKEN || ''), BESUCHT = Math.min(300, Math.max(0, Number(process.env.BESUCHT ?? 150) || 0));
const NUR = (process.env.NUR || '').split(',').map((s) => s.trim()).filter(Boolean);
const PAUSE = Math.max(0, Number(process.env.CJ_PAUSE_MS ?? 1050) || 0);
const pause = (ms) => new Promise((r) => setTimeout(r, ms));

const SHOP = normalizeShopifyHost(process.env.SHOPIFY_SHOP || '');
async function shopToken() {
  const r = await fetch(`https://${SHOP}/admin/oauth/access_token`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: AbortSignal.timeout(30000),
    body: JSON.stringify({ client_id: (process.env.SHOPIFY_CLIENT_ID || '').trim(), client_secret: shopifyClientSecret(), grant_type: 'client_credentials' }) });
  const j = await r.json().catch(() => ({}));
  if (!j.access_token) throw new Error(`SHOPIFY_ZUGANG: HTTP ${r.status}`);
  return j.access_token;
}

async function wichtige(gql, heute) {
  const m = new Map(), plus = (h, w) => { if (h) m.set(h, new Set([...(m.get(h) || []), w])); };
  if (NUR.length) { for (const h of NUR) plus(h, 'gewählt'); return m; }
  const beworben = await readFile(new URL('../dropship/cj-wache/beworben.txt', import.meta.url), 'utf8').catch(() => '');
  for (const z of beworben.split('\n')) plus(z.replace(/#.*/, '').trim(), 'beworben');
  const seit = new Date(heute - 90 * 864e5).toISOString().slice(0, 10);
  for (let nach = null, weiter = true; weiter;) {
    const o = (await gql('query($a:String,$q:String){orders(first:40,after:$a,query:$q){pageInfo{hasNextPage endCursor} nodes{lineItems(first:15){nodes{product{handle}}}}}}', { a: nach, q: `created_at:>=${seit}` })).orders;
    for (const b of o.nodes) for (const l of b.lineItems.nodes) plus(l.product?.handle, 'verkauft');
    weiter = o.pageInfo.hasNextPage; nach = o.pageInfo.endCursor;
  }
  if (BESUCHT) {
    const q = `FROM sessions SHOW sessions WHERE human_or_bot_session = 'human' AND landing_page_path STARTS WITH '/products/' GROUP BY landing_page_path SINCE -30d UNTIL today ORDER BY sessions DESC LIMIT ${BESUCHT}`;
    const t = (await gql('query($q:String!){shopifyqlQuery(query:$q){tableData{rows} parseErrors}}', { q })).shopifyqlQuery;
    if (!t.tableData?.rows) console.log('::warning::Besuchszahlen nicht lesbar, prüfe nur beworbene und verkaufte Produkte');
    for (const z of t.tableData?.rows || []) { const h = String(z.landing_page_path ?? '').split('/products/')[1]?.split(/[?/#]/)[0]; try { plus(h && decodeURIComponent(h), 'besucht'); } catch { /* unlesbare Adresse */ } }
  }
  return m;
}

async function produkteLesen(gql, handles) {
  const alle = [];
  for (let i = 0; i < handles.length; i += 5) {
    const r = await gql('{' + handles.slice(i, i + 5).map((h, k) => `p${k}:productByHandle(handle:${JSON.stringify(h)}){handle status variants(first:60){nodes{id sku title price availableForSale inventoryItem{unitCost{amount}}}}}`).join(' ') + '}');
    for (const p of Object.values(r)) if (p?.status === 'ACTIVE') alle.push({ handle: p.handle, varianten: p.variants.nodes.map((v) => ({ id: v.id, sku: v.sku, titel: v.title, vk: Number(v.price), ek: Number(v.inventoryItem?.unitCost?.amount) || null, kaufbar: v.availableForSale })) });
  }
  return alle.filter((p) => p.varianten.some((v) => istCj(v.sku)));
}

async function main() {
  const heute = Date.now(), am = new Date(heute).toISOString();
  if (!SHOP) throw new Error('SHOPIFY_SHOP fehlt');
  const st = await shopToken(), gql = (q, v) => shopifyGql(SHOP, API, st, q, v, { versuche: 9, maxWarteMs: 20000 });
  const cj = await cjToken(); if (!cj) throw new Error('CJ_ZUGANG: keine Marke erhalten');
  let letzter = 0;
  const cjRuf = async (weg, opt = {}) => { const w = letzter + PAUSE - Date.now(); if (w > 0) await pause(w); letzter = Date.now(); return cjFetch(CJ + weg, { headers: { 'CJ-Access-Token': cj }, context: weg.split('?')[0], weicheCodes: WEICHE_CODES, ...opt }); };

  const gruende = await wichtige(gql, heute), produkte = await produkteLesen(gql, [...gruende.keys()]);
  const feld = (await gql('query($n:String!,$k:String!){shop{id metafield(namespace:$n,key:$k){value}}}', { n: FELD.namespace, k: FELD.key })).shop;
  let alt = null; try { alt = JSON.parse(feld.metafield?.value ?? 'null'); } catch { console.log('::warning::Alter Stand nicht lesbar, beginne neu'); }

  // Tagespunkte leer oder CJ dreimal hintereinander gestört: nicht weiter fragen, das Gelesene trotzdem sichern.
  const ergebnisse = []; let abbruch = '', stoerung = 0;
  for (const p of produkte) {
    const e = { handle: p.handle, warum: [...(gruende.get(p.handle) || [])] };
    try {
      if (abbruch) throw new Error(abbruch);
      const a = await cjRuf(abfrageWeg(p.varianten)), d = a?.data;
      const da = !!d?.pid;   // weiche Antwort (nicht gefunden, ausgelistet): keine Daten
      const lager = da ? bestandJeVid((await cjRuf(`product/stock/getInventoryByPid?pid=${encodeURIComponent(d.pid)}`, { erfolgOhneResult: true })).data) : new Map();
      Object.assign(e, pruefe(p, { gefunden: da, status: d?.status, varianten: d?.variants || [] }, lager, alt?.produkte?.[p.handle])); stoerung = 0;
    } catch (x) {
      e.fehler = String(x.message || x).replace(/https?:\S+/g, '').slice(0, 120);
      if (!abbruch && (/CJ_QUOTA/.test(e.fehler) || (/CJ_THROTTLED|CJ_NETZ/.test(e.fehler) && ++stoerung >= 3))) { abbruch = e.fehler; console.log('::warning::CJ antwortet nicht mehr, der Rest wird morgen geprüft: ' + abbruch); }
    }
    ergebnisse.push(e);
  }
  const stand = neuerStand(alt, ergebnisse, am), gekuerzt = einpassen(stand), text = JSON.stringify(stand);
  if (gekuerzt) console.log(`::warning::Zu viele Ausführungen, Preisvergleich für ${gekuerzt} selten besuchte Produkte weggelassen`);
  const zahl = (art) => stand.befunde.filter((b) => b.befunde.some((x) => x.art === art)).length;
  const zeilen = [`Geprüft: ${stand.geprueft} von ${produkte.length} · nicht lesbar: ${stand.nichtLesbar.length}`,
    `Ausverkauft: ${zahl('ausverkauft')} · teilweise: ${zahl('teilweise')} · bei CJ weg: ${zahl('weg')} · teurer: ${zahl('teurer')} · Marge zu klein: ${zahl('marge')}`,
    ...stand.befunde.map((b) => `- ${b.handle}: ${b.befunde.map((x) => `${x.art} (${x.wieviele} von ${x.von})`).join(', ')}`), ...stand.nichtLesbar.map((h) => `- ${h}: nicht lesbar`)];
  console.log(zeilen.join('\n'));
  if (process.env.GITHUB_STEP_SUMMARY) appendFileSync(process.env.GITHUB_STEP_SUMMARY, zeilen.join('\n') + '\n');
  if (TROCKEN) console.log(`Trockenlauf, nichts geschrieben (${text.length} Zeichen)`);
  else {
    const r = (await gql('mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){metafields{updatedAt} userErrors{message}}}', { m: [{ ownerId: feld.id, ...FELD, type: 'json', value: text }] })).metafieldsSet;
    if (r.userErrors.length) throw new Error('METAFELD: ' + r.userErrors.map((u) => u.message).join('; ').slice(0, 200));
    console.log(`Stand gespeichert (${text.length} Zeichen)`);
  }
  if (produkte.length && stand.nichtLesbar.length > produkte.length / 4) throw new Error('Zu viele Produkte nicht lesbar');
}
main().catch((e) => { console.error('::error::' + String(e.message || e).slice(0, 300)); process.exit(1); });
