import test from 'node:test';
import assert from 'node:assert/strict';
import {starten,ziele,sammeln,licht} from '../../js/versteck/lichtfest.mjs';
import {karte} from '../../js/versteck/runde.mjs';

test("Jede Staffel führt von außerhalb des Startbereichs durch alle sechs Viertel zum Tor",()=>{
  const feld=karte(6,11,true);
  for(let n=0;n<120;n++){
    const q=starten(()=>n/120);
    assert.ok(![2,3].includes(q.weg[0]));
    assert.equal(q.weg.at(-1),6);
    assert.deepEqual(q.weg.slice().sort(),[0,1,2,3,4,5,6]);
    for(const i of q.weg)assert.ok(feld.frei(...ziele[i].slice(0,2)));
  }
});
const stellen=(p,q)=>{[p.x,p.z]=ziele[q.weg[q.nr]]};
test("Zwei Freunde wechseln sich ab und nach dem letzten Stern bleibt die Zeit stehen",()=>{
  const q=starten(),a={id:'a',dabei:true,x:0,z:0},b={id:'b',dabei:true,x:0,z:0};
  for(let i=0;i<7;i++){
    const [aktiv,wartet]=i%2?[b,a]:[a,b];
    if(i){
      stellen(wartet,q);
      sammeln(q,[a,b],250);
      assert.equal(q.nr,i);
    }
    stellen(aktiv,q);sammeln(q,[a,b],250);
    assert.equal(q.nr,i+1);
  }
  sammeln(q,[a,b],250);
  assert.equal(q.zeit,3250);
  assert.deepEqual(q.beitrag,["a","b"]);
});
test("Wenn jemand geht, kann der andere die Staffel beenden",()=>{
  const q=starten(),a={id:"a",dabei:true},b={id:"b",dabei:false};
  for(let i=0;i<7;i++){
    stellen(a,q);stellen(b,q);sammeln(q,[b,a],80);
  }
  assert.equal(q.nr,7);
  assert.deepEqual(q.beitrag,["a"]);
});
test("Tag, Dämmerung und Nacht haben einen nahtlosen Übergang",()=>{
  assert.equal(licht(120),0);assert.equal(licht(240),1);
  assert.equal(licht(0,"Tag"),0);assert.equal(licht(120,"Nacht"),1);
  for(let t=1;t<=480;t++)assert.ok(Math.abs(licht(t)-licht(t-1))<.022);
});
