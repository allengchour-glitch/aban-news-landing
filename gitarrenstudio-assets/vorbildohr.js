/* Kurzes Mono-Fenster aus dem Vorbild. Ein Griffbild oder eine Saitenlage
   ist ein Spielvorschlag für Standardstimmung. Der Ton verrät keine Handhaltung. */
window.VorbildOhr=(()=>{
  'use strict';
  const leer=[64,59,55,50,45,40];
  const frequenz=midi=>440*2**((midi-69)/12);

  // Energie der passenden Grundtöne im Akkord. In einem Gemisch aus
  // Schlagzeug, Sprache und Musik kann ein einzelner Dreiklang zufällig
  // im Spektrum auftauchen. Er muss über zwei Zeitabschnitte tragen.
  function passt(x,rate,tab){
    const n=Math.floor(rate*.125);
    for(const bis of [x.length-n,x.length]){
      const von=bis-n;
      let energie=0,anteil=0,treffer=0;
      for(let i=von;i<bis;i++)energie+=x[i]*x[i];
      if(!(energie>n*.000003))return false;
      for(let j=0;j<6;j++){
        if(tab[j]==='x')continue;
        const hz=frequenz(leer[5-j]+Number(tab[j]));
        const faktor=2*Math.cos(2*Math.PI*hz/rate);
        let p=0,q=0;
        for(let i=von;i<bis;i++){
          const a=x[i]+faktor*p-q;
          q=p;p=a;
        }
        const e=2*(p*p+q*q-faktor*p*q)/(n*energie);
        if(e>.009)treffer++;
        anteil+=e;
      }
      if(treffer<3||anteil<.30)return false;
    }
    return true;
  }

  // Ein gesungener oder gesprochener Vokal kann vorübergehend wie eine
  // Saite klingen. Nur eine stabile Schwingung in beiden Hälften übernehmen.
  function stabil(x,rate,midi){
    const periode=rate/frequenz(midi),lag=Math.floor(periode),rest=periode-lag;
    const n=Math.floor(rate*.082);
    for(const bis of [x.length-n,x.length]){
      let produkt=0,summe=0;
      for(let j=bis-n;j<bis-lag-1;j++){
        const a=x[j],b=x[j+lag]+rest*(x[j+lag+1]-x[j+lag]);
        produkt+=2*a*b;
        summe+=a*a+b*b;
      }
      if(summe<n*.000004||produkt<.93*summe)return false;
    }
    return true;
  }

  function erkennen(samples,rate){
    if(!(samples instanceof Float32Array)||!Number.isFinite(rate)||rate<8000||rate>192000||samples.length<rate*.25)return null;
    const x=samples.subarray(-Math.ceil(rate*.375));
    const duration=x.length/rate;
    let summe=0,rest=0;
    for(let i=0;i<x.length;i++){
      const q=x[i]*x[i];
      summe+=q;
      if(i>=x.length*.75)rest+=q;
    }
    if(!Number.isFinite(summe)||summe<.000004*x.length||rest<summe*.025)return null;
    const ohr=window.AkkordOhr;
    const k=ohr.analyse(x,rate);
    if(k!=='?'){
      const tab=ohr.griffe[k];
      return tab&&passt(x,rate,tab)?{art:'griff',name:k,tab}:null;
    }
    // Die kurze Eigenresonanz eines Korpusklopfers ist keine Note.
    const toene=window.MelodieOhr.analyse({sampleRate:rate,duration,numberOfChannels:1,getChannelData:()=>x});
    if(toene.length!==1)return null;
    const {midi,name,time,end}=toene[0];
    if(midi<40||midi>83||end-time<.163||end<duration-.028||!stabil(x,rate,midi))return null;
    const i=leer.findIndex(basis=>midi>=basis);
    return {art:'ton',name,midi,saite:i+1,bund:midi-leer[i]};
  }
  return Object.freeze({erkennen});
})();
