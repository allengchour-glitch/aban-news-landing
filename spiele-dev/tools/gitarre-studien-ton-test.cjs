// node --test spiele-dev/tools/gitarre-studien-ton-test.cjs
'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
globalThis.window=globalThis;
for(const name of ['studien-plan','studien-finger','studien-solo','studien-harmonie',
  'studien-percussion','fingersatz-finger','fingersatz-solo','fingersatz-harmonie',
  'studien-3d','studien-lieder','studien-begleitung','studien-musik','studien-ton']){
  require('../../gitarrenstudio-assets/'+name+'.js');
}
const {folge,name,pruefer}=StudienTon;
const hz=midi=>440*2**((midi-69)/12);
const vier=(p,ton,ziel,t=0)=>[0,40,80,120].map(dt=>p.hoere(hz(ton),ziel,t+dt).status);

test('Alle Etüden und Liedstimmen folgen den TAB-Tönen mit ihren Fingersätzen',()=>{
  const alle=[...StudienFinger,...StudienSolo,...StudienHarmonie,...StudienPercussion];
  for(const basis of alle)for(const lied of [null,...StudienLieder]){
    const u=lied?StudienMusik.arrangieren(basis,lied):basis;
    const soll=StudienHand.planen(u,StudienPlan.ablauf(u,{bpm:u.bpm})).noten
      .filter(n=>n.nr).sort((a,b)=>a.zeit-b.zeit||b.nr-a.nr);
    const ist=folge(u);
    assert.equal(ist.length,soll.length,u.id);
    for(const [j,n] of ist.entries()){
      for(const k of ['bar','i','nr','bund','d','finger'])assert.equal(n[k],soll[j][k],u.id+' '+k);
      assert.equal(n.midi,[0,64,59,55,50,45,40][n.nr]+n.bund);
      assert.equal(name(n.midi).slice(0,-1),StudienPlan.ton(n.nr,n.bund));
    }
  }
});

test('Ein Griff im zweiten Takt beginnt auf der tiefsten gespielten Saite',()=>{
  const u={id:'beispiel',takte:[{}, {noten:[[9,'112 20 60']],satz:['4a0i0p']}]};
  assert.deepEqual(folge(u,[1]).map(n=>[n.bar,n.i,n.nr,n.bund,n.finger,name(n.midi)]),[
    [1,9,6,0,'p','E2'],[1,9,2,0,'i','H3'],[1,9,1,12,'a','E5']
  ]);
  assert.equal(name(58),'B3');
  assert.equal(name(null),'–');
});

test('Eine gehaltene Note zählt einmal, auch bei kurzem Signalausfall',()=>{
  const p=pruefer();
  assert.deepEqual(vier(p,40,40),['hoert','hoert','hoert','passt']);
  assert.equal(p.hoere(0,40,160).status,'still');
  assert.deepEqual(vier(p,40,40,200),Array(4).fill('daempfen'));
  p.hoere(0,40,360);p.hoere(0,40,400);
  assert.equal(vier(p,40,40,440).at(-1),'passt');
  assert.equal(vier(p,41,41,600).at(-1),'passt');
  p.reset();
  assert.equal(vier(p,41,41).at(-1),'passt');
});

test('Stimmabweichungen und Oktavfehler bleiben sichtbar, ohne weiterzuschalten',()=>{
  for(const cents of [-1200,-30,-25,0,25,30,100,1200]){
    const p=pruefer(),ton=60+cents/100;
    for(const t of [0,40,80])assert.equal(p.hoere(hz(ton),60,t).status,'hoert');
    assert.deepEqual(p.hoere(hz(ton),60,120),{
      status:Math.abs(cents)<=25?'passt':'falsch',midi:Math.round(ton),cent:cents
    });
  }
});

test('Wackler, fehlende Zeit und Pausen ergeben keinen Treffer',()=>{
  const p=pruefer();
  for(const t of [0,10,20,30,30,30,240,250,NaN,255])assert.notEqual(p.hoere(440,69,t).status,'passt');
  for(const [j,ton] of [0,-1,NaN,Infinity].entries())assert.deepEqual(p.hoere(ton,69,300+j*20),{status:'still',midi:null,cent:0});
  assert.ok([68,69,70,69].every((ton,j)=>p.hoere(hz(ton),69,400+j*40).status==='hoert'));
});

// Nur die Audioquelle und Zeitsteuerung ersetzen. Das Stimmgerät wertet
// echte Abtastwerte mit Grundton und zwei Obertönen aus.
async function signal(midi,rate,optionen,probe){
  const track=new EventTarget(),mic={getAudioTracks:()=>[track],getTracks:()=>[track]};
  const browser=new EventTarget();
  let tick,zeit=0;
  browser.navigator={mediaDevices:{getUserMedia:async()=>mic}};
  browser.AudioContext=class {
    sampleRate=rate;
    createMediaStreamSource(){return {connect(){},disconnect(){}}}
    createAnalyser(){
      return {disconnect(){},getFloatTimeDomainData(v){
        if(probe)return probe(v);
        const f=hz(midi)*2*Math.PI;
        for(let i=0;i<v.length;i++){
          const a=f*(zeit/1000+i/rate);
          v[i]=.18*Math.sin(a)+.09*Math.sin(2*a)+.05*Math.sin(3*a);
        }
      }};
    }
  };
  const src=fs.readFileSync(require.resolve('../../gitarrenstudio-assets/stimmen.js'),'utf8');
  vm.runInNewContext(src,{window:browser,document:new EventTarget(),setTimeout:fn=>{tick=fn},clearTimeout(){}});
  const p=pruefer(),werte=[];
  assert.equal(await browser.Tuner.start((v,pegel)=>{
    if(!optionen?.pegel)assert.equal(pegel,undefined);
    werte.push(probe?pegel:p.hoere(v?.hz||0,midi,zeit));
  },assert.fail,optionen),true);
  for(;zeit<320;zeit+=40)tick();
  browser.Tuner.stop();
  return werte;
}
test('Tuner erfasst mit hohen Tönen die ganze Lage bis zum 12. Bund, Standard bleibt unverändert',async()=>{
  for(const rate of [44100,48000,96000]){
    for(const midi of [40,59,64,71,72,73,74,76]){
      const werte=await signal(midi,rate,{hoheToene:true});
      assert.equal(werte.filter(x=>x.status==='passt').length,1,rate+' Hz · '+name(midi));
    }
    assert.ok((await signal(72,rate)).every(x=>x.status==='still'));
    assert.ok((await signal(64,rate)).some(x=>x.status==='passt'));
    assert.ok((await signal(78,rate,{hoheToene:true})).every(x=>x.status==='still'));
  }
});

test('Beim Einzelton bleibt der Griff liegen und nur die gewählte Saite schwingt',()=>{
  for(const teil of ['links','rechts'])require('../../gitarrenstudio-assets/'+teil+'.js');
  for(const basis of StudienHarmonie){
    for(const lied of [null,...StudienLieder]){
      const u=lied?StudienMusik.arrangieren(basis,lied):basis;
      const film=StudienHand.planen(u,StudienPlan.ablauf(u,{bpm:u.bpm}));
      const n=film.noten.find(x=>film.noten.some(y=>y!==x&&y.zeit===x.zeit));
      assert.ok(n,u.id);
      const alle=StudienHand.haende(film,n.zeit);
      for(const z of alle.aktuell){
        const einzeln=StudienHand.haende(film,n.zeit,false,z.nr);
        assert.deepEqual(einzeln.links.kuppen,alle.links.kuppen,u.id);
        assert.deepEqual(einzeln.aktuell.map(x=>x.nr),[z.nr]);
        assert.deepEqual(einzeln.options.klang.map(x=>x.nr),[z.nr]);
        assert.equal(einzeln.options.tonspur.bund[z.nr-1],z.bund);
      }
    }
  }
});

test('Pegel aus demselben Mikrofonfenster, auch ohne messbare Tonhöhe',async()=>{
  for(const rate of [44100,48000,96000]){
    const opt={pegel:true};
    const still=await signal(45,rate,opt,v=>v.fill(.01));
    assert.ok(still.every(x=>x.rms<1e-6&&!x.amLimit));
    const rand=await signal(45,rate,opt,v=>{v.fill(0);v.fill(1,0,3);v[v.length-1]=1});
    assert.ok(rand.every(x=>x.rms>0&&!x.amLimit));
    const zuLaut=await signal(45,rate,opt,v=>{v.fill(0);v.fill(-1,-5)});
    assert.ok(zuLaut.every(x=>x.amLimit));
  }
});

test('Ein klingender Zielton beim Start kann den Kurztest nicht bestehen',()=>{
  const m=StudienTon.mikrotest(true),p=pruefer();
  for(let t=0;t<2200;t+=40){
    const x=m({rms:.02},110,t);
    assert.equal(x.status,'daempfen');
    assert.equal(p.hoere(x.hz,45,t).status,'still');
  }
  for(let t=2200;t<3200;t+=40)assert.equal(m({rms:.001},0,t).status,'messen');
  assert.equal(m({rms:.001},0,3200).status,'start');
  let treffer=0;
  for(let t=3240;t<4320;t+=40){
    const x=m({rms:.05},110,t);
    if(p.hoere(x.hz,45,t).status==='passt')treffer++;
  }
  assert.equal(treffer,1);
});

test('Hintergrund und Übersteuerung geben keinen Treffer, saubere Töne danach schon',()=>{
  const m=StudienTon.mikrotest(true);
  assert.equal(m({rms:.03},0,0).status,'raum');
  for(let t=40;t<=1040;t+=40)m({rms:t===80?.011:.003},0,t);
  const p=pruefer();
  for(let t=1080;t<=2200;t+=40){
    const laut=t>=1680;
    const x=m({rms:laut?.22:.007,amLimit:laut},110,t);
    if(t>=1520)assert.equal(x.status,laut?'laut':'leise');
    assert.notEqual(p.hoere(x.hz,45,t).status,'passt');
  }
  const x=m({rms:.011},110,2240);
  assert.equal(x.status,'klar');
  assert.equal(x.hz,110);
  assert.ok(x.wert>0&&x.wert<100);
});

test('Ohne Kurztest ist der erste Ton sofort verfügbar. Hinweise warten kurze Pausen ab',()=>{
  const m=StudienTon.mikrotest(false);
  assert.equal(m({rms:.03},110,0).hz,110);
  assert.equal(m({rms:0},0,40).status,'bereit');
  let x;
  for(let t=80;t<=2480;t+=40)x=m({rms:0},0,t);
  assert.equal(x.status,'still');
  for(let t=2520;t<=3120;t+=40)x=m({rms:.03},0,t);
  assert.equal(x.status,'unklar');
  assert.equal(m({rms:.03},110,3160).status,'klar');
});

test('Eine lange Unterbrechung ersetzt keine Umgebungsprobe',()=>{
  const m=StudienTon.mikrotest(true);
  for(let t=0;t<=960;t+=40)m({rms:.002},0,t);
  assert.equal(m({rms:0},0,2200).status,'messen');
  assert.equal(m(null,110,2240).status,'fehlt');
  assert.ok(Number.isNaN(m({rms:NaN},110,2280).hz));
});
