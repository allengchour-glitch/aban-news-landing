/* Ein Takt auf der Gitarre. Nach dem Vorspiel führt der Klick durch zwei Antworten.
   Die Tasten prüfen Klang und Zeitpunkt, das Mikrofon nur den Zeitpunkt. */
window.Trommel=(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const key=window.Schueler?.key('aban.drumming.schritte.v1')||'aban.drumming.schritte.v1';
  const full='K.K.K.N.';
  const steps=[
    {title:'Kick auf eins',clip:213,pattern:'K.......',bpm:48,
      tip:'Dämpfe die Saiten links. Tippe rechts mit dem Ballen neben den Steg. Lass die Hand gleich zurückfedern.'},
    {title:'Snare auf vier',clip:216,pattern:'......N.',bpm:48,
      tip:'Zähle bis vier. Beide Fingerkuppen landen zusammen auf dem Schlagbrett. Ohne Schutz übst du auf dem Bein.'},
    {title:'Drei Kicks im Duett',clip:233,pattern:'K.K.K...',bpm:48,answer:'......N.',
      tip:'Spiel die drei Kicks. Daniel übernimmt die Snare auf vier. Wippe mit dem Fuss weiter.'},
    {title:'Der ganze Beat',clip:219,pattern:full,bpm:48,
      tip:'Dreimal der Ballen, dann beide Finger. Sprich mit. Bumm, bumm, bumm, tack.'},
    {title:'Von vier zu eins',clip:220,pattern:full,bpm:60,demo:2,
      tip:'Nach der Snare federn die Finger hoch. Bring den Ballen für die nächste Eins zurück zum Steg.'},
    {title:'Ohne Vorlage',clip:223,pattern:full,bpm:72,demo:2,
      tip:'Spiel zwei Takte mit Daniel. Danach hörst du zwei Takte nur den Klick. Bleib im selben Puls.'}
  ];
  const words={K:'Kick',N:'Snare','.':'Pause'};
  const color=['eins','zwei','drei','vier'];
  const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
  const whole=(v,max)=>Number.isInteger(v)&&v>=0&&v<=max?v:0;
  // Beide Takte auf derselben absoluten Zeitachse, inklusive des ersten Auftakts.
  function assess(pattern,beat,taps){
    const win=Math.min(.21,beat*.32),tolerance=Math.min(.115,beat*.18);
    const rows=Array.from({length:8},(_,i)=>({k:pattern[(i%4)*2],n:i%4,at:i*beat}));
    const extras=[];
    for(const tap of taps){
      const row=rows[Math.round(tap.t/beat)];
      if(!row||row.k==='.'||row.hit||Math.abs(tap.t-row.at)>win){extras.push(tap);continue}
      row.hit=tap;
      row.delta=tap.t-row.at;
    }
    const notes=rows.filter(row=>row.k!=='.');
    for(const r of notes)r.kind=!r.hit?'miss':r.k!==r.hit.k?'wrong':
      Math.abs(r.delta)<=tolerance?'ok':r.delta<0?'early':'late';
    const correct=notes.filter(r=>r.kind==='ok').length;
    const issue=notes.find(r=>r.kind!=='ok');
    const score=correct+' / '+notes.length+' im Takt';
    let tip='';
    if(issue){
      const {n,kind,k}=issue;
      tip='Auf '+color[n]+' '+({wrong:'brauchst du '+(k==='K'?'den tiefen Kick.':'die helle Snare.'),
        miss:'fehlt '+(k==='K'?'der Kick.':'die Snare.'),early:'warst du zu früh. Warte auf den Klick.',
        late:'warst du zu spät. Bereite die Hand früher vor.'})[kind];
    }else if(extras.length)tip='Ein Schlag zu viel. Lass die Lücken frei.';
    return {correct,score,issue,extras,tip,ok:!issue&&!extras.length};
  }
  function init({start,stop,current,modal,openDrums,next,controls,finished}){
    const go=$('drGo'),choice=$('drStep'),tip=$('drTip'),turn=$('drTurn'),hits=$('drHits');
    const grid=$('drGrid'),meter=$('drProgress'),mic=$('reiseSprache');
    const prompt=$('reiseHinweis'),message=$('reiseMeldung');
    const home=mic.parentNode;
    let index=0,done=0,best=0,adjust=0,token=0,phase='',timeline=null,attempt=[],timer=0;
    let saved=true;
    try{
      const data=JSON.parse(localStorage.getItem(key)||'{}');
      index=whole(data.step,steps.length-1);done=whole(data.played,63);best=whole(data.pads,63);
      adjust=Number.isInteger(data.adjust)?clamp(data.adjust,-42,52):0;
    }catch(_){}
    function save(){
      try{localStorage.setItem(key,JSON.stringify({step:index,played:done,pads:best,adjust}))}
      catch(_){saved=false}
    }
    const speed=()=>clamp(steps[index].bpm+adjust,36,100);
    const setIcon=(icon,label)=>{
      go.querySelector('use').setAttribute('href','#'+icon);
      go.querySelector('span').textContent=label;
    };
    const cells=Array.from({length:4},(_,n)=>{
      const c=document.createElement('div');
      c.innerHTML='<b>'+(n+1)+'</b><span></span><small></small>';grid.append(c);return c;
    });
    const bars=steps.map((s,i)=>{
      choice.add(new Option((i+1)+' / '+steps.length+'   '+s.title,i));
      const b=document.createElement('i');meter.append(b);return b;
    });
    function paint(){
      choice.value=String(index);
      const step=steps[index];
      bars.forEach((b,i)=>{
        b.classList.toggle('played',!!(done&(1<<i)));
        b.classList.toggle('selected',i===index);
        choice.options[i].text=(i+1)+' / '+steps.length+'   '+steps[i].title+(best&(1<<i)?'  ✓':'');
      });
      $('drPrev').disabled=index===0;
      $('drNext').disabled=index===steps.length-1;
      $('drUp').disabled=speed()>=100;$('drDown').disabled=speed()<=36;
      $('drBpm').textContent=speed()+' BPM';
      tip.textContent=step.tip;
      $('drGoal').hidden=index>=3||!!phase;
      turn.hidden=!$('drGoal').hidden;
      turn.textContent=index?'Erst hören, dann spielen':'Ein Schlag genügt';
      hits.textContent=saved?'Spiel auf der Gitarre oder tippe hier.':'Fortschritt nur bis zum Schliessen.';
      $('drEnd').hidden=true;
      setIcon('play',index?'Weiter üben':'Drumming starten');
      grid.classList.remove('count');
      cells.forEach((c,n)=>{
        c.className='';
        const other=step.answer?.[2*n]==='N',k=step.pattern[2*n];
        c.dataset.sound=other?'N':k;
        c.querySelector('span').textContent=other?'Snare':words[k];
        c.querySelector('small').textContent=other?'Daniel':'';
      });
    }
    const guided=()=>current()&&!document.body.classList.contains('drFree');
    function free(on){
      if(on&&mic.getAttribute('aria-pressed')==='true')mic.click();
      if(on)prompt.hidden=true;
      document.body.classList.toggle('drFree',on);
      $('drMode').setAttribute('aria-expanded',String(on));
      $('drMode').firstElementChild.textContent=on?'Zurück zu den sechs Schritten':'Freies Spiel, Zeitlupe & eigener Song';
    }
    $('drMode').onclick=()=>{
      const open=guided();
      if(open)mic.setAttribute('aria-expanded','false');
      stop();free(open);controls();
      if(!open)Handbild.prepare(true);
      document.querySelector('.stage').scrollIntoView({block:'start'});
    };
    function change(active){
      free(false);
      $('drMode').hidden=!active;
      document.body.classList.toggle('trommeln',active);
      $('drumPath').setAttribute('aria-pressed',String(active));
      $('trommel').hidden=!active;
      if(active){
        $('drMic').append(mic);$('drVoice').append(prompt,message);
        paint();
      }else if(mic.parentNode!==home){
        home.insertBefore(mic,home.querySelector('a'));
        $('reiseAudio').before(prompt,message);
      }
    }
    function cancel(){
      ++token;clearTimeout(timer);
      if(!phase)return;
      phase='';timeline=null;attempt=[];
      document.body.classList.remove('drSpielt');
      go.disabled=false;
      paint();
    }
    function showStatus(){
      $('drGoal').hidden=true;turn.hidden=false;
    }
    function fail(id){
      if(id!==token)return;
      stop();showStatus();turn.textContent='Ton fehlt';
      tip.textContent='Prüfe deine Verbindung und tippe erneut auf Start. Die beiden Klangtasten kannst du auch einzeln spielen.';
    }
    function say(id,clip,after){
      Handbild.prepare(true,false,false,true);
      // Die vier Felder folgen beim Vorsprechen dem sichtbaren Handkontakt.
      const markiere=(nr,klang)=>{
        if(id!==token||phase!=='intro')return;
        const aktiv=nr<0?-1:clip===219?nr:klang==='N'?3:0;
        cells.forEach((feld,i)=>feld.classList.toggle('active',i===aktiv));
      };
      Sound.voice(clip,()=>{
        if(id===token){markiere(-1);after()}
      },(v,t,dauer)=>{
        if(id===token)Handbild.speak(v,t,dauer,markiere);
      }).catch(()=>fail(id));
    }
    function hintFor(n){
      return index===0?215:index===1?217:[231,232,233,234][n];
    }
    function complete(id){
      if(id!==token)return;
      const result=attempt.length?assess(steps[index].pattern,timeline.beat,attempt):null;
      done|=1<<index;
      if(result?.ok)best|=1<<index;
      save();
      if(done===63)finished();
      const last=index===steps.length-1;
      stop();
      if(result&&!result.ok){
        showStatus();
        turn.textContent=result.score;
        tip.textContent=result.tip;
        hits.textContent='Versuch es noch einmal oder reduziere das Tempo.';
        setIcon('loop','Noch mal');
        if(result.issue){
          const voice=result.issue.kind==='wrong'?(result.issue.k==='K'?213:216):hintFor(result.issue.n);
          const msg=tip.textContent;
          start();const currentId=token;
          phase='tip';document.body.classList.add('drSpielt');
          turn.textContent=result.score;tip.textContent=msg;
          setIcon('loop','Noch mal');
          say(currentId,voice,()=>{
            stop();showStatus();turn.textContent=result.score;tip.textContent=msg;setIcon('loop','Noch mal');
          });
        }
        return;
      }
      if(last){
        turn.textContent=result?.score||'Durchgang beendet';
        tip.textContent=done===63?'Alle sechs Schritte durchgespielt. Übe als Nächstes die Pause auf drei.':'Wiederhole den Beat oder probiere die Bandprobe aus.';
        $('drEnd').hidden=false;
        setIcon('play','Von vorn');
        return;
      }
      index++;save();paint();
      // Auf der echten Gitarre ohne Mikrofon läuft die Folge ohne Bewertung weiter.
      showStatus();phase='transition';document.body.classList.add('drSpielt');
      const guard=token;
      turn.textContent=result?.score||'Gleich geht’s weiter';
      hits.textContent='Als Nächstes · '+steps[index].title;
      setIcon('stop','Stopp');
      timer=setTimeout(()=>{if(guard===token)play()},1300);
    }
    function demo(id){
      const row=steps[index],bpm=speed(),bars=row.demo||1;
      const model=row.answer?full:row.pattern;
      const sequence=model.repeat(bars)+(row.answer||'........').repeat(2);
      phase='play';turn.textContent='Einzählen';
      grid.classList.add('count');
      let last=-1;
      Sound.start({pattern:sequence,steps:8,bpm,metronome:true,countIn:true,
        onReady(clock){
          if(id!==token)return;
          timeline={beat:clock.interval*2,at:clock.start+clock.interval*8*bars};
          Handbild.reset(model,bpm,8,true);
          // In der Antwort spielt Daniel nur den eigenen Part. Die Markierung bleibt sichtbar.
          Handbild.run(sequence,bpm,clock,1,{play:bars/(bars+2)});
        },
        onStep(i){
          if(id!==token)return;
          const n=i<0?4+i:Math.floor(i/2)%4;
          cells.forEach((c,j)=>c.classList.toggle('active',n===j));
          if(i<0){turn.textContent='Einzählen · '+(n+1);return}
          const bar=Math.floor(i/8);
          if(last===bar)return;
          last=bar;
          grid.classList.remove('count');
          if(bar<bars){
            Handbild.prepare(false,true,true);
            turn.textContent=index===5?'Spiel mit Daniel':'Daniel spielt vor';
            hits.textContent=bar+1===bars?'Im nächsten Takt bist du dran.':'Achte auf die Schlaghand.';
          }else{
            if(bar===bars)Handbild.prepare(true);
            turn.textContent='Jetzt du · '+(bar-bars+1)+' / 2';
            if(bar===bars&&!attempt.length)hits.textContent='Spiel auf der Gitarre oder tippe im Takt.';
          }
        },
        onDone:()=>complete(id)
      }).catch(()=>fail(id));
    }
    async function play(){
      if(!current())return;
      free(false);start();const id=token;
      phase='load';attempt=[];timeline=null;
      document.body.classList.add('drSpielt');
      paint();Sound.clearVoices();
      const panel=$('trommel').getBoundingClientRect();
      if(panel.bottom>innerHeight||panel.top<0){
        const top=Math.max(document.querySelector('.stage').getBoundingClientRect().top,panel.bottom-innerHeight+8);
        window.scrollBy({top:Math.min(top,panel.top),behavior:'instant'});
      }
      turn.textContent='Daniel lädt …';setIcon('stop','Abbrechen');
      try{
        await Promise.all([Sound.unlock(),Bandprobe.voices('trommelstimme.js?v=a7f3154e43',213)]);
        if(id!==token)return;
        phase='intro';turn.textContent='Daniel erklärt';setIcon('stop','Pause');
        hits.textContent='Erst Daniel, dann zwei Takte für dich.';
        say(id,steps[index].clip,()=>demo(id));
      }catch(_){fail(id)}
    }
    async function pause(value){
      if(!['play','intro'].includes(phase)||go.disabled||Sound.paused()===value)return;
      const id=token;go.disabled=true;
      try{
        await Sound.setPaused(value);
        if(id!==token)return;
        if(value){turn.dataset.previous=turn.textContent;turn.textContent='Pause'}
        else{turn.textContent=turn.dataset.previous;Handbild.wake()}
        setIcon(value?'play':'stop',value?'Weiter':'Pause');
      }catch(_){fail(id)}
      finally{if(id===token)go.disabled=false}
    }
    function select(i,auto=false){
      if(!steps[i])return;
      stop();index=i;save();paint();if(auto)play();
    }
    function tempo(delta){
      const keep=!Sound.paused()&&(phase==='play'||phase==='intro');
      const target=delta?clamp(speed()+delta,36,100):steps[index].bpm;
      stop();adjust=target-steps[index].bpm;save();paint();
      if(keep)play();
    }
    function pad(btn){
      if(Sound.paused())return;
      const k=btn.dataset.drum;
      const t=timeline?Sound.audible()-timeline.at:null;
      const id=token;
      Sound.pad(k).catch(()=>fail(id));
      btn.classList.add('tap');setTimeout(()=>btn.classList.remove('tap'),120);
      if(!timeline||phase!=='play')return;
      const beat=timeline.beat;
      if(t< -Math.min(.21,beat*.32)||t>=beat*8)return;
      const n=Math.round(t/beat),wanted=steps[index].pattern[n%4*2];
      const error=t-n*beat;
      const repeated=attempt.some(a=>Math.round(a.t/beat)===n&&Math.abs(a.t-n*beat)<=Math.min(.21,beat*.32));
      attempt.push({t,k});
      const advice=repeated?'Doppelt':n>7||wanted==='.'?'Pause':wanted!==k?words[wanted]+' spielen':
        Math.abs(error)<=Math.min(.115,beat*.18)?'Im Takt':(error<0?'Zu früh':'Zu spät');
      hits.textContent=(n<8?'Auf '+color[n%4]+' · ':'')+advice;
    }
    function check(){
      const row=steps[index],guard=index;
      modal('Live-Timing');
      $('pop').scrollTop=0;
      Beatcheck.open($('body'),{title:(row.answer?'Drei Kicks, vier bleibt frei':row.title)+' · Nur Timing',bpm:speed(),steps:8,
        pattern:row.pattern.repeat(2),click:true,coach:window.Livelehrer,
        onGrade({result,extra}){
          if(!current()||guard!==index)return null;
          const miss=result.find(r=>r.kind!=='ok');
          if(miss)return {message:'Übe zuerst die '+['Eins','Zwei','Drei','Vier'][miss.index/2%4]+'. '+(row.answer?'Spiel drei Kicks. Die Vier bleibt im Test frei.':row.tip)};
          if(extra.length)return {message:'Lass die Pausen frei.'};
          return {message:index===steps.length-1?'Alle Schläge im Takt. Wiederhole den Beat oder starte die Bandprobe.':'Alle Schläge im Takt. Gehe mit dem Pfeil zum nächsten Schritt.'};
        }});
    }
    choice.onchange=()=>select(Number(choice.value));
    $('drDown').onclick=()=>tempo(-4);$('drUp').onclick=()=>tempo(4);$('drBpm').onclick=()=>tempo(0);
    $('drPrev').onclick=()=>select(index-1);$('drNext').onclick=()=>select(index+1);
    $('drGoal').onclick=()=>select(3,true);
    $('drAgain').onclick=play;$('drCheck').onclick=check;
    $('drFull').onclick=()=>select(3,true);$('drTrip').onclick=next;
    go.onclick=()=>{
      if(phase==='load'||phase==='transition')stop();
      else if(['intro','play'].includes(phase))pause(!Sound.paused());
      else if(!$('drEnd').hidden)select(0,true);
      else play();
    };
    for(const btn of document.querySelectorAll('[data-drum]')){
      btn.onpointerdown=e=>{if(e.button===0)pad(btn)};
      btn.onclick=e=>{if(!e.detail)pad(btn)};
    }
    function command(id){
      if(typeof id==='number'){
        if(!Number.isInteger(id)||id<36||id>100)return false;
        if(!current())openDrums();
        if(id!==speed())tempo(id-speed());
        return true;
      }
      if(!current())openDrums();
      if(id==='kick'||id==='snare'||id==='full')select({kick:0,snare:1,full:3}[id],true);
      else if(id==='forward'||id==='next'||id==='back'||id==='prev')select(index+(['forward','next'].includes(id)?1:-1),true);
      else if(id==='restart')select(0,true);
      else if(id==='pause'){if(phase==='transition'||phase==='load')stop();else pause(true)}
      else if(id==='resume'&&phase)pause(false);
      else if(['resume','drum','coach','lesson','repeat','practice'].includes(id))play();
      else if(id==='stop')stop();
      else if(id==='band')next();
      else if(id==='faster'||id==='slower'||id==='normal')tempo(id==='normal'?0:id==='faster'?4:-4);
      else if(['pitch','monitor','test'].includes(id))check();
      else if(id==='hand'||id==='teacher')document.querySelector('[data-cam="'+(id==='hand'?'rechts':'lehrer')+'"]').click();
      else return false;
      return true;
    }
    // Der Direktlink zeigt die Übung stumm. Erst Start übernimmt die Wahl.
    function beat(){
      if(!guided()||phase)return;
      index=3;paint();
      document.querySelector('.stage').scrollIntoView({block:'start',behavior:'instant'});
    }
    return {cancel,change,command,guided,beat};
  }
  return {init,assess};
})();
