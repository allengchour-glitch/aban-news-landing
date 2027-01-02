// Eine kurze, ausdrücklich gestartete Tonaufnahme. Kein Zugriff auf den Player.
window.FokusHoerprobe=(()=>{
 'use strict';
 const minimum=8,maximum=30;
 const tipp='Spiel die Stelle auf einem zweiten Gerät ab. Das Mikrofon hört 8 bis 30 Sekunden mit. Die Aufnahme bleibt hier.';
 function fehler(e){
   if(['NotAllowedError','SecurityError'].includes(e?.name))return 'Das Mikrofon ist gesperrt. Erlaube den Zugriff im Browser oder wähle eine Datei.';
   if(e?.name==='NotFoundError')return 'Kein Mikrofon gefunden. Du kannst eine Aufnahme als Datei wählen.';
   if(e?.name==='NotReadableError')return 'Das Mikrofon ist gerade belegt. Schliesse andere Aufnahmen und versuche es erneut.';
   return 'Ich konnte den Ton nicht aufnehmen. Versuche es erneut oder wähle eine Datei.';
 }
 function schliessen(stream){stream?.getTracks().forEach(t=>t.stop())}
 function zeige(box,uebernehmen){
   if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder)return ()=>{};
   const dialog=box.closest('dialog'),feld=document.createElement('section');
   feld.id='fhProbe';feld.className='fGruppe';
   feld.setAttribute('aria-label','Lied über das Mikrofon erkennen');
   feld.innerHTML=`<button id="fhStart" type="button" aria-describedby="fhText">Über Mikrofon erkennen</button>
     <p id="fhText" role="status"></p>`;
   box.append(feld);
   const taste=feld.querySelector('#fhStart'),text=feld.querySelector('#fhText');
   const abbrechen=document.createElement('button'),zeit=document.createElement('span');
   abbrechen.id='fhAbbrechen';abbrechen.type='button';abbrechen.textContent='Abbrechen';
   zeit.id='fhZeit';zeit.setAttribute('role','timer');
   text.textContent=tipp;
   let lauf;
   function offen(){return feld.isConnected&&!document.hidden&&(!dialog||dialog.open)}
   function ende(info=tipp){
     const a=lauf;
     if(!a)return;
     lauf=null;clearTimeout(a.frist);clearInterval(a.tick);
     if(a.rec){
       a.rec.onstop=a.rec.onerror=a.rec.ondataavailable=null;
       try{if(a.rec.state!=='inactive')a.rec.stop()}catch{}
     }
     schliessen(a.stream);
     taste.disabled=false;taste.textContent='Über Mikrofon erkennen';
     taste.classList.remove('fHaupt');abbrechen.remove();text.textContent=info;
   }
   function auswerten(a){
     if(lauf!==a||a.fertig||!a.rec||performance.now()-a.ab<minimum*1000)return;
     a.fertig=true;clearInterval(a.tick);clearTimeout(a.frist);
     taste.disabled=true;taste.textContent='Auswerten …';
     text.textContent='Die Aufnahme wird abgeschlossen.';
     a.frist=setTimeout(()=>ende(fehler()),6000);
     try{
       a.rec.stop();
       schliessen(a.stream);a.stream=null;
     }catch(e){ende(fehler(e))}
   }
   async function starten(){
     if(!offen()||lauf)return;
     const a=lauf={};
     taste.disabled=true;taste.textContent='Mikrofon öffnen …';taste.after(abbrechen);
     text.textContent='Bitte erlaube den Mikrofonzugriff für diese Aufnahme.';
     try{
       const stream=await navigator.mediaDevices.getUserMedia({
         audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false},video:false
       });
       // Die Freigabe kann erst nach Abbruch oder nach dem Schliessen eintreffen.
       if(lauf!==a||!offen()){schliessen(stream);if(lauf===a)ende();return}
       a.stream=stream;
       const ton=stream.getAudioTracks()[0];
       if(!ton||ton.readyState==='ended')throw Error();
       const teile=[],rec=a.rec=new MediaRecorder(stream);
       ton.onended=()=>{
         if(lauf===a&&!a.fertig)ende('Das Mikrofon wurde unterbrochen. Starte die Aufnahme erneut.');
       };
       rec.onerror=e=>{if(lauf===a)ende(fehler(e.error))};
       rec.ondataavailable=e=>{if(lauf===a&&e.data?.size)teile.push(e.data)};
       rec.onstop=()=>{
         if(lauf!==a)return;
         if(!a.fertig||!offen()||!teile.length){ende('Keine Aufnahme erhalten. Versuche es erneut.');return}
         try{
           const type=teile[0].type||rec.mimeType||'audio/webm';
           const ext=/mp4/i.test(type)?'m4a':/ogg/i.test(type)?'ogg':'webm';
           const datei=new File(teile,'Hoerprobe.'+ext,{type});
           ende();uebernehmen(datei);
         }catch(e){ende();text.textContent=fehler(e)}
       };
       rec.start();a.ab=performance.now();
       text.textContent='Aufnahme läuft · ';text.append(zeit);
       function tick(){
         const s=Math.min(maximum,Math.floor((performance.now()-a.ab)/1000));
         zeit.textContent=s+' von '+maximum+' s';
         if(s<minimum)taste.textContent='Noch '+(minimum-s)+' s';
         else if(taste.disabled){
           taste.textContent='Jetzt auswerten';taste.disabled=false;taste.classList.add('fHaupt');
         }
       }
       tick();a.tick=setInterval(tick,250);a.frist=setTimeout(()=>auswerten(a),maximum*1000);
     }catch(e){if(lauf===a)ende(fehler(e))}
   }
   taste.onclick=()=>lauf?auswerten(lauf):starten();
   abbrechen.onclick=()=>{ende('Aufnahme verworfen. '+tipp);taste.focus()};
   const verlassen=()=>ende('Aufnahme beim Verlassen der Seite verworfen. '+tipp);
   const sichtbar=()=>{if(document.hidden)verlassen()};
   const andere=e=>{if(lauf&&!feld.contains(e.target)&&e.target.closest('button,a'))ende()};
   function zu(){
     ende();feld.remove();beobachter.disconnect();
     document.removeEventListener('visibilitychange',sichtbar);
     window.removeEventListener('pagehide',verlassen);
     box.removeEventListener('click',andere,true);
     dialog?.removeEventListener('close',zu);
   }
   const beobachter=new MutationObserver(()=>{if(!box.contains(feld))zu()});
   beobachter.observe(box,{childList:true});
   document.addEventListener('visibilitychange',sichtbar);
   window.addEventListener('pagehide',verlassen);
   box.addEventListener('click',andere,true);
   dialog?.addEventListener('close',zu);
   return zu;
 }
 return {zeige};
})();
