#!/usr/bin/env node
// Schaut die LIVE-Startseite im echten Browser an (erster Besuch, frischer Kontext) und speichert je Grösse ein Bild des ersten Bildschirms.
// Aufruf: node tools/hero_rahmen/live.mjs <ausgabeordner> [--url=https://luxestyle.ch/] [--g=390x664x2,390x844x2,1440x900x1]
//         node tools/hero_rahmen/live.mjs --selbsttest     prüft die Messfunktion an Wegwerf-Seiten (neu / alt / keins / Überlauf), ohne Netz
// ⚠️ Von unserer Rechenzentrums-IP kann die Startseite eine ältere Cache-Kopie sein (CLAUDE.md 19.08.) — die Wahrheit am Ursprung bleibt die Admin-API.
import fs from 'node:fs'; import path from 'node:path';
import { starte } from '../browser.mjs';
const arg = n => (process.argv.find(a => a.startsWith('--' + n + '=')) || '').slice(n.length + 3);

/** Läuft IM Browser: Titelbild-Version (neu = [data-hero], alt = .lx-hero, sonst keins), Lage von Hero/H1/Knopf, Karten, Überlauf, Bild-KB. */
function messenImBrowser() {
  const R = el => { if (!el) return null; const b = el.getBoundingClientRect(); return { y: Math.round(b.y), b: Math.round(b.bottom), h: Math.round(b.height) }; };
  const hero = document.querySelector('[data-hero]');
  return { version: hero ? 'neu' : (document.querySelector('.lx-hero') ? 'alt' : 'keins'), hero: R(hero), h1: R(hero && hero.querySelector('h1')), knopf: R(hero && hero.querySelector('[data-cta]')),
    karten: hero ? hero.querySelectorAll('a.lxh-karte').length : 0, scrollW: document.documentElement.scrollWidth, vw: innerWidth, kb: performance.getEntriesByType('resource').filter(r => r.initiatorType === 'img' || /\.(jpe?g|png|webp|mp4)/.test(r.name)).reduce((s, r) => s + (r.encodedBodySize || 0), 0) / 1024 | 0 };
}

if (process.argv.includes('--selbsttest')) {
  const browser = await starte(); const ctx = await browser.newContext({ viewport: { width: 390, height: 664 } }); const page = await ctx.newPage();
  const lauf = async (html) => { await page.setContent(html); return page.evaluate(messenImBrowser); };
  let ok = 0; const fehler = []; const t = (n, b) => { if (b) ok++; else fehler.push(n); };
  const neu = await lauf('<section data-hero style="height:300px"><h1>Titel</h1><a data-cta href="#">Knopf</a><ul><li><a class="lxh-karte" href="#">a</a></li><li><a class="lxh-karte" href="#">b</a></li></ul></section>');
  t('neues Titelbild: Version «neu»', neu.version === 'neu');
  t('neues Titelbild: Hero (300 px hoch), H1 und Knopf haben eine Lage', !!(neu.hero && neu.hero.h === 300 && neu.h1 && neu.knopf));
  t('neues Titelbild: zwei Karten gezählt', neu.karten === 2);
  t('GEGENPROBE: altes Titelbild (.lx-hero) → «alt»', (await lauf('<div class="lx-hero">x</div>')).version === 'alt');
  t('GEGENPROBE: Seite ohne Titelbild → «keins», keine Lage, keine Karten', (m => m.version === 'keins' && m.hero === null && m.karten === 0)(await lauf('<p>x</p>')));
  t('schmale Seite: kein Überlauf', (m => m.scrollW <= m.vw + 1)(await lauf('<p>x</p>')));
  t('GEGENPROBE: zu breite Seite → Überlauf erkannt', (m => m.scrollW > m.vw + 1)(await lauf('<div style="width:900px;height:10px;background:#000"></div>')));
  await browser.close();
  console.log(`${ok} Prüfungen bestanden, ${fehler.length} gescheitert`); for (const f of fehler) console.log('  ✗ ' + f);
  process.exit(fehler.length ? 1 : 0);
}

const out = process.argv[2]; if (!out || out.startsWith('--')) { console.error('Aufruf: live.mjs <ausgabeordner> [--url=…] [--g=…]  |  live.mjs --selbsttest'); process.exit(2); }
const url = arg('url') || 'https://luxestyle.ch/';
const G = (arg('g') || '390x664x2,390x844x2,1440x900x1').split(',').map(s => s.split('x').map(Number));
fs.mkdirSync(out, { recursive: true });
const browser = await starte();
for (const [w, h, dpr = 1] of G) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: dpr, isMobile: w < 500, hasTouch: w < 800, locale: 'de-CH' });
  const page = await ctx.newPage();
  const res = await page.goto(url + (url.includes('?') ? '&' : '?') + 'nc=' + Date.now(), { waitUntil: 'load', timeout: 60000 }).catch(e => ({ status: () => 'FEHLER ' + String(e).slice(0, 80) }));
  await page.waitForTimeout(3500);
  const m = await page.evaluate(messenImBrowser);
  await page.screenshot({ path: path.join(out, `live_${w}x${h}.png`) });
  console.log(`${w}x${h}: HTTP ${res.status ? res.status() : '?'} · Titelbild ${m.version} · Hero ${JSON.stringify(m.hero)} · H1 ${JSON.stringify(m.h1)} · Knopf ${JSON.stringify(m.knopf)} · Karten ${m.karten} · Überlauf ${m.scrollW > m.vw + 1 ? 'JA' : 'nein'} · Bilder ${m.kb} KB`);
  await ctx.close();
}
await browser.close();
