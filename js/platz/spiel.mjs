import {spielMusik} from '../spiel-musik.mjs?v=3839fb57698e';
import {start,eingabe,ki,schritt,clamp,reihen,weg} from './ball.mjs?v=b8d0e1fcc7a1'
import {platz} from './bild.mjs?v=7c79267964a0'
const $=id=>document.getElementById(id)
const tisch=document.body.dataset.spiel==='tischkicker',canvas=$('feld'),malen=platz(canvas,tisch)
const duo=parent!==window&&new URLSearchParams(location.search).has('duo')
try{localStorage.setItem('abanFussball',JSON.stringify(document.body.dataset.spiel))}catch{}
let s=start(tisch),a=[eingabe(),eingabe()],ich=0,netz,bereit=false,aktiv=false,stark=false,ton=true,audio,wahl=-1,vor=0,rest=0,next=0,letzteKI=0,treffer=0,paket=0,em=0,fern=0,nummer=0,zuletzt=0,fernPause=false
function tonAn(){
 if(ton){audio??=new AudioContext();if(audio.state==='suspended')audio.resume()}
}
function sound(hz,lang=.07){
 if(!audio||!ton||document.hidden)return
 const o=audio.createOscillator(),g=audio.createGain(),t=audio.currentTime
 o.type='triangle';o.frequency.value=hz;o.frequency.exponentialRampToValueAtTime(hz*.54,t+lang)
 g.gain.value=.19;g.gain.exponentialRampToValueAtTime(.001,t+lang)
 o.connect(g).connect(audio.destination);o.start();o.stop(t+lang)
}
document.addEventListener('pointerdown',tonAn)
$('sound').onclick=()=>{ton=!ton;$('sound').textContent=ton?'♫':'×';tonAn();sound(600)}
const pointer=new Map(),keys=new Set()
function stopp(){pointer.clear();keys.clear();a[ich].x=a[ich].y=0;wahl=-1;$('knopf').style.transform=''}
function senden(){if(netz&&bereit&&ich)netz.send({art:'fuss',a:a[1]})}
function kick(){a[ich].kick++;sound(160);senden()}
$('schuss').onpointerdown=kick
$('sprint').onpointerdown=()=>{a[ich].dash++;senden()}
for(const pad of [canvas,$('pad')]){
 pad.onpointerdown=e=>{
  if(!aktiv||s.ende)return
  pad.setPointerCapture(e.pointerId)
  const r=pad.getBoundingClientRect(),y=(e.clientY-r.top)/r.height*550-275
  if(tisch){
   const z=pad===canvas?(malen.y?.(y)??y):s.b.y*(ich?-1:1)
   wahl=reihen.reduce((j,v,n)=>Math.abs(z-v)<Math.abs(z-reihen[j])?n:j,0)
  }
  pointer.set(e.pointerId,{x:e.clientX,y:e.clientY,j:wahl,org:a[ich].r[wahl],pad})
 }
 pad.onpointermove=e=>{
  const p=pointer.get(e.pointerId);if(!p)return
  const dx=e.clientX-p.x,dy=e.clientY-p.y,u=a[ich]
  if(tisch){
   if(pad===canvas)u.r[p.j]=clamp(p.org+dx*360/pad.clientWidth/(malen.zoom||1),weg[p.j])
   else u.r=weg.map(w=>clamp(dx/58)*w)
   if(dy<-18&&!p.schuss){kick();p.schuss=true}
  }else{
   u.x=clamp(dx/36);u.y=clamp(dy/36)
  }
  if(pad!==canvas)$('knopf').style.transform='translate('+clamp(dx,42)+'px,'+(tisch?0:clamp(dy,18))+'px)'
 }
 pad.onlostpointercapture=e=>{
  pointer.delete(e.pointerId);wahl=-1
  a[ich].x=a[ich].y=0;$('knopf').style.transform='';senden()
 }
}
addEventListener('keydown',e=>{
 if(!aktiv||e.repeat)return
 keys.add(e.code)
 if(e.code==='Space'){e.preventDefault();kick()}
 if(e.code==='ShiftLeft')a[ich].dash++
})
addEventListener('keyup',e=>{keys.delete(e.code);if(!keys.size)a[ich].x=a[ich].y=0})
function neu(){
 s=start(tisch);a=[eingabe(),eingabe()];nummer++;letzteKI=0;aktiv=true;rest=0
 $('start').hidden=true;$('ende').hidden=true;$('unten').hidden=false;stopp();next=0
}
$('solo').onclick=neu
$('ki').onclick=()=>{stark=!stark;$('ki').textContent=stark?'KI · Profi':'KI · Locker'}
$('menue').onclick=e=>{
 if(duo){if(!e.defaultPrevented){e.preventDefault();parent.KoopRaum.auswahl()}}
 else if(aktiv){e.preventDefault();aktiv=false;stopp();$("stand").textContent="0  –  0";$("zeit").textContent="90 s";$("status").textContent="";$('start').hidden=false;$('unten').hidden=true;$('ende').hidden=true;s=start(tisch)}
}
$('noch').onclick=()=>{
 if(!netz)neu()
 else if(!ich&&s.ende){neu();sync()}
 else if(ich){netz.send({art:'noch'});$('noch').textContent='Angefragt …'}
}
function sync(){
 if(!netz||!bereit||ich)return
 (netz.sendFast||netz.send)({art:'bild',s,n:nummer,l:++paket})
}
function wach(){
 stopp()
 if(netz&&bereit){netz.send({art:'da',weg:document.hidden});sync()}
 vor=0
}
document.addEventListener('visibilitychange',wach)
addEventListener('blur',stopp)
window.KoopStart=w=>{
 netz=w;ich=w.role==='host'?0:1;neu()
 const status=st=>{
  bereit=st==='connected';fern=performance.now()
  if(bereit)wach()
 }
 w.onMessage(m=>{
  if(!m)return
  const jetzt=performance.now()
  if(m.art==='da'){fernPause=!!m.weg;fern=jetzt;sync()}
  if(ich&&m.art==='bild'&&m.l>em&&m.s?.tisch===tisch){
   em=m.l;fern=jetzt
   if(m.n!==nummer){neu();nummer=m.n}
   s=m.s;zuletzt=jetzt
  }
  if(!ich&&m.art==='noch'&&s.ende)$('noch').textContent='Revanche annehmen'
  if(!ich&&m.art==='fuss'&&Array.isArray(m.a?.r)&&m.a.r.length===4){
   const u=m.a
   if(![u.x,u.y,...u.r,u.kick,u.dash].every(Number.isFinite))return
   fern=jetzt
   a[1]={x:clamp(u.x),y:clamp(u.y),kick:u.kick,dash:u.dash,r:weg.map((w,i)=>clamp(u.r[i],w))}
  }
 })
 w.onStatus(status);status(w.status)
}
function frame(t){
 requestAnimationFrame(frame)
 const dt=vor?Math.min(.18,(t-vor)/1000):0;vor=t
 if(!aktiv){if(t>=next){malen(s,0,-1,t,true);next=t+40}return}
 if(keys.size){
  const u=a[ich]
  u.x=Number(keys.has('ArrowRight'))-Number(keys.has('ArrowLeft'))
  u.y=Number(keys.has('ArrowDown'))-Number(keys.has('ArrowUp'))
  if(tisch)u.r=weg.map((w,j)=>clamp(u.r[j]+u.x*dt*300,w))
 }
 const warten=duo&&(!bereit||fernPause||t-fern>1500)
 if(!warten&&!ich&&!s.ende){
  rest+=dt
  while(rest>=1/120){
   if(!netz&&s.zeit>=letzteKI){ki(s,a[1],stark);letzteKI=s.zeit+(stark?.085:.16)}
   schritt(s,a);rest-=1/120
  }
 }
 if(netz&&bereit&&t>=next){
  if(ich)senden();else sync()
  next=t+(s.ende||warten?280:40)
 }
 if(s.hit!==treffer){sound(tisch?260:132);treffer=s.hit}
 const [links,rechts]=[s.tore[ich],s.tore[1-ich]]
 function text(id,v){if($(id).textContent!==v)$(id).textContent=v}
 text('stand',links+'  –  '+rechts);text('zeit',s.rest?Math.ceil(s.rest)+' s':'Golden Goal')
 text('sprint',s.p[ich].d?s.p[ich].d.toFixed(1):'Sprint')
 const tor=s.tor>=0?(s.tor===ich?'TOR!':'Gegentor'):'Anstoß'
 const label=warten?'Warte auf Partner …':s.pause>0&&!s.ende?tor:''
 if(label==='TOR!'&&$('status').textContent!==label){sound(980,.46);navigator.vibrate?.(40)}
 text('status',label)
 if(s.ende&&$('ende').hidden){
  $('ende').hidden=false;$('unten').hidden=true
  text('resultat',links>rechts?'Gewonnen!':'Verloren')
  text('noch','Revanche');sound(links>rechts?850:250,.7)
 }
 let bild=s
 if(ich&&!warten&&!s.ende&&s.pause<=0){
  const h=Math.min((t-zuletzt)/1000,.045)
  bild={...s,b:{...s.b,x:clamp(s.b.x+h*s.b.u,152),y:clamp(s.b.y+h*s.b.v,242)}}
 }
 if(ich&&s.tor>=0&&!s.ende&&!warten){
  bild={...s,pause:Math.max(0,s.pause-Math.min(.07,Math.max(0,t-zuletzt)/1000))}
 }
 malen(bild,ich,wahl,t)
}
if(duo)$('start').hidden=true
document.body.classList.toggle("duo",duo)
requestAnimationFrame(frame)

spielMusik('/audio/arcade/aban-01.mp3', () => ton && aktiv && !s.ende);
