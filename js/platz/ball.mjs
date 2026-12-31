// Weltkoordinaten aus Sicht des Heimteams. Ein Schritt dauert 1/120 s.
export const clamp=(x,r=1)=>Math.max(-r,Math.min(r,x))
export const reihen=[225,166,41,-96],abstand=[0,139,94,72],weg=[66,76,52,40]
export function start(tisch){
 const team=()=>({x:0,y:148,r:[0,0,0,0],kick:0,k:0,d:0,dash:0})
 return {tisch,p:[team(),team()],b:{x:0,y:0,u:0,v:0,spin:0},tore:[0,0],pause:1.25,zeit:0,rest:90,still:0,ende:false,hit:0,tor:-1,an:1}
}
export function eingabe(){return {x:0,y:0,r:[0,0,0,0],kick:0,dash:0}}
export function ki(s,a,stark){
 const b=s.b,p=s.p[1],x=-b.x,y=-b.y
 if(s.tisch){
  reihen.forEach((z,i)=>{
   const ziel=clamp(x-b.u*.08,145)
   const figur=i?Math.round(ziel/abstand[i]+i/2)-i/2:0
   a.r[i]+=clamp(clamp(ziel-figur*abstand[i],weg[i])-a.r[i],stark?39:21)
   if(Math.abs(y-z)<(stark?36:26)&&!p.k)a.kick++
  })
 }else{
  const zurueck=y>p.y+8
  const dx=(zurueck?x*.38:x)-p.x,dy=(zurueck?221:y+14)-p.y
  const l=Math.max(1,Math.hypot(dx,dy))/(stark?1:.79)
  a.x=dx/l;a.y=dy/l
  if(Math.hypot(x-p.x,y-p.y)<42&&!p.k)a.kick++
  if(stark&&zurueck&&!p.d)a.dash++
 }
}
// Nur beim Tor gehen die letzten 300 ms als Zeitlupe an die Gegenseite.
const verlauf=new WeakMap()
function moment(s){
 return [s.b.x,s.b.y,...s.p.flatMap(p=>[p.k,p.d,...(s.tisch?p.r:[p.x,p.y])])]
}
export function schritt(s,inputs,dt=1/120){
 if(s.ende)return
 const b=s.b
 s.zeit+=dt
 if(s.pause>0){
  s.pause-=dt
  if(s.pause>0)return
  delete s.film;verlauf.delete(s);s.tor=-1;b.u=75*Math.sin(s.zeit*3);b.v=160*s.an
 }
 let bilder=verlauf.get(s)
 if(!bilder){bilder=[];verlauf.set(s,bilder)}
 if(!bilder.length||s.zeit-bilder.seit>=.032){
  bilder.push(moment(s));bilder.seit=s.zeit
  if(bilder.length>9)bilder.shift()
 }
 s.rest=Math.max(0,s.rest-dt)
 if(!s.rest&&s.tore[0]!==s.tore[1]){s.ende=true;return}
 if(!s.ref||Math.hypot(s.ref.x-b.x,s.ref.y-b.y)>44){s.ref={x:b.x,y:b.y};s.still=0}
 s.still+=dt
 if(s.still>2.3){
  // Schiedsrichterball nach einem festgeklemmten Ball.
  Object.assign(b,{x:0,y:0,u:0,v:0,spin:0})
  s.an*=-1;s.pause=.8;s.still=0;return
 }
 const tick=(x)=>Math.max(0,x-dt)
 function kontakt(x,y,r,seite,tempo,tritt,dx,dy){
  const X=b.x-x,Y=b.y-y,l=Math.hypot(X,Y)||.01
  if(l>r+8+(tritt?12:0))return
  const nx=X/l,ny=Y/l
  if(l<r+8){b.x=x+nx*(r+8);b.y=y+ny*(r+8)}
  const h=(dx-b.u)*nx+(dy-b.v)*ny
  if(tritt&&ny*seite<.68){
   const winkel=clamp(nx*.75+dx*.00095,.94)
   b.u=Math.sin(winkel)*tempo;b.v=-seite*Math.cos(winkel)*tempo;b.spin=dx*.001
   s.hit++;return true
  }
  if(h>0){
   b.u+=nx*h*1.68+dx*.09;b.v+=ny*h*1.68
   if(h>70)s.hit++
  }
 }
 for(let i=0;i<2;i++){
  const p=s.p[i],a=inputs[i],f=i?-1:1
  p.k=tick(p.k);p.d=tick(p.d)
  if(p.kick!==a.kick){p.kick=a.kick;if(!p.k)p.k=s.tisch?.34:.42}
  if(p.dash!==a.dash){p.dash=a.dash;if(!p.d)p.d=2.1}
  if(s.tisch){
   reihen.forEach((z,j)=>{
    const dx=clamp((a.r[j]-p.r[j])/dt,480)
    p.r[j]+=dx*dt
    const tritt=p.k>.18
    for(let n=0;n<=j;n++){
     const x=p.r[j]+(n-j/2)*abstand[j]
     if(kontakt(x*f,z*f,10,f,655,tritt,dx*f,0))p.k=.18
    }
   })
  }else{
   const speed=(p.d>1.9?400:182)/Math.max(1,Math.hypot(a.x,a.y))
   const dx=a.x*speed,dy=a.y*speed
   p.x=clamp(p.x+dx*dt,144);p.y=clamp(p.y+dy*dt,234)
   if(kontakt(p.x*f,p.y*f,15,f,570,p.k>.25,dx*f,dy*f))p.k=.25
  }
 }
 if(!s.tisch){
  const [a,c]=s.p,x=a.x+c.x,y=a.y+c.y,l=Math.hypot(x,y)
  if(l<31)for(const p of s.p){
   p.x=clamp(p.x+x/(l||1)*(31-l)*.5,144)
   p.y=clamp(p.y+(l?y/l:1)*(31-l)*.5,234)
  }
 }
 const speed=Math.hypot(b.u,b.v)
 const d=Math.min(1,715/(speed||1))*Math.exp(-dt*(s.tisch?.51:.8))
 b.u=(b.u-b.spin*b.v*dt)*d;b.v*=d;b.spin*=.99
 b.x+=b.u*dt;b.y+=b.v*dt
 if(!s.tisch){
  const ecke=Math.abs(b.x)+Math.abs(b.y)-356
  if(ecke>0){
   const x=Math.sign(b.x),y=Math.sign(b.y),w=Math.max(0,b.u*x+b.v*y)
   b.x-=x*ecke*.5;b.y-=y*ecke*.5
   b.u-=x*w*.94;b.v-=y*w*.94
  }
 }
 if(Math.abs(b.x)>152){b.x=clamp(b.x,152);b.u=-Math.sign(b.x)*Math.abs(b.u)*.88;b.spin*=-.5;s.hit++}
 if(Math.abs(b.y)>242){
  if(Math.abs(b.x)<(s.tisch?53:64)){
   const n=b.y>0?1:0
   s.film=[...bilder,moment(s)].map(b=>b.map(v=>Math.round(v*100)/100))
   s.tore[n]++;s.tor=n;s.ende=s.tore[n]===5||!s.rest;s.an=n?-1:1;s.pause=1.55
   Object.assign(b,{x:0,y:0,u:0,v:0,spin:0})
   s.p.forEach(p=>Object.assign(p,{x:0,y:148,d:0,k:0}))
  }else{b.y=clamp(b.y,242);b.v=-Math.sign(b.y)*Math.abs(b.v)*.85;s.hit++}
 }else if(speed<48){
  b.v=Math.sign(-b.y||1)*118;b.u=-Math.sign(b.x||1)*76
 }
}
