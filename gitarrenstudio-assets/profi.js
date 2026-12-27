/* Die Tempoleiter wertet eine abgeschlossene Aufnahme oder Tastenrunde aus.
   Pro Lektion, Taktwahl und Eingabeart bleibt ein eigener Verlauf erhalten. */
window.Profi=(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const range=bar=>({a:'Takt 1',b:'Takt 2',ab:'Beide Takte'})[bar];
  const pulseHints={
    all:'Der Klick markiert alle vier Viertel.',
    back:'Du hörst nur die Zwei und die Vier. Zähle die Eins und die Drei selbst.',
    gap:'Ein Takt mit Klick, einer ohne. Schalte die Wiederholung ein und lande nach der Pause wieder auf der Eins.'
  };
  const validBpm=x=>Number.isInteger(x)&&x>=30&&x<=140;
  function read(data,i,bar,mode){
    const address=i+'-'+bar+'-'+mode;
    const src=data.tests?.[address];
    const log=Array.isArray(src)?src.filter(v=>v&&validBpm(v.bpm)&&Number.isInteger(v.score)&&
      v.score>=0&&v.score<=100&&Number.isFinite(v.at)&&typeof v.pair==='boolean').slice(-32):[];
    const high=data.highs?.[address];
    return {address,log,last:log.at(-1),best:validBpm(high)?high:0};
  }
  function position(index,steps,bar){
    const sub=steps/4, beat=1+Math.floor(index%steps/sub);
    const frac=(steps===12?['',' te',' le']:steps===16?['',' e',' und',' a']:['',' und'])[index%sub];
    return 'Takt '+(bar==='b'||index>=steps?2:1)+' · '+beat+frac;
  }
  function puls(data,bar){
    return !data.click?'off':data.pulse==='gap'&&bar!=='ab'?'all':data.pulse||'all';
  }
  function judge(data,i,bar,method,lesson,measurement){
    const {bpm,result,extra}=measurement;
    const total=result.length, correct=result.filter(n=>n.kind==='ok').length;
    const score=total?Math.round(100*correct/(total+extra.length)):0;
    const {address,log,last,best}=read(data,i,bar,method);
    const muster=measurement.puls||puls(data,bar);
    const clean=score===100;
    const pair=clean&&last?.score===100&&!last.pair&&last.bpm===bpm&&(last.puls||'all')===muster;
    const nextBpm=pair&&bpm<lesson.target?Math.min(lesson.target,bpm+4):bpm;
    const deltas=result.filter(n=>n.delta!==null).map(n=>n.delta).sort((a,b)=>a-b);
    const n=deltas.length;
    const median=n?Math.round(500*(deltas[Math.floor((n-1)/2)]+deltas[Math.floor(n/2)])):null;
    const pc=ProfiCoach.analyse({nr:i,bar,method,lesson,measurement:{...measurement,puls:muster},log,pair,nextBpm});
    const entry={at:Date.now(),bpm,score,pair:!!pair,median,puls:muster,pc};
    data.tests??={};data.highs??={};
    data.tests[address]=log.concat(entry).slice(-32);
    if(pair)data.highs[address]=Math.max(bpm,best);
    const problems=result.filter(r=>r.kind!=='ok');
    const worst=problems.find(r=>r.delta===null)||problems.sort((a,b)=>Math.abs(b.delta)-Math.abs(a.delta))[0];
    let message, weak=null;
    if(pair)message=nextBpm>bpm?'Zweimal fehlerfrei. Weiter mit '+nextBpm+' BPM.':
      'Ziel erreicht! Zweimal fehlerfrei bei '+bpm+' BPM.';
    else if(clean)message='Einmal fehlerfrei. Wiederhole den Durchgang bei '+bpm+' BPM.';
    else if(worst){
      weak=worst.index>=lesson.a.length||bar==='b'?'b':'a';
      const location=position(worst.index,lesson.a.length,bar);
      message=location+(worst.delta===null?' fehlt. Spiele diese Stelle einzeln.':
        ' war '+Math.round(1000*Math.abs(worst.delta))+' ms zu '+(worst.delta<0?'früh. Warte bis zum Puls.':'spät. Bereite die Hand früher vor.'));
    }else message='Zusätzliche Schläge. Lass die Punkte frei.';
    return {score,pair,correct,total,nextBpm,message,weak,median,pc};
  }
  function refresh(data,i,bar,lesson,bpm){
    const pad=read(data,i,bar,'pad'),mic=read(data,i,bar,'mic');
    const muster=puls(data,bar);
    const streak=x=>x.last?.bpm===bpm&&(x.last.puls||'all')===muster&&x.last.score===100?(x.last.pair?2:1):0;
    const display=x=>streak(x)+' / 2';
    const current=(pad.last?.at||0)>(mic.last?.at||0)?pad:mic;
    $('proStrip').querySelectorAll('.pips i').forEach((b,j)=>b.classList.toggle('on',j<streak(current)));
    $('proRange').textContent=range(bar);
    const last=ProfiCoach.zuletzt(data,i,bar),pc=last?.pc;
    const [ziel,aufgabe]=ProfiCoach.figuren[i];
    $('pcArt').textContent=pc?(last.method==='pad'?'Tasten':'Mikrofon')+' · '+last.bpm+' BPM · '+pc.fokus:'Dein Fokus · '+ProfiCoach.pulse[muster];
    $('pcTitel').textContent=pc?.titel||ziel;
    $('pcRat').textContent=pc?.tipp||(bar==='ab'?aufgabe:lesson.finger);
    $('pcBuehne').textContent='Bühnenprobe · '+lesson.target+' BPM';
    $('pcBuehne').setAttribute('aria-label','Beide Takte bei '+lesson.target+' BPM mit Klick auf zwei und vier üben');
    $('proPace').textContent=bpm+' → '+lesson.target+' BPM';
    $('proTip').textContent='Zwei fehlerfreie Durchgänge mit gleicher Methode und gleichem Klick. '+
      (bpm<lesson.target?'Dann geht es auf '+Math.min(lesson.target,bpm+4)+' BPM.':'Jetzt das Zieltempo halten.');
    $('proTest').lastElementChild.textContent=display(pad);
    $('proMic').lastElementChild.textContent=display(mic);
    $('pulseHint').textContent=data.click?pulseHints[muster]:'Der Klick ist aus. Wähle ein Muster zum Einschalten.';
    for(const b of document.querySelectorAll('[data-pulse]')){
      b.disabled=b.dataset.pulse==='gap'&&bar!=='ab';
      b.setAttribute('aria-pressed',String(b.dataset.pulse===muster));
    }
    document.querySelectorAll('[data-pro]').forEach((btn,j)=>{
      btn.setAttribute('aria-pressed',String(j===i));
      const achieved=Math.max(read(data,j,'ab','pad').best,read(data,j,'ab','mic').best)>=window.MEISTER[j].target;
      btn.classList.toggle('achieved',achieved);
      btn.setAttribute('aria-label',(j+1)+' · '+window.MEISTER[j].title+(achieved?' · Ziel erreicht':''));
    });
  }
  function stats(container,data,i,bar,lesson){
    function add(tag,parent,text,cls){
      const el=document.createElement(tag);if(cls)el.className=cls;
      if(text!==null)el.textContent=text;parent.append(el);return el;
    }
    const stamp=new Intl.DateTimeFormat('de-CH',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'});
    add('h3',container,lesson.title);
    add('p',container,'Ziel für beide Takte · '+lesson.target+' BPM');
    const summary=add('div',container,null,'proBest');
    for(const label of ['Besttempo','Tasten','Mikrofon'])add('b',summary,label);
    for(const section of ['a','b','ab']){
      add('span',summary,range(section));
      for(const method of ['pad','mic']){
        const value=read(data,i,section,method).best;
        const cell=add('span',summary,value?value+' BPM':'–');
        if(value>=lesson.target)cell.className='won';
      }
    }
    add('p',container,'Das Besttempo zählt nach zwei fehlerfreien Durchgängen bei gleichem Tempo und Klickmuster.','help');
    const rows=['pad','mic'].flatMap(method=>read(data,i,bar,method).log.map(v=>({...v,method})))
      .sort((a,b)=>b.at-a.at).slice(0,10);
    add('h3',container,range(bar)+' · Letzte Versuche','proHistoryTitle');
    if(!rows.length)add('p',container,'Noch kein Ergebnis. Wähle Tasten-Test oder Live-Timing.');
    for(const row of rows){
      const line=add('div',container,null,'proEntry');
      const time=Number.isFinite(new Date(row.at).getTime())?stamp.format(row.at):'';
      add('small',line,time+' · '+(row.method==='pad'?'Tasten':'Mikrofon')+' · '+(ProfiCoach.pulse[row.puls]||'–'));
      add('b',line,row.bpm+' BPM');
      add('strong',line,row.score+' %');
      const track=add('div',line,null,'proHistoryBar');
      add('i',track,null).style.width=row.score+'%';
      if(typeof row.pc?.titel==='string')add('small',line,row.pc.titel,'pcVerlauf');
      if(Number.isInteger(row.median))add('small',line,'Median '+(row.median>0?'+':'')+row.median+' ms');
    }
    if(rows.length)add('p',container,'Negative Werte bedeuten zu früh, positive zu spät. Der Median zeigt die typische Abweichung.','help');
  }
  return Object.freeze({read,judge,refresh,stats,pulseHints,puls});
})();
