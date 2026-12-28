// Meter, Sekunden. Die Stirnseiten der Banden zählen als runde Kappen.
export const r=.175, schritt=1/180, limit=8;
const rund=[[-7,-1.9,1.9],[-6,-3,3],[-4,-3.1,3.1],[-1,-2,2],[1,-2,2],[4,-3.1,3.1],[6,-3,3],[7,-1.9,1.9]];
const weit=[[-7,-2.35,2.35],[-6,-3.4,3.4],[6,-3.4,3.4],[7,-2.35,2.35]];
// Hindernisse: Bande, Pilz, Sand, Wasser, Sprungschanze, Beschleuniger, Tunnel
export const bahnen=[
 ['Morgenrot',2,[-1,5.3],[1,-5],rund,[['pilz',-1.55,-2.15,.46],['pilz',1.6,2,.46]]],
 ['Über Bande',3,[-1.6,5],[1.5,-5],weit,[['b',-3.4,.35,.85,.35],['sand',-1,-3,1.4,1.05],['pilz',2.4,-1.5,.39]]],
 ['Gletschersprung',3,[0,5.6],[0,-5.1],rund,[['rampe',0,2,1.34,.82],['wasser',0,0,2.8,.98],['pilz',-1.52,-3,.44],['pilz',1.52,-3,.44]]],
 ['Serpentinen',3,[-1.8,5.2],[1.8,-5.2],[[-7,0,2.6],[-6,-.7,3.4],[-4,-.7,3.4],[-2,-3.35,3.4],[1,-3.35,3.25],[4,-3.35,.4],[6,-3.35,.4],[7,-2.45,-.6]],[['pilz',0,0,.64],['schub',2,-2,1,.75],['sand',-2,1,.88,1]]],
 ['Flipperalm',3,[0,5.3],[0,-5.5],weit,[['pilz',0,1.8,.57],['pilz',2,0,.57],['pilz',-2,0,.57],['pilz',0,-1.8,.57],['b',-3.4,-4.1,-1.45,-6.9],['b',3.4,-4.1,1.45,-6.9]]],
 ['Felsentunnel',3,[1.3,5.6],[-1.8,-5.4],weit,[['tor',-1.9,1.6,.6],['tor',2,-2,.6],['b',-3.4,0,3.4,0],['sand',-1.5,-2.1,1,.82],['pilz',.65,3,.47]]],
 ['Gegenwind',4,[-2,5.3],[1.8,-5],weit,[['b',-3.4,2,.4,2],['b',3.4,-2,-.4,-2],['wasser',0,0,1.4,1.12],['schub',-2.18,-2,.8,.9],['pilz',2.35,-.25,.4]]],
 ['Adlerflug',3,[1.65,5.4],[-1.7,-5.2],weit,[['rampe',1.45,1.9,1.42,.82],['wasser',0,0,4.6,.87],['b',-3.4,2,-.25,2],['b',.35,-1.45,3.4,-3.9],['pilz',-2.4,-2,.4]]],
 ['Gipfelfinale',4,[0,5.6],[0,-5.4],weit,[['pilz',0,3.3,.55],['b',-3.4,1.05,3.4,1.05],['tor',-2.2,2.65,.62],['tor',2.43,-.12,.62],['b',1,-1.6,3.4,-1.6],['wasser',0,-2.5,1,1.07],['pilz',-2,-3.1,.52],['sand',1.9,-4.55,1,.7]]]
].map(([name,par,start,ziel,profil,teile],nr)=>{
 const ecken=profil.map(([z,x])=>[x,z]).concat(profil.map(([z,,x])=>[x,z]).reverse());
 const rand=ecken.map((p,i)=>[...p,...ecken[(i+1)%ecken.length]]);
 return {name,par,start,ziel,profil,teile,nr,ecken,rand,tor:teile.filter(o=>o[0]==='tor')};
});
export function schlag(b,pos,winkel,kraft,drall=0){
 const v=1+Math.pow(kraft/100,.88)*10.4;
 return {x:pos[0],z:pos[1],vx:Math.sin(winkel)*v,vz:-Math.cos(winkel)*v,y:0,vy:0,t:0,
  start:pos,spin:drall*1.23,gesperrt:new Set(),fertig:false,banden:0,flug:false,tunnel:false};
}
function kontakt(k,x,z,radius,prall,reibung){
 const dx=k.x-x,dz=k.z-z,d=Math.hypot(dx,dz);
 if(d>=radius||d===0)return;
 const nx=dx/d,nz=dz/d,q=nx*k.vx+nz*k.vz;
 k.x+=nx*(radius-d);k.z+=nz*(radius-d);
 if(q>=0)return;
 const streif=nz*k.vx-nx*k.vz;
 const tang=streif*(1-reibung)+k.spin*Math.min(1,Math.abs(q)*.28);
 const v=Math.min(12,-q*prall);
 k.vx=nx*v+nz*tang;k.vz=nz*v-nx*tang;
 k.spin=k.spin*.48+streif*.035;
 if(q<-.28){k.ton=prall>1?'pilz':'bande';k.banden++}
}
function wand(k,x,z,u,w,d){
 const a=u-x,b=w-z,f=Math.max(0,Math.min(1,((k.x-x)*a+(k.z-z)*b)/(a*a+b*b)));
 kontakt(k,x+a*f,z+b*f,d,.82,.036);
}
export function tick(b,k){
 if(k.fertig)return;
 const dt=schritt;
 k.ton='';k.t+=dt;
 k.x+=k.vx*dt;k.z+=k.vz*dt;
 k.vy-=9.81*dt;k.y+=k.vy*dt;
 if(k.y<0){
  if(k.vy<-1.5)k.ton='land';
  k.vy=k.vy<-1.3?-k.vy*.24:0;k.y=0;
 }
 for(const w of b.rand)wand(k,...w,r+.1);
 let brems=2.18;
 for(const o of b.teile){
  const [art,x,z,a,c]=o;
  if(art==='b'){if(k.y<.32)wand(k,x,z,a,c,r+.12);continue}
  if(art==='pilz'){if(k.y<.65)kontakt(k,x,z,a+r,1.23,.02);continue}
  if(((k.x-x)/a)**2+((k.z-z)/(c||a))**2>=1){k.gesperrt.delete(o);continue}
  if(k.y>.045)continue;
  if(art==='sand'){brems=6.9;continue}
  if(art==='wasser'){
   [k.x,k.z]=k.start;k.wasser=k.fertig=true;k.ton='wasser';k.y=0;return;
  }
  if(k.gesperrt.has(o))continue;
  if(art==='tor'){
   const ziel=b.tor.find(t=>t!==o);
   k.x=ziel[1];k.z=ziel[2];k.gesperrt.add(ziel);k.tunnel=true;k.ton='tor';
  }
  if(art==='rampe'&&k.vz<-.6){
   k.vy=3.15;k.flug=true;k.ton='sprung';k.gesperrt.add(o);
  }
  if(art==='schub'){k.vz-=3.7;k.gesperrt.add(o);k.ton='sprung'}
 }
 const dx=b.ziel[0]-k.x,dz=b.ziel[1]-k.z,d=Math.hypot(dx,dz);
 let v=Math.hypot(k.vx,k.vz);
 if(k.y<.045&&d<.48){
  // Ein schneller Streifschuss läuft über den Rand. Nur langsame Bälle fallen.
  if(d<.295&&v<4.5-d*5){
   [k.x,k.z]=b.ziel;k.loch=k.fertig=true;k.ton='loch';return;
  }
  const sog=dt*(.48-d)*32/Math.max(.05,d);
  k.vx+=dx*sog;k.vz+=dz*sog;
  v=Math.hypot(k.vx,k.vz);
 }
 if(k.y===0){
  const a=k.spin*dt*.76;
  const rest=Math.max(0,v-dt*(brems+.008*v*v))/Math.max(.001,v);
  [k.vx,k.vz]=[(k.vx-k.vz*a)*rest,(k.vz+k.vx*a)*rest];
  k.spin*=.994;
  if(rest===0||k.t>14)k.fertig=true;
 }
}
export function lauf(b,pos,winkel,kraft,drall=0){
 const k=schlag(b,pos,winkel,kraft,drall);
 while(!k.fertig)tick(b,k);
 return k;
}
