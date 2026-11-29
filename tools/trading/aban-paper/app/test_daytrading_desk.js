// Ausschließlich synthetische Dienststände und Kursdaten, keine Netzwerkabfragen.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {deskView} from './daytrading_desk.js';
import {scalpPlan,scalpRadar} from './daytrading_scalping.js';
import {STRATEGIES,FEE} from './daytrading_kern.js';
import {TRADE_SYMBOLS} from './daytrading_forward.js';
const NOW=1800000000000;
function fixture(){
  const markets=[...TRADE_SYMBOLS.slice(0,12),'SHIBUSDT'],profile='scalping-aggressiv-v1';
  const q={bid:100.5,ask:100.51,time:NOW,bookRequestedAt:NOW};
  const candles=Array.from({length:25},(_,i)=>{const t=NOW-(25-i)*60000,c=100+i*.02;return[t,c,c+.2,c-.2,c+.01,10,t+59999];});
  const reports=Object.fromEntries(markets.map(symbol=>[symbol,scalpRadar(candles,q,NOW,true,profile)]));
  const books=markets.flatMap(symbol=>Object.keys(STRATEGIES).map(strategy=>({symbol,strategy,position:null,
    pendingClose:false,trades:0,seen:NOW-60000,decision:'Kein neues Signal.',closedNet:0,openNet:0,quote:{...q}})));
  return {available:true,paperOnly:true,profile,desiredRunning:true,running:true,lastTick:NOW,
    health:{state:'recent',lastCheck:NOW},closedTrades:0,fees:0,journalLastId:1,
    settings:{format:'aban-paper-settings',paperOnly:true,profile,markets,independentAccounts:52,initialPaperCashPerAccount:10000,amount:100,limits:{maxPositions:8,maxAmount:800}},
    parallel:{maxPositions:8,openPositions:0,entryAmount:100,freeEntrySlots:8,amount:0,maxAmount:800},
    books,analysisFresh:true,analysis:{createdAt:NOW,profile,paperOnly:true,reports,
      books:books.map(b=>({symbol:b.symbol,strategy:b.strategy,trades:0,seen:b.seen,gate:''}))},
    events:[{id:1,time:NOW-60000,type:'start',data:{message:'Papierdienst gestartet.'}}]};
}
function openPosition(data,index=0,side='long'){
  const book=data.books[index];
  book.position={symbol:book.symbol,strategy:book.strategy,side,entry:100,amount:100,quantity:1,time:NOW-1000};
  const exit=side==='long'?book.quote.bid:book.quote.ask;
  book.openNet=(exit-100)*(side==='long'?1:-1)-(100+exit)*FEE;
  return book;
}
test('13 bestätigte Märkte, echte 25-Minutenkerzen und reine ausgewählte Regeln ohne Mutation',()=>{
  const data=fixture(),before=structuredClone(data),view=deskView(data,'SOLUSDT',NOW);
  assert.equal(view.markets.length,13);assert.equal(view.symbol,'SOLUSDT');
  assert.equal(view.chart.candles.length,25);assert.equal(view.chart.from,NOW-25*60000);assert.equal(view.chart.to,NOW-1);
  assert.equal(view.bid,100.5);assert.equal(view.ask,100.51);assert.equal(view.quoteTime,NOW);assert.ok(view.spreadBps>0);
  assert.equal(view.rules.length,4);assert.ok(view.rules.every(r=>r.symbol==='SOLUSDT'));
  assert.equal(view.trend,'up');assert.deepEqual(view.positions,[]);assert.deepEqual(data,before);
  view.markets.reverse();view.rules[0].label='Geändert';view.events[0].message='Geändert';
  assert.deepEqual(data,before);
});
test('Marktwechsel und unbekannte Auswahl verwenden nur die bestätigte konfigurierte Auswahl',()=>{
  const data=fixture();
  assert.equal(deskView(data,'SHIBUSDT',NOW).symbol,'SHIBUSDT');
  assert.ok(deskView(data,'ETHUSDT',NOW).rules.every(r=>r.symbol==='ETHUSDT'));
  for(const value of ['BAD','../../secret',null,{},undefined])assert.equal(deskView(data,value,NOW).symbol,'BTCUSDT');
  data.settings.markets[1]='BTCUSDT';
  const invalid=deskView(data,'BTCUSDT',NOW);assert.deepEqual(invalid.markets,[]);assert.equal(invalid.symbol,null);assert.equal(invalid.chart,null);
});
test('Staler Dienst verbirgt aktuelle Werte, aber bewahrt klar historisch gespeicherte Ereignisse',()=>{
  const data=fixture();openPosition(data);
  for(const time of [NOW+20001,NOW-1]){
    const view=deskView(data,'BTCUSDT',time);
    assert.equal(view.chart,null);assert.equal(view.bid,null);assert.equal(view.price,null);assert.equal(view.positions,null);
  }
  const view=deskView(data,'BTCUSDT',NOW+20001);assert.equal(view.events.length,1);assert.equal(view.events[0].type,'start');
  for(const mutate of [d=>{d.health.state='stopped';},d=>{d.error='Dienststörung';},d=>{d.paperOnly=false;},d=>{d.available=false;}]){
    const value=fixture();mutate(value);const hidden=deskView(value,'BTCUSDT',NOW);
    assert.equal(hidden.chart,null);assert.equal(hidden.price,null);assert.equal(hidden.positions,null);
  }
});
test('Alte Analyse sperrt Diagramm und Trend getrennt von noch frischen Buchkursen',()=>{
  const data=fixture();data.analysisFresh=false;
  const view=deskView(data,'BTCUSDT',NOW);
  assert.equal(view.chart,null);assert.equal(view.trend,null);assert.equal(view.bid,100.5);assert.deepEqual(view.positions,[]);
  data.analysisFresh=true;
  assert.equal(deskView(data,'BTCUSDT',NOW+10001).chart,null);
  assert.equal(deskView(data,'BTCUSDT',NOW+10001).bid,null);
});
test('Signalökonomie zeigt Modellwerte für Long und Short mit Gebühren und Slippage',()=>{
  const data=fixture(),report=data.analysis.reports.BTCUSDT;
  for(const [index,side] of ['long','short'].entries()){
    Object.assign(report.candidates[index],{side,status:'research-only',checks:[{id:'spread',passed:true}]});
  }
  const {rules}=deskView(data,'BTCUSDT',NOW);
  for(const [index,side] of ['long','short'].entries()){
    const plan=scalpPlan(side,report.input.quote,report.metrics.atrPct,report.profile);
    const {targetNet,stopRisk,breakEvenPct}=rules[index].entryEconomics;
    assert.equal(targetNet,plan.stressReward);
    assert.equal(stopRisk,plan.stressRisk);
    assert.ok(breakEvenPct>0&&breakEvenPct<100);
    assert.ok(Math.abs(targetNet*breakEvenPct/100-stopRisk*(1-breakEvenPct/100))<1e-12);
  }
  assert.ok(rules.slice(2).every(rule=>rule.entryEconomics==null));
});
test('Signalökonomie verschwindet mit unbestätigten Quellen oder fehlender ATR',()=>{
  const quoteBeforeSignal=d=>{
    const report=d.analysis.reports.BTCUSDT;
    const time=report.candleTime-1;
    report.quoteTime=report.metrics.quoteTime=report.input.quote.bookRequestedAt=time;
    d.books.filter(book=>book.symbol==='BTCUSDT').forEach(book=>book.quote.bookRequestedAt=time);
  };
  for(const mutate of [d=>{d.analysisFresh=false;},d=>{d.books[0].quote.bookRequestedAt-=1;},quoteBeforeSignal,
    d=>{d.analysis.reports.BTCUSDT.metrics.atrPct=null;},
    d=>{d.analysis.reports.BTCUSDT.input.rows[0][2]=NaN;},
    d=>{d.analysis.reports.BTCUSDT.candidates[0].side='buy';}]){
    const data=fixture();
    Object.assign(data.analysis.reports.BTCUSDT.candidates[0],{side:'long',status:'research-only',checks:[{id:'spread',passed:true}]});
    assert.ok(deskView(data,'BTCUSDT',NOW).rules[0].entryEconomics);
    mutate(data);
    assert.ok(deskView(data,'BTCUSDT',NOW).rules.every(rule=>rule.entryEconomics==null));
  }
});
test('Orderbuch-Gegenwert benötigt vier übereinstimmende frische Mengen je Seite',()=>{
  const data=fixture(),view=()=>deskView(data,'BTCUSDT',NOW),books=data.books.filter(book=>book.symbol==='BTCUSDT');
  assert.deepEqual(view().liquidity,{buy:null,sell:null,amount:100});
  books.forEach(book=>Object.assign(book.quote,{askQty:.15,bidQty:2}));
  const {buy,sell,amount}=view().liquidity;
  assert.equal(buy.notional,100.51*.15);assert.equal(buy.covered,false);
  assert.equal(sell.notional,201);assert.equal(sell.covered,true);
  assert.equal(amount,100);
  books[0].quote.askQty=.16;
  assert.equal(view().liquidity.buy,null);assert.equal(view().liquidity.sell.notional,201);
  assert.equal(view().ask,100.51);assert.equal(view().chart.candles.length,25);
  books.forEach(book=>Object.assign(book.quote,{askQty:'2',bidQty:0}));
  assert.equal(view().liquidity.buy,null);assert.equal(view().liquidity.sell.notional,0);
  assert.equal(view().liquidity.sell.covered,false);
  assert.equal(deskView(data,'BTCUSDT',NOW+10001).liquidity,null);
  delete data.settings.amount;
  assert.equal(view().liquidity,null);assert.equal(view().bid,100.5);
});
test('Papierbudget zeigt den realen Positionseinsatz und die freien Plätze vor Risikoprüfung',()=>{
  const data=fixture(),budget=()=>deskView(data,'BTCUSDT',NOW).budget;
  assert.deepEqual(budget(),{inUse:0,free:800,limit:800,perTrade:100});
  openPosition(data);openPosition(data,1);
  Object.assign(data.parallel,{openPositions:2,amount:200,freeEntrySlots:6});
  assert.deepEqual(budget(),{inUse:200,free:600,limit:800,perTrade:100});
  Object.assign(data.parallel,{maxPositions:2,freeEntrySlots:0});data.settings.limits.maxPositions=2;
  assert.deepEqual(budget(),{inUse:200,free:0,limit:200,perTrade:100});
  assert.equal(deskView(data,'BTCUSDT',NOW+20001).budget,null);
  data.parallel.amount=100;assert.equal(budget(),null);
  data.parallel.amount=200;data.parallel.freeEntrySlots=1;assert.equal(budget(),null);
  delete data.parallel;assert.equal(budget(),null);
});
test('Gemeinsames Papierkonto begrenzt verfügbare Einstiege inklusive Einstiegsgebühren',()=>{
  const data=fixture(),view=()=>deskView(data,'BTCUSDT',NOW);
  openPosition(data);openPosition(data,1);
  Object.assign(data.parallel,{openPositions:2,amount:200,freeEntrySlots:6});
  assert.equal(view().wallet,null);
  assert.equal(view().budget.free,600);
  data.wallet={state:'waiting',initialCapital:1000,activatedAt:null,balance:null,committed:200,available:null,realizedNet:null};
  assert.deepEqual(view().wallet,data.wallet);
  assert.equal(view().budget.free,0);
  data.wallet={...data.wallet,state:'active',activatedAt:NOW-2000,balance:400.19,available:200.09,realizedNet:-599.81};
  assert.deepEqual(view().wallet,data.wallet);
  assert.equal(view().budget.free,100,'Das freie Kapital reicht mit Gebühren nur für einen weiteren Einstieg.');
  data.wallet.balance=190;data.wallet.realizedNet=-810;data.wallet.available=-10.10;
  assert.equal(view().wallet.available,-10.1);
  assert.equal(view().budget.free,0);
  assert.equal(deskView(data,'BTCUSDT',NOW+20001).wallet.state,'unconfirmed');
  data.wallet.committed=100;
  assert.equal(view().wallet.state,'unconfirmed');
  assert.equal(view().budget.free,null);
  data.wallet=null;
  assert.equal(view().wallet,null);
  assert.equal(view().budget.free,600);
});
test('Jede gemeldete Kerze muss geschlossen, lückenlos, eindeutig und an den Analyseschluss gebunden sein',()=>{
  const mutations=[r=>r.pop(),r=>r.splice(3,1),r=>r.reverse(),r=>r.push([...r.at(-1)]),
    r=>{r[2]=[...r[1]];},r=>{r[2][0]+=1;},r=>{r[2][6]+=1;},r=>{r[2][2]=1;},
    r=>{r[2][3]=200;},r=>{r[2][1]=0;},r=>{r[2][4]=null;},r=>{r[2][4]=true;},
    r=>{r[2][4]='';},r=>{r[2][4]=Infinity;},r=>{r[2][5]=-1;},r=>{r[2][5]=false;},
    r=>{r[2][5]=NaN;},r=>{r[2]=null;},r=>{r.push([NOW,100,101,99,100,1,NOW+59999]);},
    r=>{r.splice(0,3);},r=>{r[2].push('extra');}];
  for(const mutate of mutations){const data=fixture();mutate(data.analysis.reports.BTCUSDT.input.rows);
    assert.equal(deskView(data,'BTCUSDT',NOW).chart,null);}
  const strings=fixture();strings.analysis.reports.BTCUSDT.input.rows=strings.analysis.reports.BTCUSDT.input.rows.map(r=>r.map(String));
  assert.equal(deskView(strings,'BTCUSDT',NOW).chart.candles.length,25);
});
test('Teilweise Quellenfehler eines Marktes verschleiern keine anderen Märkte',()=>{
  const data=fixture();data.analysis.reports.BTCUSDT.input.rows[0][2]=0;
  assert.equal(deskView(data,'BTCUSDT',NOW).chart,null);assert.ok(deskView(data,'ETHUSDT',NOW).chart);
  data.books[0].quote.bid=100;
  assert.equal(deskView(data,'BTCUSDT',NOW).bid,null);assert.equal(deskView(data,'ETHUSDT',NOW).bid,100.5);
});
test('Positionen aller Märkte bleiben getrennt; unbekanntes Netto ist keine Null',()=>{
  const data=fixture(),long=openPosition(data,0),short=openPosition(data,8,'short');short.pendingClose=true;
  let view=deskView(data,'ETHUSDT',NOW);
  assert.equal(view.positions.length,2);assert.equal(view.positions[0].symbol,'BTCUSDT');assert.equal(view.positions[1].symbol,'SOLUSDT');
  assert.equal(view.positions[0].openNet,long.openNet);assert.equal(view.positions[1].openNet,short.openNet);assert.equal(view.positions[1].pendingClose,true);
  long.quote.time=NOW-10001;long.quote.bookRequestedAt=NOW-10001;
  view=deskView(data,'ETHUSDT',NOW);assert.equal(view.positions[0].openNet,null);assert.equal(view.positions[1].openNet,short.openNet);
  short.openNet=999;assert.equal(deskView(data,'ETHUSDT',NOW).positions[1].openNet,null);
  data.desiredRunning=false;assert.equal(deskView(data,'ETHUSDT',NOW).positions.length,2);
  const mismatch=fixture();openPosition(mismatch);mismatch.books[1].quote.bid=100;
  assert.equal(deskView(mismatch,'BTCUSDT',NOW).positions[0].openNet,null,
    'Widersprüchliche Buchkurse desselben Marktes bestätigen keine Positionsbewertung.');
});
test('Widersprüchliche Positionen oder gemeinsamer Kontostand werden nicht als leere Liste angezeigt',()=>{
  const cases=[d=>{d.books[0].position.symbol='ETHUSDT';},d=>{d.books[0].position.strategy='fake';},
    d=>{d.books[0].position.time=NOW+1;},d=>{d.books[0].position.quantity=2;},
    d=>{d.books[0].position.side='buy';},d=>{d.books[0].pendingClose='false';},
    d=>{d.books[1]={...d.books[0]};},d=>{d.settings.independentAccounts=8;},
    d=>{delete d.books[0].position;},d=>{delete d.desiredRunning;}];
  for(const mutate of cases){const data=fixture();openPosition(data);mutate(data);
    assert.equal(deskView(data,'BTCUSDT',NOW).positions,null);}
});
test('Journal bleibt auf sechs globale validierte Ereignisse begrenzt, keine erfundenen Ausführungen',()=>{
  const data=fixture();data.events=Array.from({length:12},(_,i)=>({id:i+1,time:NOW-i,type:'pause',data:{message:'Papierpause '+i}}));
  const view=deskView(data,'SHIBUSDT',NOW);assert.equal(view.events.length,6);
  assert.deepEqual(view.events.map(e=>e.id),[12,11,10,9,8,7]);assert.ok(view.events.every(e=>e.type==='pause'));
  data.events=[{id:1,time:NOW,type:'entry',data:{symbol:'BTCUSDT',strategy:'cross',position:{}}}];
  const invalid=deskView(data,'SHIBUSDT',NOW).events[0];assert.equal(invalid.confirmed,false);assert.match(invalid.label,/unbestätigt/);
});
test('Malformed Eingaben, Standardprofil und fehlende Berichtsteile bleiben sicher unbekannt',()=>{
  for(const value of [null,{},[],true,'bad'])assert.doesNotThrow(()=>deskView(value,'BTCUSDT',NOW));
  for(const key of ['books','analysis','settings','events','health']){
    const data=fixture();data[key]=null;assert.doesNotThrow(()=>deskView(data,'BTCUSDT',NOW));
  }
  const data=fixture();delete data.analysis.reports.BTCUSDT.input.rows;assert.equal(deskView(data,'BTCUSDT',NOW).chart,null);
  data.profile=data.settings.profile='standard';assert.equal(deskView(data,'BTCUSDT',NOW).chart,null);
  assert.equal(deskView(data,'BTCUSDT',NOW).bid,100.5);
});
