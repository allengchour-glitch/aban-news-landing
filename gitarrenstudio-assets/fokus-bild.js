// Alle Saiteinsätze und das Plektrum folgen der hörbaren Web-Audio-Uhr.
window.FokusBild=(()=>{
'use strict';
const {formen,tab,istBeat}=FokusPlan;
const spezial={G7:[1,5,6,0],D7:[2,3,1,0],F:[1.5,3,4,0]};
const posen=new Map();
function links(key,form){
 if(form)return Links.pose(form,form,1);
 const ziele=spezial[key].map((nr,i)=>{
  if(!nr)return {x:55.2,y:-1,z:2,breite:0};
  const bund=Number(tab[key][6-Math.floor(nr)]),x=64.8*2**(-bund/12)+.75;
  return {x,y:(nr-3.5)*(1.10-.40*x/64.8),z:1.14,breite:nr%1?1:0};
 });
 return Links.etude({dx:0,dy:key==='G7' ? .5 : 0,ziele});
}
function haltung(k,form){
 const key=form||k;
 if(!posen.has(key))posen.set(key,links(k,form));
 return posen.get(key);
}
function start(){
 const el=document.getElementById('fBild'),status=document.getElementById('fModell');
 let szene,raf,letztes=-Infinity,flug=null,modus='lehrer',griff='Em',mund=null,hoert=false,freude=-10;
 const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
 let emForm='EmFrei';
 const form=k=>k==='Em'?emForm:k==='M'?'M':formen[k];
 function aus(){
   window.removeEventListener("resize",neu);cancelAnimationFrame(raf);szene?.freigeben();szene=null;
 }
 function frame(ms){
   if(!szene)return;
   raf=requestAnimationFrame(frame);
   if(document.hidden||ms-letztes<(flug?15:mund?.spricht?30:still?Infinity:62)&&letztes!==-Infinity)return;
   letztes=ms;
   try{
    const t=ms/1000,p=flug?.plan,zeit=flug?Sound.audible()-flug.start:0;
    const talk=!!mund?.spricht,jaw=mund?.mund()||0;
    let hand,arm,klang=[],seit=10,rest=10,vor,danach;
    const speed=p ? .5/p.step : 1;
    let zielgriff=griff;
    if(p){
      const idx=p.hits.findIndex(h=>h.zeit>zeit);
      vor=p.hits[idx===-1?p.hits.length-1:idx-1];
      danach=p.hits[idx];
      if(vor)seit=zeit-vor.zeit;
      if(danach)rest=danach.zeit-zeit;
      zielgriff=vor?.chord||p.bars[0];
      for(const h of p.hits){
        const alter=zeit-h.zeit;
        if(alter<0)break;
        if(alter>1.25)continue;
        h.griff?.forEach(([nr,bund],j)=>{
          if(alter>=j*.015&&zeit<h.enden[nr])klang.push({nr,bund,alter:alter-j*.015,kraft:h.pegel});
        });
      }
    }
    const perc=istBeat(p?.typ);
    if(perc)zielgriff='M';
    const von=form(zielgriff),nach=form(danach?.chord);
    arm=!perc&&nach&&von&&nach!==von&&rest<.22?
      Links.pose(von,nach,1-rest/.22):haltung(zielgriff,von);
    if(!p||perc||vor?.schlag&&seit<.20||danach?.schlag&&rest<.18)hand=Rechts.pose(vor?.schlag,danach?.schlag,seit,rest,speed);
    else if(p.typ==='zupfen'){
      hand=Rechts.etude(p.hits.filter(h=>Math.abs(zeit-h.zeit)<.5).map(h=>({finger:h.finger,nr:h.griff[0][0],alter:zeit-h.zeit})));
    }else hand=Rechts.plektrum(vor?.strich,danach?.strich,seit,rest);
    const f=Math.max(0,1-(t-freude)/2),accent=seit<.36?Math.sin(Math.min(1,seit/.18)*Math.PI):0;
    szene.stunde(modus,hand,arm,{time:t,motionTime:t,einzelstunde:true,beat:zeit*speed,speed,listen:hoert,
      idle:!p&&!talk,playing:!!p,reduce:still,continuous:true,talk,accent,stress:jaw,jaw,round:jaw*(.35+.25*Math.sin(11*t)),
      fv:0,tongue:0,closed:0,wide:jaw*(.25+.17*Math.cos(19*t)),...mund?.lippen?.(),reaction:f,klang,
      reaktion:f?{lachen:f,nick:Math.sin(f*Math.PI*4)*f*.66,seite:1,ermutigen:0}:null,
      anweisung:talk?{lift:jaw*.4,nick:jaw*.53,focus:0}:null,
      handblick:modus==='rechts'&&!perc&&p?.typ!=='spanisch'?{yaw:-.59,pitch:-.20,mitte:[12,.3,2],breite:24,hoehe:18}:null,
      makro:modus!=='lehrer',impact:vor?.schlag||null,since:seit});
    status.hidden=true;
   }catch(err){console.warn('Daniel – Darstellung',err);aus();ersatz()}
 }
 function ersatz(){status.hidden=false;status.textContent='Standbild · 3D ist hier nicht verfügbar'}
 const neu=()=>{letztes=-Infinity};window.addEventListener("resize",neu);
 try{szene=Handbild.griffplatz(el)}catch{}
 if(szene)frame(performance.now());else ersatz();
 return {aus, emZeige:b=>{emForm=b?'EmZeige':'EmFrei';neu()},
  sprechen:v=>mund=v, griff:k=>{griff=k;neu()},kamera:k=>{modus=k;letztes=-Infinity},
  zuhoeren:b=>{hoert=b}, spielen:(plan,start)=>{flug=plan?{plan,start}:null;neu()},
  freuen:()=>{freude=performance.now()/1000}};
}
return {start};
})();
