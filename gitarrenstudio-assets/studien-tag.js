/* Drei Stationen pro lokalem Kalendertag. Geübt und im Zieltempo
   gemeistert bleiben zwei verschiedene Angaben. */
(function(g){
'use strict';
const T=g.StudienTraining;
const arten=[['Einspielen'],['Wiederholen','Technik'],['Im Lied']];
const station=(art,a,von,bis)=>({id:a.id,von,bis,art,fertig:false});
const getrennt=(s,t)=>s.id!==t.id||s.bis<t.von||s.von>t.bis;
function wechsel(liste,tag){
  return liste[(tag%liste.length+liste.length)%liste.length];
}
function bauen(data,angebote,aktuellId,tag=T.heute()){
  const aktuell=angebote.find(a=>a.id===aktuellId)||angebote.find(a=>a.id===data.aktuell)||angebote[0];
  const gruppe=angebote.filter(a=>a.g===aktuell.g);
  const grund=gruppe.find(a=>!a.song&&a.j===aktuell.j);
  const wieder=T.faellig(data,angebote,tag)[0];
  let mitte;
  if(wieder){
    mitte=station('Wiederholen',wieder.a,wieder.t.von,wieder.t.bis);
  }else{
    const andere=gruppe.filter(a=>!a.song&&a.j!==aktuell.j);
    mitte=station('Technik',wechsel(andere,tag),0,1);
  }
  // Die erste Runde bleibt kurz, auch wenn beide Takte zur Wiederholung anstehen.
  const takt=mitte.id===grund.id&&mitte.von===0&&mitte.bis===0?1:0;
  const start=station('Einspielen',grund,takt,takt);
  const lied=aktuell.song?aktuell:wechsel(gruppe.filter(a=>a.song&&a.j===grund.j),tag);
  const x=data[lied.id],paare=[];
  for(let i=0;i<lied.n;i+=2)paare.push(station('Im Lied',lied,i,Math.min(i+1,lied.n-1)));
  // Im aktuellen Lied weitere Takte erschliessen. Falls die fällige Stelle
  // das ganze Lied umfasst, dient ein einzelnes Taktpaar der Vertiefung.
  const frei=paare.filter(p=>getrennt(p,mitte));
  const wahl=frei.length?frei:paare;
  const transfer=wahl.find(p=>{
    const bars=T.bereich(p.von,p.bis);
    return !(T.auswahl(x,bars,lied.n)?.termin>tag)&&
      !bars.every(i=>x?.treffer?.[i]>=lied.song.bpm);
  })||wechsel(wahl,tag);
  return {tag,aufgaben:[start,mitte,transfer]};
}
function stabilisieren(plan,angebote,tag=T.heute()){
  if(!Number.isInteger(tag)||plan?.tag!==tag||!Array.isArray(plan.aufgaben)||plan.aufgaben.length!==3)return false;
  const gesehen=new Set();
  for(const [i,x] of plan.aufgaben.entries()){
    const a=angebote.find(a=>a.id===x?.id);
    if(!a||!arten[i].includes(x.art)||typeof x.fertig!=='boolean'||
      !Number.isInteger(x.von)||!Number.isInteger(x.bis)||x.von<0||x.bis<x.von||x.bis>=a.n)return false;
    if(i===0&&a.song||i===2&&!a.song)return false;
    const key=x.id+':'+x.von+'-'+x.bis;
    if(gesehen.has(key))return false;
    gesehen.add(key);
  }
  return true;
}
function abschliessen(plan,id,bars){
  if(!Array.isArray(bars))return plan;
  const passt=plan.aufgaben.find(a=>!a.fertig&&a.id===id&&bars.length===a.bis-a.von+1&&
    T.bereich(a.von,a.bis).every((bar,i)=>bars[i]===bar));
  if(!passt)return plan;
  return {...plan,aufgaben:plan.aufgaben.map(a=>a===passt?{...a,fertig:true}:a)};
}
g.StudienTag=Object.freeze({bauen,stabilisieren,abschliessen});
})(globalThis);
