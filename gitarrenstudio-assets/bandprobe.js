/* Die Bandprobe verwendet die Audiouhr und die Gesten des geführten Unterrichts. */
window.Bandprobe=(()=>{
  'use strict';
  const el=id=>document.getElementById(id);
  const packets=new Map();
  function voices(file,id){
    if(window.Reisestimme?.[id])return Promise.resolve();
    if(packets.has(file))return packets.get(file);
    const task=new Promise((resolve,reject)=>{
      const script=document.createElement('script');
      script.src='gitarrenstudio-assets/'+file;
      const done=()=>{
        script.remove();packets.delete(file);
        if(window.Reisestimme?.[id])resolve();
        else reject(new Error('Sprachpaket fehlt'));
      };
      script.onload=script.onerror=done;
      document.head.append(script);
    });
    packets.set(file,task);
    return task;
  }
  const tempoFor=(bpm,i)=>Math.max(30,Math.round(bpm*[.8,.8,.9,1][i]));
  function plan(lesson,nr,bpm){
    const pair=lesson.a+lesson.b;
    function part(clip,index,play,repeat,band,title){
      const text=Mitlesen[clip].map(line=>line[1]).join(' ');
      return {clip,text,bpm:tempoFor(bpm,index),pattern:pair,play,repeat,band,title};
    }
    return [
      part(300+nr*2,0,1,0,false,'Zuhören'),
      part(400+lesson.level,1,1,1,false,'Nachspielen'),
      part(406+lesson.level,2,2,0,true,'Mit der Band'),
      part(412,3,1,2,true,'Dein Auftritt')
    ];
  }
  const firstOpen=mask=>[0,1,2,3].find(i=>!(mask&(1<<i)))??0;
  function init({get,stop,select,run,save,pace}){
    const button=el('bandStart'),hint=el('bandHint'),result=el('bandResult'),notice=el('bandNotice');
    let generation=0,state='',part=0;
    function update(){
      const {active,nr,bpm,data}=get();
      if(!active||state==='load')return;
      const mask=data.proben[nr]?.mask||0;
      const start=firstOpen(mask),speed=tempoFor(bpm,start);
      const count=data.proben[nr]?.count||0;
      const tempo=speed===bpm?bpm+' BPM':speed+' → '+bpm+' BPM';
      hint.textContent=(mask?'Ab Teil '+(start+1):count?count+'× geprobt':'4 Teile')+' · '+tempo;
      el('bandTitle').textContent=mask?'Bandprobe fortsetzen':'Bandprobe';
    }
    function cancel(){
      ++generation;
      state='';
      result.hidden=true;button.hidden=false;
      notice.textContent='';
      button.removeAttribute('aria-busy');
      update();
    }
    function finish(){
      const {data,nr}=get();
      const item=data.proben[nr];
      stop();
      if(!item||item.mask!==15){
        notice.textContent='Teile übersprungen. Du kannst beim ersten offenen Teil fortsetzen.';
        return;
      }
      item.mask=0;item.count++;
      if(!data.done.includes(nr))data.done.push(nr);
      save();update();
      state='end';
      const last=nr===REISE.length-1;
      result.hidden=false;button.hidden=true;
      el('bandNext').hidden=last;
      el('bandEasier').disabled=get().bpm<=30;
      el('bandSummary').textContent='4 Teile gespielt · '+get().bpm+' BPM';
      const id=generation;
      const done=()=>{if(id===generation)Handbild.stop()};
      Handbild.prepare(true,false,false,true);
      Sound.voice(last?414:413,done,(voice,t)=>{if(id===generation)Handbild.speak(voice,t)}).catch(done);
    }
    async function start(at){
      if(!get().active)return;
      stop();
      const {nr,l,bpm,data}=get(),id=generation;
      const valid=()=>id===generation&&get().active&&nr===get().nr;
      const record=data.proben[nr]??={count:0,mask:0};
      const begin=at??firstOpen(record.mask);
      state='load';
      button.setAttribute('aria-busy','true');
      hint.textContent='Lädt … · Abbrechen';
      try{
        await Promise.all([Sound.unlock(),voices('bandstimme.js?v=6d45f8807f',400),voices(Reisedateien[l.level],300+nr*2)]);
        if(!valid())return;
        button.removeAttribute('aria-busy');
        state='play';
        run({
          parts:plan(l,nr,bpm),band:true,at:begin,
          onPart:index=>{part=index},
          played:index=>{
            // Nachträglich nachgeholte Teile behalten die Schlussrunde als letztes Ziel.
            record.mask|=1<<index;
            if(index!==3&&record.mask===15)record.mask=7;
            if(record.mask!==15)save();
          },
          end:finish,
          fail:()=>{if(valid()){stop();notice.textContent='Ton fehlt. Starte die Probe noch einmal.'}}
        });
      }catch(_){
        if(valid()){stop();notice.textContent='Die Band konnte nicht starten. Bitte versuche es erneut.'}
      }
    }
    function move(delta){
      const target=get().nr+delta;
      if(!REISE[target])return;
      select(target);
      start();
    }
    function command(id){
      if(id==='band'||id==='coach'){if(!state||state==='end')start();return true}
      if(!state)return false;
      if(id==='forward'||id==='back'||(state==='end'&&id==='resume')){move(id==='back'?-1:1);return true}
      if(['faster','slower','normal'].includes(id)){
        const at=state==='play'?part:undefined;
        pace(id==='normal'?0:id==='slower'?-5:5);
        start(at);return true;
      }
      if(id==='restart'||state==='end'&&id==='repeat'){start(0);return true}
      if(id==='stop'||state==='load'&&id==='pause'){stop();return true}
      return false;
    }
    button.onclick=()=>state==='load'?stop():start();
    el('bandAgain').onclick=()=>start(0);
    el('bandNext').onclick=()=>move(1);
    el('bandEasier').onclick=()=>command('slower');
    el('bandClose').onclick=()=>stop();
    return {update,command,cancel,start};
  }
  return {voices,plan,init};
})();
