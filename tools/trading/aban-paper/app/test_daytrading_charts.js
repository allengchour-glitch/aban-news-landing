import {test} from 'node:test';
import assert from 'node:assert/strict';
import {marketModel} from './daytrading_charts.js';
const T=1800000000000;
const rows = Array.from({length:60},(_,i)=>{const t=T-(60-i)*60000,c=100+i*.1;return [t,c,c+.2,c-.2,c+.05,1,t+59999];});
test('Marktmodell nimmt nur abgeschlossene Kerzen und respektiert 30/60 Minuten',()=>{
  const original=JSON.stringify(rows), incomplete=[T,200,201,199,200,1,T+59999];
  const all=marketModel([...rows,incomplete],T),half=marketModel(rows,T,30);
  assert.equal(all.candles.length,60);assert.equal(half.candles.length,30);
  assert.equal(all.to,T-1);assert.equal(half.from,rows[30][0]);assert.ok(all.change>0);
  assert.equal(JSON.stringify(rows),original);
});
test('Kerzengeometrie erhält Richtung und Reihenfolge von Hoch, Körper und Tief',()=>{
  const m=marketModel(rows,T);
  for(const b of m.candles){assert.ok(b.highY<b.closeY);assert.ok(b.closeY<b.openY);assert.ok(b.openY<b.lowY);assert.ok(b.width>0);}
  assert.equal(m.ticks.length,3);
});
test('Flache und große endliche Kurse erzeugen endliche Koordinaten',()=>{
  for(const price of [100,Number.MAX_VALUE]){
    const flat=rows.map(r=>[r[0],price,price,price,price,1,r[6]]),m=marketModel(flat,T);
    assert.equal(m.change,0);
    for(const b of m.candles)assert.ok([b.x,b.openY,b.closeY,b.highY,b.lowY,b.width].every(Number.isFinite));
    for(const t of m.ticks)assert.ok(Number.isFinite(t.value));
  }
});
test('Ungültiges OHLC, unterbrochene Minuten oder zu wenige Daten werden abgelehnt',()=>{
  const bad=structuredClone(rows);bad[0][2]=1;assert.throws(()=>marketModel(bad,T));
  assert.throws(()=>marketModel(rows.filter((_,i)=>i!==2),T));
  assert.throws(()=>marketModel([rows[0]],T));assert.throws(()=>marketModel(rows,T,10));
});
