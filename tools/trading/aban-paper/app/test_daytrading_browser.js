// Browserprüfung mit künstlichen Kursen; keine Börsenverbindung.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const path = require('node:path');
const KEY = 'aban-daytrading-papier-v1', port = 8768;
const server = spawn(process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3'),
  [path.join(__dirname, 'daytrading_start.py'), '--kein-browser', '--ohne-umfeldquellen', '--port', String(port)], {stdio: 'ignore'});
let browser;
(async () => {
  let ready = false;
  for (let i = 0; i < 40; i++) {
    try { if ((await fetch(`http://127.0.0.1:${port}`)).ok) { ready = true; break; } } catch {}
    await new Promise(r => setTimeout(r, 100));
  }
  assert.ok(ready, 'Lokaler Prüfserver startet');
  browser = await chromium.launch({headless: true, ...(process.env.CHROMIUM_PATH ? {executablePath: process.env.CHROMIUM_PATH} : {}), args: ['--no-sandbox']});
  const context = await browser.newContext({viewport: {width: 1280, height: 1000}});
  let rateLimited = false;
  await context.route('https://data-api.binance.vision/**', async route => {
    const u = new URL(route.request().url()), now = Date.now(), base = u.searchParams.get('symbol') === 'BTCUSDT' ? 100 : 50;
    if (rateLimited) return route.fulfill({status: 429, headers: {'Retry-After': '120'}, body: '{}'});
    let data;
    if (u.pathname.endsWith('bookTicker')) data = {bidPrice: String(base), askPrice: String(base + .01)};
    else if (u.pathname.endsWith('trades')) data = [{time: now}];
    else { const end = Math.floor(now / 60000) * 60000; data = Array.from({length: 60}, (_, i) => {
      const t = end - (60 - i) * 60000, c = base + Math.sin(i / 5); return [t, c, c, c, c, 1, t + 59999]; }); }
    return route.fulfill({contentType: 'application/json', body: JSON.stringify(data)});
  });
  const page = await context.newPage(), errors = [];
  page.on('pageerror', e => errors.push(e.message));
  const readyToBuy = () => page.waitForFunction(() => !document.getElementById('long').disabled);
  await page.goto(`http://127.0.0.1:${port}`); await readyToBuy();
  await page.waitForFunction(() => document.getElementById('comparison-info').textContent.includes('10080'));
  assert.equal(await page.locator('#comparison-results tr').count(), 8);
  assert.match(await page.locator('#costs').textContent(), /Ziel netto/);
  await page.locator('#strategy').selectOption('breakout');
  await page.locator('#compare').click();
  assert.equal(await page.locator('#comparison-results tr').count(), 8);
  await page.locator('#long').click();
  assert.match(await page.locator('#position').textContent(), /LONG/);
  assert.equal(await page.locator('#short').isDisabled(), true);
  await page.locator('#close').click();
  await page.locator('#symbol').selectOption('ETHUSDT'); await page.locator('#short').click();
  await page.locator('#close').click();
  assert.match(await page.locator('#risk-status').textContent(), /Verlustpause/);
  assert.equal(await page.locator('#auto').isDisabled(), true);
  await page.reload(); await page.waitForFunction(() => document.getElementById('risk-status').textContent.includes('Verlustpause'));
  assert.equal(await page.locator('#long').isDisabled(), true);
  assert.equal(await page.locator('#count').textContent(), '2');
  assert.equal(await page.locator('#history tr').first().locator('td').count(), 8);
  // Abgelaufene Pause als Testvorbedingung, ohne Produktions-Sonderschalter.
  await page.evaluate(key => {const s = JSON.parse(localStorage.getItem(key)); s.risk.pauseUntil = Date.now() - 1; localStorage.setItem(key, JSON.stringify(s));}, KEY);
  await page.reload(); await readyToBuy();
  await page.getByText('Ausstieg einstellen', {exact: true}).click(); await page.locator('#maxMinutes').fill('1');
  await page.locator('#long').click();
  await page.evaluate(key => {const s = JSON.parse(localStorage.getItem(key)); s.position.time = Date.now() - 61000; localStorage.setItem(key, JSON.stringify(s));}, KEY);
  await page.reload();
  await page.waitForFunction(() => document.getElementById('history').textContent.includes('Zeitlimit'));
  assert.match(await page.locator('#position').textContent(), /Keine offene/);
  await readyToBuy(); await page.locator('#auto').click();
  assert.equal(await page.locator('#auto').getAttribute('aria-pressed'), 'true');
  await page.locator('#auto').click();
  const second = await context.newPage(); await second.goto(`http://127.0.0.1:${port}`);
  await second.waitForFunction(() => document.getElementById('message').textContent.includes('anderen Fenster'));
  assert.equal(await second.locator('#close').isDisabled(), true); await second.close(); await page.bringToFront();
  await page.setViewportSize({width: 390, height: 844});
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
  if (process.env.DAYTRADING_SCREENSHOT) await page.screenshot({path: process.env.DAYTRADING_SCREENSHOT, fullPage: true});
  await page.locator('#auto').click(); rateLimited = true;
  await page.waitForFunction(() => document.getElementById('message').textContent.includes('drosselt'), {timeout: 15000});
  assert.equal(await page.locator('#auto').getAttribute('aria-pressed'), 'false');
  await page.waitForTimeout(10500); assert.equal(await page.locator('#long').isDisabled(), true);
  assert.deepEqual(errors, []);
  console.log('Browserprüfung bestanden: Strategieauswahl, Acht-Konten-Vergleich, Long/Short, Kosten, Verlustpause nach Neustart, Zeitlimit, Auto, Fenstersperre, Mobilansicht, HTTP429 und alte Kurse.');
})().catch(e => {console.error(e); process.exitCode = 1;}).finally(async () => {if (browser) await browser.close(); server.kill();});
