#!/usr/bin/env node
/**
 * Haelt die Produktlisten in den Ratgebern aktuell («Passend dazu im Shop», deutsch und franzoesisch).
 *
 * WARUM (gemessen 27.12.2026): 172 Ratgeber trugen eine einmal erzeugte Liste. Sie war nach Titelwoertern
 * gebaut («Caps» empfahl eine Controller-Huelle, «Vatertag» ein Kinderset) und wurde nie gepflegt:
 * 37 Artikel daraus waren nicht mehr im Verkauf, Preise veraltet.
 *
 * WAS DER LAUF TUT: liest alle Ratgeber mit der Marke, prueft jeden Artikel der Liste (aktiv, kaufbar, kein
 * Sperr-Tag, passt zur Regel), ersetzt nur die untauglichen aus den zugeordneten Kategorien und schreibt
 * Name und Preis neu. Text ausserhalb der Marke wird nie angefasst.
 *
 *   node automation/ratgeber_listen.mjs                 Trockenlauf
 *   LIVE=1 node automation/ratgeber_listen.mjs          schreiben (hoechstens MAX=80 Ratgeber je Lauf)
 *   NEU=1 HANDLES=a,b …                                 Listen dieser Ratgeber von Grund auf neu waehlen
 *   TEIL=auto …                                         nur ein Siebtel: jeder Ratgeber kommt einmal pro Woche dran
 *
 * Im Zeitplan laeuft er taeglich mit TEIL=auto (neue-artikel.yml). Stopp: dropship/RATGEBER-LISTEN-FREI.txt loeschen,
 * dann nur noch Trockenlauf.
 *
 * Zuordnung Ratgeber -> Kategorien: dropship/ratgeber-listen/zuordnung.json. Ein Ratgeber ohne Eintrag
 * behaelt seine Liste, untaugliche Artikel fallen weg. Exit 0 = gut, 2 = Befund (Liste leer), 1 = Fehler.
 */
import fs from 'node:fs';
import { shopifyGql } from './lib/shopify_gql.mjs';
import { shopifyClientSecret } from './lib/shopify_secret.mjs';
import { leseBlock, waehle, baueBlock, ersetze, gleich, taugt, wochentag } from './lib/ratgeber_listen.mjs';

const API = '2025-10';
const FREI = fs.existsSync(new URL('../dropship/RATGEBER-LISTEN-FREI.txt', import.meta.url));
const LIVE = process.env.LIVE === '1' && FREI, NEU = process.env.NEU === '1';
const MAX = Number(process.env.MAX || 80);
const NUR = (process.env.HANDLES || '').split(',').map((s) => s.trim()).filter(Boolean);
const SHOP = process.env.SHOPIFY_SHOP || 'au3j0y-hq.myshopify.com';
const ZUORDNUNG = JSON.parse(fs.readFileSync(new URL('../dropship/ratgeber-listen/zuordnung.json', import.meta.url), 'utf8'));

async function token() {
  const id = (process.env.SHOPIFY_CLIENT_ID || '').trim();
  if (!id || !process.env.SHOPIFY_CLIENT_SECRET) throw new Error('SHOPIFY_CLIENT_ID und SHOPIFY_CLIENT_SECRET fehlen');
  const geheim = shopifyClientSecret();
  const r = await fetch(`https://${SHOP}/admin/oauth/access_token`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ client_id: id, client_secret: geheim, grant_type: 'client_credentials' }) });
  const j = await r.json().catch(() => ({}));
  if (!j.access_token) throw new Error(`Kein Zugang (HTTP ${r.status})`);
  return j.access_token;
}
let TOK = '';
const gql = (q, v) => shopifyGql(SHOP, API, TOK, q, v);

const FELDER = 'handle title status tags priceRangeV2{minVariantPrice{amount} maxVariantPrice{amount}} variants(first:15){nodes{availableForSale}} fr:translations(locale:"fr"){key value} r:metafield(namespace:"reviews",key:"rating"){value} n:metafield(namespace:"reviews",key:"rating_count"){value}';
const artikel = (p) => p && ({
  h: p.handle, t: p.title, fr: p.fr?.find((x) => x.key === 'title')?.value || '',
  a: Number(p.priceRangeV2.minVariantPrice.amount), b: Number(p.priceRangeV2.maxVariantPrice.amount),
  aktiv: p.status === 'ACTIVE', kaufbar: p.variants.nodes.some((v) => v.availableForSale), tags: p.tags,
  sterne: p.r ? Number(JSON.parse(p.r.value).value) : 0, anzahl: Number(p.n?.value || 0),
});

async function ratgeber() {
  const L = [];
  for (let c = null; ;) {
    const { a } = await gql('query($c:String){a:articles(first:40,after:$c){pageInfo{hasNextPage endCursor} nodes{id handle isPublished body}}}', { c });
    L.push(...a.nodes.filter((x) => x.isPublished && leseBlock(x.body)));
    if (!a.pageInfo.hasNextPage) return L;
    c = a.pageInfo.endCursor;
  }
}
async function produkte(handles) {
  const P = {};
  for (let i = 0; i < handles.length; i += 10) {
    const T = handles.slice(i, i + 10);
    const d = await gql(`query(${T.map((_, k) => `$h${k}:String!`).join(',')}){${T.map((_, k) => `p${k}:productByHandle(handle:$h${k}){${FELDER}}`).join(' ')}}`, Object.fromEntries(T.map((h, k) => [`h${k}`, h])));
    T.forEach((h, k) => { P[h] = artikel(d[`p${k}`]); });
  }
  return P;
}
const KAT = {};
async function kategorie(h) {
  if (h in KAT) return KAT[h];
  const { c } = await gql(`query($h:String!){c:collectionByHandle(handle:$h){title fr:translations(locale:"fr"){key value} products(first:60){nodes{${FELDER}}}}}`, { h });
  return (KAT[h] = c ? { h, t: c.title, fr: c.fr?.find((x) => x.key === 'title')?.value || '', p: c.products.nodes.map(artikel) } : null);
}

async function franzoesisch(id, L, link) {
  const { t } = await gql('query($i:ID!){t:translatableResource(resourceId:$i){translatableContent{key digest} translations(locale:"fr"){key value}}}', { i: id });
  const alt = t?.translations?.find((x) => x.key === 'body_html')?.value;
  if (!alt || !leseBlock(alt)) return false;
  const neu = ersetze(alt, baueBlock(L, link, 'fr'));
  if (gleich(alt, neu)) return false;
  const digest = t.translatableContent.find((x) => x.key === 'body_html')?.digest;
  const { r } = await gql('mutation($i:ID!,$t:[TranslationInput!]!){r:translationsRegister(resourceId:$i,translations:$t){userErrors{message}}}', { i: id, t: [{ locale: 'fr', key: 'body_html', value: neu, translatableContentDigest: digest }] });
  if (r.userErrors.length) throw new Error(`FR: ${JSON.stringify(r.userErrors)}`);
  return true;
}

async function main() {
  TOK = await token();
  let A = await ratgeber();
  const alle = A.length;
  if (process.env.LIVE === '1' && !FREI) console.log('Stopp-Schalter: dropship/RATGEBER-LISTEN-FREI.txt fehlt, nur Trockenlauf.');
  if (NUR.length) A = A.filter((x) => NUR.includes(x.handle));
  else if (process.env.TEIL === 'auto') A = A.filter((x) => wochentag(x.handle) === new Date().getUTCDay());
  const P = await produkte([...new Set(A.flatMap((x) => leseBlock(x.body).handles))]);
  const Z = { gleich: 0, geschrieben: 0, fr: 0, ersetzt: 0, leer: [], fehler: 0, offen: 0 };
  for (const x of A) {
    const regel = ZUORDNUNG[x.handle] || {}, hs = leseBlock(x.body).handles;
    const alt = NEU ? [] : hs.map((h) => P[h]).filter(Boolean);
    const gut = alt.filter((p) => taugt(p, regel, { neu: false }));
    const soll = Math.max(4, Math.min(hs.length, 6));
    const K = gut.length < Math.min(soll, regel.kategorien ? soll : 0) ? (await Promise.all((regel.kategorien || []).map(kategorie))).filter(Boolean) : [];
    const L = waehle(alt, K.map((k) => k.p), regel, soll);
    if (L.length < 2) { Z.leer.push(x.handle); continue; }
    const k0 = regel.kategorien?.[0] ? await kategorie(regel.kategorien[0]) : null;
    const link = k0 && { h: k0.h, t: regel.link?.de || k0.t, fr: regel.link?.fr || k0.fr };
    const neu = ersetze(x.body, baueBlock(L, link, 'de'));
    Z.ersetzt += L.filter((p) => !hs.includes(p.h)).length;
    const wechselt = !gleich(neu, x.body);
    if (!wechselt) Z.gleich++;
    if (!LIVE) { if (wechselt) { Z.offen++; console.log(`würde ändern: ${x.handle} | ${L.map((p) => p.t.slice(0, 32)).join(' ; ')}`); } continue; }
    if (Z.geschrieben >= MAX) { Z.offen += wechselt ? 1 : 0; continue; }
    try {
      if (wechselt) {
        const { r } = await gql('mutation($i:ID!,$a:ArticleUpdateInput!){r:articleUpdate(id:$i,article:$a){userErrors{message}}}', { i: x.id, a: { body: neu } });
        if (r.userErrors.length) throw new Error(JSON.stringify(r.userErrors));
        const { n } = await gql('query($i:ID!){n:article(id:$i){body}}', { i: x.id });
        if (leseBlock(n.body)?.handles.join() !== L.map((p) => p.h).join()) throw new Error('Rücklesen weicht ab');
        Z.geschrieben++;
      }
      if (await franzoesisch(x.id, L, link)) Z.fr++;
    } catch (e) { Z.fehler++; console.log(`FEHLER ${x.handle}: ${e.message.slice(0, 200)}`); }
  }
  console.log(`${LIVE ? 'LIVE' : 'Trockenlauf'}: ${alle} Ratgeber mit Liste, geprüft ${A.length} · unverändert ${Z.gleich} · ${LIVE ? `geschrieben ${Z.geschrieben} (französisch ${Z.fr})` : `würde ändern ${Z.offen}`} · neue Artikel ${Z.ersetzt} · ohne genug Artikel ${Z.leer.length}${Z.leer.length ? ` (${Z.leer.slice(0, 8).join(', ')})` : ''} · Fehler ${Z.fehler}${LIVE && Z.offen ? ` · offen für den nächsten Lauf ${Z.offen}` : ''}`);
  if (Z.fehler) process.exit(1);
  if (Z.leer.length) process.exit(2);
}
main().catch((e) => { console.error(`FEHLER: ${e.message}`); process.exit(1); });
