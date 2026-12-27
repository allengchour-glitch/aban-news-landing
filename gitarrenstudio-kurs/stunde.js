/* Zwei Takte aus der eigenen Datei. Das Suno-Fenster bleibt unabhängig.
   Wiedergabe und Hand nutzen dieselbe Uhr. Beim Mittippen zählt die lokale Zeit. */
(()=>{
'use strict';
const $=id=>document.getElementById(id), list=sel=>[...document.querySelectorAll(sel)];
const press=(id,x)=>$(id).setAttribute('aria-pressed',String(x));
const text=(id,s)=>{const el=$(id);if(el.textContent!==s)el.textContent=s};
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const pattern='KKKN', labels=['Kick','Kick','Kick','Snare'];
let scene,view='lehrer',mode='beat',bpm=64,session=null,raf,token=0,ctx,kit;
let drums=true,half=false,track=null,offset=0,estimate=null,volume,sourceVersion=0,taps=[];
let guide,coach;
const nodes=new Set(), pads=[];
const local=()=>track&&mode==='file';
const speed=()=>local()&&half?bpm/2:bpm;
const length=()=>480/bpm;
let accompany=false,syncId=0,syncBeat;
const anchor='Drei Kicks, eine Snare';
const base=()=>mode==='file'&&track?'Schleife · 2 Takte':mode==='suno'?'Mit dem Song zählen':anchor;
function draw(beats=null,voice=null,seconds=0,camera=view,cue){
  if(!scene)return;
  if($('person').getAttribute('aria-pressed')!==String(camera==='lehrer')){press('person',camera==='lehrer');press('hand',camera==='rechts')}
  try{scene.draw(camera,beats,cue?.bpm||speed(),voice,seconds,cue)}
  catch(e){scene.dispose();scene=null;noGraphics()}
}
function noGraphics(){$('scene').hidden=$('camera').hidden=$('dots').hidden=true;$('fallback').hidden=false}
function activate(idx=-1,bar=-1){
  pads.forEach((p,i)=>p.classList.toggle('on',i===idx));
  list('.bar').forEach((n,i)=>n.classList.toggle('active',bar===i));
}
function reset(){
  coach?.leave();guide?.leave();
  token++;syncId++;syncBeat=null;cancelAnimationFrame(raf);
  for(const n of nodes){try{n.stop();n.disconnect()}catch(_){}}
  nodes.clear();session=null;volume=null;
  activate();text('phase',base());text('error','');
  $('go').querySelector('span').textContent='Zeig mir den Beat';
  $('go').querySelector('svg').style.display='';
  text('loop',local()?'Mit Song spielen':'Mitspielen');
  text('tip','Sprachtipp');
  taps=[];text('startFile','Ab hier spielen');text('tap','1 · 2 · 3 · 4   Takt tippen');
  draw();
}
function info(){
  text('tempo',String(Math.round(speed()*100)/100).replace('.',',')+' BPM');
  $('bpm').value=bpm;
  $('minus').disabled=bpm<=40;$('plus').disabled=bpm>=200;
  text('drums',drums?'Beat an':'Beat aus');press('drums',drums);
  press('half',half);
  text('loop',local()?'Mit Song spielen':'Mitspielen');
  text('phase',base());
}
function fail(msg){reset();text('error',msg)}
function soundContext(){
  if(!ctx){
    const Audio=window.AudioContext||window.webkitAudioContext;
    if(!Audio)throw Error();
    ctx=new Audio({latencyHint:'interactive'});
  }
  return ctx;
}
function raw(str){
  const data=atob(str.slice(str.indexOf(',')+1)),arr=new Uint8Array(data.length);
  for(let k=0;k<data.length;k++)arr[k]=data.charCodeAt(k);
  return arr.buffer;
}
async function sounds(){
  const c=soundContext();
  const resume=c.resume();
  if(!kit){
    const bank={141:DRUMMINGSTIMME[0],142:DRUMMINGSTIMME[1]};
    for(const k in Daniel)if(Daniel[k].audio)bank[k]=Daniel[k].audio;
    for(const k of ['K','N','click','accent','n6','n5','n4','n3','n2','n1'])bank[k]=KLANG[k];
    let holz=window.KORPUS_STUDIO||window.KORPUS;
    try{if(localStorage.getItem('aban.korpus.v1')==='natur')holz=window.KORPUS}catch(_){}
    for(const k of ['K','N']) holz?.[k]?.forEach((ton,i)=>{bank[k+i]=ton});
    kit=Promise.all(Object.entries(bank).map(async ([id,data])=>[id,await c.decodeAudioData(raw(data))]))
      .then(Object.fromEntries).catch(e=>{kit=null;throw e});
  }
  await resume;
  return kit;
}
function play(buffer,at,gain=1,rate=1,repeat=false,skip=0){
  const n=ctx.createBufferSource(),g=ctx.createGain();
  n.buffer=buffer;n.playbackRate.value=rate;n.loop=repeat;g.gain.value=gain;
  n.connect(g).connect(ctx.destination);nodes.add(n);
  n.onended=()=>{n.disconnect();g.disconnect();nodes.delete(n)};
  n.start(at,skip);return {node:n,gain:g.gain};
}
// Die Sprachpause um die vier Zahlen entfernen. Bei schnellen Tempi
// den Ton möglichst natürlich belassen und das Zeitfenster der Lippen anpassen.
function countClip(input,beat){
  const pcm=input.getChannelData(0),rate=input.sampleRate;
  let a=0,b=pcm.length;
  while(a<b&&Math.abs(pcm[a])<.008)a++;
  while(b>a&&Math.abs(pcm[b-1])<.005)b--;
  const first=Math.max(0,a-Math.ceil(rate*.009)),end=Math.min(pcm.length,b+Math.ceil(rate*.02));
  if(end<=first)throw Error();
  const word=ctx.createBuffer(1,end-first,rate);
  word.copyToChannel(pcm.subarray(first,end),0);
  return {word,offset:first/rate,rate:Math.max(1,word.duration/(beat*.96))};
}
function schlag(buf,key,i){
  return buf[key+(i%4)] || buf[key];
}
function buildLoop(buf){
  const dur=length(),size=Math.round(dur*ctx.sampleRate),loop=ctx.createBuffer(2,size,ctx.sampleRate);
  const n=local()&&half?4:8;
  for(let ch=0;ch<2;ch++){
    const channel=loop.getChannelData(ch);
    for(let i=0;i<n;i++){
      const sample=schlag(buf,pattern[i%4],i+Math.floor(i/4)),data=sample.getChannelData(Math.min(ch,sample.numberOfChannels-1));
      const pos=Math.round(i*size/n);
      for(let j=0;j<data.length;j++)channel[(pos+j)%size]+=data[j];
    }
  }
  return loop;
}
function songSlice(){
  const start=Math.round(offset*track.sampleRate),len=Math.round(length()*track.sampleRate);
  const loop=ctx.createBuffer(Math.min(2,track.numberOfChannels),len,track.sampleRate);
  for(let ch=0;ch<loop.numberOfChannels;ch++){
    const x=loop.getChannelData(ch);x.set(track.getChannelData(ch).subarray(start,start+len));
    const fade=Math.round(track.sampleRate*.003);
    for(let j=0;j<fade;j++){x[j]*=j/fade;x[len-1-j]*=j/fade}
  }
  return loop;
}
function update(){
  const t=session;if(!t)return;
  const stamp=t.tapped?performance.now()/1000:ctx.currentTime-Math.min(.15,ctx.outputLatency||0);
  const secs=stamp-t.start,beats=(t.tapped?Math.max(0,secs):secs)*speed()/60;
  if(t.single!=null){
    if(secs>=.74){reset();return}
    const idx=t.single;activate(idx);
    text('phase',labels[idx]+' · '+(idx+1));
    draw(idx+clamp(secs*.72,0,.52),null,0,'rechts');
  }else if(t.prompt&&stamp<t.begin){
    text('phase',t.tip?'So bleibst du im Takt':'Hör zuerst zu');
    draw(null,t.prompt,Math.max(0,stamp-t.voiceAt),'lehrer');
  }else if(t.tip||(!t.loop&&beats>=8)){
    reset();return;
  }else if(beats<0){
    const n=clamp(Math.floor(4+beats),0,3),word=t.words[n];
    activate(n);text('phase','Zähl mit · '+(n+1));
    draw(beats,154+n,Math.max(0,word.offset+(stamp-word.at)*word.rate),'lehrer');
  }else{
    const idx=Math.floor(beats)%4,bar=Math.floor(beats*(t.song&&half?2:1)/4)%2;
    activate(idx,t.song?bar:-1);
    text('phase',t.tapped?'Dein Puls · '+(idx+1):(t.loop&&!t.song?(drums?'Drumming':'Nur Klick'):'Takt '+(bar+1))+' · '+labels[idx]);
    draw(beats,null,0, t.demoView||(t.demo?'rechts':view));
  }
  raf=requestAnimationFrame(update);
}
async function run(kind,idx){
  const prev=session;
  reset();
  if(prev&&prev.kind===kind&&idx==null)return;
  const id=token,t=session={kind,loop:kind==='loop',demo:kind==='demo',tip:kind==='tip',single:idx};
  if(t.demo||t.tip||t.loop){
    $('go').querySelector('span').textContent='Stopp';
    $('go').querySelector('svg').style.display='none';
  }
  if(t.loop){text('loop','Stopp');text('startFile','Stopp')}
  if(t.tip)text('tip','Stopp');
  try{
    const bank=await sounds();if(id!==token)return;
    if(idx!=null){
      t.start=ctx.currentTime+.03;
      play(schlag(bank,pattern[idx],idx),t.start,.62);
    }else{
      t.song=!!(t.loop&&local());
      const loop=buildLoop(bank),music=t.song?songSlice():null;
      t.voiceAt=ctx.currentTime+.07;
      t.prompt=t.demo?141:t.tip?142:0;
      t.begin=t.voiceAt;
      if(t.prompt){
        play(bank[t.prompt],t.voiceAt,.87);
        t.begin+=bank[t.prompt].duration+.14;
      }
      const beat=60/speed();t.start=t.begin+beat*4;
      if(!t.tip){
        t.words=Array.from({length:4},(_,i)=>{
          const {word,offset,rate}=countClip(bank[154+i],beat),at=t.begin+i*beat;
          play(word,at,.75,rate);play(bank[i?'click':'accent'],at,.32);return {at,rate,offset};
        });
        if(music)volume=play(music,t.start,Number($('level').value)/100,music.duration/length(),true).gain;
        t.perc=play(loop,t.start,(t.demo||drums) ? .56 : 0,loop.duration/length(),true);
        if(t.demo)t.perc.node.stop(t.start+beat*8);
        else if(!t.song){
          const pace=Math.round(beat*ctx.sampleRate*4);
          const click=ctx.createBuffer(1,pace,ctx.sampleRate);
          for(let i=0;i<4;i++)click.copyToChannel(bank[i?'click':'accent'].getChannelData(0),0,Math.round(i*pace/4));
          t.click=play(click,t.start,drums?0:.54,click.duration/(beat*4),true);
        }
      }
    }
    update();
  }catch(e){if(id===token)fail('Ton nicht verfügbar. Öffne die Übung in Chrome, Safari oder Edge.')}
}
function setTempo(v){
  if(!Number.isFinite(v)){info();return}
  const old=bpm;reset();bpm=clamp(Math.round(v*10)/10,40,200);
  if(local()&&track.duration+1e-6<length()){
    bpm=old;text('error','Für zwei Takte ist die Datei bei diesem Tempo zu kurz.');
  }
  info();if(local())setOffset(offset);
}
function method(which){
  if(which===mode)return;
  if(mode==='file'&&!track)clearTrack();
  reset();mode=which;$('coachPanel').hidden=which!=='beat';$('lessonStart').hidden=which!=='beat';
  const hash=which==='file'?'#datei':which==='suno'?'#suno':'';
  if(hash!==location.hash){
    try{history.replaceState(history.state,'',location.pathname+location.search+hash)}catch(_){}
  }
  if(which==='file')storage?.restore();
  $('player').hidden=$('general').hidden=which==='suno';
  $('sync').hidden=which!=='suno';
  accompany=false;press('accompany',false);text('accompany','Ton aus');
  for(const b of list('[data-mode]')){
    const active=b.dataset.mode===which;
    b.setAttribute('aria-pressed',String(active));$(b.dataset.mode).hidden=!active;
  }
  if(which!=='suno')unload();
  $('tones').hidden=!local();
  if(local()&&track.duration<length())bpm=clamp(Math.ceil(480/track.duration),40,200);
  info();if(local())setOffset(offset);
}
function unload(){
  const frame=$('external').querySelector('iframe');
  if(frame)frame.remove();netz();
}
function netz(){
  const offline=navigator.onLine===false;
  $('load').disabled=offline;
  $('load').hidden=offline||!!$('external').querySelector('iframe');
  $('keinNetz').hidden=!offline;
}
window.addEventListener('online',netz);
window.addEventListener('offline',netz);
netz();
$('load').onclick=()=>{
  reset();unload();
  const frame=document.createElement('iframe');
  frame.title='Do You Get It ? ? ? von VEGAN GELA';
  frame.src='https://suno.com/embed/b6657f1b-473f-483e-b66d-79bd6a6c0d75';
  frame.allow='encrypted-media; fullscreen';
  frame.referrerPolicy='strict-origin-when-cross-origin';$('external').append(frame);$('load').hidden=true;
};
function markTime(e){
  const now=performance.now();
  return e&&e.timeStamp>0&&Math.abs(now-e.timeStamp)<1000 ? Math.min(now,e.timeStamp)/1000 : now/1000;
}
// Der Suno-Player ist eine getrennte Seite. Es werden nur die Zeitpunkte
// der Berührungen ausgewertet. Keine Daten oder Audiosignale aus dem Player.
async function syncSound(){
  const version=++syncId;
  if(syncBeat){try{syncBeat.node.stop()}catch(_){}syncBeat=null}
  if(!accompany||!session?.tapped)return;
  try{
    const b=await sounds();
    if(version!==syncId||!session?.tapped||!accompany)return;
    const clip=buildLoop(b),period=60/bpm;
    const now=performance.now()/1000,latency=Math.min(.16,ctx.outputLatency||0);
    const phase=(now-session.start)/period;
    const first=Math.ceil(phase+(.04+latency)/period);
    const wait=(first-phase)*period-latency;
    syncBeat=play(clip,ctx.currentTime+wait,.38,clip.duration/length(),true,clip.duration*((first%8+8)%8)/8);
  }catch(e){if(version===syncId)text('error','Kein Ton. Du kannst mit der Handanzeige weiterüben.')}
}
$('accompany').onclick=()=>{
  accompany=!accompany;
  press('accompany',accompany);text('accompany',accompany?'Ton an':'Ton aus');
  syncSound();
};
function tap(event){
  const now=markTime(event);
  const delta=taps.length?now-taps.at(-1):Infinity;
  if(delta<.25)return;
  if(delta>1.55||session&&!session.tapped)reset();
  taps.push(now);
  const n=taps.length;
  if(n<4){activate(n-1);text('tap','Noch '+(4-n)+(n===3?' Schlag':' Schläge'));return}
  const p=(now-taps[Math.max(0,n-9)])/Math.min(8,n-1);
  const target=60/p;
  if(target<40||target>200){reset();text('tapInfo','Tippe die Viertel zwischen 40 und 200 BPM.');return}
  bpm=Math.round(10*target)/10;info();
  if(!session){session={kind:'tap',loop:true,tapped:true};$('go').querySelector('span').textContent='Stopp';$('go').querySelector('svg').style.display='none'}
  session.start=now-(n-1)%4*60/bpm;
  text('tap','Weiter tippen · '+String(bpm).replace('.',',')+' BPM');
  text('tapInfo','Die Hand folgt deinen Schlägen. Liegt die Eins daneben, tippe „Eins jetzt“ auf den nächsten Taktanfang.');
  syncSound();cancelAnimationFrame(raf);raf=requestAnimationFrame(update);
}
$('tap').onpointerdown=e=>{if(e.isPrimary&&e.button===0)tap(e)};
$('tap').onclick=e=>{if(e.detail===0)tap(e)};
$('resetTap').onclick=()=>{reset();text('tapInfo','Zähl vier gleichmässige Schläge ab der Eins.')};
$('shift').onclick=e=>{
  const now=markTime(e);
  reset();taps=[now];session={kind:'tap',loop:true,tapped:true,start:now};
  $('go').querySelector('span').textContent='Stopp';$('go').querySelector('svg').style.display='none';
  text('tapInfo','Die Eins ist gesetzt. Tippe im Puls weiter, um das Tempo zu ändern.');syncSound();update();
};
// Einfache Umkehrung auf G, H und der hohen e-Saite mit kurzen Griffwegen.
function triad(root,minor){
  const notes=[root,(root+(minor?3:4))%12,(root+7)%12];
  let best=null,score=Infinity;
  for(const g of notes)for(const h of notes)for(const e of notes){
    if(new Set([g,h,e]).size!==3)continue;
    const frets=[(g+5)%12,(h+1)%12,(e+8)%12];
    const held=frets.filter(Boolean);
    const stretch=held.length?Math.max(...held)-Math.min(...held):0;
    const s=stretch*1.7+Math.max(...frets)+held.length*.32;
    if(s<score){score=s;best=frets}
  }
  return best;
}
function oneBass(note){
  const frets=[4,9,2].map(n=>(12+note-n)%12);
  const f=Math.min(...frets);
  return [6-frets.indexOf(f),f];
}
function ring(notes){
  if(!session?.song)reset();const id=token;
  sounds().then(b=>{
    if(id!==token)return;
    const now=ctx.currentTime+.03;
    for(const [s,f] of notes)play(b['n'+s],now,.65/Math.sqrt(notes.length),2**(f/12));
  }).catch(()=>{if(id===token)fail('Ton nicht verfügbar.')});
}
function suggest(){
  const bars=Akkord.analyse(track,offset,bpm,2);$('bars').replaceChildren();
  bars.forEach(({bass,chord},i)=>{
    const div=document.createElement('div');div.className='bar';
    const head=document.createElement('h3');
    head.textContent='Takt '+(i+1)+'  ·  '+clock(offset+i*length()/2);
    div.append(head);
    const add=(title,tip,notes,tab)=>{
      const btn=document.createElement('button');btn.className='note';
      const detail=document.createElement('span'),h=document.createElement('b'),p=document.createElement('small'),tabEl=document.createElement('pre');
      h.textContent='▶   '+title;p.textContent=tip;detail.append(h,p);
      tabEl.textContent=tab;btn.append(detail,tabEl);btn.onclick=()=>ring(notes);div.append(btn);
    };
    if(bass!=null){
      const [s,f]=oneBass(bass);
      const name=['','','','','D','A','E'][s];
      add('Bass '+Akkord.namen[bass],(s===6?'Tiefe ':'')+name+'-Saite · '+(f?f+'. Bund':'leer'),[[s,f]],name+' ──'+f+'──');
    }
    if(chord){
      const {root,minor}=chord,[g,h,e]=triad(root,minor);
      const fret=f=>f?'Bund '+f:'leer';
      add(Akkord.namen[root]+(minor?'-Moll':'-Dur'),'G '+fret(g)+', H '+fret(h)+', e '+fret(e),[[3,g],[2,h],[1,e]],'e ──'+e+'──\nH ──'+h+'──\nG ──'+g+'──');
    }
    if(!chord){
      const p=document.createElement('p');p.className='small';
      p.textContent=bass==null?'Keine klare Tonhöhe. Bleib beim Rhythmus.':'Akkord unklar. Probiere zuerst nur den Basston.';div.append(p);
    }
    $('bars').append(div);
  });
}
function clock(s){
  const cs=Math.round(s*100);return Math.floor(cs/6000)+':'+String(Math.floor(cs/100)%60).padStart(2,'0')+','+String(cs%100).padStart(2,'0');
}
function drawWave(){
  const c=$('signal'),p=c.getContext('2d'),w=c.width,h=c.height;
  const a=track.getChannelData(0);
  p.clearRect(0,0,w,h);p.fillStyle='#9aada7';
  for(let i=0;i<w;i++){
    const end=Math.floor((i+1)*a.length/w);let amp=0;
    for(let j=Math.floor(i*a.length/w);j<end;j+=Math.max(1,Math.floor(a.length/w/800)))amp=Math.max(amp,Math.abs(a[j]));
    const height=Math.max(2,h*Math.min(.97,Math.sqrt(amp)*.96));p.fillRect(i,(h-height)/2,1,height);
  }
}
let pending;
function setOffset(value,quick=false){
  if(!local())return;
  const max=Math.max(0,track.duration-length());
  offset=clamp(value,0,max);
  $('seek').max=max;$('seek').value=offset;
  $('range').style.left=(100*offset/track.duration)+'%';
  $('range').style.width=(100*length()/track.duration)+'%';
  text('readout',clock(offset)+' – '+clock(offset+length()));
  text('fileHint',half?'Die Tonspur bleibt im Originaltempo. Ein Schlag der Hand dauert jetzt zwei Viertel.':'Tippe auf „Mit Song spielen“. Wenn die Eins nicht sitzt, verschiebe den Anfang. Verändere das Tempo nur, wenn der Puls abweicht.');
  storage?.update();
  cancelAnimationFrame(pending);
  if(quick)pending=requestAnimationFrame(()=>{if(local())suggest()});else suggest();
}
$('seek').oninput=()=>{reset();setOffset(Number($('seek').value),true)};
$('level').oninput=()=>{if(volume)volume.setTargetAtTime(Number($('level').value)/100,ctx.currentTime,.012)};
for(const b of list('[data-shift],[data-sec]'))b.onclick=()=>{
  reset();setOffset(offset+('shift'in b.dataset?Number(b.dataset.shift)*length()/2:Number(b.dataset.sec)));
};
$('backBeat').onclick=()=>{reset();setOffset(offset-60/bpm)};
$('nextBeat').onclick=()=>{reset();setOffset(offset+60/bpm)};
$('startFile').onclick=()=>{const start=session?.kind!=='loop';run('loop');if(start)$('practice').scrollIntoView({block:'nearest'})};
$('align').onclick=()=>{reset();if(estimate)bpm=estimate.bpm;info();setOffset(estimate?.offset??0)};
$('half').onclick=()=>{reset();half=!half;info();setOffset(offset)};
$('choose').onclick=()=>{reset();$('source').click()};
const storage=window.SongAblage?.({open:openTrack,clear:clearTrack,position:()=>({offset,bpm,half})});
function clearTrack(){
  reset();sourceVersion++;track=null;estimate=null;offset=0;half=false;
  storage?.select(null);
  $('source').value='';$('tones').hidden=$('adjustFile').hidden=true;
  $('bars').replaceChildren();text('fileStatus','');text('choose','MP3 oder WAV wählen');info();
}
$('clear').onclick=clearTrack;
$('source').onchange=event=>openTrack(event.target.files[0]);
async function openTrack(f,point){
  if(!f||mode!=='file')return;
  clearTrack();const id=sourceVersion;
  if(!/\.(mp3|wav)$/i.test(f.name)||!f.size||f.size>80000000){text('fileStatus','Wähle eine MP3 oder WAV bis 80 MB.');return}
  text('fileStatus','Ich suche den Puls im Song …');
  try{
    const data=await f.arrayBuffer();
    if(id!==sourceVersion)return;
    const header=new Uint8Array(data,0,12);
    const code=String.fromCharCode(...header);
    const wav=code.startsWith('RIFF')&&code.endsWith('WAVE');
    const mp3=code.startsWith('ID3')||(header[0]===255&&(header[1]&230)===226);
    if(!wav&&!mp3)throw Error();
    const buf=await soundContext().decodeAudioData(data);
    if(id!==sourceVersion)return;
    if(buf.duration<2.4||!Number.isFinite(buf.duration)){text('fileStatus','Der Ausschnitt ist zu kurz. Wähle mindestens zwei volle Takte.');return}
    const result=SongPuls.analyse(buf);
    if(id!==sourceVersion)return;
    reset();estimate=result;track=buf;
    bpm=clamp(Math.max(result?.bpm??bpm,Math.ceil(480/buf.duration)),40,200);
    if(result&&result.bpm<bpm)estimate=null;
    text('choose','Andere Datei wählen');
    text('fileStatus',f.name+' · '+(estimate?'Tempo geschätzt auf '+String(bpm).replace('.',',')+' BPM. Prüfe die Eins.':'Kein sicherer Puls. Stell das Tempo von Hand ein.'));
    $('tones').hidden=!local();$('adjustFile').hidden=false;
    const previous=Number.isFinite(point?.bpm)&&point.bpm>=40&&point.bpm<=200&&
      Number.isFinite(point?.offset)&&480/point.bpm<=track.duration+1e-6;
    if(previous){
      bpm=point.bpm;half=point.half===true;
      text('fileStatus',f.name+' · Letzte Übungsstelle geladen.');
    }
    info();drawWave();
    offset=previous?point.offset:(estimate?.offset??0);
    if(local())setOffset(offset);
    storage?.select(f);
  }catch(e){if(id===sourceVersion){clearTrack();text('fileStatus','Die Datei konnte nicht gelesen werden. Wähle eine abspielbare MP3 oder WAV.')}}
}
for(let i=0;i<4;i++){
  const b=document.createElement('button');
  const n=document.createElement('b');n.textContent=i+1;b.append(n,labels[i]);b.className=i<3?'gold':'pink';
  b.onclick=()=>run('hit',i);$('pads').append(b);pads.push(b);
}
for(const b of list('[data-mode]'))b.onclick=()=>method(b.dataset.mode);
$('person').onclick=()=>camera('lehrer');
$('hand').onclick=()=>camera('rechts');
function camera(v){
  if(guide?.active()){guide.angle(v);return}
  view=v;press('person',v==='lehrer');press('hand',v==='rechts');
  if(session)session.demoView=v;
  if(!session&&!guide?.active())draw();
}
$('low').onclick=()=>run('hit',0);
$('high').onclick=()=>run('hit',3);
$('go').onclick=()=>session?reset():run('demo');
$('tip').onclick=()=>run('tip');
$('loop').onclick=()=>run('loop');
$('minus').onclick=()=>setTempo(bpm-5);
$('plus').onclick=()=>setTempo(bpm+5);
$('bpm').onchange=()=>setTempo($('bpm').valueAsNumber);
$('drums').onclick=()=>{
  drums=!drums;press('drums',drums);text('drums',drums?'Beat an':'Beat aus');
  setMix();
};
function setMix(){
  if(session?.loop&&session.perc)session.perc.gain.setTargetAtTime(drums ? .56 : 0,ctx.currentTime,.012);
  if(session?.click)session.click.gain.setTargetAtTime(drums ? 0 : .54,ctx.currentTime,.012);
}
document.addEventListener('visibilitychange',()=>{if(document.hidden){if(guide.active())guide.pause();else if(session)reset()}});
window.addEventListener('pagehide',()=>{reset();unload()});
window.addEventListener('resize',()=>{if(!session&&!guide?.active())draw()});
// Geführte Stunde. Die Zeit der Tonspur bestimmt die Bewegung, auch beim Spulen.
guide=(()=>{
  const plan=JSON.parse($('lessonPlan').textContent);
  const {chapters,events,subs,duration}=plan,audio=$('narrator'),range=$('lessonSeek');
  const key='guitar.getit.unterricht.v1',reduce=matchMedia('(prefers-reduced-motion: reduce)');
  const fmt=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0');
  const pct=x=>clamp(x,0,1);
  const lessonEl=$('lessonStart'),caption=$('cap');
  let active=false,frame=0,idx=-1,chapter=-1,override=null,answer=0,completed=false;
  let busy=false,visible=false,wasAt=0,lastStored=-1,currentUrl,serial=0,selecting=false,shouldResume=false;
  const deck=[],regular=['player','general','methods','beat','lessonStart'],course=['lessonHead','lessonControls','courseList'];
  for(const [id,lip] of Object.entries(plan.lips))Daniel[id]={...Daniel[id],lip};
  Object.assign(Artikulation,plan.marks);
  range.max=duration;
  const durationText=fmt(duration);
  lessonEl.querySelector('small').textContent=durationText;
  text('lessonLength',durationText);
  function remember(mark,force=false){
    if(!Number.isFinite(mark))return;
    const tick=Math.floor(mark);
    if(tick===lastStored&&!force)return;
    lastStored=tick;wasAt=mark;
    try{localStorage.setItem(key,JSON.stringify({time:mark,visible}))}catch(_){}
  }
  try{
    const cached=JSON.parse(localStorage.getItem(key));
    if(cached&&Number.isFinite(cached.time)&&cached.time>0&&cached.time<duration-.5)wasAt=cached.time;
    visible=cached?.visible===true;
  }catch(_){}
  press('lessonSubs',visible);
  function startLabel(){
    lessonEl.querySelector('span').textContent=wasAt>=1?'Unterricht fortsetzen':'Unterricht starten';
    lessonEl.querySelector('small').textContent=wasAt>=1?'ab '+fmt(wasAt):durationText;
  }
  startLabel();
  chapters.forEach((ch,i)=>{
    const b=document.createElement('button');
    b.dataset.chapter=i;b.type='button';
    const number=document.createElement('small'),name=document.createElement('span'),time=document.createElement('time');
    number.textContent=String(i+1).padStart(2,'0');name.textContent=ch.title;time.textContent=fmt(ch.start);
    b.append(number,name,time);$('partList').append(b);deck.push(b);
    b.onclick=()=>goTo(ch.start,true);
  });
  function restore(){
    pads.forEach((b,i)=>{b.disabled=false;b.className=i<3?'gold':'pink';b.lastChild.data=labels[i]});
    activate();
  }
  function show(on){
    for(const id of regular)$(id).hidden=on;
    for(const id of course)$(id).hidden=!on;
    document.body.classList.toggle('guided',on);
    if(on)pads.forEach(p=>p.disabled=true);
    else{
      restore();startLabel();
      for(const id of ['cueLabel','cap','question'])$(id).hidden=true;
      info();
    }
  }
  function leave(){
    if(!active)return;
    serial++;active=false;busy=false;selecting=false;
    cancelAnimationFrame(frame);
    if(!audio.paused)audio.pause();
    remember(completed?0:audio.currentTime,true);
    idx=chapter=-1;override=null;answer=0;show(false);
  }
  function pause(){
    if(!active)return;
    serial++;busy=false;shouldResume=false;
    audio.pause();cancelAnimationFrame(frame);remember(completed?0:audio.currentTime,true);paint();
  }
  function playGuide(){
    if(!active)return;
    const ver=++serial;
    busy=true;
    const onError=()=>{
      if(ver!==serial||!active)return;
      busy=false;text('error','Die Tonspur konnte nicht starten. Tippe auf Fortsetzen oder öffne die Datei in Chrome oder Safari.');paint();
    };
    text('error','');
    try{
      audio.play().then(()=>{if(active&&ver===serial){busy=false;paint()}}).catch(onError);
    }catch(_){onError()}
    paint();
  }
  function goTo(pos,focus=false,run=true){
    if(!active)return;
    idx=-1;completed=false;override=null;answer=0;
    audio.currentTime=clamp(pos,0,duration-.035);
    remember(audio.currentTime,true);
    if(run)playGuide();else paint();
    if(focus)$('practice').scrollIntoView({block:'nearest'});
  }
  function start(){
    if(active)return;
    reset();
    active=true;completed=false;answer=0;show(true);
    try{
      if(!currentUrl){
        const embedded=$('lessonAudio');
        currentUrl=embedded.dataset.source||URL.createObjectURL(new Blob([raw(embedded.textContent.trim())],{type:'audio/mpeg'}));
        audio.src=currentUrl;
      }
      goTo(wasAt,true);
    }catch(_){leave();text('error','Unterricht nicht verfügbar. Öffne die heruntergeladene Datei im Browser.')}
  }
  function showChapter(e){
    chapter=e.chapter;
    text('lessonName',chapters[chapter].title);
    text('lessonNumber',(chapter+1)+' / '+chapters.length);
    text('lessonNext',chapter+1===chapters.length?'Zum Song':'Weiter');
    deck.forEach((b,i)=>b.setAttribute('aria-current',String(chapter===i)));
  }
  function beatLabels(pattern,offset=0,target='',hide=false){
    for(let i=0;i<4;i++){
      const b=pads[i],j=(i+4-offset)%4;
      const k=target[j]&&target[j]!=='.'?target[j]:pattern[j];
      const cls=hide||!k||k==='.'?'quiet':k==='N'?'pink':'gold';
      b.className=cls+(target[j]&&target[j]!=='.'&&!hide?' mine':'');
      b.lastChild.data=hide?'·':k==='N'?'Snare':k==='K'?'Kick':'–';
    }
  }
  function oneCaption(voice,stamp){
    const cues=subs[voice]||[];
    let line='';
    for(const [at,s] of cues){if(at>stamp+.03)break;line=s}
    return line;
  }
  function ease(v){v=pct(v);return v*v*(3-2*v)}
  // Bei der gesprochenen Demonstration liegen die Aufschläge auf den Silben.
  const gestures={
    213:{from:1.6,to:6.3,at:[4.20],pattern:'K'},
    216:{from:3.95,to:9.4,at:[8.30],pattern:'N'},
    219:{from:2.88,to:4.90,at:[3.216,3.518,3.785,4.052],pattern:'KKKN'},
    220:{from:1.75,to:8.0,at:[2.64,7.26],pattern:'NK'}
  };
  function gesture(g,s,cue){
    const n=g.at.findIndex(t=>t>s);
    cue.pattern='.'+g.pattern+'.';
    if(n<0)return g.at.length+Math.min(.99,s-g.at.at(-1));
    if(!n)return Math.max(0,1+s-g.at[0]);
    return n+(s-g.at[n-1])/(g.at[n]-g.at[n-1]);
  }
  function paint(){
    cancelAnimationFrame(frame);
    if(!active)return;
    const t=clamp(audio.currentTime,0,duration);
    if(!selecting)range.value=t;
    text('lessonTime',fmt(t));range.setAttribute('aria-valuetext',fmt(t)+' von '+durationText);
    const playing=!audio.paused&&!completed;
    text('lessonPause',completed?'Nochmal':playing||busy?'Pause':'Fortsetzen');
    let k=idx;
    if(k<0||t<events[k].start||t>=events[k].end){
      k=events.findIndex(x=>x.end>t);if(k<0)k=events.length-1;
    }
    const e=events[k],dt=t-e.start,remain=e.end-t;
    const count=e.kind==='count',say=e.kind==='voice',slow=e.kind==='slow';
    const quiz=e.kind==='quiz'||e.kind==='wait';
    const fill=e.kind==='fill';
    const next=events[k+1];
    const stamp=dt+(e.offset||0);
    if(idx!==k){
      if(!count||events[idx]?.kind!=='count')override=null;
      idx=k;
      if(chapter!==e.chapter)showChapter(e);
      if(!quiz&&e.voice!==222)answer=0;
      const upcoming=count?events[k+4-e.number]:null;
      const hit=slow?e.pattern[1]:null;
      beatLabels(hit?(hit==='K'?'K...':'...N'):e.pattern||upcoming?.pattern||'KKKN',e.first||0,
        e.target||upcoming?.target||'',quiz||upcoming?.kind==='quiz');
    }
    if(!completed&&playing)remember(t);
    const cue={bpm:e.bpm||64,pattern:e.pattern||'....',once:true,motionTime:t,
      listen:e.listen||quiz,listenDelay:next?.listen?remain:Infinity};
    let beats=null,view=e.view||'lehrer',label='',i=-1,phase='',tempo='',action='',line='',voice=e.voice;
    if(say){
      phase='Daniel erklärt';line=oneCaption(voice,stamp);
      if(voice===222&&stamp>1.25&&stamp<7)label=!answer?'Lösung · Takt 2':answer===2?'Richtig · Takt 2':'Es war Takt 2';
      if(voice===168&&stamp>.65&&stamp<7.55){
        view='links';label='Griffhand · locker dämpfen';
        cue.damp=reduce.matches?1:Math.min(ease((stamp-.7)/1.2),1-ease((stamp-3.2)/.8)+ease((stamp-4.9)/1.16));
      }
      const g=gestures[voice];
      if(g&&stamp>=g.from&&stamp<g.to){
        cue.bpm=60;view='rechts';beats=gesture(g,stamp,cue);
        for(let m=0;m<g.at.length;m++)if(stamp>=g.at[m]&&stamp-g.at[m]<.23)i=g.pattern[m]==='N'?3:g.pattern==='KKKN'?m:0;
      }
      const wide=next&&next.kind!=='voice';
      cue.pullback=reduce.matches?0:Math.max(.12*(1-ease(dt/1.35)),wide?ease(1-remain/1.7)*.68:0);
    }else if(count){
      i=e.number;beats=-4+i+dt*e.bpm/60;
      phase='Zähl mit · '+(i+1);tempo=e.bpm+' BPM';
      line=oneCaption(voice,stamp);
      const p=events[k+4-i];
      cue.pattern=p?.pattern||'....';
      if(p?.listen||p?.kind==='quiz')cue.pattern='....';
      cue.pullback=reduce.matches?1:ease((4+beats)/3.25);
    }else if(slow){
      beats=e.lead+dt*e.slow;
      cue.motionTime=e.start+dt*e.slow;
      const on=beats>=1,note=e.pattern[1];
      i=on?(note==='N'?3:0):-1;phase=note==='N'?'Snare · beide Kuppen':'Kick · Handballen';
      action='slow';label='Zeitlupe   ¼×';tempo=!on?'Ausholen':beats<1.13?'Kontakt':'Lösen';
    }else if(quiz){
      const waiting=e.kind==='wait';
      phase=waiting?(answer?'Antwort gewählt':'Deine Wahl'):'Hör genau hin';
      if(!waiting){
        beats=dt*e.bpm/60;i=Math.floor(beats)%4;
        label='Takt '+(Math.floor(beats/4)+1);
      }
    }else{
      beats=dt*e.bpm/60;
      const j=Math.min(Math.floor(beats),e.pattern.length-1);i=(j+(e.first||0))%4;
      const countBars=e.pattern.length/4,bar=Math.floor(j/4)+1;
      tempo=e.bpm+' BPM';
      phase=e.kind==='bridge'?'Drei · vier · eins · zwei':countBars>1?'Takt '+bar+' / '+countBars:'Zählzeit '+(i+1);
      label=fill?'Du spielst die Vier':e.listen?'Jetzt du':e.kind==='bridge'?'Übergang':'Spiel mit';
      if([1,7,25,27,30].includes(k))label='Schau zu';
      if(e.listen||fill)action='answer';
    }
    if(completed){
      phase='Stunde geschafft';label='';tempo='';i=-1;line='';voice=null;beats=null;view='lehrer';cue.listen=true;
    }
    if(!line&&!completed){
      line=slow?phase+' · '+tempo:quiz?'In welchem Takt fehlt die Snare?':fill?'Ergänze die Snare auf der Vier.':e.listen?'Dein Einsatz · '+(e.target.startsWith('KKK')?'drei Kicks, eine Snare':e.target[0]==='K'?'Kick auf eins':'Snare auf vier'):say||count?'':label;
    }
    const ask=e.kind==='wait'||e.kind==='quiz'&&beats>=4;
    $('question').hidden=!ask;
    if(ask)for(const b of list('[data-answer]'))b.setAttribute('aria-pressed',String(Number(b.dataset.answer)===answer));
    if(!playing&&!completed&&!busy){label='Pausiert';action=''}
    $('cueLabel').hidden=!label;
    text('cueLabel',label);$('cueLabel').dataset.action=action;
    text('phase',phase);text('tempo',tempo);
    caption.hidden=!visible;text('cap',line||' ');
    activate(i);
    draw(beats,voice,Math.max(0,stamp),override||view,cue);
    if(playing&&!document.hidden)frame=requestAnimationFrame(paint);
  }
  lessonEl.onclick=start;
  $('lessonPause').onclick=()=>{
    if(completed)goTo(0);
    else if(!audio.paused||busy)pause();
    else playGuide();
  };
  $('lessonExit').onclick=()=>reset();
  $('lessonReplay').onclick=()=>goTo(chapters[Math.max(0,chapter)].start);
  $('lessonNext').onclick=()=>{if(chapter+1<chapters.length)goTo(chapters[chapter+1].start);else openSong()};
  $('lessonSubs').onclick=()=>{visible=!visible;press('lessonSubs',visible);remember(completed?0:audio.currentTime,true);paint()};
  $('again').onclick=()=>goTo(0,true);
  function openSong(){reset();method('suno');$('methods').scrollIntoView({block:'nearest'})}
  $('toSong').onclick=openSong;
  for(const b of list('[data-answer]'))b.onclick=()=>{answer=Number(b.dataset.answer);paint()};
  range.addEventListener('pointerdown',()=>{selecting=true;shouldResume=!audio.paused;audio.pause()});
  range.oninput=()=>{
    completed=false;idx=-1;answer=0;
    audio.currentTime=clamp(Number(range.value),0,duration-.06);paint();
  };
  function release(){
    if(!selecting)return;
    selecting=false;
    if(shouldResume)playGuide();else paint();
    shouldResume=false;
  }
  range.onchange=release;range.onpointerup=release;range.onpointercancel=release;
  range.onblur=release;
  audio.onseeked=()=>{if(active)paint()};
  audio.onpause=()=>{if(active&&!audio.ended){remember(audio.currentTime,true);paint()}};
  audio.onplaying=()=>{if(active){busy=false;paint()}};
  audio.onended=()=>{if(active){completed=true;remember(0,true);paint()}};
  audio.onerror=()=>{if(active){busy=false;text('error','Die Tonspur lässt sich hier nicht öffnen. Nutze die MP3 oder einen anderen Browser.')}};
  function target(t){
    if(!active||audio.paused||completed||audio.seeking)return null;
    const pos=audio.currentTime+t*audio.playbackRate;
    const e=events.find(x=>pos>=x.start-.16&&pos<x.end-.16);
    if(!e||!['play','fill','bridge'].includes(e.kind))return null;
    const p=e.target||e.pattern;
    const dt=60/e.bpm,j=Math.round((pos-e.start)/dt);
    if(j<0||j>=p.length||p[j]==='.')return {rest:true};
    return {delta:(pos-e.start-j*dt)/audio.playbackRate,beat:(j+(e.first||0))%4,slot:e.start+'-'+j};
  }
  function command(id){
    if(id==='pause')pause();
    else if(id==='resume'){if(completed)goTo(0);else if(audio.paused)playGuide()}
    else if(id==='restart')goTo(0);
    else if(id==='repeat')goTo(chapters[chapter].start);
    else if(id==='next'||id==='prev')goTo(chapters[clamp(chapter+(id==='next'?1:-1),0,chapters.length-1)].start);
    else if(['slower','faster','normal'].includes(id)){
      const r=id==='normal'?1:clamp(Math.round((audio.playbackRate+(id==='faster' ? .1 : -.1))*10)/10,.6,1.3);
      audio.preservesPitch=true;audio.playbackRate=r;return Math.round(r*100)+' %';
    }
  }
  return {active:()=>active,leave,pause,start,command,target,angle(v){override=v;paint()}};
})();

// Nur der Übungsstand bleibt auf dem Gerät. Keine Aufnahmen oder Einzelzeiten.
const Lernprofil=(()=>{
  const key='gitarrenstudio.drumming.profil.v1',start=64,limit=128;
  const fresh=()=>({rounds:0,streak:0,bpm:start,focus:null,best:0});
  const tempo=n=>Number.isInteger(n)&&n>=start&&n<=limit&&n%4===0;
  function validate(s){
    if(!s||typeof s!=='object'||Array.isArray(s))return null;
    const {rounds,streak,bpm,focus,best}=s;
    if(!Number.isSafeInteger(rounds)||rounds<0||![0,1].includes(streak)||streak>rounds||
       !tempo(bpm)||![null,0,1,2,3].includes(focus)||(focus!==null&&streak)||
       !(best===0||tempo(best)&&best<=bpm))return null;
    return {rounds,streak,bpm,focus,best};
  }
  function read(){
    try{return validate(JSON.parse(localStorage.getItem(key)))||fresh()}
    catch{return fresh()}
  }
  function write(state){
    try{
      const clean=validate(state);
      if(!clean)return false;
      localStorage.setItem(key,JSON.stringify(clean));return true;
    }catch{return false}
  }
  function clear(){
    try{localStorage.removeItem(key);return true}catch{return false}
  }
  function plan(state){
    const {bpm,focus}=validate(state)||fresh();
    const pair=['K..N','KK..','.KK.','..KN'][focus]||'KKKN';
    return {bpm,pattern:pair.repeat(2)+'KKKNKKKN',focus};
  }
  function evaluate(state,deltas){
    const next=validate(state)||fresh();
    const {pattern,focus}=plan(next);
    const hits=[],miss=[0,0,0,0],count=[0,0,0,0];
    let good=0,total=0,early=0,late=0;
    for(let i=0;i<16;i++){
      if(pattern[i]==='.')continue;
      const d=deltas?.[i],k=i%4;
      total++;count[k]++;
      if(Number.isFinite(d)){
        hits.push(d);
        if(Math.abs(d)<=95){good++;continue}
        if(d<0)early++;else late++;
      }
      miss[k]++;
    }
    const heard=hits.length;
    const result=(reason,weak=null)=>({next,good,total,heard,reason,weak});
    // Zu wenige Schläge oder ein konstanter Versatz sind kein Leistungsurteil.
    if(heard<total*.6)return result('quiet');
    hits.sort((a,b)=>a-b);
    const median=(hits[(heard-1)>>1]+hits[heard>>1])/2;
    if(Math.abs(median)>95&&hits.filter(d=>Math.abs(d-median)<=35).length>=heard*.75)
      return result('latency');

    next.rounds=Math.min(Number.MAX_SAFE_INTEGER,next.rounds+1);
    const repeat=next.streak;
    next.streak=0;
    // Mindestens zwei Fehler auf derselben Zählzeit, eindeutiger Abstand
    // zu den anderen. In den kurzen Takten sind nicht alle gleich oft dran.
    const rates=miss.map((n,k)=>n/count[k]);
    const worst=rates.indexOf(Math.max(...rates));
    if(miss[worst]>=2&&rates.every((r,k)=>k===worst||rates[worst]-r>=.25)){
      next.focus=worst;
      return result('focus',worst);
    }
    if(good>=total-2){
      next.focus=null;
      if(focus!==null)return result('again');
      if(!repeat){next.streak=1;return result('steady')}
      next.best=next.bpm;
      if(next.bpm===limit)return result('steady');
      next.bpm+=4;
      return result('faster');
    }
    if(Math.max(early,late)>=.65*(total-good))return result(early>late?'early':'late');
    return result('again');
  }
  return {read,write,clear,plan,evaluate};
})();

// Daniel spielt vor. Erst nach dem Einzählen werden vier Takte gemessen.
function createCoach(mic){
  let state=Lernprofil.read(),message='',saved=true;
  const dots=[],box=$('coachDots'),button=$('coachStart'),clear=$('coachReset');
  const pairs=['Eins und Vier','Eins und Zwei','Zwei und Drei','Drei und Vier'];
  const names=['Eins','Zwei','Drei','Vier'];
  const intro=()=>'Vier Takte zum Klick. Nimm Kopfhörer. Daniel passt die nächste Runde an dein Timing an.';
  const advice=()=>state.focus!==null?'Zuerst '+pairs[state.focus]+', danach der ganze Beat.':
    state.streak?'Noch eine sichere Runde zum Bestätigen.':intro();
  for(let n=0;n<4;n++){
    const group=document.createElement('div');box.append(group);
    for(let j=0;j<4;j++){const dot=document.createElement('i');group.append(dot);dots.push(dot)}
  }
  function idle(){
    text('coachState',state.rounds?'Runde '+(state.rounds+1):'Mein Training');
    text('coachScore',(state.best?'Bestwert '+state.best+' · ':'')+state.bpm+' BPM');
    text('coachResult',message||advice());
    text('coachStart',message||state.rounds?'Nächste Runde mit Mikro':'Training mit Mikro starten');
    text('coachInfo',saved?'Nur der Übungsstand bleibt auf diesem Gerät.':'Speichern gesperrt. Dein Stand gilt für diesen Tab.');
    clear.hidden=!state.rounds;
  }
  function leave(){
    const s=session;
    if(s?.kind!=='coach')return;
    s.retired=true;
    if(s.ownMic&&mic.pending())mic.stopMic();
    document.body.classList.remove('training');
    pads.forEach((p,k)=>{p.className=k===3?'pink':'gold';p.lastChild.data=labels[k];p.disabled=false});
    dots.forEach(d=>d.removeAttribute('aria-current'));
    if(!s.done)box.hidden=true;
    info();idle();
  }
  // Der letzte Schlag eines Takts hat dasselbe Zeitfenster wie die anderen.
  function position(s,now){
    if(s.done||!Number.isFinite(s.start))return null;
    const seconds=now-s.start-s.latency,index=Math.round(seconds/s.beat);
    if(index<0||index>=16||seconds<-.23)return null;
    return {index,beat:index%4,slot:s.id+'c'+index,delta:seconds-index*s.beat,rest:s.pattern[index]==='.'};
  }
  function mark(s,i,ms){
    if(s.done||!Number.isInteger(i))return;
    if(s.pattern[i]==='.'||s.deltas[i]!==null){
      if(!s.extra.has(i)){s.extra.add(i);dots[i].dataset.v='daneben'}
      return;
    }
    s.deltas[i]=ms;dots[i].dataset.v=Math.abs(ms)<=95?'gut':'daneben';
  }
  function feedback(s,r){
    const prefix=r.good+' von '+r.total+' im Takt. ';
    switch(r.reason){
      case 'quiet':return [237,'Zu wenig Schläge erkannt. Prüfe das Mikrofon. Dein Stand bleibt gleich.'];
      case 'extra':return [199,'Weitere Schläge erkannt. Lass die Pausen frei und nutze Kopfhörer. Wir wiederholen die Runde.'];
      case 'latency':return [236,'Gleichmässiger Versatz. Teste Kabelkopfhörer. Die Runde zählt nicht.'];
      case 'steady':return [195,prefix+(state.streak?'Noch einmal so, dann ist das Tempo bestätigt.':'128 BPM bestätigt. Halte den Puls ganz locker.')];
      case 'faster':return [202,prefix+'Zweimal geschafft. Weiter mit '+state.bpm+' BPM.'];
      case 'early':return [196,prefix+'Oft etwas früh. Atme aus und warte auf den Klick.'];
      case 'late':return [197,prefix+'Oft etwas spät. Bereite die Bewegung früher vor.'];
      case 'focus':{
        const weak=s.deltas.filter((d,i)=>i%4===r.weak&&d!==null&&Math.abs(d)>95);
        const how=weak.length>1&&weak.every(d=>d<0)?' war oft zu früh':weak.length>1&&weak.every(d=>d>0)?' war oft zu spät':' ist noch unsicher';
        return [231+r.weak,prefix+'Die '+names[r.weak]+how+'. Als Nächstes übst du '+pairs[r.weak]+'.'];
      }
      default:return s.focus!==null&&state.focus===null?[238,prefix+'Jetzt zurück zum ganzen Beat.']:
        [201,prefix+'Lass den Fuss mitwippen. Wiederhole das Muster in Ruhe.'];
    }
  }
  function finish(s){
    s.done=true;
    if(s.ownMic)mic.stopMic();
    activate();
    dots.forEach((d,i)=>{
      d.removeAttribute('aria-current');
      if(s.pattern[i]!=='.'&&s.deltas[i]===null)d.dataset.v='fehlt';
    });
    const result=Lernprofil.evaluate(state,s.deltas);
    // Wiederholte Doppelanschläge oder gespielte Pausen entwerten die Messung.
    if(s.extra.size>=2&&result.reason!=='quiet'){result.reason='extra';result.next=state}
    state=result.next;
    if(!['quiet','latency','extra'].includes(result.reason))saved=Lernprofil.write(state);
    const [id,tip]=feedback(s,result);
    message=tip;s.response=id;s.feedbackAt=ctx.currentTime+.035;
    text('phase','Daniel gibt dir einen Tipp');text('coachState','Deine Runde');
    text('coachScore',s.bpm+' BPM');text('coachResult',message);text('coachStart','Nächste Runde mit Mikro');
    text('coachInfo',saved?'Grün liegt im Takt. Orange zeigt Abweichungen, Rosa fehlende Schläge.':'Speichern gesperrt. Dein Stand gilt für diesen Tab.');
    play(s.bank[id],s.feedbackAt,.88);
    s.until=s.feedbackAt+s.bank[id].duration;
    s.extra.clear();s.deltas.fill(null);
  }
  function showPattern(s,offset){
    pads.forEach((p,i)=>{
      const rest=s.pattern[offset+i]==='.';
      p.className=rest?'quiet':i===3?'pink':'gold';
      p.lastChild.data=rest?'–':labels[i];
    });
  }
  function paint(s){
    if(session!==s)return;
    const stamp=ctx.currentTime-s.latency,dt=stamp-s.voiceAt;
    const x=(stamp-s.start)/s.beat;
    if(!s.done&&x>=16)finish(s);
    if(s.done){
      if(stamp>=s.until){reset();return}
      draw(null,s.response,Math.max(0,stamp-s.feedbackAt),'lehrer');
    }else if(stamp<s.demoAt){
      text('phase','Daniel erklärt');draw(null,s.prompt,Math.max(0,dt),'lehrer');
    }else if(x< -4){
      const j=8+x;activate(clamp(Math.floor(j),0,3));
      text('phase','Schau zu');text('coachState','Ein Takt von Daniel');
      draw(j,null,0,s.demoView||'rechts',{pattern:s.pattern.slice(0,4),once:true,bpm:s.bpm,motionTime:dt});
    }else if(x<0){
      const n=clamp(Math.floor(4+x),0,3),word=s.words[n];
      text('coachState','Gleich bist du dran');text('phase','Zähl mit · '+(n+1));activate(n);
      draw(x,154+n,Math.max(0,word.offset+(stamp-word.at)*word.rate),'lehrer',{pattern:'....',listenDelay:-x*s.beat,bpm:s.bpm,motionTime:dt});
    }else{
      const i=Math.floor(x),bar=Math.floor(i/4);
      if(s.lastIndex!==i){
        if(i>=8&&s.lastIndex<8)showPattern(s,8);
        if(s.lastIndex>=0)dots[s.lastIndex].removeAttribute('aria-current');
        dots[i].setAttribute('aria-current','true');
        text('coachState','Takt '+(bar+1)+' / 4');
        text('phase','Du spielst · '+(s.pattern[i]==='.'?'Pause':labels[i%4]));
        text('coachResult',bar<2&&s.focus!==null?'Nur '+pairs[s.focus]+'. Die Striche sind Pausen.':'Kick · Kick · Kick · Snare');
        s.lastIndex=i;activate(i%4);
      }
      draw(x,null,0,'lehrer',{pattern:s.pattern,once:true,bpm:s.bpm,motionTime:dt,listen:true});
    }
    raf=requestAnimationFrame(()=>paint(s));
  }
  async function start(){
    reset();method('beat');
    if(mic.pending()&&!mic.ready()){text('micMessage','Warte auf die Mikrofonfreigabe und starte dann dein Training.');return}
    const s=session={kind:'coach',id:token,...Lernprofil.plan(state),ownMic:!mic.ready(),lastIndex:-1,extra:new Set(),deltas:Array(16).fill(null)};
    document.body.classList.add('training');
    clear.hidden=box.hidden=true;message='';
    text('coachStart','Abbrechen');text('coachState','Mein Training');text('coachScore','Runde '+(1+state.rounds));
    text('coachResult','Setz Kopfhörer auf. Gleich spielt Daniel vor.');
    text('coachInfo','Nur dein Timing zählt. Die App speichert keinen Ton.');
    text('tempo',s.bpm+' BPM');text('phase','Mikrofon vorbereiten');
    pads.forEach(p=>p.disabled=true);showPattern(s,0);
    $('practice').scrollIntoView({block:'nearest'});
    try{
      const [bank]=await Promise.all([sounds(),s.ownMic?mic.enable():null]);
      if(session!==s)return;
      if(!mic.ready()){reset();return}
      const beat=s.beat=60/s.bpm;
      s.bank=bank;s.prompt=s.focus===null?230:235;
      s.latency=Math.min(.2,ctx.outputLatency||0);
      s.voiceAt=ctx.currentTime+.07;
      s.demoAt=s.voiceAt+bank[s.prompt].duration+.25;
      s.start=s.demoAt+8*beat;
      play(bank[s.prompt],s.voiceAt,.88);
      box.hidden=false;
      dots.forEach((d,i)=>d.dataset.v=s.pattern[i]==='.'?'pause':'');
      text('coachResult',s.focus===null?'Nach dem Einzählen spielst du vier Takte.':'Erst zweimal '+pairs[s.focus]+', dann zweimal der ganze Beat.');
      s.words=[];
      for(let i=0;i<4;i++){
        const demo=s.demoAt+i*beat,at=demo+4*beat;
        if(s.pattern[i]!=='.')play(schlag(bank,s.pattern[i],i),demo,.58);
        play(bank[i?'click':'accent'],demo,.23);
        const {word,offset,rate}=countClip(bank[154+i],beat);
        s.words.push({at,offset,rate});play(word,at,.76,rate);play(bank[i?'click':'accent'],at,.25);
      }
      for(let i=0;i<16;i++)play(bank[i%4?'click':'accent'],s.start+i*beat,.34);
      paint(s);
    }catch(_){if(session===s)fail('Training unterbrochen. Prüfe Mikrofon und Ton und starte erneut.')}
  }
  button.onclick=()=>session?.kind==='coach'&&!session.done?reset():start();
  clear.onclick=()=>{
    if(!confirm('Deinen Drumming-Übungsstand auf diesem Gerät zurücksetzen?'))return;
    saved=Lernprofil.clear();
    if(!saved){text('coachInfo','Der Speicher ist gesperrt. Löschen war nicht möglich.');return}
    state=Lernprofil.read();message='';box.hidden=true;idle();
  };
  idle();
  return {start,leave,position,mark};
}

// Die Tonanalyse arbeitet auf dem Gerät. Für Sprachbefehle muss separat
// die Spracherkennung des Browsers eingeschaltet werden.
(()=>{
  const mic=$('micToggle'),command=$('commands'),meter=$('meter'),nadel=$('needle');
  let requested=false,stream=null,input=null,processor=null,mute=null,generation=0,startedAt=0;
  let lastNote=-10,lastHit=-10,blocked=-1,lastTick=-1,flash=0,tipText='',pausedPractice=false;
  let pausedCoach=false;
  let lastContext=null,worklet=null;
  const controls=['slower','normal','faster'];
  const trackLabel=['C','Cis','D','Es','E','F','Fis','G','As','A','B','H'];
  const names={40:'6. Saite',45:'5. Saite',50:'4. Saite',55:'3. Saite',59:'2. Saite',64:'1. Saite'};
  const voiceNames={lesson:'Unterricht',coach:'Training',pause:'Pause',resume:'Weiter',prev:'Zurück',next:'Weiter',repeat:'Nochmal',teacher:'Lehrer',hand:'Schlaghand',stop:'Stopp',restart:'Von vorn',practice:'Mitspielen',drum:'Drumming',click:'Nur Klick',beat:'Mit Beat',pitch:'Toncheck',monitor:'Mithören',quiet:'Mithören aus',help:'Hilfe'};
  function highlight(i,hit){
    clearTimeout(flash);pads.forEach(p=>p.classList.remove('timely','earlyLate'));
    if(i==null)return;
    pads[i].classList.add(hit?'timely':'earlyLate');
    flash=setTimeout(()=>highlight(),340);
  }
  function stopMic(message=''){
    ++generation;requested=false;
    if(processor){
      if(processor.port){processor.port.onmessage=null;processor.port.close()}
      else processor.onaudioprocess=null;
    }
    for(const node of [input,processor,mute])if(node)node.disconnect();
    if(stream)for(const t of stream.getTracks())t.stop();
    stream=input=processor=mute=null;
    lastTick=-1;blocked=-1;lastNote=lastHit=-10;tipText='';
    $('ear').hidden=true;press('micToggle',false);mic.querySelector('span').textContent='Mithören';
    text('micMessage',message);highlight();
    if(session?.kind==='coach'&&!session.done&&!session.retired)reset();
  }
  $('narrator').addEventListener('seeking',()=>{blocked=-1;lastHit=-10;highlight()});
  function position(t){
    if(guide.active())return guide.target(t-ctx.currentTime);
    const s=session;
    if(s?.kind==='coach')return coach.position(s,t);
    if(!s||s.single!=null||s.tip||!Number.isFinite(s.start))return null;
    const period=60/speed(),a=s.tapped?
      (performance.now()/1000-(ctx.currentTime-t))-s.start:
      t-s.start-Math.min(.2,ctx.outputLatency||0);
    if(a<-.19)return null;
    const index=Math.max(0,Math.round(a/period));
    return {beat:index%4,slot:s.start+'-'+index,delta:a-index*period};
  }
  function capture(result,now){
    if(!requested||now-startedAt<.1||document.hidden)return;
    const peak=clamp(Math.sqrt(result.level)*2.7,0,1),p=result.pitch;
    const next=position(now),timed=next!=null&&!next.rest;
    if(result.onset!=null){
      const slot=position(result.onset);
      if(session?.kind==='coach'&&slot)coach.mark(session,slot.index,Math.round(1000*slot.delta));
      if(slot&&!slot.rest&&slot.slot!==blocked){
        const ms=Math.round(1000*slot.delta),ok=Math.abs(ms)<=95;
        const msg=ok?'Im Takt':ms<0?'Zu früh':'Zu spät';
        blocked=slot.slot;lastHit=now;
        text('hitNow',msg+' · '+Math.abs(ms)+' ms');
        $('hitNow').dataset.good=String(ok);
        text('noteNow','Schlag '+(slot.beat+1));
        tipText=ok?'Weiter so. Bleib locker.':ms<0?'Warte einen Moment länger.':'Hol etwas früher aus.';
        highlight(slot.beat,ok);
      }else if(!slot&&!guide.active()&&!session){
        lastHit=now;text('hitNow','Anschlag');$('hitNow').dataset.good='true';
      }
    }
    if(now-lastTick<.044)return;
    lastTick=now;
    $('volumeNow').style.transform='scaleX('+peak+')';
    if(timed||session||guide.active()&&!$('narrator').paused){
      meter.classList.remove('tune');nadel.hidden=true;
      if(now-lastHit>1.45){
        text('noteNow',timed?'Spiel mit':'Hör zu');text('hitNow',timed?'Warte auf Schlag':'Bereit');
        $('hitNow').dataset.good='true';tipText='Kopfhörer helfen beim Messen. Die Zeiten sind Näherungen.';
      }
      text('liveHint',tipText||'Mit Kopfhörern üben.');return;
    }
    if(p&&Number.isFinite(p.cents)&&Number.isFinite(p.hz)){
      const cent=Math.round(p.cents),tuned=Math.abs(cent)<=8;
      const name=trackLabel[(p.midi%12+12)%12]+(Math.floor(p.midi/12)-1);
      lastNote=now;
      text('noteNow',name+' · '+p.hz.toFixed(1).replace('.',',')+' Hz');
      text('hitNow',tuned?'Stimmt':(cent>0?'Zu hoch':'Zu tief')+' · '+Math.abs(cent)+' ct');
      $('hitNow').dataset.good=String(tuned);
      text('liveHint',(names[p.midi]?'Passt zur offenen '+names[p.midi]+' · ':'')+'Mittig ist der Ton sauber.');
      meter.classList.add('tune');nadel.hidden=false;nadel.style.left=clamp(50+cent,1,99)+'%';
    }else if(now-lastNote>.55){
      meter.classList.remove('tune');nadel.hidden=true;
      text('noteNow','Einzelton spielen');
      if(now-lastHit>.45){text('hitNow','Bereit');$('hitNow').dataset.good='true'}
      text('liveHint','Spiele eine Saite. Beim Mitspielen siehst du dein Timing.');
    }
  }
  async function prepareWorker(c){
    if(!c.audioWorklet||!window.AudioWorkletNode)return false;
    if(lastContext!==c){
      lastContext=c;
      const cfg=$('workerText'),src=cfg.dataset.source;
      const url=src||URL.createObjectURL(new Blob([cfg.textContent],{type:'text/javascript'}));
      worklet=c.audioWorklet.addModule(url).then(()=>true,()=>false).finally(()=>{if(!src)URL.revokeObjectURL(url)});
    }
    return worklet;
  }
  async function enable(){
    if(requested)return;
    if(!navigator.mediaDevices?.getUserMedia){
      text('micMessage','Mikrofon nicht verfügbar. Öffne die Übung in Chrome oder Safari über HTTPS.');return;
    }
    const gen=++generation;requested=true;
    mic.querySelector('span').textContent='Abbrechen';
    text('micMessage','Mikrofon im Browser erlauben …');
    try{
      const c=soundContext();
      await c.resume();
      if(gen!==generation)return;
      const media=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:false,noiseSuppression:false,autoGainControl:false},video:false});
      if(gen!==generation||document.hidden){media.getTracks().forEach(t=>t.stop());if(gen===generation)stopMic();return}
      stream=media;
      for(const t of media.getAudioTracks())t.onended=()=>{if(gen===generation)stopMic('Mikrofon getrennt.')};
      input=c.createMediaStreamSource(media);mute=c.createGain();mute.gain.value=0;
      const useWorker=await prepareWorker(c);
      if(gen!==generation)return;
      startedAt=c.currentTime;
      if(useWorker){
        processor=new AudioWorkletNode(c,'gitarren-ohr',{channelCount:1,channelCountMode:'explicit'});
        processor.port.onmessage=({data})=>{if(gen===generation)capture(data.result,data.time)};
        processor.onprocessorerror=()=>{if(gen===generation)stopMic('Mikrofonanalyse unterbrochen.')};
      }else{
        const detector=SpielOhr.create(c.sampleRate);
        processor=c.createScriptProcessor(1024,1,1);
        let end=0;
        processor.onaudioprocess=e=>{
          if(gen!==generation)return;
          const x=e.inputBuffer.getChannelData(0),next=end+x.length/c.sampleRate;
          end=Math.abs(next-c.currentTime)>.065?c.currentTime:next;
          capture(detector.step(x,end),end);
        };
      }
      input.connect(processor);processor.connect(mute);mute.connect(c.destination);
      press('micToggle',true);mic.querySelector('span').textContent='Mikro an';$('ear').hidden=false;
      text('micMessage','');text('noteNow','Einzelton spielen');text('hitNow','Bereit');
    }catch(err){
      if(gen===generation)stopMic(err.name==='NotAllowedError'?'Mikrofon gesperrt. Erlaube es in den Website-Einstellungen.':'Mikrofon nicht verfügbar oder belegt. Schalte ggf. die Sprachsteuerung aus.');
    }
  }
  coach=createCoach({enable,stopMic,ready:()=>!!processor,pending:()=>requested});
  mic.onclick=()=>requested?stopMic():enable();
  let commandHint='';
  const recognition=SprachBefehl.create({
    onStatus(state,msg){
      const on=state==='listening'||state==='start';
      command.classList.toggle('hears',on);
      command.querySelector('span').textContent=on?'Stimme an':'Sprachsteuerung';
      $('voiceState').dataset.error=String(state==='error');
      if(!on){$('voiceHelp').hidden=true;commandHint=''}
      text('voiceState',state==='off'?'':state==='listening'?(commandHint||'Sag „Unterricht“, „Drumming“, „Training“ oder „Hilfe“.'):msg);
    },
    onCommand(id){
      if(id==='off'){pausedCoach=false;stopMic();recognition.stop();return}
      if(id==='stop'||id==='coach'||id==='drum'||id==='pitch'||id==='practice'||id==='beat'||id==='click')pausedCoach=false;
      let label=voiceNames[id]||'';
      if(id==='lesson'){
        pausedCoach=pausedPractice=false;
        if(guide.active())guide.command('resume');
        else{method('beat');guide.start()}
      }
      else if(id==='coach'||(id==='resume'&&pausedCoach&&!session&&!guide.active())){
        pausedCoach=false;pausedPractice=false;coach.start();label='Training';
      }
      else if(id==='monitor')enable();
      else if(id==='quiet'){pausedCoach=false;stopMic()}
      else if(id==='help')$('voiceHelp').hidden=!$('voiceHelp').hidden;
      else if(id==='hand'||id==='teacher')camera(id==='hand'?'rechts':'lehrer');
      else if(id==='stop'){pausedPractice=false;reset()}
      else if(id==='pitch'){reset();if(mode!=='beat')method('beat');enable()}
      else if(['drum','click','beat'].includes(id)){
        const replay=id==='drum'||session?.kind!=='loop'||mode!=='beat';
        if(replay){reset();method('beat');pausedPractice=false}
        drums=id!=='click';press('drums',drums);text('drums',drums?'Beat an':'Beat aus');
        if(id==='drum')setTempo(64);
        if(replay)run('loop');
        else setMix();
      }
      else if(session?.kind==='coach'&&controls.includes(id)){
        label='Das Tempo passt sich nach der Runde an';
      }
      else if(session?.kind==='coach'&&['pause','repeat','resume','next'].includes(id)){
        if(id==='pause'){pausedCoach=true;reset();label='Pause · „Weiter“ für einen neuen Versuch'}
        else if(id!=='resume'||session.done)coach.start();
      }
      else if(id==='practice'){
        if(mode==='suno')method('beat');
        if(session?.kind!=='loop')run('loop');
      }else if(guide.active()){pausedPractice=false;label=guide.command(id)||label}
      else if(id==='pause'){if(session){pausedPractice=session.kind==='loop';reset()}}
      else if(id==='resume'&&pausedPractice&&!session&&mode!=='suno'){pausedPractice=false;run('loop')}
      else if(controls.includes(id)){
        const restart=session?.kind==='loop';
        setTempo(id==='normal'?64:bpm+(id==='slower'?-5:5));label=String(bpm)+' BPM';
        if(restart)run('loop');
      }else if(id==='repeat'&&session){const repeat=session.kind;reset();if(['loop','demo','tip'].includes(repeat))run(repeat)}
      else if(id==='resume'&&session){label='Mitspielen'}
      else if(['resume','repeat','restart','next','prev'].includes(id)){
        if(mode!=='beat')method('beat');
        guide.start();
        if(id!=='resume')guide.command(id);
      }
      commandHint='Erkannt · '+label+'  ·  „Hilfe“ für Befehle';text('voiceState',commandHint);
    }
  });
  command.onclick=()=>{
    if(recognition.active()){recognition.stop();return}
    if(!SprachBefehl.supported){text('voiceState','Sprachbefehle sind in diesem Browser nicht verfügbar. Versuche Chrome oder Safari.');return}
    $('permission').hidden=!$('permission').hidden;
    command.setAttribute('aria-expanded',String(!$('permission').hidden));
  };
  $('allowVoice').onclick=()=>{
    $('permission').hidden=true;command.setAttribute('aria-expanded','false');
    try{soundContext().resume().catch(()=>{})}catch(_){}
    recognition.start();
  };
  function shut(){stopMic();recognition.stop()}
  window.addEventListener('pagehide',shut);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)shut()});
})();

try{scene=Songhand.create($('scene'),$('dots'));draw()}catch(e){noGraphics()}
info();
function openLink(){
  const target=location.hash;
  if(target==='#datei'||target==='#suno'){
    method(target==='#datei'?'file':'suno');
    if(matchMedia('(max-width:770px)').matches)$('methods').scrollIntoView({block:'start'});
  }else if(!target||target==='#beat')method('beat');
}
window.addEventListener('hashchange',openLink);
openLink();
})();
