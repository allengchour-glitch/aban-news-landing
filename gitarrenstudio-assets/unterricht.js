/* Die Audiodateien kommen aus der Seite oder aus einem lokalen Sprachpaket.
   Kein API-Schlüssel und keine Sprachanfrage im Browser. */
/*ELEVENLABS_OFFLINE*/
window.Unterricht=(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  let clips=null, selection=0;
  function validate(data){
    const rows=data?.clips;
    if(data?.version!=='3plus1-1'||!rows||typeof rows!=='object'||Array.isArray(rows))return null;
    const safe=Object.create(null);
    let bytes=0;
    for(const [id,c] of Object.entries(rows)){
      if(!/^(0|[1-9][0-9]{0,2})$/.test(id)||Number(id)>202||typeof c?.audio!=='string'||typeof c?.lip!=='string')return null;
      if(c.audio.length>1500000||c.lip.length>30000||c.audio.length<200||c.lip.length<12)return null;
      bytes+=c.audio.length+c.lip.length;
      if(bytes>48*1024*1024)return null;
      if(![c.audio,c.lip].every(s=>s.length%4===0&&/^[a-zA-Z0-9+/]+={0,2}$/.test(s)))return null;
      const head=atob(c.audio.slice(0,8));
      if(!(head.startsWith('ID3')||head.charCodeAt(0)===255&&(head.charCodeAt(1)&224)===224))return null;
      if(atob(c.lip).length%4)return null;
      safe[id]={audio:c.audio,lip:c.lip};
    }
    const complete=(first,last)=>Array.from({length:last-first+1},(_,j)=>safe[first+j]).every(Boolean);
    const count=Object.keys(safe).length;
    const old=count===21&&complete(141,161)||count===162&&complete(0,161);
    const pro=count===38&&complete(154,157)&&complete(160,193)||count===194&&complete(0,193);
    const live=count===47&&complete(154,157)&&complete(160,202)||count===203&&complete(0,202);
    if(!old&&!pro&&!live)return null;
    return safe;
  }
  const bundled=validate(window.StudioStimme);
  clips=bundled;
  const profi=()=>document.body.classList.contains('profi');
  const aufReise=()=>document.body.classList.contains('reise');
  const clip=id=>(id>=10000&&window.Lehrertipps?.[id])||((aufReise()||id>=210&&id<240||document.body.classList.contains('drSpielt')&&id>=154&&id<=157)&&window.Reisestimme?.[id])||clips?.[id]||(!aufReise()&&window.Danielkurs?.[id])||(profi()&&window.Daniel?.[id])||window.Stundenstimme?.[id]||
    window.Meisterstimme?.[id]||window.Livestimme?.[id]||window.ProfiStimme?.[id]||window.StueckStimme?.[id];
  const description=()=>aufReise()?'Übungsreise · Daniel von ElevenLabs':!clips?(profi()||window.Danielkurs?'Daniel · ElevenLabs':'Piper · Live-Tipps mit Daniel'):
    clips[162]?(clips[0]?'ElevenLabs · Alle Lektionen':'ElevenLabs · Profi-Studio und Einzähler'):
    clips[0]?'ElevenLabs · Gitarren- und Percussionkurs':'ElevenLabs · 3+1 und Einzähler';
  function refresh(){
    $('selectVoice').textContent=clips?'ElevenLabs':'Stimme';
    $('selectVoice').title=description();
  }
  function voices(container){
    ++selection;
    container.innerHTML='<p id="voiceName"></p><p>Daniel spricht alle Lektionen in Gitarre und Percussion, die Übungsreise, den Profikurs, die Live-Tipps, das Lob nach dem Takt-Test, den Toncheck und die Noten-Tipps. In der Zeitlupe hörst du je nach Technik eine der beiden Stimmen.</p>'+
      '<input type="file" hidden id="voiceFile" accept=".json,application/json"><div class="voiceBtns"><button class="prime" id="chooseVoice">ElevenLabs.json öffnen</button><button id="resetVoice">Standardstimme</button></div>'+
      '<p id="importInfo" role="status"></p><p class="help">Optionales Sprachpaket für diese Sitzung. Kein API-Schlüssel nötig.</p>';
    const name=$('voiceName'),status=$('importInfo'),reset=$('resetVoice'),file=$('voiceFile');
    function update(){
      name.textContent=description();
      reset.hidden=!clips;
      refresh();
    }
    update();
    reset.onclick=()=>{
      ++selection;clips=null;Sound.clearVoices();update();status.textContent='Standardstimme aktiv.';
    };
    $('chooseVoice').onclick=()=>file.click();
    file.onchange=async()=>{
      const f=file.files[0];if(!f)return;
      const id=++selection;
      file.value='';
      status.textContent='Prüfe Sprachpaket …';
      try{
        if(f.size>50*1024*1024)throw Error();
        const pack=validate(JSON.parse(await f.text()));
        if(!pack)throw Error();
        // Fremde Dateien vor dem Wechsel auch durch den Audiodecoder prüfen.
        const Offline=window.OfflineAudioContext||window.webkitOfflineAudioContext;
        const ctx=new Offline(1,1,22050);
        for(const [key,c] of Object.entries(pack)){
          if(id!==selection||!container.contains(status)||!$('pop').open)return;
          const data=Uint8Array.from(atob(c.audio),x=>x.charCodeAt(0));
          const decoded=await ctx.decodeAudioData(data.buffer);
          if(!(decoded.duration>.05&&decoded.duration<=60)||
             Math.abs(atob(c.lip).length/200-decoded.duration)>.4)throw Error();
          if(+key>=154&&+key<=157&&decoded.duration>4)throw Error();
        }
        if(id!==selection||!container.contains(status)||!$('pop').open)return;
        clips=pack;Sound.clearVoices();update();
        status.textContent='Geladen. Die Stimme ist für diese Sitzung aktiv.';
      }catch(_){if(id===selection)status.textContent='Bitte wähle eine gültige ElevenLabs.json aus dem Gitarrenstudio.'}
    };
  }

  // Die 3+1-Stunde zerlegt den Groove in einzelne Bewegungen. In den anderen
  // Lektionen übst du das gewählte Raster zuerst mit und danach ohne Vorlage.
  function plan(l,pattern,voice,tip,tipText){
    if(l.slug==='drumming')return window.Stundenplan;
    if(l.reise){
      return [
        {clip:voice,text:l.speech,pattern,play:1,repeat:0},
        {clip:tip,text:l.tip,pattern:pattern.length===l.a.length?pattern:l.b,play:1,repeat:1},
        {clip:160,text:'Jetzt spielen wir zusammen. Danach spielst du allein weiter.',pattern,play:1,repeat:1},
        {clip:161,text:'Noch einmal aus dem Kopf. Lass dir Zeit und bleib im Takt.',pattern,play:0,repeat:2}
      ];
    }
    if(l.target){
      const pair=l.a+l.b;
      return [
        {clip:voice,text:l.speech,pattern:pair,play:1,repeat:0},
        {clip:voice+1,text:l.focus,pattern:l.b,play:1,repeat:2},
        {clip:tip,text:l.tip,pattern,play:1,repeat:2},
        {clip:160,text:'Jetzt spielen wir zusammen. Danach spielst du allein weiter.',pattern:pair,play:1,repeat:1},
        {clip:voice+3,text:l.finish,pattern:pair,play:0,repeat:4}
      ];
    }
    const intro={clip:voice,text:l.speech,pattern,play:1,repeat:0};
    const listen=tipText?{clip:tip,text:tipText}:{clip:159,text:'Hör zuerst zu. Achte darauf, wie die Hand nach jedem Schlag zurückfedert.'};
    return [intro,{...listen,pattern,play:1,repeat:0},
      {clip:160,text:'Jetzt spielen wir zusammen. Danach spielst du allein weiter.',pattern,play:1,repeat:2},
      {clip:161,text:'Noch einmal aus dem Kopf. Lass dir Zeit und bleib im Takt.',pattern,play:0,repeat:2}];
  }

  let index=0, running=false, generation=0, config;
  const stage=document.querySelector('.stage'), box=$('lessonBox'),bar=$('teachBar');
  // Die Untertitel orientieren sich an der Audiozeit der jeweiligen Aufnahme.
  const subtitle=$('subtitle'), sentence=$('sentence'),pauseButton=$('pausePart');
  let reading=false, captionFrame=0, readLine=null;
  try{reading=localStorage.getItem('aban.studio.mitlesen')==='1'}catch(_){}
  function showText(){
    subtitle.setAttribute('aria-pressed',String(reading));
    sentence.hidden=!reading;
  }
  showText();
  subtitle.onclick=()=>{
    reading=!reading;showText();
    try{localStorage.setItem('aban.studio.mitlesen',reading?'1':'0')}catch(_){}
  };
  function captions(voice,start,valid){
    const lines=config.reise ? window.Mitlesen?.[voice] : config.pro&&!clips?.[voice]&&window.Sprechzeilen?.[voice];
    if(!lines?.length)return;
    let prev=-1;
    function tick(){
      if(!valid())return;
      const t=Sound.audible()-start;
      let i=0;
      while(i+1<lines.length&&t>=lines[i+1][0])i++;
      if(i!==prev){sentence.textContent=lines[i][1];prev=i}
      if(!Sound.paused())captionFrame=requestAnimationFrame(tick);
    }
    readLine=tick;
    tick();
  }
  function clearCaptions(){
    cancelAnimationFrame(captionFrame);
    readLine=null;
  }
  function pauseState(paused=false,busy=false){
    pauseButton.disabled=busy;
    pauseButton.setAttribute('aria-pressed',String(paused));
    pauseButton.textContent=paused?'Fortsetzen':'Pause';
  }
  async function pause(next=true){
    if(!running||pauseButton.disabled||next===Sound.paused())return;
    const id=generation;
    pauseState(next,true);
    if(next)cancelAnimationFrame(captionFrame);
    try{
      await Sound.setPaused(next);
      if(!running||id!==generation)return;
      pauseState(Sound.paused());
      cancelAnimationFrame(captionFrame);
      readLine?.();
      if(!Sound.paused())Handbild.wake();
    }catch(_){if(running&&id===generation)config.fail()}
  }
  function cancel(reset=false){
    clearCaptions();
    pauseState();
    ++generation;running=false;
    if(reset||config?.band)index=0;
    box.hidden=true;
    stage.classList.remove('teaching');
    $('teach').setAttribute('aria-pressed','false');
    $('teach').lastElementChild.textContent=index?'Weiter ab Teil '+(index+1):'Vorführung';
  }
  function grid(sequence,steps){
    const bars=[],fields=[];
    for(let i=0;i<sequence.length;i++){
      if(i%steps===0){
        const row=document.createElement('div');
        row.className='bar';row.style.setProperty('--slots',steps);bars.push(row);
      }
      const k=sequence[i],part=i%(steps/4),count=part?(steps===16?['','e','&','a']:steps===12?(config.pro?['','te','le']:['','tri','o']):['','&'])[part]:1+Math.floor(i/steps*4)%4;
      const cell=document.createElement('div'),number=document.createElement('span'),note=document.createElement('b');
      cell.className='cell';cell.dataset.note=k;
      number.textContent=count;note.textContent=config.sign(k);
      cell.append(number,note);fields.push(cell);bars.at(-1).append(cell);
    }
    bar.replaceChildren(...bars);
    bar.classList.toggle('compact',steps===16);
    return fields;
  }
  function block(n){
    if(!running)return;
    const id=++generation;
    clearCaptions();
    pauseState();
    Sound.stop();Handbild.stop(true);
    index=n;
    const {parts,steps,light,end,fail}=config;
    const bpm=parts[index].bpm??config.bpm;
    config.onPart?.(index);
    const row=parts[index], valid=()=>id===generation&&running;
    const error=()=>{if(valid())fail()};
    const phase=$('phase');
    $('prevPart').disabled=index===0;$('nextPart').disabled=index===parts.length-1;
    $('chapterPos').textContent=config.einzeln?bpm+' BPM':config.band?(index+1)+'/4 · '+bpm+' BPM':'Teil '+(index+1)+' / '+parts.length;
    $('teachTrack').firstElementChild.style.width=100*(index+1)/parts.length+'%';
    const label=(config.pro||config.reise)?(row.pattern.length>config.steps?'Beide Takte':row.pattern===config.second?'Takt 2':'Takt 1'):'';
    phase.textContent=row.title||'Erklärung';
    sentence.textContent=row.text;
    bar.hidden=true;
    const advance=()=>{
      if(!valid())return;
      if(index+1<parts.length)block(index+1);
      else{index=0;end()}
    };
    function showBeat(){
      if(!valid())return;
      clearCaptions();
      if(!row.play&&!row.repeat){advance();return}
      Handbild.stop(true);
      const sequence=row.pattern.repeat(row.play)+'.'.repeat(row.pattern.length*row.repeat);
      const fields=grid(row.pattern,steps);
      let leser,zeigeTakt;
      if(config.noten){
        leser=document.createElement('div');
        bar.prepend(leser);
        Notenband.draw(leser,row.pattern,steps);
        const systeme=leser.querySelectorAll('.nb-lesehilfe>svg');
        const zeilen=bar.querySelectorAll('.bar');
        const titel=leser.querySelector('strong');
        let aktuell=-1;
        zeigeTakt=pos=>{
          const takt=Math.floor(pos/steps);
          if(aktuell===takt)return;
          aktuell=takt;
          systeme.forEach((el,i)=>el.classList.toggle('inaktiv',i!==takt));
          zeilen.forEach((el,i)=>el.classList.toggle('inaktiv',i!==takt));
          titel.textContent=systeme.length>1?'Takt '+(takt+1):label;
        };
        zeigeTakt(0);
      }
      Handbild.prepare(true,false,false,true);
      phase.textContent='Einzählen';
      sentence.textContent=row.repeat?'Spiele die farbigen Felder. Bei einem Punkt lässt du Platz.':'Hör auf den Klang und beobachte die Bewegung.';
      bar.hidden=false;
      const lit=i=>fields.forEach((el,j)=>el.classList.toggle('on',j===i));
      let shownTurn=-1;
      // Der Puls bleibt in den Antworttakten als Orientierung hörbar.
      Sound.start({pattern:sequence,bpm,steps,metronome:true,countIn:true,backing:!!row.band,bandPattern:row.band?row.pattern:null,
        onReady(t){
          if(!valid())return;
          Handbild.reset(row.pattern,bpm,steps,true);
          // In den Antworttakten spielt die Hand die Vorlage stumm weiter.
          Handbild.run(row.pattern,bpm,t,row.play+row.repeat,{play:row.play});
        },
        onStep(i){
          if(!valid())return;
          if(i<0){phase.textContent=(label||'Einzählen')+' · '+(5+i)+' / 4';return}
          const turn=Math.floor(i/row.pattern.length),pos=i%row.pattern.length;
          const teacher=turn<row.play;
          // Bei langsamer Grafik kann der erste sichtbare Schritt einer
          // Runde auch hinter dem Taktanfang liegen.
          if(turn!==shownTurn){
            if(shownTurn<0&&teacher)Handbild.prepare(false,config.close,true);
            if(shownTurn>=0&&!teacher&&shownTurn<row.play)Handbild.prepare(true);
            shownTurn=turn;
            phase.textContent=teacher?(row.band?'Spiel mit · ':'Hör zu · ')+(turn+1)+' / '+row.play:'Jetzt du · '+(turn-row.play+1)+' / '+row.repeat;
            sentence.textContent=row.band?(teacher?'Spiel mit Daniel und der Band.':'Übernimm die Gitarre. Die Band spielt weiter.'):(label?label+' · ':'')+(teacher?(row.repeat?'Spiel mit. Gleich übernimmst du allein.':'Achte auf die Bewegung und den Klang.'):'Du spielst allein. Der Klick hilft dir, das Tempo zu halten.');
          }
          lit(pos);
          if(leser){zeigeTakt(pos);Notenband.light(leser,pos)}
          if(teacher&&row.pattern[pos]!=='.')light(row.pattern[pos]);
        },
        onDone(){if(valid()){config.played?.(index);advance()}}
      }).catch(error);
    }
    Handbild.prepare(true,false,false,true);
    if(row.stumm){showBeat();return}
    Sound.voice(row.clip,showBeat,(voice,start,dauer)=>{
      if(valid()){Handbild.speak(voice,start,dauer);captions(voice,start,valid)}
    }).catch(error);
  }
  function start(options){
    config=options;running=true;
    if(options.band)index=options.at;
    if(index>=options.parts.length)index=0;
    $('teach').setAttribute('aria-pressed','true');
    $('teach').lastElementChild.textContent=config.band?'Probe stoppen':'Unterricht stoppen';
    box.hidden=false;stage.classList.add('teaching');
    block(index);
    stage.scrollIntoView({block:'start',behavior:'instant'});
  }
  $('prevPart').onclick=()=>{if(index>0)block(index-1)};
  $('nextPart').onclick=()=>{if(index+1<config.parts.length)block(index+1)};
  $('againPart').onclick=()=>block(index);
  pauseButton.onclick=()=>pause(!Sound.paused());
  refresh();
  return {start,plan,clip,cancel,pause,voices,refresh};
})();
