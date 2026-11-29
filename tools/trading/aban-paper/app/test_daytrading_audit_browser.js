// Regressionen für Anzeige-Races, beschädigte Daten und verlorene Speicherschreibvorgänge.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {spawn} = require('node:child_process');
const path = require('node:path');
const KEY = 'aban-daytrading-papier-v1', port = 8770;
const snapshot = fs.readFileSync(path.join(__dirname, 'strategie-vergleich.json'), 'utf8');
const server = spawn(process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3'),
  [path.join(__dirname, 'daytrading_start.py'), '--kein-browser', '--ohne-umfeldquellen', '--port', String(port)], {stdio: 'ignore'});
let browser, failures = 0;
async function scenario(name, delayReport, check, initialPrices = {}) {
  const context = await browser.newContext(), errors = [];
  const feed = {btc: 100, eth: 50, ...initialPrices};
  let release;
  const gate = new Promise(r => {release = r;});
  await context.route(`http://127.0.0.1:${port}/strategie-vergleich.json`, async route => {
    if (delayReport) await gate;
    try {await route.fulfill({contentType: 'application/json', body: snapshot});} catch {}
  });
  await context.route('https://data-api.binance.vision/**', async route => {
    const u = new URL(route.request().url()), now = Date.now(), price = u.searchParams.get('symbol') === 'BTCUSDT' ? feed.btc : feed.eth;
    let data;
    if (u.pathname.endsWith('bookTicker')) data = {bidPrice: String(price), askPrice: String(price + .01)};
    else if (u.pathname.endsWith('trades')) data = [{time: now}];
    else {const end = Math.floor(now / 60000) * 60000; data = Array.from({length: 60}, (_, i) => {
      const t = end - (60 - i) * 60000; return [t, price, price, price, price, 1, t + 59999]; });}
    await route.fulfill({contentType: 'application/json', body: JSON.stringify(data)});
  });
  const page = await context.newPage(); page.on('pageerror', e => errors.push(e.message));
  try {
    await page.goto(`http://127.0.0.1:${port}`);
    await page.waitForFunction(() => !document.getElementById('long').disabled);
    await check(page, release, feed); assert.deepEqual(errors, []); console.log('OK ' + name);
  } catch (e) {failures++; console.error('FAIL ' + name + ': ' + e.message);}
  finally {release(); await context.close();}
}
(async () => {
  let ready = false;
  for (let i = 0; i < 40; i++) {try {if ((await fetch(`http://127.0.0.1:${port}`)).ok) {ready = true; break;}} catch {} await new Promise(r => setTimeout(r, 100));}
  assert.ok(ready, 'Prüfserver startet');
  browser = await chromium.launch({headless: true, ...(process.env.CHROMIUM_PATH ? {executablePath: process.env.CHROMIUM_PATH} : {}), args: ['--no-sandbox']});
  await scenario('Später geladener Altbericht überschreibt keinen neuen Vergleich', true, async (page, release) => {
    await page.locator('#compare').click(); assert.match(await page.locator('#comparison-info').textContent(), /60 Minuten/);
    release(); await page.waitForTimeout(300);
    assert.match(await page.locator('#comparison-info').textContent(), /60 Minuten/);
    assert.match(await page.locator('#comparison-status').textContent(), /neu gerechnet/);
  });
  await scenario('Mathematisch beschädigte Position bleibt gesperrt und unverändert gespeichert', false, async page => {
    await page.locator('#long').click();
    const corrupted = await page.evaluate(k => {const s = JSON.parse(localStorage.getItem(k)); s.position.quantity *= 2; const raw = JSON.stringify(s); localStorage.setItem(k, raw); return raw;}, KEY);
    await page.reload(); await page.waitForTimeout(300);
    assert.match(await page.locator('#message').textContent(), /unlesbar/);
    assert.equal(await page.locator('#close').isDisabled(), true);
    assert.equal(await page.evaluate(k => localStorage.getItem(k), KEY), corrupted);
  });
  await scenario('Still verlorener Speicherschreibvorgang wird nicht als Erfolg gemeldet', false, async page => {
    await page.evaluate(k => {const original = Storage.prototype.setItem; Storage.prototype.setItem = function(key, value) {if (key !== k) return original.call(this, key, value);};}, KEY);
    await page.locator('#long').click();
    assert.match(await page.locator('#message').textContent(), /nicht dauerhaft gespeichert/);
    assert.match(await page.locator('#risk-status').textContent(), /Speicher/);
    assert.equal(await page.locator('#close').isDisabled(), true);
  });
  await scenario('Nicht bewertbarer Feed beschädigt weder Konto noch Oberfläche', false, async (page, release, feed) => {
    await page.locator('#long').click();
    const saved = await page.evaluate(k => localStorage.getItem(k), KEY);
    feed.btc = 1e308; await page.reload(); await page.waitForTimeout(300);
    assert.equal(await page.evaluate(k => localStorage.getItem(k), KEY), saved);
    assert.match(await page.locator('#BTCUSDT-time').textContent(), /Ungültiger/);
    assert.equal(await page.locator('#close').isDisabled(), true);
    feed.btc = 1; await page.reload();
    await page.waitForFunction(() => !document.getElementById('close').disabled);
    assert.equal((await page.locator('#equity').textContent()).includes('NaN'), false);
  }, {btc: 1});
  if (failures) throw Error(failures + ' Audit-Gegenproben fehlgeschlagen.');
  console.log('4 Audit-Gegenproben bestanden; keine Börsenaufträge.');
})().catch(e => {console.error(e.message); process.exitCode = 1;}).finally(async () => {if (browser) await browser.close(); server.kill();});
