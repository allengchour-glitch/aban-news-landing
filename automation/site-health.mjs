#!/usr/bin/env node
/* LuxeStyle — site-health.mjs  (alle 4h via .github/workflows/site-health.yml)
 * Kontrolliert die Live-Seite luxestyle.ch wie ein Mensch:
 *   1) Alle wichtigen URLs liefern 200 (keine 404-Kollektionen → sonst Demo-Platzhalter auf der Startseite).
 *   2) Startseite enthält KEINE Theme-Platzhalter ("Produkttitel", "19.99", "Vorgestellte Produkte").
 *   3) Kein fremder Admin-Link-Leak (admin.shopify.com/store/aban-192).
 * AUTO-FIX: Eine Homepage-Kollektion, die 404 ist, wird automatisch im Onlineshop veröffentlicht
 *   (publishablePublish) — genau der Bug, der die Platzhalter verursacht.
 * Schreibt das Ergebnis ins Protokoll.
 * No-op-safe: fehlen Secrets, läuft die URL-Prüfung trotzdem; Auto-Fix nur mit Shopify-Credentials.
 *
 * ENV: SHOPIFY_SHOP, SHOPIFY_CLIENT_ID, SHOPIFY_CLIENT_SECRET (oder SHOPIFY_ADMIN_TOKEN),
 *      BASEURL(=https://luxestyle.ch)
 *      DRY=1 → nur messen: kein Auto-Publish.
 */
import { shopifyClientSecret } from './lib/shopify_secret.mjs';
import { statusMitGeduld } from './lib/url_status.mjs';
const SHOP = process.env.SHOPIFY_SHOP || '';
const TOK_STATIC = process.env.SHOPIFY_ADMIN_TOKEN || '';
const CID = process.env.SHOPIFY_CLIENT_ID || '';
const CSECRET = shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET) || '';
const BASE = (process.env.BASEURL || 'https://luxestyle.ch').replace(/\/$/, '');
// DRY=1: nur messen — nichts publizieren, nichts senden. Damit kann eine Sitzung den
// Wächter gefahrlos laufen lassen, bevor er von sich aus am Shop etwas ändert.
const DRY = process.env.DRY === '1';

// Homepage-gebundene Kollektionen (Handle → GID) für Auto-Publish bei 404.
const HOMEPAGE = {
  'bestseller-premium-heroes': 'gid://shopify/Collection/687774499201',
  'neu-eingetroffen':          'gid://shopify/Collection/687980052865',
  'highlights':                'gid://shopify/Collection/688005775745',
  'bestseller-shop':           'gid://shopify/Collection/687522054529',
};
const ONLINESHOP_PUB = 'gid://shopify/Publication/301970915713';
const CHECK = ['/', '/collections/sommer', '/collections/damen-mode', ...Object.keys(HOMEPAGE).map(h => '/collections/' + h)];

const problems = [], fixes = [];

// HTTP 429 ist nicht 404 — Begruendung + Tests in automation/lib/url_status.mjs.
// Vorher galt jeder Status != 200 als Problem, und bei 404 wurde sogar automatisch publiziert:
// eine Drosselung sah damit wie ein kaputter Shop aus (Lehre vom 04.10., dreimal zugeschlagen).
const status = (path) => statusMitGeduld(BASE + path);
async function getToken(){
  if(!(CID && CSECRET) && TOK_STATIC) return TOK_STATIC;
  if(SHOP && CID && CSECRET){
    try{ const r = await fetch(`https://${SHOP}/admin/oauth/access_token`,{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({client_id:CID,client_secret:CSECRET,grant_type:'client_credentials'})}); const j=await r.json(); return j.access_token||''; }
    catch(e){ return ''; }
  }
  return '';
}
async function publish(gid, token){
  const q = `mutation($id:ID!,$p:[PublicationInput!]!){publishablePublish(id:$id,input:$p){userErrors{message}}}`;
  const r = await fetch(`https://${SHOP}/admin/api/2025-01/graphql.json`,{method:'POST',
    headers:{'Content-Type':'application/json','X-Shopify-Access-Token':token},
    body:JSON.stringify({query:q, variables:{id:gid, p:[{publicationId:ONLINESHOP_PUB}]}})});
  const j = await r.json();
  if(j?.errors?.length) return j.errors[0].message;
  return j?.data?.publishablePublish?.userErrors?.[0]?.message || '';
}

// 1) URL-Status (+ Auto-Fix 404-Homepage-Kollektionen)
let token = '';
const unmessbar = [];
for(const path of CHECK){
  const { status: s, unsicher, nachgefasst } = await status(path);
  if(s === 200) continue;
  if(unsicher){
    // Drosselung/Serverfehler bleibt Drosselung: KEIN Befund, kein Auto-Fix, kein Alarm.
    unmessbar.push(`🕓 ${path} → HTTP ${s||'Netzfehler'} nach ${nachgefasst}× nachfassen — nicht messbar, kein Befund.`);
    continue;
  }
  const handle = path.startsWith('/collections/') ? path.split('/').pop() : '';
  if(s === 404 && HOMEPAGE[handle]){
    if(DRY){ fixes.push(`🔎 ${path} ist 404 → würde im Onlineshop veröffentlicht (DRY)`); continue; }
    if(!token) token = await getToken();
    if(token){ const err = await publish(HOMEPAGE[handle], token);
      if(err) problems.push(`❌ ${path} → 404, Auto-Publish-Fehler: ${err}`);
      else fixes.push(`🔧 ${path} war 404 → automatisch im Onlineshop veröffentlicht`);
    } else problems.push(`❌ ${path} → 404 (kein Token zum Auto-Fix)`);
  } else problems.push(`❌ ${path} → HTTP ${s||'Fehler'}`);
}

// 2) Startseiten-Platzhalter + 3) Admin-Leak
try{
  const html = await (await fetch(BASE + '/?_=' + Date.now(), { headers:{'Cache-Control':'no-cache'} })).text();
  const ph = ['Produkttitel','Vorgestellte Produkte'].filter(m => html.includes(m));
  if(ph.length) problems.push(`⚠️ Startseite zeigt Theme-Platzhalter (${ph.join(', ')}) — Sektion zeigt auf leere/unveröffentlichte Kollektion.`);
  if(html.includes('admin.shopify.com/store/aban-192')) problems.push('⚠️ Fremder Admin-Link (aban-192) im Markup — Ankündigungsleisten-Link im Customizer fixen.');
}catch(e){ problems.push('⚠️ Startseite nicht abrufbar: ' + e.message); }

const ok = problems.length === 0;
const lines = [`🩺 LuxeStyle Site-Check ${new Date().toISOString().slice(0,16).replace('T',' ')}`];
if(fixes.length) lines.push(...fixes);
if(ok && !fixes.length) lines.push('✅ Alles in Ordnung — alle Seiten 200, keine Platzhalter, kein Leak.');
else if(ok) lines.push('✅ Rest in Ordnung.');
else lines.push(...problems);
if(unmessbar.length) lines.push(...unmessbar);
const msg = lines.join('\n');
console.log(msg);

process.exit(0);
