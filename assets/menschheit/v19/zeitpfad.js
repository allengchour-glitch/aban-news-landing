import daten from './zeitkunst.js?v=89a4d75e2783'
// Modellpaare, Blickwinkel, Farben von unten nach oben und ein Hinweis je Epoche.
const zeiten=[
 ['Altsteinzeit','Hirsch und Zelt',.45,0,'73412f b87643 e7bd81','753c2e c37646 f9c379','Das Geweih ragt weit über den Zeltrand.'],
 ['Jungsteinzeit','Kuh und Zaun',.8,.4,'432a22 b76d42 f5ddaa','81522e a46c3d e8b978','Richte die Hörner und die Zaunpfähle aus.'],
 ['Bronzezeit','Kahn und Gefäß',.4,0,'512c1e b4622f fad287','8c442a d48547 ffce7b','Achte auf den Bug und den Hals des Gefäßes.'],
 ['Eisenzeit','Hammer und Schild',.5,-.3,'724021 8b532f b4ced5','6c858f cb7732 ffd878','Die Schildkante verrät die Richtung.'],
 ['Antike','Tor und Säule',1.57,0,'b28560 ffeac1 f5bc79','ab845e f6dbb6 fff3db','Schau durch den Torbogen.'],
 ['Mittelalter','Markt und Karren',-.65,.8,'8c4921 f3b761 c83f23','633522 c17b41 edbd76','Die Deichsel zeigt zum Rand des Markts.'],
 ['Frühe Neuzeit','Segler und Fracht',1.23,0,'955127 f9d195 fff3cf','734524 ae6133 e3984c','Peile die Mastspitze an.'],
 ['Industriezeit','Lok und Signal',1.2,.7,'3d3b41 347384 eba342','573929 b7ada6 f55436','Achte auf die Position des Signals.'],
 ['Gegenwart','Flugzeug und Radarturm',.83,.3,'316792 f6f0da e76934','528193 cbe9ee e36535','Beide Flügel müssen ins Licht passen.'],
 ['Vegane Zukunft','Gartenroboter und Windrad',.46,-.4,'336b66 73dba8 f5ffe9','639ca0 ccf3e0 78e6c8','Finde die Stellung der drei Rotorblätter.']
]
const cache=[],tau=2*Math.PI,schritt=tau/12
function form(n){
 if(cache[n])return cache[n]
 const raw=atob(daten[n]),byte=i=>raw.charCodeAt(i),wort=i=>byte(i)+256*byte(i+1)
 const ende=2+3*wort(0),punkte=[],flaechen=[],farben=zeiten[n>>1][4+n%2].split(' ').map(h=>[0,2,4].map(j=>parseInt(h.slice(j,j+2),16)))
 let hoch=0
 for(let i=2;i<ende;i+=3){
  const y=byte(i+1)/255
  punkte.push([byte(i)/255-.5,y,byte(i+2)/255-.5]);hoch=Math.max(hoch,y)
 }
 for(let i=ende;i<raw.length;i+=6){
  const a=wort(i),b=wort(i+2),c=wort(i+4),h=(punkte[a][1]+punkte[b][1]+punkte[c][1])/(3*hoch)
  flaechen.push([a,b,c,farben[h<.26?0:h<.68?1:2]])
 }
 return cache[n]={punkte,flaechen,hoch}
}
function paar(n){
 const teile=[]
 for(let j=0;j<2;j++){
  const f=form(n*2+j),winkel=zeiten[n][2+j],c=Math.cos(winkel),s=Math.sin(winkel),k=j?(n===9?.80:.58):1
  teile.push({punkte:f.punkte.map(([x,y,z])=>[k*(x*c+z*s)+(j?.58:-.25),y*k,k*(z*c-x*s)+(j?.21:0)]),flaechen:f.flaechen})
 }
 return teile
}
const epoche=c=>!c?.origin?0:c.origin.era===8&&c.tech>=5?9:Math.min(9,c.origin.era)
const schluessel='menschheit.zeitpfad.1'
let sterne=0
try{sterne=Number(localStorage.getItem(schluessel))&1023}catch{}
const anzahl=()=>sterne.toString(2).replace(/0/g,'').length
function galerie(T,ort,boden,stadt){
 const n=epoche(stadt),gruppe=new T.Group()
 gruppe.name='Zeitpfad · '+zeiten[n][0]
 const x=-11.6,z=-6.5
 gruppe.position.set(x,boden(x,z),z)
 // Ein ruhender Sockel und ein Modellpaar. Keine zusätzlichen Schattenpässe.
 const sockel=new T.Mesh(new T.CylinderGeometry(1.56,1.72,.48,12),new T.MeshLambertMaterial({color:0x685342}))
 sockel.position.y=.14
 const figur=new T.Group()
 const pos=[],rgb=[],farbe=new T.Color()
 for(const teil of paar(n))for(const [a,b,c,col] of teil.flaechen){
  farbe.setRGB(...col.map(v=>v/255)).convertSRGBToLinear()
  for(const i of [a,b,c]){pos.push(...teil.punkte[i]);rgb.push(farbe.r,farbe.g,farbe.b)}
 }
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(pos,3))
 geo.setAttribute('color',new T.Float32BufferAttribute(rgb,3))
 geo.computeVertexNormals()
 figur.add(new T.Mesh(geo,new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide})))
 figur.scale.setScalar(1.66);figur.position.y=.39
 gruppe.add(sockel,figur);ort.add(gruppe)
 const still=matchMedia('(prefers-reduced-motion: reduce)').matches
 let letzte=-1,gold=null
 return kamera=>{
  const nah=!kamera||(kamera.x-x)**2+(kamera.z-z)**2<10000
  gruppe.visible=nah
  if(!nah)return
  const neu=!!(sterne&(1<<n))
  if(neu!==gold){gold=neu;sockel.material.color.setHex(gold?0xe9a63e:0x685342)}
  const t=performance.now()
  if(!still&&t-letzte>48&&!document.hidden){
   figur.rotation.y=Math.sin(t*.00043+n)*.35
   if(n===8)figur.position.y=.53+Math.sin(t*.002)*.13
   letzte=t
  }
 }
}
// Orthografische Projektion derselben Dreiecke für das Rätsel, ohne zweiten WebGL-Kontext.
function bild(ctx,teile,winkel,kippen,ziel){
 const c=Math.cos(winkel),s=Math.sin(winkel),u=Math.cos(kippen),v=Math.sin(kippen),liste=[]
 for(const teil of teile){
  const p=teil.punkte.map(([x,y,z])=>{
   const d=z*c-x*s
   return [180+166*(x*c+z*s),138+166*(v*d-u*(y-.37)),d*u+(y-.37)*v]
  })
  for(const [i,j,k,rgb] of teil.flaechen){
   const a=p[i],b=p[j],d=p[k],ax=b[0]-a[0],ay=b[1]-a[1],bx=d[0]-a[0],by=d[1]-a[1],nz=ax*by-ay*bx
   if(nz>=-.01)continue
   let ton='#ffe18a'
   if(!ziel){
    const az=(b[2]-a[2])*166,bz=(d[2]-a[2])*166,nx=ay*bz-az*by,ny=az*bx-ax*bz
    const licht=.66+.57*Math.max(0,(nx*.44-ny*.8-nz*.4)/Math.hypot(nx,ny,nz))
    ton='rgb('+rgb.map(q=>Math.min(255,Math.round(q*licht))).join(',')+')'
   }
   liste.push([a,b,d,ton,a[2]+b[2]+d[2]])
  }
 }
 if(!ziel)liste.sort((a,b)=>a[4]-b[4])
 ctx.lineWidth=ziel?4:.57;ctx.lineJoin='round'
 for(const [a,b,d,ton] of liste){
  ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.lineTo(d[0],d[1]);ctx.closePath()
  ctx.fillStyle=ctx.strokeStyle=ton;ctx.fill();ctx.stroke()
 }
}
function oeffnen(start=0){
 if(document.querySelector('#zeitraum'))return
 const el=document.createElement('dialog')
 el.id='zeitraum';el.setAttribute('aria-label','Zeitwerkstatt')
 el.innerHTML=`<style>
 #zeitraum{position:fixed;inset:0;margin:auto;width:min(94vw,430px);max-height:94dvh;overflow:auto;background:#123f3c;color:#fff8df;border:1px solid #85bdb0;border-radius:25px;padding:16px;box-sizing:border-box;font:600 16px/1.35 system-ui;text-align:center;touch-action:pan-y}
 #zeitraum::backdrop{background:#041916dc}
 #zeitraum button{border:none;border-radius:14px;background:#27615b;color:#fffdf0;font:bold 16px system-ui;min-width:44px;min-height:45px;padding:6px;cursor:pointer;box-shadow:0 3px #072924}
 #zeitraum .zr{display:flex;align-items:center;justify-content:space-between;gap:8px}
 #zeitraum h2{font:700 24px Georgia;margin:7px 0;color:#fff5ce}
 #zeitraum small{color:#9fddd0;font-size:13px;letter-spacing:.05em}
 #zeitraum canvas{width:100%;height:auto;max-height:40dvh;object-fit:contain;touch-action:none;display:block;background:radial-gradient(ellipse,#36796b,#0a3031 76%);border-radius:18px;margin:12px 0}
 #zeitraum p{color:#f2faef;font:500 15px/1.3 system-ui;min-height:2.6em;margin:10px 0}
 #zeitraum .zr button:nth-child(2){flex:1}
 #zeitraum .gold{background:#ffd16e;color:#20302b;font-weight:800}
 #zeitraum .za{display:flex;gap:5px;justify-content:center;margin:12px 0}
 #zeitraum .za i{height:5px;flex:1;background:#49847a;border-radius:5px}
 #zeitraum .za i.da{background:#ffcf65}
 #zeitraum .za i.jetzt{outline:2px solid white;outline-offset:1px}
 #zeitraum [hidden]{display:none}
 </style><div class="zr"><small>ZEITWERKSTATT</small><strong></strong><button aria-label="Schließen">×</button></div>
 <div class="za"></div><small></small><h2></h2>
 <canvas width="720" height="560" aria-label="Modell drehen und in die goldene Form einpassen"></canvas>
 <div class="zr"><button aria-label="Nach links drehen">↶</button><button>Kippen</button><button aria-label="Nach rechts drehen">↷</button></div>
 <p role="status"></p><div class="zr"><button aria-label="Vorige Epoche">‹</button><button>Tipp</button><button aria-label="Nächste Epoche">›</button></div>`
 document.body.append(el)
 const [zu,links,kipp,rechts,vor,tipp,weiter]=el.querySelectorAll('button'),canvas=el.querySelector('canvas'),ctx=canvas.getContext('2d'),info=el.querySelector('p')
 const schatten=document.createElement('canvas');schatten.width=720;schatten.height=560
 const hintergrund=schatten.getContext('2d');hintergrund.scale(2,2)
 let n,teile,ziel,neigung,dreh,hoehe,gewonnen,zug,animation=0,hilfe
 function leiste(){
  el.querySelector('strong').textContent='★ '+anzahl()+' / 10'
  el.querySelector('.za').innerHTML=zeiten.map((_,i)=>'<i class="'+((sterne>>i)&1?'da ':'')+(n===i?'jetzt':'')+'"></i>').join('')
 }
 const sicht=y=>[.12,.46,.81][y]
 function zeichne(w){
  ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,720,560)
  ctx.drawImage(schatten,0,0);ctx.scale(2,2)
  bild(ctx,teile,w*schritt,sicht(hoehe),false)
 }
 function pruefen(){
  gewonnen=dreh===ziel&&hoehe===neigung
  tipp.className=gewonnen?'gold':''
  tipp.textContent=gewonnen?'Weiter':'Tipp'
  if(gewonnen){
   sterne|=1<<n
   try{localStorage.setItem(schluessel,String(sterne))}catch{}
   info.textContent=sterne===1023?'Alle zehn Epochen gesammelt!':'Passt! Dein Sockel in Feuerhain glänzt jetzt golden.'
   leiste()
  }else info.textContent='Drehe und kippe das Modell in die goldene Silhouette.'
 }
 function laden(i){
  n=(i+10)%10;teile=paar(n);hilfe=0;zug=null;cancelAnimationFrame(animation)
  ziel=[10,3,9,7,5,8,2,4,7,9][n];neigung=(n+1)%3;dreh=0;hoehe=n<2?neigung:(neigung+1)%3
  el.querySelector(':scope > small').textContent=(n+1)+' / 10 · '+zeiten[n][0]
  el.querySelector('h2').textContent=zeiten[n][1]
  hintergrund.clearRect(0,0,360,280);bild(hintergrund,teile,ziel*schritt,sicht(neigung),true)
  leiste();zeichne(dreh);pruefen()
 }
 function drehen(k){
  cancelAnimationFrame(animation)
  const alt=dreh;dreh=((dreh+k)%12+12)%12;pruefen()
  if(!k||matchMedia('(prefers-reduced-motion: reduce)').matches)return zeichne(dreh)
  const start=performance.now()
  function schwenk(t){
   const f=Math.min(1,Math.max(0,(t-start)/165))
   zeichne(alt+k*(1-(1-f)**3))
   if(f<1)animation=requestAnimationFrame(schwenk)
  }
  animation=requestAnimationFrame(schwenk)
 }
 links.onclick=()=>drehen(-1);rechts.onclick=()=>drehen(1)
 kipp.onclick=()=>{hoehe=(hoehe+1)%3;drehen(0)}
 vor.onclick=()=>laden(n-1);weiter.onclick=()=>laden(n+1)
 tipp.onclick=()=>{
  if(gewonnen)return laden(n+1)
  const delta=(ziel-dreh+12)%12
  info.textContent=!hilfe++?zeiten[n][6]:hoehe!==neigung?'Tippe auf „Kippen“.':delta<=6?delta+' Schritte nach rechts.':(12-delta)+' Schritte nach links.'
 }
 canvas.onpointerdown=e=>{
  if(zug||e.button!==0)return
  cancelAnimationFrame(animation);canvas.setPointerCapture(e.pointerId);zug={x:e.clientX,id:e.pointerId}
 }
 canvas.onpointermove=e=>{
  if(zug?.id!==e.pointerId)return
  const k=Math.trunc((e.clientX-zug.x)/28)
  if(k){zug.x+=k*28;dreh=((dreh+k)%12+12)%12;zeichne(dreh);pruefen()}
 }
 canvas.onlostpointercapture=()=>{zug=null;zeichne(dreh)}
 el.onkeydown=e=>{e.stopPropagation();if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();drehen(e.key==='ArrowLeft'?-1:1)}}
 // Nach einer Wischgeste unterdrücken manche Browser den nächsten synthetischen Klick.
 // Nur kurze, ruhige Berührungen auslösen. Tastatur und Screenreader behalten click.
 for(const taste of el.querySelectorAll('button')){
  let beginn,letzter=-1000
  taste.onpointerdown=e=>{beginn=e.pointerType==='touch'&&e.isPrimary?e:null}
  taste.onpointercancel=()=>{beginn=null}
  taste.onpointerup=e=>{
   const b=beginn;beginn=null
   if(!b||b.pointerId!==e.pointerId||Math.hypot(e.clientX-b.clientX,e.clientY-b.clientY)>10||e.timeStamp-b.timeStamp>600)return
   letzter=performance.now();taste.click()
  }
  taste.addEventListener('click',e=>{
   if(e.detail&&performance.now()-letzter<500){e.preventDefault();e.stopImmediatePropagation()}
  },true)
 }
 zu.onclick=()=>el.close()
 el.onclose=()=>{cancelAnimationFrame(animation);el.remove()}
 laden(start);el.showModal()
}
window.Zeitpfad={galerie,epoche,oeffnen}
document.getElementById('zeitknopf').onclick=()=>oeffnen(Math.max(0,zeiten.findIndex((_,i)=>!(sterne&(1<<i)))))
