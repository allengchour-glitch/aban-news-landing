// Prüft die Rechnungen des Live-Lehrers ohne Browser.
import fs from 'node:fs';import vm from 'node:vm';
const src=fs.readFileSync(new URL('../../gitarrenstudio-assets/livebegleiter.js',import.meta.url),'utf8');
const speicher={};
const ctx={window:{},localStorage:{getItem:k=>speicher[k]??null,setItem:(k,v)=>{speicher[k]=String(v)}},navigator:{}};
vm.runInNewContext(src,ctx);
const L=ctx.window.Livebegleiter;let ok=0,fehl=0;
const t=(name,b)=>{if(b)ok++;else{fehl++;console.log('FEHLER',name)}};
const raster=(n,g,stoer=0)=>Array.from({length:n},(_,i)=>i*g+(i%2?stoer:0));
let r=L.bewerten(raster(9,0.5),60);t('genau im Raster 100 %',r&&r.prozent===100);
r=L.bewerten(raster(9,0.5,0.08),60);t('80 ms daneben unter 50 %',r&&r.prozent<50);
r=L.bewerten(raster(9,0.48),60);t('eilen erkannt',r&&r.neigung<0);
r=L.bewerten(raster(9,0.52),60);t('schleppen erkannt',r&&r.neigung>0);
t('ohne Tempo keine Wertung',L.bewerten(raster(9,0.5),0)===null);
t('zu wenig Anschläge keine Wertung',L.bewerten(raster(3,0.5),60)===null);
r=L.bewerten(raster(9,0.25),120);t('Achtel bei 120 BPM',r&&r.prozent===100&&r.n===8);
t('lange Pausen zählen nicht',L.bewerten([0,0.5,1,10,10.5,11],60)?.n===4);
for(const steps of [8,12,16]){
  for(const bpm of [30,80,110,140]){
    const g=240/steps/bpm;
    const lauf=L.bewerten(raster(10,g).map(x=>x+.19),bpm,steps);
    t(steps+' Felder bei '+bpm+' BPM',lauf?.prozent===100&&lauf.n===9&&lauf.tendenz===0);
    t('Pausen im '+steps+'er Raster bei '+bpm,L.bewerten([0,2,5,6,6+steps].map(i=>i*g),bpm,steps)?.n===4);
  }
}
t('Achtel sind keine Triolen',L.bewerten(raster(9,.375),80,12)?.prozent===0);
t('Sechzehntel mit 30 ms Schwankung bei 140 BPM',L.bewerten(raster(9,15/140,.03),140,16)?.prozent===0);
t('ungültige Teilung offen',L.bewerten(raster(7,.25),80,9)===null);
t('kein Ergebnis aus ungültigen Zeiten',L.bewerten([0,NaN,.5,.75,1],80,12)===null);
t('kurze Abstände auf Triolen',L.bewerten(raster(7,.22),80,12)?.tendenz===-1);
t('lange Abstände auf Sechzehnteln',L.bewerten(raster(7,.15),120,16)?.tendenz===1);
t('ein Ausreisser ist kein Trend',L.bewerten([0,.25,.5,.75,1,1.25,1.60],80,12)?.tendenz===0);
t('zu wenige Abstände für Trend',L.bewerten(raster(5,.29),80,12)?.tendenz===0);
const f=(g,h,s)=>({geuebt:g,hoechste:h,schnitt:s});
t('ohne Daten offen',L.einschaetzen(f(0,-1,null),null)===null);
t('Anfänger mit schwachem Timing: Einstieg',L.einschaetzen(f(0,-1,null),40).name==='Einstieg');
t('3 Lektionen: Grundlagen',L.einschaetzen(f(3,0,70),null).name==='Grundlagen');
t('viel geübt, Stufe 2, 92 %: Fortgeschritten',L.einschaetzen(f(12,2,92),null).name==='Fortgeschritten');
t('alles plus Profi und ruhiges Timing: Profi',L.einschaetzen(f(20,3,95),90).name==='Profi');
t('schwaches Live-Timing senkt',L.einschaetzen(f(12,2,92),40).stufe<L.einschaetzen(f(12,2,92),90).stufe);
t('schwaches Timing senkt gegen mittleres',L.einschaetzen(f(12,2,70),40).stufe<L.einschaetzen(f(12,2,70),70).stufe);
t('Gründe genannt',L.einschaetzen(f(12,2,92),88).gruende.join().includes('live 88 %'));
speicher['aban.gitarrenstudio.v1']=JSON.stringify({done:[0,1,9],best:{0:100,1:80}});
ctx.window.KURS=[{level:0},{level:0},{},{},{},{},{},{},{},{level:1}];
const fo=L.fortschritt();t('Fortschritt gelesen',fo.geuebt===3&&fo.hoechste===1&&fo.schnitt===90);

// Mikrofon und Timer nachbilden. Beim Wechsel darf kein einziger Anschlag
// der vorherigen Aufgabe in das nächste Ergebnis geraten.
let tick,ruhig,zeit=0,starts=0,stopps=0,daten,rate=48000;
const aufgabe={bpm:80,steps:12,titel:'Triolen',pattern:'K..K..K..K..',bar:'a',pro:true};
const text={},nichts=()=>{};
class Audio {
  sampleRate=rate;
  get currentTime(){return zeit}
  createMediaStreamSource(){return {connect:nichts}}
  createAnalyser(){return {getFloatTimeDomainData(buf){buf.fill(0);buf[buf.length-Math.round(rate*.045)]=.8}}}
  async close(){}
}
const win={AudioContext:Audio,addEventListener:nichts,Studio:{coachInfo:()=>({...aufgabe})}};
vm.runInNewContext(src,{
  window:win,URL,location:{href:'https://example.org/'},
  document:{readyState:'complete',addEventListener:nichts,body:{append:nichts,dataset:{}},
    createElement:()=>({firstChild:{},lastChild:{},dataset:{},querySelector:()=>text}),
    getElementById:nichts,querySelector:nichts},
  navigator:{mediaDevices:{getUserMedia:async()=>{
    starts++;return {getTracks:()=>[{stop:()=>stopps++}],getAudioTracks:()=>[]};
  }}},
  localStorage:{getItem:nichts,setItem:(_,s)=>{daten=JSON.parse(s)}},
  setInterval:fn=>tick=fn,clearInterval:()=>{tick=null},
  setTimeout:fn=>ruhig=fn,clearTimeout:fn=>{if(fn===ruhig)ruhig=null}
});
const aktiv=win.Livebegleiter;
await aktiv.starten();await aktiv.starten();
const spielen=(n=3)=>{for(let i=0;i<n;i++){zeit+=240/aufgabe.bpm/aufgabe.steps;tick()}};
for(const [feld,wert] of Object.entries({bpm:100,steps:16,bar:'b',pattern:'K...N...K...N...',titel:'Versetzt'})){
  spielen();aufgabe[feld]=wert;spielen();ruhig();
  t('kein Mischen nach Wechsel von '+feld,daten.werte.length===0);
}
spielen(6);aufgabe.steps=12;ruhig();
t('Wechsel während der Pause verwirft die Phrase',daten.werte.length===0);
spielen();aktiv.aktualisieren();spielen();ruhig();
t('explizite Aktualisierung verwirft die Phrase',daten.werte.length===0);
spielen(8);ruhig();
t('Triolen im Live-Lehrer',daten.werte.length===1&&daten.werte[0]===100&&text.textContent.includes('Triolen'));
t('im Profikurs konkrete Abstände statt pauschaler Stufe',text.textContent.includes('7/7 Abstände')&&!text.textContent.includes('Grundlagen'));
aufgabe.steps=16;spielen(12);
t('Sechzehntel im Live-Lehrer',daten.werte.length===2&&daten.werte[1]===100&&text.textContent.includes('Sechzehntel'));
aktiv.stoppen();
t('ein Mikrofon und alle Timer beendet',starts===1&&stopps===1&&!tick&&!ruhig);
for(rate of [44100,96000,192000]){
  await aktiv.starten();
  const vorher=daten.werte.length;
  spielen(7);ruhig?.();
  t('45 ms verspätete Abfrage bei '+rate+' Hz',daten.werte.length===vorher+1&&daten.werte.at(-1)===100);
  aktiv.stoppen();
}
console.log(ok+' Prüfungen ok, '+fehl+' Fehler');process.exit(fehl?1:0);
