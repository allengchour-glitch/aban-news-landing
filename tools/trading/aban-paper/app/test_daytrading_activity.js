// Ausschließlich synthetische Papierdaten, keine Markt-/Orderanfragen.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {activityView} from './daytrading_decisions.js';
import {TRADE_SYMBOLS} from './daytrading_forward.js';
export const NOW=1800000000000;
export function fixture(){
  const markets=['BTCUSDT','ETHUSDT','DOGEUSDT','SOLUSDT','BNBUSDT','XRPUSDT'];
  const strategies=['cross','breakout','pullback','reversion'];
  const books=markets.flatMap(symbol=>strategies.map(strategy=>({symbol,strategy,position:null,pendingClose:false,trades:0,seen:NOW-60000,decision:'Kein neues Signal.',closedNet:0,openNet:0,quote:{bid:100,ask:100.02,time:NOW,bookRequestedAt:NOW}})));
  return {available:true,paperOnly:true,profile:'standard',desiredRunning:true,running:true,lastTick:NOW,health:{state:'recent',lastCheck:NOW},closedTrades:0,fees:0,journalLastId:1,
    settings:{format:'aban-paper-settings',paperOnly:true,profile:'standard',markets,independentAccounts:24,initialPaperCashPerAccount:10000},
    books,analysisFresh:true,analysis:{createdAt:NOW,books:books.map(book=>({symbol:book.symbol,strategy:book.strategy,seen:book.seen,trades:0,gate:''})),
      reports:Object.fromEntries(markets.map(symbol=>[symbol,{status:'observed',profile:'standard',candidates:strategies.map(strategy=>({strategy,side:null,candle:NOW-1}))}]))},
    events:[{id:1,time:NOW-60000,type:'start',data:{message:'Papierdienst gestartet.'}}]};
}
export function exitEvent(id=2){return {id,time:NOW,type:'exit',data:{symbol:'SOLUSDT',strategy:'cross',message:'Papier-Abschluss.',trade:{symbol:'SOLUSDT',strategy:'cross',side:'long',entry:100,exit:101,amount:100,quantity:1,fees:.2,net:.8,time:NOW-60000,closed:NOW}}};}
test('Sechs echte Kursstände, kein Signal wird als Einstieg gezählt, keine Mutation',()=>{
  const data=fixture();data.analysis.reports.SOLUSDT.candidates[0].side='long';
  const before=structuredClone(data),view=activityView(data,NOW);
  assert.equal(view.coins.length,6);assert.equal(view.coins[3].state,'observed');assert.equal(view.coins[3].opens,0);assert.equal(view.coins[3].candidates,1);
  assert.equal(view.coins[3].price,100.00999999999999);assert.equal(view.events.length,1);assert.deepEqual(data,before);
});
test('Netto im Journal enthält Gebühren genau einmal; falsche Nettoarithmetik bleibt unbestätigt',()=>{
  const data=fixture();data.events.push(exitEvent());
  let event=activityView(data,NOW).events[0];assert.equal(event.net,.8);assert.equal(event.confirmed,true);
  data.events[1].data.trade.net=1;event=activityView(data,NOW).events[0];assert.equal(event.net,null);assert.equal(event.confirmed,false);assert.match(event.label,/unbestätigt/);
});
test('Alter, gestoppter, verzögerter oder zukünftiger Stand bewahrt Journal, aber keine aktuellen Werte',()=>{
  for(const mutate of [d=>{d.lastTick=NOW-20001;},d=>{d.health.state='stopped';},d=>{d.health.state='delayed';},d=>{d.lastTick=NOW+1;}]){
    const data=fixture();mutate(data);const view=activityView(data,NOW);
    assert.equal(view.current,false);assert.ok(view.coins.every(c=>c.price===null&&c.state==='unknown'));assert.equal(view.sums.open,null);assert.equal(view.sums.positions,null);assert.equal(view.events.length,1);
  }
});
test('Pause bleibt sichtbar trotz frischer Kursdaten; eine fehlende Coinanalyse wird nicht als Signal gewertet',()=>{
  const data=fixture();data.desiredRunning=false;let view=activityView(data,NOW);
  assert.equal(view.service.label,'Pausiert');assert.ok(view.coins.every(c=>c.state==='paused'));
  data.desiredRunning=true;data.analysis.reports.SOLUSDT.status='unknown';view=activityView(data,NOW);
  assert.equal(view.service.label,'Analyse teils unbestätigt');assert.equal(view.coins[3].state,'unknown');assert.equal(view.coins[3].analysisTime,null);assert.equal(view.coins[3].candidates,null);
});
test('Widersprüchliche oder alte Quotes und malformed Daten werden nicht zur Livebehauptung',()=>{
  const data=fixture();data.books[0].quote={...data.books[0].quote,bid:90};assert.equal(activityView(data,NOW).coins[0].price,null);
  for(const value of [null,[],true,{},'falsch']){
    assert.doesNotThrow(()=>activityView(value,NOW));
    for(const field of ['books','analysis','events','settings','health'])assert.doesNotThrow(()=>activityView({...fixture(),[field]:value},NOW));
  }
  const stale=fixture();stale.books.forEach(b=>{b.quote.time=NOW-10001;});assert.ok(activityView(stale,NOW).coins.every(c=>c.price===null));
  const missing=fixture();missing.books.push({...missing.books[0],strategy:'mystery'});assert.equal(activityView(missing,NOW).coins[0].price,null);
});
test('Doppelte, zukünftige und fehlerhafte Journalereignisse werden verworfen; unbekannte Typen behaupten keinen Trade',()=>{
  const data=fixture();data.events=[exitEvent(),exitEvent(),{...exitEvent(3),time:NOW+1},null,{id:4,time:NOW,type:'fake-gain',data:{message:'Gewinn'}}];
  const view=activityView(data,NOW);assert.deepEqual(view.events,[]);assert.equal(view.invalidEvents,4);
  data.events=[{...exitEvent(),data:{symbol:'BAD',strategy:'cross'}}];assert.equal(activityView(data,NOW).events.length,0);
});
test('Offener Trade und echte Abschlüsse bleiben von Kandidaten getrennt; fehlendes Paperflag fail closed',()=>{
  const data=fixture();data.books[0].position={side:'long',entry:100,quantity:1,amount:100};data.books[0].openNet=.5;data.events.push(exitEvent());
  let view=activityView(data,NOW);assert.equal(view.coins[0].opens,1);assert.equal(view.sums.positions,1);assert.equal(view.sums.open,.5);
  data.books[0].pendingClose=true;assert.equal(activityView(data,NOW).coins[0].opens,1,'Vorgemerkter Ausstieg ist weiterhin offen');
  data.paperOnly=false;view=activityView(data,NOW);assert.equal(view.current,false);assert.ok(view.coins.every(c=>c.state==='unknown'&&c.price===null));assert.deepEqual(view.events,[]);assert.equal(view.sums.closed,null);
});
test('Einstieg braucht eine zugeordnete, zeitlich bestätigte Papierposition',()=>{
  const data=fixture(),trade=exitEvent().data.trade;
  data.events=[{id:2,time:NOW,type:'entry',data:{symbol:'SOLUSDT',strategy:'cross',position:trade}}];
  assert.equal(activityView(data,NOW).events[0].confirmed,true);
  trade.symbol='XRPUSDT';assert.equal(activityView(data,NOW).events[0].confirmed,false);
  trade.symbol='SOLUSDT';trade.time=NOW+1;assert.equal(activityView(data,NOW).events[0].confirmed,false);
});

function radarFixture(){
  const data=fixture(),markets=TRADE_SYMBOLS.slice(0,13),templates=data.books.slice(0,4);
  data.profile='scalping-aggressiv-v1';
  data.settings={...data.settings,profile:data.profile,markets,independentAccounts:markets.length*4};
  data.books=markets.flatMap(symbol=>templates.map(book=>({...structuredClone(book),symbol})));
  data.analysis={createdAt:NOW,profile:data.profile,paperOnly:true,
    books:data.books.map(book=>({symbol:book.symbol,strategy:book.strategy,seen:book.seen,trades:0,gate:''})),
    reports:Object.fromEntries(markets.map(symbol=>[symbol,{format:'aban-scalping-radar',version:1,paperOnly:true,
      observationOnly:true,status:'observed',profile:data.profile,createdAt:NOW,candleTime:NOW-1,quoteTime:NOW,
      input:{quote:{...templates[0].quote}},metrics:{candleTime:NOW-1,quoteTime:NOW,trend:'up',
        spreadBps:(100.02-100)/100.01*10000,atrPct:.2,volumeRatio:1.1},
      candidates:templates.map(book=>({strategy:book.strategy,side:null,status:'no-signal',candle:NOW-1,
        checks:[{id:'spread',passed:true}]}))}]))};
  return data;
}
test('Alle 13 Märkte zeigen bestätigte Radarwerte rein beobachtend und ohne Mutation',()=>{
  const data=radarFixture(),before=structuredClone(data),view=activityView(data,NOW);
  assert.equal(view.coins.length,13);
  for(const coin of view.coins){
    assert.deepEqual(coin.analysis,{candleTime:NOW-1,trend:'up',spreadBps:(100.02-100)/100.01*10000,
      atrPct:.2,volumeRatio:1.1,filters:[]});
    assert.equal(coin.candidates,0);assert.equal(coin.opens,0);
  }
  assert.deepEqual(data,before);
  data.desiredRunning=false;
  assert.ok(activityView(data,NOW).coins.every(coin=>coin.state==='paused'&&coin.analysis!==null),
    'Pausierte Einstiege sperren keine unabhängig frische Marktbeobachtung.');
});
test('Filter zählen je geblockter Strategie einmal und nutzen ausschließlich feste Labels',()=>{
  const data=radarFixture(),report=data.analysis.reports.BTCUSDT;
  Object.assign(report.candidates[0],{side:'long',status:'blocked',checks:[
    {id:'volume',passed:false,label:'<script>freie Behauptung</script>'},{id:'volume',passed:false},
    {id:'spread',passed:false},{id:'cost-atr',passed:false},{id:'fake',passed:false}]});
  Object.assign(report.candidates[1],{side:'short',status:'blocked',checks:[{id:'volume',passed:false}]});
  report.candidates[2].checks=[{id:'trend',passed:false}]; // Kein Signal: kein gefilterter Kandidat.
  Object.assign(report.candidates[3],{side:'long',status:'research-only',checks:[{id:'volume',passed:true}]});
  const view=activityView(data,NOW);
  assert.deepEqual(view.coins[0].analysis.filters,[{id:'volume',label:'Minutenvolumen',count:2},
    {id:'spread',label:'Spread',count:1},{id:'cost-atr',label:'Kosten im Verhältnis zur ATR',count:1}]);
  assert.equal(view.coins[0].candidates,1,'Nur der vorhandene Signalkandidat bleibt als solcher gezählt.');
  assert.deepEqual(view.coins[1].analysis.filters,[]);
});
test('Frische beruht auf Scan, Bericht, Kerzenschluss und exakt zugeordnetem aktuellem Buchkurs',()=>{
  const cases=[d=>{d.analysisFresh=false;},d=>{d.analysis.createdAt=NOW-10001;},
    d=>{d.analysis.createdAt=NOW+1;},d=>{d.health.state='delayed';},d=>{d.retryUntil=NOW+1;},
    d=>{d.incident={active:true};},d=>{d.analysis.profile='standard';},d=>{d.analysis.paperOnly=false;},
    d=>{d.analysis.reports.BTCUSDT.createdAt=NOW-1;},d=>{d.analysis.reports.BTCUSDT.createdAt=NOW+1;},
    d=>{d.analysis.reports.BTCUSDT.candleTime=NOW-90001;},d=>{d.analysis.reports.BTCUSDT.candleTime=NOW;},
    d=>{d.analysis.reports.BTCUSDT.candleTime=NOW+1;},d=>{d.analysis.reports.BTCUSDT.quoteTime=NOW-1;},
    d=>{d.analysis.reports.BTCUSDT.input.quote.time=NOW-1;},
    d=>{d.analysis.reports.BTCUSDT.input.quote.bookRequestedAt=NOW-1;},
    d=>{d.analysis.reports.BTCUSDT.input.quote.ask=101;},
    d=>{d.books.filter(b=>b.symbol==='BTCUSDT').forEach(b=>{b.quote.time=NOW-10001;});},
    d=>{d.books.filter(b=>b.symbol==='BTCUSDT').forEach(b=>{b.quote.bookRequestedAt=NOW+1;});}];
  for(const mutate of cases){const data=radarFixture();mutate(data);assert.equal(activityView(data,NOW).coins[0].analysis,null);}
});
test('Fehlende optionale Kennzahlen sind unbekannt; Standardprofil und defekter Radar sind keine Analyse',()=>{
  assert.ok(activityView(fixture(),NOW).coins.every(coin=>coin.analysis===null));
  const partial=radarFixture();partial.analysis.reports.BTCUSDT.metrics={};
  assert.deepEqual(activityView(partial,NOW).coins[0].analysis,
    {candleTime:NOW-1,trend:null,spreadBps:null,atrPct:null,volumeRatio:null,filters:[]});
  const cases=[r=>{r.metrics=null;},r=>{r.status='unknown';},r=>{r.profile='standard';},
    r=>{r.format='other';},r=>{r.version=2;},r=>{r.paperOnly=false;},r=>{r.observationOnly=false;},
    r=>{r.metrics.trend='future-profit';},r=>{r.metrics.volumeRatio='1.1';},r=>{r.metrics.volumeRatio=-1;},
    r=>{r.metrics.atrPct=NaN;},r=>{r.metrics.atrPct=0;},r=>{r.metrics.spreadBps=Infinity;},
    r=>{r.metrics.spreadBps=100;},r=>{r.metrics.candleTime=NOW-2;},r=>{r.metrics.quoteTime=NOW-1;},
    r=>{r.input=null;},r=>{r.input.quote=null;},r=>{r.candidates=null;},r=>{r.candidates[0]=null;},
    r=>{r.candidates[0].candle=NOW;},r=>{r.candidates[0].checks=[null];},
    r=>{r.candidates[0].checks=[{id:'volume',passed:'false'}];},
    r=>{r.candidates[0].checks=[{id:'volume',passed:false},{id:'volume',passed:true}];},
    r=>{r.candidates[0].status='blocked';},
    r=>{Object.assign(r.candidates[0],{side:'long',status:'research-only',checks:[{id:'volume',passed:false}]});}];
  for(const mutate of cases){const data=radarFixture();mutate(data.analysis.reports.BTCUSDT);
    assert.equal(activityView(data,NOW).coins[0].analysis,null);}
});
test('Doppelte Strategiekandidaten oder Kontozuordnungen bestätigen keine Filterzählung',()=>{
  const data=radarFixture();data.analysis.reports.BTCUSDT.candidates[1]=structuredClone(data.analysis.reports.BTCUSDT.candidates[0]);
  assert.equal(activityView(data,NOW).coins[0].analysis,null);
  const duplicateBook=radarFixture();duplicateBook.books[1]=structuredClone(duplicateBook.books[0]);
  assert.equal(activityView(duplicateBook,NOW).coins[0].analysis,null);
  const missing=radarFixture();missing.analysis.reports.BTCUSDT.candidates.pop();
  assert.equal(activityView(missing,NOW).coins[0].analysis,null);
});
