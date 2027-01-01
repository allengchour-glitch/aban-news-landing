/* Links und eigenes Vorsingen im Musikraum. YouTube liefert hier nur
   das Bild und den Ton des offiziellen Players, keine Notendaten. */
window.Songlink=(()=>{
  'use strict';
  function zeit(raw){
    if(!raw)return 0;
    const teile=/^(?:(\d+)h)?(?:(\d+)m)?(\d+)?s?$/.exec(raw);
    return teile?Math.min(86400,Number(teile[1]||0)*3600+Number(teile[2]||0)*60+Number(teile[3]||0)):0;
  }
  function lesen(text){
    const eingabe=text.trim();
    if(!eingabe || eingabe.length>4096)throw Error();
    const u=new URL(/^https?:/i.test(eingabe)?eingabe:'https://'+eingabe);
    if(u.username || u.password || u.port || !/^https?:$/.test(u.protocol))throw Error();
    const host=u.hostname.toLowerCase().replace(/^www\./,'');
    if(['youtube.com','m.youtube.com','music.youtube.com','youtube-nocookie.com','youtu.be'].includes(host)){
      const id=host==='youtu.be'?u.pathname.slice(1):u.pathname==='/watch'?u.searchParams.get('v'):
        /^\/(?:embed|shorts|live)\/([\w-]{11})\/?$/.exec(u.pathname)?.[1];
      if(!id || !/^[a-zA-Z0-9_-]{11}$/.test(id))throw Error();
      const start=zeit(u.searchParams.get('t')||u.searchParams.get('start')||u.hash.slice(3));
      return {video:id,start,url:'https://www.youtube.com/watch?v='+id+(start?'&t='+start+'s':'')};
    }
    if(u.protocol!=='https:' || !/^[a-z0-9.-]+\.[a-z]{2,63}$/.test(host))throw Error();
    if(/(^|\.)tiktok\.com$/.test(host)){
      const domain=u.hostname;
      const direkt=['www.tiktok.com','tiktok.com','m.tiktok.com'].includes(domain);
      const id=direkt&&/^\/(?:@[\w.]{1,32}\/video|share\/video)\/(\d{15,22})\/?$/.exec(u.pathname)?.[1]||
        domain==='m.tiktok.com'&&/^\/v\/(\d{15,22})\.html\/?$/.exec(u.pathname)?.[1];
      const kurz=['vm.tiktok.com','vt.tiktok.com'].includes(domain)&&/^\/[\w-]{5,32}\/?$/.test(u.pathname)||
        ['www.tiktok.com','tiktok.com'].includes(domain)&&/^\/t\/[\w-]{5,32}\/?$/.test(u.pathname);
      if(!kurz&&!id)throw Error();
      return {dienst:'tiktok.com',tiktok:id||null,url:u.origin+u.pathname};
    }
    if(/(^|\.)(suno\.com|spotify\.com|soundcloud\.com|music\.apple\.com|deezer\.com|tidal\.com)$/.test(host)){
      return {dienst:host,url:u.href};
    }
    return {datei:u.href};
  }

  function init(box,{vorher,laden}){
    box.innerHTML=`
      <form class="slForm">
        <label for="slAdresse">Songlink</label>
        <div><input id="slAdresse" placeholder="YouTube, TikTok oder Audiolink" type="text" inputmode="url" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="4096" required>
        <button type="submit" id="slLaden">Öffnen</button></div>
        <p id="slHilfe">Bei YouTube öffnet sich der Player. Aus lesbaren Audiodateien schätzt Daniel Tempo, Akkorde und Melodie.</p>
      </form>
      <p role="status" id="slMeldung" hidden></p>
      <div id="slTitel" hidden>
        <div class="vbOriginal"><div id="slBild"></div>
        <div class="slZeile">
          <a id="slOriginal" target="_blank" rel="noopener noreferrer">Auf YouTube</a>
          <button type="button" id="slZu">Schliessen</button>
        </div>
        <div id="slWieder" class="slZeile">
          <label>Ab Sekunde <input type="number" id="slVon" min="0" max="86400" step="1" value="0"></label>
          <select id="slDauer" aria-label="Länge der Übestelle"><option value="5">5 s</option><option value="10">10 s</option><option value="15" selected>15 s</option><option value="30">30 s</option></select>
          <button type="button" id="slTeil">Wiederholen</button>
        </div>
        </div>
        <div id="slVergleich" hidden></div>
        <div class="vbPuls"><p id="slTipp"></p>
        <div class="slZeile">
          <button type="button" id="slTap">Puls mittippen</button>
          <output id="slTempo" aria-live="polite"></output>
          <button type="button" id="slBeat" hidden>Beat üben</button>
        </div></div>
      </div>
      <div id="slStimme"></div>`;
    const $=id=>box.querySelector('#sl'+id);
    let puls=null;
    const vergleich=window.Vorbild?.init($('Vergleich'),()=>puls);
    let worker,timer,quelle,taps=[],bpm=0,spielt=false;
    const melde=text=>{$('Meldung').hidden=!text;$('Meldung').textContent=text};
    const stimme=window.Vorsingen?.init($('Stimme'),{
      vorher(){abbrechen();vorher()},
      aufnehmen:file=>laden(file,{modus:'melodie',rate:.65,takte:4})
    });
    if(!stimme)$('Stimme').hidden=true;
    function ende(){
      if(spielt)Sound.stop();
      spielt=false;
      $('Beat').textContent='Beat üben';
    }
    function abbrechen(){
      vergleich?.loeschen();
      box.querySelector('form').hidden=false;
      $('Vergleich').hidden=true;
      $('Titel').classList.remove('vbVideo');
      stimme?.abbrechen();
      clearTimeout(timer);
      worker?.terminate();worker=null;
      $('Laden').textContent='Öffnen';
      puls?.schliessen();puls=null;
      $('Bild').replaceChildren();
      $('Titel').hidden=true;
      $('Tempo').textContent='';
      $('Beat').hidden=true;
      taps=[];bpm=0;quelle=null;
      ende();melde('');
    }
    function einbetten(start,ausschnitt=false){
      const rahmen=document.createElement('iframe');
      const u=new URL('https://www.youtube-nocookie.com/embed/'+quelle.video);
      if(start)u.searchParams.set('start',start);
      if(ausschnitt)u.searchParams.set('end',start+Number($('Dauer').value));
      u.searchParams.set('playsinline',1);
      u.searchParams.set('enablejsapi',1);
      u.searchParams.set('origin',location.origin);
      rahmen.src=u.href;
      rahmen.title='YouTube zum Mitspielen';
      rahmen.referrerPolicy='strict-origin-when-cross-origin';
      rahmen.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';
      puls?.schliessen();
      puls=window.Videopuls?.verbinden(rahmen);
      $('Bild').replaceChildren(rahmen);
    }
    // Nur dem eingebetteten Player das Start- oder Pausensignal schicken.
    // Die Player-Tasten bleiben auch bei blockiertem Autostart nutzbar.
    function player(befehl){
      if(puls)return puls.befehl(befehl);
      const fenster=$('Bild').querySelector('iframe')?.contentWindow;
      fenster?.postMessage(JSON.stringify({event:'command',func:befehl,args:[]}),
        'https://www.youtube-nocookie.com');
    }
    $('Vergleich').addEventListener('vorbild:start',()=>player('playVideo'));
    $('Vergleich').addEventListener('vorbild:pause',()=>player('pauseVideo'));
    function zeigen(q){
      quelle=q;
      $('Titel').hidden=false;
      $('Original').href=q.url;
      $('Original').textContent=q.video?'Auf YouTube':'Zum Original';
      $('Wieder').hidden=!q.video;
      $('Zu').textContent='Schliessen';
      if(q.video){
        box.querySelector('form').hidden=true;
        $('Titel').classList.add('vbVideo');
        $('Vergleich').hidden=!vergleich;
        $('Zu').textContent='Link wechseln';
        $('Von').value=q.start;
        einbetten(q.start);
      }
      $('Tipp').textContent=q.video?'Viermal im Puls tippen, dann drei Kicks und eine Snare dazu üben.':'Hör eine kurze Stelle und tippe viermal mit. Für Tabs singst oder spielst du die Melodie selbst vor oder wählst eine Audiodatei. Der Link allein gibt die Tonspur nicht zur Analyse frei.';
    }
    function ladenLink(url){
      const fehler={
        gross:'Die Datei ist grösser als 80 MB. Nimm einen kürzeren Ausschnitt.',
        seite:'Der Link führt zu einer Webseite. Für die Tonanalyse brauchst du die Audiodatei.',
        zugriff:'Der Browser konnte die Datei nicht direkt lesen. Wähle sie vom Gerät oder sing die Stelle vor.'
      };
      function abbruch(code){abbrechen();melde(fehler[code]||fehler.zugriff)}
      try{
        const w=new Worker('gitarrenstudio-assets/liedquelle.js?v=1');
        worker=w;
        $('Laden').textContent='Abbrechen';
        melde('Lade die Aufnahme …');
        timer=setTimeout(()=>abbruch('zugriff'),45000);
        w.onerror=()=>{if(worker===w)abbruch('zugriff')};
        w.onmessage=({data})=>{
          if(worker!==w)return;
          if(!data.file){abbruch(data.fehler);return}
          abbrechen();
          laden(data.file);
        };
        w.postMessage(url);
      }catch(_){abbruch('zugriff')}
    }
    const eingabe=$('Adresse');
    eingabe.addEventListener('input',abbrechen);
    const params=new URL(location.href).searchParams, video=params.get('video');
    const youtube=video && /^[a-zA-Z0-9_-]{11}$/.test(video);
    if(youtube)eingabe.value='https://youtu.be/'+video;
    box.querySelector('form').onsubmit=e=>{
      e.preventDefault();
      if(worker){abbrechen();return}
      abbrechen();vorher();
      let q;
      try{q=lesen(eingabe.value)}catch(_){melde('Bitte einen YouTube-Videolink oder eine vollständige HTTPS-Adresse einfügen.');return}
      if(q.datei)ladenLink(q.datei);
      else zeigen(q);
    };
    // Nur eine gültige YouTube-ID im ausdrücklich verlinkten Vergleich.
    // Für beliebige Adressen und die normale Link-Eingabe bleibt „Öffnen“ nötig.
    if(params.get('stueck')==='eigen'&&params.get('vergleich')==='1'&&youtube){
      zeigen(lesen('https://youtu.be/'+video));
    }
    $('Zu').onclick=()=>{abbrechen();eingabe.focus()};
    $('Teil').onclick=()=>{
      if(!$('Von').reportValidity())return;
      vergleich?.loeschen();ende();einbetten(Number($('Von').value),true);
      $('Bild').scrollIntoView({block:'nearest'});
    };
    $('Tap').onclick=()=>{
      ende();
      const jetzt=performance.now();
      if(taps.length && jetzt-taps.at(-1)>2000)taps=[];
      taps.push(jetzt);
      taps=taps.slice(-9);
      bpm=0;
      if(taps.length>=4){
        const werte=taps.slice(1).map((t,i)=>t-taps[i]).sort((a,b)=>a-b);
        const mitte=werte[Math.floor(werte.length/2)];
        if(mitte>=250 && mitte<=2000)bpm=Math.round(60000/mitte);
      }
      $('Tempo').textContent=bpm?bpm+' BPM':taps.length<4?taps.length+' / 4':'Gleichmässig tippen';
      $('Beat').hidden=!bpm;
    };
    $('Beat').onclick=async()=>{
      vergleich?.stoppen();
      if(spielt){ende();return}
      spielt=true;
      $('Beat').textContent='Stopp';
      try{
        await Sound.start({pattern:'K.K.K.N.',steps:8,bpm,rounds:4,
          onStep:i=>{$('Tempo').textContent=(i<6?'Kick ':'Snare ')+(1+Math.floor(i/2))},
          onDone:()=>{ende();$('Tempo').textContent=bpm+' BPM'}});
      }catch(_){ende();melde('Beat konnte nicht starten.')}
    };
    window.addEventListener('pagehide',abbrechen);
    return {abbrechen};
  }
  return Object.freeze({lesen,init});
})();
