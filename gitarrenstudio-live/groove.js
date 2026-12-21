// Ein Takt mit acht Achteln. Das Mikrofon erfasst Anschläge, keine Handbewegungen.
(() => {
'use strict';
const kinds=['Kick','Snare','Snap','Slap','Tap','Ghost'];
const tips=[
 'Mit dem weichen Handballen leicht auf die Decke oberhalb der Brücke tippen.',
 'Mit zwei Fingerkuppen kurz auf das Schlagbrett tippen und sofort abfedern. Ohne Schlagbrett geht es auch auf dem Bein.',
 'Die gedämpfte A-Saite mit dem Zeigefinger ganz leicht anheben und gegen die Bünde zurückschnappen lassen.',
 'Mit der Seite des Daumens die gedämpfte Basssaite kurz antippen und direkt abfedern.',
 'Mit einer Fingerkuppe der linken Hand locker auf den Oberschenkel tippen.',
 'Denselben Tap ganz leise spielen. Gleicher Mikrofonabstand hilft beim Vergleichen.'
];
const median=a=>{
 const v=a.slice().sort((x,y)=>x-y), n=v.length;
 return n?(v[(n-1)>>1]+v[n>>1])/2:null;
};
const valid=f=>Array.isArray(f)&&f.length===9&&f.every(Number.isFinite);

// Kurzes Klangprofil aus vier Frequenzbereichen, Rauschanteil, Hüllkurve und Pegel.
function profile(data,start,sr){
 const len=Math.min(Math.round(sr*.095),data.length-start);
 const [a,b,c]=[175,950,3500].map(hz=>1-Math.exp(-2*Math.PI*hz/sr));
 const bands=[0,0,0,0],env=[0,0,0];
 let low=0,mid=0,high=0,cross=0,peak=0;
 for(let i=0;i<len;i++){
  const x=data[start+i];
  low+=a*(x-low);mid+=b*(x-mid);high+=c*(x-high);
  bands[0]+=low**2;bands[1]+=(mid-low)**2;
  bands[2]+=(high-mid)**2;bands[3]+=(x-high)**2;
  if(i&&x*data[start+i-1]<0)cross++;
  env[i<.016*sr?0:i<.042*sr?1:2]+=x*x;
  peak=Math.max(peak,Math.abs(x));
 }
 const energy=env[0]+env[1]+env[2]||1;
 const sum=bands.reduce((a,b)=>a+b,0)||1;
 return [...bands.map(v=>Math.sqrt(v/sum)),Math.min(1,cross*sr/len/14000),
  Math.sqrt(env[0]/energy),Math.sqrt(env[2]/energy),
  Math.min(1,peak/Math.sqrt(energy/len)/14),Math.log10(Math.max(.00001,Math.sqrt(energy/len)))*.42];
}
function detect(samples,sr){
 const hop=Math.max(1,Math.round(sr*.005)),events=[];
 const levels=[];
 for(let i=0;i+hop<=samples.length;i+=hop){
  let power=0;
  for(let j=i;j<i+hop;j++)power+=samples[j]**2;
  levels.push(Math.sqrt(power/hop));
 }
 // 100 ms Sperre gegen Nachschwingen, dann mit dem lokalen Ruhepegel vergleichen.
 let previous=-Infinity;
 for(let i=0;i<levels.length;i++){
  if(i-previous<20)continue;
  const floor=median(levels.slice(Math.max(0,i-12),i))||0;
  const level=levels[i];
  if(level<Math.max(.003,floor*3.2))continue;
  previous=i;
  events.push({time:i*hop/sr,features:profile(samples,i*hop,sr)});
 }
 return events;
}
function classify(features,refs){
 if(!valid(features))return null;
 const rank=kinds.filter(k=>valid(refs[k])).map(kind=>({kind,
  dist:Math.sqrt(features.reduce((s,x,i)=>s+(x-refs[kind][i])**2,0))}))
  .sort((a,b)=>a.dist-b.dist);
 if(rank.length<2||rank[0].dist>.36||rank[1].dist-rank[0].dist<.11)return null;
 return rank[0].kind;
}
function grade(goals,events,step,latency,refs){
 const tolerance=Math.min(.12,step*.42);
 const pending=events.map(e=>({...e,time:e.time-latency/1000}));
 const delays=[],report=[];
 let correct=0,wrong=0,unknown=0;
 for(const goal of goals){
  let match=-1,d=tolerance;
  for(let i=0;i<pending.length;i++){
   const delta=Math.abs(pending[i].time-goal.time);
   if(delta<=d){d=delta;match=i}
  }
  if(match<0){report.push({...goal,ms:null});continue}
  const event=pending.splice(match,1)[0];
  const ms=Math.round((event.time-goal.time)*1000);
  delays.push(ms);
  const heard=goal.kind&&valid(refs[goal.kind])?classify(event.features,refs):null;
  if(!heard)unknown++;
  else if(heard===goal.kind)correct++;
  else wrong++;
  report.push({...goal,ms,heard});
 }
 const hits=delays.length,extra=pending.length;
 return {hits,extra,missed:goals.length-hits,correct,wrong,unknown,report,
  score:Math.round(100*hits/Math.max(1,goals.length+extra)),offset:hits?Math.round(median(delays)):null};
}
const tempoAfter=(bpm,score)=>score<75?Math.max(40,Math.round(bpm*.9)):bpm;
if(typeof module!=='undefined'&&module.exports)module.exports={detect,classify,grade,tempoAfter};

const labels=['1','1 und','2','2 und','3','3 und','4','4 und'];
const hands=['R','R','R','R','L','L'];
const base=[0b00010101,0b01000000,0,0,0,0];
const right=[0b00010001,0b01000100,0,0,0,0];
const left=[0,0,0,0,0b10001000,0b00100010];
const pair=left.map((m,i)=>m|right[i]);
const styles={
 akustik:['Akustik · Leise Akzente',[17,68,0,0,34,128]],
 blues:['Blues · Antwort auf vier',[17,64,4,0,130,0]],
 rock:['Rock · Doppelkick',[49,68,0,0,8,128]],
 latin:['Latin · Gegen den Puls',[9,0,64,16,36,128]]
};
const patterns=[
 ['Drei Kicks und eine Snare',base,'Zähle vier Viertel. Auf eins, zwei und drei kommt die Kick. Auf vier antwortet die Snare.'],
 ['Rechte Hand',[...right],'Wechsle rechts zwischen Kick und Snare. Lass die linke Hand locker ruhen.'],
 ['Linke Hand',[...left],'Zähle laut mit. Die linke Hand tippt nur auf „und“, abwechselnd leise und deutlich.'],
 ['Beide Hände',pair,'Rechts spielt die Viertel. Links antwortet auf jedes „und“. Löse die Hände nach jedem Schlag.'],
 ['Beide · Überlagerung',[17,68,0,0,73,0],'Rechts vier regelmäßige Viertel. Links kommt auf eins, zwei-und und vier dazu. Auf eins und vier treffen sich beide Hände.']
];

// Kurze synthetische Hörbeispiele. Der gespeicherte Vergleichsklang bleibt ein Zahlenprofil.
function sound(context,out,kind,when){
 const index=kinds.indexOf(kind),sr=context.sampleRate;
 const wave=context.createBuffer(1,Math.round(sr*.24),sr),v=wave.getChannelData(0);
 let noise=0;
 for(let i=0;i<v.length;i++){
  const t=i/sr,x=Math.random()*2-1;
  noise+=.37*(x-noise);
  const click=(x-noise),sine=f=>Math.sin(2*Math.PI*t*f);
  let y;
  if(index===0)y=(sine(76+65*Math.exp(-55*t))+.12*noise)*Math.exp(-20*t);
  else if(index===1)y=(.78*click+.45*sine(191))*Math.exp(-24*t);
  else if(index===2)y=(.65*click+.45*sine(1630))*Math.exp(-80*t);
  else if(index===3)y=(noise+.7*click+.32*sine(480))*Math.exp(-43*t);
  else y=(.45*noise+.72*sine(720))*Math.exp(-67*t)*(index===5?.23:1);
  v[i]=.39*y*Math.min(1,i/(sr*.001));
 }
 const src=context.createBufferSource();src.buffer=wave;src.connect(out);src.start(when);
}

globalThis.mountBeatGroove=function(root,api){
 const style=styles[api.style]||styles.akustik;
 const options=[...patterns,[...style,'Erst die Bassschläge hören, dann die Zwischenzählzeiten ergänzen.'],['Mein Groove',null,'Tippe auf ein Feld, um den Schlag ein- oder auszuschalten.']];
 const custom=options.length-1;
 let own=api.load('grooveGrid',base);
 if(!Array.isArray(own)||own.length!==6||!own.every(m=>Number.isInteger(m)&&m>=0&&m<256))own=base;
 const loaded=api.load('grooveRefs',{}),refs={};
 for(const kind of kinds)if(valid(loaded?.[kind]))refs[kind]=loaded[kind];
 let grid=base.slice(),bpm=Math.max(40,Math.min(180,Math.round(api.bpm)||80));
 let ctx,bus,stream,feed,analyser,runner,watchdog,closed=false,seq=0,mode='',last=-1;
 const $=name=>root.querySelector('.grv-'+name);
 root.innerHTML=`
 <section class="grv-box">
 <div class="grv-tools"><h2>Percussion</h2>
 <select class="grv-pattern" aria-label="Rhythmus wählen">${options.map(([title],i)=>'<option value="'+i+'">'+title+'</option>').join('')}</select>
 <label class="grv-tempo">Tempo <input type="number" min="40" max="180" step="1" class="grv-speed" aria-label="Tempo in Schlägen pro Minute"> BPM</label></div>
 <p class="grv-lesson"></p>
 <div class="grv-board">
 <span class="grv-bar">4/4</span>${labels.map((x,i)=>'<b data-col="'+i+'">'+(i%2?'&amp;':x)+'</b>').join('')}
 ${kinds.map((kind,r)=>'<button class="grv-name" data-sound="'+r+'" aria-label="'+kind+' vorhören, '+(hands[r]==='L'?'linke':'rechte')+' Hand">'+kind+' <small>'+hands[r]+'</small></button>'+
 labels.map((text,c)=>'<button class="grv-pad" data-row="'+r+'" data-col="'+c+'" aria-pressed="false" aria-label="'+kind+', Zählzeit '+text+'"></button>').join('')).join('')}
 </div>
 <p class="grv-note">Tippe zum Vorhören auf den Klangnamen. Pro Hand und Spalte passt ein Schlag. R steht für rechts, L für links. Änderungen landen in „Mein Groove“.</p>
 <div class="grv-tools">
 <button class="grv-play">Vorspielen</button><button class="grv-test">Rhythmus prüfen</button>
 <button class="grv-stop" hidden>Stopp</button>
 <label class="grv-auto"><input type="checkbox" checked> Bei Bedarf langsamer</label></div>
 <div class="grv-line"><b class="grv-count" aria-hidden="true">4/4</b><p class="grv-status" role="status"></p></div>
 <div class="grv-result" hidden><p class="grv-score"></p><p class="grv-tone"></p><button class="grv-say">Tipp anhören</button>
 <details class="grv-each"><summary>Alle Einsätze</summary><div class="grv-report"></div></details></div>
 <details class="grv-cal">
 <summary>Eigene Schläge einlernen <span class="grv-total"></span></summary>
 <p>Wähle einen Klang und spiele nach dem Start genau einen Schlag in drei Sekunden. Ab zwei Beispielen vergleiche ich den Klang. Lass den Abstand zum Mikrofon gleich.</p>
 <div class="grv-tools">
 <select class="grv-kind" aria-label="Schlagart zum Einlernen"></select>
 <button class="grv-learn">Schlag einlernen</button>
 <button class="grv-forget">Beispiel löschen</button></div>
 <p class="grv-tip"></p>
 <p class="grv-note">Nur Klangmerkmale bleiben gespeichert. Ähnliche oder überlagerte Klänge bleiben offen. Das Mikrofon erkennt weder die Hand noch die genaue Schlagtechnik.</p>
 </details>
 <details class="grv-method"><summary>Wie zählt die Prüfung?</summary>
 <p>Nach vier stummen Zählzeiten spielst du zwei Takte allein. Jeder Einsatz zählt einmal, auch wenn beide Hände gemeinsam spielen. Der Rhythmuswert teilt die pünktlichen Einsätze durch alle geplanten plus zusätzliche Anschläge. Der Klang zählt separat.</p>
 <p class="grv-window"></p>
 <p>Unter 75 % sinkt das Tempo für den nächsten Versuch um rund 10 %, bis 40 BPM. Bei Stille bleibt das Tempo gleich. Ein leiser Raum hilft, weil auch Geräusche als Schläge zählen können.</p></details>
 </section>`;
 const all=sel=>[...root.querySelectorAll(sel)];
 const pads=all('.grv-pad'),columns=all('[data-col]'),pattern=$('pattern'),kind=$('kind');
 const msg=t=>{$('status').textContent=t};
 const startMessage='Nach vier stummen Zählzeiten spielst du zwei Takte allein.';
 const latency=Math.max(0,Math.min(500,Number(api.latency)||0));
 const step=()=>30/bpm;
 function showTempo(){
  $('speed').value=bpm;
  $('window').textContent='Erlaubter Abstand zum Raster bei '+bpm+' BPM ist ±'+Math.round(Math.min(.12,step()*.42)*1000)+' ms. Der Versatz zeigt den Median der Treffer nach Abzug von '+latency+' ms. Mikrofon und Gerät können den Wert verschieben.';
 }
 function learned(){
  const i=kind.selectedIndex<0?0:kind.selectedIndex;
  kind.replaceChildren(...kinds.map((k,j)=>new Option(k+(refs[k]?' ✓':''),j)));
  kind.selectedIndex=i;
  $('tip').textContent=tips[i];
  $('total').textContent='· '+Object.keys(refs).length+' von 6';
  $('forget').disabled=!!mode||!refs[kinds[i]];
 }
 function paint(){
  for(const pad of pads)pad.setAttribute('aria-pressed',String(!!(grid[pad.dataset.row]&(1<<pad.dataset.col))));
  $('lesson').textContent=options[pattern.value][2];
  const empty=!grid.some(Boolean);
  $('play').disabled=$('test').disabled=!!mode||empty;
  if(!mode&&empty)msg('Setze mindestens einen Schlag ins Raster.');
 }
 function highlight(n){
  if(n===last)return;
  last=n;
  for(const node of columns)node.classList.toggle('grv-now',n===Number(node.dataset.col));
 }
 function lock(){
  for(const control of all('button, select, input'))control.disabled=!!mode;
  $('stop').hidden=!mode;$('stop').disabled=false;
  learned();paint();
 }
 function stop(){
  ++seq;
  clearInterval(runner);clearTimeout(watchdog);
  stream?.getTracks().forEach(t=>t.stop());
  feed?.disconnect();analyser?.disconnect();bus?.disconnect();
  stream=feed=analyser=bus=null;mode='';
  if(!closed){
   highlight(-1);$('count').textContent='4/4';
   $('bar').classList.remove('grv-ready');$('bar').textContent='4/4';lock();
  }
 }
 function change(){
  $('result').hidden=true;msg(startMessage);paint();
 }
 pattern.onchange=()=>{grid=(options[pattern.value][1]||own).slice();change()};
 $('speed').onchange=()=>{
  bpm=Math.max(40,Math.min(180,Math.round(Number($('speed').value))||bpm));
  showTempo();change();
 };
 for(const pad of pads)pad.onclick=()=>{
  const row=Number(pad.dataset.row),bit=1<<pad.dataset.col;
  if(!(grid[row]&bit))hands.forEach((hand,i)=>{if(hand===hands[row])grid[i]&=~bit});
  grid[row]^=bit;
  own=grid.slice();api.save('grooveGrid',own);pattern.value=custom;change();
 };
 kind.onchange=learned;
 $('forget').onclick=()=>{
  const name=kinds[kind.selectedIndex];
  delete refs[name];api.save('grooveRefs',refs);learned();msg('Beispiel für '+name+' gelöscht.');
 };
 function complete(name,events){
  if(name){
   if(events.length!==1){
    msg(events.length?'Mehrere Anschläge gehört. Bitte nur einmal spielen.':'Keinen klaren Schlag gehört. Geh etwas näher ans Mikrofon.');
    return;
   }
   refs[name]=events[0].features;api.save('grooveRefs',refs);learned();
   const n=Object.keys(refs).length;
   const hint=n===1?'Lerne einen zweiten Klang zum Vergleichen ein.':
    classify(refs[name],refs)?'Jetzt kannst du den Rhythmus prüfen.':'Sehr ähnlich zu einem anderen Beispiel. Versuche einen klareren Klangunterschied.';
   msg(name+' eingelernt. '+hint);
   return;
  }
  if(!events.length){msg('Keinen Anschlag erkannt. Prüfe den Mikrofonabstand und versuche es erneut.');return}
  const goals=[];
  for(let i=0;i<16;i++){
   const active=kinds.filter((k,j)=>grid[j]&(1<<(i%8)));
   if(active.length)goals.push({time:i*step(),kind:active.length===1?active[0]:null,index:i});
  }
  const r=grade(goals,events,step(),latency,refs);
  const value=r.offset===null?'': ' · Versatz '+(r.offset>0?'+':'')+r.offset+' ms';
  const score=r.score+' % bei '+bpm+' BPM · '+r.hits+' von '+goals.length+' im Takt · '+r.missed+' verpasst · '+r.extra+' zusätzlich'+value;
  $('score').textContent=score;
  $('tone').textContent='Klangvergleich · '+r.correct+' ähnlich · '+r.wrong+' abweichend · '+r.unknown+' offen';
  const bars=[1,2].map(n=>{
   const section=document.createElement('section'),title=document.createElement('strong');
   title.textContent='Takt '+n;
   section.append(title);return section;
  });
  for(const item of r.report){
   const row=document.createElement('div'),mark=document.createElement('span');
   const planned=item.kind||'Beide Hände';
   row.textContent=labels[item.index%8]+' · '+planned;
   mark.textContent=item.ms===null?'verpasst':(item.ms>0?'+':'')+item.ms+' ms · '+
    (item.heard?'wie '+item.heard:'Klang offen');
   if(item.ms===null||item.heard&&item.heard!==item.kind)mark.className='grv-miss';
   row.append(mark);bars[Math.floor(item.index/8)].append(row);
  }
  $('report').replaceChildren(...bars);
  const problem=r.report.find(item=>item.ms===null||item.heard&&item.heard!==item.kind);
  let tip='Sauber im Takt. Versuche den nächsten Durchgang mit lockeren Schultern.';
  if(problem){
   const place='In Takt '+(problem.index<8?1:2)+' auf „'+labels[problem.index%8]+'“ ';
   tip=place+(problem.ms===null?'fehlt ein pünktlicher Einsatz. Zähle die Achtel laut mit.':
    'klang der Schlag eher nach '+problem.heard+'. '+problem.kind+' war geplant. '+tips[kinds.indexOf(problem.kind)]);
  }else if(r.extra)tip='Einige Anschläge kamen zusätzlich dazu. Lass zwischen den Einsätzen die Hände kurz ruhen.';
  else if(Math.abs(r.offset)>35)tip='Die Einsätze waren meist etwas zu '+(r.offset>0?'spät':'früh')+'. Prüfe die Latenz und zähle die Achtel mit.';
  if(!r.correct&&!r.wrong&&Object.keys(refs).length<2)tip+=' Für den Klangvergleich brauchst du mindestens zwei eigene Beispiele.';
  const next=$('auto').querySelector('input').checked?tempoAfter(bpm,r.score):bpm;
  if(next!==bpm)tip+=' Nächster Versuch mit '+next+' BPM.';
  $('result').hidden=false;msg(tip);
  $('say').onclick=()=>api.say(tip);
  api.record({skill:'groove',label:options[pattern.value][0],bpm,detail:score+' · '+tip,score:r.score});
  bpm=next;showTempo();
 }
 function timeline(zero,now){
  const n=Math.floor((now-zero)/step());
  if(n<0){
   if(mode==='test'){
    const beat=String(Math.max(1,5+Math.floor(n/2)));
    if($('bar').textContent===beat)return;
    $('count').textContent=beat;$('bar').textContent=beat;
    $('bar').classList.add('grv-ready');
   }
   return;
  }
  if(n>=16){highlight(-1);return}
  if(last===n%8)return;
  $('bar').classList.remove('grv-ready');$('bar').textContent='4/4';
  if(mode==='test'&&(n===0||n===8))msg('Mikrofon an · Takt '+(n===0?1:2)+' von 2');
  highlight(n%8);
  $('count').textContent=n%2?'&':String(1+Math.floor((n%8)/2));
 }
 function demo(){
  const zero=ctx.currentTime+.12;
  bus=ctx.createGain();bus.connect(ctx.destination);
  for(let i=0;i<16;i++)grid.forEach((mask,j)=>{
   if(mask&(1<<(i%8)))sound(ctx,bus,kinds[j],zero+i*step());
  });
  msg('Zwei Takte zum Mithören.');
  runner=setInterval(()=>{
   const now=ctx.currentTime;
   timeline(zero,now);
   if(now>=zero+16*step()){stop();msg(startMessage)}
  },20);
 }
 function capture(name){
  feed=ctx.createMediaStreamSource(stream);
  analyser=ctx.createAnalyser();
  analyser.fftSize=16384;feed.connect(analyser);
  const sr=ctx.sampleRate,frame=new Float32Array(analyser.fftSize);
  // Die letzten Samples des Analysers anhand der Audio-Uhr lückenlos zusammenfügen.
  // Nur bis zum Ende eines Versuchs im Speicher halten.
  const lead=.18,zero=ctx.currentTime+(name ? 1.2 : 8*step());
  const length=name?3:16*step();
  const offset=name?0:latency/1000;
  const origin=zero+offset-lead;
  const audio=new Float32Array(Math.ceil((length+lead+.11)*sr));
  let used=0;
  msg(name?'Mikrofon an. Spiele einmal '+name+', sobald „Los“ erscheint.':'Mikrofon an. Vier Schläge einzählen, dann zwei Takte spielen.');
  $('count').textContent=name?'…':'1';
  runner=setInterval(()=>{
   const now=ctx.currentTime;
   if(name)$('count').textContent=now<zero?'…':now<zero+.65?'Los':String(Math.max(1,Math.ceil(zero+length-now)));
   else timeline(zero,now);
   const index=Math.round((now-origin)*sr);
   if(index<=used)return;
   if(index-used>frame.length){
    stop();msg('Die Aufnahme hatte eine Lücke. Bitte wiederholen.');return;
   }
   analyser.getFloatTimeDomainData(frame);
   const end=Math.min(index,audio.length);
   audio.set(frame.subarray(frame.length-index+used,frame.length-index+end),used);
   used=end;
   if(end<audio.length)return;
   stop();
   const events=detect(audio,sr).filter(e=>e.time>=lead-(name?0:.12)&&e.time<lead+length)
    .map(e=>({...e,time:e.time+origin-zero}));
   audio.fill(0);frame.fill(0);
   complete(name,events);
  },20);
 }
 async function begin(action){
  if(mode||closed)return;
  const token=++seq;
  api.say(''); // Während der Messung keine laufende Ansage aufnehmen.
  mode=action;
  lock();$('result').hidden=true;
  const name=mode==='learn'?kinds[kind.selectedIndex]:null;
  msg(action==='demo'?'Wiedergabe startet …':'Bitte das Mikrofon freigeben.');
  try{
   ctx??=new AudioContext();
   if(bus){bus.disconnect();bus=null}
   await ctx.resume();
   if(token!==seq)return;
   if(mode==='demo')demo();
   else{
    const mic=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false},video:false});
    if(token!==seq){mic.getTracks().forEach(t=>t.stop());return}
    stream=mic;
    capture(name);
   }
   watchdog=setTimeout(()=>{if(token===seq){stop();msg('Audio wurde unterbrochen. Starte erneut.')}},1000*(7+24*step()));
  }catch{
   if(token!==seq)return;
   stop();
   msg(action==='demo'?'Wiedergabe nicht verfügbar.':'Mikrofon nicht verfügbar. Prüfe die Freigabe im Browser.');
  }
 }
 for(const button of all('.grv-name'))button.onclick=async()=>{
  if(mode||closed)return;
  const token=seq;
  try{
   ctx??=new AudioContext();
   await ctx.resume();
   if(token!==seq)return;
   if(!bus){bus=ctx.createGain();bus.connect(ctx.destination)}
   sound(ctx,bus,kinds[button.dataset.sound],ctx.currentTime+.02);
   msg(tips[button.dataset.sound]);
  }catch{if(token===seq)msg('Wiedergabe nicht verfügbar.')}
 };
 $('play').onclick=()=>begin('demo');
 $('test').onclick=()=>begin('test');
 $('learn').onclick=()=>begin('learn');
 $('stop').onclick=()=>{stop();msg('Angehalten. Mikrofon aus.')};
 const hide=()=>{if(document.hidden){stop();msg('Pausiert. Mikrofon aus.')}};
 document.addEventListener('visibilitychange',hide);
 const match=options.findIndex(row=>row[0]===api.target);
 if(match>=0){pattern.selectedIndex=match;grid=(options[match][1]||own).slice()}
 showTempo();learned();change();
 return {close(){
  if(closed)return;
  closed=true;stop();
  document.removeEventListener('visibilitychange',hide);
  ctx?.close();root.replaceChildren();
 }};
};
})();
