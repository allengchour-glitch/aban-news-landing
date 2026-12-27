/* Ein einzelner Gitarrenschlag pro Spielart. Nur der bewusst bestätigte
   Ausschnitt bleibt in diesem Browser. Die Mikrofonspur hat keinen Ausgang. */
(() => {
  'use strict';
  const dauer=2.2;

  // Das gleiche Skript kann der Browser als lokalen Audioprozessor laden.
  // Nur das fertige Mono-Signal und der Fortschritt gehen an die Oberfläche.
  function sammler(hz,senden){
    const daten=new Float32Array(Math.round(dauer*hz));
    let pos=0,letzter=0;
    return block=>{
      if(!block)return true;
      const n=Math.min(block.length,daten.length-pos);
      daten.set(block.subarray(0,n),pos);pos+=n;
      if(pos===daten.length){senden(daten);return false}
      if(pos-letzter>=hz/20){senden(pos/daten.length);letzter=pos}
      return true;
    };
  }
  if(typeof AudioWorkletProcessor==='function'){
    class Schlag extends AudioWorkletProcessor {
      constructor(){
        super();
        this.aufnehmen=sammler(sampleRate,wert=>this.port.postMessage(wert));
      }
      process(inputs){return this.aufnehmen(inputs[0][0])}
    }
    registerProcessor('gitarren-schlag',Schlag);
    return;
  }

  const quelle=document.currentScript?.src;
  const arten={
    K:['Kick','Handballen','Klopfe einmal locker mit dem Handballen neben den Steg.'],
    T:['Tap','Fingerkuppe','Tippe mit einer Fingerkuppe aufs Schlagbrett. Der leise Tap nutzt denselben Klang.'],
    S:['Slap','Daumen','Lass die Daumenseite leicht gegen die gedämpften Basssaiten federn.'],
    N:['Snare','Finger','Klopfe mit zwei Fingerkuppen gleichzeitig auf das Schlagbrett.']
  };
  const klaenge=new Map(),puffer=new Map();
  const datenbank='aban.gitarrenstudio.klaenge';
  // Bei der ersten Wiedergabe keine leere Datenbank anlegen.
  function speichern(key,daten){
    return new Promise((ok,fehler)=>{
      const req=indexedDB.open(datenbank,1);
      let leer=false,abgebrochen=false;
      // Auch bei einer hängenden Speicherfreigabe bleiben die Übungen spielbar.
      const abbrechen=()=>{abgebrochen=true;fehler()};
      const timer=setTimeout(abbrechen,2000);
      req.onupgradeneeded=()=>{
        if(!key||abgebrochen){leer=true;req.transaction.abort();return}
        req.result.createObjectStore('anschlaege');
      };
      req.onerror=()=>{clearTimeout(timer);leer?ok([]):fehler()};
      req.onblocked=()=>{clearTimeout(timer);abbrechen()};
      req.onsuccess=()=>{
        clearTimeout(timer);
        const db=req.result;
        if(abgebrochen){db.close();return}
        try{
          const tx=db.transaction('anschlaege',key?'readwrite':'readonly');
          const fach=tx.objectStore('anschlaege');
          const lauf=!key?fach.getAll():daten?fach.put(daten,key):fach.delete(key);
          tx.oncomplete=()=>ok(lauf.result);
          tx.onabort=()=>fehler();
        }catch(_){fehler()}
        finally{db.close()}
      };
    });
  }
  function gueltig(d){
    return d&&Object.hasOwn(arten,d.key)&&Number.isInteger(d.hz)&&d.hz>=8000&&d.hz<=192000&&
      d.ton instanceof Float32Array&&d.ton.length>0&&d.ton.length<=d.hz&&d.ton.every(x=>Math.abs(x)<=1);
  }
  const bereit=speichern().then(alle=>{
    for(const d of alle)if(gueltig(d))klaenge.set(d.key,d);
  }).catch(()=>{});
  function kopie(ctx,d,leise=false){
    const b=ctx.createBuffer(1,d.ton.length,d.hz);
    const kanal=b.getChannelData(0);
    kanal.set(d.ton);
    if(leise)for(let i=0;i<kanal.length;i++)kanal[i]*=.44;
    return b;
  }
  async function ton(key,ctx){
    await bereit;
    const d=klaenge.get(key==='g'?'T':key);
    if(!d)return null;
    try{
      if(!puffer.has(key))puffer.set(key,kopie(ctx,d,key==='g'));
      return puffer.get(key);
    }catch(_){return null}
  }
  window.Eigenklang=Object.freeze({ton});

  // Vier-Millisekunden-Fenster. Das leisere Viertel schätzt das Grundgeräusch.
  // Neben dem unveränderten ersten Impuls bleiben 2 ms für die Einblendung.
  function zuschnitt(welle,hz,key){
    const block=Math.round(.004*hz),pegel=[];
    let vorher=0,y=0;
    const pol=Math.exp(-2*Math.PI*24/hz);
    for(let i=0;i<welle.length;i++){
      const x=welle[i];
      y=x-vorher+pol*y;vorher=x;
      welle[i]=y;
      const j=Math.floor(i/block);
      pegel[j]=Math.max(pegel[j]||0,Math.abs(y));
    }
    const sortiert=pegel.slice().sort((a,b)=>a-b),grund=sortiert[Math.floor(pegel.length/4)];
    const maximum=sortiert.at(-1),schwelle=Math.max(.005,grund*4.5,.11*maximum);
    if(maximum<schwelle)return null;
    const treffer=pegel.findIndex(v=>v>=schwelle);
    let start=treffer*block;
    while(start<welle.length&&Math.abs(welle[start])<schwelle)start++;
    start=Math.max(0,start-Math.round(.002*hz));
    let ende=Math.min(welle.length,start+Math.round(.74*hz)),ruhe=0;
    for(let i=treffer;i<pegel.length&&i*block<ende;i++){
      ruhe=pegel[i]<Math.max(grund*1.7,maximum*.021)?ruhe+1:0;
      if(ruhe>=14&&i-treffer>23){ende=i*block;break}
    }
    const auswahl=welle.slice(start,ende);
    let spitze=0;
    for(const wert of auswahl)spitze=Math.max(spitze,Math.abs(wert));
    const faktor=(key==='K'?.92:.82)/Math.max(spitze,.001);
    for(let i=0;i<auswahl.length;i++){
      auswahl[i]*=faktor*Math.min(1,i/(hz*.0007),(auswahl.length-1-i)/(hz*.018));
    }
    return {key,hz,ton:auswahl};
  }

  const liste=document.querySelector('#mehr .mehrListe');
  if(!liste)return;
  const oeffnen=document.createElement('button');
  oeffnen.id='eigenStart';oeffnen.type='button';oeffnen.setAttribute('aria-haspopup','dialog');
  oeffnen.innerHTML='<svg aria-hidden="true"><use href="#wave"/></svg>Meine Gitarrenklänge';
  liste.prepend(oeffnen);
  const dialog=document.createElement('dialog');
  dialog.id='eigenDialog';dialog.setAttribute('aria-labelledby','ekTitel');
  dialog.innerHTML=`
    <div class="row"><h2 id="ekTitel">Meine Gitarrenklänge</h2>
      <button id="ekZu" class="dismiss" type="button" aria-label="Schliessen" autofocus><svg><use href="#close"/></svg></button></div>
    <p>Ersetze die Schläge in Lektionen und Stücken durch deine eigene Gitarre.</p>
    <div class="ekWahl" role="group" aria-label="Schlag wählen">
      ${Object.entries(arten).map(([k,[name,art]])=>'<button type="button" data-ek="'+k+'"><b>'+name+'</b><small>'+art+'</small></button>').join('')}
    </div>
    <div class="ekFeld">
      <div class="row"><strong id="ekAktiv"></strong><button type="button" id="ekHoeren">Anhören</button></div>
      <p id="ekTipp"></p>
      <progress id="ekDauer" max="1" value="0" aria-label="Aufnahmedauer" hidden></progress>
      <canvas id="ekWelle" width="900" height="112" aria-label="Zugeschnittener Anschlag" hidden></canvas>
      <p id="ekStand" role="status"></p>
      <div class="ekLeiste">
        <button id="ekAufnahme" type="button" class="prime">Aufnehmen</button>
        <button id="ekProbe" type="button" hidden>Vorhören</button>
        <button id="ekSpeichern" type="button" hidden>Speichern</button>
      </div>
    </div>
    <button type="button" id="ekLoeschen" hidden>Eigenen Klang löschen</button>
    <p class="ekInfo">Das Mikrofon läuft gut zwei Sekunden. Nur „Speichern“ behält den zugeschnittenen Schlag in diesem Browser. Beim Wechsel verwirfst du die Vorschau.</p>`;
  document.body.append(dialog);
  const $=name=>dialog.querySelector('#ek'+name);
  const tasten=[...dialog.querySelectorAll('[data-ek]')];
  const stand=text=>{$('Stand').textContent=text};
  let key='K',probe=null,aufnahme=null,schreibt=false,abspielen=null;
  function zeigen(){
    const aktiv=klaenge.has(key),busy=!!aufnahme||schreibt;
    for(const b of tasten){
      b.disabled=busy;
      b.setAttribute('aria-pressed',String(b.dataset.ek===key));
      b.querySelector('small').textContent=klaenge.has(b.dataset.ek)?'Eigener Klang':arten[b.dataset.ek][1];
    }
    $('Aktiv').textContent=arten[key][0]+' · '+(aktiv?'Eigener Klang':'Standard');
    $('Tipp').textContent=arten[key][2];
    $('Aufnahme').disabled=schreibt;
    $('Aufnahme').textContent=aufnahme?'Abbrechen':probe?'Neu aufnehmen':'Aufnehmen';
    $('Hoeren').disabled=busy;
    $('Dauer').hidden=!aufnahme;
    $('Probe').hidden=$('Speichern').hidden=$('Welle').hidden=!probe;
    $('Probe').disabled=$('Speichern').disabled=busy;
    $('Loeschen').hidden=!aktiv||!!probe;
    $('Loeschen').disabled=busy;
  }
  function zeichnen(d){
    const canvas=$('Welle'),c=canvas.getContext('2d');
    c.clearRect(0,0,canvas.width,canvas.height);
    if(!d)return;
    c.fillStyle='#80e8c5';
    for(let i=0;i<canvas.width;i+=3){
      const dt=d.ton.length/canvas.width;
      let hoch=0;
      for(let j=Math.floor(dt*i);j<Math.min(d.ton.length,dt*(i+3));j++)hoch=Math.max(hoch,Math.abs(d.ton[j]));
      const h=Math.max(1,hoch*canvas.height*.49);
      c.fillRect(i,canvas.height/2-h,2,h*2);
    }
  }
  function ruhe(){
    if(abspielen){abspielen.close().catch(()=>{});abspielen=null}
    window.Sound?.stop();
  }
  function freigeben(){
    const a=aufnahme;
    if(!a)return;
    aufnahme=null;
    clearTimeout(a.timer);
    a.stream?.getTracks().forEach(track=>track.stop());
    if(a.node){
      if(a.node.port)a.node.port.close();
      else a.node.onaudioprocess=null;
      a.node.disconnect();
    }
    a.ctx?.close().catch(()=>{});
  }
  function abbrechen(text){
    freigeben();zeigen();stand(text);
  }
  function start(){
    if(aufnahme){abbrechen('Aufnahme abgebrochen.');return}
    if(document.querySelector('#reiseSprache[aria-pressed=true]')){
      stand('Schalte zuerst die Sprachsteuerung aus.');return;
    }
    if(!navigator.mediaDevices?.getUserMedia){
      stand('Für das Mikrofon brauchst du eine sichere Verbindung und einen aktuellen Browser.');return;
    }
    ruhe();probe=null;zeichnen(null);
    const a=aufnahme={};
    $('Dauer').value=0;zeigen();stand('Erlaube den Mikrofonzugriff im Browser.');
    erfassen(a).catch(err=>{
      if(aufnahme!==a)return;
      abbrechen(err.name==='NotAllowedError'?'Zugriff verweigert. Prüfe die Mikrofonfreigabe im Browser.':
        'Mikrofon nicht verfügbar. Prüfe den Anschluss und versuche es erneut.');
    });
  }
  async function erfassen(a){
    const Audio=window.AudioContext||window.webkitAudioContext;
    const ctx=a.ctx=new Audio();
    const bereit=ctx.resume();
    // Livebegleiter pausiert über die gemeinsame Mikrofonanfrage und setzt
    // sich erst nach dem Ende dieser Spur fort.
    const anfrage=navigator.mediaDevices.getUserMedia({audio:{
      echoCancellation:false,noiseSuppression:false,autoGainControl:false,channelCount:1
    },video:false}).then(stream=>{
      if(aufnahme!==a){stream.getTracks().forEach(t=>t.stop());return}
      a.stream=stream;
      a.timer=setTimeout(()=>{if(aufnahme===a)abbrechen('Das Mikrofon ist nicht bereit. Versuche es erneut.')},6000);
      stream.getAudioTracks()[0].onended=()=>{
        if(aufnahme===a)abbrechen('Die Mikrofonverbindung wurde unterbrochen.');
      };
    });
    await Promise.all([bereit,anfrage]);
    if(aufnahme!==a)return;
    function erhalten(wert){
      if(aufnahme!==a)return;
      if(typeof wert==='number'){$('Dauer').value=wert;return}
      freigeben();
      probe=zuschnitt(wert,ctx.sampleRate,key);
      zeigen();zeichnen(probe);
      stand(probe?'Zugeschnitten · '+Math.round(probe.ton.length*1000/probe.hz)+' ms. Höre den Schlag vor dem Speichern an.':
        'Kein klarer Schlag. Rücke näher ans Mikrofon und versuche es in ruhiger Umgebung.');
    }
    if(quelle&&ctx.audioWorklet&&window.AudioWorkletNode){
      try{
        await ctx.audioWorklet.addModule(quelle);
        if(aufnahme!==a)return;
        a.node=new AudioWorkletNode(ctx,'gitarren-schlag',{channelCount:1,channelCountMode:'explicit'});
        a.node.port.onmessage=e=>erhalten(e.data);
      }catch(_){/* Ersatz für Browser ohne AudioWorklet. */}
    }
    if(aufnahme!==a)return;
    if(!a.node){
      const nehmen=sammler(ctx.sampleRate,erhalten);
      a.node=ctx.createScriptProcessor(2048,1,1);
      a.node.onaudioprocess=e=>nehmen(e.inputBuffer.getChannelData(0));
    }
    const stumm=ctx.createGain();stumm.gain.value=0;
    ctx.createMediaStreamSource(a.stream).connect(a.node).connect(stumm).connect(ctx.destination);
    stand('Jetzt einmal '+arten[key][0]+' spielen.');
    clearTimeout(a.timer);
    a.timer=setTimeout(()=>{if(aufnahme===a)abbrechen('Kein Mikrofonsignal. Versuche es erneut.')},4500);
  }
  $('Hoeren').onclick=()=>{
    ruhe();
    Sound.pad(key).catch(()=>stand('Ton nicht verfügbar.'));
  };
  $('Probe').onclick=async()=>{
    ruhe();
    try{
      const Audio=window.AudioContext||window.webkitAudioContext;
      const ctx=abspielen=new Audio();
      await ctx.resume();
      if(ctx!==abspielen||!probe)return;
      const ton=ctx.createBufferSource();
      ton.buffer=kopie(ctx,probe);
      ton.connect(ctx.destination);
      ton.onended=()=>{if(abspielen===ctx)ruhe()};
      ton.start();
    }catch(_){ruhe();stand('Vorschau konnte nicht starten.')}
  };
  async function sichern(d){
    const k=key;
    schreibt=true;zeigen();ruhe();
    try{
      await speichern(k,d);
      if(d)klaenge.set(k,d);else klaenge.delete(k);
      puffer.clear();
      probe=null;zeichnen(null);
      stand(d?'Deine Aufnahme für '+arten[k][0]+' ist jetzt aktiv.':'Der Standardklang ist wieder aktiv.');
    }catch(_){stand('Lokales Speichern nicht möglich. Prüfe die Website-Einstellungen und den freien Speicher.')}
    finally{schreibt=false;zeigen()}
  }
  $('Speichern').onclick=()=>{if(probe)sichern(probe)};
  $('Loeschen').onclick=()=>{
    if(confirm('Deinen '+arten[key][0]+' löschen und wieder den Standardklang verwenden?'))sichern(null);
  };
  $('Aufnahme').onclick=start;
  for(const b of tasten)b.onclick=()=>{
    if(key===b.dataset.ek)return;
    ruhe();key=b.dataset.ek;probe=null;zeichnen(null);zeigen();stand('');
  };
  oeffnen.onclick=()=>{
    if(document.querySelector('dialog[open]'))return;
    window.Studio?.stop();
    zeigen();stand('');
    dialog.showModal();
    bereit.then(zeigen);
  };
  function schliessen(){
    if(dialog.open)dialog.close();
    freigeben();ruhe();probe=null;zeichnen(null);
  }
  $('Zu').onclick=schliessen;
  dialog.addEventListener('cancel',schliessen);
  dialog.addEventListener('close',()=>{
    if(aufnahme||abspielen||probe)schliessen();
    document.querySelector('#mehr summary')?.focus({preventScroll:true});
  });
  window.addEventListener('pagehide',()=>{if(dialog.open)schliessen()});
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&dialog.open)schliessen()});
})();
