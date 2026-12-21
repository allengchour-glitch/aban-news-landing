/* Einzelschläge in Vierteltempo. Die Originalzeit 0 ist der Tonbeginn. */
window.Zeitlupe=(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const panel=$('detail'),stage=document.querySelector('.stage'),targets=$('targets');
  const replay=$('detailReplay'),range=$('detailSeek'),tip=$('detailTip'),picks=$('detailPicks');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const advice=$('detailSpeak');
  let active=null,frame=0,version=0,playing=false,speaking=false,symbol='',limit=400,lastView;
  const label=$('treffer'),folge=$('tapFolge'),schritte=[...folge.querySelectorAll('b')];
  const tapsymbol=k=>k==='g'||k==='T'||k==='N';
  let vergleich=false,ursprung,zeigePhase;
  const hints={
    K:'Den weichen Handballen neben dem Steg kurz aufsetzen.',
    T:'Mit zwei Kuppen locker aufs Schlagbrett tippen.',
    g:'Zeige- und Mittelfinger zusammen aufs Schlagbrett tippen. Nur wenige Millimeter ausholen.',
    N:'Beide Kuppen kurz aufs Schlagbrett federn lassen.',
    S:'Den Daumen auf die gedämpfte tiefe E-Saite fallen lassen.',
    X:'Die gedämpfte E-Saite leicht anheben und loslassen.',
    E:'Ab der D-Saite über die vier dünnen Saiten streichen.',
    D:'Ab der D-Saite über die vier dünnen Saiten streichen.',
    A:'Ab der A-Saite über fünf Saiten streichen.'
  };
  const grips={
    E:'Mittelfinger auf A, Ringfinger auf D. Beide im zweiten Bund.',
    A:'Zeigefinger auf H im ersten Bund. Mittel- und Ringfinger auf D und G im zweiten.',
    D:'G und hohe e im zweiten Bund greifen, H im dritten.'
  };
  // Dieselben Auflagepunkte wie im Griffmodell, in Zentimetern ab Steg.
  const string=(x,n,z=1.16)=>[x,(n-3.5)*(1.1-.4*x/64.8),z];
  const frets={E:[[59.68,5],[58.27,4]],A:[[62.13,2],[59.88,4],[58.18,3]],
    D:[[60.04,3],[58.16,1],[55.77,2]]};
  const taps=[[11.10,-6.34,.09],[9.80,-7.95,.09]];
  function points(left,t){
    const n=SAITE[symbol];
    if(left){
      if(n)return [string(({0:64.7,1:62.01,3:55.4,5:49.8})[n.fret],n.string)];
      return (frets[symbol]||[[59.46,6]]).map(([x,s])=>string(x,s));
    }
    if(n)return [string(n.string===1?11.94:14.12,n.string)];
    if(frets[symbol]){
      const k=symbol==='A'?5:4;
      return [string(13.75,Math.max(1,k-Math.max(0,t)/15))];
    }
    if(symbol==='K')return [[4.45,7.70,0]];
    if(symbol==='X'||symbol==='S')return [string(symbol==='X'?15:13.92,6)];
    if(symbol==='g')return [[11.11,-6.37,.089],[9.81,-7.98,.089]];
    return taps;
  }
  function explain(left,phase){
    if(tapsymbol(symbol)){
      if(vergleich&&!left)return 'Mit denselben zwei Kuppen tippen. Einmal betont, zweimal ganz leise.';
      if(left){
        if(phase<0&&!vergleich)return 'Links den Mittelfinger zur dicken E-Saite führen. Der Daumen stützt den Hals.';
        return 'Links Saite 6 mit dem Mittelfinger nur berühren. Rechts tippst du.';
      }
      if(phase>0)return 'Beide Finger gleich wieder abfedern lassen. Das Handgelenk bleibt locker.';
      if(symbol==='g')return phase<0?'Zeige- und Mittelfinger nur wenige Millimeter über dem Schlagbrett halten.':'Mit den Kuppen von Zeige- und Mittelfinger ganz leise aufs Schlagbrett tippen.';
      if(symbol==='T')return phase<0?'Rechts Zeige- und Mittelfinger locker anheben. Für den Akzent etwas weiter ausholen.':'Mit Zeige- und Mittelfinger zusammen aufs Schlagbrett tippen. Das T ist der Akzent.';
      return 'Die Kuppen von Zeige- und Mittelfinger kurz aufs Schlagbrett federn lassen.';
    }
    const note=SAITE[symbol];
    if(note){
      if(!left)return note.string===1?'Mit dem Mittelfinger die hohe e-Saite zupfen.':'Mit dem Zeigefinger die H-Saite zupfen.';
      const f=({1:'Zeigefinger',3:'Ringfinger',5:'Kleiner Finger'})[note.fret];
      return 'Saite '+note.string+' · '+(f?f+' im '+note.fret+'. Bund.':'Leer spielen. Die Saite bleibt frei.');
    }
    return left?(grips[symbol]||'Die tiefe E-Saite sanft berühren. Keinen Bund drücken.'):hints[symbol];
  }
  function project(view,screen,hand){
    const ms=range.valueAsNumber;
    const left=view==='links';
    const phase=playing&&Math.abs(ms)<=24?0:Math.sign(ms);
    if(view!==lastView||phase!==zeigePhase){
      tip.textContent=explain(left,phase);lastView=view;zeigePhase=phase;
      for(const [i,el] of [...$('phasen').children].entries())
        el.setAttribute('aria-pressed',String(i-1===phase));
      label.hidden=!(tapsymbol(symbol)&&view!=='lehrer')||speaking;
      label.dataset.seite=view;
      $('zielName').textContent=left?'6 · Tiefe E-Saite':'Schlagbrett';
      targets.classList.toggle('daempfen',left&&tapsymbol(symbol));
      targets.classList.toggle('beruehrt',phase===0);
    }
    if(!label.hidden){
      const xy=([x,y])=>(x*100).toFixed(2)+' '+(y*100).toFixed(2);
      if(left){
        const ziel=xy(screen(59.46,1.83241,1.181));
        $('saiteSechs').setAttribute('d','M'+xy(screen(...string(44,6,1.1)))+' L'+xy(screen(...string(64.8,6,1.1))));
        $('zeiger').setAttribute('d','M19 16 L19 25 L'+ziel);
      }else{
        // Abstand der beiden Kontaktpunkte des Modells zum Schlagbrett.
        // Das kleine Profil vergrössert den kaum sichtbaren Weg beim leisen Tap.
        if(hand){
          const mm=Math.max(0,10*(Math.min(hand[3565*3+2],hand[2694*3+2])-.089));
          const h=$('tapHoehe');
          h.style.setProperty('--weg',Math.min(19,mm*1.5).toFixed(2)+'px');
          const wert=mm<.1?'Kontakt':mm<1?'< 1 mm':'≈ '+Math.round(mm)+' mm';
          if(h.lastElementChild.textContent!==wert)h.lastElementChild.textContent=wert;
        }
        const [a,b]=points(false,ms).map(p=>xy(screen(...p)));
        $('zeiger').setAttribute('d','M82 81 L72 81 L'+a+' M72 81 L'+b);
      }
    }
    const spots=points(left,ms);
    const strength=Math.max(0,1-Math.abs(ms)/100);
    targets.classList.toggle('wide',view==='lehrer');
    targets.classList.toggle('pair',spots.length>1);
    targets.style.setProperty('--power',strength.toFixed(3));
    for(let j=0;j<targets.children.length;j++){
      const ring=targets.children[j];
      ring.hidden=!spots[j];
      if(ring.hidden)continue;
      const [x,y]=screen(...spots[j]);
      ring.style.left=x*100+'%';ring.style.top=y*100+'%';
    }
  }
  function interrupt(){
    ++version;
    if(vergleich){
      vergleich=false;folge.setAttribute('aria-pressed','false');
      folge.querySelector('use').setAttribute('href','#play');
      folge.querySelector('span').textContent='Mitspielen';
      $('tapHilfe').textContent='Betont · leise · leise';
      schritte.forEach(b=>b.classList.remove('jetzt'));
      if(active)auswahl(ursprung);
    }
    if(playing||speaking)Sound.stop();
    if(speaking){
      speaking=false;
      Handbild.stop(true);
      stage.classList.remove('explaining');
      advice.setAttribute('aria-pressed','false');
      advice.setAttribute('aria-label','Tipp zur Bewegung anhören');
      advice.lastElementChild.textContent='Tipp';
      advice.querySelector('use').setAttribute('href','#speaker');
      targets.hidden=false;
    }
    cancelAnimationFrame(frame);
    playing=false;
    replay.querySelector('use').setAttribute('href','#play');
    replay.setAttribute('aria-label','In Vierteltempo abspielen');
  }
  function close(){
    if(!active)return;
    active=null;
    interrupt();
    stage.classList.remove('studying');
    panel.hidden=targets.hidden=label.hidden=advice.hidden=true;
    Handbild.leave();
  }
  function failed(){
    if(!active)return;
    active.exit();
    $('status').textContent='3D fehlt · Ton & Tabs aktiv';
  }
  function display(ms,paar=null){
    range.value=Math.round(ms);
    const value=range.valueAsNumber;
    range.setAttribute('aria-valuetext',value===0?'Kontakt':Math.abs(value)+' Millisekunden '+(value<0?'vor':'nach')+' dem Anschlag');
    Handbild.inspect(symbol,value/1000,project,failed,paar||vergleich);
  }
  function contact(){
    interrupt();
    display(0);
    if(!active)return;
    const id=version;
    Sound.pad(symbol).catch(()=>{if(id===version)tip.textContent='Ton nicht verfügbar.'});
  }
  function play(){
    interrupt();
    const id=version;
    playing=true;
    replay.querySelector('use').setAttribute('href','#stop');
    replay.setAttribute('aria-label','Zeitlupe stoppen');
    display(-limit);
    if(!active)return;
    Sound.strike(symbol,limit/250,at=>{
      let contactSeen=false;
      function tick(){
        if(id!==version)return;
        const ms=(Sound.audible()-at)*250;
        // Auch langsame Geräte zeigen mindestens ein Bild am Anschlag.
        const contact=!contactSeen&&ms>=0;
        if(contact)contactSeen=true;
        display(contact?0:Math.min(limit,Math.max(-limit,ms)));
        if(id!==version)return;
        if(ms<limit||contact)frame=requestAnimationFrame(tick);
        else interrupt();
      }
      tick();
    }).catch(()=>{
      if(id!==version)return;
      interrupt();display(0);tip.textContent='Ton nicht verfügbar. Ziehe den Regler von Hand.';
    });
  }
  function auswahl(k,schritt){
    symbol=k;lastView='';
    limit=SAITE[k]?670:400;
    range.min=-limit;range.max=limit;
    targets.dataset.note=panel.dataset.note=k;
    $('detailName').textContent=SAITE[k]?.name||active.names[k];
    for(const el of picks.children)el.setAttribute('aria-pressed',String(el.dataset.note===k));
    active.mark(k,schritt);
  }
  function choose(k,auto,still=false){
    interrupt();auswahl(k);
    if(still)display(0);
    else if(auto&&!reduced.matches)play();else contact();
  }
  // Spielt zwei Gruppen aus dem Anfang von Lektion U im gleichen Puls.
  // Ton und Kuppen folgen derselben Uhr, auch wenn ein Bild ausfällt.
  folge.onclick=()=>{
    const halt=vergleich;
    interrupt();
    if(halt){display(0);return}
    const id=version;
    ursprung=symbol;vergleich=playing=true;
    folge.setAttribute('aria-pressed','true');
    folge.querySelector('use').setAttribute('href','#stop');
    folge.querySelector('span').textContent='Stopp';
    const pattern='.TggTgg.';
    if(document.querySelector('[data-cam=links][aria-pressed=true]'))document.querySelector('[data-cam=rechts]').click();
    let gezeigt=-1,getroffen=-1;
    Sound.start({pattern,steps:8,bpm:40,onReady:({start,interval})=>{
      function tick(){
        if(id!==version)return;
        const t=(Sound.audible()-start)/interval;
        if(t>=7){interrupt();if(active)display(0);return}
        const i=Math.max(1,Math.min(6,Math.round(t))),schritt=(i-1)%3;
        if(gezeigt!==i){
          gezeigt=i;auswahl(pattern[i],schritt);
          schritte.forEach((b,j)=>b.classList.toggle('jetzt',j===schritt));
          $('tapHilfe').textContent=(i<4?'Hör zu':'Spiel mit')+' · '+(schritt?'leise':'betont');
        }
        const kontakt=t>=i&&getroffen!==i;
        if(kontakt)getroffen=i;
        // Benachbarte Schläge teilen sich einen durchgehenden Handbogen.
        // Bei einem ausgelassenen Bild den echten Kontakt einmal zeigen.
        const zeit=kontakt||reduced.matches?i:t,vor=Math.floor(zeit);
        const paar=vor>=1&&vor<6?{von:pattern[vor],zu:pattern[vor+1],u:zeit-vor}:null;
        display(Math.max(-400,Math.min(400,(zeit-i)*interval*500)),paar);
        if(id===version)frame=requestAnimationFrame(tick);
      }
      tick();
    }}).catch(()=>{
      if(id!==version)return;
      interrupt();display(0);tip.textContent='Ton nicht verfügbar. Versuche es erneut.';
    });
  };
  // Kurze, bereits vorhandene Erklärungen. Anschliessend dieselbe
  // Bewegung aus dem zuvor gewählten Blickwinkel zeigen.
  function adviceClip(){
    if(SAITE[symbol])return symbol==='6'?75:74;
    const pro=document.body.classList.contains('profi');
    const perc=!pro&&document.body.classList.contains('percussion')&&!!window.PERCSTIMME;
    return {K:145,N:147,T:perc?108:1,E:7,A:30,D:31,
      S:pro?168:perc?85:29,g:pro?176:perc?88:28,X:pro?167:138}[symbol];
  }
  advice.onclick=()=>{
    const halt=speaking;
    interrupt();
    if(halt){lastView='';display(range.valueAsNumber);return}
    const id=version;
    speaking=true;
    stage.classList.add('explaining');
    advice.setAttribute('aria-pressed','true');
    advice.setAttribute('aria-label','Tipp stoppen');
    advice.lastElementChild.textContent='Stopp';
    advice.querySelector('use').setAttribute('href','#stop');
    lastView='';targets.hidden=label.hidden=true;
    Sound.voice(adviceClip(),()=>{
      if(id!==version)return;
      if(reduced.matches)contact();else play();
    },Handbild.speak).catch(()=>{
      if(id!==version)return;
      interrupt();display(0);tip.textContent='Tipp nicht verfügbar. Versuche es erneut.';
    });
  };
  function open(options){
    active=options;
    picks.replaceChildren();
    for(const k of new Set(options.pattern)){
      if(k==='.')continue;
      const btn=document.createElement('button');
      btn.dataset.note=k;
      btn.textContent=options.sign(k);
      btn.setAttribute('aria-label',options.names[k]);
      btn.onclick=()=>choose(k,true);
      picks.append(btn);
    }
    panel.hidden=targets.hidden=advice.hidden=false;
    stage.classList.add('studying');
    $('tapVergleich').hidden=!(options.pattern.includes('T')&&options.pattern.includes('g'));
    choose(options.symbol,options.auto,options.still);
    if(!active)return;
    stage.scrollIntoView({block:'start',behavior:'instant'});
    replay.focus({preventScroll:true});
  }
  function exit(){
    const returnTo=active.trigger;
    active.exit();
    returnTo.focus({preventScroll:true});
  }
  $('detailClose').onclick=exit;
  replay.onclick=()=>{if(playing&&!vergleich)interrupt();else play()};
  function phase(dir){interrupt();Sound.stop();display(dir*limit)}
  $('vorbereiten').onclick=()=>phase(-1);
  $('loesen').onclick=()=>phase(1);
  $('detailHit').onclick=contact;
  range.oninput=()=>{interrupt();Sound.stop();display(range.valueAsNumber)};
  document.addEventListener('keydown',e=>{
    if(active&&e.key==='Escape'){e.preventDefault();exit()}
  });
  return {open,close};
})();
