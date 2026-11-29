import {test} from 'node:test';import assert from 'node:assert/strict';
import {qualityReport,tradeQuality,QUALITY} from './daytrading_quality.js';
import {simulate,COMPARISON} from './daytrading_vergleich.js';
import {start,open,close} from './daytrading_kern.js';
const T=Date.UTC(2026,0,1),bars=values=>values.map((c,i)=>[T+i*60000,c,c,c,c,1,T+i*60000+59999]);
const fixture=()=>{const rows=bars(Array.from({length:240},(_,i)=>100*1.001**Math.max(0,i-30)));return{BTCUSDT:rows,ETHUSDT:structuredClone(rows)};};
const end=markets=>markets.BTCUSDT.at(-1)[6]+1;
test('Drei spätere Testfenster nutzen Warmup nur aus der Vergangenheit und decken die Testhälfte genau ab',()=>{
 const m=fixture(),r=qualityReport(m,end(m));assert.equal(r.folds.length,6);assert.equal(r.results.length,8);
 for(const symbol of ['BTCUSDT','ETHUSDT']){const folds=r.folds.filter(f=>f.symbol===symbol);assert.equal(folds[0].testFrom,m[symbol][120][0]);
  for(let i=0;i<3;i++){assert.ok(folds[i].trainTo<folds[i].testFrom);if(i)assert.equal(folds[i].testFrom,folds[i-1].testTo+1);}
  assert.equal(folds.at(-1).testTo,m[symbol].at(-1)[6]);
 }
 assert.equal(r.independentForwardConfirmed,false);assert.ok(r.results.every(r=>!r.checks.enoughMinutes));
});
test('Geänderte Zukunft verändert keine vorherige Trainingsauswahl',()=>{
 const m=fixture(),r=qualityReport(m,end(m)),changed=structuredClone(m);
 for(const s of ['BTCUSDT','ETHUSDT'])for(let i=120;i<240;i++){const price=i%2?97:103;changed[s][i]=[m[s][i][0],price,price,price,price,1,m[s][i][6]];}
 const after=qualityReport(changed,end(changed));
 for(let i=0;i<2;i++){assert.notEqual(r.folds[i].selected,'cash');assert.equal(after.folds[i].selected,r.folds[i].selected);assert.deepEqual(after.folds[i].training,r.folds[i].training);}
 assert.notDeepEqual(after.folds[0].checks,r.folds[0].checks);
});
test('Ohne positiven Trainingsvorteil wird Nicht handeln gewählt, ohne künstliche Trades oder Gebühren',()=>{
 const rows=bars(Array(120).fill(100)),r=qualityReport({BTCUSDT:rows,ETHUSDT:rows},T+120*60000);
 assert.ok(r.folds.every(f=>f.selected==='cash'&&f.testCount===0&&f.testNet===0&&f.stressNet===0));
 assert.ok(r.results.every(r=>r.meanNet===null&&r.profitFactor===null&&r.status==='voraussetzungen-fehlen'));
});
test('Kostenstress simuliert andere Ausstiege statt nur pauschal Netto abzuziehen',()=>{
 const rows=bars([...Array(21).fill(100),102,100,100,100]);rows[22][2]=102.06;
 const base=simulate(rows,'cross'),stress=simulate(rows,'cross',COMPARISON.slippage+QUALITY.extraSlippagePerSide);
 assert.equal(base.journal[0].reason,'Ziel');assert.equal(stress.journal[0].reason,'Vergleichsende');assert.ok(base.net>0);assert.ok(stress.net<0);
 assert.throws(()=>simulate(rows,'cross',NaN));assert.throws(()=>simulate(rows,'cross',-.01));
});
test('Aggregierte Papierwerte stammen aus allen getrennten Testfenstern; Eingaben bleiben unverändert',()=>{
 const m=fixture(),before=JSON.stringify(m),r=qualityReport(m,end(m));
 for(const result of r.results){const parts=r.folds.filter(f=>f.symbol===result.symbol).map(f=>f.checks.find(c=>c.strategy===result.strategy));
  assert.equal(result.net,parts.reduce((s,p)=>s+p.base.net,0));assert.equal(result.stressNet,parts.reduce((s,p)=>s+p.stress.net,0));assert.equal(result.count,parts.reduce((s,p)=>s+p.base.count,0));
 }
 assert.equal(JSON.stringify(m),before);assert.deepEqual(qualityReport(m,end(m)),r);
});
test('Datenlücken, Zukunft und unterschiedliche Märkte werden nicht still ausgewertet',()=>{
 const m=fixture();assert.throws(()=>qualityReport(m,m.BTCUSDT.at(-1)[6]));
 const broken=structuredClone(m);broken.ETHUSDT[5][0]+=60000;assert.throws(()=>qualityReport(broken,end(m)));
 assert.throws(()=>qualityReport({BTCUSDT:m.BTCUSDT.slice(0,40),ETHUSDT:m.ETHUSDT.slice(0,40)},end(m)));
});
test('Live-Qualität zeigt tatsächliches Netto und festen Kostenstress ohne Kontoveränderung',()=>{
 const q={bid:99.99,ask:100.01,time:T};let s=open(start(),'long',100,1,2,q,T);s.position.symbol='BTCUSDT';s=close(s,{bid:102,ask:102.02,time:T},'Test',T);
 const before=JSON.stringify(s),r=tradeQuality(s.trades);assert.equal(r.count,1);assert.equal(r.net,s.trades[0].net);assert.equal(r.meanNet,r.net);assert.ok(r.stressNet<r.net);
 assert.equal(r.profitFactor,null);assert.equal(r.stressMode,'fixed-entry-exit-sensitivity');assert.equal(JSON.stringify(s),before);
});
test('Alte unvollständige Abschlüsse liefern unbekannten Stress, keine Nullannahme und keinen unendlichen Profitfaktor',()=>{
 const r=tradeQuality([{net:2},{net:-1}]);assert.equal(r.meanNet,.5);assert.equal(r.profitFactor,2);assert.equal(r.stressNet,null);assert.equal(r.stressCount,0);
 assert.equal(tradeQuality([]).meanNet,null);assert.equal(tradeQuality([{net:Number.MAX_VALUE},{net:-Number.MIN_VALUE}]).profitFactor,null);
 assert.throws(()=>tradeQuality([{net:Infinity}]));
});
