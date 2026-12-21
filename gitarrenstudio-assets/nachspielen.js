/* Nur der Antworttakt liegt kurz im Arbeitsspeicher. Keine Datei, kein Versand.
   Dasselbe Skript läuft auch im lokalen Audiothread. */
(() => {
  'use strict';
  if (typeof AudioWorkletProcessor === 'function') {
    class Eingang extends AudioWorkletProcessor {
      constructor() {
        super();
        this.port.onmessage = e => { this.fenster = e.data; };
      }
      process(inputs) {
        const x = inputs[0][0], t = currentFrame / sampleRate;
        if (x && this.fenster && t >= this.fenster.von && t < this.fenster.bis)
          this.port.postMessage({x,t});
        return true;
      }
    }
    registerProcessor('nachspiel-eingang',Eingang);
    return;
  }
  const modul = document.currentScript?.src;
  const namen = ['C','Cis','D','Dis','E','F','Fis','G','Gis','A','B','H'];
  const tonname = m => namen[m%12]+(Math.floor(m/12)-1);
  const midi = t => (t.string===1?64:59)+t.fret;

  // Normierte Autokorrelation in kurzen Fenstern. Jeweils den ersten
  // ausreichend deutlichen Periodengipfel nehmen und die Höhe verfeinern.
  function ton(daten,rate,start,ende) {
    const schritt=Math.max(1,Math.floor(rate/11000)), sr=rate/schritt;
    const n=Math.floor((ende-start)/schritt);
    if(n<.029*sr)return null;
    const x=new Float32Array(n);
    let summe=0;
    for(let i=0,j=start;i<n;i++){
      let v=0;
      for(let k=0;k<schritt;k++)v+=daten[j++];
      x[i]=v/schritt;
      summe+=x[i];
    }
    let kraft=0;
    for(let i=0;i<n;i++){x[i]-=summe/n;kraft+=x[i]*x[i];}
    if(kraft<n*.002**2)return null;
    const grenze=Math.ceil(sr/80)+1, corr=new Float64Array(grenze+1);
    let energie=2*kraft, maximum=0;
    corr[0]=1;
    for(let j=1;j<=grenze;j++){
      let produkt=0;
      energie-=x[n-j]**2+x[j-1]**2;
      for(let i=j;i<n;i++)produkt+=x[i]*x[i-j];
      corr[j]=2*produkt/energie;
      const k=j-1;
      if(k>=sr/850 && corr[k]>corr[k-1] && corr[k]>=corr[j])maximum=Math.max(maximum,corr[k]);
    }
    if(maximum<.83)return null;
    for(let i=Math.ceil(sr/850);i<grenze;i++){
      if(corr[i]<maximum*.94||corr[i]<corr[i-1]||corr[i]<=corr[i+1])continue;
      const d=2*corr[i]-corr[i-1]-corr[i+1];
      const periode=i+.5*(corr[i+1]-corr[i-1])/d;
      return 69+12*Math.log2(sr/periode/440);
    }
    return null;
  }
  function stabil(x,sr,t,ende) {
    // Die Anschlagspitze überspringen. Überlappende Fenster schützen
    // vor zufälligen Treffern bei Geräuschen und schnellen Wechseln.
    const dauer=Math.min(.155,ende-t-.015);
    if(dauer<.064)return null;
    const messung=[0,.20,.40].map(teil=>ton(x,sr,Math.round((t+.015+teil*dauer)*sr),
      Math.round((t+.015+(teil+.6)*dauer)*sr)));
    if(messung.includes(null)||Math.max(...messung)-Math.min(...messung)>.36)return null;
    return messung.sort((a,b)=>a-b)[1];
  }
  function angriffe(x,sr) {
    const n=Math.round(sr*.005), treffen=[];
    let alt=0, pegel=.0005, hoch=.0005, nach=0, sperre=0;
    for(let i=0;i<=x.length-n;i+=n){
      let sum=0, hell=0;
      for(let j=i;j<i+n;j++){
        sum+=x[j]**2;hell+=(x[j]-alt)**2;alt=x[j];
      }
      const laut=Math.sqrt(sum/n), h=Math.sqrt(hell/n), t=i/sr;
      if(t>=sperre && laut>Math.max(.003,nach*.38) &&
         (laut>pegel*2.5 || h>Math.max(.001,hoch*3.1))){
        treffen.push(t);
        sperre=t+.080;
      }
      nach=Math.max(laut,nach*.91);
      pegel+=.18*(laut-pegel);hoch+=.18*(h-hoch);
    }
    return treffen;
  }
  function pruefen(x,sr,muster,dt,vorlauf) {
    const hits=angriffe(x,sr).filter(t=>t>=vorlauf-.11 && t<vorlauf+dt*muster.length);
    const ziele=[];
    for(let i=0;i<muster.length;i++)if(muster[i]!=='.')
      ziele.push({i,key:muster[i],zeit:vorlauf+i*dt,ton:window.SAITE[muster[i]]});
    // Die Mitte zwischen zwei Sollanschlägen trennt die Messbereiche.
    // Ein gehaltener Ton ohne neuen Anschlag zählt nur einmal.
    for(const [k,z] of ziele.entries()){
      const bis=Math.min(.215,((ziele[k+1]?.zeit??Infinity)-z.zeit)/2);
      const ab=Math.min(.145,(z.zeit-(ziele[k-1]?.zeit??-Infinity))/2);
      const auswahl=hits.filter(t=>t>=z.zeit-ab && t<z.zeit+bis);
      const t=auswahl.sort((a,b)=>Math.abs(a-z.zeit)-Math.abs(b-z.zeit))[0];
      if(t===undefined){z.art='unklar'; continue;}
      z.t=t;
      z.delta=t-z.zeit;
      z.art='gut';
      if(z.ton){
        const ende=hits.find(a=>a>t)??x.length/sr;
        const wert=stabil(x,sr,t,ende);
        if(wert===null||Math.abs(wert-Math.round(wert))>.41)z.art='unklar';
        else {
          z.gehoert=Math.round(wert);
          z.cent=Math.round(100*(wert-midi(z.ton)));
          if(z.gehoert!==midi(z.ton))z.art='ton';
        }
      }else if(Math.abs(z.delta)>.105)z.art=z.delta>0?'spaet':'frueh';
    }
    const extra=hits.filter(t=>!ziele.some(z=>z.t===t)).length;
    const gut=ziele.filter(z=>z.art==='gut').length;
    const fehler=ziele.find(z=>z.art==='ton')||ziele.find(z=>z.art!=='gut');
    return {ziele,gut,fehler,extra,still:hits.length===0};
  }

  function hinweis(r,z,steps) {
    if(r.still)return 'Kein klarer Anschlag im Antworttakt. Ist das Mikrofon nahe genug an der Gitarre?';
    if(!z)return r.extra?'Alle Ziele erkannt. Ich höre noch weitere Anschläge.':'Alle Ziele erkannt.';
    const zeit=Stuecke.zaehlzeit(z.i,steps);
    const wo='Auf '+zeit+' ';
    if(!z.ton){
      if(z.art==='unklar')return wo+'fehlt ein klarer Einsatz. '+Stuecke.spalte(z.key).beschreibung+'.';
      return wo+'lag der Anschlag etwas '+(z.art==='frueh'?'früh':'spät')+'. Auch die Gerätelatenz kann den Messwert beeinflussen.';
    }
    const t=z.ton, ziel=midi(t);
    const finger=({1:'Zeigefinger',3:'Ringfinger',5:'kleiner Finger'})[t.fret];
    const griff='Ziel '+tonname(ziel)+' auf Saite '+t.string+
      (t.fret?', Bund '+t.fret+' ('+finger+').':' leer.');
    if(z.art==='unklar')return wo+'war die Tonhöhe unklar. '+griff+' Kurz dämpfen und einzeln zupfen.';
    return wo+'höre ich '+tonname(z.gehoert)+'. '+griff;
  }

  async function verbinden(s) {
    const ctx=s.ctx;
    const stream=await navigator.mediaDevices.getUserMedia({video:false,audio:{
      channelCount:1,echoCancellation:false,autoGainControl:false,noiseSuppression:false
    }});
    if(!s.an){stream.getTracks().forEach(t=>t.stop());return;}
    s.stream=stream;
    const spur=stream.getAudioTracks()[0];
    if(!spur || spur.readyState==='ended')throw Error();
    spur.onended=()=>s.ende('Das Mikrofon wurde getrennt.');
    const quelle=s.quelle=ctx.createMediaStreamSource(stream);
    function lesen({t,x}) {
      if(!s.an||!s.pcm)return;
      const offset=Math.round((t-s.von)*ctx.sampleRate);
      if(offset>=s.pcm.length||offset+x.length<=0)return;
      const ab=Math.max(0,-offset),bis=Math.min(x.length,s.pcm.length-offset);
      s.pcm.set(x.subarray(ab,bis),offset+ab);
    }
    if(ctx.audioWorklet && modul && window.AudioWorkletNode){
      try{
        await ctx.audioWorklet.addModule(modul);
        if(!s.an)return;
        s.node=new AudioWorkletNode(ctx,'nachspiel-eingang',{channelCount:1,channelCountMode:'explicit'});
        s.node.port.onmessage=e=>lesen(e.data);
      }catch(_){/* Ältere Browser verwenden den lokalen Blockleser. */}
    }
    if(!s.an)return;
    if(!s.node){
      s.node=ctx.createScriptProcessor(1024,1,1);
      s.node.onaudioprocess=e=>lesen({t:ctx.currentTime-e.inputBuffer.duration,x:e.inputBuffer.getChannelData(0)});
    }
    quelle.connect(s.node);
    // Beide Eingänge lassen die Ausgabekanäle stumm.
    s.node.connect(ctx.destination);
  }
  function schliessen(s) {
    if(!s)return;
    s.an=false;
    clearTimeout(s.timer);
    clearTimeout(s.waechter);
    if(s.spricht)window.speechSynthesis?.cancel();
    s.pcm=null;
    if(s.node?.port)s.node.port.close();
    else if(s.node)s.node.onaudioprocess=null;
    s.node?.disconnect();
    s.quelle?.disconnect();
    s.stream?.getTracks().forEach(t=>{t.onended=null;t.stop();});
    s.ctx?.close().catch(()=>{});
  }
  function erstellen(beginnen) {
    const box=document.createElement('div');
    box.id='stAntwort';box.hidden=true;
    box.innerHTML='<button type="button" aria-pressed="false"></button><span role="status"></span>';
    document.getElementById('stueckStatus').after(box);
    const [knopf,text]=box.children;
    let aktiv=null;
    function aus(){
      const alt=aktiv;
      aktiv=null;
      schliessen(alt);
      knopf.textContent='Mit Mikrofon üben';
      knopf.setAttribute('aria-pressed','false');
      text.textContent='Mit Kopfhörern · Einzelnoten und Einsätze lokal prüfen. Keine Speicherung.';
    }
    aus();
    knopf.onclick=()=>aktiv?aktiv.ende('Mikrofon aus.'):beginnen();
    const abbrechen=()=>aktiv?.ende('Mikrofon beim Verlassen der Seite ausgeschaltet.');
    document.addEventListener('visibilitychange',()=>{if(document.hidden)abbrechen();});
    window.addEventListener('pagehide',abbrechen);

    async function starten(api) {
      const {takte,bpm,steps}=api;
      const s=aktiv={an:true,ende(meldung){
        if(!s.an)return;
        aus();
        api.ende(meldung);
        text.textContent=meldung;
      }};
      knopf.textContent='Mikrofon aus';
      knopf.setAttribute('aria-pressed','true');
      text.textContent='Mikrofon im Browser erlauben. Stopp ist jederzeit möglich.';
      if(!navigator.mediaDevices?.getUserMedia)return s.ende('Mikrofon nicht verfügbar. Die Übung funktioniert auch ohne Mikrofon.');
      try{
        s.ctx=new (window.AudioContext||window.webkitAudioContext)();
        await Promise.all([s.ctx.resume(),Sound.unlock(),verbinden(s)]);
      }catch(e){
        return s.ende(e.name==='NotAllowedError'?'Kein Mikrofonzugriff. Du kannst ohne Mikrofon nachspielen.':
          'Mikrofon nicht verfügbar. Bitte den Eingang prüfen.');
      }
      if(!s.an)return;
      let takt=0,probe=null,antworten=0;
      const vorlauf=.16;
      const fortsetzen=(fn,ms)=>{s.timer=setTimeout(()=>{if(s.an)fn();},ms);};
      function vormachen() {
        if(!s.an)return;
        const karte=takte[takt];
        const tempo=probe?Math.max(30,Math.round(bpm*.75)):bpm;
        const nummer='Takt '+karte.nr;
        const ziel=probe?' · '+Stuecke.zaehlzeit(probe.i,steps)+' im Fokus':'';
        const muster=karte.muster;
        text.textContent=(probe?'Noch einmal · '+tempo+' BPM'+ziel+'. ':'')+
          (/[0-6]/.test(muster)?'Einzeltöne nachspielen. Gleiche Töne kurz trennen. ':'')+
          (/[^.0-6]/.test(muster)?'Bei Schlägen und Akkorden zählt nur der Einsatz.':'');
        api.takt(karte,tempo,probe?.i);
        const pattern=muster+'.'.repeat(steps);
        let uhr;
        clearTimeout(s.waechter);
        s.waechter=setTimeout(()=>s.ende('Der Ton wurde unterbrochen. Mikrofon aus.'),18000+720000/tempo);
        Sound.start({bpm:tempo,steps,pattern,countIn:true,metronome:false,rounds:1,
          onReady:clock=>{
            if(!s.an)return;
            uhr=clock;
            const dauer=clock.interval*steps;
            s.von=s.ctx.currentTime+clock.start+dauer-Sound.audible()-vorlauf;
            s.pcm=new Float32Array(Math.ceil((vorlauf+dauer+.24)*s.ctx.sampleRate));
            s.node.port?.postMessage({von:s.von-.01,bis:s.von+dauer+vorlauf+.23});
            api.bereit(pattern,clock);
          },
          onStep:i=>{
            if(!s.an)return;
            if(i<0){api.status(nummer+' · Einzählen '+(i+5)+' / 4');return;}
            if(i===0 || i===steps)api.status(nummer+' · '+(i?'Jetzt du':'Daniel spielt vor')+ziel);
            api.schritt(i%steps,i>=steps);
          },
          onDone:()=>{
            if(!s.an || !uhr)return;
            // Kurze Eingangs- und Blocklatenz am Ende der Antwort abwarten.
            fortsetzen(()=>{
              const r=pruefen(s.pcm,s.ctx.sampleRate,muster,uhr.interval,vorlauf);
              s.pcm=null;
              clearTimeout(s.waechter);
              api.zeigen(r);
              const z=r.fehler;
              const tipp=hinweis(r,z,steps);
              const zahl=r.gut+' von '+r.ziele.length+' Zielen bestätigt. ';
              if(r.still)return s.ende(tipp);
              if(!z && !r.extra){
                antworten++;
                if(++takt===takte.length)return s.ende(antworten+' '+(antworten===1?'Takt':'Takte')+' bestätigt. '+zahl+'Mikrofon aus.');
                text.textContent=zahl+'Weiter mit Takt '+takte[takt].nr+'.';
                probe=null;
                fortsetzen(vormachen,1350);
                return;
              }
              if(probe || !z)return s.ende(zahl+tipp+' Mikrofon aus.');
              probe=z;
              text.textContent=zahl+tipp;
              api.status(nummer+' · Gleich noch einmal langsamer');
              // Nur eine auf diesem Gerät installierte Stimme verwenden.
              // Ohne Stimme bleibt Zeit zum Lesen vor dem Bezugston.
              let weiter=false;
              function wiederholen(){
                if(weiter||!s.an)return;
                weiter=true;
                clearTimeout(s.timer);
                if(s.spricht){s.spricht=false;window.speechSynthesis.cancel();}
                api.status('Ziel anhören · '+Stuecke.spalte(z.key).beschreibung);
                Sound.pad(z.key).catch(()=>{});
                fortsetzen(vormachen,1300);
              }
              const synth=window.speechSynthesis;
              const stimme=synth?.getVoices().find(v=>v.localService&&/^de[-_]/i.test(v.lang));
              if(stimme&&window.SpeechSynthesisUtterance&&!synth.speaking){
                const ansage=new SpeechSynthesisUtterance(tipp.replace(/([A-H](?:is)?)\d/g,'$1').replace('&',' und '));
                ansage.voice=stimme;ansage.lang=stimme.lang;
                ansage.onend=ansage.onerror=()=>{s.spricht=false;wiederholen();};
                s.spricht=true;
                fortsetzen(wiederholen,10000);
                synth.speak(ansage);
              }else fortsetzen(wiederholen,3750);
            },235);
          }
        }).then(ok=>{if(!ok)s.ende('Wiedergabe beendet. Mikrofon aus.');})
          .catch(()=>s.ende('Ton konnte nicht starten. Mikrofon aus.'));
      }
      vormachen();
    }
    return {aus,starten,aktiv:()=>!!aktiv,zeigen(ja){box.hidden=!ja;}};
  }
  window.Nachspielen=Object.freeze({erstellen,pruefen});
})();
