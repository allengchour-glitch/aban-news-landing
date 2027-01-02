// Begleitung zu Daniels Taktplan. Dieselbe Audiouhr wie die Gitarrensaiten.
// Die Gitarrenaufnahmen kommen aus akustik.js und studioklang.js. Die tiefen
// und hohen Schlagzeuganteile und das E-Piano entstehen hier im Browser.
window.DanielBand=(()=>{
 'use strict';
 const baenke=new WeakMap();
 const tiefe={C:36,D:38,E:28,F:29,G:31,A:33};
 const lage=(midi,ab)=>ab+((midi-ab)%12+12)%12;
 const rate=(ziel,quelle)=>2**((ziel-quelle)/12);
 // Achtel ab der Eins, Abstand vom Grundton, Länge in Achteln.
 const stile={
   akustik:{bass:[[0,0,3.7],[4,7,3.25]],kick:[0],tasten:[[1,4.8]]},
   pop:{bass:[[0,0,2.8],[3,7,.85],[4,0,3.55]],kick:[0,4],tasten:[[1,2.55],[5,2.45]]},
   funk:{bass:[[0,0,1.2],[3,12,.64],[4,7,1.2],[7,0,.67]],kick:[0,3,5],tasten:[[1,.66],[4,.78],[7,.62]]},
   rock:{bass:[[0,0,1.8],[2,0,1.7],[4,7,1.8],[6,0,1.7]],kick:[0,3,4],tasten:[[0,6.8]]},
   metal:{bass:Array.from({length:8},(_,i)=>[i,i===6?7:0,.68]),kick:[0,1,3,4,5],tasten:[]},
   flamenco:{bass:[[0,0,2.65],[3,7,2.55],[6,0,1.55]],kick:[0,3,6],tasten:[[2,.65],[5,.7]]},
   blues:{bass:[[0,0,1.85],[2,4,1.7],[4,7,1.8],[6,9,1.75]],kick:[0,4],tasten:[[2,1.35],[6,1.4]]},
   jazz:{bass:[[0,0,1.94],[2,4,1.95],[4,7,1.9],[6,12,1.85]],kick:[0],tasten:[[1,1.6],[4,2.5]]}
 };
 function stilwahl(plan,stil){
   if(Object.hasOwn(stile,stil))return stil;
   if(plan.typ==='funk'||plan.typ==='off')return 'funk';
   if(['zupfen','einmal','easy','plektrumballade'].includes(plan.typ))return 'akustik';
   return 'pop';
 }
 // Beim nächsten Akkord die Umkehrung mit kleinen Stimmenabständen wählen.
 // Der Bass spielt den Grundton, bei Septakkorden ersetzt die Septime die Quinte.
 function griffe(bars,kapo){
   let vorher=[55,60,64];
   return bars.map(name=>{
     const bass=lage(tiefe[name[0]]+kapo,28);
     const toene=[0,name.endsWith('m')?3:4,name.endsWith('7')?10:7];
     let kleinst=Infinity,tasten;
     for(const ton of toene){
       const unten=lage(bass+ton,51);
       const ziel=toene.map(t=>lage(bass+t,unten)).sort((a,b)=>a-b);
       const sprung=ziel.reduce((s,x,i)=>s+(x-vorher[i])**2,0);
       if(sprung<kleinst){kleinst=sprung;tasten=ziel}
     }
     vorher=tasten;
     return {bass,tasten,terz:toene[1]};
   });
 }

 function bank(ctx){
   if(baenke.has(ctx))return baenke.get(ctx);
   const b={};
   const sr=24000,kreis=Math.PI*2;
   let z=437,alt=0;
   function ton(dauer,fn){
     const p=ctx.createBuffer(1,Math.ceil(sr*dauer),sr);
     const d=p.getChannelData(0);
     for(let i=0;i<d.length;i++){
       z=z*16807%2147483647;
       const r=z/1073741823.5-1,t=i/sr;
       d[i]=fn(t,r-alt)*Math.min(1,(dauer-t)/.02);
       alt=r;
     }
     return p;
   }
   const {exp,sin}=Math;
   b.kick=ton(.32,(t,r)=>.74*exp(-15*t)*sin(kreis*(53*t+1.85*(1-exp(-91*t))))+.07*r*exp(-160*t));
   b.snare=ton(.24,(t,r)=>.35*exp(-27*t)*sin(kreis*185*t)+.29*r*exp(-20*t));
   b.hat=ton(.15,(t,r)=>r*.35*exp(-36*t));
   b.bass=ton(2.5,t=>{
     const x=kreis*55*t;
     return (.48*sin(x)+.25*sin(2*x)+.12*sin(3*x)*exp(-2*t))*exp(-1.15*t);
   });
   b.piano=ton(2.6,t=>{
     const x=kreis*220*t;
     return (.40*sin(x+.63*exp(-6*t)*sin(2.001*x))+.15*sin(1.997*x)+.07*sin(3.01*x)*exp(-4*t))*exp(-1.95*t);
   });
   // Dekodieren ist asynchron. Kein Schlag hängt von der Ladezeit ab.
   // Bei einer fehlenden Aufnahme bleibt die synthetische Stimme spielbar.
   async function laden(id,uri){
     if(!uri)return;
     try{
       const bin=Uint8Array.from(atob(uri.split(',')[1]),c=>c.charCodeAt(0));
       b[id]=await new Promise((ok,fehler)=>ctx.decodeAudioData(bin.buffer,ok,fehler)?.catch(fehler));
     }catch{}
   }
   const holz=window.KORPUS_STUDIO||window.KORPUS;
   b.bereit=Promise.all([laden('saite',window.AKUSTIK?.[40]),laden('tief',holz?.K?.[0]),
     laden('hell',holz?.N?.[0]),laden('rand',holz?.N?.[1])]);
   baenke.set(ctx,b);
   return b;
 }
 function vorbereiten(){
   const ctx=window.Sound?.kontext();
   if(ctx&&ctx.state!=='closed')return bank(ctx).bereit;
 }

 let lauf=null;
 function freigeben(l){
   if(l.quellen.size||l.timer!=null)return;
   for(const kanal of l.kanaele)kanal.disconnect();
   if(lauf===l)lauf=null;
 }
 function stop(){
   const l=lauf;
   if(!l)return;
   lauf=null;
   clearInterval(l.timer);l.timer=null;
   const zeit=l.ctx.currentTime,aus=zeit+.012;
   if(l.ctx.state!=='running')l.summe.disconnect();
   else{
     l.summe.gain.setValueAtTime(l.summe.gain.value,zeit);
     l.summe.gain.linearRampToValueAtTime(0,aus);
   }
   for(const [src,ab] of l.quellen)src.stop(ab>=zeit?zeit:aus);
   freigeben(l);
 }
 function takt(l,n){
   const {ctx,step,klang,stil,folge}=l;
   const {bass,tasten,terz}=folge[n],a=stile[stil],sanft=stil==='akustik'||stil==='jazz';
   const beginn=l.start+8*n*step,ende=Math.min(l.bis,beginn+8*step);
   function note(kanal,ton,feld,dauer,pegel,faktor=1,versatz=0){
     const ab=beginn+feld*step+versatz;
     if(!ton||ab<ctx.currentTime-.012||ab>=ende)return;
     const bis=Math.min(ende,ab+dauer*step,ab+ton.duration/faktor);
     if(bis-ab<.025)return;
     const src=ctx.createBufferSource(),h=ctx.createGain();
     src.buffer=ton;src.playbackRate.value=faktor;
     src.connect(h);h.connect(kanal);
     const weich=kanal===l.tasten||kanal===l.tief;
     h.gain.setValueAtTime(0,ab);
     h.gain.linearRampToValueAtTime(pegel,ab+(weich?.007:.0007));
     h.gain.setValueAtTime(pegel,bis-Math.min(weich?.086:.022,(bis-ab)*.35));
     h.gain.linearRampToValueAtTime(0,bis);
     l.quellen.set(src,ab);
     src.onended=()=>{src.disconnect();h.disconnect();l.quellen.delete(src);freigeben(l)};
     src.start(ab);src.stop(bis);
   }
   for(const [i,abstand,dauer] of a.bass){
     // Die Terz unterscheidet Dur und Moll. Beim Walking Bass nähert
     // sich der letzte Ton dem nächsten Grundton von unten.
     let midi=bass+(abstand===4?terz:abstand);
     if(stil==='jazz'&&i===6&&folge[n+1])midi=lage(folge[n+1].bass-1,bass+1);
     const v=i===0?.52:.39;
     note(l.tief,klang.bass,i,dauer,klang.saite?v*.6:v,rate(midi,33));
     note(l.tief,klang.saite,i,dauer,v*.88,rate(midi,40));
   }
   if(l.piano)for(const [i,dauer] of a.tasten){
     tasten.forEach((m,j)=>note(l.tasten,klang.piano,i,dauer,(j===1?.18:.147)*(sanft?.76:1),rate(m,57),.009+j*.004));
   }
   // Bei Korpusübungen übernimmt der Schüler die tiefen und hohen Schläge.
   if(!l.percussion){
     for(const i of a.kick){
       note(l.summe,klang.kick,i,2,sanft?.26:.44);
       note(l.summe,klang.tief,i,2,sanft?.16:.24);
     }
     for(const i of [2,6]){
       note(l.summe,klang.snare,i,2,sanft?.13:.33);
       note(l.summe,i===2?klang.hell:klang.rand,i,2,sanft?.13:.27);
     }
   }
   for(let i=sanft?1:0;i<8;i+=sanft?2:1){
     note(l.becken,klang.hat,i,1,(i%2?.115:.17)*(sanft||l.percussion?.69:1),i%2?.93:1.05);
   }
 }

 function spielen(plan,start,{stil='auto',kapo=0,mikro=false,piano=true,pegel=1}={}){
   stop();
   const ctx=window.Sound?.kontext();
   if(!ctx||ctx.state==='closed'||mikro||stil==='aus'||!Number.isFinite(pegel)||pegel<=0||
      !Number.isFinite(start)||!Number.isInteger(kapo)||kapo<0||kapo>11||
      !Number.isFinite(plan?.step)||plan.step<=0||!Number.isFinite(plan.dauer)||plan.dauer<=0||
      !Array.isArray(plan.bars)||!plan.bars.length||!plan.bars.every(g=>typeof g==='string'&&/^(?:[AE]m?|[DG]7?|[CF])$/.test(g))||
      plan.einzeln||plan.marke!=null||start+plan.dauer<=ctx.currentTime)return false;
   const summe=ctx.createGain(),tief=ctx.createBiquadFilter();
   summe.gain.value=.115*Math.min(pegel,1);
   tief.type='lowpass';tief.frequency.value=690;tief.Q.value=.54;
   tief.connect(summe);summe.connect(ctx.destination);
   function seite(pan){
     const k=ctx.createStereoPanner?.()||ctx.createGain();
     if(k.pan)k.pan.value=pan;
     k.connect(summe);return k;
   }
   const tasten=seite(-.22),becken=seite(.23);
   const l=lauf={ctx,start,bis:start+plan.dauer,step:plan.step,folge:griffe(plan.bars,kapo),piano,
     stil:stilwahl(plan,stil),percussion:plan.hits?.length&&plan.hits.every(h=>h.schlag),
     klang:bank(ctx),tief,tasten,becken,summe,kanaele:[tief,tasten,becken,summe],quellen:new Map(),timer:null};
   // Immer einen ganzen Takt vorausplanen. Auch bei langen Liedern bleiben
   // nur die gerade benötigten Stimmen aktiv. Die Audiouhr trägt das Timing.
   let n=0;
   function voraus(){
     if(lauf!==l)return;
     if(ctx.state==='closed'){stop();return}
     while(n<l.folge.length&&start+8*n*l.step<ctx.currentTime+Math.max(2,8*l.step)){
       takt(l,n++);
     }
     if(n===l.folge.length){
       clearInterval(l.timer);l.timer=null;freigeben(l);
     }
   }
   l.timer=setInterval(voraus,180);
   voraus();
   return lauf===l;
 }
 window.addEventListener('pagehide',stop);
 return Object.freeze({vorbereiten,spielen,stop});
})();
