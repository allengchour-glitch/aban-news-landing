// produktseite_erster_bildschirm.mjs — stehen auf der Produktseite am Handy Preis und HAUPT-Kaufknopf im ersten Bildschirm? (21.12.2026, Befund B2)
//
// ANLASS: dropship/KAUFSTRECKE-2112.md B2 — am Handy (390×844) Titel/Preis bei y≈620, Hauptkaufknopf bei y=1037–1577.
// Vorbild: automation/kollektion_erster_bildschirm.mjs (K1, LX-KOLLKOPF-HANDY-1712). NUR MESSEN, nichts ändern.
//
// WAS ES MISST (echter Chromium /opt/pw-browsers/chromium, iPhone-Kennung, Cookie-Banner NICHT weggeklickt = Erstbesuch):
//   Handy 390×844 bei scrollY = 0: Oberkante/Unterkante von H1, Preis (erster product-price in main, NICHT in der Kaufleiste),
//   Hauptkaufknopf (button[name=add] im buy-buttons-Block, NICHT .sticky-add-to-cart__button), Höhe von Ankündigungsband,
//   Kopfzeile, Galerie (+ Thumbnails/Punkte), Brotkrumen und JEDES Kind von product-details mit Höhe (= wer frisst den Platz).
//   Dazu: ob die Kaufleiste (sticky) im ersten Bildschirm sichtbar ist und was ihr Knopf sagt.
//   Desktop 1440×900: Screenshot des ersten Bildschirms → SHA-256 + Layout-Fingerabdruck (Rechtecke der Schlüsselelemente),
//   damit eine spätere Handy-Änderung nachweislich den Desktop NICHT verändert (--vergleich).
//   Urteil «im ersten Bildschirm» = Unterkante ≤ min(844, Cookie-Oberkante, Kaufleisten-Oberkante) und Oberkante ≥ 0 (reine Funktion `urteil`).
//   ZWEI Handy-Zustände: (1) beim Laden — auf Produktseiten ist der Cookie-Banner dann NOCH NICHT da (er kommt erst nach dem
//   ersten Scrollen oder nach 20 s, layout/theme.liquid «lxZeigen»); (2) «mit Banner» — das Gerät wartet bis 23 s auf den Banner
//   (ohne neuen Abruf) und misst bei scrollY = 0 erneut. Beide stehen in der Schlusszeile.
//
//   /opt/node22/bin/node tools/produktseite_erster_bildschirm.mjs --selbsttest        (offline: reine Funktionen + lokale HTML-Köder)
//   /opt/node22/bin/node tools/produktseite_erster_bildschirm.mjs [--json DATEI] [--bild ORDNER] [--vergleich basis.json] [--pause MS] [--nur-handy|--nur-desktop]
//       [--css DATEI (Simulation: Stilregel im Browser nachladen)] [--theme ID (Vorschau ?preview_theme_id=, prüft window.Shopify.theme.id)] [URL ...]
//       ohne URL: die 4 Testprodukte aus B2. Schlusszeile «PDP-ERSTER-BILDSCHIRM: Preis n/4 · Kaufknopf n/4 …».
//
// CLOUDFLARE: Chromium direkt von unserer IP bekommt 429 «Just a moment». Darum gehen ALLE luxestyle.ch-Anfragen des
// Browsers über curl (Proxy), alles andere (cdn.shopify.com …) direkt; Tracking-Beacons werden mit 204 beantwortet.
// Zwischen den Seiten wartet das Gerät (--pause, Standard 8 s), damit die Abrufe sparsam bleiben.
import { pathToFileURL } from 'node:url';
import { execFile } from 'node:child_process';
import crypto from 'node:crypto';
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';

const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1';
const BASIS = 'https://luxestyle.ch';
export const CHROME = '/opt/pw-browsers/chromium';
const PLAYWRIGHT = '/opt/node22/lib/node_modules/playwright/index.mjs';
export const TESTPRODUKTE = ['fitness-tracker-activeband-herzfrequenz-schrit-635800', 'herren-cargo-hose-trail-multi-pocket-outdoor',
  'herren-uhr-mit-automatikwerk-614000', 'plusch-berner-sennenhund-70-cm-fga41665'].map((h) => `${BASIS}/products/${h}`);
export const HANDY = { name: 'handy-844', w: 390, h: 844, handy: true };
export const DESKTOP = { name: 'desktop-900', w: 1440, h: 900, handy: false };
const BEACON = [/facebook\.com\/tr/, /analytics\.tiktok\.com\/api\//, /google-analytics\.com\/(g|j)\/collect/, /google\.com\/ccm\/collect/,
  /googleadservices\.com\/pagead/, /doubleclick\.net/, /ct\.pinterest\.com/, /a\.klaviyo\.com\/client/, /clarity\.ms\/collect/, /monorail/];

/** Reine Funktion: ist ein Element ganz sichtbar? box {top,bottom} relativ zum Fenster; Deckel (Cookie-Banner, Kaufleiste) oder null. */
export function urteil(box, fensterHoehe, ...deckel) {
  if (!box || typeof box.top !== 'number' || typeof box.bottom !== 'number') return { ja: false, grund: 'nicht gefunden' };
  let grenze = fensterHoehe; let wer = 'Fenster';
  for (const d of deckel) {
    if (d && typeof d.top === 'number' && d.top > 0 && d.top < grenze) { grenze = d.top; wer = d.name || 'Deckel'; }
  }
  if (box.top < 0) return { ja: false, grund: 'über dem Fenster' };
  if (box.bottom <= grenze) return { ja: true, grund: wer === 'Fenster' ? 'im Fenster' : `über ${wer}`, luft: Math.round(grenze - box.bottom) };
  return { ja: false, grund: box.top < grenze ? `angeschnitten (${wer})` : `unterhalb (${wer})`, fehlt: Math.round(box.bottom - grenze) };
}

/** Im Browser ausgeführt (als String übergeben): misst die Lage. Muss ohne Closure-Variablen auskommen. */
export function messeImBrowser() {
  const sicht = (e) => { if (!e) return false; const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.display !== 'none' && s.visibility !== 'hidden' && s.opacity !== '0'; };
  const box = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return { top: Math.round(r.top), bottom: Math.round(r.bottom), hoehe: Math.round(r.height), links: Math.round(r.left), breite: Math.round(r.width), text: [...(e.innerText || e.getAttribute('aria-label') || '').replace(/\s+/g, ' ').trim()].slice(0, 50).join('') }; }; // nach Zeichen, nicht UTF-16 (sonst halbe Emojis)
  // sichtbarer Knopftext: textContent enthält auch versteckte Varianten («In den Warenkorb legen (1)» neben «Auswählen»)
  const sichtText = (e) => { const t = [...e.querySelectorAll('*')].filter((x) => !x.children.length && sicht(x)).map((x) => x.textContent.trim()).filter(Boolean).join(' ');
    const ps = ['::before', '::after'].map((q) => (getComputedStyle(e, q).content || '').replace(/^["']|["']$/g, '')).filter((c) => c && c !== 'none' && c !== 'normal').join(' ');
    return ((e.innerText || '').trim() || t || ps || e.getAttribute('aria-label') || '').replace(/\s+/g, ' ').trim().slice(0, 40); };
  const inLeiste = (e) => !!e.closest('sticky-add-to-cart, .sticky-add-to-cart, .sticky-add-to-cart__bar, product-card, .product-grid__item, header, dialog, product-recommendations, .product-recommendations');
  const main = document.querySelector('main') || document.body;
  const h1 = [...main.querySelectorAll('h1')].find(sicht) || null;
  const preis = [...main.querySelectorAll('product-price, .price')].filter((e) => sicht(e) && /CHF|€|\d/.test(e.innerText) && !inLeiste(e))
    .sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top)[0] || null;
  const knoepfe = [...main.querySelectorAll('button[name="add"], .add-to-cart-button, button[type="submit"][name="add"]')]
    .filter((e) => sicht(e) && !inLeiste(e) && !e.classList.contains('sticky-add-to-cart__button'))
    .sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top);
  const knopf = knoepfe[0] || null;
  const ck = document.querySelector('#lx-cookie-banner');
  const leiste = document.querySelector('.sticky-add-to-cart__bar');
  const leisteKnopf = document.querySelector('.sticky-add-to-cart__button');
  const band = document.querySelector('.announcement-bar') || document.querySelector('[class*="announcement"]');
  const kopf = document.querySelector('#header-component') || document.querySelector('header');
  const galerie = document.querySelector('main media-gallery') || document.querySelector('main .product-information__media') || document.querySelector('main [class*="media-gallery"]');
  const bc = document.querySelector('main nav.lux-bc');
  const details = document.querySelector('main .product-details') || (h1 && h1.closest('[class*="product-details"]'));
  const kinder = [];
  if (details) {
    // die direkten Block-Kinder (Horizon packt Blöcke in .group-block-content o. ä.) — die tiefste Ebene mit ≥ 3 sichtbaren Kindern
    let ebene = details; for (let i = 0; i < 4; i++) { const k = [...ebene.children].filter(sicht); if (k.length >= 3) break; if (k.length === 1) ebene = k[0]; else break; }
    for (const k of [...ebene.children].filter(sicht)) {
      const b = box(k); const cls = (k.className && typeof k.className === 'string' ? k.className : '').split(/\s+/).filter((c) => /block|lux|price|buy|variant|text|group|divider|judge|jdgm|shopify-block/.test(c)).slice(0, 3).join('.');
      kinder.push({ tag: k.tagName.toLowerCase(), id: (k.id || '').slice(0, 60), cls, top: b.top, hoehe: b.hoehe, text: [...b.text].slice(0, 40).join('') });
    }
  }
  const galBox = box(galerie);
  const thumbs = galerie ? [...galerie.querySelectorAll('.slideshow-controls, slideshow-controls, .media-gallery__thumbnails, [class*="thumbnail"], [class*="dots"]')].filter(sicht).map(box).slice(0, 3) : [];
  const erstesBild = galerie ? [...galerie.querySelectorAll('img')].find(sicht) : null;
  return {
    h1: box(h1), preis: box(preis), knopf: box(knopf), knopfZahl: knoepfe.length,
    cookie: sicht(ck) ? { name: 'Cookie-Banner', ...box(ck) } : null,
    leiste: sicht(leiste) ? { name: 'Kaufleiste', ...box(leiste), knopf: (() => { const sa = leiste.closest('sticky-add-to-cart'); const d = sa ? sa.dataset : {};
      // LX-KAUFLEISTE-0312: der sichtbare Text «Auswählen» kommt aus CSS (data-lx-waehlen), nicht aus dem DOM-Text
      if (d.lxWaehlen === 'true') return 'Auswählen (1. Tipp springt zur Auswahl)';
      return (leisteKnopf ? sichtText(leisteKnopf) : '') || 'In den Warenkorb'; })() } : null,
    band: sicht(band) ? box(band) : null, kopf: sicht(kopf) ? box(kopf) : null, galerie: galBox,
    galerieBild: erstesBild ? { ...box(erstesBild), natur: `${erstesBild.naturalWidth}×${erstesBild.naturalHeight}` } : null,
    thumbs, brotkrumen: sicht(bc) ? box(bc) : null, detailsTop: details ? box(details).top : null, kinder,
    liquidFehler: /Liquid error/i.test(document.body.innerText), titel: h1 ? h1.innerText.trim().slice(0, 60) : '',
    scrollHoehe: document.documentElement.scrollHeight,
  };
}

/** Fingerabdruck des Desktop-Layouts (reine Funktion über das Mess-Ergebnis) — gegen Pixelrauschen robust. */
export function fingerabdruck(m) {
  const r = (b) => (b ? [b.top, b.bottom, b.links ?? 0, b.breite ?? 0] : null);
  return JSON.stringify({ h1: r(m.h1), preis: r(m.preis), knopf: r(m.knopf), band: r(m.band), kopf: r(m.kopf), galerie: r(m.galerie) });
}

function curlRoute() {
  return async (route) => {
    const req = route.request(); const u = req.url();
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'pdp')); const body = path.join(dir, 'b'), hdr = path.join(dir, 'h');
    const args = ['-sS', '--max-time', '45', '-o', body, '-D', hdr, '--compressed', '-X', req.method()];
    if (process.env.HTTPS_PROXY) args.push('-x', process.env.HTTPS_PROXY);
    const h = await req.allHeaders();
    // KEIN user-agent: mit Browser-Kennung liefert Cloudflare unserer IP 403 «Just a moment» (gemessen 21.12.), mit curl-Kennung 200
    for (const k of ['content-type', 'accept', 'x-requested-with', 'referer', 'cookie']) if (h[k]) args.push('-H', `${k}: ${h[k]}`);
    const pd = req.postDataBuffer(); if (pd) { const pf = path.join(dir, 'p'); fs.writeFileSync(pf, pd); args.push('--data-binary', '@' + pf); }
    args.push(u);
    await new Promise((r) => execFile('curl', args, { maxBuffer: 1e8 }, () => r()));
    try {
      const raw = fs.readFileSync(hdr, 'utf8').split(/\r?\n\r?\n/).filter(Boolean).pop();
      const lines = raw.split(/\r?\n/); const status = +lines[0].split(' ')[1];
      const headers = {}; const sc = [];
      for (const l of lines.slice(1)) { const i = l.indexOf(':'); if (i < 0) continue; const k = l.slice(0, i).toLowerCase().trim(); if (k === 'set-cookie') { sc.push(l.slice(i + 1).trim()); continue; } if (['content-encoding', 'transfer-encoding', 'content-length', 'content-security-policy'].includes(k)) continue; headers[k] = l.slice(i + 1).trim(); }
      if (sc.length) headers['set-cookie'] = sc.join('\n');
      await route.fulfill({ status, headers, body: fs.readFileSync(body) });
    } catch { try { await route.abort(); } catch { /* weg */ } }
    fs.rmSync(dir, { recursive: true, force: true });
  };
}

async function starte() {
  const { chromium } = await import(PLAYWRIGHT);
  const { startArgumente } = await import(new URL('./browser.mjs', import.meta.url).href);
  return chromium.launch({ executablePath: CHROME, args: startArgumente() });
}

async function kontext(browser, fenster) {
  const ctx = await browser.newContext({ viewport: { width: fenster.w, height: fenster.h }, deviceScaleFactor: fenster.handy ? 2 : 1,
    isMobile: fenster.handy, hasTouch: fenster.handy, userAgent: fenster.handy ? IPHONE : undefined, reducedMotion: 'reduce', locale: 'de-CH' });
  const cr = curlRoute();
  await ctx.route('**/*', (r) => {
    const u = r.request().url();
    if (BEACON.some((rx) => rx.test(u))) return r.fulfill({ status: 204, body: '' });
    if (/^https:\/\/(www\.)?luxestyle\.ch\//.test(u)) return cr(r);
    return r.continue();
  });
  return ctx;
}

export async function messeSeite(browser, url, fenster, bild, { css = null, theme = null } = {}) {
  const ctx = await kontext(browser, fenster);
  const p = await ctx.newPage();
  // --css: SIMULATION — eine Stilregel wird im Browser nachgeladen (nichts im Theme geändert), um Werte vor dem Schreiben zu prüfen.
  if (css) await p.addInitScript((t) => { const f = () => { const s = document.createElement('style'); s.id = 'lx-sim-css'; s.textContent = t; document.head.appendChild(s); };
    if (document.head) f(); else document.addEventListener('DOMContentLoaded', f); }, css);
  // --theme: Vorschau einer UNVERÖFFENTLICHTEN Theme-Kopie; im Ergebnis bleibt die Original-URL (für --vergleich).
  const ziel = theme ? `${url}${url.includes('?') ? '&' : '?'}preview_theme_id=${theme}` : url;
  try {
    const resp = await p.goto(ziel, { waitUntil: 'load', timeout: 150000 });
    await p.waitForTimeout(3000);
    await p.evaluate(() => window.scrollTo(0, 0));
    await p.waitForTimeout(400);
    const m = await p.evaluate(`(${messeImBrowser.toString()})()`);
    if (bild && fenster.handy) await p.screenshot({ path: bild, fullPage: false, animations: 'disabled', caret: 'hide' });
    // Zweiter Zustand am Handy: MIT sichtbarem Cookie-Banner. Auf Produktseiten erscheint er erst nach dem ersten Scrollen
    // oder nach 20 s (layout/theme.liquid «lxZeigen», 07.10.2026) — beim Laden ist er also NICHT da. Wir warten auf ihn
    // (kein neuer Seitenabruf) und messen bei scrollY = 0 noch einmal.
    let mitBanner = null;
    if (fenster.handy) {
      const da = await p.waitForFunction(() => { const b = document.querySelector('#lx-cookie-banner'); return b && getComputedStyle(b).display !== 'none'; }, null, { timeout: 23000 }).then(() => true).catch(() => false);
      await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(500);
      const m2 = await p.evaluate(`(${messeImBrowser.toString()})()`);
      if (bild) await p.screenshot({ path: bild.replace(/\.png$/, '-banner.png'), fullPage: false, animations: 'disabled', caret: 'hide' });
      mitBanner = { bannerErschienen: da, cookie: m2.cookie, leiste: m2.leiste, preis: m2.preis, knopf: m2.knopf,
        urteilPreis: urteil(m2.preis, fenster.h, m2.cookie, m2.leiste), urteilKnopf: urteil(m2.knopf, fenster.h, m2.cookie, m2.leiste) };
    }
    let hash = null;
    if (!fenster.handy) {
      // Pixelrauschen weg: das Ankündigungsband wechselt alle 6 s den Text (gemessen 21.12.: zwei Bilder derselben Ladung
      // unterschieden sich NUR in y 18–53) → Band-Text und Cookie-Banner werden maskiert; das Layout prüft der Fingerabdruck.
      const png = await p.screenshot({ path: bild || undefined, fullPage: false, animations: 'disabled', caret: 'hide',
        mask: [p.locator('.announcement-bar__slides'), p.locator('#lx-cookie-banner')], maskColor: '#ff00ff' });
      hash = crypto.createHash('sha256').update(png).digest('hex');
    }
    const titelSeite = await p.title();
    const themeIst = await p.evaluate(() => (window.Shopify && window.Shopify.theme) ? String(window.Shopify.theme.id) : null).catch(() => null);
    return { url, fenster: fenster.name, themeIst, sim: !!css, http: resp ? resp.status() : null, seitentitel: titelSeite.slice(0, 60), ...m, hash,
      fingerabdruck: fingerabdruck(m),
      urteilPreis: urteil(m.preis, fenster.h, m.cookie, m.leiste), urteilKnopf: urteil(m.knopf, fenster.h, m.cookie, m.leiste),
      urteilPreisOhneDeckel: urteil(m.preis, fenster.h), urteilKnopfOhneDeckel: urteil(m.knopf, fenster.h), mitBanner };
  } catch (e) {
    return { url, fenster: fenster.name, fehler: String(e).slice(0, 200), urteilPreis: { ja: false, grund: 'Ladefehler' }, urteilKnopf: { ja: false, grund: 'Ladefehler' } };
  } finally { await ctx.close(); }
}

// ---------- Selbsttest (offline) ----------
/** Ein lokales Horizon-ähnliches Gerüst. schieben = px Platz zwischen Galerie und Titel/Preis (Köder «Preis künstlich nach unten»). */
export function koederHtml({ schieben = 0, galerie = 300, zwischen = 120, leisteImBild = true, cookie = true } = {}) {
  return `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{margin:0;font:16px sans-serif}
  .announcement-bar{height:36px;background:#222;color:#fff}#header-component{display:block;height:56px;background:#eee}
  media-gallery{display:block;height:${galerie}px;background:#ccc}.sticky-add-to-cart__bar{position:fixed;left:8px;right:8px;bottom:12px;height:62px;background:#111;color:#fff}
  #lx-cookie-banner{position:fixed;left:0;right:0;bottom:90px;height:120px;background:#ffe}</style></head><body>
  <div class="announcement-bar">Gratis-Versand</div><header-component id="header-component">Kopf</header-component>
  <main><div class="product-information"><media-gallery><img alt="" width="390" height="${galerie}" style="width:100%;height:${galerie}px"></media-gallery>
  <div class="product-details"><div class="group-block-content">
   <nav class="lux-bc">Home › Uhren</nav><div style="height:${schieben}px"></div>
   <div class="text-block"><h1>Testuhr</h1></div><div class="price-block"><product-price>CHF 43.90</product-price></div>
   <div class="variant-block" style="height:${zwischen}px">Varianten</div>
   <div class="buy-buttons-block"><button name="add" class="add-to-cart-button button">In den Warenkorb</button></div>
   <product-card><product-price>CHF 1.00</product-price></product-card>
  </div></div></div></main>
  ${leisteImBild ? '<sticky-add-to-cart><div class="sticky-add-to-cart__bar"><product-price>CHF 43.90</product-price><button class="sticky-add-to-cart__button add-to-cart-button" name="add">Auswählen</button></div></sticky-add-to-cart>' : ''}
  ${cookie ? '<div id="lx-cookie-banner">Cookies</div>' : ''}</body></html>`;
}

async function selbsttest({ browserTest = true } = {}) {
  let ok = 0; const f = [];
  const p = (n, b) => (b ? ok++ : f.push(n));
  // reine Funktion
  p('Preis 600–630 in 844 → ja', urteil({ top: 600, bottom: 630 }, 844).ja === true);
  p('KOEDER Knopf 1037–1089 → nein', urteil({ top: 1037, bottom: 1089 }, 844).ja === false);
  p('KOEDER unter dem Cookie-Banner (700–722, Banner 650) → nein', urteil({ top: 700, bottom: 722 }, 844, { name: 'Cookie-Banner', top: 650 }).ja === false);
  p('KOEDER unter der Kaufleiste (780–830, Leiste 770) → nein', urteil({ top: 780, bottom: 830 }, 844, null, { name: 'Kaufleiste', top: 770 }).ja === false);
  p('der niedrigere Deckel gewinnt (Banner 700, Leiste 770, Preis 690–710 → nein, über Banner)', urteil({ top: 690, bottom: 710 }, 844, { name: 'Cookie-Banner', top: 700 }, { name: 'Kaufleiste', top: 770 }).grund === 'angeschnitten (Cookie-Banner)');
  p('Deckel ausserhalb des Fensters wird ignoriert', urteil({ top: 600, bottom: 630 }, 844, { top: 900 }).ja === true);
  p('KOEDER nichts gefunden → nein', urteil(null, 844).ja === false);
  p('KOEDER über dem Fenster → nein', urteil({ top: -40, bottom: -10 }, 844).ja === false);
  p('fehlt-Pixel korrekt (1037–1089, Leiste 770 → 319)', urteil({ top: 1037, bottom: 1089 }, 844, null, { name: 'Kaufleiste', top: 770 }).fehlt === 319);
  p('Fingerabdruck ändert sich, wenn der Knopf wandert', fingerabdruck({ knopf: { top: 1, bottom: 2 } }) !== fingerabdruck({ knopf: { top: 1, bottom: 3 } }));
  p('4 Testprodukte', TESTPRODUKTE.length === 4 && TESTPRODUKTE.every((u) => u.includes('/products/')));
  if (browserTest) {
    // lokale HTML-Köder durch DIESELBE Mess-Funktion im echten Chromium
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'pdp-st'));
    const browser = await starte();
    try {
      const lauf = async (opts) => {
        const datei = path.join(dir, `k${Math.random().toString(36).slice(2)}.html`); fs.writeFileSync(datei, koederHtml(opts));
        const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
        const pg = await ctx.newPage(); await pg.goto(pathToFileURL(datei).href);
        const m = await pg.evaluate(`(${messeImBrowser.toString()})()`); await ctx.close();
        return { m, preis: urteil(m.preis, 844, m.cookie, m.leiste), knopf: urteil(m.knopf, 844, m.cookie, m.leiste) };
      };
      const gut = await lauf({ schieben: 0, galerie: 300, zwischen: 80 });
      p('lokal: kompaktes Gerüst → Preis ja', gut.preis.ja === true);
      p('lokal: kompaktes Gerüst → Knopf ja', gut.knopf.ja === true);
      p('lokal: Knopf ist der Hauptknopf, NICHT der Kaufleisten-Knopf', gut.m.knopf && gut.m.knopf.text === 'In den Warenkorb');
      p('lokal: Preis ist NICHT der Kartenpreis (CHF 1.00)', gut.m.preis && /43\.90/.test(gut.m.preis.text));
      p('lokal: Band 36 / Kopf 56 / Galerie 300 gemessen', gut.m.band?.hoehe === 36 && gut.m.kopf?.hoehe === 56 && gut.m.galerie?.hoehe === 300);
      p('lokal: Kinder von product-details erkannt (≥ 5)', gut.m.kinder.length >= 5);
      const geschoben = await lauf({ schieben: 900, galerie: 300, zwischen: 80 });
      p('GEGENPROBE lokal: Preis künstlich 900 px nach unten → Preis NEIN', geschoben.preis.ja === false);
      p('GEGENPROBE lokal: dann auch Knopf NEIN', geschoben.knopf.ja === false);
      const nurKnopf = await lauf({ schieben: 0, galerie: 300, zwischen: 600 });
      p('GEGENPROBE lokal: Preis ja, Knopf weit unten → Knopf NEIN', nurKnopf.preis.ja === true && nurKnopf.knopf.ja === false);
      const ohne = await lauf({ schieben: 0, galerie: 300, zwischen: 80, leisteImBild: false, cookie: false });
      p('lokal: ohne Banner/Leiste keine Deckel', ohne.m.cookie === null && ohne.m.leiste === null);
    } finally { await browser.close(); fs.rmSync(dir, { recursive: true, force: true }); }
  }
  console.log(`SELBSTTEST ${f.length ? 'FEHLER' : 'OK'} (${ok} bestanden, ${f.length} gescheitert)`);
  for (const x of f) console.log('  ✗ ' + x);
  return f.length === 0;
}

const kurz = (b) => (b ? `${b.top}–${b.bottom}` : '—');

async function main(argv) {
  if (argv.includes('--selbsttest')) return (await selbsttest({ browserTest: !argv.includes('--ohne-browser') })) ? 0 : 1;
  let args = [...argv];
  const opt = (k) => { const i = args.indexOf(k); if (i < 0) return null; const v = args[i + 1]; args.splice(i, 2); return v; };
  const jsonOut = opt('--json'), bildOrdner = opt('--bild'), vergleich = opt('--vergleich'); const pause = Number(opt('--pause') ?? 8000);
  const cssDatei = opt('--css'), theme = opt('--theme'); const css = cssDatei ? fs.readFileSync(cssDatei, 'utf8') : null;
  const nurHandy = args.includes('--nur-handy'), nurDesktop = args.includes('--nur-desktop'); args = args.filter((a) => a !== '--nur-handy' && a !== '--nur-desktop');
  const urls = args.length ? args : TESTPRODUKTE;
  if (bildOrdner) fs.mkdirSync(bildOrdner, { recursive: true });
  const browser = await starte();
  const erg = [];
  try {
    for (const [i, u] of urls.entries()) {
      for (const fe of nurHandy ? [HANDY] : nurDesktop ? [DESKTOP] : [HANDY, DESKTOP]) {
        if (erg.length) await new Promise((r) => setTimeout(r, pause));
        const r = await messeSeite(browser, u, fe, bildOrdner ? `${bildOrdner}/${i}-${fe.name}.png` : null, { css, theme });
        if (theme && r.themeIst && r.themeIst !== String(theme)) { r.fehler = `Vorschau zeigt Theme ${r.themeIst} statt ${theme}`; }
        erg.push(r);
        const pfad = u.replace(BASIS, '').slice(0, 46);
        if (fe.handy) console.log(`${fe.name} ${pfad.padEnd(46)} http ${r.http ?? '-'} band ${r.band?.hoehe ?? '-'} kopf ${r.kopf?.hoehe ?? '-'} galerie ${r.galerie ? r.galerie.top + '+' + r.galerie.hoehe : '-'} h1 ${kurz(r.h1)} preis ${kurz(r.preis)} → ${r.urteilPreis.ja ? 'JA' : 'nein'} · knopf ${kurz(r.knopf)} → ${r.urteilKnopf.ja ? 'JA' : 'nein'}${r.urteilKnopf.fehlt ? ' (fehlt ' + r.urteilKnopf.fehlt + ')' : ''} · cookie ${r.cookie?.top ?? '-'} leiste ${r.leiste ? r.leiste.top + ' «' + r.leiste.knopf + '»' : '-'} · MIT BANNER (${r.mitBanner?.cookie?.top ?? 'keiner'}): preis ${r.mitBanner?.urteilPreis.ja ? 'JA' : 'nein'} knopf ${r.mitBanner?.urteilKnopf.ja ? 'JA' : 'nein'}${r.fehler ? ' FEHLER ' + r.fehler : ''}`);
        else console.log(`${fe.name} ${pfad.padEnd(46)} http ${r.http ?? '-'} hash ${r.hash ? r.hash.slice(0, 16) : '-'} knopf ${kurz(r.knopf)} preis ${kurz(r.preis)}${r.fehler ? ' FEHLER ' + r.fehler : ''}`);
      }
    }
  } finally { await browser.close(); }
  const h = erg.filter((r) => r.fenster === HANDY.name);
  const zeile = `PDP-ERSTER-BILDSCHIRM: Preis ${h.filter((r) => r.urteilPreis.ja).length}/${h.length} · Kaufknopf ${h.filter((r) => r.urteilKnopf.ja).length}/${h.length} im ersten Bildschirm (390×844 beim Laden, Kaufleiste als Deckel)`
    + ` · mit Cookie-Banner Preis ${h.filter((r) => r.mitBanner?.urteilPreis.ja).length}/${h.length} Knopf ${h.filter((r) => r.mitBanner?.urteilKnopf.ja).length}/${h.length}`
    + ` · ohne Deckel Preis ${h.filter((r) => r.urteilPreisOhneDeckel?.ja).length}/${h.length} Knopf ${h.filter((r) => r.urteilKnopfOhneDeckel?.ja).length}/${h.length}`
    + (erg.some((r) => r.fehler) ? ' · ⚠️ Ladefehler' : '') + (erg.some((r) => r.liquidFehler) ? ' · ⚠️ Liquid error' : '');
  console.log(zeile);
  let desktopGleich = null;
  if (vergleich) {
    const alt = JSON.parse(fs.readFileSync(vergleich, 'utf8')).erg.filter((r) => r.fenster === DESKTOP.name);
    const neu = erg.filter((r) => r.fenster === DESKTOP.name);
    desktopGleich = neu.map((n) => { const a = alt.find((x) => x.url === n.url); return { url: n.url, hashGleich: !!a && a.hash === n.hash, layoutGleich: !!a && a.fingerabdruck === n.fingerabdruck }; });
    for (const d of desktopGleich) console.log(`DESKTOP-VERGLEICH ${d.url.replace(BASIS, '')}: Pixel ${d.hashGleich ? 'gleich' : 'ANDERS'} · Layout ${d.layoutGleich ? 'gleich' : 'ANDERS ⚠️'}`);
  }
  if (jsonOut) fs.writeFileSync(jsonOut, JSON.stringify({ zeit: new Date().toISOString(), zeile, desktopGleich, erg }, null, 1));
  if (erg.some((r) => r.fehler)) return 2;
  if (desktopGleich && desktopGleich.some((d) => !d.layoutGleich)) return 4;
  return 0;
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) main(process.argv.slice(2)).then((c) => process.exit(c));
