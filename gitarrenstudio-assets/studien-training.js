/* Übestellen im Lernprofil. Die eigene Einschätzung bleibt von den
   Mikrofonwerten und vom Bestwert über die ganze Etüde getrennt. */
(function(g){
'use strict';
const tage=[1,3,7,14,30];
function heute(d=new Date()){
  return Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/86400000;
}
function bereich(a,b){
  return Array.from({length:b-a+1},(_,i)=>i+a);
}
function kennung(bars){return bars[0]+'-'+bars.at(-1)}
function gueltig(t,n){
  return t&&Number.isInteger(t.von)&&Number.isInteger(t.bis)&&t.von>=0&&t.bis>=t.von&&t.bis<n&&
    Number.isInteger(t.bpm)&&t.bpm>=36&&t.bpm<=140&&Number.isInteger(t.termin);
}
function auswahl(x,bars,n){
  const t=x?.stellen?.[kennung(bars)];
  return gueltig(t,n)&&t.von===bars[0]&&t.bis===bars.at(-1)?t:null;
}
function einstieg(x,bars,n){
  const letzte=x?.stellen?.[x.zuletzt];
  if(gueltig(letzte,n)&&bars.includes(letzte.von)&&bars.includes(letzte.bis))return bereich(letzte.von,letzte.bis);
  return bars.slice(0,2);
}
function tempostufen(bpm,ziel,automatik){
  const liste=[bpm];
  while(automatik&&liste.length<3&&liste.at(-1)<ziel)liste.push(Math.min(liste.at(-1)+4,ziel));
  return liste;
}
function serie(u,bars,tempi,lied){
  let dauer=0;
  const folge=[],runden=[];
  for(const bpm of tempi){
    const plan=g.StudienPlan.ablauf(u,{bpm,takt:bars,modus:'antwort',klick:'alle',begleitung:lied});
    runden.push({ab:dauer,bpm,plan});
    for(const e of plan.ereignisse)folge.push({...e,zeit:dauer+e.zeit,...(e.bis!=null?{bis:dauer+e.bis}:{})});
    dauer+=plan.dauer;
  }
  return {runden,folge,dauer};
}
function wertung(alt,bars,bpm,ziel,sicher,tag=heute()){
  const erreicht=sicher&&bpm>=ziel;
  let stufe=-1;
  if(erreicht){
    // Zusätzliche Runden am selben Tag überspringen keinen Lerntermin.
    const s=Number.isInteger(alt?.stufe)?alt.stufe:-1;
    stufe=Math.min(tage.length-1,Math.max(0,alt?.termin>tag?s:s+1));
  }
  const termin=erreicht?(alt?.termin>tag?alt.termin:tag+tage[stufe]):tag;
  return {von:bars[0],bis:bars.at(-1),stufe,termin,am:tag,
    best:Math.max(Number(alt?.best)||0,sicher?bpm:0),
    bpm:sicher?(erreicht?ziel:Math.min(bpm+4,ziel)):Math.max(36,bpm-6)};
}
function messung(x,bilanz,bpm,tag=heute()){
  const stellen={...x?.stellen};
  let zuletzt=x?.zuletzt;
  for(const t of bilanz.takte){
    const id=kennung([t.bar]),alt=stellen[id];
    if(t.sitzt&&alt?.fokus){
      // Eine erfolgreiche Kontrollmessung löst nur den Messhinweis auf.
      if(alt.vorher)stellen[id]=alt.vorher;
      else {
        delete stellen[id];
        if(zuletzt===id)zuletzt=undefined;
      }
    }
  }
  if(bilanz.fokus){
    const fokus=bilanz.fokus,von=fokus.bar;
    zuletzt=kennung([von]);
    const alt=stellen[zuletzt],vorher=alt?.fokus?alt.vorher:alt;
    stellen[zuletzt]={...vorher,vorher,von,bis:von,stufe:-1,termin:tag,bpm:Math.max(36,bpm-6),fokus};
  }
  return {stellen,zuletzt};
}
function faellig(data,angebote,tag=heute()){
  const liste=[];
  for(const a of angebote){
    const stellen=data[a.id]?.stellen;
    if(!stellen)continue;
    for(const t of Object.values(stellen)){
      if(gueltig(t,a.n)&&t.termin<=tag)liste.push({a,t});
    }
  }
  return liste.sort((x,y)=>x.t.termin-y.t.termin||Number(!!y.t.fokus)-Number(!!x.t.fokus));
}
g.StudienTraining=Object.freeze({heute,bereich,kennung,auswahl,einstieg,tempostufen,serie,wertung,messung,faellig});
})(globalThis);
