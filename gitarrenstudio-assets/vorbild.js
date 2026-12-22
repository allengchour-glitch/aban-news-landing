/* Hörvergleich am offiziellen Player. Erst durch einen Klick im Browser.
   Nur ein gewählter Tab ist zulässig. Der Bildkanal wird sofort beendet.
   Das Audio wird weder aufgenommen noch an einen Server geschickt. */
window.Vorbild=(()=>{
  'use strict';
  const $=id=>document.getElementById('vb'+id);
  const schlaege={
    K:['Kick','Setz den weichen Handballen neben dem Steg kurz auf. Lass ihn sofort zurückfedern.'],
    T:['Tap','Tipp mit Zeige- und Mittelfinger leicht auf das Schlagbrett.'],
    N:['Snare','Beide Fingerkuppen treffen das Schlagbrett gleichzeitig. Der Akzent bleibt kurz.'],
    S:['Slap','Dämpfe die Saiten locker mit der Greifhand. Der Daumen trifft kurz die tiefe E-Saite.'],
    X:['Snap','Dämpfe die tiefe E-Saite und lass sie mit dem Zeigefinger aus geringer Höhe los.']
  };
  const namen=['E','A','D','G','H','e'];
  function init(box){
    box.innerHTML=`
      <div class="vbKopf"><strong>Ton und Griff</strong><span id="vbLive">Hörvergleich</span></div>
      <div class="vbTasten">
        <button id="vbStart" type="button" aria-pressed="false" aria-describedby="vbInfo">Tab-Ton erkennen</button>
        <button id="vbClip" type="button">Clip wählen</button>
      </div>
      <p id="vbInfo"></p>
      <p role="status" id="vbStatus" hidden></p>
      <div id="vbSpur" role="group" aria-label="Letzte Vorschläge" hidden></div>
      <label class="vbWahl">Vergleichen<select id="vbWahl" aria-label="Griff oder Schlag vergleichen"></select></label>
      <div id="vbErgebnis" hidden>
        <div class="vbKopf"><strong id="vbTon"></strong><small id="vbArt"></small></div>
        <div id="vbHand" hidden></div>
        <div id="vbSaiten" role="group" aria-label="Saite wählen und anhören"></div>
        <p id="vbTipp"></p>
        <div class="vbTasten">
          <button type="button" id="vbSpielen">Vorspielen</button>
          <button type="button" id="vbUeben" aria-pressed="false" aria-controls="vbHand">3D-Griff</button>
        </div>
      </div>
      <details><summary>Was erkennt Daniel?</summary>
        <p>Einzeltöne und sieben offene Griffe in Standardstimmung. Die Lage ist ein Vorschlag. Kapo, Gesang, schnelle Läufe und eine Band können die Schätzung verfälschen. Kick, Tap, Snare, Slap und Snap kannst du zum Vergleich selbst auswählen.</p>
      </details>`;
    const wahl=$('Wahl'),start=$('Start'),hand=$('Hand');
    const AudioCtx=window.AudioContext||window.webkitAudioContext;
    const kann=!!(navigator.mediaDevices?.getDisplayMedia&&AudioCtx&&window.VorbildOhr);
    start.hidden=!kann;
    $('Info').textContent=kann?'Video starten, dann diesen Browser-Tab mit Ton teilen. Daniel analysiert nur den Ton auf diesem Gerät. Keine Aufnahme.':
      'Für die Tonanalyse hier einen Clip vom Gerät wählen. Oder unten die Griffe und Schläge anhören.';
    function meldung(s){$('Status').textContent=s;$('Status').hidden=!s}
    function gruppe(titel,werte){
      const g=document.createElement('optgroup');g.label=titel;
      for(const [k,v] of werte)g.append(new Option(v,k));
      wahl.append(g);
    }
    wahl.append(new Option('Griff oder Schlag wählen',''));
    gruppe('Gitarre',Object.keys(AkkordOhr.griffe).map(k=>[k,AkkordOhr.name(k)]));
    gruppe('Percussion',Object.entries(schlaege).map(([k,v])=>[k,v[0]]));
    let lauf=null, aktuell=null, kamera=null, ton=false, letzte=[];
    function ende(){
      const l=lauf;lauf=null;
      if(!l)return;
      clearInterval(l.timer);
      l.quelle?.disconnect();
      l.stream?.getTracks().forEach(t=>t.stop());
      l.ctx?.close().catch(()=>{});
      start.setAttribute('aria-pressed','false');
      start.textContent='Tab-Ton erkennen';
      $('Live').textContent='Hörvergleich';
    }
    function beispielAus(){if(ton){Sound.stop();ton=false}}
    function ausblenden(){
      kamera?.freigeben();kamera=null;
      hand.hidden=true;
      $('Ueben').setAttribute('aria-pressed','false');
    }
    function loeschen(){
      ende();beispielAus();ausblenden();meldung('');
      aktuell=null;letzte=[];wahl.value='';
      $('Ergebnis').hidden=$('Spur').hidden=true;
      $('Spur').replaceChildren();
    }
    const lage=k=>k.art==='griff'?window.GriffTrainer?.form?.(k.name):
      k.art==='ton'?window.SAITE.find(t=>t.string===k.saite&&t.fret===k.bund)?.pose:null;
    function zeigen(fokus=0){
      if(!kamera||!aktuell)return;
      const form=lage(aktuell);
      if(!form)return ausblenden();
      const saiten=Array(6).fill(0),bund=Array(6).fill(0);
      if(fokus){saiten[fokus-1]=1;bund[fokus-1]=+aktuell.tab[6-fokus]}
      try{
        kamera.zeichnen({blick:'links',von:form,nach:form,mix:1,fokus,spur:{saiten,bund},
          tippen:nr=>{if(aktuell?.tab?.[6-nr]!=='x')spielen(nr)}});
      }catch(_){ausblenden();meldung('Die 3D-Ansicht ist hier nicht verfügbar. Die Saiten bleiben spielbar.')}
    }
    async function spielen(saite=0){
      const k=aktuell;
      if(!k)return;
      ende();beispielAus();
      window.DanielCoach?.ruhe();
      const nr=saite||k.saite;
      if(nr&&k.tab[6-nr]==='x')return;
      ton=true;
      if(nr){
        const f=+k.tab[6-nr];
        $('Tipp').textContent='Saite '+nr+' · '+namen[6-nr]+' · '+(f?'Bund '+f:'leer');
        zeigen(nr);
      }else zeigen();
      meldung('Für den Vergleich das Video pausieren.');
      try{
        if(nr)await Sound.vorspiel([{griff:[[nr,+k.tab[6-nr]]],zeit:0,bis:1.6}]);
        else if(k.art==='griff')await Sound.griff(k.tab);
        else await Sound.pad(k.code);
      }catch(_){if(aktuell===k)meldung('Gitarrenton momentan nicht verfügbar.')}
    }
    function erklaeren(){
      if(!aktuell)return;
      const k=aktuell;
      ende();beispielAus();
      const text=k.art==='griff'?AkkordOhr.name(k.name)+'. '+[...k.tab].map((bund,i)=>
        bund==='x'?'':bund==='0'?'Saite '+(6-i)+' leer.':'Saite '+(6-i)+', Bund '+bund+'.').filter(Boolean).join(' '):
        k.art==='ton'?'Saite '+k.saite+(k.bund?', Bund '+k.bund+'.':' leer.'):schlaege[k.code][1];
      window.DanielCoach?.sage(text);
    }
    box.addEventListener('vorbild:erklaeren',erklaeren);
    box.addEventListener('vorbild:stopp',()=>{
      ende();beispielAus();meldung('Vergleich gestoppt. Das Video lässt sich im Player pausieren.');
    });
    function ausgabe(k,manuell=false){
      aktuell=k;
      wahl.value=manuell?k.code||k.name:'';
      $('Ergebnis').hidden=false;
      $('Art').textContent=manuell?'Zum Vergleich':'Vorschlag';
      const titel=k.art==='griff'?AkkordOhr.name(k.name):k.name;
      $('Ton').textContent=titel;
      const kurz=k.art==='ton'?'Saite '+k.saite+(k.bund?' · Bund '+k.bund:' · leer'):
        k.art==='griff'?'Bünde '+[...k.tab].join(' '):schlaege[k.code][1];
      window.DanielCoach?.hinweis((manuell?'Vergleich':'Vorschlag')+' · '+titel+' · '+kurz);
      const tasten=$('Saiten');tasten.replaceChildren();
      tasten.hidden=!k.tab;
      for(const [i,bund] of [...(k.tab||'')].entries()){
        const b=document.createElement('button');b.type='button';
        b.disabled=bund==='x';
        const s=document.createElement('span');s.textContent=namen[i];
        const wert=document.createElement('b');wert.textContent=b.disabled?'×':bund;
        b.append(s,wert);
        b.setAttribute('aria-label','Saite '+(6-i)+' '+namen[i]+(b.disabled?' auslassen':bund==='0'?' leer':' Bund '+bund));
        b.onclick=()=>spielen(6-i);tasten.append(b);
      }
      $('Tipp').textContent=k.art==='griff'?'Zahlen zeigen die Bünde. 0 bedeutet leer, × auslassen. Tippe eine Saite an.':
        k.art==='ton'?'Saite '+k.saite+' · '+namen[6-k.saite]+' · '+(k.bund?'Bund '+k.bund:'leer'):schlaege[k.code][1];
      $('Ueben').hidden=!lage(k);
      zeigen();
    }
    $('Spielen').onclick=()=>spielen();
    $('Ueben').onclick=()=>{
      if(kamera)return ausblenden();
      if(!aktuell||!lage(aktuell))return;
      hand.hidden=false;
      kamera=window.Handbild?.griffplatz?.(hand);
      if(!kamera){ausblenden();meldung('3D ist hier nicht verfügbar. Du kannst jede Saite einzeln anhören.');return}
      $('Ueben').setAttribute('aria-pressed','true');
      zeigen();
    };
    if(window.ResizeObserver)new ResizeObserver(()=>zeigen()).observe(hand);
    wahl.onchange=()=>{
      const k=wahl.value;
      ende();beispielAus();meldung('');
      if(!k){ausblenden();aktuell=null;$('Ergebnis').hidden=true;return}
      ausgabe(schlaege[k]?{art:'schlag',code:k,name:schlaege[k][0]}:{art:'griff',name:k,tab:AkkordOhr.griffe[k]},true);
    };
    function vorschlag(k){
      if(k.art==='ton')k={...k,tab:Array.from({length:6},(_,i)=>i===6-k.saite?String(k.bund):'x')};
      letzte=[...letzte.slice(-6),k];
      const spur=$('Spur');
      spur.hidden=false;
      spur.replaceChildren(...letzte.map(n=>{
        const b=document.createElement('button');b.type='button';b.textContent=n.name;
        b.onclick=()=>{ende();beispielAus();ausgabe(n);meldung('Zum Vergleichen das Video pausieren und „Vorspielen“ wählen.')};
        return b;
      }));
      ausgabe(k);
    }
    function messen(l,analyser){
      const daten=new Float32Array(analyser.fftSize);
      let vorher='',bestaetigt='',pausen=0;
      l.timer=setInterval(()=>{
        if(lauf!==l)return;
        if(!box.isConnected||box.closest('[hidden]')||!document.getElementById('stuecke').open){
          ende();return;
        }
        try{
          analyser.getFloatTimeDomainData(daten);
          const k=VorbildOhr.erkennen(daten,l.ctx.sampleRate);
          if(!k){
            vorher='';
            if(++pausen===7){
              pausen=0;bestaetigt='';
              const still=!daten.some(wert=>Math.abs(wert)>.0001);
              const text=still?'Kein Ton im Tab. Video starten und Stummschaltung im Player und im Tab prüfen.':
                'Kein klarer Gitarrenton. Im Video eine ruhige Stelle abspielen.';
              if($('Status').textContent!==text){
                $('Live').textContent='Höre zu …';
                meldung(text);
              }
            }
            return;
          }
          pausen=0;
          const id=k.art+':'+(k.midi??k.name);
          if(id===vorher&&id!==bestaetigt){
            bestaetigt=id;
            meldung('Vorschlag zum Nachspielen. Mit „Stopp“ die Freigabe beenden.');
            $('Live').textContent='Tab-Ton aktiv';
            vorschlag(k);
          }
          vorher=id;
        }catch(_){ende();meldung('Die Tonanalyse wurde beendet. Versuche einen lokalen Clip.')}
      },155);
    }
    start.onclick=async()=>{
      if(lauf){ende();meldung('Freigabe beendet.');return}
      if(!kann)return;
      loeschen();window.DanielCoach?.ruhe();Sound.stop();
      const l=lauf={};
      start.textContent='Abbrechen';start.setAttribute('aria-pressed','true');
      meldung('Nur den Tab mit dem Video wählen und „Tab-Audio teilen“ einschalten.');
      try{
        // Die Browserauswahl ist zwingend. Nie auf Bildschirm, Fenster oder Mikrofon ausweichen.
        l.ctx=new AudioCtx({sampleRate:48000});
        const bereit=l.ctx.resume().catch(()=>{});
        const stream=await navigator.mediaDevices.getDisplayMedia({
          video:{displaySurface:'browser'},audio:{suppressLocalAudioPlayback:false},
          selfBrowserSurface:'include',preferCurrentTab:true,systemAudio:'exclude',
          surfaceSwitching:'exclude',monitorTypeSurfaces:'exclude'
        });
        if(lauf!==l){stream.getTracks().forEach(t=>t.stop());return}
        l.stream=stream;
        const [video]=stream.getVideoTracks(),[audio]=stream.getAudioTracks();
        const tab=video?.getSettings?.().displaySurface==='browser';
        stream.getVideoTracks().forEach(t=>t.stop());
        if(!tab||!audio||audio.readyState!=='live'){
          ende();
          meldung(!tab?'Nur Browser-Tabs sind möglich. Die Freigabe wurde sofort beendet.':
            'Kein Tab-Ton verfügbar. Im Browser beim Freigeben den Ton einschalten oder einen Clip wählen.');
          return;
        }
        audio.addEventListener('ended',()=>{if(lauf===l){ende();meldung('Freigabe beendet.')}},{once:true});
        await bereit;
        if(lauf!==l)return;
        if(l.ctx.state!=='running')throw Error();
        l.quelle=l.ctx.createMediaStreamSource(stream);
        const analyser=l.ctx.createAnalyser();
        analyser.fftSize=16384;
        l.quelle.connect(analyser);
        start.textContent='Stopp';
        $('Live').textContent='Tab-Ton aktiv';
        meldung('Starte jetzt das Video. Ich suche nach klaren Tönen und Griffen.');
        messen(l,analyser);
      }catch(e){
        if(lauf!==l)return;
        ende();
        meldung(e.name==='NotAllowedError'||e.name==='AbortError'?
          'Keine Freigabe. Du kannst auch einen Clip wählen oder unten Griffe vergleichen.':
          'Tab-Ton ist hier nicht verfügbar. Wähle einen Clip vom Gerät.');
      }
    };
    $('Clip').onclick=()=>{ende();document.getElementById('mrDatei').click()};
    document.addEventListener('visibilitychange',()=>{
      if(document.hidden&&lauf){ende();meldung('Freigabe beim Verlassen des Tabs beendet.')}
    });
    document.getElementById('stuecke').addEventListener('close',loeschen);
    return {loeschen,stoppen:()=>{ende();beispielAus()}};
  }
  return Object.freeze({init});
})();
