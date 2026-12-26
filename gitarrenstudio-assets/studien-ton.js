/* Einzeltöne im eigenen Tempo. Die Tabulatur liefert die Saite und den Bund.
   Gemessen wird nur die klingende Tonhöhe mit A4 bei 440 Hz. */
(function(g){
'use strict';
const leer=[0,64,59,55,50,45,40];
const namen=['C','Cis','D','Dis','E','F','Fis','G','Gis','A','B','H'];
function name(midi){
  if(!Number.isInteger(midi)||midi<0||midi>127)return '–';
  return namen[midi%12]+(Math.floor(midi/12)-1);
}
function folge(u,bars=-1){
  if(u.id.startsWith('perc-'))return [];
  const toene=[];
  for(const bar of g.StudienPlan.auswahl(u,bars)){
    const felder=g.StudienHand.takt(u,bar);
    felder.forEach((feld,i)=>{
      // Einen Griff Saite für Saite vom Bass zum Diskant zerlegen.
      for(const n of feld.slice().sort((a,b)=>b.nr-a.nr)){
        toene.push({...n,bar,i,midi:leer[n.nr]+n.bund});
      }
    });
  }
  return toene;
}
function pruefer(){
  let letzterTon,reihe,zeit,ruhe;
  function reset(){
    letzterTon=null;reihe=null;zeit=-Infinity;ruhe=null;
  }
  reset();
  function hoere(hz,zielMidi,zeitMs){
    const still={status:'still',midi:null,cent:0};
    if(!Number.isFinite(zeitMs)||zeitMs<=zeit||!Number.isInteger(zielMidi))return still;
    // Lange Bildpausen gelten weder als Haltezeit noch als Dämpfen.
    if(zeitMs-zeit>120){reihe=null;ruhe=null}
    zeit=zeitMs;
    if(!Number.isFinite(hz)||hz<65||hz>700){
      reihe=null;
      // Ein einzelner Aussetzer im Stimmgerät kann eine gehaltene Note
      // unterbrechen. Erst zwei stille Messungen erlauben denselben Ton.
      if(hz===0){
        ruhe??=zeit;
        if(zeit-ruhe>=30)letzterTon=null;
      }else ruhe=null;
      return still;
    }
    ruhe=null;
    const wert=69+12*Math.log2(hz/440),midi=Math.round(wert);
    const diff=100*(wert-zielMidi);
    const cent=Math.round(diff)||0;
    if(midi===letzterTon){
      reihe=null;
      return {status:'daempfen',midi,cent};
    }
    const passt=Math.abs(diff)<=25+1e-7;
    if(!reihe||reihe.zielMidi!==zielMidi||reihe.midi!==midi||reihe.passt!==passt){
      reihe={zielMidi,midi,passt,beginn:zeit,anzahl:0};
    }
    reihe.anzahl++;
    if(reihe.anzahl<4||zeit-reihe.beginn<110)return {status:'hoert',midi,cent};
    if(!passt)return {status:'falsch',midi,cent};
    letzterTon=midi;reihe=null;
    return {status:'passt',midi,cent};
  }
  return {hoere,reset};
}
g.StudienTon=Object.freeze({folge,pruefer,name});
})(globalThis);
