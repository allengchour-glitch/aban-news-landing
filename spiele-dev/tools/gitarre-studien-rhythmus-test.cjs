// node --test spiele-dev/tools/gitarre-studien-rhythmus-test.cjs
'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
globalThis.window=globalThis;
globalThis.document={currentScript:null};
for(const name of ['studien-plan','studien-percussion','studien-lieder','studien-begleitung',
  'studien-musik','beatcheck','studien-rhythmus'])require('../../gitarrenstudio-assets/'+name+'.js');
const P=StudienPlan,{auswerten,vorspiel,vorlage}=StudienRhythmus;
const nahe=(a,b)=>assert.ok(Math.abs(a-b)<1e-9,a+' ≠ '+b);
const messung=(def,bpm,zeiten)=>({...Beatcheck.evaluate(def.pattern,15/bpm,zeiten),bpm});

test('42 Varianten · alle Einzeltakte und Taktpaare stimmen mit TAB, Vorspiel und Beatcheck überein',()=>{
  let varianten=0;
  for(const basis of StudienPercussion)for(const lied of [null,...StudienLieder]){
    const u=lied?StudienMusik.arrangieren(basis,lied):basis;
    varianten++;
    const step=15/u.bpm;
    for(let j=0;j<u.takte.length;j++)for(const bars of j+1<u.takte.length?[[j],[j,j+1]]:[[j]]){
      const def=P.pruefung(u,bars);
      const vorbilder=vorlage(def,bars,u.bpm);
      const soll=P.ablauf(u,{bpm:u.bpm,takt:bars,klick:'aus'}).ereignisse;
      const zeiten=soll.map(x=>x.zeit);
      // Ein früher, ein später und ein fehlender Einsatz sowie ein Zusatz.
      const versuch=[zeiten[0]-.45*step,zeiten[1]+.35*step,...zeiten.slice(3),zeiten.at(-1)+.7*step];
      for(const hits of [zeiten,versuch]){
        const d=messung(def,u.bpm,hits),takte=auswerten(def,d,bars);
        assert.equal(takte.length,bars.length);
        const bilanz=P.taktBilanz(d,bars),wieder=[];
        for(const [n,t] of takte.entries()){
          const b=bilanz.takte[n];
          for(const k of ['bar','gesamt','genau','extra'])assert.equal(t[k],b[k]);
          assert.equal(t.bpm,u.bpm);
          assert.equal(t.exact,d.exact);
          if(bilanz.fokus?.bar===t.bar){
            assert.equal(t.fokus.i,bilanz.fokus.i);
            assert.equal(t.fokus.art,bilanz.fokus.grund);
          }
          const beispiel=vorspiel(t,false,false);
          assert.deepEqual(beispiel,vorspiel(vorbilder[n],false,false));
          assert.deepEqual(beispiel.folge,P.ablauf(u,{bpm:u.bpm,takt:t.bar,klick:'aus'}).ereignisse);
          assert.deepEqual(beispiel.klicks,[0,4,8,12].map(i=>step*i));
          nahe(beispiel.dauer,16*step);
          const eigen=vorspiel(t,true,false);
          if(hits===zeiten){
            assert.equal(t.fokus,null);
            assert.deepEqual(eigen,beispiel);
          }
          for(const e of eigen.folge)wieder.push(n*16*step+e.zeit-eigen.klicks[0]);
        }
        assert.equal(wieder.length,hits.length);
        wieder.sort((a,b)=>a-b).forEach((zeit,i)=>nahe(zeit,hits[i]));
      }
    }
  }
  assert.equal(varianten,42);
});

test('Vor dem Versuch enthält das Vorbild nur die tatsächlichen Takte, das Tempo und die Schläge',()=>{
  const bars=[0,1],def=P.pruefung(StudienPercussion[0],bars);
  const [a,b]=vorlage(def,bars,60);
  assert.deepEqual(a,{bar:0,bpm:60,ereignisse:[{i:0,schlag:'K'},{i:4,schlag:'K'},{i:8,schlag:'K'},{i:12,schlag:'N'}]});
  assert.equal(b.bar,1);
  const halb=vorspiel(b,false,true);
  assert.deepEqual(halb.klicks,[0,2,4,6]);
  assert.deepEqual(halb.folge[1],{zeit:1.5,schlag:'g',pegel:.49});
  assert.equal(halb.dauer,8);
});

test('Fehlende Schläge, die grösste Abweichung und Zusätze haben in dieser Reihenfolge Vorrang',()=>{
  const bars=[1],def=P.pruefung(StudienPercussion[0],bars);
  const d=messung(def,80,[]),a=d.exact;
  assert.equal(vorspiel(auswerten(def,d,bars)[0],true).folge.length,0);
  d.extra=[.55];
  const pruefe=werte=>{
    d.result.forEach((x,j)=>{x.delta=werte[j]});
    const vorher=structuredClone(d);
    const [t]=auswerten(def,d,bars);
    assert.deepEqual(d,vorher);
    return t;
  };
  const t=pruefe([a,-a,.09,-.10,null,0,null,0]);
  assert.deepEqual(t.fokus,{i:8,schlag:'K',art:'fehlt',delta:null});
  assert.equal(t.genau,4);
  assert.equal(t.extra,1);
  assert.deepEqual(pruefe([a,-a,.09,-.10,0,0,0,0]).fokus,{i:6,schlag:'g',art:'frueh',delta:-.10});
  assert.equal(pruefe([a,-a,.10,-.09,0,0,0,0]).fokus.art,'spaet');
  assert.equal(pruefe([a,-a,0,0,0,0,0,0]).fokus.art,'extra');
});

test('Frühe Eins, mehrere Zusätze in einer Zelle und die Taktgrenze bleiben auch in Zeitlupe hörbar',()=>{
  const bars=[8,9],def={...P.pruefung(StudienPercussion[0],[0,1]),firstBar:9};
  const step=15/120,d=messung(def,120,[-.08,2]);
  d.extra=[-.01,15.49*step,15.5*step,15.8*step,31.96*step];
  const [a,b]=auswerten(def,d,bars);
  assert.deepEqual([a.extra,b.extra],[2,3]);
  assert.deepEqual(b.ereignisse.filter(x=>x.art==='extra').map(x=>x.i),[0,0,15]);
  const vorher=structuredClone(b);
  for(const t of [a,b]){
    const normal=vorspiel(t,true),halb=vorspiel(t,true,true);
    assert.equal(normal.folge[0].zeit,0);
    assert.equal(halb.dauer,normal.dauer*2);
    assert.deepEqual(halb.klicks,normal.klicks.map(x=>x*2));
    assert.deepEqual(halb.folge,normal.folge.map(e=>({...e,zeit:e.zeit*2})));
    assert.deepEqual(normal.klicks,[0,.5,1,1.5].map(x=>x+normal.klicks[0]));
  }
  assert.equal(vorspiel(a,true).klicks[0],.08);
  const spiel=vorspiel(b,true);
  assert.equal(spiel.klicks[0],step/2);
  assert.deepEqual(spiel.folge.map(x=>x.schlag),['accent','accent','K','accent']);
  nahe(spiel.folge.at(-1).zeit-spiel.klicks[0],15.96*step);
  assert.deepEqual(b,vorher);
});

test('Falsche Taktwahl, Melodien und ungültige Zeitwerte gelangen nicht zum Audiogerät',()=>{
  const def=P.pruefung(StudienPercussion[0],[0]),d=messung(def,84,[]);
  for(const f of [{steps:8},{firstBar:4},{pattern:'0...............'}])
    assert.deepEqual(auswerten({...def,...f},d,[0]),[]);
  for(const fehler of [{exact:NaN},{bpm:0},{extra:[Infinity]},{result:[{index:0,delta:NaN}]},{result:[{index:17,delta:0}]}])
    assert.deepEqual(auswerten(def,{...d,...fehler},[0]),[]);
});

test('Sound.vorspiel liest die Schlagarten, Pegel und vier Zeitwerte für den Puls',async()=>{
  const starts=[];
  globalThis.SAITE={};
  globalThis.AudioContext=class {
    currentTime=0;
    state='running';
    createGain(){
      return {connect(){},gain:{setValueAtTime(){},linearRampToValueAtTime(wert){this.value=wert}}};
    }
    createWaveShaper(){return {connect(){}}}
    decodeAudioData(bytes,ok){ok({duration:.3})}
    createBufferSource(){
      return {playbackRate:{},connect(ziel){this.ziel=ziel},
        start(zeit){starts.push({zeit,pegel:this.ziel.gain.value})}};
    }
  };
  for(const name of ['klang','snapton','audio'])require('../../gitarrenstudio-assets/'+name+'.js');
  const def={pattern:'K.T.g.N.S.X.....',steps:16,firstBar:1};
  const d=messung(def,60,[0,.5,1,1.5,2,2.5,3.25]);
  const {folge,klicks}=vorspiel(auswerten(def,d,[0])[0],true);
  const ab=await Sound.vorspiel(folge,klicks,null,{etude:true});
  assert.deepEqual(starts,[...folge.map(e=>({zeit:ab+e.zeit,pegel:e.pegel})),
    ...klicks.map(t=>({zeit:ab+t,pegel:.42}))]);
});
