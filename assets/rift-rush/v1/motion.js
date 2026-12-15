// Simulation runs at 120 Hz. Presentation follows the display's own vsync.
// Estimate the monitor interval while idle so 60 Hz isn't mistaken for a slow GPU.
const FramePacer=(()=>{
  const badge=document.querySelector('#fps');
  const idle=[];
  let idleTime=0,previous=0,period=1000/120,start=0,count=0,interval=0,stalls=0,frames=0;
  let busy=0,load=0,grade=0,good=0;
  const scales=[1,.875,.75,.625];
  function rest(ms){
    if(previous){previous=0;badge.hidden=true}
    const t=ms-idleTime;idleTime=ms;
    if(t>3&&t<24){
      idle.push(t);
      if(idle.length===36){
        idle.sort((a,b)=>a-b);
        period=clamp(idle[6],1000/120,1000/60);
        idle.length=0
      }
    }
  }
  function reset(){
    previous=start=count=interval=stalls=frames=good=busy=load=grade=0;
    badge.hidden=true
  }
  function begin(ms){
    const gap=previous?ms-previous:0;
    if(gap>180||!gap){start=ms;count=frames=stalls=interval=0;previous=ms;return}
    previous=ms;
    count++;
    if(ms-start>=500){
      if(prefs.fps)badge.textContent=Math.round(1000*count/(ms-start))+' FPS';
      badge.hidden=!prefs.fps;start=ms;count=0
    }
    if(gap<period*.86&&gap>4)period=Math.max(1000/120,period*.86+gap*.14);
    stalls+=gap>period*1.44?1:0;
    interval+=gap;frames++;
    if(interval>=340){
      if(stalls>=Math.max(2,.12*frames)||busy>period*.81){
        grade=Math.min(3,grade+1);good=0
      }else if(!stalls&&busy<period*.5){
        if(++good>=7){grade=Math.max(0,grade-1);good=0}
      }else good=0;
      frames=interval=stalls=0
    }
  }
  function end(cost){busy+=.12*(cost-busy)}
  // Pressure changes decorative density immediately. Resolution only changes
  // after sustained pressure, to avoid reallocating a canvas during a hit.
  function detail(game){
    if(prefs.full)return 0;
    if(game.options.low)return 3;
    const p=game.fx.length+(game.ink?.spray.length||0)*.22+game.ghosts.length*2;
    load=Math.max(p,load*.961);
    return Math.max(grade,load>165?3:load>92?2:load>44?1:0)
  }
  return {rest,reset,begin,end,detail,get scale(){return prefs.low?.625:scales[grade]}}
})();

// Interpolate the render poses between the last two physics samples. Views
// inherit live data but write only to their own visual coordinates and rig.
const Motion=(()=>{
  const history=new WeakMap();
  let lastGame,time,x,y,z,world;
  function remember(game){
    if(lastGame!==game){lastGame=game;world=Object.create(game);world.units=[];world.shots=[]}
    time=game.t;x=game.cameraX;y=game.cameraY;z=game.zoom;
    for(const list of [game.units,game.shots])for(const o of list){
      let p=history.get(o);
      if(!p){p={view:Object.create(o),body:[]};history.set(o,p)}
      p.t=time;p.x=o.x;p.y=o.y;p.rig=o.rig;p.progress=o.progress
    }
  }
  function copy(list,out,a){
    out.length=list.length;
    for(let i=0;i<list.length;i++){
      const obj=list[i],prev=history.get(obj);
      if(!prev||prev.t!==time||Math.abs(obj.x-prev.x)+Math.abs(obj.y-prev.y)>45){
        out[i]=obj;continue
      }
      const v=prev.view;
      v.x=prev.x+(obj.x-prev.x)*a;v.y=prev.y+(obj.y-prev.y)*a;
      const r=obj.rig,l=prev.rig;
      if(r){
        v.rig=r;v.progress=obj.progress;
        if(l&&l.id===r.id&&l.pose===r.pose&&r.dir===l.dir&&r!==l){
          const body=prev.body;
          for(let j=0;j<r.body.length;j++)body[j]=l.body[j]+a*(r.body[j]-l.body[j]);
          v.rig={...r,body};
          if(Math.abs(obj.progress-prev.progress)<.15)v.progress=prev.progress+(obj.progress-prev.progress)*a
        }
      }
      out[i]=v
    }
  }
  function sample(game,alpha){
    if(lastGame!==game||game.t<=time||game.t-time>.01||game.phase==='done')return game;
    const a=clamp(alpha,0,1);
    world.t=time+(game.t-time)*a;world.cameraX=x+(game.cameraX-x)*a;
    world.cameraY=y+(game.cameraY-y)*a;world.zoom=z+(game.zoom-z)*a;
    copy(game.units,world.units,a);copy(game.shots,world.shots,a);
    return world
  }
  return {remember,sample}
})();
