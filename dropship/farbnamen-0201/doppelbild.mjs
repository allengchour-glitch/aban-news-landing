#!/usr/bin/env node
/**
 * Zwei Farben, ein Bild: wo zeigt der Shop zur falschen Ausführung das falsche Foto?
 *
 * NUR LESEN. Gefunden beim Durchsehen der dritten Charge: bei
 * `pedometer-sport-armbanduhr-911360` trägt die Ausführung «Grün» genau dieselbe Bild-URL
 * wie «Schwarz». Wer Grün wählt, sieht eine schwarze Uhr — dieselbe Klasse von Ärger wie
 * Erstattung #1046 («das Bild zeigt nicht, was geliefert wird»), nur ohne Bildurteil
 * auffindbar: die Bild-URLs sind Daten, kein Eindruck.
 *
 * 🚨 Abgrenzung, sonst misst man das Falsche:
 *   - ALLE Farben ohne Variantenbild      → nur ungepflegt, sehr häufig, kein Fehler
 *   - ALLE Farben mit DEMSELBEN Bild      → ebenso: es gibt schlicht nur ein Foto
 *   - einige Farben mit eigenem Bild, zwei teilen sich eines → DAS ist der Fehler
 * Nur der dritte Fall wird gezählt. Zwei Ausführungen mit gleichem Farbnamen (etwa
 * «Schwarz / S» und «Schwarz / M») teilen ihr Bild zu Recht und zählen nie.
 *
 * Aufruf: node dropship/farbnamen-0201/doppelbild.mjs [ziel.json]
 */
import { writeFileSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';

const AUS = process.argv[2] || '/tmp/doppelbild.json';
const schlaf = (ms) => new Promise((r) => setTimeout(r, ms));
const SHOP = process.env.SHOPIFY_SHOP;

const r = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET), grant_type: 'client_credentials' }),
});
const tok = (await r.json()).access_token;
if (!tok) { console.error('FEHLER: kein Shopify-Token'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b);

const lauf = (await q('{currentBulkOperation(type:QUERY){status}}')).currentBulkOperation;
if (lauf && ['CREATED', 'RUNNING'].includes(lauf.status)) {
  console.error('Es läuft schon eine Bulk-Abfrage — abwarten'); process.exit(1);
}

const inner = '{ products(query:"status:active") { edges { node { id handle title variants { edges { node { id selectedOptions { name value } image { url } } } } } } } }';
const m = (await q('mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}', { q: inner })).bulkOperationRunQuery;
if (m.userErrors?.length) { console.error(JSON.stringify(m.userErrors)); process.exit(1); }

let text = null; let objekte = 0;
for (let i = 0; i < 240; i += 1) {
  await schlaf(10000);
  const s = (await q('{currentBulkOperation(type:QUERY){status errorCode objectCount url}}')).currentBulkOperation;
  if (s.status === 'COMPLETED') { text = await (await fetch(s.url)).text(); objekte = Number(s.objectCount); break; }
  if (['FAILED', 'CANCELED', 'EXPIRED'].includes(s.status)) { console.error('Bulk', s.status, s.errorCode); process.exit(1); }
}
if (text === null) { console.error('Bulk-Abfrage dauert zu lange'); process.exit(1); }

const FARBFELD = /^(farbe|color|colour|couleur|farben)$/i;

// 🚨 Erste Fassung zählte «6-Khaki» und «7-Khaki» als zwei Farben und meldete Schuhe mit
// 100 «Farben» als Treffer: dort steckt die Grösse im Farbfeld, und alle Grössen einer Farbe
// teilen ihr Bild völlig zu Recht. Darum zählt nur, was restlos aus Farbwörtern besteht.
const FARBWORT = new Set(['schwarz', 'weiss', 'weiß', 'grau', 'silber', 'gold', 'rosegold', 'roségold', 'beige',
  'braun', 'rot', 'orange', 'gelb', 'grün', 'gruen', 'blau', 'violett', 'lila', 'pink', 'rosa', 'türkis',
  'tuerkis', 'khaki', 'bordeaux', 'marineblau', 'himmelblau', 'hellblau', 'dunkelblau', 'hellgrau',
  'dunkelgrau', 'hellgrün', 'dunkelgrün', 'hellrosa', 'dunkelrot', 'creme', 'elfenbein', 'bronze',
  'kupfer', 'transparent', 'schwarzweiss', 'altrosa', 'mint', 'koralle', 'lavendel', 'senf', 'oliv']);
// «Blau / Hellblau» oder «Schwarz-Gold» sind auch reine Farbangaben.
const reineFarbe = (w) => {
  const teile = String(w).toLowerCase().split(/[\s/+&,-]+/).filter(Boolean);
  return teile.length > 0 && teile.length <= 3 && teile.every((t) => FARBWORT.has(t));
};
// Die Datei-ID reicht; ?v=… und &width=… unterscheiden dasselbe Bild nur in der Anzeige.
const bildSchluessel = (u) => String(u || '').split('?')[0];

const produkte = new Map();
let varianten = 0;
for (const z of text.split('\n')) {
  if (!z) continue;
  let o; try { o = JSON.parse(z); } catch { continue; }
  if (o.handle) { produkte.set(o.id, { handle: o.handle, titel: o.title, v: [] }); continue; }
  if (!Object.prototype.hasOwnProperty.call(o, 'selectedOptions')) continue;
  varianten += 1;
  const p = produkte.get(o.__parentId);
  if (!p) continue;
  const f = (o.selectedOptions || []).find((s) => FARBFELD.test(s.name));
  const w = f ? String(f.value).trim() : '';
  p.v.push({ farbe: w && reineFarbe(w) ? w : null, bild: bildSchluessel(o.image?.url) });
}

const treffer = [];
let mitFarbe = 0; let ohneJedesBild = 0; let nurEinBild = 0;
for (const p of produkte.values()) {
  // Nur Produkte, bei denen JEDE Ausführung eine reine Farbe trägt: sobald eine nicht passt,
  // steckt im Farbfeld noch etwas anderes, und der Vergleich der Bilder wird unzuverlässig.
  if (p.v.some((v) => !v.farbe)) continue;
  const mit = p.v;
  const farben = new Set(mit.map((v) => v.farbe.toLowerCase()));
  if (farben.size < 2) continue;          // eine Farbe kann nichts verwechseln
  if (farben.size !== mit.length) continue; // derselbe Farbname zweimal: teilt sein Bild zu Recht
  mitFarbe += 1;
  const bilder = new Set(mit.map((v) => v.bild).filter(Boolean));
  if (bilder.size === 0) { ohneJedesBild += 1; continue; }   // ungepflegt, kein Fehler
  if (bilder.size === 1) { nurEinBild += 1; continue; }      // nur ein Foto vorhanden

  // Ab hier gibt es mehrere Fotos. Welches Bild trägt mehr als EINEN Farbnamen?
  const jeBild = new Map();
  for (const v of mit) {
    if (!v.bild) continue;
    if (!jeBild.has(v.bild)) jeBild.set(v.bild, new Set());
    jeBild.get(v.bild).add(v.farbe);
  }
  const geteilt = [...jeBild.entries()].filter(([, s]) => s.size > 1);
  const ohneBild = mit.filter((v) => !v.bild).map((v) => v.farbe);
  if (!geteilt.length && !ohneBild.length) continue;
  treffer.push({
    handle: p.handle,
    titel: p.titel,
    farben: farben.size,
    bilder: bilder.size,
    geteilt: geteilt.map(([b, s]) => ({ farben: [...s], bild: b })),
    ohneBild: [...new Set(ohneBild)],
  });
}

treffer.sort((a, b) => b.farben - a.farben);
const mitGeteilt = treffer.filter((t) => t.geteilt.length);
const nurLuecke = treffer.filter((t) => !t.geteilt.length);

const bericht = {
  gelesen: { produkte: produkte.size, varianten, objekte },
  vollstaendig: produkte.size + varianten === objekte,
  mitMehrerenFarben: mitFarbe,
  ohneJedesVariantenbild: ohneJedesBild,
  nurEinVariantenbild: nurEinBild,
  zweiFarbenEinBild: mitGeteilt.length,
  einzelneOhneBild: nurLuecke.length,
  beispiele: mitGeteilt.slice(0, 60),
  luecken: nurLuecke.slice(0, 60),
};
writeFileSync(AUS, JSON.stringify(bericht, null, 1));

console.log('=== Zwei Farben, ein Bild ===');
console.log(`Produkte: ${produkte.size} · Varianten: ${varianten} · vollständig: ${bericht.vollstaendig ? 'ja' : 'NEIN'}`);
console.log(`Mit mindestens zwei Farben: ${mitFarbe}`);
console.log(`  davon gar kein Variantenbild: ${ohneJedesBild}`);
console.log(`  davon nur ein einziges Bild:  ${nurEinBild}`);
console.log(`  🚨 mehrere Bilder, aber zwei Farben teilen eines: ${mitGeteilt.length}`);
console.log(`  mehrere Bilder, einzelne Farbe ganz ohne Bild:   ${nurLuecke.length}`);
for (const t of mitGeteilt.slice(0, 20)) {
  console.log(`  ✗ ${t.handle}  (${t.farben} Farben, ${t.bilder} Bilder)  ${t.geteilt.map((g) => g.farben.join(' = ')).join(' | ')}`);
}
console.log(`\nBericht: ${AUS}`);
