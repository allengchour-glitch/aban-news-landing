// Echte Terminalstruktur mit ausschließlich synthetischen Papierdaten; alle Requests bleiben lokal.
const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');

(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});
  try{
    const page=await browser.newPage({viewport:{width:1440,height:1100}}),errors=[],requests=[];
    page.on('pageerror',error=>errors.push(error.message));
    await page.route('**/*',route=>{
      requests.push({url:route.request().url(),method:route.request().method()});
      const name=new URL(route.request().url()).pathname.slice(1);
      if(name==='')return route.fulfill({contentType:'text/html',body:fs.readFileSync(path.join(__dirname,'daytrading.html'),'utf8').replace(/<script\b[^>]*>[\s\S]*?<\/script>/g,'')});
      if(/^daytrading_[a-z_]+\.(js|css)$/.test(name)||name==='daytrading.css')return route.fulfill({contentType:name.endsWith('.js')?'text/javascript':'text/css',body:fs.readFileSync(path.join(__dirname,name),'utf8')});
      return route.abort();
    });
    await page.goto('http://paper.test/');
    await page.evaluate(async()=>{
      window.ui=await import('/daytrading_decisions_ui.js');
      const minute=Math.floor(Date.now()/60000)*60000,now=minute+5000,candleTime=minute-1,profile='scalping-aggressiv-v1';
      window.now=now;Date.now=()=>now;
      const symbols=['BTCUSDT','ETHUSDT','DOGEUSDT','SOLUSDT','BNBUSDT','XRPUSDT','LINKUSDT','LTCUSDT','BCHUSDT','TRXUSDT','XLMUSDT','AAVEUSDT','SUIUSDT'];
      const strategies=['cross','breakout','pullback','reversion'],prices=[101,201,.17,51,601,.52,14,80,420,.2,.12,180,2];
      const books=symbols.flatMap((symbol,index)=>strategies.map(strategy=>({symbol,strategy,position:null,pendingClose:false,trades:0,seen:candleTime-60000,
        decision:'Kein neues Signal.',closedNet:0,openNet:0,quote:{bid:prices[index],ask:prices[index]*1.0001,time:now,bookRequestedAt:now}})));
      books.filter(book=>book.symbol==='BTCUSDT').forEach(book=>Object.assign(book.quote,{askQty:.15,bidQty:2}));
      for(const [symbol,strategy,side,entry] of [['BTCUSDT','cross','long',100],['ETHUSDT','breakout','short',200]]){
        const book=books.find(book=>book.symbol===symbol&&book.strategy===strategy),quantity=100/entry,exit=side==='long'?book.quote.bid:book.quote.ask;
        book.position={symbol,strategy,side,entry,quantity,amount:100,time:now-120000};
        book.openNet=(exit-entry)*quantity*(side==='long'?1:-1)-(100+exit*quantity)*.0005;
      }
      const closed=books.find(book=>book.symbol==='SOLUSDT'&&book.strategy==='cross');closed.trades=1;closed.closedNet=.8;
      const reports=Object.fromEntries(symbols.map((symbol,index)=>{
        const quote={...books.find(book=>book.symbol===symbol).quote};
        const rows=Array.from({length:25},(_,i)=>{
          const time=minute-(25-i)*60000,open=prices[index]*(1+(i-24)*.0002),close=open*1.0001;
          return [time,open,close*1.0003,open*.9997,close,1000+i*10,time+59999];
        });
        return [symbol,{format:'aban-scalping-radar',version:1,paperOnly:true,observationOnly:true,status:'observed',profile,createdAt:now,candleTime,quoteTime:now,input:{rows,quote},
          metrics:{candleTime,quoteTime:now,trend:['up','down','flat'][index%3],spreadBps:(quote.ask-quote.bid)/((quote.ask+quote.bid)/2)*10000,atrPct:.2,volumeRatio:1.1},
          candidates:strategies.map(strategy=>({strategy,side:null,status:'no-signal',candle:candleTime,checks:[{id:'spread',passed:true},{id:'volume',passed:true}]}))}];
      }));
      Object.assign(reports.SOLUSDT.candidates[0],{side:'long',status:'research-only'});
      Object.assign(reports.DOGEUSDT.candidates[0],{side:'long',status:'blocked',checks:[{id:'volume',passed:false,label:'Minutenvolumen zu gering'}]});
      window.data={available:true,paperOnly:true,profile,desiredRunning:true,running:true,lastTick:now,health:{state:'recent',lastCheck:now},closedTrades:1,fees:.2,
        settings:{format:'aban-paper-settings',paperOnly:true,profile,markets:symbols,independentAccounts:52,initialPaperCashPerAccount:10000,amount:100,limits:{maxPositions:8,maxAmount:800,maxStopRisk:12}},
        parallel:{maxPositions:8,openPositions:2,entryAmount:100,freeEntrySlots:6,amount:200,maxAmount:800},
        books,analysisFresh:true,analysis:{createdAt:now,profile,paperOnly:true,books:books.map(book=>({symbol:book.symbol,strategy:book.strategy,seen:book.seen,trades:book.trades,gate:''})),reports},
        events:[{id:2,time:now-1000,type:'exit',data:{symbol:'SOLUSDT',strategy:'cross',message:'<img src=x onerror=alert(1)> Papier-Abschluss.',
          trade:{symbol:'SOLUSDT',strategy:'cross',side:'long',entry:100,exit:101,amount:100,quantity:1,fees:.2,net:.8,time:now-120000,closed:now-1000}}},
          {id:1,time:now-180000,type:'start',data:{message:'Papierdienst gestartet.'}}]};
      window.controlState=()=>({desiredRunning:data.desiredRunning,running:data.running,limits:data.settings.limits,positions:data.books.map(book=>book.position),
        elements:[...document.querySelectorAll('.service-controls button,.service-controls select')].map(node=>({id:node.id,disabled:node.disabled,value:node.value}))});
      window.animationsStarted=0;const animate=Element.prototype.animate;
      Element.prototype.animate=function(...args){animationsStarted++;return animate.apply(this,args);};
      window.historyActions=[];window.addEventListener('aban-observe-market',event=>historyActions.push(event.detail));
      ui.updateDecisions(data,now);
    });
    const requestsAfterLoad=requests.length,controls=await page.evaluate(()=>controlState());
    const positionValues=()=>page.locator('#desk-positions tr').evaluateAll(rows=>rows.map(row=>[...row.cells].map(cell=>cell.textContent)));
    const expectedPositions=[['BTCUSDT','Durchschnitts-Kreuzung 9/21','LONG','100,00','100,00','+0,90'],['ETHUSDT','Ausbruch aus 20-Minuten-Spanne','SHORT','200,00','100,00','-0,61']];
    assert.deepEqual(await page.locator('#desk-market option').evaluateAll(options=>options.map(option=>option.value)),await page.evaluate(()=>data.settings.markets));
    assert.equal(await page.locator('#desk-market').inputValue(),'BTCUSDT');
    assert.match(await page.locator('#desk-bot-state').textContent(),/Aktiv/);
    assert.match(await page.locator('#desk-bot-detail').textContent(),/Papier-Autobot läuft/);
    assert.equal(await page.locator('#desk-decisions li').count(),4);
    assert.match(await page.locator('#desk-decisions li[data-state="open"]').textContent(),/Position offen/);
    assert.equal(await page.locator('#desk-chart svg').getAttribute('data-mode'),'candles');
    assert.equal(await page.locator('#desk-chart [data-candle]').count(),25);
    assert.match(await page.locator('#desk-quote-time').textContent(),/Kursmitte.*Uhr/);
    assert.equal(await page.locator('#desk-book-buy').textContent(),'15,15');
    assert.equal(await page.locator('#desk-book-sell').textContent(),'202,00');
    assert.equal(await page.locator('#desk-book-amount').textContent(),'100,00');
    assert.equal(await page.locator('#desk-book-buy-thin').isVisible(),true);
    assert.equal(await page.locator('#desk-book-sell-thin').isVisible(),false);
    assert.equal(await page.locator('#desk-budget-in-use').textContent(),'200,00');
    assert.equal(await page.locator('#desk-budget-free').textContent(),'600,00');
    assert.equal(await page.locator('#desk-budget-limit').textContent(),'800,00');
    assert.equal(await page.locator('#desk-wallet').isHidden(),true);
    await page.evaluate(()=>{
      data.wallet={state:'waiting',initialCapital:1000,activatedAt:null,balance:null,committed:200,available:null,realizedNet:null};
      ui.updateDecisions(data,now);
    });
    assert.equal(await page.locator('#desk-wallet').isVisible(),true);
    assert.equal(await page.locator('#desk-wallet-initialCapital').textContent(),'1.000,00');
    assert.equal(await page.locator('#desk-wallet-balance').textContent(),'—');
    assert.match(await page.locator('#desk-wallet-status').textContent(),/verwaltet offene Positionen weiter/);
    assert.equal(await page.locator('#desk-budget-free').textContent(),'0,00');
    await page.evaluate(()=>{
      Object.assign(data.wallet,{state:'active',activatedAt:now-120000,balance:400.19,available:200.09,realizedNet:-599.81});
      ui.updateDecisions(data,now);
    });
    assert.equal(await page.locator('#desk-wallet-balance').textContent(),'400,19');
    assert.equal(await page.locator('#desk-wallet-committed').textContent(),'200,00');
    assert.equal(await page.locator('#desk-wallet-available').textContent(),'200,09');
    assert.equal(await page.locator('#desk-budget-free').textContent(),'100,00');
    assert.deepEqual(await positionValues(),expectedPositions);
    assert.equal(await page.locator('#desk-events li').count(),2);
    assert.match(await page.locator('#desk-events li[data-type="exit"]').textContent(),/SOLUSDT.*LONG/);
    assert.match(await page.locator('#desk-events li[data-type="exit"]').textContent(),/\+0,80 Papier-USDT netto/);
    assert.equal(await page.locator('#desk-events img').count(),0);

    const lastTime=await page.locator('#desk-chart .chart-readout').getAttribute('data-selected-time');
    await page.locator('#desk-chart svg').focus();await page.keyboard.press('ArrowLeft');
    assert.equal(Number(await page.locator('#desk-chart .chart-readout').getAttribute('data-selected-time')),Number(lastTime)-60000);
    await page.keyboard.press('Escape');
    assert.equal(await page.locator('#desk-chart .chart-readout').getAttribute('data-selected-time'),lastTime);
    for(const symbol of await page.evaluate(()=>data.settings.markets)){
      await page.selectOption('#desk-market',symbol);
      assert.equal(await page.locator('#desk-chart [data-candle]').count(),25,symbol+' zeigt seinen bestätigten Kerzenstand');
      const close=await page.evaluate(symbol=>data.analysis.reports[symbol].input.rows.at(-1)[4],symbol);
      assert.equal(Number(await page.locator('#desk-chart [data-last-close]').getAttribute('data-last-close')),close);
      const readout=await page.locator('#desk-chart .chart-readout span').last().locator('strong').textContent();
      assert.ok(Math.abs(Number(readout.replace(/\./g,'').replace(',','.'))-close)<.005,'Kerzenlesewert folgt '+symbol);
      assert.match(await page.locator('#desk-symbol').textContent(),new RegExp(symbol.replace('USDT','')));
    }
    await page.selectOption('#desk-market','SOLUSDT');
    assert.match(await page.locator('#desk-decisions li[data-state="observed"]').textContent(),/LONG beobachtet/);
    assert.match(await page.locator('#desk-decisions .desk-entry-economics').textContent(),/Modell inkl\. Gebühren und Slippage.*Ziel \+.*Stop -.*Papier-USDT.*rechnerischer Kostenausgleich bei .*\s% Zieltreffern/i);
    assert.deepEqual(await positionValues(),expectedPositions,'Marktwechsel filtert die globale Positionsübersicht nicht weg');
    await page.selectOption('#desk-market','DOGEUSDT');
    assert.match(await page.locator('#desk-decisions li[data-state="blocked"]').textContent(),/Minutenvolumen/);
    assert.equal(await page.locator('#desk-decisions li[data-state="blocked"] .desk-entry-economics').count(),1);
    await page.selectOption('#desk-style','line');
    assert.equal(await page.locator('#desk-chart svg').getAttribute('data-mode'),'line');
    assert.equal(await page.locator('#desk-chart polyline').count(),1);assert.equal(await page.locator('#desk-chart [data-candle]').count(),0);
    await page.selectOption('#desk-style','candles');
    await page.selectOption('#desk-market','SOLUSDT');
    await page.locator('#desk-history').click();
    assert.deepEqual(await page.evaluate(()=>historyActions),[{symbol:'SOLUSDT'}]);
    await page.evaluate(()=>{window.stableNodes=['#desk-chart svg','#desk-decisions li','#desk-events li','#desk-positions tr'].map(selector=>[selector,document.querySelector(selector)]);for(let i=0;i<5;i++)ui.updateDecisions(data,now);});
    assert.equal(await page.evaluate(()=>stableNodes.every(([selector,node])=>document.querySelector(selector)===node)),true,'Gleicher Poll erhält Chart und Listen');
    assert.equal(await page.locator('#desk-market').inputValue(),'SOLUSDT');
    assert.equal(await page.evaluate(()=>animationsStarted),0,'Historie, gleicher Poll und Marktwechsel erzeugen kein künstliches Handelsereignis');
    assert.deepEqual(await page.evaluate(()=>controlState()),controls);
    await page.locator('#trade-desk').screenshot({path:'/tmp/daytrading-desk-desktop.png'});

    await page.selectOption('#desk-market','BTCUSDT');
    await page.evaluate(()=>{data.books.filter(book=>book.symbol==='BTCUSDT').forEach(book=>book.quote.time=now-10001);ui.updateDecisions(data,now);});
    assert.equal(await page.locator('#desk-chart svg').count(),0);assert.equal(await page.locator('#desk-chart .chart-placeholder').count(),1);
    assert.equal(await page.locator('#desk-price').textContent(),'—');assert.match(await page.locator('#desk-quote-time').textContent(),/unbestätigt/);
    assert.equal(await page.locator('#desk-book-buy').textContent(),'—');
    assert.equal(await page.locator('#desk-book-buy-thin').isVisible(),false);
    assert.equal((await positionValues())[0][5],'—','Veralteter Positionskurs zeigt keinen aktuellen Gewinn');
    assert.equal((await positionValues())[1][5],'-0,61','Frischer Kurs des anderen Markts bleibt bewertbar');
    await page.evaluate(()=>{data.books.filter(book=>book.symbol==='BTCUSDT').forEach(book=>book.quote.time=now);data.analysis.createdAt=now-10001;ui.updateDecisions(data,now);});
    await page.selectOption('#desk-market','SOLUSDT');
    assert.equal(await page.locator('#desk-decisions .desk-entry-economics').count(),0);
    await page.selectOption('#desk-market','BTCUSDT');
    assert.equal(await page.locator('#desk-chart svg').count(),0);
    assert.notEqual(await page.locator('#desk-price').textContent(),'—','Aktueller Buchkurs bleibt von veralteter Analyse getrennt');
    assert.match(await page.locator('#desk-bot-state').textContent(),/Analyse wird aktualisiert/);
    await page.evaluate(()=>{data.analysis.createdAt=now;data.health.state='delayed';ui.updateDecisions(data,now);});
    assert.equal(await page.locator('#desk-chart svg').count(),0);assert.equal(await page.locator('#desk-price').textContent(),'—');
    assert.equal(await page.locator('#desk-positions tr').count(),0);
    assert.equal(await page.locator('#desk-positions-count').textContent(),'');
    assert.match(await page.locator('#desk-positions-empty').textContent(),/Positionsstand unbestätigt/);
    assert.equal(await page.locator('#desk-wallet-available').textContent(),'—');
    assert.equal(await page.locator('#desk-events li').count(),2,'Gespeicherte Ereignisse bleiben als Historie erhalten');
    await page.evaluate(()=>{data.health.state='recent';ui.updateDecisions(data,now);});
    assert.equal(await page.locator('#desk-chart [data-candle]').count(),25);assert.deepEqual(await positionValues(),expectedPositions);
    assert.deepEqual(await page.evaluate(()=>controlState()),controls,'Veraltete Daten ändern keine Handelssteuerung');

    await page.emulateMedia({reducedMotion:'reduce'});
    await page.setViewportSize({width:320,height:900});
    await page.selectOption('#desk-market','SOLUSDT');
    await page.locator('#trade-desk').scrollIntoViewIfNeeded();
    await page.evaluate(()=>ui.updateDecisions(data,now));
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true,'320px ohne horizontalen Seitenüberlauf');
    assert.equal(await page.locator('.desk-entry-economics').isVisible(),true);
    assert.equal(await page.locator('.desk-wallet-values').evaluate(node=>node.scrollWidth<=node.clientWidth),true,'Papierkonto bleibt in der mobilen Ansicht lesbar');
    assert.equal(await page.locator('#desk-chart').evaluate(node=>node.scrollWidth<=node.clientWidth),true,'Chart bleibt im verfügbaren Platz');
    assert.ok(await page.locator('#desk-chart svg').evaluate(svg=>svg.viewBox.baseVal.width<=320),'Kompakter Zeichenbereich bei 320 Pixeln');
    assert.equal(await page.locator('.desk-position-scroll').evaluate(node=>{
      node.scrollLeft=node.scrollWidth;const box=node.getBoundingClientRect(),net=node.querySelector('tbody tr td:last-child').getBoundingClientRect();
      const visible=net.left>=box.left-1&&net.right<=box.right+1;node.scrollLeft=0;return visible;
    }),true,'Netto der offenen Position bleibt mobil durch Tabellenscroll erreichbar');
    assert.equal(await page.locator('#trade-desk').evaluate(node=>node.getAnimations({subtree:true}).length),0);
    assert.deepEqual(await page.evaluate(()=>{const ids=[...document.querySelectorAll('[id]')].map(node=>node.id);return ids.filter((id,i)=>ids.indexOf(id)!==i);}),[]);
    await page.locator('#trade-desk').screenshot({path:'/tmp/daytrading-desk-320.png'});
    await page.evaluate(()=>ui.updateDecisions({available:false},now));
    assert.equal(await page.locator('#desk-market').isDisabled(),true);assert.equal(await page.locator('#desk-price').textContent(),'—');
    assert.equal(await page.locator('#desk-budget-free').textContent(),'—');assert.equal(await page.locator('#desk-change').isHidden(),true);
    assert.doesNotMatch(await page.locator('#trade-desk').innerText(),/unbekannt/i);
    assert.equal(await page.locator('#desk-chart svg').count(),0);assert.equal(await page.locator('#desk-events li').count(),0);
    assert.equal(requests.length,requestsAfterLoad,'Statuspoll, Diagrammstile und Auswahl erzeugen keine neuen Requests');
    assert.ok(requests.every(request=>request.method==='GET'),'Keine Steuer-/Orderanfrage');assert.deepEqual(errors,[]);
    console.log('ok desk: 13 Märkte, kausale Kerzen/Lesewerte, Markt-/Stilwechsel, globale Positionen und Netto nach Gebühren, Entscheidungen/Journal, stale getrennt, keine Steuerung/Requests, 320px');
  }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
