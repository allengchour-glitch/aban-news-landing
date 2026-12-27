// Spielt die Korrekturen aus patch.mjs ein (Doku: README.md im selben Ordner).
//   node dropship/warenkorb-2712/apply.mjs                    Trockenlauf am Live-Design
//   LIVE=1 node dropship/warenkorb-2712/apply.mjs             schreiben, danach zurücklesen
//   ZURUECK=1 LIVE=1 node dropship/warenkorb-2712/apply.mjs   Stand vorher wiederherstellen
//   THEME=<Nummer> …                                          eine Kopie statt des Live-Designs
// Zugang: SHOPIFY_SHOP, SHOPIFY_CLIENT_ID, SHOPIFY_CLIENT_SECRET.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';
import { DATEIEN, patch, istGepatcht } from './patch.mjs';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const SHOP = process.env.SHOPIFY_SHOP || 'au3j0y-hq.myshopify.com';
const LIVE = process.env.LIVE === '1';
const ZURUECK = process.env.ZURUECK === '1';

export async function lauf({ gql, log = console.log, live = LIVE, zurueck = ZURUECK, thema = process.env.THEME || '', ordner = path.join(HIER, 'sicherung') }) {
  let theme;
  if (thema) theme = (await gql('query($i:ID!){theme(id:$i){id name role}}', { i: `gid://shopify/OnlineStoreTheme/${thema}` })).theme;
  else theme = (await gql('{themes(first:3,roles:[MAIN]){nodes{id name role}}}')).themes.nodes[0];
  if (!theme) throw new Error('Design nicht gefunden');
  const nr = theme.id.split('/').pop();
  log(`Design: ${theme.name} (${theme.role}, ${nr})`);
  const lies = async () => {
    const d = await gql('query($i:ID!,$f:[String!]){theme(id:$i){files(first:10,filenames:$f){nodes{filename body{... on OnlineStoreThemeFileBodyText{content}}}}}}', { i: theme.id, f: DATEIEN });
    const o = Object.fromEntries(d.theme.files.nodes.map((n) => [n.filename, n.body?.content]));
    for (const n of DATEIEN) if (typeof o[n] !== 'string' || !o[n]) throw new Error(`${n}: nicht lesbar`);
    return o;
  };
  const ist = await lies();
  const sich = path.join(ordner, nr);
  const plan = {};
  if (zurueck) {
    for (const n of DATEIEN) {
      const vor = path.join(sich, n.replaceAll('/', '__') + '.vor');
      if (!fs.existsSync(vor)) throw new Error(`${n}: keine Sicherung für dieses Design`);
      const alt = fs.readFileSync(vor, 'utf8');
      if (ist[n] === alt) { log(`${n}: schon im alten Stand`); continue; }
      if (ist[n] !== patch(n, alt)) throw new Error(`${n}: seit dem Einspielen von jemand anderem geändert, nicht überschrieben`);
      plan[n] = alt;
    }
  } else {
    for (const n of DATEIEN) {
      if (istGepatcht(n, ist[n])) { log(`${n}: schon eingespielt`); continue; }
      plan[n] = patch(n, ist[n]);
      log(`${n}: ${ist[n].length} → ${plan[n].length} Zeichen`);
    }
  }
  const N = Object.keys(plan);
  if (!N.length) { log('Nichts zu tun.'); return 0; }
  if (!live) { log(`Trockenlauf: ${N.length} Dateien würden geschrieben.`); return 0; }
  if (!zurueck) {
    fs.mkdirSync(sich, { recursive: true });
    for (const n of N) fs.writeFileSync(path.join(sich, n.replaceAll('/', '__') + '.vor'), ist[n]);
  }
  const r = (await gql('mutation($i:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$i,files:$f){upsertedThemeFiles{filename}userErrors{message filename}}}', {
    i: theme.id, f: N.map((n) => ({ filename: n, body: { type: 'TEXT', value: plan[n] } })),
  })).themeFilesUpsert;
  if (r.userErrors.length) { log('Fehler: ' + JSON.stringify(r.userErrors)); return 1; }
  for (let i = 0; i < 6; i++) {
    const nach = await lies();
    const ab = N.filter((n) => nach[n] !== plan[n]);
    if (!ab.length) { log(`Geschrieben und zurückgelesen: ${N.length} von ${N.length} gleich.`); return 0; }
    if (i === 5) { log('Weicht nach dem Schreiben ab: ' + ab.join(', ')); return 2; }
    await new Promise((x) => setTimeout(x, 2500));
  }
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = await fetch(`https://${SHOP}/admin/oauth/access_token`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ client_id: (process.env.SHOPIFY_CLIENT_ID || '').trim(), client_secret: shopifyClientSecret(), grant_type: 'client_credentials' }) });
  const tok = (await a.json().catch(() => ({}))).access_token;
  if (!tok) { console.log('Kein Zugang zu Shopify.'); process.exit(3); }
  const gql = async (query, variables) => {
    for (let i = 0; ; i++) {
      const r = await (await fetch(`https://${SHOP}/admin/api/2025-10/graphql.json`, { method: 'POST', headers: { 'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json' }, body: JSON.stringify({ query, variables }) })).json();
      if (r.errors?.some((e) => e.extensions?.code === 'THROTTLED') && i < 40) { await new Promise((x) => setTimeout(x, 1500)); continue; }
      if (r.errors) throw new Error(JSON.stringify(r.errors).slice(0, 400));
      return r.data;
    }
  };
  try { process.exit(await lauf({ gql })); } catch (e) { console.log('Abbruch: ' + e.message); process.exit(1); }
}
