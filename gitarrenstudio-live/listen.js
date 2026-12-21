// Kurze, einzelne Melodien. Die Audiodaten bleiben bis zum bewussten Sichern im Browser.
(() => {
'use strict';
const names=['C','Cis','D','Dis','E','F','Fis','G','Gis','A','Ais','H'];
const strings=[40,45,50,55,59,64], lead=1.5, slot=1.9, limit=30;
const clamp=(x,a,b)=>Math.max(a,Math.min(x,b));
const tone=m=>names[m%12]+(Math.floor(m/12)-1);
const sec=x=>x.toFixed(1).replace('.',',')+' s';
const sign=x=>(x>0?'+':'')+Math.round(x);
const db=x=>20*Math.log10(Math.max(1e-6,x));
function median(values){
 const a=values.slice().sort((a,b)=>a-b);
 return a.length?(a[Math.floor((a.length-1)/2)]+a[a.length>>1])/2:null;
}
function rms(x){
 let sum=0;
 for(let j=0;j<x.length;j++)sum+=x[j]*x[j];
 return Math.sqrt(sum/Math.max(1,x.length));
}
// Tonhöhenbewegung ist messbar, die Handbewegung dahinter bleibt eine Hypothese.
function gestures(trace,notes){
 const found=[];
 function add(kind,time){
  if(!found.some(g=>g.kind===kind&&Math.abs(g.time-time)<.65))found.push({kind,time});
 }
 let series=[];
 for(const f of trace){
  if(f.pitch===null){series=[];continue}
  series.push(f.pitch);
  if(series.length>31)series.shift();
  if(series.length===31){
   const center=median(series);
   let crossings=0,side=0;
   for(const pitch of series){
    const next=(pitch-center)>.075?1:(pitch-center)<-.075?-1:0;
    if(next&&side&&next!==side)crossings++;
    if(next)side=next;
   }
   const span=Math.max(...series)-Math.min(...series);
   if(crossings>=4&&crossings<=12&&span>.18&&span<1.25)
    add('Vibrato möglich',f.t-.3);
  }
  for(const length of [7,13,22]){
   if(series.length<length)continue;
   const a=series.slice(-length);
   const rise=a.at(-1)-a[0];
   if(Math.abs(rise)<.8)continue;
   let travel=0,largest=0;
   for(let i=1;i<a.length;i++){
    const d=Math.abs(a[i]-a[i-1]);
    travel+=d;largest=Math.max(largest,d);
   }
   if(travel<Math.abs(rise)*1.16&&largest<.56&&largest<Math.abs(rise)*.4){
    add(rise>0?'Anstieg · Bending oder Slide möglich':'Abwärts · Slide oder gelöstes Bending möglich',f.t-(length-1)*.01);
    break;
   }
  }
 }
 for(let i=1;i<notes.length;i++){
  const curr=notes[i],prev=notes[i-1],d=curr.midi-prev.midi;
  if(Math.abs(d)<1||Math.abs(d)>5||curr.gap>.066||curr.dip>7||curr.boost>4)continue;
  if(found.some(g=>Math.abs(g.time-curr.time)<.27))continue;
  add(d>0?'Gebunden · Hammer-on möglich':'Gebunden · Pull-off möglich',curr.time);
 }
 return found.sort((a,b)=>a.time-b.time);
}
async function analyze(pcm,rate,progress=()=>{},signal){
 const duration=pcm.length/rate;
 if(!Number.isFinite(duration)||duration<.24||duration>limit+.01)throw Error('Eine einzelne Melodie von einer Viertelsekunde bis 30 Sekunden passt hier gut.');
 const notes=await BeatNotes.analyze(pcm,rate,p=>progress(p*.58),signal);
 const envelope=[],trace=[];
 const width=Math.round(.06*rate),block=Math.round(.005*rate),dt=block/rate;
 for(let i=0;i<pcm.length;i+=block)envelope.push(rms(pcm.subarray(i,i+block)));
 const peak=Math.max(...envelope);
 for(let i=0;i*rate*.02+width<=pcm.length;i++){
  const start=Math.round(i*rate*.02),segment=pcm.subarray(start,start+width);
  const level=rms(segment);
  const pitch=level>Math.max(.001,peak*.012)?BeatNotes.pitch(segment,rate):null;
  trace.push({t:i*.02+.03,pitch,level});
  if(i%36===0){
   progress(.58+.42*start/pcm.length);
   await new Promise(resolve=>setTimeout(resolve,0));
   if(signal?.aborted)throw new DOMException('Abgebrochen','AbortError');
  }
 }
 const at=t=>Math.max(0,Math.floor(t/dt));
 for(let i=0;i<notes.length;i++){
  const n=notes[i],prev=notes[i-1];
  const a=at(n.time),b=at(n.time+Math.min(.125,n.duration));
  const top=Math.max(...envelope.slice(a,b+1));
  n.level=db(top);
  const around=trace.filter(f=>f.pitch!==null&&f.t>=n.time&&f.t<n.time+n.duration&&Math.abs(f.pitch-n.midi)<.6);
  const center=median(around.map(f=>f.pitch));
  n.cent=center===null?null:Math.round((center-n.midi)*100);
  n.gap=prev?Math.max(0,n.time-prev.time-prev.duration):0;
  const early=envelope.slice(at(n.time-.045),a+1);
  const quiet=Math.min(...early),before=median(early);
  n.dip=db(top)-db(quiet);
  n.boost=db(top)-db(before);
  // Bei verbundenen Noten ohne eigene Flanke ist die Anstiegszeit nicht messbar.
  if(n.dip>12){
   const edge=envelope.slice(at(n.time-.045)+early.lastIndexOf(quiet),b+1);
   const low=edge.findIndex(v=>v>=.1*top),high=edge.findIndex(v=>v>=.9*top);
   if(low>=0&&high>=low)n.rise=Math.max(5,Math.round(1000*dt*(high-low)));
  }
 }
 progress(1);
 return {trace,notes,duration,peak,gestures:gestures(trace,notes)};
}
function stringTest(trace,latency=0){
 return strings.map((midi,i)=>{
  const time=lead+i*slot+clamp(Number(latency)||0,-300,400)/1000;
  const frames=trace.filter(f=>f.t>=time+.06&&f.t<time+slot-.12);
  const good=frames.filter(f=>f.pitch!==null);
  const quiet=!frames.some(f=>f.level>.006);
  const heard=median(good.map(f=>f.pitch));
  const clear=good.length>=6&&good.filter(f=>Math.abs(f.pitch-heard)<.40).length>=good.length*.65;
  const offset=clear?Math.round(100*(heard-midi)):null;
  const ok=clear&&Math.abs(offset)<=35;
  const detail=!clear?(quiet?'Zu leise oder still':'Unklar · evtl. gedämpft'):
   Math.abs(offset)>60?'Gehört · '+tone(Math.round(heard)):sign(offset)+' Cent';
  return {midi,time,offset,ok,detail};
 });
}
function metrics(data,grid,bpm,level){
 const {notes}=data;
 if(!notes.length)return null;
 const rises=notes.filter(n=>n.rise!=null).map(n=>n.rise);
 const loudness=notes.map(n=>n.level);
 const intervals=notes.slice(1).map((n,i)=>n.time-notes[i].time);
 const spacing=median(intervals),dynamic=median(loudness);
 const step=grid==='free'?0:60/bpm/(grid==='eighth'?2:1);
 const precision=level==='pro'?40:level==='plus'?65:95;
 const points=notes.map((n,i)=>{
  const elapsed=n.time-notes[0].time;
  const offset=i&&step?Math.round(1000*(elapsed-Math.round(elapsed/step)*step)):null;
  const change=i?Math.round(n.level-notes[i-1].level):0;
  const gap=Math.round(n.gap*1000);
  const movement=data.gestures.find(g=>g.time>=n.time-.12&&g.time<n.time+n.duration);
  // Auffälligkeiten sind Vorschläge zum Nachhören. In freiem Spiel gibt es kein Sollraster.
  const choices=[
   ['zeit',Math.abs(offset||0)/precision],
   ['pegel',(i?Math.abs(change):Math.abs(dynamic-n.level))/7],
   ['klang',Math.abs(n.cent||0)/30],
   ['linie',Math.min(1.2,gap/250)],
   ['bewegung',movement?.kind?1.01:0],
   ['anschlag',n.rise==null?0:Math.abs(n.rise-median(rises))/40]
  ].sort((a,b)=>b[1]-a[1]);
  const [kind,weight]=choices[0];
  return {offset,change,gap,movement,kind:weight>=1?kind:'phrase',weight};
 });
 let pick=0;
 for(let i=1;i<points.length;i++)if(points[i].weight>points[pick].weight)pick=i;
 return {points,pick,spacing,spread:Math.round(Math.max(...loudness)-Math.min(...loudness)),
  rise:median(rises),timing:median(points.slice(1).filter(p=>p.offset!=null).map(p=>Math.abs(p.offset)))};
}
function lesson(data,result,i,api){
 const n=data.notes[i],p=result.points[i],prev=data.notes[i-1];
 const where=tone(n.midi)+' bei '+sec(n.time);
 const transition=prev?tone(prev.midi)+' und '+tone(n.midi):tone(n.midi);
 const style={
  blues:'Wie klingt die Stelle, wenn der Zielton erst gerade steht und erst danach leicht schwingt?',
  rock:'Ein kurzer Stopp mit dem Handballen zwischen den Wiederholungen macht den nächsten Einsatz hörbar.',
  latin:'Wie klingt die Figur, wenn nur der zweite Ton einen leichten Akzent bekommt?',
  akustik:'Wie klingt die Stelle, wenn du mit der Fingerkuppe ganz nah an der Saite bleibst?'
 }[api.style]||'Für den Vergleich eignet sich eine zweite, etwas leisere Runde.';
 let text;
 switch(p.kind){
  case 'zeit':text=where+' liegt etwa '+Math.abs(p.offset)+' Millisekunden '+(p.offset>0?'hinter':'vor')+' dem nächsten Rasterpunkt. Falls das ungeplant war, hilft eine langsamere Runde. Zwischen '+transition+' kann der Fuß gleichmäßig weiterzählen.';break;
  case 'pegel':text=prev?where+' beginnt etwa '+Math.abs(p.change)+' Dezibel '+(p.change<0?'leiser':'lauter')+' als der Ton davor.':'Der Anfangspegel von '+where+' fällt auf.';
    text+=' Wie klingen die beiden Töne erst gleich laut und dann mit einem bewussten Akzent?';break;
  case 'klang':text=where+' liegt etwa '+Math.abs(n.cent)+' Cent '+(n.cent>0?'über':'unter')+' dem nächsten Halbton. Eine gezogene Note kann genau so gemeint sein. Für einen geraden Ton hilft der Vergleich mit dem langsam vorgespielten Zielton in den Tabs.';break;
  case 'linie':text='Vor '+where+' blieb etwa '+p.gap+' Millisekunden lang kein Ton klar erkennbar. Ist die Pause gewollt? Für einen fließenden Wechsel kann der erste Ton bis kurz vor den zweiten nachklingen.';break;
  case 'bewegung':text='Die Tonhöhe rund um '+where+' bewegt sich. Wie klingt dieselbe Stelle zuerst ganz gerade und dann mit der Bewegung? So hörst du, ob der Zielton am Ende noch passt.';break;
  case 'anschlag':text=where+' erreicht den kräftigen Teil des Anschlags nach etwa '+n.rise+' Millisekunden. Wie klingt der Ton mit etwas weniger Abstand zwischen Finger und Saite?';break;
  default:text='Für '+where+' lohnt sich ein Vergleich. Eine Runde ganz leise und eine mit deutlichem Anschlag lassen dich den Tonanfang gut hören.';
 }
 return text+' '+style;
}
function wav(samples,rate){
 const buf=new ArrayBuffer(44+samples.length*2),v=new DataView(buf);
 const text=(at,s)=>[...s].forEach((c,i)=>v.setUint8(at+i,c.charCodeAt(0)));
 text(0,'RIFF');v.setUint32(4,buf.byteLength-8,true);text(8,'WAVEfmt ');
 v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);
 v.setUint32(24,rate,true);v.setUint32(28,rate*2,true);v.setUint16(32,2,true);
 v.setUint16(34,16,true);text(36,'data');v.setUint32(40,buf.byteLength-44,true);
 samples.forEach((x,i)=>v.setInt16(44+2*i,Math.round(clamp(x,-1,1)*32767),true));
 return new Blob([buf],{type:'audio/wav'});
}
if(typeof module==='object'&&module.exports)module.exports={analyze,gestures,metrics,stringTest,lesson,wav};

globalThis.mountBeatListen=function(root,api={}){
 root.innerHTML=`
 <div class="lis-pane">
  <div class="lis-row lis-title">
   <div><h2>Dein Spiel im Detail</h2><p class="lis-lead">Eine kurze Melodie, ein genauer Blick auf deinen Klang.</p></div>
   <select class="lis-mode" aria-label="Art der Hörübung"><option value="free">Freies Spiel</option><option value="strings">Saiten einzeln prüfen</option></select>
  </div>
  <div class="lis-board">
   <div class="lis-row lis-top">
    <div class="lis-inline"><span class="lis-dot"></span><strong class="lis-state">Bereit</strong></div>
    <span class="lis-clock">0,0 s</span>
   </div>
   <div class="lis-strings" hidden></div>
   <div class="lis-surface">
    <canvas class="lis-chart" role="img" aria-label="Tonhöhenverlauf und Lautstärke"></canvas>
    <div class="lis-empty"></div>
   </div>
   <div class="lis-row lis-controls">
    <div class="lis-inline">
     <button class="lis-record" type="button"><span class="lis-disc"></span><span class="lis-button">Aufnehmen</span></button>
     <button class="lis-upload" type="button">Audiodatei öffnen</button>
     <input class="lis-file" type="file" accept="audio/*,.wav,.mp3,.ogg,.m4a,.flac,.webm" hidden>
    </div>
    <div class="lis-inline lis-settings">
     <select class="lis-grid" aria-label="Zeitvergleich"><option value="free">Ohne Taktraster</option><option value="beat">Viertel</option><option value="eighth">Achtel</option></select>
     <label class="lis-speed" hidden><input class="lis-bpm" type="number" min="40" max="220" step="1" aria-label="Tempo"> BPM</label>
    </div>
   </div>
  </div>
  <p class="lis-message" role="status"></p>
  <div class="lis-result" hidden>
   <div class="lis-stats"></div>
   <div class="lis-row lis-heading"><h3 class="lis-focus">Deine Stelle</h3><select class="lis-point" aria-label="Stelle zum Nachhören"></select></div>
   <small class="lis-detail"></small>
   <p class="lis-gesture"></p>
   <p class="lis-advice"></p>
   <div class="lis-inline lis-actions">
    <button type="button" class="lis-play">Stelle anhören</button>
    <button type="button" class="lis-loop" aria-pressed="false">Schleife</button>
    <button type="button" class="lis-full">Alles anhören</button>
    <button type="button" class="lis-practice">In Live-Tabs üben</button>
    <button type="button" class="lis-say">Tipp anhören</button>
    <button type="button" class="lis-save">Aufnahme sichern</button>
   </div>
   <div class="lis-row lis-legend"><small>Grün · Tonhöhe &nbsp; Orange · Lautstärke &nbsp; Markierung · Hörbeispiel</small><button type="button" class="lis-clear">Aufnahme verwerfen</button></div>
  </div>
  <details class="lis-info"><summary>Was lässt sich hören?</summary>
   <p>Am besten klappt es mit einer einzelnen, klaren Melodie ohne Begleitung. Die Kurve schätzt Tonhöhen von E2 bis C6. Lücken können Pausen, gedämpfte Töne oder unsichere Messungen sein. Akkorde, Rauschen und sehr schnelle Läufe erschweren die Zuordnung.</p>
   <p>Das Taktraster beginnt beim ersten erkannten Ton. Der Zeitwert zeigt die typische Entfernung zum nächsten Rasterpunkt. Für freie Phrasen gibt es keine Bewertung. Die Dynamik vergleicht die lautesten und leisesten Tonanfänge, die Anstiegszeit den Weg von 10 auf 90 Prozent ihres Pegels. Automatische Mikrofonregelung kann beides verändern.</p>
   <p>Tonbewegung und Lautstärke liefern Hinweise auf Legato, Vibrato, Bending und Slides. Dieselbe Kurve kann auf verschiedene Arten entstehen. Welche Saite oder welcher Finger tatsächlich gespielt hat, bleibt offen. Der Saitentest vergleicht die angekündigte leere Saite mit dem gehörten Ton.</p>
  </details>
  <small class="lis-privacy"></small>
 </div>`;
 const el=name=>root.querySelector('.lis-'+name);
 const set=(name,s)=>{el(name).textContent=s};
 const chart=el('chart'),mode=el('mode'),grid=el('grid'),tempo=el('bpm'),point=el('point');
 mode.value=api.target==='strings'?'strings':'free';
 tempo.value=String(clamp(Math.round(+api.bpm||80),40,220));
 el('say').hidden=typeof api.say!=='function';
 el('save').hidden=typeof api.saveTake!=='function';
 set('privacy','Bis zu 30 Sekunden, maximal 16 MB. Die Analyse bleibt auf diesem Gerät.'+
     (api.saveTake?' Ton wird nur auf Wunsch gespeichert.':''));
 let closed=false,phase='',generation=0,stream,rec,ctx,feed,meter,timer,analysis,frame,live=[],started=0;
 let data=null,samples=null,sr=0,stats=null,checks=null,left=0,right=0,source=null,style='',startAt=0,cursor=null;
 let speak=false,selection=0;
 const guided=()=>mode.value==='strings';
 const bpm=()=>clamp(Math.round(+tempo.value||+api.bpm||80),40,220);
 function quiet(){
  if(speak)api.say?.('');
  speak=false;
 }
 function stopSound(){
  if(source){
   source.onended=null;
   try{source.stop()}catch{}
   source.disconnect();source=null;
  }
  cancelAnimationFrame(frame);
  style='';cursor=null;
  set('play','Stelle anhören');set('full','Alles anhören');
  el('loop').setAttribute('aria-pressed','false');
  set('loop','Schleife');
 }
 function release(){
  clearTimeout(timer);cancelAnimationFrame(frame);
  if(rec){
   rec.ondataavailable=rec.onerror=rec.onstop=null;
   if(rec.state!=='inactive')try{rec.stop()}catch{}
   rec=null;
  }
  if(stream)stream.getTracks().forEach(t=>t.stop());
  stream=null;
  feed?.disconnect();meter?.disconnect();feed=meter=null;
 }
 function cancel(){
  ++generation;
  analysis?.abort();analysis=null;
  release();stopSound();quiet();
  phase='';live=[];
 }
 function controls(){
  const running=phase==='recording',busy=!!phase;
  el('pane').classList.toggle('lis-on',running);
  mode.disabled=grid.disabled=tempo.disabled=busy;
  el('upload').hidden=guided();el('upload').disabled=busy;
  el('settings').hidden=guided();el('speed').hidden=grid.value==='free';
  el('strings').hidden=!guided();
  el('result').hidden=!data||busy;
  el('empty').hidden=!!data||running;
  set('button',running?'Stopp & auswerten':busy?'Abbrechen':guided()?'Saitentest starten':'Aufnehmen');
  set('state',({request:'Mikrofon anfragen …',recording:'Mikrofon an',reading:'Aufnahme wird gelesen …',
   analyzing:'Töne werden untersucht …'})[phase]||(data?'Deine Aufnahme':'Bereit'));
  set('empty',guided()?'Von der tiefen E-Saite bis zur hohen e-Saite. Alle 1,9 Sekunden leuchtet die nächste Saite auf. Ein einzelner Ton pro Feld genügt.':
   'Deine Tonkurve erscheint hier. Eine einzelne Melodie von vier bis acht Takten passt gut.');
  if(!running)set('clock',sec(data?.duration||0));
  if(!busy&&guided())drawStrings(-1);
 }
 function reset(){
  cancel();data=stats=checks=samples=null;
  set('message','');set('save','Aufnahme sichern');el('save').disabled=false;
  controls();paint();
 }
 function fail(message){reset();set('message',message)}
 function drawStrings(active){
  const box=el('strings');
  if(box.dataset.active===String(active)&&!checks&&box.dataset.ready==='false')return;
  box.dataset.active=String(active);box.dataset.ready=String(!!checks);
  box.replaceChildren();
  strings.forEach((m,i)=>{
   const check=checks?.[i];
   const tile=document.createElement(check?'button':'div');
   tile.className='lis-tile'+(active===i?' lis-current':'')+(check?(check.ok?' lis-good':' lis-check'):'');
   const label=document.createElement('strong'),caption=document.createElement('small');
   label.textContent=(6-i)+' · '+tone(m);
   caption.textContent=check?check.detail:active===i?'Jetzt':'Saite '+(6-i);
   tile.append(label,caption);
   if(check){
    tile.type='button';
    tile.onclick=()=>select(i);
   }
   box.append(tile);
  });
 }
 function paint(){
  if(closed)return;
  const w=chart.clientWidth,h=chart.clientHeight;
  if(!w||!h)return;
  const ratio=Math.min(window.devicePixelRatio||1,2);
  if(chart.width!==Math.round(w*ratio))chart.width=Math.round(w*ratio);
  if(chart.height!==Math.round(h*ratio))chart.height=Math.round(h*ratio);
  const c=chart.getContext('2d');
  c.setTransform(ratio,0,0,ratio,0,0);
  c.clearRect(0,0,w,h);
  const list=data?.trace||live,voiced=list.filter(r=>r.pitch!=null).map(r=>r.pitch);
  let low=voiced.length?Math.floor(Math.min(...voiced))-1:40;
  let high=voiced.length?Math.ceil(Math.max(...voiced))+1:68;
  if(high-low<5){high+=2;low-=2}
  const pad=42,volume=h-56;
  const span=data?.duration||(guided()?lead+6*slot:Math.max(6,live.at(-1)?.t||0));
  const x=t=>pad+t/span*(w-pad-8),y=m=>13+(high-m)/(high-low)*(volume-24);
  c.font='12px system-ui';c.lineWidth=1;
  if(data&&right>left){
   c.fillStyle='#b5fa831a';c.fillRect(x(left),0,x(right)-x(left),h);
   c.fillStyle='#b5fa8399';for(const t of [left,right])c.fillRect(x(t),0,1,h);
  }
  const lines=Math.max(1,Math.ceil((high-low)/5));
  for(let m=low;m<=high;m+=lines){
   c.fillStyle='#92bbad26';c.fillRect(pad,y(m),w-pad,1);
   c.fillStyle='#acbcb3';if(list.length)c.fillText(tone(m),5,y(m)+4);
  }
  if(data?.notes.length&&!guided()&&grid.value!=='free'){
   const step=60/bpm()/(grid.value==='eighth'?2:1);
   c.fillStyle='#a2cdbc21';
   for(let t=data.notes[0].time;t<span;t+=step)c.fillRect(x(t),0,1,volume);
  }
  const max=data?.peak||.15;
  c.fillStyle='#ffca8c96';
  for(const p of list){
   const height=Math.min(29,Math.sqrt(p.level/max)*29);
   c.fillRect(x(p.t),h-22-height,Math.max(1,(w-pad)*.018/span),height);
  }
  c.strokeStyle='#a5f9cf';c.lineWidth=2.4;c.lineJoin='round';c.beginPath();
  let prev=null;
  for(const p of list){
   if(p.pitch!==null){
    if(prev===null||Math.abs(p.pitch-prev)>1.1)c.moveTo(x(p.t),y(p.pitch));
    else c.lineTo(x(p.t),y(p.pitch));
   }
   prev=p.pitch;
  }
  c.stroke();
  if(list.length){
   c.fillStyle='#a5b4af';
   const step=Math.max(1,Math.ceil(span/(w/74)));
   for(let t=0;t<span;t+=step)c.fillText(t+' s',x(t),h-6);
  }
  if(cursor!=null){c.fillStyle='#eeff9b';c.fillRect(x(cursor),0,2,h-20)}
 }
 const resize=new ResizeObserver(paint);
 resize.observe(chart);
 function sound(){
  if(!ctx)ctx=new AudioContext();
  return ctx.resume();
 }
 function play(kind){
  if(!data)return;
  const same=style===kind;
  quiet();stopSound();paint();
  const id=++generation;
  if(same)return;
  style=kind;
  const loop=kind==='loop',a=kind==='full'?0:left,b=kind==='full'?data.duration:right;
  async function start(){
   try{
    await sound();
    if(closed||id!==generation)return;
    const buffer=ctx.createBuffer(1,samples.length,sr);
    buffer.copyToChannel(samples,0);
    source=ctx.createBufferSource();source.buffer=buffer;
    source.connect(ctx.destination);source.loop=loop;
    source.loopStart=a;source.loopEnd=b;
    source.onended=()=>{if(id===generation){stopSound();paint()}};
    startAt=ctx.currentTime;
    if(loop)source.start(0,a);else source.start(0,a,b-a);
    if(loop)el('loop').setAttribute('aria-pressed','true');
    set(kind,loop?'Schleife stoppen':'Stopp');
    function follow(){
     if(closed||id!==generation||!source)return;
     cursor=a+(ctx.currentTime-startAt)%(b-a);paint();
     frame=requestAnimationFrame(follow);
    }
    follow();
   }catch{if(id===generation){stopSound();set('message','Die Wiedergabe konnte nicht starten.')}}
  }
  start();
 }
 function select(i){
  if(!data)return;
  ++generation;quiet();stopSound();
  const {notes,duration}=data;
  selection=i;
  point.value=String(i);
  let text='',extra='';
  set('detail','');
  if(checks){
   const check=checks[i];
   left=clamp(check.time-.1,0,duration-.2);right=Math.min(duration,check.time+slot);
   const target='Saite '+(6-i)+' · '+tone(check.midi);
   set('focus',target);
   text=check.ok?'Der Ton lag im Zielbereich. Wie lange klingt er bei einem weicheren Anschlag nach?':
    check.offset==null?'Hier war kein stabiler Einzelton zu hören. Eine lockere Greifhand auf den übrigen Saiten und ein einzelner Anschlag auf der leeren Saite helfen beim Vergleich.':
    'Der gehörte Ton lag '+Math.abs(check.offset)+' Cent '+(check.offset>0?'über':'unter')+' dem Ziel. War die richtige Saite frei? Ein zweiter Versuch mit den übrigen Saiten gedämpft hilft bei der Einordnung.';
   extra=check.detail;
  }else if(notes.length){
   const n=notes[i];
   left=Math.max(0,notes[Math.max(0,i-1)].time-.14);
   const end=notes[Math.min(notes.length-1,i+1)];
   right=Math.min(duration,end.time+end.duration+.12);
   set('focus',tone(n.midi)+' · '+sec(left)+' – '+sec(right));
   const nearby=data.gestures.filter(g=>g.time>=left&&g.time<=right);
   extra=[...new Set(nearby.map(g=>g.kind))].slice(0,3).join('  /  ');
   const p=stats.points[i];
   const facts=['Dauer '+Math.round(n.duration*1000)+' ms'];
   if(n.cent!=null)facts.push(sign(n.cent)+' Cent');
   if(n.rise!=null)facts.push('Anstieg '+n.rise+' ms');
   if(i)facts.push(p.gap<=50?'Fast lückenlos':'Lücke davor '+p.gap+' ms');
   if(p.offset!=null)facts.push('Raster '+sign(p.offset)+' ms');
   set('detail',facts.join('  ·  '));
   text=lesson(data,stats,i,api);
  }else{
   left=0;right=duration;
   set('focus','Noch keine klare Tonfolge');
   text=data.peak<.005?'Fast nur Stille. Ist das richtige Mikrofon ausgewählt?':'Für die Tonhöhe hilft eine einzelne Melodie ohne Begleitmusik. Ein langsamer Versuch mit etwas Abstand zwischen den Tönen ist leichter auszuwerten.';
  }
  set('gesture',extra);set('advice',text);el('gesture').hidden=!extra;
  el('practice').hidden=!api.practice||(!checks&&!notes.length);
  paint();
 }
 function summarize(){
  if(!data)return;
  quiet();stopSound();
  checks=guided()?stringTest(data.trace,api.latency):null;
  stats=metrics(data,grid.value,bpm(),api.level);
  const columns=el('stats');columns.replaceChildren();point.replaceChildren();
  const add=(label,v)=>{
   const box=document.createElement('div'),head=document.createElement('small'),value=document.createElement('strong');
   head.textContent=label;value.textContent=v;box.append(head,value);columns.append(box);
  };
  if(checks){
   const good=checks.filter(s=>s.ok).length;
   set('message',good+' von 6 Saiten im Zielbereich von ±35 Cent. Unklare Töne bleiben offen.');
   point.hidden=true;
   drawStrings(-1);
   select(Math.max(0,checks.findIndex(s=>!s.ok)));
  }else{
   if(stats){
    add('Töne',data.notes.length);
    add(grid.value==='free'?'Einsatzabstand':'Zum Raster',stats.timing!=null?Math.round(stats.timing)+' ms':stats.spacing!=null?sec(stats.spacing):'–');
    add('Dynamik',data.notes.length>1?stats.spread+' dB':'–');
    add('Anstieg',stats.rise==null?'–':Math.round(stats.rise)+' ms');
    data.notes.forEach((n,i)=>point.add(new Option((stats.pick===i?'★ ':'')+tone(n.midi)+' · '+sec(n.time),i)));
   }
   set('message',stats?'★ markiert eine Stelle zum Nachhören. Ein Unterschied kann auch Absicht sein.':'');
   point.hidden=!stats;
   select(stats?.pick||0);
  }
  controls();
 }
 async function process(blob,isMic,id){
  try{
   if(!blob.size||blob.size>16*1024*1024)throw Error('Hier passt eine Audiodatei bis 16 MB.');
   phase='reading';controls();
   const offline=new OfflineAudioContext(1,1,22050);
   const decoded=await offline.decodeAudioData(await blob.arrayBuffer()).catch(()=>null);
   if(id!==generation||closed)return;
   if(!decoded)throw Error('Diese Aufnahme lässt sich nicht lesen. Mit einer kurzen WAV- oder MP3-Datei klappt es oft.');
   if(!isMic&&decoded.duration>limit+.01)throw Error('Für diese Lektion passt eine einzelne Melodie bis 30 Sekunden.');
   if(guided()&&decoded.duration<lead+5*slot+.45)throw Error('Für den Saitentest fehlen noch Töne. Die Aufnahme endet nach der hohen e-Saite von selbst.');
   sr=decoded.sampleRate;
   const mono=new Float32Array(Math.min(decoded.length,sr*limit));
   for(let ch=0;ch<decoded.numberOfChannels;ch++){
    const channel=decoded.getChannelData(ch);
    for(let j=0;j<mono.length;j++)mono[j]+=channel[j]/decoded.numberOfChannels;
   }
   phase='analyzing';controls();analysis=new AbortController();
   const outcome=await analyze(mono,sr,p=>{if(id===generation)set('clock',Math.round(p*100)+' %')},analysis.signal);
   if(id!==generation||closed)return;
   samples=mono;data=outcome;analysis=null;phase='';live=[];
   summarize();
   if(checks?checks.some(c=>c.offset!==null):!!stats){
    const report={skill:checks?'strings':'listen',label:checks?'Saitentest':'Freies Spiel',bpm:bpm(),
      detail:checks?el('message').textContent:(data.notes.length===1?'1 Ton':data.notes.length+' Töne')+' · '+sec(data.duration)+' · '+tone(data.notes[stats.pick].midi)+' bei '+sec(data.notes[stats.pick].time)};
    if(checks&&checks.every(c=>c.offset!==null))report.score=Math.round(checks.filter(c=>c.ok).length*100/6);
    api.record?.(report);
   }
  }catch(e){if(id===generation&&!closed)fail(e.message||'Die Aufnahme ließ sich nicht auswerten.')}
 }
 function finish(){
  if(phase!=='recording'||!rec)return;
  clearTimeout(timer);cancelAnimationFrame(frame);
  phase='reading';controls();
  if(rec.state!=='inactive')rec.stop();
  stream?.getTracks().forEach(t=>t.stop());
 }
 async function capture(){
  reset();
  const id=generation;
  phase='request';controls();
  try{
   if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder)throw Error();
   await sound();
   if(closed||id!==generation)return;
   const mic=await navigator.mediaDevices.getUserMedia({audio:{autoGainControl:false,noiseSuppression:false,echoCancellation:false},video:false});
   if(id!==generation||closed){mic.getTracks().forEach(t=>t.stop());return}
   stream=mic;
   rec=new MediaRecorder(stream);
   feed=ctx.createMediaStreamSource(stream);meter=ctx.createAnalyser();
   meter.fftSize=ctx.sampleRate>64000?8192:4096;
   feed.connect(meter);
   const signal=new Float32Array(meter.fftSize);
   const chunks=[];
   rec.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)};
   rec.onerror=()=>{if(id===generation)fail('Die Aufnahme wurde unterbrochen. Ein neuer Versuch ist möglich.')};
   rec.onstop=()=>{
    if(id!==generation||closed)return;
    const blob=new Blob(chunks,{type:rec.mimeType});
    release();process(blob,true,id);
   };
   rec.start();
   started=performance.now();phase='recording';controls();
   const length=guided()?lead+slot*strings.length:limit;
   let last=-100;
   function monitor(now){
    if(phase!=='recording'||id!==generation||closed)return;
    if(now-last>36){
     last=now;
     const t=Math.max(0,(now-started)/1000);
     set('clock',sec(t)+' / '+sec(length));
     meter.getFloatTimeDomainData(signal);
     const pitch=BeatNotes.pitch(signal,ctx.sampleRate);
     live.push({t,level:rms(signal),pitch});
     if(guided()){
      const index=Math.floor((t-lead)/slot);
      drawStrings(index);
      set('state',index<0?'Gleich geht’s los':index<6?'Saite '+(6-index)+' · '+tone(strings[index]):'Fertig');
     }else set('state',pitch==null?'Mikrofon an':tone(Math.round(pitch))+' · '+sign(100*(pitch-Math.round(pitch)))+' Cent');
     paint();
    }
    frame=requestAnimationFrame(monitor);
   }
   frame=requestAnimationFrame(monitor);
   timer=setTimeout(finish,length*1000);
  }catch{if(id===generation&&!closed)fail('Mikrofon nicht verfügbar. Ist der Zugriff im Browser erlaubt? Im freien Spiel kannst du auch eine Audiodatei öffnen.')}
 }
 el('record').onclick=()=>{if(phase==='recording')finish();else if(phase)reset();else capture()};
 el('upload').onclick=()=>{quiet();++generation;stopSound();paint();el('file').click()};
 el('file').onchange=()=>{
  const file=el('file').files[0];el('file').value='';
  if(!file||closed)return;
  reset();process(file,false,generation);
 };
 mode.onchange=reset;
 grid.onchange=tempo.onchange=()=>{
  tempo.value=String(bpm());
  controls();summarize();
 };
 point.onchange=()=>select(+point.value);
 chart.onclick=e=>{
  if(!data||phase)return;
  const values=checks||data.notes;
  if(!values.length)return;
  const t=(e.offsetX-42)/(chart.clientWidth-50)*data.duration;
  let i=0;
  values.forEach((v,j)=>{if(v.time<=t)i=j});
  select(i);
 };
 for(const kind of ['play','loop','full'])el(kind).onclick=()=>play(kind);
 el('clear').onclick=reset;
 el('say').onclick=()=>{
  ++generation;quiet();stopSound();paint();
  api.say?.(el('advice').textContent);speak=true;
 };
 el('practice').onclick=()=>{
  ++generation;quiet();stopSound();
  let notes;
  if(checks){
   const selected=checks[selection];
   notes=[0,1,2].map(i=>({time:i*1.5,duration:.93,midi:selected.midi}));
  }else{
   const local=data.notes.slice(Math.max(0,selection-1),selection+2);
   const slower=api.level==='pro'?1.12:api.level==='plus'?1.25:1.45;
   notes=local.map(n=>({time:(n.time-local[0].time)*slower,duration:n.duration*slower,midi:n.midi}));
  }
  if(notes.length)api.practice?.({title:'Hörübung · '+el('focus').textContent,notes});
 };
 el('save').onclick=async()=>{
  if(!data||!api.saveTake)return;
  const old=data;
  el('save').disabled=true;
  let saved=false;
  try{saved=await api.saveTake(wav(samples,sr),guided()?'Saitentest':'Freies Spiel')}catch{}
  if(closed||old!==data)return;
  el('save').disabled=!!saved;
  set('save',saved?'Gesichert':'Erneut sichern');
  if(!saved)set('message','Die Aufnahme konnte nicht gesichert werden.');
 };
 const hide=()=>{
  if(!document.hidden)return;
  if(phase==='recording'||phase==='request')fail('Mikrofon aus. Die Aufnahme wurde beim Wechsel des Fensters beendet.');
  else if(!phase){++generation;quiet();stopSound();paint()}
 };
 document.addEventListener('visibilitychange',hide);
 controls();paint();
 return {close(){
  if(closed)return;
  closed=true;cancel();resize.disconnect();
  document.removeEventListener('visibilitychange',hide);
  if(ctx)ctx.close().catch(()=>{});
  samples=data=stats=checks=null;
  root.replaceChildren();
 }};
};
})();
