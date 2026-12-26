// Kuppen, Handballen und Daumen am tatsächlichen 3D-Netz vergleichen.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
globalThis.window = globalThis;
for(const name of ['links','rechts','fingersatz-schlag'])
  require('../../gitarrenstudio-assets/' + name + '.js');

function abstand(a,b){
  let quadrat=0;
  for(let j=0;j<a.length;j+=3){
    const x=a[j]-b[j], y=a[j+1]-b[j+1], z=a[j+2]-b[j+2];
    quadrat=Math.max(quadrat,x*x+y*y+z*z);
  }
  return Math.sqrt(quadrat);
}

test('Snare löst sich ohne abrupten Rückweg bei 108 BPM',()=>{
  // Viertel zum nächsten Kick bei Wellerman und engere Wechsel im Fill.
  for(const [ziel,schritte] of [['K',4],['K',1],['N',1],['T',1],['S',1],['g',2],['X',2]]){
    const dauer=schritte*15/108;
    let vorher=SatzSchlag('N',ziel,0,dauer,1.8).hand;
    for(let i=1;i<=30;i++){
      const zeit=.002*i;
      const jetzt=SatzSchlag('N',ziel,zeit,dauer-zeit,1.8).hand;
      // Höchstens 2,8 mm je 2 ms während des Abfederns.
      assert.ok(abstand(vorher,jetzt)<.28,'N → '+ziel+' bei '+i*2+' ms');
      vorher=jetzt;
    }
  }
});

test('Die Kontakte bleiben unabhängig vom vorigen Schlag und dem Folgeschlag',()=>{
  const tempo=140/60, dauer=15/140;
  for(const schlag of 'KTNgSX'){
    const kontakt=Rechts.pose(schlag,null,0,10,tempo);
    for(const anderer of 'KTNgSX'){
      const davor=SatzSchlag(anderer,schlag,dauer-1e-7,1e-7,tempo);
      const danach=SatzSchlag(schlag,anderer,0,dauer,tempo);
      assert.ok(abstand(kontakt,davor.hand)<.001,anderer+' → '+schlag);
      assert.ok(abstand(kontakt,danach.hand)<.001,schlag+' → '+anderer);
    }
  }
});

test('Der Saitenzug vor dem Snap behält die gemeinsame Zeit mit dem Ton',()=>{
  for(const bpm of [36,108,140]){
    const dauer=30/bpm, tempo=bpm/60;
    for(let i=0;i<=20;i++){
      const rest=dauer*(1-i/20), seit=dauer-rest;
      const {hand,snap}=SatzSchlag('N','X',seit,rest,tempo);
      assert.deepEqual(snap,Rechts.snap('N','X',seit,rest,tempo));
      if(i>=10)assert.equal(abstand(hand,Rechts.pose('N','X',seit,rest,tempo)),0);
    }
  }
});
