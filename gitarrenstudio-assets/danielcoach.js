/* Dieselbe Lehrerstimme und Bedienung wandern mit dem Schüler in den jeweiligen
   Dialog. Sprachbefehle und die Messung der Gitarre sind getrennte Eingaben. */
window.DanielCoach=(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const icon=id=>'<svg aria-hidden="true"><use href="#'+id+'"/></svg>';
  const key=window.Schueler?.key('aban.daniel.stimme.v1')||'aban.daniel.stimme.v1';
  const bar=document.createElement('section');
  bar.id='danielCoach';
  bar.setAttribute('aria-label','Daniel begleitet dich');
  bar.innerHTML=`
    <div class="dcZeile">
      <button type="button" id="dcKontakt" aria-expanded="false" aria-controls="dcWunsch">
        <span id="dcKopf" aria-hidden="true"></span>
        <span class="dcWorte"><span class="dcName">Daniel <small id="dcModus"></small></span>
        <span id="dcText" role="status">Was möchtest du heute spielen?</span></span>
        <svg class="dcPfeil" aria-hidden="true" viewBox="0 0 24 24"><path d="m6 9 6 6 6-6"/></svg>
      </button>
      <button type="button" id="dcAktion"></button>
      <button type="button" id="dcTon" aria-label="Daniels Hinweise vorlesen" title="Daniels Hinweise vorlesen">${icon('speaker')}<span></span></button>
      <button type="button" id="dcMic" aria-label="Sprachsteuerung" title="Sprachsteuerung">${icon('mic')}<span>Sprachsteuerung</span></button>
    </div>
    <div id="dcWunsch" hidden>
      <div id="dcFreigabe" hidden>
        <p id="dcDatenschutz">Dein Browser kann Sprache online verarbeiten. Die Sprachsteuerung bleibt bis „Mikro aus“ oder zum Verlassen der Seite aktiv. Nutze Kopfhörer.</p>
        <button type="button" id="dcStart">Sprachsteuerung einschalten</button>
      </div>
      <p id="dcVoll"></p>
      <form id="dcForm">
        <input id="dcFrage" aria-label="Frage oder Wunsch an Daniel" placeholder="Was soll ich dir zeigen?" maxlength="300" autocomplete="off" required>
        <button type="submit">Los</button>
      </form>
      <div id="dcAuswahl"></div>
      <button type="button" id="dcSchliessen">Einklappen</button>
    </div>`;
  const home=document.createElement('div');
  home.id='danielPlatz';
  document.querySelector('.mast').after(home);
  home.append(bar);
  const feld=$('dcFrage'), panel=$('dcWunsch'), mic=$('dcMic'), ton=$('dcTon');
  let laut=true;
  try{laut=localStorage.getItem(key)!=='aus'}catch(_){}
  let frei=false, begruesst=false, erklaert=false, spricht=null, gespraech='', unterbrochenBis=0, aktiv=false, zustand='', aktion='', ziel='', timer=0, ansage=0;
  const audio=new Audio(), augen=matchMedia('(prefers-reduced-motion: reduce)');
  const still=()=>document.hidden||!frei||!laut;
  const sauber=s=>String(s).toLowerCase().replace(/[^a-z0-9äöüß]+/g,' ').trim();
  const stueck=()=>window.Stuecke?.stand?.();
  const stand=()=>window.Studio?.stand?.()||{};
  const auf=id=>$(id)?.open;
  function hinweis(text){
    if(!text)return;
    $('dcText').textContent=text;
    $('dcVoll').textContent=text;
    $('dcKontakt').title=text;
  }
  function anzeigen(){
    ton.setAttribute('aria-pressed',String(laut));
    ton.querySelector('span').textContent=laut?'Stimme an':'Stimme aus';
    mic.setAttribute('aria-pressed',String(aktiv));
    mic.querySelector('span').textContent=aktiv?'Mikro aus':'Sprachsteuerung';
    $('dcModus').textContent=spricht?'Spricht':aktiv?zustand==='listening'?'Hört zu':'Startet …':laut?'Dein Lehrer':'Leise';
    bar.classList.toggle('dcRedet',!!spricht);
  }
  function gesicht(i){
    $('dcKopf').style.backgroundPosition=(i%4)*100/3+'% '+Math.floor(i/4)*50+'%';
  }
  function mund(lip,t){
    if(augen.matches||!lip)return 0;
    const i=4*Math.floor(Math.max(0,t)*50);
    const [a,b,c,d]=[0,1,2,3].map(k=>lip.charCodeAt(i+k)||0);
    if(d>155||a<18)return 0;
    return c>113?(a>112?8:7):b>136?(a>112?6:5):a>185?4:a>115?3:a>62?2:1;
  }
  function blinzeln(){
    if(!spricht&&!augen.matches&&!document.hidden){
      gesicht(9);
      setTimeout(()=>{if(!spricht)gesicht(10)},54);
      setTimeout(()=>{if(!spricht)gesicht(0)},159);
    }
    setTimeout(blinzeln,3900+Math.random()*2700);
  }
  function ruhe(){
    clearTimeout(timer);
    spricht?.ende();
  }
  function kritisch(){
    return auf('pop')||auf('fragDaniel')||auf('lernprofil')||auf('downloads')||
      window.Livebegleiter?.hoert||window.Livebegleiter?.wartet||window.GriffTrainer?.ausgabe||
      !!stand().action||document.body.dataset.lehrer==='talk'||!!stueck()?.spielt||
      document.querySelector('video:not([hidden])')?.paused===false||
      $('stTipp')?.getAttribute('aria-pressed')==='true'||window.Sound?.spieltVor?.()||
      auf('stuecke')&&!$('musikraum').hidden;
  }
  // Eigener Audiokanal. Das Stoppen einer Ansage darf laufende Übungstöne nicht abbrechen.
  function sage(text,id=text){
    ruhe();
    const clip=window.DanielAnsagen?.[id];
    const s=clip?.text||text;
    hinweis(s);
    if(!s||still())return Promise.resolve();
    return new Promise(resolve=>{
      const token={ende};spricht=token;
      gespraech=sauber(s);
      const nr=8998;
      let url='',tts=null,lip='',tick=0,frist=0,figur=false;
      function ende(){
        if(spricht!==token)return;
        spricht=null;unterbrochenBis=performance.now()+900;
        clearInterval(tick);clearTimeout(frist);
        audio.onended=audio.onerror=audio.onplaying=null;
        if(url){audio.pause();audio.removeAttribute('src');audio.load();URL.revokeObjectURL(url)}
        if(tts){tts.onerror=tts.onend=tts.onstart=null;window.speechSynthesis?.cancel()}
        if(figur){
          if(!stand().action&&$('nah')?.parentElement===figur)window.Handbild?.stop();
          delete window.Stundenstimme[nr];
        }
        gesicht(0);anzeigen();ruhezeit();resolve();
      }
      function anfang(){
        if(spricht!==token||tick)return;
        const sek=clip?.sek||window.FragDaniel?.dauer(s)||4;
        const kurve=clip?.lip||window.FragDaniel?.lippen(s,sek);
        if(kurve)lip=atob(kurve);
        const ort=$('nah')?.parentElement,lied=stueck();
        const kamera=ort===$('photo')&&(bar.parentNode===home||bar.parentNode===ort)&&
            $('detail')?.hidden&&document.querySelector('#camBtns [data-cam=lehrer][aria-pressed=true]');
        const vorspiel=ort===$('stBild')&&lied?.ansage&&lied.kamera==='lehrer';
        if(kurve&&!augen.matches&&!stand().action&&(kamera||vorspiel)){
          const bank=window.Stundenstimme=window.Stundenstimme||{};
          bank[nr]={lip:kurve};figur=ort;
          window.Handbild?.speak(nr,window.Sound?.audible?.()||0,sek);
        }
        const start=performance.now();
        tick=setInterval(()=>gesicht(mund(lip,url?audio.currentTime:(performance.now()-start)/1000)),60);
      }
      anzeigen();
      frist=setTimeout(ende,Math.max(6000,(clip?.sek||s.length/11)*1000+3800));
      try{
        if(clip?.audio){
          const data=atob(clip.audio.split(',').pop());
          url=URL.createObjectURL(new Blob([Uint8Array.from(data,x=>x.charCodeAt(0))],{type:'audio/mpeg'}));
          audio.onplaying=anfang;audio.onended=audio.onerror=ende;audio.src=url;
          audio.play().catch(ende);
        }else if(window.speechSynthesis&&window.SpeechSynthesisUtterance){
          tts=new SpeechSynthesisUtterance(s);tts.lang='de-DE';tts.rate=.98;
          tts.onstart=anfang;tts.onend=tts.onerror=ende;speechSynthesis.speak(tts);
        }else ende();
      }catch(_){ende()}
    });
  }
  function stimme(an){
    laut=!!an;
    try{localStorage.setItem(key,laut?'an':'aus')}catch(_){}
    anzeigen();
    if(!laut){ruhe();hinweis('Hinweise sind stumm. Du kannst weiter mit mir üben.')}
    else if(!kritisch())sage('tonAn');
  }
  function freigeben(){
    frei=true;
    window.Sound?.unlock?.()?.catch(()=>{});
    ruhezeit();
  }
  function gruppe(){
    if(auf('griffStudio'))return $('gRechte').getAttribute('aria-pressed')==='true'?'zupfen':'griff';
    if(auf('stuecke'))return 'stueck';
    const {kurs,slug}=stand();
    return kurs==='perc'||slug==='drumming'?'rhythmus':'kurs';
  }
  const zaehler={};
  function naechster(){
    const g=gruppe(),n=zaehler[g]||0;
    zaehler[g]=(n+1)%5;
    return g+(n+1);
  }
  // Regelmässige, kurze Impulse nur in Spielpausen. Nie in Tests, Aufnahmen oder Lernphasen reden.
  function ruhezeit(){
    clearTimeout(timer);
    if(still())return;
    timer=setTimeout(()=>{
      if(!kritisch()&&!spricht&&!stueck()?.lernen&&panel.hidden&&!document.querySelector('input:focus,textarea:focus,select:focus')&&
          (!auf('stuecke')||stueck()))sage(naechster());
      else ruhezeit();
    },38000);
  }
  function zeigePanel(zeigen,freigabe=false){
    panel.hidden=!zeigen;$('dcKontakt').setAttribute('aria-expanded',String(zeigen));
    $('dcFreigabe').hidden=!zeigen||!freigabe;
    if(!zeigen)return;
    panel.scrollTop=0;
    const knoepfe=$('dcAuswahl');knoepfe.replaceChildren();
    const song=stueck();
    const ueben=document.querySelector('#musikraum .weLek:not([hidden])');
    const r=auf('stuecke')&&!$('musikraum').hidden&&ueben?
      ['Ansatz','Kontakt','Ausklang','Wechsel erklären','Nächster Wechsel','Wiederholen']:
      auf('stuecke')&&!$('musikraum').hidden&&!$('mrSpiel')?.hidden?
      ['Original','Gitarrenvorschlag',...(!$('mrTraining')?.hidden?['Wechsel üben']:[]),'Halbes Tempo','Griffbrett','Du dran','Zurück zum Kurs']:
      auf('stuecke')&&!$('musikraum').hidden&&$('slTitel')?.classList.contains('vbVideo')?
      !$('vbFolge')?.hidden?['Wechsel üben','Folge vorspielen',!$('vbZumOriginal')?.hidden?'Original langsam':'Halbes Tempo','Greifhand','Schlaghand','Welche Saite?']:
      ['Ausschnitt wiederholen','Vorspielen','Welche Saite?','Griff üben','Zurück zum Kurs']:
      song?[song.pause?'Weiter':song.spielt?'Pause':'Stück lernen','Noch mal','Langsamer','Welche Saite?','Was kommt danach?','Ganzes Stück','Zurück zum Kurs']:
      auf('griffStudio')?['Vorspielen','Ich-Sicht','Zupfhand','Langsamer','Zurück zum Kurs']:
      ['Übe mit mir','Lerne mit mir Feuerfalter','Zeig mir die Stücke','Drumming','Am zu C','Nächste Übung'];
    for(const s of r){
      const b=document.createElement('button');b.type='button';b.textContent=s;
      b.onclick=()=>senden(s);knoepfe.append(b);
    }
    $('dcStart').hidden=!window.SprachBefehl?.supported;
    $('dcDatenschutz').textContent=window.SprachBefehl?.supported?
      'Dein Browser kann Sprache online verarbeiten. Nutze Kopfhörer. „Mikro aus“ beendet die Sprachsteuerung.':
      'Dieser Browser bietet keine Sprachsteuerung. Tippe deinen Wunsch ein oder nutze die Auswahl.';
  }
  function ausfuehren(text){
    const wert=String(text||'').trim();
    if(!wert||wert.length>400)return false;
    clearTimeout(ansage);
    const behandelt=!!window.DanielSteuerung?.ausfuehren(wert);
    if(behandelt){
      if(auf('fragDaniel'))$('fragDaniel').close();
      zeigePanel(false);
      feld.value='';
      aktualisieren();
      const w=sauber(wert);
      const id=/^(pause|kurze pause|mach pause|anhalten)$/.test(w)?'pause':
        /^(langsamer|spiel es langsamer|langsamer spielen)$/.test(w)?'langsamer':'';
      if(id&&!kritisch()&&!spricht)sage(id);
    }
    return behandelt;
  }
  function senden(text){
    if(!text.trim())return;
    if(!stueck()?.ansage)ruhe();
    if(ausfuehren(text))return;
    const antwort=window.FragDaniel?.lokal(text);
    if(!antwort)return;
    feld.value='';zeigePanel(true);
    if(!kritisch())sage(antwort);else hinweis(antwort);
  }
  function mikroAus(){
    erkennung?.stop();aktiv=false;anzeigen();
  }
  function eigenstimme(text){
    // Auch während einer Ansage sind Steuerwünsche möglich. Die gerade
    // ausgegebenen Sätze und deren Fragmente dürfen sich nicht selbst auslösen.
    const t=sauber(text);
    if(/^(pause|stopp?|stimme aus|leise|halt)$/.test(t))return false;
    const eigen=(spricht||performance.now()<unterbrochenBis)?gespraech:'';
    const unterricht=stand().action==='teach'?sauber($('sentence').textContent):'';
    return [eigen,unterricht].some(s=>s&&(' '+s+' ').includes(' '+t+' '));
  }
  const erkennung=window.SprachBefehl?.create({
    extras:{get:text=>text},
    onStatus(status,msg){
      const neu=zustand!=='listening';
      zustand=status;aktiv=['start','listening'].includes(status);anzeigen();
      if(status==='error'||status==='off')hinweis(msg);
      else if(neu&&status==='listening'&&!spricht){
        if(!erklaert&&laut&&!kritisch()&&!stueck()?.lernen){
          erklaert=true;sage('sprache');
        }else hinweis('Ich höre zu. Sag mir, was du spielen möchtest.');
      }
    },
    onCommand(text){
      if(!aktiv||document.hidden)return;
      if(/^(?:mikro(?:fon)? aus|hör auf zuzuhören)$/.test(text)){mikroAus();return}
      if(eigenstimme(text))return;
      if(!stueck()?.ansage)ruhe();
      if(ausfuehren(text))return;
      if(/^(wie |wo |was |warum |wieso |welche|ich |meine? |mir |kannst |es )/.test(text))senden(text);
      else hinweis('Das habe ich nicht verstanden. Sag „Vorspielen“ oder „Langsamer“.');
    }
  });
  $('dcStart').onclick=()=>{
    if(!erkennung||!window.SprachBefehl.supported)return;
    ruhe();window.Studio?.mikroAus();zeigePanel(false);freigeben();erkennung.start();
  };
  mic.onclick=()=>{if(aktiv)mikroAus();else zeigePanel($('dcFreigabe').hidden,true)};
  ton.onclick=()=>{freigeben();stimme(!laut)};
  $('dcKontakt').onclick=()=>zeigePanel(panel.hidden);
  $('dcSchliessen').onclick=()=>{zeigePanel(false);$('dcKontakt').focus()};
  $('dcForm').onsubmit=e=>{e.preventDefault();freigeben();senden(feld.value)};
  $('dcAktion').onclick=()=>{freigeben();senden(aktion)};
  bar.addEventListener('keydown',e=>{
    if(e.key==='Escape'&&!panel.hidden){e.preventDefault();e.stopPropagation();zeigePanel(false);$('dcKontakt').focus()}
  });
  let wechselStatus='';
  function aktualisieren(){
    const song=stueck(),kurs=stand(),griff=auf('griffStudio'),wahl=auf('stuecke');
    const dialog=['fragDaniel','lernprofil','pop','griffStudio','library','stuecke','downloads']
      .map($).find(d=>d?.open&&d.matches(':modal'));
    const gross=$('photo').classList.contains('grossBild');
    const platz=dialog||(gross?$('photo'):home);
    const ortGeaendert=bar.parentNode!==platz;
    if(ortGeaendert){
      zeigePanel(false);
      if(platz===home||gross&&!dialog)platz.append(bar);
      else if(platz.id==='library')platz.prepend(bar);
      else platz.firstElementChild.after(bar);
      if(spricht&&!song?.lernen)ruhe();
    }
    const vorher=ziel;
    const wechsel=kurs.action==='wechsel'&&!dialog;
    const raum=wahl&&!$('musikraum').hidden;
    const video=raum&&$('slTitel')?.classList.contains('vbVideo');
    const datei=raum&&!$('mrSpiel')?.hidden;
    ziel=griff?'griff':video?'vergleich':datei?'datei':raum?'eigen':song?'lied-'+song.id:wahl?'wahl':dialog?dialog.id:wechsel?'wechsel-'+kurs.kurs+kurs.nr:kurs.kurs+kurs.nr;
    if(ziel!==vorher){
      if(!spricht){
        const text=griff?'Tippe einen Finger an, um die Saite zu hören.':
          song?song.titel+' · Ich zeige dir die Stellen nacheinander.':
          video?'Teile den Tab-Ton, dann spiele ich zum Video mit.':
          datei?'Hör das Original langsam. Vergleiche danach meinen Vorschlag.':
          raum?'Wähle eine Aufnahme oder einen Songlink.':
          wahl?'Welches Stück möchtest du lernen?':
          dialog?'Wie kann ich dir helfen?':
          wechsel?'Tippe auf den Pfeil, um die Bewegung anzuhalten.':
          vorher?kurs.titel+' · '+kurs.bpm+' BPM':'Ich zeige dir die Übung oder ein ganzes Stück.';
        hinweis(text);
        if(vorher&&!still()&&!kritisch()&&(!dialog||griff||wahl)) {
          clearTimeout(ansage);
          const bei=ziel;
          ansage=setTimeout(()=>{
            if(ziel===bei&&!kritisch()&&!spricht&&!stueck()?.lernen)sage(griff?'griff1':song?'stueck1':wahl?'wahl':naechster());
          },550);
        }
      }
    }
    const pause=(kurs.action==='teach'||kurs.slug==='drumming')&&window.Sound?.paused?.();
    if(!spricht&&song&&wechselStatus!==[song.id,song.pause,song.spielt,song.lernen,song.phase].join('/')){
      wechselStatus=[song.id,song.pause,song.spielt,song.lernen,song.phase].join('/');
      if(song.pause)hinweis('Pause · Weiter ab Takt '+song.von);
      else if(song.spielt&&!song.lernen)hinweis(song.titel+' · '+song.bpm+' BPM');
    }
    if(!song)wechselStatus='';
    const stop=kurs.action&&!pause||song?.spielt||(griff&&$('gSpielen').textContent.includes('Stopp'));
    const label=wechsel?($('kurswechsel').dataset.spielt==='true'?'Pause':'Vorspielen'):song?.lernen?'Einsatz erklären':stop?'Pause':pause?'Weiter':song?'Stück lernen':griff?'Vorspielen':
      wahl?'Mit Daniel lernen':dialog?'Zurück zum Kurs':'Stück lernen';
    aktion=label;
    const b=$('dcAktion');
    // Bei offener Auswahl soll die Person ihren Titel selbst bestimmen.
    b.hidden=!!(wahl&&!song)||!!(dialog&&['lernprofil','fragDaniel','downloads'].includes(dialog.id));
    if(b.textContent!==label)b.textContent=label;
    b.title=!song&&label==='Stück lernen'?'Mit „'+(window.STUECKE?.find(s=>s.id===window.Stuecke?.zuletzt?.())?.titel||'Stomp in E')+'“ beginnen':label;
  }
  function aktualisiereSpaeter(){
    requestAnimationFrame(aktualisieren);
  }
  document.addEventListener('toggle',e=>{
    if(e.target.tagName==='DIALOG')aktualisieren();
  },true);
  document.addEventListener('close',aktualisiereSpaeter,true);
  new MutationObserver(()=>{
    if(!spricht&&stand().action==='teach')hinweis($('sentence').textContent);
  }).observe($('sentence'),{childList:true});
  const beobachten=new MutationObserver(aktualisieren);
  for(const id of ['stuecke','griffStudio','pop','library','downloads','lernprofil']){
    beobachten.observe($(id),{attributes:true,attributeFilter:['open']});
  }
  beobachten.observe($('musikraum'),{subtree:true,attributes:true,attributeFilter:['hidden']});
  if($('kurswechsel'))beobachten.observe($('kurswechsel'),{attributes:true,attributeFilter:['data-spielt']});
  beobachten.observe($('photo'),{attributes:true,attributeFilter:['class']});
  beobachten.observe(document.body,{attributes:true,attributeFilter:['data-lehrer']});
  for(const id of ['title','stueckKopf','stueckStatus','gSpielen','pausePart','drTurn']){
    beobachten.observe($(id),{childList:true,subtree:true});
  }
  // Ein Klick auf die bestehenden Studiotasten hat Vorrang vor einem spontanen Tipp.
  document.addEventListener('click',e=>{
    clearTimeout(ansage);
    if(!frei&&e.isTrusted){
      freigeben();
      if(bar.parentNode===home&&!bar.contains(e.target)&&!e.target.closest('button,a,select,summary,input,textarea')){
        ansage=setTimeout(()=>{if(!spricht&&!kritisch()&&!begruesst){begruesst=true;sage('hallo')}},450);
      }
    }
    if(!bar.contains(e.target)){
      zeigePanel(false);
      if(e.target.closest('button,a,select,summary,input'))ruhe();
      if(e.target.closest('#reiseErlauben,#fdMic,#griffStart,#liveClass,#perLive,#soloLive,#liveImmer,#tune'))mikroAus();
      aktualisiereSpaeter();
    }
    ruhezeit();
  },true);
  document.addEventListener('visibilitychange',()=>{
    if(document.hidden){mikroAus();ruhe();clearTimeout(timer);clearTimeout(ansage)}
    else ruhezeit();
  });
  window.addEventListener('pagehide',()=>{mikroAus();ruhe();clearTimeout(timer);clearTimeout(ansage)});
  // Der Browser braucht die erste bewusste Berührung für Audio.
  $('dcKontakt').addEventListener('click',()=>{
    freigeben();
    if(!panel.hidden&&!kritisch()&&laut&&!spricht&&!begruesst&&bar.parentNode===home){
      begruesst=true;sage('hallo');
    }
  });
  anzeigen();aktualisieren();setTimeout(blinzeln,3900);
  return Object.freeze({sage,hinweis,ruhe,stimme,mikroAus,ausfuehren,get spricht(){return !!spricht}});
})();
