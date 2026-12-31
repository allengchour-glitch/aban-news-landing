// 180 Schritte pro Sekunde halten auch harte Schüsse unter einem Ballradius.
export const hz=180
function aufbau(){
 const stein=(x,y,team)=>({x,y,team,u:0,v:0,r:team===2?10:18,m:team===2?.46:1})
 const feld=[stein(0,0,2)]
 for(const t of [0,1]){
  const f=t?-1:1
  for(const [x,y] of [[0,206],[-101,133],[101,133],[-64,61],[64,61]])feld.push(stein(f*x,f*y,t))
 }
 return feld
}
export function neu(zug=0){
 return {feld:aufbau(),zug,stand:[0,0],runde:0,tor:-1,pause:0,ende:false,rollt:false,hit:0}
}
export function schuss(s,id,x,y){
 const p=s.feld[id]
 if(!Number.isInteger(id)||!p||p.team!==s.zug||s.rollt||s.pause||s.ende||![x,y].every(Number.isFinite))return false
 const kraft=Math.hypot(x,y)
 if(kraft<.055||kraft>1.001)return false
 p.u=x*890;p.v=y*890;s.rollt=true;s.runde++
 return true
}
function kontakt(a,b){
 const x=b.x-a.x,y=b.y-a.y,d2=x*x+y*y,r=a.r+b.r
 if(d2>=r*r)return false
 const l=Math.sqrt(d2),nx=l?x/l:1,ny=l?y/l:0
 const m=1/a.m+1/b.m,k=(r-l)/m
 a.x-=k*nx/a.m;a.y-=k*ny/a.m
 b.x+=k*nx/b.m;b.y+=k*ny/b.m
 const rel=(a.u-b.u)*nx+(a.v-b.v)*ny
 if(rel<=0)return false
 const j=rel*1.88/m
 a.u-=j*nx/a.m;a.v-=j*ny/a.m;b.u+=j*nx/b.m;b.v+=j*ny/b.m
 return rel>56
}
const pfosten=[]
for(const x of [-66,66])for(const y of [-249,249])pfosten.push({x,y,u:0,v:0,r:4,m:Infinity})
export function tick(s){
 if(s.ende)return
 if(s.pause){
  if(!--s.pause){s.feld=aufbau();s.tor=-1}
  return
 }
 if(!s.rollt)return
 let bewegt=false
 for(const p of s.feld){
  const speed=Math.hypot(p.u,p.v)
  const faktor=Math.max(0,1-(.68+(p.team===2?275:435)/(speed||1))/hz)
  p.u*=faktor;p.v*=faktor;p.x+=p.u/hz;p.y+=p.v/hz
 }
 for(let k=0;k<2;k++)for(let i=0;i<s.feld.length;i++){
  const p=s.feld[i]
  for(let j=0;j<i;j++)if(kontakt(p,s.feld[j]))s.hit++
  if(Math.abs(p.y)>215)for(const q of pfosten)if(kontakt(p,q))s.hit++
  for(const a of ['x','y']){
   const v=a==='x'?'u':'v',rand=(a==='x'?160:250)-p.r
   if(Math.abs(p[a])<=rand)continue
   if(!i&&a==='y'&&Math.abs(p.x)<56){
    if(Math.abs(p.y)<249&&Math.abs(p.v)>9)continue
    const t=p.y>0?1:0
    s.stand[t]++;s.tor=t;s.zug=1-t;s.rollt=false;s.ende=s.stand[t]===3;s.pause=216
    p.y=Math.sign(p.y)*254
    for(const q of s.feld)q.u=q.v=0
    return
   }
   const f=Math.sign(p[a])
   p[a]=rand*f
   if(f*p[v]>0){if(Math.abs(p[v])>45)s.hit++;p[v]*=-.83}
  }
  if(p.u||p.v)bewegt=true
 }
 if(!bewegt){s.rollt=false;s.zug=1-s.zug}
}
export function gegner(s,profi){
 const ball=s.feld[0],f=s.zug?1:-1
 let wahl,best=-Infinity
 for(let i=1;i<s.feld.length;i++){
  const p=s.feld[i]
  if(p.team!==s.zug)continue
  for(const ziel of (profi?[-125,-45,0,45,125]:[-38,38])){
   const dx=ziel-ball.x,dy=249*f-ball.y,l=Math.hypot(dx,dy)||1
   const x=ball.x-p.x-27*dx/l,y=ball.y-p.y-27*dy/l
   const w=Math.atan2(y,x)+(Math.random()-.5)*(profi?.045:.16)
   const kraft=(profi?.82:.63)+Math.random()*.17
   const move=[i,Math.cos(w)*kraft,Math.sin(w)*kraft]
   const probe={...s,stand:[...s.stand],feld:s.feld.map(q=>({...q}))}
   schuss(probe,...move)
   for(let j=0;j<300&&probe.rollt;j++)tick(probe)
   const b=probe.feld[0]
   const wert=probe.tor>=0?(probe.tor===s.zug?999:-999):b.y*f-.23*Math.abs(b.x)-.08*Math.hypot(b.x-probe.feld[i].x,b.y-probe.feld[i].y)+Math.random()*(profi?5:45)
   if(wert>best){best=wert;wahl=move}
  }
 }
 return wahl
}

// Kurzer Blick voraus mit denselben Kollisionen wie im laufenden Spiel.
export function vorschau(s,id,x,y){
 const kopie={...s,stand:[...s.stand],feld:s.feld.map(p=>({...p}))}
 if(!schuss(kopie,id,x,y))return []
 const pfad=[]
 let ziel=kopie.feld[id],weg=0,banden=0,gesamt=0
 for(let i=0;i<105&&kopie.rollt;i++){
  const {x,y,u,v}=ziel
  tick(kopie)
  const abstand=Math.hypot(ziel.x-x,ziel.y-y)
  weg+=abstand;gesamt+=abstand
  const ball=kopie.feld[0]
  if(ziel!==ball&&(ball.u||ball.v)){
   pfad.push([ziel.x,ziel.y,'kontakt'])
   ziel=ball;weg=0;gesamt=0;banden=0
   continue
  }
  const wand=(u*ziel.u<0&&Math.abs(ziel.x)>158-ziel.r)||(v*ziel.v<0&&Math.abs(ziel.y)>248-ziel.r)
  if(wand){
   pfad.push([ziel.x,ziel.y,'bande'])
   if(++banden===2)break
   weg=0
  }else if(weg>=10){
   pfad.push([ziel.x,ziel.y,ziel===ball?'ball':'chip'])
   weg=0
  }
  if(gesamt>(ziel===ball?108:205))break
  if(ziel!==ball&&kopie.feld.some(p=>p!==ziel&&(p.u||p.v)))break
 }
 return pfad
}
