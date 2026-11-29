// Künstliche Kontowerte, keine Börsenverbindung.
const assert=require('node:assert/strict');
(async()=>{
 const {tradeTotals}=await import('./daytrading_trade_overview.js');
 const now=1800000000000;
 const books=['BTCUSDT','ETHUSDT'].flatMap(symbol=>['cross','breakout','pullback','reversion'].map(strategy=>({symbol,strategy,closedNet:1,position:null,openNet:0})));
 const data={available:true,books,closedTrades:12,lastTick:now,health:{state:'recent'}};
 assert.deepEqual(tradeTotals(data,now),{closed:8,open:0,total:8,count:12,positions:0});
 books[0]={...books[0],position:{},openNet:-0.3,quote:{time:now,bookRequestedAt:now}};
 assert.equal(tradeTotals(data,now).total,7.7); // Netto enthält Gebühren schon.
 assert.equal(tradeTotals(data,now+10001).open,null);
 assert.equal(tradeTotals(data,now+10001).total,null);
 assert.equal(tradeTotals(data,now+10001).closed,8);
 books[1].closedNet=NaN;assert.equal(tradeTotals(data,now).closed,null);
 books[1].closedNet=1;books[1]=books[0];assert.equal(tradeTotals(data,now).count,null);
 assert.equal(tradeTotals({...data,available:false},now).total,null);
 console.log('ok Trade-Summen: Netto, alte Kurse, fehlende und doppelte Konten');
})().catch(e=>{console.error(e);process.exitCode=1});
