/* Daniel spielt eine kurze Stelle vor. Nur gemessene Einsätze zählen als Treffer. */
window.Einzelstunde=(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const speichern=window.Schueler?.key('aban.einzelstunde.v1')||'aban.einzelstunde.v1';
  function lesen(){
    try{
      const daten=JSON.parse(localStorage.getItem(speichern)||'{}');
      return daten && typeof daten==='object' && !Array.isArray(daten)?daten:{};
    }catch{return {}}
  }
  const verlauf=lesen();
  function sichern(id,neu){
    verlauf[id]={...verlauf[id],...neu};
    try{localStorage.setItem(speichern,JSON.stringify(verlauf))}catch{}
  }
  function geschafft({kurs,nr,bar}){
    document.dispatchEvent(new CustomEvent('atelier:geschafft',{detail:{kurs,nr,bar}}));
  }
  const stellen=['Eins','Zwei','Drei','Vier'];
  const griff={E:'Em',A:'Am',D:'D'};
  const bewegung={
    K:'Lass den Ballen ganz nah an der Decke schweben.',
    T:'Halte Zeige- und Mittelfinger locker über dem Schlagbrett.',
    g:'Berühre das Schlagbrett leise mit den Kuppen.',
    S:'Leg den Daumen dicht an die tiefe E-Saite.',
    N:'Setz beide Fingerkuppen gleichzeitig auf.',
    X:'Leg die Kuppe schon vor dem Zug an die Saite.'
  };
  function ort(i,n,bar){
    const teil=n/4,schlag=Math.floor(i%n/teil);
    const plus=({2:['',' und'],3:['',' tri',' o'],4:['',' e',' und',' a']})[teil]?.[i%teil]||'';
    return 'Takt '+(bar==='b'?2:1+Math.floor(i/n))+' · '+stellen[schlag]+plus;
  }
  function daten(s){
    const d=verlauf[s.id];
    return d&&(!d.pattern||d.pattern===s.pattern)?d:{};
  }
  // Die Übungsreise, Gitarren- und Percussionkurse können dieselben
  // Schlagfolgen haben. Nur Empfehlungen aus dem gewählten Kurs liefern.
  function fokus(kurs){
    let beste=null;
    for(const [id,d] of Object.entries(verlauf)){
      const [pfad,nr,bar]=id.split('-'),m=d?.messung;
      if(pfad!==kurs||!/^\d+$/.test(nr)||!['a','b','ab'].includes(bar)||d.bestaetigt||
         !m||!(m.anzahl>=2)||!m.grund||!Number.isFinite(m.tempo))continue;
      const lektionen=({gitarre:window.KURS,perc:window.PERCUSSION,pro:window.MEISTER,reise:window.REISE})[kurs];
      if(lektionen){
        const l=lektionen[nr];
        if(!l||d.pattern!==(bar==='ab'?l.a+l.b:l[bar]))continue;
      }
      if(!beste||m.anzahl>beste.m.anzahl||m.anzahl===beste.m.anzahl&&m.at>beste.m.at)beste={nr:+nr,bar,m};
    }
    if(!beste)return null;
    const {nr,bar,m}=beste;
    return {nr,bar,tempo:m.tempo,grund:m.grund};
  }
  function auswerten(s,m,name){
    if(!m||m.pattern!==s.pattern||m.steps!==s.steps||!Array.isArray(m.result)||
       m.total!==m.result.length||!m.total||!Number.isFinite(m.bpm)||m.bpm<30||m.bpm>140)return;
    const getroffen=m.result.filter(x=>Number.isFinite(x.delta));
    if(getroffen.length<Math.min(m.total,Math.max(2,Math.ceil(m.total*.4)))||
       m.extra>Math.max(1,getroffen.length*.5))return;
    // Ein konstanter Versatz aller Schläge kann vom Gerät kommen.
    // Wie beim Live-Lehrer daraus keine individuelle Schwäche ableiten.
    const abstand=getroffen.map(x=>x.delta);
    if(abstand.length>=3&&abstand.length===m.total&&!m.extra&&
       ['early','late'].some(k=>getroffen.every(x=>x.kind===k))&&
       Math.max(...abstand)-Math.min(...abstand)<.048)return;
    const fehler=[],griffe=[];
    for(const {index,kind,delta} of m.result){
      const k=s.pattern[index];
      if(!Number.isInteger(index)||!k||k==='.'||!['ok','early','late','miss'].includes(kind))return;
      if(kind!=='ok')fehler.push({index,kind,ms:delta==null?null:Math.round(1000*delta)});
      const ton=m.klang?.[index];
      if(!griff[k]||delta==null||!ton||ton.kurz||ton.soll!==griff[k]||!ton.ist||ton.ist==='?')continue;
      griffe.push({index,soll:ton.soll,ist:ton.ist});
      if(ton.soll!==ton.ist)fehler.push({index,kind:'griff',ist:ton.ist});
    }
    const alt=daten(s),liste=Array.isArray(alt.liste)?alt.liste.slice(-4):[];
    const {bpm,hits,total,extra}=m,puls=m.puls||'all',ohne=!!m.ohne;
    const sauber=hits===total&&!extra&&!fehler.length&&griffe.length===(s.pattern.match(/[EAD]/g)||[]).length;
    const vor=liste.at(-1);
    const paar=sauber&&vor?.sauber&&!vor.paar&&vor.bpm===bpm&&vor.puls===puls&&vor.ohne===ohne;
    const at=Date.now();
    liste.push({at,bpm,puls,ohne,hits,total,extra,fehler,griffe,sauber,paar:!!paar});
    const messung={at,bpm,hits,total,extra,focus:null,sauber,paar:!!paar,
      griffe:griffe.length,richtig:griffe.filter(x=>x.ist===x.soll).length};
    // Nur ein noch vorhandenes Problem vorschlagen. Richtungswechsel
    // und unterschiedliche gehörte Akkorde sind keine Wiederholungen.
    let beste=null;
    for(const x of fehler){
      const anzahl=liste.filter(r=>r.fehler?.some(f=>f.index===x.index&&f.kind===x.kind&&f.ist===x.ist)).length;
      const gewicht=anzahl*10+(x.kind==='griff'?3:x.kind==='miss'?2:Math.abs(x.ms)/1000);
      if(!beste||gewicht>beste.gewicht)beste={...x,anzahl,gewicht};
    }
    if(beste){
      const {index,kind,anzahl,ms,ist}=beste,k=s.pattern[index],wo=ort(index,s.steps,s.bar);
      const grund=wo+' · '+(griff[k]||name(k));
      const richtung=kind==='early'?'früh':'spät';
      const beweg=bewegung[k]||'Bereite den Griff schon einen Schlag vorher vor.';
      const tip=kind==='griff'?'Klang nach '+ist+'. '+(window.AkkordOhr?.tipp(griff[k],ist,1,s.pro)||'Spiel die Saiten einzeln und dann zusammen.'):
        kind==='miss'?'Kein Treffer. Zähle laut mit. '+beweg:
        Math.abs(ms)+' ms '+richtung+'. '+(kind==='early'?'Warte die vorherige Zählzeit vollständig ab.':beweg);
      const versuche=kind==='griff'?liste.filter(r=>r.griffe?.some(x=>x.index===index)).length:liste.length;
      Object.assign(messung,{focus:index,grund,tip,kind,anzahl,versuche,
        tempo:Math.max(30,Math.round(bpm*(anzahl>=2 ? .8 : .85)))});
    }
    sichern(s.id,{pattern:s.pattern,liste,messung,bestaetigt:false});
    if(sauber)geschafft(s);
  }
  // Einen Schlag Anlauf und die Landung danach erhalten. Bei einem
  // Griffwechsel den letzten Akkord einbeziehen, auch über den Taktstrich.
  function ausschnitt(s,m){
    const i=m.focus,viertel=s.steps/4,schlag=i-i%viertel;
    let start=Math.max(0,schlag-viertel);
    if(m.kind==='griff'){
      const davor=s.pattern.slice(0,i).search(/[EAD][^EAD]*$/);
      if(davor!==-1)start=Math.min(start,davor);
    }
    const ende=Math.min(s.pattern.length,schlag+2*viertel);
    const von=Math.floor(start/s.steps)*s.steps,bis=Math.ceil(ende/s.steps)*s.steps;
    return Array.from(s.pattern.slice(von,bis),(k,j)=>j+von<start||j+von>=ende?'.':k).join('');
  }
  function init(api){
    const btn=$('einzel'),box=$('privat'),status=$('privatStand'),rat=$('privatRat');
    let lauf=null;
    const taste=cmd=>box.querySelector('[data-einz="'+cmd+'"]');
    function stand(){
      const s=api.get();
      return {...s,id:s.kurs+'-'+s.nr+'-'+s.bar};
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
      const {s,takt,tempo,stelle}=lauf;
      const {messung:m}=daten(s);
      const breit=s.pattern.length>s.steps;
      const weiter=takt===-1&&tempo>=s.bpm;
      const wo=takt===-1?(breit?'Beide Takte':s.bar==='b'?'Takt 2':'Takt 1'):'Takt '+(takt+1);
      status.textContent=(stelle?'Übergang':wo)+' · '+tempo+' BPM';
      const fokus=m?.focus!=null&&s.pattern[m.focus]&&s.pattern[m.focus]!=='.';
      let hinweis=s.l.focus||s.l.tip||s.l.finger||s.l.aim;
      if(fokus){
        const grund=m.grund||ort(m.focus,s.steps,s.bar)+' · '+api.name(s.pattern[m.focus]);
        hinweis=grund+' · '+(m.anzahl>=2?m.anzahl+' von '+m.versuche+' Runden. ':'')+m.tip;
      }else if(m?.paar)hinweis=tempo>m.bpm?'Halte den Puls auch im neuen Tempo.':'Zweimal sauber gespielt. Halte den Puls auch in den Pausen.';
      else if(m?.sauber)hinweis='Das sitzt. Schaffst du die gleiche Runde noch einmal?';
      rat.textContent=hinweis||'Blieb dein Puls auch in den Pausen gleichmässig?';
      $('privatMessung').textContent=m?'Letzter Test · '+m.hits+'/'+m.total+' im Takt'+
        (m.extra?' · '+m.extra+' zusätzlich':'')+(m.griffe?' · '+m.richtig+'/'+m.griffe+' Akkorde':'')+
        ' · '+m.bpm+' BPM':'Ohne Mikrofon · Wie lief es?';
      taste('fokus').hidden=!fokus;
      if(fokus)taste('fokus').textContent='Stelle üben · '+(m.tempo||tempo)+' BPM';
      taste('weiter').textContent=stelle?'Ganzer Takt':weiter?'Passt · nächste Lektion':
        breit&&takt===0?'Passt · Takt 2':breit&&takt===1?'Passt · beide Takte':'Passt · Zieltempo';
      taste('langsam').textContent=tempo<=30?'Mit Tipp':'Zu schwer · langsamer';
      const plus=Math.min(s.maxBpm||140,tempo+4);
      taste('leicht').hidden=plus<=tempo||!!m&&(!m.paar||s.pro||m.bpm!==tempo);
      taste('leicht').textContent=(m?'Schneller':'Leicht')+' · '+plus+' BPM';
      taste('live').textContent=s.l.solo?'Melodie prüfen':breit&&takt>=0?'Beide Takte prüfen':'Timing prüfen';
      taste('detail').hidden=$('magnify').disabled;
      taste('detail').textContent=s.l.solo||m?.kind==='griff'?'Griff zeigen':'Zeitlupe';
      box.hidden=false;
      btn.lastElementChild.textContent='Schliessen';
      btn.querySelector('use').setAttribute('href','#close');
      box.scrollIntoView({block:'nearest'});
    }
    function unterrichten(s,takt,tempo,tipp=false,stelle=null){
      if(s.pattern.length<=s.steps)takt=-1;
      const ziel=takt<0?s.pattern:s.pattern.slice(takt*s.steps,(takt+1)*s.steps);
      if(!/[^.]/.test(ziel))takt=-1;
      api.stop();
      lauf={s,takt,tempo,stelle};
      btn.setAttribute('aria-expanded','true');
      btn.lastElementChild.textContent='Stopp';
      btn.querySelector('use').setAttribute('href','#stop');
      $('unterricht').classList.add('privatAktiv');
      const tippBereit=tipp&&s.tipText&&!$('tipListen').disabled;
      const clip=tippBereit?s.tip:s.voice;
      const zeige=stelle?ausschnitt(s,stelle):takt<0?s.pattern:ziel;
      const row={pattern:zeige,play:1,repeat:stelle?.anzahl>=2?2:1,bpm:tempo,
        zweiterTakt:zeige.length===s.steps&&(takt===1||s.bar==='b'),
        title:(stelle?stelle.grund:takt>=0?'Takt '+(takt+1):'Mit Daniel')+' · '+tempo+' BPM',
        text:tippBereit?s.tipText:s.l.speech,clip};
      if(stelle||tipp&&!tippBereit){
        row.clip=160;
        row.text=stelle?stelle.tip:'Jetzt spielen wir zusammen. Danach spielst du allein weiter.';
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
      const s=stand(),v=daten(s),m=v.messung;
      // Im Profi-Kurs verwaltet die eigene Tempoleiter den nächsten Schritt.
      if(m?.paar&&!s.pro&&!v.bestaetigt&&m.bpm===s.bpm&&s.bpm<(s.maxBpm||140)){
        const tempo=Math.min(s.maxBpm||140,s.bpm+4);
        api.setTempo?.(tempo);
        unterrichten({...s,bpm:tempo},-1,tempo,true);
        return;
      }
      const schwierig=!v.bestaetigt&&m?.focus!=null&&s.pattern[m.focus]&&s.pattern[m.focus]!=='.';
      const takt=schwierig?Math.floor(m.focus/s.steps):[0,1,-1].includes(v.takt)?v.takt:0;
      const tempo=Math.min(s.bpm,Math.max(30,schwierig?(m.tempo||Math.round(m.bpm*.85)):
        Number.isInteger(v.tempo)?v.tempo:Math.round(s.bpm*(s.pro ? .9 : .8))));
      unterrichten(s,takt,tempo,!!schwierig,schwierig&&m.anzahl>=2?m:null);
    };
    box.addEventListener('click',e=>{
      const cmd=e.target.closest('[data-einz]')?.dataset.einz;
      if(!cmd||!lauf)return;
      const {s,takt,tempo,stelle}=lauf;
      if(s.id!==stand().id){schliessen();return}
      const m=daten(s).messung;
      if(cmd==='live'){
        const pending=lauf,vorher=api.get().bpm;
        if(!s.l.solo)api.setTempo?.(tempo);
        $(s.l.solo?'soloLive':'liveClass').click();
        if($('pop').open)$('pop').addEventListener('close',()=>{
          if(lauf||stand().id!==s.id||$('pop').open||api.get().action)return;
          // Bis zur nächsten Stufe der Tempoleiter gilt das Übetempo
          // nur für die Korrektur. Eine neue Stufe auch beim Wiederholen halten.
          const jetzt=api.get().bpm;
          if(!s.l.solo&&jetzt===tempo)api.setTempo?.(vorher);
          else if(s.pro&&jetzt!==tempo){
            pending.tempo=jetzt;
            pending.s={...s,bpm:jetzt};
            sichern(s.id,{tempo:jetzt});
          }
          lauf=pending;
          btn.setAttribute('aria-expanded','true');
          frage();
        },{once:true});
        return;
      }
      if(cmd==='detail'){
        const start=takt===1?s.steps:0;
        const i=m?.focus!=null?m.focus:start+s.pattern.slice(start).search(/[^.]/);
        api.detail(i,btn,true,false,m?.kind==='griff');
        return;
      }
      if(cmd==='fokus'&&m?.focus!=null)return unterrichten(s,Math.floor(m.focus/s.steps),m.tempo||tempo,true,m);
      if(cmd==='langsam')return unterrichten(s,takt,Math.max(30,tempo-8),true,stelle);
      if(cmd==='nochmal')return unterrichten(s,takt,tempo,true,stelle);
      if(cmd==='leicht'){
        const neu=Math.min(s.maxBpm||140,tempo+4);
        api.setTempo?.(neu);
        unterrichten({...s,bpm:Math.max(s.bpm,neu)},takt,neu,true);
      }
      if(cmd==='weiter'){
        if(stelle)return unterrichten(s,takt,tempo,true);
        if(takt===-1&&tempo>=s.bpm){
          sichern(s.id,{bestaetigt:true});
          geschafft(s);
          schliessen();$('nextLesson').click();
          return;
        }
        const naechster=takt===0&&s.pattern.length>s.steps?1:-1;
        if(naechster===-1&&!s.pro)api.setTempo?.(s.bpm);
        unterrichten(s,naechster,naechster===1?tempo:s.bpm,true);
      }
    });
    document.addEventListener('atelier:treffer',e=>auswerten(stand(),e.detail,api.name));
    return {schliessen};
  }
  return {init,fokus};
})();
