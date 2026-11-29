// Regressionen für Anzeige-Races, beschädigte Daten und verlorene Speicherschreibvorgänge.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {spawn} = require('node:child_process');
const path = require('node:path');
const KEY = 'aban-daytrading-papier-v1', port = 8774;
const snapshot = fs.readFileSync(path.join(__dirname, 'strategie-vergleich.json'), 'utf8');
const server = spawn(process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3'),
  [path.join(__dirname, 'daytrading_start.py'), '--kein-browser', '--ohne-umfeldquellen', '--port', String(port)], {stdio: 'ignore'});
const qualitySnapshot=fs.readFileSync(path.join(__dirname,'strategie-pruefstand.json'),'utf8');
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
  await context.route(`http://127.0.0.1:${port}/strategie-pruefstand.json`,async route=>{
    if(delayReport)await gate;try{await route.fulfill({contentType:'application/json',body:qualitySnapshot});}catch{}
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
(async()=>{
  for(let i=0;i<40;i++){try{if((await fetch(`http://127.0.0.1:${port}`)).ok)break;}catch{}await new Promise(r=>setTimeout(r,100));}
  browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});
  await scenario('Gespeicherter Prüfstand, Kurzausschnitt und Export ohne Änderung von Konten',false,async(page,release)=>{
    await page.waitForFunction(()=>document.querySelectorAll('#quality-results tr').length===8);
    assert.match(await page.locator('#quality-verdict').textContent(),/Kein positiver Kandidat/);
    assert.match(await page.locator('#quality-coverage').textContent(),/32 Tage.*30 Tage/);
    assert.equal(await page.locator('#quality-folds li').count(),6);
    const saved=await page.evaluate(()=>JSON.stringify({...localStorage}));
    await page.locator('#quality-run').click();assert.match(await page.locator('#quality-period').textContent(),/60 Minuten/);
    assert.match(await page.locator('#quality-status').textContent(),/Kurzausschnitt/);
    assert.equal(await page.evaluate(()=>JSON.stringify({...localStorage})),saved);
    const waiting=page.waitForEvent('download');await page.locator('#quality-export').click();const download=await waiting;
    const report=JSON.parse(fs.readFileSync(await download.path(),'utf8'));
    assert.equal(report.format,'aban-strategie-pruefstand');assert.equal(report.paperOnly,true);
    assert.equal(report.independentForwardConfirmed,false);assert.equal(report.minutesPerMarket,60);
    assert.equal(report.markets.BTCUSDT.length,60);assert.ok(report.results.every(r=>!r.checks.enoughMinutes));
    await page.setViewportSize({width:320,height:900});assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  });
  await scenario('Später gespeicherter Prüfbericht überschreibt keinen selbst berechneten Ausschnitt',true,async(page,release)=>{
    await page.locator('#quality-run').click();release();await page.waitForTimeout(300);
    assert.match(await page.locator('#quality-period').textContent(),/60 Minuten/);assert.match(await page.locator('#quality-status').textContent(),/Kurzausschnitt/);
    assert.equal(await page.locator('#quality-results tr').count(),8);
  });
  if(failures)throw Error(failures+' Qualitäts-Browserfälle fehlgeschlagen');
  console.log('2 Qualitäts-Browserfälle bestanden; keine Kontoschreibvorgänge oder Börsenaufträge.');
})().catch(e=>{console.error(e.message);process.exitCode=1;}).finally(async()=>{if(browser)await browser.close();server.kill();});
