/* Die Lage des Griffs kommt aus der Akkorderkennung. Nur die Reihenfolge
   der Grundtöne und die Lautstärke werden hier am Anschlag gemessen. */
window.Anschlag=(()=>{
  'use strict';
  const leer=[40,45,50,55,59,64];
  const neutral=Object.freeze({auf:null,pegel:.9});
  function analyse(daten,rate,k){
    if(!daten||!Number.isFinite(rate)||rate<8000||rate>192000||
        !(daten.length>=rate*.16))return neutral;
    // Für die sechs Grundtöne reichen etwa 8 kHz. Die Zeitangaben
    // beziehen sich immer auf den ersten Abtastwert der Aufnahme.
    const sprung=Math.max(1,Math.floor(rate/8000)),hz=rate/sprung;
    const n=Math.floor(Math.min(daten.length/sprung,.19*hz)),x=new Float32Array(n);
    let summe=0;
    for(let i=0;i<n;i++){
      let v=0;
      for(let j=0;j<sprung;j++)v+=daten[i*sprung+j];
      x[i]=v/sprung;
      summe+=x[i]*x[i];
    }
    if(!Number.isFinite(summe)||summe<n*1e-7)return neutral;
    const pegel=Math.min(1.16,Math.max(.4,.92*(Math.sqrt(summe/n)/.12)**.33));
    const unklar={auf:null,pegel};
    if(k?.art!=='griff'||typeof k.tab!=='string'||!/^[x0-9]{6}$/.test(k.tab))return unklar;
    const toene=[...k.tab].flatMap((bund,i)=>bund==='x'?[]:[leer[i]+Number(bund)]);
    if(toene.length<3)return unklar;

    // Gleitende Hann-Fenster. Pro Saite zählt der Anstieg gegenüber
    // ihrer eigenen Spitze, damit die lauteste Saite nicht immer führt.
    const halb=Math.round(.020*hz),schritt=Math.round(.003*hz);
    const hann=Float32Array.from({length:2*halb},(_,i)=>.5-.5*Math.cos(Math.PI*i/halb));
    let gemeinsam=0,tragend=0,anteil=0;
    const zeiten=toene.map(midi=>{
      const f=2*Math.cos(2*Math.PI*440*2**((midi-69)/12)/hz);
      const kurve=[];
      for(let t=0;t+halb<=n;t+=schritt){
        let p=0,q=0;
        for(let i=Math.max(0,t-halb);i<t+halb;i++){
          const z=x[i]*hann[i-t+halb]+f*p-q;
          q=p;p=z;
        }
        kurve.push(p*p+q*q-f*p*q);
      }
      // Erst nach dem Anschlagsgeräusch prüfen, ob mehrere Grundtöne
      // zusammen tragen. Rauschen allein kann auch kurze Spitzen haben.
      const max=Math.max(...kurve),skala=summe/n*halb*halb;
      const ausklang=kurve.slice(Math.round(.08*hz/schritt));
      const energie=ausklang.reduce((a,b)=>a+b,0)/(ausklang.length*skala);
      anteil+=energie;
      if(energie>.009)tragend++;
      if(max<.005*skala)return null;
      if(kurve.slice(0,7).some(v=>v>.15*max))gemeinsam++;
      const j=kurve.findIndex((y,i)=>y>.30*max&&kurve[i+1]>.30*max&&kurve[i+2]>.30*max);
      return j<0?null:j*schritt/hz;
    });
    // Bei gleichzeitig gezupften Saiten, undeutlicher Flanke oder
    // widersprüchlicher Richtung keine Schlagrichtung vorgeben.
    if(gemeinsam>=3||tragend<3||anteil<.11)return unklar;
    let ab=0,auf=0;
    for(let i=0;i<zeiten.length;i++)for(let j=i+1;j<zeiten.length;j++){
      if(zeiten[i]==null||zeiten[j]==null)continue;
      const d=(zeiten[j]-zeiten[i])/(j-i);
      if(d>.0045)ab++;
      if(d<-.0045)auf++;
    }
    const aktiv=zeiten.filter(t=>t!=null);
    if(aktiv.length<3||Math.max(...aktiv)-Math.min(...aktiv)<.018||
       Math.max(ab,auf)<.72*aktiv.length*(aktiv.length-1)/2)return unklar;
    return {auf:auf>ab,pegel};
  }
  return Object.freeze({analyse});
})();
