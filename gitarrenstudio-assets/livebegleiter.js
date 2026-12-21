/* Live-Lehrer: hört dauerhaft zu, auch wenn du andere Knöpfe klickst,
   misst nur Zeitpunkte von Anschlägen und schätzt daraus und aus deinem
   Fortschritt dein Können. Alles bleibt im Browser, keine Aufnahme. */
window.Livebegleiter=(()=>{
  'use strict';
  const K='aban.livebegleiter.v1';
  const STUFEN=['Einstieg','Grundlagen','Fortgeschritten','Profi'];
  const KURSE=[['aban.gitarrenstudio.v1','KURS'],['aban.percussion.v1','PERCUSSION'],['aban.profi.v1','MEISTER']];
  let zustand={an:false,werte:[],stufe:-1};
  try{Object.assign(zustand,JSON.parse(localStorage.getItem(K)||'{}'))}catch(_){}
  if(!Array.isArray(zustand.werte))zustand.werte=[];
  const merken=()=>{try{localStorage.setItem(K,JSON.stringify({an:zustand.an,werte:zustand.werte.slice(-40),stufe:zustand.stufe}))}catch(_){}};

  /* Reine Rechnungen, ohne Browser testbar. */
  function tempo(){const m=/(\d{2,3})/.exec(document.getElementById('tempo')?.textContent||'');const b=m?+m[1]:0;return b>=30&&b<=200?b:0}
  // Abstände zweier Anschläge gegen das Achtelraster: Anteil innerhalb von 35 ms und Neigung (eilen/schleppen).
  function bewerten(zeiten,bpm){
    if(!bpm||zeiten.length<4)return null;
    const g=60/bpm/2;let gut=0,n=0,sum=0;
    for(let i=1;i<zeiten.length;i++){
      const d=zeiten[i]-zeiten[i-1],k=Math.round(d/g);
      if(k<1||k>8)continue;
      const f=d-k*g;n++;sum+=f/k;if(Math.abs(f)<=0.035)gut++;
    }
    if(n<3)return null;
    return {prozent:Math.round(100*gut/n),neigung:Math.round(1000*sum/n),n};
  }
  function fortschritt(){
    let geuebt=0,hoechste=-1,besten=[];
    for(const [key,name] of KURSE){
      let d=null;try{d=JSON.parse(localStorage.getItem(key))}catch(_){}
      const kurs=window[name];if(!d||!Array.isArray(d.done))continue;
      for(const i of d.done){geuebt++;const lv=kurs?.[i]?.level;if(Number.isInteger(lv))hoechste=Math.max(hoechste,key==='aban.profi.v1'?3:lv)}
      for(const v of Object.values(d.best||{}))if(Number.isFinite(+v))besten.push(+v);
    }
    const schnitt=besten.length?Math.round(besten.reduce((a,b)=>a+b,0)/besten.length):null;
    return {geuebt,hoechste,schnitt};
  }
  // Einschätzung aus Fortschritt und Live-Timing. Ohne Daten bleibt sie offen.
  function einschaetzen(f,timing){
    let p=0,gruende=[];
    if(f.geuebt>=3){p+=1;gruende.push(f.geuebt+' Lektionen geübt')}
    if(f.geuebt>=12)p+=1;
    if(f.hoechste>=2){p+=1;gruende.push('schwierigere Stufen geschafft')}
    if(f.hoechste>=3)p+=1;
    if(f.schnitt!==null&&f.schnitt>=90){p+=1;gruende.push('Takt-Tests im Schnitt '+f.schnitt+' %')}
    if(timing!==null){
      gruende.push('live '+timing+' % im Raster');
      if(timing>=85)p+=1;else if(timing<55)p-=1;
    }
    if(!gruende.length)return null;
    const stufe=Math.max(0,Math.min(3,p<=0?0:p<=2?1:p<=4?2:3));
    return {stufe,name:STUFEN[stufe],gruende};
  }
  function liveSchnitt(){const w=zustand.werte.slice(-12);return w.length>=1?Math.round(w.reduce((a,b)=>a+b,0)/w.length):null}

  /* Anzeige und Mikrofon. */
  let eigen=false,leiste=null,text=null,knopf=null,mic=null,pausiert=false,zeiten=[],letzte=0,ruhe=null;
  function rat(r){
    if(r.prozent>=85)return 'Sehr ruhig im Takt.';
    if(r.neigung<=-20)return 'Du eilst leicht. Warte auf den Klick.';
    if(r.neigung>=20)return 'Du schleppst leicht. Hol früher aus.';
    return r.prozent>=60?'Gut. Halte die Achtel gleichmässig.':'Nimm das Tempo etwas zurück.';
  }
  function zeigen(nachricht){
    if(!leiste)return;
    const e=einschaetzen(fortschritt(),liveSchnitt());
    text.textContent=(pausiert?'Pause, ein anderer Test nutzt das Mikrofon. ':nachricht||(mic?'Hört zu. Spiel mit.':'Tippe, um das Mikrofon zu starten.'))+(e?' · Stufe: '+e.name:' · Stufe: noch offen');
    leiste.title=e?'Daniel schätzt dich ein: '+e.name+' ('+e.gruende.join(', ')+')':'';
    if(e&&e.stufe!==zustand.stufe){
      const vorher=zustand.stufe;zustand.stufe=e.stufe;merken();
      if(vorher>=0&&mic)window.FragDaniel?.vorlesen('Ich höre, du bist jetzt auf der Stufe '+e.name+'.',true);
      const f=document.getElementById('fortgeschritten');
      if(e.stufe>=2&&f&&f.getAttribute('aria-pressed')!=='true'&&vorher<2)text.textContent+=' · Tipp: Grundlagen unter «Mehr» ausblenden.';
    }
  }
  function phraseFertig(){
    const r=bewerten(zeiten,tempo());zeiten=[];
    if(!r)return;
    zustand.werte.push(r.prozent);merken();
    zeigen(r.prozent+' % im Raster ('+r.n+' Abstände). '+rat(r));
  }
  async function starten(){
    if(mic||pausiert)return;
    try{
      eigen=true;let s;try{s=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false}})}finally{eigen=false}
      const ctx=new (window.AudioContext||window.webkitAudioContext)();
      const an=ctx.createAnalyser();an.fftSize=2048;ctx.createMediaStreamSource(s).connect(an);
      const buf=new Float32Array(an.fftSize),sr=ctx.sampleRate;let boden=0.01;
      // Der Anschlag wird auf das Sample genau zurückgerechnet; verspätete Abfragen verschieben ihn nicht.
      const takt=setInterval(()=>{
        const ende=ctx.currentTime;an.getFloatTimeDomainData(buf);
        let q=0;for(const v of buf)q+=v*v;const rms=Math.sqrt(q/buf.length);
        const schwelle=Math.max(0.05,boden*4),B=Math.round(sr*0.005),spitzen=[];
        for(let j=0;j+B<=buf.length;j+=B){let m=0;for(let k=j;k<j+B;k++)m=Math.max(m,Math.abs(buf[k]));spitzen.push(m)}
        // Ein Anschlag ist ein Sprung: lauter als die Schwelle und dreimal lauter als die 20 ms davor. Ausklingen zählt nicht.
        for(let j=4;j<spitzen.length;j++){
          if(spitzen[j]<schwelle||spitzen[j]<3*Math.max(spitzen[j-1],spitzen[j-2],spitzen[j-3],spitzen[j-4]))continue;
          let i=j*B;while(i<j*B+B&&Math.abs(buf[i])<schwelle)i++;
          const t=ende-(buf.length-i)/sr;
          if(t-letzte<0.09)continue;
          letzte=t;zeiten.push(t);clearTimeout(ruhe);ruhe=setTimeout(phraseFertig,1500);if(zeiten.length>=12)phraseFertig();
        }
        boden=boden*0.98+Math.min(rms,schwelle)*0.02;
      },15);
      mic={s,ctx,takt};zustand.an=true;merken();knopfZeigen();zeigen();
    }catch(_){zeigen('Kein Mikrofon erlaubt. Live-Lehrer bleibt aus.');zustand.an=false;merken();knopfZeigen()}
  }
  function stoppen(behalten){
    if(mic){clearInterval(mic.takt);mic.s.getTracks().forEach(x=>x.stop());mic.ctx.close().catch(()=>{});mic=null}
    clearTimeout(ruhe);zeiten=[];
    if(!behalten){zustand.an=false;merken()}
    knopfZeigen();zeigen();
  }
  function knopfZeigen(){
    if(knopf){knopf.setAttribute('aria-pressed',String(zustand.an));knopf.textContent=zustand.an?'Live-Lehrer: aus':'Live-Lehrer: immer zuhören'}
    if(leiste)leiste.hidden=!zustand.an;
  }
  function bauen(){
    const liste=document.querySelector('#mehr .mehrListe');
    if(liste&&!document.getElementById('liveImmer')){
      knopf=document.createElement('button');knopf.id='liveImmer';knopf.className='text';
      knopf.onclick=()=>{if(zustand.an)stoppen();else{zustand.an=true;merken();knopfZeigen();starten()}};
      liste.prepend(knopf);
    }
    leiste=document.createElement('button');leiste.type='button';leiste.id='liveLeiste';
    leiste.setAttribute('aria-live','polite');
    leiste.innerHTML='<i aria-hidden="true"></i><span></span>';
    text=leiste.querySelector('span');
    leiste.onclick=()=>{if(!mic)starten()};
    document.body.append(leiste);
    // Andere Mikrofon-Tests haben Vorrang: der Live-Lehrer pausiert, bis deren Mikrofon wieder aus ist.
    const md=navigator.mediaDevices;
    if(md&&md.getUserMedia&&!md.__live){
      const orig=md.getUserMedia.bind(md);md.__live=true;
      md.getUserMedia=async c=>{
        if(eigen)return orig(c);
        if(mic){pausiert=true;stoppen(true)}
        const s=await orig(c);
        const warten=setInterval(()=>{
          if(s.getTracks().every(t=>t.readyState==='ended')){clearInterval(warten);if(pausiert){pausiert=false;if(zustand.an)starten();else zeigen()}}
        },500);
        return s;
      };
    }
    knopfZeigen();zeigen();
    if(zustand.an)navigator.permissions?.query({name:'microphone'}).then(p=>{if(p.state==='granted')starten()}).catch(()=>{});
  }
  if(typeof document!=='undefined'){
    if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',bauen);else bauen();
  }
  return Object.freeze({bewerten,einschaetzen,fortschritt,starten,stoppen,stufen:STUFEN,get an(){return zustand.an},get hoert(){return !!mic}});
})();
