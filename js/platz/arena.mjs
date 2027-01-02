// Die unabhängige Spiellogik bleibt in Feldkoordinaten. Die Kamera neigt sich nur um die Querachse.
export function arena(canvas,rasen){
 const T=window.THREE
 if(!T)return null
 let gl
 try{
  gl=new T.WebGLRenderer({canvas,antialias:devicePixelRatio<1.6,powerPreference:'low-power'})
 }catch{return null}
 const sz=new T.Scene(),cam=new T.OrthographicCamera(-180,180,275,-275,1,2000)
 const blende=new T.HemisphereLight(0xfff6e8,0x7585a3,.94)
 const licht=new T.DirectionalLight(0xffeddc,.76);licht.position.set(-160,300,-240)
 sz.add(blende,licht)
 sz.background=new T.Color(0x06192e)
 const kiste=new T.BoxGeometry(),kreise=new Map()
 const farben=['#29e9da','#ff5936'],gold='#ffcf78'
 const matt=(color,opt={})=>new T.MeshPhongMaterial({color,...opt})
 const lichtfarbe=color=>new T.MeshBasicMaterial({color})
 function mesh(g,m,x,y,z,parent=sz){
  const o=new T.Mesh(g,m);o.position.set(x,y,z);parent.add(o);return o
 }
 function platte(x,y,z,w,h,m,parent=sz){
  const o=mesh(new T.PlaneGeometry(w,h),m,x,y,z,parent)
  o.rotation.x=-Math.PI/2;return o
 }
 function textur(w,h,malen){
  const el=document.createElement('canvas');el.width=w;el.height=h;malen(el.getContext('2d'))
  const map=new T.CanvasTexture(el);map.anisotropy=Math.min(4,gl.capabilities.getMaxAnisotropy());return map
 }
 const gras=textur(768,1200,c=>{
  c.drawImage(rasen,rasen.width*20/360,rasen.height*25/550,rasen.width*320/360,rasen.height*500/550,0,0,768,1200)
  // Mähstreifen und eine Rautenprägung im Rasen, beide im Texturatlas.
  for(let j=0;j<12;j++){
   c.fillStyle=j%2?'#bef17c29':'#061a4119';c.fillRect(0,100*j,768,100)
  }
  c.strokeStyle='#e2ffb32e';c.lineWidth=9
  for(let r=44;r<110;r+=26){
   c.beginPath();c.moveTo(384,600-r);c.lineTo(384+r,600);c.lineTo(384,600+r);c.lineTo(384-r,600);c.closePath();c.stroke()
  }
  for(let i=0;i<68000;i++){c.fillStyle=i%2?'#18391417':'#d9ffaf17';c.fillRect(Math.random()*768,Math.random()*1200,1,4)}
  const l=c.createRadialGradient(384,600,60,384,600,720)
  l.addColorStop(0,'#cffe7030');l.addColorStop(1,'#06102d66')
  c.fillStyle=l;c.fillRect(0,0,768,1200)
 })
 const platz=platte(0,0,0,320,500,new T.MeshBasicMaterial({map:gras}))
 const teile=[],fans=[],lampen=[],banner=[]
 function bau(x,y,z,w,h,d,f,l=teile){l.push([x,y,z,w,h,d,f])}
 function menge(l,m,modell=kiste){
  const o=new T.InstancedMesh(modell,m,l.length),matrix=new T.Matrix4()
  l.forEach(([x,y,z,w,h,d,f],i)=>{
   matrix.makeScale(w,h,d);matrix.setPosition(x,y,z)
   o.setMatrixAt(i,matrix);o.setColorAt(i,new T.Color(f))
  })
  o.frustumCulled=false;sz.add(o);return o
 }
 bau(0,-6,0,342,11,518,'#10253b')
 const netz=textur(256,64,c=>{
  c.strokeStyle='#fff';c.lineWidth=1.5
  for(let x=-64;x<330;x+=16){
   c.beginPath();c.moveTo(x,0);c.lineTo(x+48,64);c.moveTo(x,0);c.lineTo(x-48,64);c.stroke()
  }
 })
 const netzstoff=new T.MeshBasicMaterial({map:netz,transparent:true,opacity:.52,side:T.DoubleSide,depthWrite:false})
 for(const f of [-1,1]){
  const col=farben[f>0?0:1]
  bau(f*163,3,0,6,7,506,'#23344f')
  bau(f*162,7,0,2,1,505,col,lampen)
  for(const side of [-1,1]){
   bau(114*side,3,253*f,94,7,6,'#192742')
   bau(114*side,7,253*f,94,1,2,col,lampen)
   bau(66*side,10,249*f,5,20,5,'#fffbe4')
   bau(66*side,8,269*f,2,16,2,'#cad8df')
   bau(66*side,18,259*f,2,2,22,'#fffbe4')
  }
  bau(0,20,249*f,136,3,3,'#fffbe4')
  bau(0,16,269*f,134,2,2,'#c8d9f3')
  platte(0,18,259*f,132,21,netzstoff)
  mesh(new T.PlaneGeometry(132,18),netzstoff,0,9,269*f)
  for(let i=0;i<13;i++){
   const p=175+i*7,h=2+i*4
   bau(f*p,h-4,0,8,6,765,'#1d2a40')
   bau(0,h-4,f*(279+i*7),343,6,8,'#1d2a40')
   for(let j=-45;j<=45;j++){
    if(j%14===0)continue
    if(Math.random()<.14||Math.abs(j)>35||i>8)continue
    const trikot=[col,'#efddbd','#415698','#34476c','#101a3e',col][Math.floor(Math.random()*6)]
    const z=j*8+Math.random()*3,haut=['#9c6252','#59373a','#c07755','#fed1a1'][Math.floor(Math.random()*4)]
    const oben=h+Math.random()*3
    if(i<4)fans.push([f*p,oben,z,7,9,7,trikot],[f*p,oben+5,z,5,5,5,haut])
    if(Math.abs(j)<=20)fans.push([z,oben+1,f*(279+i*7),7,9,7,trikot],[z,oben+6,f*(279+i*7),5.5,5,5.5,haut])
   }
  }
  for(const j of [-1,1]){
   const x=j*106
   bau(x,18,280*f,1,36,1,'#ced6e7')
   const stoff=textur(128,64,c=>{
    c.fillStyle=col;c.fillRect(0,0,128,64)
    c.fillStyle='#fff6d5';c.fillRect(0,24,128,16);c.fillRect(34,0,16,64)
   })
   const fahne=mesh(new T.PlaneGeometry(28,16,6,1),new T.MeshBasicMaterial({map:stoff,side:T.DoubleSide}),x+14,29,280*f)
   fahne.rotation.x=-.52
   banner.push(fahne)
  }
  for(const j of [-1,1]){
   const map=textur(512,64,c=>{
    c.fillStyle='#10172e';c.fillRect(0,0,512,64)
    c.fillStyle=col;c.fillRect(0,0,512,4);c.fillRect(0,60,512,4)
    c.font='italic 900 43px sans-serif';c.textAlign='center';c.fillText('★  ABAN  ★',256,48)
   })
   platte(111*j,6,261*f,84,11,new T.MeshBasicMaterial({map}))
  }
  for(const j of [-1,1]){
   const x=f*215,z=j*259
   bau(x,62,z,4,126,4,'#677d93')
   bau(x,126,z,38,4,18,'#213444')
   for(let i=-2;i<=2;i++)for(let k=-1;k<=1;k++)bau(x+i*7,129,z+k*5,6,2,4,'#f5ffff',lampen)
  }
  for(let i=-2;i<=2;i++){
   const map=textur(320,40,c=>{
    c.fillStyle='#0b1b33';c.fillRect(0,0,320,40);c.fillStyle=col;c.font='italic 900 31px sans-serif';c.textAlign='center'
    c.fillText(i%2?'◆   ABAN   ◆':'F O O T B A L L',160,31)
   })
   const o=platte(f*169,6,i*98,95,8,new T.MeshBasicMaterial({map}));o.rotation.order='YXZ';o.rotation.y=-f*Math.PI/2
  }
 }
 menge(teile,matt('#ffffff'));const publikum=menge(fans,new T.MeshLambertMaterial({color:0xadc6dd}),new T.IcosahedronGeometry(.6,0))
 const led=menge(lampen,lichtfarbe('#fff'))
 const schatten=textur(64,64,c=>{
  const g=c.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,'#011829df');g.addColorStop(.6,'#02121f99');g.addColorStop(1,'#0000')
  c.fillStyle=g;c.fillRect(0,0,64,64)
 })
 const shade=new T.MeshBasicMaterial({map:schatten,transparent:true,depthWrite:false})
 const ring=new T.RingGeometry(20,21.5,48)
 function zylinder(r,h){
  const k=r+'-'+h
  if(!kreise.has(k))kreise.set(k,new T.CylinderGeometry(r,r,h,40))
  return kreise.get(k)
 }
 const messing=matt('#f5c35c',{specular:0xffffff,shininess:38}),sockel=matt('#0b1934')
 const chips=Array.from({length:10},(_,i)=>{
  const o=new T.Group();sz.add(o)
  const band=mesh(zylinder(18,6),matt('#ffffff',{specular:0x999999}),0,5,0,o)
  mesh(zylinder(17.5,2),sockel,0,1.2,0,o)
  mesh(zylinder(17.9,1.6),messing,0,8.6,0,o)
  mesh(zylinder(16.5,1),sockel,0,9.6,0,o)
  const map=textur(128,128,c=>{
   c.fillStyle='#122237';c.fillRect(0,0,128,128)
   c.fillStyle='#24364e';for(let m=-128;m<128;m+=22){c.beginPath();c.moveTo(m,0);c.lineTo(m+130,128);c.lineTo(m+139,128);c.lineTo(m+9,0);c.fill()}
   c.strokeStyle='#fff';c.lineWidth=5;c.beginPath();c.arc(64,64,58,0,7);c.stroke()
   c.font='italic 900 73px sans-serif';c.fillStyle='white';c.textAlign='center';c.fillText([1,3,5,7,9][i%5],62,90)
  })
  const deck=mesh(new T.CircleGeometry(16.4,40),new T.MeshBasicMaterial({map}),0,10.2,0,o);deck.rotation.x=-Math.PI/2
  const rand=mesh(ring,lichtfarbe('#fff'),0,.36,0,o);rand.rotation.x=-Math.PI/2
  platte(2,.16,3,51,51,shade,o)
  return {o,band,deck,rand}
 })
 const ball=mesh(new T.SphereGeometry(10,24,16),matt('#fff9e8'),0,10,0)
 const fleck=new T.CircleGeometry(3.25,5),schwarz=matt('#10182d')
 const pos=new T.IcosahedronGeometry(1,0).attributes.position
 const punkte=new Set()
 for(let i=0;i<pos.count;i++){
  const v=new T.Vector3().fromBufferAttribute(pos,i)
  const k=v.toArray().join()
  if(punkte.has(k))continue
  punkte.add(k)
  const o=mesh(fleck,schwarz,v.x*10,v.y*10,v.z*10,ball);o.quaternion.setFromUnitVectors(new T.Vector3(0,0,1),v)
 }
 const bs=platte(0,.2,0,32,32,shade)
 let letzte=-100,alt='',stufe=-1,weg=false
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();weg=true;canvas.hidden=true})
 canvas.addEventListener('webglcontextrestored',()=>{weg=false;alt=''})
 const sx=.929,sy=sx*Math.cos(.34),heben=sx*8*Math.sin(.34)
 const sicht={sx,sy,heben}
 const pokal=new T.Group();sz.add(pokal)
 const form=[[18,0],[18,4],[14,7],[8,9],[4,14],[4,23],[9,27],[16,33],[21,44],[22,56],[20,56],[19,44],[12,36],[0,32]]
 mesh(new T.LatheGeometry(form.map(p=>new T.Vector2(...p)),36),messing,0,0,0,pokal)
 mesh(zylinder(20,6),sockel,0,-3,0,pokal)
 for(const seite of [-1,1]){
  mesh(new T.TorusGeometry(11,2,8,28),messing,seite*21,43,0,pokal)
 }
 pokal.rotation.x=-1.12
 let langsam=0,ratio=Math.min(1.65,devicePixelRatio)

 const visier=platte(0,.45,0,64,64,new T.MeshBasicMaterial({
  map:textur(128,128,c=>{
   c.translate(64,64);c.fillStyle='#fff1b0';c.strokeStyle='#ffd66b';c.lineWidth=4
   for(let j=0;j<4;j++){
    c.beginPath();c.arc(0,0,51,.17,1.39);c.stroke()
    c.beginPath();c.moveTo(49,0);c.lineTo(61,-6);c.lineTo(61,6);c.fill();c.rotate(Math.PI/2)
   }
  }),transparent:true,depthWrite:false}))

 function render(s,f,t,intro,wahl,dran,z,h,still){
  if(weg)return false
  canvas.hidden=false
  const key=[intro,s.runde,s.zug,s.tor,wahl,dran,s.wm?.phase,s.pause>0,f,still].join('/')
  const bewegt=s.rollt||(!still&&((s.tor>=0&&h<1.3)||intro||s.wm?.ende==='Weltmeister!'))
  if(alt===key&&t-letzte<(bewegt?intro?42:16:still?2000:168))return sicht
  if(alt===key&&bewegt&&t-letzte>70&&t-letzte<500)langsam++
  else langsam=Math.max(0,langsam-1)
  if(langsam>5&&ratio>.8){ratio=Math.max(.8,ratio-.25);gl.setSize(Math.round(360*ratio),Math.round(550*ratio),false);langsam=0}
  alt=key;letzte=t
  const ort=(s.wm?.phase||0)%4
  if(stufe!==ort){
   stufe=ort
   platz.material.color.set([0xffffff,0x9cbbff,0xffe2ae,0xbfffea][ort])
   led.material.color.set([0xffffff,0xffaaff,0xffddaa,0xbbebff][ort])
  }
  const u=t*.001,b=s.feld[0],x=b.x*f,y=b.y*f
  const winkel=intro&&!still?.13*Math.sin(u*.32):0
  const neigung=intro&&!still?.81:.34
  const zoom=intro&&!still?1.08+.045*Math.sin(.52*u):sx*z
  const zielX=intro?0:x*(1-1/z),zielY=intro?-100:y*(1-1/z)
  cam.position.set(zielX+Math.sin(winkel)*Math.sin(neigung)*850,Math.cos(neigung)*850,zielY+Math.cos(winkel)*Math.sin(neigung)*850)
  cam.lookAt(zielX,0,zielY);cam.zoom=zoom;cam.updateProjectionMatrix()
  pokal.visible=s.wm?.ende==='Weltmeister!'&&s.ende
  if(pokal.visible){
   pokal.position.set(0,48,-115);pokal.rotation.order='XYZ'
   pokal.rotation.y=still?0:Math.sin(u*2)*.55;pokal.scale.setScalar(1.8)
  }
  for(const o of banner){
   const p=o.geometry.attributes.position
   for(let i=0;i<p.count;i++)p.setZ(i,still?0:(p.getX(i)+14)*.14*Math.sin(u*4+p.getX(i)*.23))
   p.needsUpdate=true
  }
  publikum.position.y=still?0:Math.sin(u*6)*(s.tor>=0?2.4:.68)
  const fokus=s.feld[wahl]
  visier.visible=!!(wahl>0&&fokus&&!intro&&!s.rollt)
  if(visier.visible){visier.position.set(f*fokus.x,.45,f*fokus.y);visier.rotation.z=still?0:u*.67}
  chips.forEach(({o,band,deck,rand},i)=>{
   const p=s.feld[i+1],col=farben[(p.team+(f<0?1:0))%2],an=wahl===i+1
   o.position.set(f*p.x,an&&!still?1.6:0,f*p.y)
   band.material.color.set(col);deck.material.color.set(col)
   rand.visible=an||(p.team===s.zug&&dran)
   rand.material.color.set(an?gold:col)
   rand.scale.setScalar(an?1.09:still?1:1+.027*Math.sin(u*5))
  })
  ball.rotation.x+=Math.max(-1,Math.min(1,(y-ball.position.z)/10))
  ball.rotation.z-=Math.max(-1,Math.min(1,(x-ball.position.x)/10))
  ball.position.set(x,10,y);bs.position.set(x+2,.2,y+3)
  gl.render(sz,cam);return sicht
 }

 gl.setSize(Math.round(360*ratio),Math.round(550*ratio),false)
 return render
}
