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
import { seoTitel } from '../../automation/lib/seo_titel.mjs';
import { pruefe, aenderung, normalisiere } from './lib.mjs';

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

const FELDER = `id title status tags descriptionHtml seo{title description} options{name values}`;
const LESEN_HANDLE = `query($h:String!){productByHandle(handle:$h){${FELDER}}}`;
const LESEN_ID = `query($i:ID!){node(id:$i){... on Product{${FELDER}}}}`;

/** Liest ein Produkt über den Handle oder, wenn das zweite Codex-Paket nur eine Nummer liefert, über die id. */
async function lies({ handle, id }) {
  let p = null;
  if (handle) p = (await q(LESEN_HANDLE, { h: handle })).productByHandle;
  else if (id) p = (await q(LESEN_ID, { i: id.startsWith('gid://') ? id : `gid://shopify/Product/${id}` })).node;
  return p && p.id ? { ...p, optionen: p.options } : null;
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

const dateien = EINGABE.split(',').map(x => x.trim()).filter(Boolean);
const zeilen = dateien.flatMap(d => readFileSync(d, 'utf8').trim().split('\n').filter(Boolean).map(l => JSON.parse(l)));
console.log(`Eingabe ${dateien.length} Datei(en): ${zeilen.length} Zeilen${LIVE ? '' : ' (TROCKENLAUF)'}`);

const sicherung = [], abgelehnt = [], fragen = [];
let geprueft = 0, gleich = 0, geschrieben = 0, fehler = 0, uebersprungen = 0, ueberholt = 0;
// Namen, die nach dem Entwurf von Hand am Foto geschrieben wurden: der aeltere Entwurf ueberschreibt sie nicht.
const SEITHER = new Set(Object.keys(JSON.parse(readFileSync(new URL('./seither-geaendert.json', import.meta.url), 'utf8'))));

for (const roh of zeilen.slice(0, GRENZE)) {
  const e = normalisiere(roh, seoTitel);
  if (e.ueberspringen) { uebersprungen++; continue; }
  if (SEITHER.has(String(e.id).split('/').pop())) { ueberholt++; continue; }
  const name = e.handle || e.id;
  for (const m of e.melden || []) fragen.push(`${name}: ${Array.isArray(m) ? m.join(' — ') : m}`);
  let p;
  try { p = await lies(e); } catch (x) { fehler++; abgelehnt.push(`${name}: nicht lesbar (${x.message.slice(0, 60)})`); continue; }
  const pr = pruefe(e, p, { verboten: VERBOTEN });
  if (!pr.ok) { abgelehnt.push(`${name}: ${pr.gruende.join(' | ')}`); continue; }
  geprueft++;
  const felder = aenderung(e, p);
  if (!Object.keys(felder).length) { gleich++; continue; }
  console.log(`   ${name}`);
  console.log(`     alt: «${p.title}»`);
  console.log(`     neu: «${e.titel}»${felder.seo ? ' + SEO' : ''}`);
  if (!LIVE) continue;
  sicherung.push({ handle: e.handle || name, id: p.id, title: p.title, seo: p.seo });
  writeFileSync(SICHERUNG, JSON.stringify(sicherung, null, 1));
  const u = (await q(`mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}`, { i: { id: p.id, ...felder } })).productUpdate;
  if (u.userErrors.length) { fehler++; abgelehnt.push(`${name}: ${JSON.stringify(u.userErrors)}`); continue; }
  const frisch = await lies(e);
  const offen = aenderung(e, frisch);
  if (Object.keys(offen).length) { fehler++; abgelehnt.push(`${name}: nach dem Schreiben weiter abweichend (${Object.keys(offen).join(', ')})`); continue; }
  geschrieben++;
}

console.log(`\nGeprüft und frei: ${geprueft} · schon im Soll: ${gleich} · geschrieben: ${geschrieben} · Fehler: ${fehler} · abgelehnt: ${abgelehnt.length} · keine Textzeile: ${uebersprungen} · seither von Hand benannt: ${ueberholt}`);
if (abgelehnt.length) { console.log('\nAbgelehnt:'); for (const a of abgelehnt.slice(0, 80)) console.log(`   ✗ ${a}`); }
if (fragen.length) { console.log(`\nKlärungsfragen von Codex (${fragen.length}), erste 40 — sie ändern nichts:`); for (const f of fragen.slice(0, 40)) console.log(`   ? ${f}`); }
if (LIVE && sicherung.length) console.log(`\nSicherung: ${SICHERUNG} (Rücknahme: ZURUECK=1 LIVE=1 SICHERUNG=${SICHERUNG})`);
if (fehler) process.exitCode = 3;
