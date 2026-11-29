import {test} from 'node:test';
import assert from 'node:assert/strict';
import {scalpPlan,scalpRadar,SCALPING,scalpingPolicy} from './daytrading_scalping.js';
const T=1800000000000,q={bid:102,ask:102.001,time:T,bookRequestedAt:T};
function bars({volume=2,range=.3,cross=true}={}) {return Array.from({length:25},(_,i)=>{
  const c=cross&&i===24?102:100,t=T-(25-i)*60000;
  return[t,c,c+range,c-range,c,i===24?volume:1,t+59999];
});}
test('Langes und kurzes Setup rechnen Gebühren und beidseitige Slippage am festen Preisziel',()=>{
  for(const side of ['long','short']){
    const r=scalpPlan(side,{bid:100,ask:100},.6),d=side==='long'?1:-1;
    const qty=100/r.entry,expected=(r.target-r.entry)*qty*d-(100+r.target*qty)*.0005;
    assert.ok(Math.abs(r.reward-expected)<1e-10);
    assert.ok(r.stressReward<r.reward);assert.ok(r.stressRisk>r.risk);
    assert.ok(r.stressRewardRisk<r.netRewardRisk);
    assert.ok(r.risk>0);assert.equal(r.stopPct,.75);assert.equal(r.maxMinutes,5);
  }
});
test('Kostenfilter bleibt erfüllbar, gibt aber auch dann nur Forschungsstatus zurück',()=>{
  const rows=bars(),before=JSON.stringify(rows),r=scalpRadar(rows,q,T);
  assert.equal(r.status,'observed');assert.ok(r.checks.every(g=>g.passed));
  assert.ok(r.candidates.some(c=>c.status==='research-only'));
  assert.equal(r.observationOnly,true);assert.equal(r.independentForwardConfirmed,false);
  assert.equal(JSON.stringify(rows),before);
});
test('Breiter Spread, dünnes Volumen und schwaches Verhältnis von Bewegung zu Kosten sperren',()=>{
  const wide=scalpRadar(bars(),{...q,ask:103},T);
  assert.equal(wide.checks.find(g=>g.id==='spread').passed,false);
  const thin=scalpRadar(bars({volume:.1}),q,T);
  assert.equal(thin.checks.find(g=>g.id==='volume').passed,false);
  const quiet=scalpRadar(bars({range:.001,cross:false}),q,T);
  assert.equal(quiet.checks.find(g=>g.id==='cost-atr').passed,false);
  assert.ok(wide.candidates.filter(c=>c.side).every(c=>c.status==='blocked'));
});
test('Alte Quotes, Offline, Lücken und fehlende Volumenbasis ergeben unbekannt',()=>{
  assert.equal(scalpRadar(bars(),{...q,bookRequestedAt:T-11000},T).status,'unknown');
  assert.equal(scalpRadar(bars(),q,T,false).status,'unknown');
  assert.equal(scalpRadar(bars().filter((_,i)=>i!==8),q,T).status,'unknown');
  const zero=bars().map(r=>[...r.slice(0,5),0,r[6]]);
  assert.equal(scalpRadar(zero,q,T).status,'unknown');
});
test('Kurs vor Signalabschluss ist kein kausales Setup; unvollständige Kerze wird ignoriert',()=>{
  const a=scalpRadar(bars(),{...q,bookRequestedAt:T-2},T);
  assert.equal(a.checks.find(g=>g.id==='causal').passed,false);
  const future=[T,1,2,1,2,1000,T+59999],b=scalpRadar([...bars(),future],q,T);
  assert.deepEqual(b,scalpRadar(bars(),q,T));
});
test('Enger Stop hat kein automatisch gutes Netto-CRV; ungültige und überlaufende Zahlen abweisen',()=>{
  const r=scalpPlan('long',{bid:100,ask:100},.001);
  assert.equal(r.stopPct,SCALPING.minStopPct);assert.ok(r.stressRewardRisk<SCALPING.minNetRewardRisk);
  assert.throws(()=>scalpPlan('long',q,0));assert.throws(()=>scalpPlan('unknown',q,.5));
  assert.throws(()=>scalpPlan('long',{bid:Number.MAX_VALUE,ask:Number.MAX_VALUE},1));
});

test('Aggressives Profil lässt weniger Volumen und größeren Spread zu, strenges Profil bleibt gleich',()=>{
 for(const [rows,quote]of[[bars({volume:.85}),q],[bars(),{...q,ask:102.04}]]){
  const strict=scalpRadar(rows,quote,T),aggressive=scalpRadar(rows,quote,T,true,'scalping-aggressiv-v1');
  assert.ok(strict.candidates.filter(c=>c.side).every(c=>c.status==='blocked'));
  assert.ok(aggressive.candidates.some(c=>c.status==='research-only'));
  assert.equal(aggressive.policy.maxMinutes,3);assert.equal(strict.policy.maxMinutes,5);
  assert.equal(aggressive.independentForwardConfirmed,false);
 }
 assert.throws(()=>scalpingPolicy('unlimited'));assert.ok(Object.isFrozen(scalpingPolicy('scalping-aggressiv-v1')));
});
test('Aggressives Profil akzeptiert weiterhin keine alten Kurse oder extremen Spreads',()=>{
 assert.equal(scalpRadar(bars(),{...q,time:T-11000},T,true,'scalping-aggressiv-v1').status,'unknown');
 const r=scalpRadar(bars(),{...q,ask:104},T,true,'scalping-aggressiv-v1');
 assert.ok(r.candidates.filter(c=>c.side).every(c=>c.status==='blocked'));
 assert.equal(r.policy.amount,100);
});

test('Dreifacher Einsatz skaliert Gewinn, Verlust und Stresskosten gleich, nicht die Setupqualität',()=>{
 for(const side of ['long','short']){
  const a=scalpPlan(side,q,.6,'scalping-aggressiv-v1'),b=scalpPlan(side,q,.6,'scalping-risiko-v1');
  for(const key of ['reward','risk','stressReward','stressRisk'])assert.ok(Math.abs(b[key]-a[key]*3)<1e-9);
  for(const key of ['entry','stop','target','netRewardRisk','stressRewardRisk'])assert.ok(Math.abs(b[key]-a[key])<1e-9);
 }
 const a=scalpRadar(bars(),q,T,true,'scalping-aggressiv-v1'),b=scalpRadar(bars(),q,T,true,'scalping-risiko-v1');
 assert.equal(b.metrics.costAtrRatio,a.metrics.costAtrRatio);
 assert.ok(Math.abs(b.metrics.tradeStressCost-a.metrics.tradeStressCost*3)<1e-10);
 assert.deepEqual(b.candidates.map(c=>c.status),a.candidates.map(c=>c.status));
 assert.equal(b.policy.amount,300);assert.equal(b.independentForwardConfirmed,false);
});
