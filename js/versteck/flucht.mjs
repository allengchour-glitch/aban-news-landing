import {ebene} from "./hotel.mjs?v=20";
import {lauf} from "./etagen.mjs?v=14";

// Ein Sprung über ein Möbelstück braucht einen freien Korridor auf
// beiden Seiten. Auch diagonal angrenzende Wände dürfen nicht streifen.
const niedrig=new Set([1,4,5,6,7,8,9,10,11,12,13,17,-11,101,104,106,107]);
export function absprung(f,p){
  if(!f || lauf(p.x,p.z))return;
  const u=Math.sin(p.w),v=Math.cos(p.w);
  const dx=Math.abs(u)>.7072?Math.sign(u):0,dz=dx?0:Math.sign(v);
  const x=Math.round(p.x+dx),z=Math.round(p.z+dz);
  if(!f.teile.some(t=>t.x===x && t.z===z && (niedrig.has(t.typ)||f.welt===4 && [-32,-39,-47].includes(t.typ)||f.welt===11 && [-20,-23,-31].includes(t.typ))))return;
  const X=x+dx,Z=z+dz;
  if(!f.frei(X,Z)||lauf(X,Z))return;
  for(let i=1;i<=24;i++){
    const a=p.x+(X-p.x)*i/24,b=p.z+(Z-p.z)*i/24;
    if(lauf(a,b)||!f.frei(a,b,x,z))return;
  }
  return {x:p.x,z:p.z,X,Z};
}
export function sprungStart(s,p,feld){
  const ziel=absprung(ebene(feld,p),p);
  p.flug={ziel,t:0};
  if(!ziel||s.phase!=="jagd"||p.id===s.sucher||p.cd.flucht)return;
  const j=s.spieler.find(o=>o.id===s.sucher && o.dabei);
  if(j && j.og===p.og && Math.hypot(j.x-p.x,j.z-p.z)<3 && feld.blick(j,p))
    p.flug.verfolgt=true;
}
export function fliegen(s,p,dt){
  const flug=p.flug;
  if(!flug)return false;
  const a=flug.t=Math.min(1,flug.t+dt/.54);
  const ziel=flug.ziel;
  if(ziel){
    p.x=ziel.x+(ziel.X-ziel.x)*a;
    p.z=ziel.z+(ziel.Z-ziel.z)*a;
  }
  if(a===1){
    p.flug=null;
    if(flug.verfolgt && s.phase==="jagd"){
      const j=s.spieler.find(o=>o.id===s.sucher && o.dabei);
      if(j && Math.hypot(j.x-p.x,j.z-p.z)>3){
        p.cd.flucht=12;
        p.punkte+=2;
        s.effekte.push({og:p.og,x:p.x,z:p.z,id:p.id,a:"flucht",t:1,uid:++s.seq});
      }
    }
  }
  return !!ziel;
}

// Die Türen passen in vorhandene Lücken. Nur Durchgänge mit einem
// freien Anlauf von beiden Seiten erhalten Schienen und Türflügel.
export function durchgaenge(f,r){
  const result=[];
  for(const {x,z,typ} of f.teile){
    if(![-17,-18,-4,-5,-12].includes(typ))continue;
    const dx=+(typ===-17||typ===-4||typ===-12),dz=1-dx;
    for(let i=1;i<=3;i++){
      const a=x+i*dx,b=z+i*dz;
      if(Math.max(Math.abs(a),Math.abs(b))>=r-1 || !f.frei(a,b)||lauf(a,b))break;
      if(!f.teile.some(t=>t.x===a+dx&&t.z===b+dz&&t.typ===typ))continue;
      const X=x+dx*(i+1)/2,Z=z+dz*(i+1)/2;
      if(f.frei(X+dz,Z+dx)&&f.frei(X-dz,Z-dx)&&
        result.every(q=>Math.hypot(X-q.x,Z-q.z)>3))
        result.push({x:X,z:Z,breite:i,quer:!!dx});
      break;
    }
  }
  return result.slice(0,8);
}

export function amLift(feld,p){
  const q=feld.lift;
  return !!q && !lauf(p.x,p.z) && Math.hypot(p.x-q.x,p.z-q.z)<1.42 &&
    feld.blick(p,q);
}
