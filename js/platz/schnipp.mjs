import {neu,tick,schuss,gegner,hz,vorschau} from './scheiben.mjs?v=42581acd3384'
const $=id=>document.getElementById(id),feld=$('feld'),c=feld.getContext('2d')
const duo=parent!==window&&new URLSearchParams(location.search).has('duo')
const ruhig=matchMedia('(prefers-reduced-motion: reduce)')
try{localStorage.setItem('abanFussball',JSON.stringify(document.body.dataset.spiel))}catch{}
let s=neu(),ich=0,modus='',netz,online=false,aktiv=false,profi=false,zug=null,ton=true,audio
let nr=0,seq=0,empfang=0,rest=0,vor=0,send=0,fern=0,weg=false,warte=0,spur=[],hit=0,knall=0,tor=-1,jubel=0,kiZeit=0
let markiert=0
const d=Math.min(2,devicePixelRatio),farben=['#48ffe5','#ff7957']
feld.width=360*d;feld.height=550*d;c.scale(d,d);c.translate(180,275)
function linie(x,y,u,v,f,w=1){
 c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.strokeStyle=f;c.lineWidth=w;c.stroke()
}
function punkt(x,y,r,f){
 c.fillStyle=f;c.beginPath();c.arc(x,y,r,0,7);c.fill()
}
function ring(x,y,r,f,w=1){
 c.strokeStyle=f;c.lineWidth=w;c.beginPath();c.arc(x,y,r,0,7);c.stroke()
}
function farbe(x,y,u,v,...liste){
 const g=c.createLinearGradient(x,y,u,v);liste.forEach((f,i)=>g.addColorStop(i/(liste.length-1),f));return g
}
const gold=farbe(-180,-275,180,275,'#995836','#ffe3a1','#995833','#ffe3a1','#90543a')
c.fillStyle='#18182b';c.fillRect(-180,-275,360,550)
c.strokeStyle=gold;c.lineWidth=4;c.strokeRect(-168,-258,336,516)
c.fillStyle=farbe(0,-250,0,250,'#092938','#107161','#093742');c.fillRect(-160,-250,320,500)
for(let n=0;n<10;n+=2){c.fillStyle='#fff1';c.fillRect(-160,-250+50*n,320,50)}
for(let n=0;n<15000;n++){c.fillStyle=n%2?'#fff1':'#0002';c.fillRect(Math.random()*320-160,Math.random()*500-250,1,1)}
const weiss='#c6ffebaa'
c.strokeStyle=weiss;c.lineWidth=1.6;c.strokeRect(-149,-239,298,478)
linie(-149,0,149,0,weiss,2);ring(0,0,47,weiss,2);ring(0,0,51,'#ffffff44')
for(const f of [-1,1]){
 c.save();c.scale(1,f);c.strokeStyle=weiss;c.lineWidth=1.6
 c.strokeRect(-96,156,192,83);c.strokeRect(-53,203,106,36)
 c.beginPath();c.arc(0,182,45,Math.PI*1.2,Math.PI*1.8);c.stroke()
 punkt(0,182,2,weiss)
 const col=farben[f>0?0:1]
 c.fillStyle='#071626';c.fillRect(-66,246,132,29)
 for(let j=-64;j<65;j+=8)linie(j,246,j,270,col+'99')
 for(let j=246;j<=270;j+=6)linie(-65,j,65,j,col+'99')
 linie(-66,270,66,270,col,3)
 for(const j of [-1,1]){
  punkt(j*66,249,4,'#fff7c9')
  linie(j*66,250,j*66,270,col,3)
  for(let k=10;k<244;k+=18)punkt(j*174,k,1.6,k<120?col:'#f9da9b')
 }
 c.restore()
}
const boden=document.createElement('canvas');boden.width=feld.width;boden.height=feld.height
boden.getContext('2d').drawImage(feld,0,0)
function figur(p,i,t){
 const f=ich?-1:1,x=f*p.x,y=f*p.y
 if(!i){
  punkt(x+1,y+3,11,'#00132199');punkt(x,y,10,farbe(x,y-9,x,y+10,'#fff','#fcf9ea','#a19388'))
  punkt(x,y,3.1,'#152336')
  for(let j=0;j<5;j++){const a=j*1.257+(x+y)/15;punkt(x+7*Math.cos(a),y+7*Math.sin(a),2,'#152336')}
  return
 }
 const team=p.team^ich,col=farben[team],dunkel=team?'#a32931':'#006573'
 const selected=(zug?.id||markiert)===i
 if(selected||(!s.rollt&&!s.pause&&s.zug===p.team&&darf()))ring(x,y,selected?23:21+(ruhig.matches?0:Math.sin(t*.005)),selected?'#ffe99d':col+'aa',1.6)
 punkt(x+1,y+4,19,'#01131fb0')
 punkt(x,y+1,18.6,'#071425')
 punkt(x,y,18,farbe(x-9,y-15,x+9,y+17,'#fffbd2','#b48752','#fff4d2','#715338'))
 punkt(x,y,16.4,farbe(x,y-16,x,y+17,col,dunkel,col))
 ring(x,y,12.8,'#fffecc99')
 punkt(x,y,11.8,farbe(x,y-11,x,y+11,dunkel,'#101932'))
 c.fillStyle='#fff';c.font='italic 900 14px system-ui';c.textAlign='center';c.fillText([1,3,5,7,9][(i-1)%5],x,y+5)
 c.beginPath();c.arc(x,y,14.5,3.77,5.6);c.strokeStyle='#fff9';c.lineWidth=2;c.stroke()
}
function bild(t){
 const f=ich?-1:1,b=s.feld[0],x=b.x*f,y=b.y*f
 const h=(t-jubel)/1000,z=ruhig.matches?1:1+(s.tor>=0&&h<1.2?.32*Math.sin(h*2.618)**2:0)
 c.save();c.translate((1-z)*x,(1-z)*y);c.scale(z,z)
 c.drawImage(boden,-180,-275,360,550)
 if(!ruhig.matches&&s.rollt){
  spur.push([x,y]);if(spur.length>6)spur.shift()
  spur.forEach(([u,v],j)=>punkt(u,v,j+1,'#ffdc8277'))
 }else spur=[]
 for(let i=1;i<s.feld.length;i++)figur(s.feld[i],i,t)
 figur(b,0,t)
 const q=zug||(!aktiv?{id:5,dx:45,dy:44}:null)
 if(q){
  const p=s.feld[q.id],a=p.x*f,l=p.y*f
  const r=Math.hypot(q.dx,q.dy),kraft=Math.min(1,r/100)
  if(r>=7){
   const u=q.dx/r,v=q.dy/r
   const col=kraft>.86?'#ff995a':'#ffe184'
   const griff=Math.min(kraft*90,u?(Math.sign(u)*161-a)/u:Infinity,v?(Math.sign(v)*251-l)/v:Infinity)
   if(griff>24){
    linie(a+u*18,l+v*18,a+u*griff,l+v*griff,col+'88',6)
    ring(a+u*griff,l+v*griff,8,col,2)
   }
   if(!q.pfad&&hilfe)q.pfad=vorschau(s,q.id,-f*u*kraft,-f*v*kraft)
   if(hilfe)for(const [px,py,art] of q.pfad){
    const x=px*f,y=py*f
    if(art==='kontakt')ring(x,y,17,'#ffe27ca8',1.5)
    else if(art==='bande')ring(x,y,5,'#ffda76',2)
    else if(Math.hypot(x-a,y-l)>22&&Math.hypot(x-b.x*f,y-b.y*f)>12){
     punkt(x+1,y+1,3,'#051836aa')
     punkt(x,y,2.6,art==='ball'?'#ffdf74':'#fff')
    }
   }
   const X=a-u*34,Y=l-v*34
   for(const sign of [-1,1])linie(X,Y,X+u*8+v*6*sign,Y+v*8-u*6*sign,col,3)
   c.beginPath();c.arc(a,l,23,-1.57,6.283*kraft-1.57);c.strokeStyle=col;c.lineWidth=3;c.stroke()
  }
 }
 if(s.tor>=0&&h<1.2&&!ruhig.matches){
  c.globalAlpha=1-h/1.2
  for(let j=0;j<56;j++){
   c.fillStyle=j%3?farben[s.tor^ich]:'#ffd670'
   c.fillRect(x+Math.sin(j*13)*h*170,y-Math.sign(y)*h*(110+j%7*35),5,7)
  }
 }
 c.restore()
}
let hilfe=true
try{hilfe=localStorage.getItem('schnippZiel')!=='aus'}catch{}
function zeigeHilfe(){
 $('hilfe').setAttribute('aria-pressed',String(hilfe))
 $('hilfe').textContent=hilfe?'Zielhilfe an':'Zielhilfe aus'
}
$('hilfe').onclick=()=>{
 hilfe=!hilfe;zeigeHilfe()
 try{localStorage.setItem('schnippZiel',hilfe?'an':'aus')}catch{}
}
zeigeHilfe()
function klang(hz,lang=.095){
 if(!audio||!ton||document.hidden)return
 const o=audio.createOscillator(),g=audio.createGain(),t=audio.currentTime
 o.frequency.value=hz;o.frequency.exponentialRampToValueAtTime(hz*.43,t+lang)
 g.gain.value=.19;g.gain.exponentialRampToValueAtTime(.001,t+lang)
 o.connect(g).connect(audio.destination);o.start();o.stop(t+lang)
}
document.addEventListener('pointerdown',()=>{if(ton&&window.AudioContext){audio??=new AudioContext();if(audio.state==='suspended')audio.resume()}})
$('sound').onclick=()=>{ton=!ton;$('sound').textContent=ton?'♫':'×';klang(600)}
const wartet=()=>duo&&(!online||weg||performance.now()-fern>2200)
const darf=()=>aktiv&&!s.ende&&!s.rollt&&!s.pause&&!wartet()&&(modus==='lokal'||s.zug===ich)
function sync(){
 if(!ich&&online)netz.send({art:'spiel',nr,seq:++seq,s})
}
function los(move){
 if(ich){netz.send({art:'zug',nr,r:s.runde,move});warte=performance.now()+850}
 else if(schuss(s,...move)){klang(390);sync()}
}
feld.onpointerdown=e=>{
 if(!darf()||zug||performance.now()<warte)return
 const r=feld.getBoundingClientRect(),f=ich?-1:1
 let id=0,best=32
 s.feld.forEach((p,i)=>{
  if(p.team!==s.zug)return
  const l=Math.hypot((e.clientX-r.left)*360/r.width-180-p.x*f,(e.clientY-r.top)*550/r.height-275-p.y*f)
  if(l<best){id=i;best=l}
 })
 const angetippt=id
 id=id||markiert
 if(!id)return
 feld.setPointerCapture(e.pointerId)
 zug={id,angetippt,n:e.pointerId,x:e.clientX,y:e.clientY,dx:0,dy:0,scale:360/r.width}
}
feld.onpointermove=e=>{
 if(zug?.n!==e.pointerId)return
 zug.pfad=null
 zug.dx=(e.clientX-zug.x)*zug.scale;zug.dy=(e.clientY-zug.y)*zug.scale
 if(Math.hypot(zug.dx,zug.dy)>=7)zug.gezogen=true
}
feld.onpointerup=e=>{
 if(zug?.n!==e.pointerId)return
 feld.onpointermove(e)
 const {id,dx,dy,angetippt,gezogen}=zug;zug=null
 if(!darf())return
 if(Math.hypot(dx,dy)<7){
  markiert=!gezogen&&angetippt&&markiert!==id?id:0
  return
 }
 markiert=0
 const k=(ich?1:-1)/Math.max(100,Math.hypot(dx,dy))
 los([id,dx*k,dy*k])
}
feld.onlostpointercapture=feld.onpointercancel=e=>{if(e.pointerId===zug?.n)zug=null}
function start(m){
 aktiv=true;modus=m;nr++;s=neu((nr-1)%2);zug=null;markiert=0;kiZeit=0;warte=0;rest=0
 $('start').hidden=true;$('ende').hidden=true;$('unten').hidden=false
 $('noch').textContent='Revanche';sync()
}
$('ki').onclick=()=>{profi=!profi;$('ki').textContent=profi?'KI · Profi':'KI · Locker'}
$('solo').onclick=()=>start('solo')
$('lokal').onclick=()=>start('lokal')
$('noch').onclick=()=>{
 if(ich){netz.send({art:'noch'});$('noch').textContent='Angefragt …'}
 else start(modus)
}
$('menue').onclick=e=>{
 if(!duo&&aktiv){e.preventDefault();aktiv=false;zug=null;$('stand').textContent='0  –  0';$('zeit').textContent='Zug 1';$('status').textContent='';s=neu();nr=0;$('start').hidden=false;$('ende').hidden=$('unten').hidden=true}
}
function wach(){
 zug=null;markiert=0;vor=0
 if(online){netz.send({art:'da',weg:document.hidden});sync()}
}
document.addEventListener('visibilitychange',wach)
window.KoopStart=w=>{
 netz=w;ich=Number(w.role!=='host');start('online')
 w.onMessage(m=>{
  if(!m)return
  if(m.art==='da'){fern=performance.now();weg=!!m.weg;sync()}
  if(!ich&&m.art==='zug'&&m.nr===nr&&s.zug===1&&s.runde===m.r&&Array.isArray(m.move)&&m.move.length===3)los(m.move)
  if(!ich&&m.art==='noch'&&s.ende)$('noch').textContent='Revanche annehmen'
  if(ich&&m.art==='spiel'&&m.seq>empfang&&m.s?.feld?.length===11){
   empfang=m.seq;fern=performance.now()
   if(nr!==m.nr){start('online');nr=m.nr}
   if(s.runde!==m.s.runde||m.s.rollt)zug=null
   s=m.s;rest=0
  }
 })
 const status=st=>{online=st==='connected';fern=performance.now();if(online)wach()}
 w.onStatus(status);status(w.status)
}
function frame(t){
 requestAnimationFrame(frame)
 const dt=vor?Math.max(0,Math.min(.15,(t-vor)/1000)):0;vor=t
 if(!aktiv){if(!duo&&t>=send){bild(t);send=t+250}return}
 const pause=wartet(),rollte=s.rollt
 if(!pause&&!s.ende){
  rest+=dt
  while(rest>=1/hz){tick(s);rest-=1/hz}
  if(modus==='solo'&&s.zug===1&&!s.rollt&&!s.pause){
   if(!kiZeit)kiZeit=t+680
   if(t>=kiZeit){los(gegner(s,profi));kiZeit=0}
  }
 }
 if(online&&(t>=send||rollte!==s.rollt)){
  if(ich)netz.send({art:'da',weg:document.hidden})
  else sync()
  send=t+((s.rollt||s.pause)&&!ich?80:430)
 }
 if(pause)zug=null
 if(!darf())markiert=0
 if(hit!==s.hit){hit=s.hit;if(t-knall>48){klang(670);knall=t}}
 if(tor!==s.tor){tor=s.tor;if(tor>=0){jubel=t;klang(1040,.48)}}
 const text=(id,v)=>{if($(id).textContent!==v)$(id).textContent=v}
 text('stand',s.stand[ich]+'  –  '+s.stand[1-ich]);text('zeit','Zug '+(s.runde+Number(!s.rollt&&!s.ende)))
 text('status',pause?'Warte auf Partner …':s.tor>=0&&!s.ende?'Tor!':'')
 const kraft=zug?Math.min(100,Math.round(Math.hypot(zug.dx,zug.dy))):0
 text('ansage',zug?'Kraft '+kraft+' %':markiert?'Auf freier Fläche ziehen':s.rollt?'Ball im Spiel':modus==='lokal'?(s.zug?'Orange':'Türkis')+' zieht':s.zug===ich?'Dein Zug':modus==='solo'?'KI zieht':'Gegner zieht')
 $('kraft').value=kraft
 if(s.ende&&$('ende').hidden){
  text('resultat',modus==='lokal'?(s.tor?'Orange':'Türkis')+' gewinnt':s.tor===ich?'Gewonnen!':'Verloren')
  $('ende').hidden=false;$('unten').hidden=true
 }
 bild(t)
}
if(duo)$('start').hidden=true
document.body.classList.toggle('duo',duo)
requestAnimationFrame(frame)
