#!/usr/bin/env node
/**
 * Übernimmt Codex-Textentwürfe (NUR Titel und SEO-Felder) nach Shopify — jede Zeile einzeln geprüft.
 *
 * TROCKENLAUF IST VORGABE. `LIVE=1` schreibt. `ZURUECK=1 LIVE=1 SICHERUNG=<datei>` setzt zurück.
 * Aufruf: [LIVE=1] node dropship/codex-uebernahme-0101/apply.mjs [EINGABE=…jsonl] [GRENZE=200] [SICHERUNG=…json]
 *
 * Geprüft wird gegen den ECHTEN Produktstand, nicht gegen Codex' Angaben: Status, Behauptungen
 * im Titel (Material, «wasserdicht», «Bluetooth» …) müssen in Titel, Text, Tags oder Optionen
 * belegt sein, Längen, Schweizer Schreibweise, und die Lieferzeit muss zum Lager passen.
 * Ein Entwurf mit einem einzigen Befund wird übersprungen, nicht halb gesetzt.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';
import { VERBOTEN } from '../../automation/lib/fakten_block.mjs';
import { pruefe, aenderung } from './lib.mjs';

const LIVE = process.env.LIVE === '1';
const ZURUECK = process.env.ZURUECK === '1';
const EINGABE = process.env.EINGABE || 'dropship/codex-uebernahme-0101/aus_mode.jsonl';
const GRENZE = Number(process.env.GRENZE || 200);
const SICHERUNG = process.env.SICHERUNG || '/tmp/codex-uebernahme-sicherung.json';

const SHOP = process.env.SHOPIFY_SHOP;
if (!SHOP || !process.env.SHOPIFY_CLIENT_ID) { console.error('Zugang fehlt (SHOPIFY_SHOP/CLIENT_ID).'); process.exit(2); }
const CS = shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET);
const r = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: CS, grant_type: 'client_credentials' }),
});
const tok = (await r.json()).access_token;
if (!tok) { console.error('Kein Token — Zugang abgelaufen?'); process.exit(2); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b);

const LESEN = `query($h:String!){productByHandle(handle:$h){id title status tags descriptionHtml
  seo{title description} options{name values}}}`;

async function lies(handle) {
  const p = (await q(LESEN, { h: handle })).productByHandle;
  return p ? { ...p, optionen: p.options } : null;
}

if (ZURUECK) {
  const alt = JSON.parse(readFileSync(SICHERUNG, 'utf8'));
  console.log(`Rücknahme aus ${SICHERUNG}: ${alt.length} Produkte`);
  let zurueck = 0;
  for (const a of alt) {
    if (!LIVE) { console.log(`   [Trockenlauf] ${a.handle} → «${a.title}»`); continue; }
    const u = (await q(`mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}`,
      { i: { id: a.id, title: a.title, seo: { title: a.seo?.title || '', description: a.seo?.description || '' } } })).productUpdate;
    if (u.userErrors.length) { console.log(`   ✗ ${a.handle}: ${JSON.stringify(u.userErrors)}`); continue; }
    zurueck++;
  }
  console.log(LIVE ? `Zurückgesetzt: ${zurueck} von ${alt.length}` : 'Nichts geschrieben (Trockenlauf).');
  process.exit(0);
}

const zeilen = readFileSync(EINGABE, 'utf8').trim().split('\n').filter(Boolean).map(l => JSON.parse(l));
console.log(`Eingabe ${EINGABE}: ${zeilen.length} Entwürfe${LIVE ? '' : ' (TROCKENLAUF)'}`);

const sicherung = [], abgelehnt = [];
let geprueft = 0, gleich = 0, geschrieben = 0, fehler = 0;

for (const e of zeilen.slice(0, GRENZE)) {
  let p;
  try { p = await lies(e.handle); } catch (x) { fehler++; abgelehnt.push(`${e.handle}: nicht lesbar (${x.message.slice(0, 60)})`); continue; }
  const pr = pruefe(e, p, { verboten: VERBOTEN });
  if (!pr.ok) { abgelehnt.push(`${e.handle}: ${pr.gruende.join(' | ')}`); continue; }
  geprueft++;
  const felder = aenderung(e, p);
  if (!Object.keys(felder).length) { gleich++; continue; }
  console.log(`   ${e.handle}`);
  console.log(`     alt: «${p.title}»`);
  console.log(`     neu: «${e.titel}»${felder.seo ? ' + SEO' : ''}`);
  if (!LIVE) continue;
  sicherung.push({ handle: e.handle, id: p.id, title: p.title, seo: p.seo });
  writeFileSync(SICHERUNG, JSON.stringify(sicherung, null, 1));
  const u = (await q(`mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}`, { i: { id: p.id, ...felder } })).productUpdate;
  if (u.userErrors.length) { fehler++; abgelehnt.push(`${e.handle}: ${JSON.stringify(u.userErrors)}`); continue; }
  const frisch = await lies(e.handle);
  const offen = aenderung(e, frisch);
  if (Object.keys(offen).length) { fehler++; abgelehnt.push(`${e.handle}: nach dem Schreiben weiter abweichend (${Object.keys(offen).join(', ')})`); continue; }
  geschrieben++;
}

console.log(`\nGeprüft und frei: ${geprueft} · schon im Soll: ${gleich} · geschrieben: ${geschrieben} · Fehler: ${fehler} · abgelehnt: ${abgelehnt.length}`);
if (abgelehnt.length) { console.log('\nAbgelehnt:'); for (const a of abgelehnt.slice(0, 60)) console.log(`   ✗ ${a}`); }
if (LIVE && sicherung.length) console.log(`\nSicherung: ${SICHERUNG} (Rücknahme: ZURUECK=1 LIVE=1 SICHERUNG=${SICHERUNG})`);
if (fehler) process.exitCode = 3;
