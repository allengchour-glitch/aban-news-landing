/**
 * Misst ueber Judge.mes API, wie viele der Bewertungen von echten Kaeufern stammen.
 * Nur lesend. Braucht JUDGEME_PRIVATE_TOKEN (und JUDGEME_SHOP_DOMAIN).
 *
 * Hintergrund: die Sperre LX-STERNE-0712 faellt erst ab 10 echten Kaeuferbewertungen.
 */
import { urteil, zaehlen, schwelleErreicht, SCHWELLE } from './lib.mjs';

const TOKEN = (process.env.JUDGEME_PRIVATE_TOKEN || '').trim();
const DOMAIN = (process.env.JUDGEME_SHOP_DOMAIN || 'au3j0y-hq.myshopify.com').trim();
const MAX_SEITEN = Number(process.env.MAX_SEITEN || 200);

if (!TOKEN) {
  console.log('FEHLER: kein JUDGEME_PRIVATE_TOKEN — nichts gemessen.');
  process.exit(1);
}

async function seite(n) {
  const u = new URL('https://judge.me/api/v1/reviews');
  u.searchParams.set('api_token', TOKEN);
  u.searchParams.set('shop_domain', DOMAIN);
  u.searchParams.set('per_page', '100');
  u.searchParams.set('page', String(n));
  for (let v = 0; v < 4; v += 1) {
    const r = await fetch(u, { headers: { accept: 'application/json' } });
    if (r.ok) return r.json();
    // 🚨 Ein Fehlertext kann das Token enthalten — nie ungefiltert ausgeben.
    const t = (await r.text()).replaceAll(TOKEN, '***');
    if (r.status === 401 || r.status === 403) {
      console.log(`FEHLER ${r.status}: ${t.slice(0, 200)}`);
      process.exit(1);
    }
    if (v === 3) throw new Error(`Seite ${n}: HTTP ${r.status} ${t.slice(0, 120)}`);
    await new Promise((s) => setTimeout(s, 2000 * (v + 1)));
  }
  return null;
}

const alle = [];
for (let n = 1; n <= MAX_SEITEN; n += 1) {
  const d = await seite(n);
  const rs = d?.reviews ?? [];
  if (!rs.length) break;
  alle.push(...rs);
  if (n % 20 === 0) console.log(`  … ${alle.length} Bewertungen gelesen`);
  if (rs.length < 100) break;
}

const z = zaehlen(alle);
console.log(`\nGelesen: ${z.gesamt} Bewertungen (Judge.me, Shop ${DOMAIN.replace(/^[^.]+/, '***')})`);
console.log(`  echte Kaeuferbewertungen : ${z.echt}`);
console.log(`  eingespielt (Lieferant)  : ${z.eingespielt}`);
console.log(`  von Hand bestaetigt      : ${z['von-hand']}`);
console.log(`  unbestaetigt             : ${z.unbestaetigt}`);

// Aufschluesselung, damit eine unerwartete Verteilung sichtbar wird statt geraten.
const nachFeld = new Map();
for (const r of alle) {
  const k = `${String(r.source ?? '-')} / ${String(r.verified ?? '-')}`;
  nachFeld.set(k, (nachFeld.get(k) || 0) + 1);
}
console.log('\nHerkunft / Verifizierung (source / verified):');
for (const [k, v] of [...nachFeld].sort((a, b) => b[1] - a[1])) console.log(`  ${String(v).padStart(6)}  ${k}`);

const frei = schwelleErreicht(z);
console.log(`\nSchwelle ${SCHWELLE} echte Kaeuferbewertungen: ${frei ? 'ERREICHT' : 'nicht erreicht'} (${z.echt})`);
console.log(frei
  ? 'Die Sperre LX-STERNE-0712 in sections/product-information.liquid duerfte fallen — Entscheid des Besitzers.'
  : 'Die Sperre LX-STERNE-0712 bleibt. Nicht einschalten.');

// Die echten Bewertungen einzeln nennen, damit man sie nachsehen kann.
const echte = alle.filter((r) => urteil(r) === 'echt');
if (echte.length) {
  console.log('\nDie echten Kaeuferbewertungen:');
  for (const r of echte.slice(0, 40)) {
    console.log(`  ${String(r.rating ?? '?')}★  ${String(r.created_at ?? '').slice(0, 10)}  ${String(r.verified)}  ${String(r.product_title ?? r.product_external_id ?? '').slice(0, 50)}`);
  }
}
