/* Daniels Ansagen in der Einzelstunde. Vorhandene Piper-Sprachclips zuerst.
   Freie Sätze gehen nur an eine auf dem Gerät installierte Stimme. */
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
  // Zeitmarken in Sekunden im jeweiligen Original. So bleiben kurze Antworten
  // in Daniels Stimme, auch ohne installierte deutsche Sprachsynthese.
  function kurzclips(){
    const d=window.DanielAnsagen,g=window.GriffStimme;
    return {
      ...emAnsagen,
      emFrei:{text:'Bei E-Moll bleibt die G-Saite frei.',audio:g?.Em,bis:1.96},
      loesen:{text:'Lös den Griff kurz und setz ihn noch einmal neu auf.',audio:g?.nochmal},
      einsatz:{...d?.nachspiel3,text:'Dein Einsatz.',bis:.86},
      jetztDu:{...d?.nachspiel,text:'Jetzt du.',bis:.605},
      zaehle:{...d?.nachspiel2,text:'Ich zähle ein.',von:1.63,bis:2.535},
      hoerZu:{...d?.vorspiel,text:'Hör erst mal zu.',bis:.998},
      nochEinmal:{...d?.nochmal,text:'Noch einmal.',von:1.11},
      passt:{text:'Das passt.',audio:g?.ok,bis:.674},
      gut:{text:'Gut gespielt.',audio:g?.wechsel,bis:.83},
      sitzt:{text:'Das sitzt schon gut.',audio:window.LOB?.[1],von:.04,bis:1.02,lipId:37},
      genau:{text:'Das war genau im Takt.',audio:window.LOB?.[0],von:.05,bis:1.49,lipId:36}
    };
  }
  function satz(thema){
    const id=Object.hasOwn(themen,thema)?themen[thema]:thema;
    if(id==='lob')return lob;
    if(Object.hasOwn(griffe,id))return griffe[id];
    return kurzclips()[id]?.text||window.DanielAnsagen?.[id]?.text||null;
  }
  function aufnahmen(){
    const bank=new Map();
    for(const clip of [...Object.values(window.DanielAnsagen||{}),...Object.values(window.StueckStimme||{}),...(window.FokusKursstimme||[])]){
      if(clip.text&&clip.audio)bank.set(clip.text,clip);
    }
    for(const [id,text] of Object.entries(griffe)){
      if(window.GriffStimme?.[id])bank.set(text,{audio:window.GriffStimme[id]});
    }
    if(window.LOB?.[1])bank.set(lob,{audio:window.LOB[1],lipId:37});
    for(const clip of Object.values(kurzclips()))if(clip.audio)bank.set(clip.text,clip);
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
  const kennung=v=>v.voiceURI||v.lang+'|'+v.name;
  function lokal(){
    try{
      return window.speechSynthesis?.getVoices?.().filter(v=>
        v.localService&&/^de([-_]|$)/i.test(v.lang))||[];
    }catch{return []}
  }
  function stimmen(){
    return lokal().map(v=>({id:kennung(v),name:v.name,lang:v.lang}));
  }
  function heimstimme(){
    const mann=/\b(markus|hans|stefan|steffen|conrad|peter|martin|yannick|thomas|daniel|paul|andreas|male|männlich)\b/i;
    const wert=v=>(mann.test(v.name)?4:0)
      +(/premium|enhanced|natural|erweitert|neural/i.test(v.name)?2:0)+(v.default?1:0);
    return lokal().sort((a,b)=>wert(b)-wert(a))[0];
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
  // Lippen gleiten in den Folgelaut. Bei der Gerätestimme setzen Wortmarken
  // die Schätzung immer wieder an der tatsächlichen Sprechposition an.
  function mundbild(text,pos,pegel){
    function form(i){
      const c=text[i]||' ';
      return laut(c,pegel??(/[aeiouäöü]/i.test(c)?.67:/[a-z]/i.test(c)?.24:0));
    }
    const i=Math.floor(pos),a=form(i),b=form(i+1),f=pos-i;
    for(const k in a)a[k]+=(b[k]-a[k])*f;
    return a;
  }
  function pegelFaktor(kanal,start,ende){
    let summe=0,spitze=0;
    for(let i=start;i<ende;i++){
      const x=kanal[i];
      summe+=x*x;spitze=Math.max(spitze,Math.abs(x));
    }
    const rms=Math.sqrt(summe/Math.max(1,ende-start));
    return Math.min(1.6,.105/(rms||1),.94/(spitze||1));
  }
  function create(ac,callback=()=>{},stimmId=''){
    let aktuell=null,modus='Untertitel',pose=null;
    function waehlen(id){stimmId=id||''}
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
    function sageTeil(lauf,text,clip,stil,wahl){
      return new Promise(resolve=>{
        let frist,quelle,lautstaerke,rede,aktiv=true;
        const gueltig=()=>aktiv&&aktuell===lauf;
        function aufraeumen(){
          clearTimeout(frist);
          pose=null;
          if(quelle){
            quelle.onended=null;
            try{quelle.stop()}catch{}
            quelle.disconnect();quelle=null;
          }
          if(lautstaerke){lautstaerke.disconnect();lautstaerke=null}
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
          frist=setTimeout(fertig,Math.max(850,300+text.length*52));
          melde('Untertitel');
        }
        function sprechen(){
          if(!gueltig())return;
          aufraeumen();
          try{
            const stimme=stil==='englisch'?
              window.speechSynthesis?.getVoices?.().find(v=>v.localService&&/^en([-_]|$)/i.test(v.lang)):wahl||heimstimme();
            if(!stimme||!window.SpeechSynthesisUtterance){lesen();return}
            const worte=stil==='englisch'?text:lesetext(text);
            rede=new window.SpeechSynthesisUtterance(worte);
            rede.voice=stimme;
            rede.lang=stimme.lang;
            const freude=stil==='lob'||stil==='freude'||/^(Gut gespielt|Das (sitzt|passt|war genau))/.test(text);
            const technik=/\b(Bund|Saite|Ringfinger|Mittelfinger|Zeigefinger)\b/i.test(text);
            rede.rate=stil==='langsam'?.87:freude?1.04:stil==='korrektur'||technik?.94:worte.length<22?1.02:.99;
            rede.pitch=freude?1.055:text.endsWith('?')?1.035:stil==='korrektur'?.985:1;
            rede.volume=.88;
            let anfang=null,basis=0;
            rede.onstart=()=>{
              if(!gueltig())return;
              clearTimeout(frist);
              frist=setTimeout(fertig,Math.max(4500,worte.length*135+2400));
              anfang=performance.now();
              // Nur eine Annäherung. Browser liefern keine einzelnen Laute.
              pose=()=>{
                const pos=basis+(performance.now()-anfang)*.014*rede.rate;
                return mundbild(worte,pos);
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
          if(wahl||!ac||!clip){sprechen();return}
          const schritt={};
          lauf.laden=schritt;
          frist=setTimeout(()=>{lauf.laden=null;sprechen()},1750);
          try{
            const buf=await lade(clip);
            if(!gueltig()||lauf.laden!==schritt)return;
            clearTimeout(frist);
            if(ac.state!=='running'){sprechen();return}
            const kanal=buf.getChannelData(0);
            const von=clip.von||0,bis=Math.min(clip.bis||buf.duration,buf.duration),dauer=bis-von;
            if(dauer<.05){sprechen();return}
            const ende=Math.min(kanal.length,Math.ceil(bis*buf.sampleRate));
            const faktor=pegelFaktor(kanal,Math.floor(von*buf.sampleRate),ende);
            quelle=ac.createBufferSource();
            quelle.buffer=buf;
            lautstaerke=ac.createGain();
            quelle.connect(lautstaerke);
            lautstaerke.connect(ac.destination);
            const ab=ac.currentTime;
            const g=lautstaerke.gain;
            g.setValueAtTime(0,ab);
            g.linearRampToValueAtTime(faktor,ab+.007);
            g.setValueAtTime(faktor,ab+dauer-.012);
            g.linearRampToValueAtTime(0,ab+dauer);
            pose=()=>{
              const t=ac.currentTime-ab-(ac.outputLatency||0);
              if(t<0||t>=dauer)return ruhe;
              if(clip.lip&&window.Lehrerlippen?.pose){
                const wert=window.Lehrerlippen.pose(clip.lip,von+t);
                return {...ruhe,...wert,stress:wert.accent||0};
              }
              if(clip.lipId!=null&&window.Lippen?.pose){
                const wert=window.Lippen.pose(clip.lipId,von+t);
                return {...ruhe,...wert,stress:wert.jaw*.65};
              }
              // Ältere Griffansagen besitzen keine Lippenkurve. Die Hüllkurve
              // des aktuellen Sprachsignals liefert dafür die Kieferöffnung.
              const i=Math.floor((von+t)*buf.sampleRate),ende=Math.min(i+Math.ceil(.024*buf.sampleRate),kanal.length);
              let summe=0;
              for(let j=i;j<ende;j+=4)summe+=kanal[j]*kanal[j];
              const pegel=Math.min(1,Math.sqrt(summe/Math.max(1,(ende-i)/4))*5*faktor);
              return pegel>.025?mundbild(text,t*text.length/dauer,pegel):ruhe;
            };
            quelle.onended=fertig;
            frist=setTimeout(fertig,dauer*1000+1250);
            quelle.start(ab,von,dauer);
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
      const wahl=stimmId&&lokal().find(v=>kennung(v)===stimmId);
      try{
        for(const teil of abschnitte(text,bank)){
          if(aktuell!==lauf)break;
          await sageTeil(lauf,teil,bank.get(teil),stil,wahl);
        }
      }finally{if(aktuell===lauf)aktuell=null}
    }
    return Object.freeze({sag,stopp,waehlen,lippen,mund:()=>lippen().jaw,
      get spricht(){return !!aktuell},get modus(){return modus}});
  }
  // Beide Varianten lokal mit Piper de_DE-thorsten-medium und Sherpa-ONNX
  // erzeugt. Thorsten-Voice (CC0), MP3 mono, Lippenkurven mit 50 Bildern/s.
  const emAnsagen={
    emGriff:{
      text:'Mittelfinger auf A, Ringfinger auf D. Beide im zweiten Bund. Die G-Saite bleibt frei.',
      audio:'data:audio/mpeg;base64,'+
      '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'+
      'ucicqroY40VEE04OBede15vGXETbNCXpctKm439pG3p/////VX/uOWWTu5iF7mVgOIbEF3qmvbixyo1M//NixG8nLBLFl9hAAknn'+
      'K4oNGiBWXExFaRz//8f///1vX8PfvMH2h9EIojnMaJ8kXUmZnNeFhnraLHWkrLmGP4UZYBQFA4geZgwDu6NORMMCBM0AAkcQSE28'+
      'gwwgUJItAeDjImuigGqRsoBbPgSFSgBtRAAcU+nWYxCLaIA3HZ4vJtYydmkVtY7fXDqrWkFyd7BO9UWCZIbAkkiwr//zYsRiNOve'+
      'hALj0TWo9c3hWorKx1me7EXE/0+hWlYyI1laVPIhkBzVKVY1EZScWUJrqDLLrHz/nmJ5//2fSZp3EI1AeDwGodirDoccRO3E/Ewk'+
      'jBUtibcyYO19OIr//////+On/3rqGOqYYQi5yVLsFguNBQWpSKxOWHBG7YIIUqlWlJhqkUMPhaBi7KFA55EAORxY21Z9zDAai1//'+
      '82LEHiKbzqguygspTWoXxX7BECvm9bJHKf9K9rq611XX0jWdXyDXZvv4ol0JfaVDRV03+5r9ErKWqKKs1kS7qhg6JsLmUY6////+'+
      'cViBiAMYOMkeNO87P/6MZCmYxzsqqv/////9nJYipQ/QVGFUPkYVz5uBh7h9NQgG1GdTZkim+imADwGjcp01NTd3X6gVhidIalBJ'+
      'Nuhaay8i//NgxCMi696kNsJFDZ01qIwyyRnAqBlysMECgKkJkS4+bu1KTVxypfPVUrkEQpXcxX+epaP0Mi1OFOFKasNMKKIAjgIh'+
      'zIpVp/b399aVLNUpUPpMkqEI1m2ZzqqzF3nX/////9qshnTMZmuRlu5WM7nEkFLc4gCCuJg1yhwjajNEBxENSbAaJcdJAvwKYK4n'+
      'xKTRMEtqdXiiLEHU//NixCYdgW6UVnlHLJobzMrU64syifVhRrjbqU5St8pZnVhgBAKHRX8xnXMb4zQBARz8qdQMeoOWdDp0FXMK'+
      '1B0lsDSBgdEQNPZTgADIOod///8DSLjCXgqg2saRYC1e290XajILgXqESkw7oQlNMjOr2shbG3ivm4IytmAwpUXA6E7GiS46WZcP'+
      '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',
      lip:
      'AAAALz0VAKKNTwD1pY8AopO1AC9FawAGEh4AAAwSAAA9TAAAZVgAAJWBAABwigAAXZAAADNWAAARGwAADxMAABgVAAAMDwAAN1UA'+
      'AHPCAACH0QAAg6EAAKSPAACsYQAAx0MBAMQlAwC0EgcArQgQAJcDHQBuASkANAAiACQAIwAzAEIATABsAGAAewBEAEMAIQAVABMA'+
      'BwAOAAMAEQACABIAAQA3AAEATQAAAG8AAACDAAAAhwAAAIUAAACEAAAAggAAAIoAAACCAAAAdwAAAGIBAABDAQAAJwIAAAAAAAAA'+
      'AAAADgUAABYMAAB4aAAAj7EAAIHJAABwvQAAdrcAAHOOAABhVAAANx8AABMGAAAQCQAADAsAAGd/AACAxwAAgtsAAIHJAACAngAA'+
      'k4AAALFkAgCjOAQApSALAIcOEwBRBBYAWwItAGQBUQBrAHoAZgCNAEYAYgAhACYAEAANABQBCgAHAQIAAAAAAAAAAAAnEQEAaUsB'+
      'AGFmAABQcAAAOV8AAD9oAAA5UAAAIyUAABMOAAAOBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAGAAAALwAAAKIeAwD1oh8Aoqk5'+
      'AC+dWAAGjXsAAIalAACDywAAgtsAAFF9AABEVAAAQzoAAHl+AAZmkAAvNVgAoihCAPU0SgCiSk4AL2xNAAaYQwAAnCgAAHMQAAAx'+
      'AwAAJgIAAEwHAAA6CwAAHQoAAAAAAAATEAAAe5gAAHu/AABuugAAbqsAAH6bAACljwAAZTkAACUNAAAMAgAAAAAAAB4BAALNBAgT'+
      '1QITYbABIt1YACHdIwAWYRoAGhNxAJICdQCmAF4AeABVAFIAWwA6AFIAHgA1AAoAFwACAAAAAAAyAAEAIAAAAAAAAAAAAAAAAAAA'+
      'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAcAAAdIwAAgMcAAILbAABvrAAAMz8AAB8bAAAyIwAAQ0cAAIzFAACD2QAAg9kAAIzF'+
      'AABiZgAARDAAACoTAABpGwAAnRYAAJ0LAACeBQAAnwIAAJ0BAAChAAAASQAAADkAAABLAQAAwwYAAlcGABMiBQBhBQEA3TIWAN2c'+
      'bgBhk5oAE3KhAAJemwAANlkAAAECAAAAAAAAAAAAAAAAAAAAAAAAAAAAADgEAAAiAQAAGQAAABsAAAAeAAAAJQAAACAAAABCAgAA'+
      'gQkAAIUSAACAIQAAbzEAAFg/AABISwAAOVAAAC1KAAAmPwAAGSMAAAICAAAAAAAA'
    },
    emZeige:{
      text:'Zeigefinger auf A, Mittelfinger auf D. Beide im zweiten Bund. Die G-Saite bleibt frei.',
      audio:'data:audio/mpeg;base64,'+
      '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'+
      'BUNR1KZlyn7z9eEu48QJAykRXuJHaUoGvApUXJSt+i2Ncp7tJLz1v+388wgAi3mZjVUS21dKyCEp4IRaHk+1aTSk0a6w+Exl5fDV'+
      'Zv/zYsSSHdmeVCrDzJxNhQQ+XdOnzldZGAkSBcIJcJ2Lrb01y2W+szns/WvNRs99tdsatjPZ1D3VYUf14Vd15bnX5VXXsKlvnse6'+
      'dCrlKeS5ZYCTWMVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVbUQ'+
      'DlWul82dSPD/82LEqhhhejAMYNh4DoSyaY03ooVMoRHHDF2hOU8rdDbzZMdkg2DT1YNYFtlMQU1FMy4xMDBVVVVVVVVVVVVVVVVV'+
      'VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV'+
      'VVVVVVVVVVVVVVVVVVVV//NgxJoKcDS54P8yIFVVVVVVVVVVVVVVVVVVVVUwkgRWM63RZjIYR3c35iGlJE0nBw36R4LSFtEiF2M4'+
      'Ym19/43G43DbW1Tl4EiGmVYbf+H6enZJU+h7mwKyKX8NQIYQg0EMQxDGRvNA0EMUE0NXq9neaYznOc01HOnCdk7Lmo3PDx5lWMlP'+
      'iA8qnx6C4Kit/AeaxSAwIYaBoIY4//NixH8D4BAAAP+AAGHisVjzV9wFer494bGr1fH1SBSGr0PZ5EPUcfECJq79WKxWJw5DQOh0'+
      'nxbBNB6C4KCaHHeIeh7Ph48ePHivZ38e974gK9/uAwKxWPHj/bxOIYhigZNU1DV6vf7o8fv379/H3AYEPQ9Rs8fDyrGaB0MmWNXv'+
      '94hp801G3EoEIHAykEJYqM7gKxwbzQOhkeMCcf/zYsT/QoQVmClYeAAMUGmBWKxWPNQ39wDrnOGOKRujB/9rgZcPX1f+/gfvSmnh'+
      '/NDM3A0wEDWmQtxz6JfAsnAxCIDZFPK6JuVwN+bAeGAzgoDTgfom5XZMBBADQDANqLDUAbHP5+m7OmFrwGIDBYoBEEBmDgBSQDLi'+
      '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'+
      'VuU3eLxt/JsvqrGXh3bVkcExvhQozARrrF+HBOZNDI/8//NixPIhmg5UIsPQnJvyb/Lb+GTa1VRypRdTAVBVkVUe3vIFlaipFwLR'+
      'LVvNExPgARJfhgVpNtQuTEH9jj9Disjpd1mJc3E1sS5p91qGl+aRA2AqHAzD0lJ3O71p0nQDJDjW0eCw5bL1GUl2pTWEziQziQx4'+
      'YGIFLLCarGpAQZxLVGWExrHJgoMYUqGu0cmpGJDAh1m1Q+GX+0coa//zYsT7IwMORCx5h2gNaX5rD2qGs/8msyWUjX+UjWOrRvJq'+
      'X////6z//9gtReiqTEFNRTMuMTAwqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq'+
      'qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqr/82DE/yQT9fwCwwZ9qqqqqqqqqqqqqqqqqqqq'+
      'qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq'+
      'qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqo=',
      lip:
      'IwcAAB0KAAAIBAAAdWYAAHyYAABxsAAAcLwAAH3CAABmfQAAQDcAACsmAAA1QQAAT3sAADZbAAAXJAAAExcAAB8bAAAOEgAAYJUA'+
      'AG65AAB6vQAAk7UAAKWPAACyZAAAwUEBAKYfAgB4DAUAawUKAF4CEgBjASUAawBEAGEAXgA3AEcADgATAA0AEQAPAA8AGAAPADEA'+
      'EgBNAA8AWQAIAIEABQCTAAIAkQABAI0AAACMAAAAiAAAAIwAAACdAAAAlQAAAIoAAAB+AAAAbwAAAFUBAAAsAQAGAAAALwAAAKLH'+
      'JgD1x0MAordnAC9ZTgAGFhsAAD9hAAAuTQAAf8YAAJO1AACXhAAAkVIAAHcoAAAuGgAAEQ8AABYbAAARGgAAFCIAAHGwAACEowAA'+
      'j30AAK5iAgC7QAUAqyELAJgQFQBvBh8AOQEcAEYBOABPAFsAWgB8AE0AagAxADgAFQARABkBDQAZAgcAAAAAAAAAAAApEgEAMiQB'+
      'AE9TAAA6UQAAKkUAACI5AAAWHwAADw8AAAQDAAAAAAAAAAAAAAAAAAAAAAAAAAAABgAAAC8AAACiXgIA9c4KAKLGEwAvtyIABrE8'+
      'AACvYgAAoIwAAJO1AABknAAARXUAADVSAABrhAAAgG8ABmZrAC9JZgCiMlMA9UNuAKJNbQAvdnwABotiAAB9NwAANw4AACwGAABE'+
      'BQAASAMAADsGAAAHAQAAIQsAAH1GAACYhQAAg6IAAG+tAABzwQAAW40AAB4lAAAHBgAAAAAAAAkDAAB+GAAAxRMBAMQJAwKsBAcT'+
      'gAEMYS0ACd0XAAndXQA7YYMAgBNkAIECVgB5AEoAXwBMAEoASAAuAEAAGAAfAAYAAAAAADQAAgAgAAAAAAAAAAAAAAAAAAAAAAAA'+
      'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABwYAABqggAAh9EAAILbAABtqgAAPUwAACUgAAARDAAANjkAAG2ZAACD2QAAg9kAAIzF'+
      'AACcowAAhl8AAFwpAAA4DgAAJAUAACkDAACgBQAAnwIAAKMBAACcAAAAjgAAAEgAAABMAQAANAIAAHUIAAYuBgAvCgIAoh8OAPVK'+
      'NACijpQAL4i/AAZ0vwAAZqgAAGKKAAAwMwAAAwIAAAAAAAAAAAAAAAAAAAAAAAAAAAAALwEAABsAAAAeAAAAHAAAACgBAAAeAQAA'+
      'PwQAAHkRAACDIQAAdjQAAGFEAABNUAAAPlcAADthAAA0VQAAKjoAACYoAAAVDwAAAAAAAAAAAAAAAAAAAAAAAA=='
    }
  };
  return Object.freeze({create,satz,stimmen});
})();
