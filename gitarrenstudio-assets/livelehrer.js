/* Der Lehrer zeigt die Sollbewegung. Vom Mikrofon erhält er nur Zeitwerte. */
window.Livelehrer=(()=>{
  'use strict';
  const names={K:'Kick',N:'Snare',T:'Tap',g:'Leiser Tap',X:'Snap',S:'Slap',E:'Em',A:'Am',D:'D','.' : '·'};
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
        <button type="button" data-angle="ich" title="Über die eigene Griffhand schauen">Ich-Sicht</button>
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
    const cells=[...root.querySelectorAll('.bc-cell')];
    // Nur in dieser Unterrichtsstunde. Verschiedene Tempi, Klickmuster und
    // Bildhilfen werden nicht miteinander verglichen.
    const verlauf=new Map();
    function highlight(index){
      cells.forEach((cell,i)=>cell.classList.toggle('liveZiel',i===index));
    }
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
      for(const cell of cells)cell.classList.remove('livePause');
      Handbild.stop(false,ausgesprochen===true);
      clearPulse();
      signal(-10);
      reps.disabled=fast.disabled=slow.disabled=false;
      fast.textContent='Vor & nach';
      slow.textContent='½ Tempo';
      caption.textContent='Dein Lehrer';
      hint.textContent=help;
    }
    const slower=(factor=.75)=>Math.max(30,Math.round(tempo()*factor));
    function practice(button,part=pattern,offset=0,studie=false,bpmOverride){
      if(mode==='mic'||closed)return;
      const stopping=mode==='demo';
      stop();
      if(stopping)return;
      pauseTake();
      const id=serial, bpm=studie?bpmOverride||slower():button===fast?tempo():Math.round(tempo()/2);
      mode='demo';
      currentBar(offset);
      root.classList.add('liveShowing');
      if(studie)cells.forEach((cell,i)=>cell.classList.toggle('livePause',part[i-offset]==='.'&&pattern[i]!=='.'));
      reps.disabled=fast.disabled=slow.disabled=true;
      if(button!==fast&&button!==slow){slow.disabled=false;slow.textContent='Stopp'}
      if(button!==fast&&button!==slow)temporary={node:button,text:button.textContent};
      button.disabled=false;button.textContent='Stopp';
      caption.textContent='Hör zu';
      hint.textContent=bpm+' BPM · '+(studie?'Nur die hellen Felder. Erst ich, dann du.':'Der Lehrer beginnt.');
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
        Sound.start({pattern:part+'.'.repeat(part.length),bpm,steps,rounds,pulse:studie?'all':puls?.()||'all',metronome:studie||enabled(),countIn:studie||!!window.Stundenstimme,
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
            hint.textContent=studie?'Bereit für den ganzen Rhythmus? Mit „Noch einmal“ höre ich wieder zu.':'Nochmal spielen oder das Timing prüfen.';
            if(studie)root.querySelector('.bc-buttons').scrollIntoView({block:'nearest',behavior:'instant'});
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
    function stelle(index,locations){
      return locations[index].replace(/^T(\d+) · /,'Takt $1 · ').replace('&','und');
    }
    // Eine Zählzeit Vorlauf, die Zielstelle und die nächste Landung. Der
    // Taktanfang bleibt unverändert. Über die Taktgrenze laufen beide Takte.
    function werkstatt(button,index,bpm){
      const viertel=steps/4, ab=Math.floor(index/viertel)*viertel;
      const start=Math.max(0,ab-viertel),ende=Math.min(pattern.length,ab+2*viertel);
      const offset=Math.floor(start/steps)*steps;
      const bis=Math.ceil(ende/steps)*steps;
      const teil=Array.from(pattern.slice(offset,bis),(x,j)=>j+offset<start||j+offset>=ende?'.':x).join('');
      if(!/[^.]/.test(teil))return probe(button,index);
      practice(button,teil,offset,true,bpm);
    }
    function feedback({stats,extra,hits,result,faster,pc,klang,reliable=true,locations,extraTimes,step,ohne,echo}){
      const box=root.querySelector('.bc-feedback');
      function add(parent,tag,text,cls){
        const node=document.createElement(tag);
        if(cls)node.className=cls;
        node.textContent=text;
        parent.append(node);
        return node;
      }
      let index=null;
      if(pc)review=Unterricht.clip(pc.id)?pc.id:null;
      else if(!reliable){
        review=echo?null:!hits?200:extra>1?199:null;
        const message=add(box,'section','','liveCoach');
        add(message,'small','Ohne Wertung');
        add(message,'strong',echo?'Schon beim Einzählen höre ich den Puls.':!hits?'Ich höre noch keinen Anschlag.':'Die Schläge lassen sich noch nicht sicher zuordnen.');
        add(message,'p',echo?'Vielleicht höre ich den Klick mit. Probiere es mit Kopfhörern und beginne erst nach der Vier.':!hits?'Lege das Mikrofon etwa 30 cm vor die Gitarre und klopfe einmal zur Probe.':
          extra>1?'Schalte den Klick aus oder setze Kopfhörer auf. Probiere es dann noch einmal.':
          'Zähle bis vier und klopfe danach jedes farbige Feld mit demselben Finger.');
      }else{
        const key=[tempo(),enabled()?puls?.()||'all':'off',!!ohne].join('/');
        const history=verlauf.get(key)||[],prev=history.at(-1);
        const falsch=result.filter(x=>x.kind!=='ok');
        const passend=result.filter(x=>x.delta!==null);
        // Die Richtung muss übereinstimmen, bevor von einem Muster die Rede ist.
        const wieder=x=>history.filter(r=>r.kinds[x.index]===x.kind).length;
        const gewicht=x=>wieder(x)*2+(x.delta===null?1:Math.abs(x.delta));
        const ziel=falsch.sort((a,b)=>gewicht(b)-gewicht(a))[0];
        const fix=passend.length>=3&&passend.length===result.length&&!extra&&
          (stats.late===result.length||stats.early===result.length)&&
          Math.max(...passend.map(x=>x.delta))-Math.min(...passend.map(x=>x.delta))<.048;
        const extraIndex=extra?Math.max(0,Math.min(pattern.length-1,Math.round(extraTimes[0]/step))):null;
        const message=add(box,'section','','liveCoach');
        const score=stats.ok+'/'+result.length;
        const fortschritt=prev?'Vorher '+prev.score+' · Jetzt '+score+' im Takt':score+' im Takt';
        const besser=prev?.index!=null&&result.some(x=>x.index===prev.index&&x.kind==='ok');
        add(message,'small',fortschritt+' · '+tempo()+' BPM');
        let titel,tipp,rate=.75;
        if(fix){
          const ms=Math.round(passend.reduce((sum,x)=>sum+Math.abs(x.delta),0)*1000/passend.length);
          titel='Alle Schläge etwa '+ms+' ms '+(stats.late?'spät':'früh');
          tipp='Das kann auch am Gerät liegen. Spiele dieselbe Runde einmal ohne Bluetooth und vergleiche die Zeitwerte.';
          review=null;
        }else if(extra&&(!ziel||ziel.kind==='miss')){
          const frei=pattern[extraIndex]==='.';
          titel='Zusätzlicher Impuls nahe '+stelle(extraIndex,locations);
          tipp=frei?'Zähle diese Pause laut mit und lass die Hand darüber schweben.':'Spiele mit Kopfhörern und lass nach jedem Anschlag kurz Platz.';
          index=extraIndex;review=199;
        }else if(ziel){
          index=ziel.index;
          const ort=stelle(index,locations), name=names[pattern[index]]||'Anschlag';
          const zeit=ziel.kind==='miss'?'kein Treffer':Math.round(Math.abs(ziel.delta)*1000)+' ms '+(ziel.kind==='early'?'früh':'spät');
          const anzahl=wieder(ziel);
          const muster=anzahl?'In '+(anzahl+1)+' von '+(history.length+1)+' Runden '+(ziel.kind==='miss'?'ohne Treffer':ziel.kind==='early'?'früh':'spät')+'. ':'';
          titel=ort+' · '+name+' · '+zeit;
          const zahl=['eins','zwei','drei','vier'][Math.floor((index%steps)*4/steps)];
          const teile=steps===8?['und']:steps===12?['tri','o']:['e','und','a'];
          const silbe=[zahl,...teile][index%(steps/4)];
          const zaehlen='„'+[zahl,...teile].join(' ')+'“';
          const zielwort='„'+silbe+'“';
          const ansatz={
            K:'Halte den Handballen dicht am Holz',T:'Nimm die Kuppen nah ans Schlagbrett',
            N:'Bereite beide Fingerkuppen gemeinsam vor',g:'Bleib ganz nah am Schlagbrett',
            X:'Leg die Fingerkuppe vorher an die Saite',S:'Halte den Daumen dicht an der Basssaite'
          }[pattern[index]]||'Bereite den Griff schon beim vorherigen Schlag vor';
          tipp=muster+(ziel.kind==='miss'?'Sprich '+zaehlen+' und klopfe einmal auf '+zielwort+'.':
            ziel.kind==='early'?'Zähle '+zaehlen+'. Lass die Hand bis '+zielwort+' schweben.':
            ansatz+' und lande genau auf '+zielwort+'.');
          if(anzahl)rate=.6;
          review=ziel.kind==='miss'?198:!anzahl&&stats[ziel.kind]===1?201:ziel.kind==='early'?196:197;
        }else{
          titel=besser?stelle(prev.index,locations)+' sitzt jetzt.':'Alle Schläge im Zeitfenster.';
          tipp='Wiederhole den Rhythmus mit demselben Tempo und zähle diesmal nur im Kopf.';
          review=faster?202:195;
        }
        add(message,'strong',titel);
        if(besser&&ziel)add(message,'span',stelle(prev.index,locations)+' ist jetzt im Takt.','liveFortschritt');
        add(message,'p',tipp);
        highlight(index);
        if(index!==null){
          const bpm=slower(rate);
          const b=add(message,'button','Diese Stelle üben · '+bpm+' BPM','liveUeben');
          b.type='button';b.onclick=()=>werkstatt(b,index,bpm);
        }
        history.push({score,index,kinds:Object.fromEntries(result.map(x=>[x.index,x.kind]))});
        verlauf.set(key,history.slice(-3));
      }
      if(review&&Unterricht.clip(review)){
        const replay=add(box,'button','Tipp anhören','liveTipp');
        replay.type='button';
        replay.onclick=()=>{speaking=true;sound.setAttribute('aria-pressed','true');tip(review)};
      }
      if(review)tip(review);
      if(reliable)Handbild.rueckblick?.({treffer:stats.ok,gesamt:result.length,extra,klang});
      return {index};
    }
    function prepare(){
      stop();highlight(null);review=null;mode='mic';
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
