/* Aus den Zeitpunkten des Beatchecks den Puls eines Takts nachspielen.
   Die Schlagarten und ihre Lautstärken stammen aus der Etüde. */
(function(g){
  'use strict';
  const pegel={K:.94,N:.94,S:.94,X:.78,T:.68,g:.49,'+':.62};

  function gueltig({pattern,steps,firstBar},bars,bpm){
    return steps===16&&Number.isInteger(firstBar)&&firstBar>0&&bars.length>=1&&bars.length<=2&&
      bars.every((bar,j)=>bar===firstBar-1+j)&&pattern.length===bars.length*16&&/^[KNSXTg.]+$/.test(pattern)&&
      Number.isFinite(bpm)&&bpm>=30&&bpm<=140;
  }

  function vorlage(def,bars,bpm){
    if(!gueltig(def,bars,bpm))return [];
    return bars.map((bar,j)=>{
      const ereignisse=[];
      for(let i=0;i<16;i++){
        const schlag=def.pattern[j*16+i];
        if(schlag!=='.')ereignisse.push({i,schlag});
      }
      return {bar,bpm,ereignisse};
    });
  }

  function auswerten(def,d,bars){
    const {pattern}=def,{bpm,exact,result,extra}=d;
    if(!gueltig(def,bars,bpm)||!Number.isFinite(exact)||exact<0)return [];
    const step=15/bpm;
    const takte=bars.map(bar=>({bar,bpm,genau:0,gesamt:0,extra:0,exact,ereignisse:[],fokus:null}));
    for(const {index,delta} of result){
      if(!Number.isInteger(index)||!pegel[pattern[index]]||delta!==null&&!Number.isFinite(delta))return [];
      const t=takte[Math.floor(index/16)];
      const art=delta===null?'fehlt':delta < -exact?'frueh':delta > exact?'spaet':'passt';
      t.ereignisse.push({i:index%16,schlag:pattern[index],delta,art});
      t.gesamt++;
      if(art==='passt')t.genau++;
    }
    for(const zeit of extra){
      if(!Number.isFinite(zeit))return [];
      // Wie StudienPlan.taktBilanz erst auf der gesamten Auswahl runden.
      // Die Abweichung bleibt auch vor der Eins des zweiten Takts erhalten.
      const index=Math.max(0,Math.min(pattern.length-1,Math.round(zeit/step)));
      const t=takte[Math.floor(index/16)];
      t.ereignisse.push({i:index%16,schlag:'+',delta:zeit-index*step,art:'extra'});
      t.extra++;
    }
    for(const t of takte){
      const e=t.ereignisse.sort((a,b)=>a.i-b.i);
      t.fokus=e.find(x=>x.art==='fehlt')||
        e.filter(x=>x.art==='frueh'||x.art==='spaet').sort((a,b)=>Math.abs(b.delta)-Math.abs(a.delta))[0]||
        e.find(x=>x.art==='extra')||null;
    }
    return takte;
  }

  function vorspiel(takt,eigen=false,halb=false){
    const step=15/takt.bpm,faktor=halb?2:1;
    const folge=[];
    for(const {i,schlag,delta,art} of takt.ereignisse){
      if(eigen?delta==null:art==='extra')continue;
      const zeit=(i*step+(eigen?delta:0))*faktor;
      folge.push({zeit,schlag:schlag==='+'?'accent':schlag,pegel:pegel[schlag]});
    }
    // Ein Zusatz kann vor dem Sollschlag derselben Zelle liegen. Den
    // gesamten Puls verschieben, damit ein früher Anschlag hörbar bleibt.
    folge.sort((a,b)=>a.zeit-b.zeit);
    const vorlauf=Math.max(0,-(folge[0]?.zeit??0));
    for(const e of folge)e.zeit+=vorlauf;
    const klicks=[0,4,8,12].map(i=>vorlauf+i*step*faktor);
    return {folge,klicks,dauer:vorlauf+16*step*faktor};
  }

  g.StudienRhythmus=Object.freeze({vorlage,auswerten,vorspiel});
})(globalThis);
