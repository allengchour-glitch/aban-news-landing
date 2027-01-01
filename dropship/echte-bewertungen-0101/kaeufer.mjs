/**
 * Zaehlt die echten Kaeuferbewertungen LUECKENLOS — ueber die Kaeufer, nicht ueber die
 * Bewertungen. Grund: Judge.mes Review-API liefert nach 50 000 Datensaetzen eine leere
 * Seite (gemessen 1.1.2027, Lauf 53208628301), darum ist jede Gesamtzaehlung abgeschnitten.
 *
 * Eine verifizierte Bewertung setzt einen Kauf voraus, und es gibt nur rund 52 bezahlte
 * Bestellungen. Also je Kundenadresse mit `reviewer_email` fragen: kleine Teilmengen, die
 * in keine Grenze laufen.
 *
 * 🚨 DATENSCHUTZ: die Adressen sind personenbezogen. Sie werden NIE ausgegeben und NIE
 * gespeichert — weder ganz noch gekuerzt. Die Ausgabe nennt nur Zahlen und, je gefundener
 * Bewertung, Sterne, Datum, Herkunft und Produkt.
 */
import { urteil } from './lib.mjs';

const TOKEN = (process.env.JUDGEME_PRIVATE_TOKEN || '').trim();
const DOMAIN = (process.env.JUDGEME_SHOP_DOMAIN || 'au3j0y-hq.myshopify.com').trim();
const SHOP = process.env.SHOPIFY_SHOP;

if (!TOKEN) { console.log('FEHLER: kein JUDGEME_PRIVATE_TOKEN — nichts gemessen.'); process.exit(1); }
if (!SHOP || !process.env.SHOPIFY_CLIENT_ID) { console.log('FEHLER: kein Shopify-Zugang — nichts gemessen.'); process.exit(1); }

// Kopie von automation/lib/shopify_secret.mjs — der Sparse-Checkout holt nur diesen
// Ordner. In der Umgebung kommt SHOPIFY_CLIENT_SECRET teils als
// "shpss_<32 hex>=SHOPIFY_CLIENT_SECRET" an; ohne den Schnitt antwortet der
// Client-Credentials-Grant mit HTTP 400, und das sieht aus wie ein fehlender Zugang.
function clientSecret() {
  const s = String(process.env.SHOPIFY_CLIENT_SECRET || '').trim();
  const m = s.match(/^shpss_[0-9a-f]{32}/);
  return m ? m[0] : s;
}

// ---- Shopify: Adressen der bezahlten Bestellungen -------------------------------------
const r0 = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST',
  headers: { 'content-type': 'application/json' },
  body: JSON.stringify({
    client_id: process.env.SHOPIFY_CLIENT_ID,
    client_secret: clientSecret(),
    grant_type: 'client_credentials',
  }),
});
if (!r0.ok) { console.log(`FEHLER: Shopify-Anmeldung HTTP ${r0.status} — nichts gemessen.`); process.exit(1); }
const tok = (await r0.json()).access_token;

async function gql(query, variables) {
  for (let v = 0; v < 4; v += 1) {
    const r = await fetch(`https://${SHOP}/admin/api/2025-01/graphql.json`, {
      method: 'POST',
      headers: { 'content-type': 'application/json', 'X-Shopify-Access-Token': tok },
      body: JSON.stringify({ query, variables }),
    });
    if (r.ok) {
      const j = await r.json();
      if (j.errors) throw new Error(JSON.stringify(j.errors).slice(0, 300));
      return j.data;
    }
    if (v === 3) throw new Error(`Shopify HTTP ${r.status}`);
    await new Promise((s) => setTimeout(s, 2000 * (v + 1)));
  }
  return null;
}

const Q = `query($c:String){orders(first:100,after:$c,query:"financial_status:paid"){
  pageInfo{hasNextPage endCursor}
  nodes{ name email customer{ email } }
}}`;

const adressen = new Set();
let bestellungen = 0;
let c = null;
for (let s = 0; s < 10; s += 1) {
  const d = await gql(Q, { c });
  for (const o of d.orders.nodes) {
    bestellungen += 1;
    for (const e of [o.email, o.customer?.email]) {
      const a = (e || '').trim().toLowerCase();
      if (a) adressen.add(a);
    }
  }
  if (!d.orders.pageInfo.hasNextPage) break;
  c = d.orders.pageInfo.endCursor;
}
console.log(`Bezahlte Bestellungen: ${bestellungen}, verschiedene Kundenadressen: ${adressen.size}`);
if (adressen.size === 0) { console.log('FEHLER: keine Adresse gelesen — nichts gemessen.'); process.exit(1); }

// ---- Judge.me: je Adresse fragen ------------------------------------------------------
async function reviews(email) {
  const u = new URL('https://judge.me/api/v1/reviews');
  u.searchParams.set('api_token', TOKEN);
  u.searchParams.set('shop_domain', DOMAIN);
  u.searchParams.set('per_page', '100');
  u.searchParams.set('reviewer_email', email);
  for (let v = 0; v < 4; v += 1) {
    const r = await fetch(u, { headers: { accept: 'application/json' } });
    if (r.ok) return (await r.json()).reviews ?? [];
    // 🚨 Fehlertext kann Token UND Adresse enthalten — nie ungefiltert ausgeben.
    const t = (await r.text()).replaceAll(TOKEN, '***').replaceAll(email, '***');
    if (r.status === 401 || r.status === 403) { console.log(`FEHLER ${r.status}: ${t.slice(0, 200)}`); process.exit(1); }
    if (r.status === 404) return [];   // Adresse hat bei Judge.me nichts
    if (v === 3) throw new Error(`HTTP ${r.status} ${t.slice(0, 120)}`);
    await new Promise((s) => setTimeout(s, 2000 * (v + 1)));
  }
  return [];
}

const gesehen = new Set();
const echte = [];
let zeilen = 0;
let fehler = 0;
let n = 0;
for (const a of adressen) {
  n += 1;
  let rs;
  try { rs = await reviews(a); } catch { fehler += 1; continue; }
  zeilen += rs.length;
  for (const r of rs) {
    if (gesehen.has(r.id)) continue;
    gesehen.add(r.id);
    const u = urteil(r);
    if (u.echt) echte.push(r);
  }
  if (n % 10 === 0) console.log(`  … ${n} von ${adressen.size} Adressen geprueft`);
  await new Promise((s) => setTimeout(s, 150));   // Ratelimit 300/30 s
}

console.log('');
if (fehler) console.log(`🚨 ${fehler} Adressen konnten nicht gelesen werden — die Zahl unten ist eine Untergrenze.`);
console.log(`Bewertungen dieser Kaeufer insgesamt: ${zeilen} (verschiedene: ${gesehen.size})`);
console.log(`ECHTE Kaeuferbewertungen: ${echte.length}`);
console.log('');
for (const r of echte.sort((x, y) => String(y.created_at).localeCompare(String(x.created_at)))) {
  const p = r.product_title || r.product_handle || (r.product_external_id ? `Produkt ${r.product_external_id}` : 'Shop-Bewertung');
  console.log(`  ${r.rating}★  ${String(r.created_at).slice(0, 10)}  ${r.source}/${r.verified}  ${String(p).slice(0, 60)}`);
}
console.log('');
console.log(echte.length >= 10
  ? 'Die Schwelle 10 waere erreicht — der Entscheid ueber die Sterne gehoert dem Besitzer.'
  : `Schwelle 10 NICHT erreicht (${echte.length}) — die Sperre LX-STERNE-0712 bleibt.`);
console.log('');
console.log('GEGENPROBE: dieser Weg muss die 5 am 1.1. gefundenen Bewertungen enthalten.');
console.log('Ist eine davon hier nicht dabei, speichert Judge.me sie unter einer anderen');
console.log('Adresse als der Bestellung — dann ist auch dieser Weg nicht lueckenlos.');
