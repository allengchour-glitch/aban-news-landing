// Echte Ansicht + echter Berichtsgenerator; ausschließlich künstliche Papierabschlüsse.
const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const {spawnSync}=require('node:child_process');
const assert=require('node:assert/strict');
function fixture(kind='mixed'){
 const source=String.raw`
import json,sys
from datetime import datetime,timedelta,time
from daytrading_performance import performance_report,ZURICH,STRATEGIES
args=json.load(sys.stdin); now=args['now']; end=datetime.fromtimestamp(now/1000,ZURICH).date()
keys=[(symbol,strategy) for symbol in ('BTCUSDT','ETHUSDT') for strategy in STRATEGIES]
counts={key:0 for key in keys}; nets={key:0. for key in keys}; events=[]
samples=[] if args['kind']=='empty' else [(370,10.),(60,-4.),(20,2.),(1,-1.)] if args['kind']=='mixed' else [(2,-2.),(1,-1.)]
for index,(days,net) in enumerate(samples,1):
 closed=int(datetime.combine(end-timedelta(days=days),time(12),ZURICH).timestamp()*1000)
 key=keys[0]; fees=.2
 trade=dict(symbol=key[0],strategy=key[1],side='long',entry=100.,exit=100.+net+fees,amount=100.,quantity=1.,fees=fees,net=net,time=closed-60000,closed=closed)
 events.append((index,dict(symbol=key[0],strategy=key[1],trade=trade)));counts[key]+=1;nets[key]+=net
report=performance_report(events,counts,'standard',now,len(events),nets)
print(json.dumps(report))
`;
 const process=spawnSync('python3',['-B','-c',source],{cwd:__dirname,input:JSON.stringify({kind,now:Date.now()-1000}),encoding:'utf8'});
 assert.equal(process.status,0,process.stderr);const report=JSON.parse(process.stdout);
 const books=report.books.map(b=>({symbol:b.symbol,strategy:b.strategy,closedNet:b.closedNet,openNet:0,position:null,trades:b.count}));
 const state={available:true,paperOnly:true,profile:'standard',books,closedTrades:report.summary.count,fees:report.summary.modeledClosedFees,journalLastId:report.throughJournalId,
  settings:{format:'aban-paper-settings',paperOnly:true,profile:'standard',markets:['BTCUSDT','ETHUSDT'],independentAccounts:8,initialPaperCashPerAccount:10000},parallel:{amount:0,maxAmount:800}};
 return {report,state};
}
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});
 try{
  let current=fixture(),reportReads=0,tradeReads=0;
  const page=await browser.newPage({viewport:{width:1440,height:1100}}),errors=[],unexpected=[];
  page.on('pageerror',error=>errors.push(error.message));
  await page.route('**/*',route=>{
   const request=route.request(),name=new URL(request.url()).pathname.slice(1);
   if(request.method()!=='GET'){unexpected.push(request.method());return route.abort();}
   if(name==='api/autobot/performance'){reportReads++;return route.fulfill({json:current.report});}
   if(name==='api/autobot/trades'){
    tradeReads++;return route.fulfill({json:{format:'aban-paper-trades',paperOnly:true,profile:'standard',items:[],totalRecords:current.state.closedTrades,expectedClosedAtRead:current.state.closedTrades,throughId:current.state.journalLastId,nextBefore:null}});
   }
   if(name==='')return route.fulfill({contentType:'text/html',body:fs.readFileSync(path.join(__dirname,'daytrading.html'),'utf8').replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi,'')});
   if(/^daytrading_[a-z_]+\.(js|css)$/.test(name)||name==='daytrading.css')return route.fulfill({contentType:name.endsWith('.js')?'text/javascript':'text/css',body:fs.readFileSync(path.join(__dirname,name),'utf8')});
   unexpected.push(name);return route.abort();
  });
  await page.goto('http://paper.test/');
  await page.evaluate(async()=>{window.trades=await import('/daytrading_trades_ui.js');await import('/daytrading_performance_ui.js');});
  const update=async(state=current.state,stale=false)=>page.evaluate(({state,stale})=>{
   const now=Date.now();state.lastTick=now-(stale?30000:0);state.health={state:'recent',lastCheck:state.lastTick};
   window.historyState=state;trades.updateTradeOverview(state,now);
  },{state,stale});
  await update();
  assert.equal(reportReads,0,'kein unbestellter Hintergrundbericht');
  assert.equal(await page.locator('#money-history-chart svg').count(),0,'vor dem Bericht keine erfundene Kurve');
  await page.locator('#money-report-load').click();
  await page.waitForSelector('#money-history-chart svg');
  assert.equal(reportReads,1);
  assert.equal(await page.locator('#money-history-range').inputValue(),'30');
  const expected={7:{net:'-1,00',fees:'0,20',count:'1',opening:'8,00'},30:{net:'1,00',fees:'0,40',count:'2',opening:'6,00'},90:{net:'-3,00',fees:'0,60',count:'3',opening:'10,00'},366:{net:'-3,00',fees:'0,60',count:'3',opening:'10,00'}};
  for(const range of ['7','30','90','366']){
   await page.locator('#money-history-range').selectOption(range);
   const value=expected[range];
   assert.equal(await page.locator('#money-history-rows tr').count(),Number(range));
   assert.ok((await page.locator('#money-history-net').textContent()).includes(value.net),range+' Netto');
   assert.ok((await page.locator('#money-history-fees').textContent()).includes(value.fees),range+' Gebühren separat');
   assert.equal((await page.locator('#money-history-count').textContent()).trim(),value.count);
   assert.ok((await page.locator('#money-history-opening').textContent()).includes(value.opening),range+' Übertrag');
  }
  assert.equal(reportReads,1,'Zeitraumwechsel benutzt denselben Bericht');
  assert.equal(await page.locator('#money-history-net').textContent(),'-3,00','Gebühren nicht erneut vom Netto abziehen');
  assert.match(await page.locator('#money-history-status').textContent(),/Journal|Bericht/);
  const point=page.locator('#money-history-point');await point.focus();await page.keyboard.press('Home');
  assert.equal(await point.inputValue(),'0');
  assert.match(await page.locator('#money-history-selected').textContent(),/10,00/,'Kurve beginnt mit dem übertragenen Ergebnis');
  await page.keyboard.press('ArrowRight');assert.equal(await point.inputValue(),'1');
  await page.keyboard.press('End');
  assert.match(await page.locator('#money-history-selected').textContent(),/7,00/,'letzter kumulierter Stand enthält genau +7 netto');
  const chart=page.locator('#money-history-chart svg');await chart.focus();await page.keyboard.press('ArrowLeft');
  assert.equal(await point.inputValue(),'364','Diagramm selbst ist per Tastatur bedienbar');
  await page.keyboard.press('Escape');assert.equal(await point.inputValue(),'365');
  const at=await chart.evaluate(svg=>{const point=svg.createSVGPoint();point.x=svg.viewBox.baseVal.width*.3;point.y=svg.viewBox.baseVal.height*.4;const screen=point.matrixTransform(svg.getScreenCTM());return {x:screen.x,y:screen.y};});
  await page.mouse.move(at.x,at.y);assert.notEqual(await point.inputValue(),'365','Zeiger wählt tatsächlichen Tag');
  await page.locator('#money-history-group').selectOption('month');
  assert.equal(await page.locator('#money-history-rows tr').count(),current.report.history.months.length);
  assert.match(await page.locator('#money-history-rows').textContent(),/Teil|angeschnitten|laufend/,'unvollständige Monate sind gekennzeichnet');
  await page.locator('#money-history-range').selectOption('7');
  const months=new Set(current.report.history.days.slice(-7).map(d=>d.date.slice(0,7))).size;
  assert.equal(await page.locator('#money-history-rows tr').count(),months);
  assert.equal(reportReads,1);assert.equal(tradeReads,1);
  await page.locator('#money-history').screenshot({path:'/tmp/daytrading-closed-history-desktop.png'});
  await page.emulateMedia({reducedMotion:'reduce'});await page.setViewportSize({width:320,height:900});
  await page.locator('#money-history').scrollIntoViewIfNeeded();
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'320px ohne Seitenüberlauf');
  assert.equal(await page.locator('#money-history').evaluate(node=>node.getAnimations({subtree:true}).length),0);
  assert.deepEqual(await page.evaluate(()=>{const ids=[...document.querySelectorAll('[id]')].map(n=>n.id);return ids.filter((id,index)=>ids.indexOf(id)!==index);}),[]);
  await page.locator('#money-history').screenshot({path:'/tmp/daytrading-closed-history-mobile.png'});
  const assertUnknown=async()=>{
   assert.equal(await page.locator('#money-history-chart svg').count(),0);
   assert.equal(await page.locator('#money-history-rows tr').count(),0);
   assert.equal(await page.locator('#money-history-net').textContent(),'—');
  };
  await update(current.state,true);await assertUnknown();
  await update();assert.equal(await page.locator('#money-history-chart svg').count(),1,'passender historischer Bericht bleibt nach frischer Dienstprüfung verwendbar');
  const tradeReadsBefore=tradeReads;
  await update({...current.state,journalLastId:current.state.journalLastId+1});
  assert.equal(await page.locator('#money-history-chart svg').count(),1,'spätere Filter-/Start-/Entry-IDs ändern das bestätigte Abschlussergebnis nicht');
  assert.equal(reportReads,1,'neuere sonstige Journalereignisse lösen keinen versteckten Bericht aus');
  assert.equal(tradeReads,tradeReadsBefore,'gleichbleibende Abschlüsse lösen keine weitere Journalabfrage aus');
  const newExit=structuredClone(current.state);newExit.journalLastId++;newExit.closedTrades++;newExit.books[0].trades++;newExit.books[0].closedNet+=2;newExit.fees+=.2;
  await update(newExit);await assertUnknown();assert.equal(reportReads,1,'ein echter neuer Abschluss verwirft die alte Kurve ohne automatischen Bericht');
  await update();
  const validReport=structuredClone(current.report);
  current.report.history.days[0].cumulativeNet+=99;
  await page.locator('#money-report-load').click();await page.waitForFunction(()=>!document.getElementById('money-report-load').disabled);await assertUnknown();
  current.report=validReport;current.report.history.days[0].date='<img src=x onerror=alert(1)>';
  await page.locator('#money-report-load').click();await page.waitForFunction(()=>!document.getElementById('money-report-load').disabled);await assertUnknown();
  assert.equal(await page.locator('#money-history img').count(),0);
  current=fixture('empty');await update();
  await page.locator('#money-report-load').click();await page.waitForSelector('#money-history-chart svg');
  assert.equal((await page.locator('#money-history-count').textContent()).trim(),'0');
  assert.match(await page.locator('#money-history-net').textContent(),/^0,00$/);
  assert.match(await page.locator('#money-history-window').textContent(),/Keine gespeicherten Abschlüsse/);
  assert.equal(await point.isDisabled(),true,'ein bestätigter Nulltag braucht keine Scheinauswahl');
  current=fixture('negative');await update();
  await page.locator('#money-report-load').click();await page.waitForSelector('#money-history-chart svg');
  assert.equal(await page.locator('#money-history-net').textContent(),'-3,00');
  await update({available:false});await assertUnknown();
  assert.equal(reportReads,5,'nur die fünf ausdrücklichen Reportklicks');
  assert.deepEqual(unexpected,[]);assert.deepEqual(errors,[]);
  console.log('ok Abschlussverlauf: echte Backendfixture, 7/30/90/366 lokal, Tag/Monat, Netto/Übertrag, Tastatur, stale/Journalwechsel/ungültig/leer/negativ, 320px, Reduced Motion, keine Zusatzrequests');
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
