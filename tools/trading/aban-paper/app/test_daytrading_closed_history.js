// Kalender-/Summenprüfung der reinen Ansicht; ausschließlich synthetische Abschlüsse.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {moneyHistory} from './daytrading_trade_overview.js';
const NOW=Date.parse('2026-03-31T10:00:00Z'),DAY=86400000;
function fixture(count=4,opening={net:0,count:0,fees:0}){
  const end=Date.parse('2026-03-31T00:00:00Z'),days=[];let cumulative=opening.net;
  for(let i=0;i<count;i++){
    const net=count===4?[2,-1,0,3][i]:1,n=net===0?0:1; cumulative+=net;
    days.push({date:new Date(end-(count-1-i)*DAY).toISOString().slice(0,10),count:n,net,fees:n*.2,cumulativeNet:cumulative});
  }
  const months=[];
  for(const day of days){let month=months.at(-1);if(month?.month!==day.date.slice(0,7)){month={month:day.date.slice(0,7),count:0,net:0,fees:0,cumulativeNet:0,partial:day.date.slice(-2)!=='01'||day.date.slice(0,7)==='2026-03'};months.push(month);}month.count+=day.count;month.net+=day.net;month.fees+=day.fees;month.cumulativeNet=day.cumulativeNet;}
  const totalCount=opening.count+days.reduce((s,d)=>s+d.count,0),fees=opening.fees+days.reduce((s,d)=>s+d.fees,0),losses=count===4?1:0;
  const books=['BTCUSDT','ETHUSDT'].flatMap(symbol=>['cross','breakout','pullback','reversion'].map(strategy=>({symbol,strategy,trades:0,closedNet:0,openNet:0,position:null})));
  books[0].trades=totalCount;books[0].closedNet=cumulative;
  const data={available:true,paperOnly:true,profile:'standard',books,closedTrades:totalCount,lastTick:NOW,health:{state:'recent',lastCheck:NOW},fees,journalLastId:800,
    settings:{format:'aban-paper-settings',paperOnly:true,profile:'standard',markets:['BTCUSDT','ETHUSDT'],independentAccounts:8,initialPaperCashPerAccount:10000}};
  const report={format:'aban-paper-performance',version:1,paperOnly:true,profile:'standard',complete:true,createdAt:NOW,throughJournalId:800,
    books:books.map(b=>({...b,count:b.trades,expectedCount:b.trades,complete:true})),
    summary:{count:totalCount,wins:totalCount-losses,losses,flat:0,winRate:(totalCount-losses)/totalCount,closedNet:cumulative,modeledClosedFees:fees,meanNet:cumulative/totalCount,bestTrade:3,worstTrade:-1,meanHoldingMinutes:3},
    history:{format:'aban-paper-closed-history',version:1,timezone:'Europe/Zurich',scope:'closed-trades-only',maxDays:366,complete:true,reason:null,zeroDaysMean:'no-recorded-closed-trades',startDate:days[0].date,endDate:days.at(-1).date,openingNet:opening.net,openingCount:opening.count,openingFees:opening.fees,days,months}};
  return {data,report};
}
test('Bestätigtes Netto und Gebühren getrennt, Zürich-Kalendertage über die Sommerzeitgrenze',()=>{
  const {data,report}=fixture(),before=structuredClone({data,report});
  const view=moneyHistory(report,data,NOW,7);
  assert.equal(view.days.length,4);assert.deepEqual(view.days.map(d=>d.date),['2026-03-28','2026-03-29','2026-03-30','2026-03-31']);
  assert.equal(view.net,4);assert.equal(view.totalClosedNet,4);assert.equal(view.count,3);assert.ok(Math.abs(view.fees-.6)<1e-12);
  assert.equal(view.months[0].net,4);assert.equal(view.months[0].partial,true);assert.deepEqual({data,report},before);
});
test('366 Tage mit älteren Abschlüssen; Zeitfenster behält den richtigen Übertrag',()=>{
  const {data,report}=fixture(366,{net:10,count:2,fees:.4});
  for(const range of [7,30,90,366]){
    const view=moneyHistory(report,data,NOW,range);assert.ok(view);assert.equal(view.days.length,range);assert.equal(view.net,range);
    assert.equal(view.openingNet,10+366-range);assert.equal(view.openingCount,2+366-range);assert.equal(view.totalClosedNet,376);
    assert.equal(view.months.reduce((s,m)=>s+m.count,0),range);assert.equal(view.months.at(-1).cumulativeNet,376);
    assert.equal(view.months.at(-1).partial,true);
  }
  assert.equal(moneyHistory(report,data,NOW,365),null);assert.equal(moneyHistory(report,data,NOW,'30'),null);
});
test('Fehlende, doppelte, fremde und unvollständige Tages-/Monatsreihen werden abgewiesen',()=>{
  for(const corrupt of [h=>{h.days=null;},h=>{h.days[0]=null;},h=>{h.days.splice(1,1);},h=>{h.days[1].date=h.days[0].date;},
    h=>{h.days[0].date='2026-02-30';},h=>{h.days[1].net=NaN;},h=>{h.days[2].net=1;},h=>{h.days[0].cumulativeNet+=1;},
    h=>{h.days[0].count=true;},h=>{h.days[0].fees=-1;},h=>{h.months=[];},h=>{h.months[0].partial=false;},h=>{h.months[0].net+=1;},
    h=>{h.months[0].fees+=1;},h=>{h.timezone='UTC';},h=>{h.scope='equity';},h=>{h.maxDays=1000;},h=>{h.complete=false;},
    h=>{h.reason='cash-unreconciled';},h=>{h.openingNet=1;},h=>{h.openingCount=1;},h=>{h.endDate='2026-04-01';}]){
    const {data,report}=fixture();corrupt(report.history);assert.equal(moneyHistory(report,data,NOW),null);
  }
});
test('Alter Dienst, zukünftiger Journalstand, falsche Profil-/Cash-/Zählerbasis entfernt den Verlauf',()=>{
  for(const mutate of [(d,r)=>{d.lastTick=NOW-20001;},(d,r)=>{d.health.state='stopped';},
    (d,r)=>{r.throughJournalId++;},(d,r)=>{r.createdAt=NOW+1;},(d,r)=>{r.profile='scalping-aggressiv-v1';},
    (d,r)=>{r.complete=false;},(d,r)=>{d.books[0].closedNet++;},(d,r)=>{r.summary.modeledClosedFees++;},
    (d,r)=>{d.closedTrades++;d.books[0].trades++;},(d,r)=>{r.books[0].expectedCount++;}]){
    const {data,report}=fixture();mutate(data,report);assert.equal(moneyHistory(report,data,NOW),null);
  }
});
test('Datierter historischer Bericht bleibt bei gleichem Journal verwendbar, ohne Aktualitätsbehauptung',()=>{
  const {data,report}=fixture();data.lastTick=NOW+DAY;data.health.lastCheck=NOW+DAY;
  const view=moneyHistory(report,data,NOW+DAY);assert.ok(view);assert.equal(view.createdAt,NOW);assert.equal(view.endDate,'2026-03-31');
});
test('Enddatum folgt Zürich auch wenn der UTC-Kalendertag noch der Vortag ist',()=>{
  const {data,report}=fixture();report.createdAt=Date.parse('2026-03-30T22:30:00Z');
  assert.equal(moneyHistory(report,data,NOW).endDate,'2026-03-31');
  report.createdAt=Date.parse('2026-03-30T21:30:00Z');assert.equal(moneyHistory(report,data,NOW),null);
});
test('Spätere Filter oder Einstiege ohne neue Abschlüsse machen den datierten Verlauf nicht ungültig',()=>{
  const {data,report}=fixture();data.journalLastId+=5;
  const view=moneyHistory(report,data,NOW);assert.ok(view);assert.equal(view.throughJournalId,800);assert.equal(view.net,4);
  data.closedTrades++;data.books[0].trades++;assert.equal(moneyHistory(report,data,NOW),null);
});
test('Bestätigt leeres Journal zeigt einen Nulltag; unbekannte Historie ist keine Nullkurve',()=>{
  const {data,report}=fixture(1);data.books.forEach(b=>{b.closedNet=0;b.trades=0;});data.closedTrades=0;
  report.books=data.books.map(b=>({...b,count:0,expectedCount:0,complete:true}));
  Object.assign(report.summary,{count:0,wins:0,losses:0,flat:0,winRate:null,closedNet:0,modeledClosedFees:0,meanNet:null,bestTrade:null,worstTrade:null,meanHoldingMinutes:null});
  Object.assign(report.history.days[0],{count:0,net:0,fees:0,cumulativeNet:0});Object.assign(report.history.months[0],{count:0,net:0,fees:0,cumulativeNet:0});
  const view=moneyHistory(report,data,NOW);assert.equal(view.count,0);assert.equal(view.net,0);assert.equal(view.days.length,1);
  report.history={...report.history,complete:false,days:[],months:[],reason:'cash-unreconciled'};assert.equal(moneyHistory(report,data,NOW),null);
});
test('Fehlerhafte Typen und Überläufe lösen keine unbestätigten Zahlen aus',()=>{
  for(const value of [null,true,0,'x',[],{},Infinity]){
    const {data,report}=fixture();assert.doesNotThrow(()=>moneyHistory(value,data,NOW));
    report.history=value;assert.equal(moneyHistory(report,data,NOW),null);
  }
  const {data,report}=fixture();report.history.days[0].net=Number.MAX_VALUE;report.history.days[1].net=Number.MAX_VALUE;
  assert.equal(moneyHistory(report,data,NOW),null);
});
