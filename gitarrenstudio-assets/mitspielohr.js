/* Live-Mitspielspur. Die Zeit gehört zur ersten Flanke, die Erkennung darf
   einige Bilder später eintreffen. Wir speichern keine Mikrofonaufnahmen. */
window.MitspielOhr=(()=>{
  'use strict';
  const leer=[64,59,55,50,45,40];

  const namen=['C','Cis','D','Es','E','F','Fis','G','As','A','B','H'];
  function ton(midi){
    const i=leer.findIndex(n=>n<=midi);
    return {art:'ton',name:namen[midi%12]+(Math.floor(midi/12)-1),midi,saite:i+1,bund:midi-leer[i]};
  }

  function einzelton(x,rate){
    const duration=x.length/rate;
    const found=window.MelodieOhr.analyse({duration,sampleRate:rate,numberOfChannels:1,getChannelData:()=>x});
    if(found.length!==1)return null;
    const {midi,time,end}=found[0];
    if(time>.045||end-time<.069||end<duration-.016||midi<40||midi>83)return null;
    return ton(midi);
  }

  function energie(x){
    let sum=0;
    for(let i=0;i<x.length;i++)sum+=x[i]*x[i];
    return sum/(x.length||1);
  }

  // Nachklingende Saiten dürfen beim Fingerpicking nicht als neuer Akkord
  // gelten. Grundton und erste Teiltöne mit dem Klang vor dem Zupfen vergleichen.
  function zunahme(x,start,rate,n){
    const schritt=Math.floor(rate/6000),m=Math.floor(n/schritt),sr=rate/schritt;
    const davor=new Float32Array(m),danach=new Float32Array(m);
    for(let j=0,idx=start;j<m;j++){
      let alt=0,neu=0;
      for(let i=0;i<schritt;i++,idx++){alt+=x[idx-n];neu+=x[idx];}
      const w=(.5-.5*Math.cos(2*Math.PI*j/(m-1)))/schritt;
      davor[j]=alt*w;danach[j]=neu*w;
    }
    function staerke(y,f){
      let p=0,q=0;
      for(let i=0;i<m;i++){const z=y[i]+f*p-q;q=p;p=z;}
      return Math.sqrt(Math.max(0,p*p+q*q-f*p*q))*4/m;
    }
    const e=energie(x.subarray(start,start+n));
    if(!(e>.000004))return null;
    const kandidaten=[];
    for(let midi=40;midi<=78;midi++){
      const hz=440*2**((midi-69)/12);
      let score=0,anteil=0;
      for(let h=1;h<=3;h++){
        const f=2*Math.cos(2*Math.PI*h*hz/sr);
        const d=Math.max(0,staerke(danach,f)-.84*staerke(davor,f));
        if(h===1&&d*d<e*.017)break;
        score+=d**.7;
        anteil+=d*d/(2*e);
      }
      if(score>0)kandidaten.push({midi,score,anteil});
    }
    kandidaten.sort((a,b)=>b.score-a.score);
    const [best,zweit]=kandidaten;
    if(!best||best.anteil<.115||best.score<1.07*(zweit?.score||0))return null;
    // Mehrere neue, unabhängige Töne sprechen für einen vollen Abschlag.
    const andere=kandidaten.filter(k=>{
      const d=Math.abs(k.midi-best.midi);
      return d>1&&Math.abs(d-12)>1&&Math.abs(d-19)>1&&k.anteil>.04;
    });
    if(andere.length>3||andere.some(k=>k.anteil>best.anteil*.46))return null;
    return ton(best.midi);
  }

  // Ein kurzer Pegelabfall trennt zwei Anschläge desselben Tons. Bei
  // ununterbrochenem Ausklang dagegen muss ein neuer Ton hinzukommen.
  function klingtWeiter(x,start,rate,n){
    const vor=energie(x.subarray(start-n,start));
    if(vor<.00001)return false;
    const ms=Math.round(rate*.001);
    for(let j=-13;j<=3;j++){
      const i=start+ms*j;
      if(energie(x.subarray(i,i+4*ms))<vor*.012)return false;
    }
    return true;
  }

  // Ein kurzer Aussetzer des Tab-Tons unterbricht die Phase. In diesem
  // Fall über kurze, versetzte Fenster mitteln. Jede der drei Tonklassen
  // muss erkennbar sein, auch die Terz als Unterschied zwischen Dur und Moll.
  function kurzerGriff(x,rate){
    const griffe=window.AkkordOhr.griffe;
    const schritt=Math.floor(rate/6000),sr=rate/schritt;
    const n=Math.floor(.085*sr),y=new Float32Array(Math.floor(x.length/schritt));
    for(let i=0,j=0;i<y.length;i++){
      let sum=0;
      for(let k=0;k<schritt;k++)sum+=x[j++];
      y[i]=sum/schritt;
    }
    const frequenzen=new Map();
    for(const tab of Object.values(griffe)){
      for(let i=0;i<6;i++)if(tab[i]!=='x')frequenzen.set(leer[5-i]+Number(tab[i]),0);
    }
    let anzahl=0;
    for(let b=y.length;b>=n;b-=Math.round(n/3)){
      const a=b-n;
      let e=0;
      for(let i=a;i<b;i++)e+=y[i]*y[i];
      if(e<n*.000004)continue;
      for(const [midi,alt] of frequenzen){
        const f=2*Math.cos(2*Math.PI*440*2**((midi-69)/12)/sr);
        let p=0,q=0;
        for(let i=a;i<b;i++){const v=y[i]+f*p-q;q=p;p=v;}
        frequenzen.set(midi,alt+2*(p*p+q*q-f*p*q)/(n*e));
      }
      anzahl++;
    }
    if(anzahl<5||energie(y.subarray(-n))<energie(y)*.16)return null;
    const kandidaten=[];
    for(const [name,tab] of Object.entries(griffe)){
      const klassen=new Map();
      let sum=0,bass=0;
      for(let i=0;i<6;i++){
        if(tab[i]==='x')continue;
        const m=leer[5-i]+Number(tab[i]),p=frequenzen.get(m)/anzahl;
        if(!sum)bass=p;
        sum+=p;
        klassen.set(m%12,(klassen.get(m%12)||0)+p);
      }
      const klein=Math.min(...klassen.values());
      const score=sum+.54*Math.sqrt(klein*sum)+.4*Math.min(.12,bass);
      kandidaten.push({name,tab,klein,sum,bass,score});
    }
    kandidaten.sort((a,b)=>b.score-a.score);
    const [k,z]=kandidaten;
    if(k.sum<.338||k.klein<.042||k.bass<.023||k.score<z.score*1.10)return null;
    return {art:'griff',name:k.name,tab:k.tab};
  }

  function neu(rate){
    const block=Math.max(1,Math.round(rate*.003));
    const offen=[];
    let bis,letzte,zuletzt;
    function reset(){bis=-Infinity;letzte=-Infinity;offen.length=0;zuletzt=null;}
    reset();

    // Energie im Gesamtklang und im hochfrequenten Geräusch des Anschlags.
    // Der Saitenwechsel beim Durchstreichen gehört noch zum selben Griff.
    function flanken(x,t){
      let alt=0,delta=0;
      const laut=[],hell=[],mittel=[];
      for(let i=Math.max(2,x.length-block*(Math.ceil(Math.min(t-bis,.35)*rate/block)+10)),j=0;i+block*3<=x.length;i+=block,j++){
        let a=0,b=0,c=0,breite=0;
        for(let n=i;n<i+block;n++){
          const y=x[n],d=y-alt;
          a+=y*y;c+=(y-x[Math.max(0,n-8)])**2;b+=(d-delta)*(d-delta);breite+=Math.abs(d-delta);
          alt=y;delta=d;
        }
        const zeit=t-(x.length-i)/rate;
        if(j>=5&&zeit>bis-.010&&zeit>=-.005&&zeit-letzte>=.095){
          const vorher=Math.max(laut[0],laut[1],laut[2],laut[3],laut[4]);
          const hoch=Math.max(hell[0],hell[1],hell[2],hell[3],hell[4]);
          let tal=Infinity;
          for(let h=2;h<=4;h++){
            const p=(j+h)%5;
            tal=Math.min(tal,laut[p]+mittel[p]*18);
          }
          // Einzelne Sprünge und digitale Lücken in einem geteilten
          // Browser-Tab sind keine erneuten Anschläge.
          let anhaltend=0;
          for(let n=i+block;n<i+block*3;n++)anhaltend+=(x[n]-2*x[n-1]+x[n-2])**2;
          const aussetzer=vorher>block*.00003&&(tal<block*1e-13||breite*breite<block*b*.13&&a>vorher*.4);
          const anstieg=a>vorher*7&&c*18>vorher&&b>hoch*1.5;
          const zupfen=b>Math.max(block*.00000009,hoch*2.8)&&anhaltend>hoch*2.4;
          const erneut=(a+c*18>tal*18&&a<vorher*.48)||(a+c*18>tal*23&&a>vorher*1.8);
          if(!aussetzer&&a>block*.000006&&(anstieg||zupfen||erneut)){
            let vorherLaut=0,nachherLaut=0;
            for(let j=0;j<block*3;j++){
              vorherLaut+=(x[i-j-1]||0)**2;
              nachherLaut+=x[i+j]**2;
            }
            const ruhe=vorherLaut<block*.00001||nachherLaut>vorherLaut*8;
            const sprung=!ruhe&&b>hoch*3&&anhaltend<b*.12&&tal>vorher*.05;
            if(!sprung){
              letzte=Math.max(0,zeit);
              offen.push(letzte);
            }
          }
        }
        laut[j%5]=a;hell[j%5]=b;mittel[j%5]=c;
      }
      bis=t;
    }

    function schritt(x,t){
      if(!(x instanceof Float32Array)||!Number.isFinite(t)||!Number.isFinite(rate)||rate<8000||rate>192000||x.length<rate*.13)return null;
      if(t<bis||t-bis>x.length/rate)reset();
      if(t===bis)return null;
      flanken(x,t);
      while(offen.length){
        const zeit=offen[0],dauer=Math.min(t,offen[1]??t)-zeit;
        if(dauer<.108&&offen.length===1)break;
        const start=Math.max(0,x.length-Math.round((t-zeit)*rate));
        const ende=x.length-Math.round((t-zeit-dauer)*rate);
        const y=x.subarray(start,ende);
        const n=Math.min(Math.floor(rate*.115),y.length);
        const vor=energie(x.subarray(Math.max(0,start-n),start));
        const gewachsen=energie(y.subarray(0,n))>vor*1.05;
        const ueberlappt=zuletzt?.k.art==='ton'&&zeit-zuletzt.zeit<1.7&&start>=n&&klingtWeiter(x,start,rate,n);
        let k;
        if(ueberlappt){
          k=zunahme(x,start,rate,n);
          if(!k&&y.length>=rate*.145&&start>=rate*.145)k=zunahme(x,start,rate,Math.floor(rate*.145));
          if(!k&&dauer<.145&&offen.length===1)break;
        }else{
          k=einzelton(y,rate);
          if(!k&&y.length>=rate*.25)k=window.VorbildOhr.erkennen(y,rate);
          if(!k&&dauer>=.22)k=kurzerGriff(y,rate);
          if(!k&&dauer<.29&&offen.length===1)break;
        }
        offen.shift();
        if(!k)continue;
        if(k.name===zuletzt?.k.name&&!gewachsen&&start>=n&&klingtWeiter(x,start,rate,n))continue;
        zuletzt={k,zeit};
        return zuletzt;
      }
      return null;
    }
    return {schritt,reset};
  }
  return Object.freeze({neu});
})();
