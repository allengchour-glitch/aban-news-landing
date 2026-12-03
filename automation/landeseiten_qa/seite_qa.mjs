// seite_qa.mjs — Echtbrowser-Prüfung EINER Landeseite von luxestyle.ch (03.12.2026, Workflow «Top-Landeseiten-QA»). Nur lesen: es wird nichts bestellt, kein Formular abgeschickt.
//   /opt/node22/bin/node seite_qa.mjs <url> <ausgabeordner> [--kaufweg]
// Ergebnis im Ordner:
//   m.json            Messwerte Handy 390 px (Erstbesucherin ohne Cookie-Wahl, danach mit Wahl)
//   d.json            Messwerte Desktop 1280 px
//   kaufweg.json      (nur mit --kaufweg) Auswahl treffen → in den Warenkorb → Warenkorbseite → Kassenknopf vorhanden (es wird NICHT zur Kasse gegangen)
//   m_bogen.jpg       Kontaktbogen Handy: Bild 1 = erster Eindruck (3 s, mit Cookie-Banner), Bild 2 = nach 9 s (Popup?), Bild 3–5 = Scroll-Abschnitte
//   d_atf.png, d_bogen.jpg   Desktop: erster Bildschirm in voller Auflösung + zwei Scroll-Abschnitte (halbe Grösse)
// Analytik (Shopify-Monorail, Pixel, Facebook, Google, Clarity, TikTok, Pinterest) wird GEBLOCKT, damit die Prüfläufe keine Sitzungen in die Shop-Statistik schreiben.
import { starte } from '/home/user/aban-news-landing/tools/browser.mjs';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const url = process.argv[2];
const out = process.argv[3];
const KAUFWEG = process.argv.includes('--kaufweg');
if (!url || !out) { console.error('Aufruf: node seite_qa.mjs <url> <ordner> [--kaufweg]'); process.exit(2); }
fs.mkdirSync(out, { recursive: true });

const SPERRE = [/\/\.well-known\/shopify\/monorail/, /monorail-edge\.shopifysvc/, /shopifysvc\.com/, /\/api\/collect/, /web-pixels-manager/, /\/wpm@/, /facebook\.(com|net)/, /googletagmanager\.com/, /google-analytics\.com/, /googleadservices\.com/, /doubleclick\.net/, /clarity\.ms/, /analytics\.tiktok\.com/, /ct\.pinterest\.com/, /pinterest\.com\/ct/, /bat\.bing\.com/, /perf-kit/];
const NOBLOCK = process.env.QA_NOBLOCK === '1';   // nur für Verifikation «Artefakt der Blockade?»: schreibt dann Sitzungen in die Shop-Statistik — sparsam nutzen
const gesperrt = (u) => !NOBLOCK && SPERRE.some((r) => r.test(u));

const MESSEN = () => {
  const q = (s) => document.querySelector(s);
  const sicht = (el) => { if (!el) return false; const s = getComputedStyle(el); const b = el.getBoundingClientRect(); return s.display !== 'none' && s.visibility !== 'hidden' && b.width > 0 && b.height > 0 && !el.hidden && +s.opacity > 0.05; };
  const rect = (el) => { if (!el) return null; const b = el.getBoundingClientRect(); return { x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height), b: Math.round(b.bottom), r: Math.round(b.right) }; };
  const schnitt = (a, b) => !!a && !!b && !(a.r <= b.x || b.r <= a.x || a.b <= b.y || b.b <= a.y);
  const text = document.body ? document.body.innerText : '';
  const lecks = [];
  for (const [n, rx] of [['Liquid-Klammer', /\{\{|\{%|%\}|\}\}/], ['undefined', /\bundefined\b/], ['NaN', /\bNaN\b/], ['object', /\[object /], ['translation missing', /translation missing/i], ['Liquid error', /Liquid (error|syntax)/i], ['null', /(^|\s)null(\s|$)/]]) {
    const m = text.match(rx); if (m) lecks.push(n + ': …' + text.slice(Math.max(0, m.index - 30), m.index + 40).replace(/\s+/g, ' ') + '…');
  }
  const de = /\b(und|nicht|für|der|die|das|mit|Warenkorb|Versand|Lieferung|Rückgabe|Zum|Jetzt|Alle)\b/g;
  const lang = document.documentElement.lang;
  const deTreffer = (text.match(de) || []).length;
  const kaputt = [...document.images].filter((i) => i.complete && i.naturalWidth === 0 && (i.currentSrc || i.src)).map((i) => (i.currentSrc || i.src).slice(0, 110));
  const ohneAlt = [...document.images].filter((i) => !i.hasAttribute('alt')).length;
  const klein = [...document.querySelectorAll('a,button,input,select,summary,[role=button]')].filter((e) => { if (!sicht(e)) return false; const b = e.getBoundingClientRect(); return b.top < innerHeight * 3 && (b.width < 24 || b.height < 24) && b.width > 0; }).length;
  const ww = q('#lx-ww'), luxas = q('#luxas'), nav = q('.lx-bottom-nav'), cookie = q('#lx-cookie-banner'), pop = q('#lx-pop'), bar = q('.sticky-add-to-cart__bar'), kopf = q('header');
  const r = { ww: sicht(ww) ? rect(ww) : null, luxas: sicht(luxas) ? rect(luxas) : null, nav: sicht(nav) ? rect(nav) : null, cookie: sicht(cookie) ? rect(cookie) : null, pop: sicht(pop) ? rect(pop) : null, bar: sicht(bar) ? rect(bar) : null };
  const paare = {};
  const ks = Object.keys(r);
  for (let i = 0; i < ks.length; i++) for (let j = i + 1; j < ks.length; j++) if (schnitt(r[ks[i]], r[ks[j]])) paare[ks[i] + '×' + ks[j]] = true;
  const preise = [...new Set([...document.querySelectorAll('.price, [class*="price"]')].filter(sicht).map((e) => e.textContent.replace(/\s+/g, ' ').trim()).filter((t) => /CHF|Fr\.|\d/.test(t)))].slice(0, 8);
  const addKnopf = q('product-form button[type=submit], button[name=add], .product-form__submit, form[action*="/cart/add"] button[type=submit]');
  const meta = q('meta[name=description]');
  const w = innerWidth;
  const imScroller = (e) => { let p = e.parentElement; while (p && p !== document.body && p !== document.documentElement) { const o = getComputedStyle(p).overflowX; if ((o === 'auto' || o === 'scroll' || o === 'hidden' || o === 'clip') && p.scrollWidth > p.clientWidth + 1) return true; p = p.parentElement; } return false; };
  const ragend = [...document.querySelectorAll('body *')].filter((e) => { const b = e.getBoundingClientRect(); return b.width > 0 && b.right > w + 2 && sicht(e) && getComputedStyle(e).position !== 'fixed' && !imScroller(e); }).slice(0, 5).map((e) => e.tagName.toLowerCase() + (e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : '') + '→' + Math.round(e.getBoundingClientRect().right));
  return {
    titel: document.title, metaLaenge: meta ? meta.content.length : 0, kanonisch: (q('link[rel=canonical]') || {}).href || null, h1: [...document.querySelectorAll('h1')].filter(sicht).map((h) => h.textContent.trim().slice(0, 90)), lang,
    scrollW: document.documentElement.scrollWidth, innerW: w, ueberlauf: document.documentElement.scrollWidth > w + 1, ragend, hoehe: document.documentElement.scrollHeight,
    deWoerter: deTreffer, sprachVerdacht: lang && lang.startsWith('fr') && deTreffer > 6 ? 'Seite ist fr, hat aber ' + deTreffer + ' deutsche Funktionswörter' : null,
    leckstellen: lecks, kaputteBilder: kaputt.slice(0, 8), kaputteBilderZahl: kaputt.length, bilderOhneAlt: ohneAlt, kleineZiele: klein,
    ueberlagerung: r, ueberlagerungPaare: Object.keys(paare), popup: !!r.pop, cookieBanner: !!r.cookie,
    preise, kaufKnopf: addKnopf ? { text: addKnopf.innerText.trim().slice(0, 40), aus: !!addKnopf.disabled || addKnopf.getAttribute('aria-disabled') === 'true' } : null,
    lieferText: /Lieferung|Lieferzeit|Werktage|livraison|Versand/i.test(text), gratisText: /Gratis[- ]Versand|livraison gratuite/i.test(text), zahlText: /TWINT|Klarna/i.test(text),
    textLaenge: text.length, textAnfang: text.replace(/\n{2,}/g, '\n').slice(0, 1400),
  };
};

const INIT = () => {
  window.__lcp = 0; window.__cls = 0; window.__lang = 0;
  try {
    new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lcp = Math.round(e.startTime); }).observe({ type: 'largest-contentful-paint', buffered: true });
    new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; }).observe({ type: 'layout-shift', buffered: true });
    new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lang += e.duration; }).observe({ type: 'longtask', buffered: true });
  } catch (e) {}
};

const browser = await starte();
const probleme = [];
const LAERM = /tiktok|clarity|facebook|fbevents|googletagmanager|google-analytics|pinterest|bing\.com|blob:|ERR_ABORTED|ERR_BLOCKED_BY_RESPONSE|importScripts|Failed to fetch|web-pixel|monorail|bugsnag|shop\.app\/pay|marketingAllowed|shopifysvc|perf-kit|trekkie/i;
const sammle = (seite, name, fehler) => {
  seite.on('console', (m) => { if (m.type() === 'error') { const t = m.text(); if (!LAERM.test(t) && (!/Failed to load resource|net::ERR_|ERR_BLOCKED|analytics|monorail/i.test(t) || /Uncaught|TypeError|ReferenceError|SyntaxError/.test(t))) fehler.push({ pass: name, art: 'console', text: t.slice(0, 220) }); } });
  seite.on('pageerror', (e) => { const t = String(e && e.message || e); if (!LAERM.test(t)) fehler.push({ pass: name, art: 'pageerror', text: t.slice(0, 220) }); });
  seite.on('requestfailed', (r) => { const u = r.url(); if (!gesperrt(u) && !LAERM.test(u + ' ' + (r.failure() && r.failure().errorText || ''))) fehler.push({ pass: name, art: 'requestfailed', text: (r.failure() && r.failure().errorText || '') + ' ' + u.slice(0, 140) }); });
  seite.on('response', (r) => { const u = r.url(); const s = r.status(); if (s >= 400 && !gesperrt(u) && !LAERM.test(u)) fehler.push({ pass: name, art: 'http' + s, text: u.slice(0, 160) }); });
};
const ctxMit = async (opt, name, fehler, ohneWahl) => {
  const ctx = await browser.newContext(opt);
  await ctx.route('**/*', (route) => (gesperrt(route.request().url()) ? route.abort() : route.continue()));
  if (!ohneWahl) await ctx.addInitScript(() => { try { localStorage.setItem('lx_cookie_consent_v1', JSON.stringify({ choice: 'all' })); localStorage.setItem('lx_popup_v1', '1'); } catch (e) {} });
  await ctx.addInitScript(INIT);
  const seite = await ctx.newPage();
  sammle(seite, name, fehler);
  return { ctx, seite };
};
const shot = async (seite, datei, extra = {}) => { try { await seite.screenshot({ path: path.join(out, datei), scale: 'css', ...extra }); return datei; } catch (e) { return null; } };
const perf = (seite) => seite.evaluate(() => ({ lcp: window.__lcp, cls: Math.round(window.__cls * 1000) / 1000, langeAufgaben: Math.round(window.__lang) })).catch(() => ({}));

// ---------- Pass M: Handy, Erstbesucherin (ohne Cookie-Wahl) ----------
const mobil = { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1' };
let m = null; const bilderM = [];
try {
  const fM = [];
  const { ctx, seite } = await ctxMit(mobil, 'M', fM, true);
  const t0 = Date.now();
  const resp = await seite.goto(url, { waitUntil: 'load', timeout: 90000 }).catch((e) => ({ _fehler: String(e) }));
  const ladezeit = Date.now() - t0;
  await seite.waitForTimeout(3000);
  const f1 = await shot(seite, 'm_1_erster_eindruck.png'); if (f1) bilderM.push(f1);
  const erst = await seite.evaluate(MESSEN);
  await seite.waitForTimeout(6500);
  const popupSichtbar = await seite.evaluate(() => { const p = document.getElementById('lx-pop'); if (!p) return false; const s = getComputedStyle(p); return s.display !== 'none' && p.getBoundingClientRect().height > 0; });
  if (popupSichtbar) { const f2 = await shot(seite, 'm_2_nach_9s.png'); if (f2) bilderM.push(f2); }
  // Cookie-Wahl treffen und neu laden: saubere Seite für die Scroll-Abschnitte
  await seite.evaluate(() => { try { localStorage.setItem('lx_cookie_consent_v1', JSON.stringify({ choice: 'all' })); localStorage.setItem('lx_popup_v1', '1'); } catch (e) {} });
  await seite.goto(url, { waitUntil: 'load', timeout: 90000 }).catch(() => {});
  await seite.waitForTimeout(3500);
  const voll = await seite.evaluate(MESSEN);
  const hoehe = voll.hoehe || 3000;
  const ys = [Math.min(hoehe - 844, 700), Math.min(hoehe - 844, 1600), Math.min(hoehe - 844, 2700)].filter((y, i, a) => y > 100 && a.indexOf(y) === i);
  let k = 3;
  for (const y of ys) { await seite.evaluate((yy) => window.scrollTo(0, yy), y); await seite.waitForTimeout(1300); const f = await shot(seite, `m_${k}_scroll_${y}.png`); if (f) bilderM.push(f); k++; }
  const gescrollt = await seite.evaluate(MESSEN);
  m = { status: resp && resp.status ? resp.status() : (resp && resp._fehler) || null, endUrl: seite.url().split('?')[0], ladezeitMs: ladezeit, erstbesucherin: { popupNachNeunSekunden: popupSichtbar, ...erst }, mitWahl: voll, gescrollt: { ueberlagerungPaare: gescrollt.ueberlagerungPaare, ueberlagerung: gescrollt.ueberlagerung }, leistung: await perf(seite), probleme: fM };
  await ctx.close();
} catch (e) { m = { fehler: String(e).slice(0, 300) }; }
fs.writeFileSync(path.join(out, 'm.json'), JSON.stringify(m, null, 1));

// ---------- Pass D: Desktop 1280 ----------
let d = null;
try {
  const fD = [];
  const { ctx, seite } = await ctxMit({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 }, 'D', fD, false);
  const resp = await seite.goto(url, { waitUntil: 'load', timeout: 90000 }).catch((e) => ({ _fehler: String(e) }));
  await seite.waitForTimeout(3500);
  await shot(seite, 'd_atf.png');
  const erst = await seite.evaluate(MESSEN);
  const hoehe = erst.hoehe || 2400;
  const ys = [Math.min(hoehe - 800, 800), Math.min(hoehe - 800, 1800)].filter((y, i, a) => y > 100 && a.indexOf(y) === i);
  const teile = [];
  for (const y of ys) { await seite.evaluate((yy) => window.scrollTo(0, yy), y); await seite.waitForTimeout(1300); const f = await shot(seite, `d_scroll_${y}.png`); if (f) teile.push(f); }
  const g = await seite.evaluate(MESSEN);
  d = { status: resp && resp.status ? resp.status() : (resp && resp._fehler) || null, endUrl: seite.url().split('?')[0], ...erst, gescrolltUeberlagerungPaare: g.ueberlagerungPaare, leistung: await perf(seite), probleme: fD };
  await ctx.close();
} catch (e) { d = { fehler: String(e).slice(0, 300) }; }
fs.writeFileSync(path.join(out, 'd.json'), JSON.stringify(d, null, 1));

// ---------- Pass C: Kaufweg (nur Produktseiten, mit --kaufweg) ----------
if (KAUFWEG) {
  const kw = { schritte: [] };
  try {
    const fC = [];
    const { ctx, seite } = await ctxMit(mobil, 'C', fC, false);
    await seite.goto(url, { waitUntil: 'load', timeout: 90000 });
    await seite.waitForTimeout(3500);
    const cart = () => seite.evaluate(() => fetch('/cart.js').then((r) => r.json()).then((c) => ({ n: c.item_count, summe: c.total_price / 100 })).catch(() => ({ n: -1 })));
    kw.warenkorbVorher = await cart();
    // Auswahl: Radio/Knopf/Select der Variantenwahl — erste wählbare, nicht gewählte Option je Gruppe
    kw.auswahl = await seite.evaluate(() => {
      const getan = [];
      for (const fs of document.querySelectorAll('variant-picker fieldset, .variant-picker fieldset, fieldset')) {
        const inp = [...fs.querySelectorAll('input[type=radio]:not(:disabled)')];
        if (inp.length && !inp.some((i) => i.checked)) { const l = inp[0].closest('label') || document.querySelector(`label[for="${inp[0].id}"]`); (l || inp[0]).click(); getan.push('radio:' + (inp[0].value || '').slice(0, 24)); }
      }
      for (const sel of document.querySelectorAll('variant-picker select, select[name^="options"]')) { if (sel.selectedIndex <= 0 && sel.options.length > 1) { sel.selectedIndex = 1; sel.dispatchEvent(new Event('change', { bubbles: true })); getan.push('select:' + sel.options[1].text.slice(0, 24)); } }
      const bw = [...document.querySelectorAll('.lx-bildwahl__knopf')].filter((x) => x.getAttribute('aria-pressed') !== 'true');
      if (bw.length) { bw[0].click(); getan.push('bildwahl'); }
      return getan;
    });
    await seite.waitForTimeout(2000);
    const knopf = await seite.evaluate(() => { const b = document.querySelector('product-form button[type=submit], button[name=add], form[action*="/cart/add"] button[type=submit]'); if (!b) return null; const r = b.getBoundingClientRect(); return { text: b.innerText.trim().slice(0, 40), aus: !!b.disabled || b.getAttribute('aria-disabled') === 'true', x: r.x + r.width / 2, y: r.y + r.height / 2, sichtbar: r.width > 0 && r.height > 0 }; });
    kw.kaufKnopf = knopf;
    if (knopf && knopf.sichtbar && !knopf.aus) {
      await seite.evaluate(() => { const b = document.querySelector('product-form button[type=submit], button[name=add], form[action*="/cart/add"] button[type=submit]'); if (b) b.scrollIntoView({ block: 'center' }); });
      await seite.waitForTimeout(600);
      const pos = await seite.evaluate(() => { const b = document.querySelector('product-form button[type=submit], button[name=add], form[action*="/cart/add"] button[type=submit]'); const r = b.getBoundingClientRect(); const top = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return { x: r.x + r.width / 2, y: r.y + r.height / 2, verdeckt: top && !b.contains(top) && !top.contains(b) ? (top.tagName + '#' + top.id + '.' + String(top.className).slice(0, 40)) : null }; });
      kw.verdecktDurch = pos.verdeckt;
      await seite.touchscreen.tap(pos.x, pos.y);
      await seite.waitForTimeout(3000);
      kw.warenkorbNachher = await cart();
      await shot(seite, 'c_nach_klick.png');
      kw.hinweisNachKlick = await seite.evaluate(() => { const e = document.querySelector('cart-notification, .cart-notification, cart-drawer[open], dialog[open], [class*="cart-drawer"][class*="open"]'); return e ? e.innerText.replace(/\s+/g, ' ').slice(0, 160) : null; });
      await seite.goto(new URL('/cart', url).href, { waitUntil: 'load', timeout: 90000 });
      await seite.waitForTimeout(2500);
      await shot(seite, 'c_warenkorb.png');
      kw.warenkorbSeite = await seite.evaluate(() => { const t = document.body.innerText; const ck = document.querySelector('[name=checkout], button[name=checkout], a[href*="/checkout"]'); return { hatKassenknopf: !!ck, kassenText: ck ? (ck.innerText || ck.value || '').trim().slice(0, 40) : null, gratisHinweis: (t.match(/[^\n]*(Gratis|noch CHF|Versand)[^\n]*/i) || [''])[0].slice(0, 120), summe: (t.match(/CHF\s*[\d'.,]+/g) || []).slice(0, 4), textAnfang: t.replace(/\n{2,}/g, '\n').slice(0, 600) }; });
    } else {
      kw.hinweis = knopf ? 'Kaufknopf vorhanden, aber ' + (knopf.aus ? 'deaktiviert (' + knopf.text + ')' : 'nicht sichtbar') : 'kein Standard-Kaufknopf gefunden (Editor/Auswahlprodukt?)';
    }
    kw.probleme = fC;
    await ctx.close();
  } catch (e) { kw.fehler = String(e).slice(0, 300); }
  fs.writeFileSync(path.join(out, 'kaufweg.json'), JSON.stringify(kw, null, 1));
}
await browser.close();

// ---------- Kontaktbögen ----------
try {
  execFileSync('python3', ['-c', `
import sys, glob, os
from PIL import Image
out = sys.argv[1]
def bogen(muster, ziel, breite_je, quer=True):
    dat = sorted(glob.glob(os.path.join(out, muster)))
    if not dat: return
    bl = [Image.open(p).convert('RGB') for p in dat]
    bl = [b.resize((breite_je, int(b.height * breite_je / b.width))) for b in bl]
    if quer:
        h = max(b.height for b in bl); w = sum(b.width for b in bl) + 8 * (len(bl) - 1)
        s = Image.new('RGB', (w, h), (30, 30, 30)); x = 0
        for b in bl: s.paste(b, (x, 0)); x += b.width + 8
    s.save(os.path.join(out, ziel), quality=82)
bogen('m_[0-9]_*.png', 'm_bogen.jpg', 390)
bogen('d_scroll_*.png', 'd_bogen.jpg', 640)
`, out], { stdio: 'ignore' });
} catch (e) { /* Bogen ist nur Komfort */ }
console.log(JSON.stringify({ ordner: out, m: !!m && !m.fehler, d: !!d && !d.fehler, kaufweg: KAUFWEG, bilder: fs.readdirSync(out).filter((f) => /\.(png|jpg)$/.test(f)) }));
