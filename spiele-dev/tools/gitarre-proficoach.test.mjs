// Lokaler Vergleich von Messwerten, ohne Mikrofon oder Netz.
import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const ctx={};
ctx.window=ctx;
vm.createContext(ctx);
for(const name of ['meister','proficoach','profi'])
  vm.runInContext(fs.readFileSync(new URL('../../gitarrenstudio-assets/'+name+'.js',import.meta.url),'utf8'),ctx);
const {MEISTER,Profi,ProfiCoach}=ctx;
let tests=0;
function gleich(wert,ziel,grund){assert.equal(wert,ziel,grund);tests++}
function runde({i=6,bar='ab',method='mic',bpm=MEISTER[i].target,data={click:true},puls='all',
  spiel=()=>0,pegel,extra=[],klang}={}){
  const lesson=MEISTER[i],pattern=bar==='ab'?lesson.a+lesson.b:lesson[bar];
  const exact=Math.min(.055,.26*240/bpm/lesson.a.length),result=[];
  for(let index=0;index<pattern.length;index++){
    if(pattern[index]==='.')continue;
    const d=spiel(index,result.length),delta=d===null?null:d/1000;
    result.push({index,delta,kind:d===null?'miss':delta< -exact?'early':delta>exact?'late':'ok'});
  }
  return Profi.judge(data,i,bar,method,lesson,{bpm,result,extra,exact,pegel,puls,klang});
}
for(let i=0;i<8;i++){
  for(const bar of ['a','b','ab'])for(const method of ['mic','pad']){
    const data={click:true},p={data,i,bar,method};
    gleich(runde(p).pc.id,967,'Timing der ersten Runde');
    gleich(runde(p).pc.weiter.ganz||false,bar!=='ab','Einzeltakt verbinden');
    gleich(runde({...p,puls:'back'}).pair,false,'Klickwechsel');
    gleich(runde({...p,puls:'back'}).pc.weiter.puls,bar==='ab'?'gap':undefined,'Zweiter Takt ohne Klick');
  }
}
for(const [spiel,id] of [
  [(_,j)=>j*6-33,964],[(_,j)=>33-j*6,963],[()=>45,966],[()=>-45,966],
  [(_,j)=>j%2?19:-19,965],[i=>i===17?55:0,973],[i=>i===17?-55:0,972],
  [i=>i===31?64:0,973],[i=>i===17?null:0,961]]){
  gleich(runde({spiel}).pc.id,id,'Befund '+id);
}
const data={click:true},spiel=i=>i===17?null:0;
gleich(runde({spiel,data}).pc.fokus,'Takt 2 · 1 e','Sechzehntel korrekt benannt');
gleich(runde({spiel,data}).pc.id,960,'Fehler wiederholt');
gleich(runde({spiel,data,bpm:104}).pc.id,961,'anderes Tempo getrennt');
gleich(runde({spiel,data,puls:'back'}).pc.id,961,'andere Hörhilfe getrennt');
gleich(runde({spiel,data,method:'pad'}).pc.id,961,'Tasten getrennt');
gleich(runde({i:2,bar:'b',spiel:i=>i===7?null:0}).pc.fokus,'Takt 2 · 3 te','Triolen zählen');
gleich(runde({spiel:()=>null}).pc,null,'keine Diagnose bei Stille');
gleich(runde({extra:[.61]}).pc.id,962,'zusätzlicher Anschlag');
const akkord=ist=>runde({i:5,klang:{10:{soll:'Am',ist,index:10}}}).pc;
gleich(akkord('A').id,971,'Akkord einzeln prüfen');
gleich(akkord('?').id,967,'unklarer Akkord kein Fehlgriff');
const pegel={6:.1,12:.1,14:.025,23:.1,29:.1,31:.025};
gleich(runde({pegel}).pc.db,12,'Amplitudenverhältnis');
gleich(runde({pegel,method:'pad'}).pc.db,null,'kein Mikrofonvergleich bei Tasten');
gleich(runde({pegel:{...pegel,14:null}}).pc.db,null,'kein Vergleich bei Übersteuerung');
gleich(runde({pegel:{...pegel,14:.1,31:.1}}).pc.id,974,'Dynamik');
const verlauf={click:true};
runde({data:verlauf,spiel:(_,i)=>i%2?11:-11});
gleich(runde({data:verlauf}).pc.trend,-11,'engerer Puls');
gleich(runde({data:verlauf,puls:'back'}).pc.trend,null,'Klickmuster getrennt');
for(let i=0;i<36;i++)runde({data:verlauf,puls:'gap'});
gleich(Profi.read(verlauf,6,'ab','mic').log.length,32,'Verlauf begrenzt');
gleich(ProfiCoach.zuletzt(verlauf,6,'b'),undefined,'kein Befund aus anderer Auswahl');
gleich(Profi.puls({click:true,pulse:'gap'},'b'),'all','Taktpause braucht beide Takte');
gleich(Profi.puls({click:false,pulse:'gap'},'ab'),'off','Klick aus');
gleich(Profi.read(verlauf,6,'ab','mic').last.pc.weiter.ziel,0,'Transfer');
const temp={click:true};
runde({bpm:80,data:temp});
gleich(runde({bpm:80,data:temp}).pc.weiter.bpm,84,'Tempoleiter unter Ziel');
console.log(tests+' Prüfungen bestanden, 0 Fehler');
