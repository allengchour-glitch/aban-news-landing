import {frei,farben} from './markt.mjs?v=4d40559a93c5'
const tau=2*Math.PI,A=i=>i*tau/18,P=(i,r)=>[Math.sin(A(i))*r,Math.cos(A(i))*r]
const klima=[['#246984','#67bb9c','#fc8466','#ffe4ae'],['#167497','#e7bb78','#ffac4e','#ffd281'],['#1a4466','#549a7a','#ff704b','#ffbb60'],['#283269','#98578e','#ff5390','#ffb7ee'],['#5186af','#e6faf9','#bb6347','#ffdf96'],['#098c95','#94cc60','#ff653e','#ffda7d'],['#247f91','#e2c390','#e37952','#ffdf9b'],['#16214c','#546493','#72effb','#d977fa']]
const icons={0:'⚓',6:'%',9:'🚆',12:'%'}
export function stadt(node,waehle){
 const T=window.THREE
 let gl
 try{gl=new T.WebGLRenderer({canvas:node,alpha:true,antialias:devicePixelRatio<1.6&&!matchMedia('(pointer:coarse)').matches,powerPreference:'low-power'})}catch{return einfach(node,waehle)}
 const sc=new T.Scene(),cam=new T.OrthographicCamera(-10,10,10,-10,.1,125)
 const licht=new T.DirectionalLight(0xffdfa7,.8),himmel=new T.HemisphereLight(0xfffaff,0x928299,.88)
 licht.position.set(-10,16,6);sc.add(licht,himmel)
 const box=new T.BoxGeometry(),rund=new T.CylinderGeometry(1,1,1,48),baum=new T.IcosahedronGeometry(1,0),dach=new T.ConeGeometry(1,1,6)
 const farbe=new T.MeshLambertMaterial(),hell=new T.MeshBasicMaterial()
 const tmp=new T.Object3D(),c=new T.Color(),stapel=new Map()
 // Nur die Teile des aktuell entstehenden Gebäudes werden bewegt.
 let feldNr=-1,bauplatz=-1
 const bauteile=[],matrix=new T.Matrix4()
 function teil(g,f,x,y,z,w,h,d,rot=0,glanz=false){
  const key=g.id*2+Number(glanz)
  if(!stapel.has(key))stapel.set(key,{g,glanz,l:[]})
  tmp.position.set(x,y,z);tmp.rotation.y=rot;tmp.scale.set(w,h,d);tmp.updateMatrix()
  stapel.get(key).l.push([tmp.matrix.clone(),c.set(f).clone(),feldNr])
 }
 const B=(...a)=>teil(box,...a),R=(...a)=>teil(rund,...a),O=(...a)=>teil(baum,...a)
 function fertig(){
  const gruppe=new T.Group()
  for(const {g,glanz,l} of stapel.values()){
   const mesh=new T.InstancedMesh(g,glanz?hell:farbe,l.length)
   l.forEach(([m,col,nr],j)=>{
    mesh.setMatrixAt(j,m);mesh.setColorAt(j,col)
    if(nr>=0&&nr===bauplatz)bauteile.push({mesh,j,m})
   })
   gruppe.add(mesh)
  }
  stapel.clear();return gruppe
 }
 function weg(gruppe){
  if(!gruppe)return
  sc.remove(gruppe);gruppe.traverse(m=>{if(m.isInstancedMesh)m.dispose()})
 }
 const sand='#ffe6b8',stahl='#253750',gold='#ffce62',see='#48eff1'
 let welt,insel,stufen,figuren=[],s,start=true,ziel=-.18,winkel=-.18,höhe=.9,zoom=1,letzter=0,breite=0,hoch=0,ratio=1.5,langsam=0,neu=true
 let seed
 const los=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
 function haus(x,z,w,h,f,a,spitze=false){
  B(stahl,x,h*.5+.12,z,w,h,w,a)
  const etagen=Math.ceil(h/.37)
  for(let i=0;i<etagen;i++){
   const y=.12+(i+.6)*h/etagen
   B(i%3?f:'#f8ebd4',x,y,z,w*1.06,.09,w*1.06,a)
   if(i%2===0)B(los()>.4?gold:'#64d5ff',x,y-.09,z,w*1.012,.053,w*1.012,a,true)
  }
  B(f,x,h+.18,z,w*1.1,.13,w*1.1,a)
  B('#53708a',x,h+.31,z,w*.62,.18,w*.62,a)
  if(spitze){B(sand,x,h+.83,z,.048,1.07,.048);O('#ff624f',x,h+1.38,z,.09,.09,.09,0,true)}
 }
 function gruen(x,z,h){
  O('#256060',x+.12,.09,z+.1,h*.46,.04,h*.33)
  B('#753f31',x,h*.38,z,.09,h*.75,.09)
  const f=welt===3?'#ffa4ba':welt===4?'#e1f5fa':los()>.4?'#54b96a':'#99d956'
  if(welt===4||welt===0)teil(dach,f,x,.74*h,z,h*.36,h,h*.36)
  else O(f,x,h*.73,z,h*.36,h*.47,h*.36)
 }
 function szene(){
  weg(insel);welt=s.welt;seed=welt+876
  const [wasser,land,rot]=klima[welt]
  R(wasser,0,-.77,0,22,.22,22)
  for(let j=0;j<340;j++)B(j%3?'#57bed2':'#b2f1e7',los()*32-16,-.64,los()*32-16,.14+los()*.61,.017,.043)
  R('#172d49',0,-.38,0,8.62,.63,8.62);R(sand,0,-.056,0,8.57,.09,8.57)
  R(land,0,0,0,8.43,.09,8.43);R('#546477',0,.055,0,5.8,.045,5.8)
  R(land,0,.068,0,4.95,.04,4.95)
  for(let i=0;i<84;i++){
   const [x,z]=P(i*18/84,5.36);B('#fff4ce',x,.09,z,.23,.018,.04,A(i*18/84))
  }
  for(let i=0;i<18;i++){
   const a=A(i),[x,z]=P(i,7)
   B(stahl,x,.087,z,2.18,.14,2.13,a)
   B(frei(i)?['#b2d4aa','#91c1a4','#99c7b9'][Math.floor(i/3)%3]:rot,x,.165,z,2.08,.06,2.04,a)
   const [u,v]=P(i,8.13)
   B([gold,'#fc8966','#55e8c0','#a3a0ff','#ff98ce','#66ccff'][Math.floor(i/3)],u,.12,v,2.12,.08,.16,a,true)
   for(const k of [-1,1])gruen(...P(i+.48*k,7.82),.58+los()*.46)
   if(i%3===1){
    const [b,d]=P(i,4.89);B(stahl,b,.59,d,.064,1,.064);O(sand,b,1.12,d,.16,.18,.16,0,true)
   }
  }
  // Zwei Kais und eine Bahntrasse durch die Mitte.
  for(const d of [-1,1]){
   B(stahl,d*11,-.13,0,5.8,.28,1.13)
   for(let i=0;i<3;i++)B(sand,d*(9+i*2),-.3,0,.32,.8,1.26)
   for(let j=0;j<23;j++)B('#a98a77',d*(8.7+j*.22),.04,0,.09,.06,1.01)
  }
  for(let j=0;j<34;j++){
   const r=3.05+los()*1.46,[x,z]=P(j*18/34,r)
   if(Math.abs(z)>.65)gruen(x,z,.74+los()*.82)
  }
  R(wasser,0,.092,1.94,1.96,.045,1.49)
  R('#ddc89b',0,.134,1.94,.88,.055,.88);R(see,0,.17,1.94,.75,.05,.75)
  R(sand,0,.56,1.94,.083,.78,.083);O(see,0,.98,1.94,.31,.25,.31)
  for(let j=-16;j<=16;j++)B('#9b7360',j*.28,.139,0,.16,.065,.71)
  for(const d of [-1,1])B('#d8dbe2',0,.19,d*.22,9,.08,.057)
  for(let j=0;j<13;j++){
   const a=j*2.4,r=1.1+los()*1.72,x=r*Math.cos(a),z=-2+Math.sin(a)*1.08
   const h=.68+los()*(welt===4||welt===5?1.3:3.68)
   haus(x,z,.53+los()*.39,h,j%3?rot:sand,a)
  }
  if(welt===6){
   // Glockenturm am Kai mit Laterne und Kupferdach.
   B('#c66345',0,1.94,-1,.82,3.64,.82)
   B(sand,0,3.93,-1,1.03,.54,1.03)
   for(let i=-1;i<=1;i++)B(stahl,i*.26,3.92,-.48,.14,.39,.03)
   teil(dach,'#389182',0,4.91,-1,.74,1.47,.74)
   for(let j=0;j<4;j++){
    const h=.35+.27*Math.sin(j*Math.PI/3)
    B(sand,(j-1.5)*.52,h,3.16,.52,.24,.52)
   }
  }else if(welt===7){
   for(let j=0;j<17;j++){
    const a=j*.32
    for(const d of [-1,1])B(j%3?'#776ac5':'#79ffec',Math.sin(a)*d*.9,.29+j*.29,-1+d*Math.cos(a)*.9,.63,.19,.48,a,j%3===0)
   }
   R('#4edce6',0,2.6,-1,.18,5,.18,0,true)
   O('#fb83da',0,5.49,-1,.55,.55,.55,0,true)
  }else if(welt===3){
   for(let j=0;j<5;j++){
    const w=1.15-j*.14;B(rot,0,.75+j*.77,-1,w,.76,w)
    teil(dach,stahl,0,1.14+j*.77,-1,w*1.16,.49,w*1.16)
   }
  }else if(welt===0||welt===4){
   for(let j=0;j<2;j++){
    B(sand,j-.5,1.84,-1,.74,3.54,.72)
    teil(dach,'#188883',j-.5,4.29,-1,.58,1.61,.58)
   }
  }else if(welt===5){
   R('#ec5d47',0,1.6,-1,.48,3,.48);for(let j=0;j<4;j++)R(sand,0,.46+.72*j,-1,.49,.33,.49)
   R(gold,0,3.44,-1,.4,.65,.4,0,true);teil(dach,stahl,0,3.97,-1,.76,.5,.76)
  }else haus(0,-1,1.18,welt===1?5.63:4.45,'#77d4ef',0,true)
  for(let i=0;i<17;i++){
   const x=i*1.87-15,z=-11-los()*3,h=1.22+los()*4.4
   if([0,4,5].includes(welt)){
    teil(dach,'#366779',x,h/2-.6,z,2.93,h,2.65)
    if(welt!==5)teil(dach,'#e1f8ff',x,h*.83-.59,z,1.03,.36*h,.96)
   }else haus(x,z,1.28,h,'#536787',0)
  }
  insel=fertig();sc.add(insel)
 }
 function ausbau(){
  weg(stufen);seed=719;bauteile.length=0
  for(const q of s.land){
   if(q.id<0)continue
   const [x,z]=P(q.i,7),f=farben[q.id],a=A(q.i)
   B(f,x,.217,z,2.09,.08,2.06,a,true)
   feldNr=q.i
   // Jede Ausbaustufe hat eine eigene Silhouette, auch aus der Ferne.
   if(q.level===1){
    B(sand,x,.57,z,1.06,.61,1.05,a)
    teil(dach,f,x,1.08,z,.91,.58,.91,a+Math.PI/4)
    B(stahl,x+.26,.97,z+.28,.14,.59,.14,a)
    for(const seite of [-1,1]){
     B('#5ad4e3',x+Math.sin(a)*.54*seite,.61,z+Math.cos(a)*.54*seite,.74,.27,.05,a,true)
    }
   }else if(q.level>1){
    haus(x,z,1.13,q.level===2?1.45:2.65,f,a,q.level===3)
    if(q.level===2){
     B(see,x,1.89,z,.51,.03,.51,a,true)
     for(const seite of [-1,1])B(gold,x+Math.sin(a)*.61*seite,.61,z+Math.cos(a)*.61*seite,.69,.09,.48,a,true)
    }else for(const seite of [-1,1]){
     const dx=x+Math.cos(a)*.62*seite,dz=z-Math.sin(a)*.62*seite
     B('#78d4ee',dx,1.16,dz,.32,1.82,.79,a)
     B(sand,dx,2.09,dz,.34,.1,.8,a)
    }
   }
   else{B(sand,x,.4,z,.73,.35,.74,a);B(f,x,.62,z,.97,.12,.88,a)}
  }
  feldNr=-1
  if(s.bahn)for(let i=0;i<2;i++)haus(2.7-i*5.4,-.8,.81,1.02,'#ff9e45',0)
  stufen=fertig();sc.add(stufen)
 }
 // Fester Mast, schwenkbarer Ausleger, eigenes Hubseil und Last.
 const kran=new T.Group()
 for(const x of [-.075,.075])B(gold,x,2.33,0,.05,4.66,.115)
 for(let j=1;j<=15;j++)B(stahl,0,j*.29,0,.19,.046,.12)
 kran.add(fertig())
 B(gold,.39,4.61,0,2.19,.12,.15)
 B(stahl,-.51,4.42,0,.42,.31,.34)
 B(sand,.14,4.33,0,.32,.36,.32);B('#227297',.14,4.36,0,.34,.18,.34)
 O('#ff472f',0,4.79,0,.09,.1,.09,0,true)
 const arm=fertig();kran.add(arm)
 B(stahl,0,-.5,0,.028,1,.028)
 const seil=fertig();arm.add(seil)
 B('#c17c42',0,-.12,0,.48,.24,.4)
 for(const x of [-.15,.15])B(sand,x,-.12,0,.045,.26,.42)
 const last=fertig();arm.add(last)
 kran.visible=false;sc.add(kran)
 const ring=new T.Mesh(new T.RingGeometry(.89,1,48),new T.MeshBasicMaterial({transparent:true,depthWrite:false,side:T.DoubleSide}))
 ring.rotation.x=-Math.PI/2;ring.visible=false;sc.add(ring)
 const splitter=new T.InstancedMesh(box,hell,26)
 splitter.frustumCulled=false;splitter.visible=false;sc.add(splitter)
 const weich=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)}
 let effekt=null,vorher=null
 function beginn(q,bau){
  const [x,z]=P(q.i,7),a=A(q.i)
  effekt={t:performance.now(),x,z,a,i:q.i,bau,h:[.78,1.42,1.96,4.02][q.level]}
  bauplatz=bau?q.i:-1
  kran.position.set(x-1.08*Math.cos(a),.2,z+1.08*Math.sin(a))
  kran.visible=bau
  ring.position.set(x,.28,z);ring.material.color.set(farben[q.id])
  for(let j=0;j<splitter.count;j++)splitter.setColorAt(j,c.set([gold,sand,farben[q.id],see][j%4]))
  splitter.instanceColor.needsUpdate=true
 }
 function ablauf(t){
  const {x,z,a,bau,h}=effekt,sek=Math.max(0,(t-effekt.t)/1000)
  if(bau){
   const hub=weich((sek-.12)/1.32),senken=weich((sek-1.41)/.32)
   kran.scale.y=Math.max(.001,weich(sek/.2)*(1-weich((sek-1.77)/.39)))
   arm.rotation.y=a+.99*(1-weich((sek-.28)/1.12))+.65*weich((sek-1.69)/.38)
   const laenge=3.78-hub*(h-.29)+senken*.22
   seil.position.set(1.08,4.56,0);seil.scale.y=laenge
   last.position.set(1.08,4.56-laenge,0);last.visible=sek<1.73
   // Einzelne Etagen vom Fundament aus aufbauen. Am Ende Originalmatrizen einsetzen.
   const dach=.24+(h+.21)*weich((sek-.22)/1.46)
   for(const teil of bauteile){
    const {mesh,j,m}=teil
    const y=m.elements[13],d=m.elements[5],unten=y-d/2
    const f=sek>=1.7?1:Math.max(.0001,Math.min(1,(dach-unten)/d))
    if(teil.stand===f)continue
    teil.stand=f
    matrix.copy(m)
    if(f<1){matrix.elements[5]=d*f;matrix.elements[13]=unten+d*f/2}
    mesh.setMatrixAt(j,matrix);mesh.instanceMatrix.needsUpdate=true
   }
  }
  const u=(sek-(bau?1.62:0))/.94
  ring.visible=splitter.visible=u>=0&&u<1
  if(ring.visible){
   ring.scale.setScalar(.55+1.48*(1-(1-u)**3));ring.material.opacity=(1-u)*.91
   for(let j=0;j<splitter.count;j++){
    const b=j*2.4,r=.45+(1.1+j%4*.22)*u
    tmp.position.set(x+r*Math.cos(b),.32+(6.8+j%5*.69)*u-9.8*u*u,z+r*Math.sin(b))
    tmp.rotation.set(b+u*9,u*13,j);tmp.scale.set(.086,.046,.19).multiplyScalar(1-weich((u-.55)/.36))
    tmp.updateMatrix();splitter.setMatrixAt(j,tmp.matrix)
   }
   splitter.instanceMatrix.needsUpdate=true
  }
  if(u>=1){effekt=null;kran.visible=false;bauplatz=-1;bauteile.length=0}
 }
 const labels=[]
 for(let i=0;i<18;i++){
  const cv=document.createElement('canvas');cv.width=112;cv.height=72
  const map=new T.CanvasTexture(cv),m=new T.Sprite(new T.SpriteMaterial({map,depthTest:false,depthWrite:false}))
  m.scale.set(1.53,.99,1);m.renderOrder=5;sc.add(m);labels.push(m)
 }
 const wagen=[]
 for(let j=0;j<6;j++){
  B(farben[j],0,.19,0,.48,.22,.28);B('#fff5dc',0,.34,0,.27,.12,.25)
  for(const d of [-1,1]){
   for(const u of [-1,1])O(stahl,u*.15,.16,d*.136,.079,.079,.043)
   B(gold,.231,.23,d*.075,.04,.044,.06,0,true)
   B('#ff5340',-.23,.23,d*.075,.04,.044,.06,0,true)
  }
  const auto=fertig();sc.add(auto);wagen.push(auto)
  R(stahl,0,.12,0,.4,.16,.4);R(farben[j],0,.29,0,.35,.24,.35)
  O(farben[j],0,.69,0,.36,.51,.35);O(sand,0,1.09,0,.32,.33,.32)
  R(farben[j],0,1.33,.04,.38,.13,.4);B(stahl,0,1.07,.28,.36,.12,.09)
  const f=fertig();sc.add(f);figuren.push(f)
 }
 for(let j=0;j<3;j++){
  B('#e7634d',j*1.12,.46,0,1.06,.54,.51);B(sand,j*1.12,.77,0,1.06,.09,.56)
  for(let k=-1;k<=1;k++)B(stahl,j*1.12+k*.31,.56,0,.25,.21,.54)
 }
 const zug=fertig();sc.add(zug)
 B('#e9674b',0,0,0,1.73,.34,.79);B(sand,0,.26,0,1.28,.31,.69);B(stahl,.1,.51,0,.76,.25,.52)
 const boot=fertig();sc.add(boot)
 const wuerfel=new T.Group();sc.add(wuerfel)
 const material=[]
 for(let i=1;i<=6;i++){
  const cv=document.createElement('canvas');cv.width=cv.height=96;const g=cv.getContext('2d')
  g.fillStyle='#ffe7ac';g.fillRect(0,0,96,96);g.fillStyle='#ffffea';g.beginPath();g.roundRect(2,2,92,92,15);g.fill();g.fillStyle='#1b3151'
  for(const n of [[],[4],[0,8],[0,4,8],[0,2,6,8],[0,2,4,6,8],[0,2,3,5,6,8]][i]){
   g.beginPath();g.arc(23+n%3*25,23+Math.floor(n/3)*25,8,0,tau);g.fill()
  }
  material.push(new T.MeshBasicMaterial({map:new T.CanvasTexture(cv),depthTest:false}))
 }
 const dice=new T.Mesh(new T.BoxGeometry(2.3,2.3,2.3),[2,5,1,6,3,4].map(i=>material[i-1]))
 dice.renderOrder=10;wuerfel.add(dice)
 const regen=new T.BufferGeometry(),punkte=new Float32Array(180*3)
 regen.setAttribute('position',new T.BufferAttribute(punkte,3))
 const wetter=new T.Points(regen,new T.PointsMaterial({size:.09,color:0xffffff,opacity:.65,transparent:true}))
 wetter.frustumCulled=false;sc.add(wetter)
 let zeit=0,animation=null,besitz='',finger,halt=false
 const spar=matchMedia('(prefers-reduced-motion:reduce)').matches
 function anzeigen(state,intro,bewegung){
  // Lokale Runden ändern dasselbe Objekt, Online-Runden ersetzen es.
  // Der Vergleich braucht deshalb eine separate Momentaufnahme.
  const gleich=!intro&&!start&&welt===state.welt&&s?.id===state.id&&vorher
  s=state;start=intro
  if(welt!==s.welt){szene();besitz=''}
  const sign=s.land.map(q=>q.id+':'+q.level).join()+s.bahn
  if(sign!==besitz||!gleich){
   effekt=null;bauplatz=-1;kran.visible=ring.visible=splitter.visible=false
   if(gleich&&!spar){
    const bau=s.land.find(q=>q.id>=0&&q.level>vorher[q.i].level)
    const kauf=s.land.find(q=>q.id>=0&&q.id!==vorher[q.i].id)
    if(bau||kauf)beginn(bau||kauf,!!bau)
   }
   ausbau();besitz=sign
   vorher=s.land.map(({id,level})=>({id,level}))
  }
  for(const [i,m] of labels.entries()){
   m.visible=!start
   const q=s.land[i]
   if(m.userData.besitzer===q.id)continue
   m.userData.besitzer=q.id
   const map=m.material.map,g=map.image.getContext('2d')
   g.clearRect(0,0,112,72);g.fillStyle=q.id<0?'#10223deb':farben[q.id];g.beginPath();g.roundRect(3,4,106,64,22);g.fill()
   g.fillStyle=q.id<0?sand:stahl;g.font='bold 44px sans-serif';g.textAlign='center';g.fillText(icons[i]||String(i).padStart(2,'0'),56,53)
   map.needsUpdate=true
   const [x,z]=P(i,7.55);m.position.set(x,.62,z)
  }
  if(bewegung&&!spar)animation={...bewegung,t:performance.now(),von:winkel}
  else animation=null
  const a=-A(s.leute[s.zug].pos)
  if(!halt&&!start){
   ziel=winkel+Math.atan2(Math.sin(a-winkel),Math.cos(a-winkel))
   if(spar)winkel=ziel
   if(animation)animation.nach=ziel
  }
  neu=true
 }
 function groesse(){
  breite=node.clientWidth;hoch=node.clientHeight
  if(!breite||!hoch)return
  gl.setPixelRatio(Math.min(devicePixelRatio,ratio,Math.sqrt(770000/breite/hoch)))
  gl.setSize(breite,hoch,false);neu=true
 }
 new ResizeObserver(groesse).observe(node);groesse()
 // Weiche Kamerafahrt zur Baustelle. Handbewegungen haben Vorrang.
 let fokus=0,fx=0,fz=0,vorherAktiv=false
 document.addEventListener('visibilitychange',()=>{
  finger=null;vorherAktiv=false;langsam=0;neu=true
 })
 function bild(t){
  requestAnimationFrame(bild)
  if(!s||document.hidden||!hoch||!breite)return
  const dt=t-letzter,aktiv=!!effekt||fokus>.001||!!animation||Math.abs(ziel-winkel)>.001||finger
  if(!neu&&dt<(aktiv?14:spar?1000:start?45:60))return
  // Nur auf aufeinanderfolgende langsame Bewegungsbilder reagieren.
  if(aktiv&&vorherAktiv&&dt>39)langsam+=dt>80?3:1
  else langsam=Math.max(0,langsam-1)
  vorherAktiv=!!aktiv
  if(langsam>9&&ratio>.91){ratio=Math.max(.9,ratio-.2);langsam=0;groesse()}
  neu=false;letzter=t;zeit+=Math.min(dt,60)*.001
  if(start&&!spar)ziel+=Math.min(dt,65)*.000034
  if(animation&&t-animation.t>1480)animation=null
  const u=animation?Math.max(0,(t-animation.t)/1000):2
  const fahrt=weich((u-.51)/.92)
  if(animation&&!halt&&animation.nach!=null)winkel=animation.von+(animation.nach-animation.von)*fahrt
  else winkel+=(ziel-winkel)*(1-Math.exp(-Math.min(dt,70)*.009))
  const nah=effekt?.bau&&!halt&&!start&&!animation&&zoom===1
  if(nah){fx=effekt.x;fz=effekt.z}
  const grad=nah?1-weich((t-effekt.t-1690)/720):0
  if(!finger)fokus+=(grad-fokus)*(1-Math.exp(-Math.min(dt,60)*.005))
  if(fokus<.001||start||spar)fokus=0
  const k=breite/hoch,h=start?Math.max(5,6.6/k):Math.max(8.34,9.12/k)/(zoom+1.08*fokus)
  cam.left=-h*k;cam.right=h*k;cam.top=h;cam.bottom=-h;cam.updateProjectionMatrix()
  const a=start?.59:höhe-.14*fokus
  cam.position.set(-32*Math.sin(winkel)*Math.cos(a),32*Math.sin(a),32*Math.cos(winkel)*Math.cos(a))
  cam.lookAt(0,start?1.6:.62,0)
  cam.position.x+=fx*fokus*.88
  cam.position.z+=fz*fokus*.88
  cam.position.y+=fokus*.64
  if(effekt)ablauf(t)
  const nacht=s.welt===7||s.welt===3||s.runde%5===4
  himmel.intensity=nacht?.52:.94;licht.intensity=nacht?.36:.81;licht.color.set(nacht?'#c99aff':klima[welt][3])
  wuerfel.visible=u<.77
  if(wuerfel.visible){
   wuerfel.quaternion.copy(cam.quaternion)
   const v=Math.min(1,u/.53)
   dice.rotation.set([[0,0],[1.571,0],[0,-1.571],[0,0],[0,Math.PI],[0,1.571],[-1.571,0]][s.wuerfel][0]+(1-v)**2*12.566,
    [0,0,-1.571,0,Math.PI,1.571,0][s.wuerfel]+(1-v)**2*18.85,0)
   dice.position.y=v<.7?1.65*4*(v/.7)*(1-v/.7):.28*4*((v-.7)/.3)*(1-(v-.7)/.3)
   dice.scale.setScalar((.55+.45*weich(u/.1))*(1-weich((u-.63)/.14)))
  }
  figuren.forEach((f,j)=>{
   const p=s.leute[j];f.visible=!!p&&!p.aus&&!start;if(!f.visible)return
   const v=fahrt,geht=animation?.id===j&&v<1
   const pos=geht?animation.pos+s.wuerfel*v:p.pos
   const anzahl=s.leute.filter(l=>l.pos===p.pos&&!l.aus)
   const [x,z]=P(pos+(geht?0:(anzahl.indexOf(p)-(anzahl.length-1)*.5)*.17),6.31)
   const bogen=(v*s.wuerfel)%1,hub=geht?4*bogen*(1-bogen):0
   const feder=animation?.id===j?.10*Math.exp(-Math.pow((u-1.41)/.046,2)):0
   f.position.set(x,.25+hub*.66+(j===s.zug&&!spar?.075+.065*Math.sin(zeit*4):0),z)
   f.rotation.set(0,-winkel,-hub*.16)
   const mass=j===s.zug?1.25:.9
   f.scale.set(1+feder,1-feder,1+feder).multiplyScalar(mass)
  })
  wagen.forEach((o,j)=>{const a=zeit*.47+j*1.047;o.position.set(Math.sin(a)*5.34,0,Math.cos(a)*5.34);o.rotation.y=a})
  zug.visible=s.bahn||start;zug.position.x=5.2-(zeit*1.98)%12
  boot.position.set(9.81*Math.sin(.22*zeit),-.46,9.81*Math.cos(.22*zeit));boot.rotation.y=zeit*.22;boot.rotation.x=spar?0:.048*Math.sin(zeit*2.7)
  wetter.visible=!spar&&(welt===4||s.runde%5===3)
  if(wetter.visible){
   for(let j=0;j<180;j++){
    punkte[j*3]=j*13.79%20-10+Math.sin(j+zeit)*.38;punkte[j*3+2]=j*7.24%20-10
    punkte[j*3+1]=9-(j*4.28+zeit*(welt===4?1.3:7))%9
   }
   regen.attributes.position.needsUpdate=true
  }
  gl.render(sc,cam)
 }
 node.onpointerdown=e=>{if(!start){finger=[e.clientX,e.clientY,winkel,höhe];node.setPointerCapture(e.pointerId)}}
 node.onpointermove=e=>{
  if(!finger)return
  const dx=e.clientX-finger[0],dy=e.clientY-finger[1]
  if(Math.abs(dx)+Math.abs(dy)<6)return
  halt=true;ziel=finger[2]+dx*.009;höhe=Math.min(1.47,Math.max(.54,finger[3]+dy*.005));neu=true
 }
 node.onlostpointercapture=node.onpointercancel=()=>finger=null
 node.onpointerup=e=>{
  if(!finger)return
  const f=finger;finger=null
  if(Math.hypot(e.clientX-f[0],e.clientY-f[1])>8)return
  const r=node.getBoundingClientRect(),ray=new T.Raycaster()
  ray.setFromCamera({x:2*(e.clientX-r.left)/r.width-1,y:1-2*(e.clientY-r.top)/r.height},cam)
  const v=ray.ray.intersectPlane(new T.Plane(new T.Vector3(0,1,0),-.2),new T.Vector3())
  if(v&&Math.hypot(v.x,v.z)>5.5)waehle((Math.round(Math.atan2(v.x,v.z)*18/tau)+18)%18)
 }
 node.addEventListener('webglcontextrestored',()=>{neu=true})
 requestAnimationFrame(bild)
 return {anzeigen,zoom(){zoom=zoom===1?1.49:1;neu=true},reset(){halt=false;animation=null;zoom=1;höhe=.9;ziel=-A(s.leute[s.zug].pos);neu=true}}
}
function einfach(node,waehle){
 const g=node.getContext('2d')
 let s
 function anzeigen(state){
  s=state;node.width=node.height=740;g.fillStyle='#16344b';g.fillRect(0,0,740,740)
  for(let i=0;i<18;i++){
   const [x,z]=P(i,303),q=s.land[i]
   g.fillStyle=farben[q.id]||'#ddcfa5';g.beginPath();g.arc(370+x,370+z,48,0,tau);g.fill()
   g.fillStyle='#132539';g.font='bold 26px sans-serif';g.textAlign='center';g.fillText(icons[i]||i,370+x,373+z)
   if(q.level)g.fillText('★'.repeat(q.level),370+x,400+z)
  }
  for(const p of s.leute){const [x,z]=P(p.pos,216-p.id*12);g.fillStyle=farben[p.id];g.beginPath();g.arc(370+x,370+z,15,0,tau);g.fill()}
 }
 node.onclick=e=>waehle((Math.round(Math.atan2(e.offsetX/node.clientWidth-.5,e.offsetY/node.clientHeight-.5)*18/tau)+18)%18)
 return {anzeigen,zoom(){},reset(){}}
}
