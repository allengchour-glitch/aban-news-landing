import {test} from 'node:test';
import assert from 'node:assert/strict';
import {decisionView,serviceView} from './daytrading_decisions.js';
import {STRATEGIES} from './daytrading_kern.js';
const T=1800000000000;
function state(){
  const books=['BTCUSDT','ETHUSDT'].flatMap(symbol=>Object.keys(STRATEGIES).map(strategy=>({symbol,strategy,seen:T-1,trades:0,decision:'Letzter Testentscheid',position:null,pendingClose:false})));
  return {available:true,lastTick:T,health:{state:'recent',lastCheck:T},running:true,desiredRunning:true,analysisFresh:true,books,
    analysis:{createdAt:T,books:books.map(b=>({symbol:b.symbol,strategy:b.strategy,seen:b.seen,trades:b.trades,gate:''})),
      reports:Object.fromEntries(['BTCUSDT','ETHUSDT'].map(symbol=>[symbol,{status:'observed',profile:'standard',candidates:Object.keys(STRATEGIES).map(strategy=>({strategy,side:null}))}]))}};
}
test('Acht Regeln warten auf Signale ohne Ausführungsversprechen und ohne Mutation',()=>{
  const s=state(),before=structuredClone(s),rows=decisionView(s,T);
  assert.equal(rows.length,8);assert.ok(rows.every(r=>r.state==='waiting'));
  assert.deepEqual(s,before);
});
test('Veralteter Dienst, Zukunftszeit und Ausfall machen alle Zustände unbekannt',()=>{
  for(const s of [{...state(),available:false},{...state(),lastTick:T-20001},{...state(),lastTick:T+1}])
    assert.ok(decisionView(s,T).every(r=>r.state==='unknown'));
});
test('Offene Position und Schließwunsch bleiben von letzter Entscheidung getrennt',()=>{
  const s=state();s.books[0].position={side:'long'};s.books[1].pendingClose=true;
  const rows=decisionView(s,T);assert.equal(rows[0].state,'open');assert.equal(rows[1].state,'pending');
  assert.equal(rows[0].reason,'Letzter Testentscheid');
});
test('Pause und Startwunsch brauchen keinen behaupteten aktuellen Signalstand',()=>{
  const s=state();s.analysisFresh=false;s.desiredRunning=false;
  assert.ok(decisionView(s,T).every(r=>r.state==='paused'));
  s.desiredRunning=true;s.running=false;
  assert.ok(decisionView(s,T).every(r=>r.state==='pending'));
});
test('Verlustsperre kommt aus bestätigter Ausführungsanalyse',()=>{
  const s=state();s.analysis.books[0].gate='Verlustpause bis Testzeit.';
  const row=decisionView(s,T)[0];assert.equal(row.state,'blocked');assert.equal(row.detail,'Verlustpause bis Testzeit.');
});
test('Alte Analyse oder geänderter Konto-/Kerzenstand darf keine alte Sperre behaupten',()=>{
  for(const field of ['trades','seen','createdAt']){
    const s=state();s.analysis.books[0].gate='Alte Sperre';
    if(field==='createdAt')s.analysis.createdAt=T-10001;else s.books[0][field]+=1;
    assert.equal(decisionView(s,T)[0].state,'unknown');
  }
});
test('Profilfilter und beobachtete Richtung sind keine ausgeführten Trades',()=>{
  const s=state(),report=s.analysis.reports.BTCUSDT;
  s.profile='scalping-v1';report.profile='scalping-v1';report.candidates[0]={strategy:'cross',side:'long',status:'blocked',checks:[{passed:false,label:'Spread'}]};
  assert.equal(decisionView(s,T)[0].state,'blocked');assert.equal(decisionView(s,T)[0].detail,'Spread');
  report.candidates[0].status='research-only';
  assert.equal(decisionView(s,T)[0].state,'observed');assert.match(decisionView(s,T)[0].detail,/keine Ausführungszusage/);
});
test('Doppelte Bücher und fehlende Kandidaten nicht still zusammenfassen',()=>{
  const s=state();s.books.push(structuredClone(s.books[0]));
  assert.equal(decisionView(s,T)[0].state,'unknown');
  s.books.pop();s.analysis.reports.BTCUSDT.candidates=[];
  assert.equal(decisionView(s,T)[0].state,'unknown');
});
test('Bereits verarbeitete Signalkerze erklärt das Warten auf die nächste Kerze',()=>{
  const s=state(),candidate=s.analysis.reports.BTCUSDT.candidates[0];
  candidate.side='long';candidate.candle=s.books[0].seen;
  const row=decisionView(s,T)[0];
  assert.equal(row.state,'waiting');assert.equal(row.label,'Wartet auf nächste Kerze');
  assert.match(row.detail,/bereits verarbeitet/);assert.equal(row.reason,'Letzter Testentscheid');
  candidate.candle=s.books[0].seen+1;
  assert.equal(decisionView(s,T)[0].state,'observed');
});
test('Orderbuchfilter wird nur für die zugehörige verarbeitete Signalkerze angezeigt',()=>{
  const s=state(),book=s.books[0],candidate=s.analysis.reports.BTCUSDT.candidates[0];
  const detail='Sichtbare Menge am besten Briefkurs reicht für den Papier-Einstieg nicht aus.';
  book.decision='Orderbuchfilter · '+detail;
  candidate.side='long';candidate.candle=book.seen;
  const row=decisionView(s,T)[0];
  assert.equal(row.state,'blocked');assert.equal(row.label,'Orderbuchmenge');assert.equal(row.detail,detail);
  candidate.candle=book.seen+1;
  assert.equal(decisionView(s,T)[0].state,'observed');
  candidate.candle=book.seen-1;
  assert.equal(decisionView(s,T)[0].state,'waiting');
  candidate.candle=book.seen;book.decision='Orderbuchfilter · ';
  assert.equal(decisionView(s,T)[0].state,'waiting');
});
test('Tagesrisiko erklärt nur die abgewiesene Signalkerze',()=>{
  const s=state(),book=s.books[0],candidate=s.analysis.reports.BTCUSDT.candidates[0];
  book.decision='Tagesrisikogrenze · Gemeinsames Tagesbudget würde überschritten.';
  candidate.side='long';candidate.candle=book.seen;
  const row=decisionView(s,T)[0];
  assert.equal(row.state,'blocked');assert.equal(row.label,'Tagesrisikogrenze');
  candidate.candle=book.seen+1;
  assert.equal(decisionView(s,T)[0].state,'observed');
});
test('Fehlende oder untypisierte Steuerzustände bleiben unbestätigt',()=>{
  for(const field of ['desiredRunning','running'])for(const value of [undefined,null,0,1,'false','true',{},[]]){
    const s=state();s[field]=value;
    assert.ok(decisionView(s,T).every(row=>row.state==='unknown'),field+'='+JSON.stringify(value));
  }
});

test('Verspätete, fehlende und ungültige Gesundheit bestätigt keine Entscheidung',()=>{
  for(const health of [undefined,null,{},'recent',{state:'delayed',lastCheck:T},{state:'recent',lastCheck:T-20001},{state:'recent',lastCheck:T+1}]){
    const s={...state(),health};
    assert.ok(decisionView(s,T).every(row=>row.state==='unknown'));
  }
});
test('Beschädigte verschachtelte Antworten bleiben ohne Ausnahme unbestätigt',()=>{
  const cases=[s=>s.books={},s=>s.books=[null],s=>s.settings={markets:'BTCUSDT'},s=>s.analysis.books='invalid',s=>s.analysis.books=[null],s=>s.analysis.reports=[],s=>s.analysis.reports.BTCUSDT.candidates={},s=>s.analysis.reports.BTCUSDT.candidates=[null],s=>s.books[0].position='long'];
  for(const change of cases){const s=state();change(s);assert.equal(decisionView(s,T)[0].state,'unknown');}
  const s=state();s.profile='scalping-v1';s.analysis.reports.BTCUSDT.profile='scalping-v1';s.analysis.reports.BTCUSDT.candidates[0]={strategy:'cross',side:'long',checks:'invalid'};
  assert.equal(decisionView(s,T)[0].state,'blocked');
});
test('Dienstanzeige unterscheidet Anbieterpause und unbekannten Startstand',()=>{
  const s=state();s.retryUntil=T+2100;
  assert.equal(serviceView(s,T).label,'Anbieterpause');assert.match(serviceView(s,T).detail,/3 s/);
  assert.equal(serviceView(s,T).analysisFresh,false);
  delete s.retryUntil;s.running='true';
  assert.equal(serviceView(s,T).label,'Steuerzustand unbestätigt');
  delete s.health;
  assert.equal(serviceView(s,T).label,'Warte auf Bestätigung');
});

test('Teilweise oder profilfremde Marktanalyse behauptet keinen vollständig aktiven Stand',()=>{
  const s=state();assert.equal(serviceView(s,T).label,'Aktiv');
  for(const report of [undefined,{status:'unknown'},{status:'observed',profile:'scalping-v1',candidates:[]}]){
    s.analysis.reports.ETHUSDT=report;
    const view=serviceView(s,T);assert.equal(view.label,'Analyse teils unbestätigt');
    assert.equal(view.analysisFresh,true);assert.equal(view.analysisComplete,false);
  }
});
