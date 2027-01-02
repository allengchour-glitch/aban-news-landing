#!/usr/bin/env node
/**
 * Prüft VOR einer Titeländerung, ob ein Produkt dadurch aus einer Kategorie fällt.
 *
 * 🚨 WARUM: Am 27.12.2026 flog ein «Trägertop» aus der Kategorie «Tops», weil deren Regel nur
 * das Wort «Cami» kannte. Automatische Shopify-Sammlungen fangen Produkte über Regeln auf
 * TITLE, TAG, TYPE und VENDOR — ein neuer Titel kann eine davon brechen.
 *
 * 🚨 ERSTER EIGENER FEHLER (2.1.2027): Ein Prüfer, der jede Regel EINZELN bewertet, meldet
 * Phantome. `damen-uhren` hat `TITLE CONTAINS "Damen"`, aber UND-verknüpft mit
 * `TYPE EQUALS "Uhren"`. «Sandalen für Damen» landet dort nie. Mein erster Lauf meldete vier
 * solcher Geister. Darum wertet dieser Prüfer `appliedDisjunctively` aus und kennt Typ und
 * Tags des echten Produkts.
 *
 * Nur lesend. Aufruf:
 *   node dropship/titel-deutsch-0201/kategorie_pruefen.mjs plan.json
 */
import { readFileSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';

const PLAN = process.argv[2] || 'dropship/titel-deutsch-0201/plan.json';
const SHOP = process.env.SHOPIFY_SHOP;
const schlaf = (ms) => new Promise((r) => setTimeout(r, ms));

const rr = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET), grant_type: 'client_credentials' }),
});
const tok = (await rr.json()).access_token;
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b);

/** Wertet EINE Regel gegen ein Produkt aus. Unbekannte Spalten gelten als unveraendert erfuellt. */
function regel(r, p, titel) {
  const c = String(r.condition).toLowerCase();
  let wert;
  if (r.column === 'TITLE') wert = titel.toLowerCase();
  else if (r.column === 'TYPE') wert = String(p.productType || '').toLowerCase();
  else if (r.column === 'VENDOR') wert = String(p.vendor || '').toLowerCase();
  else if (r.column === 'TAG') return (p.tags || []).some((t) => String(t).toLowerCase() === c);
  else return null;                                   // Preis, Bestand, … : hier nicht bewertbar
  switch (r.relation) {
    case 'CONTAINS': return wert.includes(c);
    case 'NOT_CONTAINS': return !wert.includes(c);
    case 'STARTS_WITH': return wert.startsWith(c);
    case 'ENDS_WITH': return wert.endsWith(c);
    case 'EQUALS': return wert === c;
    case 'NOT_EQUALS': return wert !== c;
    default: return null;
  }
}

/** Wertet die ganze Sammlung aus. null = nicht entscheidbar (eine Regel ist uns unbekannt). */
function trifft(rs, p, titel) {
  const w = rs.rules.map((r) => regel(r, p, titel));
  if (rs.appliedDisjunctively) {
    if (w.some((x) => x === true)) return true;
    return w.some((x) => x === null) ? null : false;
  }
  if (w.some((x) => x === false)) return false;
  return w.some((x) => x === null) ? null : true;
}

const KOL = `query($c:String){ collections(first:250, after:$c){ pageInfo{hasNextPage endCursor}
  nodes{ handle title ruleSet{ appliedDisjunctively rules{ column relation condition } } } } }`;
let c = null; const kol = [];
for (;;) {
  const r = (await q(KOL, { c })).collections;
  kol.push(...r.nodes.filter((k) => k.ruleSet?.rules?.length));
  if (!r.pageInfo.hasNextPage) break;
  c = r.pageInfo.endCursor;
}

const PROD = `query($h:String!){ productByHandle(handle:$h){ id title productType vendor tags } }`;
const plan = JSON.parse(readFileSync(PLAN, 'utf8'));
let verluste = 0; let zugaenge = 0;
for (const e of plan) {
  const p = (await q(PROD, { h: e.handle })).productByHandle;
  if (!p) { console.log(`?  ${e.handle}: nicht gefunden`); continue; }
  if (p.title !== e.alt) { console.log(`⚠  ${e.handle}: heisst inzwischen «${p.title}» statt «${e.alt}» — übersprungen`); continue; }
  for (const k of kol) {
    const a = trifft(k.ruleSet, p, e.alt);
    const n = trifft(k.ruleSet, p, e.neu);
    if (a === true && n === false) { verluste += 1; console.log(`⚠ VERLIERT ${k.handle}\n    «${e.alt}»`); }
    if (a === false && n === true) { zugaenge += 1; console.log(`+ NEU in ${k.handle}\n    «${e.neu}»`); }
  }
  await schlaf(200);
}
console.log(`\nGeprüft: ${plan.length} Titel gegen ${kol.length} automatische Kategorien`);
console.log(`Verluste: ${verluste} · Neuzugänge: ${zugaenge}`);
if (verluste) process.exit(1);
