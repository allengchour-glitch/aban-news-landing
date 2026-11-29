// SETZUNG: simulierte Markt- und Kontodaten ausschließlich für Browserprüfung und Gestaltungsvorschau.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const {spawn}=require('node:child_process');
const path=require('node:path');
const port=8772,base=`http://127.0.0.1:${port}`,T=Math.floor(Date.now()/60000)*60000+20000;
const server=spawn('python3',[path.join(__dirname,'daytrading_start.py'),'--kein-browser', '--ohne-autobot', '--ohne-umfeldquellen','--port',String(port)],{stdio:'ignore'});
let browser;
(async()=>{
  for(let i=0;i<40;i++){try{if((await fetch(base)).ok)break;}catch{}await new Promise(r=>setTimeout(r,100));}
  browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});
  const context=await browser.newContext({viewport:{width:1440,height:1000}}),errors=[];
  await context.route('https://data-api.binance.vision/**',async route=>{
    const u=new URL(route.request().url()),price=u.searchParams.get('symbol')==='BTCUSDT'?98432.15:3247.80;
    let data;
    if(u.pathname.endsWith('bookTicker'))data={bidPrice:String(price),askPrice:String(price+.1)};
    else if(u.pathname.endsWith('trades'))data=[{time:T}];
    else{const end=Math.floor(T/60000)*60000;data=Array.from({length:60},(_,i)=>{
      const time=end-(60-i)*60000,open=price*(1+Math.sin((i-1)/5)*.0007+(i-60)*.00001),close=price*(1+Math.sin(i/5)*.0007+(i-59)*.00001);
      return [time,open,Math.max(open,close)*1.0001,Math.min(open,close)*.9999,close,1,time+59999];});}
    await route.fulfill({contentType:'application/json',body:JSON.stringify(data)});
  });
  await context.route(base+'/api/autobot',route=>route.fulfill({json:{available:true,paperOnly:true,controlToken:'test',desiredRunning:false,running:false,lastTick:T,error:'',net:0,fees:0,closedTrades:0,journalCount:0,journalLastId:0,events:[],books:['BTCUSDT','ETHUSDT'].flatMap(symbol=>['cross','breakout','pullback','reversion'].map(strategy=>({symbol,strategy,position:null,net:0,trades:0,decision:'Noch nicht gestartet'})))}}));
  await context.route(base+'/api/autobot/trades',route=>route.fulfill({json:{format:'aban-paper-trades',paperOnly:true,profile:'standard',throughId:0,totalRecords:0,expectedClosedAtRead:0,items:[],nextBefore:null}}));
  const page=await context.newPage();await page.clock.setFixedTime(T);
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{if(m.type()==='error'&&/Content Security Policy|stylesheet|Failed to load/i.test(m.text()))errors.push(m.text());});
  await page.goto(base);await page.waitForSelector('#BTCUSDT-chart [data-candle]');
  assert.equal(await page.locator('#BTCUSDT-chart [data-candle]').count(),60);
  assert.ok(await page.evaluate(()=>[...document.styleSheets].some(s=>s.href?.endsWith('daytrading.css')&&s.cssRules.length>0)));
  assert.equal(await page.locator('#broker-workspace').evaluate(node=>node.open),false);
  assert.ok((await page.locator('#autobot-service').boundingBox()).y<(await page.locator('#broker-workspace').boundingBox()).y);
  assert.equal(await page.locator('.workspace-intro').count(),1);
  assert.match(await page.locator('#overview-feed').textContent(),/aktuell/);

  // Ein Wechsel der Anzeige darf weder Binance anfragen noch Kontodaten schreiben.
  await page.evaluate(()=>{
    window.designRequests=0;const real=window.fetch;window.fetch=(...args)=>{window.designRequests++;return real(...args);};
    window.designStorage=JSON.stringify({...localStorage});
    document.getElementById('chart-style').value='line';document.getElementById('chart-style').dispatchEvent(new Event('change'));
    document.getElementById('chart-window').value='30';document.getElementById('chart-window').dispatchEvent(new Event('change'));
  });
  assert.equal(await page.locator('#BTCUSDT-chart svg').getAttribute('data-mode'),'line');
  assert.match(await page.locator('#BTCUSDT-change').textContent(),/30 Kerzen/);
  assert.equal(await page.evaluate(()=>window.designRequests),0);
  assert.equal(await page.evaluate(()=>JSON.stringify({...localStorage})===window.designStorage),true);
  await page.locator('#chart-style').selectOption('candles');assert.equal(await page.locator('#ETHUSDT-chart [data-candle]').count(),30);
  await page.locator('#chart-window').selectOption('60');
  // Fadenkreuz/Tastatur bleiben reine Darstellung und zeigen tatsächlich die gewählte Kerze.
  const chart=page.locator('#BTCUSDT-chart svg'),readout=page.locator('#BTCUSDT-chart .chart-readout');
  const last=Number(await readout.getAttribute('data-selected-time'));
  await chart.focus();await page.keyboard.press('ArrowLeft');
  assert.equal(Number(await readout.getAttribute('data-selected-time')),last-60000);
  assert.equal(await chart.locator('[data-crosshair]').getAttribute('visibility'),'visible');
  assert.equal(await chart.locator('[data-last-close]').count(),1);
  await page.keyboard.press('Escape');
  assert.equal(Number(await readout.getAttribute('data-selected-time')),last);
  assert.equal(await chart.locator('[data-crosshair]').getAttribute('visibility'),'hidden');
  await chart.scrollIntoViewIfNeeded();
  const pointer=await chart.evaluate(svg=>{const point=svg.createSVGPoint();point.x=120;point.y=90;const screen=point.matrixTransform(svg.getScreenCTM());return{x:screen.x,y:screen.y};});
  await page.mouse.move(pointer.x,pointer.y);
  await page.waitForFunction(last=>Number(document.querySelector('#BTCUSDT-chart .chart-readout').dataset.selectedTime)<last,last);
  // Dieselben Daten ersetzen keine fokussierte/mit der Maus gelesene Grafik.
  await page.evaluate(()=>{window.originalChart=document.querySelector('#BTCUSDT-chart svg');document.getElementById('chart-window').dispatchEvent(new Event('change'));});
  assert.equal(await page.evaluate(()=>window.originalChart===document.querySelector('#BTCUSDT-chart svg')),true);
  // Reproduzierbare Konten für die Sichtkontrolle, keine importierten Echtgeldstände.
  await page.evaluate(async now=>{
    const f=await import('/daytrading_forward.js'),c=await import('/daytrading_kern.js');let a=f.createArena(now);a.startedAt=now-900000;
    for(let i=0;i<a.books.length;i++){
      const b=a.books[i],price=b.symbol==='BTCUSDT'?98432.15:3247.80,entry=price*(i%2?1.001:.999);
      b.account=c.open(c.start(),i%2?'short':'long',100,1,2,{bid:entry,ask:entry+.1,time:now-180000},now-180000,{maxMinutes:15});
      b.account.position.symbol=b.symbol;b.account.position.strategy=b.strategy;
      if(i%3===2)a=f.closeArenaBook(a,b.symbol,b.strategy,{bid:price,ask:price+.1,time:now,bookRequestedAt:now},now);
    }
    a.samples=Array.from({length:14},(_,i)=>({time:now-(14-i)*60000,net:i===7?null:Math.sin(i/2)*.3+i*.06}));
    localStorage.setItem('aban-daytrading-forward-v1',JSON.stringify(f.validateArena(a)));
  },T);
  await page.reload();await page.waitForSelector('#forward-curve polyline');
  await page.evaluate(()=>{const badge=document.createElement('span');badge.className='badge';badge.textContent='VORSCHAU · SIMULIERTE TESTDATEN';document.querySelector('header').append(badge);});
  await page.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}));
  assert.equal(await page.locator('.forward-book').count(),8);
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.screenshot({path:'/tmp/daytrading-design-desktop.png',fullPage:true});
  await page.screenshot({path:'/tmp/daytrading-design-overview.png'});
  await page.locator('.decisions-panel').screenshot({path:'/tmp/daytrading-design-decisions.png'});
  await page.locator('#BTCUSDT-card').screenshot({path:'/tmp/daytrading-design-chart.png'});
  await page.locator('#markets').screenshot({path:'/tmp/daytrading-design-heading.png'});
  for(const width of [768,390,320]){
    await page.setViewportSize({width,height:900});await page.waitForTimeout(1100);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Kein seitlicher Überlauf bei '+width);
    for(const id of ['long','short','forward-start','forward-stop']){
      const box=await page.locator('#'+id).boundingBox();assert.ok(box.height>=44,'Tippfläche '+id+' bei '+width);
    }
  }
  await page.setViewportSize({width:390,height:844});
  await page.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}));await page.screenshot({path:'/tmp/daytrading-design-mobile-overview.png'});
  await page.screenshot({path:'/tmp/daytrading-design-mobile.png',fullPage:true});
  await page.emulateMedia({reducedMotion:'reduce'});
  assert.equal(await page.evaluate(()=>getComputedStyle(document.documentElement).scrollBehavior),'auto');
  assert.deepEqual(errors,[]);
  console.log('Gestaltung geprüft: Stylesheet/CSP, echte OHLC-Kerzen, Linie/30/60 ohne Zusatzabfragen, Fadenkreuz/OHLC/Tastatur/stabile Grafik, Desktop/Tablet/390/320, Tippflächen, reduzierte Bewegung. Vorschauen mit Testdaten gespeichert.');
})().catch(e=>{console.error(e.stack);process.exitCode=1;}).finally(async()=>{if(browser)await browser.close();server.kill();});
