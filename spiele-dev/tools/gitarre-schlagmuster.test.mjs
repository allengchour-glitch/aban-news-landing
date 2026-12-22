// node --test spiele-dev/tools/gitarre-schlagmuster.test.mjs
import { readFileSync } from 'node:fs';
import { createContext, runInContext } from 'node:vm';
import assert from 'node:assert/strict';
import test from 'node:test';
const ordner=new URL('../../gitarrenstudio-assets/',import.meta.url);
const w={atob};w.window=w;createContext(w);
for(const f of ['links','rechts','schlagmuster'])runInContext(readFileSync(new URL(f+'.js',ordner),'utf8'),w);
const S=w.Schlagmuster,flach=x=>JSON.parse(JSON.stringify(x));
const C='x32010',G='320003',D='xx0232';

test('Jedes Muster hat acht Achtel, auf der Zählzeit ab, auf dem Und auf',()=>{
  for(const [name,m] of Object.entries(S.muster)){
    assert.match(m,/^D[DU.]{7}$/,name);
    [...m].forEach((z,i)=>assert.ok(z==='.'||(z==='D')===(i%2===0),name+' '+i));
  }
  assert.equal(S.zaehlzeit(0),'1');assert.equal(S.zaehlzeit(5),'3 und');
});

test('Abschlag von der tiefsten Saite des Griffs, Aufschlag nur auf den dünnen',()=>{
  assert.deepEqual(flach(S.griff(C,false)),[[5,3],[4,2],[3,0],[2,1],[1,0]]);
  assert.deepEqual(flach(S.griff(G,true)),[[1,3],[2,0],[3,0],[4,0]]);
  assert.deepEqual(flach(S.griff(D,true)),[[1,2],[2,3],[3,2],[4,0]]);
});

test('Zeiten und Zahl der Schläge stimmen über mehrere Takte',()=>{
  const n=S.noten([C,G],.5,'pop');
  assert.deepEqual(flach(n.map(x=>x.zeit)),[0,.5,.75,1.25,1.5,1.75,2,2.5,2.75,3.25,3.5,3.75]);
  assert.equal(S.noten([C,G],1,'achtel').length,16);
  assert.equal(S.noten([C],1,'zupfen').length,0);
  assert.ok(n.every(x=>x.pegel>0&&x.pegel<=1&&x.plektrum));
  assert.ok(n.filter(x=>x.auf).every(x=>x.pegel<.8));
});

test('Eine Saite klingt bis zum nächsten Anschlag, Bässe über den Aufschlag hinweg',()=>{
  const n=S.noten([C,G],1,'achtel');
  assert.equal(n[0].enden[5],1);      // Bass erst beim nächsten Abschlag
  assert.equal(n[0].enden[1],.5);     // hohe e schon beim Aufschlag
  assert.equal(n[7].enden[1],4);      // Griffwechsel beendet alles
  assert.equal(n[6].enden[5],4);
  assert.equal(n[15].enden[1],8);     // am Ende der Folge
  assert.equal(S.noten([C],1,'schlag')[0].enden[5],2.7);
  for(const x of n)assert.equal(x.bis,Math.max(...Object.values(x.enden)));
});

test('Beim Griffwechsel verstummen auch Saiten, die der neue Griff nicht spielt',()=>{
  const n=S.noten([C,D],1,'viertel');
  assert.equal(n[3].enden[5],4);
  // Bei schnellem Tempo endet der einzelne Schlag vor der Anzeigegrenze.
  const s=S.noten([C],.2,'schlag');
  assert.equal(S.klang(s,.5).length,5);
  assert.equal(S.klang(s,.6).length,0);
});

test('Sichtbar klingende Saiten folgen Durchgang und Ende',()=>{
  const n=S.noten([C,G],1,'achtel');
  assert.deepEqual(flach(S.klang(n,.02).map(k=>k.nr)),[5,4]);
  const auf=flach(S.klang(n,.6));
  assert.deepEqual(auf.map(k=>k.nr).sort(),[1,2,3,4,5]);
  assert.ok(Math.abs(auf.find(k=>k.nr===1).alter-.1)<1e-9);
  assert.ok(Math.abs(auf.find(k=>k.nr===5).alter-.6)<1e-9);
  assert.ok(S.klang(n,4.2).every(k=>+G[6-k.nr]===k.bund));
});

test('Die Plektrumspitze trifft auch im schnellsten Muster jede Saite',()=>{
  const n=S.noten([C,G],60/112,'achtel');
  for(let i=0;i<n.length-1;i++){
    const luecke=n[i+1].zeit-n[i].zeit;
    n[i].griff.forEach(([nr],j)=>{
      const [x,y,z]=w.Rechts.plektrum(n[i].strich,n[i+1].strich,j*.015,luecke-j*.015).plektrum.spitze;
      assert.ok(Math.abs(y-(nr-3.5)*(1.10-.40*x/64.8))<.03&&z<1.1,`Schlag ${i}, Saite ${nr}`);
    });
  }
});

test('Trainer kennt genau die Muster, die im Menü stehen',()=>{
  const html=readFileSync(new URL('../gitarrenstudio.html',ordner),'utf8');
  const wahl=html.match(/<select id="gArt"[\s\S]*?<\/select>/)[0];
  const werte=[...wahl.matchAll(/value="(\w+)"/g)].map(m=>m[1]);
  assert.deepEqual(werte,['zupfen','plektrum',...Object.keys(S.muster),'lupe']);
  assert.ok(html.indexOf('schlagmuster.js')<html.indexOf('assets/grifftrainer.js'));
});
