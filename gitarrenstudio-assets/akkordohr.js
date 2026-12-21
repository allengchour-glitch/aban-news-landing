/* Offene Gitarrengriffe. Ein kurzer Mono-Ausschnitt hinein, Akkord oder ?
   heraus. Keine Zielvorgabe an die Erkennung, kein Speichern von Ton. */
window.AkkordOhr=(()=>{
  'use strict';
  // Tiefe E-Saite nach hoher e-Saite. Ziffern sind Bünde, x wird ausgelassen.
  const griffe=Object.freeze({Em:'022000',Am:'x02210',D:'xx0232',E:'022100',A:'x02220',C:'x32010',G:'320003'});
  const namen={Em:'E-Moll',Am:'A-Moll',D:'D-Dur',E:'E-Dur',A:'A-Dur',C:'C-Dur',G:'G-Dur'};
  const name=k=>Object.hasOwn(namen,k)?namen[k]:'?';
  const kurs=k=>({E:'Em',A:'Am',D:'D'})[k];
  const stimmen=[40,45,50,55,59,64];
  const modelle=Object.entries(griffe).map(([key,griff])=>{
    const midi=Array.from(griff,(b,i)=>stimmen[i]+Number(b)).filter(Number.isFinite);
    return {key,midi,klassen:[...new Set(midi.map(x=>x%12))]};
  });

  // FFT für 4096 gemittelte Abtastwerte. Zeitfenster und Kosten bleiben
  // auch bei 96 kHz überschaubar. Tabellen erst beim ersten Ton anlegen.
  const N=4096;
  let cos,sin,tausch;
  function spektrum(re){
    if(!cos){
      cos=new Float32Array(N/2);sin=new Float32Array(N/2);tausch=new Uint16Array(N);
      for(let i=0;i<N;i++){
        tausch[i]=(tausch[i>>1]>>1)|((i&1)*(N/2));
        if(i<N/2){cos[i]=Math.cos(2*Math.PI*i/N);sin[i]=-Math.sin(2*Math.PI*i/N)}
      }
    }
    const im=new Float32Array(N);
    for(let i=0;i<N;i++){
      const j=tausch[i];
      if(j>i){const z=re[i];re[i]=re[j];re[j]=z}
    }
    for(let n=1;n<N;n*=2){
      const step=N/(2*n);
      for(let i=0;i<N;i+=2*n)for(let k=0;k<n;k++){
        const p=i+k,q=p+n,t=k*step;
        const a=re[q]*cos[t]-im[q]*sin[t],b=re[q]*sin[t]+im[q]*cos[t];
        re[q]=re[p]-a;im[q]=im[p]-b;re[p]+=a;im[p]+=b;
      }
    }
    for(let i=0;i<N/2;i++)re[i]=Math.sqrt(re[i]*re[i]+im[i]*im[i]);
    return re;
  }

  function analyse(input,rate){
    if(!input||!Number.isFinite(rate)||rate<8000||rate>192000||input.length<rate*.24)return '?';
    const schritt=Math.max(1,Math.floor(rate/6000));
    const m=Math.min(N,Math.floor(Math.min(input.length,.5*rate)/schritt));
    const aufloesung=rate/schritt/N,band=new Float32Array(N);
    let leistung=0,ende=0;
    for(let i=0;i<m;i++){
      let x=0;
      for(let j=i*schritt;j<(i+1)*schritt;j++)x+=input[j];
      x/=schritt;
      leistung+=x*x;
      if(i>=.55*m)ende+=x*x;
      // Der Anfang des Anschlags ist geräuschhaft. Im Zentrum liegen
      // auch bei einem langsamen Abschlag die meisten klingenden Saiten.
      band[i]=x*(.5-.5*Math.cos(2*Math.PI*i/(m-1)));
    }
    if(!(leistung>m*.0000015&&ende>leistung*.018))return '?';
    const a=spektrum(band),von=Math.ceil(77/aufloesung),bis=Math.floor(404/aufloesung);
    let max=0,gesamt=0;
    for(let i=von;i<=bis;i++){max=Math.max(max,a[i]);gesamt+=a[i]**2}
    if(!(max>0&&max*max>gesamt*.053))return '?';
    const peaks=[];
    for(let i=von;i<=bis;i++){
      if(a[i]<.062*max||a[i]<a[i-1]||a[i]<=a[i+1])continue;
      const l=Math.log(a[i-1]+1e-12),c=Math.log(a[i]+1e-12),r=Math.log(a[i+1]+1e-12);
      const hz=(i+.5*(l-r)/(l+r-2*c))*aufloesung;
      const midi=69+12*Math.log2(hz/440),nr=Math.round(midi);
      if(nr<40||nr>67||Math.abs(midi-nr)>.42)continue;
      let w=a[i]/max;
      // Die Quinte als dritter Teilton ist allein kein Beleg für einen
      // zweiten gegriffenen Ton. Oktaven landen ohnehin in derselben Klasse.
      for(const p of peaks)if(Math.abs(p.hz*3-hz)<Math.max(2.4,hz*.012))w=Math.max(w*.25,w-p.w*.47);
      if(w>.075)peaks.push({nr,hz,w});
    }
    const chroma=new Float32Array(12);
    for(const p of peaks){
      const n=p.nr%12;
      chroma[n]=Math.max(chroma[n],p.w);
    }
    const rang=Array.from(chroma).sort((a,b)=>b-a);
    if(rang[2]<.115||rang[3]>rang[2]*.78)return '?';
    const sum=chroma.reduce((s,v)=>s+v,0);
    let best=0,zweit=0,griff='?';
    for(const {key,midi,klassen} of modelle){
      const anteile=klassen.map(n=>chroma[n]);
      const deckung=anteile.reduce((s,v)=>s+v,0)/sum;
      const lagen=midi.filter(n=>peaks.some(p=>p.nr===n&&p.w>.09)).length;
      // Ein offener Griff muss auch in wenigstens zwei der richtigen
      // Oktavlagen erklingen. So verwerfen wir viele isolierte Obertöne.
      const wert=deckung+.09*Math.min(...anteile)+.018*Math.min(4,lagen);
      if(wert>best){
        zweit=best;best=wert;
        griff=deckung>=.75&&lagen>=2&&Math.min(...anteile)>=.114?key:'?';
      }else zweit=Math.max(zweit,wert);
    }
    return best-zweit>=.064?griff:'?';
  }
  const lernen={
    Em:['Mittel- und Ringfinger auf A- und D-Saite im 2. Bund. Lass die G-Saite frei.','Zupfe die leere G-Saite. Wölbe den Ringfinger, falls sie schnarrt.'],
    Am:['Setz den Zeigefinger auf die H-Saite im 1. Bund. Schlage ab der A-Saite an.','Zupfe H im 1. Bund und dann die hohe e-Saite leer. Beide sollen klar klingen.'],
    D:['Zeige- und Mittelfinger auf G und hohe e im 2. Bund, Ringfinger auf H im 3. Bund.','Schlage nur ab der D-Saite an. Zupfe die hohe e-Saite im 2. Bund einzeln.'],
    E:['Setz den Zeigefinger auf die G-Saite im 1. Bund. A und D bleiben im 2. Bund.','Zupfe G im 1. Bund und danach die H-Saite leer. Richte den Zeigefinger auf.'],
    A:['Drücke D-, G- und H-Saite im 2. Bund. Beginne mit der leeren A-Saite.','Prüfe die H-Saite im 2. Bund. Die hohe e-Saite soll frei klingen.'],
    C:['Greife A im 3., D im 2. und H im 1. Bund. Lass die tiefe E-Saite aus.','Zupfe die leere G-Saite und H im 1. Bund einzeln. Wölbe die Greiffinger.'],
    G:['Greife die tiefe E-Saite im 3., die A-Saite im 2. und die hohe e-Saite im 3. Bund.','Spiele D, G und H nacheinander leer. Halte die Fingerkuppen rund.']
  };
  const paare={
    'A-Am':['aStattAm','Prüfe die H-Saite (2. Saite). Für A-Moll gehört der Zeigefinger in den 1. Bund.','H-Saite im 1. Bund. Hör auf das C statt Cis.'],
    'Am-A':['amStattA','Prüfe die H-Saite (2. Saite). Für A-Dur greifst du sie im 2. Bund.','H-Saite im 2. Bund. Hör auf das Cis statt C.'],
    'E-Em':['eStattEm','Lass für E-Moll die G-Saite (3. Saite) leer klingen.','G-Saite leer spielen. Hör auf das G statt Gis.'],
    'Em-E':['emStattE','Prüfe die G-Saite (3. Saite). Für E-Dur greift der Zeigefinger im 1. Bund.','G-Saite im 1. Bund. Hör auf das Gis statt G.']
  };
  function rat(ziel,ist,versuch=1,fortgeschritten=false){
    if(name(ist)==='?')return ['unklar','Schlage die Saiten einmal ruhig an und lass sie eine Sekunde klingen.'];
    if(ist===ziel)return ['ok','Das passt. Löse den Griff und setz ihn noch einmal.'];
    if(name(ziel)==='?')return [ist,lernen[ist][0]];
    const paar=paare[ist+'-'+ziel];
    if(paar&&versuch<=1)return [paar[0],paar[fortgeschritten?2:1]];
    if(versuch>=3)return ['stimmen','Prüfe die Stimmung ohne Kapo. Spiel danach die Saiten einzeln und dann den ganzen Griff.'];
    return [ziel,lernen[ziel][versuch>1?1:0]];
  }
  return Object.freeze({analyse,name,kurs,griffe,rat,tipp:(...args)=>rat(...args)[1]});
})();
