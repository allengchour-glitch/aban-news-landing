import {test} from 'node:test';import assert from 'node:assert/strict';
import {marketMeasures,marketCorrelation,calendarTime,sourceContext,environmentSnapshot,validateEnvironment} from './daytrading_context.js';
import {start,open,close,plan} from './daytrading_kern.js';import {validateAccount} from './daytrading_state.js';
const T=Date.parse('2026-11-14T12:00:00Z'),q={bid:99.99,ask:100.01,time:T,bookRequestedAt:T};
function rows(values=Array(22).fill(100)){return values.map((c,i)=>{const t=T-(values.length-i)*60000;return[t,c,c+1,c-1,c,1,t+59999];});}
const markets=()=>Object.fromEntries(['BTCUSDT','ETHUSDT'].map(s=>[s,{rows:rows(),quote:q}]));
const source=(id,items=[],fetchedAt=T)=>({id,name:id,status:'ok',fetchedAt,items,skipped:0});
test('Flache Kurse: ATR 2 %, Schwankung 0, Trend gleich und gemessenes Volumenverhältnis',()=>{
 const r=rows();r.at(-1)[5]=2;const m=marketMeasures(r,q,T);assert.equal(m.trend,'flat');assert.equal(m.atrPct,2);assert.equal(m.sigmaPct,0);assert.equal(m.volumeRatio,2);assert.equal(m.candleTime,T-1);
});
test('Kosten stimmen mit bisheriger Vorschau überein; Slippage-Stress ist zusätzlich und verändert kein Konto',()=>{
 const m=marketMeasures(rows(),q,T);for(const side of ['long','short'])assert.ok(Math.abs(m[side==='long'?'roundTripLong':'roundTripShort']-plan(side,100,1,2,q,T).immediateCost)<1e-12);
 assert.ok(m.stressLong>m.roundTripLong);assert.ok(m.stressShort>m.roundTripShort);assert.ok(Math.abs(m.spreadBps-2)<1e-10);
});
test('Veraltete oder offline Quotes liefern unbekannte Kosten statt 0; aktuelle Kerzen bleiben getrennt',()=>{
 const m=marketMeasures(rows(),{...q,time:T-11000},T);assert.equal(m.roundTripLong,null);assert.equal(m.atrPct,2);
 const off=marketMeasures(rows(),q,T,false);assert.equal(off.trend,null);assert.equal(off.spreadBps,null);
 const old=marketMeasures(rows().map(r=>[r[0]-180000,...r.slice(1,6),r[6]-180000]),q,T);assert.equal(old.atrPct,null);assert.ok(old.roundTripLong>0);
});
test('Fehlendes Volumen wird nicht als Liquidität oder Nullverhältnis ausgegeben',()=>{
 for(const value of [NaN,undefined,-1]){const r=rows();r[4][5]=value;assert.equal(marketMeasures(r,q,T).volumeRatio,null);}
 assert.equal(marketMeasures(rows().map(r=>r.map((v,i)=>i===5?0:v)),q,T).volumeRatio,null);
});
test('Korrelation erkennt gleiche und gegenläufige Renditen; konstante oder verschobene Fenster bleiben unbekannt',()=>{
 const prices=Array.from({length:22},(_,i)=>100+Math.sin(i)*2),m=markets();m.BTCUSDT.rows=rows(prices);m.ETHUSDT.rows=rows(prices.map(v=>v*2));assert.ok(marketCorrelation(m,T)>.999999);
 m.ETHUSDT.rows=rows(prices.map(v=>10000/v));assert.ok(marketCorrelation(m,T)<-.999999);
 assert.equal(marketCorrelation(markets(),T),null);m.ETHUSDT.rows=m.ETHUSDT.rows.slice(1);assert.equal(marketCorrelation(m,T),null);
});
test('BLS-Zeitumrechnung beachtet US-Sommerzeit und verwirft mehrdeutige oder unmögliche Zeiten',()=>{
 assert.equal(calendarTime('20260115T083000','US-Eastern'),Date.parse('2026-01-15T13:30:00Z'));
 assert.equal(calendarTime('20260715T083000','US-Eastern'),Date.parse('2026-07-15T12:30:00Z'));
 assert.equal(calendarTime('20260310T083000','US-Eastern'),Date.parse('2026-03-10T12:30:00Z'));
 assert.equal(calendarTime('20260308T023000','US-Eastern'),null);assert.equal(calendarTime('20261101T013000','US-Eastern'),null);
 assert.equal(calendarTime('20260231T083000','US-Eastern'),null);assert.equal(calendarTime('20261114T083000','unknown'),null);
});
test('Quellen zeigen Ausfälle, alte Daten und ungeklärte Termine; unsichere Links oder Zukunftsmeldungen verschwinden',()=>{
 const feed={sources:[source('coindesk',[{title:'Test',url:'javascript:alert(1)',publishedAt:T},{title:'Zukunft',url:'https://coindesk.com/x',publishedAt:T+1}]),source('fed',[],T-700000),source('bls',[{title:'Unklar',url:'https://www.bls.gov/schedule/',start:'20261114T083000',timezone:'unknown'}])]};
 const c=sourceContext(feed,T);assert.equal(c.news.length,0);assert.equal(c.sources[1].fresh,false);assert.equal(c.sources[2].skipped,1);assert.equal(c.events.length,0);
 assert.ok(sourceContext(null,T).sources.every(s=>!s.fresh));assert.ok(sourceContext({sources:[null]},T).sources.every(s=>!s.fresh));
});
test('Schnappschuss und geschlossener Trade behalten den damaligen Kontext, ohne Quellen rückwirkend zu aktualisieren',()=>{
 const m=markets(),feed={sources:[source('fed',[{title:'Fed-Meldung',url:'https://www.federalreserve.gov/a',publishedAt:T-1000}])]};
 const before=JSON.stringify({m,feed}),snapshot=validateEnvironment(environmentSnapshot(m,feed,T));
 let account=open(start(),'long',100,1,2,q,T);Object.assign(account.position,{symbol:'BTCUSDT',strategy:'manuell',environment:snapshot});
 account=close(account,q,'Test',T);validateAccount(account);assert.deepEqual(account.trades[0].environment,snapshot);
 feed.sources[0].items[0].title='Später geändert';assert.equal(snapshot.headlines[0].title,'Fed-Meldung');
 assert.equal(snapshot.role,'observationOnly');assert.equal(JSON.stringify(m),JSON.stringify(JSON.parse(before).m));
});
test('Offline-Schnappschuss behauptet keine aktuellen Meldungen oder Termine; ungültige gespeicherte Werte werden abgelehnt',()=>{
 const feed={sources:[source('fed',[{title:'Fed',url:'https://www.federalreserve.gov/a',publishedAt:T-1000}])]};
 const snapshot=environmentSnapshot(markets(),feed,T,false);validateEnvironment(snapshot);assert.equal(snapshot.headlines.length,0);assert.equal(snapshot.nextEvent,null);assert.ok(snapshot.sources.every(s=>!s.fresh));
 snapshot.markets.BTCUSDT.atrPct=Infinity;assert.throws(()=>validateEnvironment(snapshot));
});
