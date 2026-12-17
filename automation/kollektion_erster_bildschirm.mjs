// kollektion_erster_bildschirm.mjs — steht auf einer Kollektionsseite der Preis der ersten Produktkarte im ersten Bildschirm? (17.12.2026, Verkaufsklasse K1)
//
// ANLASS: dropship/VERKAUFSKLASSE-1712.md — Kollektions-Landungen am Handy 259 S → 8 Körbe → 0 Käufe (14 T); die Kopf-Section
// lx-collection-welten schob die erste Preiszeile auf y ≈ 1'040–1'450 px (Bildschirm 844). Abgelesen aus Bildern, nie gemessen.
//
// WAS ES MISST (echter Chromium über tools/browser.mjs, iPhone-Kennung, Cookie-Banner NICHT weggeklickt = wie beim Erstbesuch):
//   je URL und Fenster (390×844, 390×664, Desktop 1440×900) bei scrollY = 0:
//   · Oberkante/Unterkante der ersten Produktkarte und ihres Preises (Kollektion: in #ResultsList; Produktseite: erster sichtbarer Preis)
//   · Oberkante des Cookie-Banners (#lx-cookie-banner), falls sichtbar
//   · Höhe der Section lx-welten und ob die ausgelieferte Seite den Marker data-lx-kollkopf trägt (Cache-Falle: zeigt, WELCHE Fassung kam)
//   Urteil «im ersten Bildschirm» = Preis-Unterkante ≤ min(Fensterhöhe, Cookie-Oberkante) und Oberkante ≥ 0  (reine Funktion `urteil`).
//
//   /opt/node22/bin/node automation/kollektion_erster_bildschirm.mjs --selbsttest
//   /opt/node22/bin/node automation/kollektion_erster_bildschirm.mjs [--json DATEI] [--bild ORDNER] [--nur-handy] [URL ...]
//       ohne URL: die 10 meistbesuchten Kollektions-Landeseiten 03.–17.12. + 1 Produktseite als Gegenprobe
//   Ausgabe: eine Tabelle + Schlusszeile «KOLL-ERSTER-BILDSCHIRM: n/10 Kollektionen mit Preis im ersten Bildschirm (390×844) …»
//   Gegenprobe live: die Produktseite MUSS «ja» melden, sonst ist das Messgerät kaputt (Exit 3).
import { pathToFileURL } from 'node:url';
import fs from 'node:fs';

const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1';
const BASIS = 'https://luxestyle.ch';
export const TOP10 = ['weihnachtspyjama-familie', 'uhren-auswahl', 'kinder-familien-looks', 'kochutensilien-sets', 'herren-umhaengetaschen',
  'kinder-familie-weihnachten', 'sets-bundles', 'damen-jacken-kunstfell', 'personalisierte-ketten', 'sub-aroma-diffuser'].map((h) => `${BASIS}/collections/${h}`);
export const GEGENPROBE = `${BASIS}/products/herren-uhr-mit-automatikwerk-614000`;
export const FENSTER = [{ name: 'handy-844', w: 390, h: 844, handy: true }, { name: 'handy-664', w: 390, h: 664, handy: true }, { name: 'desktop', w: 1440, h: 900, handy: false }];
const BEACON = [/facebook\.com\/tr/, /analytics\.tiktok\.com\/api\//, /google-analytics\.com\/(g|j)\/collect/, /google\.com\/ccm\/collect/,
  /googleadservices\.com\/pagead/, /doubleclick\.net/, /ct\.pinterest\.com/, /a\.klaviyo\.com\/client/, /clarity\.ms\/collect/, /monorail/];

/** Reine Funktion: ist der Preis ganz sichtbar? preis {top,bottom} relativ zum Fenster; cookieTop oder null. */
export function urteil(preis, fensterHoehe, cookieTop = null) {
  if (!preis || typeof preis.top !== 'number' || typeof preis.bottom !== 'number') return { ja: false, grund: 'kein Preis gefunden' };
  const grenze = (typeof cookieTop === 'number' && cookieTop > 0 && cookieTop < fensterHoehe) ? cookieTop : fensterHoehe;
  if (preis.top < 0) return { ja: false, grund: 'Preis über dem Fenster' };
  if (preis.bottom <= grenze) return { ja: true, grund: grenze < fensterHoehe ? 'über dem Cookie-Banner' : 'im Fenster', luft: Math.round(grenze - preis.bottom) };
  return { ja: false, grund: preis.top < grenze ? 'angeschnitten' : 'unterhalb', fehlt: Math.round(preis.bottom - grenze) };
}

function selbsttest() {
  let ok = 0; const f = [];
  const p = (n, b) => (b ? ok++ : f.push(n));
  p('Preis bei 700–722, Fenster 844, kein Banner → ja', urteil({ top: 700, bottom: 722 }, 844).ja === true);
  p('KOEDER Preis bei 1110 → nein', urteil({ top: 1110, bottom: 1132 }, 844).ja === false);
  p('KOEDER Preis unter dem Cookie-Banner (800–822, Banner 798) → nein', urteil({ top: 800, bottom: 822 }, 844, 798).ja === false);
  p('Preis knapp über dem Banner (770–792, Banner 798) → ja', urteil({ top: 770, bottom: 792 }, 844, 798).ja === true);
  p('KOEDER angeschnitten (830–852) → nein, Grund angeschnitten', urteil({ top: 830, bottom: 852 }, 844).grund === 'angeschnitten');
  p('KOEDER kein Preis → nein', urteil(null, 844).ja === false);
  p('KOEDER Preis über dem Fenster (−30) → nein', urteil({ top: -30, bottom: -8 }, 844).ja === false);
  p('Banner-Wert ausserhalb des Fensters wird ignoriert', urteil({ top: 700, bottom: 722 }, 844, 900).ja === true);
  p('Banner 0 (nicht sichtbar) wird ignoriert', urteil({ top: 700, bottom: 722 }, 844, 0).ja === true);
  p('fehlt-Pixel korrekt', urteil({ top: 1110, bottom: 1132 }, 844, 798).fehlt === 334);
  p('Top-10-Liste hat 10 Kollektionen', TOP10.length === 10 && TOP10.every((u) => u.includes('/collections/')));
  p('Gegenprobe ist eine Produktseite', GEGENPROBE.includes('/products/'));
  console.log(`SELBSTTEST ${f.length ? 'FEHLER' : 'OK'} (${ok} bestanden, ${f.length} gescheitert)`);
  for (const x of f) console.log('  ✗ ' + x);
  return f.length === 0;
}

async function messeEine(browser, url, fenster, bild) {
  const ctx = await browser.newContext({ viewport: { width: fenster.w, height: fenster.h }, deviceScaleFactor: fenster.handy ? 2 : 1,
    isMobile: fenster.handy, hasTouch: fenster.handy, userAgent: fenster.handy ? IPHONE : undefined });
  await ctx.route('**/*', (r) => (BEACON.some((rx) => rx.test(r.request().url())) ? r.fulfill({ status: 204, body: '' }) : r.continue()));
  const p = await ctx.newPage();
  try {
    const resp = await p.goto(url, { waitUntil: 'load', timeout: 120000 });
    await p.waitForTimeout(2500);
    await p.evaluate(() => window.scrollTo(0, 0));
    await p.waitForTimeout(300);
    const lage = await p.evaluate(() => {
      const sicht = (e) => { if (!e) return false; const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.display !== 'none' && s.visibility !== 'hidden'; };
      const box = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return { top: Math.round(r.top), bottom: Math.round(r.bottom), text: (e.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 40) }; };
      const rl = document.querySelector('#ResultsList');
      let karte = null, preis = null;
      if (rl) {
        karte = [...rl.querySelectorAll('.product-grid__item, product-card')].find(sicht) || null;
        if (karte) preis = [...karte.querySelectorAll('product-price, .price')].find((e) => sicht(e) && /CHF|€|\d/.test(e.innerText)) || null;
      } else {
        preis = [...document.querySelectorAll('main product-price, main .price')].filter((e) => sicht(e) && /CHF|\d/.test(e.innerText) && !e.closest('.sticky-add-to-cart__bar, product-card, .product-grid__item, header, dialog'))
          .sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top)[0] || null;
      }
      const ck = document.querySelector('#lx-cookie-banner');
      const welt = document.querySelector('section.lx-welten');
      const lead = document.querySelector('.lx-welten__lead');
      return { karte: box(karte), preis: box(preis), cookieTop: sicht(ck) ? Math.round(ck.getBoundingClientRect().top) : null,
        welten: welt ? { top: Math.round(welt.getBoundingClientRect().top), hoehe: Math.round(welt.getBoundingClientRect().height), marker: welt.hasAttribute('data-lx-kollkopf') } : null,
        leadHoehe: lead && sicht(lead) ? Math.round(lead.getBoundingClientRect().height) : null,
        liquidFehler: /Liquid error/i.test(document.body.innerText), titel: (document.querySelector('h1') || {}).innerText || '' };
    });
    if (bild) await p.screenshot({ path: bild, fullPage: false });
    return { url, fenster: fenster.name, http: resp ? resp.status() : null, ...lage, urteil: urteil(lage.preis, fenster.h, lage.cookieTop) };
  } catch (e) {
    return { url, fenster: fenster.name, fehler: String(e).slice(0, 160), urteil: { ja: false, grund: 'Ladefehler' } };
  } finally { await ctx.close(); }
}

async function main(argv) {
  if (argv.includes('--selbsttest')) return selbsttest() ? 0 : 1;
  let args = [...argv];
  const opt = (k) => { const i = args.indexOf(k); if (i < 0) return null; const v = args[i + 1]; args.splice(i, 2); return v; };
  const jsonOut = opt('--json'), bildOrdner = opt('--bild');
  const nurHandy = args.includes('--nur-handy'); args = args.filter((a) => a !== '--nur-handy');
  const urls = args.length ? args : [...TOP10, GEGENPROBE];
  const fenster = nurHandy ? FENSTER.filter((f) => f.handy) : FENSTER;
  if (bildOrdner) fs.mkdirSync(bildOrdner, { recursive: true });
  const { starte } = await import(new URL('../tools/browser.mjs', import.meta.url).href);
  const browser = await starte();
  const erg = [];
  try {
    for (const [i, u] of urls.entries()) for (const fe of fenster) {
      const r = await messeEine(browser, u, fe, bildOrdner ? `${bildOrdner}/${i}-${fe.name}.png` : null);
      erg.push(r);
      const pfad = u.replace(BASIS, '');
      console.log(`${fe.name.padEnd(10)} ${pfad.slice(0, 48).padEnd(48)} http ${r.http ?? '-'} preis ${r.preis ? r.preis.top + '–' + r.preis.bottom : '—'} cookie ${r.cookieTop ?? '-'} welten ${r.welten ? r.welten.hoehe + (r.welten.marker ? ' M' : '') : '-'} → ${r.urteil.ja ? 'JA' : 'nein'} (${r.urteil.grund}${r.urteil.fehlt ? ', fehlt ' + r.urteil.fehlt + ' px' : ''})${r.liquidFehler ? ' ⚠️ Liquid error' : ''}`);
    }
  } finally { await browser.close(); }
  const koll = erg.filter((r) => r.url.includes('/collections/') && r.fenster === 'handy-844');
  const ja = koll.filter((r) => r.urteil.ja).length;
  const marker = koll.filter((r) => r.welten && r.welten.marker).length;
  const gp = erg.find((r) => r.url === GEGENPROBE && r.fenster === 'handy-844');
  const zeile = `KOLL-ERSTER-BILDSCHIRM: ${ja}/${koll.length} Kollektionen mit Preis im ersten Bildschirm (390×844, mit Cookie-Banner) · Marker ${marker}/${koll.length}`
    + (gp ? ` · Gegenprobe Produktseite ${gp.urteil.ja ? 'ja ✓' : 'NEIN ⚠️'}` : '') + (erg.some((r) => r.liquidFehler) ? ' · ⚠️ Liquid error' : '');
  console.log(zeile);
  if (jsonOut) fs.writeFileSync(jsonOut, JSON.stringify({ zeit: new Date().toISOString(), zeile, erg }, null, 1));
  if (gp && !gp.urteil.ja) return 3;
  return 0;
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) main(process.argv.slice(2)).then((c) => process.exit(c));
