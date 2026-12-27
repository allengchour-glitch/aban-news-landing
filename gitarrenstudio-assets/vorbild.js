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
  function init(box,uhr=()=>null){
    box.innerHTML=`
      <div class="vbKopf"><strong>Mit Daniel spielen</strong><span id="vbLive">Hörvergleich</span></div>
      <div class="vbTasten">
        <button id="vbStart" type="button" aria-pressed="false" aria-describedby="vbInfo">Daniel mitspielen lassen</button>
        <button id="vbClip" type="button">Clip wählen</button>
      </div>
      <div id="vbHand" hidden><span id="vbHinweis" hidden></span></div>
      <div id="vbKamera" role="group" aria-label="Kamera" hidden>
        <button type="button" data-blick="lehrer">Daniel</button>
        <button type="button" data-blick="links">Greifhand</button>
        <button type="button" data-blick="rechts">Schlaghand</button>
        <button type="button" data-blick="ich">Ich-Sicht</button>
      </div>
      <div id="vbTechnik" hidden></div>
      <div id="vbTraining" hidden></div>
      <p id="vbInfo"></p>
      <p role="status" id="vbStatus" hidden></p>
      <div id="vbFolge" hidden>
        <div id="vbZumOriginal" hidden>
          <button id="vbMitVideo" type="button" aria-pressed="false">Original mit Daniel</button>
          <select id="vbRate" aria-label="Tempo des Originals"><option value="0.5">50 %</option><option value="0.75">75 %</option><option value="1" selected>100 %</option></select>
        </div>
        <small id="vbDauer"></small>
        <div class="vbTasten">
          <button id="vbNach" type="button" aria-pressed="false">Folge vorspielen</button>
          <button id="vbHalb" type="button" aria-pressed="false">Halbes Tempo</button>
        </div>
      </div>
      <div id="vbSpur" role="group" aria-label="Letzte Vorschläge" hidden></div>
      <label class="vbWahl">Vergleichen<select id="vbWahl" aria-label="Griff oder Schlag vergleichen"></select></label>
      <div id="vbErgebnis" hidden>
        <div class="vbKopf"><strong id="vbTon"></strong><small id="vbArt"></small></div>
        <div id="vbSaiten" role="group" aria-label="Saite wählen und anhören"></div>
        <p id="vbTipp"></p>
        <div class="vbTasten">
          <button type="button" id="vbSpielen">Vorspielen</button>
          <button type="button" id="vbUeben" aria-pressed="false" aria-controls="vbHand">Daniel in 3D</button>
        </div>
      </div>
      <details><summary>Was erkennt Daniel?</summary>
        <p>Einzeltöne und sieben offene Griffe in Standardstimmung. Der Originalton kommt aus dem Video. Daniel folgt mit kurzer Verzögerung. Er schätzt die Griffposition aus dem Klang. Die Hände im Bild werden nicht erfasst. Die 3D-Hand deckt die ersten zwölf Bünde ab. Pfeile zeigen die geschätzte Anschlagrichtung. Ohne Pfeil spielt Daniel den Griff zum Üben abwärts. Zum Nachspielen behält Daniel bis zu 30 Sekunden als Noten im Arbeitsspeicher und spielt sie mit Gitarrenklängen vor. Kapo, Gesang, schnelle Läufe und eine Band können die Schätzung verfälschen. Korpusschläge sind je nach Gitarre schwer zu unterscheiden. Bei fehlenden Zeitangaben im Player ist nur Daniels Gitarrenvorschlag verfügbar.</p>
      </details>`;
    const wahl=$('Wahl'),start=$('Start'),hand=$('Hand');
    const AudioCtx=window.AudioContext||window.webkitAudioContext;
    const kann=!!(navigator.mediaDevices?.getDisplayMedia&&AudioCtx&&window.MitspielOhr);
    start.hidden=!kann;
    $('Info').textContent=kann?'Diesen Tab mit Ton teilen. Falls nötig, das Video starten. Nur der Ton wird hier auf dem Gerät analysiert. Keine Aufnahme.':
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
    let lauf=null, aktuell=null, kamera=null, ton=null, folge=[];
    let blick='lehrer',bild=0,pose=null;
    const training=Wechseltraining.neu($('Training'),{
      vorher(){
        ende();beispielAus();pause();kameraAn();meldung('');
      },
      wechsel:n=>ausgabe(n.k,false,true),
      zeichnen(k,t,jetzt,o){pose=[k,t,jetzt,o];zeichnen()},
      beendet(){zeigen();meldung('Wähle die nächste Stelle oder hör dir die ganze Folge an.')}
    });
    function ende(){
      const l=lauf;lauf=null;
      if(!l)return;
      clearInterval(l.timer);
      cancelAnimationFrame(bild);
      l.quelle?.disconnect();
      l.stream?.getTracks().forEach(t=>t.stop());
      l.ctx?.close().catch(()=>{});
      start.setAttribute('aria-pressed','false');
      start.textContent='Daniel mitspielen lassen';
      $('Live').textContent='Hörvergleich';
    }
    function beispielAus(){
      training.zu();
      if(!ton)return;
      if(ton.player){
        ton.player.befehl('pauseVideo');
        ton.player.befehl('setPlaybackRate',ton.rate);
        $('MitVideo').textContent='Original mit Daniel';
        $('MitVideo').setAttribute('aria-pressed','false');
      }
      cancelAnimationFrame(bild);
      Sound.stop();ton=null;
      $('Nach').setAttribute('aria-pressed','false');
      $('Halb').setAttribute('aria-pressed','false');
      $('Nach').textContent='Folge vorspielen';
      $('Halb').textContent='Halbes Tempo';
    }
    function ausblenden(){
      kamera?.schliessen();kamera=null;
      hand.hidden=$('Kamera').hidden=true;
      $('Ueben').setAttribute('aria-pressed','false');
    }
    function loeschen(){
      ende();beispielAus();ausblenden();meldung('');
      aktuell=pose=null;folge=[];$('Hinweis').hidden=true;wahl.value='';
      $('Ergebnis').hidden=$('Spur').hidden=$('Folge').hidden=true;
      $('Spur').replaceChildren();training.setzen([]);$('Technik').hidden=$('ZumOriginal').hidden=true;
    }
    function pause(){box.dispatchEvent(new Event('vorbild:pause'))}
    function zeichnen(){
      if(!kamera)return;
      try{
        const [k,t,jetzt,o]=pose||[null,0,0,{}];
        const passt=kamera.zeige(k,t,jetzt,{...o,blick});
        if(k&&!passt){
          $('Art').textContent='Lage ausserhalb der 3D-Ansicht';
          $('Hinweis').hidden=true;
        }
      }catch(_){ausblenden();meldung('3D ist hier nicht verfügbar. Die Saiten bleiben spielbar.')}
    }
    function kameraAn(){
      if(kamera)return;
      hand.hidden=false;
      try{kamera=window.MitspielHand?.oeffnen(hand)}catch(_){}
      if(!kamera){ausblenden();return}
      $('Ueben').setAttribute('aria-pressed','true');
      $('Kamera').hidden=false;
      for(const b of $('Kamera').children)b.setAttribute('aria-pressed',b.dataset.blick===blick);
      zeichnen();
    }
    for(const b of $('Kamera').children)b.onclick=()=>{
      blick=b.dataset.blick;
      for(const taste of $('Kamera').children)taste.setAttribute('aria-pressed',taste===b);
      zeichnen();
    };
    function zeigen(fokus=0){
      const tippen=nr=>{if(aktuell?.tab&&aktuell.tab[6-nr]!=='x')spielen(nr)};
      pose=[aktuell,0,.8,{tippen,fokus}];
      zeichnen();
    }
    // Im zweiten Durchgang kommt die Bewegung aus der erkannten Folge.
    // Pufferung, Haltepunkte, Tempo und Sprünge folgen der Medienzeit.
    function mitOriginal(){
      const player=uhr(),stopp=!!ton?.player;
      ende();beispielAus();
      if(stopp){meldung('Original pausiert.');return}
      if(!player||$('ZumOriginal').hidden)return;
      window.DanielCoach?.ruhe();kameraAn();
      const original=mitZeiten();
      if(original.length<2)return;
      const ab=original[0].video,bis=original.at(-1).video+1.2;
      const id=ton={player,rate:player.rate};
      $('MitVideo').textContent='Stopp';
      $('MitVideo').setAttribute('aria-pressed','true');
      player.befehl('setPlaybackRate',Number($('Rate').value));
      player.befehl('seekTo',Math.max(0,ab-.45),true);
      player.befehl('playVideo');
      let start=performance.now(),vorige=null,bereit=false,stand=-1;
      meldung('Originalton · Daniel bereitet den nächsten Griff vor.');
      function frame(){
        if(id!==ton)return;
        const t=player.zeit();
        if(t!=null&&player.status===1&&t>=ab-1.7&&t<ab+1.25)bereit=true;
        if(!bereit||t==null){
          if(performance.now()-start>5500){
            beispielAus();meldung('Der Player meldet keine passende Zeit. Nutze „Folge vorspielen“.');return;
          }
        }else{
          start=performance.now();
          if(t>=bis||player.status===0||t<ab-2){
            beispielAus();meldung('Ausschnitt beendet. Du kannst ihn auch langsamer üben.');return;
          }
          if(t!==vorige){
            vorige=t;
            let i=0;
            while(original[i+1]?.video<=t)i++;
            const {k,video}=original[i],danach=original[i+1];
            if(i!==stand){ausgabe(k,false,true);stand=i}
            pose=[k,video,t,{vorher:original[i-1]?.k,danach:danach?.k,wechsel:danach?.video}];
            zeichnen();
          }
        }
        bild=requestAnimationFrame(frame);
      }
      bild=requestAnimationFrame(frame);
    }
    $('MitVideo').onclick=mitOriginal;
    $('Rate').onchange=()=>ton?.player?.befehl('setPlaybackRate',Number($('Rate').value));
    // Originalzeit zwischen den Einsätzen bewahren, auch bei Wiederholungen
    // desselben Griffs. Zum Einüben nur die Noten mit Gitarrensamples spielen.
    async function vorspiel(liste,taste=null,tempo=1){
      const stopp=taste&&ton?.taste===taste;
      ende();beispielAus();window.DanielCoach?.ruhe();
      if(stopp){zeigen();meldung('Wiederholung gestoppt.');return}
      pause();
      const id=ton={taste};
      if(taste){
        taste.setAttribute('aria-pressed','true');
        taste.textContent='Stopp';
        kameraAn();
      }
      const noten=liste.map(({k,zeit,halten})=>({k,halten,t:(zeit-liste[0].zeit)/tempo}));
      const dauer=noten.at(-1).t+1.45;
      const plan=noten.map(({k,t},i)=>Spieltechnik.klang(k,t,Math.min(t+1.8,noten[i+1]?.t??dauer),tempo));
      meldung('Daniel spielt mit Gitarrenklängen vor. Falls das Original weiterläuft, im Player pausieren.');
      try{
        const start=await Sound.vorspiel(plan);
        if(ton!==id)return;
        if(start==null){beispielAus();return}
        let i=0;
        function schritt(){
          if(ton!==id)return;
          const jetzt=Sound.audible()-start;
          if(jetzt>=dauer){beispielAus();zeigen();meldung('Dein Einsatz. Spiel die Stelle mit der Gitarre nach.');return}
          while(noten[i+1]?.t<=jetzt)i++;
          const {k,t,halten}=noten[i],n=noten[i+1];
          if(taste&&aktuell!==k)ausgabe(k,false,true);
          pose=[k,t*tempo,jetzt*tempo,{halten,vorher:halten||noten[i-1]?.k,danach:n?.k,wechsel:n?n.t*tempo:Infinity}];
          zeichnen();
          bild=requestAnimationFrame(schritt);
        }
        schritt();
      }catch(_){if(ton===id){beispielAus();meldung('Gitarrenton momentan nicht verfügbar.')}}
    }
    $('Nach').onclick=()=>vorspiel(folge,$('Nach'));
    $('Halb').onclick=()=>vorspiel(folge,$('Halb'),.5);
    function spielen(saite=0){
      const k=aktuell;
      if(!k)return;
      if(k.art==='ton')return vorspiel([{k,halten:k,zeit:0}]);
      const nr=saite;
      if(nr&&k.tab[6-nr]==='x')return;
      if(nr){
        const bund=+k.tab[6-nr];
        $('Tipp').textContent='Saite '+nr+' · '+namen[6-nr]+' · '+(bund?'Bund '+bund:'leer');
        return vorspiel([{k:{art:'ton',saite:nr,bund,tab:Array.from(k.tab,(b,i)=>i===6-nr?b:'x')},halten:k,zeit:0}]);
      }
      return vorspiel([{k,zeit:0}]);
    }
    function erklaeren(){
      if(!aktuell)return;
      const k=aktuell;
      ende();beispielAus();pause();
      const text=k.art==='griff'?Spieltechnik.ansage(null,k):
        k.art==='ton'?'Saite '+k.saite+(k.bund?', Bund '+k.bund+'.':' leer.'):schlaege[k.code][1];
      window.DanielCoach?.sage(text);
    }
    box.addEventListener('vorbild:erklaeren',erklaeren);
    box.addEventListener('vorbild:stopp',()=>{
      ende();beispielAus();pause();meldung('Mitspielen gestoppt.');
    });
    function ausgabe(k,manuell=false,bewegt=false){
      aktuell=k;
      wahl.value=manuell?k.code||k.name:'';
      $('Ergebnis').hidden=false;
      $('Art').textContent=manuell?'Zum Vergleich':'Vorschlag';
      const titel=k.art==='griff'?AkkordOhr.name(k.name):k.name;
      $('Ton').textContent=titel;
      $('Technik').textContent=Spieltechnik.anweisung(k);
      $('Technik').hidden=false;
      const kurz=k.art==='ton'?'Saite '+k.saite+(k.bund?' · Bund '+k.bund:' · leer'):
        k.art==='griff'?'Bünde '+[...k.tab].join(' '):schlaege[k.code][1];
      $('Hinweis').textContent=titel+(k.art==='griff'?'  ·  '+[...k.tab].join(' ').replaceAll('x','×'):k.art==='ton'?'  ·  '+kurz:'');
      $('Hinweis').hidden=false;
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
      $('Ueben').hidden=!window.MitspielHand?.lage(k)&&!kamera;
      if(!bewegt)zeigen();
    }
    $('Spielen').onclick=()=>spielen();
    $('Ueben').onclick=()=>{
      if(kamera)return ausblenden();
      if(!aktuell)return;
      if(!lauf&&!ton)blick='links';
      kameraAn();
      if(!kamera)meldung('3D ist hier nicht verfügbar. Du kannst jede Saite einzeln anhören.');
    };
    if(window.ResizeObserver)new ResizeObserver(zeichnen).observe(hand);
    wahl.onchange=()=>{
      const k=wahl.value;
      ende();beispielAus();meldung('');
      if(!k){ausblenden();aktuell=pose=null;$('Ergebnis').hidden=$('Technik').hidden=true;return}
      ausgabe(schlaege[k]?{art:'schlag',code:k,name:schlaege[k][0]}:{art:'griff',name:k,tab:AkkordOhr.griffe[k]},true);
    };
    function mitZeiten(){
      // Nach einem Ladehalt oder Zeitsprung nur zusammenhängende
      // Einsätze zum Original spielen. Alle übrigen bleiben zum Üben.
      let ab=folge.length;
      while(ab>0&&Number.isFinite(folge[ab-1].video)&&
        (ab===folge.length||folge[ab-1].video<folge[ab].video))ab--;
      return folge.slice(ab);
    }
    function vorschlag(k,zeit,video){
      if(k.art==='ton')k={...k,tab:Array.from({length:6},(_,i)=>i===6-k.saite?String(k.bund):'x')};
      const letzteZeit=folge.at(-1)?.video;
      if(video!=null&&letzteZeit!=null&&video<=letzteZeit)folge=[];
      folge.push({k,zeit,video});
      while(folge.length>128||zeit-folge[0].zeit>30)folge.shift();
      Spieltechnik.planen(folge);
      training.setzen(folge);
      $('Folge').hidden=folge.length<2;
      $('ZumOriginal').hidden=mitZeiten().length<2;
      $('Dauer').textContent=folge.length+' Einsätze · '+Math.ceil(zeit-folge[0].zeit)+' s · Gitarrenvorschlag';
      const letzte=folge.slice(-7).map(e=>e.k);
      const spur=$('Spur');
      spur.hidden=false;
      spur.replaceChildren(...letzte.map(n=>{
        const b=document.createElement('button');b.type='button';b.textContent=(n.art==='griff'&&n.auf!=null?(n.auf?'↑ ':'↓ '):'')+n.name;
        b.onclick=()=>{
          ende();beispielAus();pause();ausgabe(n);
          training.setzen(folge,folge.findIndex(e=>e.k===n));
          meldung('Zum Üben des Übergangs „Wechsel üben“ wählen.');
        };
        return b;
      }));
      ausgabe(k,false,true);
      return k;
    }
    function messen(l,analyser){
      const daten=new Float32Array(analyser.fftSize);
      const ohr=MitspielOhr.neu(l.ctx.sampleRate);
      let zuletzt=0,geprueft=0;
      function anschlag(k,vorher,t){
        cancelAnimationFrame(bild);
        // Im Livebetrieb ist der Ton schon zu hören. Nur eine kurze
        // Ansetzbewegung zeigen und keine zweite Tonspur dazumischen.
        const kontakt=t+.074;
        function schritt(){
          if(lauf!==l)return;
          const jetzt=l.ctx.currentTime;
          pose=[k,kontakt,jetzt,{vorher,anlauf:.074}];
          zeichnen();
          if(jetzt-kontakt<1.05)bild=requestAnimationFrame(schritt);
        }
        schritt();
      }
      l.timer=setInterval(()=>{
        if(lauf!==l)return;
        if(!box.isConnected||box.closest('[hidden]')||!document.getElementById('stuecke').open){
          ende();return;
        }
        try{
          analyser.getFloatTimeDomainData(daten);
          const t=l.ctx.currentTime;
          const treffer=ohr.schritt(daten,t);
          if(treffer){
            const vorher=aktuell;
            const player=uhr(),jetzt=player?.zeit(),alter=t-treffer.zeit;
            const video=jetzt!=null&&player.status===1?Math.max(0,jetzt-alter*player.rate):null;
            const probe=daten.subarray(Math.max(0,daten.length-Math.round(alter*l.ctx.sampleRate)));
            const dynamik=treffer.k.art==='schlag'?{}:Anschlag.analyse(probe,l.ctx.sampleRate,treffer.k);
            const k=vorschlag({...treffer.k,...dynamik},treffer.zeit,video);
            zuletzt=t;
            $('Live').textContent='Originalton aktiv';
            meldung('Griff aus dem Klang geschätzt. Daniel folgt mit kurzer Verzögerung.');
            anschlag(k,vorher,t);
          }else if(t-zuletzt>1.55&&t-geprueft>.65){
            geprueft=t;
            const pause=!daten.some(wert=>Math.abs(wert)>.0001);
            $('Live').textContent='Höre zu …';
            const text=pause?'Kein Ton im Tab. Video starten und Stummschaltung prüfen.':
              aktuell?'Ich warte auf den nächsten Anschlag.':'Kein klarer Anschlag. Probiere eine Stelle mit der Gitarre allein.';
            if($('Status').textContent!==text)meldung(text);
          }
        }catch(_){ende();meldung('Die Tonanalyse wurde beendet. Versuche einen lokalen Clip.')}
      },45);
    }
    start.onclick=async()=>{
      if(lauf){ende();pause();meldung('Freigabe beendet.');return}
      if(!kann)return;
      blick='lehrer';loeschen();window.DanielCoach?.ruhe();Sound.stop();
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
        box.dispatchEvent(new Event('vorbild:start'));
        meldung('Falls das Video noch steht, im Player auf Start drücken.');
        messen(l,analyser);
        kameraAn();
        if(!kamera)meldung('Ton aktiv. 3D ist hier nicht verfügbar. Du siehst die Bünde unter dem Video.');
      }catch(e){
        if(lauf!==l)return;
        ende();
        meldung(e.name==='NotAllowedError'||e.name==='AbortError'?
          'Keine Freigabe. Du kannst auch einen Clip wählen oder unten Griffe vergleichen.':
          'Tab-Ton ist hier nicht verfügbar. Wähle einen Clip vom Gerät.');
      }
    };
    $('Clip').onclick=()=>{ende();beispielAus();document.getElementById('mrDatei').click()};
    document.addEventListener('visibilitychange',()=>{
      if(document.hidden&&(lauf||ton||training.offen)){ende();beispielAus();meldung('Beim Verlassen des Tabs gestoppt.')}
    });
    document.getElementById('stuecke').addEventListener('close',loeschen);
    return {loeschen,stoppen:()=>{ende();beispielAus()}};
  }
  return Object.freeze({init});
})();
