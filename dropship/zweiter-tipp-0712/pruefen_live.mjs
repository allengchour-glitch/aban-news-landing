// Kaufleiste am Handy (assets/sticky-add-to-cart.js, A1 seit 03.12.): «zweiter Tipp legt die angezeigte Ausführung in den Warenkorb» — Messung im ECHTEN Browser
// (Handy 390×844, Touch, frischer Kontext je Seite), vorher UND nachher dieselbe Messung.
//   LABEL=vorher node dropship/zweiter-tipp-0712/pruefen_live.mjs [/products/<handle> …]    → messung_vorher.json
//   LABEL=nachher node dropship/zweiter-tipp-0712/pruefen_live.mjs                          → messung_nachher.json
//   LABEL=probe JS_DATEI=<lokale neue Fassung> node …     liefert die Datei NUR diesem Browser (page.route), schreibt nichts im Shop = Vorabtest (Fassung erzeugen: apply.mjs --ausgabe <datei>)
//   OUT_DIR=<ordner>  Ort der JSON-Datei (Vorgabe: dieser Ordner) · BILD_DIR=<ordner>  Bildschirmfotos (Vorgabe: keine) · ABSTAND=<Sekunden zwischen Seiten, Vorgabe 14>
// Seiten (Vorgabe): LED-Leuchte (hohe Auswahl: die Leiste bleibt nach Tipp 1 stehen), Halskette Rosée (10 Ausführungen), Cardigan (kurze Auswahl: nach Tipp 1 kommt der Hauptknopf ins Bild und die
//   Leiste tritt ab — gewollt), Rizinus-Wickel (Kontrolle, data-lx-leiste='aus': Verhalten darf sich NICHT ändern).
// Je Seite: 0 Ausgangslage · 1 Tipp 1 → Sprung zur Auswahl? Warenkorb unverändert? Knopftext · 2 (wenn die Leiste noch steht) Tipp 2 → Warenkorb 0 → 1 mit der angezeigten Ausführung?
//   3 nur nach Tipp 1: Leiste bei 360 und 320 px Breite (Knopf rechts bündig, nichts quer). Der Test-Warenkorb wird nach jeder Seite wieder geleert.
// Bot-Schutz des Shops: ≥ 10 s zwischen Seitenaufrufen, bei 429/403 100 s Pause und ein zweiter Versuch (die Test-IP wird mit anderen Wächtern geteilt: 429 kommt auch bei wenigen Aufrufen vor).
import { starte } from '../../tools/browser.mjs';
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';

const hier = path.dirname(fileURLToPath(import.meta.url));
const LABEL = process.env.LABEL || 'probe';
const ABSTAND = Number(process.env.ABSTAND || 14) * 1000;
const STANDARD = [
  { pfad: '/products/led-wasserwellen-projektionsleuchte-677504', art: 'hoch' },
  { pfad: '/products/halskette-rosee-kristall-tropfen-silber', art: 'hoch' },
  { pfad: '/products/cardigan-mit-kapuze-und-vier-knopfen-638100', art: 'kurz' },
  { pfad: '/products/rizinusol-wickel-wiederverwendbar-bauch-nacken', art: 'kontrolle' },
];
const args = process.argv.slice(2).filter((a) => a.startsWith('/'));
const SEITEN = args.length ? args.map((pfad) => ({ pfad, art: 'frei' })) : STANDARD;
const warte = (ms) => new Promise((r) => setTimeout(r, ms));
const OUT = process.env.OUT_DIR || hier;
const kurz = (pfad) => pfad.split('/').pop().slice(0, 18);

const lesen = (p) => p.evaluate(() => {
  const T = (e) => (e ? e.innerText.replace(/\s+/g, ' ').trim().slice(0, 120) : null);
  const host = document.querySelector('sticky-add-to-cart'); const bar = document.querySelector('.sticky-add-to-cart__bar');
  const knopf = document.querySelector('sticky-add-to-cart [ref="addToCartButton"]');
  const inhalt = knopf ? knopf.querySelector('.add-to-cart-text__content') : null;
  const pseudo = (x) => { if (!inhalt) return ''; const c = getComputedStyle(inhalt, x).content; return c && c !== 'none' && c !== 'normal' ? c.replace(/^"|"$/g, '') : ''; };
  const pk = document.querySelector('variant-picker'); const pb = pk ? pk.getBoundingClientRect() : null;
  const kopf = document.querySelector('header-component, header'); const kb = kopf ? kopf.getBoundingClientRect() : null;
  const kopfPos = kopf ? getComputedStyle(kopf).position : null; const oben = kopfPos === 'sticky' || kopfPos === 'fixed' ? (kb ? kb.bottom : 0) : 0;
  const bb = bar ? bar.getBoundingClientRect() : null; const unten = bb && bb.top < innerHeight ? bb.top : innerHeight;
  const sicht = pb ? Math.max(0, Math.min(pb.bottom, unten) - Math.max(pb.top, oben)) : 0;
  const hauptKnopf = document.querySelector('product-form-component [ref="addToCartButton"]'); const hk = hauptKnopf ? hauptKnopf.getBoundingClientRect() : null;
  const k2 = knopf ? knopf.getBoundingClientRect() : null;
  const preis = document.querySelector('.sticky-add-to-cart__price'); const pr = preis ? preis.getBoundingClientRect() : null;
  return {
    scrollY: Math.round(scrollY),
    leiste: { stuck: bar?.dataset.stuck ?? null, y: bb ? Math.round(bb.top) : null, h: bb ? Math.round(bb.height) : null, unten: bb ? Math.round(bb.bottom) : null },
    host: host ? { leiste: host.dataset.lxLeiste, waehlen: host.dataset.lxWaehlen ?? null, bereit: host.dataset.lxBereit ?? null, verfuegbar: host.dataset.variantAvailable } : null,
    knopfText: T(knopf), knopfZeile1: pseudo('::before'), knopfZeile2: pseudo('::after'), knopfAria: knopf ? knopf.getAttribute('aria-label') : null,
    knopfBox: k2 ? { x: Math.round(k2.x), w: Math.round(k2.width), h: Math.round(k2.height), r: Math.round(k2.right) } : null,
    preisBox: pr ? { x: Math.round(pr.x), w: Math.round(pr.width), r: Math.round(pr.right) } : null,
    ausfuehrungInLeiste: T(document.querySelector('.sticky-add-to-cart__variant')), preisInLeiste: T(preis),
    gewaehlt: [...document.querySelectorAll('variant-picker input:checked')].map((r) => r.value),
    auswahl: pb ? { oben: Math.round(pb.top), hoehe: Math.round(pb.height), sichtbarPx: Math.round(sicht) } : null,
    hauptKnopfImBild: hk ? hk.top < innerHeight && hk.bottom > 0 : null,
    breite: document.documentElement.scrollWidth, fensterBreite: innerWidth,
  };
});
const warenkorb = (p) => p.evaluate(() => fetch('/cart.js').then((r) => r.json()).then((c) => ({ stueck: c.item_count, zeilen: c.items.map((i) => ({ titel: i.variant_title, id: i.variant_id, menge: i.quantity })) }))).catch(() => ({ stueck: -1, zeilen: [] }));

async function seite(browser, ziel) {
  const z = { pfad: ziel.pfad, art: ziel.art };
  for (let versuch = 1; versuch <= 2; versuch++) {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
    const p = await ctx.newPage(); const fehler = []; p.on('pageerror', (e) => fehler.push(String(e).slice(0, 200)));
    if (process.env.JS_DATEI) {   // Vorabtest: die geänderte Datei nur diesem Browser ausliefern
      const neu = fs.readFileSync(process.env.JS_DATEI, 'utf8');
      await p.route(/\/assets\/sticky-add-to-cart\.js/, (route) => route.fulfill({ status: 200, contentType: 'application/javascript; charset=utf-8', headers: { 'access-control-allow-origin': '*', 'cache-control': 'no-store' }, body: neu }));
    }
    const r = await p.goto('https://luxestyle.ch' + ziel.pfad, { waitUntil: 'load', timeout: 90000 }).catch(() => null);
    z.status = r ? r.status() : 'FEHLER';
    if (!r || r.status() === 429 || r.status() === 403) { await ctx.close(); await warte(100000); continue; }
    await p.waitForTimeout(4500);
    z.start = await lesen(p); z.warenkorbStart = await warenkorb(p);
    z.jsDateiGeladen = process.env.JS_DATEI ? await p.evaluate(() => !!document.getElementById('lx-kaufleiste-zweiter-tipp-0712')) : undefined;
    z.stilBlockDa = await p.evaluate(() => !!document.getElementById('lx-kaufleiste-zweiter-tipp-0712'));
    const knopf = p.locator('sticky-add-to-cart [ref="addToCartButton"]').first();
    const steht = async () => (await knopf.isVisible().catch(() => false)) && (await p.evaluate(() => document.querySelector('.sticky-add-to-cart__bar')?.dataset.stuck === 'true'));
    if (!(await steht())) { z.fehler = 'Leiste steht nicht'; z.jsFehler = fehler; await ctx.close(); break; }
    // Tipp 1
    await knopf.tap({ timeout: 8000 }).catch((e) => fehler.push('Tipp1: ' + e.message.split('\n')[0].slice(0, 100)));
    await p.waitForTimeout(2400);
    z.nachTipp1 = await lesen(p); z.warenkorbNachTipp1 = await warenkorb(p);
    if (process.env.BILD_DIR) await p.screenshot({ path: path.join(process.env.BILD_DIR, `zt_${LABEL}_${kurz(ziel.pfad)}_tipp1.png`) }).catch(() => {});
    // andere Fensterbreiten NACH Tipp 1 (gleiche Seite, nur das Fenster wird schmaler)
    if (ziel.art === 'hoch' && z.nachTipp1.host?.bereit === 'true') {
      z.breiten = {};
      for (const w of [360, 320]) {
        await p.setViewportSize({ width: w, height: 760 }); await p.waitForTimeout(700);
        const m = await lesen(p); m.leisteSichtbar = m.leiste.stuck === 'true';
        z.breiten[w] = { knopfBox: m.knopfBox, preisBox: m.preisBox, breite: m.breite, fensterBreite: m.fensterBreite, leiste: m.leiste, zeile1: m.knopfZeile1, zeile2: m.knopfZeile2, ueberlappt: !!(m.knopfBox && m.preisBox && m.preisBox.r > m.knopfBox.x), knopfRechtsBuendig: m.knopfBox ? m.knopfBox.r <= w : null };
        if (process.env.BILD_DIR) await p.screenshot({ path: path.join(process.env.BILD_DIR, `zt_${LABEL}_${kurz(ziel.pfad)}_${w}.png`), clip: { x: 0, y: 760 - 150, width: w, height: 150 } }).catch(() => {});
      }
      await p.setViewportSize({ width: 390, height: 844 }); await p.waitForTimeout(600);
    }
    // Tipp 2 — nur wenn die Leiste nach Tipp 1 noch steht
    z.leisteNachTipp1Steht = await steht();
    if (z.leisteNachTipp1Steht) {
      await knopf.tap({ timeout: 8000 }).catch((e) => fehler.push('Tipp2: ' + e.message.split('\n')[0].slice(0, 100)));
      await p.waitForTimeout(3000);
      z.nachTipp2 = await lesen(p); z.warenkorbNachTipp2 = await warenkorb(p);
      if (process.env.BILD_DIR) await p.screenshot({ path: path.join(process.env.BILD_DIR, `zt_${LABEL}_${kurz(ziel.pfad)}_tipp2.png`) }).catch(() => {});
    }
    await p.evaluate(() => fetch('/cart/clear.js', { method: 'POST' })).catch(() => {});
    z.warenkorbGeleert = (await warenkorb(p)).stueck;
    z.jsFehler = fehler;
    await ctx.close();
    break;
  }
  return z;
}

const browser = await starte();
const ergebnis = { label: LABEL, zeit: new Date().toISOString(), jsDatei: process.env.JS_DATEI ? path.basename(process.env.JS_DATEI) : null, seiten: [] };
try {
  let erste = true;
  for (const ziel of SEITEN) { if (!erste) await warte(ABSTAND); erste = false; ergebnis.seiten.push(await seite(browser, ziel)); }
} finally { await browser.close(); }
fs.writeFileSync(path.join(OUT, `messung_${LABEL}.json`), JSON.stringify(ergebnis, null, 1));
const k = (x) => (x ? `«${[x.knopfZeile1, x.knopfZeile2].filter(Boolean).join(' / ') || x.knopfText || '(Symbol)'}»` : '–');
for (const s of ergebnis.seiten) {
  console.log(`\n== ${s.pfad} [${s.art}] (HTTP ${s.status})${s.fehler ? ' — ' + s.fehler : ''}`);
  if (!s.start) continue;
  console.log(`  0 Start: Leiste ${s.start.leiste.stuck} y${s.start.leiste.y} · host ${JSON.stringify(s.start.host)} · Knopf ${k(s.start)} · Ausführung «${s.start.ausfuehrungInLeiste}» · Warenkorb ${s.warenkorbStart.stueck}`);
  console.log(`  1 nach Tipp 1: scrollY ${s.nachTipp1.scrollY} · Auswahl im Bild ${s.nachTipp1.auswahl ? s.nachTipp1.auswahl.sichtbarPx + '/' + s.nachTipp1.auswahl.hoehe : '–'} px · Leiste ${s.nachTipp1.leiste.stuck} · host ${JSON.stringify(s.nachTipp1.host)} · Knopf ${k(s.nachTipp1)} ${JSON.stringify(s.nachTipp1.knopfBox)} · aria «${s.nachTipp1.knopfAria}» · Hauptknopf im Bild ${s.nachTipp1.hauptKnopfImBild} · Warenkorb ${s.warenkorbNachTipp1.stueck}`);
  if (s.breiten) for (const [w, b] of Object.entries(s.breiten)) console.log(`    ${w} px: Knopf ${JSON.stringify(b.knopfBox)} Preis ${JSON.stringify(b.preisBox)} · scrollWidth ${b.breite}/${b.fensterBreite} · Überlappung ${b.ueberlappt} · Leiste ${b.leiste.stuck}`);
  if (s.nachTipp2) console.log(`  2 nach Tipp 2: Warenkorb ${s.warenkorbNachTipp2.stueck} ${JSON.stringify(s.warenkorbNachTipp2.zeilen)} · Knopf ${k(s.nachTipp2)}`);
  else console.log(`  2 Leiste nach Tipp 1 ${s.leisteNachTipp1Steht ? 'steht noch' : 'abgetreten (Hauptknopf im Bild)'} — kein Tipp 2`);
  if (s.jsFehler?.length) console.log('  JS-Fehler ' + JSON.stringify(s.jsFehler));
}
