// Design-Politur LuxeStyle 03.12.2026 (Impeccable «Browser-Flächen»): Knöpfe und Felder erben die Seitenschrift.
// GEMESSEN 03.12. (Playwright, 390 px): Cookie-Knöpfe «Nur notwendige»/«Alle akzeptieren», Suche, Merkliste-Herz und
// Judge.me-Fenster zeigten Arial statt Inter (Browser-Vorgabe für <button>). Eine Zeile im global gerenderten Snippet.
//   node dropship/design-politur-0312/apply.mjs            Trockenlauf (Vorgabe)
//   LIVE=1 node dropship/design-politur-0312/apply.mjs     Sicherung, Schreiben, Rücklesen, Storefront-Prüfung
//   ZURUECK=1 LIVE=1 node …                                nimmt nur diese Zeile wieder heraus
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const hier = path.dirname(fileURLToPath(import.meta.url));
const shop = process.env.SHOPIFY_SHOP || 'au3j0y-hq.myshopify.com';
const DATEI = 'snippets/lx-ankuendigung-stabil.liquid';
export const ZEILE = '<style id="lx-schrift-erben">button,input,select,textarea{font-family:inherit}</style>\n';
export function neu(alt) { return alt.includes('id="lx-schrift-erben"') ? alt : alt + ZEILE; }
export function zurueck(alt) { return alt.split(ZEILE).join(''); }

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const live = process.env.LIVE === '1', rueck = process.env.ZURUECK === '1';
  const tr = await (await fetch(`https://${shop}/admin/oauth/access_token`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: process.env.SHOPIFY_CLIENT_SECRET, grant_type: 'client_credentials' }) })).json();
  if (!tr.access_token) { console.error('kein Token'); process.exit(4); }
  const gql = async (q, v) => { const j = await (await fetch(`https://${shop}/admin/api/2025-01/graphql.json`, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': tr.access_token }, body: JSON.stringify({ query: q, variables: v }) })).json(); if (j.errors) throw new Error(JSON.stringify(j.errors).slice(0, 300)); return j.data; };
  const main = (await gql(`{themes(first:5,roles:[MAIN]){nodes{id name}}}`)).themes.nodes[0];
  console.log('MAIN', main.id, main.name);
  const lesen = async () => (await gql(`query($id:ID!,$f:[String!]!){theme(id:$id){files(filenames:$f,first:1){nodes{body{... on OnlineStoreThemeFileBodyText{content}}}}}}`, { id: main.id, f: [DATEI] })).theme.files.nodes[0].body.content;
  const alt = await lesen();
  const soll = rueck ? zurueck(alt) : neu(alt);
  if (soll === alt) { console.log('schon im Soll, nichts zu tun'); process.exit(0); }
  console.log(rueck ? 'WÜRDE ENTFERNEN:' : 'WÜRDE ANHÄNGEN:', ZEILE.trim());
  if (!live) { console.log('Trockenlauf'); process.exit(0); }
  const sich = path.join(hier, 'sicherung'); fs.mkdirSync(sich, { recursive: true });
  const sp = path.join(sich, DATEI.replace('/', '__') + '.vor'); if (!fs.existsSync(sp)) fs.writeFileSync(sp, alt);
  const r = (await gql(`mutation($id:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$f){userErrors{field message}}}`, { id: main.id, f: [{ filename: DATEI, body: { type: 'TEXT', value: soll } }] })).themeFilesUpsert;
  if (r.userErrors.length) { console.error('Fehler', JSON.stringify(r.userErrors)); process.exit(3); }
  const nach = await lesen();
  if (nach !== soll) { console.error('RÜCKLESEN ABWEICHEND, stelle alt her'); await gql(`mutation($id:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$f){userErrors{message}}}`, { id: main.id, f: [{ filename: DATEI, body: { type: 'TEXT', value: alt } }] }); process.exit(5); }
  console.log('Rücklesen GLEICH');
  for (let i = 0; i < 12; i++) {
    const s = await fetch(`https://luxestyle.ch/?cb=${Date.now()}`, { headers: { 'User-Agent': 'Mozilla/5.0' } }); const t = await s.text();
    const drin = t.includes('id="lx-schrift-erben"');
    if (s.status === 200 && drin === !rueck) { console.log('Storefront HTTP 200, Zeile', rueck ? 'entfernt' : 'da'); process.exit(0); }
    await new Promise(res => setTimeout(res, 10000));
  }
  console.error('Storefront zeigt den Stand nach 2 Minuten nicht'); process.exit(6);
}
