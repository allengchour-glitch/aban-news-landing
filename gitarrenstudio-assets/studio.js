/* Gitarrenstudio. Fortschritt, Taktanzeige und Bedienung bleiben auf diesem Gerät. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const all = s => [...document.querySelectorAll(s)];
  const icon = name => '<svg aria-hidden="true"><use href="#'+name+'"/></svg>';
  const profil=name=>window.Schueler?.key(name)||name;
  const kursName=()=>reise?'reise':pro?'pro':perc?'perc':'gitarre';
  const guitarLevels=['Einstieg','Aufbau','Fortgeschritten','Profi','Solo spielen'];
  const letter=i=>i<26?String.fromCharCode(65+i):String(i-25);
  const specialTitles=['Snare','Snap','Groove','Funk'];
  let lastAZ=0;
  let songBuffer=null, importNumber=0;
  let reise=false,pro=false,perc=false,KURS=window.KURS,levels=guitarLevels,key,data,saved=true;
  const speechLoading=new Set();
  function loadSpeech(){
    if(reise||!perc||(pro?window.Meisterstimme:window.PERCSTIMME))return;
    const url=$(pro?'profiSource':'percSource')?.dataset.file;
    if(!url||speechLoading.has(url))return;
    speechLoading.add(url);
    const file=document.createElement('script');
    file.src=url;
    file.onload=()=>{speechLoading.delete(url);assets()};
    file.onerror=()=>{
      speechLoading.delete(url);file.remove();
      if(perc)$('status').textContent='Stimme nicht geladen. Öffne den Kurs erneut.';
    };
    document.head.appendChild(file);
  }
  const names={X:'Snap',N:'Snare',F:'Schnipsen',K:'Kick',T:'Tap',E:'E-Moll',A:'A-Moll',D:'D-Dur',S:'Slap',g:'Leiser Tap'};
  const sign=k=>SAITE[k]?.name||({E:'Em',A:'Am','.':'·'})[k]||k;
  const pos={E:'022000',A:'x02210',D:'xx0232'};
  const tab={...Sound.tab};
  for(const [key,note] of Object.entries(SAITE)){
    names[key]=note.name+' · Saite '+note.string+' · '+(note.fret?'Bund '+note.fret:'leer');
    tab[key]=(note.string===1?'':' ')+note.fret+' '.repeat(6-note.string);
  }
  const finger={E:'Mittelfinger auf A und Ringfinger auf D, beide im zweiten Bund. Spiele hier nur Saite 4 bis 1.',A:'Zeigefinger auf H im ersten Bund. Mittel- und Ringfinger auf D und G im zweiten Bund. Spiele ab der A-Saite.',D:'Zeigefinger auf G und Mittelfinger auf hohe e im zweiten Bund. Ringfinger auf H im dritten Bund. Spiele ab D.'};
  function useCourse(percussion){
    Sound.clearVoices();
    reise=percussion==='reise';
    document.body.classList.toggle('reise',reise);
    $('reisePath').setAttribute('aria-pressed',String(reise));
    for(const id of ['reiseNav','reiseAktionen','reiseZiel'])$(id).hidden=!reise;
    pro=percussion==='pro';
    perc=!!percussion;
    document.body.classList.toggle('profi',pro);
    levels=reise?Reisehilfe.gruppen:pro?['Groove & Timing','Bühnenreife']:perc?[...guitarLevels.slice(0,4),'Snap & Snare']:guitarLevels;
    KURS=reise?window.REISE:pro?window.MEISTER:perc?window.PERCUSSION:window.KURS;
    key=reise?'aban.uebungsreise.v1':pro?'aban.profi.v1':perc?'aban.percussion.v1':'aban.gitarrenstudio.v1';
    key=profil(key);
    data={nr:0,done:[],tempo:{},best:{},click:true,loop:false};
    if(reise){data.quiz={};data.proben={}}
    if(pro)Object.assign(data,{range:{},pulse:'all',tests:{},highs:{}});
    saved=true;
    try{
      const previous=JSON.parse(localStorage.getItem(key));
      if(previous&&Number.isInteger(previous.nr)&&KURS[previous.nr]){
        data.nr=previous.nr;
        if(perc&&Number.isInteger(previous.lastAZ)&&previous.lastAZ>=0&&previous.lastAZ<26)lastAZ=previous.lastAZ;
        data.done=[...new Set((Array.isArray(previous.done)?previous.done:[]).filter(x=>Number.isInteger(x)&&KURS[x]))];
        for(const field of ['tempo','best']){
          if(previous[field]&&typeof previous[field]==='object')data[field]=previous[field];
        }
        if(reise)KURS.forEach((_,i)=>{
          const last=previous.proben?.[i];
          if(last&&Number.isInteger(last.mask)&&last.mask>=0&&last.mask<15&&Number.isSafeInteger(last.count)&&last.count>=0)
            data.proben[i]={mask:last.mask,count:last.count};
          const value=previous.quiz?.[i];
          if(Number.isInteger(value)&&value>=0&&value<=3)data.quiz[i]=value;
        });
        if(pro){
          for(const field of ['range','tests','highs']){
            const v=previous[field];
            if(v&&typeof v==='object'&&!Array.isArray(v))data[field]=v;
          }
          if(['back','gap'].includes(previous.pulse))data.pulse=previous.pulse;
        }
        data.click=previous.click!==false;data.loop=previous.loop===true;
        if(perc)data.drumClick=previous.drumClick===true;
      }
    }catch(_){saved=false}
    document.body.classList.toggle('percussion',perc);
    $('guitarPath').setAttribute('aria-pressed',String(!perc));
    $('percPath').setAttribute('aria-pressed',String(perc&&!pro&&!reise));
    $('proPath').setAttribute('aria-pressed',String(pro));
    $('langprobe').hidden=!pro||!window.Buehnencheck;
    $('proStrip').hidden=$('proRoster').hidden=$('downloadPro').hidden=$('proCoach').hidden=!pro;
    $('perLive').hidden=pro;
    $('percLevels').hidden=$('beatTools').hidden=$('downloadPerc').hidden=$('slowBeat').hidden=document.querySelector('[data-mode=echo]').hidden=!perc;
    $('downloadPerc').hidden=!perc||pro||reise;
    $('courseTitle').textContent=reise?'Übungsreise':pro?'Profi-Studio':perc?'Percussion A–Z':'Dein Kurs';
    loadSpeech();
  }
  function route(){
    const solo=/^#solo-([1-4])$/i.exec(location.hash);
    if(solo)return {perc:false,id:window.KURS.findIndex(row=>row.solo)+Number(solo[1])-1};
    const nummer=/^#reise(?:-([1-9]|[12][0-9]|3[0-6]))?$/i.exec(location.hash);
    if(nummer)return {perc:'reise',id:nummer[1]?Number(nummer[1])-1:null};
    const profi=/^#profi(?:-([1-8]))?$/i.exec(location.hash);
    if(profi)return {perc:'pro',id:profi[1]?Number(profi[1])-1:null};
    const extra=window.PERCUSSION.findIndex(row=>row.slug&&location.hash.toLowerCase()==='#'+row.slug);
    if(extra>=0)return {perc:true,id:extra};
    const match=/^#percussion(?:-([a-z]))?$/i.exec(location.hash);
    if(match)return {perc:true,id:match[1]?match[1].toUpperCase().charCodeAt(0)-65:null};
    let last=false;
    try{
      const recent=localStorage.getItem(profil('aban.studio.path'));
      if(!location.hash)last=recent==='reise'?'reise':recent==='pro'?'pro':recent==='perc';
    }catch(_){}
    return {perc:last,id:null};
  }
  const initial=route();
  useCourse(initial.perc);
  let nr=data.nr,l=KURS[nr],bpm,mode='demo',bar='ab',tabs=false,section=l.level;
  let action='',pattern='',cells=[],clock=null,notes=[],extras=0,hits=0,serial=0;
  const nr2=i=>String(i).padStart(2,'0');
  const lessonName=()=>levels[l.level]+'   /   Lektion '+(perc&&!pro&&!reise?letter(nr):nr2(nr+1));
  const sidebar=$('sidebar'),lib=$('library'),pop=$('pop');
  function store(){
    data.nr=nr;
    if(perc&&!pro)data.lastAZ=lastAZ;
    try{localStorage.setItem(key,JSON.stringify(data));localStorage.setItem(profil('aban.studio.path'),reise?'reise':pro?'pro':perc?'perc':'guitar')}catch(_){saved=false}
    if(reise){reiseUI.progress(nr,data);probe.update()}
    $('save').textContent=saved?'Fortschritt auf diesem Gerät gespeichert.':'Der Fortschritt gilt nur für diese Sitzung.';
  }
  function chapters(){
    $('progress').textContent=data.done.length+' / '+KURS.length+' geübt';
    $('fill').style.width=(data.done.length/KURS.length*100)+'%';
    $('chapters').innerHTML=levels.map((name,i)=>{
      const ids=KURS.map((v,id)=>v.level===i?id:-1).filter(x=>x!==-1);
      const stage=(i===4||i===5)?icon('note'):Array.from({length:4},(_,j)=>'<i style="--h:'+(6+j*4)+'px" class="'+(j<=i?'yes':'')+'"></i>').join('');
      const items=ids.map(id=>{
        const result=Number(data.best[id]);
        const tick=perc&&data.done.includes(id)?'✓ ':'';
        const mark=reise?nr2(id+1):pro?nr2(id+1):perc?letter(id):data.done.includes(id)?icon('check'):id===nr?icon('wave'):nr2(id+1);
        return '<button data-lesson="'+id+'" aria-current="'+(id===nr)+'"><span class="id">'+mark+'</span><strong>'+tick+KURS[id].title+'</strong><small>'+(result>=0&&result<=100?result+' %':KURS[id].bpm+' BPM')+'</small></button>';
      }).join('');
      const fertig=ids.filter(id=>data.done.includes(id)).length;
      return '<div class="chapter'+(fertig===ids.length?' fertig':'')+'"><button data-level="'+i+'" aria-expanded="'+(i===section)+'"><span class="level">'+stage+'</span>'+name+'<em>'+(fertig?fertig+' / ':'')+ids.length+'</em>'+icon('down')+'</button><div class="group" '+(section===i?'':'hidden')+'>'+items+'</div></div>';
    }).join('');
    // Wie in Lern-Apps: die nächste offene Lektion oben vorschlagen.
    const offen=id=>!data.done.includes(id);
    const ab=KURS.findIndex((v,id)=>id>=nr&&offen(id));
    const naechste=ab>=0?ab:KURS.findIndex((v,id)=>offen(id));
    $('weiter').hidden=naechste<0;
    if(naechste>=0){
      $('weiter').querySelector('small').textContent=naechste===nr?'Weiter üben':'Als Nächstes';
      $('weiterTitel').textContent=(reise||pro?nr2(naechste+1):perc?letter(naechste):nr2(naechste+1))+' · '+KURS[naechste].title;
      $('weiter').dataset.lesson=naechste;
    }
    stunde(naechste);
    const active=sidebar.querySelector('[aria-current=true]');
    if(active&&active.offsetHeight)active.parentElement.scrollTop=Math.max(0,active.offsetTop-active.parentElement.offsetTop-145);
  }
  const slowTempo=()=>Math.max(30,Math.round(l.bpm/2));
  const maxTempo=()=>l.solo?108:140;
  function clip(tip=false){
    if(reise)return 300+nr*2+(tip?1:0);
    if(pro)return 162+4*nr+(tip?2:0);
    if(l.slug==='drumming')return tip?142:141;
    if(perc&&l.slug)return (tip?137:133)+nr-26;
    if(perc)return (tip?107:81)+nr;
    if(l.solo)return (tip?77:73)+nr-36;
    return tip?46+nr-14:nr;
  }
  const clickOn=()=>l.slug==='drumming'?!!data.drumClick:data.click;
  function controls(){
    document.body.dataset.lehrer=action;
    const testing=mode==='test';
    if(pro&&l?.target&&bpm)Profi.refresh(data,nr,bar,l,bpm);
    const step=pro?4:5;
    $('minus').setAttribute('aria-label',step+' BPM langsamer');
    $('plus').setAttribute('aria-label',step+' BPM schneller');
    $('testLabel').textContent=action==='check'?'Stopp':'Tasten-Test';
    $('mixPlay').textContent=action==='song'?'Song stoppen':'Mit Song spielen';
    all('[data-bpm]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.bpm===bpm)));
    if(perc){
      const slow=bpm===slowTempo();
      const toggle=$('slowBeat');
      const label=slow?'Starttempo mit '+l.bpm+' BPM':'Langsam üben mit '+slowTempo()+' BPM';
      toggle.textContent=slow?'1×':l.bpm>=60?'½×':'30';
      toggle.title=label;
      toggle.setAttribute('aria-label',label);
      toggle.setAttribute('aria-pressed',String(slow));
    }
    $('tempo').innerHTML=bpm+'<small>BPM</small>';
    $('minus').disabled=bpm<=30;$('plus').disabled=bpm>=maxTempo();
    $('repeat').disabled=testing;
    $('repeat').setAttribute('aria-pressed',String(data.loop&&!testing));
    $('click').setAttribute('aria-pressed',String(clickOn()));
    all('[data-mode]').forEach(btn=>btn.setAttribute('aria-pressed',String(btn.dataset.mode===mode)));
    all('[data-bar]').forEach(btn=>btn.setAttribute('aria-pressed',String(btn.dataset.bar===bar)));
    $('listen').innerHTML=icon(action?'stop':'play');
    $('listen').setAttribute('aria-label',!action&&drill.guided()?'Drumming starten':action?'Wiedergabe stoppen':testing?'Takt-Test starten':'Groove abspielen');
    $('tipListen').innerHTML=icon(action==='tip'?'stop':'speaker')+(action==='tip'?'Tipp stoppen':perc?'Spieltipp anhören':'Profi-Tipp anhören');
    $('voice').setAttribute('aria-pressed',String(action==='talk'));
    $('voice').innerHTML=action==='talk'?icon('stop')+'Stopp':icon('speaker')+'Erklärung';
    document.querySelector('.stage').classList.toggle('testing',testing);
  }
  function rhythm(){
    const keys=bar==='ab'?['a','b']:[bar];
    pattern=keys.map(k=>l[k]).join('');
    window.GriffTrainer?.lektion(pattern);
    const noteKeys=(l.solo?Object.keys(SAITE):['K','T','g','S','N','X','E','A','D']).filter(k=>pattern.includes(k));
    const steps=l.a.length;
    const chord=noteKeys.find(k=>tab[k]);
    document.querySelector(".stage").classList.toggle("solo",!!l.solo);
    if(!chord)tabs=false;
    $('score').className=[steps>8?'dense':'',steps===12?'triplets':'',tabs?'tabview':''].join(' ');
    $('score').innerHTML=keys.map(k=>'<div class="bar" style="--slots:'+steps+'" aria-label="Takt '+(k==='a'?1:2)+'">'+
      Array.from(l[k],(c,j)=>{
        const count=steps===12?(pro?['','te','le']:['','tri','o'])[j%3]:steps===16?['','e','&','a'][j%4]:j%2?'&':'';
        const notes=Array.from(tab[c]||'      ',f=>'<i>'+(f!==' '?'<em>'+f+'</em>':'')+'</i>').join('');
        return '<div class="cell" data-note="'+c+'"><span>'+(count||1+Math.floor(4*j/steps))+'</span><b>'+sign(c)+'</b><div class="tab">'+notes+'</div></div>';
      }).join('')+'</div>').join('');
    cells=all('#score .cell');
    Handbild.reset(pattern,bpm,steps);
    wechsel?.planen(pattern,steps,bar,mode!=='test'&&l.slug!=='drumming');
    const band=$('notenband');
    band.hidden=!reise||!l.solo||mode==='test';
    if(band.hidden)band.replaceChildren();
    else Notenband.draw(band,pattern,steps,i=>detail(i,band,false));
    if(mode!=='test'){
      cells.forEach((c,i)=>{
        const sym=pattern[i];
        if(sym==='.')return;
        c.tabIndex=0;c.setAttribute('role','button');
        c.setAttribute('aria-label',names[sym]+' anhören und in Zeitlupe ansehen');
        c.onclick=()=>detail(i,c,false);
        c.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();c.click()}};
      });
    }
    $('pads').innerHTML=noteKeys.map(c=>{
      const n=SAITE[c];
      const label=n?(n.string===1?'e':'H')+' · '+(n.fret||'leer'):names[c];
      return '<button class="pad" aria-label="'+names[c]+'" data-pad="'+c+'" data-note="'+c+'"><i>'+sign(c)+'</i>'+label+'</button>';
    }).join('')+
      (chord?'<button class="notate" aria-pressed="'+tabs+'">'+icon('neck')+(tabs?'Tabs aus':'Tabs ein')+'</button>':'');
    const tip=$('testHint');
    tip.hidden=mode!=='test';
    $('echoInfo').hidden=mode!=='echo';
    tip.textContent=pro?'Nach der Vier die passenden Tasten tippen.':'Drück auf Play. Nach vier Klicks tippst du die farbigen Tasten im Takt. Der Test misst deine Fingertipps, nicht deine Gitarre.';
    $('result').hidden=true;
    $('status').textContent=(l.slug==='drumming'?'Viertel':steps===8?'Achtel':steps===12?'Triolen':'Sechzehntel')+' · 4/4';
    all('.spot').forEach(btn=>{
      if(btn.classList.contains('e')){
        btn.hidden=!chord||!!l.solo;
        setChord(btn,chord||'E');
      }else btn.hidden=!noteKeys.includes(btn.dataset.pad)||
        (noteKeys.includes('N')&&['T','g'].includes(btn.dataset.pad));
    });
    controls();
  }
  function detail(i,trigger,auto,still=false,links=false){
    if(i<0||!pattern[i]||pattern[i]==='.')return;
    stop();
    if($('magnify').disabled){
      tap(pattern[i]);
      $('status').textContent=names[pattern[i]];
      return;
    }
    action='detail';
    Zeitlupe.open({symbol:pattern[i],pattern,names,sign,trigger,auto,still,links,tab,exit:stop,
      mark(k,schritt){
        // Nach dem Vergleich die angetippte Zählzeit wiederfinden, auch in Takt 2.
        let pos=pattern[i]===k?i:pattern.indexOf(k);
        if(schritt!=null){
          const start=pattern.lastIndexOf('Tgg',i);
          const gruppe=start>=0?start:pattern.indexOf('Tgg');
          if(gruppe>=0)pos=gruppe+schritt;
        }
        cells.forEach((c,j)=>c.classList.toggle('on',pos===j));
        $('status').textContent=schritt!=null?'Mitspielen · T g g':'Zeitlupe · ¼×';
        return pos;
      }
    });
  }
  $('magnify').onclick=()=>detail(pattern.search(/[^.]/),$('magnify'),true);
  const tempoKey=()=>pro?nr+'-'+bar:nr;
  function restoreTempo(){
    const speed=data.tempo[tempoKey()];
    bpm=Number.isInteger(speed)&&speed>=30&&speed<=maxTempo()?speed:l.bpm;
  }
  function load(id){
    if(!KURS[id])return;
    if(l.slug==='drumming'&&KURS[id].slug!=='drumming')resetSong();
    stop();Unterricht.cancel(true);Handbild.closeView();nr=id;l=KURS[nr];section=l.level;bar='ab';mode='demo';tabs=!!l.solo;
    if(pro&&['a','b','ab'].includes(data.range[id]))bar=data.range[id];
    restoreTempo();
    $('soloLive').hidden=!l.solo;
    $('liveClass').hidden=!!l.solo;
    if(perc&&!reise&&!l.slug)lastAZ=nr;
    $('percLevels').hidden=reise||!perc||!!l.slug;
    $('holzWahl').hidden=!window.KORPUS_STUDIO||!/[KTgSNX]/.test(l.a+l.b);
    $('beatTools').hidden=!perc||!!l.solo;
    $('reiseZiel').hidden=!reise;
    const drums=l.slug==='drumming';
    drill.change(drums);
    $('percPath').setAttribute('aria-pressed',String(perc&&!pro&&!reise&&!drums));
    reiseUI.change(reise,nr,l);
    $('snapLevels').hidden=pro||!l.slug;
    $('compare').hidden=pro||!l.slug||l.slug==='drumming';
    $('drumSong').hidden=l.slug!=='drumming';
    all('[data-extra]').forEach(btn=>btn.setAttribute('aria-pressed',String(nr===Number(btn.dataset.extra))));
    all('[data-start]').forEach((btn,i)=>btn.setAttribute('aria-pressed',String(perc&&l.level===i)));
    $('title').textContent=l.title;
    $('nowPlaying').textContent=lessonName()+'  ·  '+l.title;
    $('title').classList.toggle('long',l.title.length>17);
    $('category').textContent=lessonName();
    $('steps').innerHTML=l.steps.map(s=>'<li>'+s+'</li>').join('');
    $('hand').textContent=l.finger;
    $('technique').open=false;
    $('extraText').textContent='';
    $('transcript').textContent=(reise||pro)?Unterricht.plan(l,l.a+l.b,clip(),clip(true),l.tip)
      .map((row,i)=>(i+1)+' · '+row.text).join('\n\n'):l.speech;
    $('transcript').parentElement.open=false;
    $('nextLesson').innerHTML=nr===KURS.length-1?'Kursübersicht':('Weiter'+icon('next'));
    complete();store();chapters();rhythm();assets();
    window.DanielLader?.wahl({nr,perc,reise,pro,slug:l.slug,fertig:assets});
    window.TippsUI?.zeigen(reise?3:pro?2:perc?1:0,nr);
    if(window.Nah)Handbild.prepare(true);
  }
  function complete(){
    const done=data.done.includes(nr);
    $('done').innerHTML=icon('check')+(done?'Geübt':'Als geübt markieren');
    $('done').setAttribute('aria-pressed',String(done));
  }
  function select(id){
    if(lib.open)lib.close();
    load(id);
    if(reise)address('#reise-'+(id+1));
    else if(pro)address('#profi-'+(id+1));
    else if(perc)address(l.slug?'#'+l.slug:'#percussion-'+letter(id));
    else if(l.solo)address('#solo-'+(id-KURS.findIndex(row=>row.solo)+1));
    else if(location.hash.startsWith('#solo-'))address('#gitarre');
    window.scrollTo({top:0,behavior:'instant'});
  }
  function address(hash){
    try{history.replaceState(null,'',hash)}catch(_){}
  }
  function switchTo(percussion,id=null){
    if(pop.open){window.Beatcheck?.close();pop.close()}
    if(lib.open)lib.close();
    stop();useCourse(percussion);
    select(id??(percussion===true&&KURS[data.nr]?.slug==='drumming'?lastAZ:data.nr));
    if(!percussion&&!l.solo)address('#gitarre');
  }
  $('reisePath').onclick=()=>reise?showCourse():switchTo('reise');
  $('guitarPath').onclick=()=>perc?switchTo(false):showCourse();
  $('proPath').onclick=()=>{if(!pro)switchTo('pro');else{loadSpeech();showCourse()}};
  for(const [i,lesson] of window.MEISTER.entries()){
    const btn=document.createElement('button');
    btn.dataset.pro=i;btn.textContent=nr2(i+1);btn.title=lesson.title;
    btn.onclick=()=>select(i);
    $('proRoster').append(btn);
  }
  $('percPath').onclick=()=>{if(l.slug==='drumming')switchTo(true,lastAZ);else if(!perc||pro||reise)switchTo(true);else{loadSpeech();showCourse()}};
  const openDrums=()=>switchTo(true,window.PERCUSSION.findIndex(item=>item.slug==='drumming'));
  $('drumPath').onclick=()=>{
    if(l.slug!=='drumming')openDrums();
    else if(!drill.guided())$('drMode').click();
    else $('drStep').focus();
  };
  $('backPerc').onclick=()=>select(lastAZ);
  all('[data-extra]').forEach(btn=>btn.onclick=()=>select(Number(btn.dataset.extra)));
  all('[data-start]').forEach(btn=>btn.onclick=()=>select(Number(btn.dataset.start)));
  window.addEventListener('hashchange',()=>{const r=route();switchTo(r.perc,r.id)});
  function showCourse(){
    stop();
    section=l.level;
    if(matchMedia('(max-width:950px)').matches){
      if(!lib.open){lib.append(sidebar);lib.showModal()}
    }else sidebar.scrollIntoView({block:'nearest'});
    chapters();
  }
  lib.onclose=()=>{document.querySelector('.layout').append(sidebar)};
  $('chapters').onclick=e=>{
    const el=e.target.closest('button');
    if(!el)return;
    if(el.dataset.lesson!==undefined)select(Number(el.dataset.lesson));
    else {const i=Number(el.dataset.level);section=i===section?-1:i;chapters();
      sidebar.querySelector('[data-level="'+i+'"]').focus({preventScroll:true})}
  };
  sidebar.querySelector('.dismiss').onclick=()=>lib.close();
  // Wie ein Lehrer: eine kurze Stunde aus Aufwärmen, Wiederholen, Neuem und einem Stück.
  // Der lokale Kalendertag und der Aufgabeninhalt gehören zum Lernverlauf.
  const heute=()=>new Date().toLocaleDateString('sv-SE');
  const tageskey=()=>profil('aban.stunde.v2.'+kursName());
  function stundeLesen(){
    try{
      const v=JSON.parse(localStorage.getItem(tageskey()));
      if(v?.tag===heute() && Array.isArray(v.erledigt))return v;
    }catch(_){}
    return {tag:heute(),erledigt:[]};
  }
  function tagesziel(id){
    const v=stundeLesen();
    if(!v.erledigt.includes(id))v.erledigt.push(id);
    try{localStorage.setItem(tageskey(),JSON.stringify(v))}catch(_){}
    for(const b of $('stundeSchritte').querySelectorAll('button')){
      if(b.dataset.ziel===id)b.setAttribute('aria-pressed','true');
    }
  }
  function aufgabe(){
    const f=window.Einzelstunde?.fokus?.(kursName());
    return f && KURS[f.nr]?f:null;
  }
  function stunde(naechste){
    const box=$('stunde'),f=aufgabe();
    if(reise&&!f){box.hidden=true;return}
    const best=id=>Number(data.best[id]),geuebt=data.done.filter(id=>KURS[id] && id!==f?.nr);
    const tag=Math.floor(Date.now()/864e5);
    const sicher=geuebt.filter(id=>!(best(id)<80));
    const warm=sicher.length?sicher[tag%sicher.length]:-1;
    const wackelt=geuebt.filter(id=>id!==warm&&best(id)>=0&&best(id)<100).sort((a,b)=>best(a)-best(b))[0];
    const name=id=>(perc&&!pro&&!reise?letter(id):nr2(id+1))+' · '+KURS[id].title;
    const stueck=pro?(window.Buehnencheck?.lied(nr)||'asphalt'):perc?data.done.length<6?'dreimal':data.done.length<14?'holzsaiten':'asphalt':
      data.done.length<6?'blauestunde':data.done.length<16?'salzluft':'feuerfalter';
    const schritte=[];
    if(f)schritte.push({key:'fokus',was:'Dein Schwerpunkt · '+f.tempo+' BPM',text:name(f.nr)+' · '+f.grund,lesson:f.nr,bereich:f.bar});
    if(pro&&window.Buehnencheck){
      const plan=Buehnencheck.empfehlung(nr);
      schritte.push({key:'check',was:plan.grund,text:name(plan.nr),lesson:plan.nr});
    }
    if(!pro&&warm>=0)schritte.push({key:'warm',was:'Aufwärmen',text:name(warm),lesson:warm});
    if(!f&&!pro&&wackelt>=0)schritte.push({key:'wieder',was:'Wiederholen',text:name(wackelt)+' ('+best(wackelt)+' %)',lesson:wackelt});
    if(!pro&&naechste>=0&&naechste!==f?.nr)schritte.push({key:'neu',was:'Neu',text:name(naechste),lesson:naechste});
    const griffe=perc||reise?[]:window.GriffTrainer?.dran()||[],frisch=stundeLesen().erledigt.includes('griffe');
    if(griffe.length||frisch&&!perc&&!reise)schritte.push({key:'griffe',was:'Griffe auffrischen',text:frisch?'Runde geschafft':griffe.join(' · ')});
    const st=window.STUECKE?.find(x=>x.id===stueck);
    if(st)schritte.push({key:'stueck',was:'Zum Schluss',text:st.titel,stueck});
    const v=stundeLesen();
    box.hidden=schritte.length<2&&!f;
    $('stundeSchritte').replaceChildren(...schritte.map(x=>{
      const li=document.createElement('li'),b=document.createElement('button');
      b.dataset.schritt=x.key;
      if(x.stueck)b.dataset.stueckAuf=x.stueck;else if(x.key!=='griffe')b.dataset.lesson=x.lesson;
      b.dataset.ziel=x.bereich&&x.bereich!=='ab'?'stelle-'+x.lesson+'-'+x.bereich:x.key==='griffe'?'griffe':x.key==='check'?'check-'+x.lesson:x.stueck?'lied-'+x.stueck:'lektion-'+x.lesson;
      b.setAttribute('aria-pressed',String(v.erledigt.includes(b.dataset.ziel)));
      const was=document.createElement('span'),text=document.createElement('strong');
      was.textContent=x.was;text.textContent=x.text;b.append(was,text);li.append(b);return li;
    }));
  }
  $('stundeSchritte').onclick=e=>{
    const b=e.target.closest('[data-schritt]');if(!b)return;
    if(b.dataset.stueckAuf){window.Stuecke?.oeffnen(b.dataset.stueckAuf);return}
    if(b.dataset.schritt==='griffe'){if(lib.open)lib.close();window.GriffTrainer?.anzeigen(null,'mix');return}
    const f=b.dataset.schritt==='fokus'&&aufgabe();
    select(Number(b.dataset.lesson));
    if(b.dataset.schritt==='check'){ $('langprobe').click();return }
    if(f&&f.nr===nr){
      if(['a','b','ab'].includes(f.bar)&&bar!==f.bar)changeBar(f.bar);
      $('einzel').click();
    }
  };
  document.addEventListener('griffe:runde',()=>{tagesziel('griffe');chapters()});
  document.addEventListener('atelier:treffer',()=>queueMicrotask(()=>chapters()));
  document.addEventListener('atelier:geschafft',e=>{
    const d=e.detail;
    if(d?.kurs===kursName()&&nr===d.nr)tagesziel(d.bar==='ab'?'lektion-'+nr:'stelle-'+nr+'-'+d.bar);
  });
  document.addEventListener('atelier:stueck',e=>tagesziel('lied-'+e.detail));
  $('weiter').onclick=()=>select(Number($('weiter').dataset.lesson));
  $('lessons').onclick=showCourse;
  $('done').onclick=()=>{
    data.done=data.done.includes(nr)?data.done.filter(x=>x!==nr):data.done.concat(nr);
    if(data.done.includes(nr))tagesziel('lektion-'+nr);
    complete();store();chapters();
  };
  $('nextLesson').onclick=()=>nr===KURS.length-1?showCourse():select(nr+1);
  let einzelstunde,wechsel;
  function stop(){
    wechsel?.schliessen();
    einzelstunde?.schliessen();
    drill.cancel();probe.cancel();
    if($('notenband').childElementCount)Notenband.light($('notenband'),-1);
    ++serial;Zeitlupe.close();Unterricht.cancel();Handbild.stop();Sound.stop();
    if(action==='teach'&&pattern)Handbild.reset(pattern,bpm,l.a.length);
    action='';clock=null;
    cells.forEach(x=>x.classList.remove('on'));controls();
    $('status').textContent='Bereit';
    cue(null);
    $('compareAll').textContent='Alle anhören';
    all('#examples button').forEach(b=>b.classList.remove('flash'));
  }
  function fail(){
    stop();$('status').textContent='Ton nicht verfügbar. Bitte erneut versuchen.';
  }
  function setChord(btn,k){
    btn.dataset.pad=k;
    btn.textContent=sign(k);
    btn.setAttribute('aria-label',names[k]+' anhören');
  }
  function light(k){
    const btn=document.querySelector('.spot.'+({K:'k',T:'t',g:'g',S:'s',N:'n',X:'x'})[k])||document.querySelector('.spot.e');
    if(btn&&!btn.hidden&&tab[k])setChord(btn,k);
    if(btn&&!btn.hidden){btn.classList.remove('hit');void btn.offsetWidth;btn.classList.add('hit')}
  }
  function tap(k){
    const t=Sound.audible();
    const id=serial;
    Sound.pad(k,at=>{if(!action&&serial===id)Handbild.einzelanschlag(k,at,bpm)}).catch(fail);
    light(k);
    const btn=$('pads').querySelector('[data-pad="'+k+'"]');
    if(btn){btn.classList.add('flash');setTimeout(()=>btn.classList.remove('flash'),120)}
    if(!clock||action!=='check')return;
    const win=Math.min(.16,clock.interval*.55);
    if(t<clock.start-win)return;
    const hit=notes.filter(n=>!n.hit&&n.c===k&&Math.abs(n.t-t)<=win).sort((a,b)=>Math.abs(a.t-t)-Math.abs(b.t-t))[0];
    if(hit){hit.hit=true;hit.error=t-hit.t;hits++}else extras++;
    $('status').textContent=hits+' / '+notes.length+' Treffer';
  }
  function applyPro(method,measurement){
    const result=Profi.judge(data,nr,bar,method,l,measurement);
    bpm=result.nextBpm;data.tempo[tempoKey()]=bpm;
    if(bar==='ab'){
      if(method==='pad')data.best[nr]=Math.max(Number(data.best[nr])||0,result.score);
      if(result.pair&&!data.done.includes(nr))data.done.push(nr);
    }
    store();complete();chapters();controls();
    return result;
  }
  function proGrade(){
    const exact=Math.min(.055,.26*(240/bpm/l.a.length));
    const result=notes.map(({index,error})=>({index,delta:error??null,
      kind:error==null?'miss':error< -exact?'early':error>exact?'late':'ok'}));
    const measured=bpm;
    const outcome=applyPro('pad',{result,extra:{length:extras},bpm,exact});
    const box=$('result');
    box.hidden=false;
    box.innerHTML='<strong></strong><p></p><div class="proFeedback"></div><div class="proAction"><button id="again" class="prime"></button><button class="text" id="isolate">Takt einzeln üben</button></div>';
    box.querySelector('strong').textContent=outcome.score+' % · '+outcome.correct+' von '+outcome.total+' genau';
    const pc=outcome.pc;
    box.querySelector('p').textContent=pc?'':outcome.message;
    if(pc){
      const feld=box.querySelector('p');
      const feedback=document.createElement('div');feld.replaceWith(feedback);
      ProfiCoach.karte(feedback,pc,result,()=>{
        const takt=bar==='b'||pc.index>=l.a.length?'b':'a';
        profiRunde({bar:takt,bpm:Math.max(30,Math.round(measured*.75)),puls:'all'});
      },()=>profiRunde(pc.weiter,true),()=>{stop();FragDaniel.oeffnen(true)});
    }
    const trace=box.querySelector('.proFeedback');
    for(const r of result){
      const b=document.createElement('span');
      b.className=r.kind;
      const ms=Math.round(1000*r.delta);
      b.textContent=sign(pattern[r.index])+' '+(r.delta===null?'×':(ms>0?'+':'')+ms);
      b.title=r.delta===null?'Verpasst':'Abweichung in Millisekunden';
      trace.append(b);
    }
    const caption=document.createElement('small');
    caption.textContent='Millisekunden je Schlag · − früh, + spät, × verpasst · '+extras+' zusätzlich';
    trace.after(caption);
    $('again').textContent='Weiter · '+bpm+' BPM';
    $('again').onclick=()=>start();
    $('isolate').hidden=!outcome.weak||bar!=='ab';
    $('isolate').textContent=outcome.weak==='b'?'Takt 2 üben':'Takt 1 üben';
    $('isolate').onclick=()=>{changeBar(outcome.weak);mode='echo';rhythm();start()};
    box.scrollIntoView({block:'nearest'});
    const answer=outcome.score===100?(outcome.nextBpm>measured?202:195):
      outcome.median!==null&&Math.abs(outcome.median)>exact*1000?(outcome.median<0?196:197):201;
    if(pc&&Unterricht.clip(pc.id))feedback(pc.id);
    else if(Unterricht.clip(answer))feedback(answer);
    Handbild.rueckblick?.({treffer:outcome.correct,gesamt:outcome.total,extra:extras});
  }
  function grade(){
    if(pro){proGrade();return}
    const total=notes.length;
    const sc=Math.round(100*hits/Math.max(1,total+extras));
    const avg=hits?Math.round(1000*notes.reduce((v,n)=>v+(n.error||0),0)/hits):0;
    const max=sc===100&&bpm===maxTempo();
    const advice=max?'Du hast das höchste Tempo gemeistert. Übe jetzt ohne Klick.':sc===100?'Das sitzt! Erhöhe das Tempo um 5 BPM.':sc>=80?'Sehr gut. Spiele die Pausen noch einmal bewusst.':hits>1&&avg< -40?'Etwas früh. Warte auf den Klick.':hits>1&&avg>40?'Etwas spät. Hol früher aus.':'Übe einen Takt in Ruhe bei kleinerem Tempo.';
    const fb=sc===100?0:sc>=80?1:hits>1&&avg< -40?2:hits>1&&avg>40?3:4;
    $('result').hidden=false;
    $('result').innerHTML='<strong>'+sc+' % · '+hits+' von '+total+' getroffen</strong>'+advice+(extras?' Zusätzliche Anschläge · '+extras+'.':'')+
      '<div><button class="text" id="again">Noch einmal</button><button class="text" id="slower">'+(sc===100?'+5 BPM':'−5 BPM')+'</button></div>';
    $('again').onclick=()=>start();
    $('slower').onclick=()=>speed(sc===100?5:-5);
    if(bar==='ab'){
      data.best[nr]=Math.max(Number(data.best[nr])||0,sc);
      if(sc>=80&&!data.done.includes(nr))data.done.push(nr);
      store();complete();chapters();
    }
    $('slower').hidden=max;
    $('result').scrollIntoView({block:'nearest'});
    window.TippsUI?.nachVersuch(max?0:fb);
    if(!max)comment(fb);
    Handbild.rueckblick?.({treffer:hits,gesamt:total,extra:extras});
  }
  function speak(index,end){
    Handbild.prepare(true);
    return Sound.voice(index,end,Handbild.speak);
  }
  function comment(i){
    if(reise)feedback([195,201,196,197,201][i]);
    else if(window.LOB)feedback(36+i);
  }
  function feedback(voice){
    const id=++serial;action='feedback';controls();
    speak(voice,()=>{if(serial===id){Handbild.stop(false,true);action='';controls()}}).catch(()=>{if(serial===id){action='';controls()}});
  }
  function cue(reply){
    const box=$('echoInfo');
    const phase=reply===null?'idle':reply?'answer':'listen';
    if(box.dataset.phase===phase)return;
    box.dataset.phase=phase;
    $('echoTurn').textContent=reply===null?'Erst zuhören':reply?'Jetzt du':'Hör zu';
    box.lastElementChild.textContent=reply===null?'Drück auf Play. Der Lehrer spielt vor, danach bist du dran.':
      reply?'Spiel dieselbe Folge. Das Raster läuft mit.':'Merke dir das Muster. Danach spielst du es allein.';
  }
  const klangWahl=()=>{
    for(const b of all('[data-holz]'))b.setAttribute('aria-pressed',String(b.dataset.holz===Sound.klang()));
  };
  klangWahl();
  for(const b of all('[data-holz]'))b.onclick=()=>{
    Sound.klang(b.dataset.holz);
    klangWahl();
    start(true,null,true);
  };
  async function start(demo=false,song=null,vergleich=false){
    stop();
    const id=serial,practice=mode==='test'&&!demo;
    const echo=mode==='echo'&&!demo;
    const sequence=echo?pattern+'.'.repeat(pattern.length):pattern;
    const rounds=practice?(pro?1:2):(song||(!demo&&data.loop))?Infinity:1;
    action=practice?'check':song?'song':'beat';
    $('status').textContent=practice?(pro?'Einzählen …':'Vier Klicks …'):'Hör zu …';
    $('result').hidden=true;
    hits=extras=0;notes=[];controls();
    if(practice||(pro&&echo))document.querySelector('.sheet').scrollIntoView({block:'start',behavior:'instant'});
    try{
      const ansetzen=!practice&&Handbild.prepare(false,!!l.slug||reise&&!l.solo,demo);
      await Sound.start({pattern:sequence,steps:l.a.length,bpm,rounds,ansetzen,vergleich,metronome:!vergleich&&clickOn(),pulse:pro?Profi.puls(data,bar):'all',practice,song,backing:!practice&&!echo,
        countIn:!vergleich&&(reise||pro&&!!window.Daniel)&&(practice||echo),
        onReady(t){
          if(!practice){
            cells[0]?.classList.add('on');
            if(echo)Handbild.run(pattern,bpm,t,2*rounds,{play:1,cycle:2});
            else Handbild.run(sequence,bpm,t,rounds);
          }
          if(practice){
            clock=t;
            for(let i=0;i<rounds*pattern.length;i++){
              const c=pattern[i%pattern.length];
              if(c!=='.')notes.push({c,t:t.start+i*t.interval,index:i});
            }
          }
        },
        onStep(i,r){
          if(id!==serial)return;
          if(i<0){$('status').textContent='Einzählen · '+(i+5)+' / 4';return}
          const answer=echo&&i>=pattern.length;
          if(echo)cue(answer);
          i%=pattern.length;
          cells.forEach((x,j)=>x.classList.toggle('on',j===i));
          if(!$('notenband').hidden)Notenband.light($('notenband'),i);
          if(!answer&&pattern[i]!=='.')light(pattern[i]);
          if(l.solo&&!practice&&SAITE[pattern[i]])$('status').textContent=names[pattern[i]];
          else if(!practice||i===0)$('status').textContent=practice?(pro?'Tasten-Test':'Runde '+(r+1)+' / 2'):(bar==='b'||i>=l.a.length?'Takt 2':'Takt 1')+' · '+(1+Math.floor((i%l.a.length)*4/l.a.length));
        },
        onDone(){
          if(id!==serial)return;
          cells.forEach(e=>e.classList.remove('on'));
          if(!$('notenband').hidden)Notenband.light($('notenband'),-1);
          Handbild.ausklingen();action='';clock=null;controls();$('status').textContent='Fertig';
          if(echo)cue(null);
          if(practice)grade();
        }
      });
    }catch(_){if(id===serial)fail()}
  }
  function speed(delta){
    const go=action==='beat';
    stop();bpm=delta?Math.max(30,Math.min(maxTempo(),bpm+delta)):l.bpm;data.tempo[tempoKey()]=bpm;store();controls();
    window.Livebegleiter?.aktualisieren();
    if(go)start();
  }
  $('slowBeat').onclick=()=>speed(bpm===slowTempo()?0:slowTempo()-bpm);
  all('[data-bpm]').forEach(b=>b.onclick=()=>{if(bpm!==+b.dataset.bpm)speed(+b.dataset.bpm-bpm)});
  $('minus').onclick=()=>speed(pro?-4:-5);$('plus').onclick=()=>speed(pro?4:5);$('tempo').onclick=()=>speed(0);
  $('repeat').onclick=()=>{data.loop=!data.loop;store();controls();if(action==='beat')start()};
  $('click').onclick=()=>{data[l.slug==='drumming'?'drumClick':'click']=!clickOn();Sound.clicks(clickOn());store();controls()};
  $('listen').onclick=()=>action==='wechsel'?wechsel.spielen():action?stop():drill.guided()?$('drGo').click():start();
  function resetSong(){
    ++importNumber;
    songBuffer=null;
    $('songFile').value='';
    $('songInfo').textContent='';
    $('mix').hidden=true;
  }
  $('chooseSong').onclick=()=>{stop();$('songFile').click()};
  $('clearSong').onclick=()=>{stop();resetSong()};
  $('songFile').onchange=async e=>{
    const file=e.target.files[0];
    if(!file)return;
    stop();resetSong();
    const id=importNumber;
    const status=$('songInfo');
    if(file.size>80*1024*1024){status.textContent='Wähle eine MP3 oder WAV mit höchstens 80 MB.';return}
    status.textContent='Suche Tempo und ersten Schlag …';
    try{
      const Offline=window.OfflineAudioContext||window.webkitOfflineAudioContext;
      const audio=new Offline(2,1,24000);
      const buffer=await audio.decodeAudioData(await file.arrayBuffer());
      if(id!==importNumber)return;
      const estimate=window.DrummingBeat(buffer);
      if(buffer.duration<480/140){
        status.textContent='Wähle einen längeren Ausschnitt mit mindestens zwei ganzen Takten.';
        return;
      }
      songBuffer=buffer;
      $('songTempo').value=estimate?.bpm??bpm;
      $('songOffset').value=(estimate?.offset??0).toFixed(2);
      $('songOffset').max=String(buffer.duration);
      $('mix').hidden=false;
      status.textContent=estimate?file.name+' · '+estimate.bpm+' BPM geschätzt':'Kein klarer Puls. Gib Tempo und Start selbst ein.';
    }catch(_){
      if(id===importNumber)status.textContent='Datei nicht lesbar. Versuche eine andere MP3 oder WAV.';
    }
  };
  $('songOffset').oninput=$('songTempo').oninput=()=>{if(action==='song')stop()};
  $('mixPlay').onclick=()=>{
    if(action==='song'){stop();return}
    if(!songBuffer)return;
    const tempo=$('songTempo').valueAsNumber,offset=$('songOffset').valueAsNumber;
    if(!Number.isInteger(tempo)||tempo<30||tempo>140){
      $('songInfo').textContent='Wähle eine ganze Zahl zwischen 30 und 140 BPM.';return;
    }
    if(!Number.isFinite(offset)||offset<0||offset+480/tempo>songBuffer.duration){
      $('songInfo').textContent='Zwei Takte brauchen '+(480/tempo).toFixed(2)+' Sekunden. Wähle einen früheren Start oder eine längere Aufnahme.';
      return;
    }
    stop();
    mode='demo';bar='ab';bpm=tempo;rhythm();
    $('songInfo').textContent='Zwei Takte ab '+offset.toFixed(2)+' s · '+tempo+' BPM';
    start(false,{buffer:songBuffer,offset});
    $('score').scrollIntoView({block:'nearest'});
  };
  $('voice').onclick=()=>{
    if(action==='talk'){stop();return}
    stop();const n=serial;action='talk';controls();$('status').textContent='Erklärung läuft';
    speak(clip(),()=>{if(n===serial)start(true)}).catch(()=>{if(n===serial)fail()});
  };
  all('[data-mode]').forEach(btn=>btn.onclick=()=>{
    stop();mode=btn.dataset.mode;rhythm();
  });
  function changeBar(next){
    stop();bar=next;
    if(pro){data.range[nr]=bar;restoreTempo();store();Unterricht.cancel(true)}
    rhythm();
  }
  all('[data-bar]').forEach(btn=>btn.onclick=()=>changeBar(btn.dataset.bar));
  all('[data-pulse]').forEach(btn=>btn.onclick=()=>{
    if(!pro)return;
    const playing=action==='beat';
    stop();data.click=true;data.pulse=btn.dataset.pulse;store();controls();
    if(playing)start();
  });
  function profiPuls(puls,tempo){
    if(!pro)return;
    data.click=puls!=='off';
    if(data.click)data.pulse=puls;
    if(tempo){bpm=tempo;data.tempo[tempoKey()]=bpm}
    store();controls();window.Livebegleiter?.aktualisieren();
  }
  function profiRunde(plan,test=false){
    if(!pro)return;
    if(pop.open){Beatcheck.close();pop.close()}
    stop();
    if(plan.ziel!=null)select(plan.ziel);
    if(plan.ganz||plan.ziel!=null||plan.bar)changeBar(plan.bar||'ab');
    if(plan.puls)profiPuls(plan.puls,plan.bpm);
    mode=test&&!plan.ganz&&plan.ziel==null?'test':'echo';tabs=false;
    rhythm();start();
  }
  $('langprobe').onclick=()=>{
    if(!pro)return;
    const id=nr;
    modal('Bühnencheck');
    Buehnencheck.oeffnen($('body'),nr,bpm,{
      gemessen:()=>{tagesziel('check-'+id);chapters()},
      zeigen:(bar,bpm)=>{if(pro&&id===nr)profiRunde({bar,bpm,puls:'all'})},
      spiel:song=>{pop.close();window.Stuecke?.oeffnen(song)}
    });
    pop.scrollTop=0;
  };
  $('pcStart').onclick=()=>profiRunde({});
  $('pcBuehne').onclick=()=>profiRunde({ganz:true,bpm:l.target,puls:'back'});
  $('proTest').onclick=()=>{
    if(!pro)return;
    if(action==='check'){stop();return}
    stop();mode='test';tabs=false;rhythm();start();
  };
  $('proStats').onclick=()=>{if(pro){modal('Mein Verlauf');Profi.stats($('body'),data,nr,bar,l)}};
  $('proMic').onclick=()=>{if(pro)$('perLive').click()};
  const padTarget=e=>e.target.closest('button[data-pad]');
  const stage=document.querySelector('.stage');
  stage.addEventListener('pointerdown',e=>{const b=padTarget(e);if(b&&e.button===0)tap(b.dataset.pad)});
  stage.addEventListener('click',e=>{
    const b=padTarget(e);
    if(b&&e.detail===0)tap(b.dataset.pad);
    if(e.target.closest('.notate')){stop();tabs=!tabs;rhythm()}
  });
  function modal(title){
    // Ton- und Timingtests brauchen das Mikrofon exklusiv.
    if((reise||l.slug==='drumming')&&['Toncheck','Solo mit Toncheck','Live-Timing','Noten lesen'].includes(title))reiseUI.stopMic();
    if(lib.open)lib.close();
    stop();$('modalTitle').textContent=title;
    $('body').replaceChildren();
    pop.showModal();
  }
  pop.querySelector('.dismiss').onclick=()=>pop.close();
  pop.onclose=()=>{if(window.Toncheck)Toncheck.close();if(window.Noten)Noten.close();if(window.Beatcheck)Beatcheck.close();if(!action)Sound.stop()};
  function ear(){modal('Toncheck');Toncheck.open($('body'))}
  $('soloLive').onclick=()=>{
    if(!l.solo)return;
    modal('Solo mit Toncheck');
    Toncheck.open($('body'),reise?l:KURS.slice(0,nr).filter(k=>k.solo).length);
  };
  $('notes').onclick=()=>{modal('Noten lesen');Noten.open($('body'))};
  $('teach').onclick=()=>{
    if(action==='teach'){stop();return}
    stop();
    const parts=Unterricht.plan(l,pattern,clip(),clip(true),$('extra').hidden?'':$('extraText').textContent);
    action='teach';controls();
    Unterricht.start({parts,bpm,reise,noten:reise&&l.solo,steps:l.a.length,light,sign,close:perc,pro,second:l.b,
      fail,end:()=>{stop();$('status').textContent='Unterricht beendet'}});
  };
  // Menü «Mehr» schliesst nach der Wahl und beim Klick daneben.
  $('mehr').addEventListener('click',e=>{if(e.target.closest('.mehrListe button'))$('mehr').open=false});
  document.addEventListener('click',e=>{if($('mehr').open&&!e.target.closest('#mehr'))$('mehr').open=false});
  function zeigeBildstufe(){
    const b=$('danielHD');
    b.disabled=!window.Nah?.setHD;
    b.setAttribute('aria-pressed',String(!!window.Nah?.hd));
    b.textContent=window.Nah?.hd?'HD-Ansicht · An':'HD-Ansicht · Auto';
  }
  document.addEventListener('DOMContentLoaded',zeigeBildstufe);
  $('danielHD').onclick=()=>{
    Nah.setHD(!Nah.hd);
    zeigeBildstufe();
    // Ein geteilter Link darf die neue Einstellung beim Neuladen nicht überschreiben.
    const url=new URL(location.href);
    if(url.searchParams.has('hd')){
      url.searchParams.delete('hd');
      history.replaceState(history.state,'',url);
    }
    Handbild.wake();
  };
  $('selectVoice').onclick=()=>{
    modal('Lehrerstimme');Unterricht.voices($('body'));
  };
  function assets(){
    voiceAssets();
    $('teach').disabled=reise?$('voice').disabled:!window.Stundenstimme||!window.Stundenplan||$('voice').disabled;
  }
  function voiceAssets(){
    $('magnify').disabled=$('view').disabled=!(window.Nah&&window.Links&&window.Rechts);
    if(reise){
      $('voice').disabled=!Unterricht.clip(clip());
      $('tipListen').disabled=!Unterricht.clip(clip(true));
      $('extra').hidden=false;$('extraText').textContent=l.tip;
      return;
    }
    if(pro){
      $('voice').disabled=!Unterricht.clip(clip());
      $('tipListen').disabled=!Unterricht.clip(clip(true));
      $('extra').hidden=false;$('extraText').textContent=l.tip;
      return;
    }
    if(l.slug){
      const drumming=l.slug==='drumming';
      const recordings=drumming?window.DRUMMINGSTIMME:window.SNAPSTIMME;
      $('voice').disabled=!recordings?.[drumming?0:nr-26];
      $('tipListen').disabled=!recordings?.[drumming?1:nr-22];
      $('extra').hidden=false;$('extraText').textContent=l.tip;
      return;
    }
    $('voice').disabled=perc?!window.PERCSTIMME?.[nr]:l.solo?!window.SOLOSTIMME?.[nr-36]:!window.STIMME?.[nr];
    $('tipListen').disabled=perc&&!window.PERCSTIMME?.[26+nr];
    const extra=perc?{text:l.tip}:l.solo?window.SOLOSTIMME?.[nr-32]:window.TIPPS?.[nr-14];
    $('extra').hidden=!extra;
    $('extraText').textContent=extra?.text||'';
  }
  $('tipListen').onclick=()=>{
    if(action==='tip'){stop();return}
    stop();action='tip';controls();
    const id=serial;
    if(pro)document.querySelector('.stage').scrollIntoView({block:'start',behavior:'instant'});
    speak(clip(true),()=>{if(serial===id)stop()}).catch(()=>{if(id===serial)fail()});
  };
  document.addEventListener('DOMContentLoaded',()=>{loadSpeech();assets();if(!action&&$('nah').parentElement===$('photo'))Handbild.prepare(true)});
  $('tune').onclick=$('ear').onclick=ear;
  $('liveClass').onclick=$('perLive').onclick=()=>{
    modal('Live-Timing');
    pop.scrollTop=0;
    if(!window.Beatcheck){
      $('body').textContent='Der Timing-Check ist noch nicht geladen. Nutze bis dahin den Takt-Test mit den Tasten.';
      return;
    }
    const lesson=l, selected=bar;
    const onGrade=pro?measurement=>{
      if(!pro||l!==lesson||bar!==selected||!pop.open)return null;
      return applyPro('mic',measurement);
    }:null;
    const training=pro?{puls:Profi.puls(data,bar),wechsel:profiPuls,
      transfer:plan=>profiRunde(plan),fokus:ProfiCoach.figuren[nr][0]}:null;
    Beatcheck.open($('body'),{pattern,bpm,steps:l.a.length,training,title:(reise||pro?nr2(nr+1):letter(nr))+' · '+l.title,click:clickOn(),onGrade,coach:window.Livelehrer});
  };
  const gestures=[
    ['K','Kick','Tief und kurz','Tippe mit dem weichen Handballen neben dem Steg auf die Decke. Löse die Hand gleich wieder. Bleibt der Bass aus, verändere die Stelle um einen Fingerbreit.',0],
    ['T','Tap','Hell und klar','Zeige- und Mittelfinger treffen mit den Kuppen gleichzeitig aufs Schlagbrett. Halte die Nägel vom Lack fern. Ohne Schutz zuerst am Oberschenkel üben.',1],
    ['S','Daumen-Slap','Trocken und kurz','Links alle Saiten sanft dämpfen. Rechts die weiche Seite des Daumens am Schallloch auf die dickste Saite federn lassen. Klingt ein Ton mit, dämpfe mit mehreren Fingern.',4],
    ['g','Ghost Note','Leise dazwischen','Nimm dieselbe Stelle wie beim Tap. Bewege die Kuppen nur wenige Millimeter. Spiele T und g direkt nacheinander und höre auf den Unterschied.',7]
  ];
  gestures.push(
    ['N','Snare','Kurz und knackig','Betone den Tap mit einem kurzen Impuls aus dem lockeren Handgelenk. Beide Kuppen treffen das Schlagbrett und heben gleich wieder ab.',26],
    ['X','Gitarren-Snap','Leicht ziehen und lösen','Lege links die Finger sanft auf die Saiten. Rechts ziehst du die tiefe E-Saite mit der Kuppe des Zeigefingers wenige Millimeter von der Gitarre weg und lässt sie zurückschnellen.',27]
  );
  const compare='TNSXF';
  $('examples').innerHTML=Array.from(compare,k=>
    '<button data-example="'+k+'" data-note="'+k+'"><i></i>'+names[k]+'</button>').join('');
  all('[data-example]').forEach(btn=>btn.onclick=()=>{
    stop();const k=btn.dataset.example;
    const id=serial;
    Sound.pad(k,at=>{if(!action&&serial===id)Handbild.einzelanschlag(k,at,bpm)}).catch(fail);
    btn.classList.add('flash');
    setTimeout(()=>btn.classList.remove('flash'),350);
  });
  $('compareAll').onclick=()=>{
    if(action==='compare'){stop();return}
    stop();const id=serial;
    action='compare';controls();$('compareAll').textContent='Stopp';
    Sound.start({pattern:compare,bpm:40,steps:8,
      onStep(i){
        if(id!==serial)return;
        all('[data-example]').forEach((b,j)=>b.classList.toggle('flash',i===j));
        $('status').textContent=names[compare[i]];
      },
      onDone(){if(id===serial)stop()}
    }).catch(()=>{if(id===serial)fail()});
  };
  $('gesture').onclick=()=>{
    modal('Schlagtechnik');
    $('body').innerHTML='<p>Lege Ringe ab. Übe leise und mit lockerer Schulter. Spare Steg und Kanten aus. Bei Schmerzen pausieren.</p>'+
      gestures.map(([symbol,name,goal,how,id])=>
        '<div class="tech"><div><button class="pad" data-note="'+symbol+'" data-sound="'+symbol+'"><i>'+symbol+'</i>'+name+icon('speaker')+'</button>'+
        '<button class="text" data-jump="'+id+'">'+(id>=26?specialTitles[id-26]:'Übung '+letter(id))+icon('next')+'</button></div>'+
        '<p><b>'+goal+'.</b> '+how+'</p></div>').join('')+
      '<p class="help">Tippe im Raster auf ein farbiges Feld für die Zeitlupe. Ziehe den Regler, um die Bewegung vor und nach dem Anschlag zu sehen. Ein Punkt steht für ein Feld ohne neuen Schlag.</p>';
    all('[data-sound]').forEach(btn=>btn.onclick=()=>{
      Sound.pad(btn.dataset.sound).catch(()=>{$('modalTitle').textContent='Ton nicht verfügbar'});
    });
    all('[data-jump]').forEach(btn=>btn.onclick=()=>{
      pop.close();if(pro||reise)switchTo(true,Number(btn.dataset.jump));else select(Number(btn.dataset.jump));
    });
  };
  function diagrams(c){
    let out='<svg viewBox="0 0 130 144" aria-label="'+names[c]+' '+pos[c]+'">';
    for(let i=0;i<5;i++)out+='<path d="M15 '+(25+i*24)+'h100" stroke="'+(i?'#64726b':'#efefef')+'" stroke-width="'+(i?1:3)+'"/>';
    for(let i=0;i<6;i++){
      const x=15+i*20,f=pos[c][i];
      out+='<path d="M'+x+' 25v96" stroke="#8d9b94" stroke-width="1.3"/><text x="'+x+'" y="138" fill="#a5b0aa" stroke="none" font-size="12" text-anchor="middle">'+'EADGHe'[i]+'</text>';
      out+=Number(f)?'<circle cx="'+x+'" cy="'+(13+24*Number(f))+'" r="7" fill="#b8f672" stroke="none"/>':'<text x="'+x+'" y="15" fill="#fff" stroke="none" text-anchor="middle">'+f+'</text>';
    }
    return out+'</svg>';
  }
  $('chords').onclick=()=>window.GriffTrainer.anzeigen();
  $('tabBtn').onclick=()=>{
    modal('Griffe & Tabs');
    $('body').innerHTML='<p>Die sechs Linien zeigen die Saiten. Oben liegt die dünnste. Eine Zahl gibt den Bund an. 0 bedeutet leer spielen, x bedeutet auslassen.</p>'+
      Object.keys(pos).map(c=>'<div class="grip">'+diagrams(c)+'<div><button data-chord="'+c+'">'+icon('speaker')+names[c]+'</button><p>'+finger[c]+'</p></div></div>').join('')+
      '<p class="help">N = akzentuierter Snare-Tap. X = Gitarren-Snap auf der gedämpften tiefen E-Saite. K = Handballen neben dem Steg. T = zwei Kuppen aufs Schlagbrett. g = sehr leiser Tap. S = sanft mit dem Daumen auf die gedämpfte tiefe E-Saite. Ein Punkt lässt Platz zum Ausklingen.</p><p class="help">Ringe ablegen und nur leicht tippen. Bei Schmerzen pausieren.</p>';
    all('[data-chord]').forEach(btn=>btn.onclick=()=>Sound.pad(btn.dataset.chord).catch(fail));
  };
  $('info').onclick=()=>{
    modal('Quellen & Datenschutz');
    $('body').innerHTML='<p>Deine Lektion, dein Tempo und deine Testergebnisse bleiben im Browser auf diesem Gerät. Beim Löschen der Websitedaten geht der Fortschritt verloren.</p><p>Der Toncheck, das Live-Üben unter Noten und der Timing-Check brauchen deine Zustimmung zum Mikrofon. Der Timing-Check misst den Zeitpunkt hörbarer Anschläge. Im Profi-Studio kannst du auf Wunsch einen Versuch aufnehmen, anhören und herunterladen. Nur dein lokaler Verlauf mit Ergebnissen bleibt gespeichert. Tonhöhe und Aufnahme werden im Browser verarbeitet. Beim Schliessen des Tonchecks wird die Aufnahme verworfen. Es gibt keinen Upload.</p><p>Deutsche KI-Stimmen von ElevenLabs (Daniel) und Piper mit Sherpa-ONNX (Thorsten-Voice, CC0). Die Sprachaufnahmen sind vorproduziert. KI-generiertes Studiobild. Die interaktiven Handmodelle basieren auf WebXR Input Profiles (© 2019 Amazon, MIT-Lizenz).</p><p>Gitarrenklänge der Iowa-Sammlung, aufbereitet von Nicholaus P. Brosowsky für <a href="https://github.com/nbrosowsky/tonejs-instruments">tonejs-instruments</a>. Für diese Übungen gestimmt, geschnitten und neu arrangiert. <a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a>.</p><p>Die Gitarrenpercussion nutzt Mikrofonaufnahmen aus <a href="https://github.com/sfzinstruments/karoryfer.shinyguitar">Shinyguitar von D. Smolken und Karoryfer Lecolds</a> (CC0). „Natur“ nutzt einzelne Aufnahmen. „Studio“ kombiniert Korpus und gedämpfte Saiten mit angepasster Tonhöhe und Klangfarbe. Eigene Aufnahmen haben beim Üben Vorrang.</p>';
  };
  document.addEventListener('visibilitychange',()=>{
    if(document.hidden){
      if(action==='teach')Unterricht.pause();
      else stop();
    }
  });
  window.addEventListener('pagehide',()=>{if(pop.open)pop.close();stop()});
  window.GriffTrainer?.binden({
    vorbereiten(){stop();reiseUI.stopMic();$('mehr').open=false},
    lupe(k){
      const i=pattern.indexOf(k);
      if(i>=0&&!$('magnify').disabled)detail(i,cells[i],false,true,true);
    },
    stand:()=>({action,serial,echo:mode==='echo'&&$('echoInfo').dataset.phase==='answer',
      index:cells.findIndex(c=>c.classList.contains('on'))})
  });
  window.Studio=Object.freeze({
    wechsel:(ziel,aktion)=>wechsel?.befehl(ziel,aktion),
    stop,
    stand:()=>({kurs:kursName(),nr,action,mode,bar,bpm,maxBpm:maxTempo(),titel:l.title,slug:l.slug}),
    waehlen(k,i=null){
      const kurse={gitarre:[false,window.KURS],perc:[true,window.PERCUSSION],pro:['pro',window.MEISTER],reise:['reise',window.REISE]};
      if(!Object.hasOwn(kurse,k))return false;
      const [ziel,liste]=kurse[k];
      if(i!==null&&(!Number.isInteger(i)||!liste?.[i]))return false;
      switchTo(ziel,i);return true;
    },
    starten:()=>start(),
    tempo:t=>{if(Number.isFinite(t)&&t!==bpm)speed(Math.round(t)-bpm)},
    mikroAus:()=>reiseUI.stopMic(),
    drumming:id=>drill.command(id),
    coachInfo(){
      const last=pro?ProfiCoach.zuletzt(data,nr,bar):null;
      return {pro:pro||l.level>=2||!!l.solo||document.body.classList.contains('fortgeschritten'),
        titel:l.title,bpm,pattern,steps:l.a.length,bar,
        befund:last?last.pc.titel+' ('+last.bpm+' BPM, '+(last.method==='mic'?'Mikrofon':'Tasten')+')':'',
        fokus:last?.pc.fokus||(pro?ProfiCoach.figuren[nr][0]:'')};
    }
  });
  const context=()=>({nr,l,action,bpm,data,mode,bar,active:reise});
  const probe=Bandprobe.init({
    get:context,stop,select,pace:speed,save:()=>{store();complete();chapters()},
    run(options){
      Unterricht.cancel(true);
      if(bar!=='ab'||mode!=='demo'){bar='ab';mode='demo';rhythm()}
      action='teach';controls();
      Unterricht.start({bpm,reise,noten:!!l.solo,steps:l.a.length,light,sign,close:true,pro:false,second:l.b,...options});
    }
  });
  const drill=Trommel.init({
    stop,openDrums,modal,controls,
    finished(){
      if(l.slug==='drumming'&&!data.done.includes(nr)){data.done.push(nr);store();complete();chapters()}
    },
    start(){stop();action='drums';controls()},
    next(){switchTo('reise',0);probe.start()},
    current:()=>l.slug==='drumming'
  });
  const reiseUI=Reisehilfe.init({drill,
    select,stop,assets,modal,store,probe,
    get:context,
    listen:next=>{stop();mode=next;rhythm();start()},
    pace:d=>{const teach=action==='teach';speed(d);if(teach)$('teach').click()}
  });
  einzelstunde=window.Einzelstunde?.init({
    get:()=>({kurs:kursName(),nr,bar,action,l,pro,bpm,maxBpm:maxTempo(),pattern,steps:l.a.length,
      voice:clip(),tip:clip(true),tipText:$('extra').hidden?'':$('extraText').textContent}),
    name:k=>names[k]||k,detail,stop,setTempo:ziel=>{if(ziel!==bpm)speed(ziel-bpm)},
    play(row,end){
      Unterricht.cancel(true);
      action='teach';controls();
      Unterricht.start({parts:[row],einzeln:true,bpm:row.bpm,reise,noten:reise&&l.solo,steps:l.a.length,light,sign,
        close:perc,pro,second:row.zweiterTakt?row.pattern:l.b,fail,end});
    }
  });
  wechsel=window.Kurswechsel?.init({
    names,sign,stop,bpm:()=>bpm,pro:()=>pro,
    beginnen(){
      stop();reiseUI.stopMic();$('mehr').open=false;
      action='wechsel';controls();
    },
    markieren(index){
      cells.forEach((zelle,i)=>zelle.classList.toggle('on',i===index));
      if(!$('notenband').hidden)Notenband.light($('notenband'),index);
    }
  });
  load(initial.id??nr);
  // Geteilte Übungen öffnen ein stummes Kontaktbild. Erst Antippen startet den Ton.
  const url=new URL(location.href),lupe=url.searchParams.get('lupe');
  const kamera=url.searchParams.get('kamera');
  if(!lupe&&['links','rechts','ich'].includes(kamera)){
    document.addEventListener('DOMContentLoaded',()=>{
      if(!action&&$('nah').parentElement===$('photo'))document.querySelector('[data-cam="'+kamera+'"]')?.click();
    },{once:true});
  }
  const live=url.searchParams.get('live')==='1',linksLupe=url.searchParams.get('hand')==='links';
  const paar=url.searchParams.get('wechsel');
  if(wechsel&&!lupe&&!live&&/^[1-9]\d?$/.test(paar)){
    window.addEventListener('load',()=>{
      if(action||document.querySelector('dialog[open]'))return;
      // Geteilte Wechsel zählen über beide Takte, auch wenn zuletzt
      // nur Takt 2 geübt wurde. Die gespeicherte Auswahl bleibt erhalten.
      if(bar!=='ab'){bar='ab';restoreTempo();rhythm()}
      wechsel.oeffnen(Number(paar)-1,false);
    },{once:true});
    url.searchParams.delete('wechsel');
    history.replaceState(history.state,'',url);
  }
  const saitenLupe=url.searchParams.get('welle')==='1';
  if(pro&&url.searchParams.get('check')==='1'&&window.Buehnencheck){
    window.addEventListener('load',()=>{
      if(!action&&!document.querySelector('dialog[open]'))$('langprobe').click();
    },{once:true});
    url.searchParams.delete('check');
    history.replaceState(history.state,'',url);
  }
  const ganzerBeat=url.searchParams.get('lehrer')==='beat'&&l.slug==='drumming';
  if(ganzerBeat||live||(lupe&&/^[KTgNSXEAD0-6]$/.test(lupe))){
    window.addEventListener('load',()=>{
      if(action||document.querySelector('dialog[open]'))return;
      // Öffnet nur den Lehrer. Das Mikrofon bleibt bis zum Antippen aus.
      if(ganzerBeat){drill.beat();return}
      if(live){if(!l.solo)$('liveClass').click();return}
      const i=pattern.indexOf(lupe);
      if(i>=0&&cells[i]&&!$('magnify').disabled){
        detail(i,cells[i],false,true,linksLupe);
        if(saitenLupe)Zeitlupe.schwingung();
      }
    },{once:true});
    if(ganzerBeat)url.searchParams.delete('lehrer');else if(live)url.searchParams.delete('live');else {url.searchParams.delete('lupe');url.searchParams.delete('hand');url.searchParams.delete('welle')}
    history.replaceState(history.state,'',url);
  }
})();
