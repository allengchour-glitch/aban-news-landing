// Eigene Musik bleibt im Browser. Der Lernstand enthält nur Zahlen und eine Kennung.
(() => {
'use strict';
const names=['C','Cis','D','Dis','E','F','Fis','G','Gis','A','Ais','H'];
const tuning=[64,59,55,50,45,40], strings=['e','H','G','D','A','E'];
const note=m=>names[m%12]+(Math.floor(m/12)-1);
const clamp=(x,lo,hi)=>Math.min(hi,Math.max(lo,x));
const stamp=n=>Math.floor(Math.max(0,n)/60)+':'+String(Math.floor(Math.max(0,n)%60)).padStart(2,'0');
const icons={
 play:'M6 4l13 8-13 8z', pause:'M8 5v14m8-14v14',re:'M4 10a8 8 0 1 1 1 7M4 4v6h6',
 open:'M12 16V3M7 8l5-5 5 5M4 15v5h16v-5',
 mic:'M9 5a3 3 0 1 1 6 0v7a3 3 0 1 1-6 0zM5 10v2a7 7 0 0 0 14 0v-2M12 19v3',
 loop:'M2 10V7h16l-3-3m7 10v3H6l3 3',stop:'M6 6h12v12H6z'};
function svg(name){return '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="'+icons[name]+'"/></svg>'}
function tab(n){
 const row=tuning.findIndex(m=>m<=n.midi);
 return {...n,row,fret:n.midi-tuning[row]};
}
function surface(canvas){
 const w=canvas.clientWidth,h=canvas.clientHeight,d=Math.min(2,devicePixelRatio||1);
 if(canvas.width!==Math.round(w*d)||canvas.height!==Math.round(h*d)){
  canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);
 }
 const c=canvas.getContext('2d');c.setTransform(d,0,0,d,0,0);c.clearRect(0,0,w,h);
 return {c,w,h};
}
const colors=['#f6d098','#eabdb5','#c8b2ee','#85c9e5','#8de0c3','#dcf395'];
globalThis.mountBeatSongs=function(container,memory={},save=()=>{},config={}){
 const root=document.createElement('div');
 container.replaceChildren(root);
 let coach;
 root.innerHTML='<div class="s-line s-top"><div class="s-info"><h1 id="bsTitle"></h1><small id="bsComposer"></small></div>'+
  '<select id="bsList" aria-label="Stück wählen"></select><input type="file" accept="audio/*,.mid,.midi,.mp3,.wav,.m4a,.flac,.ogg" id="bsFile" hidden>'+
  '<button id="bsUpload" class="s-open">'+svg('open')+'Eigene Musik</button></div>'+
  '<p class="s-msg" role="status" id="bsMsg" hidden></p>'+
  '<div class="s-deck"><div class="s-line s-guide"><div class="s-key"><b id="bsNote"></b><span id="bsFret"></span></div><small class="s-time" id="bsTime"></small></div>'+
  '<canvas class="s-lane" id="bsLane" aria-label="Laufende Tabs · Die Zahl auf jeder Saite ist der Bund. Die hohe e-Saite steht oben."></canvas>'+
  '<div class="s-rail"><canvas id="bsWave"></canvas><input type="range" min="0" max="1" step=".01" id="bsSeek" aria-label="Position im Stück"></div>'+
  '<div class="s-line s-controls"><div class="s-flex s-ctrl"><button class="s-play" id="bsPlay">'+svg('play')+'Vorspielen</button>'+
  '<button id="bsCheck">'+svg('mic')+'Ton prüfen</button><button id="bsReset" aria-label="Zum Anfang">'+svg('re')+'Anfang</button></div>'+
  '<div class="s-flex s-tune"><label>Tempo <select id="bsSpeed"><option value=".5">50 %</option><option value=".65">65 %</option><option value=".8">80 %</option><option value="1" selected>100 %</option><option value="1.25">125 %</option></select></label>'+
  '<label>Klang <select id="bsStyle"><option value="clean">Akustik</option><option value="warm">Sanft</option><option value="short">Gedämpft</option><option value="bright">Brillant</option></select></label></div></div></div>'+
  '<div class="s-line s-ribbon"><div class="s-flex"><button id="bsA">Von hier</button><button id="bsB">Bis hier</button><button id="bsLoop" aria-pressed="false">'+svg('loop')+'Schleife</button><button id="bsAll">Ganzes Stück</button></div>'+
  '<span id="bsRegion"></span></div>'+
  '<div class="s-stats">'+[['bsHits','Treffer'],['bsPercent','Tonhöhe richtig'],['bsCents','Abweichung'],['bsOffset','Einsatz']].map(p=>'<div><small>'+p[1]+'</small><strong id="'+p[0]+'">–</strong></div>').join('')+'</div>'+
  '<div class="s-advice"><p class="s-feedback" id="bsAdvice" role="status"></p><button id="bsVoice" hidden>Hinweis anhören</button></div><button id="bsFix" class="s-fix" hidden>Diese Stelle üben</button>'+
  '<p id="bsSaved" class="s-help"></p>'+
  '<details id="bsMaster" class="s-master"><summary>Für Fortgeschrittene <span id="bsFocus"></span></summary>'+
  '<div class="s-work"><div class="s-line"><h2 id="bsPoint"></h2><small id="bsPage"></small></div>'+
  '<p id="bsLesson" aria-live="polite"></p><div class="s-flex">'+
  '<button id="bsNext">Nächster Tipp</button><button id="bsRead" hidden>Tipp anhören</button></div></div></details>'+
  '<details><summary>So liest du die Tabs und die Messwerte</summary><p class="s-help">Oben liegt die dünne e-Saite, unten die dicke E-Saite. Die Zahl zeigt den Bund. 0 heißt leer. Die helle Linie markiert den Einsatz. Jeder Griff ist eine mögliche Lage in Standardstimmung. Die Prüfung hört die Tonhöhe. Die gespielte Saite oder den Finger kann sie daraus nicht sicher ableiten.</p>'+
  '<p class="s-help">Bei der Tonprüfung spielst du allein. Grün bedeutet richtiger Halbton, Orange zeigt einen anderen Ton. Graue Töne bleiben offen. Prozentwerte beziehen sich auf die messbaren Einsätze. Die Abweichung zeigt den Median des absoluten Abstands der Treffer vom Ziel. 100 Cent sind ein Halbton. Der Einsatz ist der mittlere Zeitversatz (Median) der Treffer. Mikrofon, Gerät und Anzeige können ihn verschieben.</p>'+
  '<p class="s-help">Die Analyse liest bis zu drei Minuten einer klaren Melodie. Bei MIDI nimmt sie eine einzelne Oberstimme. Bei einer Band oder mehreren Stimmen können Töne fehlen. Die Aufnahme bleibt im Browser. Gespeichert werden nur Kennung, Stelle, Tempo und die letzte Trefferzahl.</p></details>';
 const $=k=>root.querySelector('#bs'+k);
 const list=$('List'),seek=$('Seek'),source=$('Style'),all=BeatSongs.slice();
 for(const s of all)list.add(new Option(s.title,s.id));
 let song,notes,end,at=0,a=0,b=0,repeat=false,ctx,stream,analyser,frame,feed,output,interval;
 let score=null,stats=null,mid=null,orig=null,clip=null,wave=[],id=0,start=0,from=0,until=0,cursor=0;
 let mode='',job=0,active=true,task,raf=0,last=0,range=[],issue,uploading=false;
 const rate=()=>Number($('Speed').value);
 const msg=t=>{$('Msg').textContent=t;$('Msg').hidden=!t};
 const advise=t=>{$('Advice').textContent=t};
 let ownVoice=null,reading=null,topic=0,personal=null,laneScale=0;
 const missed=new Map();
 function showTip(){
  const tips=BeatPhrasing[song.id]||BeatPhrasing.own;
  const count=tips.length+Number(!!personal);
  const offset=topic-Number(!!personal);
  $('Focus').textContent=personal?'Deine Stelle · '+stamp(personal.time):'3 Spielideen';
  $('Page').textContent=(topic+1)+' / '+count;
  $('Point').textContent=offset<0?personal.title:'Spielidee '+(offset+1);
  $('Lesson').textContent=offset<0?personal.text:tips[offset];
  $('Next').textContent=topic===count-1?'Zum ersten Tipp':'Nächster Tipp';
 }
 $('Next').onclick=()=>{
  quiet();
  topic=(topic+1)%((BeatPhrasing[song.id]||BeatPhrasing.own).length+Number(!!personal));
  showTip();
 };
 $('Master').ontoggle=()=>{if(!$('Master').open&&reading?.key==='Read')quiet()};
 function reflect(){
  let hardest=null;
  stats.results.forEach((result,index)=>{
   const target=range[index];
   if(result==='hit')missed.delete(target.time);
   if(result!=='wrong')return;
   const tries=(missed.get(target.time)||0)+1;
   missed.set(target.time,tries);
   if(!hardest||tries>hardest.tries)hardest={target,tries};
  });
  personal=null;topic=0;
  if(hardest){
   const {target,tries}=hardest, prev=notes[notes.indexOf(target)-1];
   const pos='Saite '+(target.row+1)+(target.fret?', Bund '+target.fret:', leer');
   const title=(prev?note(prev.midi)+' → ':'')+note(target.midi)+' · '+pos;
   let tip;
   if(tries===1)tip='Wie klingt der Zielton ganz allein? Im zweiten Durchgang kommt der Ton danach dazu, falls es einen gibt. Der erste Ton darf dabei genauso ruhig beginnen wie eben.';
   else if(tries===2){
    if(!prev)tip='Wie wäre es mit einem Takt Vorlauf? Die Anschlaghand liegt schon an der Saite, während du innerlich zählst. So lässt sich der erste Ton leise und ohne Nebengeräusch beginnen.';
    else if(prev.midi===target.midi)tip='Zwischen diesen beiden gleichen Tönen darf für einen Moment Ruhe sein. Wenn die Fingerkuppe die Saite vor dem zweiten Anschlag berührt, hörst du zwei getrennte Anfänge. Auch das Mikrofon kann sie dann leichter unterscheiden.';
    else if(prev.row!==target.row)tip='Hier wechselt die Melodie die Saite. Wie klingt der Übergang, wenn du nur die beiden leeren Saiten im selben Rhythmus spielst? Sobald beide gleich laut beginnen, kommen die gegriffenen Töne wieder dazu.';
    else tip='Beide Töne liegen in dieser Tabulatur auf derselben Saite. Ein leiser Wechsel ohne Anschlag zeigt dir, wie klein die Bewegung sein kann. Mit Anschlag hörst du anschließend, ob vor dem Zielton noch ein Zwischenton auftaucht.';
   }else{
    const ideas=[
     prev?'Wie klingt die Stelle, wenn du sie von hinten aufbaust? Erst klingt der Zielton für sich, dann kommt sein Vorgänger dazu und zuletzt die ganze Stelle. In jeder Runde bleibt der Zielton gleich lang.':'Wie klingt ein sehr leiser erster Anschlag im Vergleich zu einem kräftigen? Eine kurze Pause vor dem Anfang hilft dir, den Ton innerlich zu hören.',
     'Eine andere Betonung kann die Bewegung lösen. Erst bekommt der Zielton etwas Gewicht, dann klingt die ganze Gruppe bewusst leise. Bleibt der Abstand zwischen den Anschlägen gleich?',
     'Nach einer kurzen Pause kannst du die Stelle einmal summen und erst dann spielen. Klingt der Zielton so, wie du ihn innerlich gehört hast? Bei einer geschätzten Melodie lohnt sich der Vergleich mit dem Original.'
    ];
    tip=ideas[(tries-3)%ideas.length];
   }
   personal={time:target.time,title,text:tip};
  }
  showTip();
  return hardest?.target;
 }
 function voices(){
  if(!active||!window.speechSynthesis)return;
  ownVoice=speechSynthesis.getVoices().find(v=>v.localService&&/^de[-_]/i.test(v.lang));
  $('Voice').hidden=$('Read').hidden=!ownVoice;
 }
 function quiet(){
  if(!reading)return;
  reading=null;
  window.speechSynthesis.cancel();
  $('Read').textContent='Tipp anhören';
  $('Voice').textContent='Hinweis anhören';
 }
 voices();window.speechSynthesis?.addEventListener?.('voiceschanged',voices);
 for(const [key,section] of [['Voice','Advice'],['Read','Lesson']])$(key).onclick=()=>{
  if(mode||!ownVoice)return;
  if(reading?.key===key){quiet();return}
  quiet();
  const u=new SpeechSynthesisUtterance($(section).textContent);
  reading={key,u};
  $(key).textContent='Vorlesen stoppen';
  u.onend=u.onerror=()=>{if(reading?.u===u){reading=null;$(key).textContent=key==='Read'?'Tipp anhören':'Hinweis anhören'}};
  u.voice=ownVoice;u.lang=ownVoice.lang;speechSynthesis.speak(u);
 };
 const link=(n,enabled)=>{n.disabled=!enabled};
 function update(){
  $('Voice').disabled=$('Read').disabled=!!mode;
  $('Play').innerHTML=mode==='demo'?svg('pause')+'Pause':svg('play')+'Vorspielen';
  $('Check').innerHTML=mode==='test'||mode==='request'?svg('stop')+'Stopp':svg('mic')+'Ton prüfen';
  $('Check').classList.toggle('s-active',mode==='test'||mode==='request');
  link($('Check'),!uploading&&notes.length>0);link($('Play'),!uploading&&(notes.length>0||source.value==='original'));
  $('Loop').setAttribute('aria-pressed',String(repeat));
  $('Region').textContent=stamp(a)+' – '+stamp(b)+' · '+(song.bpm?Math.round(song.bpm*rate())+' BPM':notes.length+' Tonschätzungen');
 }
 function remember(graded){
  if(!song||song.id==='studioStudy')return;
  const row={id:song.id,position:clamp(at,0,end),rate:rate(),hits:graded?.hits||0,total:graded?.attempts||0};
  memory[song.id]={...row,...(!row.total&&memory[song.id]?{hits:memory[song.id].hits,total:memory[song.id].total}:{})};
  try{save(row)}catch{}
  saved();
 }
 function saved(){
  const x=memory[song.id];
  $('Saved').textContent=x?.total?'Letzte Messung · '+x.hits+' von '+x.total+' auswertbaren Tönen getroffen.':'';
 }
 function release(){
  clearInterval(interval);cancelAnimationFrame(raf);
  if(stream)stream.getTracks().forEach(t=>t.stop());
  if(output)output.disconnect();
  if(feed)feed.disconnect();
  if(orig)orig.pause();
  stream=null;analyser=null;feed=null;output=null;
 }
 function stop(store=true){
  quiet();++id;const playing=mode;mode='';release();
  if(store&&playing)remember(stats);
  if(playing==='demo')advise('Pause. Hier kannst du weiterhören oder die Stelle selbst spielen.');
  if(playing==='test'||playing==='request')advise('Mikrofon aus. Du kannst deine Stelle wiederholen.');
  update();paint();
 }
 function resetScore(){
  stats=null;score=null;mid=null;issue=null;
  $('Fix').hidden=true;
  for(const name of ['Hits','Percent','Cents','Offset'])$(name).textContent='–';
 }
 function choose(s){
  if(song)stop();
  song=s;notes=s.notes.map(tab);list.value=s.id;
  // Für schnelle Folgen auf derselben Saite auch auf dem Handy Platz lassen.
  const lastOnString=[];
  laneScale=0;
  for(const n of notes){
   const gap=n.time-lastOnString[n.row];
   if(gap>0)laneScale=Math.max(laneScale,Math.min(370,31/gap));
   lastOnString[n.row]=n.time;
  }
  missed.clear();personal=null;topic=0;showTip();
  $('Title').textContent=s.title;
  $('Composer').textContent=[s.author,s.level,notes.length+' Töne'].join('   ·   ');
  end=Math.max(.8,s.length||0,...notes.map(n=>n.time+n.duration+.15));seek.max=end;
  a=0;b=end;repeat=false;
  const old=memory[s.id];
  at=Number(old?.position)||0;if(at>=end-.25||at<0)at=0;
  $('Speed').value=String(old?.rate||1).replace(/^0\./,'.');
  if(!$('Speed').value)$('Speed').value='1';
  source.querySelector('[value="original"]')?.remove();
  if(s.file&&orig)source.add(new Option('Original','original'));
  source.value=!notes.length&&s.file?'original':'clean';
  wave=s.wave||[];
  resetScore();msg('');saved();update();paint();
  advise('Hör dir die Melodie an. Wenn du bereit bist, spielst du mit „Ton prüfen“ allein.');
 }
 function cleanFile(){
  if(orig){orig.pause();orig.removeAttribute('src');orig.load();orig=null}
  if(clip){URL.revokeObjectURL(clip);clip=null}
 }
 function displayStats(state){
  $('Hits').textContent=state.hits+' / '+state.attempts;
  $('Percent').textContent=state.accuracy===null?'–':state.accuracy+' %';
  $('Cents').textContent=state.cent===null?'–':state.cent+' ct';
  $('Offset').textContent=state.ms===null?'–':'≈ '+(state.ms>0?'+':'')+state.ms+' ms';
 }
 function focus(n){
  a=Math.max(0,n.time-.8);b=Math.min(end,n.time+n.duration+1);repeat=true;
  if(rate()>.65)$('Speed').value='.65';
  source.value='clean';at=a;
 }
 function debrief(){
  stats=score.state(until,true);displayStats(stats);
  const rest=stats.total-stats.attempts;
  const problem=reflect();
  let advice=rest?rest+' von '+stats.total+' Tönen blieben unklar. ':'';
  if(!stats.attempts)advice+='Prüfe das Mikrofon und spiel jeden Ton einzeln.';
  else if(problem){
   issue=problem;
   advice+='Bei '+stamp(issue.time)+' liegt '+note(issue.midi)+' auf Saite '+(issue.row+1)+(issue.fret?' im Bund '+issue.fret+'.':' als Leersaite.');
   if(missed.get(issue.time)>1){
    focus(issue);
    advice+=' Die Schleife ist bei '+Math.round(rate()*100)+' % vorbereitet. Unter „Für Fortgeschrittene“ findest du einen neuen Ansatz.';
   }
   $('Fix').hidden=false;
  }else if(!rest)advice+='Alle Töne getroffen. Probier dieselbe Stelle noch einmal ohne hinzuschauen.';
  else advice+='Alle messbaren Töne getroffen. Dämpfe vor jedem neuen Anschlag kurz ab.';
  if(stats.attempts)coach?.record({skill:'songs',label:song.file?'Eigene Musik':song.title,
   bpm:song.bpm?Math.round(song.bpm*rate()):null,score:stats.accuracy,
   detail:stats.hits+' / '+stats.attempts+' messbare Töne · '+advice},problem?{id:song.id,time:problem.time}:null);
  advise(advice);
 }
 function sound(){
  if(!ctx)ctx=new AudioContext();
  return ctx.resume();
 }
 const clock=()=>mode==='demo'&&source.value==='original'?orig.currentTime:from+(ctx.currentTime-start)*rate();
 function schedule(){
  if(!output||mode!=='demo')return;
  while(cursor<range.length&&range[cursor].time<=clock()+.55*rate()){
   const n=range[cursor++],len=Math.min(n.duration,until-n.time)/rate();
   const when=start+(n.time-from)/rate();
   if(when>=ctx.currentTime-.09)BeatGuitar.play(ctx,output,n.midi,Math.max(ctx.currentTime,when),source.value==='short'?Math.min(.13,len):Math.max(.05,len*.93));
  }
 }
 function playRound(begin,looping=false){
  from=begin;until=b;at=from;cursor=0;resetScore();
  range=notes.filter(n=>n.time+.001>=from&&n.time<until-.001);
  if(mode==='test'){
   if(!range.length){stop(false);advise('In diesem Abschnitt sind keine prüfbaren Töne.');return}
   score=new BeatScore(range,rate());start=ctx.currentTime+1.65;
   advise('Mikrofon an · Spiele jeden Ton auf der hellen Linie. Es läuft keine Begleitung.');
  }else if(source.value==='original'){
   orig.currentTime=from;orig.playbackRate=rate();orig.preservesPitch=true;
   const token=id;orig.play().catch(()=>{if(token===id){stop();msg('Die Originalaufnahme lässt sich hier nicht abspielen.')}});
   advise('Deine Aufnahme läuft. Die Tabs zeigen eine mögliche Melodie.');
  }else{
   const tail=notes.find(n=>n.time<from-.001&&n.time+n.duration>from+.04);
   if(tail)range.unshift({...tail,time:from,duration:tail.time+tail.duration-from});
   start=ctx.currentTime+(looping?0:.12);
   const filter=ctx.createBiquadFilter();
   filter.type=source.value==='warm'?'lowpass':'highshelf';
   filter.frequency.value=source.value==='warm'?1100:2500;filter.gain.value=source.value==='bright'?5:0;
   filter.connect(ctx.destination);output=filter;
   schedule();interval=setInterval(schedule,50);
   advise('Daniel spielt vor. Die Zahlen sind die Bünde. Die 0 ist eine leere Saite.');
  }
  update();raf=requestAnimationFrame(tick);
 }
 function tick(now){
  if(!mode||!active)return;
  at=clock()-(mode==='test'?(coach?.latency()||0)/1000*rate():0);
  if(mode==='test'&&now-last>20){
   last=now;analyser.getFloatTimeDomainData(frame);
   mid=BeatNotes.pitch(frame,ctx.sampleRate);
   score.push(at,mid);stats=score.state(at);displayStats(stats);
  }
  if(at>=until||(mode==='demo'&&source.value==='original'&&orig.ended)){
   at=until;
   if(mode==='test')debrief();
   remember(stats);paint();
   if(repeat&&mode==='demo'){
    release();playRound(a,true);return;
   }
   if(mode==='demo')advise('Vorgespielt. Mit „Ton prüfen“ bist du dran.');
   release();mode='';update();return;
  }
  paint();raf=requestAnimationFrame(tick);
 }
 async function begin(kind){
  if(mode===kind||mode==='request'){stop();return}
  stop();const token=id;
  if(at<a||at>=b-.12)at=a;
  mode='request';msg('');
  try{
   await sound();
   if(token!==id)return;
   if(kind==='test'){
    if(!navigator.mediaDevices?.getUserMedia)throw Error();
    update();advise('Mikrofon wird angefragt …');
    const mic=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false},video:false});
    if(token!==id||!active){mic.getTracks().forEach(t=>t.stop());return}
    stream=mic;feed=ctx.createMediaStreamSource(mic);analyser=ctx.createAnalyser();
    analyser.fftSize=ctx.sampleRate>64000?8192:4096;
    frame=new Float32Array(analyser.fftSize);feed.connect(analyser);
    repeat=false;
   }
   mode=kind;playRound(at);
  }catch{
   if(token!==id)return;
   stop(false);msg(kind==='test'?'Mikrofon nicht verfügbar. Prüfe die Browserfreigabe. Auf dem Handy hilft das Öffnen in einem eigenen Browser.':'Audio nicht verfügbar. Bitte erneut abspielen.');
  }
 }
 function paint(){
  if(!root.isConnected||!root.clientWidth)return;
  const {c,w,h}=surface($('Lane')),pad=w<550?34:46,line=Math.max(75,w*.18);
  const gap=Math.min(55,(h-45)/6),top=(h-gap*5)/2+7;
  const per=Math.max(laneScale,clamp(w/6.5,107,240)*Math.max(1,(song.bpm||80)/100)),x=t=>line+(t-at)*per;
  const y=i=>top+i*gap;
  const live=notes.find(n=>n.time<=at+.05&&n.time+n.duration>at-.01);
  const current=live||notes.find(n=>n.time>=at);
  const bg=c.createLinearGradient(0,0,w,0);
  bg.addColorStop(0,'#0c1816');bg.addColorStop(.4,'#142622');bg.addColorStop(1,'#14201e');
  c.fillStyle=bg;c.fillRect(0,0,w,h);
  c.textAlign='center';c.textBaseline='middle';
  const unit=song.bpm?60/song.bpm:1,sub=unit<.5?2:1;
  for(let i=Math.max(0,Math.floor((at-line/per)/unit));x(i*unit)<w;i++){
   const xx=x(i*unit);if(xx<pad||i%sub)continue;
   c.fillStyle=i%4?'#ffffff0d':'#ffffff21';c.fillRect(xx,27,1,h-41);
   c.fillStyle='#9caea6';c.font='12px system-ui';
   if(xx>pad+18)c.fillText(song.bpm?String(i+1):stamp(i),xx,16);
  }
  if(live){c.fillStyle=colors[live.row]+'10';c.fillRect(pad,y(live.row)-gap*.42,w,gap*.84)}
  for(let i=0;i<6;i++){
   c.fillStyle=colors[i];c.font='bold 15px system-ui';c.fillText(strings[i],pad/2,y(i));
   c.fillStyle=colors[i]+'62';c.fillRect(pad,y(i)-.5,w,1+i*.28);
  }
  c.save();c.beginPath();c.rect(pad,0,w-pad,h);c.clip();
  c.fillStyle='#c6fa8212';c.fillRect(line-13,24,26,h-25);
  c.fillStyle='#dbffa7';c.fillRect(line-1,22,2,h-22);
  c.beginPath();c.moveTo(line-6,19);c.lineTo(line+6,19);c.lineTo(line,25);c.fill();
  for(const n of notes){
   const xx=x(n.time);
   if(xx>w+24)break;
   if(x(n.time+n.duration)<pad-25)continue;
   const yy=y(n.row),r=stats?stats.results[range.indexOf(n)]:null;
   const color=r==='hit'?'#c9ff82':r==='wrong'?'#ff9368':r==='unknown'?'#838d88':colors[n.row];
   c.globalAlpha=n.time<a-.005||n.time>=b ? .18 : n.time+n.duration<at&&!r ? .5 : 1;
   const trail=Math.max(0,(n.duration*per)-15);
   c.fillStyle=color+'55';c.fillRect(xx,yy-3,trail,6);
   if(n===live){c.strokeStyle=color;c.lineWidth=2;c.beginPath();c.arc(xx,yy,16,0,Math.PI*2);c.stroke()}
   c.fillStyle=color;c.beginPath();c.arc(xx,yy,13,0,Math.PI*2);c.fill();
   c.fillStyle='#13221c';c.font='bold 15px system-ui';c.fillText(n.fret,xx,yy+.5);
  }
  c.restore();
  if(mode==='test'&&at<from){
   $('Note').textContent='Bereit · '+Math.ceil((from-at)/rate()*2);
  }else $('Note').textContent=current?note(current.midi):notes.length?'Ende':'Original';
  $('Fret').textContent=current?'Saite '+(current.row+1)+' · '+(current.fret?'Bund '+current.fret:'leer')+(mid!=null&&mode==='test'?'   /   gehört '+note(Math.round(mid)):''):'';
  $('Time').textContent=stamp(Math.max(mode==='test'?from:0,at))+' / '+stamp(end);
  seek.value=Math.max(0,at);
  const rail=surface($('Wave')),p=rail.c,s=rail.w/end;
  p.fillStyle='#96eacc1a';p.fillRect(a*s,6,(b-a)*s,rail.h-12);
  if(wave.length){
   for(let i=0;i<wave.length;i++){const v=wave[i]*16;p.fillStyle=i/wave.length<at/end?'#9edebd':'#56736a';p.fillRect(i/wave.length*rail.w,rail.h/2-v,Math.max(1,rail.w/wave.length-1),2*v)}
  }else for(const n of notes){const v=3+(n.midi-40)*.38;p.fillStyle=n.time<=at?'#bde78e':'#66867e';p.fillRect(n.time*s,rail.h/2-v,Math.max(2,n.duration*s*.82),2*v)}
  p.fillStyle='#d3ff93';p.fillRect(Math.min(rail.w-3,Math.max(0,at)*s),4,3,rail.h-8);
 }
 async function load(file){
  if(!file)return;
  task?.abort();task=new AbortController();const signal=task.signal;
  stop();const n=++job;
  uploading=true;update();msg('Datei wird auf deinem Gerät gelesen …');
  try{
   const midi=/\.midi?$/i.test(file.name);
   if(!file.size||file.size>(midi?4194304:80000000))throw Error(midi?'MIDI bis 4 MB auswählen.':'Bitte eine Audiodatei bis 80 MB auswählen.');
   const data=await file.arrayBuffer();
   const bytes=new Uint8Array(data);let signature=2166136261;
   for(let i=0;i<bytes.length;i+=Math.max(1,Math.floor(bytes.length/65536)))signature=Math.imul(signature^bytes[i],16777619);
   const s={id:'local_'+bytes.length+'_'+(signature>>>0),title:file.name.replace(/\.[^.]+$/,'').slice(0,110),
    author:midi?'MIDI · Melodiestimme':'Eigene Aufnahme',level:midi?'Gitarre':'Schätzung',file:true,bpm:null};
   let notice='';
   if(midi){
    const response=BeatMidi.read(data);
    s.notes=response.notes;s.bpm=response.bpm;
    notice='MIDI · Eine Melodie aus den ersten drei Minuten. '+response.removed+' Noten ausgelassen.';
   }else{
    const reader=new OfflineAudioContext(1,1,22050);
    let audio;
    try{audio=await reader.decodeAudioData(data)}catch{throw Error('Datei nicht lesbar. Probiere MP3, WAV oder MIDI.')}
    if(n!==job||!active)return;
    if(audio.duration>600||!audio.duration)throw Error('Bitte einen Ausschnitt bis zehn Minuten auswählen.');
    s.length=Math.min(audio.duration,180);
    const mono=new Float32Array(Math.min(audio.length,Math.round(180*audio.sampleRate)));
    for(let ch=0;ch<audio.numberOfChannels;ch++){
     const arr=audio.getChannelData(ch);
     for(let j=0;j<mono.length;j++)mono[j]+=arr[j]/audio.numberOfChannels;
    }
    const width=450,peaks=[];
    for(let j=0;j<width;j++){
     let v=0;for(let i=Math.floor(j*mono.length/width);i<(j+1)*mono.length/width;i++)v=Math.max(v,Math.abs(mono[i]));
     peaks.push(v);
    }
    const peak=Math.max(.001,...peaks);s.wave=peaks.map(v=>v/peak);
    s.notes=await BeatNotes.analyze(mono,audio.sampleRate,z=>msg('Melodie wird geprüft · '+Math.round(z*100)+' %'),signal);
    mono.fill(0);
    notice=(audio.duration>180?'Die ersten 3 Minuten. ':'')+(s.notes.length?
     'Geschätzte Melodie. Bei mehreren Stimmen können Töne fehlen oder falsch sein. Unter „Klang“ hörst du das Original.':
     'Keine klare Melodie erkannt. Du kannst das Original und einzelne Stellen anhören.');
   }
   if(n!==job||!active)return;
   cleanFile();
   if(!midi){
    clip=URL.createObjectURL(file);orig=new Audio(clip);orig.preload='auto';
   }
   if(all.at(-1).file){all.pop();list.remove(list.options.length-1)}
   all.push(s);list.add(new Option('Eigene Musik · '+s.title,s.id));
   choose(s);msg(notice);s.notice=notice;
   if(!notes.length)advise('Für Tabs hilft eine einzelne Melodie ohne Begleitung oder eine MIDI-Datei.');
  }catch(e){if(n===job&&active&&e.name!=='AbortError')msg(e.message||'Datei nicht lesbar.')}
  finally{if(n===job){uploading=false;update()}}
 }
 $('Upload').onclick=()=>{stop();$('File').click()};
 $('File').onchange=()=>{const f=$('File').files[0];$('File').value='';load(f)};
 list.onchange=()=>{++job;task?.abort();uploading=false;choose(all.find(s=>s.id===list.value));msg(song.notice||'')};
 $('Play').onclick=()=>begin('demo');
 $('Check').onclick=()=>begin('test');
 const reposition=pos=>{stop();at=clamp(pos,0,end);resetScore();paint();update();remember()};
 $('Reset').onclick=()=>reposition(a);
 seek.oninput=()=>{const position=Number(seek.value);stop(false);at=position;resetScore();paint()};
 seek.onchange=()=>remember();
 $('Speed').onchange=()=>reposition(at);
 source.onchange=()=>reposition(at);
 $('A').onclick=()=>{a=Math.min(at,b-.3);a=Math.max(0,a);reposition(a)};
 $('B').onclick=()=>{if(at<=a+.3){msg('Für das Ende eine spätere Stelle auf der Zeitleiste wählen.');return}b=Math.min(at,end);repeat=true;reposition(a)};
 $('All').onclick=()=>{a=0;b=end;repeat=false;reposition(0)};
 $('Loop').onclick=()=>{if(mode==='test')stop();repeat=!repeat;update()};
 $('Fix').onclick=()=>{
  if(!issue)return;
  focus(issue);reposition(a);begin('demo');
 };
 const hide=()=>{if(document.hidden)stop()};
 const observer=new ResizeObserver(paint);observer.observe($('Lane'));
 document.addEventListener('visibilitychange',hide);
 choose(all.find(s=>s.id==='freude')||all[0]);
 coach=window.mountCoach?.(container,root,{
  pause(){++job;task?.abort();uploading=false;stop()},
  paint,
  song(key){const item=all.find(s=>s.id===key);if(item)choose(item)},
  review(passage){
   const item=all.find(s=>s.id===passage?.id);
   if(!item){
    msg(passage?.id==='studioStudy'?'Die kurze Aufnahme ist nur in der ursprünglichen Sitzung vorhanden. Du kannst sie unter „Mithören“ erneut öffnen.':'Für diese Stelle kannst du deine Datei unter „Eigene Musik“ erneut öffnen.');return;
   }
   if(item!==song)choose(item);
   const n=notes.find(n=>n.time===passage.time);
   if(!n){msg('Die Stelle ist in dieser Fassung nicht verfügbar.');return}
   focus(n);reposition(a);advise('Die Stelle bei '+stamp(n.time)+' ist bereit. Mit „Vorspielen“ hörst du die Schleife.');
  },
  practice(data){
   const tones=data.notes.filter(n=>Number.isInteger(n.midi)&&n.midi>=40&&n.midi<=88&&Number.isFinite(n.time)&&n.time>=0&&n.duration>0);
   if(!tones.length){msg('Die Tonlage liegt außerhalb des angezeigten Griffbretts.');return}
   const id='studioStudy',item={id,notes:tones,title:data.title,author:'Deine Aufnahme',level:'Langsam üben',bpm:null};
   const pos=all.findIndex(t=>t.id===id);
   if(pos!==-1){all.splice(pos,1);list.remove(pos)}
   all.unshift(item);
   list.add(new Option('Eigene Hörübung',id),0);choose(item);
   advise('Das ist die ausgewählte Stelle aus deiner Aufnahme. Die Schätzung ist eine mögliche Melodie. Du kannst sie zuerst mit „Vorspielen“ hören.');
  }
 },config);
 return {go(view){coach?.go(view)},close(){
  if(!active)return;
  active=false;coach?.close();++job;task?.abort();stop();observer.disconnect();cleanFile();ctx?.close();
  document.removeEventListener('visibilitychange',hide);
  window.speechSynthesis?.removeEventListener?.('voiceschanged',voices);
 }};
};
})();
