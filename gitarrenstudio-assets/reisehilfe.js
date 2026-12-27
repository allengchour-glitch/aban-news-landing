/* Drei Hörfragen pro Taktpaar. Die Wertung bleibt von den Spieltests getrennt. */
window.Reisehilfe=(()=>{
  'use strict';
  const gruppen=['Drumming','Slap & Snap','E-Moll','Akkordwechsel','Melodien','Soli'];
  const $=id=>document.getElementById(id);
  const text=(id,s)=>$(id).textContent=s;
  const code=n=>String(n+1).padStart(2,'0');
  const sounds={K:'Kick',T:'Tap',g:'leiser Tap',N:'Snare',S:'Slap',X:'Snap',E:'E-Moll',A:'A-Moll',D:'D-Dur','.':'kein neuer Anschlag'};
  function difference(a,b){
    const pos=Array.from(a).findIndex((char,i)=>char!==b[i]);
    const div=a.length/4;
    const beat=(1+Math.floor(pos/div))+(div===4?['',' e',' und',' a']:['',' und'])[pos%div];
    const name=c=>sounds[c]||SAITE[c].name;
    return 'Zählzeit '+beat+' · Takt 1 → '+name(a[pos])+' · Takt 2 → '+name(b[pos]);
  }
  function init({drill,get,select,stop,assets,modal,store,listen,pace,probe}){
    const choice=$('reiseWahl'),panel=$('reiseAudio'),prompt=$('reiseHinweis');
    const groups=gruppen.map(name=>{
      const g=document.createElement('optgroup');g.label=name;choice.append(g);return g;
    });
    REISE.forEach((r,i)=>groups[r.level].append(new Option(code(i)+'   '+r.title,String(i))));
    choice.onchange=()=>select(Number(choice.value));
    $('reiseZurueck').onclick=()=>select(get().nr-1);
    $('reiseWeiter').onclick=()=>select(get().nr+1);
    function progress(i,data){
      text('reiseStand',data.done.length+' / 36 geübt'+(i in data.quiz?' · Hörtest '+data.quiz[i]+' / 3':''));
      [...choice.options].forEach((o,n)=>o.textContent=(data.done.includes(n)?'✓ ':'')+code(n)+'   '+REISE[n].title);
    }
    function loadVoices(){
      const {l,nr,active}=get();
      if(!active)return;
      panel.hidden=!!Reisestimme[300+nr*2];
      if(panel.hidden){assets();return}
      const filename=Reisedateien[l.level];
      const status=panel.querySelector('span');
      status.textContent='Daniels Stimme lädt …';$('reiseLaden').hidden=true;
      const done=()=>{
        const current=get();
        if(!current.active||current.l.level!==l.level)return;
        assets();panel.hidden=!$('teach').disabled;
        if(!panel.hidden){
          status.textContent='Stimme fehlt. Du kannst schon mitspielen.';
          $('reiseLaden').hidden=false;
        }
      };
      Bandprobe.voices(filename,300+nr*2).then(done,done);
    }
    $('reiseLaden').onclick=loadVoices;
    function change(active,i,l){
      if(l.slug==='drumming'){previous='';return}
      if(!active){recognition.stop();prompt.hidden=true;command.setAttribute('aria-expanded','false');return}
      previous='';
      choice.value=String(i);
      $('reiseZurueck').disabled=i===0;$('reiseWeiter').disabled=i===REISE.length-1;
      text('reiseAufgabe',l.steps[0]);
      loadVoices();
    }
    let quiz=null,run=0;
    function openQuiz(){
      const {nr,l,data,bpm}=get();
      modal('Welchen Takt hörst du?');
      const root=$('body');
      root.innerHTML='<div class="reiseTest"><div class="row"><strong id="frageNummer"></strong><span id="punkte"></span></div>'+
        '<p>Vergleiche beide Takte. Dann hörst du einen davon ohne Anzeige.</p>'+
        '<div class="referenz"><button id="probeA">Takt 1 anhören</button><button id="probeB">Takt 2 anhören</button></div>'+
        '<button id="raetsel" class="prime">Hörfrage abspielen</button><div id="taktWahl"><button id="wahlA">Takt 1</button><button id="wahlB">Takt 2</button></div>'+
        '<label class="antwortTon"><input type="checkbox" id="quizTon" checked>Daniel erklärt die Lösung</label>'+
        '<p id="meldung" role="status"></p><p id="unterschied"></p>'+
        '<div id="quizDetails" hidden><button id="quizTipp">Lösung anhören</button><button id="quizPaar">Beide vergleichen</button></div>'+
        '<button class="prime" id="weitereFrage" hidden>Weiter</button></div>';
      let question=0,hits=0,heard=false,answered=false;
      // Mindestens einmal jeden Takt hören, ohne feste Reihenfolge.
      const seq=1+Math.floor(Math.random()*6);
      const valid=()=>$('pop').open&&quiz===test&&get().active&&nr===get().nr;
      const correct=()=>seq>>question&1;
      const voice=$('quizTon'),tip=$('quizTipp'),pair=$('quizPaar');
      try{voice.checked=localStorage.getItem('aban.hoertest.stimme')!=='aus'}catch(_){}
      const load=()=>Bandprobe.voices('hoerstimme.js?v=ef69092f36',424+nr);
      // Erst beim Hörtest laden. Ein Ausfall lässt das Taktspiel unberührt.
      if(voice.checked)load().catch(()=>{});
      let right=false,playing='';
      function silence(){
        ++run;Sound.stop();playing='';
        tip.textContent='Lösung anhören';pair.textContent='Beide vergleichen';
      }
      async function explain(auto=false){
        if(!valid()||!answered)return;
        const was=playing==='voice';
        silence();
        if(was&&!auto)return;
        playing='voice';tip.textContent='Stopp';
        const id=run;
        const current=()=>valid()&&id===run&&answered;
        const end=()=>{if(current())silence()};
        const fail=()=>{if(current()){silence();tip.textContent='Ton neu laden'}};
        try{
          await Promise.all([Sound.unlock(),load()]);
          if(!current())return;
          const clue=()=>{if(current())Sound.voice(424+nr,end).catch(fail)};
          if(auto)await Sound.voice((right?420:422)+correct(),clue);
          else clue();
        }catch(_){fail()}
      }
      async function compare(){
        if(!valid()||!answered)return;
        const was=playing==='pair';
        silence();if(was)return;
        const id=run;
        playing='pair';
        pair.textContent='Stopp · Takt 1';
        try{
          await Sound.start({pattern:l.a+l.b,steps:l.a.length,bpm,metronome:true,
            onStep(i){if(valid()&&id===run&&i>=l.a.length)pair.textContent='Stopp · Takt 2'},
            onDone(){if(valid()&&id===run)silence()}});
        }catch(_){if(valid()&&id===run)silence()}
      }
      voice.onchange=()=>{
        try{localStorage.setItem('aban.hoertest.stimme',voice.checked?'an':'aus')}catch(_){}
        if(!voice.checked&&playing==='voice')silence();
        if(voice.checked){if(answered)explain(true);else load().catch(()=>{})}
      };
      tip.onclick=()=>explain();pair.onclick=compare;
      function update(){
        text('frageNummer','Frage '+(question+1)+' / 3');
        text('punkte',hits+' richtig');
        $('wahlA').disabled=$('wahlB').disabled=answered||!heard;
        $('quizDetails').hidden=$('weitereFrage').hidden=!answered;
        text('weitereFrage',question===2?'Zur Übung':'Nächste Frage');
        text('raetsel',heard?'Hörfrage wiederholen':'Hörfrage abspielen');
      }
      async function play(index){
        if(!valid())return;
        silence();
        const tick=run,secret=index==null;
        if(!answered){
          heard=false;update();
          text('meldung',secret?'Hör genau hin …':'Du hörst Takt '+(1+index)+'.');
        }
        try{
          await Sound.start({pattern:(index??correct())?l.b:l.a,steps:l.a.length,bpm,metronome:true,
            onDone(){
              if(!valid()||tick!==run||answered)return;
              heard=secret;update();
              text('meldung',heard?'War es Takt 1 oder 2?':'Bereit für die Hörfrage?');
            }});
        }catch(_){if(valid()&&tick===run)text('meldung','Ton fehlt. Tippe erneut auf Abspielen.')}
      }
      function answer(n){
        if(!heard||answered||!valid())return;
        answered=true;
        const ok=n===correct();right=ok;
        if(ok)hits++;
        text('meldung',ok?'Richtig. Du hast Takt '+(n+1)+' erkannt.':'Es war Takt '+(1+correct())+'. Hör beide Beispiele noch einmal.');
        text('unterschied',difference(l.a,l.b));
        if(question===2){data.quiz[nr]=Math.max(hits,data.quiz[nr]||0);store()}
        update();
        if(voice.checked)explain(true);
      }
      function next(){
        if(!valid()||!answered)return;
        silence();
        if(question===2){$('pop').close();return}
        ++question;answered=heard=false;text('unterschied','');update();play(null);
      }
      const test={play,answer,next,explain,compare};
      quiz=test;
      $('probeA').onclick=()=>play(0);$('probeB').onclick=()=>play(1);
      $('raetsel').onclick=()=>play(null);
      $('wahlA').onclick=()=>answer(0);$('wahlB').onclick=()=>answer(1);
      $('weitereFrage').onclick=next;
      $('pop').addEventListener('close',()=>{if(quiz===test){++run;quiz=null}},{once:true});
      update();
    }
    $('reiseQuiz').onclick=openQuiz;
    const extras=new Map([
      ['kick','kick'],['snare','snare'],['ganzer takt','full'],['ganzer beat','full'],['nächster schritt','forward'],['nächste übung','forward'],['nächste lektion','forward'],['vorherige übung','back'],['vorherige lektion','back'],
      ['bandprobe','band'],['band probe','band'],['bandprobe starten','band'],['mit band','band'],
      ['lösung','solution'],['lösung anhören','solution'],['vergleich','compare'],['vergleichen','compare'],
      ['hörtest','quiz'],['hörfrage','quiz'],['takt eins','one'],['takt 1','one'],['takt zwei','two'],['takt 2','two'],
      ['nächste frage','question'],['tipp','tip'],['spieltipp','tip'],['nachspielen','echo'],['erklärung','intro'],
      ['griffhand','left'],['zeig die griffhand','left'],['takt test','test'],['takttest','test'],['schliessen','close'],['schließen','close']
    ]);
    const help='Sag „Bandprobe“, „Unterricht“, „Mitspielen“, „Nachspielen“, „Pause“, „Weiter“, „Nochmal“, „Langsamer“, „Tipp“, „Nächste Übung“, „Hörtest“, „Lösung“, „Vergleichen“, „Toncheck“ oder „Mikro aus“.';
    const command=$('reiseSprache'),message=$('reiseMeldung');
    let previous='';
    function act(id){
      const {nr,active,action}=get();
      if((!active&&get().l.slug!=='drumming')||id==='off')return;
      if($('pop').open){
        if(id==='stop'||id==='close')$('pop').close();
        else if(quiz){
          if(id==='solution')quiz.explain();
          if(id==='compare')quiz.compare();
          if(id==='one'||id==='two')quiz.answer(id==='one'?0:1);
          if(id==='repeat'||id==='quiz')quiz.play(null);
          if(id==='resume'||id==='question')quiz.next();
        }
        return;
      }
      if($('library').open){if(id==='close'||id==='stop')$('library').close();return}
      if(id==='drum'||!active){
        if(!drill.command(id))message.textContent='Sag „Drumming“, „Kick“, „Snare“, „Ganzer Beat“, „Langsamer“, „Pause“, „Weiter“ oder „Mikro aus“.';
        return;
      }
      if(probe.command(id))return;
      const teaching=action==='teach';
      if(id==='forward'||id==='back'){
        const target=nr+(id==='forward'?1:-1);
        if(REISE[target])select(target);
      }else if(id==='pitch'||id==='monitor'){
        recognition.stop();
        $(get().l.solo?'soloLive':id==='pitch'?'tune':'liveClass').click();
      }else if(id==='intro')$('voice').click();
      else if(id==='quiz'){openQuiz();quiz.play(null)}
      else if(id==='slower'||id==='faster'||id==='normal')pace(id==='normal'?0:id==='slower'?-5:5);
      else if(id==='stop'){previous='';stop()}
      else if(id==='pause'){if(teaching)Unterricht.pause(true);else {previous=action;stop()}}
      else if(id==='repeat'&&teaching)$('againPart').click();
      else if(teaching&&(id==='prev'||id==='next'))$(id==='prev'?'prevPart':'nextPart').click();
      else if(id==='resume'||id==='lesson'||id==='repeat'||id==='restart'){
        if(teaching){if(id==='restart'){stop();Unterricht.cancel(true);$('teach').click()}else Unterricht.pause(false)}
        else if(id==='resume'&&['beat','check'].includes(previous)||id==='repeat'&&action==='beat')listen(get().mode);
        else if(!$('teach').disabled)$('teach').click();
        else message.textContent='Die Stimme lädt. Sag gleich noch einmal „Unterricht“.';
        previous='';
      }else if(id==='tip')$('tipListen').click();
      else if(id==='practice'||id==='echo'||id==='test')listen(id==='practice'?'demo':id);
      else if(id==='teacher'||id==='hand'||id==='left'){
        document.querySelector('[data-cam="'+({teacher:'lehrer',hand:'rechts',left:'links'})[id]+'"]').click();
      }else if(id==='help')message.textContent=help;
    }
    const recognition=SprachBefehl.create({extras,onCommand:act,onStatus(state,msg){
      const on=state==='listening'||state==='start';
      command.querySelector('span').textContent=on?'Mikro aus':'Sprachsteuerung';
      command.setAttribute('aria-pressed',String(on));
      message.textContent=state==='off'?'':state==='listening'?(get().active?'Sag „Drumming“, „Bandprobe“ oder „Hilfe“.':'Sag „Drumming“, „Snare“ oder „Ganzer Beat“.'):msg;
    }});
    command.onclick=()=>{
      if(recognition.active()){recognition.stop();return}
      if(!SprachBefehl.supported){message.textContent='Dieser Browser unterstützt keine Sprachbefehle. Nutze die Tasten oder versuche Chrome oder Safari.';return}
      prompt.hidden=!prompt.hidden;command.setAttribute('aria-expanded',String(!prompt.hidden));
    };
    $('reiseErlauben').onclick=()=>{
      prompt.hidden=true;command.setAttribute('aria-expanded','false');
      Sound.unlock().catch(()=>{message.textContent='Ton bitte per Taste starten.'});
      recognition.start();
    };
    return {progress,change,stopMic:recognition.stop};
  }
  return {gruppen,init};
})();
