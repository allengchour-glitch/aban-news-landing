// Geldübersicht mit künstlichem Dienst-/Journalstand, keine Börse und keine Steuerbefehle.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const {spawn}=require('node:child_process');
const path=require('node:path');
const port=8792,base=`http://127.0.0.1:${port}`;
const server=spawn('python3',[path.join(__dirname,'daytrading_start.py'),'--kein-browser','--ohne-umfeldquellen','--ohne-autobot','--port',String(port)],{stdio:'ignore'});
let browser;
(async()=>{
 let ready=false;for(let i=0;i<60;i++){try{if((await fetch(base)).ok){ready=true;break;}}catch{}await new Promise(r=>setTimeout(r,100));}assert.ok(ready,'lokaler Prüfserver');
 browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});
 const context=await browser.newContext({viewport:{width:1280,height:960}});
 await context.route(/^https:\/\//,route=>route.abort());
 const {executionSettings}=await import('./daytrading_settings.js');
 const settings=executionSettings('standard',8,true),canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
 const settingsHash=require('node:crypto').createHash('sha256').update(JSON.stringify(canonical(settings))).digest('hex');
 let stale=false,offline=false,closedCount=8,reportFail=false,reportReads=0,posts=0;
 const makeState=()=>{
  const now=Date.now(),stamp=now-(stale?30000:0),books=['BTCUSDT','ETHUSDT'].flatMap(symbol=>['cross','breakout','pullback','reversion'].map(strategy=>({symbol,strategy,closedNet:1,openNet:0,net:1,position:null,trades:1,decision:'Test',pendingClose:false,seen:stamp-60000})));
  books[0].trades=closedCount-7;
  books[0]={...books[0],openNet:2,net:3,position:{side:'long',entry:100,quantity:1,amount:100,time:now-60000,stop:99,target:103,maxMinutes:15},quote:{bid:102.1,ask:102.2,time:stamp,bookRequestedAt:stamp}};
  return {available:true,paperOnly:true,profile:'standard',settings,settingsHash,controlToken:'test',desiredRunning:true,running:true,continuousAnalysis:true,
   lastTick:now,health:{state:'recent',lastCheck:now,markets:{},filteredSignals:0},analysisFresh:false,analysisCycles:1,analysis:null,
   parallel:{maxPositions:8,openPositions:1,freeSlots:7,amount:100,stopRisk:1,maxAmount:800,maxStopRisk:12},
   error:'',retryUntil:0,books,closedTrades:closedCount,net:10,fees:.7,journalCount:16,journalLastId:16,events:[]};
 };
 await context.route(base+'/api/autobot',route=>offline?route.fulfill({status:503,json:{}}):route.fulfill({json:makeState()}));
 await context.route(base+'/api/autobot/control',route=>{posts++;return route.fulfill({status:403,json:{}});});
 await context.route(base+'/api/autobot/trades*',route=>route.fulfill({json:{format:'aban-paper-trades',paperOnly:true,profile:'standard',items:[],totalRecords:0,expectedClosedAtRead:closedCount,throughId:16,nextBefore:null}}));
 await context.route(base+'/api/autobot/performance',route=>{
  reportReads++;if(reportFail)return route.fulfill({status:503,json:{}});
  const data=makeState();return route.fulfill({json:{format:'aban-paper-performance',version:1,paperOnly:true,profile:'standard',complete:true,createdAt:Date.now(),throughJournalId:16,
   summary:{count:8,wins:5,losses:2,flat:1,closedNet:8,modeledClosedFees:.65,meanNet:1,winRate:.625,bestTrade:5,worstTrade:-2,meanHoldingMinutes:3.5},
   books:data.books.map(b=>({...b,count:1,expectedCount:1,complete:true,modeledClosedFees:0,winRate:1,profitFactor:null,meanNet:1,maxLossStreak:0}))}});
 });
 const page=await context.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(base);await page.waitForFunction(()=>document.getElementById('money-equity').textContent==='80.010,00');
 assert.equal(await page.locator('#money-initial').textContent(),'80.000,00');
 assert.equal(await page.locator('#money-return').textContent(),'+0,01 %');
 assert.equal(await page.locator('#money-return-amount').textContent(),'+10,00 Papier-USDT nach modellierten Kosten');
 assert.equal(await page.locator('#money-fees').textContent(),'0,70');assert.equal(await page.locator('#money-position-amount').textContent(),'100,00');
 assert.equal(await page.locator('#money-positions').textContent(),'1');assert.match(await page.locator('#money-accounts').textContent(),/8 getrennte Konten/);
 assert.equal(reportReads,0,'kein zusätzlicher Hintergrund-Report');assert.equal(posts,0);
 await page.locator('.money-journal-stats summary').click();await page.locator('#money-report-load').click();
 await page.waitForFunction(()=>document.getElementById('money-winrate').textContent==='62,50 %');
 assert.equal(reportReads,1);assert.equal(await page.locator('#money-mean').textContent(),'+1,00');assert.equal(await page.locator('#money-extremes').textContent(),'+5,00 / -2,00');
 await page.locator('.money-dashboard').scrollIntoViewIfNeeded();await page.screenshot({path:'/tmp/daytrading-money-desktop.png'});
 stale=true;await page.waitForFunction(()=>document.getElementById('money-equity').textContent==='—');
 assert.equal(await page.locator('#money-initial').textContent(),'80.000,00');assert.equal(await page.locator('#money-return').textContent(),'—');
 assert.equal(await page.locator('#trades-closed-net').textContent(),'8,00');
 stale=false;closedCount=9;await page.waitForFunction(()=>document.getElementById('money-report-status').textContent.includes('passt nicht'));
 assert.equal(await page.locator('#money-winrate').textContent(),'—');
 closedCount=8;reportFail=true;await page.locator('#money-report-load').click();await page.waitForFunction(()=>document.getElementById('money-report-status').textContent.includes('nicht bestätigt'));
 assert.equal(await page.locator('#money-mean').textContent(),'—');
 reportFail=false;await page.locator('#money-report-load').click();await page.waitForFunction(()=>document.getElementById('money-winrate').textContent==='62,50 %');
 await page.setViewportSize({width:320,height:900});await page.locator('.money-dashboard').scrollIntoViewIfNeeded();
 assert.ok(await page.locator('.money-dashboard').evaluate(node=>node.scrollWidth<=node.clientWidth+1),'Geldübersicht passt auf320px');
 await page.screenshot({path:'/tmp/daytrading-money-mobile.png'});
 offline=true;await page.waitForFunction(()=>document.getElementById('money-initial').textContent==='—');
 assert.equal(await page.locator('#money-equity').textContent(),'—');assert.equal(await page.locator('#money-winrate').textContent(),'—');
 assert.equal(posts,0);assert.deepEqual(errors,[]);
 console.log('ok Geldübersicht: Kapital, Netto ohne doppelte Gebühren, Journalstatistik, alte Kurse, neuer Abschluss, Ausfall,320px und keine Steuerbefehle');
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(async()=>{if(browser)await browser.close();server.kill();});
