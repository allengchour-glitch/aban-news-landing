/* Kamera, lokale Sicherung und freiwillige Übernahme vom zweiten Gerät.
   Die Vermittlung sieht ausschliesslich Verbindungsdaten. */
window.FokusPaar=(()=>{
  'use strict';
  let current;
  const route='/api/daniel-paar',limit=48*1024;
  const size=s=>new Blob([s]).size;
  const release=stream=>stream?.getTracks().forEach(track=>track.stop());
  const close=()=>current?.();
  function open({video,exportieren,importieren,beendet,nurStand=false}){
    close();
    const dialog=document.createElement('dialog');
    dialog.id='fokusPaar';
    dialog.setAttribute('aria-labelledby','fpTitel');
    dialog.innerHTML=`
      <style>
      #fokusPaar{box-sizing:border-box;width:min(440px,94vw);max-height:90dvh;overflow:auto;background:#10241f;color:#f6fff6;border:1px solid #426355;border-radius:22px;padding:20px;margin:auto;font:16px/1.4 system-ui,sans-serif}
      #fokusPaar::backdrop{background:#04100dc9}
      #fokusPaar [hidden]{display:none!important}
      #fokusPaar h2{font-size:20px;line-height:1.2;margin:0}
      #fokusPaar p{color:#cfdfd7;font-size:14px;margin:10px 0}
      #fokusPaar [role=status]{color:#d7ffac;margin-bottom:0}
      #fokusPaar .fp-row{display:flex;align-items:center;gap:8px;justify-content:space-between;margin:0 0 10px}
      #fokusPaar .fp-row button{flex:1;padding:9px 6px}
      #fokusPaar button,#fokusPaar input{font:600 15px system-ui;width:100%;min-height:46px;box-sizing:border-box;border-radius:12px;border:1px solid #527063;color:inherit;background:#1e3931;white-space:normal;padding:10px;cursor:pointer}
      #fokusPaar input{font-size:16px;min-width:0;flex:2;background:#0c1a17;cursor:text}
      #fokusPaar input::placeholder{color:#bfcec7}
      #fokusPaar #fpEnde{max-width:46px;font-size:20px}
      #fokusPaar .fp-hell{color:#12211c;background:#d2f993}
      #fokusPaar :disabled{opacity:.5;cursor:wait}
      #fokusPaar summary{cursor:pointer;min-height:44px;display:flex;align-items:center;font-weight:600}
      #fokusPaar summary:before{content:'＋';padding-right:8px;color:#9ceaca}
      #fokusPaar details[open] summary:before{content:'−'}
      #fokusPaar details{border-top:1px solid #3d5a50;margin-top:10px}
      #fokusPaar output{display:block;text-align:center;font-size:clamp(18px,6vw,26px);letter-spacing:1px;font-weight:700;font-variant-numeric:tabular-nums}
      </style>
      <div class="fp-row"><h2 id="fpTitel">Kamera &amp; Lernstand</h2><button type="button" aria-label="Schliessen" id="fpEnde">×</button></div>
      <div id="fpLokal"><button class="fp-hell" id="fpSpiegel">Kamera hier einschalten</button>
      <p>Nur du siehst das Bild. Die Vorschau hat keinen Ton.</p></div>
      <details id="fpZwei"><summary>Zweites Gerät koppeln</summary>
        <div id="fpStart">
          <p>Öffne das Studio auf beiden Geräten im selben WLAN. Der PC zeigt den Code. Am Handy gibst du ihn ein.</p>
          <button id="fpErstellen">Code anzeigen</button>
          <p>Oder am Handy</p>
          <div class="fp-row"><input id="fpCode" aria-label="Einmalcode vom PC" autocomplete="off" inputmode="numeric" maxlength="16" placeholder="12 Ziffern"><button id="fpJoin">Koppeln</button></div>
          <p>Der Server vermittelt zwei Geräte. Kamera und Lernstand teilst du erst nach der Kopplung direkt mit der Gegenseite.</p>
        </div>
        <output id="fpNummer" hidden></output>
        <div id="fpPaar" hidden>
          <button id="fpSenden" class="fp-hell">Handykamera am PC zeigen</button>
          <p id="fpAnnahme">Starte am Handy die Kamera oder sende den Lernstand.</p>
          <button id="fpUebertragen">Lernstand senden</button>
        </div>
      </details>
      <details id="fpDateien"><summary>Lernstand sichern oder laden</summary>
        <div class="fp-row"><button id="fpSpeichern">Datei sichern</button><button id="fpLaden">Datei öffnen</button></div>
        <input type="file" accept=".json,application/json" id="fpDatei" hidden>
      </details>
      <p role="status" id="fpHinweis"></p>
      <div id="fpPruefen" hidden>
        <p>Die Übernahme kann deinen bisherigen Lernstand ersetzen. Du kannst ihn vorher als Datei sichern.</p>
        <div class="fp-row"><button id="fpNein">Verwerfen</button><button class="fp-hell" id="fpJa">Übernehmen</button></div>
      </div>`;
    const el=id=>dialog.querySelector('#fp'+id);
    const say=t=>{el('Hinweis').textContent=t};
    const alive=()=>current===end;
    const tell=()=>beendet?.();
    const abort=new AbortController();
    let pc=null,stream,remote,channel,credential,wait,deadline,incoming,visible=false;
    const snapshot=()=>{
      const raw=JSON.stringify({format:'Daniel-Unterricht-1',stand:exportieren()});
      if(size(raw)>limit)throw Error();
      return raw;
    };
    function review(raw){
      if(!alive()||incoming)return;
      try{
        if(typeof raw!=='string'||size(raw)>limit)throw Error();
        const value=JSON.parse(raw,(k,v)=>{if(['__proto__','constructor','prototype'].includes(k))throw Error();return v});
        if(value?.format!=='Daniel-Unterricht-1'||!value.stand||typeof value.stand!=='object'||Array.isArray(value.stand))throw Error();
        incoming=value.stand;
        el('Pruefen').hidden=false;say('Ein Lernstand ist bereit.');el('Pruefen').scrollIntoView({block:'nearest'});
      }catch{say('Die Datei ist kein gültiger Daniel-Lernstand.')}
    }
    el('Speichern').onclick=()=>{
      try{
        const url=URL.createObjectURL(new Blob([snapshot()],{type:'application/json'}));
        const a=document.createElement('a');a.href=url;a.download='Daniel-Lernstand.json';a.click();
        setTimeout(()=>URL.revokeObjectURL(url),30000);
      }catch{say('Der Lernstand lässt sich gerade nicht speichern.')}
    };
    el('Laden').onclick=()=>el('Datei').click();
    el('Datei').onchange=async e=>{
      const file=e.target.files[0];e.target.value='';
      if(!file)return;
      try{if(file.size>limit)throw Error();review(await file.text())}
      catch{say('Bitte eine kleine JSON-Datei aus dem Unterricht wählen.')}
    };
    el('Nein').onclick=()=>{incoming=null;el('Pruefen').hidden=true;say('Der bisherige Stand bleibt erhalten.')};
    el('Ja').onclick=()=>{
      const next=incoming;incoming=null;el('Pruefen').hidden=true;
      try{if(next&&importieren(next)){say('Lernstand übernommen.');return}}catch{}
      say('Dieser Stand passt nicht zur Stunde.');
    };
    function end(){
      if(!alive())return;
      current=null;clearTimeout(wait);clearTimeout(deadline);
      abort.abort();
      if(credential)fetch(route,{method:'POST',body:JSON.stringify({...credential,action:'cancel'}),
        headers:{'Content-Type':'application/json'},mode:'same-origin',credentials:'omit',keepalive:true}).catch(()=>{});
      channel?.close();pc?.close();release(stream);release(remote);
      if(video){video.srcObject=null;video.hidden=true}
      dialog.close();dialog.remove();tell();
    }
    current=end;
    el('Ende').onclick=end;
    dialog.oncancel=e=>{e.preventDefault();end()};
    dialog.onclose=()=>{if(!visible)end()};
    window.addEventListener('pagehide',end,{once:true,signal:abort.signal});
    function show(source){
      if(!alive()){release(source);return}
      visible=true;
      video.playsInline=true;video.muted=true;video.srcObject=source;video.hidden=false;
      source.getVideoTracks()[0].addEventListener('ended',end,{once:true,signal:abort.signal});
      video.play().catch(()=>{if(alive())end()});
      dialog.close();tell();
    }
    async function camera(send){
      const button=el(send?'Senden':'Spiegel');
      const target=pc;
      button.disabled=true;el('Zwei').hidden=!send;say('Warte auf die Kamerafreigabe …');
      try{
        const local=await navigator.mediaDevices.getUserMedia({audio:false,video:{
          facingMode:{ideal:send?'environment':'user'},width:{ideal:960},height:{ideal:540},frameRate:{ideal:24,max:30}}});
        if(!alive()||(send&&target!==pc)){release(local);return}
        stream=local;
        if(send){
          const sender=pc.getTransceivers().find(t=>t.receiver.track.kind==='video').sender;
          await sender.replaceTrack(local.getVideoTracks()[0]);
          channel.send('kamera');
        }
        show(local);
      }catch{
        if(!alive())return;
        release(stream);button.disabled=false;el('Zwei').hidden=false;
        say('Kamera nicht verfügbar. Prüfe die Freigabe und öffne das Studio über HTTPS.');
      }
    }
    el('Spiegel').onclick=()=>camera(false);
    el('Senden').onclick=()=>camera(true);
    el('Uebertragen').onclick=()=>{
      try{channel.send(snapshot());say('Lernstand gesendet. Bestätige ihn am anderen Gerät.')}
      catch{say('Der Lernstand konnte nicht übertragen werden.')}
    };
    async function request(action,body={}){
      const reply=await fetch(route,{method:'POST',headers:{'Content-Type':'application/json'},
        signal:abort.signal,body:JSON.stringify({action,...body}),cache:'no-store',credentials:'omit',mode:'same-origin'});
      if(reply.status===410)throw Error('code');
      if(reply.status===429)throw Error('limit');
      if(!reply.ok||!reply.headers.get('content-type')?.includes('application/json'))throw Error('server');
      return reply.json();
    }
    function fail(e){
      if(!alive())return;
      if(visible||stream){end();return}
      const reasons={code:'Code abgelaufen oder belegt. Erstelle einen neuen.',limit:'Zu viele Versuche. Warte zwei Minuten.',
        netz:'Dein Netzwerk oder Browser unterstützt hier keine Direktverbindung. Kamera und Datei funktionieren lokal.',
        server:'Die Kopplung ist hier noch nicht eingerichtet. Kamera und Datei funktionieren auch lokal.'};
      const msg=reasons[e?.message]||'Kopplung fehlgeschlagen. Versuche dasselbe WLAN oder übertrage eine Datei.';
      clearTimeout(wait);clearTimeout(deadline);
      if(channel){channel.onclose=null;channel.close()}
      if(pc){pc.onconnectionstatechange=null;pc.close()}
      release(remote);remote=channel=pc=credential=null;el('Senden').disabled=false;
      el('Start').hidden=false;el('Lokal').hidden=false;el('Paar').hidden=true;el('Nummer').hidden=true;say(msg);
    }
    function connect(data,host){
      channel=data;
      channel.onopen=()=>{
        if(!alive())return;
        clearTimeout(deadline);credential=null;
        el('Nummer').hidden=true;el('Paar').hidden=false;el('Senden').hidden=host;
        el('Annahme').textContent=host?'Warte auf die Kamera am Handy oder sende deinen Lernstand.':'Das Kamerabild geht ohne Ton direkt an den PC.';
        say('Gekoppelt. Schliessen trennt die Verbindung.');
      };
      channel.onclose=()=>fail();
      if(data.readyState==='open')data.onopen();
      channel.onmessage=({data})=>{
        if(data==='kamera'&&host&&remote&&!visible){show(remote);return}
        if(!visible)review(data);
      };
    }
    async function description(link){
      await link.setLocalDescription();
      if(link.iceGatheringState!=='complete')await new Promise(resolve=>{
        const ready=()=>{if(link.iceGatheringState==='complete'){clearTimeout(timeout);resolve()}};
        const timeout=setTimeout(resolve,4000);
        link.addEventListener('icegatheringstatechange',ready);
        ready();
      });
      const sdp=link.localDescription?.sdp||'';
      if(!/^a=candidate:/m.test(sdp))throw Error('netz');
      return sdp;
    }
    async function pair(host){
      const code=el('Code').value.replace(/[\s-]/g,'');
      if(!host&&!/^\d{12}$/.test(code)){say('Gib die zwölf Ziffern vom PC ein.');return}
      if(!window.RTCPeerConnection||!window.isSecureContext){say('Für die Kopplung brauchst du einen aktuellen Browser mit HTTPS.');return}
      el('Start').hidden=true;el('Lokal').hidden=true;say('Verbinde Geräte …');
      let link=null;
      try{
        pc=link=new RTCPeerConnection({iceServers:[]});
        const valid=()=>alive()&&link===pc;
        deadline=setTimeout(()=>{if(valid())fail(Error('code'))},120000);
        link.onconnectionstatechange=()=>{if(valid()&&['failed','disconnected','closed'].includes(link.connectionState))fail()};
        if(host){
          link.addTransceiver('video',{direction:'recvonly'});
          link.ontrack=e=>{if(valid()&&e.track.kind==='video')remote=new MediaStream([e.track])};
          connect(link.createDataChannel('Lernstand'),true);
          const offer=await description(link);if(!valid())return;
          const created=await request('create',{offer});if(!valid())return;
          credential=created;
          el('Nummer').textContent=created.code.match(/.{4}/g).join(' ');
          el('Nummer').hidden=false;say('Nur für dein Handy. Der Code gilt zwei Minuten.');
          const poll=async()=>{
            try{
              const {answer}=await request('poll',created);
              if(!valid())return;
              if(answer){credential=null;await link.setRemoteDescription({type:'answer',sdp:answer});say('Warte auf das Handy …')}
              else wait=setTimeout(poll,1300);
            }catch(e){if(valid())fail(e)}
          };
          wait=setTimeout(poll,1100);
        }else{
          const {offer,token}=await request('join',{code});if(!valid())return;
          credential={code,token};
          link.ondatachannel=({channel:c})=>{if(valid())connect(c,false)};
          await link.setRemoteDescription({type:'offer',sdp:offer});
          link.getTransceivers().find(t=>t.receiver.track.kind==='video').direction='sendonly';
          const answer=await description(link);if(!valid())return;
          await request('answer',{code,token,answer});
        }
      }catch(e){if(alive()&&link===pc)fail(e)}
    }
    el('Erstellen').onclick=()=>pair(true);
    el('Join').onclick=()=>pair(false);
    el('Code').onkeydown=e=>{if(e.key==='Enter')pair(false)};
    if(nurStand){
      el('Titel').textContent='Lernstand';
      el('Lokal').hidden=el('Zwei').hidden=true;
      el('Dateien').open=true;
      const info=document.createElement('p');
      info.textContent='Du sicherst den aktuellen Schritt oder die Übung mit Takt und gemessenen Runden. Name und Einstellungen bleiben hier.';
      el('Dateien').before(info);
    }
    document.body.append(dialog);dialog.showModal();
  }
  return Object.freeze({open,close});
})();
