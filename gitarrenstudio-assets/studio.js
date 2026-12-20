/* Gitarrenstudio. Fortschritt, Taktanzeige und Bedienung bleiben auf diesem Gerät. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const all = s => [...document.querySelectorAll(s)];
  const icon = name => '<svg aria-hidden="true"><use href="#'+name+'"/></svg>';
  const levels=['Einstieg','Aufbau','Fortgeschritten','Profi','Solo spielen'];
  const names={K:'Kick',T:'Tap',E:'E-Moll',A:'A-Moll',D:'D-Dur',S:'Slap',g:'Leiser Tap'};
  const sign=k=>SAITE[k]?.name||({E:'Em',A:'Am','.':'·'})[k]||k;
  const pos={E:'022000',A:'x02210',D:'xx0232'};
  const tab={E:'0002  ',A:'01220 ',D:'2320  '};
  for(const [key,note] of Object.entries(SAITE)){
    names[key]=note.name+' · Saite '+note.string+' · '+(note.fret?'Bund '+note.fret:'leer');
    tab[key]=(note.string===1?'':' ')+note.fret+' '.repeat(6-note.string);
  }
  const finger={E:'Mittelfinger auf A und Ringfinger auf D, beide im zweiten Bund. Spiele hier nur Saite 4 bis 1.',A:'Zeigefinger auf H im ersten Bund. Mittel- und Ringfinger auf D und G im zweiten Bund. Spiele ab der A-Saite.',D:'Zeigefinger auf G und Mittelfinger auf hohe e im zweiten Bund. Ringfinger auf H im dritten Bund. Spiele ab D.'};
  const key='aban.gitarrenstudio.v1';
  let data={nr:0,done:[],tempo:{},best:{},click:true,loop:false},saved=true;
  try {
    const prev=JSON.parse(localStorage.getItem(key));
    if(prev&&Array.isArray(prev.done)&&Number.isInteger(prev.nr)&&KURS[prev.nr]){
      data.nr=prev.nr;
      data.done=[...new Set(prev.done.filter(x=>Number.isInteger(x)&&KURS[x]))];
      data.tempo=prev.tempo||{};
      data.best=prev.best||{};
      data.click=prev.click!==false;data.loop=prev.loop===true;
    }
  } catch(_){saved=false}
  let nr=data.nr,l=KURS[nr],bpm,mode='demo',bar='ab',tabs=false,section=l.level;
  let action='',pattern='',cells=[],clock=null,notes=[],extras=0,hits=0,serial=0;
  const nr2=i=>String(i).padStart(2,'0');
  const lessonName=()=>levels[l.level]+'   /   Lektion '+nr2(nr+1);
  const sidebar=$('sidebar'),lib=$('library'),pop=$('pop');
  function store(){
    data.nr=nr;
    try{localStorage.setItem(key,JSON.stringify(data))}catch(_){saved=false}
    $('save').textContent=saved?'Fortschritt auf diesem Gerät gespeichert.':'Der Fortschritt gilt nur für diese Sitzung.';
  }
  function chapters(){
    $('progress').textContent=data.done.length+' / '+KURS.length+' geübt';
    $('fill').style.width=(data.done.length/KURS.length*100)+'%';
    $('chapters').innerHTML=levels.map((name,i)=>{
      const ids=KURS.map((v,id)=>v.level===i?id:-1).filter(x=>x!==-1);
      const stage=i===4?icon('note'):Array.from({length:4},(_,j)=>'<i style="--h:'+(6+j*4)+'px" class="'+(j<=i?'yes':'')+'"></i>').join('');
      const items=ids.map(id=>{
        const result=Number(data.best[id]);
        const mark=data.done.includes(id)?icon('check'):id===nr?icon('wave'):nr2(id+1);
        return '<button data-lesson="'+id+'" aria-current="'+(id===nr)+'"><span class="id">'+mark+'</span><strong>'+KURS[id].title+'</strong><small>'+(result>=0&&result<=100?result+' %':KURS[id].bpm+' BPM')+'</small></button>';
      }).join('');
      return '<div class="chapter"><button data-level="'+i+'" aria-expanded="'+(i===section)+'"><span class="level">'+stage+'</span>'+name+'<em>'+ids.length+'</em>'+icon('down')+'</button><div class="group" '+(section===i?'':'hidden')+'>'+items+'</div></div>';
    }).join('');
    const active=sidebar.querySelector('[aria-current=true]');
    if(active&&active.offsetHeight)active.parentElement.scrollTop=Math.max(0,active.offsetTop-active.parentElement.offsetTop-145);
  }
  const maxTempo=()=>l.solo?108:140;
  const clip=()=>l.solo?73+nr-36:nr;
  function controls(){
    const testing=mode==='test';
    $('tempo').innerHTML=bpm+'<small>BPM</small>';
    $('minus').disabled=bpm<=30;$('plus').disabled=bpm>=maxTempo();
    $('repeat').disabled=testing;
    $('repeat').setAttribute('aria-pressed',String(data.loop&&!testing));
    $('click').setAttribute('aria-pressed',String(data.click));
    all('[data-mode]').forEach(btn=>btn.setAttribute('aria-pressed',String(btn.dataset.mode===mode)));
    all('[data-bar]').forEach(btn=>btn.setAttribute('aria-pressed',String(btn.dataset.bar===bar)));
    $('listen').innerHTML=icon(action?'stop':'play');
    $('listen').setAttribute('aria-label',action?'Wiedergabe stoppen':testing?'Takt-Test starten':'Groove abspielen');
    $('tipListen').innerHTML=icon(action==='tip'?'stop':'speaker')+(action==='tip'?'Tipp stoppen':'Profi-Tipp anhören');
    $('voice').setAttribute('aria-pressed',String(action==='talk'));
    $('voice').innerHTML=action==='talk'?icon('stop')+'Stopp':icon('speaker')+'Erklärung';
    document.querySelector('.stage').classList.toggle('testing',testing);
  }
  function rhythm(){
    const keys=bar==='ab'?['a','b']:[bar];
    pattern=keys.map(k=>l[k]).join('');
    const noteKeys=(l.solo?Object.keys(SAITE):['K','T','g','S','E','A','D']).filter(k=>pattern.includes(k));
    const steps=l.a.length;
    const chord=noteKeys.find(k=>tab[k]);
    document.querySelector(".stage").classList.toggle("solo",!!l.solo);
    if(!chord)tabs=false;
    $('score').className=[steps===16?'dense':'',tabs?'tabview':''].join(' ');
    $('score').innerHTML=keys.map(k=>'<div class="bar" style="--slots:'+steps+'" aria-label="Takt '+(k==='a'?1:2)+'">'+
      Array.from(l[k],(c,j)=>{
        const count=steps===16?['','e','&','a'][j%4]:j%2?'&':'';
        const notes=Array.from(tab[c]||'      ',f=>'<i>'+(f!==' '?'<em>'+f+'</em>':'')+'</i>').join('');
        return '<div class="cell" data-note="'+c+'"><span>'+(count||1+Math.floor(4*j/steps))+'</span><b>'+sign(c)+'</b><div class="tab">'+notes+'</div></div>';
      }).join('')+'</div>').join('');
    cells=all('.cell');
    Handbild.reset(pattern,bpm,steps);
    if(mode==='demo'){
      cells.forEach((c,i)=>{
        const sym=pattern[i];
        if(sym==='.')return;
        c.tabIndex=0;c.setAttribute('role','button');
        c.setAttribute('aria-label',names[sym]+' im Kontaktmoment anzeigen und anhören');
        c.onclick=()=>{
          stop();Handbild.focus(i);tap(sym);
          cells.forEach((cell,j)=>cell.classList.toggle('on',i===j));
          $('status').textContent=names[sym]+(SAITE[sym]?'':' · Standbild');
        };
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
    tip.textContent='Drück auf Play. Nach vier Klicks tippst du die farbigen Tasten im Takt. Der Test misst deine Fingertipps, nicht deine Gitarre.';
    $('result').hidden=true;
    $('status').textContent=(steps===8?'Achtel':'Sechzehntel')+' · 4/4';
    all('.spot').forEach(btn=>{
      if(btn.classList.contains('e')){
        btn.hidden=!chord||!!l.solo;
        btn.dataset.pad=chord||'E';
        btn.textContent=sign(chord||'E');
      }else btn.hidden=!noteKeys.includes(btn.dataset.pad);
    });
    controls();
  }
  function load(id){
    if(!KURS[id])return;
    stop();Handbild.closeView();nr=id;l=KURS[nr];section=l.level;bar='ab';mode='demo';tabs=!!l.solo;
    const speed=data.tempo[id];
    bpm=Number.isInteger(speed)&&speed>=30&&speed<=maxTempo()?speed:l.bpm;
    $('soloLive').hidden=!l.solo;
    $('title').textContent=l.title;
    $('nowPlaying').textContent=lessonName()+'  ·  '+l.title;
    $('title').classList.toggle('long',l.title.length>17);
    $('category').textContent=lessonName();
    $('steps').innerHTML=l.steps.map(s=>'<li>'+s+'</li>').join('');
    $('hand').textContent=l.finger;
    $('transcript').textContent=l.speech;
    $('transcript').parentElement.open=false;
    $('nextLesson').innerHTML=nr===KURS.length-1?'Kursübersicht':('Weiter'+icon('next'));
    complete();store();chapters();rhythm();assets();
  }
  function complete(){
    const done=data.done.includes(nr);
    $('done').innerHTML=icon('check')+(done?'Geübt':'Als geübt markieren');
    $('done').setAttribute('aria-pressed',String(done));
  }
  function select(id){
    if(lib.open)lib.close();
    load(id);
    window.scrollTo({top:0,behavior:'instant'});
  }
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
  $('lessons').onclick=showCourse;
  $('done').onclick=()=>{
    data.done=data.done.includes(nr)?data.done.filter(x=>x!==nr):data.done.concat(nr);
    complete();store();chapters();
  };
  $('nextLesson').onclick=()=>nr===KURS.length-1?showCourse():select(nr+1);
  function stop(){
    ++serial;Handbild.stop();Sound.stop();action='';clock=null;
    cells.forEach(x=>x.classList.remove('on'));controls();
    $('status').textContent='Bereit';
  }
  function fail(){
    stop();$('status').textContent='Ton nicht verfügbar. Bitte erneut versuchen.';
  }
  function light(k){
    const btn=document.querySelector('.spot.'+({K:'k',T:'t',g:'g',S:'s'})[k])||document.querySelector('.spot.e');
    if(btn&&!btn.hidden){btn.classList.remove('hit');void btn.offsetWidth;btn.classList.add('hit')}
  }
  function tap(k){
    const t=Sound.audible();
    Sound.pad(k).catch(fail);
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
  function grade(){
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
    if(!max)comment(fb);
  }
  function speak(index,end){
    Handbild.prepare(true);
    return Sound.voice(index,end,Handbild.speak);
  }
  function comment(i){
    if(!window.LOB)return;
    const id=++serial;action='feedback';controls();
    speak(36+i,()=>{if(serial===id){Handbild.stop();action='';controls()}}).catch(()=>{if(serial===id){action='';controls()}});
  }
  async function start(demo=false){
    stop();
    const id=serial,practice=mode==='test'&&!demo;
    const rounds=practice?2:!demo&&data.loop?Infinity:1;
    action=practice?'check':'beat';
    $('status').textContent=practice?'Vier Klicks …':'Hör zu …';
    $('result').hidden=true;
    hits=extras=0;notes=[];controls();
    try{
      if(!practice)Handbild.prepare();
      await Sound.start({pattern,steps:l.a.length,bpm,rounds,metronome:data.click,practice,
        onReady(t){
          if(!practice)Handbild.run(pattern,bpm,t,rounds);
          if(practice){
            clock=t;
            for(let i=0;i<rounds*pattern.length;i++){
              const c=pattern[i%pattern.length];
              if(c!=='.')notes.push({c,t:t.start+i*t.interval});
            }
          }
        },
        onStep(i,r){
          if(id!==serial)return;
          if(i<0){$('status').textContent='Einzählen · '+(i+5)+' / 4';return}
          cells.forEach((x,j)=>x.classList.toggle('on',j===i));
          if(pattern[i]!=='.')light(pattern[i]);
          if(l.solo&&!practice&&SAITE[pattern[i]])$('status').textContent=names[pattern[i]];
          else if(!practice||i===0)$('status').textContent=practice?'Runde '+(r+1)+' / 2':(bar==='b'||i>=l.a.length?'Takt 2':'Takt 1')+' · '+(1+Math.floor((i%l.a.length)*4/l.a.length));
        },
        onDone(){
          if(id!==serial)return;
          cells.forEach(e=>e.classList.remove('on'));
          Handbild.stop();action='';clock=null;controls();$('status').textContent='Fertig';
          if(practice)grade();
        }
      });
    }catch(_){if(id===serial)fail()}
  }
  function speed(delta){
    const go=action==='beat';
    stop();bpm=delta?Math.max(30,Math.min(maxTempo(),bpm+delta)):l.bpm;data.tempo[nr]=bpm;store();controls();
    if(go)start();
  }
  $('minus').onclick=()=>speed(-5);$('plus').onclick=()=>speed(5);$('tempo').onclick=()=>speed(0);
  $('repeat').onclick=()=>{data.loop=!data.loop;store();controls();if(action==='beat')start()};
  $('click').onclick=()=>{data.click=!data.click;Sound.clicks(data.click);store();controls()};
  $('listen').onclick=()=>action?stop():start();
  $('voice').onclick=()=>{
    if(action==='talk'){stop();return}
    stop();const n=serial;action='talk';controls();$('status').textContent='Erklärung läuft';
    speak(clip(),()=>{if(n===serial)start(true)}).catch(()=>{if(n===serial)fail()});
  };
  all('[data-mode]').forEach(btn=>btn.onclick=()=>{
    stop();mode=btn.dataset.mode;rhythm();
  });
  all('[data-bar]').forEach(btn=>btn.onclick=()=>{
    stop();bar=btn.dataset.bar;rhythm();
  });
  const padTarget=e=>e.target.closest('button[data-pad]');
  const stage=document.querySelector('.stage');
  stage.addEventListener('pointerdown',e=>{const b=padTarget(e);if(b&&e.button===0)tap(b.dataset.pad)});
  stage.addEventListener('click',e=>{
    const b=padTarget(e);
    if(b&&e.detail===0)tap(b.dataset.pad);
    if(e.target.closest('.notate')){stop();tabs=!tabs;rhythm()}
  });
  function modal(title){
    if(lib.open)lib.close();
    stop();$('modalTitle').textContent=title;
    $('body').replaceChildren();
    pop.showModal();
  }
  pop.querySelector('.dismiss').onclick=()=>pop.close();
  pop.onclose=()=>{if(window.Toncheck)Toncheck.close();if(window.Noten)Noten.close();stop()};
  function ear(){modal('Toncheck');Toncheck.open($('body'))}
  $('soloLive').onclick=()=>{
    if(!l.solo)return;
    modal('Solo mit Toncheck');
    Toncheck.open($('body'),KURS.slice(0,nr).filter(k=>k.solo).length);
  };
  $('notes').onclick=()=>{modal('Noten lesen');Noten.open($('body'))};
  function assets(){
    $('view').disabled=!(window.Nah&&window.Links&&window.Rechts);
    $('voice').disabled=l.solo?!window.SOLOSTIMME?.[nr-36]:!window.STIMME?.[nr];
    const extra=l.solo?window.SOLOSTIMME?.[nr-32]:window.TIPPS?.[nr-14];
    $('extra').hidden=!extra;
    $('extraText').textContent=extra?.text||'';
  }
  $('tipListen').onclick=()=>{
    if(action==='tip'){stop();return}
    stop();action='tip';controls();
    const id=serial;
    speak(l.solo?77+nr-36:46+nr-14,()=>{if(serial===id)stop()}).catch(()=>{if(id===serial)fail()});
  };
  document.addEventListener('DOMContentLoaded',assets);
  $('tune').onclick=$('ear').onclick=ear;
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
  $('tabBtn').onclick=$('chords').onclick=()=>{
    modal('Griffe & Tabs');
    $('body').innerHTML='<p>Die sechs Linien zeigen die Saiten. Oben liegt die dünnste. Eine Zahl gibt den Bund an. 0 bedeutet leer spielen, x bedeutet auslassen.</p>'+
      Object.keys(pos).map(c=>'<div class="grip">'+diagrams(c)+'<div><button data-chord="'+c+'">'+icon('speaker')+names[c]+'</button><p>'+finger[c]+'</p></div></div>').join('')+
      '<p class="help">K = Handballen neben dem Steg. T = zwei Kuppen aufs Schlagbrett. g = sehr leiser Tap. S = sanft mit dem Daumen auf die gedämpfte tiefe E-Saite. Ein Punkt lässt Platz zum Ausklingen.</p><p class="help">Ringe ablegen und nur leicht tippen. Bei Schmerzen pausieren.</p>';
    all('[data-chord]').forEach(btn=>btn.onclick=()=>Sound.pad(btn.dataset.chord).catch(fail));
  };
  $('info').onclick=()=>{
    modal('Quellen & Datenschutz');
    $('body').innerHTML='<p>Deine Lektion, dein Tempo und deine Testergebnisse bleiben im Browser auf diesem Gerät. Beim Löschen der Websitedaten geht der Fortschritt verloren.</p><p>Der Toncheck und das Live-Üben unter Noten brauchen deine Zustimmung zum Mikrofon. Tonhöhe und Aufnahme werden im Browser verarbeitet. Beim Schliessen des Tonchecks wird die Aufnahme verworfen. Es gibt keinen Upload.</p><p>Deutsche synthetische Lehrerstimme mit Piper und Sherpa-ONNX, Sprachdatensatz von Thorsten-Voice (CC0). KI-generiertes Studiobild. Die interaktiven Handmodelle basieren auf WebXR Input Profiles (© 2019 Amazon, MIT-Lizenz).</p><p>Gitarrenklänge der Iowa-Sammlung, aufbereitet von Nicholaus P. Brosowsky für <a href="https://github.com/nbrosowsky/tonejs-instruments">tonejs-instruments</a>. Für diese Übungen gestimmt, geschnitten und neu arrangiert. Kick, Tap und Slap wurden modelliert. <a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a>.</p>';
  };
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
  window.addEventListener('pagehide',()=>{if(pop.open)pop.close();stop()});
  load(nr);
})();
