/* «Frag Daniel»: Fragen an den Lehrer, Antwort von einer KI (Server /api/gitarre-frage).
   Das Fenster ist nicht modal, damit der Lehrer beim Antworten sichtbar bleibt.
   Vorlesen mit der Stimme des Browsers; der 3D-Lehrer bewegt dazu die Lippen
   (Lippenkurve aus dem Text geschätzt, nicht aus dem Ton gemessen). */
window.FragDaniel=(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const ID=9001, HZ=50, VERLAUF='aban.fragdaniel.v1';
  const VORSCHLAEGE=['Wie halte ich die Gitarre richtig?','Was mache ich, wenn ich aus dem Takt komme?','Wie lange soll ich am Tag üben?','Mir tun die Finger weh. Was tun?'];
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
    const teile=[$('category')?.textContent,$('title')?.textContent].map(s=>String(s||'').trim()).filter(Boolean);
    const bpm=document.querySelector('#bpm,#tempo')?.textContent?.trim();
    if(bpm)teile.push('Tempo '+bpm);
    return teile.length?'Aktuelle Lektion: '+teile.join(' · '):'';
  }

  let fenster=null;
  function zeichne(){
    const log=$('fdLog');if(!log)return;
    log.replaceChildren(...verlauf.map(v=>{const p=document.createElement('p');p.className=v.wer==='du'?'fdDu':'fdDaniel';p.textContent=v.text;return p}));
    if(!verlauf.length){
      const p=document.createElement('p');p.className='fdDaniel';
      p.textContent='Hallo, ich bin Daniel. Frag mich alles rund ums Gitarrenlernen.';
      log.append(p);
    }
    log.scrollTop=log.scrollHeight;
  }
  function bauen(){
    if(fenster)return fenster;
    fenster=document.createElement('dialog');
    fenster.id='fragDaniel';fenster.setAttribute('aria-label','Frag Daniel');
    fenster.innerHTML='<div class="fdKopf"><strong>Frag Daniel</strong><button type="button" id="fdTon" aria-pressed="true">Vorlesen an</button><button type="button" id="fdZu" class="dismiss" aria-label="Frag Daniel schliessen">×</button></div>'+
      '<div id="fdLog" role="log" aria-live="polite"></div>'+
      '<div id="fdVorschlaege"></div>'+
      '<form id="fdForm"><input id="fdFrage" maxlength="400" autocomplete="off" placeholder="Deine Frage an Daniel" aria-label="Deine Frage an Daniel"><button type="button" id="fdMic" aria-label="Frage sprechen" hidden>🎤</button><button id="fdSenden">Fragen</button></form>'+
      '<p class="fdHinweis">Antworten kommen von einer KI und können falsch sein. Höchstens 30 Fragen am Tag. Deine Frage geht an unseren Server und an den KI-Anbieter, gespeichert wird sie nur auf diesem Gerät.</p>';
    document.body.append(fenster);
    const vor=$('fdVorschlaege');
    for(const f of VORSCHLAEGE){const b=document.createElement('button');b.type='button';b.textContent=f;b.addEventListener('click',()=>fragen(f));vor.append(b)}
    $('fdZu').addEventListener('click',()=>{stumm();fenster.close()});
    fenster.addEventListener('close',stumm);
    const ton=$('fdTon');
    const tonZeigen=()=>{ton.textContent=sprechen?'Vorlesen an':'Vorlesen aus';ton.setAttribute('aria-pressed',String(sprechen))};
    ton.addEventListener('click',()=>{sprechen=!sprechen;if(!sprechen)try{speechSynthesis.cancel()}catch(_){}speichern();tonZeigen()});
    tonZeigen();
    $('fdForm').addEventListener('submit',e=>{e.preventDefault();fragen($('fdFrage').value)});
    const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
    if(SR){
      const mic=$('fdMic');mic.hidden=false;
      mic.addEventListener('click',()=>{
        try{
          const r=new SR();r.lang='de-CH';r.interimResults=false;r.maxAlternatives=1;
          mic.classList.add('hoert');
          r.onresult=e=>{const t=e.results[0]?.[0]?.transcript||'';$('fdFrage').value=t;if(t.trim().length>=3)fragen(t)};
          r.onend=()=>mic.classList.remove('hoert');r.onerror=()=>mic.classList.remove('hoert');
          r.start();
        }catch(_){mic.classList.remove('hoert')}
      });
    }
    return fenster;
  }
  async function fragen(text){
    text=String(text||'').trim();
    if(laeuft||text.length<3)return;
    laeuft=true;
    const knopf=$('fdSenden');knopf.disabled=true;knopf.textContent='Daniel denkt…';
    $('fdFrage').value='';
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
    if(!(ton&&sprechen&&echteStimme(ton)))vorlesen(antwort);
    knopf.disabled=false;knopf.textContent='Fragen';laeuft=false;
  }
  function oeffnen(){
    const f=bauen();zeichne();
    if(!f.open)f.show();
    $('fdFrage').focus();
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
