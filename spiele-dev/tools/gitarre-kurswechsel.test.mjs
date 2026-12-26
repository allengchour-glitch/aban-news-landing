import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInContext,createContext} from 'node:vm';

// Die Lektion, die Zeitleiste und die Gelenkbahnen sind echt. Die
// Zeichenfläche zeichnet nur die übergebenen Kontaktwerte auf.
function studio(){
  const knopf=()=>({classList:{add(){},remove(){},contains(){}},addEventListener(){},setAttribute(){},
    focus(){},scrollIntoView(){},querySelector:knopf,closest:knopf,querySelectorAll:()=>[],
    dataset:{},lastElementChild:{},hidden:true});
  const el={},bild={},w=createContext({document:{
    getElementById:id=>el[id]??=knopf(),querySelectorAll:()=>[],addEventListener(){}},
    atob,performance,matchMedia:()=>({matches:false}),cancelAnimationFrame(){},
    clearTimeout(){},addEventListener(){},requestAnimationFrame(){}});
  w.window=w;
  function lade(name){
    const datei=new URL('../../gitarrenstudio-assets/'+name+'.js',import.meta.url);
    runInContext(readFileSync(datei,'utf8'),w,{filename:name+'.js'});
  }
  for(const m of ['kurs','meister','percussion','reise','kurswechsel','links','rechts','saitenanzeige','audio'])lade(m);
  w.Saitenanzeige=()=>({zeige(k){bild.meldung=k},aus(){bild.meldung=null},
    zeigePunkte(view,hit,still,stumm,wechsel,tippen){Object.assign(bild,{hit,tippen})}});
  w.Nah={create:()=>({draw(view,r,l,pose){bild.klang=pose.klang}})};
  w.Sound={...w.Sound,paused:()=>true,bewegungszeit:()=>0,audible:()=>0,
    async tone(k,bund,an){bild.ton=[k,bund];an(0)},async pad(){},stop(){bild.ton=null},
    async start(p){bild.transport=p}};
  lade('bewegung');
  let bpm;
  const kw=w.Kurswechsel.init({bpm:()=>bpm,sign:k=>k,names:{},beginnen(){},markieren(){}});
  function laden(l,i){
    const pattern=l.a+l.b,steps=l.a.length;
    bpm=l.bpm;
    kw.schliessen();
    w.Handbild.reset(pattern,bpm,steps,true);
    w.Handbild.closeView();
    kw.planen(pattern,steps,'ab',true);
    assert.equal(kw.oeffnen(i,false),true);
  }
  return {w,kw,bild,el,laden};
}
test('Wechsel über den Taktstrich behält Position, Beat und Abstand',()=>{
  const {w,kw,bild,el,laden}=studio();
  laden(w.MEISTER[5],1);
  assert.equal(el.kwUhr.value,'Takt 1 · 3 &');
  el.kwZuGriff.onclick();
  assert.equal(el.kwUhr.value,'Takt 2 · 1');
  kw.befehl('umgreifen');
  assert.ok(Math.abs(bild.hit.mix-.5)<1e-6);
  el.kwLos.onclick();
  const t=bild.transport;
  assert.equal(t.offset,10);
  assert.equal(t.pattern.slice(0,7),'A.N.g.D');
  el.kwBeat.onclick();
  assert.equal(bild.transport.pattern.slice(0,7),'A.....D');
  assert.equal(bild.transport.bpm,51);
  kw.schliessen();
  bild.transport.onDone();
  assert.equal(el.kurswechsel.hidden,true);
});
test('Beim Einzelton stimmen Saite, Schwingung, Bund und Finger überein',()=>{
  const {w,kw,bild,el,laden}=studio();
  laden(w.MEISTER[5],0);
  for(const [nr,bund] of [[5,2],[2,1]]){
    if(nr===2){el.kwZuGriff.onclick();kw.befehl('halbes tempo');kw.befehl('','schneller')}
    bild.tippen(nr);
    assert.deepEqual(bild.ton,['n'+nr,bund]);
    assert.equal(bild.meldung,w.Links.einzel(nr,bund));
    assert.equal(bild.klang.length,1);
    assert.equal(bild.klang[0].nr,nr);
    assert.equal(bild.klang[0].bund,bund);
    el.kwZeit.valueAsNumber=30;
    el.kwZeit.oninput();
    assert.equal(bild.ton,null);
  }
});
test('Ausgangsgriff und Mitte der Solobewegung in allen Kursen',()=>{
  const {w,kw,bild,el,laden}=studio();
  let solos=0,paare=0;
  for(const l of [...w.KURS,...w.MEISTER,...w.PERCUSSION,...w.REISE]){
    const pattern=l.a+l.b,steps=l.a.length;
    const interval=240/(.75*l.bpm*steps);
    for(const [i,paar] of w.Kurswechsel.paare(pattern).entries()){
      kw.schliessen();
      w.Handbild.reset(pattern,l.bpm,steps,true);
      w.Handbild.closeView();
      w.Handbild.run(pattern,l.bpm*.75,{interval,steps,start:0,now:()=>paar.von.i*interval,standbild:true},1);
      const haltung=()=>bild.hit.mix===1?bild.hit.to:bild.hit.from;
      const soll=haltung();
      laden(l,i);
      assert.equal(haltung(),soll,l.title+' '+paar.teil);
      paare++;
      if(l.solo){
        el.kwWeg.onclick();
        assert.ok(Math.abs(bild.hit.mix-.5)<1e-6,l.title+' '+paar.teil);
        solos++;
      }
    }
  }
  assert.ok(paare>600&&solos>150);
});
