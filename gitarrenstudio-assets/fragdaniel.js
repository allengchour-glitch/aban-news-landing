/* «Frag Daniel»: Fragen an den Lehrer, Antwort von einer KI (Server /api/gitarre-frage).
   Das Fenster bleibt im Kurs neben dem Lehrer offen. Über der Live-Auswertung öffnet es modal.
   Vorlesen mit der Stimme des Browsers; der 3D-Lehrer bewegt dazu die Lippen
   (Lippenkurve aus dem Text geschätzt, nicht aus dem Ton gemessen). */
window.FragDaniel=(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const ID=9001, HZ=50, VERLAUF='aban.fragdaniel.v1';
  const basis=[
    ['Haltung','Wie halte ich die Gitarre richtig?'],
    ['Im Takt bleiben','Was mache ich, wenn ich aus dem Takt komme?'],
    ['Übungsdauer','Wie lange soll ich am Tag üben?'],
    ['Finger tun weh','Mir tun die Finger weh. Was tun?']
  ];
  const zeichen={K:'Kick',N:'Snare',T:'Tap',g:'leiser Tap',X:'Snap',S:'Slap',E:'Em',A:'Am',D:'D-Dur',F:'Schnipsen','.':'Pause'};
  function themen(info){
    if(!info?.pro)return basis;
    const p=info.pattern||'',solo=/[0-6]/.test(p),auswahl=[];
    const befund=String(info.befund||'').trim();
    if(befund){
      const stelle=[info.fokus,befund].filter(Boolean).join(' · ').slice(0,250).replace(/[. ]+$/,'');
      const ziel=/Timing sitzt|saubere Timing-Runden/.test(befund)?
        'Wie mache ich die Figur anspruchsvoller, ohne schneller zu spielen?':
        'Wie übe ich das gezielt? Woran höre ich den Fortschritt?';
      auswahl.push(['Meine Runde',stelle+'. '+ziel]);
    }
    if(solo){
      if(/[0-2]/.test(p)&&/[3-6]/.test(p))
        auswahl.push(['Saitenwechsel','Wie wechsle ich mit zwei Fingern gleich laut zwischen der H-Saite und der hohen e-Saite?']);
      auswahl.push(['Phrasierung','Welche Töne würdest du betonen? Zeig mir zwei Varianten und beschreibe ihre Wirkung.']);
    }else{
      if(/[EAD]/.test(p))auswahl.push(['Griffwechsel','Wann kann ich den nächsten Griff vorbereiten und welche Finger kann ich liegen lassen?']);
      if(info.steps===12)auswahl.push(['Triolen','Wie halte ich Triolen bei verschobenen Akzenten gleich lang? Zähl mir die Stelle vor.']);
      if(p.includes('X')&&p.includes('S'))auswahl.push(['Snap und Slap','Wie wechsle ich flüssig zwischen Snap und Slap? Wo kann ich die Bewegung verkürzen?']);
      if(p.includes('g'))auswahl.push(['Leise Schläge','Wie hebe ich die Hauptschläge von den leisen Taps ab? Gib mir eine Übung mit drei Lautstärken.']);
      if(info.steps===16)auswahl.push(['Synkopen','Wie versetze ich einen Akzent um ein Sechzehntel, während der Fuss die Viertel hält? Zähl mit.']);
    }
    auswahl.push(['Ohne Klick','Wie prüfe ich meinen inneren Puls, wenn der Klick einen Takt lang aussetzt?'],
      ['Variieren','Wie gestalte ich den letzten Schlag als Überleitung zum nächsten Takt? Nenne zwei Varianten.'],
      ['Akzente','Wie lege ich eine 3-3-2-Betonung über acht gleich lange Achtel? Zeig mir die Akzente.'],
      ['Feinschliff','Welche zwei Stellen sollte ich beim Aufnehmen abhören? Gib mir ein konkretes Klangziel.']);
    return auswahl.slice(0,4);
  }
  let verlauf=[], laeuft=false, vorher='', sprechen=true;
  try{const v=JSON.parse(localStorage.getItem(VERLAUF)||'null');if(v&&Array.isArray(v.liste))verlauf=v.liste.slice(-12);if(v&&v.sprechen===false)sprechen=false}catch(_){}
  const speichern=()=>{try{localStorage.setItem(VERLAUF,JSON.stringify({liste:verlauf.slice(-12),sprechen}))}catch(_){}};

  // Lippenkurve aus dem Text: vier Kanäle je 1/50 s (Kiefer, breit, rund, geschlossen), Base64.
  function lippen(text,sekunden){
    const n=Math.max(2,Math.round(sekunden*HZ)), out=new Uint8Array(n*4);
    const t=String(text).toLowerCase();
    for(let i=0;i<n;i++){
      const c=t[Math.min(t.length-1,Math.floor(i/n*t.length))]||' ';
      const j=i*4;
      if(/[aä]/.test(c)){out[j]=230;out[j+1]=90}
      else if(/[eiy]/.test(c)){out[j]=120;out[j+1]=220}
      else if(/[oöuü]/.test(c)){out[j]=140;out[j+2]=220}
      else if(/[bpm]/.test(c)){out[j+3]=255}
      else if(/[a-zß]/.test(c)){out[j]=70;out[j+1]=60}
    }
    let s='';for(let i=0;i<out.length;i++)s+=String.fromCharCode(out[i]);
    return btoa(s);
  }
  const dauer=text=>Math.max(1,String(text).length/14);   // Browserstimme: rund 14 Zeichen je Sekunde (geschätzt)

  function lehrer(zustand){
    if(zustand){vorher=document.body.dataset.lehrer||'';document.body.dataset.lehrer=zustand}
    else if(document.body.dataset.lehrer==='talk')document.body.dataset.lehrer=vorher;
  }
  function stumm(){
    try{speechSynthesis.cancel()}catch(_){}
    try{window.Handbild?.stop()}catch(_){}
    lehrer('');
  }
  // Daniels echte Stimme (ElevenLabs vom Server): über die Tonausgabe des Studios, mit Lippen.
  let nummer=0;
  function echteStimme(ton){
    if(!window.Sound?.voice)return false;
    try{
      const id=9100+(nummer++%800),ss=window.Stundenstimme=window.Stundenstimme||{};
      ss[id]={audio:ton.audio,lip:ton.lip};
      window.Handbild?.prepare?.(true);
      lehrer('talk');
      Sound.voice(id,()=>{try{window.Handbild?.stop()}catch(_){}lehrer('');delete ss[id]},window.Handbild?.speak)
        .catch(()=>{lehrer('');delete ss[id]});
      return true;
    }catch(_){return false}
  }
  function vorlesen(text,immer){
    lehrer('talk');
    const ende=()=>{try{window.Handbild?.stop()}catch(_){}lehrer('')};
    const lippenStart=()=>{
      try{
        window.Sound?.unlock?.();
        const ss=window.Stundenstimme=window.Stundenstimme||{};
        ss[ID]={lip:lippen(text,dauer(text))};
        window.Handbild?.speak(ID,window.Sound?.audible?window.Sound.audible():0);
      }catch(_){}
    };
    if(!(sprechen||immer)||!('speechSynthesis' in window)||typeof SpeechSynthesisUtterance!=='function'){
      lippenStart();setTimeout(ende,dauer(text)*1000);return;
    }
    try{
      speechSynthesis.cancel();
      const u=new SpeechSynthesisUtterance(text);
      u.lang='de-CH';u.rate=1;
      const stimmen=speechSynthesis.getVoices();
      const v=stimmen.find(x=>/^de-CH/i.test(x.lang))||stimmen.find(x=>/^de/i.test(x.lang));
      if(v){u.voice=v;u.lang=v.lang}
      // Manche Browser sprechen nicht oder melden den Start nie: dann Lippen ohne Ton, Ende nach Schätzung.
      let gestartet=false;
      const los=()=>{if(gestartet)return;gestartet=true;lippenStart();setTimeout(ende,dauer(text)*1000+4000)};
      u.onstart=los;u.onend=ende;u.onerror=()=>{los();ende()};
      speechSynthesis.speak(u);
      setTimeout(()=>{if(!gestartet){los();setTimeout(ende,dauer(text)*1000)}},1200);
    }catch(_){lippenStart();setTimeout(ende,dauer(text)*1000)}
  }

  function kontext(){
    const info=window.Studio?.coachInfo?.();
    const teile=[$('category')?.textContent,info?.titel||$('title')?.textContent].map(s=>String(s||'').trim()).filter(Boolean);
    const bpm=info?.bpm?info.bpm+' BPM':document.querySelector('#bpm,#tempo')?.textContent?.trim();
    if(bpm)teile.push('Tempo '+bpm);
    // Der Befund bleibt lokal, bis er als sichtbarer Fragetext abgeschickt wird.
    if(info?.pro){
      const {pattern:p,steps,bar}=info;
      teile.push('Fortgeschrittenes Spiel');
      if(p&&[8,12,16].includes(steps)){
        const code=k=>{
          const n=window.SAITE?.[k];
          return n?n.name+' (Saite '+n.string+', Bund '+n.fret+')':zeichen[k]||k;
        };
        const regel=[...new Set(p)].map(k=>k+'='+code(k)).join(', ');
        teile.push('4/4 mit '+steps+' Feldern je Takt',regel);
        for(let i=0;i<p.length;i+=steps)teile.push('Takt '+(bar==='b'?2:1+i/steps)+' '+p.slice(i,i+steps));
      }
      const hand=$('hand')?.textContent.trim();
      if(hand)teile.push(hand);
    }
    return teile.length?'Aktuelle Lektion · '+teile.join(' · '):'';
  }

  let fenster=null,muster='',diktat=null;
  function entwurf(text,knopf){
    const feld=$('fdFrage');
    feld.value=text.slice(0,feld.maxLength);
    feld.scrollTop=0;
    muster=knopf?feld.value:'';
    for(const b of $('fdVorschlaege').children)b.setAttribute('aria-pressed',String(knopf===b));
    $('fdSenden').disabled=laeuft||feld.value.trim().length<3;
  }
  function vorschlaege(){
    const info=window.Studio?.coachInfo?.();
    const felder=$('fdVorschlaege');
    const lektion=$('fdThema');
    lektion.hidden=!info?.pro;
    lektion.textContent=info?.pro?info.titel+' · '+info.bpm+' BPM':'';
    const frage=$('fdFrage').value;
    felder.replaceChildren();
    let aktuell;
    for(const [titel,text] of themen(info)){
      const b=document.createElement('button');
      b.type='button';b.textContent=titel;b.title=text;
      b.addEventListener('click',()=>entwurf(text,b));
      if(muster&&muster===text)aktuell=b;
      felder.append(b);
    }
    entwurf(muster&&!aktuell?'':frage,aktuell);
  }
  function zeichne(){
    const log=$('fdLog');if(!log)return;
    log.replaceChildren(...verlauf.map(v=>{const p=document.createElement('p');p.className=v.wer==='du'?'fdDu':'fdDaniel';p.textContent=v.text;return p}));
    if(!verlauf.length){
      const p=document.createElement('p');p.className='fdDaniel';
      p.textContent=window.Studio?.coachInfo?.()?.pro?'Wähle ein Thema oder schreib mir direkt. Du kannst jede Frage vor dem Senden ändern.':'Hallo, ich bin Daniel. Frag mich alles rund ums Gitarrenlernen.';
      log.append(p);
    }
    log.scrollTop=log.scrollHeight;
  }
  function bauen(){
    if(fenster)return fenster;
    fenster=document.createElement('dialog');
    fenster.id='fragDaniel';fenster.setAttribute('aria-label','Frag Daniel');
    fenster.innerHTML='<div class="fdKopf"><strong>Frag Daniel</strong><button type="button" id="fdTon" aria-pressed="true">Vorlesen an</button><button type="button" id="fdZu" class="dismiss" aria-label="Frag Daniel schliessen">×</button></div>'+
      '<span id="fdThema" hidden></span>'+
      '<div id="fdLog" role="log" aria-live="polite"></div>'+
      '<div id="fdVorschlaege" role="group" aria-label="Frage vorbereiten"></div>'+
      '<form id="fdForm"><textarea id="fdFrage" rows="1" minlength="3" maxlength="400" autocomplete="off" placeholder="Deine Frage an Daniel" aria-label="Deine Frage an Daniel"></textarea>'+
      '<button type="button" id="fdMic" aria-label="Frage diktieren" hidden><svg aria-hidden="true"><use href="#mic"/></svg></button>'+
      '<button type="submit" id="fdSenden" disabled>Fragen</button></form>'+
      '<p class="fdHinweis">„Fragen“ sendet Text, Lektion und bis zu vier Chatbeiträge über unseren Server an die KI. Irrtümer möglich. 30 Fragen pro Tag.</p>';
    document.body.append(fenster);
    const feld=$('fdFrage');
    feld.addEventListener('input',()=>{
      muster='';
      for(const b of $('fdVorschlaege').children)b.setAttribute('aria-pressed','false');
      $('fdSenden').disabled=laeuft||feld.value.trim().length<3;
    });
    const wechsel=new MutationObserver(()=>{
      if(!fenster.open)return;
      vorschlaege();
      if(!verlauf.length)zeichne();
    });
    for(const id of ['title','tempo','score'])if($(id))wechsel.observe($(id),{childList:true});
    $('fdZu').addEventListener('click',()=>fenster.close());
    fenster.addEventListener('close',()=>{diktat?.abort();stumm()});
    const ton=$('fdTon');
    const tonZeigen=()=>{ton.textContent=sprechen?'Vorlesen an':'Vorlesen aus';ton.setAttribute('aria-pressed',String(sprechen))};
    ton.addEventListener('click',()=>{sprechen=!sprechen;if(!sprechen)try{speechSynthesis.cancel()}catch(_){}speichern();tonZeigen()});
    tonZeigen();
    $('fdForm').addEventListener('submit',e=>{e.preventDefault();fragen($('fdFrage').value)});
    const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
    if(SR){
      const mic=$('fdMic');mic.hidden=false;
      fenster.querySelector('.fdHinweis').append(' Beim Diktieren kann dein Browser Ton online verarbeiten.');
      mic.addEventListener('click',()=>{
        if(diktat){diktat.abort();return}
        let r;
        const ende=()=>{if(diktat===r){mic.classList.remove('hoert');diktat=null}};
        try{
          r=diktat=new SR();r.lang='de-CH';r.interimResults=false;r.maxAlternatives=1;
          mic.classList.add('hoert');
          r.onresult=e=>{
            const t=e.results[0]?.[0]?.transcript;
            if(fenster.open&&diktat===r&&t)entwurf(t);
          };
          r.onend=ende;r.onerror=ende;
          r.start();
        }catch(_){ende()}
      });
    }
    return fenster;
  }
  async function fragen(text){
    text=String(text||'').trim();
    if(laeuft||!fenster?.open||text.length<3||text.length>400)return;
    laeuft=true;
    const knopf=$('fdSenden');knopf.disabled=true;knopf.textContent='Daniel denkt…';
    entwurf('');
    const alt=verlauf.filter(v=>!v.fehler).slice(-4);
    verlauf.push({wer:'du',text});zeichne();
    lehrer('talk');
    let antwort='',ton=null;
    try{
      const r=await fetch('/api/gitarre-frage',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({frage:text,lektion:kontext(),verlauf:alt,stimme:sprechen})});
      const j=await r.json().catch(()=>({}));
      antwort=j&&j.ok&&j.text?j.text:(j&&j.fehler)||'Daniel ist gerade nicht erreichbar. Bitte gleich nochmals versuchen.';
      if(j&&j.ok){verlauf.push({wer:'daniel',text:antwort});speichern();ton=j.stimme&&j.stimme.audio&&j.stimme.lip?j.stimme:null}
      else verlauf.push({wer:'daniel',text:antwort,fehler:true});
    }catch(_){
      antwort='Keine Verbindung. Bitte prüfe dein Internet und versuch es nochmals.';
      verlauf.push({wer:'daniel',text:antwort,fehler:true});
    }
    zeichne();
    lehrer('');
    if(fenster?.open&&sprechen&&!(ton&&echteStimme(ton)))vorlesen(antwort);
    knopf.disabled=$('fdFrage').value.trim().length<3;knopf.textContent='Fragen';laeuft=false;
  }
  function oeffnen(runde=false){
    const f=bauen();vorschlaege();zeichne();
    if(document.getElementById('pop')?.open){
      if(f.open)f.close();
      f.showModal();
    }else if(!f.open)f.show();
    if(runde===true&&(!$('fdFrage').value||muster)){
      const erster=$('fdVorschlaege').firstElementChild;
      if(erster?.textContent==='Meine Runde')erster.click();
    }
    $('fdLog').scrollTop=$('fdLog').scrollHeight;
  }
  function einhaengen(){
    const liste=document.querySelector('#mehr .mehrListe');
    if(!liste||$('fragDanielOeffnen'))return;
    const b=document.createElement('button');
    b.id='fragDanielOeffnen';b.textContent='Frag Daniel';
    b.addEventListener('click',oeffnen);
    liste.prepend(b);
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',einhaengen);else einhaengen();
  return Object.freeze({oeffnen,fragen,lippen,dauer,vorlesen});
})();
