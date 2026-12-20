/* Die Hände folgen der Wiedergabeuhr, unabhängig von der Bildrate. */
window.Handbild=(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const canvas=$('nah'),photo=$('photo'),perspective=$('view');
  let speech=null,scene=null, view='bild', raf=0, line=null, current='', still=null, forced=false;
  function refresh(){
    photo.classList.toggle('hand',view!=='bild');
    canvas.hidden=view==='bild';
    $('camBtns').hidden=canvas.hidden;
    $('nowPlaying').hidden=canvas.hidden;
    perspective.lastElementChild.textContent=canvas.hidden?'3D-Lehrer':'Übersicht';
    perspective.setAttribute('aria-pressed',String(!canvas.hidden));
    for (const btn of document.querySelectorAll('[data-cam]')) btn.setAttribute('aria-pressed',String(btn.dataset.cam===view));
  }
  function disable(){
    cancelAnimationFrame(raf);raf=0;
    if(scene){try{scene.dispose()}catch(_){}scene=null}
    view='bild';refresh();forced=true;
    $('status').textContent='3D fehlt · Ton & Tabs aktiv';
  }
  function show(next,byUser=false){
    if(byUser)forced=next==='bild';
    if(next!=='bild'&&(!window.Links||!window.Nah||!window.Rechts)){
      if(byUser)$('status').textContent='3D lädt noch …';
      return;
    }
    view=next;
    refresh();
    if(next==='bild'){cancelAnimationFrame(raf);raf=0;return}
    try{
      if(!scene)scene=Nah.create(canvas);
      paint();
    }catch(e){disable()}
  }
  const chord=s=>s==='E'||s==='D'||s==='A';
  function locate(time,items){
    let before=null,after=null,grip=null,change=null;
    for(const hit of items){
      if(hit.t<=time){
        before=hit;if(hit.arm)grip=hit;
      }else{
        if(!after)after=hit;
        if(hit.arm){change=hit;break}
      }
    }
    const from=grip?grip.arm:change?change.arm:'R';
    const to=change?change.arm:from;
    const duration=change&&grip?Math.max(.045,Math.min(.24,(change.t-grip.t)*.60)):.19;
    let mix=from===to?1:Math.max(0,1-(change.t-time)/duration);
    return {before:before&&before.c,after:after&&after.c,since:before?time-before.t:10,
      until:after?after.t-time:10,from,to,mix};
  }
  function data(pattern,dt,reps){
    const items=[];
    const len=pattern.length;
    for(let r=(reps===Infinity?-1:0);r<(reps===Infinity?2:reps);r++){
      for(let i=0;i<len;i++){
        const c=pattern[i];
        const note=SAITE[c];
        if(c!=='.')items.push({t:dt*(r*len+i),c:note?.pose||c,arm:note?.pose||(chord(c)?c:(c==='S'||c==='X')?'R':'')});
      }
    }
    return items;
  }
  function paint(){
    cancelAnimationFrame(raf);raf=0;
    if(view==='bild'||!scene)return;
    const p=line||still;
    if(!p)return;
    const elapsed=(speech||line)?(line?.now||Sound.audible)()-(speech||line).start:0;
    let t=line?elapsed:0;
    if(p.loop&&t>=p.period)t%=p.period;
    // Beim ersten Durchgang gibt es noch keinen Schlag aus der letzten Runde.
    const items=p.loop&&elapsed<p.period?p.first:p.items;
    let hit=locate(t,items);
    if(hit.until<.008&&hit.after)hit=locate(t+hit.until+.0000001,items);
    if(hit.since<.009)hit.since=0;
    try{
      // Auch beim Einzählen dem tatsächlich gespielten Ausschnitt folgen.
      let voice=speech?.id, stamp=elapsed;
      if(line?.numbers&&elapsed<0){
        const phase=4+elapsed*p.speed;
        const word=line.numbers[Math.floor(phase)];
        if(word){
          voice=word.id;
          stamp=word.offset+(phase%1)*word.rate/p.speed;
        }
      }
      const talking=voice!==undefined;
      const right=talking?Rechts.pose(null,null,10,10,1):Rechts.pose(hit.before,hit.after,hit.since,hit.until,p.speed);
      const left=Links.pose(hit.from,hit.to,hit.mix);
      const custom=talking&&window.Unterricht?.clip(voice);
      const curves=voice>=141?window.Drumminglippen:voice>=133?window.Snaplippen:voice>=81?window.Perclippen:window.Lippen;
      const face=custom ? Lehrerlippen.pose(custom.lip,stamp) : talking&&curves ? curves.pose(voice,stamp) : {jaw:0,wide:0,round:0,closed:0};
      // Der Einzähler beginnt vier Viertel vor dem Musikstart. Beide
      // verwenden die Audiouhr, auch bei ausgelassenen Bildschirmbildern.
      const count=!!(talking&&line&&elapsed<0);
      const time=Math.max(0,count?4/p.speed+elapsed:elapsed);
      const phrase=count?0:talking?voice:0;
      // Bei den älteren Spuren ohne eigenen Akzent den Kopf an einer
      // breiteren Silbenhüllkurve führen. Lippen bleiben bildgenau.
      let stress=face.accent;
      if(talking&&curves&&!custom&&stress==null){
        const near=dt=>curves.pose(voice,Math.max(0,stamp+dt)).jaw||0;
        stress=Math.min(1,.26*near(-.12)+.39*near(-.06)+.47*face.jaw+.39*near(.06)+.26*near(.12));
      }
      const beat=line?time*p.speed:0;
      const moment=Math.exp(-Math.max(0,hit.since)*12);
      const accent=talking ? Math.min(1,face.jaw*.6+face.wide*.2) :
        line&&hit.before ? moment*(hit.before==='g' ? .22 : beat%1<.12 ? 1 : .52) : 0;
      const snapLesson=current.includes('X');
      const snap=snapLesson&&!talking&&Rechts.snap ? Rechts.snap(hit.before,hit.after,hit.since,hit.until,p.speed) : null;
      scene.draw(view,right,left,{time,beat,phrase,stress,snap,snapLesson,talk:talking,solo:!!line&&/[0-6]/.test(current),accent,...face});
    }catch(e){disable();return}
    if(line||speech)raf=requestAnimationFrame(paint);
  }
  function reset(pattern,bpm,steps){
    current=pattern;
    const dt=240/bpm/steps,items=data(pattern,dt,1);
    if(!items.length)return;
    const offset=items[0].t;
    for(const e of items)e.t-=offset;
    still={items,speed:bpm/60,dt};
    paint();
  }
  function run(pattern,bpm,clock,repeat){
    const {start,interval}=clock;
    line={start,now:clock.now,numbers:clock.numbers,speed:bpm/60,items:data(pattern,interval,repeat),
      first:data(pattern,interval,2),period:interval*pattern.length,loop:repeat===Infinity};
    speech=null;
    if(view==='bild'&&!forced&&window.Nah)show('lehrer');
    else paint();
  }
  function speak(id,start){
    line=null;speech={id,start};
    paint();
  }
  function stop(){
    const moving=speech||line;
    speech=line=null;
    if(moving)paint();
  }
  function focus(i){
    if(current[i]==='.'||!still)return;
    const dt=still.dt;
    const items=data(current,dt,1);
    for(const h of items)h.t-=i*dt;
    still={items,speed:still.speed,dt};
    show(view==='bild'||view==='lehrer'?(SAITE[current[i]]?'links':'rechts'):view,true);
  }
  function closeView(){speech=line=null;forced=false;show('bild')}
  perspective.onclick=()=>show(view==='bild'?'lehrer':'bild',true);
  for(const b of document.querySelectorAll('[data-cam]'))b.onclick=()=>show(b.dataset.cam,true);
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();disable()});
  window.addEventListener('resize',()=>{if(view!=='bild'&&!line)paint()});
  function prepare(talk=false,close=false,followingVoice=false){
    if(!forced&&window.Nah&&(talk||view==='bild'||(followingVoice&&close))){
      show(close?'rechts':'lehrer');
    }
  }
  // Im Live-Fenster dieselbe 3D-Szene und nur einen WebGL-Kontext nutzen.
  function dock(target){
    const prior={view,forced,current,still};
    const home=canvas.parentNode, anchor=canvas.nextSibling;
    target.append(canvas);
    const camera=name=>{show(name);return !canvas.hidden};
    return {camera,release(){
      stop();
      home.insertBefore(canvas,anchor);
      current=prior.current;still=prior.still;forced=prior.forced;
      show(prior.view);
    }};
  }
  return {reset,run,stop,focus,closeView,prepare,speak,dock};
})();
