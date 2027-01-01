// Die offizielle Einbettung liefert nur Bild, Wiedergabe und Zeitposition.
// Akkorde werden erst aus einer bewusst gewählten Tonquelle geschätzt.
window.FokusTikTok=(()=>{
 'use strict';
 const host='https://www.tiktok.com';
 function zeigen(q,{box,fenster,wahl,datei,teilen,lernen}){
   const feld=document.createElement('section');
   feld.id='fTik';box.append(feld);
   feld.innerHTML=`
     <div class="ftZeile">
       <button id="fTikLaden" class="fHaupt">Video hier laden</button>
       <a id="fTikOriginal" target="_blank" rel="noreferrer noopener">Auf TikTok öffnen</a>
     </div>
     <div id="fTikFilm"></div>
     <div id="fTikLoop" class="ftZeile" hidden>
       <button id="fTikMarke">Ab hier wiederholen</button>
       <select id="fTikDauer" aria-label="Länge der Wiederholung"><option value="4">4 s</option><option value="8" selected>8 s</option><option value="16">16 s</option></select>
     </div>
     <p id="fTikStatus" role="status"></p>
     <h3>Akkorde &amp; Tempo erkennen</h3>
     <div class="ftZeile">
       <button id="fTikMikro">Mithören · 16 s</button>
       <button id="fTikDatei">Video wählen</button>
     </div>
     <p id="fTikInfo" role="status"></p>
     <button id="fTikTab">Ton aus anderem Tab</button>
     <h3>Griffe aus dem Video nachspielen</h3>
     <input id="fTikAkkorde" maxlength="120" placeholder="Akkorde, z. B. Em C G D" aria-label="Akkorde, ein Griff je Takt" autocomplete="off" spellcheck="false">
     <div class="ftZeile">
       <button id="fTikPuls">4× im Takt tippen</button>
       <button id="fTikUeben">Mit Daniel üben</button>
     </div>
     <p id="fTikTipp" role="status">Ein Griff pro Takt. Ohne Mittippen starten wir bei 68 BPM.</p>`;
   const el=id=>feld.querySelector('#fTik'+id);
   const laden=el('Laden'),mikro=el('Mikro'),tab=el('Tab'),info=el('Info'),status=el('Status');
   const original=el('Original'),marke=el('Marke'),dauer=el('Dauer');
   original.href=q.url;
   const abbruch=new AbortController();
   let frame,timer,wartezeit,pos=0,anfang=null,freigabe,frist,bereit=false;
   laden.hidden=window.FokusPortabel&&!q.tiktok;
   status.textContent=laden.hidden?'Öffne das Original und wähle hier eine eigene Aufnahme.':
     'Beim Laden verbindet sich der Player mit TikTok.';
   const senden=(type,value)=>frame?.contentWindow?.postMessage({'x-tiktok-player':true,type,value},host);
   function zurueck(){
     if(anfang===null)return;
     pos=anfang;senden('seekTo',anfang);senden('play');
   }
   function ende(){
     anfang=null;marke.textContent='Ab hier wiederholen';marke.setAttribute('aria-pressed','false');
   }
   marke.onclick=()=>{
     if(anfang!==null){ende();return}
     anfang=pos;
     marke.textContent='Loop aus · ab '+Math.floor(pos)+' s';
     marke.setAttribute('aria-pressed','true');senden('play');
   };
   function nachricht(e){
     if(!frame||e.source!==frame.contentWindow||e.origin!==host||e.data?.['x-tiktok-player']!==true)return;
     const {type,value}=e.data;
     if(type==='onPlayerError'||type==='onError'){
       clearTimeout(wartezeit);el('Loop').hidden=true;
       status.textContent='Dieser Clip lässt sich hier nicht abspielen. Öffne ihn auf TikTok oder wähle dein Video.';return;
     }
     if(type==='onPlayerReady'||type==='onCurrentTime'){
       if(!bereit){
         bereit=true;clearTimeout(wartezeit);
         status.textContent='Spiele die Stelle ab und tippe auf «Mithören» oder wiederhole sie im Loop.';
       }
       if(type!=='onCurrentTime')return;
       const t=Number(value?.currentTime);
       if(!Number.isFinite(t)||t<0)return;
       el('Loop').hidden=false;pos=t;
       if(anfang!==null&&(pos>=anfang+Number(dauer.value)||pos<anfang-.6))zurueck();
     }
     if(type==='onStateChange'&&Number(value)===0&&anfang!==null)zurueck();
   }
   window.addEventListener('message',nachricht,{signal:abbruch.signal});
   laden.onclick=async()=>{
     laden.disabled=true;status.textContent='Ich öffne den Clip …';
     try{
       let id=q.tiktok;
       if(!id){
         timer=setTimeout(()=>abbruch.abort(),10000);
         const r=await fetch('/api/gitarre-tiktok',{method:'POST',signal:abbruch.signal,
           headers:{'Content-Type':'application/json'},body:JSON.stringify({link:q.url})});
         if(!r.ok)throw Error();
         id=(await r.json()).id;
       }
       if(typeof id!=='string'||!/^\d{15,22}$/.test(id))throw Error();
       if(abbruch.signal.aborted||!fenster.open)return;
       frame=document.createElement('iframe');
       frame.title='TikTok · Übevideo';frame.referrerPolicy='strict-origin-when-cross-origin';
       frame.allow='fullscreen; autoplay';frame.src=host+'/player/v1/'+id+'?autoplay=0&loop=0&controls=1&rel=0';
       el('Film').append(frame);laden.hidden=true;
       status.textContent='Starte das Video im Player.';
       wartezeit=setTimeout(()=>{
         if(!bereit)status.textContent='Kein Bild? Öffne den Clip auf TikTok oder wähle eine gespeicherte Aufnahme.';
       },9000);
     }catch{
       laden.hidden=true;status.textContent='Der Kurzlink ist hier nicht verfügbar. Öffne das Original oder wähle die Videodatei.';
     }finally{clearTimeout(timer)}
   };
   el('Datei').onclick=()=>{senden('pause');datei()};
   mikro.hidden=!(window.MediaRecorder&&navigator.mediaDevices?.getUserMedia);
   tab.hidden=!(window.MediaRecorder&&navigator.mediaDevices?.getDisplayMedia);
   info.textContent=mikro.hidden?'Der Player teilt keinen Ton zur Analyse. Eine Aufnahme bleibt auf deinem Gerät.':
     'Lass den Clip über Lautsprecher laufen. «Mithören» nimmt den Raumton mit dem Mikrofon auf. Die Aufnahme bleibt im Tab.';
   function aufnehmen(mitMikro){
     const taste=mitMikro?mikro:tab;
     const label=taste.textContent;
     mikro.disabled=tab.disabled=true;
     if(!mitMikro)senden('pause');
     freigabe=teilen(f=>{
       clearInterval(frist);senden('pause');lernen(f);
     },(msg,stop,wartet)=>{
       info.textContent=msg;clearInterval(frist);
       if(stop){
         if(mitMikro)senden('play');
         taste.disabled=false;
         taste.onclick=()=>{taste.disabled=true;stop()};
         const ende=Date.now()+(mitMikro?16000:30000);
         const tick=()=>{taste.textContent='Auswerten · '+Math.max(0,Math.ceil((ende-Date.now())/1000))+' s'};
         tick();frist=setInterval(tick,500);
       }else if(!wartet){
         mikro.disabled=tab.disabled=false;
         taste.textContent=label;taste.onclick=()=>aufnehmen(mitMikro);
       }
     },mitMikro);
   }
   mikro.onclick=()=>aufnehmen(true);
   tab.onclick=()=>aufnehmen(false);
   const taps=[],puls=el('Puls'),tipp=el('Tipp');
   let bpm=68;
   puls.onclick=()=>{
     const jetzt=performance.now(),abstand=jetzt-taps.at(-1);
     if(abstand>1650)taps.length=0;
     if(abstand<240)return;
     taps.push(jetzt);if(taps.length>7)taps.shift();
     if(taps.length<4){puls.textContent=taps.length+' von 4 · weiter';return}
     const werte=taps.slice(1).map((t,i)=>t-taps[i]).sort((a,b)=>a-b);
     bpm=Math.min(156,Math.max(40,Math.round(60000/werte[Math.floor(werte.length/2)])));
     puls.textContent=bpm+' BPM';tipp.textContent='Dein getipptes Tempo · ein Griff je Takt.';
   };
   el('Ueben').onclick=()=>{
     const liste=el('Akkorde').value.trim().replace(/\b([ae])[ -]?moll?\b/ig,'$1m')
       .replace(/\b([acdefg])[ -]?dur\b/ig,'$1').split(/[\s,;|→–-]+/);
     const griffe=liste.map(a=>Object.keys(FokusPlan.tab).find(g=>g.toLowerCase()===a.toLowerCase()));
     if(griffe.length>32||griffe.some(g=>!g)){
       tipp.textContent='Bis zu 32 Griffe aus Em, Am, C, G, D, E, A, F, G7 oder D7. Für unbekannte Griffe nutze die Tonerkennung.';
       el('Akkorde').focus();return;
     }
     senden('pause');
     wahl({title:'TikTok · Deine Griffe',chords:griffe,bpm,pattern:griffe.length===1?'einmal':'easy'});
   };
   el('Akkorde').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();el('Ueben').click()}};
   return ()=>{
     clearTimeout(timer);clearTimeout(wartezeit);clearInterval(frist);
     abbruch.abort();freigabe?.();frame?.remove();frame=null;
   };
 }
 return {zeigen};
})();
