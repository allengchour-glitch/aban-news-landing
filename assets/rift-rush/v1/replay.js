// Bounded ring buffer of draw states, independent of random events or input devices.
// No images are recorded. The same vector renderer redraws a selected moment at screen resolution.
const Replay=(()=>{
  const count=420;
  const container=document.querySelector('#replay');
  let frames=[],index=0,length=0,step=0,playing=false,speed=1,active=false,at=0,last=0;
  const pauseButton=document.querySelector('#battle [data-act="pause"]');
  // A rig is replaced as a whole by stepFighterPose, including its body array.
  // Hero definitions and move data are static. Other live combat objects never
  // enter the ring, including input queues, shot owners, traps and hit sets.
  let effects=new WeakMap();
  // These scratch objects belong to the renderer, never to a recorded frame.
  const playback=new WeakMap(),fxView=[],inkView={spray:[],jets:[],stains:[]};
  function reset(){
    frames=[];effects=new WeakMap();length=index=step=at=last=0;
    fxView.length=0;inkView.parts=null;
    container.hidden=true;pauseButton.hidden=false;active=false;
  }
  function pose(out,f){
    out.hero=f.hero;out.rig=f.rig;out.pose=f.pose;out.progress=f.progress;
    out.x=f.x;out.y=f.y;out.vx=f.vx;out.vy=f.vy;out.dir=f.dir;out.ground=f.ground;
    out.death=f.death;out.flash=f.flash;out.boost=f.boost;
  }
  function fighter(out,f){
    pose(out,f);
    out.i=f.i;out.color=f.color;out.team=f.team;out.device=f.device;
    const seat=out.seat;
    seat.profile=f.seat.profile;seat.display=f.seat.display;seat.tint=f.seat.tint;seat.tag=f.seat.tag;
    if(f.action){
      out.action=out.move;
      out.action.pose=f.action.pose;out.action.rush=f.action.rush;
    }else out.action=null;
    out.dismembered=f.dismembered;out.boss=f.boss;out.armor=f.armor;out.clones=f.clones;
    out.guard=f.guard;out.parry=f.parry;out.block=f.block;out.frozen=f.frozen;
    out.combo=f.combo;out.chain=f.chain;out.hp=f.hp;out.red=f.red;
    out.maxHP=f.maxHP;out.energy=f.energy;out.escape=f.escape;
  }
  // Each slot owns one growable block for hundreds of small particles. Keep
  // doubles so a seek renders exactly the same geometry as the live frame.
  function saveInk(out,s){
    const size=s.spray.length*6+s.jets.length*9+s.stains.length*7;
    if(!out.data||out.data.length<size)out.data=new Float64Array(Math.ceil(size/256)*256);
    const a=out.data;
    out.low=s.low;out.spray=s.spray.length;out.jets=s.jets.length;out.stains=s.stains.length;
    let n=0;
    for(const b of s.spray){
      a[n++]=b.x;a[n++]=b.y;a[n++]=b.vx;a[n++]=b.vy;a[n++]=b.r;a[n++]=b.front?1:0;
    }
    for(const j of s.jets){
      a[n++]=j.x;a[n++]=j.y;a[n++]=j.dx;a[n++]=j.dy;a[n++]=j.bend;
      a[n++]=j.r;a[n++]=j.age;a[n++]=j.life;a[n++]=j.front?1:0;
    }
    for(const b of s.stains){
      a[n++]=b.x;a[n++]=b.y;a[n++]=b.w;a[n++]=b.h;a[n++]=b.age;a[n++]=b.leak;a[n++]=b.seed;
    }
    for(let i=0;i<s.parts.length;i++){
      const p=s.parts[i],b=out.parts[i]??={};
      b.x=p.x;b.y=p.y;b.kind=p.kind;b.angle=p.angle;b.r=p.r;
      b.hero=p.hero;b.dir=p.dir;b.life=p.life;b.age=p.age;
    }
    out.parts.length=s.parts.length;
  }
  // Only one frame is drawn at a time, so playback needs just one object pool.
  function loadInk(src){
    const a=src.data,d=inkView;
    d.low=src.low;d.parts=src.parts;
    let n=0;
    for(let i=0;i<src.spray;i++){
      const b=d.spray[i]??={};
      b.x=a[n++];b.y=a[n++];b.vx=a[n++];b.vy=a[n++];b.r=a[n++];b.front=!!a[n++];
    }
    for(let i=0;i<src.jets;i++){
      const j=d.jets[i]??={};
      j.x=a[n++];j.y=a[n++];j.dx=a[n++];j.dy=a[n++];j.bend=a[n++];
      j.r=a[n++];j.age=a[n++];j.life=a[n++];j.front=!!a[n++];
    }
    for(let i=0;i<src.stains;i++){
      const b=d.stains[i]??={};
      b.x=a[n++];b.y=a[n++];b.w=a[n++];b.h=a[n++];b.age=a[n++];b.leak=a[n++];b.seed=a[n++];
    }
    d.spray.length=src.spray;d.jets.length=src.jets;d.stains.length=src.stains;
    return d;
  }
  function saveEffects(frame,list){
    // Only life changes on ordinary effects. Save one descriptor per event,
    // plus a scalar lifetime per frame. Resolve moving origins at capture time.
    let n=0;
    for(const e of list){
      if((e.mark&&!e.mark.active)||(e.owner&&e.owner.action!==e.action))continue;
      let descriptor=effects.get(e);
      if(!descriptor){
        descriptor={...e};
        if(e.mark)descriptor.mark=null;
        if(e.owner){
          descriptor.x=e.owner.x;descriptor.y=e.owner.y-44;
          descriptor.owner=null;descriptor.action=null;
        }else effects.set(e,descriptor);
      }
      frame.effects[n]=descriptor;frame.life[n++]=e.life;
    }
    frame.effects.length=frame.life.length=n;
  }
  function loadEffects(frame){
    for(let i=0;i<frame.effects.length;i++){
      const descriptor=frame.effects[i];
      let item=playback.get(descriptor);
      if(!item){
        item={...descriptor};
        playback.set(descriptor,item);
      }
      item.life=frame.life[i];
      fxView[i]=item;
    }
    fxView.length=frame.effects.length;
    return fxView;
  }
  function record(match){
    if(match.practice||match.phase==='intro')return;
    // Game.step runs at 120Hz. Keep 7 seconds at 60Hz and include the last frame.
    if((step++&1)&&match.phase!=='done')return;
    const s=frames[index]??={wins:[],units:[],links:[],platforms:[],ghosts:[],shots:[],
      effects:[],life:[],fractures:[],particles:{parts:[]},options:{touch:true},banner:{}};
    s.t=match.t;s.phase=match.phase;s.count=match.count;s.round=match.round;
    s.elapsed=match.elapsed;s.time=match.time;s.goal=match.goal;
    s.arcade=match.arcade;s.raid=match.raid;s.stage=match.stage;
    s.cameraX=match.cameraX;s.cameraY=match.cameraY;s.zoom=match.zoom;
    s.shake=match.shake;s.light=match.light;s.dark=match.dark;
    s.options.localSeat=match.options.localSeat;s.options.online=match.options.online;
    // Nur sichtbare Daten merken. Trefferverlauf und laufende Kernzeit bleiben in der Simulation.
    if(match.rift){
      const view=s.rift??={};
      view.duel=match.rift.duel;
      view.notice=match.rift.notice;
      const core=match.rift.core;
      view.core=core?Object.assign(view.core||{},core):null
    }else s.rift=null;
    s.options.arc=match.options.arc;s.options.low=match.options.low;
    for(let i=0;i<match.wins.length;i++)s.wins[i]=match.wins[i];
    for(let i=0;i<match.units.length;i++){
      const unit=s.units[i]??={seat:{},move:{}};
      fighter(unit,match.units[i]);
    }
    for(let i=0;i<match.links.length;i++){
      const link=match.links[i];
      if(link){
        const l=s.links[i]??={};
        l.ally=s.units[link.ally.i];l.until=link.until;
      }else s.links[i]=null;
    }
    const c=match.callout;
    if(c){
      s.callout=s.banner;
      s.banner.f=s.units[c.f.i];s.banner.ally=c.ally&&s.units[c.ally.i];
      s.banner.move=c.move;s.banner.life=c.life;
    }else s.callout=null;
    for(let i=0;i<match.platforms.length;i++){
      const p=match.platforms[i],b=s.platforms[i]??={};
      b.x=p.x;b.y=p.y;b.w=p.w;b.hp=p.hp;b.maxHp=p.maxHp;
    }
    for(let i=0;i<match.ghosts.length;i++){
      const g=match.ghosts[i],b=s.ghosts[i]??={f:{}};
      b.life=g.life;pose(b.f,g.f);
    }
    s.ghosts.length=match.ghosts.length;
    for(let i=0;i<match.shots.length;i++){
      const p=match.shots[i],b=s.shots[i]??={};
      b.x=p.x;b.y=p.y;b.vx=p.vx;b.vy=p.vy;b.r=p.r;
      b.color=p.color;b.kind=p.kind;b.life=p.life;b.start=p.start;
    }
    s.shots.length=match.shots.length;
    saveEffects(s,match.fx);
    for(let i=0;i<match.fractures.length;i++)Object.assign(s.fractures[i]??={},match.fractures[i]);
    s.fractures.length=match.fractures.length;
    s.hasInk=!!match.ink;
    if(match.ink)saveInk(s.particles,match.ink);
    index=(index+1)%count;length=Math.min(length+1,count);
  }
  function readFrame(){
    const frame=frames[(index-length+count+Math.min(length-1,Math.floor(at)))%count];
    frame.options.blood=frame.hasInk&&prefs.blood;
    frame.options.fractures=prefs.fractures;
    const ink=frame.options.blood?loadInk(frame.particles):null;
    View.draw({...frame,ink,fx:loadEffects(frame)});
    $('#replayTime').textContent=((at/60).toFixed(1)+' s').replace('.',',');
    $('#replayBar').value=Math.floor(at);
  }
  function open(){
    if(active||!length)return;
    active=true;at=last=0;playing=true;speed=1;
    modal.close();currentModal='replay';
    pauseButton.hidden=true;touchArea.hidden=true;container.hidden=false;
    container.innerHTML=`<div class="replayTag">Replay</div>
      <button data-act="playback" title="Pause / Wiedergabe">${icon('pause')}</button>
      <input id="replayBar" type="range" min="0" max="${length-1}" value="0" aria-label="Position der Wiederholung">
      <b id="replayTime"></b><button data-act="replaySpeed">1×</button>
      <button data-act="endReplay">${icon('close')}<span>Zurück</span></button>`;
    $('#replayBar').oninput=e=>{at=Number(e.target.value);setPlaying(false);readFrame()};
    readFrame();
  }
  function setPlaying(value){
    playing=value;
    if(playing&&at>=length-1)at=0;
    last=0;
    container.querySelector('[data-act=playback]').innerHTML=icon(playing?'pause':'play')
  }
  function toggle(){setPlaying(!playing)}
  function cycleSpeed(){
    speed=speed===1?.5:speed===.5?.25:speed===.25?2:1;
    container.querySelector('[data-act=replaySpeed]').textContent=String(speed).replace('.',',')+'×'
  }
  function loop(time){
    if(!active||!playing)return;
    if(last)at=Math.min(length-1,at+Math.min(time-last,100)*.06*speed);
    last=time;
    readFrame();
    if(at>=length-1)setPlaying(false)
  }
  function close(){
    if(!active)return;
    active=false;container.hidden=true;pauseButton.hidden=false;
    result();
    modal.querySelector('[data-act=replay]')?.focus({preventScroll:true});
  }
  return {reset,record,open,toggle,cycleSpeed,loop,close,get active(){return active},get length(){return length}}
})();
