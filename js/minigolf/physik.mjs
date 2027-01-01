import {reise} from './reise.mjs?v=5b3b2425a5f5';
// Meter, Sekunden. Die Stirnseiten der Banden zählen als runde Kappen.
export const r=.175, schritt=1/180, limit=8;
const rund=[[-7,-1.9,1.9],[-6,-3,3],[-4,-3.1,3.1],[-1,-2,2],[1,-2,2],[4,-3.1,3.1],[6,-3,3],[7,-1.9,1.9]];
const weit=[[-7,-2.35,2.35],[-6,-3.4,3.4],[6,-3.4,3.4],[7,-2.35,2.35]];
// Hindernisse: Bande, Pilz, Sand, Wasser, Sprungschanze, Beschleuniger, Tunnel
const alle=[
 ['Windmühle',2,[0,5.35],[0,-5.1],rund,[['b',-2,-.55,-.66,-.55],['b',.66,-.55,2,-.55],['muehle',0,-.55,1.3]]],
 ['Himmelsring',3,[-.55,5.4],[.55,-5.35],weit,[['loop',-.55,.8,.76],['b',-3.4,1,-1.26,1],['b',.16,1,3.4,1]]],
 ['Burggraben',3,[0,5.55],[0,-5.3],rund,[['rampe',0,2.45,1.3,.72],['wasser',0,.35,3.5,1.16],['burg',0,-2.35,1.6],['b',-2.45,-2.35,-.76,-2.35],['b',.76,-2.35,2.45,-2.35]]],
 ['Am Steilhang',3,[-1.8,5.35],[2,-5.5],weit,[['berg',.12,.2,2.42,.84],['sand',-1.95,-3,1.18,.96]]],
 ['Flusskurve',3,[-2,5.4],[1.8,-5.3],[[-7,.6,2.8],[-6,-.25,3.35],[-3,-.25,3.35],[.6,-3.35,3.35],[3,-3.35,.1],[6,-3.35,.1],[7,-2.7,-.6]],[['wasser',0,.2,1.06,1.1],['pilz',2.1,-1,.45]]],
 ['Nadelöhr',3,[0,5.1],[0,-5.4],[[-7,-1.9,1.9],[-5.5,-3,3],[-2,-.85,.85],[1,-.85,.85],[4,-3.25,3.25],[6,-3.25,3.25],[7,-2,2]],[['berg',0,-.3,1.28,.4],['b',-1.1,3.4,.23,3.4]]],
 ['Doppelpass',4,[-1.9,5.5],[1.6,-5.42],weit,[['b',-3.4,2.4,.52,2.4],['b',3.4,-.6,-.5,-.6],['b',-3.4,-3,.65,-3],['pilz',2,1,.48],['sand',-.6,-4.85,.8,1]]],
 ['Vulkankegel',3,[0,5.3],[0,-3.8],weit,[['berg',0,-3.8,2.65,1.02],['sand',-1.6,1.4,1.14,1.8],['sand',1.6,1.4,1.14,1.8]]],
 ['Königstor',4,[-.55,5.6],[.55,-5.55],rund,[['loop',-.55,2,.68],['b',-2.45,2.05,-1.26,2.05],['b',.17,2.05,2.45,2.05],['burg',.55,-2.5,1.54],['b',-2.55,-2.5,-.14,-2.5],['b',1.24,-2.5,2.55,-2.5]]],
 ['Morgenrot',2,[-1,5.3],[1,-5],rund,[['pilz',-1.55,-2.15,.46],['pilz',1.6,2,.46]]],
 ['Über Bande',3,[-1.6,5],[1.5,-5],weit,[['b',-3.4,.35,.85,.35],['sand',-1,-3,1.4,1.05],['pilz',2.4,-1.5,.39]]],
 ['Gletschersprung',3,[0,5.6],[0,-5.1],rund,[['rampe',0,2,1.34,.82],['wasser',0,0,2.8,.98],['pilz',-1.52,-3,.44],['pilz',1.52,-3,.44]]],
 ['Serpentinen',3,[-1.8,5.2],[1.8,-5.2],[[-7,0,2.6],[-6,-.7,3.4],[-4,-.7,3.4],[-2,-3.35,3.4],[1,-3.35,3.25],[4,-3.35,.4],[6,-3.35,.4],[7,-2.45,-.6]],[['pilz',0,0,.64],['schub',2,-2,1,.75],['sand',-2,1,.88,1]]],
 ['Flipperalm',3,[0,5.3],[0,-5.5],weit,[['pilz',0,1.8,.57],['pilz',2,0,.57],['pilz',-2,0,.57],['pilz',0,-1.8,.57],['b',-3.4,-4.1,-1.45,-6.9],['b',3.4,-4.1,1.45,-6.9]]],
 ['Felsentunnel',3,[1.3,5.6],[-1.8,-5.4],weit,[['tor',-1.9,1.6,.6],['tor',2,-2,.6],['b',-3.4,0,3.4,0],['sand',-1.5,-2.1,1,.82],['pilz',.65,3,.47]]],
 ['Gegenwind',4,[-2,5.3],[1.8,-5],weit,[['b',-3.4,2,.4,2],['b',3.4,-2,-.4,-2],['wasser',0,0,1.4,1.12],['schub',-2.18,-2,.8,.9],['pilz',2.35,-.25,.4]]],
 ['Adlerflug',3,[1.65,5.4],[-1.7,-5.2],weit,[['rampe',1.45,1.9,1.42,.82],['wasser',0,0,4.6,.87],['b',-3.4,2,-.25,2],['b',.35,-1.45,3.4,-3.9],['pilz',-2.4,-2,.4]]],
 ['Gipfelfinale',4,[0,5.6],[0,-5.4],weit,[['pilz',0,3.3,.55],['b',-3.4,1.05,3.4,1.05],['tor',-2.2,2.65,.62],['tor',2.43,-.12,.62],['b',1,-1.6,3.4,-1.6],['wasser',0,-2.5,1,1.07],['pilz',-2,-3.1,.52],['sand',1.9,-4.55,1,.7]]],
 ['Seeviadukt',3,[-1.32,5.45],[1.33,-5.37],weit,[['rampe',-.78,2.26,.96,.71],['wasser',0,.16,3.32,1.23],['sand',-1.95,-3.16,1.02,1.22],['b',1.65,2.96,2.73,1.26],['pilz',.8,-2.5,.36]]],
 ['Kristallpass',3,[1.68,5.31],[-1.52,-5.27],[[-7,-2.5,2.4],[-5,-3.4,3.4],[-2,-3.4,3.4],[0,-2.58,2.65],[3,-3.4,3.4],[6,-3.4,3.4],[7,-2.3,2.3]],[['eis',-.8,.45,1.62,2.39],['b',.48,-1.18,2.88,-2.53],['pilz',.36,1.71,.45],['pilz',-1.4,-2.8,.38],['sand',1.38,-4.63,1.26,.81]]],
 ['Sternwarte',4,[0,5.38],[0,-5.5],weit,[['tor',-2.07,2.54,.63],['tor',1.84,-3.16,.63],['b',-3.4,.51,.84,.51],['pilz',1.96,.4,.39],['b',-.6,-1.45,-.6,-4.25],['sand',-1.9,-3.27,.93,1.52]]],
 ['Korallenbogen',3,[-1.8,5.3],[1.68,-5.42],[[-7,-1.3,2.4],[-5,-2.3,3.38],[-2,-1.3,3.38],[1,-3.36,2.4],[5,-3.36,1],[7,-2.6,.6]],[['b',-2.6,-.1,.86,-.1],['sand',-.87,2.25,1.1,.82],['pilz',1.72,-2.38,.46],['wasser',2.51,-.67,.64,.89]]],
 ['Papageienriff',3,[1.82,5.48],[-1.94,-5.37],weit,[['b',-.44,3.36,1.3,1.86],['b',1.3,1.86,3.4,1.86],['wasser',-1.85,-.13,1.4,1.4],['pilz',.28,-2.08,.5],['b',-3.4,-3.2,-1.31,-3.2],['sand',2.21,-4.26,.95,1.7]]],
 ['Kaskaden',4,[-1.42,5.43],[1.92,-5.42],weit,[['rampe',-.88,2.58,.99,.63],['wasser',0,.22,3.45,1.53],['b',-2.72,-2.2,.54,-3.55],['pilz',1.98,-3.24,.42],['sand',-.89,-5.7,1.4,.76]]],
 ['Mangroven',4,[1.62,5.36],[-1.53,-5.51],[[-7,-2.35,.15],[-5,-3.3,1.19],[-3,-2.88,3.32],[-1,.65,3.27],[1,-3.26,2.4],[2.53,-3.26,-.41],[4,-2.83,3.26],[6,-.5,3.26],[7,.32,2.68]],[['sand',-1.55,1.32,1.02,.58],['pilz',1.7,-2.75,.41],['b',.4,-3.01,.4,-4.42]]],
 ['Smaragdgrotte',4,[0,5.38],[0,-5.48],rund,[['tor',-1.97,3.43,.56],['tor',1.96,-3.46,.56],['b',-2.3,1.58,1.23,1.58],['wasser',0,-.25,1.15,1.21],['b',-1.07,-1.97,2.58,-1.97],['pilz',.52,-4.06,.48],['sand',-1.91,-4.61,.83,1.08]]],
 ['Vulkankrater',4,[-1.94,5.27],[1.22,-4.43],weit,[['berg',1.22,-4.43,2.36,1.11],['b',-3.4,1.81,.62,1.81],['schub',2.17,.68,.61,.73],['wasser',-.64,-1.13,1.44,1.09],['pilz',2.4,-1.43,.37]]],
 ['Wirbelwind',4,[-.59,5.54],[-1.76,-5.47],weit,[['loop',-.59,1.42,.83],['b',-3.4,1.42,-1.26,1.42],['b',1.16,1.42,3.4,1.42],['b',-1.19,-1.02,2.11,-2.21],['wasser',-.43,-3.71,1.12,.8],['pilz',-2.53,-2.18,.37]]],
 ['Wrackküste',5,[2.15,5.48],[-1.97,-5.34],weit,[['b',-.75,3.34,1.31,2.1],['b',1.31,2.1,3.4,2.1],['rampe',-1.7,1.63,.92,.62],['wasser',-1.15,-.18,2.34,1.22],['b',-3.4,-2.18,.63,-2.18],['pilz',1.55,-3.03,.46],['b',-.4,-3.68,-.4,-5.18],['sand',-2.46,-3.43,.7,.75]]],
 ['Sonnenfinsternis',5,[-2,5.48],[1.85,-5.43],weit,[['b',-3.4,3.18,.48,3.18],['tor',2.37,4.64,.54],['tor',-2.37,-1.87,.54],['pilz',1.86,1.96,.45],['wasser',-.21,.14,2.03,1.02],['b',-1.14,-.96,-1.14,-4.5],['b',-.52,-3.03,3.4,-3.03],['pilz',.5,-5.24,.45],['sand',1.97,-1.91,.99,.6]]]
].map(grundriss);
function grundriss([name,par,start,ziel,profil,teile],nr){
 const ecken=profil.map(([z,x])=>[x,z]).concat(profil.map(([z,,x])=>[x,z]).reverse());
 const rand=ecken.map((p,i)=>[...p,...ecken[(i+1)%ecken.length]]);
 return {name,par,start,ziel,profil,teile,nr,ecken,rand,berg:teile.find(o=>o[0]==='berg'),tor:teile.filter(o=>o[0]==='tor')};
}
export const welten=reise.map(([titel,tipp,daten],welt)=>daten.map(([name,par,x,z,profil,...teile],nr)=>{
 const xxl=welt>=6,dist=xxl?16.4:5.33;
 return {...grundriss([name,par,[x,dist],[z,-dist],profil,teile],nr),titel,tipp,welt,xxl,
  thema:xxl?[1,0,2][welt-6]:welt};
}));
export const bahnen=alle.slice(0,18),gipfel=alle.slice(18,21).map((b,nr)=>({...b,nr,cup:true}));
export const tropen=alle.slice(21).map((b,nr)=>({...b,nr,tropen:true}));
export function hoehe(b,x,z){
 if(b.werk)return .58*(1-Math.sin(Math.min(1,Math.max(-1,z/2.2))*Math.PI/2));
 if(!b.berg)return 0;
 const [,a,c,r,h]=b.berg;
 const q=Math.max(0,1-((x-a)**2+(z-c)**2)/(r*r));
 return h*q*q;
}
// Auf der Schraubenbahn tauscht die Kugel Geschwindigkeit gegen Höhe.
// Reicht der Schwung nicht, rollt sie denselben Weg wieder zurück.
function looping(k,dt){
 const l=k.loop,R=l.r;
 l.v-=dt*(7.01*Math.sin(l.a)+.36*Math.sign(l.v)+.01*l.v*Math.abs(l.v));
 l.a+=dt*l.v/R;
 if(l.a<=0||l.a>=2*Math.PI){
  const durch=l.a>0;
  k.x=l.x+(durch?1.1:0);k.z=l.z+(durch?-.07:.07);k.y=0;
  k.vz=-l.v;k.vx=l.seite*.28;k.loop=null;k.ton='land';return;
 }
 k.x=l.x+1.1*l.a/(2*Math.PI);k.z=l.z-R*Math.sin(l.a);k.y=R*(1-Math.cos(l.a));
}
export function schlag(b,pos,winkel,kraft,drall=0){
 const v=Math.min(1,kraft/20)+Math.pow(kraft/100,.88)*10.4;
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
 if(k.t>15){k.fertig=true;return}
 if(k.loop){looping(k,dt);return}
 if(b.werk){
  if(!k.y&&Math.abs(k.z)<2.2)k.vz+=2.66*Math.cos(k.z*Math.PI/4.4)*dt;
  const winkel=bruecke(k.t);
  const breite=Math.min(2.32*Math.cos(winkel),.32/Math.max(.001,Math.tan(winkel)));
  if(k.y<.3)wand(k,-1.16,1,-1.16+breite,1,r+.09);
 }
 if(b.berg&&k.y===0){
  const [,a,c,r,h]=b.berg,dx=k.x-a,dz=k.z-c;
  const grad=4*h*Math.max(0,1-(dx*dx+dz*dz)/(r*r))/(r*r);
  const g=7.01*grad/(1+grad*grad*(dx*dx+dz*dz));
  k.vx+=g*dx*dt;k.vz+=g*dz*dt;
 }
 const vorher=k.z;
 k.x+=k.vx*dt;k.z+=k.vz*dt;
 k.vy-=(b.welt===4?6.5:9.81)*dt;k.y+=k.vy*dt;
 if(k.y<0){
  if(k.vy<-1.5)k.ton='land';
  k.vy=k.vy<-1.3?-k.vy*.24:0;k.y=0;
 }
 for(const w of b.rand)wand(k,...w,r+.1);
 let brems=2.18;k.belag='gras';
 for(const o of b.teile){
  const [art,x,z,a,c]=o;
  if(art==='loop'){
   if(vorher>=z&&k.z<z&&Math.abs(k.x-x)<.51&&k.y===0){
    k.loop={x,z,r:a,a:0,v:-k.vz,seite:k.vx};k.ton='sprung';k.flug=true;return;
   }
   continue;
  }
  if(art==='b'){if(k.y<.32)wand(k,x,z,a,c,r+.12);continue}
  if(art==='pilz'){if(k.y<.65)kontakt(k,x,z,a+r,1.23,.02);continue}
  if(((k.x-x)/a)**2+((k.z-z)/(c||a))**2>=1){k.gesperrt.delete(o);continue}
  if(k.y>.045)continue;
  if(art==='eis'){k.belag='eis';brems=.48;continue}
  if(art==='sand'){k.belag='sand';brems=6.9;continue}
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
  if(rest===0){
   const antrieb=b.berg&&Math.hypot(hoehe(b,k.x+.01,k.z)-hoehe(b,k.x-.01,k.z),hoehe(b,k.x,k.z+.01)-hoehe(b,k.x,k.z-.01))>.007;
   if(!antrieb)k.fertig=true;
  }
 }
}
export function lauf(b,pos,winkel,kraft,drall=0){
 const k=schlag(b,pos,winkel,kraft,drall);
 while(!k.fertig)tick(b,k);
 return k;
}

// Gleiche Masse, elastischer Normalstoß mit geringem Energieverlust.
// Der tangentiale Anteil bleibt bei einem Streifschuss erhalten.
export function ballkontakt(a,b){
 if(a.fertig&&b.fertig||a.loop||b.loop||a.wasser||b.wasser||a.loch||b.loch)return false;
 const dx=b.x-a.x,dz=b.z-a.z,d=Math.hypot(dx,dz);
 if(d>=2*r||Math.abs(a.y-b.y)>.08)return false;
 const nx=d?dx/d:1,nz=d?dz/d:0,korr=r-d/2;
 a.x-=nx*korr;a.z-=nz*korr;b.x+=nx*korr;b.z+=nz*korr;
 const impuls=.94*((a.vx-b.vx)*nx+(a.vz-b.vz)*nz);
 if(impuls<=0)return false;
 for(const k of [a,b])if(k.fertig){k.t=0;k.fertig=false}
 a.vx-=impuls*nx;a.vz-=impuls*nz;b.vx+=impuls*nx;b.vz+=impuls*nz;
 return impuls>.18;
}

// Die Übungsbahn hat zwei Terrassen und eine schwenkende Brücke.
// Phasen laufen je Schlag in Simulationszeit, auch bei einer Wiederholung.
export const uebung={
 ...grundriss(['Mühlwerk',5,[0,5.5],[0,-5.44],weit,[
  ['pilz',-1.76,3.35,.53],['pilz',1.76,3.35,.53],
  ['b',-3.4,1,-1.19,1],['b',1.19,1,3.4,1],
  ['berg',0,0,1,0],['sand',-2.18,-3.25,.91,.7],['eis',2,-3.36,.83,.86]
 ]],0),werk:true,titel:'Training',tipp:'Die Brücke öffnet beim Schlag',welt:5,thema:5
};
export const bruecke=t=>Math.sin(Math.min(1,t/1.35)*Math.PI)**2*1.49;
