/* Daniel spielt eine kurze Stelle vor. Nur gemessene Einsätze zählen als Treffer. */
window.Einzelstunde=(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const speichern='aban.einzelstunde.v1';
  function lesen(){
    try{
      const daten=JSON.parse(localStorage.getItem(speichern)||'{}');
      return daten && typeof daten==='object' && !Array.isArray(daten)?daten:{};
    }catch{return {}}
  }
  const verlauf=lesen();
  const stellen=['Eins','Zwei','Drei','Vier'];
  function ort(i,n){
    const teil=n/4,schlag=Math.floor(i% n/teil);
    const plus=({2:['',' und'],3:['',' tri',' o'],4:['',' e',' und',' a']})[teil]?.[i%teil]||'';
    return 'Takt '+(1+Math.floor(i/n))+' · '+stellen[schlag]+plus;
  }
  function init(api){
    const btn=$('einzel'),box=$('privat'),status=$('privatStand'),rat=$('privatRat');
    let lauf=null;
    const taste=cmd=>box.querySelector('[data-einz="'+cmd+'"]');
    function stand(){
      const s=api.get();
      return {...s,id:s.kurs+'-'+s.nr+'-'+s.bar};
    }
    function sichern(id,neu){
      verlauf[id]={...verlauf[id],...neu};
      try{localStorage.setItem(speichern,JSON.stringify(verlauf))}catch{}
    }
    function schliessen(){
      lauf=null;
      box.hidden=true;
      btn.setAttribute('aria-expanded','false');
      btn.lastElementChild.textContent='Einzelstunde';
      btn.querySelector('use').setAttribute('href','#play');
      $('unterricht').classList.remove('privatAktiv');
    }
    function frage(){
      if(!lauf)return;
      const {s,takt,tempo}=lauf;
      const werk=verlauf[s.id]||{};
      const messung=werk.messung;
      const breit=s.pattern.length>s.steps;
      const naechster=breit&&takt===0?1:-1;
      const weiter=takt===-1&&tempo>=s.bpm;
      const wo=takt===-1?(breit?'Beide Takte':s.bar==='b'?'Takt 2':'Takt 1'):'Takt '+(takt+1);
      status.textContent=wo+' · '+tempo+' BPM';
      let hinweis=s.l.focus||s.l.tip||s.l.finger||s.l.aim;
      if(messung && messung.focus!=null){
        hinweis=ort(messung.focus,s.steps)+' · '+api.name(s.pattern[messung.focus])+'. '+messung.tip;
      }
      rat.textContent=hinweis||'Blieb dein Puls auch in den Pausen gleichmässig?';
      $('privatMessung').textContent=messung?'Letzter Timing-Test · '+messung.hits+' von '+messung.total+' im Takt'+
        (messung.extra?' · '+messung.extra+' zusätzlich':'')+' bei '+messung.bpm+' BPM':'Ohne Mikrofon · Wie lief es?';
      taste('weiter').textContent=weiter?'Nächste Lektion':naechster===1?'Weiter mit Takt 2':takt>=0&&breit?'Beide Takte':'Zum Zieltempo';
      taste('langsam').textContent=tempo<=30?'Noch einmal':'Langsamer';
      taste('live').textContent=s.l.solo?'Melodie prüfen':'Timing prüfen';
      taste('detail').hidden=$('magnify').disabled;
      taste('detail').textContent=s.l.solo?'Griff zeigen':'Zeitlupe';
      box.hidden=false;
      btn.lastElementChild.textContent='Schliessen';
      btn.querySelector('use').setAttribute('href','#close');
      box.scrollIntoView({block:'nearest'});
    }
    function unterrichten(s,takt,tempo,tipp=false){
      const breit=s.pattern.length>s.steps;
      if(!breit)takt=-1;
      const ziel=takt<0?s.pattern:s.pattern.slice(takt*s.steps,(takt+1)*s.steps);
      if(!/[^.]/.test(ziel))takt=-1;
      api.stop();
      lauf={s,takt,tempo};
      btn.setAttribute('aria-expanded','true');
      btn.lastElementChild.textContent='Stopp';
      btn.querySelector('use').setAttribute('href','#stop');
      $('unterricht').classList.add('privatAktiv');
      const tippBereit=tipp&&s.tipText&&!$('tipListen').disabled;
      const clip=tippBereit?s.tip:s.voice;
      const zeige=takt<0?s.pattern:ziel;
      const row={pattern:zeige,play:1,repeat:1,bpm:tempo,
        title:(takt>=0?'Takt '+(takt+1):'Mit Daniel')+' · '+tempo+' BPM',
        text:tippBereit?s.tipText:s.l.speech,clip};
      if(tipp&&!tippBereit){
        row.clip=160;
        row.text='Jetzt spielen wir zusammen. Danach spielst du allein weiter.';
        row.stumm=!Unterricht.clip(160);
      }else row.stumm=$('voice').disabled;
      const aktiv=lauf;
      api.play(row,()=>{
        if(lauf!==aktiv)return;
        api.stop();
        lauf=aktiv;
        btn.setAttribute('aria-expanded','true');
        sichern(s.id,{takt,tempo});
        frage();
      });
    }
    btn.onclick=()=>{
      if(lauf){api.stop();schliessen();return}
      const s=stand(),v=verlauf[s.id]||{},alt=v.messung;
      const schwach=alt && alt.focus!=null;
      const takt=schwach?Math.floor(alt.focus/s.steps):[0,1,-1].includes(v.takt)?v.takt:0;
      const tempo=Math.min(s.bpm,Math.max(30,schwach?Math.round(alt.bpm*.85):
        Number.isInteger(v.tempo)?v.tempo:Math.round(s.bpm*(s.pro ? .9 : .8))));
      unterrichten(s,takt,tempo,!!schwach);
    };
    box.addEventListener('click',e=>{
      const cmd=e.target.closest('[data-einz]')?.dataset.einz;
      if(!cmd||!lauf)return;
      const {s,takt,tempo}=lauf;
      if(s.id!==stand().id){schliessen();return}
      if(cmd==='live'){
        const pending=lauf;
        $(s.l.solo?'soloLive':'liveClass').click();
        if($('pop').open)$('pop').addEventListener('close',()=>{
          if(lauf||stand().id!==s.id||$('pop').open||api.get().action)return;
          lauf=pending;
          btn.setAttribute('aria-expanded','true');
          frage();
        },{once:true});
        return;
      }
      if(cmd==='detail'){
        const start=takt===1?s.steps:0;
        const fokus=verlauf[s.id]?.messung?.focus;
        const i=fokus!=null?fokus:start+s.pattern.slice(start).search(/[^.]/);
        api.detail(i,btn,true);
        return;
      }
      if(cmd==='langsam')return unterrichten(s,takt,Math.max(30,tempo-8),true);
      if(cmd==='nochmal')return unterrichten(s,takt,tempo,true);
      if(cmd==='weiter'){
        if(takt===-1&&tempo>=s.bpm){
          schliessen();$('nextLesson').click();
          return;
        }
        const naechster=takt===0&&s.pattern.length>s.steps?1:-1;
        unterrichten(s,naechster,naechster===1?tempo:s.bpm,true);
      }
    });
    document.addEventListener('atelier:treffer',e=>{
      const s=stand(),m=e.detail;
      if(!m||s.pattern!==m.pattern||!m.total||m.matched<1)return;
      const focus=Number.isInteger(m.focusIndex)&&m.focusIndex>=0&&m.focusIndex<s.pattern.length&&
        s.pattern[m.focusIndex]!=='.'&&m.hits<m.total?m.focusIndex:null;
      const delta=m.result?.find(x=>x.index===focus)?.delta;
      const tip=delta==null?'Sprich die Zählzeit mit und setz genau dort ein.':
        delta<0?'Lass dem Schlag davor mehr Zeit.':'Bring die Hand schon kurz vorher in Position.';
      sichern(s.id,{messung:{focus,hits:m.hits,total:m.total,extra:m.extra,bpm:m.bpm,tip}});
    });
    return {schliessen};
  }
  return {init};
})();
