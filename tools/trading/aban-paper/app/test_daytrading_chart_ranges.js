import {test} from 'node:test';
import assert from 'node:assert/strict';
import {marketModel, chartRange, chartTime, ChartHistory} from './daytrading_charts.js';

const T=1800000000000;
function rowsFor(key,count=chartRange(key).count,price=100) {
  const {step}=chartRange(key),end=Math.floor(T/step)*step;
  return Array.from({length:count},(_,i)=>{const t=end-(count-i)*step,c=price+i*.1;return[t,c,c+.2,c-.2,c+.05,1,t+step-1];});
}
const settle=()=>new Promise(resolve=>setImmediate(resolve));

test('Zeiträume bis 365 Tage liefern echte separate Intervalle und endliche Geometrie',()=>{
  for(const key of ['1d','1w','1mo','3mo','1y']) {
    const spec=chartRange(key),rows=rowsFor(key),before=JSON.stringify(rows),m=marketModel(rows,T,key);
    assert.equal(m.candles.length,spec.count);assert.equal(m.to-m.from+1,spec.count*spec.step);
    assert.ok(m.candles.every(b=>[b.openY,b.closeY,b.highY,b.lowY,b.width].every(Number.isFinite)));
    assert.equal(JSON.stringify(rows),before);
    assert.throws(()=>marketModel(rows,T,'60'),'Lange Intervalle sind keine Signalkerzen');
  }
  assert.throws(()=>chartRange('__proto__'));assert.throws(()=>chartRange('2y'));
});

test('Jahresachse und Auskunft enthalten Datum, laufende Tageskerze bleibt draußen',()=>{
  const rows=rowsFor('1y'),step=chartRange('1y').step,begin=Math.floor(T/step)*step;
  const m=marketModel([...rows,[begin,100,101,99,100,1,begin+step-1]],T,'1y');
  assert.equal(m.candles.length,365);assert.ok(m.to<T);
  assert.match(chartTime(m.from,'1y'),/\d{2}\.\d{2}\.\d{4}/);
  assert.match(chartTime(m.to,'1y',true),/\d{2}:\d{2}/);
});

test('Fehlende, boolesche und nicht endliche Tageswerte sowie Lücken werden abgewiesen',()=>{
  for(const value of [null,false,true,'',NaN,Infinity]) {
    for(const column of [0,1,2,3,4,6]) {
      const rows=rowsFor('1y');rows[10][column]=value;
      assert.throws(()=>marketModel(rows,T,'1y'),String(value)+' Spalte '+column);
    }
  }
  const rows=rowsFor('1y');rows.splice(10,1);assert.throws(()=>marketModel(rows,T,'1y'));
});

test('Minutenansicht erzeugt keine Zusatzabfrage; zwei Märkte begrenzen parallele Historie',async()=>{
  const requests=[],finish=[];
  const h=new ChartHistory({clock:()=>T,loader:path=>{requests.push(path);return new Promise(resolve=>finish.push(resolve));}});
  h.refresh('BTCUSDT');h.select('30');h.refresh('ETHUSDT');await settle();assert.equal(requests.length,0);
  h.select('1y');for(let i=0;i<10;i++){h.refresh('BTCUSDT');h.refresh('ETHUSDT');}
  await settle();assert.equal(requests.length,2);assert.ok(requests.every(path=>path.includes('interval=1d&limit=366')));
  finish.forEach(resolve=>resolve(rowsFor('1y')));await settle();
  assert.equal(h.read('BTCUSDT').status,'ok');h.refresh('BTCUSDT');await settle();assert.equal(requests.length,2);
});

test('Späte Jahresantwort ersetzt weder neue Auswahl noch deren Daten',async()=>{
  const requests=[],finish=[],visible=[];
  const h=new ChartHistory({clock:()=>T,loader:path=>{requests.push(path);return new Promise(resolve=>finish.push(resolve));},
    onChange:(symbol,key)=>{if(h.selection===key)visible.push({key,entry:h.read(symbol,key)});}});
  h.select('1y');h.refresh('BTCUSDT');await settle();
  h.select('1mo');h.refresh('BTCUSDT');h.select('1w');h.refresh('BTCUSDT');await settle();
  assert.equal(requests.length,1);finish.shift()(rowsFor('1y'));await settle();
  assert.equal(h.selection,'1w');assert.equal(requests.length,2);assert.match(requests[1],/interval=1h&limit=169/);
  assert.equal(h.read('BTCUSDT','1mo'),undefined);assert.equal(h.read('BTCUSDT','1w').rows,null);
  finish.shift()(rowsFor('1w'));await settle();assert.equal(h.read('BTCUSDT').status,'ok');
  assert.equal(visible.at(-1).key,'1w');assert.equal(visible.at(-1).entry.rows.length,168);
});

test('Globale Anbieterwartefrist verhindert auch nach Auswahlwechsel weitere Abfragen',async()=>{
  let now=T,allowed=true,calls=0;
  const h=new ChartHistory({clock:()=>now,allowed:()=>allowed,loader:()=>{calls++;allowed=false;throw Error('HTTP 429');}});
  h.select('1y');h.refresh('BTCUSDT');await settle();
  assert.equal(h.read('BTCUSDT').status,'error');assert.equal(h.read('BTCUSDT').rows,null);
  for(const range of ['1mo','1w','1d','3mo']){h.select(range);h.refresh('BTCUSDT');h.refresh('ETHUSDT');}
  now+=300000;h.refresh('ETHUSDT');await settle();assert.equal(calls,1);
});

test('Fehler behalten alte Historie als unbestätigt und vermeiden sofortige Wiederholungen',async()=>{
  let now=T,calls=0;
  const h=new ChartHistory({clock:()=>now,loader:()=>{calls++;return calls===1?rowsFor('1y'):Promise.reject(Error('offline'));}});
  h.select('1y');h.refresh('BTCUSDT');await settle();const before=h.read('BTCUSDT').rows;
  now+=61000;h.refresh('BTCUSDT');await settle();const entry=h.read('BTCUSDT');
  assert.equal(entry.rows,before);assert.equal(entry.status,'error');assert.equal(entry.fetchedAt,T);
  h.refresh('BTCUSDT');await settle();assert.equal(calls,2);
});
