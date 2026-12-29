// Wege über freie Zellmitten. Für jede Flucht nur eine lokale Breitensuche.
import { abstand, aktion } from "./runde.mjs?v=10";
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
  for(const q of s.spieler) if(q!==p&&!q.aus){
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
  const gefahr=jagd && !b.pause && abstand(p,j)<[1.85,2.65,3.35][l] && feld.blick(j,p);
  if(!b.versteck || gefahr || b.still>.9){
    const neu=planen(s,feld,p,j,b,bots,ziele,jagd);
    if(gefahr){
      b.pause=[6,4,3][l];
      if(l && neu){
        aktion(s,p,"kopie",feld);
        if(s.chaos)aktion(s,p,"pfiff",feld);
        if(l===2)aktion(s,p,"geist",feld);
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
