#!/usr/bin/env node
// Liest aus dem MAIN-Theme die Dateien, die strukturierte Daten bauen. NUR LESEND.
// Warum: GEMESSEN 1.1.2027 (Lauf 53201047717) sind `reviews.rating` und
// `reviews.rating_count` bei allen 1 955 bewerteten Produkten gesetzt, und trotzdem steht
// kein `aggregateRating` auf der Seite. Shopifys eigener `structured_data`-Filter würde es
// daraus bauen — also baut das Theme den Block selbst und lässt das Rating weg.
const SHOP = process.env.SHOPIFY_SHOP || 'au3j0y-hq.myshopify.com';
const API = '2025-01';

async function token() {
  const r = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: process.env.SHOPIFY_CLIENT_SECRET, grant_type: 'client_credentials' }),
  });
  if (!r.ok) throw new Error(`Token ${r.status}: ${(await r.text()).slice(0, 200)}`);
  return (await r.json()).access_token;
}

async function gql(t, query, variables) {
  const r = await fetch(`https://${SHOP}/admin/api/${API}/graphql.json`, {
    method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': t },
    body: JSON.stringify({ query, variables }),
  });
  const j = await r.json();
  if (j.errors) throw new Error(JSON.stringify(j.errors).slice(0, 400));
  return j.data;
}

async function main() {
  const t = await token();
  const d = await gql(t, `{ themes(first:5, roles:[MAIN]) { nodes { id name } } }`);
  const th = d.themes.nodes[0];
  console.log(`MAIN-Theme: ${th.name} (${th.id})`);

  // Alle Dateinamen holen, dann die verdächtigen lesen.
  let namen = [], cursor = null;
  for (let i = 0; i < 20; i++) {
    const p = await gql(t, `query($id:ID!,$c:String){ theme(id:$id){ files(first:250, after:$c){ nodes{ filename } pageInfo{ hasNextPage endCursor } } } }`, { id: th.id, c: cursor });
    const f = p.theme.files;
    namen.push(...f.nodes.map((n) => n.filename));
    if (!f.pageInfo.hasNextPage) break;
    cursor = f.pageInfo.endCursor;
  }
  console.log(`Theme-Dateien: ${namen.length}`);

  // 🚨 Ein Namensfilter ist geraten: der erste Lauf suchte «main-product» und fand die
  // Produktseiten-Datei nicht (Horizon-Themes nennen sie `product-information.liquid`).
  // Darum ALLE Liquid-Dateien lesen und nur die Treffer ausgeben.
  const kandidaten = namen.filter((n) => n.endsWith('.liquid'));
  console.log(`Liquid-Dateien: ${kandidaten.length}`);

  const q = `query($id:ID!,$f:[String!]){ theme(id:$id){ files(first:25, filenames:$f){ nodes{ filename body{ ... on OnlineStoreThemeFileBodyText { content } } } } } }`;
  const alle = [];
  for (let i = 0; i < kandidaten.length; i += 25) {
    const r = await gql(t, q, { id: th.id, f: kandidaten.slice(i, i + 25) });
    alle.push(...r.theme.files.nodes);
  }
  console.log(`Gelesen: ${alle.length}`);
  for (const n of alle) {
    const c = n.body?.content || '';
    const ld = (c.match(/ld\+json/g) || []).length;
    const agg = (c.match(/aggregateRating/g) || []).length;
    const sd = (c.match(/structured_data/g) || []).length;
    const rev = (c.match(/reviews\.rating/g) || []).length;
    const jm = (c.match(/judgeme|judge\.me/gi) || []).length;
    if (!ld && !agg && !sd && !rev) continue;
    console.log(`\n=== ${n.filename}  ${c.length}B  ld+json:${ld} aggregateRating:${agg} structured_data:${sd} reviews.rating:${rev} judge:${jm}`);
    // Die Fundstellen mit Umgebung zeigen, damit niemand aus einem Treffer allein urteilt.
    for (const m of c.matchAll(/(ld\+json|aggregateRating|structured_data|reviews\.rating)/g)) {
      const i = m.index;
      console.log('  ---', JSON.stringify(c.slice(Math.max(0, i - 250), i + 350)));
    }
  }
}

main().catch((e) => { console.error('FEHLER', e.message); process.exit(1); });
