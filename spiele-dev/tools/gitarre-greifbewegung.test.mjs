// node --test spiele-dev/tools/gitarre-greifbewegung.test.mjs
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
import assert from 'node:assert/strict';
import test from 'node:test';

const w={atob};
w.window=w;
for(const modul of ['saitenanzeige','links']){
  const url=new URL('../../gitarrenstudio-assets/'+modul+'.js',import.meta.url);
  runInNewContext(readFileSync(url,'utf8'),w,{filename:modul+'.js'});
}
const {pose,kontakt}=w.Links,{griffe,punkt}=w.Griffziele;
// Geometrie aus nah.js in cm. Negative Werte bedeuten Saitendruck.
function abstand(netz,ziel){
  const nr=ziel[1],radius=[0,.05,.056,.065,.072,.08,.085][nr];
  const [x,y,z]=punkt(netz,ziel);
  return Math.hypot(y-(nr-3.5)*(1.1-.4*x/64.8),z-1.1)-radius;
}

test('Profi 6 hält den freien Zeigefinger über H und setzt ihn bei Am direkt auf',()=>{
  const h=griffe.A[0];
  let vorher=abstand(pose('E','E',1),h);
  assert.ok(vorher>.2&&vorher<.5);
  for(let i=1;i<=40;i++){
    const weg=abstand(pose('E','A',i/40),h);
    assert.ok(weg<=vorher+.005);
    vorher=weg;
  }
  assert.ok(vorher<0);
  assert.equal(kontakt('E','M',2),undefined);
  assert.equal(kontakt('E','A',7),undefined);
});

test('Bei allen offenen Griffwechseln passen Saitendruck, Freigabe und Aufsetzen zur Tonspur',()=>{
  const formen=['E','A','D','C','G','EDur','ADur'];
  // Toleranz im Modell von 2 ms bei einem 290-ms-Wechsel.
  const rand=2/290;
  for(const von of formen)for(const zu of formen){
    const mitte=pose(von,zu,.5);
    for(let nr=1;nr<=6;nr++){
      const alt=griffe[von].find(p=>p[1]===nr),neu=griffe[zu].find(p=>p[1]===nr);
      const [ab,an]=kontakt(von,zu,nr);
      const label=von+' → '+zu+' Saite '+nr;
      if(alt&&neu&&alt[0]===neu[0]&&alt[2]===neu[2]){
        assert.deepEqual([ab,an],[1,0],label);
        assert.deepEqual(punkt(mitte,alt),punkt(pose(von,von,1),alt),label);
        continue;
      }
      if(!alt)assert.equal(ab,0,label);
      if(!neu)assert.equal(an,1,label);
      for(const [ziel,t,richtung] of [[alt,ab,1],[neu,an,-1]]){
        if(!ziel)continue;
        assert.ok(abstand(mitte,ziel)>.12,label);
        assert.ok(abstand(pose(von,zu,t-rand*richtung),ziel)<0,label);
        assert.ok(abstand(pose(von,zu,t+rand*richtung),ziel)>0,label);
      }
    }
  }
});
