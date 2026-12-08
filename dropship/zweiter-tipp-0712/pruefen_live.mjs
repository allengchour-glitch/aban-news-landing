// Kaufleiste am Handy (assets/sticky-add-to-cart.js, A1 seit 03.12.): «zweiter Tipp legt die angezeigte Ausführung in den Warenkorb» — Messung im ECHTEN Browser
// (Handy 390×844, Touch, frischer Kontext), vorher UND nachher dieselbe Messung.
//   LABEL=vorher node dropship/zweiter-tipp-0712/pruefen_live.mjs [/products/<handle> …]    → messung_vorher.json (Vorgabe: LED-Leuchte, Cardigan, Kristall-Set)
//   LABEL=nachher node dropship/zweiter-tipp-0712/pruefen_live.mjs                          → messung_nachher.json
//   LABEL=probe  JS_DATEI=<lokale Kopie von sticky-add-to-cart.js> node …                   liefert die Datei NUR in diesen Browser (page.route), schreibt nichts im Shop = Vorabtest
//   BILD_DIR=<ordner>  speichert Bildschirmfotos (Vorgabe: keine) · BREITE=360  andere Fensterbreite (Vorgabe 390)
// Je Seite: 0 Ausgangslage (Leiste, Knopftext, Warenkorb) · 1 Tipp 1 → springt die Seite zur Auswahl? Warenkorb unverändert? · 2 Tipp 2 → Warenkorb 0 → 1 mit der angezeigten Ausführung?
//   3 Gegenprobe: eigene Wahl einer anderen Ausführung, dann Tipp → legt genau diese ein · Leere den Test-Warenkorb nach jeder Seite wieder.
// Bot-Schutz des Shops: ≥ 10 s zwischen Seitenaufrufen, bei 429/403 100 s Pause und ein zweiter Versuch. Legt nur Test-Warenkörbe im frischen Browser an (keine Bestellung).
import { starte } from '../../tools/browser.mjs';
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';

const hier = path.dirname(fileURLToPath(import.meta.url));
const LABEL = process.env.LABEL || 'probe';
const BREITE = Number(process.env.BREITE || 390);
const PFADE = process.argv.slice(2).filter((a) => a.startsWith('/')).length ? process.argv.slice(2).filter((a) => a.startsWith('/'))
  : ['/products/led-wasserwellen-projektionsleuchte-677504', '/products/cardigan-mit-kapuze-und-vier-knopfen-638100'];
const warte = (ms) => new Promise((r) => setTimeout(r, ms));
const OUT = process.env.OUT_DIR || hier;

const lesen = (p) => p.evaluate(() => {
  const T = (e) => (e ? e.innerText.replace(/\s+/g, ' ').trim().slice(0, 120) : null);
  const host = document.querySelector('sticky-add-to-cart'); const bar = document.querySelector('.sticky-add-to-cart__bar');
  const knopf = document.querySelector('sticky-add-to-cart [ref="addToCartButton"]');
  const inhalt = knopf ? knopf.querySelector('.add-to-cart-text__content') : null;
  const pseudo = inhalt ? ['::before', '::after'].map((x) => { const c = getComputedStyle(inhalt, x).content; return c && c !== 'none' && c !== 'normal' ? c.replace(/^"|"$/g, '') : ''; }).join('') : '';
  const pk = document.querySelector('variant-picker'); const pb = pk ? pk.getBoundingClientRect() : null;
  const kopf = document.querySelector('header-component, header'); const kb = kopf ? kopf.getBoundingClientRect() : null;
  const kopfPos = kopf ? getComputedStyle(kopf).position : null; const oben = kopfPos === 'sticky' || kopfPos === 'fixed' ? (kb ? kb.bottom : 0) : 0;
  const bb = bar ? bar.getBoundingClientRect() : null; const unten = bb && bb.top < innerHeight ? bb.top : innerHeight;
  const sicht = pb ? Math.max(0, Math.min(pb.bottom, unten) - Math.max(pb.top, oben)) : 0;
  const hauptKnopf = document.querySelector('product-form-component [ref="addToCartButton"]'); const hk = hauptKnopf ? hauptKnopf.getBoundingClientRect() : null;
  const kb2 = knopf ? knopf.getBoundingClientRect() : null;
  return {
    scrollY: Math.round(scrollY),
    leiste: { stuck: bar?.dataset.stuck ?? null, y: bb ? Math.round(bb.top) : null, h: bb ? Math.round(bb.height) : null },
    host: host ? { leiste: host.dataset.lxLeiste, waehlen: host.dataset.lxWaehlen ?? null, bereit: host.dataset.lxBereit ?? null, verfuegbar: host.dataset.variantAvailable } : null,
    knopfText: T(knopf), knopfInhaltDom: T(inhalt), knopfPseudo: pseudo, knopfAria: knopf ? knopf.getAttribute('aria-label') : null,
    knopfBox: kb2 ? { x: Math.round(kb2.x), w: Math.round(kb2.width), h: Math.round(kb2.height), r: Math.round(kb2.right) } : null,
    ausfuehrungInLeiste: T(document.querySelector('.sticky-add-to-cart__variant')), titelInLeiste: T(document.querySelector('.sticky-add-to-cart__title')), preisInLeiste: T(document.querySelector('.sticky-add-to-cart__price')),
    gewaehlt: [...document.querySelectorAll('variant-picker input:checked')].map((r) => r.value),
    auswahl: pb ? { oben: Math.round(pb.top), hoehe: Math.round(pb.height), sichtbarPx: Math.round(sicht) } : null,
    hauptKnopfImBild: hk ? hk.top < innerHeight && hk.bottom > 0 : null,
    breite: document.documentElement.scrollWidth,
  };
});
const warenkorb = (p) => p.evaluate(() => fetch('/cart.js').then((r) => r.json()).then((c) => ({ stueck: c.item_count, zeilen: c.items.map((i) => ({ titel: i.variant_title, id: i.variant_id, menge: i.quantity })) }))).catch(() => ({ stueck: -1, zeilen: [] }));

async function seite(browser, pfad) {
  const z = { pfad, breite: BREITE };
  for (let versuch = 1; versuch <= 2; versuch++) {
    const ctx = await browser.newContext({ viewport: { width: BREITE, height: 844 }, isMobile: true, hasTouch: true });
    const p = await ctx.newPage(); const fehler = []; p.on('pageerror', (e) => fehler.push(String(e).slice(0, 140)));
    if (process.env.JS_DATEI) {   // Vorabtest: die geänderte Datei nur diesem Browser ausliefern
      const neu = fs.readFileSync(process.env.JS_DATEI, 'utf8');
      await p.route(/\/assets\/sticky-add-to-cart\.js/, (route) => route.fulfill({ status: 200, contentType: 'application/javascript; charset=utf-8', headers: { 'access-control-allow-origin': '*', 'cache-control': 'no-store' }, body: neu }));
    }
    const r = await p.goto('https://luxestyle.ch' + pfad, { waitUntil: 'load', timeout: 90000 }).catch(() => null);
    z.status = r ? r.status() : 'FEHLER';
    if (!r || r.status() === 429 || r.status() === 403) { await ctx.close(); await warte(100000); continue; }
    await p.waitForTimeout(4500);
    z.start = await lesen(p); z.warenkorbStart = await warenkorb(p);
    const knopf = p.locator('sticky-add-to-cart [ref="addToCartButton"]').first();
    const sichtbar = async () => knopf.isVisible().catch(() => false);
    if (!(await sichtbar())) { z.fehler = 'Leiste nicht sichtbar'; z.jsFehler = fehler; await ctx.close(); break; }
    // Tipp 1
    await knopf.tap({ timeout: 8000 }).catch((e) => fehler.push('Tipp1: ' + e.message.slice(0, 80)));
    await p.waitForTimeout(2200);
    z.nachTipp1 = await lesen(p); z.warenkorbNachTipp1 = await warenkorb(p);
    if (process.env.BILD_DIR) await p.screenshot({ path: path.join(process.env.BILD_DIR, `zt_${LABEL}_${BREITE}_${pfad.split('/').pop().slice(0, 18)}_tipp1.png`) }).catch(() => {});
    // Tipp 2
    z.leisteNachTipp1Sichtbar = await sichtbar();
    if (z.leisteNachTipp1Sichtbar) {
      await knopf.tap({ timeout: 8000 }).catch((e) => fehler.push('Tipp2: ' + e.message.slice(0, 80)));
      await p.waitForTimeout(3000);
      z.nachTipp2 = await lesen(p); z.warenkorbNachTipp2 = await warenkorb(p);
      if (process.env.BILD_DIR) await p.screenshot({ path: path.join(process.env.BILD_DIR, `zt_${LABEL}_${BREITE}_${pfad.split('/').pop().slice(0, 18)}_tipp2.png`) }).catch(() => {});
    }
    await p.evaluate(() => fetch('/cart/clear.js', { method: 'POST' })).catch(() => {});
    z.jsFehler = fehler;
    await ctx.close();
    break;
  }
  return z;
}

const browser = await starte();
const ergebnis = { label: LABEL, zeit: new Date().toISOString(), breite: BREITE, jsDatei: process.env.JS_DATEI ? path.basename(process.env.JS_DATEI) : null, seiten: [] };
try {
  let erste = true;
  for (const pfad of PFADE) { if (!erste) await warte(10000); erste = false; ergebnis.seiten.push(await seite(browser, pfad)); }
} finally { await browser.close(); }
fs.writeFileSync(path.join(OUT, `messung_${LABEL}${BREITE !== 390 ? '_' + BREITE : ''}.json`), JSON.stringify(ergebnis, null, 1));
const k = (x) => x ? `${x.knopfPseudo || x.knopfInhaltDom || '(Symbol)'}` : '–';
for (const s of ergebnis.seiten) {
  console.log(`\n== ${s.pfad} (HTTP ${s.status}, ${s.breite} px)${s.fehler ? ' — ' + s.fehler : ''}`);
  if (!s.start) continue;
  console.log(`  0 Start: Leiste ${s.start.leiste.stuck} y${s.start.leiste.y} h${s.start.leiste.h} · host ${JSON.stringify(s.start.host)} · Knopf «${k(s.start)}» · Ausführung «${s.start.ausfuehrungInLeiste}» · Warenkorb ${s.warenkorbStart.stueck}`);
  console.log(`  1 nach Tipp 1: scrollY ${s.nachTipp1.scrollY} · Auswahl im Bild ${s.nachTipp1.auswahl ? s.nachTipp1.auswahl.sichtbarPx + '/' + s.nachTipp1.auswahl.hoehe : '–'} px · host ${JSON.stringify(s.nachTipp1.host)} · Knopf «${k(s.nachTipp1)}» (Box ${JSON.stringify(s.nachTipp1.knopfBox)}) · aria «${s.nachTipp1.knopfAria}» · Warenkorb ${s.warenkorbNachTipp1.stueck} · Leiste noch sichtbar: ${s.leisteNachTipp1Sichtbar}`);
  if (s.nachTipp2) console.log(`  2 nach Tipp 2: Warenkorb ${s.warenkorbNachTipp2.stueck} ${JSON.stringify(s.warenkorbNachTipp2.zeilen)} · scrollY ${s.nachTipp2.scrollY} · Knopf «${k(s.nachTipp2)}»`);
  if (s.jsFehler?.length) console.log('  JS-Fehler ' + JSON.stringify(s.jsFehler));
}
