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
  const solos=(w.KURS||[]).filter(l=>l.solo);
  function melody(solo,title) {
    const codes=[], groups=[];
    for(const [i,bar] of [solo.a,solo.b].entries()){
      if(typeof bar!=='string'||/[^0-6.]/.test(bar))return null;
      // Kurze Phrasen bleiben zusammen. Lange Läufe an Zählzeiten teilen,
      // bevor die Pausen aus der Tonfolge verschwinden.
      const chunks=bar.replaceAll('.','').length>6?bar.match(/.{1,4}/g):[bar];
      const parts=chunks.map(chunk=>chunk.replaceAll('.','')).filter(Boolean);
      for(const [index,part] of parts.entries()){
        const label='Takt '+(i+1)+(parts.length>1?' · Teil '+(index+1)+'/'+parts.length:'');
        groups.push({start:codes.length,label});
        for(const c of part){
          const pos=w.SAITE[c];
          if(!pos)return null;
          codes.push(String(pos.string)+pos.fret);
        }
      }
    }
    return codes.length?[title,codes.join(' '),groups]:null;
  }
  for(const solo of solos)exercises.push(melody(solo,exercises.length+' · '+solo.title));
  const schluessel = key => w.Schueler?.key(key) || key;
  const fortschritt = schluessel('aban.toncheck.v1');
  const done = new Set();
  try {for(const i of JSON.parse(localStorage.getItem(fortschritt)||'[]')) if(Number.isInteger(i)&&i>0&&i<exercises.length)done.add(i);} catch(_) {}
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
    const options=exercises.slice();
    let initial=1,soloKey='',soloDone=false;
    if(soloIndex?.solo){
      const lesson=soloIndex;
      const known=solos.findIndex(s=>s.a===lesson.a&&s.b===lesson.b&&s.title===lesson.title);
      if(known>=0)initial=firstSolo+known;
      else{
        const entry=melody(lesson,'Solo · '+(lesson.title||'Neue Melodie'));
        if(entry){
          initial=options.push(entry)-1;
          // Die temporäre Auswahl hat bei jedem Öffnen dieselbe Nummer.
          // Der Haken gehört zur Melodie, nicht zu dieser Nummer.
          soloKey=schluessel('aban.toncheck.solo.v1.'+lesson.a+'-'+lesson.b);
          try{soloDone=localStorage.getItem(soloKey)==='1'}catch(_){}
        }
      }
    }else if(Number.isInteger(soloIndex)&&soloIndex>=0&&exercises[firstSolo+soloIndex]){
      initial=firstSolo+soloIndex;
    }
    const self = panel = {close:dispose};
    const alive = () => panel === self;
    let exercise=1, steps=[], at=0, correct=new Set(), finished=false;
    let groups=[];
    let mic='off', session=0, audio=0, blocked=0, playbackTimer, nextTimer;
    let stableSince=0, readings=0, lastReading=0, previous=null, matched=false;
    const svg = id => '<svg aria-hidden="true"><use href="#'+id+'"/></svg>';
    container.innerHTML = `
      <select id="pitchExercise" aria-label="Stimmgerät oder Tonübung"></select>
      <div id="pitchGroups" hidden style="align-items:center;justify-content:space-between;margin-bottom:5px">
        <button type="button" aria-label="Voriger Abschnitt" style="font-size:22px;width:44px;min-height:44px">‹</button>
        <strong style="font-size:14px"></strong>
        <button type="button" aria-label="Nächster Abschnitt" style="font-size:22px;width:44px;min-height:44px">›</button>
      </div>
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
    const nav=$('#pitchGroups'),prev=nav.firstElementChild,next=nav.lastElementChild;
    const step=$('#pitchStep'), play=$('#targetTone'), hint=$('#hint'), meter=$('.meter i');
    const readout=$('#measured'), button=$('#micBtn'), msg=$('#micMsg'), record=$('#record');
    step.style.cssText='font-size:13px;color:var(--grey)';
    select.style.fontSize='16px';
    const message = 'Nur auf diesem Gerät. Eine Aufnahme startet erst mit „Aufnahme starten“.';
    function label(i) {
      const complete=i===exercises.length?soloDone:done.has(i);
      return (complete?'✓ ':'')+options[i][0];
    }
    options.forEach((_,i) => select.add(new Option(label(i),String(i))));
    select.value=String(initial);
    function instructions(){
      if(exercise<firstSolo)return message;
      const start=mic==='off'?'Schalte das Mikrofon ein und erlaube den Zugriff. ':'';
      return start+'Halte jeden Ton bis zum Haken. Bei gleichen Tönen kurz dämpfen. Tempo frei. '+message;
    }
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
      const part=groups.findIndex((g,i)=>at>=g.start && at<(groups[i+1]?.start??steps.length));
      nav.hidden=groups.length<2;
      nav.style.display=nav.hidden?'none':'flex';
      if(!nav.hidden){
        nav.querySelector('strong').textContent=groups[part].label;
        prev.disabled=part===0;next.disabled=part===groups.length-1;
        prev.onclick=()=>jump(groups[part-1].start);
        next.onclick=()=>jump(groups[part+1].start);
      }
      goal.textContent=finished?'Alle Töne getroffen!':goalText(t);
      step.textContent=finished?steps.length+' von '+steps.length:
        exercise?'Ton '+(at+1)+' von '+steps.length:'Automatisch · Kammerton A = 440 Hz';
      if(groups.length&&!finished)step.textContent+=' · '+correct.size+' richtig';
      play.innerHTML=finished?svg('loop')+'Noch einmal':svg('speaker')+note(t.midi)+' anhören · '+hz(frequency(t.midi));
      steps.forEach((s,i)=>{
        s.el.hidden=!nav.hidden&&(i<groups[part].start||i>=(groups[part+1]?.start??steps.length));
        s.el.setAttribute('aria-pressed', String(i===at && !finished));
        s.el.classList.toggle('ok',correct.has(i));
      });
    }
    function jump(index){
      if(!alive())return;
      cancelAdvance();finished=false;at=index;advice=43;
      showTarget();idle();reference();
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
      msg.textContent=instructions();
      const seq=options[exercise][1].split(' ');
      groups=options[exercise][2]||[];
      steps=seq.map((code,i)=>{
        const string=+code[0],fret=+code.slice(1),midi=tuning[string]+fret;
        const el=document.createElement('button');
        el.type='button';
        el.textContent=note(midi);
        el.setAttribute('aria-label', (i+1)+'. '+note(midi)+' · '+goalText({string,fret})+' anhören');
        if (!groups.length&&seq.length>7) el.style.flexBasis='14%';
        el.onclick=()=>jump(i);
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
      msg.textContent=instructions();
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
      if (correct.size===steps.length) {
        finished=true; advice=42;
        if(exercise===exercises.length){
          soloDone=true;
          try {localStorage.setItem(soloKey,'1')} catch(_) {}
        }else{
          done.add(exercise);
          try {localStorage.setItem(fortschritt, JSON.stringify([...done]));} catch(_) {}
        }
        select.options[exercise].textContent=label(exercise);
        showTarget(); meter.hidden=true;
        tell('Geschafft!', 'var(--green)');
        if (!recorder.busy()) sound.voice(42).catch(()=>{});
        return;
      }
      do { at=(at+1)%steps.length; } while (correct.has(at));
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
      // Auch Dämpfen während des grünen Hakens trennt zwei gleiche Noten.
      if (matched) { if(!p)previous=null; return; }
      if (time<blocked) return;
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
        if(groups.length&&absolute>60)tell(note(Math.round(value))+' gehört · Ziel '+note(steps[at].midi),color);
        else tell(diff<0?'Zu tief ↑':'Zu hoch ↓',color);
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
        previous=steps[at].midi;
        matched=true;
        nextTimer=setTimeout(advance,390);
      }
    }
    function off(reason) {
      session++; mic='off';
      cancelAdvance(); stopAudio(); recorder.silence(); tuner.stop();
      controls(); if (!finished) idle();
      msg.textContent=reason||instructions();
    }
    function toggle() {
      if (!alive()) return;
      if (mic!=='off') { off();return; }
      if (finished) choose();
      recorder.silence(); stopAudio(); cancelAdvance();
      mic='pending'; controls(); idle();
      msg.textContent=instructions();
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
      msg.textContent=instructions();
    },true);
    recorder.attach(record);
    msg.textContent=message;
    choose();controls();
  }
  w.Toncheck=Object.freeze({open,close});
})(window);
