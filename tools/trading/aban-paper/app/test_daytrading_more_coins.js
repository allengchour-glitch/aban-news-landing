// Künstliche Kurse, keine Börsenverbindung.
const assert=require('node:assert/strict');
(async()=>{
 const {PAPER_SYMBOLS,TRADE_SYMBOLS,createArena,armArena,tickArenaBars,validateArena,arenaSummary,parallelState}=await import('./daytrading_forward.js');
 const {tradeTotals}=await import('./daytrading_trade_overview.js');
 const {executionSettings}=await import('./daytrading_settings.js');
 const {decisionView}=await import('./daytrading_decisions.js');
 const T=1800000000000;
 const rows=(end,cross=false)=>Array.from({length:22},(_,i)=>{const t=end-(22-i)*60000,c=cross&&i===21?102:100;return[t,c,c,c,c,1,t+59999]});
 const quote=now=>({bid:102,ask:102.01,time:now,bookRequestedAt:now});
 const markets=Object.fromEntries(PAPER_SYMBOLS.map(s=>[s,{rows:rows(T),quote:quote(T)}]));
 for(const symbol of PAPER_SYMBOLS){
  const arena=armArena(createArena(T,PAPER_SYMBOLS),markets,T);
  const next=tickArenaBars(arena,symbol,rows(T+60000,true),quote(T+60000),T+60000);
  validateArena(next);
  assert.ok(next.books.some(b=>b.symbol===symbol&&b.account.position),'Kein Einstieg '+symbol);
  assert.ok(next.books.filter(b=>b.symbol!==symbol).every(b=>!b.account.position));
  assert.equal(arenaSummary(next,{},T).summary.initialCapital,240000);
  assert.ok(parallelState(next).amount<=800);
 }
 const settings=executionSettings('standard',8,true,PAPER_SYMBOLS);
 assert.equal(settings.independentAccounts,24);
 const data={available:true,lastTick:T,books:arenaSummary(createArena(T,PAPER_SYMBOLS)).books,closedTrades:0,settings};
 assert.equal(tradeTotals(data,T).total,0);
 assert.equal(decisionView(data,T).length,24);
 const wide=createArena(T,TRADE_SYMBOLS);
 validateArena(wide);assert.equal(wide.books.length,80);
 const wideData={...data,books:arenaSummary(wide).books,settings:executionSettings('standard',8,true,TRADE_SYMBOLS)};
 assert.equal(tradeTotals(wideData,T).total,0);assert.equal(decisionView(wideData,T).length,80);
 const wideMarkets=Object.fromEntries(TRADE_SYMBOLS.map(s=>[s,{rows:rows(T),quote:quote(T)}]));
 const opened=tickArenaBars(armArena(wide,wideMarkets,T),'SUIUSDT',rows(T+60000,true),quote(T+60000),T+60000);
 assert.ok(opened.books.some(b=>b.symbol==='SUIUSDT'&&b.account.position));
 console.log('ok Sechs Märkte: Einstiege je Coin, 24 Konten, gemeinsame Grenzen und Übersicht');
})().catch(e=>{console.error(e);process.exitCode=1});
