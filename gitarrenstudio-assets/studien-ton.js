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
// Eine Sekunde mit gedämpften Saiten liefert den Raumpegel. Sobald der
// Schüler spielt, bleibt die Schwelle fest. So wird der eigene Ton nicht
// als Hintergrund eingelernt. Alle Messwerte verfallen beim Mikrofonstopp.
function mikrotest(vorab){
  let messen=vorab,ruhe=[],letzte=-Infinity,schwelle=.0018,grund=.0001,seit=0,art='';
  return function pruefe(pegel,hz,zeit){
    const rms=pegel?.rms;
    if(!Number.isFinite(rms)||rms<0||!Number.isFinite(zeit)||zeit<=letzte){
      return {status:'fehlt',wert:0,hz:NaN};
    }
    if(zeit-letzte>200){ruhe=[];art=''}
    letzte=zeit;
    const wert=Math.min(100,Math.max(0,Math.round(100+25*Math.log10(Math.max(.0001,rms)))));
    const laut=pegel.amLimit||rms>.5;
    if(messen){
      // Kein Dauerton beim Start, auch dann nicht, wenn er dem Ziel entspricht.
      if(laut||rms>.012||hz>0){
        ruhe=[];
        return {status:laut?'laut':hz>0?'daempfen':'raum',wert,hz:NaN};
      }
      ruhe.push(rms);
      if(ruhe.length===1)seit=zeit;
      if(zeit-seit<1000||ruhe.length<12)return {status:'messen',wert,hz:NaN};
      ruhe.sort((a,b)=>a-b);
      // Rund 10 dB über dem gemessenen Hintergrund für die Wertung,
      // 3 dB für die Unterscheidung von Pausen und sehr leisem Spiel.
      const raum=ruhe[Math.floor(ruhe.length/2)];
      grund=Math.max(grund,raum*Math.SQRT2);
      schwelle=Math.max(schwelle,raum*Math.sqrt(10));
      ruhe=[];messen=false;
      return {status:'start',wert,hz:0};
    }
    // Ein zu lauter Anschlag ist kein falscher Griff und keine Spielpause.
    const zustand=laut?'laut':rms<grund?'still':rms<schwelle?'leise':hz>0?'klar':'unklar';
    if(art!==zustand){art=zustand;seit=zeit}
    const wartezeit={still:2400,leise:420,unklar:550}[art]||0;
    const status=zeit-seit<wartezeit?'bereit':art;
    return {status,wert,hz:laut?NaN:rms<schwelle?0:hz};
  };
}
g.StudienTon=Object.freeze({folge,pruefer,name,mikrotest});
})(globalThis);
