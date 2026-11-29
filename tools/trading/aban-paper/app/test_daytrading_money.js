// Papiergeld aus bestätigter Konfiguration und Kontowerten, keine Börsenanfrage.
const assert=require('node:assert/strict');
const test=require('node:test');
const modules=import('./daytrading_trade_overview.js');
const NOW=1800000000000;
function fixture(){
 const symbols=['BTCUSDT','ETHUSDT'];
 const books=symbols.flatMap(symbol=>['cross','breakout','pullback','reversion'].map(strategy=>({symbol,strategy,closedNet:1,openNet:0,position:null,trades:1})));
 return {available:true,paperOnly:true,profile:'standard',books,closedTrades:8,fees:.7,journalLastId:16,lastTick:NOW,health:{state:'recent',lastCheck:NOW},
  settings:{format:'aban-paper-settings',paperOnly:true,profile:'standard',markets:symbols,independentAccounts:8,initialPaperCashPerAccount:2500},parallel:{amount:0,maxAmount:800}};
}
function position(side){return {side,amount:100,entry:100,quantity:1};}
function report(data){
 return {format:'aban-paper-performance',paperOnly:true,profile:data.profile,complete:true,createdAt:NOW,throughJournalId:16,
  books:data.books.map(b=>({...b,count:b.trades,expectedCount:b.trades,complete:true})),
  summary:{count:8,wins:5,losses:2,flat:1,winRate:5/8,closedNet:8,meanNet:1,bestTrade:5,worstTrade:-2,meanHoldingMinutes:3.5}};
}
test('Startkapital folgt Konfiguration; Netto und Gebühren werden nicht doppelt abgezogen',async()=>{
 const {moneyTotals}=await modules,d=fixture(),v=moneyTotals(d,NOW);
 assert.equal(v.initial,20000);assert.equal(v.equity,20008);assert.equal(v.returnPct,.04);
 assert.equal(v.fees,.7);assert.equal(v.closed,8);assert.equal(v.open,0);assert.equal(v.count,8);
 assert.equal(v.budgetRemaining,800);assert.equal(v.accountCount,8);
});
test('Long und Short übernehmen modelliertes offenes Netto; Einsatz ist kein Abzug vom Kontowert',async()=>{
 const {moneyTotals}=await modules,d=fixture();
 d.books[0]={...d.books[0],position:position('long'),openNet:.7,quote:{time:NOW,bookRequestedAt:NOW}};
 d.books[1]={...d.books[1],position:position('short'),openNet:-.3,quote:{time:NOW,bookRequestedAt:NOW}};
 d.parallel.amount=200;
 const v=moneyTotals(d,NOW);
 assert.ok(Math.abs(v.open-.4)<1e-10);assert.equal(v.equity,20008.4);assert.equal(v.positionAmount,200);assert.equal(v.budgetRemaining,600);assert.equal(v.positions,2);
});
test('Alte oder zukünftige Kurse machen offenen Gesamtwert unbekannt, nicht null Geld',async()=>{
 const {moneyTotals}=await modules,d=fixture();
 d.books[0]={...d.books[0],position:position('long'),openNet:20,quote:{time:NOW,bookRequestedAt:NOW}};
 for(const at of [NOW+10001,NOW-1]){
  const v=moneyTotals(d,at);assert.equal(v.equity,null);assert.equal(v.returnPct,null);assert.equal(v.open,null);assert.equal(v.closed,8);assert.equal(v.initial,20000);
 }
 d.books[0].quote=null;assert.equal(moneyTotals(d,NOW).equity,null);
});
test('Auch ohne offene Positionen darf ein alter Dienststand kein aktueller Kontowert sein',async()=>{
 const {moneyTotals}=await modules,d=fixture();
 assert.equal(moneyTotals(d,NOW+20001).equity,null);
 d.health.lastCheck=NOW-20001;assert.equal(moneyTotals(d,NOW).equity,null);
 d.health.lastCheck=NOW;d.health.state='stopped';assert.equal(moneyTotals(d,NOW).equity,null);
});
test('Ungültige, fehlende oder doppelte Konten und falsche Konfiguration werden abgewiesen',async()=>{
 const {moneyTotals,tradeTotals}=await modules;
 const cases=[d=>{d.paperOnly=false;},d=>{d.settings.initialPaperCashPerAccount=NaN;},d=>{d.settings.initialPaperCashPerAccount=true;},
 d=>{d.settings.independentAccounts=12;},d=>{d.settings.markets=['BTCUSDT','SOLUSDT'];},d=>{d.settings.profile='anderes';},
 d=>{d.books[0]=null;},d=>{d.books[0]=d.books[1];},d=>{d.books[0].position={};},d=>{delete d.books[0].position;}];
 for(const mutate of cases){const d=fixture();mutate(d);const v=moneyTotals(d,NOW);assert.equal(v.valid,false);assert.equal(v.initial,null);assert.equal(v.equity,null);}
 assert.equal(tradeTotals({...fixture(),books:[null,...fixture().books.slice(1)]},NOW).total,null);
 const d=fixture();d.books[0].closedNet=Infinity;assert.equal(moneyTotals(d,NOW).equity,null);
 d.fees=NaN;assert.equal(moneyTotals(d,NOW).fees,null);
});
test('20 Märkte ergeben 80 unabhängige Konten und keinen einzelnen Echtgeldsaldo',async()=>{
 const {moneyTotals}=await modules,{TRADE_SYMBOLS}=await import('./daytrading_forward.js'),d=fixture();
 d.books=TRADE_SYMBOLS.flatMap(symbol=>['cross','breakout','pullback','reversion'].map(strategy=>({symbol,strategy,closedNet:0,openNet:0,position:null,trades:0})));
 d.settings.markets=[...TRADE_SYMBOLS];d.settings.independentAccounts=80;d.settings.initialPaperCashPerAccount=10000;d.closedTrades=0;
 const v=moneyTotals(d,NOW);assert.equal(v.accountCount,80);assert.equal(v.initial,800000);assert.equal(v.equity,800000);assert.equal(v.returnPct,0);
});
test('Nur vollständiger passender Journalbericht liefert Trefferquote und Extremwerte',async()=>{
 const {moneyPerformance}=await modules,d=fixture(),r=report(d),v=moneyPerformance(r,d,NOW);
 assert.equal(v.winRate,.625);assert.equal(v.meanNet,1);assert.equal(v.bestTrade,5);assert.equal(v.worstTrade,-2);assert.equal(v.meanHoldingMinutes,3.5);
 for(const mutate of [x=>{x.complete=false;},x=>{x.profile='anderes';},x=>{x.createdAt=NOW+1;},x=>{x.summary.closedNet=9;},
 x=>{x.summary.winRate=.99;},x=>{x.summary.wins=6;},x=>{x.books[0].expectedCount=2;},x=>{x.books[0]=x.books[1];},x=>{x.summary.meanHoldingMinutes=NaN;}]){
  const bad=structuredClone(r);mutate(bad);assert.equal(moneyPerformance(bad,d,NOW),null);
 }
 d.closedTrades=9;d.books[0].trades=2;assert.equal(moneyPerformance(r,d,NOW),null);
});
test('Ohne Abschlüsse bleibt Trefferquote unbekannt; kein erfundenes 0-Prozent-Ergebnis',async()=>{
 const {moneyPerformance}=await modules,d=fixture();d.books.forEach(b=>{b.trades=0;b.closedNet=0;});d.closedTrades=0;
 const r=report(d);Object.assign(r.summary,{count:0,wins:0,losses:0,flat:0,closedNet:0,winRate:null,meanNet:null,bestTrade:null,worstTrade:null,meanHoldingMinutes:null});
 const v=moneyPerformance(r,d,NOW);assert.equal(v.count,0);assert.equal(v.winRate,null);assert.equal(v.meanNet,null);
});
