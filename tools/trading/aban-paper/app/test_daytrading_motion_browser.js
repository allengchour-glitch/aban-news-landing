// Künstliche Daten, echte DOM-Module. Keine Börsenanfragen oder Steuerbefehle.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});
 try{
  const page=await browser.newPage({viewport:{width:1200,height:950}}),errors=[],unexpected=[];
  let tradeReads=0;
  page.on('pageerror',error=>errors.push(error.message));
  await page.route('**/*',route=>{
   const req=route.request(),name=new URL(req.url()).pathname.slice(1);
   if(req.method()!=='GET'){unexpected.push(req.method());return route.abort();}
   if(name==='api/autobot/trades'){
    tradeReads++;return route.fulfill({json:{format:'aban-paper-trades',paperOnly:true,profile:'standard',items:[],totalRecords:0,expectedClosedAtRead:0,throughId:0,nextBefore:null}});
   }
   if(name==='')return route.fulfill({contentType:'text/html',body:fs.readFileSync(path.join(__dirname,'daytrading.html'),'utf8').replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi,'')});
   if(/^daytrading_[a-z_]+\.(js|css)$/.test(name)||name==='daytrading.css'){
    const file=path.join(__dirname,name);if(fs.existsSync(file))return route.fulfill({contentType:name.endsWith('.js')?'text/javascript':'text/css',body:fs.readFileSync(file,'utf8')});
   }
   unexpected.push(name);return route.abort();
  });
  await page.goto('http://paper.test/');
  await page.evaluate(async()=>{
   const original=Element.prototype.animate;
   window.motionCalls=[];
   Element.prototype.animate=function(frames,options){window.motionCalls.push({id:this.id,text:this.textContent,frames,options});return original.call(this,frames,options);};
   window.motion=await import('/daytrading_charts.js');
   window.trades=await import('/daytrading_trades_ui.js');
  });
  const helper=await page.evaluate(()=>{
   const node=document.getElementById('BTCUSDT-price'),h=motion.highlightChange;
   node.textContent='100,00';const initial=h(node,'100,00');
   const repeat=h(node,'100,00');node.textContent='100,10';const changed=h(node,'100,10',{tone:'up'});
   const unchanged=h(node,'100,10');const before=node.getAnimations().length;
   h(node,null,{enabled:false});const cancelled=node.getAnimations().length;
   const recovered=h(node,'100,20');h(node,NaN);const invalidRecovery=h(node,'100,30');
   return {initial,repeat,changed,unchanged,before,cancelled,recovered,invalidRecovery,text:node.textContent};
  });
  assert.deepEqual(helper,{initial:false,repeat:false,changed:true,unchanged:false,before:1,cancelled:0,recovered:false,invalidRecovery:false,text:'100,10'});
  const chart=await page.evaluate(()=>{
   const T=1800000000000,rows=Array.from({length:30},(_,i)=>{const t=T-(30-i)*60000,p=100+i;return [t,p,p+2,p-1,p+1,1,t+59999];});
   window.chartRows=rows;window.chartTime=T;
   const target=document.getElementById('BTCUSDT-chart'),{renderMarketChart,marketModel}=motion;
   const count=()=>motionCalls.filter(c=>c.id===target.id).length;
   renderMarketChart(target,marketModel(rows,T),'candles','BTC',{fresh:true});const initial=count();
   renderMarketChart(target,marketModel(rows,T),'candles','BTC',{fresh:true});const same=count();
   rows.push([T,130,132,129,131,1,T+59999]);
   renderMarketChart(target,marketModel(rows,T+60000),'candles','BTC',{fresh:true});const next=count();
   renderMarketChart(target,marketModel(rows,T+60000),'line','BTC',{fresh:true});const style=count();
   renderMarketChart(target,marketModel(rows,T+60000),'line','BTC',{fresh:false});
   return {initial,same,next,style,staleAnimations:target.getAnimations().length,candles:target.querySelectorAll('[data-candle]').length};
  });
  assert.deepEqual(chart,{initial:0,same:0,next:1,style:1,staleAnimations:0,candles:0});
  const svg=page.locator('#BTCUSDT-chart svg');await svg.focus();
  const selected=await page.locator('#BTCUSDT-chart .chart-readout').getAttribute('data-selected-time');
  await page.keyboard.press('ArrowLeft');
  assert.equal(Number(await page.locator('#BTCUSDT-chart .chart-readout').getAttribute('data-selected-time')),Number(selected)-60000);
  assert.equal(await svg.locator('[data-crosshair]').getAttribute('visibility'),'visible');
  await page.keyboard.press('Escape');
  assert.equal(await svg.locator('[data-crosshair]').getAttribute('visibility'),'hidden');
  const money=await page.evaluate(()=>{
   const now=Date.now(),markets=['BTCUSDT','ETHUSDT'];
   const books=markets.flatMap(symbol=>['cross','breakout','pullback','reversion'].map(strategy=>({symbol,strategy,closedNet:0,openNet:0,position:null,trades:0})));
   const data={available:true,paperOnly:true,profile:'standard',books,lastTick:now,health:{state:'recent',lastCheck:now},closedTrades:0,fees:0,
    settings:{format:'aban-paper-settings',paperOnly:true,profile:'standard',markets,independentAccounts:8,initialPaperCashPerAccount:10000},parallel:{maxAmount:800,amount:0}};
   window.moneyFixture=data;window.moneyNow=now;
   const count=()=>motionCalls.filter(c=>c.id==='money-equity').length;
   trades.updateTradeOverview(data,now);const initial=count();
   trades.updateTradeOverview(data,now);const same=count();
   data.books[0].closedNet=1.23456;trades.updateTradeOverview(data,now);const changed=count();
   const text=document.getElementById('money-equity').textContent;
   trades.updateTradeOverview(data,now);const repeated=count();
   trades.updateTradeOverview(data,now+20001);
   const stale={text:document.getElementById('money-equity').textContent,animations:document.getElementById('money-equity').getAnimations().length};
   trades.updateTradeOverview(data,now);const recovered=count();
   data.settings.initialPaperCashPerAccount=20000;trades.updateTradeOverview(data,now);const changedBasis=count();
   return {initial,same,changed,repeated,recovered,changedBasis,text,stale};
  });
  assert.deepEqual(money,{initial:0,same:0,changed:1,repeated:1,recovered:1,changedBasis:1,text:'80.001,23',stale:{text:'—',animations:0}});
  await page.evaluate(()=>{motion.highlightChange(document.getElementById('BTCUSDT-price'),'reduced-1');motion.highlightChange(document.getElementById('BTCUSDT-price'),'reduced-2');});
  assert.equal(await page.locator('#BTCUSDT-price').evaluate(node=>node.getAnimations().length),1);
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.waitForFunction(()=>document.getElementById('BTCUSDT-price').getAnimations().length===0);
  const reduced=await page.evaluate(()=>{
   const before=motionCalls.length;motion.highlightChange(document.getElementById('BTCUSDT-price'),'reduced-3');
   moneyFixture.books[0].closedNet=4;trades.updateTradeOverview(moneyFixture,moneyNow);
   return {before,after:motionCalls.length};
  });
  assert.equal(reduced.before,reduced.after);
  await page.emulateMedia({reducedMotion:'no-preference'});
  const hidden=await page.evaluate(()=>{
   const node=document.getElementById('BTCUSDT-price');motion.highlightChange(node,'hidden-1');motion.highlightChange(node,'hidden-2');
   Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'));
   const active=node.getAnimations().length;const before=motionCalls.length;motion.highlightChange(node,'hidden-3');
   delete document.hidden;document.dispatchEvent(new Event('visibilitychange'));const resumed=motion.highlightChange(node,'hidden-4');
   return {active,before,after:motionCalls.length,resumed};
  });
  assert.equal(hidden.active,0);assert.equal(hidden.before,hidden.after);assert.equal(hidden.resumed,false);
  await page.setViewportSize({width:320,height:900});
  assert.ok(await page.locator('.money-dashboard').evaluate(node=>node.scrollWidth<=node.clientWidth+1));
  assert.equal(tradeReads,1,'nur die bestehende erste Journalabfrage');
  assert.deepEqual(unexpected,[]);assert.deepEqual(errors,[]);
  console.log('ok echte Änderungen einmalig; Chartbedienung; unveränderte Werte; Stale/Erholung/Kontowechsel; Reduced Motion; Hintergrund; 320px; keine neuen Requests');
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
