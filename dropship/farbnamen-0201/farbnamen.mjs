#!/usr/bin/env node
/**
 * Farbnamen, die nur einen Akzent meinen.
 *
 * Hintergrund: Bestellung #1046 wurde erstattet, weil «Schwarz» beim Mini-Beamer nur den
 * Zierrahmen meinte — das Gerät ist weiss. Dasselbe beim Bluetooth-Lautsprecher («Gold» =
 * gelber Leuchtring an einem schwarzen Gerät). Siehe dropship/farbnamen-0201/README.md.
 *
 * 🚨 Das Urteil gehört ans Bild, nicht an eine Wortliste. Darum zwei getrennte Schritte:
 *   holen   — Kandidaten samt Variantenbild-Adressen ausgeben, zum Ansehen
 *   pruefen — Plan gegen den Ist-Stand halten, nichts schreiben
 *   schreiben / zurueck — Optionswerte setzen bzw. zurücksetzen
 *
 * Aufruf:
 *   node dropship/farbnamen-0201/farbnamen.mjs holen [ab] [anzahl]
 *   node dropship/farbnamen-0201/farbnamen.mjs pruefen|schreiben|zurueck <plan.json>
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';

const MODUS = process.argv[2] || 'holen';
const SHOP = process.env.SHOPIFY_SHOP;

const rr = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET), grant_type: 'client_credentials' }),
});
const tok = (await rr.json()).access_token;
if (!tok) { console.error('FEHLER: kein Shopify-Token'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b);

const LESEN = `query($h:String!){ productByHandle(handle:$h){ id title status
  options{ id name optionValues{ id name } }
  variants(first:30){ nodes{ title image{ url } } } } }`;

if (MODUS === 'holen') {
  // Geräte sind betroffen, nicht Kleidung: ein Kleid in «Schwarz» ist schwarz.
  const GERAET = /(smartwatch|speaker|lautsprecher|projektor|beamer|lampe|leuchte|kopfh(ö|o)rer|headset|earbuds|ventilator|staubsauger|rasierer|zahnb(ü|u)rste|kamera|drucker|maus|tastatur|ladeger|powerbank|luftbefeuchter|diffuser|wecker|waage|massage|uhr)/i;
  const quelle = process.env.KANDIDATEN || '/tmp/farben.json';
  const d = JSON.parse(readFileSync(quelle, 'utf8'));
  const ab = Number(process.argv[3] || 0);
  const anzahl = Number(process.argv[4] || 12);
  const kand = d.kandidaten.filter((k) => GERAET.test(k.titel)).slice(ab, ab + anzahl);
  const out = [];
  for (const k of kand) {
    const p = (await q(LESEN, { h: k.handle })).productByHandle;
    if (!p || p.status !== 'ACTIVE') continue;
    out.push({ handle: k.handle, titel: p.title, werte: k.werte, v: p.variants.nodes.filter((v) => v.image).map((v) => ({ t: v.title, u: v.image.url })) });
  }
  writeFileSync('/tmp/farbnamen_kandidaten.json', JSON.stringify(out, null, 1));
  let n = 0;
  for (const p of out) {
    console.log(`\n${p.handle}`);
    console.log(`  ${p.titel}`);
    console.log(`  Werte: ${p.werte.join(' / ')}`);
    for (const v of p.v) { n += 1; console.log(`${n}|${v.u}|${v.t}`); }
  }
  console.log(`\n${out.length} Produkte, ${n} Variantenbilder. Jetzt ANSEHEN, dann einen Plan schreiben.`);
  process.exit(0);
}

const planPfad = process.argv[3];
if (!planPfad) { console.error('FEHLER: Plandatei fehlt'); process.exit(1); }
const plan = JSON.parse(readFileSync(planPfad, 'utf8'));
let geaendert = 0; let schonGut = 0; let fehler = 0;

for (const e of plan.umbenennen || []) {
  const p = (await q(LESEN, { h: e.handle })).productByHandle;
  if (!p) { console.log(`✗ ${e.handle}: NICHT GEFUNDEN`); fehler += 1; continue; }
  const opt = p.options.find((o) => o.name === (e.option || 'Farbe'));
  if (!opt) { console.log(`✗ ${e.handle}: Option «${e.option || 'Farbe'}» fehlt`); fehler += 1; continue; }
  const karte = MODUS === 'zurueck'
    ? Object.fromEntries(Object.entries(e.werte).map(([a, b]) => [b, a]))
    : e.werte;
  const ziel = opt.optionValues.filter((v) => karte[v.name]).map((v) => ({ id: v.id, name: karte[v.name] }));
  if (!ziel.length) { console.log(`✓ ${e.handle}: schon im Soll (${opt.optionValues.map((v) => v.name).join(' / ')})`); schonGut += 1; continue; }
  if (ziel.length !== opt.optionValues.length) {
    // Teiltreffer sind verdächtig: jemand hat die Auswahl inzwischen geändert.
    console.log(`✗ ${e.handle}: nur ${ziel.length} von ${opt.optionValues.length} Werten passen zum Plan — ABBRUCH für dieses Produkt`);
    console.log(`   ist: ${opt.optionValues.map((v) => v.name).join(' / ')}`);
    fehler += 1; continue;
  }
  if (MODUS === 'pruefen') { console.log(`→ ${e.handle}: ${opt.optionValues.map((v) => v.name).join(' / ')}  ⇒  ${ziel.map((v) => v.name).join(' / ')}`); geaendert += 1; continue; }
  const r = await q(`mutation($pid:ID!,$option:OptionUpdateInput!,$values:[OptionValueUpdateInput!]){
    productOptionUpdate(productId:$pid, option:$option, optionValuesToUpdate:$values){ userErrors{ field message code } } }`,
    { pid: p.id, option: { id: opt.id }, values: ziel });
  const ue = r?.productOptionUpdate?.userErrors || [];
  if (ue.length) { console.log(`✗ ${e.handle}: ${JSON.stringify(ue)}`); fehler += 1; continue; }
  await new Promise((x) => setTimeout(x, 2500));
  const nach = (await q(LESEN, { h: e.handle })).productByHandle;
  const ist = nach.options.find((o) => o.id === opt.id).optionValues.map((v) => v.name);
  const soll = ziel.map((v) => v.name);
  const gleich = soll.every((s) => ist.includes(s));
  console.log(`${gleich ? '✓' : '✗'} ${e.handle}: ${ist.join(' / ')}${gleich ? '' : '  ← NICHT wie geplant'}`);
  if (gleich) geaendert += 1; else fehler += 1;
}
console.log(`\n${MODUS}: geändert ${geaendert} · schon im Soll ${schonGut} · Fehler ${fehler}`);
process.exit(fehler ? 1 : 0);
