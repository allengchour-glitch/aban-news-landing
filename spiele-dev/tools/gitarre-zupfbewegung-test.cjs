// Die Bewegung zwischen den Anschlägen am 3D-Netz messen, in Zentimetern.
'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
globalThis.window=globalThis;
require('../../gitarrenstudio-assets/links.js');
require('../../gitarrenstudio-assets/rechts.js');

const hand=(folge,t)=>Rechts.etude(folge.map(([code,zeit])=>({
  finger:code[0],nr:Number(code[1]),alter:t-zeit
})));
const saiten=['p3','p4','p5','p6','i2','i3','i4','m2','m3','a1','a2'];
function kuppe(code){
  const haut=hand([[code,0]],0);
  const [{x,y,z}]=haut.kontakte;
  for(let j=0;j<haut.length;j+=3){
    if(haut[j]===x&&haut[j+1]===y&&haut[j+2]===z)return j;
  }
  assert.fail('Keine Kuppe im Hautnetz für '+code);
}

test('Jede Kuppe nähert sich einmal, zieht durch und hebt ohne erneutes Abtauchen ab',()=>{
  for(const code of saiten){
    const j=kuppe(code),pose=t=>hand([[code,0]],t);
    const ton=pose(0),richtung=code[0]==='p'?-1:1;
    let hoehe=Infinity;
    for(let ms=-250;ms<=0;ms+=10){
      const z=pose(ms/1000)[j+2];
      assert.ok(z<=hoehe+.002,code+' · Richtungswechsel vor Kontakt bei '+ms+' ms');
      hoehe=z;
    }
    assert.ok(richtung*(pose(.048)[j+1]-ton[j+1])>.14,code+' · Zugrichtung');
    for(let ms=135;ms<=370;ms+=10){
      assert.ok(pose(ms/1000)[j+2]>ton[j+2]+.44,code+' · Rückweg bei '+ms+' ms');
    }
  }
});

test('Der freie Ringfinger folgt dem Mittelfinger und trifft die e-Saite selbständig',()=>{
  const j=kuppe('a1'),m=hand([['m2',0]],.065),ruhe=Rechts.etude([]);
  const weg=m[j+1]-ruhe[j+1];
  assert.ok(weg>.05&&weg<.16,'Seitlicher Weg des Nachbarfingers '+weg);
  const gleichzeitig=hand([['m2',0],['a1',.065]],.065);
  const solo=hand([['a1',0]],0);
  assert.deepEqual(gleichzeitig.kontakte,solo.kontakte);
});

test('Bei 140 BPM bleiben die Kuppen beim Überspringen von Saiten frei',()=>{
  const dauer=15/140;
  for(const [a,b] of [['p3','p6'],['p6','p3'],['i4','i2'],['i2','i4'],['m3','m2'],['a2','a1']]){
    const folge=[[a,0],[b,dauer]];
    for(let ms=26;ms<=81;ms+=5){
      const v=hand(folge,ms/1000);
      for(let j=0;j<v.length;j+=3){
        if(v[j+2]>1.27)continue;
        const abstand=1.1-.4*v[j]/64.8,n=Math.round(v[j+1]/abstand+3.5);
        if(n<1||n>6)continue;
        const r=[0,.05,.056,.065,.072,.08,.085][n];
        const dist=Math.hypot(v[j+1]-(n-3.5)*abstand,v[j+2]-1.1)-r;
        assert.ok(dist>.07,a+' → '+b+' · Abstand bei '+ms+' ms '+dist);
      }
    }
  }
});
