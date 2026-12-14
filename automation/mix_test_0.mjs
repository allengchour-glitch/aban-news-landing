/* mix_test_0.mjs — Funktionstest des Outfit-Helfer-Mixers (14.12.2026): Seite laden, «Mixen» öffnen, Auswahl je Platz zählen, JS-Fehler melden.
   Läuft wie site_shot.mjs über curl (Cloud-IP-Trick). Nutzung: node automation/mix_test_0.mjs [url] [out.png] */
const { chromium } = await import(process.env.PLAYWRIGHT_PFAD || '/opt/node-tools/node_modules/playwright/index.mjs');
import { execFile } from 'node:child_process';
import fs from 'node:fs';
const URL = process.argv[2] || 'https://luxestyle.ch/pages/outfit-helfer';
const OUT = process.argv[3] || '/tmp/mix_test.png';
const PROXY = process.env.HTTPS_PROXY || process.env.https_proxy || '';
const CHROME = ['/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', '/opt/pw-browsers/chromium-1194/chrome-linux/chrome'].find(p => fs.existsSync(p));
let seq = 0;
const curlGet = url => new Promise(res => {
  const f = '/tmp/_mx' + (seq++);
  execFile('curl', ['-sSL', '--max-time', '40', '-x', PROXY, '-o', f, '-w', '%{content_type}', url, '--compressed'], { maxBuffer: 1e8 }, (e, out) => {
    if (e) return res(null);
    try { const body = fs.readFileSync(f); res({ ct: (out || '').trim() || 'text/html', body }); } catch { res(null); }
  });
});
const b = await chromium.launch({ executablePath: CHROME, args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
await ctx.route('**/*', async route => {
  const u = route.request().url();
  if (!/^https?:/.test(u)) return route.continue();
  const r = await curlGet(u);
  if (!r) return route.abort();
  try { await route.fulfill({ status: 200, contentType: r.ct, body: r.body }); } catch { try { route.abort(); } catch {} }
});
const p = await ctx.newPage();
const errs = [];
p.on('pageerror', e => errs.push('pageerror: ' + e.message.slice(0, 200)));
p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text().slice(0, 160)); });
await p.goto(URL + (URL.includes('?') ? '&' : '?') + 'mx=' + Date.now(), { waitUntil: 'domcontentloaded', timeout: 90000 }).catch(e => console.log('nav', e.message));
await p.waitForTimeout(9000);
const info = async tag => {
  const o = await p.evaluate(() => ({
    chips: document.querySelectorAll('.mxl-nav [data-shelf-category]').length,
    items: document.querySelectorAll('[data-shelf-handle]').length,
    tail: ((document.querySelector('.mxl-tail p') || {}).textContent || '').slice(0, 80),
    mix: !!document.querySelector('dialog.of-mix[open]'),
    slots: document.querySelectorAll('[data-mix-slot]').length,
  }));
  console.log(tag, JSON.stringify(o));
  return o;
};
await info('vor Mixen');
const btn = await p.$('[data-act=mix]');
console.log('Mixen-Knopf:', !!btn);
if (btn) {
  await btn.click().catch(e => console.log('klick', e.message));
  await p.waitForTimeout(9000);
  await info('Mixer offen');
  const slots = await p.$$('[data-mix-slot]');
  console.log('Plätze:', slots.length);
  for (let i = 0; i < Math.min(slots.length, 3); i++) {
    await slots[i].click().catch(() => {});
    await p.waitForTimeout(8000);
    await info('Platz ' + i);
  }
  const more = await p.$('[data-shelf=more],[data-shelf=expand]');
  if (more) { await more.click().catch(() => {}); await p.waitForTimeout(12000); await info('nach Mehr'); }
}
await p.screenshot({ path: OUT });
console.log('Fehler:', errs.length ? errs.slice(0, 6) : 'keine');
await b.close();
