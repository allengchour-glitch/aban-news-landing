// Echte Terminalstruktur, synthetische Papierdaten; jede Browseranfrage bleibt lokal.
const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});
  try{
    const page=await browser.newPage({viewport:{width:1440,height:1100}}),errors=[],requests=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.route('**/*',route=>{
      requests.push(route.request().url());const name=new URL(route.request().url()).pathname.slice(1);
      if(name==='')return route.fulfill({contentType:'text/html',body:fs.readFileSync(path.join(__dirname,'daytrading.html'),'utf8').replace(/<script\b[^>]*>[\s\S]*?<\/script>/g,'')});
      if(/^daytrading_[a-z_]+\.(js|css)$/.test(name)||name==='daytrading.css')return route.fulfill({contentType:name.endsWith('.js')?'text/javascript':'text/css',body:fs.readFileSync(path.join(__dirname,name),'utf8')});
      return route.abort();
    });
    await page.goto('http://paper.test/');
    await page.evaluate(async()=>{
      window.ui=await import('/daytrading_decisions_ui.js');window.animationsStarted=0;
      const animate=Element.prototype.animate;Element.prototype.animate=function(...args){window.animationsStarted++;return animate.apply(this,args);};
      const now=Date.now(),symbols=['BTCUSDT','ETHUSDT','DOGEUSDT','SOLUSDT','BNBUSDT','XRPUSDT','LINKUSDT','LTCUSDT','BCHUSDT','TRXUSDT','XLMUSDT','AAVEUSDT','SUIUSDT'],strategies=['cross','breakout','pullback','reversion'];
      const profile='scalping-aggressiv-v1',prices=[68000,2200,.17,138,620,.52,14,80,420,.2,.12,180,2];
      const books=symbols.flatMap((symbol,index)=>strategies.map(strategy=>({symbol,strategy,position:null,pendingClose:false,trades:0,seen:now-60000,decision:'Kein neues Signal.',closedNet:0,openNet:0,quote:{bid:prices[index],ask:prices[index]*1.0001,time:now,bookRequestedAt:now}})));
      const reports=Object.fromEntries(symbols.map((symbol,index)=>{
        const quote={...books.find(book=>book.symbol===symbol).quote},spreadBps=(quote.ask-quote.bid)/((quote.ask+quote.bid)/2)*10000;
        return [symbol,{format:'aban-scalping-radar',version:1,paperOnly:true,observationOnly:true,status:'observed',profile,createdAt:now,candleTime:now-1,quoteTime:now,
          input:{quote},metrics:{candleTime:now-1,quoteTime:now,trend:['up','down','flat'][index%3],spreadBps,atrPct:.2,volumeRatio:1.1},
          candidates:strategies.map(strategy=>({strategy,side:null,status:'no-signal',candle:now-1,checks:[{id:'spread',passed:true},{id:'volume',passed:true}]}))}];
      }));
      window.now=now;window.data={available:true,paperOnly:true,profile,desiredRunning:true,running:true,lastTick:now,health:{state:'recent',lastCheck:now},closedTrades:0,fees:0,
        settings:{format:'aban-paper-settings',paperOnly:true,profile,markets:symbols,independentAccounts:symbols.length*4,initialPaperCashPerAccount:10000,amount:100,limits:{maxPositions:8,maxAmount:800,maxStopRisk:12}},books,analysisFresh:true,
        analysis:{createdAt:now,profile,paperOnly:true,books:books.map(b=>({symbol:b.symbol,strategy:b.strategy,seen:b.seen,trades:b.trades,gate:''})),reports},
        events:[{id:1,time:now-60000,type:'start',data:{message:'Papierdienst gestartet.'}}]};
      data.books[0].position={side:'long',entry:68000,quantity:100/68000,amount:100};data.books[0].openNet=.43;
      Object.assign(data.analysis.reports.SOLUSDT.candidates[0],{side:'long',status:'research-only'});
      Object.assign(data.analysis.reports.DOGEUSDT.candidates[0],{side:'long',status:'blocked',checks:[{id:'volume',passed:false,label:'<img src=x onerror=alert(1)>'}]});
      data.analysis.reports.DOGEUSDT.metrics.volumeRatio=.45;
      window.controlState=()=>({desiredRunning:data.desiredRunning,running:data.running,limits:data.settings.limits,positions:data.books.map(book=>book.position),
        elements:[...document.querySelectorAll('.service-controls button,.service-controls select')].map(node=>({id:node.id,disabled:node.disabled,value:node.value}))});
      ui.updateDecisions(data,now);
    });
    const requestsAfterLoad=requests.length;
    assert.equal(await page.locator('.activity-coin').count(),13);
    assert.equal(await page.locator('#activity-closed').textContent(),'0,00','Bestätigtes geschlossenes Netto null bleibt eine Zahl');
    assert.deepEqual(await page.locator('.activity-coin').evaluateAll(nodes=>nodes.map(node=>node.dataset.symbol)),await page.evaluate(()=>data.settings.markets));
    assert.equal(await page.locator('.activity-coin-analysis[data-state="confirmed"]').count(),13);
    assert.match(await page.locator('[data-symbol=BTCUSDT] .activity-coin-trend').textContent(),/Aufwärts/);
    assert.match(await page.locator('[data-symbol=ETHUSDT] .activity-coin-trend').textContent(),/Abwärts/);
    assert.match(await page.locator('[data-symbol=DOGEUSDT] .activity-coin-trend').textContent(),/Seitwärts/);
    assert.match(await page.locator('[data-symbol=BTCUSDT] .activity-coin-spread').textContent(),/^1(?:,0+)?\s*bp$/);
    assert.match(await page.locator('[data-symbol=BTCUSDT] .activity-coin-atr').textContent(),/^0,20*\s*%$/);
    assert.match(await page.locator('[data-symbol=BTCUSDT] .activity-coin-volume').textContent(),/^1,10?\s*×$/);
    assert.match(await page.locator('[data-symbol=DOGEUSDT] .activity-coin-filters').textContent(),/volumen.*1|1.*volumen/i);
    assert.equal(await page.locator('.activity-coin-analysis img').count(),0,'Filterbeschriftungen dürfen kein HTML erzeugen');
    assert.match(await page.locator('[data-symbol=SOLUSDT] .activity-coin-state').textContent(),/0 offen · 1 Signalkandidaten/);
    assert.equal(await page.evaluate(()=>animationsStarted),0,'Erste historische Antwort darf nicht als neues Ereignis aufleuchten');
    await page.evaluate(()=>{window.coinNodes=[...document.querySelectorAll('.activity-coin')];window.coinText=document.getElementById('activity-coins').textContent;for(let i=0;i<5;i++)ui.updateDecisions(data,now);});
    assert.equal(await page.evaluate(()=>animationsStarted),0);
    assert.equal(await page.evaluate(()=>coinNodes.every((node,index)=>node===document.querySelectorAll('.activity-coin')[index])&&coinText===document.getElementById('activity-coins').textContent),true,'Gleiches Polling erhält Karten und Inhalt');
    const controlsBeforeStale=await page.evaluate(()=>controlState());
    const unknownMetrics=async symbol=>{
      const card=page.locator('[data-symbol='+symbol+'] .activity-coin-analysis');
      assert.equal(await card.getAttribute('data-state'),'unknown');
      assert.deepEqual(await card.locator('.activity-coin-spread,.activity-coin-atr,.activity-coin-volume').allTextContents(),['—','—','—']);
      assert.match(await card.locator('.activity-coin-filters').textContent(),/nicht aktuell bestätigt/);
    };
    await page.locator('#activity-coins').screenshot({path:'/tmp/daytrading-market-analysis-desktop.png'});
    await page.evaluate(()=>{data.analysis.reports.LINKUSDT.status='unknown';ui.updateDecisions(data,now);});
    await unknownMetrics('LINKUSDT');
    assert.equal(await page.locator('.activity-coin-analysis[data-state="confirmed"]').count(),12,'Unbestätigter Einzelmarkt lässt andere bestätigte Analysen sichtbar');
    await page.evaluate(()=>{data.analysis.reports.LINKUSDT.status='observed';data.books.filter(book=>book.symbol==='SUIUSDT').forEach(book=>book.quote.time=now-10001);ui.updateDecisions(data,now);});
    await unknownMetrics('SUIUSDT');
    assert.equal(await page.locator('[data-symbol=SUIUSDT] .activity-price').textContent(),'—');
    assert.equal(await page.locator('.activity-coin-analysis[data-state="confirmed"]').count(),12);
    await page.evaluate(()=>{data.books.filter(book=>book.symbol==='SUIUSDT').forEach(book=>book.quote.time=now);data.analysis.createdAt=now-10001;ui.updateDecisions(data,now);});
    assert.equal(await page.locator('.activity-coin-analysis[data-state="unknown"]').count(),13);
    for(const symbol of await page.evaluate(()=>data.settings.markets))await unknownMetrics(symbol);
    assert.notEqual(await page.locator('[data-symbol=BTCUSDT] .activity-price').textContent(),'—','Frischer Kurs bleibt von veralteter Analyse getrennt');
    await page.evaluate(()=>{data.analysis.createdAt=now;ui.updateDecisions(data,now);});
    assert.equal(await page.locator('.activity-coin-analysis[data-state="confirmed"]').count(),13);
    assert.deepEqual(await page.evaluate(()=>controlState()),controlsBeforeStale,'Marktanalyse verändert weder Steuerung noch bestehende Positionen oder Grenzen');
    await page.evaluate(()=>{data.books.filter(b=>b.symbol==='ETHUSDT').forEach(b=>{b.quote.bid+=1;b.quote.ask+=1;});ui.updateDecisions(data,now);});
    const priceAnimations=await page.evaluate(()=>animationsStarted);assert.equal(priceAnimations,1);
    await page.evaluate(()=>ui.updateDecisions(data,now));assert.equal(await page.evaluate(()=>animationsStarted),priceAnimations);
    await page.evaluate(()=>{data.events.unshift({id:2,time:now,type:'exit',data:{symbol:'SOLUSDT',strategy:'cross',message:'<img src=x onerror=alert(1)> Nur Text.',trade:{symbol:'SOLUSDT',strategy:'cross',side:'long',entry:100,exit:101,amount:100,quantity:1,fees:.2,net:.8,time:now-60000,closed:now}}});ui.updateDecisions(data,now);});
    assert.equal(await page.evaluate(()=>animationsStarted),priceAnimations+1);
    assert.equal(await page.locator('.activity-event img').count(),0);
    assert.match(await page.locator('.activity-event').first().textContent(),/\+0,80 Papier-USDT netto/);
    await page.evaluate(()=>ui.updateDecisions(data,now));assert.equal(await page.evaluate(()=>animationsStarted),priceAnimations+1);
    assert.equal(await page.locator('.activity-event').count(),2);
    await page.locator('#bot-activity').screenshot({path:'/tmp/daytrading-activity-desktop.png'});
    const beforeBasis=await page.evaluate(()=>animationsStarted);
    await page.evaluate(()=>{data.settingsHash='changed-configuration';data.books.filter(b=>b.symbol==='ETHUSDT').forEach(b=>{b.quote.bid+=1;b.quote.ask+=1;});data.books[0].openNet=1;data.events.unshift({...data.events[0],id:4});ui.updateDecisions(data,now);});
    assert.equal(await page.evaluate(()=>animationsStarted),beforeBasis,'Geänderte Datenbasis ist kein neues Kurs-/Gewinnereignis');
    await page.evaluate(()=>{data.events=data.events.filter(event=>event.id!==4);data.books[0].openNet=.43;ui.updateDecisions(data,now);});
    await page.evaluate(()=>{data.health.state='delayed';ui.updateDecisions(data,now);});
    assert.ok((await page.locator('.activity-price').allTextContents()).every(t=>t==='—'));
    assert.equal(await page.locator('.activity-coin-analysis[data-state="unknown"]').count(),13);
    assert.match(await page.locator('#activity-events-status').textContent(),/Historischer Ausschnitt/);
    assert.equal(await page.locator('#bot-activity').evaluate(node=>node.getAnimations({subtree:true}).length),0);
    assert.equal(await page.locator('#activity-open').textContent(),'—');
    await page.evaluate(()=>{data.health.state='recent';data.desiredRunning=false;ui.updateDecisions(data,now);});
    assert.match(await page.locator('#activity-status').textContent(),/Pausiert/);
    assert.match(await page.locator('[data-symbol=ETHUSDT] .activity-coin-state').textContent(),/Einstiege pausiert/);
    await page.emulateMedia({reducedMotion:'reduce'});
    const animationsBeforeReduced=await page.evaluate(()=>animationsStarted);
    await page.evaluate(()=>{data.desiredRunning=true;data.books.filter(b=>b.symbol==='ETHUSDT').forEach(b=>{b.quote.bid+=1;b.quote.ask+=1;});data.events.unshift({...data.events[0],id:3});ui.updateDecisions(data,now);});
    assert.equal(await page.evaluate(()=>animationsStarted),animationsBeforeReduced);
    assert.equal(await page.locator('#bot-activity').evaluate(node=>node.getAnimations({subtree:true}).length),0);
    await page.setViewportSize({width:320,height:900});
    await page.locator('#bot-activity').scrollIntoViewIfNeeded();
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true,'320px ohne horizontalen Überlauf');
    assert.equal(await page.locator('#activity-coins').evaluate(node=>node.scrollWidth<=node.clientWidth),true,'13 Marktkarten ohne eigenen horizontalen Überlauf');
    assert.deepEqual(await page.evaluate(()=>{const ids=[...document.querySelectorAll('[id]')].map(n=>n.id);return ids.filter((id,i)=>ids.indexOf(id)!==i);}),[]);
    await page.locator('#bot-activity').screenshot({path:'/tmp/daytrading-activity-320.png'});
    await page.locator('#activity-coins').screenshot({path:'/tmp/daytrading-market-analysis-320.png'});
    await page.evaluate(()=>{data.events.push({...data.events[0]});data.books=null;data.analysis={reports:'bad',books:'bad'};ui.updateDecisions(data,now);});
    assert.equal(await page.locator('[data-event-id="3"]').count(),0,'Doppelte Journal-ID gilt als unbestätigt');
    assert.match(await page.locator('#activity-events-status').textContent(),/unbestätigt/);
    await page.evaluate(()=>ui.updateDecisions({available:false},now));
    assert.equal(await page.locator('.activity-coin').count(),0);assert.equal(await page.locator('.activity-event').count(),0);
    assert.match(await page.locator('#activity-status').textContent(),/unbestätigt/);
    assert.equal(requests.length,requestsAfterLoad,'Statusaktualisierung erzeugt keine neuen Requests');
    assert.deepEqual(errors,[]);
    console.log('ok activity: 13 Marktanalysen, Trend/Spread/ATR/Volumen/Filtergrund, Einzelmarkt-/Analysealter, unveränderte Steuerung und stabile Karten, echte Ereignisse, keine Zusatzrequests, 320px, eindeutige IDs, Reduced Motion');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
