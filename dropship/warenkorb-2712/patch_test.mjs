// node dropship/warenkorb-2712/patch_test.mjs            (Liquid-Teil nur mit LIQUIDJS=<Ordner mit node_modules/liquidjs>)
// Prüft an Auszügen des Live-Designs vom 27.12.2026: Betrag bis CHF 50, Balken, Reihe zum Dazulegen, Freigabe fertiger FR-Seiten,
// dazu das Einspielen gegen eine Attrappe (Trockenlauf, Schreiben, Rücknahme, fremde Änderung).
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { DATEIEN, OHNE_FR, patch, rueckpatch, istGepatcht } from './patch.mjs';
import { lauf } from './apply.mjs';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const A = { 'layout/theme.liquid': 'theme.auszug.liquid', 'snippets/cart-summary.liquid': 'cart-summary.auszug.liquid', 'snippets/lx-warenkorb-ergaenzung.liquid': 'lx-warenkorb-ergaenzung.liquid' };
const alt = Object.fromEntries(DATEIEN.map((n) => [n, fs.readFileSync(path.join(HIER, 'auszug', A[n]), 'utf8')]));
const neu = Object.fromEntries(DATEIEN.map((n) => [n, patch(n, alt[n])]));
let n = 0;
const gleich = (a, b, m) => { assert.deepEqual(a, b, m); n++; };

// ── Ersetzen ────────────────────────────────────────────────────────────────
for (const d of DATEIEN) {
  gleich(istGepatcht(d, alt[d]), false, d + ' vorher');
  gleich(istGepatcht(d, neu[d]), true, d + ' nachher');
  assert.throws(() => patch(d, neu[d]), /0-mal/, d + ' zweimal'); n++;
  assert.throws(() => patch(d, alt[d] + alt[d]), /2-mal/, d + ' doppelt'); n++;
}
for (const m of ['LUX-WARENKORB-EINIG', 'LX-WICKEL-KOMBI-2212', 'LX-MR-0312', 'LUX-CHLAGER-KORB', 'LX-DIGITAL2-0312', 'VERSAND=490']) gleich(neu['layout/theme.liquid'].includes(m), true, 'Marke ' + m);
for (const m of ['LUX-GRATISVERSAND-HINWEIS', 'LX-WICKEL-KOMBI-2212', 'LUX-CHLAGER-KORB']) gleich(neu['snippets/cart-summary.liquid'].includes(m), true, 'Marke ' + m);
gleich(neu['snippets/lx-warenkorb-ergaenzung.liquid'].includes('LX-WK-ERGAENZUNG-1612'), true, 'Marke Reihe');

// ── Leiste (Skript) ─────────────────────────────────────────────────────────
const skript = (t) => { const a = t.indexOf('<script>\n(function(){\n  var SCHWELLE') + 8; return t.slice(a, t.indexOf('</script>', a)); };
const uebersetzung = (t) => { const a = t.indexOf('<script>/* LX-FR-WARENKORB-0312') + 8, w = {}; new Function('window', t.slice(a, t.indexOf('</script>', a)))(w); return w.__T; };
function leiste(quelle, cart, merkmal = {}, { land = 'CH', fr = false } = {}) {
  let html = null;
  const el = { set innerHTML(v) { html = v; }, get innerHTML() { return html; } };
  const anker = { parentNode: { insertBefore() {} } };
  const doc = {
    documentElement: {},
    querySelectorAll: (s) => (s === '.luxe-ship-bar' ? [] : [anker]),
    querySelector: (s) => (Object.keys(merkmal).some((k) => s.includes(k)) ? {} : null),
    createElement: () => el,
    addEventListener() {},
  };
  const w = { fetch: () => Promise.resolve({}) };
  const code = skript(quelle).replaceAll('{{ localization.country.iso_code }}', land).replace("document.addEventListener('DOMContentLoaded',refresh);", 'window.__r=render;');
  new Function('window', 'document', 'MutationObserver', 'fetch', 'setTimeout', code)(w, doc, class { observe() {} }, w.fetch, () => 0);
  w.__r(cart);
  if (html === null) return null;
  if (fr) for (const [de, f] of uebersetzung(quelle)) html = html.split(de).join(f);
  return { text: html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim(), breite: (html.match(/width:(-?\d+)%/) || [])[1] ?? null };
}
const korb = (nach, vor = nach, mehr = {}) => ({ item_count: 1, items_subtotal_price: vor, original_total_price: vor, total_price: nach, items: [], ...mehr });
const T = 'layout/theme.liquid';
gleich(leiste(alt[T], korb(4480, 4480, { kein_mr: false, wickel: true })).text.includes('14.03'), true, 'alter Fehler nachgestellt');
for (const [name, k, betrag, breite] of [
  ['Wickel-Set und Lampe', korb(4480, 4480, { kein_mr: false, wickel: true }), '5.20', '89'],
  ['Mengenrabatt-Artikel', korb(2490, 2490, { kein_mr: false }), '25.10', '49'],
  ['zwei mit 5 % Rabatt', korb(4731, 4980, { kein_mr: false }), '2.69', '94'],
  ['ohne Mengenrabatt', korb(4190, 4190, { kein_mr: true }), '8.10', '83'],
  ['ein Rappen fehlt', korb(4999, 4999, { kein_mr: true }), '0.01', '99'],
  ['Rabattcode', korb(4212, 5200, { kein_mr: false }), '7.88', '84'],
  ['Merkmale aus der Seite', korb(4480), '5.20', '89'],
]) {
  const r = leiste(neu[T], k, name.startsWith('Merkmale') ? { 'data-lux-wickel': 1 } : {});
  gleich(r.text.startsWith(`🚚 Noch CHF ${betrag} bis zum Gratis-Versand (ab CHF 50 nach Rabatt)`), true, `${name}: ${r.text}`);
  gleich(r.breite, breite, name + ' Balken');
  gleich(r.text.includes(`= CHF ${((k.total_price + 490) / 100).toFixed(2)}`), true, name + ' Summe');
}
gleich(leiste(neu[T], korb(5000)).text, '🎉 Gratis-Versand gesichert · Du zahlst CHF 50.00', 'genau 50');
gleich(leiste(neu[T], korb(3490, 3490, { alle_chlager: true })).text, '🎉 Gratis-Versand in der Schweiz · Ware ab Schweizer Lager · Du zahlst CHF 34.90', 'Schweizer Lager');
const karte = leiste(neu[T], { ...korb(5490), items: [{ requires_shipping: false, final_line_price: 2500 }, { requires_shipping: true, final_line_price: 2990 }] });
gleich([karte.text.includes('Noch CHF 20.10 Ware'), karte.breite], [true, '59'], 'Geschenkkarte zählt nicht mit');
gleich(leiste(neu[T], { ...korb(2500), requires_shipping: false }).text.includes('Digitale Zustellung'), true, 'nur Geschenkkarte');
gleich(leiste(neu[T], { item_count: 0 }), null, 'leerer Korb');

// ── Liechtenstein: CHF 14.90 je Bestellung, keine Gratisgrenze ──────────────
const li = (k, o = {}) => leiste(neu[T], k, {}, { land: 'LI', ...o });
gleich(leiste(alt[T], korb(5190), {}, { land: 'LI' }).text.includes('Gratis-Versand gesichert'), true, 'alter Fehler Liechtenstein nachgestellt');
for (const [name, k, summe] of [['Wecker', korb(5190), '66.80'], ['Wickel-Set', korb(2290), '37.80'], ['Beispielkorb', korb(4480), '59.70'], ['genau 50', korb(5000), '64.90'], ['grosser Korb', korb(20000), '214.90']]) {
  gleich(li(k), { text: `🚚 Versand nach Liechtenstein CHF 14.90 · Geschätzter Gesamtbetrag inkl. Versand CHF ${summe}`, breite: null }, 'LI ' + name);
}
gleich(li(korb(5190), { fr: true }).text, '🚚 Livraison au Liechtenstein CHF 14.90 · Total estimé, livraison comprise CHF 66.80', 'LI französisch');
gleich(li(korb(3490, 3490, { alle_chlager: true })).text, '🎉 Gratis-Versand nach Liechtenstein · Ware ab Schweizer Lager · Du zahlst CHF 34.90', 'LI Schweizer Lager');
gleich(li(korb(3490, 3490, { alle_chlager: true }), { fr: true }).text, '🎉 Livraison gratuite au Liechtenstein · articles de l’entrepôt suisse · Vous payez CHF 34.90', 'LI Schweizer Lager französisch');
gleich(li({ ...korb(5490), items: [{ requires_shipping: false, final_line_price: 2500 }, { requires_shipping: true, final_line_price: 2990 }] }).text.endsWith('CHF 69.80'), true, 'LI Geschenkkarte und Ware');
gleich(li({ ...korb(2500), requires_shipping: false }).text.includes('Digitale Zustellung'), true, 'LI nur Geschenkkarte');
gleich(leiste(neu[T], korb(4480), {}, { fr: true }).text.startsWith('🚚 Encore CHF 5.20 pour la livraison gratuite'), true, 'Schweiz französisch');
gleich(leiste(neu[T], korb(3490, 3490, { alle_chlager: true }), {}, { fr: true }).text.startsWith('🎉 Livraison gratuite en Suisse'), true, 'Schweizer Lager französisch');

// ── ohne die Google-Freigabe für Französisch ────────────────────────────────
const ohneFr = patch(T, alt[T], OHNE_FR);
gleich([ohneFr.includes(OHNE_FR), ohneFr.includes('LX-BALKEN-2712'), ohneFr.includes('LX-LI-2712')], [false, true, true], 'Teil weggelassen');
gleich([istGepatcht(T, ohneFr, OHNE_FR), istGepatcht(T, ohneFr)], [true, false], 'Teilstand erkannt');

// ── Rücknahme ohne Sicherung ────────────────────────────────────────────────
for (const d of DATEIEN) {
  gleich(rueckpatch(d, neu[d]) === alt[d], true, d + ' rückwärts');
  assert.throws(() => rueckpatch(d, alt[d]), /0-mal/, d + ' schon alt'); n++;
}
gleich(rueckpatch(T, ohneFr, OHNE_FR) === alt[T], true, 'Teilstand rückwärts');

// ── Liquid-Teile ────────────────────────────────────────────────────────────
let Liquid = null;
if (process.env.LIQUIDJS) Liquid = createRequire(path.resolve(process.env.LIQUIDJS) + '/')('liquidjs').Liquid;
if (Liquid) {
  const eng = new Liquid({ strictFilters: true, jsTruthy: false });
  eng.registerFilter('money', (v) => 'CHF ' + (v / 100).toFixed(2));
  eng.registerFilter('image_url', (v) => String(v));
  eng.registerFilter('image_tag', (v) => `<img src="${v}">`);
  const glatt = (h) => h.replace(/<style>[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
  const zeile = (tags, preis) => ({ product: { tags }, requires_shipping: true, final_line_price: preis, product_id: 999 });
  const cart = (nach, vor, items, mehr = {}) => ({ item_count: items.length, items, total_price: nach, items_subtotal_price: vor, original_total_price: vor, requires_shipping: true, ...mehr });
  const summe = (q, c, spr = 'de') => glatt(eng.parseAndRenderSync(q, { cart: c, request: { locale: { iso_code: spr } } }));
  const S = 'snippets/cart-summary.liquid';
  const wl = cart(4480, 4480, [zeile(['wickel-kombi', 'mengenrabatt-a'], 2290), zeile([], 2190)]);
  gleich(summe(alt[S], wl).includes('CHF 14.03'), true, 'alter Fehler in der Zeile');
  gleich(summe(neu[S], wl), '🚚 Versand in der Schweiz CHF 4.90 · noch CHF 5.20 bis zum Gratisversand (ab CHF 50 nach Rabatt)', 'Zeile DE');
  gleich(summe(neu[S], wl, 'fr').includes('encore CHF 5.20'), true, 'Zeile FR');
  gleich(summe(neu[S], cart(4731, 4980, [zeile(['mengenrabatt-a'], 4731)])).includes('noch CHF 2.69 bis'), true, 'Zeile mit Rabatt');
  gleich(summe(neu[S], cart(5000, 5000, [zeile([], 5000)])).includes('Gratisversand inklusive'), true, 'Zeile ab 50');
  gleich(summe(neu[S], cart(3490, 3490, [zeile(['profil-ch-lager'], 3490)])).includes('Ware ab Schweizer Lager'), true, 'Zeile Schweizer Lager');
  const summeLi = (c, spr = 'de') => glatt(eng.parseAndRenderSync(neu[S], { cart: c, request: { locale: { iso_code: spr } }, localization: { country: { iso_code: 'LI' } } }));
  gleich(summeLi(cart(5190, 5190, [zeile([], 5190)])), '🚚 Versand nach Liechtenstein CHF 14.90 pro Bestellung', 'Zeile LI');
  gleich(summeLi(cart(5190, 5190, [zeile([], 5190)]), 'fr'), '🚚 Livraison au Liechtenstein CHF 14.90 par commande', 'Zeile LI französisch');
  gleich(summeLi(cart(3490, 3490, [zeile(['profil-ch-lager'], 3490)])), '🚚 Gratis-Versand nach Liechtenstein · Ware ab Schweizer Lager', 'Zeile LI Schweizer Lager');

  const W = 'snippets/lx-warenkorb-ergaenzung.liquid';
  const art = (id, preis, tags = [], mehr = {}) => ({ id, title: 'Artikel ' + id, price: preis, tags, available: true, 'gift_card?': false, media: [1, 2], url: '/p/' + id, selected_or_first_available_variant: { id: id * 10, price: preis, requires_shipping: true }, ...mehr });
  const reihe = (q, c, L, spr = 'de') => {
    const h = eng.parseAndRenderSync(q, { cart: c, collections: { 'warenkorb-ergaenzung': { products_count: L.length, products: L } }, localization: { country: { iso_code: 'CH' } }, routes: { cart_url: '/cart', cart_add_url: '/cart/add' }, request: { locale: { iso_code: spr } } });
    return { kopf: glatt((h.match(/<p class="lx-wke__kopf">([\s\S]*?)<\/p>/) || ['', ''])[1]), preise: [...h.matchAll(/lx-wke__preis">CHF ([\d.]+)</g)].map((m) => m[1]) };
  };
  const L = [art(1, 1490), art(2, 1590), art(3, 1690), art(4, 1790), art(5, 1990), art(6, 2290)];
  gleich(reihe(neu[W], wl, L), { kopf: '🎁 Mit einem dieser Artikel liefern wir gratis', preise: ['14.90', '15.90', '16.90'] }, 'Reihe reicht');
  gleich(reihe(neu[W], wl, L, 'fr').kopf, '🎁 Avec un de ces articles , la livraison est gratuite', 'Reihe FR');
  gleich(reihe(neu[W], cart(2990, 2990, [zeile(['mengenrabatt-a'], 2990)]), L), { kopf: '🎁 Mit einem dieser Artikel liefern wir gratis', preise: ['22.90'] }, 'nur einer reicht, keine kleineren daneben');
  gleich(reihe(neu[W], cart(1690, 1690, [zeile(['mengenrabatt-a'], 1690)]), L).kopf, '🎁 Kleine Artikel zum Dazulegen', 'keiner reicht');
  gleich(reihe(neu[W], wl, [art(1, 1490, ['mengenrabatt-a']), art(2, 1590, ['mengenrabatt-b']), art(3, 1690, ['wickel-kombi']), art(4, 1790)]).preise, ['17.90'], 'Artikel mit Mengenrabatt nicht in der Reihe');
  gleich(reihe(neu[W], cart(5200, 5200, [zeile(['mengenrabatt-a'], 5200)]), L).preise, [], 'ab 50 keine Reihe');

  const kopf = (q) => q.slice(0, q.indexOf('<!-- ==== -->'));
  const robots = (quelle, spr, vorlage, objekt) => /noindex/.test(eng.parseAndRenderSync(kopf(quelle), { request: { locale: { primary: spr === 'de', iso_code: spr } }, template: { name: vorlage }, [vorlage]: objekt }));
  const mf = (v) => ({ id: 1, metafields: { luxestyle: { fr_fertig: { value: v } } } });
  for (const v of ['product', 'collection', 'article']) {
    gleich(robots(neu[T], 'fr', v, mf('ja')), false, v + ' fertig übersetzt');
    gleich(robots(neu[T], 'fr', v, mf('nein')), true, v + ' nicht fertig');
    gleich(robots(neu[T], 'fr', v, { id: 1, metafields: {} }), true, v + ' ohne Feld');
    gleich(robots(neu[T], 'de', v, { id: 1, metafields: {} }), false, v + ' deutsch');
    gleich(robots(alt[T], 'fr', v, mf('ja')), true, v + ' vorher gesperrt');
  }
  gleich(robots(neu[T], 'en', 'product', mf('ja')), true, 'andere Sprache bleibt gesperrt');
  gleich(robots(neu[T], 'fr', 'blog', { id: 1 }), true, 'Blogübersicht bleibt gesperrt');
  gleich(robots(neu[T], 'fr', 'article', { id: 1001547137409, metafields: {} }), false, 'bisherige Ausnahme bleibt');
}

// ── Einspielen gegen eine Attrappe ──────────────────────────────────────────
function attrappe({ fehler = false, stumm = false } = {}) {
  const S = { dateien: { ...alt }, schreib: 0 };
  const gql = async (q, v) => {
    if (q.startsWith('{themes')) return { themes: { nodes: [{ id: 'gid://shopify/OnlineStoreTheme/77', name: 'Test', role: 'MAIN' }] } };
    if (q.startsWith('mutation')) {
      if (fehler) return { themeFilesUpsert: { upsertedThemeFiles: [], userErrors: [{ message: 'nein' }] } };
      S.schreib += v.f.length; if (!stumm) for (const f of v.f) S.dateien[f.filename] = f.body.value;
      return { themeFilesUpsert: { upsertedThemeFiles: v.f, userErrors: [] } };
    }
    if (q.includes('files(')) return { theme: { files: { nodes: v.f.map((f) => ({ filename: f, body: { content: S.dateien[f] } })) } } };
    return { theme: { id: v.i, name: 'Kopie', role: 'UNPUBLISHED' } };
  };
  return { S, gql };
}
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'wk2712-'));
const leise = () => {};
try {
  const a = attrappe();
  gleich([await lauf({ gql: a.gql, log: leise, live: false, zurueck: false, ordner: tmp }), a.S.schreib], [0, 0], 'Trockenlauf schreibt nicht');
  gleich([await lauf({ gql: a.gql, log: leise, live: true, zurueck: false, ordner: tmp }), a.S.schreib], [0, 3], 'schreibt drei Dateien');
  gleich(a.S.dateien, neu, 'Stand nachher');
  gleich([await lauf({ gql: a.gql, log: leise, live: true, zurueck: false, ordner: tmp }), a.S.schreib], [0, 3], 'zweiter Lauf ändert nichts');
  gleich([await lauf({ gql: a.gql, log: leise, live: false, zurueck: true, ordner: tmp }), a.S.schreib], [0, 3], 'Rücknahme im Trockenlauf');
  a.S.dateien['layout/theme.liquid'] += '<!-- fremd -->';
  await assert.rejects(lauf({ gql: a.gql, log: leise, live: true, zurueck: true, ordner: tmp }), /jemand anderem/); n++;
  a.S.dateien['layout/theme.liquid'] = neu['layout/theme.liquid'];
  gleich([await lauf({ gql: a.gql, log: leise, live: true, zurueck: true, ordner: tmp }), a.S.dateien['layout/theme.liquid'] === alt['layout/theme.liquid']], [0, true], 'Rücknahme');
  gleich(a.S.dateien, alt, 'alter Stand vollständig zurück');
  gleich(await lauf({ gql: attrappe({ fehler: true }).gql, log: leise, live: true, zurueck: false, ordner: tmp }), 1, 'Fehler von Shopify');
  const leer = attrappe(); leer.S.dateien['snippets/cart-summary.liquid'] = '';
  await assert.rejects(lauf({ gql: leer.gql, log: leise, live: true, zurueck: false, ordner: tmp }), /nicht lesbar/); n++;
  await assert.rejects(lauf({ gql: attrappe().gql, log: leise, live: true, zurueck: true, thema: '99', ordner: tmp }), /keine Sicherung/); n++;
} finally { fs.rmSync(tmp, { recursive: true, force: true }); }

console.log(`warenkorb-2712: ${n} Prüfungen ok${Liquid ? '' : ' (Liquid-Teil übersprungen, LIQUIDJS nicht gesetzt)'}`);
