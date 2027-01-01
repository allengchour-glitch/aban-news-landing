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

async function seite(n, filter) {
  const u = new URL('https://judge.me/api/v1/reviews');
  u.searchParams.set('api_token', TOKEN);
  u.searchParams.set('shop_domain', DOMAIN);
  u.searchParams.set('per_page', '100');
  u.searchParams.set('page', String(n));
  // Gegentest: mit einem Filter ist jede Teilmenge kleiner und laeuft in keine
  // etwaige Seitengrenze der API. Summe der Teilmengen gegen die Gesamtzahl.
  for (const [k, v] of Object.entries(filter ?? {})) u.searchParams.set(k, String(v));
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

// Liest alle Seiten zu einem Filter. Gibt auch zurueck, WARUM die Schleife endete:
// `leer` / `teilseite` sind ein echtes Ende, `grenze` heisst abgeschnitten.
async function lesen(filter, laut) {
  const aus = [];
  let grund = 'grenze';
  for (let n = 1; n <= MAX_SEITEN; n += 1) {
    const d = await seite(n, filter);
    const rs = d?.reviews ?? [];
    if (!rs.length) { grund = 'leer'; break; }
    aus.push(...rs);
    if (laut && n % 20 === 0) console.log(`  … ${aus.length} Bewertungen gelesen`);
    if (rs.length < 100) { grund = 'teilseite'; break; }
  }
  return { liste: aus, grund };
}

const { liste: alle, grund: ENDE } = await lesen(null, true);

const z = zaehlen(alle);
console.log(`\nGelesen: ${z.gesamt} Bewertungen (Judge.me, Shop ${DOMAIN.replace(/^[^.]+/, '***')})`);
console.log(`Schleife endete: ${ENDE}` + (ENDE === 'grenze' ? '  🚨 ABGESCHNITTEN — MAX_SEITEN erhoehen!' : '  (echtes Ende der Liste)'));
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

// ── Gegentest: ist die Gesamtzahl vollstaendig? ───────────────────────────────
// 🚨 Eine glatte Zahl wie 50 000 kann eine Grenze der API sein statt das Ende der
// Liste. Darum jede Sternzahl EINZELN zaehlen: jede Teilmenge ist kleiner und
// liefe in keine solche Grenze. Ist die Summe groesser als die Gesamtzahl, war
// die Gesamtzaehlung abgeschnitten.
if (process.env.GEGENTEST === '1') {
  console.log('\n── Gegentest: je Sternzahl einzeln ──');
  let summe = 0;
  let abgeschnitten = false;
  const echtJeStern = [];
  for (const r of [1, 2, 3, 4, 5]) {
    const { liste, grund } = await lesen({ rating: r }, false);
    const zr = zaehlen(liste);
    summe += zr.gesamt;
    if (grund === 'grenze') abgeschnitten = true;
    if (zr.echt) echtJeStern.push(`${r}★: ${zr.echt}`);
    console.log(`  ${r}★ ${String(zr.gesamt).padStart(6)}  echt ${zr.echt}  (Ende: ${grund})`);
  }
  console.log(`\n  Summe der Teilmengen : ${summe}`);
  console.log(`  Gesamtzaehlung       : ${z.gesamt}`);
  if (abgeschnitten) {
    console.log('  🚨 Mindestens eine Teilmenge lief in MAX_SEITEN — Gegentest unvollstaendig.');
  } else if (summe > z.gesamt) {
    console.log(`  🚨 ABGESCHNITTEN: es gibt ${summe - z.gesamt} Bewertungen mehr als gezaehlt.`);
  } else if (summe === z.gesamt) {
    console.log('  ✅ Gleich — die Gesamtzaehlung ist vollstaendig.');
  } else {
    console.log(`  Hinweis: ${z.gesamt - summe} Bewertungen ohne Sternzahl 1–5.`);
  }
  if (echtJeStern.length) console.log(`  Echte je Stern: ${echtJeStern.join(', ')}`);
}
