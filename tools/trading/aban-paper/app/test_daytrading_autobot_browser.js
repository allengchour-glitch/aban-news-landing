// UI-Prüfung mit künstlichem Dienststatus; kein Netzwerkhandel und keine externen Daten.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const path = require('node:path');
const port = 8776, base = `http://127.0.0.1:${port}`;
const server = spawn('python3', [path.join(__dirname, 'daytrading_start.py'), '--kein-browser', '--ohne-umfeldquellen', '--ohne-autobot', '--port', String(port)], {stdio: 'ignore'});
let browser;
(async () => {
  let ready = false;
  for (let i = 0; i < 50; i++) {
    try {
      const response = await fetch(base);
      await response.arrayBuffer();
      if (response.ok) {ready = true; break;}
    } catch {}
    await new Promise(r => setTimeout(r, 100));
  }
  assert.ok(ready);
  browser = await chromium.launch({headless: true, executablePath: process.env.CHROMIUM_PATH || '/usr/bin/chromium', args: ['--no-sandbox']});
  const context = await browser.newContext({viewport: {width: 1280, height: 900}});
  await context.route('https://data-api.binance.vision/**', route => route.abort());
  const {executionSettings}=await import(require('node:url').pathToFileURL(path.join(__dirname,'daytrading_settings.js')).href);
  const canonical=value=>Array.isArray(value)?value.map(canonical):value&&typeof value==='object'?Object.fromEntries(Object.keys(value).sort().map(key=>[key,canonical(value[key])])):value;
  const withSettings=data=>{const settings=executionSettings(data.profile||'standard',data.parallel.maxPositions,Boolean(data.continuousAnalysis));return {...data,settings,settingsHash:require('node:crypto').createHash('sha256').update(JSON.stringify(canonical(settings))).digest('hex')};};
  const books = ['BTCUSDT', 'ETHUSDT'].flatMap(symbol => ['cross', 'breakout', 'pullback', 'reversion'].map(strategy =>
    ({symbol, strategy, position: null, net: 0, trades: 0, decision: 'Noch nicht gestartet'})));
  let state = {available: true, paperOnly: true, controlToken: 'test-token', desiredRunning: false, running: false,
    continuousAnalysis:true,analysisCycles:4,analysisFresh:true,analysis:{createdAt:Date.now(),profile:'standard',reports:{BTCUSDT:{status:'observed',profile:'standard',candidates:[{side:'long'}]},ETHUSDT:{status:'unknown',candidates:[]}}},parallel:{maxPositions:8,openPositions:0,freeSlots:8,amount:0,stopRisk:0,maxAmount:800,maxStopRisk:12},lastTick: Date.now(), health:{lastCheck:Date.now(),state:'recent',filteredSignals:7,markets:{BTCUSDT:{bookRequestedAt:Date.now(),signalCandle:Date.now()-60000},ETHUSDT:{bookRequestedAt:Date.now(),signalCandle:Date.now()-60000}}}, error: '', net: 0, fees: 0, closedTrades: 0, books, journalCount: 1, journalLastId: 1,
    events: [{id: 1, time: Date.now(), type: 'test', data: {message: '<img src=x onerror=alert(1)>'}}]};
  const originalConfiguration=withSettings(state);
  let damagedSettings=false;
  let fail = false, holdNext = false, heldReady, releaseHeld;
  let fullUnconfirmed=false;
  const commands = [],limitChanges=[];
  await context.route(base + '/api/autobot', async route => {
    if (holdNext) {
      holdNext = false; const snapshot = structuredClone(state); heldReady();
      await new Promise(resolve => {releaseHeld=resolve;});
      return route.fulfill({json:snapshot});
    }
    return fail ? route.fulfill({status:503,body:'{}'}) : route.fulfill({json:damagedSettings?{...withSettings(state),settings:{format:'aban-paper-settings'},settingsHash:'0'.repeat(64)}:withSettings(state)});
  });
  await context.route(base + '/api/autobot/control', route => {
    const req = route.request(); assert.equal(req.headers()['x-autobot-token'], 'test-token');
    const {action,maxPositions} = req.postDataJSON();
    if(action==='parallel'&&maxPositions===7)return route.fulfill({json:withSettings(state)});
    if(action==='parallel'&&maxPositions===6)return route.fulfill({status:503,json:{error:'Künstlicher Speicherfehler'}});
    if(action==='parallel'){limitChanges.push(maxPositions);state={...state,parallel:{...state.parallel,maxPositions,freeSlots:maxPositions}};return route.fulfill({json:withSettings(state)});}
    commands.push(action);
    if(action==='full-paper'){
      if(fullUnconfirmed)return route.fulfill({json:withSettings(state)});
      state={...state,desiredRunning:true,running:false,continuousAnalysis:true,lastTick:Date.now(),parallel:{...state.parallel,maxPositions:8}};
    }else state = {...state, desiredRunning: action === 'start', running: action === 'start', lastTick: Date.now()};
    return route.fulfill({json:withSettings(state)});
  });
  await context.route(base + '/api/autobot/journal?after=0', route => route.fulfill({json: {events:state.events.map(e=>({...e,data:{...e.data,settingsHash:originalConfiguration.settingsHash}})),nextAfter:1}}));
  await context.route(base+'/api/autobot/configuration?hash='+originalConfiguration.settingsHash,route=>route.fulfill({json:{settingsHash:originalConfiguration.settingsHash,settings:originalConfiguration.settings}}));
  let performanceCalls=0,performanceFail=false,performanceComplete=true;
  const performanceValue=()=>({format:'aban-paper-performance',version:1,paperOnly:true,profile:'test',createdAt:Date.now(),throughJournalId:1,complete:performanceComplete,
    summary:{closedNet:performanceComplete?1:null,modeledClosedFees:performanceComplete ? 0.2 :null,count:performanceComplete?2:1,meanNet:performanceComplete ? 0.5 :null},limits:{openPositionsIncluded:false},
    books:books.map((b,i)=>({...b,count:i===0?(performanceComplete?2:1):0,expectedCount:i===0?2:0,closedNet:!performanceComplete&&i===0?null:i===0?1:0,
      modeledClosedFees:!performanceComplete&&i===0?null:i===0 ? 0.2 :0,winRate:i===0&&performanceComplete ? 0.5 :null,profitFactor:i===0&&performanceComplete?2:null,meanNet:i===0&&performanceComplete ? 0.5 :null,maxLossStreak:i===0?1:0,complete:performanceComplete||i!==0}))});
  await context.route(base+'/api/autobot/performance',route=>{performanceCalls++;return performanceFail?route.fulfill({status:503,json:{error:'test'}}):route.fulfill({json:performanceValue()});});
  let privateReads=0,privateFail=false,privateWait=0;
  await context.route(base+'/api/binance/account',route=>{
    privateReads++;
    return route.fulfill({json:privateFail?{available:false,error:'Test: Konto nicht bestätigt.',retryAfterSeconds:privateWait}:{available:true,ordersEnabled:false,mode:'binance-live-spot-readonly',receivedAt:Date.now(),balances:[{asset:'BTC',free:'0.0123456789',locked:'0'}],openOrders:[],recentTrades:[{symbol:'BTCUSDT',side:'BUY',time:Date.now(),price:'100',qty:'0.01',commission:'0.001',commissionAsset:'USDT'}]}});
  });
  let t4Checks=0,t4Fail=false,t4SchemaReady=false;
  await context.route(base+'/api/plus500/setup',route=>{
    t4Checks++;
    return t4Fail?route.fulfill({status:503,body:'{}'}):route.fulfill({json:{broker:'plus500-futures',connected:false,ordersEnabled:false,runtimeReady:true,schemaReady:t4SchemaReady,offlineReaderReady:t4SchemaReady,checkedAt:Date.now(),checks:[{id:'runtime',label:'Lokale Laufzeit',state:'ok',detail:'Lokaler Test bestanden.'},{id:'schema',label:'T4-Nachrichtendateien',state:'missing',detail:'Nicht eingebunden.'},{id:'access',label:'Simulatorzugang',state:'unknown',detail:'Ohne Anmeldung nicht überprüft.'}],status:'Laufzeit vorbereitet · nicht verbunden',packages:{websockets:'16.1.1',protobuf:'7.36.2'},nextSteps:['Simulatorzugang fehlt.']}});
  });
  let tradeFail=false;
  await context.route(base+'/api/autobot/trades*',route=>{
    if(tradeFail)return route.fulfill({status:503,json:{error:'Künstlicher Ausfall'}});
    const q=new URL(route.request().url()).searchParams,through=Number(q.get('through')||121),before=Number(q.get('before')||122);
    const ids=Array.from({length:121},(_,i)=>121-i).filter(id=>id<=through&&id<before),shown=ids.slice(0,50);
    return route.fulfill({json:{format:'aban-paper-trades',paperOnly:true,profile:state.profile||'standard',throughId:through,totalRecords:121,expectedClosedAtRead:state.closedTrades,
      items:shown.map(id=>({id,valid:true,trade:{time:1000,closed:2000,symbol:'BTCUSDT',strategy:'cross',side:'long',entry:100,exit:101,amount:100,fees:.2,net:.8,reason:'<b>Testdaten</b>'}})),nextBefore:ids.length>50?shown.at(-1):null}});
  });
  const page = await context.newPage(), errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.goto(base);
  await page.waitForFunction(() => !document.getElementById('service-start').disabled);
  await page.waitForFunction(()=>document.querySelectorAll('#trades-rows tr').length===50);
  assert.match(await page.locator('#trades-page').textContent(),/1–50 von 121/);
  await page.locator('#trade-overview-title').evaluate(node=>node.scrollIntoView({block:'start',behavior:'instant'}));
  await page.screenshot({path:'/tmp/daytrading-trades-overview.png'});
  assert.equal(await page.locator('#trades-rows b').count(),0);
  await page.click('#trades-older');await page.waitForFunction(()=>document.getElementById('trades-page').textContent.startsWith('51–100'));
  await page.click('#trades-older');await page.waitForFunction(()=>document.getElementById('trades-page').textContent.startsWith('101–121'));
  assert.equal(await page.locator('#trades-older').isDisabled(),true);
  await page.click('#trades-newer');await page.waitForFunction(()=>document.getElementById('trades-page').textContent.startsWith('51–100'));
  await page.click('[data-trade-view="open"]');assert.equal(await page.locator('#trade-history-panel').isVisible(),false);
  await page.click('[data-trade-view="closed"]');assert.equal(await page.locator('#trade-open-panel').isVisible(),false);
  await page.click('[data-trade-view="all"]');
  tradeFail=true;await page.click('#trades-reload');await page.waitForFunction(()=>document.getElementById('trades-page').textContent==='Abschlussstand nicht bestätigt.');
  assert.equal(await page.locator('#trades-rows tr').count(),0);
  tradeFail=false;await page.click('#trades-reload');await page.waitForFunction(()=>document.querySelectorAll('#trades-rows tr').length===50);
  console.log('ok Abschlussübersicht: 121 Testdatensätze, Seiten, Ansichten, sichere Texte und Fehlerstand');
  await page.waitForFunction(()=>document.querySelectorAll('#catalog-items .catalog-item').length===31);
  await page.selectOption('#catalog-category','rohstoffe');
  assert.equal(await page.locator('#catalog-items .catalog-item').count(),2);
  assert.match(await page.locator('#catalog-items').textContent(),/Handelsanbindung fehlt/);
  await page.selectOption('#catalog-category','indizes');
  assert.equal(await page.locator('#catalog-items .catalog-item').count(),2);
  await page.selectOption('#catalog-category','aktien');
  assert.equal(await page.locator('#catalog-items .catalog-item').count(),7);
  await page.selectOption('#catalog-category','all');
  console.log('ok Anlageklassen: 31 Instrumente, Aktien/Gold/Öl/Indizes ohne behauptete Kursverbindung');
  assert.equal(await page.locator('#service-books tr').count(), 8);
  assert.equal(await page.locator('#service-net').textContent(), '0,00', 'Bestätigtes Netto null bleibt von fehlenden Werten getrennt');
  assert.equal(await page.locator('#service-open').textContent(), '0', 'Bestätigte null offene Positionen werden als Zahl angezeigt');
  assert.equal(await page.locator('#decision-cards .decision-card').count(),8);
  assert.equal(await page.locator('#decision-cards [data-state=paused]').count(),8);
  assert.equal(await page.locator('#broker-workspace').evaluate(node=>node.open),false);
  await page.evaluate(()=>{window.firstDecision=document.querySelector('.decision-card');});
  await page.selectOption('#decision-market','BTCUSDT');
  assert.equal(await page.locator('#decision-cards .decision-card:visible').count(),4);
  assert.match(await page.locator('#decision-summary').textContent(),/4 angezeigt/);
  await page.selectOption('#decision-state','open');
  assert.equal(await page.locator('#decision-cards .decision-card:visible').count(),0);
  assert.equal(await page.locator('#decision-empty').isVisible(),true);
  await page.selectOption('#decision-market','all');await page.selectOption('#decision-state','all');
  assert.equal(await page.locator('#decision-cards .decision-card:visible').count(),8);
  assert.equal(await page.evaluate(()=>window.firstDecision===document.querySelector('.decision-card')),true);
  assert.equal(privateReads,0);assert.deepEqual(commands,[]);
  await page.locator('#decision-cards details').first().evaluate(node=>{node.open=true;});
  await page.waitForTimeout(1100);
  assert.equal(await page.locator('#decision-cards details').first().evaluate(node=>node.open),true);

  assert.match(await page.locator('#service-analysis').textContent(),/Daueranalyse AN.*4.*teilweise unbestätigt/);
  assert.match(await page.locator('#service-analysis-results').textContent(),/ETH: Analyse nicht bestätigt/);
  // Uhrsprung nach vorne: auch ohne neue Antwort darf kein alter Aktiv-/Analysezustand frisch bleiben.
  await page.evaluate(()=>{window.realNow=Date.now;Date.now=()=>window.realNow()+21000;});
  await page.waitForFunction(()=>document.getElementById('service-mode').textContent==='Warte auf Bestätigung');
  assert.match(await page.locator('#service-analysis').textContent(),/nicht aktuell bestätigt/);
  assert.equal(await page.locator('#service-analysis-results').textContent(),'');
  assert.equal(await page.locator('#decision-cards [data-state=unknown]').count(),8);
  // Uhrsprung zurück: ein Zeitstempel in der Zukunft ist ebenfalls unbestätigt.
  await page.evaluate(()=>{Date.now=()=>window.realNow()-60000;});
  await page.waitForFunction(()=>document.getElementById('health-loop').dataset.state==='unknown');
  assert.equal(await page.locator('#service-mode').textContent(),'Warte auf Bestätigung');
  await page.evaluate(()=>{Date.now=window.realNow;});
  await page.waitForFunction(()=>document.getElementById('health-btc').dataset.state==='fresh');

  assert.equal(await page.locator('#health-btc').getAttribute('data-state'),'fresh');
  assert.match(await page.locator('#health-filters').textContent(),/7/);
  assert.equal(await page.locator('#service-journal img').count(), 0);
  await page.selectOption('#service-parallel','4');
  assert.match(await page.locator('#service-parallel-edit').textContent(),/Noch nicht gespeichert/);
  await page.click('#service-parallel-apply');
  await page.waitForFunction(()=>document.getElementById('service-parallel-info').textContent.includes('0 / 4'));
  assert.equal(state.desiredRunning,false);
  assert.deepEqual(limitChanges,[4]);
  await page.locator('#service-settings').evaluate(node=>{node.open=true;});
  assert.match(await page.locator('#settings-values').textContent(),/0,5.*2.*Verlustpause/);
  const configDownload=page.waitForEvent('download');await page.click('#settings-export');
  const config=JSON.parse(require('node:fs').readFileSync(await (await configDownload).path(),'utf8'));
  assert.equal(config.settingsHash,withSettings(state).settingsHash);assert.equal(config.settings.limits.maxPositions,4);
  assert.equal(config.settings.execution.privateOrders,false);
  await page.locator('#service-settings').evaluate(node=>{node.open=false;});
  await page.selectOption('#service-parallel','6');await page.click('#service-parallel-apply');
  await page.waitForFunction(()=>document.getElementById('service-control-result').textContent.includes('Ausführung nicht bestätigt'));
  await page.waitForFunction(()=>!document.getElementById('service-start').disabled);
  assert.match(await page.locator('#service-control-result').textContent(),/Ausführung nicht bestätigt/);
  assert.match(await page.locator('#service-parallel-info').textContent(),/0 \/ 4/);
  assert.equal(await page.locator('#service-parallel').inputValue(),'6');
  // HTTP 200 mit unveränderter Grenze bestätigt keinen gespeicherten Auftrag.
  await page.selectOption('#service-parallel','7');await page.click('#service-parallel-apply');
  await page.waitForFunction(()=>document.getElementById('service-control-result').dataset.state==='unknown');
  await page.waitForFunction(()=>!document.getElementById('service-start').disabled);
  assert.equal(await page.locator('#service-parallel').inputValue(),'7');
  assert.match(await page.locator('#service-parallel-info').textContent(),/0 \/ 4/);
  await page.selectOption('#service-parallel','4');
  // Die Startprüfung benötigt einen frischen Teilbericht, auch wenn frühere Browseraktionen länger dauerten.
  state={...state,analysis:{...state.analysis,createdAt:Date.now()}};
  await page.click('#service-start');
  await page.waitForFunction(() => document.getElementById('service-status').textContent.includes('läuft'));
  assert.equal(await page.locator('#service-mode').textContent(), 'Analyse teils unbestätigt');
  assert.equal(await page.locator('#service-open').textContent(), '0');
  state = {...state,profile:'scalping-v1'};
  await page.reload();
  await page.waitForFunction(() => document.getElementById('service-status').textContent.includes('läuft'));
  assert.match(await page.locator('#service-profile').textContent(),/LIVE-PAPIER.*Scalping/);
  assert.equal(await page.locator('#service-parallel').inputValue(),'4');
  await page.locator('.service-model').evaluate(node=>{node.open=true;});
  assert.match(await page.locator('#service-rules').textContent(),/Zeitlimit 5 Minuten/);
  state={...state,profile:'scalping-aggressiv-v1'};await page.reload();
  await page.waitForFunction(()=>document.getElementById('service-profile').textContent.includes('AGGRESSIV'));
  await page.waitForFunction(()=>document.getElementById('scalping-profile').value==='scalping-aggressiv-v1');
  assert.match(await page.locator('#service-rules').textContent(),/Zeitlimit 3 Minuten/);
  state={...state,profile:'scalping-risiko-v1',parallel:{...state.parallel,entryAmount:300,freeEntrySlots:2}};await page.reload();
  await page.waitForFunction(()=>document.getElementById('service-profile').textContent.includes('EINSATZEXPERIMENT'));
  await page.waitForFunction(()=>document.getElementById('scalping-profile').value==='scalping-risiko-v1');
  assert.match(await page.locator('#service-rules').textContent(),/höchstens 2/);
  const statusHeld=new Promise(resolve=>{heldReady=resolve;}); holdNext=true;
  await statusHeld;
  await page.click('#service-pause');
  await page.waitForFunction(() => document.getElementById('service-status').textContent.includes('AUS'));
  releaseHeld(); await page.waitForTimeout(150);
  assert.equal(await page.locator('#service-mode').textContent(), 'Pausiert');
  await page.click('#service-stop');
  await page.waitForFunction(() => !document.getElementById('service-stop').disabled);
  assert.deepEqual(commands, ['start', 'pause', 'stop']);
  const downloaded = page.waitForEvent('download');
  await page.locator('#autobot-service .service-journal').evaluate(element => {element.open = true;});
  await page.click('#service-export');
  const download = await downloaded;
  const file = await download.path();
  const journal=JSON.parse(require('node:fs').readFileSync(file,'utf8'));
  assert.equal(journal.events.length,1);assert.equal(journal.configurations.length,1);
  assert.equal(journal.configurations[0].settings.limits.maxPositions,8);assert.deepEqual(journal.configurationErrors,[]);
  console.log('ok Bedienung, Wiederöffnen, Textsicherheit und Journalexport');
  assert.equal(performanceCalls,0);await page.locator('#service-performance').evaluate(node=>{node.open=true;});
  await page.click('#performance-load');await page.waitForFunction(()=>!document.getElementById('performance-export').disabled);
  assert.equal(await page.locator('#performance-books tr').count(),8);
  assert.match(await page.locator('#performance-summary').textContent(),/1,00/);
  const performanceDownload=page.waitForEvent('download');await page.click('#performance-export');
  const performanceReport=JSON.parse(require('node:fs').readFileSync(await (await performanceDownload).path(),'utf8'));
  assert.equal(performanceReport.summary.closedNet,1);assert.equal(performanceReport.limits.openPositionsIncluded,false);
  performanceComplete=false;await page.click('#performance-load');
  await page.waitForFunction(()=>document.getElementById('performance-status').textContent.includes('Unvollständige'));
  assert.deepEqual(await page.locator('#performance-summary strong').allTextContents(),['—','—','1','—']);
  performanceFail=true;await page.click('#performance-load');
  await page.waitForFunction(()=>document.getElementById('performance-status').textContent.includes('nicht bestätigt'));
  assert.equal(await page.locator('#performance-summary').isVisible(),false);assert.equal(await page.locator('#performance-export').isDisabled(),true);
  await page.locator('#service-performance').evaluate(node=>{node.open=false;});
  console.log('ok Abschlussbericht: nur auf Abruf, acht Konten, Export, unvollständige Daten und Fehlerzustand');
  await page.setViewportSize({width: 320, height: 800});
  await page.locator('#service-settings').evaluate(node=>{node.open=true;});
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  assert.ok((await page.locator('#settings-export').boundingBox()).height>=44);
  await page.locator('#service-settings').evaluate(node=>{node.open=false;});
  await page.locator('#autobot-service').scrollIntoViewIfNeeded();
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  await page.screenshot({path: '/tmp/daytrading-autobot-320.png'});
  console.log('ok 320-Pixel-Ansicht');
  // Positionsgewinn separat von früherem Kontogewinn, beide Richtungen und reine Ansichtsfilter.
  const now = Date.now();
  state = {...state, lastTick:now, health:{...state.health,state:'recent',lastCheck:now}, net:12.8,parallel:{...state.parallel,openPositions:2,freeSlots:2,amount:200,stopRisk:2.2}, books:books.map((book,i) => {
    if (![0,4].includes(i)) return book;
    const long = i === 0, openNet = long ? .39975 : .40025;
    return {...book, net:(long ? 12 : 0)+openNet, openNet, closedNet:long ? 12 : 0,
      quote:{bid:long ? 100.5 : 99.49, ask:long ? 100.51 : 99.5, time:now, bookRequestedAt:now},
      position:{side:long ? 'long' : 'short',entry:100,amount:100,quantity:1,stop:long ? 99 : 101,target:long ? 102 : 98,time:now-60000,maxMinutes:15}};
  })};
  await page.waitForFunction(() => document.querySelectorAll('.position-ticket').length === 2, {timeout:8000});
  assert.equal(await page.locator('.position-ticket').first().locator('[data-field=net]').textContent(),'0,40');
  assert.equal(await page.locator('.position-ticket').first().locator('[data-field=stop]').textContent(),'99');
  assert.equal(await page.locator('.position-ticket').last().locator('[data-field=side]').textContent(),'SHORT');
  assert.equal(await page.locator('#decision-cards [data-state=open]').count(),2);
  assert.match(await page.locator('.trade-activity').textContent(),/2 neu.*LONG.*SHORT/);
  const timerWidth=await page.locator('.position-ticket [data-field=timer]').first().evaluate(node=>parseFloat(node.style.width));
  assert.ok(timerWidth>80 && timerWidth<100);
  // Identischer Status startet keine neue Animation und keine neue Aktivitätsmeldung.
  await page.waitForTimeout(850);
  const activityText=await page.locator('.trade-activity').textContent();
  await page.evaluate(async data=>{const ui=await import('/daytrading_positions_ui.js');ui.updatePositions(data);},state);
  assert.equal(await page.locator('.trade-activity').textContent(),activityText);
  assert.equal(await page.locator('.position-ticket').first().evaluate(node=>node.getAnimations().length),0);
  await page.emulateMedia({reducedMotion:'reduce'});
  assert.equal(await page.locator('.position-timer i').first().evaluate(node=>getComputedStyle(node).transitionDuration),'0s');
  await page.evaluate(async data=>{const ui=await import('/daytrading_positions_ui.js');data.books[0].openNet+=1;ui.updatePositions(data);},state);
  assert.equal(await page.locator('.position-ticket [data-field=net]').first().evaluate(node=>node.getAnimations().length),0);
  await page.emulateMedia({reducedMotion:'no-preference'});
  await page.evaluate(async()=>{const ui=await import('/daytrading_positions_ui.js');ui.updatePositions({available:false});});
  assert.match(await page.locator('.trade-activity').textContent(),/nicht bestätigt/);
  await page.evaluate(async data=>{const ui=await import('/daytrading_positions_ui.js');ui.updatePositions(data);},state);
  assert.equal(await page.locator('.trade-activity').textContent(),activityText);
  await page.evaluate(async data=>{const ui=await import('/daytrading_positions_ui.js');data.books[0].position=null;ui.updatePositions(data);},state);
  assert.match(await page.locator('.trade-activity').textContent(),/1 seit letztem bestätigten Stand beendet/);
  await page.evaluate(async data=>{const ui=await import('/daytrading_positions_ui.js');ui.updatePositions(data);},state);


  await page.selectOption('#position-market','BTCUSDT');
  assert.equal(await page.locator('.position-ticket').count(),1);
  await page.selectOption('#position-side','short');
  assert.equal(await page.locator('.position-ticket').count(),0);
  assert.match(await page.locator('#positions-status').textContent(),/Keine Position für diese Auswahl/);
  assert.equal(await page.locator('#service-open').textContent(),'2');
  await page.selectOption('#position-market','all');
  assert.equal(await page.locator('.position-ticket').count(),1);
  await page.selectOption('#position-side','all');
  await page.evaluate(()=>{window.positionCard=document.querySelector('.position-ticket');});
  await page.waitForTimeout(1100);
  assert.ok(await page.evaluate(()=>window.positionCard===document.querySelector('.position-ticket')));
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth+1));
  await page.evaluate(()=>document.getElementById('positions-heading').append(' · TESTDATEN'));
  await page.locator('.positions-panel').screenshot({path:'/tmp/daytrading-positions-320.png'});
  state = {...state,net:null,books:state.books.map((book,i)=>book.position ? {...book,pendingClose:i===0,quote:{...book.quote,time:Date.now()-11000,bookRequestedAt:Date.now()-11000}} : book)};
  await page.waitForFunction(() => document.querySelector('.position-time')?.textContent.includes('Schließung vorgemerkt'), {timeout:8000});
  assert.equal(await page.locator('.position-ticket').first().locator('[data-field=net]').textContent(),'—');
  assert.equal(await page.locator('.position-ticket').first().locator('[data-field=quote]').textContent(),'—');
  assert.deepEqual(commands,['start','pause','stop']);
  console.log('ok Positionsmonitor: getrenntes Netto, Long/Short, Filter, stabile Karten, alte Kurse, vorgemerkte Schließung');
  await page.selectOption('#service-parallel','2');
  fullUnconfirmed=true;await page.click('#service-full-paper');
  await page.waitForFunction(()=>document.getElementById('service-control-result').dataset.state==='unknown');
  await page.waitForFunction(()=>!document.getElementById('service-full-paper').disabled);
  assert.equal(await page.locator('#service-parallel').inputValue(),'2');
  fullUnconfirmed=false;await page.click('#service-full-paper');
  await page.waitForFunction(()=>document.getElementById('service-control-result').dataset.state==='confirmed');
  await page.waitForFunction(()=>!document.getElementById('service-full-paper').disabled);
  assert.equal(await page.locator('#service-parallel').inputValue(),'8');
  assert.equal(state.desiredRunning,true);assert.equal(state.continuousAnalysis,true);
  assert.match(await page.locator('#service-control-result').textContent(),/Papier-Maximum gespeichert/);
  console.log('ok Papier-Maximum: nur bestätigte gemeinsame Einstellungen übernehmen, Auswahl bei Fehler erhalten');

  // Anbieterpause und beschädigte Antworten sind sichtbar, ohne Browserabsturz.
  const healthySnapshot=structuredClone(state);
  state={...state,running:true,lastTick:Date.now(),retryUntil:Date.now()+60000,health:{...state.health,state:'recent',lastCheck:Date.now()}};
  await page.waitForFunction(()=>document.getElementById('service-mode').textContent==='Anbieterpause');
  assert.match(await page.locator('#service-status').textContent(),/Wartefrist.*frische Kurse/);
  state={...state,retryUntil:0,health:null};
  await page.waitForFunction(()=>document.getElementById('service-mode').textContent==='Warte auf Bestätigung');
  assert.equal(await page.locator('#health-loop').getAttribute('data-state'),'unknown');
  state={...state,lastTick:Date.now(),health:{state:'recent',lastCheck:Date.now()},analysisFresh:true,analysis:{createdAt:Date.now(),reports:{BTCUSDT:{status:'observed',profile:'standard',candidates:'kaputt'},ETHUSDT:null},books:'kaputt'}};
  await page.waitForFunction(()=>document.getElementById('service-mode').textContent==='Analyse teils unbestätigt');
  assert.match(await page.locator('#service-analysis-results').textContent(),/BTC: Analyse nicht bestätigt/);
  state={...state,books:{}};
  await page.waitForFunction(()=>document.getElementById('service-mode').textContent==='Dienststand unbestätigt');
  assert.equal(await page.locator('#service-start').isDisabled(),true);
  assert.equal(await page.locator('#service-net').textContent(),'—');
  state={...healthySnapshot,lastTick:Date.now(),health:{...healthySnapshot.health,state:'recent',lastCheck:Date.now()}};
  await page.waitForFunction(()=>!document.getElementById('service-start').disabled);
  damagedSettings=true;
  await page.waitForFunction(()=>document.getElementById('service-mode').textContent==='Dienststand unbestätigt');
  assert.equal(await page.locator('#settings-export').isDisabled(),true);
  damagedSettings=false;
  await page.waitForFunction(()=>!document.getElementById('service-start').disabled);
  console.log('ok Anbieterpause, fehlende Gesundheit und beschädigte Antworten/Einstellungen ohne Seitenfehler');

  state={...state,incident:{active:true,reason:'Künstlicher Kursausfall',startedAt:Date.now()-30000,recoveredAt:null},retryUntil:Date.now()+60000,health:{...state.health,state:'delayed',lastCheck:Date.now()-25000,markets:{...state.health.markets,BTCUSDT:{bookRequestedAt:Date.now()-11000,signalCandle:Date.now()-60000}}}};
  await page.waitForFunction(()=>document.getElementById('health-detail').textContent.includes('Binance-Wartefrist'));
  assert.equal(await page.locator('#health-btc').getAttribute('data-state'),'warning');
  assert.equal(await page.locator('#health-loop').getAttribute('data-state'),'warning');
  assert.match(await page.locator('#service-incident').textContent(),/Störung seit.*Künstlicher Kursausfall/);
  state={...state,retryUntil:0,incident:{...state.incident,active:false,recoveredAt:Date.now()}};
  await page.waitForFunction(()=>document.getElementById('service-incident').textContent.includes('behoben'));
  console.log('ok Dienstgesundheit: Filterzähler, alte Kurse, verspätete Prüfung und Binance-Wartefrist');
  fail = true;
  await page.waitForFunction(() => document.getElementById('service-status').textContent.includes('nicht erreichbar'), {timeout: 8000});
  assert.equal(await page.locator('#service-net').textContent(), '—');
  assert.equal(await page.locator('#service-mode').textContent(), 'Nicht erreichbar');
  assert.equal(await page.locator('#service-open').textContent(), '—');
  assert.equal(await page.locator('#health-btc').getAttribute('data-state'),'unknown');
  assert.equal(await page.locator('#service-start').isDisabled(), true);
  assert.equal(await page.locator('#service-parallel-apply').isDisabled(),true);
  assert.equal(await page.locator('#service-full-paper').isDisabled(),true);
  assert.equal(await page.locator('#settings-export').isDisabled(),true);
  assert.match(await page.locator('#settings-status').textContent(),/nicht bestätigt/);
  assert.match(await page.locator('#service-analysis').textContent(),/nicht bestätigt/);
  assert.equal(await page.locator('#decision-cards [data-state=unknown]').count(),8);
  assert.equal(privateReads,0);
  await page.locator('nav a[href="#broker-workspace"]').click();
  await page.waitForFunction(()=>document.getElementById('broker-workspace').open);
  assert.equal(privateReads,0);
  await page.click('#binance-load');
  await page.waitForFunction(()=>!document.getElementById('binance-values').hidden);
  assert.match(await page.locator('#binance-balances').textContent(),/0.0123456789/);
  assert.match(await page.locator('#binance-trades').textContent(),/BTCUSDTBUY/);
  assert.match(await page.locator('#binance-status').textContent(),/Orderausführung bleibt deaktiviert/);
  privateFail=true;await page.click('#binance-load');
  await page.waitForFunction(()=>document.getElementById('binance-status').textContent.includes('Test: Konto'));
  assert.equal(await page.locator('#binance-values').isVisible(),false);
  assert.equal(await page.locator('#binance-balances tr').count(),0);
  assert.equal(privateReads,2);
  privateWait=2;await page.click('#binance-load');
  await page.waitForFunction(()=>document.getElementById('binance-load').textContent.includes('Warten'));
  assert.equal(await page.locator('#binance-load').isDisabled(),true);
  assert.equal(privateReads,3);
  await page.waitForFunction(()=>!document.getElementById('binance-load').disabled,null,{timeout:5000});
  assert.equal(privateReads,3); // Kein automatischer Kontoabruf nach Fristablauf.
  assert.match(await page.locator('#binance-status').textContent(),/erneut abrufen/);

  console.log('ok Live-Kontoanzeige: nur auf Abruf, getrennte Spot-Daten, Fehler entfernt alte Werte');
  await page.evaluate(()=>{document.getElementById('broker-workspace').open=false;location.hash='plus500-setup';});
  await page.waitForFunction(()=>document.getElementById('broker-workspace').open);
  assert.equal(t4Checks,0);
  await page.click('#t4-check');
  await page.waitForFunction(()=>document.getElementById('t4-status').textContent.includes('nicht verbunden'));
  assert.match(await page.locator('#t4-packages').textContent(),/16.1.1.*7.36.2/);
  assert.match(await page.locator('#t4-steps').textContent(),/Simulatorzugang fehlt/);
  assert.equal(await page.locator('#t4-checks li').count(),3);
  assert.match(await page.locator('#t4-checks [data-state=unknown]').textContent(),/Nicht bestätigt/);
  assert.match(await page.locator('#t4-checked').textContent(),/keine Brokeranmeldung/);
  await page.locator('#plus500-setup .t4-help').evaluate(node=>{node.open=true;});
  assert.match(await page.locator('#plus500-setup .t4-help').textContent(),/broker-reparieren.bat/);
  assert.match(await page.locator('#plus500-setup .t4-help').textContent(),/keinen neuen Paketdownload/);

  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));

  t4SchemaReady=true;await page.click('#t4-check');
  await page.waitForFunction(()=>document.getElementById('t4-packages').textContent.includes('Nachrichtendateien lokal geprüft'));
  assert.match(await page.locator('#t4-status').textContent(),/nicht verbunden/);
  assert.match(await page.locator('#t4-packages').textContent(),/Nachrichtenparser offline geprüft/);
  t4Fail=true;await page.click('#t4-check');
  await page.waitForFunction(()=>document.getElementById('t4-status').textContent.includes('nicht bestätigt'));
  assert.equal(await page.locator('#t4-packages').textContent(),'');
  assert.equal(await page.locator('#t4-steps li').count(),0);
  assert.equal(await page.locator('#t4-checks li').count(),0);
  assert.equal(await page.locator('#t4-checked').textContent(),'');
  console.log('ok T4-Vorbereitung: ausdrücklich getrennt, kein Verbindungsversprechen, Fehler entfernt alten Prüfstand');
  const expanded=await page.evaluate(async(settings)=>{
    const {PAPER_SYMBOLS,createArena,arenaSummary}=await import('./daytrading_forward.js');
    const {updateDecisions}=await import('./daytrading_decisions_ui.js');
    const {updateTradeOverview}=await import('./daytrading_trades_ui.js');
    const now=Date.now(),books=arenaSummary(createArena(now,PAPER_SYMBOLS)).books;
    const data={available:true,lastTick:now,settings,books,closedTrades:0};
    updateDecisions(data,now);updateTradeOverview(data,now);
    const count=document.querySelectorAll('#decision-cards .decision-card').length;
    const total=document.getElementById('trades-total-net').textContent;
    document.getElementById('decision-market').value='SOLUSDT';document.getElementById('decision-market').dispatchEvent(new Event('change'));
    const visible=[...document.querySelectorAll('#decision-cards .decision-card')].filter(c=>!c.hidden).length;
    updateDecisions({available:false});
    return {count,total,visible,remaining:document.querySelectorAll('#decision-cards .decision-card').length};
  },executionSettings('standard',8,true,['BTCUSDT','ETHUSDT','SOLUSDT','BNBUSDT','XRPUSDT','DOGEUSDT']));
  assert.deepEqual(expanded,{count:24,total:'0,00',visible:4,remaining:8});
  console.log('ok Sechs Coins: 24 Strategiekarten, SOL-Filter, Netto und Entfernen alter Karten');
  assert.deepEqual(errors, []);
  console.log('ok Dienstausfall: unbekannte Werte und gesperrte Steuerung');
})().catch(e => {console.error(e); process.exitCode = 1;}).finally(async () => {
  if (browser) await browser.close();
  server.kill('SIGTERM');
});
