// SETZUNG: künstliche Marktbewegung für reproduzierbare Anzeigeprüfung; keine echten Orders.
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {spawn}=require('node:child_process'),path=require('node:path'),fs=require('node:fs');
const port=8778,base=`http://127.0.0.1:${port}`,T=Math.floor(Date.now()/60000)*60000+20000;
const server=spawn('python3',[path.join(__dirname,'daytrading_start.py'),'--kein-browser','--ohne-umfeldquellen','--ohne-autobot','--port',String(port)],{stdio:'ignore'});
let browser;
(async()=>{
  for(let i=0;i<50;i++){try{if((await fetch(base)).ok)break;}catch{}await new Promise(r=>setTimeout(r,100));}
  browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});
  const context=await browser.newContext({viewport:{width:1280,height:900}});
  await context.route('https://data-api.binance.vision/**',route=>{
    const u=new URL(route.request().url()),base=u.searchParams.get('symbol')==='BTCUSDT'?100:50,end=Math.floor(T/60000)*60000;
    let data;
    if(u.pathname.endsWith('bookTicker'))data={bidPrice:String(base*1.02),askPrice:String(base*1.02+.001)};
    else if(u.pathname.endsWith('trades'))data=[{time:T}];
    else data=Array.from({length:60},(_,i)=>{const t=end-(60-i)*60000,c=i===59?base*1.02:base;return[t,c,c+base*.003,c-base*.003,c,i===59?2:1,t+59999];});
    return route.fulfill({json:data});
  });
  const page=await context.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));await page.clock.setFixedTime(T);
  await page.goto(base);await page.waitForSelector('.scalping-candidate');
  assert.equal(await page.locator('.scalping-candidate').count(),8);
  assert.equal(await page.locator('.scalping-checks li').count(),10);
  assert.ok(await page.locator('[data-status=research-only]').count()>0);
  await page.selectOption('#scalping-profile','scalping-aggressiv-v1');
  await page.waitForFunction(()=>document.getElementById('scalping-assumptions').textContent.includes('Zeitlimit 3 Minuten'));
  const before=await page.evaluate(()=>JSON.stringify({...localStorage}));
  const downloadReady=page.waitForEvent('download');await page.click('#scalping-export');const download=await downloadReady;
  const report=JSON.parse(fs.readFileSync(await download.path(),'utf8'));
  assert.equal(report.profile,'scalping-aggressiv-v1');assert.equal(report.policy.maxMinutes,3);
  assert.equal(report.observationOnly,true);assert.equal(report.reports.BTCUSDT.candidates.length,4);
  assert.equal(report.reports.BTCUSDT.input.rows.length,25);
  assert.equal(await page.evaluate(()=>JSON.stringify({...localStorage})),before);
  assert.equal(await page.locator('#auto').getAttribute('aria-pressed'),'false');
  await page.selectOption('#scalping-profile','scalping-risiko-v1');
  await page.waitForFunction(()=>document.getElementById('scalping-assumptions').textContent.includes('300 Papier-USDT'));
  assert.match(await page.locator('#scalping-markets').textContent(),/je 300 USDT/);
  await page.selectOption('#scalping-profile','scalping-v1');
  await page.waitForFunction(()=>document.getElementById('scalping-assumptions').textContent.includes('Zeitlimit 5 Minuten'));
  await page.setViewportSize({width:320,height:800});await page.locator('#scalping').scrollIntoViewIfNeeded();
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  await page.evaluate(()=>{const h=document.querySelector('#scalping h2');h.textContent+=' · TESTDATEN';});
  await page.locator('#scalping').screenshot({path:'/tmp/scalping-radar-320.png'});
  await page.clock.setFixedTime(T+11000);
  await page.waitForFunction(()=>document.querySelectorAll('.scalping-candidate').length===0);
  assert.match(await page.locator('#scalping-markets').textContent(),/veraltet|fehlt|warten/i);
  assert.deepEqual(errors,[]);
  console.log('Scalping-Browserprüfung bestanden: acht Kandidaten, Kostenfilter, Snapshot mit Eingaben, keine Kontoänderung, 320 Pixel, alte Kurse unbekannt.');
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(async()=>{if(browser)await browser.close();server.kill();});
