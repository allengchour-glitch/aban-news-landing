/* Der Lehrer zeigt die Sollbewegung. Vom Mikrofon erhält er nur Zeitwerte. */
window.Livelehrer=(()=>{
  'use strict';
  const names={K:'Kick',N:'Snare',T:'Tap',g:'Ghost',X:'Snap',S:'Slap',E:'Em',A:'Am',D:'D','.' : '·'};
  function mount(root,{pattern,steps,tempo,signal,enabled,puls,pauseTake}){
    const card=document.createElement('section');
    card.className='liveCard';
    card.setAttribute('aria-label','Mit dem Lehrer üben');
    card.innerHTML=`
      <div class="liveView">
        <div class="liveFallback">Folge den farbigen Feldern</div>
        <div class="liveCaption"><b>Dein Lehrer</b><span></span></div>
        <button type="button" class="liveSound" aria-pressed="true" aria-label="Gesprochene Tipps"><svg><use href="#speaker"/></svg></button>
        <button type="button" class="liveExpand" aria-pressed="false" aria-label="Vollbild" title="Vollbild">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 4H4v5m11-5h5v5M4 15v5h5m6 0h5v-5"/></svg>
          <span>Vollbild</span>
        </button>
        <div class="livePulse" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
      </div>
      <div class="liveCams" role="group" aria-label="Ansicht">
        <button type="button" data-angle="lehrer">Lehrer</button>
        <button type="button" data-angle="rechts">Schlaghand</button>
        <button type="button" data-angle="links">Griffhand</button>
      </div>
      <div class="liveModes">
        <button type="button" class="liveDemo">Vor &amp; nach</button>
        <button type="button" class="liveSlow">½ Tempo</button>
        <button type="button" class="liveReps" aria-label="Vier Übungsrunden" aria-pressed="false">1×</button>
      </div>
      <p class="liveHint">Erst zuhören, dann nachspielen. Mikrofon aus.</p>`;
    root.querySelector('.bc-panel').before(card);
    const $=sel=>card.querySelector(sel);
    const view=$('.liveView'),caption=$('.liveCaption b'),position=$('.liveCaption span'),sound=$('.liveSound');
    const fast=$('.liveDemo'),slow=$('.liveSlow'),hint=$('.liveHint'),bulbs=[...card.querySelectorAll('.livePulse i')];
    const cams=[...card.querySelectorAll('[data-angle]')];
    const dock=Handbild.dock(view);
    let speaking=true,mode='',focus='lehrer',serial=0,closed=false,review=null;
    // Das Modal bleibt offen. Einzige Leinwand, Ton und Mikrofon laufen weiter.
    const dialog=root.closest('dialog'),expand=$('.liveExpand');
    let gross=false,letztePosition=0;
    function bildmodus(an){
      if(!dialog||gross===an)return;
      if(an)letztePosition=dialog.scrollTop;
      gross=an;
      dialog.classList.toggle('liveBild',an);
      const label=an?'Verkleinern':'Vollbild';
      expand.setAttribute('aria-pressed',String(an));
      expand.setAttribute('aria-label',label);
      expand.title=label;
      expand.querySelector('span').textContent=label;
      expand.querySelector('path').setAttribute('d',an?
        'M4 9h5V4m6 0v5h5M4 15h5v5m6 0v-5h5':'M9 4H4v5m11-5h5v5M4 15v5h5m6 0h5v-5');
      if(closed)return;
      dialog.scrollTop=an?0:letztePosition;
      dialog.querySelector('#body').scrollTop=0;
      Handbild.wake();
    }
    function verkleinern(e){
      if(!gross)return;
      e.preventDefault();
      bildmodus(false);
      expand.focus({preventScroll:true});
    }
    dialog?.addEventListener('cancel',verkleinern);
    expand.hidden=!dialog;
    expand.onclick=()=>bildmodus(!gross);
    const help=hint.textContent;
    const rows=[...root.querySelectorAll('.bc-bar')];
    function currentBar(i){
      const active=Math.min(rows.length-1,Math.floor(Math.max(i,0)/steps));
      rows.forEach((row,j)=>row.classList.toggle('liveOther',active!==j));
    }
    const reps=$('.liveReps');
    let temporary=null,rounds=1,preview=null,lastHit=0;
    reps.onclick=()=>{
      rounds=rounds===1?4:1;
      reps.textContent=rounds+'×';
      reps.setAttribute('aria-pressed',String(rounds===4));
      hint.textContent=rounds===4?'Vier Runden im Wechsel.':help;
    };
    function angle(cam){
      focus=cam;
      view.classList.toggle('liveHand',cam!=='lehrer');
      const ready=dock.camera(cam);
      $('.liveFallback').hidden=ready;
      $('.liveCams').hidden=!ready;
      for(const b of cams)b.setAttribute('aria-pressed',String(b.dataset.angle===cam));
    }
    for(const b of cams)b.onclick=()=>angle(b.dataset.angle);
    function clearPulse(){
      position.textContent='';
      for(const b of bulbs)b.classList.remove('on');
    }
    function move(i,part=pattern){
      const n=i<0?i+4:Math.floor(4*(i%steps)/steps);
      bulbs.forEach((b,j)=>b.classList.toggle('on',j===n));
      position.textContent=i<0?(i>=-4?String(n+1):''):i>=part.length?'':names[part[i]];
    }
    function stop(ausgesprochen=false){
      ++serial;preview=null;lastHit=0;
      if(temporary){temporary.node.textContent=temporary.text;temporary=null}
      if(mode)Sound.stop();
      mode='';
      root.classList.remove('liveMeasuring','liveShowing');
      Handbild.stop(false,ausgesprochen===true);
      clearPulse();
      signal(-10);
      reps.disabled=fast.disabled=slow.disabled=false;
      fast.textContent='Vor & nach';
      slow.textContent='½ Tempo';
      caption.textContent='Dein Lehrer';
      hint.textContent=help;
    }
    function practice(button,part=pattern,offset=0,studie=false){
      if(mode==='mic'||closed)return;
      const stopping=mode==='demo';
      stop();
      if(stopping)return;
      pauseTake();
      const id=serial, bpm=studie?Math.max(30,Math.round(tempo()*.75)):button===fast?tempo():Math.round(tempo()/2);
      mode='demo';
      currentBar(offset);
      root.classList.add('liveShowing');
      reps.disabled=fast.disabled=slow.disabled=true;
      if(button!==fast&&button!==slow){slow.disabled=false;slow.textContent='Stopp'}
      if(button!==fast&&button!==slow)temporary={node:button,text:button.textContent};
      button.disabled=false;button.textContent='Stopp';
      caption.textContent='Hör zu';
      hint.textContent=bpm+' BPM · Der Lehrer beginnt.';
      root.scrollIntoView({block:'start',behavior:'instant'});
      Handbild.reset(part,bpm,steps);
      angle(focus);
      function fail(){
        if(id!==serial)return;
        stop();hint.textContent='Ton nicht verfügbar. Bitte versuche es erneut.';
      }
      function play(){
        if(id!==serial)return;
        preview=null;
        Handbild.stop(true);
        Sound.start({pattern:part+'.'.repeat(part.length),bpm,steps,rounds,pulse:studie?'all':puls?.()||'all',metronome:studie||enabled(),countIn:!!window.Stundenstimme,
          onReady:clock=>{
            if(id!==serial)return;
            // Die zweite Runde ist stumm, die Hände zeigen weiterhin die Vorlage.
            Handbild.run(part,bpm,clock,2*rounds,{play:1,cycle:2});
          },
          onStep:(i,round)=>{
            if(id!==serial)return;
            const pos=i%part.length;
            currentBar(offset+Math.max(0,pos));
            signal(i<0?i:offset+pos);
            move(pos,part);
            const phase=i<0?'Zähl mit':i<part.length?'Hör zu':'Jetzt du';
            caption.textContent=rounds===1?phase:(round+1)+'/4 · '+phase;
          },
          onDone:()=>{
            if(id!==serial)return;
            stop();
            caption.textContent='Deine Runde';
            hint.textContent='Nochmal spielen oder das Timing prüfen.';
          }
        }).catch(fail);
      }
      if(speaking&&Unterricht.clip(194)){
        preview=play;
        Sound.voice(194,play,Handbild.speak).catch(()=>{if(preview===play)play()});
      }
      else play();
    }
    fast.onclick=()=>practice(fast);
    slow.onclick=()=>practice(slow);
    sound.onclick=()=>{
      speaking=!speaking;
      sound.setAttribute('aria-pressed',String(speaking));
      if(!speaking&&mode==='tip')stop();
      else if(!speaking&&preview){Sound.stop();preview()}
      else if(speaking&&review&&!mode)tip(review);
    };
    function tip(id){
      if(!speaking||!Unterricht.clip(id)||closed)return;
      stop();pauseTake();
      mode='tip';
      const key=serial;
      caption.textContent='Dein Tipp';
      if(!$('.liveCams').hidden)angle('lehrer');
      const done=()=>{if(key===serial)stop(true)};
      Sound.voice(id,done,Handbild.speak).catch(done);
    }
    function probe(btn,index){
      const start=Math.floor(index/steps)*steps;
      if(start&&index%steps<steps/4)practice(btn,pattern,0,true);
      else practice(btn,pattern.slice(start,start+steps),start,true);
    }
    function feedback({stats,extra,hits,result,faster,pc,klang}){
      review=!hits?200:extra?199:stats.miss?198:stats.early>stats.late?196:
        stats.late>stats.early?197:stats.early?201:faster?202:195;
      if(pc)review=Unterricht.clip(pc.id)?pc.id:null;
      const box=root.querySelector('.bc-feedback');
      const trouble=result.filter(x=>x.kind!=='ok')
        .sort((a,b)=>(b.delta===null?1:Math.abs(b.delta))-(a.delta===null?1:Math.abs(a.delta)))[0];
      if(!pc&&trouble&&pattern.length>steps&&hits){
        const i=Math.floor(trouble.index/steps);
        const b=document.createElement('button');
        b.type='button';b.textContent='Takt '+(i+1)+' langsam mit Lehrer';
        b.onclick=()=>practice(b,pattern.slice(i*steps,(i+1)*steps),i*steps);
        box.append(b);
      }
      if(review&&Unterricht.clip(review)){
        const replay=document.createElement('button');
        replay.type='button';replay.textContent='Tipp anhören';
        replay.onclick=()=>{speaking=true;sound.setAttribute('aria-pressed','true');tip(review)};
        box.append(replay);
      }
      if(review)tip(review);
      if(hits)Handbild.rueckblick?.({treffer:stats.ok,gesamt:result.length,extra,klang});
    }
    function prepare(){
      stop();review=null;mode='mic';
      currentBar(0);
      root.classList.add('liveMeasuring');
      caption.textContent='Mikrofon';
      root.scrollIntoView({block:'start',behavior:'instant'});
    }
    function follow(clock){
      Handbild.reset(pattern,tempo(),steps);
      angle(focus);
      // Beim ScriptProcessor teilen sich Mikrofon und Zeichnen den UI-Thread.
      // Während dieser Messung nur Puls und Rückmeldung bewegen.
      if(clock.staticView){
        hint.textContent='Achte auf die Zählzeiten. Das Bild bleibt beim Messen ruhig.';
        return;
      }
      Handbild.run(pattern,tempo(),clock,1,{play:0});
    }
    function tick(i){
      currentBar(i);move(i);
      if(i<0||performance.now()-lastHit>600)caption.textContent=i<0?'Zähl mit':'Spiel mit';
    }
    function heard(delta,kind){
      Handbild.react?.(delta,kind);
      lastHit=performance.now();
      caption.textContent=delta===null?'Zusatzschlag':kind==='ok'?'Im Takt':
        Math.round(Math.abs(delta)*1000)+' ms '+(delta<0?'früh':'spät');
    }
    function playback(e){
      if(e.target.tagName==='AUDIO'&&mode!=='mic')stop();
    }
    root.addEventListener('play',playback,true);
    function dispose(){
      if(closed)return;
      stop();closed=true;
      dialog?.removeEventListener('cancel',verkleinern);
      bildmodus(false);
      root.removeEventListener('play',playback,true);
      dock.release();
    }
    Handbild.reset(pattern,tempo(),steps);
    angle(focus);
    return {prepare,follow,tick,heard,feedback,probe,stop,dispose};
  }
  return {mount};
})();
