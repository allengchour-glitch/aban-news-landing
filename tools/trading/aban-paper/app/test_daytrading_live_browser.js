// Fehlerfälle im laufenden Papierbetrieb, ausschließlich künstliche Marktdaten.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const path = require('node:path');
const KEY = 'aban-daytrading-papier-v1', port = 8769;
const server = spawn(process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3'),
  [path.join(__dirname, 'daytrading_start.py'), '--kein-browser', '--ohne-umfeldquellen', '--port', String(port)], {stdio: 'ignore'});
let browser, failed = 0;
const errors = [];
async function scenario(name, check) {
  const context = await browser.newContext(), state = {btc: 100, eth: 50, offline: false, candlesFail: false, slowEth: false, slowBtc: false, ethLimited: false, limited: false, calls: 0};
  let closed = false;
  await context.route('https://data-api.binance.vision/**', async route => {
    try {
      state.calls++;
      const u = new URL(route.request().url()), now = Date.now(), eth = u.searchParams.get('symbol') === 'ETHUSDT', price = eth ? state.eth : state.btc;
      if (state.slowEth && eth) await new Promise(r => setTimeout(r, 5500));
      if (state.slowBtc && !eth) await new Promise(r => setTimeout(r, 800));
      if (state.limited || (eth && state.ethLimited)) return await route.fulfill({status: 429, headers: {'Retry-After': new Date(now + 120000).toUTCString(), 'Access-Control-Expose-Headers': 'Retry-After'}, body: '{}'});
      if (state.offline || (state.candlesFail && u.pathname.endsWith('klines'))) return await route.fulfill({status: 503, body: '{}'});
      let data;
      if (u.pathname.endsWith('bookTicker')) data = {bidPrice: String(price), askPrice: String(price + .01)};
      else if (u.pathname.endsWith('trades')) data = [{time: Date.now()}];
      else {const end = Math.floor(now / 60000) * 60000; data = Array.from({length: 60}, (_, i) => {
        const t = end - (60 - i) * 60000; return [t, price, price, price, price, 1, t + 59999]; });}
      await route.fulfill({contentType: 'application/json', body: JSON.stringify(data)});
    } catch (e) { if (!closed) throw e; }
  });
  const page = await context.newPage(); page.on('pageerror', e => errors.push(e.message));
  const load = async () => {await page.goto(`http://127.0.0.1:${port}`); await page.waitForFunction(() => !document.getElementById('long').disabled);};
  try {await check(page, state, load); console.log('OK ' + name);}
  catch (e) {failed++; console.error('FAIL ' + name + ': ' + e.message);}
  finally {closed = true; await context.close();}
}
(async () => {
  let ready = false;
  for (let i = 0; i < 40; i++) {try {if ((await fetch(`http://127.0.0.1:${port}`)).ok) {ready = true; break;}} catch {} await new Promise(r => setTimeout(r, 100));}
  assert.ok(ready, 'Prüfserver startet');
  browser = await chromium.launch({headless: true, ...(process.env.CHROMIUM_PATH ? {executablePath: process.env.CHROMIUM_PATH} : {}), args: ['--no-sandbox']});
  await scenario('Live-Kurse beim Konto ohne private Abrufe, alte Kurse verschwinden', async(page,s,load)=>{
    let privateReads=0;page.on('request',r=>{if(r.url().includes('/api/binance/account'))privateReads++;});
    await load();
    assert.equal(await page.locator('#BTCUSDT-account-market').getAttribute('data-live'),'true');
    assert.match(await page.locator('#BTCUSDT-account-price').textContent(),/100.*USDT/);
    assert.match(await page.locator('#ETHUSDT-account-book').textContent(),/Bid 50.*Ask 50/);
    s.btc=123;
    await page.waitForFunction(()=>document.getElementById('BTCUSDT-account-price').textContent.startsWith('123'),null,{timeout:12000});
    s.offline=true;
    await page.waitForFunction(()=>document.getElementById('BTCUSDT-account-price').textContent==='—',null,{timeout:20000});
    assert.equal(await page.locator('#BTCUSDT-account-market').getAttribute('data-live'),'false');
    assert.match(await page.locator('#BTCUSDT-account-age').textContent(),/veraltet/);
    assert.equal(privateReads,0);
  });
  await scenario('Frischer Positionskurs schließt trotz ausgefallener Kerzen', async (page, s, load) => {
    await load(); await page.locator('#long').click(); s.btc = 95; s.candlesFail = true;
    await page.reload();
    await page.waitForFunction(() => document.getElementById('history').textContent.includes('Stop'), null, {timeout: 4000});
    assert.match(await page.locator('#position').textContent(), /Keine offene/);
  });
  await scenario('Langsamer ETH-Markt blockiert BTC-Stop nicht', async (page, s, load) => {
    await load(); await page.locator('#long').click(); s.btc = 95; s.slowEth = true;
    await page.reload();
    await page.waitForFunction(() => document.getElementById('history').textContent.includes('Stop'), null, {timeout: 4000});
  });
  await scenario('Stoppwunsch bleibt nach Neustart erhalten und schließt bei Erholung', async (page, s, load) => {
    await load(); await page.locator('#long').click(); s.offline = true; await page.reload();
    await page.locator('#halt').click();
    const saved = await page.evaluate(k => JSON.parse(localStorage.getItem(k)), KEY);
    assert.equal(saved.halted, true); assert.equal(saved.closeRequested, true);
    assert.equal(await page.locator('#resume').isDisabled(), true);
    await page.reload(); assert.equal(await page.locator('#long').isDisabled(), true);
    s.offline = false; s.btc = 101; await page.reload();
    await page.waitForFunction(() => document.getElementById('history').textContent.includes('Stopp-Knopf'), null, {timeout: 5000});
    assert.equal(await page.locator('#long').isDisabled(), true);
    await page.locator('#resume').click(); await page.waitForFunction(() => !document.getElementById('long').disabled);
    assert.equal(await page.locator('#auto').getAttribute('aria-pressed'), 'false');
  });
  await scenario('Wiederhergestellte ETH-Position zeigt ETH-Auswahl', async (page, s, load) => {
    await load(); await page.locator('#symbol').selectOption('ETHUSDT'); await page.locator('#long').click(); await page.reload();
    await page.waitForFunction(() => document.getElementById('position').textContent.includes('ETHUSDT'));
    assert.equal(await page.locator('#symbol').inputValue(), 'ETHUSDT');
  });
  await scenario('HTTP-Datum als Drosselungsfrist bleibt beim Neuladen erhalten', async (page, s, load) => {
    await load(); s.limited = true; await page.reload();
    await page.waitForFunction(() => document.getElementById('message').textContent.includes('drosselt') || document.getElementById('connection-status').textContent.includes('Wartefrist'), null, {timeout: 5000});
    const saved = await page.evaluate(k => JSON.parse(localStorage.getItem(k)), KEY);
    assert.ok(saved.marketPauseUntil > Date.now() + 100000);
    assert.ok(saved.marketPauseUntil < Date.now() + 125000, 'HTTP-Datum wurde gelesen, nicht durch Standardfrist ersetzt');
    const before = s.calls; s.limited = false; await page.reload(); await page.waitForTimeout(1000);
    assert.equal(s.calls, before); assert.equal(await page.locator('#long').isDisabled(), true);
  });
  await scenario('Stopp während Fremdmarkt-Abruf wird von späterer Antwort nicht aufgehoben', async (page, s, load) => {
    await load(); await page.locator('#long').click(); s.slowEth = true; await page.reload();
    await page.waitForFunction(() => !document.getElementById('close').disabled);
    await page.locator('#halt').click(); await page.waitForTimeout(6000);
    const saved = await page.evaluate(k => JSON.parse(localStorage.getItem(k)), KEY);
    assert.equal(saved.halted, true); assert.equal(saved.position, null);
    assert.equal(await page.locator('#long').isDisabled(), true);
    assert.equal(await page.locator('#auto').getAttribute('aria-pressed'), 'false');
  });
  await scenario('Veralteter Gewinn und beide Kursanzeigen sind erkennbar markiert', async (page, s, load) => {
    await load(); await page.locator('#long').click(); s.offline = true;
    await page.waitForTimeout(12000);
    assert.match(await page.locator('#equity').textContent(), /alt/);
    assert.match(await page.locator('#net').textContent(), /alt/);
    assert.match(await page.locator('#BTCUSDT-time').textContent(), /Veraltet/);
    assert.match(await page.locator('#ETHUSDT-time').textContent(), /Veraltet/);
    assert.equal(await page.locator('#close').isDisabled(), true);
  });
  await scenario('ETH-Drosselung verwirft bereits angeforderte frische BTC-Stopquote nicht', async (page, s, load) => {
    await load(); await page.locator('#long').click(); s.btc = 95; s.slowBtc = true; s.ethLimited = true;
    await page.reload();
    await page.waitForFunction(() => document.getElementById('history').textContent.includes('Stop'), null, {timeout: 4000});
    assert.equal(await page.locator('#long').isDisabled(), true);
    const saved = await page.evaluate(k => JSON.parse(localStorage.getItem(k)), KEY);
    assert.ok(saved.marketPauseUntil > Date.now()); assert.equal(saved.position, null);
  });
  await scenario('Zweitfenster fragt auch nach online-Ereignis nichts ab und überschreibt kein Konto', async (page, s, load) => {
    await load(); const second = await page.context().newPage();
    await second.goto(`http://127.0.0.1:${port}`);
    await second.waitForFunction(() => document.getElementById('message').textContent.includes('anderen Fenster'));
    await page.bringToFront(); await page.locator('#long').click();
    let requests = 0; second.on('request', r => {if (r.url().startsWith('https://data-api.binance.vision/')) requests++;});
    s.ethLimited = true; await second.evaluate(() => dispatchEvent(new Event('online'))); await second.waitForTimeout(1000);
    assert.equal(requests, 0);
    const saved = await page.evaluate(k => JSON.parse(localStorage.getItem(k)), KEY);
    assert.equal(saved.position.side, 'long'); await second.close();
  });
  assert.deepEqual(errors, []);
  if (failed) throw Error(failed + ' Live-Gegenproben fehlgeschlagen.');
  console.log('10 Live-Gegenproben bestanden, keine echten Börsenanfragen.');
})().catch(e => {console.error(e.message); process.exitCode = 1;}).finally(async () => {if (browser) await browser.close(); server.kill();});
