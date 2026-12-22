/* Verteiltes und gemischtes Üben der Akkorde. Reine Rechnung ohne Seite.
   Ein sicherer Griff kommt nach 1, 3, 7 und 14 Tagen wieder, ein wackliger sofort. */
(ziel=>{
  'use strict';
  const abstand=[1,3,7,14];
  const tag=(jetzt=new Date())=>Math.floor((jetzt.getTime()-jetzt.getTimezoneOffset()*6e4)/864e5);
  const ganz=(x,max)=>Number.isSafeInteger(x)&&x>=0&&x<=max;
  function lesen(e){
    return e&&ganz(e.stufe,4)&&ganz(e.faellig,1e6)&&ganz(e.tag,1e6)&&ganz(e.gut,9)&&ganz(e.falsch,9)?
      {stufe:e.stufe,faellig:e.faellig,tag:e.tag,gut:e.gut,falsch:e.falsch}:null;
  }
  // Ein einzelner Fehltreffer kann am Mikrofon liegen. Erst der zweite
  // hintereinander holt den Griff zurück. Zwei Treffer in Folge bestätigen ihn.
  function notieren(alt,trifft,heute){
    const e=lesen(alt)||{stufe:0,faellig:heute,tag:heute,gut:0,falsch:0};
    if(e.tag!==heute){e.tag=heute;e.gut=e.falsch=0}
    if(!trifft){
      e.gut=0;e.falsch=Math.min(9,e.falsch+1);
      if(e.falsch>=2){e.stufe=0;e.faellig=heute}
      return e;
    }
    e.falsch=0;e.gut=Math.min(9,e.gut+1);
    if(e.gut>=2&&e.faellig<=heute){
      e.faellig=heute+abstand[Math.min(e.stufe,3)];
      e.stufe=Math.min(4,e.stufe+1);
    }
    return e;
  }
  // Eine Uhr, die zurückgestellt wurde, darf einen Griff nicht für immer sperren.
  const faellig=(e,heute)=>!lesen(e)||e.faellig<=heute||e.faellig>heute+14;
  function wann(e,heute){
    if(!lesen(e))return '';
    if(faellig(e,heute))return 'heute dran';
    const n=e.faellig-heute;
    return n===1?'morgen wieder':'in '+n+' Tagen wieder';
  }
  // Fällige zuerst, danach geübte, zuletzt die Vorgabe. Drei oder vier Griffe
  // in wechselnder Folge, nie zweimal derselbe nacheinander, auch nicht am Übergang.
  function runde(dran,geuebt,vorgabe,zuvor='',zufall=Math.random){
    const topf=[...new Set([...dran,...geuebt,...vorgabe])].slice(0,Math.max(3,Math.min(4,dran.length)));
    const n=topf.length*2;
    for(let versuch=0;versuch<60;versuch++){
      const rest=[...topf,...topf],folge=[];
      while(rest.length)folge.push(...rest.splice(Math.floor(zufall()*rest.length),1));
      if(folge[0]!==zuvor&&folge.every((k,i)=>k!==folge[(i+1)%n]))return folge;
    }
    const start=topf[0]===zuvor?1:0;
    return Array.from({length:n},(_,i)=>topf[(i+start)%topf.length]);
  }
  ziel.GriffPlan=Object.freeze({abstand,tag,lesen,notieren,faellig,wann,runde});
})(typeof window==='undefined'?globalThis:window);
