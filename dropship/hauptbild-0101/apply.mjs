/**
 * Hauptbild vorziehen 1.1.2027 — bei Produkten, die Google wegen Werbetext im Bild sperrt
 * (image_unwanted_overlays), ein sauberes Foto auf Position 1 schieben.
 *
 * Google nimmt als `image_link` das ERSTE Bild. Es wird NICHTS gelöscht: Variantenbilder
 * und Galerie bleiben vollständig, nur die Reihenfolge ändert sich.
 *
 * TROCKENLAUF IST VORGABE. LIVE=1 schreibt, ZURUECK=1 LIVE=1 stellt die alte Reihenfolge her.
 * Der Lauf geht nur über GitHub Actions: Claudes Shopify-Connector ist abgemeldet.
 * Jede Änderung wird FRISCH ZURÜCKGELESEN. Vorher-Reihenfolge je Produkt in SICHERUNG.
 */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';
import { kennungen, zug, nachPruefen, zugZurueck } from './lib.mjs';

const LIVE = process.env.LIVE === '1';
const ZURUECK = process.env.ZURUECK === '1';
const PLAN = JSON.parse(readFileSync(process.env.PLAN || new URL('./plan.json', import.meta.url), 'utf8'));
const SICHERUNG = process.env.SICHERUNG || new URL('./sicherung.json', import.meta.url).pathname;

const SHOP = process.env.SHOPIFY_SHOP;
const r0 = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET), grant_type: 'client_credentials' }),
});
const tok = (await r0.json()).access_token;
if (!tok) { console.error('Kein Shopify-Token — Zugangsdaten prüfen'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b, { maxWarteMs: 20000 });
const fehlerRaus = (e, was) => { if (e?.length) { console.error(`   ✗ ${was}: ${JSON.stringify(e)}`); process.exitCode = 3; return true; } return false; };

let sich = existsSync(SICHERUNG) ? JSON.parse(readFileSync(SICHERUNG, 'utf8')) : {};
const merken = (k, v) => { if (!(k in sich)) { sich[k] = v; writeFileSync(SICHERUNG, JSON.stringify(sich, null, 1)); } };

const LESEN = `query($id:ID!){node(id:$id){... on Product{
  id title status
  media(first:50){nodes{... on MediaImage{id image{url}}}}
}}}`;
const SCHIEBEN = `mutation($id:ID!,$moves:[MoveInput!]!){productReorderMedia(id:$id,moves:$moves){
  job{id} mediaUserErrors{field message}}}`;

const lesen = async (id) => (await q(LESEN, { id })).node;
const warten = (ms) => new Promise((r) => setTimeout(r, ms));

console.log(`=== Hauptbild vorziehen — ${ZURUECK ? 'RÜCKNAHME' : 'vorwärts'}, ${LIVE ? 'LIVE' : 'Trockenlauf'} ===\n`);
let getan = 0, fertig = 0;

for (const e of PLAN.vorziehen) {
  const p = await lesen(e.id);
  if (!p) { console.error(`✗ ${e.titel}: Produkt nicht gefunden`); process.exitCode = 3; continue; }
  console.log(`• ${p.title} (${p.status}, ${p.media.nodes.length} Bilder)`);
  const key = 'bild:' + e.id;

  if (ZURUECK) {
    const alt = sich[key]?.reihenfolge;
    if (!alt) { console.log('   – keine Sicherung, übersprungen'); continue; }
    let moves;
    try { moves = zugZurueck(p.media.nodes, alt); }
    catch (err) { console.error(`   ✗ ${err.message}`); process.exitCode = 3; continue; }
    if (kennungen(p.media.nodes)[0] === alt[0]) { console.log('   ✓ steht schon wieder wie vorher'); fertig++; continue; }
    if (!LIVE) { console.log(`   [Trockenlauf] ${moves.length} Bilder zurückschieben`); getan++; continue; }
    const a = await q(SCHIEBEN, { id: e.id, moves });
    if (fehlerRaus(a.productReorderMedia?.mediaUserErrors, 'Rücknahme')) continue;
    await warten(2500);
    const neu = await lesen(e.id);
    if (kennungen(neu.media.nodes)[0] !== alt[0]) { console.error('   ✗ nach dem Zurückschieben steht das alte Bild nicht vorn'); process.exitCode = 3; continue; }
    console.log('   ✓ alte Reihenfolge wiederhergestellt'); getan++;
    continue;
  }

  console.log(`   Grund: ${e.grund}`);
  let m;
  try { m = zug(p.media.nodes, e.neuesErstes, e.altesErstes); }
  catch (err) { console.error(`   ✗ ${err.message}`); process.exitCode = 3; continue; }
  if (m === null) { console.log('   ✓ schon erledigt: das saubere Bild steht vorn'); fertig++; continue; }
  const ziel = p.media.nodes.find((x) => x.id === e.neuesErstes);
  console.log(`   neues Hauptbild: ${ziel?.image?.url || '?'}`);
  if (!LIVE) { console.log('   [Trockenlauf] würde vorgezogen'); getan++; continue; }

  merken(key, { titel: p.title, reihenfolge: kennungen(p.media.nodes) });
  const vorher = p.media.nodes.length;
  const a = await q(SCHIEBEN, { id: e.id, moves: [m] });
  if (fehlerRaus(a.productReorderMedia?.mediaUserErrors, 'Schieben')) continue;
  // productReorderMedia läuft als Job weiter. Mitten darin fehlt ein Bild zeitweise
  // (GEMESSEN 1.1.2027, Lauf 53192147758: «12 vorher, 11 jetzt», eine Minute später
  // waren es wieder 12). Darum mehrfach nachlesen, bis der Stand ruhig ist.
  let schlecht = null;
  for (let v = 0; v < 6; v++) {
    await warten(3000);
    const neu = await lesen(e.id);
    schlecht = nachPruefen(neu.media.nodes, e.neuesErstes, vorher);
    if (!schlecht) break;
  }
  if (schlecht) { console.error(`   ✗ ${schlecht}`); process.exitCode = 3; continue; }
  console.log('   ✓ vorgezogen und zurückgelesen'); getan++;
}

console.log(`\n${LIVE ? 'Geschrieben' : 'Zu tun'}: ${getan}, schon in Ordnung: ${fertig}, von ${PLAN.vorziehen.length}`);
