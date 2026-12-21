// Der Kameraspiegel läuft vollständig im Browser. Das Vergleichsbild existiert nur im Arbeitsspeicher.
(() => {
'use strict';
const chords = {
 Em:['022000','023000'], Am:['x02210','002310'], E:['022100','023100'],
 C:['x32010','032010'], G:['320003','210003'], D:['xx0232','000132'],
 A:['x02220','001230'], Dm:['xx0231','000231'], A7:['x02020','002030'],
 D7:['xx0212','000213'], G7:['320001','320001'], Fmaj7:['xx3210','003210']
};
const strings=['E','A','D','G','H','e'], fingers=['','Zeigefinger','Mittelfinger','Ringfinger','Kleiner Finger'];
const W=960,H=540;
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));
const defaultBoard=()=>[[102,109],[858,109],[858,423],[102,423]];
// Von Sattel bis zum vierten Bund. Die Abstände werden zum Korpus hin kleiner.
const fret=n=>(1-2**(-n/12))/(1-2**(-4/12));
function point(corners,x,y){
 return [0,1].map(i=>(1-y)*((1-x)*corners[0][i]+x*corners[1][i])+y*((1-x)*corners[3][i]+x*corners[2][i]));
}
function valid(corners){
 return corners.every(([x,y],i)=>{
  const [a,b]=corners[(i+1)%4], [c,d]=corners[(i+2)%4];
  return (a-x)*(d-b)-(b-y)*(c-a)>1200;
 });
}
function fretboard(corners,chord,right,live){
 const [shape,numbers]=chords[chord];
 const pos=(x,y)=>point(corners,right?1-x:x,y);
 const line=(a,b,width,color)=>'<path d="M'+a.join(' ')+' L'+b.join(' ')+'" stroke="'+color+'" stroke-width="'+width+'"/>';
 const label=([x,y],text,size,fill='#fff')=>'<text x="'+x+'" y="'+y+'" text-anchor="middle" dy=".34em" font-size="'+size+'" font-weight="650" fill="'+fill+'">'+text+'</text>';
 let html='<polygon points="'+corners.map(p=>p.join(',')).join(' ')+'" fill="'+(live?'#07140d33':'#29342f')+'"/>';
 for(let f=0;f<=4;f++){
  const u=fret(f);
  html+=line(pos(u,0),pos(u,1),f?4:10,f?'#d4e8deaa':'#f7edce');
  if(f&&!live)html+=label(pos((fret(f-1)+u)/2,1.19),f,32,'#b2bfb9');
 }
 const dy=Math.min(Math.hypot(corners[0][0]-corners[3][0],corners[0][1]-corners[3][1]),Math.hypot(corners[1][0]-corners[2][0],corners[1][1]-corners[2][1]));
 const radius=clamp(dy*.08,9,24);
 for(let i=0;i<6;i++){
  const y=i/5,n=Number(shape[i]);
  html+=line(pos(0,y),pos(1,y),live?2:6-i*.75,live?'#fff8':'#ebd5b7');
  if(!live)html+=label(pos(-.08,y),strings[i],34,'#b2bfb9');
  if(n>0){
   const center=pos(.25*fret(n-1)+.75*fret(n),y);
   html+='<circle cx="'+center[0]+'" cy="'+center[1]+'" r="'+radius+'" stroke="#0b3027" stroke-width="3" fill="#cefa8b" fill-opacity=".87"/>'+label(center,numbers[i],radius*1.28,'#142213');
  }else if(!live)html+=label(pos(1.08,y),n===0?'○':'×',36,n===0?'#8ae6c8':'#ffc78e');
 }
 return html;
}
function posture(right,live){
 return '<g transform="'+(right?'translate(960 0) scale(-1 1)':'')+'" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="none">'+
  '<g stroke="#8ae6c8" opacity="'+(live?'.72':'1')+'"><ellipse cx="477" cy="114" rx="67" ry="85"/>'+
  '<path d="M333 515L310 287Q303 238 352 223L433 204M525 205L604 222Q650 229 656 282L669 508M269 222H694M477 34V519" stroke-dasharray="14 14"/></g>'+
  '<g stroke="#ffc78e" fill="'+(live?'#0e171334':'#47392a')+'" transform="rotate(12 544 380)">'+
  '<path d="M461 316Q513 252 574 266Q629 288 672 260C835 190 892 476 733 496Q698 502 647 476Q614 461 576 481Q485 512 459 367Z"/>'+
  '<path d="M461 318H155L108 308H55V365H106L155 356H461Z"/><circle cx="552" cy="370" r="42"/>'+
  '<path d="M155 318V356M201 318V356M244 318V356M284 318V356M321 318V356M674 324V413"/>'+
  '<path stroke-width="2" d="M155 329H674M155 342H674M155 353H674"/></g></g>';
}
globalThis.mountBeatCamera=function(root,api){
 const settings=api.load('camera',{})||{};
 let pending=false;
 let mode=settings.mode==='body'?'body':'hand', mirrored=settings.mirror!==false,right=!!settings.right;
 let chord=[api.target,settings.chord,'Em'].find(k=>Object.hasOwn(chords,k));
 let corners=defaultBoard(),align=false,ready=false,closed=false,stream=null,epoch=0;
 let timeout=0,compareTimer=0,count=0,reference=null,drag=null;
 const events=new AbortController();
 const on=(el,type,fn)=>el.addEventListener(type,fn,{signal:events.signal});
 const $=id=>root.querySelector('#cam-'+id);
 root.innerHTML=`
 <div class="cam-head">
  <div><h1>Kameraspiegel</h1><small>Das Bild bleibt auf deinem Gerät. Das Mikrofon bleibt aus.</small></div>
  <button type="button" id="cam-start" class="cam-main">Kamera starten</button>
 </div>
 <div class="cam-layout">
  <section class="cam-stage">
   <div class="cam-bar">
    <div class="cam-row" role="group" aria-label="Übung"><button type="button" id="cam-hand">Griffhand</button><button type="button" id="cam-body">Haltung</button></div>
    <select id="cam-chord" aria-label="Griff auswählen">${Object.keys(chords).map(name=>'<option>'+name+'</option>').join('')}</select>
   </div>
   <div class="cam-frame" id="cam-frame">
    <video id="cam-video" muted playsinline aria-label="Dein Kamerabild"></video>
    <canvas id="cam-still" hidden aria-hidden="true"></canvas>
    <svg viewBox="0 0 960 540" id="cam-guide" aria-hidden="true"></svg>
    <div id="cam-pins" hidden>${['oben links','oben rechts','unten rechts','unten links'].map((s,i)=>'<button type="button" class="cam-pin" data-pin="'+i+'" aria-label="Ecke '+s+' mit Pfeiltasten verschieben"></button>').join('')}</div>
    <div class="cam-timer" id="cam-count" role="status" hidden></div>
   </div>
   <div class="cam-reference" id="cam-reference" hidden>
    <label>Vergleichsbild <input id="cam-mix" type="range" min="0" max="100" value="42" aria-label="Deckkraft des Vergleichsbilds"></label>
    <button type="button" id="cam-clear">Bild löschen</button>
    <p id="cam-diff"></p>
    <small>Gezählt werden sichtbare Helligkeitsänderungen. Auch Licht und Kamerabewegungen verändern den Wert.</small>
   </div>
   <div class="cam-capture">
    <button type="button" id="cam-photo" disabled>Vergleichsbild nach 3 s</button>
    <p id="cam-status" role="status">Starte die Kamera für den Vergleich.</p>
    <button type="button" id="cam-done" hidden>Vergleich eintragen</button>
   </div>
   <div class="cam-actions">
    <button type="button" id="cam-align">Ausrichten</button>
    <button type="button" id="cam-flip"></button>
    <button type="button" id="cam-mirror">Spiegeln</button>
    <button type="button" id="cam-hide" aria-pressed="true">Vorlage</button>
   </div>
   <p id="cam-help" class="cam-note"></p>
  </section>
  <div class="cam-lesson">
   <section>
    <h2 id="cam-title"></h2>
    <div class="cam-chips" id="cam-chips"></div>
    <p id="cam-tip"></p>
    <button type="button" id="cam-say">Tipp anhören</button>
   </section>
   <section>
    <h2>Vorher und nachher</h2>
    <p id="cam-task"></p>
   </section>
  </div>
 </div>
 <p class="cam-safety">Du vergleichst die Bilder selbst. Die Kamera erkennt weder einzelne Finger noch Fehlhaltungen automatisch. Bei Schmerzen bitte pausieren.</p>`;
 const video=$('video'),still=$('still'),guide=$('guide'),pins=[...$('pins').children];
 video.disablePictureInPicture=true;
 const sample=document.createElement('canvas');
 const status=s=>{$('status').textContent=s;};
 const press=(id,v)=>$(id).setAttribute('aria-pressed',String(v));
 const remember=()=>api.save('camera',{mode,chord,mirror:mirrored,right});
 const hand=()=>mode==='hand';
 function draw(){
  guide.innerHTML=hand()?fretboard(corners,chord,right,ready):posture(right,ready);
  corners.forEach(([x,y],i)=>{
   pins[i].style.left=x/W*100+'%';
   pins[i].style.top=y/H*100+'%';
  });
 }
 function view(){
  press('hand',hand());press('body',!hand());press('mirror',mirrored);press('align',align);
  $('chord').value=chord;$('chord').hidden=!hand();
  $('flip').textContent='Kopfplatte '+(right?'rechts':'links');
  $('flip').title='Zur anderen Seite wechseln';
  $('align').hidden=!hand()||!ready;
  $('align').textContent=align?'Fertig':'Ausrichten';
  $('pins').hidden=!align;
  $('mirror').hidden=$('hide').hidden=!ready;
  $('photo').disabled=!ready||align;
  video.style.transform=still.style.transform=mirrored?'scaleX(-1)':'none';
  $('help').textContent=hand()?(align?
   'Ziehe die vier Ringe auf die äußeren Saiten am Sattel und am vierten Bundstäbchen. Feineinstellung mit den Pfeiltasten.':
   (ready?'Zeige die ersten vier Bünde von vorn. Passe die Vorlage über „Ausrichten“ an. ':'○ leer spielen, × auslassen. ')+
   'Oben liegt die dicke E-Saite. Die Zahlen zeigen die Finger.'):
   'Zeige Kopf, Schultern und Gitarre. Die gestrichelten Linien helfen dir beim Ausrichten. Passe den Sitz so an, dass er bequem bleibt.';
  $('title').textContent=hand()?chord+' greifen':'Entspannt sitzen';
  $('chips').hidden=!hand();
  const [shape,nums]=chords[chord];
  const grips=[...shape].map((f,i)=>f>'0'&&f<='4'?{finger:+nums[i],string:strings[i],fret:f}:null).filter(Boolean).sort((a,b)=>a.finger-b.finger);
  $('chips').innerHTML=grips.map(g=>'<div><b>'+g.finger+'</b>'+fingers[g.finger]+' <strong>'+g.string+' · Bund '+g.fret+'</strong></div>').join('');
  const advanced=api.level==='pro'||api.level==='plus';
  $('tip').textContent=hand()?
   (shape[0]==='x'?'Beginne auf der '+strings[shape.lastIndexOf('x')+1]+'-Saite. ':'Spiele alle sechs Saiten. ')+
   'Setze die Fingerkuppen dicht vor die Bundstäbchen. Zupfe die Saiten einzeln. Klingt eine dumpf, prüfe den Nachbarfinger.':
   'Stell die Füße stabil ab. Lass die Schultern sinken und stütze die Gitarre so, dass die Greifhand den Hals locker loslassen kann.';
  $('task').textContent=hand()?(advanced?'Greife den Akkord, wechsle zu einem anderen und kehre zurück. Vergleiche die Wege deiner Finger.':'Greife den Akkord für das Bild. Hebe die Finger kurz an und setze sie wieder auf. Treffen sie dieselben Stellen?'):
   'Nimm deine lockere Ausgangshaltung auf. Spiele ein paar Takte. Vergleiche dann Schultern und Halswinkel mit dem Bild.';
  draw();
 }
 function reset(){
  clearTimeout(timeout);clearInterval(compareTimer);count=0;reference=null;
  still.width=sample.width=0;
  $('reference').hidden=still.hidden=$('count').hidden=$('done').hidden=true;
  $('photo').textContent='Vergleichsbild nach 3 s';
  $('done').disabled=false;
  status(ready?'Bereit für dein Vergleichsbild.':'Starte die Kamera für den Vergleich.');
 }
 function change(){
  align=false;drag=null;
  guide.removeAttribute('hidden');press('hide',true);
  reset();view();remember();
 }
 on($('chord'),'change',e=>{chord=e.target.value;change();});
 for(const name of ['hand','body'])on($(name),'click',()=>{if(mode!==name){mode=name;change();}});
 on($('flip'),'click',()=>{right=!right;change();});
 on($('mirror'),'click',()=>{
  mirrored=!mirrored;right=!right;
  corners=[1,0,3,2].map(i=>[W-corners[i][0],corners[i][1]]);change();
 });
 on($('hide'),'click',()=>{
  press('hide',!guide.toggleAttribute('hidden'));
  if(align){align=false;reset();view();}
 });
 on($('align'),'click',()=>{
  guide.removeAttribute('hidden');press('hide',true);align=!align;reset();view();
  if(align)status('Richte die Ringe aus und tippe auf „Fertig“.');
 });
 on($('say'),'click',()=>api.say($('title').textContent+'. '+$('tip').textContent+' '+$('task').textContent));
 function place(i,x,y){
  const next=corners.slice();next[i]=[clamp(x,32,W-32),clamp(y,32,H-32)];
  if(valid(next)){corners=next;draw();}
 }
 pins.forEach((pin,i)=>{
  on(pin,'pointerdown',e=>{drag=e.pointerId;pin.setPointerCapture(drag);});
  on(pin,'lostpointercapture',()=>{drag=null;});
  on(pin,'pointermove',e=>{
   if(!align||drag!==e.pointerId)return;
   const r=$('frame').getBoundingClientRect();
   place(i,(e.clientX-r.left)*W/r.width,(e.clientY-r.top)*H/r.height);
  });
  on(pin,'keydown',e=>{
   const offset={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];
   if(!offset)return;
   e.preventDefault();
   const delta=e.shiftKey?12:3;
   place(i,corners[i][0]+offset[0]*delta,corners[i][1]+offset[1]*delta);
  });
 });
 // Derselbe mittige Ausschnitt wie bei object-fit: cover, ohne den Hilfsrahmen.
 function copy(target){
  const w=video.videoWidth,h=video.videoHeight;
  if(!w||!h||video.readyState<2)throw Error();
  const scale=Math.min(w/W,h/H);
  target.getContext('2d',{willReadFrequently:true}).drawImage(video,(w-W*scale)/2,(h-H*scale)/2,W*scale,H*scale,0,0,target.width,target.height);
 }
 function brightness(){
  copy(sample);
  const pixels=sample.getContext('2d').getImageData(0,0,96,54).data;
  const values=[];
  for(let y=0;y<54;y++)for(let x=0;x<96;x++){
   const px=(mirrored?95-x:x)*10+5,py=y*10+5;
   if(hand()&&!corners.every(([a,b],i)=>{
    const [c,d]=corners[(i+1)%4];
    return (c-a)*(py-b)-(d-b)*(px-a)>=0;
   }))continue;
   const j=(y*96+x)*4;
   values.push((pixels[j]+2*pixels[j+1]+pixels[j+2])/4);
  }
  return values;
 }
 function compare(){
  if(!reference)return;
  try{
   const now=brightness();
   const changed=now.filter((v,i)=>Math.abs(v-reference[i])>24).length;
   $('diff').textContent=now.length?(hand()?'Griffbereich':'Gesamtbild')+' · '+Math.round(changed*100/now.length)+' % der Bildpunkte verändert':'Bildbereich zu klein.';
  }catch{$('diff').textContent='Bildvergleich pausiert.';}
 }
 function capture(){
  if(closed||!ready)return;
  count--;
  if(count>0){
   $('count').textContent=count;
   timeout=setTimeout(capture,1000);
   return;
  }
  try{
   still.width=W;still.height=H;copy(still);
   sample.width=96;sample.height=54;reference=brightness();
   $('count').hidden=true;
   $('mix').value=42;still.style.opacity='.42';
   still.hidden=$('reference').hidden=$('done').hidden=false;
   $('photo').textContent='Neues Vergleichsbild';
   status('Vergleiche dein Livebild mit der durchscheinenden Aufnahme. Der Regler blendet sie ein oder aus.');
   compare();compareTimer=setInterval(compare,250);
  }catch{
   reset();status('Noch kein Kamerabild. Versuche es gleich noch einmal.');
  }
 }
 on($('photo'),'click',()=>{
  if(!ready||align)return;
  if(count){reset();return;}
  $('frame').scrollIntoView({block:'nearest'});
  reset();count=4;$('photo').textContent='Abbrechen';$('count').hidden=false;
  status('Halte deine Ausgangsposition.');capture();
 });
 on($('mix'),'input',()=>{still.style.opacity=$('mix').value/100;});
 on($('clear'),'click',reset);
 on($('done'),'click',()=>{
  if(!reference||$('done').disabled)return;
  $('done').disabled=true;
  api.record({skill:'camera',label:hand()?'Griffhand · '+chord:'Haltung',bpm:api.bpm,detail:'Eigener Bildvergleich'});
  status('Vergleich eingetragen. Dein Bild wird nicht mitgespeichert.');
 });
 function stop(reason){
  epoch++;
  ready=false;pending=false;align=false;drag=null;
  if(stream)stream.getTracks().forEach(t=>t.stop());
  stream=null;
  video.pause();video.srcObject=null;
  reset();
  if(closed)return;
  corners=defaultBoard();
  guide.removeAttribute('hidden');press('hide',true);
  $('start').textContent='Kamera starten';
  view();
  if(reason)status(reason);
 }
 async function start(){
  if(!navigator.mediaDevices?.getUserMedia){
   status('Kamera nicht verfügbar. Öffne BeatStudio direkt im Browser über localhost oder HTTPS.');return;
  }
  pending=true;
  const ticket=++epoch;
  $('start').textContent='Abbrechen';status('Erlaube die Kamera im Browser.');
  try{
   const input=await navigator.mediaDevices.getUserMedia({audio:false,video:{facingMode:'user',width:{ideal:1280},height:{ideal:720}}});
   if(ticket!==epoch){input.getTracks().forEach(t=>t.stop());return;}
   stream=input;
   for(const track of stream.getVideoTracks())on(track,'ended',()=>{
    if(ticket===epoch)stop('Die Kamera wurde getrennt. Verbinde sie und starte erneut.');
   });
   video.muted=true;video.srcObject=stream;
   await video.play();
   if(ticket!==epoch)return;
   pending=false;ready=true;$('start').textContent='Kamera stoppen';
   reset();view();
  }catch(err){
   if(ticket!==epoch)return;
   stop(err.name==='NotAllowedError'?'Zugriff abgelehnt. Erlaube die Kamera in den Website-Einstellungen und starte erneut.':
    'Keine Kamera verfügbar. Prüfe den Anschluss und schließe andere Kamera-Apps.');
  }
 }
 on($('start'),'click',()=>{
  if(!ready&&!pending)start();
  else stop('Kamera aus. Das Vergleichsbild wurde gelöscht.');
 });
 on(window,'pagehide',()=>stop());
 on(document,'visibilitychange',()=>{
  if(document.hidden)stop('Kamera beim Verlassen gestoppt. Starte sie bei Bedarf erneut.');
 });
 view();
 return {close(){
  if(closed)return;
  closed=true;events.abort();stop();
  root.replaceChildren();
 }};
};
})();
