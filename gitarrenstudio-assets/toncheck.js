/* Gitarrenstudio · Die erste Ziffer ist die Saite, die zweite der Bund.
   Die Folge gibt die Tonhöhen vor. Ein Mikrofon kann die Griffposition
   bei gleich klingenden Tönen auf mehreren Saiten nicht unterscheiden. */
(function (w) {
  'use strict';
  const tuning = [0, 64, 59, 55, 50, 45, 40];
  const names = ['C','Cis','D','Dis','E','F','Fis','G','Gis','A','B','H'];
  const exercises = [
    ['Stimmgerät · automatisch', '60 50 40 30 20 10'],
    ['01 · Von dick nach dünn', '60 50 40 30 20 10'],
    ['02 · Von dünn nach dick', '10 20 30 40 50 60'],
    ['03 · Wechselbass', '60 50 60 40 50 40 50 60'],
    ['04 · Drei Töne auf der hohen E-Saite', '10 11 13 11 10'],
    ['05 · Kleine Melodie in C', '21 23 10 13 10 23 21'],
    ['06 · E-Moll auf den tiefen Saiten', '60 62 63 50 52 53 40 42'],
    ['07 · G-Dur aufwärts', '63 50 52 53 40 42 44 30'],
    ['08 · C-Dur aufwärts', '53 40 42 43 30 32 20 21'],
    ['09 · C-Dur abwärts', '21 20 32 30 43 42 40 53'],
    ['10 · D-Dur mit Fis und Cis', '40 42 44 30 32 20 22 23'],
    ['11 · Die fünf Töne von A-Moll', '50 53 40 42 30 32 21 23 10 13 15'],
    ['12 · Bis zum hohen A', '32 20 21 23 10 11 13 15'],
    ['13 · Kleine Schlussmelodie', '10 13 15 13 10 23 21 20 32']
  ];
  const firstSolo=exercises.length;
  for(const solo of KURS.filter(l=>l.solo)){
    const melody=Array.from(solo.a+solo.b).filter(c=>SAITE[c])
      .map(c=>String(SAITE[c].string)+SAITE[c].fret).join(' ');
    exercises.push([exercises.length+' · '+solo.title,melody]);
  }
  const done = new Set();
  try {for(const i of JSON.parse(localStorage.getItem('aban.toncheck.v1')||'[]')) if(Number.isInteger(i)&&i>0&&i<exercises.length)done.add(i);} catch(_) {}
  const note = m => names[m % 12] + (Math.floor(m / 12) - 1);
  const frequency = m => 440 * Math.pow(2, (m-69)/12);
  const hz = f => f.toFixed(1).replace('.', ',') + ' Hz';
  const now = () => performance.now();
  let panel = null;

  function close() {
    if (!panel) return;
    const old = panel;
    panel = null;
    old.close();
  }

  function open(container,soloIndex=-1) {
    close();
    const sound = w.Sound, tuner = w.Tuner, recorder = w.Recorder;
    const self = panel = {close:dispose};
    const alive = () => panel === self;
    let exercise=1, steps=[], at=0, correct=new Set(), finished=false;
    let mic='off', session=0, audio=0, blocked=0, playbackTimer, nextTimer;
    let stableSince=0, readings=0, lastReading=0, previous=null, matched=false;
    const svg = id => '<svg aria-hidden="true"><use href="#'+id+'"/></svg>';
    container.innerHTML = `
      <select id="pitchExercise" aria-label="Stimmgerät oder Tonübung"></select>
      <div class="tuneRows" role="group" aria-label="Töne auswählen"></div>
      <section class="pitchboard" aria-label="Tonhöhe">
        <div id="pitchStep"></div>
        <div id="goal" aria-live="polite"></div>
        <button type="button" id="targetTone"></button>
        <div class="meter" aria-hidden="true"><i hidden></i></div>
        <div id="hint" role="status"></div>
        <div id="measured"></div>
        <button id="pitchTip" class="text" type="button">Lehrertipp anhören</button>
      </section>
      <button type="button" id="micBtn" class="prime" aria-pressed="false"></button>
      <div id="micMsg" role="status"></div>
      <div id="record"></div>`;
    const $ = selector => container.querySelector(selector);
    let advice=43;
    const tip=$('#pitchTip');
    const select=$('#pitchExercise'), row=$('.tuneRows'), goal=$('#goal');
    const step=$('#pitchStep'), play=$('#targetTone'), hint=$('#hint'), meter=$('.meter i');
    const readout=$('#measured'), button=$('#micBtn'), msg=$('#micMsg'), record=$('#record');
    step.style.cssText='font-size:13px;color:var(--grey)';
    select.style.fontSize='16px';
    const message = 'Nur auf diesem Gerät. Eine Aufnahme startet erst mit „Aufnahme starten“.';
    function label(i) { return (done.has(i) ? '✓ ' : '') + exercises[i][0]; }
    exercises.forEach((_,i) => select.add(new Option(label(i),String(i))));
    select.value=String(soloIndex>=0&&exercises[firstSolo+soloIndex]?firstSolo+soloIndex:1);
    function tell(text, color='') {
      if (hint.textContent!==text) hint.textContent=text;
      hint.style.color=color;
    }
    function resetStreak() { readings=0; stableSince=0; lastReading=0; }
    function idle() {
      resetStreak();
      meter.hidden=true;
      readout.textContent='Gespielt · —';
      tell(mic==='on' ? (exercise ? 'Spiel den angezeigten Ton' : 'Zupfe eine leere Saite') :
        mic==='pending' ? 'Zugriff im Browser erlauben' : 'Mikrofon ist aus');
    }
    function controls() {
      button.setAttribute('aria-pressed',String(mic==='on'));
      button.innerHTML=svg(mic==='off'?'mic':'stop')+(mic==='off'?'Mikrofon einschalten':
        mic==='pending'?'Anfrage abbrechen':'Mikrofon ausschalten');
    }
    function goalText(t) { return 'Saite '+t.string+' · '+(t.fret?'Bund '+t.fret:'leer'); }
    function showTarget() {
      const t=steps[at];
      goal.textContent=finished?'Alle Töne getroffen!':goalText(t);
      step.textContent=finished?steps.length+' von '+steps.length:
        exercise?'Ton '+(at+1)+' von '+steps.length:'Automatisch · Kammerton A = 440 Hz';
      play.innerHTML=finished?svg('loop')+'Noch einmal':svg('speaker')+note(t.midi)+' anhören · '+hz(frequency(t.midi));
      steps.forEach((s,i)=>{
        s.el.setAttribute('aria-pressed', String(i===at && !finished));
        s.el.classList.toggle('ok',correct.has(i));
      });
    }
    function cancelAdvance() {
      clearTimeout(nextTimer);
      matched=false;
      previous=null;
      resetStreak();
    }
    function stopAudio() {
      audio++;
      clearTimeout(playbackTimer);
      sound.stop();
      tip.textContent='Lehrertipp anhören';tip.dataset.talking='0';
      blocked=now()+300;
      resetStreak();
    }
    function choose() {
      stopAudio();
      recorder.silence();
      cancelAdvance();
      exercise=Number(select.value);
      at=0; finished=false; correct.clear(); advice=43; tip.hidden=!exercise;
      row.textContent='';
      if(exercise>=firstSolo)msg.textContent='Übe frei im eigenen Tempo. Bei zwei gleichen Noten dämpfe kurz dazwischen. '+message;
      else msg.textContent=message;
      const seq=exercises[exercise][1].split(' ');
      steps=seq.map((code,i)=>{
        const string=+code[0],fret=+code[1],midi=tuning[string]+fret;
        const el=document.createElement('button');
        el.type='button';
        el.textContent=note(midi);
        el.setAttribute('aria-label', (i+1)+'. '+note(midi)+' · '+goalText({string,fret})+' anhören');
        if (seq.length>7) el.style.flexBasis='14%';
        el.onclick=()=>{
          if (!alive()) return;
          cancelAdvance(); finished=false; at=i; advice=43;
          showTarget(); idle(); reference();
        };
        row.appendChild(el);
        return {string,fret,midi,el};
      });
      showTarget(); idle();
    }
    function reference() {
      if (!alive()) return;
      if (finished) { choose(); return; }
      if (recorder.busy()) {
        msg.textContent='Beende zuerst die Aufnahme oder Wiedergabe.';
        return;
      }
      cancelAdvance(); stopAudio();
      const token=audio, t=steps[at];
      blocked=Infinity;
      idle(); tell('Hör zu …');
      msg.textContent=message;
      function release(error) {
        if (!alive() || token!==audio) return;
        stopAudio(); idle();
        if (error) msg.textContent='Ton konnte nicht abgespielt werden. Bitte erneut versuchen.';
      }
      // Die Referenz gezielt ausblenden. Auch ihre Nachhallzeit zählt nicht als Treffer.
      sound.tone('n'+t.string,t.fret).then(ok=>{
        if (!alive() || token!==audio) return;
        if (!ok) return release(false);
        playbackTimer=setTimeout(()=>release(false),1150);
      }).catch(()=>release(true));
    }
    function advance() {
      if (!alive() || !matched || mic!=='on') return;
      matched=false;
      const prior=steps[at].midi;
      if (correct.size===steps.length) {
        finished=true; advice=42;
        done.add(exercise);
        try {localStorage.setItem('aban.toncheck.v1', JSON.stringify([...done]));} catch(_) {}
        select.options[exercise].textContent=label(exercise);
        showTarget(); meter.hidden=true;
        tell('Geschafft!', 'var(--green)');
        if (!recorder.busy()) sound.voice(42).catch(()=>{});
        return;
      }
      do { at=(at+1)%steps.length; } while (correct.has(at));
      previous=prior;
      showTarget(); idle();
    }
    function pitch(p) {
      if (mic!=='on' || finished) return;
      const time=now();
      if (recorder.playing()) {
        blocked=time+350;
        cancelAdvance(); idle(); tell('Du hörst deine Aufnahme');
        return;
      }
      if (matched || time<blocked) return;
      if (!p || !(p.hz>0) || !Number.isFinite(p.hz)) {
        previous=null; idle(); return;
      }
      const value=69+12*Math.log2(p.hz/440);
      if (previous!==null && Math.abs(value-previous)<.50) {
        if (steps[at].midi===previous)tell('Bitte kurz dämpfen und neu zupfen');
        return;
      }
      previous=null;
      if (!exercise) {
        const index=steps.findIndex(t=>'n'+t.string===p.key);
        if (index>=0 && at!==index) { at=index;showTarget();resetStreak(); }
      }
      const diff=100*(value-steps[at].midi), absolute=Math.abs(diff), limit=exercise?20:6;
      const good=absolute<=limit;
      const color=good?'var(--green)':absolute>60?'#ff9486':'var(--gold)';
      readout.textContent='Gespielt · '+note(Math.round(value))+' · '+hz(p.hz)+' · '+
        (Math.round(diff)>0?'+':'')+Math.round(diff)+' Cent';
      meter.hidden=false;
      meter.style.left=Math.max(1,Math.min(99,50+diff*17/limit))+'%';
      meter.style.background=color;
      if (!good) {
        if (exercise) advice=steps[at].fret?(diff<0?44:45):43;
        resetStreak();
        tell(diff<0?'Zu tief ↑':'Zu hoch ↓',color);
        return;
      }
      if (time-lastReading>120) resetStreak();
      if (!readings++) stableSince=time;
      lastReading=time;
      if (readings<5 || time-stableSince<185) {
        tell('Passt · kurz halten',color);
        return;
      }
      tell(exercise?'✓ Getroffen!':'✓ Saite stimmt',color);
      correct.add(at);
      steps[at].el.classList.add('ok');
      if (exercise) {
        matched=true;
        nextTimer=setTimeout(advance,390);
      }
    }
    function off(reason) {
      session++; mic='off';
      cancelAdvance(); stopAudio(); recorder.silence(); tuner.stop();
      controls(); if (!finished) idle();
      msg.textContent=reason||message;
    }
    function toggle() {
      if (!alive()) return;
      if (mic!=='off') { off();return; }
      if (finished) choose();
      recorder.silence(); stopAudio(); cancelAdvance();
      mic='pending'; controls(); idle();
      msg.textContent=message;
      const token=++session, current=()=>alive() && session===token;
      tuner.start(p=>{ if (current()) pitch(p); },error=>{ if (current()) off(error); })
        .then(ok=>{
          if (!current()) return;
          if (!ok) return off('Mikrofon ausgeschaltet. Bitte erneut starten.');
          mic='on';controls();idle();
        }).catch(()=>{ if (current()) off('Kein Mikrofon verfügbar. Prüfe den Zugriff im Browser.'); });
    }
    function dispose() {
      session++; cancelAdvance(); stopAudio();
      recorder.reset(); tuner.stop();
    }
    tip.onclick=()=>{
      if (recorder.busy()) {msg.textContent='Beende zuerst die Aufnahme oder Wiedergabe.';return;}
      const speaking=tip.dataset.talking==='1' && blocked===Infinity;
      stopAudio();cancelAdvance();
      tip.dataset.talking='0';
      if (speaking) {idle();return;}
      blocked=Infinity;
      tip.dataset.talking='1';tip.textContent='Tipp stoppen';
      const token=audio;
      const end=()=>{if (alive() && token===audio) {stopAudio();tip.dataset.talking='0';if (!finished)idle();}};
      sound.voice(advice,end).catch(end);
    };
    select.onchange=()=>{ if (alive()) choose(); };
    play.onclick=reference; button.onclick=toggle;
    record.addEventListener('click',()=>{
      if (!alive()) return;
      stopAudio(); cancelAdvance();
      if (!finished) idle();
      msg.textContent=message;
    },true);
    recorder.attach(record);
    msg.textContent=message;
    choose();controls();
  }
  w.Toncheck=Object.freeze({open,close});
})(window);
