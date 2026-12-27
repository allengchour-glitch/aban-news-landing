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

  // Relative Pegel in dB. Zuerst 14 Frequenzbänder, dann 7 Zeitabschnitte.
  // Mittelwerte aus den je vier CC0-Aufnahmen in korpus.js und studioklang.js.
  // Dunkle und helle Varianten haben teils eigene Mittelwerte. Der leise
  // Tap (g) bleibt als Vergleich im Satz, damit er keinen Kick auslöst.
  const schlagNamen={K:'Kick',T:'Tap',N:'Snare',S:'Slap',X:'Snap'};
  const muster={
    K:[
      [-13,-8,-4,-4,-6,-8,-10,-11,-16,-20,-24,-27,-29,-33,-11,-4,-5,-7,-16,-19,-26],
      [-15,-11,-6,-5,-6,-6,-6,-8,-13,-17,-21,-24,-26,-29,-7,-4,-6,-9,-17,-19,-25],
      [-7,-3,-5,-7,-9,-9,-10,-13,-17,-20,-23,-25,-27,-31,-12,-8,-5,-6,-10,-14,-17],
      [-7,-3,-3,-6,-8,-11,-13,-16,-19,-22,-24,-25,-27,-31,-15,-8,-4,-6,-9,-15,-19]
    ],
    T:[
      [-20,-17,-12,-10,-8,-4,-2,-6,-11,-14,-17,-20,-23,-26,-6,-3,-7,-9,-15,-18,-25],
      [-16,-13,-7,-6,-5,-4,-5,-9,-13,-16,-18,-21,-24,-28,-5,-6,-6,-10,-13,-17,-23],
      [-24,-21,-18,-14,-10,-5,-2,-4,-9,-12,-14,-17,-19,-22,-5,-4,-7,-11,-17,-24,-34],
      [-22,-18,-15,-11,-7,-3,-3,-6,-11,-12,-14,-16,-20,-24,-5,-5,-6,-11,-16,-24,-33]
    ],
    g:[
      [-19,-16,-12,-7,-6,-6,-3,-7,-11,-15,-19,-22,-25,-29,-6,-6,-5,-10,-13,-21,-24],
      [-16,-12,-7,-5,-4,-7,-8,-9,-11,-15,-19,-22,-26,-30,-4,-5,-6,-12,-17,-21,-25],
      [-18,-14,-9,-5,-4,-6,-6,-8,-10,-14,-18,-21,-25,-29,-6,-4,-6,-12,-19,-28,-35]
    ],
    N:[
      [-19,-14,-9,-9,-8,-5,-3,-7,-10,-13,-14,-15,-17,-20,-9,-7,-5,-6,-10,-16,-19],
      [-20,-15,-10,-9,-7,-5,-5,-8,-10,-11,-10,-10,-12,-16,-7,-6,-6,-7,-12,-20,-25]
    ],
    S:[
      [-21,-17,-12,-8,-6,-5,-5,-5,-8,-11,-13,-16,-17,-19,-13,-12,-8,-5,-6,-15,-21],
      [-19,-15,-10,-5,-6,-7,-7,-8,-10,-9,-10,-12,-12,-14,-7,-8,-6,-5,-10,-21,-29]
    ],
    X:[
      [-18,-14,-10,-4,-4,-7,-8,-7,-9,-10,-13,-16,-18,-20,-5,-8,-4,-10,-15,-19,-25],
      [-20,-17,-12,-6,-6,-8,-9,-7,-9,-8,-11,-11,-11,-13,-5,-6,-5,-10,-16,-21,-28]
    ]
  };

  // Ein isolierter Anschlag in Mono, mit mindestens 96 ms ab dem Kontakt.
  // Der Gesamtpegel entscheidet nicht über die Spielart.
  function schlag(x,rate){
    return impuls(x,rate)?.k||null;
  }

  // Ein tiefer Vokal kann ein ähnliches Spektrum haben wie der Kick.
  // Sein Anfang schwingt jedoch schon regelmässig, bevor er abklingt.
  function stimmhaft(y,rate){
    const bis=Math.floor(rate*.036),schritt=Math.max(1,Math.round(rate/12000));
    for(let lag=Math.floor(rate/260);lag<rate/65;lag+=schritt){
      let produkt=0,summe=0;
      for(let i=0;i+lag<bis;i+=schritt){
        const a=y[i],b=y[i+lag];
        produkt+=2*a*b;
        summe+=a*a+b*b;
      }
      if(produkt>.67*summe)return true;
    }
    return false;
  }

  function impuls(x,rate){
    if(!(x instanceof Float32Array)||!Number.isFinite(rate)||rate<16000||rate>192000)return null;
    const n=Math.round(rate*.096);
    if(x.length<n)return null;
    let spitze=0,maximum=0;
    for(let i=0;i<x.length;i++){
      const a=Math.abs(x[i]);
      if(!Number.isFinite(a))return null;
      if(a>spitze){spitze=a;maximum=i;}
    }
    if(spitze<.012)return null;
    let start=Math.max(0,maximum-Math.round(rate*.055));
    while(Math.abs(x[start])<spitze*.08)start++;
    if(start+n>x.length)return null;
    const y=x.subarray(start,start+n),gesamt=energie(y)*n;
    if(gesamt<n*.000004)return null;
    const log=e=>Math.round(10*Math.log10(e/gesamt+1e-12));
    const verlauf=[];
    let von=0;
    for(const ms of [4,9,17,29,48,70,96]){
      const bis=Math.round(ms*rate/1000);
      let e=0;
      for(let j=von;j<bis;j++)e+=y[j]*y[j];
      verlauf.push(log(e));
      von=bis;
    }
    // Stehende Töne, Klicks und kontinuierliche Begleitung ausblenden.
    if(verlauf[6]>-13||verlauf[2]<-16||verlauf[0]<-22)return null;
    const profil=[];
    let fehlend=0;
    for(const hz of [80,110,155,220,310,440,620,880,1240,1760,2480,3520,4960,7040]){
      // Bei 16 kHz würde die oberste Messung zu nahe an der Nyquist-Grenze liegen.
      if(hz>rate/3){profil.push(null);fehlend++;continue;}
      // Bandpass mit konstanter relativer Breite.
      const w=2*Math.PI*hz/rate,alpha=Math.sin(w)/4.6;
      const b=alpha/(1+alpha),d=2*Math.cos(w)/(1+alpha),e=(alpha-1)/(1+alpha);
      let p=0,q=0,summe=0;
      for(let j=0;j<n;j++){
        const z=b*(y[j]-(j<2?0:y[j-2]))+d*p+e*q;
        q=p;p=z;summe+=z*z;
      }
      profil.push(log(summe));
    }
    profil.push(...verlauf);
    const abstand=[];
    for(const [code,varianten] of Object.entries(muster)){
      let beste=Infinity;
      for(const m of varianten){
        let summe=0;
        // Die ersten 4 ms hängen besonders vom Einblenden im Browser ab.
        for(let j=0;j<m.length;j++){
          if(profil[j]!==null)summe+=(m[j]-profil[j])**2*(j===14 ? .38 : 1);
        }
        beste=Math.min(beste,summe/(m.length-fehlend));
      }
      abstand.push({code,d:beste});
    }
    abstand.sort((a,b)=>a.d-b.d);
    const [{code,d},zweite]=abstand;
    if(!schlagNamen[code]||d>3.3||zweite.d<d*1.5||zweite.d-d<.85)return null;
    if(code==='K'&&stimmhaft(y,rate))return null;
    return {start,k:{art:'schlag',code,name:schlagNamen[code]}};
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
        // Die erste Flanke kann einige Millisekunden hinter dem Kontakt liegen.
        const von=Math.max(0,start-Math.round(rate*.008));
        const treffer=impuls(x.subarray(von,ende),rate);
        if(treffer){
          offen.shift();
          const kontakt=Math.max(0,t-(x.length-von-treffer.start)/rate);
          if(zuletzt&&kontakt-zuletzt.zeit<.085)continue;
          zuletzt={k:treffer.k,zeit:kontakt};
          return zuletzt;
        }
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
  return Object.freeze({neu,schlag});
})();
