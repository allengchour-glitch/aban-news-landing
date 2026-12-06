#!/usr/bin/env node
// Prüfrahmen v2 (06.12.2026, nach dem Art-Director-Urteil): wie render.mjs, aber
//  · beliebige Grössen:  --g=360x640x2,390x844x2,900x800x1   (Breite x Höhe x Pixeldichte)
//  · Schrift der Überschriften wie live (theme.liquid-Regel «ls-serif-headings», !important) und austauschbar: --serif="DejaVu Serif"
//  · zusätzliche Messwerte: H1-Zeilen, Knopf-Zeilen, Abstand der Karten, Preis-Überlappung, was liegt über der ersten Bildschirmkante
// Aufruf: node render2.mjs <entwurf.html> <ausgabeordner> [--g=…] [--serif="…"] [--ohne-overlay] [--ohne-live-regel]
import fs from 'node:fs'; import path from 'node:path';
import { starte } from '../browser.mjs';
const arg = n => (process.argv.find(a => a.startsWith('--' + n + '=')) || '').slice(n.length + 3);
const [datei, out] = process.argv.slice(2, 4);
const ohneOverlay = process.argv.includes('--ohne-overlay');
const ohneLive = process.argv.includes('--ohne-live-regel');
const mitAbstand = process.argv.includes('--mit-abstand');   // Standard: der Hero bringt seinen Abstand nach oben selbst mit, der Rahmen-Abstand (.ch-abstand) entfällt
const serif = arg('serif') || '"Iowan Old Style","Palatino Linotype",Palatino,Georgia,"Times New Roman",serif';
const gArg = arg('g');
const STANDARD = '360x640x2,375x667x2,390x844x2,412x915x2,430x932x2,768x1024x1,1440x900x1,1920x1080x1';
const G = (gArg || STANDARD).split(',').map(s => s.split('x').map(Number));
const shell = fs.readFileSync(new URL('./shell.html', import.meta.url), 'utf8');
const snippet = fs.readFileSync(datei, 'utf8');
fs.mkdirSync(out, { recursive: true });
const seite = path.resolve(out, '_seite.html');
// Live-Regel aus layout/theme.liquid (ls-serif-headings): Schrift + Zeichenabstand sind !important, Gewicht nicht.
const liveRegel = ohneLive ? '' : `<style id="live-regel">h1,h2,.h0,.h1,.h2{font-family:${serif.replace(/"/g, "'")} !important;letter-spacing:0 !important;font-weight:700}</style>`;
const abstandRegel = mitAbstand ? '' : '<style id="ohne-abstand">.ch-abstand{height:0 !important}</style>';
fs.writeFileSync(seite, shell.replace('<!--HERO-->', snippet).replace('</head>', liveRegel + abstandRegel + '</head>'));
const browser = await starte();
const tab = [];
for (const [w, h, dpr = 1] of G) {
  const mobil = w < 500;
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: dpr, isMobile: mobil, hasTouch: w < 800, locale: 'de-CH' });
  const page = await ctx.newPage();
  const netz = []; const fehler = [];
  page.on('response', async r => { try { const t = r.request().resourceType(); if (['image', 'media', 'font'].includes(t)) { const b = await r.body().catch(() => null); netz.push({ u: r.url().replace(/^https:\/\//, '').slice(0, 90), t, st: r.status(), len: b ? b.length : Number(r.headers()['content-length'] || 0) }); } } catch {} });
  page.on('pageerror', e => fehler.push(String(e).slice(0, 120)));
  page.on('console', m => { if (m.type() === 'error') fehler.push('console: ' + m.text().slice(0, 120)); });
  await page.addInitScript(() => {
    window.__lcp = null; window.__cls = 0;
    try { new PerformanceObserver(l => { for (const e of l.getEntries()) window.__lcp = { t: Math.round(e.startTime), tag: e.element ? e.element.tagName : null }; }).observe({ type: 'largest-contentful-paint', buffered: true }); } catch {}
    try { new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; }).observe({ type: 'layout-shift', buffered: true }); } catch {}
  });
  await page.goto('file://' + seite, { waitUntil: 'load', timeout: 60000 }).catch(e => fehler.push('goto ' + String(e).slice(0, 80)));
  if (ohneOverlay) await page.addStyleTag({ content: '.ch-cookie,.ch-nav-unten{display:none!important}' });
  await page.waitForTimeout(2200);
  const tag = `${w}x${h}`;
  await page.screenshot({ path: path.join(out, `${tag}.png`) });
  const m = await page.evaluate(() => {
    const R = el => { if (!el) return null; const b = el.getBoundingClientRect(); return { x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height), b: Math.round(b.bottom), r: Math.round(b.right) }; };
    const q = s => document.querySelector(s), qa = s => [...document.querySelectorAll(s)];
    const hero = q('[data-hero]'), cta = q('[data-cta]'), h1 = q('h1');
    const cookieEl = q('.ch-cookie'), navEl = q('.ch-nav-unten');
    const sichtbar = el => el && getComputedStyle(el).display !== 'none';
    const cookie = sichtbar(cookieEl) ? R(cookieEl) : null, nav = sichtbar(navEl) ? R(navEl) : null;
    const kante = Math.min(innerHeight, cookie ? cookie.y : innerHeight, nav ? nav.y : innerHeight);   // was man ohne Verdeckung sieht
    const heroR = R(hero), ctaR = R(cta), h1R = R(h1);
    const schnitt = (a, b) => (a && b) ? Math.max(0, Math.min(a.b, b.b) - Math.max(a.y, b.y)) * Math.max(0, Math.min(a.r, b.r) - Math.max(a.x, b.x)) : 0;
    const lh = h1 ? parseFloat(getComputedStyle(h1).lineHeight) : 0;
    const info = q('.lxh-info'), infoR = R(info), vertr = R(q('.lxh-vertrauen')), code = R(q('.lxh-code'));
    const karten = qa('.lxh-bogen').map(R), preise = qa('.lxh-preis').map(e => ({ r: R(e), ueber: e.scrollWidth > e.clientWidth + 1, anz: sichtbar(e.closest('li')) }));
    const sichtK = karten.filter((k, i) => preise[i] && preise[i].anz);
    let minLuecke = null; for (let i = 1; i < sichtK.length; i++) { const l = sichtK[i].x - sichtK[i - 1].r; minLuecke = minLuecke === null ? l : Math.min(minLuecke, l); }
    // Preis-Überlappung: Textbreite (Range) zweier Nachbarn
    const textR = e => { const r = document.createRange(); r.selectNodeContents(e); const b = r.getBoundingClientRect(); return { x: b.x, r: b.right }; };
    const pt = qa('.lxh-preis').filter(e => sichtbar(e.closest('li'))).map(textR); let preisUeberlappung = 0;
    for (let i = 1; i < pt.length; i++) if (pt[i].x < pt[i - 1].r + 6) preisUeberlappung++;
    const stageBottom = Math.max(0, ...preise.filter(p => p.anz).map(p => p.r.b));
    const stageTop = Math.min(1e9, ...sichtK.map(k => k.y));
    const link = q('.lxh-link'), linkR = R(link);
    const klein = [...(hero ? hero.querySelectorAll('a,button') : [])].filter(a => sichtbar(a.closest('li') || a)).map(a => ({ t: (a.innerText || a.getAttribute('aria-label') || '').trim().slice(0, 24), r: R(a) })).filter(x => x.r && x.r.w > 0 && (x.r.h < 44 && x.r.w < 44 || x.r.h < 32));
    // Reihenfolge der tabbaren Elemente = DOM; Sicht-Reihenfolge nach (y, x) – Abweichung melden
    const tab = [...(hero ? hero.querySelectorAll('a[href],button') : [])].filter(a => sichtbar(a.closest('li') || a));
    const tabR = tab.map(R); const stageL = sichtK.length ? Math.min(...sichtK.map(k => k.x)) : 1e9; const ctaRight = ctaR ? ctaR.r : 0;
    const zweiSpalten = stageL > ctaRight + 8 && stageTop < (ctaR ? ctaR.b : 0);   // Bühne steht neben dem Text, nicht darunter
    const sicht = tabR.map((r, i) => ({ i, c: zweiSpalten && r.x >= stageL - 12 ? 1 : 0, y: Math.round(r.y / 24), x: r.x })).sort((a, b) => a.c - b.c || a.y - b.y || a.x - b.x).map(o => o.i);
    const tabReihenfolgeOk = sicht.every((v, i) => v === i);
    const cs = h1 ? getComputedStyle(h1) : null;
    return { vh: innerHeight, vw: innerWidth, kante, hero: heroR, h1: h1R, cta: ctaR, cookie, nav,
      h1Zeilen: lh ? Math.round(h1R.h / lh) : null, h1Groesse: cs ? cs.fontSize : null, h1Schrift: cs ? cs.fontFamily.slice(0, 40) : null, h1Gewicht: cs ? cs.fontWeight : null,
      knopfZeilen: ctaR ? Math.round(ctaR.h / 26) : null,
      ctaVerdeckt: schnitt(ctaR, cookie) + schnitt(ctaR, nav), h1Verdeckt: schnitt(h1R, cookie) + schnitt(h1R, nav),
      ctaImBild: ctaR ? (ctaR.b <= kante && ctaR.y >= 0) : false, h1ImBild: h1R ? (h1R.b <= kante) : false,
      infoImBild: infoR ? infoR.b <= kante : null, infoR, codeH: code ? code.h : null, vertrauenH: vertr ? vertr.h : null,
      stageTop: stageTop === 1e9 ? null : stageTop, stageBottom, stageImBild: stageBottom ? stageBottom <= kante : null, preiseSichtbarBis: Math.round(Math.min(stageBottom, kante)),
      link: linkR, karten: sichtK, minLuecke, preisUeberlappung, preisUeberlauf: preise.filter(p => p.ueber && p.anz).length,
      ueberlauf: document.documentElement.scrollWidth > innerWidth + 1, heroUeberlauf: hero ? hero.scrollWidth - hero.clientWidth : null,
      klein, tabReihenfolgeOk, tabAnz: tab.length, h1Farbe: cs ? cs.color : null,
      lcp: window.__lcp, cls: Math.round(window.__cls * 1000) / 1000, bilder: document.images.length };
  });
  m.kb = Math.round(netz.reduce((s, n) => s + n.len, 0) / 1024);
  m.netz = netz.sort((a, b) => b.len - a.len).slice(0, 6).map(n => `${Math.round(n.len / 1024)}KB ${n.st} ${n.u}`);
  m.fehler = fehler; m.tag = tag;
  await page.screenshot({ path: path.join(out, `${tag}_voll.png`), fullPage: true }).catch(() => {});
  tab.push(m); await ctx.close();
}
await browser.close();
fs.writeFileSync(path.join(out, 'messung.json'), JSON.stringify(tab, null, 1));
for (const m of tab) {
  const warn = [];
  if (!m.cta) warn.push('KEIN data-cta');
  else { if (!m.ctaImBild) warn.push(`Knopf nicht im Bild (y${m.cta.y}–${m.cta.b}, Kante ${m.kante})`); if (m.ctaVerdeckt > 0) warn.push(`KNOPF VERDECKT (${m.ctaVerdeckt}px²)`); }
  if (m.h1Verdeckt > 0) warn.push(`H1 VERDECKT (${m.h1Verdeckt}px²)`);
  if (m.h1Zeilen !== 2) warn.push(`H1 hat ${m.h1Zeilen} Zeilen (soll 2)`);
  if (m.knopfZeilen > 2 || (m.cta && m.cta.h > 62)) warn.push(`Knopf zu hoch (${m.cta && m.cta.h}px)`);
  if (m.preisUeberlappung) warn.push(`PREISE LAUFEN INEINANDER (${m.preisUeberlappung})`);
  if (m.preisUeberlauf) warn.push(`Preis schneidet ab (${m.preisUeberlauf})`);
  if (m.minLuecke !== null && m.minLuecke < 8) warn.push(`Karten-Lücke nur ${m.minLuecke}px`);
  if (m.ueberlauf) warn.push('SEITLICHER ÜBERLAUF');
  if (m.klein.length) warn.push('kleine Tippflächen: ' + m.klein.map(k => `${k.t}(${k.r.w}x${k.r.h})`).join(','));
  if (!m.tabReihenfolgeOk) warn.push('TAB-REIHENFOLGE ≠ SICHT-REIHENFOLGE');
  if (m.fehler.length) warn.push('FEHLER ' + m.fehler.join(' | '));
  console.log(`${m.tag}: Hero y${m.hero ? m.hero.y + '–' + m.hero.b : '?'} (${m.hero ? m.hero.h : '?'}px) · H1 y${m.h1 ? m.h1.y + '–' + m.h1.b : '?'} ${m.h1Groesse} ${m.h1Zeilen}Z · Knopf y${m.cta ? m.cta.y + '–' + m.cta.b : '?'} · Info bis ${m.infoR ? m.infoR.b : '?'} · Bühne ${m.stageTop}–${m.stageBottom} · Kante ${m.kante} · ${m.kb} KB · LCP ${m.lcp ? m.lcp.t + 'ms ' + m.lcp.tag : '?'} · CLS ${m.cls} ${warn.length ? '\n   ⚠ ' + warn.join('\n   ⚠ ') : '  ✓'}`);
}
