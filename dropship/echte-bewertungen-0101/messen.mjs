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

// Liest alle Seiten zu einem Filter. Gibt auch zurueck, WARUM die Schleife endete.
// 🚨 Nur `teilseite` ist ein sicheres Ende: eine angebrochene letzte Seite kann keine
// Grenze sein. Eine LEERE Seite nach genau 50 000 Datensaetzen ist dagegen Judge.mes
// undokumentierte Grenze — die sah am 1.1. aus wie das Ende der Liste und war keines.
// Darum heisst sie `api-grenze`, nicht `leer`.
// 🚨 GEMESSEN 1.1.2027 (Lauf 53214394982): Judge.me paginiert nur bis rund 10 000
// Datensaetze und liefert danach BEREITS GELESENE erneut. Wer Zeilen zaehlt, bekommt
// darum MAX_SEITEN x 100 und haelt das fuer eine Menge — genau so entstand die
// «50 000». Darum bricht die Schleife ab, sobald eine ganze Seite nichts Neues
// bringt, und zaehlt nur verschiedene Kennungen.
const API_GRENZE = 50000;
async function lesen(filter, laut) {
  const aus = [];
  const gesehen = new Set();
  let grund = 'grenze';
  let dubletten = 0;
  for (let n = 1; n <= MAX_SEITEN; n += 1) {
    const d = await seite(n, filter);
    const rs = d?.reviews ?? [];
    if (!rs.length) { grund = aus.length >= API_GRENZE ? 'api-grenze' : 'leer'; break; }
    let neu = 0;
    for (const r of rs) {
      const k = r.id ?? JSON.stringify([r.created_at, r.reviewer?.email, r.body]);
      if (gesehen.has(k)) { dubletten += 1; continue; }
      gesehen.add(k);
      aus.push(r);
      neu += 1;
    }
    if (laut && n % 20 === 0) console.log(`  … ${aus.length} verschiedene Bewertungen gelesen`);
    if (neu === 0) { grund = 'wiederholt'; break; }
    if (rs.length < 100) { grund = 'teilseite'; break; }
  }
  return { liste: aus, grund, dubletten };
}

const { liste: alle, grund: ENDE } = await lesen(null, true);

const z = zaehlen(alle);
console.log(`\nGelesen: ${z.gesamt} Bewertungen (Judge.me, Shop ${DOMAIN.replace(/^[^.]+/, '***')})`);
console.log(`Schleife endete: ${ENDE}`
  + (ENDE === 'grenze' ? '  🚨 ABGESCHNITTEN — MAX_SEITEN erhoehen!' : '')
  + (ENDE === 'api-grenze' ? '  🚨 ABGESCHNITTEN an einer Grenze der API.' : '')
  + (ENDE === 'wiederholt' ? '  🚨 ABGESCHNITTEN: die API wiederholte eine ganze Seite — mehr gibt sie nicht her.' : '')
  + (ENDE === 'teilseite' || ENDE === 'leer' ? '  (echtes Ende der Liste)' : ''));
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
    if (grund !== 'teilseite' && grund !== 'leer') abgeschnitten = true;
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

// ── Zweite Teilung: rating × published ───────────────────────────────────────
// Laeuft eine Sternzahl allein schon in die Grenze (5★ am 1.1.: 50 000 und leere
// Seite), braucht es ein zweites Merkmal. `published` ist das einzige weitere
// Listenmerkmal der API. Bleibt jede der zehn Teilmengen unter der Grenze, ist
// die Summe die ECHTE Gesamtzahl — und die echten Kaeuferbewertungen darin sind
// lueckenlos gezaehlt.
if (process.env.GEGENTEST === '2') {
  console.log('\n── Teilung rating × published ──');
  let summe = 0;
  let echt = 0;
  let abgeschnitten = false;
  const gesehen = new Set();
  const echteZeilen = [];
  for (const r of [1, 2, 3, 4, 5]) {
    for (const pub of ['true', 'false']) {
      const { liste, grund } = await lesen({ rating: r, published: pub }, false);
      const zr = zaehlen(liste);
      summe += zr.gesamt;
      if (grund !== 'teilseite' && grund !== 'leer') abgeschnitten = true;
      for (const rev of liste) {
        if (gesehen.has(rev.id)) continue;
        gesehen.add(rev.id);
        const u = urteil(rev);
        if (u.echt) {
          echt += 1;
          const t = rev.product_title || rev.product_handle
            || (rev.product_external_id ? `Produkt ${rev.product_external_id}` : 'Shop-Bewertung');
          echteZeilen.push(`    ${rev.rating}★ ${String(rev.created_at).slice(0, 10)} ${rev.source}/${rev.verified} ${String(t).slice(0, 55)}`);
        }
      }
      console.log(`  ${r}★ published=${pub.padEnd(5)} ${String(zr.gesamt).padStart(6)}  (Ende: ${grund})`);
    }
  }
  console.log(`\n  Summe der zehn Teilmengen: ${summe} (verschiedene Kennungen: ${gesehen.size})`);
  console.log(`  ECHTE Kaeuferbewertungen : ${echt}`);
  for (const zl of echteZeilen.sort().reverse()) console.log(zl);
  if (abgeschnitten) {
    console.log('\n  🚨 Eine Teilmenge ist weiter abgeschnitten — auch diese Zahl ist eine Untergrenze.');
  } else {
    console.log('\n  ✅ Keine Teilmenge lief in die Grenze — das ist die vollstaendige Zahl.');
    console.log(echt >= SCHWELLE
      ? `  Die Schwelle ${SCHWELLE} waere erreicht — der Entscheid gehoert dem Besitzer.`
      : `  Schwelle ${SCHWELLE} nicht erreicht — die Sperre LX-STERNE-0712 bleibt.`);
  }
}
