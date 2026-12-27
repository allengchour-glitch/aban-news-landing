/* Eine eigene Melodie ins Mikrofon spielen. Die WAV-Datei entsteht im
   Arbeitsspeicher und hat auch im mobilen Audioplayer eine feste Dauer. */
window.Vorsingen=(()=>{
  'use strict';
  const LIMIT=15;
  const hinweis='Mikrofon · bis zu 15 Sekunden. Singe oder spiele einzelne Töne. Die Aufnahme bleibt auf diesem Gerät.';

  function wav(ton,hz){
    const daten=new DataView(new ArrayBuffer(44+2*ton.length));
    const wort=(i,s)=>{for(let j=0;j<s.length;j++)daten.setUint8(i+j,s.charCodeAt(j))};
    wort(0,'RIFF');daten.setUint32(4,daten.byteLength-8,true);wort(8,'WAVEfmt ');
    daten.setUint32(16,16,true);
    daten.setUint16(20,1,true);daten.setUint16(22,1,true);
    daten.setUint32(24,hz,true);daten.setUint32(28,2*hz,true);
    daten.setUint16(32,2,true);daten.setUint16(34,16,true);
    wort(36,'data');daten.setUint32(40,2*ton.length,true);
    let spitze=0;
    for(let i=0;i<ton.length;i++){
      const x=Math.min(1,Math.max(-1,ton[i]));
      spitze=Math.max(spitze,Math.abs(x));
      daten.setInt16(44+2*i,Math.round(x*32767),true);
    }
    if(!(spitze>.001))return null;
    return new File([daten],'Meine Melodie.wav',{type:'audio/wav'});
  }

  function init(element,{vorher,aufnehmen}){
    element.classList.add('vsMelodie');
    element.innerHTML='<div class="vsZeile">'+
      '<button type="button" class="vsStart"></button>'+
      '<span class="vsZeit" hidden></span>'+
      '<button type="button" class="vsAbbruch" hidden>Abbrechen</button></div>'+
      '<p class="vsInfo" role="status"></p>';
    const start=element.querySelector('.vsStart'),abbruch=element.querySelector('.vsAbbruch');
    const zeit=element.querySelector('.vsZeit'),info=element.querySelector('.vsInfo');
    let lauf=null;
    function anzeigen(status,text){
      element.dataset.status=status;
      const singt=status==='aufnahme';
      start.disabled=status==='warten';
      start.textContent=singt?'Stopp':start.disabled?'Freigabe …':'Vorsingen oder spielen';
      abbruch.hidden=!singt&&!start.disabled;
      zeit.hidden=!singt;
      zeit.textContent='0 / '+LIMIT+' s';
      info.textContent=text;
    }
    function sichtbar(){
      return !document.hidden&&element.isConnected&&!element.closest('[hidden],dialog:not([open])');
    }
    function sichtbarBleiben(){if(!sichtbar())abbrechen()}
    function freigeben(){
      const a=lauf;
      if(!a)return;
      lauf=null;
      clearTimeout(a.timer);
      document.removeEventListener('visibilitychange',sichtbarBleiben);
      window.removeEventListener('pagehide',abbrechen);
      a.dialog?.removeEventListener('close',abbrechen);
      a.strom?.getTracks().forEach(spur=>{spur.onended=null;spur.stop()});
      if(a.knoten)a.knoten.onaudioprocess=null;
      a.quelle?.disconnect();
      a.knoten?.disconnect();
      a.stumm?.disconnect();
      if(a.ctx&&a.ctx.state!=='closed')a.ctx.close().catch(()=>{});
    }
    function abbrechen(){
      freigeben();
      anzeigen('bereit',hinweis);
    }
    function fehler(text){
      freigeben();
      anzeigen('fehler',text);
    }
    async function fertig(a){
      if(a!==lauf)return;
      const hz=a.ctx.sampleRate;
      freigeben();
      if(!sichtbar())return;
      if(a.pos<hz*.3){fehler('Die Aufnahme war zu kurz. Singe oder spiele ein paar Töne vor dem Stopp.');return}
      try{
        const datei=wav(a.ton.subarray(0,a.pos),hz);
        if(!datei){fehler('Kein Ton zu hören. Prüfe das Mikrofon und gehe etwas näher heran.');return}
        anzeigen('bereit',hinweis);
        await aufnehmen(datei);
      }catch(_){
        if(!lauf&&sichtbar())fehler('Die Melodie liess sich nicht öffnen. Versuche es erneut oder wähle eine Audiodatei.');
      }
    }
    async function beginnen(){
      if(lauf||!sichtbar())return;
      const Audio=window.AudioContext||window.webkitAudioContext;
      if(!navigator.mediaDevices?.getUserMedia||!Audio){
        fehler('Das Mikrofon braucht HTTPS und einen aktuellen Browser. Du kannst auch eine Audiodatei wählen.');
        return;
      }
      try{vorher()}catch(_){fehler('Beende zuerst die Wiedergabe und versuche es erneut.');return}
      const a=lauf={dialog:element.closest('dialog'),pos:0};
      anzeigen('warten','Erlaube den Mikrofonzugriff. Warte auf „Jetzt“, bevor du beginnst.');
      document.addEventListener('visibilitychange',sichtbarBleiben);
      window.addEventListener('pagehide',abbrechen);
      a.dialog?.addEventListener('close',abbrechen);
      a.timer=setTimeout(()=>{if(lauf===a)fehler('Keine Mikrofonfreigabe erhalten. Prüfe die Berechtigung und starte erneut.')},30000);
      try{
        // Im Tastendruck aktivieren, bevor der Browser nach der Freigabe fragt.
        const ctx=a.ctx=new Audio();
        if(!ctx.createScriptProcessor){fehler('Dieser Browser kann die Melodie nicht aufnehmen. Wähle eine Audiodatei.');return}
        const mikro=navigator.mediaDevices.getUserMedia({video:false,audio:{
          channelCount:1,echoCancellation:false,noiseSuppression:false,autoGainControl:false
        }}).then(strom=>{
          if(lauf!==a){strom.getTracks().forEach(spur=>spur.stop());return}
          a.strom=strom;
          if(!sichtbar()){abbrechen();return}
          clearTimeout(a.timer);
          a.timer=setTimeout(()=>{if(lauf===a)fehler('Das Mikrofon ist nicht bereit. Versuche es erneut.')},4000);
          const spur=strom.getAudioTracks()[0];
          if(!spur||spur.readyState!=='live')throw new Error();
          spur.onended=()=>{if(lauf===a)fehler('Mikrofon getrennt. Prüfe die Verbindung und starte erneut.')};
        });
        await Promise.all([ctx.resume(),mikro]);
        if(lauf!==a)return;
        if(!sichtbar()){abbrechen();return}
        // Direktes PCM für Safari und Chromium. Keine weitere Skriptdatei,
        // kein Codec-Wechsel und kein Mithören über den Lautsprecher.
        a.ton=new Float32Array(ctx.sampleRate*LIMIT);
        a.quelle=ctx.createMediaStreamSource(a.strom);
        a.knoten=ctx.createScriptProcessor(2048,1,1);
        a.stumm=ctx.createGain();a.stumm.gain.value=0;
        a.knoten.onaudioprocess=e=>{
          if(lauf!==a)return;
          if(!sichtbar()){abbrechen();return}
          const block=e.inputBuffer.getChannelData(0);
          const n=Math.min(block.length,a.ton.length-a.pos);
          a.ton.set(block.subarray(0,n),a.pos);a.pos+=n;
          const stand=Math.floor(a.pos/ctx.sampleRate)+' / '+LIMIT+' s';
          if(zeit.textContent!==stand)zeit.textContent=stand;
          if(a.pos===a.ton.length)fertig(a);
        };
        a.quelle.connect(a.knoten).connect(a.stumm).connect(ctx.destination);
        clearTimeout(a.timer);
        a.timer=setTimeout(()=>fertig(a),LIMIT*1000);
        anzeigen('aufnahme','Jetzt singen oder spielen. „Stopp“ öffnet deine Melodie zum Üben.');
      }catch(err){
        if(lauf!==a)return;
        const texte={
          NotAllowedError:'Mikrofon nicht freigegeben. Erlaube es in den Website-Einstellungen oder wähle eine Datei.',
          NotFoundError:'Kein Mikrofon gefunden. Schliess ein Mikrofon an und versuche es erneut.',
          NotReadableError:'Mikrofon nicht verfügbar. Schliesse andere Aufnahme-Apps und versuche es erneut.'
        };
        fehler(texte[err.name]||'Die Aufnahme konnte nicht starten. Prüfe dein Mikrofon und versuche es erneut.');
      }
    }
    start.onclick=()=>{if(!lauf)beginnen();else if(lauf.ton)fertig(lauf)};
    abbruch.onclick=abbrechen;
    anzeigen('bereit',hinweis);
    return {abbrechen};
  }
  return Object.freeze({init});
})();
