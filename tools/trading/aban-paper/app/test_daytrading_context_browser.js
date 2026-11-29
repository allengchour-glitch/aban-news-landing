// Regressionen für Anzeige-Races, beschädigte Daten und verlorene Speicherschreibvorgänge.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {spawn} = require('node:child_process');
const path = require('node:path');
const KEY = 'aban-daytrading-papier-v1', port = 8773;
const snapshot = fs.readFileSync(path.join(__dirname, 'strategie-vergleich.json'), 'utf8');
const server = spawn(process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3'),
  [path.join(__dirname, 'daytrading_start.py'), '--kein-browser', '--ohne-umfeldquellen', '--port', String(port)], {stdio: 'ignore'});
let browser, failures = 0;
async function scenario(name, delayReport, check, initialPrices = {}) {
  const context = await browser.newContext(), errors = [];
  const feed = {btc:100,eth:50,now:Date.parse('2026-11-14T12:00:00Z'),sourceError:false,hang:false,...initialPrices};
  let release;
  const gate = new Promise(r => {release = r;});
  await context.route(`http://127.0.0.1:${port}/strategie-vergleich.json`, async route => {
    if (delayReport) await gate;
    try {await route.fulfill({contentType: 'application/json', body: snapshot});} catch {}
  });
  await context.route(`http://127.0.0.1:${port}/api/market-context`,async route=>{
    if(feed.hang)await gate;
    if(feed.sourceError===503){await route.fulfill({status:503,body:'offline'});return;}
    const source=(id,items)=>({id,name:id,status:feed.sourceError?'error':'ok',fetchedAt:feed.now,nextTry:feed.now+300000,items,skipped:0,error:feed.sourceError?'HTTP 429':null});
    const sources=[source('fed',[{title:'Fed-Testmeldung',url:'https://www.federalreserve.gov/test',publishedAt:feed.now-1000}]),
      source('coindesk',[{title:'<img src=x onerror="window.contextXSS=true">',url:'https://www.coindesk.com/test',publishedAt:feed.now-2000}]),
      source('bls',[{title:'BLS-Testtermin',start:'20261114T071000',timezone:'US-Eastern',url:'https://www.bls.gov/schedule/'}])];
    await route.fulfill({contentType:'application/json',body:JSON.stringify({version:1,enabled:true,sources})});
  });
  await context.route('https://data-api.binance.vision/**', async route => {
    const u = new URL(route.request().url()), now = feed.now, price = u.searchParams.get('symbol') === 'BTCUSDT' ? feed.btc : feed.eth;
    let data;
    if (u.pathname.endsWith('bookTicker')) data = {bidPrice: String(price), askPrice: String(price + .01)};
    else if (u.pathname.endsWith('trades')) data = [{time: now}];
    else {const end = Math.floor(now / 60000) * 60000; data = Array.from({length: 60}, (_, i) => {
      const t = end - (60 - i) * 60000; return [t, price, price, price, price, 1, t + 59999]; });}
    await route.fulfill({contentType: 'application/json', body: JSON.stringify(data)});
  });
  const page = await context.newPage(); page.on('pageerror', e => errors.push(e.message));
  try {
    await page.clock.setFixedTime(feed.now);
    await page.goto(`http://127.0.0.1:${port}`);
    await page.waitForFunction(() => !document.getElementById('long').disabled);
    await check(page, release, feed); assert.deepEqual(errors, []); console.log('OK ' + name);
  } catch (e) {failures++; console.error('FAIL ' + name + ': ' + e.message);}
  finally {release(); await context.close();}
}
(async()=>{
  for(let i=0;i<40;i++){try{if((await fetch(`http://127.0.0.1:${port}`)).ok)break;}catch{}await new Promise(r=>setTimeout(r,100));}
  browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});
  await scenario('Umfeld berechnen, Termine umrechnen und Einstiegskontext dauerhaft erhalten',false,async(page,release,feed)=>{
    await page.waitForFunction(()=>document.getElementById('context-status').textContent.includes('3 von 3'));
    assert.match(await page.locator('#BTCUSDT-context-trend').textContent(),/gleich/);
    assert.match(await page.locator('#context-event-warning').textContent(),/10 Minuten.*BLS-Testtermin/);
    assert.equal(await page.locator('#context-news img').count(),0);assert.equal(await page.evaluate(()=>!!window.contextXSS),false);
    await page.locator('#long').click();
    const captured=await page.evaluate(k=>JSON.parse(localStorage.getItem(k)).position.environment,KEY);
    assert.equal(captured.role,'observationOnly');assert.equal(captured.headlines.length,2);
    assert.equal(captured.nextEvent.time,feed.now+600000);assert.equal(captured.markets.BTCUSDT.volumeRatio,1);
    await page.locator('#close').click();
    feed.sourceError=true;await page.reload();
    await page.waitForFunction(()=>document.getElementById('context-sources').textContent.includes('HTTP 429'));
    assert.equal(await page.locator('#context-event-warning').isHidden(),true);
    const saved=await page.evaluate(k=>JSON.parse(localStorage.getItem(k)).trades[0].environment,KEY);assert.deepEqual(saved,captured);
    await page.waitForFunction(()=>!document.getElementById('forward-start').disabled);await page.locator('#forward-start').click();
    await page.locator('#forward-report').click();const report=JSON.parse(await page.locator('#forward-report-text').inputValue());
    assert.ok(report.marketEnvironment.sources.every(s=>!s.fresh));assert.equal(report.marketEnvironment.headlines.length,0);
    await page.context().setOffline(true);await page.waitForFunction(()=>!navigator.onLine);await page.waitForTimeout(100);
    assert.match(await page.locator('#BTCUSDT-context-cost').textContent(),/unbekannt/);
    await page.setViewportSize({width:320,height:900});assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  });
  await scenario('Fehlende Nachrichten verhindern weder Papiertrade noch Stoppschutz',false,async(page,release,feed)=>{
    await page.waitForFunction(()=>document.getElementById('context-status').textContent.includes('HTTP 503'));
    await page.locator('#long').click();const captured=await page.evaluate(k=>JSON.parse(localStorage.getItem(k)).position.environment,KEY);
    assert.ok(captured.sources.every(s=>!s.fresh));feed.btc=97;await page.reload();
    await page.waitForFunction(k=>JSON.parse(localStorage.getItem(k)).trades.length===1,KEY);
    const state=await page.evaluate(k=>JSON.parse(localStorage.getItem(k)),KEY);assert.equal(state.position,null);assert.equal(state.trades[0].reason,'Stop');
  },{sourceError:503});
  await scenario('Langsame Umfeldquelle blockiert Kauf und Schließung nicht',false,async(page,release)=>{
    await page.locator('#long').click();await page.locator('#close').click();
    const state=await page.evaluate(k=>JSON.parse(localStorage.getItem(k)),KEY);assert.equal(state.trades.length,1);release();
  },{hang:true});
  if(failures)throw Error(failures+' Umfeld-Browserfälle fehlgeschlagen');
  console.log('3 Umfeld-Browserfälle bestanden, keine Börsenorders oder externen Nachrichtenabfragen.');
})().catch(e=>{console.error(e.message);process.exitCode=1;}).finally(async()=>{if(browser)await browser.close();server.kill();});
