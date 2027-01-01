#!/usr/bin/env node
/**
 * Liest den Ist-Stand der Produkte, zu denen Codex einen Rechts- oder Sicherheitsbefund
 * gemeldet hat (Heilversprechen, Fremdmarke im Bild, Funkfrequenz, Netzstecker).
 *
 * NUR LESEN — dieses Werkzeug schreibt nichts.
 * Aufruf: node dropship/codex-befunde-0101/lesen.mjs [ARTEN=gesundheit,funk] [GRENZE=100]
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';
import { einordnen, textAus } from './lib.mjs';

const EINGABE = process.env.EINGABE || 'dropship/codex-befunde-0101/befunde.json';
const ARTEN = (process.env.ARTEN || '').split(',').map((s) => s.trim()).filter(Boolean);
const GRENZE = Number(process.env.GRENZE || 100);
const AUSGABE = process.env.AUSGABE || '/tmp/codex-befunde-stand.json';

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

const LESEN = `query($i:ID!){node(id:$i){... on Product{
  id title handle status tags descriptionHtml onlineStoreUrl
  media(first:25){nodes{... on MediaImage{id alt image{url}}}}
  options{name values}
  variants(first:20){nodes{id title availableForSale}}
}}}`;

const befunde = JSON.parse(readFileSync(EINGABE, 'utf8'))
  .filter((b) => !ARTEN.length || ARTEN.includes(b.art));

// je Produkt alle seine Befunde zusammenfassen
const proProdukt = new Map();
for (const b of befunde) {
  if (!proProdukt.has(b.id)) proProdukt.set(b.id, []);
  proProdukt.get(b.id).push(b);
}

const liste = [...proProdukt.entries()].slice(0, GRENZE);
console.log(`Befunde: ${befunde.length} zu ${proProdukt.size} Produkten · gelesen werden ${liste.length}\n`);

const stand = [];
for (const [id, meldungen] of liste) {
  let p = null;
  try {
    p = (await q(LESEN, { i: id.startsWith('gid://') ? id : `gid://shopify/Product/${id}` })).node;
  } catch (e) {
    console.log(`   ! ${id}: Lesefehler ${e.message}`);
    stand.push({ id, fehler: String(e.message), meldungen });
    continue;
  }
  if (!p) { console.log(`   ! ${id}: nicht gefunden`); stand.push({ id, fehler: 'nicht gefunden', meldungen }); continue; }
  const bilder = (p.media?.nodes || []).filter((m) => m?.image?.url);
  const e = einordnen(p, meldungen, bilder);
  stand.push({ id, handle: p.handle, titel: p.title, status: p.status, bilder: bilder.length,
    text: textAus(p.descriptionHtml).length, varianten: p.variants?.nodes?.length ?? 0,
    verkaufbar: (p.variants?.nodes || []).filter((v) => v.availableForSale).length,
    im_shop: Boolean(p.onlineStoreUrl), optionen: (p.options || []).map((o) => o.name).join('/'),
    tags: p.tags, meldungen, urteil: e.urteil, grund: e.grund,
    bildurls: bilder.map((b) => b.image.url) });
}

writeFileSync(AUSGABE, JSON.stringify(stand, null, 1));

const nach = (k) => stand.filter((s) => s.urteil === k);
console.log('=== Urteil ===');
for (const k of ['text-entschaerfen', 'bild-pruefen', 'produkt-klaeren', 'schon-entwurf', 'unklar']) {
  const l = nach(k);
  if (!l.length) continue;
  console.log(`\n--- ${k}: ${l.length}`);
  for (const s of l) console.log(`   ${s.status === 'ACTIVE' ? '●' : '○'} ${s.id} ${String(s.titel).slice(0, 48)} · ${s.bilder} Bilder, ${s.varianten} Ausf., ${s.verkaufbar} kaufbar · ${s.grund}`);
}
console.log(`\nStand geschrieben: ${AUSGABE}`);
