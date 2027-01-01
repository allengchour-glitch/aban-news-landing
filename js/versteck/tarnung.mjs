import {ebene} from "./hotel.mjs?v=20";
import {lauf} from "./etagen.mjs?v=14";
// Wege über freie Zellmitten. Für jede Flucht nur eine lokale Breitensuche.
import { abstand, aktion, weg } from "./runde.mjs?v=23";
const schritte=[[1,0],[0,1],[-1,0],[0,-1]];
const key=(x,z)=>x+z*100;
export function plaetze(feld){
  const formen=new Map(feld.teile.map(o=>[key(o.x,o.z),o.typ]));
  const ziele=new Map();
  for(const o of feld.teile) if(o.typ>0){
    for(const [i,j] of schritte){
      const x=o.x+i,z=o.z+j;
      if(!feld.frei(x,z)||!x||!z||(!(x%3)&&!(z%3))) continue;
      const schutz=schritte.filter(([u,v])=>formen.has(key(x+u,z+v))).length;
      if(schutz<4) ziele.set(key(x,z),{x,z,form:o.typ,schutz});
    }
  }
  return ziele;
}
function planen(s,feld,p,j,b,bots,ziele,flucht){
  const start={x:Math.round(p.x),z:Math.round(p.z),tiefe:0};
  const offen=[start], besucht=new Set([key(start.x,start.z)]);
  const belegt=new Set();
  for(const m of s.schaetze)if(!m.weg)belegt.add(key(m.x,m.z));
  for(const q of s.spieler) if(q!==p&&!q.aus&&q.og===p.og){
    belegt.add(key(Math.round(q.x),Math.round(q.z)));
    const ziel=bots.get(q.id)?.versteck;
    if(ziel) belegt.add(key(ziel.x,ziel.z));
  }
  let beste=-Infinity,treffer;
  for(const ort of offen){
    const v=ziele.get(key(ort.x,ort.z));
    if(v && ort.tiefe>=2 && abstand(v,j)>(flucht?3:5)){
      const wert=(feld.blick(j,v)?0:7)+v.schutz*1.4+Math.random()*5+
        Math.min(abstand(v,j),12)*.38-ort.tiefe*(flucht ? .64 : .23);
      if(wert>beste){beste=wert;treffer=ort;}
    }
    if(ort.tiefe>=(flucht?7:12))continue;
    for(const [i,k] of schritte){
      const x=ort.x+i,z=ort.z+k,id=key(x,z);
      if(besucht.has(id)||belegt.has(id)||!feld.frei(x,z))continue;
      if(flucht&&abstand({x,z},j)<Math.min(2,abstand(p,j)))continue;
      besucht.add(id);
      offen.push({x,z,von:ort,tiefe:ort.tiefe+1});
    }
  }
  if(!treffer)return false;
  b.versteck=ziele.get(key(treffer.x,treffer.z));
  b.pfad=[];
  for(let o=treffer;o;o=o.von)b.pfad.push(o);
  b.still=0;
  return true;
}
export function tarnzug(s,feld,p,j,b,bots,ziele,dt){
  const jagd=s.phase==="jagd",l=s.level;
  b.pause=Math.max(0,(b.pause||0)-dt);
  // Zwei entgegenkommende Figuren können sich in einer Gasse verkeilen.
  // Nur vor dem Aufdecken durch den menschlichen Sucher die nächste freie
  // Nische reservieren. Im sichtbaren Spiel laufen alle den ganzen Weg.
  if(!jagd && s.zeit<1 && !bots.has(j.id) && (!b.angekommen || abstand(p,b.versteck)>.09)){
    const frei=v=>abstand(v,j)>4 && !s.spieler.some(q=>q!==p&&abstand(q,v)<1) &&
      !s.schaetze.some(m=>abstand(m,v)<1);
    const ziel=[...ziele.values()].filter(frei).sort((a,b)=>
      (abstand(a,p)+8*feld.blick(a,j))-(abstand(b,p)+8*feld.blick(b,j)))[0];
    if(ziel){
      b.versteck=ziel;b.pfad=[];b.still=0;
      p.x=ziel.x;p.z=ziel.z;p.vx=p.vz=0;
    }
  }
  // Manche bleiben reglos, andere laufen früh. Nach einem verräterischen
  // Pfiff wird ein gedeckter Wechsel möglich, ohne ständig herumzulaufen.
  b.bleibt ??= Math.random() < [.18,.42,.56][l];
  const signal=jagd && s.effekte.find(e=>e.a==="signal" && e.id===p.id && e.uid!==b.signal);
  const sicht=feld.blick(j,p), distanz=abstand(p,j);
  const wechseln=signal && l>0 && !sicht && distanz<10 && b.angekommen;
  if(signal)b.signal=signal.uid;
  const alarm=sicht && distanz<(b.bleibt && !j.scan ? 1.16 : [1.85,2.65,3.35][l]);
  const gefahr=jagd && l>0 && !b.pause && (alarm || wechseln);
  if(!b.versteck || gefahr || b.still>.9){
    const neu=planen(s,feld,p,j,b,bots,ziele,jagd);
    if(gefahr){
      b.pause=[6,4,3][l];
      if(l && neu){
        const vorher=s.kopien.length;
        aktion(s,p,"kopie",feld);
        if(s.kopien.length>vorher && (wechseln || b.bleibt))s.kopien.at(-1).warten=2.6;
        if(s.chaos && alarm)aktion(s,p,"pfiff",feld);
        if(l===2 && alarm)aktion(s,p,"geist",feld);
      }
    }
    if(!neu){b.still=0;return [0,0];}
  }
  while(b.pfad.length && abstand(p,b.pfad.at(-1))<.07)b.pfad.pop();
  const ziel=b.pfad.at(-1);
  if(!ziel){
    if(!b.angekommen || !jagd) p.form=b.versteck.form;
    b.angekommen=true;
    b.still=0;
    return [0,0];
  }
  b.angekommen=false;
  const d=abstand(p,ziel);
  b.still=b.letztes===ziel && d>=b.rest-.012 ? b.still+dt : 0;
  b.letztes=ziel;b.rest=d;
  const tempo=Math.min(jagd?[.66,.89,1][l]:.94,d*3.2)/d;
  return [(ziel.x-p.x)*tempo,(ziel.z-p.z)*tempo];
}

// Der Sucher kennt nur den letzten gehörten oder gesehenen Ort.
// Je besser die Tarnung, desto länger muss er hinschauen.
export function suchzug(s,feld,p,b,ziele,dt){
  if(s.phase!=="jagd" || p.schreck) return [0,0];
  const l=s.level;
  b.spur=Math.max(0,(b.spur||0)-dt);
  const ton=s.effekte.find(e=>e.uid>(b.gehoert||0) && ["signal","pfiff","tanz"].includes(e.a) && e.id!==p.id);
  if(ton){
    b.gehoert=ton.uid;
    // Ein Pfiff verrät die Gegend, nicht die genaue Zelle.
    const d=abstand(p,ton);
    if(d<[9,14,23][l]){
      const e=Math.min([4.5,3,1.8][l],d*.38);
      const pos=[...ziele.values()].filter(v=>abstand(v,ton)<=e);
      const ort=pos[Math.floor(Math.random()*pos.length)];
      if(ort){b.ziel={x:ort.x,z:ort.z};b.spur=9;}
    }
  }
  let kandidat=null,entfernung=Infinity;
  for(const q of [...s.kopien,...s.spieler]){
    if(q===p || !q.dabei || q.aus || q.schutz || q.t<=0) continue;
    const d=abstand(p,q);
    const bewegt=q.tanz || q.von || Math.hypot(q.vx,q.vz)>.12;
    if(d>=(bewegt?[4,6,8]:[1.9,2.7,3.6])[l] || d>=entfernung || !feld.blick(p,q)) continue;
    kandidat=q;
    entfernung=d;
  }
  if(kandidat && l<2 && !kandidat.von && !kandidat.tanz && Math.hypot(kandidat.vx,kandidat.vz)<.12){
    // Eine ruhende, zum Umfeld passende Tarnung kann übersehen werden.
    if(b.prueft!==kandidat.id){
      b.prueft=kandidat.id;
      b.unauffaellig=Math.random()<(l===0 ? .65 : .32);
    }
    if(b.unauffaellig && entfernung>1.05) kandidat=null;
  }else b.prueft=null;
  if(kandidat){
    b.blick=b.zuletzt===kandidat.id ? b.blick+dt : dt;
    b.zuletzt=kandidat.id;
    const bewegt=kandidat.von || kandidat.tanz || Math.hypot(kandidat.vx,kandidat.vz)>.12;
    if(b.blick>=(bewegt ? (l===0 ? .45 : .18) : [1.25,.6,.35][l]) || b.verfolgt===kandidat.id){
      b.verfolgt=kandidat.id;
      b.ziel={x:kandidat.x,z:kandidat.z};
      b.spur=4;
      if(entfernung<[1.7,1.45,1.2][l]){
        aktion(s,p,"fang",feld);
        if(kandidat.aus || !kandidat.t && kandidat.von){b.ziel=null;b.spur=0;}
        return [0,0];
      }
      if(l===2 && bewegt && entfernung<5) aktion(s,p,"sprint",feld);
      if(s.chaos && bewegt && entfernung<4 && !p.cd.torte && !p.cd.fang)
        aktion(s,p,"fang",feld,Math.atan2(kandidat.x-p.x,kandidat.z-p.z));
    }else return [0,0];
  }else{
    b.zuletzt=null;
    b.verfolgt=null;
  }
  if(!b.ziel || abstand(p,b.ziel)<.32 || b.stau>.85 || (b.hinweis && !b.spur)){
    // Patrouillen besuchen auch die Randbereiche und vermeiden Wiederholungen.
    if(!b.rundgang?.length) b.rundgang=[...ziele.values()];
    let i=0,beste=Infinity;
    for(let k=0;k<b.rundgang.length;k++){
      const d=abstand(p,b.rundgang[k]),wert=Math.abs(d-5)+Math.random()*3;
      if(wert<beste){beste=wert;i=k;}
    }
    b.ziel=b.rundgang.splice(i,1)[0];
    b.stau=0;b.spur=0;
  }
  if(!b.ziel)return [0,0];
  b.hinweis=b.spur>0;
  b.stau=b.alt && abstand(p,b.alt)<.025 ? (b.stau||0)+dt : 0;
  b.alt={x:p.x,z:p.z};
  const [x,z]=weg(feld,p,b.ziel);
  const dx=x-p.x,dz=z-p.z;
  const v=[.48,.78,.96][l]/Math.max(.32,Math.hypot(dx,dz));
  return [dx*v,dz*v];
}

// Auf beiden Stockwerken die Treppenabsätze ansteuern, anschließend
// gerade durchlaufen. Die normale Patrouille plant nur auf einer Ebene.
export function etagenzug(s,feld,p,j,b,bots,ziele,dt){
  const sucht=p===j;
  if(sucht && s.phase!=="jagd")return [0,0];
  const f=ebene(feld,p);
  if(!sucht && feld.keller){
    if(p.og===2)return tarnzug(s,{...f,frei:f.route.frei},p,j,b,bots,ziele[2],dt);
    if(b.inKeller===undefined)b.inKeller=[...bots.keys()].filter(id=>id!==j.id).indexOf(p.id)%3===2;
  }
  if(feld.keller && (sucht||b.inKeller) && !b.treppe){

    const signal=sucht && s.effekte.find(e=>e.a==="signal" && e.uid>(b.kellerSignal||0));
    if(signal){
      b.kellerSignal=signal.uid;
      b.inKeller=signal.og===2;
    }
    if(p.og===2 && b.inKeller)return suchzug(s,{...f,frei:f.route.frei},p,b,ziele[2],dt);
    if(p.og===2 || b.inKeller){
      if(abstand(p,f.lift)<.9){
        const alt=p.og;
        aktion(s,p,!p.og?"keller":"lift",feld);
        if(alt!==p.og){
          b.oben=false;b.bis=s.zeit-20;b.ziel=null;b.verfolgt=null;
        }
        return [0,0];
      }
      const [x,z]=weg(f.route,p,f.lift);
      const v=.82/Math.max(.25,Math.hypot(x-p.x,z-p.z));
      return [(x-p.x)*v,(z-p.z)*v];
    }
  }
  if(b.oben===undefined){
    b.oben=sucht?false:[...bots.keys()].filter(id=>id!==j.id).indexOf(p.id)%2===0;
    b.bis=s.zeit-12;
  }
  if(sucht && !p.schreck){
    // Auch wer auf halber Höhe stehen bleibt, kann verfolgt werden.
    const ziel=[...s.spieler,...s.kopien].find(q=>q!==p && q.dabei && !q.aus &&
      !q.schutz && lauf(q.x,q.z) && abstand(p,q)<3.6 && f.blick(p,q));
    if(ziel){
      if(abstand(p,ziel)<[1.7,1.45,1.2][s.level]){
        aktion(s,p,"fang",feld);
        return [0,0];
      }
      if(!b.treppe){
        const d=Math.sign(ziel.x);
        b.oben=!p.og;
        b.treppe={d,x:Math.round(ziel.x),z:d*(p.og?6:1)};
      }
    }
  }
  if(sucht && !b.treppe){
    const pfiff=s.effekte.find(e=>e.a==="signal" && e.uid>(b.pfiff||0));
    if(pfiff){b.pfiff=pfiff.uid;b.oben=!!pfiff.og;b.bis=s.zeit-22;}
    if(s.zeit<b.bis && !b.verfolgt){b.oben=!p.og;b.bis=s.zeit-26;}
  }
  if(!b.treppe && b.oben!==!!p.og){
    const d=Math.sign(p.x||p.z||1);
    b.treppe={d,x:d*(Math.abs(p.x)>6.5?7:6),z:d*(p.og?6:1)};
  }
  const t=b.treppe;
  if(t){
    if(!t.lauf && abstand(p,t)<.21)t.lauf=true;
    if(t.lauf){
      if(b.oben?t.d*p.z<5.94:t.d*p.z>1.06)
        return [Math.max(-.6,Math.min(.6,t.x-p.x)),t.d*(b.oben?1:-1)];
      bots.set(p.id,{oben:b.oben,bis:s.zeit-22,pfiff:b.pfiff});
      return [0,0];
    }
    const [x,z]=weg(f.route,p,t);
    const v=.95/Math.max(.27,Math.hypot(x-p.x,z-p.z));
    return [(x-p.x)*v,(z-p.z)*v];
  }
  const grund={...f,frei:f.route.frei},orte=ziele[p.og];
  return sucht?suchzug(s,grund,p,b,orte,dt):tarnzug(s,grund,p,j,b,bots,orte,dt);
}
