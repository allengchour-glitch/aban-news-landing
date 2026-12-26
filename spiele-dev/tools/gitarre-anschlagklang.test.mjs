// node --test spiele-dev/tools/gitarre-anschlagklang.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createContext,runInContext} from 'node:vm';

// Der echte Ablauf startet mit einer stummen Audiouhr. Das erste Byte
// der Testaufnahme bezeichnet den MIDI-Ton bzw. den Korpusschlag.
function studio(){
  const toene=[];
  const aufnahme=id=>'data:audio/wav;base64,'+btoa(String.fromCharCode(id));
  class AudioContext{
    state='running'; currentTime=0;
    createWaveShaper(){return {connect(){}}}
    createGain(){return {connect(){},disconnect(){},gain:{
      setValueAtTime(){},linearRampToValueAtTime(){},cancelScheduledValues(){}}}}
    decodeAudioData(data,ok){ok({ton:new Uint8Array(data)[0],duration:3.2})}
    createBufferSource(){return {connect(){},playbackRate:{},
      start(t){this.an=t;toene.push(this)},stop(t){this.aus=t}}}
  }
  const w=createContext({AudioContext,atob,clearTimeout(){},setTimeout(){},
    AKUSTIK:Object.fromEntries(Array.from({length:30},(_,i)=>[40+i,aufnahme(40+i)])),
    KLANG:Object.fromEntries(['click','accent','g','N','K','S'].map(k=>[k,aufnahme(0)]))});
  w.window=w;
  for(const f of ['kurs','meister','saitenanzeige','links','audio']){
    runInContext(readFileSync(new URL('../../gitarrenstudio-assets/'+f+'.js',import.meta.url),'utf8'),w);
  }
  return {w,toene};
}
const nahe=(ist,soll)=>assert.ok(Math.abs(ist-soll)<1e-8,ist+' statt '+soll);

test('Profi 6 trifft die vier Abschläge im Abstand der Daumenkontakte',async()=>{
  const {w,toene}=studio(),l=w.MEISTER.find(l=>l.slug==='profi-6');
  await w.Sound.start({pattern:l.a+l.b,bpm:l.bpm,steps:16});
  const saiten=toene.filter(t=>t.buffer.ton),anfang=saiten[0].an,schritt=15/l.bpm;
  const em=[52,55,59,64],am=[45,52,57,60,64],d=[50,57,62,66];
  assert.deepEqual(saiten.map(t=>t.buffer.ton),[...em,...am,...d,...em]);
  let i=0;
  for(const [slot,griff] of [[0,em],[10,am],[16,d],[25,em]]){
    griff.forEach((_,j)=>nahe(saiten[i++].an,anfang+slot*schritt+j*.015));
  }
  // Kick stoppt Em. Beim Abheben von Am nach D lösen sich alle drei
  // greifenden Finger einzeln. Das offene A endet genau mit dem D-Bass.
  for(const t of saiten.slice(0,4))nahe(t.aus,anfang+6*schritt+.022);
  const ziel=saiten[9].an;
  nahe(saiten[4].aus,ziel);
  const ende=saiten.slice(5,8).map(t=>t.aus-ziel);
  assert.ok(ende.every(t=>t<-.2&&t>-.29));
  assert.equal(new Set(ende).size,3);
  assert.ok(saiten[8].aus<ziel&&saiten[8].aus>ziel-.05);
  assert.equal(saiten.at(-1).aus,undefined);
});

test('E-Moll lässt das offene e bis zum Daumen klingen, A-Moll dämpft bei Em die fünfte Saite',async()=>{
  const {w,toene}=studio();
  await w.Sound.start({pattern:'E.A.E...',bpm:80,steps:8});
  nahe(toene[3].aus,toene[8].an+.022);
  assert.ok(toene[4].aus<toene[9].an);
  assert.ok(toene[4].aus>toene[9].an-.1);
});

test('Das Lösen steht fest, bevor der Folgetakt in die Audioplanung kommt',async()=>{
  const {w,toene}=studio();
  await w.Sound.start({pattern:'......A.D.......',bpm:30,steps:16,rounds:Infinity});
  assert.equal(toene.length,5);
  nahe(toene[0].aus,toene[0].an+1);
  assert.ok(toene[1].aus<toene[0].an+.8);
  w.Sound.stop();
  assert.ok(toene.every(t=>t.aus===0));
});
