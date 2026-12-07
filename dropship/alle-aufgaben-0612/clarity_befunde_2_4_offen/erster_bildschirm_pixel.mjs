// erster_bildschirm_pixel.mjs — Clarity-Befunde 2 und 4 messen (06.12.2026, Auftrag clarity_befunde_2_4_offen).
//
// ZWEI FRAGEN, EIN SEITENAUFRUF (390 x 844, iPhone-Kennung, tools/browser.mjs, nichts wird gekauft):
//   (4) Preis + Kaufknopf im ERSTEN Bildschirm?  Pixelmessung bei scrollY = 0: Oberkante/Unterkante von Preis, Kaufknopf im
//       Seitenfluss, fest stehender Kaufleiste (.sticky-add-to-cart__bar) und den Versand-/Lieferzeilen.
//   (2) «Doppelter Pixel»? Jede Anfrage an Pixel-Dienste wird mitgeschrieben und gezaehlt (Facebook: Bibliothek, Konfiguration,
//       PageView-Signale, Pixel-IDs). Beacons werden NICHT an die Dienste gesendet, sondern mit einem leeren Treffer beantwortet
//       (kein Eintrag in Facebook/TikTok/Google/Shopify-Analytics durch die Messung, und kein Wiederholen der Bibliothek,
//       weil sie «Erfolg» sieht).
//
//   /opt/node22/bin/node erster_bildschirm_pixel.mjs URL [URL ...]      → JSON auf stdout
//   /opt/node22/bin/node erster_bildschirm_pixel.mjs --selbsttest       → Zaehl-Logik mit Koedern
//
// Die Zaehl-Logik (`zaehlePixel`) ist eine reine Funktion, damit der Selbsttest sie ohne Browser pruefen kann. Gegenprobe im
// Selbsttest: zwei Treffer auf connect.facebook.net (fbevents.js + signals/config derselben ID) sind KEIN Doppel — das war die
// Lesart vom 05.10. («fbevents.js zweimal»); ein zweites fbevents.js, zwei PageViews derselben ID oder eine zweite Pixel-ID MUESSEN
// als Doppel anschlagen.
import { pathToFileURL } from 'node:url';

const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1';

// Beacons (Signale), die NICHT hinausgehen duerfen; Skript-Ladungen bleiben erlaubt, sonst feuert der Pixel gar nicht erst.
export const BEACON = [
  /facebook\.com\/tr\/?\?/, /facebook\.com\/privacy_sandbox\/pixel/,
  /analytics\.tiktok\.com\/api\//, /business-api\.tiktok\.com/,
  /google-analytics\.com\/(g|j)\/collect/, /google\.com\/ccm\/collect/, /googleadservices\.com\/pagead/, /doubleclick\.net/,
  /ct\.pinterest\.com/, /a\.klaviyo\.com\/client/, /clarity\.ms\/collect/, /monorail/, /\/\.well-known\/shopify\/monorail/,
];

const param = (u, k) => { try { return new URL(u).searchParams.get(k); } catch { return null; } };

/** Zaehlt Pixel-Anfragen. urls: Liste von Strings. → Zaehler + Urteil `facebookDoppelt`. */
export function zaehlePixel(urls) {
  const fb = { bibliothek: 0, konfig: [], signale: [] };
  const tt = { bibliothek: [], signale: 0 };
  const google = { skripte: [], collect: 0 };
  const sonst = {};
  for (const u of urls) {
    let m;
    if (/connect\.facebook\.net\/[^/]+\/fbevents\.js/.test(u)) fb.bibliothek++;
    else if ((m = u.match(/connect\.facebook\.net\/signals\/config\/(\d+)/))) fb.konfig.push(m[1]);
    else if (/facebook\.com\/tr\/?\?/.test(u)) fb.signale.push({ id: param(u, 'id'), ev: param(u, 'ev') });
    else if (/analytics\.tiktok\.com\/i18n\/pixel\//.test(u)) tt.bibliothek.push(param(u, 'sdkid') || '?');
    else if (/analytics\.tiktok\.com\/api\//.test(u)) tt.signale++;
    else if ((m = u.match(/googletagmanager\.com\/gtag\/js\?id=([A-Z0-9-]+)/))) google.skripte.push(m[1]);
    else if (/google-analytics\.com\/(g|j)\/collect|google\.com\/ccm\/collect/.test(u)) google.collect++;
    else {
      let h = '';
      try { h = new URL(u).host; } catch { continue; }
      if (/(clarity\.ms|pinterest\.com|pinimg\.com|klaviyo\.com|printful\.com|judge\.me|secomapp|gelato\.tech|cloudfront\.net|shop\.app)/.test(h)) sonst[h] = (sonst[h] || 0) + 1;
    }
  }
  const ids = new Set([...fb.konfig, ...fb.signale.map((s) => s.id).filter(Boolean)]);
  const pageviews = {};
  for (const s of fb.signale) if (s.ev === 'PageView') pageviews[s.id] = (pageviews[s.id] || 0) + 1;
  const gleichePageviews = Object.values(pageviews).some((n) => n > 1);
  const facebookDoppelt = fb.bibliothek > 1 || ids.size > 1 || fb.konfig.length > ids.size || gleichePageviews;
  return { facebook: { ...fb, ids: [...ids], pageviewsJeId: pageviews }, tiktok: tt, google, sonst, facebookDoppelt,
    gruende: [fb.bibliothek > 1 && 'fbevents.js mehr als einmal', ids.size > 1 && 'mehr als eine Pixel-ID',
      fb.konfig.length > ids.size && 'dieselbe Konfiguration mehrfach', gleichePageviews && 'PageView derselben ID mehrfach'].filter(Boolean) };
}

function selbsttest() {
  let ok = 0; const fehler = [];
  const pruefe = (n, b) => (b ? ok++ : fehler.push(n));
  const A = '1676528663551701', B = '999999999999999';
  const lib = 'https://connect.facebook.net/en_US/fbevents.js';
  const cfg = (id) => `https://connect.facebook.net/signals/config/${id}?v=2.9.442&r=stable`;
  const pv = (id) => `https://www.facebook.com/tr/?id=${id}&ev=PageView&dl=https%3A%2F%2Fluxestyle.ch%2F`;
  // Normalfall: Bibliothek + Konfiguration + ein PageView derselben ID — zwei Treffer auf connect.facebook.net, KEIN Doppel
  let z = zaehlePixel([lib, cfg(A), pv(A), 'https://www.clarity.ms/s/0.8.1/clarity.js']);
  pruefe('Normalfall (lib + config + 1 PageView) ist KEIN Doppel', z.facebookDoppelt === false);
  pruefe('Normalfall: 1 Bibliothek, 1 ID', z.facebook.bibliothek === 1 && z.facebook.ids.length === 1);
  // KOEDER: muss ausschlagen
  z = zaehlePixel([lib, lib, cfg(A), pv(A)]);
  pruefe('KOEDER fbevents.js zweimal schlaegt an', z.facebookDoppelt === true && z.gruende.includes('fbevents.js mehr als einmal'));
  z = zaehlePixel([lib, cfg(A), pv(A), pv(A)]);
  pruefe('KOEDER zwei PageViews derselben ID schlagen an', z.facebookDoppelt === true && z.gruende.includes('PageView derselben ID mehrfach'));
  z = zaehlePixel([lib, cfg(A), cfg(B), pv(A), pv(B)]);
  pruefe('KOEDER zweite Pixel-ID schlaegt an', z.facebookDoppelt === true && z.gruende.includes('mehr als eine Pixel-ID'));
  z = zaehlePixel([lib, cfg(A), cfg(A), pv(A)]);
  pruefe('KOEDER dieselbe Konfiguration zweimal schlaegt an', z.facebookDoppelt === true);
  // Gegenprobe: Ereignisse mit anderem Namen derselben ID sind keine PageView-Doppel
  z = zaehlePixel([lib, cfg(A), pv(A), `https://www.facebook.com/tr/?id=${A}&ev=ViewContent`, `https://www.facebook.com/tr/?id=${A}&ev=AddToCart`]);
  pruefe('GEGENPROBE PageView + ViewContent + AddToCart derselben ID ist KEIN Doppel', z.facebookDoppelt === false);
  // Rauschen aus anderen Diensten darf Facebook nicht beruehren
  z = zaehlePixel(['https://www.googletagmanager.com/gtag/js?id=GT-WVRZQPLZ', 'https://www.googletagmanager.com/gtag/js?id=GT-WVRZQPLZ',
    'https://analytics.tiktok.com/i18n/pixel/events.js?sdkid=D8EQE4JC77UAEKHUJCM0&lib=ttq']);
  pruefe('GEGENPROBE zwei gtag-Skripte sind kein Facebook-Doppel', z.facebookDoppelt === false && z.google.skripte.length === 2);
  pruefe('TikTok-Pixelcode wird gelesen', z.tiktok.bibliothek[0] === 'D8EQE4JC77UAEKHUJCM0');
  pruefe('leere Liste = kein Doppel', zaehlePixel([]).facebookDoppelt === false);
  console.log(`${ok} Pruefungen bestanden, ${fehler.length} gescheitert`);
  for (const f of fehler) console.log('  ✗ ' + f);
  return fehler.length === 0;
}

async function messe(browser, url) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, userAgent: IPHONE });
  const anfragen = [];
  ctx.on('request', (r) => anfragen.push(r.url()));
  await ctx.route('**/*', (route) => {
    const u = route.request().url();
    if (BEACON.some((rx) => rx.test(u))) {
      // 1x1-GIF fuer Bild-Signale, sonst leere Antwort: die Bibliothek sieht «Erfolg» und wiederholt nichts
      return route.fulfill({ status: 200, contentType: 'image/gif', body: Buffer.from('R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7', 'base64') });
    }
    return route.continue();
  });
  const p = await ctx.newPage();
  const t0 = Date.now();
  const resp = await p.goto(url, { waitUntil: 'load', timeout: 120000 });
  await p.waitForTimeout(7000);   // spaete Pixel-Sandkaesten feuern erst nach dem Laden
  const lage = await p.evaluate(() => {
    const vh = innerHeight;
    const sichtbar = (e) => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && s.opacity !== '0'; };
    const box = (e) => { if (!e) return null; const r = e.getBoundingClientRect();
      return { top: Math.round(r.top), bottom: Math.round(r.bottom), text: (e.innerText || e.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 140),
        imErstenBildschirm: r.bottom > 0 && r.top < vh, ganzSichtbar: r.top >= 0 && r.bottom <= vh }; };
    const leiste = document.querySelector('.sticky-add-to-cart__bar');
    const inLeiste = (e) => leiste && leiste.contains(e);
    // Preis = erstes sichtbares BLATT-Element mit «CHF 12.90» ausserhalb der Kaufleiste, der Karten und der Empfehlungen
    // (über die Textknoten gesucht: das Preis-Element kann ein verstecktes Beschriftungs-Kind haben und ist dann kein «Blatt»)
    // Rechteck des TEXTES (Range), nicht des Elements: ein Preis-Element mit display:contents hat selbst kein Rechteck
    const preisTexte = [];
    for (const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), kn = { n: w.nextNode() }; kn.n; kn.n = w.nextNode()) {
      const t = (kn.n.nodeValue || '').replace(/\s+/g, ' ').trim();
      if (t.length > 20 || !/^CHF ?[\d'.,]+$/.test(t)) continue;
      const e = kn.n.parentElement;
      if (!e || inLeiste(e) || e.closest('[class*="card"], [class*="recommend"], [class*="related"], footer')) continue;
      const rg = document.createRange(); rg.selectNodeContents(kn.n);
      const rc = rg.getBoundingClientRect(); const cs = getComputedStyle(e);
      if (rc.width <= 0 || rc.height <= 0 || cs.visibility === 'hidden' || cs.opacity === '0') continue;
      preisTexte.push({ e, rc, t });
    }
    preisTexte.sort((a, b) => a.rc.top - b.rc.top);
    const preis = preisTexte[0] ? { getBoundingClientRect: () => preisTexte[0].rc, innerText: preisTexte[0].t } : null;
    const knopf = [...document.querySelectorAll('button[name="add"], button[type="submit"]')]
      .find((e) => sichtbar(e) && !inLeiste(e) && /warenkorb|in den korb|kaufen|jetzt/i.test(e.textContent));
    // Knopf der Leiste: Rechteck + ob die Beschriftung sichtbar ist (Label breiter als 20 px) oder nur das Symbol
    const leisteKnopf = leiste ? leiste.querySelector('.sticky-add-to-cart__button') : null;
    const leisteLabel = leisteKnopf ? leisteKnopf.querySelector('.add-to-cart-text__content') : null;
    const versand = [...document.querySelectorAll('p, li, div, span, summary')]
      .filter((e) => sichtbar(e) && !inLeiste(e) && e.children.length <= 3 && /versand|lieferung|lieferzeit|direktversand|rückgabe|rueckgabe/i.test(e.innerText) && e.innerText.length < 200)
      .map((e) => ({ ...box(e), y: Math.round(e.getBoundingClientRect().top + scrollY) })).sort((a, b) => a.y - b.y).slice(0, 5);
    const overlay = [...document.querySelectorAll('[id*="cookie"], [class*="cookie"], [class*="privacy-banner"], dialog[open], [role="dialog"]')]
      .filter(sichtbar).map((e) => box(e)).filter((b) => b && b.imErstenBildschirm).slice(0, 4);
    const h1 = document.querySelector('h1');
    return { viewportHoehe: vh, scrollY: scrollY, titel: h1 ? h1.innerText.trim().slice(0, 80) : document.title.slice(0, 80),
      preis: box(preis), kaufknopf: box(knopf), kaufleiste: box(leiste), kaufleisteKnopf: box(leisteKnopf),
      kaufleisteBeschriftungSichtbar: leisteLabel ? leisteLabel.getBoundingClientRect().width > 20 : null,
      kaufleistePreis: leiste ? ((leiste.innerText || '').match(/CHF\s*[\d'.,]+/) || [null])[0] : null, versand, overlay };
  });
  const z = zaehlePixel(anfragen);
  return { url, http: resp ? resp.status() : null, ladeMs: Date.now() - t0, anfragenGesamt: anfragen.length, lage, pixel: z };
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const args = process.argv.slice(2);
  if (args.includes('--selbsttest')) process.exit(selbsttest() ? 0 : 1);
  const { starte } = await import('/home/user/aban-news-landing/tools/browser.mjs');
  const browser = await starte();
  const ergebnis = [];
  try {
    for (const u of args) {
      try { ergebnis.push(await messe(browser, u)); }
      catch (e) { ergebnis.push({ url: u, fehler: String(e).slice(0, 200) }); }
    }
  } finally { await browser.close(); }
  console.log(JSON.stringify(ergebnis, null, 1));
}
