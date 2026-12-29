import {lauf,eintritt} from "./etagen.mjs?v=14";
import {abstand} from "./runde.mjs?v=22";

// Nur das lokale Training kennt die Verstecke der Computergegner.
// Auf der Treppe gehören die ersten beiden Stufenfelder zum EG.
const key=(x,z,og)=>x+64*z+4096*og;
export function lernweg(s,feld,p){
  const unten=p.og===2;
  let lift=false;
  const ziele=new Set();
  for(const q of s.spieler){
    if(q===p||q.aus||!q.dabei||q.schutz)continue;
    if((q.og===2)!==unten){lift=true;continue;}
    if(abstand(p,q)<1.85 && feld.blick(p,q))return {fangen:true,weg:[]};
    ziele.add(key(Math.round(q.x),Math.round(q.z),q.og));
  }
  if(!ziele.size){
    if(!lift)return;
    ziele.add(key(feld.lift.x,feld.lift.z,unten?2:0));
  }else lift=false;
  const start={x:Math.round(p.x),z:Math.round(p.z),og:p.og};
  const liste=[start],gesehen=new Set([key(start.x,start.z,start.og)]);
  for(const o of liste){
    if(ziele.has(key(o.x,o.z,o.og))){
      const weg=[];
      for(let k=o;k.von;k=k.von)weg.push(k);
      weg.reverse();
      const wechsel=weg.findIndex(k=>k.og!==p.og);
      if(wechsel>=0)weg.splice(wechsel+3);
      return {weg,lift,wechsel:wechsel>=0};
    }
    for(const [dx,dz] of [[0,-1],[1,0],[0,1],[-1,0]]){
      const x=o.x+dx,z=o.z+dz;
      if(!feld.oben && lauf(x,z))continue;
      const og=unten?2:lauf(x,z)?Number(Math.abs(z)>3):o.og;
      const id=key(x,z,og);
      if(gesehen.has(id)||(!unten&&!eintritt(o,x,z))||!(unten?feld.keller:og?feld.oben:feld).frei(x,z))continue;
      gesehen.add(id);
      liste.push({x,z,og,von:o});
    }
  }
}
