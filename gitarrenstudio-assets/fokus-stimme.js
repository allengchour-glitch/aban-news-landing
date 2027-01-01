/* Daniels Ansagen in der Einzelstunde. Vorhandene Aufnahmen zuerst.
   Freie Sätze gehen nur an eine auf dem Gerät installierte deutsche Stimme. */
window.FokusStimme=(()=>{
  'use strict';
  const themen={
    willkommen:'hallo',vormachen:'vorspiel',du:'nachspiel3',fertig:'pause',
    anschlag:'nachspiel2',rhythmus:'rhythmus1'
  };
  // Wortlaut der bereits ausgelieferten Dateien griffstimme.js und lob.js.
  const griffe={
    Em:'Bei E-Moll bleibt die G-Saite frei. Zupf sie einzeln.',
    Am:'Für A-Moll greif die H-Saite mit dem Zeigefinger im ersten Bund.',
    G:'Für G-Dur greif die tiefe E-Saite im dritten Bund.',
    D:'Für D-Dur setz den Ringfinger auf die H-Saite im dritten Bund.',
    A:'Für A-Dur greif die D-, G- und H-Saite im zweiten Bund.',
    E:'Für E-Dur greif die G-Saite mit dem Zeigefinger im ersten Bund.',
    C:'Bei C-Dur liegt der Ringfinger auf der A-Saite im dritten Bund.',
    aStattAm:'Das klang nach A-Dur. Für A-Moll greif die H-Saite im ersten Bund.',
    amStattA:'Das klang nach A-Moll. Für A-Dur greif die H-Saite im zweiten Bund.',
    eStattEm:'Das klang nach E-Dur. Für E-Moll lass die G-Saite frei.',
    emStattE:'Das klang nach E-Moll. Für E-Dur greif die G-Saite im ersten Bund.',
    ok:'Das passt. Lass den Akkord ausklingen.',
    langsam:'Nimm dir Zeit. Zupf die Saiten einzeln, dann spiel sie zusammen.',
    wechsel:'Gut gespielt. Jetzt probier den nächsten Griff.',
    stimmen:'Prüf kurz die Stimmung deiner Gitarre.',
    unklar:'Ich bin mir noch unsicher. Spiel den Akkord einmal und lass ihn klingen.',
    raum:'Nimm Kopfhörer, damit ich nur deine Gitarre höre.'
  };
  const lob='Das sitzt schon gut. Spiel noch eine Runde und achte auf die Pausen.';
  function satz(thema){
    const id=Object.hasOwn(themen,thema)?themen[thema]:thema;
    if(id==='lob'&&window.LOB?.[1])return lob;
    if(Object.hasOwn(griffe,id)&&window.GriffStimme?.[id])return griffe[id];
    return window.DanielAnsagen?.[id]?.text||null;
  }
  function aufnahmen(){
    const bank=new Map();
    for(const clip of [...Object.values(window.DanielAnsagen||{}),...Object.values(window.StueckStimme||{})]){
      if(clip.text&&clip.audio)bank.set(clip.text,clip);
    }
    for(const [id,text] of Object.entries(griffe)){
      if(window.GriffStimme?.[id])bank.set(text,{audio:window.GriffStimme[id]});
    }
    if(window.LOB?.[1])bank.set(lob,{audio:window.LOB[1]});
    return bank;
  }
  function abschnitte(text,bank){
    const zeilen=[];
    let rest=String(text||'').replace(/\s+/g,' ').trim();
    while(rest){
      // Mehrteilige Aufnahmen mitsamt ihrem Originalwortlaut zusammenhalten.
      const treffer=Array.from(bank.keys()).find(s=>rest===s||rest.startsWith(s+' '));
      let teil=treffer||rest;
      if(!treffer){
        const satzende=/^.*?(?:[^0-9]\.|[!?])(?=\s)/.exec(rest);
        if(satzende)teil=satzende[0];
        if(teil.length>96){
          const platz=teil.lastIndexOf(' ',96);
          teil=teil.slice(0,platz>0?platz:96);
        }
      }
      zeilen.push(teil);
      rest=rest.slice(teil.length).trimStart();
    }
    return zeilen;
  }
  function heimstimme(){
    const stimmen=window.speechSynthesis?.getVoices?.().filter(v=>
      v.localService&&/^de([-_]|$)/i.test(v.lang))||[];
    return stimmen.find(v=>/\b(markus|hans|stefan|steffen|conrad|peter|martin|yannick|thomas|daniel|paul|andreas|male|männlich)\b/i.test(v.name))||stimmen[0];
  }
  function lesetext(text){
    return text.replace(/\b([A-G])m\b/g,'$1-Moll').replace(/\bBPM\b/gi,'Schläge pro Minute')
      .replace(/\b(bei|mit|von) (\d+) Schläge pro Minute/gi,'$1 $2 Schlägen pro Minute')
      .replace(/\b(\d+)\s*ms\b/g,'$1 Millisekunden').replace(/↓/g,' Abschlag ').replace(/↑/g,' Aufschlag ');
  }
  const ruhe=Object.freeze({jaw:0,wide:0,round:0,closed:0,fv:0,tongue:0,stress:0});
  // Bei Text ohne Zeitmarken dient nur die ungefähre Position im Wort als Hinweis.
  function laut(c,kraft){
    const zu=/[bmp]/i.test(c);
    return {jaw:zu?0:kraft,wide:/[eiy]/i.test(c)?kraft:0,round:/[ouöü]/i.test(c)?kraft:0,
      closed:zu?.8:0,fv:/[fvw]/i.test(c)?kraft:0,tongue:/[ldt]/i.test(c)?kraft*.6:0,stress:kraft*.65};
  }
  function create(ac,callback=()=>{}){
    let aktuell=null,modus='Untertitel',pose=null;
    const lippen=()=>pose?pose():ruhe;
    const puffer=new Map();
    // Manche Browser liefern beim ersten Abfragen noch keine Stimmen.
    try{window.speechSynthesis?.getVoices?.()}catch{}
    // Auf iOS schon beim Antippen entsperren, vor dem ersten asynchronen Schritt.
    function wecken(){
      try{if(ac&&ac.state!=='running')ac.resume()?.catch(()=>{})}catch{}
    }
    function stopp(){
      const alt=aktuell;
      aktuell=null;
      alt?.beenden?.();
    }
    async function lade(clip){
      if(puffer.has(clip.audio))return puffer.get(clip.audio);
      const daten=Uint8Array.from(atob(clip.audio.split(',').pop()),c=>c.charCodeAt(0));
      const buf=await ac.decodeAudioData(daten.buffer);
      if(puffer.size>=6)puffer.delete(puffer.keys().next().value);
      puffer.set(clip.audio,buf);
      return buf;
    }
    function sageTeil(lauf,text,clip,stil){
      return new Promise(resolve=>{
        let frist,quelle,rede,aktiv=true;
        const gueltig=()=>aktiv&&aktuell===lauf;
        function aufraeumen(){
          clearTimeout(frist);
          pose=null;
          if(quelle){
            quelle.onended=null;
            try{quelle.stop()}catch{}
            quelle.disconnect();quelle=null;
          }
          if(rede){
            rede.onend=rede.onstart=rede.onboundary=rede.onerror=null;
            rede=null;
            try{window.speechSynthesis.cancel()}catch{}
          }
        }
        function fertig(){
          if(!aktiv)return;
          aktiv=false;
          aufraeumen();
          lauf.beenden=null;
          resolve();
        }
        lauf.beenden=fertig;
        function melde(wie){
          modus=wie;
          try{callback(text,wie)}catch{fertig()}
        }
        function lesen(){
          if(!gueltig())return;
          aufraeumen();
          frist=setTimeout(fertig,Math.max(1350,350+text.length*61));
          melde('Untertitel');
        }
        function sprechen(){
          if(!gueltig())return;
          aufraeumen();
          try{
            const stimme=heimstimme();
            if(!stimme||!window.SpeechSynthesisUtterance){lesen();return}
            const worte=lesetext(text);
            rede=new window.SpeechSynthesisUtterance(worte);
            rede.voice=stimme;
            rede.lang=stimme.lang;
            const freude=stil==='lob'||stil==='freude';
            rede.rate=freude?1.03:stil==='langsam'?.83:stil==='korrektur'?.9:.96;
            rede.pitch=freude?1.06:text.endsWith('?')?1.02:.96;
            let anfang=null,basis=0;
            rede.onstart=()=>{
              if(!gueltig())return;
              clearTimeout(frist);
              frist=setTimeout(fertig,Math.max(4500,worte.length*135+2400));
              anfang=performance.now();
              // Nur eine Annäherung. Browser liefern keine einzelnen Laute.
              pose=()=>{
                const pos=basis+(performance.now()-anfang)*.014*rede.rate;
                const buchstabe=worte[Math.floor(pos)]||' ';
                return laut(buchstabe,/[aeiouäöü]/i.test(buchstabe)?.67:/[a-z]/i.test(buchstabe)?.24:0);
              };
              melde('Stimme');
            };
            rede.onboundary=e=>{
              if(e.name==='word'&&Number.isFinite(e.charIndex)){
                basis=e.charIndex;anfang=performance.now();
              }
            };
            rede.onerror=lesen;
            rede.onend=()=>{rede=null;if(anfang===null)lesen();else fertig()};
            frist=setTimeout(lesen,2200);
            window.speechSynthesis.speak(rede);
          }catch{lesen()}
        }
        async function abspielen(){
          if(!ac||!clip){sprechen();return}
          const schritt={};
          lauf.laden=schritt;
          frist=setTimeout(()=>{lauf.laden=null;sprechen()},1750);
          try{
            const buf=await lade(clip);
            if(!gueltig()||lauf.laden!==schritt)return;
            clearTimeout(frist);
            if(ac.state!=='running'){sprechen();return}
            const kanal=buf.getChannelData(0);
            quelle=ac.createBufferSource();
            quelle.buffer=buf;
            quelle.connect(ac.destination);
            const ab=ac.currentTime;
            pose=()=>{
              const t=Math.max(0,ac.currentTime-ab-(ac.outputLatency||0));
              if(clip.lip&&window.Lehrerlippen?.pose){
                const wert=window.Lehrerlippen.pose(clip.lip,t);
                return {...ruhe,...wert,stress:wert.accent||0};
              }
              // Ältere Griffansagen besitzen keine Lippenkurve. Die Hüllkurve
              // des aktuellen Sprachsignals liefert dafür die Kieferöffnung.
              const i=Math.floor(t*buf.sampleRate),ende=Math.min(i+Math.ceil(.024*buf.sampleRate),kanal.length);
              let summe=0;
              for(let j=i;j<ende;j+=4)summe+=kanal[j]*kanal[j];
              const pegel=Math.min(1,Math.sqrt(summe/Math.max(1,(ende-i)/4))*5);
              return pegel>.025?laut(text[Math.floor(t*text.length/buf.duration)]||' ',pegel):ruhe;
            };
            quelle.onended=fertig;
            frist=setTimeout(fertig,buf.duration*1000+1250);
            quelle.start(ab);
            melde('Stimme');
          }catch{if(lauf.laden===schritt)sprechen()}
        }
        abspielen();
      });
    }
    async function sag(text,stil='erklaeren'){
      stopp();
      wecken();
      const lauf=aktuell={},bank=aufnahmen();
      try{
        for(const teil of abschnitte(text,bank)){
          if(aktuell!==lauf)break;
          await sageTeil(lauf,teil,bank.get(teil),stil);
        }
      }finally{if(aktuell===lauf)aktuell=null}
    }
    return Object.freeze({sag,stopp,lippen,mund:()=>lippen().jaw,
      get spricht(){return !!aktuell},get modus(){return modus}});
  }
  return Object.freeze({create,satz});
})();
