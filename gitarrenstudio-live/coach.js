(() => {
'use strict';
const tabs=[['home','Heute','M3 11 12 3l9 8v10h-6v-7H9v7H3Z'],['listen','Mithören','M2 10v4m4-9v14m4-16v18m4-15v12m4-10v8m4-6v4'],['songs','Stücke','M9 18V5l12-2v12M9 18a3 3 0 1 1-6 0 3 3 0 1 1 6 0m12-3a3 3 0 1 1-6 0 3 3 0 1 1 6 0'],['groove','Groove','M3 9c0-4 18-4 18 0s-18 4-18 0v9c0 4 18 4 18 0V9M4 11l5 8 4-7 4 7 3-7M4 2l7 5m9-5-7 5'],['band','Band','M2 20v-4l3-2 3 2v4M9 20v-6l3-2 3 2v6m1 0v-4l3-2 3 2v4M12 3a3 3 0 1 1 0 6 3 3 0 1 1 0-6M5 7a2 2 0 1 1 0 4 2 2 0 1 1 0-4m14 0a2 2 0 1 1 0 4 2 2 0 1 1 0-4'],['camera','Kamera','M3 7h5l2-3h4l2 3h5v13H3ZM12 10a3.5 3.5 0 1 1 0 7 3.5 3.5 0 1 1 0-7'],['journal','Verlauf','M3 3v18h18M8 16V9m5 7V5m5 11v-4']];
const safe=v=>String(v??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const btn=(to,title,cls='')=>'<button class="'+cls+'" data-bc="'+to+'">'+safe(title)+'</button>';
const levelNames=['Einstieg','Aufbau','Profi'];
const styleNames=['Akustik','Blues','Rock','Latin'];
const key='beatstudio.kurs.1';
const words=s=>String(s).toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9 ]/g,' ').trim();
function intent(text){
 const s=words(text);
 if(/\b(nicht|kein|keine|stop|stopp|pause|beenden|abbrechen)\b/.test(s))return 'stop';
 if(/\b(fortschritt|verlauf|vergleich|monatsvergleich|monat|besser geworden)\b/.test(s))return 'journal';
 if(/\b(kamera|haltung|korperhaltung|griffhand|bildvergleich)\b/.test(s))return 'camera';
 if(/\b(konzert|buhne|publikum)\b/.test(s))return 'concert';
 if(/\b(band|improvisieren|jam|begleitmusik|begleitung|improvisation)\b/.test(s))return 'band';
 if(/\b(takt|rhythmus|groove|drums|schlagzeug|percussion|perkussion|snare|kick|snap|klopfen)\b/.test(s))return 'groove';
 if(/\b(saiten|saite|verstimmt|leersaiten|stimmen)\b/.test(s))return 'strings';
 if(/\b(stuck|stucke|lied|lieder|songs|song|musikdatei|tabs|hochladen|vorspielen)\b/.test(s))return 'songs';
 if(/\b(hor|hore|horen|zuhoren|zuhorst|anhoren|mikrofon|frei|freies|mithoren|aufnehmen|vibrato|bending|slide)\b/.test(s))return 'listen';
 if(/\b(langsamer|langsameres|schnell|schwer)\b/.test(s))return 'slower';
 if(/\b(schneller|leicht|leichtes)\b/.test(s))return 'faster';
 if(/\b(heute|startseite|tagesplan|jahresplan|training|empfiehl|anfangen)\b/.test(s))return 'home';
 return '';
}
globalThis.BeatIntent=intent;
function calibrate(box,done){
 let running=true,stream,ctx,timer;
 function close(){
  running=false;clearInterval(timer);
  stream?.getTracks().forEach(t=>t.stop());
  if(ctx&&ctx.state!=='closed')ctx.close().catch(()=>{});
 }
 async function run(){
  try{
   ctx=new AudioContext();await ctx.resume();
   if(!running)return;
   const audio=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false},video:false});
   if(!running){audio.getTracks().forEach(t=>t.stop());return}
   stream=audio;
   const ana=ctx.createAnalyser();ana.fftSize=512;ana.smoothingTimeConstant=0;
   ctx.createMediaStreamSource(audio).connect(ana);
   const data=new Float32Array(ana.frequencyBinCount);
   const hz=1350,bin=Math.round(hz*ana.fftSize/ctx.sampleRate);
   const t0=ctx.currentTime,starts=[.75,1.54,2.45,3.22,4.14];
   for(const t of starts){
    const osc=ctx.createOscillator(),amp=ctx.createGain(),when=t0+t;
    osc.frequency.value=hz;
    amp.gain.setValueAtTime(0,when);amp.gain.linearRampToValueAtTime(.13,when+.005);amp.gain.linearRampToValueAtTime(0,when+.075);
    osc.connect(amp);amp.connect(ctx.destination);
    osc.start(when);osc.stop(when+.08);
   }
   const peaks=[];let floor=-92;
   box.textContent='Fünf kurze Töne · kurz ruhig bleiben …';
   timer=setInterval(()=>{
    const dt=ctx.currentTime-t0;
    ana.getFloatFrequencyData(data);
    const db=Math.max(data[bin-1],data[bin],data[bin+1]);
    if(dt<.56)floor=Math.max(floor,db);
    if(dt>.56&&db>Math.max(-68,floor+10)&&db>Math.max(data[bin-4],data[bin+4])+6&&dt-(peaks.at(-1)??0)>.27)peaks.push(dt);
    if(dt>4.75){const ms=BeatPath.delay(peaks,starts);close();done(ms)}
   },8);
  }catch{if(running){close();done(null)}}
 }
 run();return {close};
}
globalThis.mountCoach=function(root,deck,controls,config={}){
 const desktop=!!config.store;
 let saved=config.initial,nonce=0,active=true,current=null,view='',preview,reader=null,recognizer=null,cal=null;
 let saving=Promise.resolve();
 if(!desktop)try{saved=JSON.parse(localStorage.getItem(key))}catch{}
 const C=BeatPath,s=C.restore(saved);
 if(!saved&&C.levels.includes(config.level))s.level=config.level;
 const nav=document.createElement('nav'),main=document.createElement('div'),status=document.createElement('p');
 nav.className='bc-nav';nav.setAttribute('aria-label','Musikunterricht');
 nav.innerHTML=tabs.map(([id,name,path])=>'<button data-bc="'+id+'"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="'+path+'"/></svg>'+name+'</button>').join('');
 main.className='bc-main';status.className='bc-status';status.setAttribute('role','status');
 root.prepend(nav,status,main);
 function issue(){if(active)status.textContent='Speicherung nicht möglich. Dein Training bleibt in dieser Sitzung verfügbar.'}
 function persist(){
  const json=JSON.stringify(s);
  if(desktop)saving=saving.then(()=>config.store(JSON.parse(json))).then(ok=>{if(!ok)issue()}).catch(issue);
  else try{localStorage.setItem(key,json)}catch{issue()}
 }
 function record(data,passage){
  if(data?.skill==='songs'){
   if(passage)s.extras.songReview=passage;
   else delete s.extras.songReview;
  }
  C.record(s,data);persist();
 }
 function say(t){
  if(reader){reader=null;window.speechSynthesis?.cancel()}
  if(!t||!active)return;
  const v=window.speechSynthesis?.getVoices()?.find(v=>v.localService&&/^de[-_]/i.test(v.lang));
  if(!v||!window.SpeechSynthesisUtterance){status.textContent='Keine lokale deutsche Lesestimme verfügbar. '+String(t);return}
  reader=new SpeechSynthesisUtterance(String(t));reader.voice=v;reader.lang=v.lang;
  window.speechSynthesis.speak(reader);
 }
 function clear(){
  ++nonce;
  if(recognizer){recognizer.onresult=recognizer.onend=null;recognizer.abort();recognizer=null}
  cal?.close();cal=null;
  say('');current?.close();current=null;
  main.replaceChildren();status.textContent='';
 }
 function options(values,names,value){
  return values.map((v,i)=>'<option value="'+v+'"'+(v===value?' selected':'')+'>'+names[i]+'</option>').join('');
 }
 function home(){
  const p=C.plan(s,undefined,preview),real=C.plan(s),pro=s.level==='pro',name=C.names[p.skill];
  const goal=s.level==='start'?'Zwei ruhige Wiederholungen':pro?'Drei Varianten mit eigener Phrasierung':'Zwei Durchgänge mit anderem Akzent';

  const details=p.tip+' '+goal+'. '+p.goal;
  const last=s.history.at(-1);
  main.innerHTML='<div class="bc-hero"><div class="bc-key"><span>Tag '+p.n+' / 365</span><span>'+safe(p.category)+'</span></div>'+
   '<h1>'+safe(p.topic)+'</h1><p>'+safe(p.tip)+'</p><div class="bc-row">'+btn('start',p.action+' →','bc-start')+btn('talk','Anhören')+'</div></div>'+
   '<section class="bc-row bc-selector">'+btn('prev','‹')+'<label>Übetag <input type="number" id="bcDay" min="1" max="365" value="'+p.n+'"></label>'+btn('next','›')+btn('now','Mein Tag')+'<small>'+(p.n===real.n&&real.done?'Heute geübt':'')+'</small></section>'+
   '<div class="bc-columns"><section class="bc-card"><small>Deine Stunde · '+p.speed+' BPM</small><h2>'+safe(name)+'</h2><p>'+safe(p.goal)+'</p><b>'+goal+'</b><p class="bc-help">Ein neuer Tag beginnt nach einer Übung und einer Nacht. Vorblättern ändert den Lernstand nicht.</p>'+
   btn('challenge',s.badges.includes(p.n)?'Zusatzaufgabe geschafft ✓':'Freiwillige Zusatzaufgabe')+'<div id="bcExtra" hidden><p>Wie klingt die Stelle nach einem stillen Takt? Eine zweite Runde aus dem Gedächtnis ist dein eigener Hörtest.</p>'+btn('badge','Für mich geschafft')+'</div></section>'+
   '<section class="bc-card"><small>Daniel empfiehlt</small><h2>'+(p.weak?'Noch einmal in Ruhe':last?'Am Ball bleiben':'Einfach losspielen')+'</h2><p>'+safe(p.weak?C.names[p.weak.skill]+' · '+p.weak.label+'. Zwei Durchgänge lagen unter 75 %. Ein kurzes Stück bei geringerem Tempo hilft beim Vergleich.':last?last.detail||last.label:'Eine kurze Melodie genügt. Ich zeige dir einen Übergang, den du gezielt wiederholen kannst.')+'</p>'+
   '<div class="bc-row">'+btn('review',p.weak?'Stelle üben':'Freies Spiel','bc-start')+btn('strings','Saiten prüfen')+'</div></section></div>'+
   '<section class="bc-card"><h2>Deine Musik</h2><div class="bc-fields">'+
   '<label>Spielstufe<select id="bcLevel">'+options(C.levels,levelNames,s.level)+'</select></label>'+
   '<label>Begleitung<select id="bcStyle">'+options(C.styles,styleNames,s.style)+'</select></label>'+
   '<label>Grundtempo<input type="number" min="45" max="135" step="1" id="bcTempo" value="'+s.bpm+'"></label>'+
   '<label>Lieblingsstück<select id="bcFav"><option value="">Noch offen</option>'+options(BeatSongs.map(x=>x.id),BeatSongs.map(x=>safe(x.title)),s.favorite)+'</select></label></div>'+
   '<div class="bc-row">'+btn('favorite','Lieblingsstück öffnen')+btn('concert','Zum Konzert')+btn('voice','Mit Daniel sprechen')+'</div><p class="bc-help">Stil, Niveau, Fortschritt und Tempo bleiben auf diesem Gerät. Die Spracherkennung nutzt nur lokal verfügbare deutsche Sprachpakete.</p></section>'+
   '<details class="bc-card"><summary>Tonverzögerung · '+s.latency+' ms</summary><p>Bei mittlerer Lautstärke ohne Kopfhörer hört das Mikrofon fünf kurze Töne aus den Lautsprechern. Der Schätzwert hilft bei der Tonprüfung und beim Groove. Nach einem Gerätewechsel lohnt sich eine neue Messung.</p><div class="bc-row">'+btn('measure','Verzögerung messen')+btn('reset','Zurücksetzen')+'</div><p id="bcLag" role="status"></p></details>';
  const get=id=>main.querySelector('#bc'+id);
  main.querySelector('[data-bc="prev"]').disabled=p.n===1;main.querySelector('[data-bc="next"]').disabled=p.n===365;
  get('Day').onchange=()=>{preview=Number(get('Day').value)||real.n;go('home')};
  for(const [key,id] of [['style','Style'],['level','Level'],['favorite','Fav'],['bpm','Tempo']]){
   get(id).onchange=()=>{s[key]=key==='bpm'?Math.max(45,Math.min(135,Math.round(+get(id).value||72))):get(id).value;persist();go('home',null,false)};
  }
  main.onclick=e=>{
   const k=e.target.closest('[data-bc]')?.dataset.bc;
   if(k==='talk')say(details);
   if(k==='voice')speak();
   if(k==='start'){
    go(p.skill,p.target);
    if(p.skill==='songs'&&s.favorite)controls.song(s.favorite);
   }
   if(k==='review'){
    if(p.weak?.skill==='songs'){
     go('songs');controls.review(s.extras.songReview);
    }else go(p.weak?.skill||'listen',p.weak?.skill==='groove'?p.weak.label:'');
   }
   if(k==='favorite'){if(!s.favorite){get('Fav').focus();status.textContent='Ein Lieblingsstück kannst du in der Liste auswählen.'}else{go('songs');controls.song(s.favorite)}}
   if(k==='next'||k==='prev'||k==='now'){preview=k==='now'?undefined:p.n+(k==='next'?1:-1);go('home')}
   if(k==='challenge')get('Extra').hidden=!get('Extra').hidden;
   if(k==='badge'){
    if(!s.badges.includes(p.n))s.badges.push(p.n);
    persist();go('home',null,false);
   }
   if(k==='strings'||k==='concert')go(k);
   if(k==='measure'){
    if(recognizer){recognizer.abort();recognizer=null}
    if(cal){cal.close();cal=null;get('Lag').textContent='Messung beendet.';e.target.textContent='Verzögerung messen';return}
    say('');get('Lag').textContent='Warten auf das Mikrofon …';e.target.textContent='Abbrechen';
    cal=calibrate(get('Lag'),ms=>{
     cal=null;e.target.textContent='Verzögerung messen';
     if(ms==null)get('Lag').textContent='Kein eindeutiges Echo. Die bisherige Einstellung bleibt erhalten.';
     else{s.latency=ms;persist();get('Lag').textContent='Gemessen und gespeichert · '+ms+' ms';main.querySelector('summary').textContent='Tonverzögerung · '+ms+' ms'}
    });
   }
   if(k==='reset'){cal?.close();cal=null;s.latency=0;persist();get('Lag').textContent='Ausgleich aus.';main.querySelector('summary').textContent='Tonverzögerung · 0 ms';main.querySelector('[data-bc="measure"]').textContent='Verzögerung messen'}
  };
 }
 async function speak(){
  const Speech=window.SpeechRecognition||window.webkitSpeechRecognition;
  const ticket=nonce;
  const fallback='Lokale Spracherkennung fehlt. Über die Schaltflächen erreichst du alle Übungen.';
  if(cal||recognizer)return;
  say('');
  try{
   if(!Speech?.available||!('processLocally' in Speech.prototype)){status.textContent=fallback;return}
   const ready=await Speech.available({langs:['de-DE'],processLocally:true});
   if(ticket!==nonce||recognizer||cal||document.hidden)return;
   if(ready!=='available'){status.textContent=fallback;return}
   const rec=recognizer=new Speech();rec.lang='de-DE';rec.processLocally=true;rec.continuous=false;
   status.textContent='Daniel hört zu …';
   rec.onresult=e=>{
    if(rec!==recognizer)return;
    const k=intent(e.results[0][0].transcript);
    if(k==='slower'||k==='faster'){s.bpm=Math.min(135,Math.max(45,s.bpm+(k==='slower'?-5:5)));persist();go('home')}
    else if(k)go(k==='stop'?'home':k);
    else status.textContent='Gitarre, Groove oder lieber heute mit der Band spielen?';
   };
   rec.onerror=()=>{if(recognizer===rec)status.textContent='Kein Sprachwunsch erkannt.'};
   rec.onend=()=>{if(recognizer===rec){recognizer=null;if(status.textContent==='Daniel hört zu …')status.textContent=''}};
   rec.start();
  }catch{recognizer=null;status.textContent=fallback}
 }
 function go(to,target='',scroll=true){
  if(!active)return;
  if(to==='concert'){to='band';target='concert'}
  if(to==='strings'){to='listen';target='strings'}
  if(!tabs.some(row=>row[0]===to))return;
  if(view==='songs'&&to!=='songs')controls.pause();
  clear();view=to;main.onclick=null;
  deck.hidden=to!=='songs';main.hidden=!deck.hidden;
  for(const b of nav.children){
   if(b.dataset.bc===to)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');
  }
  if(scroll&&nav.getBoundingClientRect().top<0)nav.scrollIntoView({block:'start'});
  if(to==='songs'){controls.paint();return}
  if(to==='home'){home();return}
  if(to==='journal'){current=BeatJournal.journal(main,s,desktop);return}
  const ticket=nonce;
  const level=s.level;
  const api={style:s.style,level,bpm:C.tempo(s,target==='strings'?'strings':to),latency:s.latency,target:target||'free',
   say(t){if(ticket===nonce)say(t)},
   load(k,base){return Object.hasOwn(s.extras,k)?s.extras[k]:base},
   save(k,v){if(ticket===nonce&&/^[a-z][a-zA-Z0-9]{1,31}$/.test(k)){s.extras[k]=v;persist()}},
   record(r){if(ticket===nonce)record(r)},
   practice(data){if(ticket===nonce&&data?.notes?.length){go('songs');controls.practice(data)}},
   saveTake(blob,label){return ticket===nonce?BeatJournal.saveTake(desktop,blob,label):Promise.resolve(false)}
  };
  const factory={listen:window.mountBeatListen,groove:window.mountBeatGroove,camera:window.mountBeatCamera,band:window.mountBeatBand}[to];
  const area=document.createElement('div');area.className='bc-area';main.append(area);
  current=factory(area,api);

 }
 nav.onclick=e=>{const b=e.target.closest('button');if(b&&b.dataset.bc!==view)go(b.dataset.bc)};
 function visibility(){
  if(!document.hidden)return;
  // Die Übungen stoppen ihre eigenen Medien. Ein mobiler Dateidialog
  // darf den geöffneten Bereich und die Aufnahme nicht verwerfen.
  say('');
  if(view==='home'&&(cal||recognizer))go(view,'',false);
  if(view==='journal')main.querySelectorAll('audio').forEach(a=>a.pause());
 }
 document.addEventListener('visibilitychange',visibility);
 go(config.view||'songs',null,false);
 return {go,close(){active=false;clear();document.removeEventListener('visibilitychange',visibility)},record,latency:()=>s.latency,
  stopVoice(){say('')}};
};
})();
