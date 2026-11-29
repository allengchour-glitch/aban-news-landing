import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createArena,parallelState,armArena,tickArenaBars,tickArenaQuote,stopArena} from './daytrading_forward.js';
import {open,start} from './daytrading_kern.js';
const T=1800000000000;
const quote=(now=T,spread=.001)=>({bid:102,ask:102+spread,time:now,bookRequestedAt:now});
const rows=(now,cross=false,volume=2)=>Array.from({length:25},(_,i)=>{const t=now-(25-i)*60000,c=cross&&i===24?102:100;return[t,c,c+.3,c-.3,c,i===24?volume:1,t+59999];});
const armed=()=>armArena(createArena(T),Object.fromEntries(['BTCUSDT','ETHUSDT'].map(s=>[s,{rows:rows(T),quote:quote()}])),T);
test('Scalping eröffnet nur bestätigte Setups mit ATR-Stop, dreifachem Ziel und fünf Minuten',()=>{
 const a=armed(),b=tickArenaBars(a,'BTCUSDT',rows(T+60000,true),quote(T+60000),T+60000,'scalping-v1');
 const open=b.books.filter(b=>b.account.position);assert.equal(open.length,3);
 for(const book of open){const p=book.account.position;assert.equal(p.maxMinutes,5);assert.equal(p.scalping.profile,'scalping-v1');
 assert.ok(p.scalping.checks.every(c=>c.passed));assert.ok(Math.abs((p.entry-p.stop)/p.entry*100-.75)<1e-9);assert.ok(Math.abs((p.target-p.entry)/(p.entry-p.stop)-3)<1e-9);}
 assert.ok(a.books.every(b=>!b.account.position));
 assert.equal(tickArenaBars(b,'BTCUSDT',rows(T+60000,true),quote(T+60000),T+60000,'scalping-v1'),b);
});
test('Breiter Spread und schwaches Volumen verhindern Einstiege und protokollieren Filter',()=>{
 for(const[spread,volume]of[[1,2],[.001,.1]]){
 const b=tickArenaBars(armed(),'BTCUSDT',rows(T+60000,true,volume),quote(T+60000,spread),T+60000,'scalping-v1');
 assert.ok(b.books.every(b=>!b.account.position));assert.equal(b.events.filter(e=>e.type==='filter').length,3);
 const evidence=b.events.find(e=>e.type==='filter').filterDetails;assert.ok(evidence.checks.some(g=>!g.passed));assert.equal(evidence.quoteTime,T+60000);assert.ok(Number.isFinite(evidence.metrics.atrPct));
 }
});
test('Zeitlimit und vorgemerkte Schließung werden weiterhin ausschließlich mit frischem Kurs ausgeführt',()=>{
 const b=tickArenaBars(armed(),'BTCUSDT',rows(T+60000,true),quote(T+60000),T+60000,'scalping-v1');
 const c=tickArenaQuote(b,'BTCUSDT',quote(T+360001),T+360001);assert.equal(c.books.reduce((n,b)=>n+b.totals.count,0),3);
 assert.ok(c.books.every(b=>!b.account.position));
 const stopped=stopArena(b,T+60001);assert.throws(()=>tickArenaQuote(stopped,'BTCUSDT',quote(T),T+60001));
 const closed=tickArenaQuote(stopped,'BTCUSDT',quote(T+60002),T+60002);assert.ok(closed.books.every(b=>!b.account.position));
});
test('Standardprofil behält feste Abstände und 15 Minuten; unbekanntes Profil wird abgelehnt',()=>{
 const a=armed(),b=tickArenaBars(a,'BTCUSDT',rows(T+60000,true),quote(T+60000),T+60000);
 assert.ok(b.books.filter(b=>b.account.position).every(b=>b.account.position.maxMinutes===15&&!b.account.position.scalping));
 assert.throws(()=>tickArenaBars(a,'BTCUSDT',rows(T+60000,true),quote(T+60000),T+60000,'live-money'));
});

test('Parallelgrenze gilt gemeinsam für BTC und ETH, Slots werden nicht doppelt vergeben',()=>{
 let a=tickArenaBars(armed(),'BTCUSDT',rows(T+60000,true),quote(T+60000),T+60000,'scalping-v1',4);
 a=tickArenaBars(a,'ETHUSDT',rows(T+60000,true),quote(T+60000),T+60000,'scalping-v1',4);
 const p=parallelState(a,4);assert.equal(p.openPositions,4);assert.equal(p.freeSlots,0);assert.equal(p.amount,400);
 assert.equal(a.books.filter(b=>b.symbol==='ETHUSDT'&&b.account.position).length,1);
 assert.equal(a.events.filter(e=>e.type==='limit').length,2);
 assert.equal(tickArenaBars(a,'ETHUSDT',rows(T+60000,true),quote(T+60000),T+60000,'scalping-v1',4),a);
 assert.equal(parallelState(a,1).openPositions,4);assert.equal(parallelState(a,1).freeSlots,0);
 const closed=tickArenaQuote(a,'BTCUSDT',{bid:99,ask:99.01,time:T+65000,bookRequestedAt:T+65000},T+65000);
 assert.equal(parallelState(closed,4).openPositions,1);assert.equal(parallelState(closed,4).freeSlots,3);
});
test('Gemeinsame Einsatz- und Stoprisikogrenzen blockieren zusätzliche Positionen',()=>{
 for(const[amount,stop,word]of[[750,.1,'Gesamteinsatz'],[700,2,'Stoprisiko']]){
 const a=armed(),book=a.books[0];book.account=open(start(),'long',amount,stop,4,{bid:100,ask:100,time:T},T,{maxMinutes:15});
 book.account.position.symbol=book.symbol;book.account.position.strategy=book.strategy;
 const b=tickArenaBars(a,'ETHUSDT',rows(T+60000,true),quote(T+60000),T+60000,'scalping-v1',8);
 assert.equal(parallelState(b).openPositions,1);assert.ok(b.events.some(e=>e.type==='limit'&&e.message.includes(word)));
 }
});
test('Ungültige Parallelgrenzen verändern keine Konten',()=>{
 const a=armed(),bytes=JSON.stringify(a);
 for(const limit of [0,9,1.5,NaN])assert.throws(()=>tickArenaBars(a,'BTCUSDT',rows(T+60000,true),quote(T+60000),T+60000,'scalping-v1',limit));
 assert.equal(JSON.stringify(a),bytes);
});

test('Aggressiver Papiermodus verwendet eigene Filter, drei Minuten und dieselben Parallelgrenzen',()=>{
 const a=armed(),input=rows(T+60000,true,.85);
 const strict=tickArenaBars(a,'BTCUSDT',input,quote(T+60000),T+60000,'scalping-v1');
 assert.equal(parallelState(strict).openPositions,0);
 const b=tickArenaBars(a,'BTCUSDT',input,quote(T+60000),T+60000,'scalping-aggressiv-v1',2);
 assert.equal(parallelState(b,2).openPositions,2);
 assert.ok(b.books.filter(b=>b.account.position).every(b=>b.account.position.maxMinutes===3&&b.account.position.scalping.profile==='scalping-aggressiv-v1'));
 const c=tickArenaQuote(b,'BTCUSDT',quote(T+240001),T+240001);
 assert.equal(parallelState(c,2).openPositions,0);assert.equal(c.books.reduce((sum,b)=>sum+b.totals.count,0),2);
});

test('300-USDT-Einsatzexperiment wird durch bestehende 800-USDT-Grenze auf zwei Positionen begrenzt',()=>{
 let a=tickArenaBars(armed(),'BTCUSDT',rows(T+60000,true,.85),quote(T+60000),T+60000,'scalping-risiko-v1',8);
 a=tickArenaBars(a,'ETHUSDT',rows(T+60000,true,.85),quote(T+60000),T+60000,'scalping-risiko-v1',8);
 assert.equal(parallelState(a).openPositions,2);assert.equal(parallelState(a).amount,600);
 assert.equal(parallelState(a,8,300).freeEntrySlots,0);
 assert.ok(a.books.filter(b=>b.account.position).every(b=>b.account.position.amount===300&&b.account.position.scalping.profile==='scalping-risiko-v1'));
 assert.ok(a.events.some(e=>e.type==='limit'&&e.message.includes('Gesamteinsatz')));
 const stop=tickArenaQuote(a,'BTCUSDT',{bid:99,ask:99.001,time:T+65000,bookRequestedAt:T+65000},T+65000);
 assert.equal(parallelState(stop).openPositions,0);
 assert.ok(stop.books.filter(b=>b.account.trades.length).every(b=>b.account.trades[0].net<0));
});
