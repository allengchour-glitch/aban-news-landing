import {reihen,abstand} from './ball.mjs?v=b8d0e1fcc7a1'
export function platz(canvas,tisch){
 const c=canvas.getContext('2d'),d=Math.min(2,devicePixelRatio)
 canvas.width=360*d;canvas.height=550*d
 c.scale(d,d);c.translate(180,275)
 const farbe=['#32ebd6','#ff7146']
 function box(x,y,w,h,r,f){c.fillStyle=f;c.beginPath();c.roundRect(x,y,w,h,r);c.fill()}
 function punkt(x,y,r,f){c.fillStyle=f;c.beginPath();c.arc(x,y,r,0,7);c.fill()}
 function linie(x,y,X,Y,f,w=1){c.strokeStyle=f;c.lineWidth=w;c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.stroke()}
 function verlauf(x,y,X,Y,...farben){
  const g=c.createLinearGradient(x,y,X,Y)
  farben.forEach((f,i)=>g.addColorStop(i/(farben.length-1),f));return g
 }
 function kugel(x,y,r,f,g){
  const l=c.createRadialGradient(x-r*.34,y-r*.43,0,x,y,r)
  l.addColorStop(0,'#fff');l.addColorStop(.3,f);l.addColorStop(1,g);punkt(x,y,r,l)
 }
 const gold='#ffca78',licht='#eefffbbd'
 box(-180,-275,360,550,20,tisch?verlauf(-180,0,180,0,'#5f3224','#c58a51','#462527','#bd7447','#613329'):'#1d1733')
 for(let x=-178;x<180;x+=3)linie(x,-268,x+Math.sin(x)*4,268,tisch?'#170c0638':'#70469966')
 box(-165,-255,330,510,9,'#051624')
 box(-160,-250,320,500,4,tisch?verlauf(0,-250,0,250,'#075052','#16876b','#064649'):verlauf(-90,-250,80,250,'#5d2947','#30365e','#164c68'))
 for(let i=0;i<10;i+=2)box(-160,-250+50*i,320,50,0,'#ffffff0b')
 for(let i=0;i<10000;i++)box(Math.random()*320-160,Math.random()*500-250,1,1,0,i%2?'#ffffff17':'#02041420')
 if(!tisch){
  for(let j=0;j<22;j++)linie(-159,-224+j*22,159,-296+j*22,'#dae7ff10',2)
  c.save();c.rotate(-.22);c.textAlign='center';c.font='italic 900 55px sans-serif';c.fillStyle='#ffffff13';c.fillText('KÄFIG',0,18);c.restore()
 }
 // Die Einfassung wird einmal mit dem Platz in den Hintergrund gezeichnet.
 for(const seite of [-1,1]){
  c.save();c.scale(seite,1)
  if(tisch){
   for(let i=0;i<12;i++){
    c.strokeStyle=i%2?'#fff1bd30':'#40160d66';c.lineWidth=.7;c.beginPath()
    for(let y=-240;y<=240;y+=4)c.lineTo(166+i+.95*Math.sin(.028*y+i*.35)+.52*Math.sin(.14*y),y)
    c.stroke()
   }
   for(const y of [-204,-69,69,204]){
    punkt(172,y,5,'#381510');kugel(172,y,4,'#ebe8d6','#635c54');linie(170,y-2,174,y+2,'#383931',1.4)
   }
  }else{
   c.beginPath();c.rect(0,-238,159,476);c.clip()
   for(const y of [-157,141]){
    const l=c.createRadialGradient(162,y,0,162,y,112)
    l.addColorStop(0,seite<0?'#47edff5c':'#ff5a9266');l.addColorStop(1,'#27357200')
    box(49,y-112,113,224,0,l)
    for(let i=0;i<28;i++)linie(159,y-84+i*6,159-(12+Math.cos(i*34)*9),y-84+i*6,'#ffd6da46')
   }
  }
  c.restore()
 }
 c.lineWidth=1.7;c.strokeStyle=licht;c.strokeRect(-149,-239,298,478)
 c.beginPath();c.arc(0,0,55,0,7);c.stroke();linie(-149,0,149,0,licht,2);punkt(0,0,3,licht)
 for(const side of [0,1]){
  c.save();c.rotate(Math.PI*side)
  const f=farbe[side],g=tisch?61:72
  c.strokeStyle=licht;c.lineWidth=1.5;c.strokeRect(-94,168,188,71);c.strokeRect(-52,208,104,31)
  c.beginPath();c.arc(0,190,41,Math.PI*1.18,Math.PI*1.82);c.stroke()
  punkt(0,190,2,licht)
  c.shadowColor=f;c.shadowBlur=10
  box(-g-3,245,2*g+6,26,5,f);c.shadowBlur=0
  box(-g,245,2*g,23,3,'#081924')
  for(let i=-g;i<=g;i+=7)linie(i,246,i,267,f+'88')
  for(let i=248;i<269;i+=5)linie(-g,i,g,i,f+'88')
  for(const x of [-1,1]){
   kugel(x*g,246,4,'#ffffff',f)
   kugel(x*171,260,4,'#ddd','#201f26')
   if(!tisch){
    linie(x*159,208,x*118,249,f,4)
    for(let i=-235;i<235;i+=14){
     linie(x*164,i,x*178,i+14,'#858ab5')
     linie(x*178,i,x*164,i+14,'#858ab5')
    }
    box(x*164-2,12,4,218,2,f)
   }
  }
  c.restore()
 }
 if(tisch)for(const f of [-1,1])for(const row of reihen){
  let y=row*f
  box(-180,y+5,360,8,1,'#00172766')
  box(-180,y-4,360,8,1,verlauf(0,y-4,0,y+4,'#233548','#d0dcda','#fff','#7f939e','#263953'))
  for(const x of [-174,174])box(x-6,y-9,12,18,3,'#101925')
 }
 // Einmaliges Mittelfeldwappen und unterschiedliche Spielfeldbeläge.
 c.save()
 if(tisch){
  for(let n=0;n<24;n++){
   const a=n*Math.PI/12
   linie(59*Math.cos(a),59*Math.sin(a),63*Math.cos(a),63*Math.sin(a),'#fce7ad9e',2)
  }
  c.fillStyle='#082d3ad9';c.strokeStyle='#f3cc82';c.lineWidth=2
  c.beginPath();c.moveTo(0,-30);c.lineTo(25,-21);c.quadraticCurveTo(27,14,0,30)
  c.quadraticCurveTo(-27,14,-25,-21);c.closePath();c.fill();c.stroke()
  for(const j of [-1,1]){
   linie(0,-16,j*14,12,gold,5);linie(j*8,3,j*19,-4,'#83ebcc',3)
   for(let n=0;n<3;n++)linie(j*34,n*7-7,j*(49-n*3),n*7-7,'#f3d699b5',3)
  }
  punkt(0,5,4,'#83ebcc')
 }else{
  for(const j of [-1,1]){
   for(let k=-2;k<=2;k++){
    const y=94*j+7*k
    linie(-28,y,0,y+12*j,'#94ffff31',3);linie(28,y,0,y+12*j,'#94ffff31',3)
   }
   for(const side of [-1,1]){
    c.save();c.translate(side*127,j*115);c.rotate(j*Math.PI/2)
    for(let n=-5;n<=5;n++)linie(n*8,-5,n*8+6,5,'#fff8c777',3)
    c.restore()
   }
  }
 }
 c.restore()
 const fond=document.createElement('canvas');fond.width=canvas.width;fond.height=canvas.height;fond.getContext('2d').drawImage(canvas,0,0)
 const ruhig=matchMedia('(prefers-reduced-motion: reduce)')
 const mix=(a,b,t)=>a+(b-a)*t
 function weich(t){t=Math.min(1,Math.max(0,t));return t*t*(3-2*t)}
 const punktAufZeit=(film,t)=>{
  const v=Math.max(0,Math.min(1,t))*(film.length-1),n=Math.floor(v)
  return film[n].map((x,i)=>mix(x,(film[n+1]||film[n])[i],v-n))
 }
 let alt=0,zoom=1,cx=0,cy=0,schluss=0,zaehler=-1,letzterHit=-1,blitz=null
 const lauf=[{},{}],spur=[]
 function figur(x,y,i,k,run,neigung,jubel){
  const f=farbe[i],dunkel=i?'#832039':'#02546a'
  c.save();c.translate(x,y);c.rotate(i*Math.PI)
  const hub=jubel*8
  c.save();c.translate(2,5+hub);c.scale(.95,.73)
  punkt(0,0,17-hub*.4,'#04112988');c.restore()
  if(tisch){
   // Die Füße drehen um die Metallachse, die Köpfe bewegen sich gegenläufig.
   for(const j of [-1,1]){
    const end=-13-k*11
    box(j*5-4,end,8,-end+3,3,'#091a29')
    box(j*5-4,end,8,5,2,gold)
   }
   box(-13,-8+k*3,26,17,5,verlauf(-13,0,13,0,dunkel,f,f,dunkel))
   for(const j of [-1,1])box(j*9-1,-7+k*3,2,15,1,'#fff8c4')
   kugel(0,3+k*6,9,f,dunkel)
   box(-5,-2+k*6,10,2,1,'#fff9')
  }else{
   c.rotate(neigung)
   c.scale(1+.12*jubel,1+.12*jubel)
   for(const j of [-1,1]){
    const schritt=run*j*6-(j===1?13:3)*k
    box(j*6-4,schritt-10,8,17,4,'#162034')
    box(j*6-4,schritt-12,8,6,3,'#fff4ce')
    const hand=j*(15+3*jubel),dy=-run*j*7-12*jubel
    linie(9*j,1,hand,dy,'#bb6343',5)
    punkt(hand,dy,3.8,'#f1ae7c')
   }
   c.rotate(-k*.26)
   box(-14,-8,28,18,7,verlauf(-14,0,14,0,dunkel,f,f,dunkel))
   for(const j of [-1,1])box(10*j-1,-7,2,14,1,'#fffad7')
   punkt(0,-2,9,'#eda271')
   kugel(0,1,9,i?'#8b4940':'#24435d','#090f27')
   box(-8,-4,16,3,2,f)
   for(const j of [-1,1])punkt(j*3,-7,1.3,'#13203c')
  }
  c.restore()
 }
 function netz(f,x,t){
  c.save()
  if(f===-1)c.scale(1,-1)
  const breite=tisch?61:72
  box(-breite,245,2*breite,23,3,'#081924')
  const welle=z=>Math.exp(-t*5)*Math.sin(16*t)*Math.exp(-((z-x)**2)/600)*9
  for(let j=-breite;j<=breite;j+=7)linie(j,245,j,266+welle(j),'#c7faffbb')
  for(let j=0;j<5;j++){
   c.beginPath()
   for(let z=-breite;z<=breite;z+=3)c.lineTo(z,246+5*j+welle(z)*j/4)
   c.stroke()
  }
  c.restore()
 }
 function ball(x,y){
  punkt(x+2,y+4,10,'#00142488');kugel(x,y,9,'#fff','#bbb9ad')
  punkt(x,y,3,'#162436')
  for(let j=0;j<5;j++){const a=j*1.257+(x+y)/13;punkt(x+7*Math.cos(a),y+7*Math.sin(a),1.85,'#162436')}
 }
 function malen(s,seite,auswahl,jetzt=performance.now(),intro=false){
  const dt=Math.max(0,Math.min(.07,(jetzt-alt)/1000)),dir=seite?-1:1
  alt=jetzt
  const anzahl=s.tore[0]+s.tore[1],still=ruhig.matches
  if(zaehler!==anzahl||s.zeit===0){
   zaehler=anzahl;schluss=jetzt;spur.length=0;blitz=null
   lauf.forEach(l=>{l.x=undefined;l.winkel=0;l.phase=0;l.kraft=0})
  }
  const tor=s.tor>=0&&s.film?.length,heim=s.tor===seite,richtung=heim?-1:1
  const zeit=tor?(s.ende?(jetzt-schluss)/1000:1.55-s.pause):0
  const nach=zeit-.74,film=tor&&!still&&zeit<1.49
  const ende=tor?s.film.at(-1):null
  const v=film?punktAufZeit(s.film,zeit/.74):null
  let x=(v?v[0]:s.b.x)*dir,y=(v?v[1]:s.b.y)*dir
  if(film&&nach>=0)y=richtung*(254-11*Math.exp(-nach*9)*Math.cos(nach*23))
  const ziel=film?weich(zeit/.26)*(1-weich((zeit-1.02)/.46)):0
  const tempo= Math.min(1,Math.hypot(s.b.u,s.b.v)/640)
  const nahe=still||tor||s.pause>0||s.ende?0:tisch?.019:.036+.028*tempo
  const weichheit=1-Math.exp(-dt*5)
  zoom=mix(zoom,1+nahe,weichheit)
  cx=mix(cx,x*.76,weichheit);cy=mix(cy,y*.92,weichheit)
  const fahrt=intro&&!still?.1+.04*Math.sin(jetzt*.0008):0
  const z=still?1:zoom+ziel*.54+fahrt
  const fokusX=intro?Math.sin(jetzt*.00065)*115:mix(cx,tor?ende[0]*dir:0,ziel)
  const fokusY=intro?Math.cos(jetzt*.00073)*170:mix(cy,richtung*253,ziel)
  malen.y=p=>(p+(z-1)*fokusY)/z
  malen.zoom=z
  c.save();c.translate((1-z)*fokusX,(1-z)*fokusY);c.scale(z,z)
  c.drawImage(fond,-180,-275,360,550)
  if(film&&nach>=0)netz(richtung,x,nach)
  if(!still){
   for(const j of [-1,1]){
    const yp=220*Math.sin(jetzt*.0013+j)
    const g=c.createRadialGradient(160*j,yp,0,160*j,yp,120)
    g.addColorStop(0,tisch?'#fffbc52c':j>0?'#3fffff48':'#ff647956');g.addColorStop(1,'#ffffff00')
    box(j*160-120,yp-120,240,240,0,g)
   }
  }
  for(let i=0;i<2;i++){
   const p=s.p[i^seite],f=i?-1:1,o=2+(i^seite)*(tisch?6:4)
   const jubilant=film&&i===(heim?0:1)&&nach>0
   const jubel=jubilant?Math.abs(Math.sin(nach*10))*ziel:0
   const a=v?v[o]:p.k
   const k=a>0?Math.sin(Math.PI*weich(a/(tisch?.34:.42))):0
   if(tisch)reihen.forEach((ry,j)=>{
    if(!i&&j===auswahl)box(-160,ry-19,320,38,6,'#7fffe627')
    const r=v?v[o+2+j]:p.r[j]
    for(let n=0;n<=j;n++)figur(f*(r+(n-j/2)*abstand[j]),ry*f,i,k+jubel*.7,0,0,0)
   })
   else{
    const l=lauf[i],px=v?v[o+2]:p.x,py=v?v[o+3]:p.y
    const dx=px-(l.x??px),dy=py-(l.y??py),dist=Math.min(10,Math.hypot(dx,dy))
    l.x=px;l.y=py;l.phase+=dist*.17
    l.kraft=mix(l.kraft,Math.min(1,dist/2),1-Math.exp(-dt*16))
    l.winkel=mix(l.winkel,Math.atan2(x*f-px,Math.max(30,py-y*f))*.55,weichheit)
    if(!i){punkt(px,py,21,farbe[0]+'5c');punkt(px,py,19,'#083747')}
    if(!still&&(v?v[o+1]:p.d)>1.9)for(const h of [-1,1])linie(px*f+h*10,py*f,px*f+h*10-dx*f*4,py*f-dy*f*4,farbe[i]+'b0',3)
    figur(px*f,py*f,i,k,Math.sin(l.phase)*l.kraft,l.winkel,jubel)
   }
  }
  if(!still&&!intro&&(!s.pause||s.pause<0||film)){
   if(s.hit!==letzterHit&&!film&&letzterHit>=0)blitz={x,y,t:jetzt}
   if(blitz&&jetzt-blitz.t<170){
    const h=(jetzt-blitz.t)/170
    c.globalAlpha=1-h
    for(let j=0;j<8;j++){
     const dx=Math.sin(j*.785),dy=Math.cos(j*.785),r=10+h*17
     linie(blitz.x+r*dx,blitz.y+r*dy,blitz.x+(r+6)*dx,blitz.y+(r+6)*dy,gold,2)
    }
    c.globalAlpha=1
   }
   while(spur.length&&jetzt-spur[0].t>95)spur.shift()
   for(const p of spur)punkt(p.x,p.y,7*(1-(jetzt-p.t)/100),'#ffdb7b66')
   spur.push({x,y,t:jetzt})
  }else spur.length=0
  letzterHit=s.hit
  if(tisch){
   // Die Holzleiste zählt die Tore, auch bei gedrehter Ansicht.
   for(let j=0;j<2;j++)for(let k=0;k<5;k++){
    const u=(j?-1:1)*(86+14*k),v=j?-257:257
    punkt(u,v,6,'#201b25')
    if(k<s.tore[j^seite])kugel(u,v,5,farbe[j],'#303c55')
    else punkt(u,v,3,'#ab885b')
   }
  }else if(!intro){
   const p=s.p[seite],a=Math.atan2(y-p.y,x-p.x)
   c.save();c.translate(p.x,p.y);c.rotate(a)
   const r=25+(still?0:2*Math.sin(jetzt*.009))
   linie(r,-6,r+6,0,'#9effe3',3);linie(r+6,0,r,6,'#9effe3',3);c.restore()
  }
  c.save();c.translate(x+2,y+4);c.scale(1,.72);punkt(0,0,14,'#06132a80');c.restore()
  if(!still&&s.hit>0&&blitz&&jetzt-blitz.t<240){
   c.strokeStyle=gold;c.lineWidth=1.6;c.beginPath();c.arc(x,y,13+(jetzt-blitz.t)*.035,0,7);c.stroke()
  }
  ball(x,y)
  if(film&&nach>0){
   c.globalAlpha=ziel
   for(let j=0;j<58;j++){
    const h=nach*(140+(j%9)*28)
    c.save();c.translate(x+Math.cos(j*43)*h,y-richtung*(h*Math.abs(Math.sin(j*13))-nach*nach*140))
    c.rotate(j+nach*9);box(-2,-3,4,7,1,j%3?farbe[heim?0:1]:gold);c.restore()
   }
  }
  c.restore()
 }
 return malen
}
