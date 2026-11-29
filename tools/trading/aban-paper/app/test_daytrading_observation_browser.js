// Marktdaten ausschließlich als Testfixtures; keine Anbieteranfragen oder Orders.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const path = require('node:path');
const port = 8788, base = `http://127.0.0.1:${port}`;
const server = spawn('python3', [path.join(__dirname,'daytrading_start.py'),'--kein-browser','--ohne-umfeldquellen','--ohne-autobot','--port',String(port)],{stdio:'ignore'});
let browser;
(async()=>{
  let ready=false;
  for(let i=0;i<50;i++) {try {if((await fetch(base)).ok) {ready=true;break;}} catch {} await new Promise(r=>setTimeout(r,100));}
  assert.ok(ready,'Lokaler Testserver erreichbar');
  browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});
  const context=await browser.newContext({viewport:{width:1440,height:1050}});
  let mode='rising', requests=[], writeRequests=[], releaseOld, oldStarted;
  const names={BTCUSDT:'Bitcoin',ETHUSDT:'Ethereum',AAPL:'Apple',MGC:'Gold · Micro Gold',MES:'S&P 500 · Micro E-mini'};
  const fixture=(symbol,range)=>{
    const now=Date.now(), yahoo=!symbol.endsWith('USDT'), index=symbol==='MES';
    const prices=mode==='falling'?[100,110,90,80]:mode==='flat'?[100,100,100,100]:[100,120,108,132];
    const length=range==='1y'?365*86400000:range==='1mo'?29*86400000:range==='3mo'?89*86400000:range==='5d'?4*86400000:18*3600000;
    const data={format:'aban-market-observation',version:1,paperOnly:true,ordersEnabled:false,symbol,range,interval:range==='1d'?'5m':range==='5d'?'1h':'1d',servedAt:now,status:'ok',fetchedAt:now,nextTry:now+30000,error:null,
      instrument:{name:names[symbol]||symbol,category:yahoo?'aktien':'krypto',source:yahoo?'Yahoo Finance':'Binance Spot',sourceSymbol:symbol==='MGC'?'GC=F':index?'^GSPC':symbol,referenceNote:symbol==='MGC'?'Gold-Future GC=F als Referenz; kein ausführbarer MGC-Kurs.':index?'S&P-500-Index als Referenz; kein MES-Kontrakt.':'Öffentliche Kursbeobachtung',currency:yahoo?'USD':'USDT',unit:symbol==='MGC'?'USD / Feinunze':index?'Punkte':yahoo?'USD':'USDT'},
      quote:{price:134,asOf:now-1000,change:2,changePct:1.5151515,changeLabel:yahoo?'Zum vorherigen Börsenschluss':'24 Stunden',marketState:'unknown',delaySeconds:null},
      points:prices.map((close,i)=>({time:now-20000-length+i*length/3,close})),stats:null};
    if(mode==='stale') data.quote.asOf=now-3600000;
    if(mode==='loading') data.status='loading';
    if(mode==='error') {data.status='error';data.nextTry=now+3600000;data.error='Nicht verfügbar';}
    if(mode==='empty') {data.status='error';data.quote=null;data.points=[];data.fetchedAt=null;}
    if(mode==='disabled') {data.status='disabled';data.quote=null;data.points=[];data.fetchedAt=null;}
    if(mode==='malformed') data.points[2].close=null;
    if(mode==='duplicate') data.points[2].time=data.points[1].time;
    if(mode==='future') data.quote.asOf=now+30000;
    if(mode==='overflow') {data.points[0].close=1e-300;data.points[1].close=1e300;}
    return data;
  };
  await context.route('**/*',async route=>{
    const req=route.request(),url=new URL(req.url());
    if(req.method()!=='GET') writeRequests.push(req.url());
    if(url.origin!==base) return route.abort();
    if(url.pathname==='/api/markets/observation') {
      const symbol=url.searchParams.get('symbol'),range=url.searchParams.get('range');requests.push({symbol,range});
      const data=fixture(symbol,range);
      if(mode==='race'&&symbol==='AAPL') {oldStarted();await new Promise(r=>{releaseOld=r;});}
      try{return await route.fulfill({json:data});}catch{return;}
    }
    if(url.pathname==='/api/markets/catalog') return route.continue();
    if(url.pathname.startsWith('/api/')) return route.fulfill({json:{available:false,paperOnly:true,error:'Offline-Test'}});
    return route.continue();
  });
  const page=await context.newPage(), errors=[];
  page.on('pageerror',error=>errors.push(error.message));
  await page.goto(base);
  await page.waitForFunction(()=>document.getElementById('obs-direction-text').textContent.includes('Gestiegen'));
  assert.equal(await page.locator('#obs-instrument option').count(),31);
  assert.match(await page.locator('#obs-period-change').textContent(),/32,00/);
  assert.equal(await page.locator('#obs-price').textContent(),'134');
  assert.match(await page.locator('#obs-drawdown').textContent(),/-10,00/);
  assert.match(await page.locator('#obs-value').textContent(),/100 → 132/);
  assert.match(await page.locator('#obs-selected').textContent(),/132 USDT/);
  assert.equal(await page.locator('#obs-chart svg').count(),1);
  assert.equal(await page.locator('#obs-status').getAttribute('data-state'),'current');
  await page.uncheck('#obs-auto');
  await page.selectOption('#obs-range','1y');
  await page.waitForFunction(()=>document.getElementById('obs-coverage').textContent.includes('Tagespunkte'));
  assert.equal(requests.at(-1).range,'1y');
  await page.selectOption('#obs-scale','percent');
  assert.match(await page.locator('#obs-chart svg').textContent(),/%/);
  await page.locator('#obs-point').fill('0');
  assert.match(await page.locator('#obs-selected').textContent(),/100 USDT/);
  console.log('ok 31 Märkte, Jahresauswahl, Kurs/Prozent, Hoch/Tief/Rückgang und Wertindex aus echten Fixturepunkten');

  mode='falling';await page.click('#obs-refresh');
  await page.waitForFunction(()=>document.getElementById('obs-direction-text').textContent.includes('Gefallen'));
  assert.match(await page.locator('#obs-period-change').textContent(),/-20,00/);
  assert.match(await page.locator('#obs-drawdown').textContent(),/-27,27/);
  mode='flat';await page.click('#obs-refresh');
  await page.waitForFunction(()=>document.getElementById('obs-direction-text').textContent.includes('Unverändert'));
  assert.equal(await page.locator('#obs-chart svg').count(),1);
  console.log('ok fallende und unveränderte Reihe, kein fiktiver Gewinn');

  mode='rising';await page.selectOption('#obs-instrument','MGC');
  await page.waitForFunction(()=>document.getElementById('obs-name').textContent.includes('GC=F'));
  assert.match(await page.locator('#obs-reference').textContent(),/kein ausführbarer MGC-Kurs/);
  assert.match(await page.locator('#obs-status').textContent(),/Echtzeit nicht bestätigt/);
  assert.equal(await page.locator('#obs-unit').textContent(),'USD / Feinunze');
  await page.evaluate(()=>window.dispatchEvent(new CustomEvent('aban-observe-market',{detail:{symbol:'MES'}})));
  await page.waitForFunction(()=>document.getElementById('obs-name').textContent.includes('^GSPC'));
  assert.equal(await page.locator('#obs-unit').textContent(),'Punkte');
  assert.match(await page.locator('#obs-value-note').textContent(),/kein Geldbetrag/);
  console.log('ok Referenzkontrakte und Indexpunkte, ungeklärte Verzögerung sichtbar, Katalog-Ereignis');

  await page.selectOption('#obs-instrument','BTCUSDT');
  await page.waitForFunction(()=>document.getElementById('obs-name').textContent.includes('BTCUSDT'));
  mode='stale';await page.click('#obs-refresh');
  await page.waitForFunction(()=>document.getElementById('obs-status').textContent.includes('Älterer Kursstand'));
  assert.notEqual(await page.locator('#obs-status').getAttribute('data-state'),'current');
  mode='error';await page.click('#obs-refresh');
  await page.waitForFunction(()=>document.getElementById('obs-status').textContent.includes('letzte bekannte Stand'));
  assert.match(await page.locator('#obs-status').textContent(),/frühestens/);
  assert.equal(await page.locator('#obs-chart svg').count(),1);
  for(const fault of ['empty','malformed','duplicate','future','overflow','disabled']) {
    mode=fault;await page.click('#obs-refresh');
    await page.waitForFunction(()=>document.querySelectorAll('#obs-chart svg').length===0);
    assert.equal(await page.locator('#obs-price').textContent(),'—');
    assert.equal(await page.locator('#obs-point').isDisabled(),true);
    assert.notEqual(await page.locator('#obs-status').getAttribute('data-state'),'current');
  }
  console.log('ok alter Kurs, Anbieterfehler, leere/beschädigte Reihe, doppelte/future Zeiten und Offlinebetrieb');

  mode='race';const held=new Promise(r=>{oldStarted=r;});
  await page.selectOption('#obs-instrument','AAPL');await held;
  await page.selectOption('#obs-instrument','ETHUSDT');
  await page.waitForFunction(()=>document.getElementById('obs-name').textContent.includes('ETHUSDT')&&document.getElementById('obs-price').textContent==='134');
  releaseOld();await page.waitForTimeout(100);
  assert.match(await page.locator('#obs-name').textContent(),/ETHUSDT/);
  assert.deepEqual(writeRequests,[]);
  console.log('ok schnelle Auswahlwechsel lassen ältere Antworten nicht gewinnen; ausschließlich GET');

  mode='rising';await page.selectOption('#obs-instrument','AAPL');
  await page.waitForFunction(()=>document.getElementById('obs-name').textContent.includes('AAPL')&&document.getElementById('obs-direction-text').textContent.includes('Gestiegen'));
  await page.locator('#market-observation').evaluate(node=>node.scrollIntoView({block:'start',behavior:'instant'}));
  await page.locator('#market-observation').screenshot({path:'/tmp/aban-market-observation-desktop.png'});
  await page.setViewportSize({width:320,height:850});
  await page.locator('#market-observation').evaluate(node=>node.scrollIntoView({block:'start',behavior:'instant'}));
  assert.equal(await page.locator('#market-observation').evaluate(node=>node.scrollWidth<=node.clientWidth+1),true);
  await page.locator('#market-observation').screenshot({path:'/tmp/aban-market-observation-mobile.png'});
  assert.deepEqual(errors,[]);
  console.log('ok Desktop und 320px Mobilansicht ohne Überlauf oder JS-Fehler');
})().then(()=>{process.exitCode=0;}).catch(error=>{console.error(error);process.exitCode=1;}).finally(async()=>{await browser?.close();server.kill();});
