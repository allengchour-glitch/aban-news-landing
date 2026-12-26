/* Der Live-Lehrer teilt einen Mikrofonstrom für Rhythmus und Akkorde.
   Gespeichert werden ausschliesslich Einstellungen und Übungsergebnisse. */
window.Livebegleiter=(()=>{
  'use strict';
  const schluessel=key=>window.Schueler?.key(key)||key;
  const K=schluessel('aban.livebegleiter.v1');
  const STUFEN=['Einstieg','Grundlagen','Fortgeschritten','Profi'];
  const KURSE=[['aban.gitarrenstudio.v1','KURS'],['aban.percussion.v1','PERCUSSION'],['aban.profi.v1','MEISTER']];
  let zustand={an:false,werte:[],stufe:-1};
  try{Object.assign(zustand,JSON.parse(localStorage.getItem(K)||'{}'))}catch(_){}
  if(!Array.isArray(zustand.werte))zustand.werte=[];
  const merken=()=>{try{localStorage.setItem(K,JSON.stringify({an:zustand.an,werte:zustand.werte.slice(-40),stufe:zustand.stufe}))}catch(_){}};

  /* Reine Rechnungen, ohne Browser testbar. */
  function tempo(){const m=/(\d{2,3})/.exec(document.getElementById('tempo')?.textContent||'');const b=m?+m[1]:0;return b>=30&&b<=200?b:0}
  const RASTER={8:'Achtel',12:'Triolen',16:'Sechzehntel'};
  // Beim freien Spielen kennen wir die Abstände, aber keine absolute Eins.
  // Ein Fünftel eines Felds, höchstens 35 ms, gilt als passend.
  function bewerten(zeiten,bpm,steps=8){
    if(!Number.isFinite(bpm)||bpm<30||bpm>200||![8,12,16].includes(steps)||zeiten.length<4)return null;
    const g=240/bpm/steps,grenze=Math.min(.035,g*.2);
    let gut=0,n=0,sum=0,kurz=0,lang=0;
    for(let i=1;i<zeiten.length;i++){
      const d=zeiten[i]-zeiten[i-1],k=Math.round(d/g);
      if(!Number.isFinite(d)||k<1||k>steps)continue;
      const f=d-k*g;n++;sum+=f/k;
      if(Math.abs(f)<=grenze+1e-9)gut++;
      if(f < -grenze/2)kurz++;
      if(f > grenze/2)lang++;
    }
    if(n<3)return null;
    const tendenz=n<5?0:kurz>=.75*n?-1:lang>=.75*n?1:0;
    return {prozent:Math.round(100*gut/n),neigung:Math.round(1000*sum/n),n,gut,tendenz};
  }
  function fortschritt(){
    let geuebt=0,hoechste=-1,besten=[];
    for(const [key,name] of KURSE){
      let d=null;try{d=JSON.parse(localStorage.getItem(schluessel(key)))}catch(_){}
      const kurs=window[name];if(!d||!Array.isArray(d.done))continue;
      for(const i of d.done){geuebt++;const lv=kurs?.[i]?.level;if(Number.isInteger(lv))hoechste=Math.max(hoechste,key==='aban.profi.v1'?3:lv)}
      for(const v of Object.values(d.best||{}))if(Number.isFinite(+v))besten.push(+v);
    }
    const schnitt=besten.length?Math.round(besten.reduce((a,b)=>a+b,0)/besten.length):null;
    return {geuebt,hoechste,schnitt};
  }
  // Einschätzung aus Fortschritt und Live-Timing. Ohne Daten bleibt sie offen.
  function einschaetzen(f,timing,griffe=null){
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
    if(timing!==null&&griffe!==null){
      gruende.push(griffe+' % Zielakkorde getroffen');
      if(griffe>=85)p++;else if(griffe<55)p--;
    }
    if(!gruende.length)return null;
    const stufe=Math.max(0,Math.min(3,p<=0?0:p<=2?1:p<=4?2:3));
    return {stufe,name:STUFEN[stufe],gruende};
  }
  function liveSchnitt(){const w=zustand.werte.slice(-12);return w.length>=1?Math.round(w.reduce((a,b)=>a+b,0)/w.length):null}

  /* Anzeige und Mikrofon. */
  let leiste,text,knopf,mic,anfordern,anfrage,ruhe,ablauf;
  let zeiten=[],bezug=null,letzte=-1,pausen=0,fehler='';
  const trainer=window.GriffTrainer;
  let lautsprecher=false,tonlief=false;
  function aufgabe(){
    const {bpm=tempo(),steps=8,titel,bar,pattern,pro}=window.Studio?.coachInfo?.()||{};
    return {bpm,steps,pro,id:JSON.stringify([titel,bar,pattern,bpm,steps,pro])};
  }
  function verwerfen(){
    clearTimeout(ruhe);zeiten=[];bezug=null;tonlief=false;
  }
  function rat(r,{steps,pro}){
    if(r.tendenz<0)return 'Abstände oft kurz. Lass mehr Platz.';
    if(r.tendenz>0)return 'Abstände oft lang. Hol früher aus.';
    if(r.prozent>=85)return pro&&r.n>=6?'Stabil. Übe mit Klick auf 2 und 4.':'Gleichmässige Abstände.';
    if(r.prozent<60)return 'Nimm das Tempo etwas zurück.';
    return steps===12?'Zähl «eins te le».':steps===16?'Zähl «eins e und a».':'Zähl «eins und zwei und».';
  }
  function zeigen(nachricht){
    if(!leiste)return;
    const e=einschaetzen(fortschritt(),liveSchnitt(),trainer?.sicherheit());
    const hinweis=pausen?'Pause während des Mikrofontests.':anfrage?'Mikrofon wird gestartet …':
      !mic?fehler||'Tippe zum Starten.':[trainer?.kurz(),nachricht].filter(Boolean).join(' ')||'Hört zu. Spiel mit.';
    // Eine kurze Historie sagt bei einer anspruchsvollen Lektion wenig aus.
    const pro=window.Studio?.coachInfo?.()?.pro;
    text.textContent=hinweis+(e&&!pro?' · '+e.name:'');
    leiste.dataset.an=mic?'ja':'nein';
    leiste.title=e?'Einschätzung · '+e.gruende.join(', '):'Live-Lehrer';
    if(e&&e.stufe!==zustand.stufe&&mic&&!trainer?.offen){
      const vorher=zustand.stufe;zustand.stufe=e.stufe;merken();
      const f=document.getElementById('fortgeschritten');
      if(!pro&&e.stufe>=2&&f&&f.getAttribute('aria-pressed')!=='true'&&vorher<2)text.textContent+=' · Grundlagen unter «Mehr» ausblendbar.';
    }
  }
  function treffer(){
    zeigen();
    clearTimeout(ablauf);ablauf=setTimeout(()=>zeigen(),9600);
  }
  function phraseFertig(){
    const a=aufgabe(),mitTon=tonlief&&!lautsprecher;
    const r=bezug?.id===a.id?bewerten(zeiten,a.bpm,a.steps):null;
    verwerfen();
    if(!r)return;
    zustand.werte=zustand.werte.slice(-39).concat(r.prozent);merken();
    // Aus dem Lautsprecher hört das Mikrofon Klick und Begleitung mit. Einmal pro Besuch darauf hinweisen.
    if(mitTon)lautsprecher=true;
    zeigen((mitTon?'Nimm Kopfhörer, sonst zählt der Klick mit. ':'')+RASTER[a.steps]+' · '+r.gut+'/'+r.n+' Abstände im Raster. '+rat(r,a));
  }
  function freigeben(m){
    if(!m)return;
    clearInterval(m.takt);
    m.s?.getTracks().forEach(x=>x.stop());
    if(m.ctx&&m.ctx.state!=='closed')m.ctx.close().catch(()=>{});
  }
  async function starten(einmal=false){
    if(document.getElementById('stuecke')?.open||document.getElementById('studien')?.open)return;
    if(mic||anfrage)return;
    if(pausen){trainer?.mikro('Beende zuerst den anderen Mikrofontest.');return}
    const lauf=anfrage={einmal};
    fehler='';knopfZeigen();
    try{
      const ctx=lauf.ctx=new (window.AudioContext||window.webkitAudioContext)();
      if(ctx.state==='suspended')ctx.resume().catch(()=>{});
      const s=lauf.s=await anfordern({audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false}});
      if(anfrage!==lauf||document.hidden){freigeben(lauf);if(anfrage===lauf)stoppen(true);return}
      const quelle=ctx.createMediaStreamSource(s),an=ctx.createAnalyser();
      const sr=ctx.sampleRate;
      // 20 ms Vorlauf für die Flanke und Reserve für verspätete Abfragen,
      // auch bei hoher Abtastrate und aufwendiger 3D-Ansicht.
      an.fftSize=Math.min(32768,2**Math.ceil(Math.log2(sr*.075)));quelle.connect(an);
      lauf.ab=ctx.currentTime;
      const hoeren=trainer?.eingang(ctx,quelle,treffer),buf=new Float32Array(an.fftSize);
      let boden=0.01;
      const ende=()=>{if(mic===lauf)stoppen(false,'Mikrofon getrennt. Starte es erneut.')};
      s.getAudioTracks().forEach(t=>t.addEventListener('ended',ende,{once:true}));
      // Der Anschlag wird auf das Sample genau zurückgerechnet; verspätete Abfragen verschieben ihn nicht.
      lauf.takt=setInterval(()=>{
        const ende=ctx.currentTime;an.getFloatTimeDomainData(buf);
        hoeren?.(buf);
        if(lauf.einmal||trainer?.offen||trainer?.ausgabe||document.body.dataset.lehrer==='talk'||window.speechSynthesis?.speaking){
          lauf.ab=ende;
          if(zeiten.length)verwerfen();
          return;
        }
        let q=0;for(const v of buf)q+=v*v;const rms=Math.sqrt(q/buf.length);
        const schwelle=Math.max(0.05,boden*4),B=Math.round(sr*0.005),spitzen=[];
        for(let j=0;j+B<=buf.length;j+=B){let m=0;for(let k=j;k<j+B;k++)m=Math.max(m,Math.abs(buf[k]));spitzen.push(m)}
        // Ein Anschlag ist ein Sprung: lauter als die Schwelle und dreimal lauter als die 20 ms davor. Ausklingen zählt nicht.
        for(let j=4;j<spitzen.length;j++){
          if(spitzen[j]<schwelle||spitzen[j]<3*Math.max(spitzen[j-1],spitzen[j-2],spitzen[j-3],spitzen[j-4]))continue;
          let i=j*B;while(i<j*B+B&&Math.abs(buf[i])<schwelle)i++;
          const t=ende-(buf.length-i)/sr;
          if(t<lauf.ab||t-letzte<.072)continue;
          const a=aufgabe();
          if(bezug&&bezug.id!==a.id)verwerfen();
          bezug=a;letzte=t;tonlief=tonlief||!!window.Studio?.stand?.()?.action;zeiten.push(t);clearTimeout(ruhe);
          if(zeiten.length>=12)phraseFertig();
          // Auch bei langsamem Üben ein ganzes Viertel abwarten.
          else ruhe=setTimeout(phraseFertig,Math.max(1500,1.15*60000/(a.bpm||60)));
        }
        boden=boden*0.98+Math.min(rms,schwelle)*0.02;
      },15);
      mic=lauf;anfrage=null;
      if(!einmal){zustand.an=true;merken()}
      knopfZeigen();zeigen();
    }catch(err){
      if(anfrage!==lauf)return;
      stoppen(false,err.name==='NotAllowedError'?'Erlaube in den Website-Einstellungen das Mikrofon und versuch es erneut.':'Kein Mikrofon verfügbar. Prüfe die Verbindung und versuch es erneut.');
    }
  }
  function stoppen(behalten=false,nachricht=''){
    const lauf=mic||anfrage;
    mic=anfrage=null;freigeben(lauf);
    verwerfen();clearTimeout(ablauf);letzte=-1;
    if(!behalten){zustand.an=false;merken()}
    fehler=lauf?.einmal?'':nachricht;knopfZeigen(nachricht);zeigen();
  }
  function knopfZeigen(hinweis=fehler){
    if(knopf){
      knopf.setAttribute('aria-pressed',String(!!zustand.an));
      knopf.textContent=anfrage?'Anfrage abbrechen':zustand.an?'Live-Lehrer ausschalten':'Live-Lehrer dauerhaft starten';
    }
    if(leiste)leiste.hidden=!zustand.an&&!fehler;
    trainer?.mikro(hinweis);
  }
  function bauen(){
    const liste=document.querySelector('#mehr .mehrListe');
    if(liste&&!document.getElementById('liveImmer')){
      knopf=document.createElement('button');knopf.id='liveImmer';knopf.className='text';
      knopf.onclick=()=>{if(zustand.an||anfrage)stoppen();else starten()};
      liste.prepend(knopf);
    }
    leiste=document.createElement('div');leiste.id='liveLeiste';
    leiste.innerHTML='<button type="button"><i aria-hidden="true"></i><span aria-live="polite"></span></button><button type="button" aria-label="Live-Lehrer ausschalten">×</button>';
    text=leiste.querySelector('span');
    leiste.firstChild.onclick=()=>{if(!mic)starten();else trainer?.anzeigen()};
    leiste.lastChild.onclick=()=>stoppen();
    document.body.append(leiste);
    // Während eines anderen Mikrofontests auch bei überlappenden Anfragen
    // oder verweigerter Freigabe höchstens einmal wieder einschalten.
    const md=navigator.mediaDevices;
    if(md?.getUserMedia){
      anfordern=md.getUserMedia.bind(md);
      const fertig=()=>{if(--pausen===0){if(zustand.an&&!document.hidden)starten();else zeigen()}};
      md.getUserMedia=async c=>{
        if(!c?.audio)return anfordern(c);
        pausen++;if(mic||anfrage)stoppen(true);
        try{
          const s=await anfordern(c);
          const warten=setInterval(()=>{
            if(s.getAudioTracks().every(t=>t.readyState==='ended')){clearInterval(warten);fertig()}
          },400);
          return s;
        }catch(err){fertig();throw err}
      };
    }
    function fortsetzen(){
      if(!zustand.an||trainer?.offen||document.hidden)return;
      navigator.permissions?.query({name:'microphone'}).then(p=>{
        if(p.state==='granted'&&zustand.an&&!document.hidden&&!trainer?.offen)starten();
      }).catch(()=>{});
    }
    document.addEventListener('visibilitychange',()=>{if(document.hidden)stoppen(true);else fortsetzen()});
    window.addEventListener('pagehide',()=>stoppen(true));
    knopfZeigen();zeigen();
    const params=new URL(location.href).searchParams;
    const stuecke=document.getElementById('stuecke');
    stuecke?.addEventListener('close',fortsetzen);
    document.addEventListener('close',e=>{if(e.target.id==='studien')fortsetzen()},true);
    if(params.get('studien')!=='1'&&!params.has('akkord')&&!params.has('live')&&!stuecke?.open)fortsetzen();
  }
  if(typeof document!=='undefined'){
    if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',bauen);else bauen();
  }
  return Object.freeze({bewerten,einschaetzen,fortschritt,starten,stoppen,stufen:STUFEN,
    aktualisieren(){if(mic){mic.ab=mic.ctx.currentTime;verwerfen();zeigen()}},
    get an(){return zustand.an},get dauerhaft(){return !!zustand.an},
    get wartet(){return !!anfrage},get hoert(){return !!mic}});
})();
