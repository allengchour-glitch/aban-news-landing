/* Einzelschläge in Vierteltempo. Die Originalzeit 0 ist der Tonbeginn. */
window.Zeitlupe=(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const panel=$('detail'),stage=document.querySelector('.stage'),targets=$('targets');
  const replay=$('detailReplay'),range=$('detailSeek'),tip=$('detailTip'),picks=$('detailPicks');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const advice=$('detailSpeak');
  let active=null,frame=0,version=0,playing=false,speaking=false,symbol='',limit=400,lastView;
  const hints={
    K:'Den weichen Handballen neben dem Steg kurz aufsetzen.',
    T:'Mit zwei Kuppen locker aufs Schlagbrett tippen.',
    g:'Nur wenige Millimeter ausholen. Ganz leise tippen.',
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
    return taps;
  }
  function explain(left){
    const note=SAITE[symbol];
    if(note){
      if(!left)return note.string===1?'Mit dem Mittelfinger die hohe e-Saite zupfen.':'Mit dem Zeigefinger die H-Saite zupfen.';
      const f=({1:'Zeigefinger',3:'Ringfinger',5:'Kleiner Finger'})[note.fret];
      return 'Saite '+note.string+' · '+(f?f+' im '+note.fret+'. Bund.':'Leer spielen. Die Saite bleibt frei.');
    }
    return left?(grips[symbol]||'Die tiefe E-Saite sanft berühren. Keinen Bund drücken.'):hints[symbol];
  }
  function project(view,screen){
    const ms=range.valueAsNumber;
    const left=view==='links';
    if(view!==lastView){
      tip.textContent=explain(left);lastView=view;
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
    panel.hidden=targets.hidden=advice.hidden=true;
    Handbild.leave();
  }
  function failed(){
    if(!active)return;
    active.exit();
    $('status').textContent='3D fehlt · Ton & Tabs aktiv';
  }
  function display(ms){
    range.value=Math.round(ms);
    const value=range.valueAsNumber;
    range.setAttribute('aria-valuetext',value===0?'Kontakt':Math.abs(value)+' Millisekunden '+(value<0?'vor':'nach')+' dem Anschlag');
    Handbild.inspect(symbol,value/1000,project,failed);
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
  function choose(k,auto){
    symbol=k;lastView='';
    limit=SAITE[k]?670:400;
    range.min=-limit;range.max=limit;
    targets.dataset.note=panel.dataset.note=k;
    $('detailName').textContent=SAITE[k]?.name||active.names[k];
    for(const el of picks.children)el.setAttribute('aria-pressed',String(el.dataset.note===k));
    active.mark(k);
    if(auto&&!reduced.matches)play();else contact();
  }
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
    if(halt){display(range.valueAsNumber);return}
    const id=version;
    speaking=true;
    stage.classList.add('explaining');
    advice.setAttribute('aria-pressed','true');
    advice.setAttribute('aria-label','Tipp stoppen');
    advice.lastElementChild.textContent='Stopp';
    advice.querySelector('use').setAttribute('href','#stop');
    targets.hidden=true;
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
    choose(options.symbol,options.auto);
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
  replay.onclick=()=>playing?interrupt():play();
  $('detailHit').onclick=contact;
  range.oninput=()=>{interrupt();Sound.stop();display(range.valueAsNumber)};
  document.addEventListener('keydown',e=>{
    if(active&&e.key==='Escape'){e.preventDefault();exit()}
  });
  return {open,close};
})();
