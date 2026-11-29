// Nur künstliche Kurse: Langzeitdiagramme dürfen die Minutenstrategien nicht verändern.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const {spawn}=require('node:child_process');
const path=require('node:path');
const port=8777,base=`http://127.0.0.1:${port}`,T=Math.floor(Date.now()/60000)*60000+20000;
const server=spawn('python3',[path.join(__dirname,'daytrading_start.py'),'--kein-browser','--ohne-autobot','--ohne-umfeldquellen','--port',String(port)],{stdio:'ignore'});
let browser;
(async()=>{
  let ready=false;
  for(let i=0;i<50;i++){try{if((await fetch(base)).ok){ready=true;break;}}catch{}await new Promise(r=>setTimeout(r,100));}
  assert.ok(ready);
  browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});
  const context=await browser.newContext({viewport:{width:1440,height:1000}}),requests=[],errors=[];
  let holdMonth=false,releaseMonth=[],limited=false;
  await context.route(base+'/api/markets/observation*',route=>route.fulfill({status:503,json:{error:'Offline-Test'}}));
  await context.route('https://data-api.binance.vision/**',async route=>{
    const u=new URL(route.request().url()),symbol=u.searchParams.get('symbol'),price=symbol==='BTCUSDT'?100:50;
    requests.push(u.pathname+u.search);
    if(limited)return route.fulfill({status:429,headers:{'Retry-After':'120','Access-Control-Expose-Headers':'Retry-After'},body:'{}'});
    let data;
    if(u.pathname.endsWith('bookTicker'))data={bidPrice:String(price),askPrice:String(price+.01)};
    else if(u.pathname.endsWith('trades'))data=[{time:T}];
    else {
      const interval=u.searchParams.get('interval'),step={'1m':60000,'5m':300000,'1h':3600000,'4h':14400000,'1d':86400000}[interval];
      assert.ok(step);const limit=Number(u.searchParams.get('limit')),end=Math.floor(T/step)*step;
      data=Array.from({length:limit},(_,i)=>{const t=end-(limit-i)*step,c=price+i*.01;return[t,c,c+.02,c-.02,c+.01,1,t+step-1];});
      if(holdMonth && interval==='4h')await new Promise(resolve=>releaseMonth.push(resolve));
    }
    await route.fulfill({json:data});
  });
  const page=await context.newPage();await page.clock.setFixedTime(T);page.on('pageerror',e=>errors.push(e.message));
  await page.goto(base);await page.waitForSelector('#BTCUSDT-chart [data-candle]');
  await page.waitForFunction(()=>!document.getElementById('compare').disabled);
  assert.equal(await page.locator('#BTCUSDT-chart [data-candle]').count(),60);
  const manualBefore=await page.evaluate(()=>localStorage.getItem('aban-daytrading-papier-v1'));
  await page.selectOption('#chart-window','1y');
  await page.waitForFunction(()=>document.querySelectorAll('#BTCUSDT-chart [data-candle]').length===365);
  assert.match(await page.locator('#BTCUSDT-chart-caption').textContent(),/365 Tage.*365 abgeschlossene Tages-Kerzen/);
  assert.match(await page.locator('#BTCUSDT-chart .chart-readout').textContent(),/\d{2}\.\d{2}\.\d{4}/);
  await page.click('#compare');
  assert.match(await page.locator('#comparison-info').textContent(),/60 Minuten je Markt/);
  assert.equal(await page.evaluate(()=>localStorage.getItem('aban-daytrading-papier-v1')),manualBefore);
  assert.equal(requests.filter(path=>path.includes('interval=1d')).length,2);
  await page.selectOption('#chart-window','60');
  assert.equal(await page.locator('#BTCUSDT-chart [data-candle]').count(),60);
  await page.selectOption('#chart-window','1y');
  assert.equal(await page.locator('#BTCUSDT-chart [data-candle]').count(),365);
  assert.equal(requests.filter(path=>path.includes('interval=1d')).length,2,'Gültiger Cache verhindert Zusatzabrufe');

  // Nur die neueste Auswahl erscheint, auch wenn der vorige Abruf später zurückkommt.
  holdMonth=true;await page.selectOption('#chart-window','1mo');
  await page.waitForFunction(()=>document.getElementById('BTCUSDT-chart-caption').textContent.includes('30 Tage'));
  for(let i=0;i<30&&releaseMonth.length<2;i++)await page.waitForTimeout(30);
  assert.equal(releaseMonth.length,2);
  await page.selectOption('#chart-window','1w');releaseMonth.forEach(resolve=>resolve());holdMonth=false;
  await page.waitForFunction(()=>document.querySelectorAll('#BTCUSDT-chart [data-candle]').length===168);
  assert.equal(await page.locator('#chart-window').inputValue(),'1w');
  assert.match(await page.locator('#BTCUSDT-chart-caption').textContent(),/7 Tage.*1-Stunden/);
  await page.click('#compare');assert.match(await page.locator('#comparison-info').textContent(),/60 Minuten je Markt/);

  await page.setViewportSize({width:320,height:900});
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Kein Überlauf bei320px');
  await page.setViewportSize({width:1440,height:1000});
  limited=true;await page.selectOption('#chart-window','1d');
  await page.waitForFunction(()=>document.getElementById('connection-status').textContent.includes('Wartefrist'));
  const beforePause=requests.length;
  await page.selectOption('#chart-window','3mo');await page.waitForTimeout(1200);
  assert.equal(requests.length,beforePause,'Anbieterfrist gilt für Minuten und Langzeitansicht');
  assert.match(await page.locator('#BTCUSDT-chart-caption').textContent(),/Wartefrist/);
  const account=await page.evaluate(()=>JSON.parse(localStorage.getItem('aban-daytrading-papier-v1')));
  assert.ok(account.marketPauseUntil>T);
  assert.deepEqual(errors,[]);
  console.log('Langzeitdiagramme geprüft: Jahr/Woche/Cache/Antwortreihenfolge, Minutenvergleich unverändert,320px, gemeinsame429-Wartefrist.');
})().catch(e=>{console.error(e.stack);process.exitCode=1;}).finally(async()=>{if(browser)await browser.close();server.kill();});
