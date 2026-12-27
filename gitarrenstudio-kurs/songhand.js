/* Die Audiozeit steuert die Hand direkt. Eine Viertel entspricht einer Zählzeit. */
window.Songhand=(()=>{
  'use strict';
  const notes='KKKN';
  // Zentimeter im lokalen Koordinatensystem der Gitarrendecke.
  const targets={K:[[4.45,7.70,0]],N:[[11.10,-6.34,.09],[9.80,-7.95,.09]]};
  const unit=x=>Math.min(1,Math.max(0,x));
  function ease(x){const u=unit(x);return u*u*(3-2*u)}

  // Keine künstliche Vier vor dem ersten Takt. Auch bei einer einzelnen Snare
  // am Ende des Takts bleiben der Anlauf und das Zurückfedern vollständig.
  function locate(pattern,beat,speed,once){
    const length=pattern.length,step=Math.floor(beat+1e-8);
    let prev=-1,next=-1;
    for(let i=0;i<length;i++){
      const p=(once?Math.min(step,length-1):step)-i;
      const n=Math.max(0,step+1)+i;
      if(prev<0&&p>=0&&targets[pattern[p%length]])prev=p;
      if(next<0&&(!once||n<length)&&targets[pattern[n%length]])next=n;
      if(prev>=0&&next>=0)break;
    }
    return {
      pos:prev,before:prev<0?null:pattern[prev%length],after:next<0?null:pattern[next%length],
      since:prev<0?Infinity:Math.max(0,(beat-prev)/speed),
      until:next<0?Infinity:(next-beat)/speed,
      gap:prev<0||next<0?Infinity:next-prev
    };
  }

  function mouth(id,t){
    if(id!==141&&id!==142)return id==null?{}:Lehrerlippen.pose(window.Daniel?.[id]?.lip,t,id);
    const face=Drumminglippen.pose(id,t);
    const near=dt=>Drumminglippen.pose(id,Math.max(0,t+dt)).jaw;
    face.accent=unit(.27*near(-.11)+.36*near(-.05)+.46*face.jaw+.35*near(.05)+.23*near(.11));
    return face;
  }

  function create(canvas,dots){
    const scene=Nah.create(canvas);
    const left=Links.pose('R','R',1),rest=Rechts.pose(null,null,10,10,1);
    const wrist=new Float32Array(rest.length);
    const reduce=matchMedia('(prefers-reduced-motion: reduce)');
    let dead=false;
    const rings=dots?[0,1].map(()=>{
      const ring=document.createElement('span');
      ring.setAttribute('aria-hidden','true');
      ring.style.cssText='display:none;position:absolute;pointer-events:none;aspect-ratio:1;box-sizing:border-box;border-radius:50%;border:1.5px solid currentColor;transform:translate(-50%,-50%);background:radial-gradient(circle,#fff 0 12%,#19132242 16%);box-shadow:0 0 7px currentColor,inset 0 0 3px currentColor';
      dots.append(ring);
      return ring;
    }):[];
    function hide(){
      for(const ring of rings)ring.style.display='none';
    }
    function hand(hit,speed,clock,emphasis,listen){
      const {before,after,since,until,gap}=hit;
      // Direkt aufeinanderfolgende Schläge verbinden. Bei einer Pause
      // schwingt die Hand zunächst aus und holt dann separat wieder aus.
      const tempo=Math.min(1.54,Math.max(.72,Math.sqrt(speed)));
      if(gap===1||(since+until)*tempo<.64)
        return Rechts.pose(before,after,since,until,speed);
      const distance=Math.min(since,until)*tempo;
      if(distance<.32)return since<=until?Rechts.pose(before,null,since,10,speed):
        Rechts.pose(null,after,10,until,speed);
      if(reduce.matches)return rest;
      // Kleine Bewegungen aus dem Handgelenk nur in der Ruhehaltung, ausserhalb
      // des Anschlags. Die Greifhand dämpft weiterhin die Saiten.
      const weight=ease((distance-.32)/.26);
      const lift=weight*(.08+.045*Math.sin(clock*1.68)+.17*emphasis+(listen?.09:0));
      const angle=lift*.047,c=Math.cos(angle),s=Math.sin(angle);
      for(let j=0;j<rest.length;j+=3){
        const y=rest[j+1]-7.7,z=rest[j+2];
        wrist[j]=rest[j];
        wrist[j+1]=7.7+y*c+z*s;
        wrist[j+2]=z*c-y*s+lift;
      }
      return wrist;
    }
    // beats läuft in Zählzeiten des Originals. Für Vierteltempo die Quellzeit
    // (beats und motionTime) verlangsamen und die Original-BPM beibehalten.
    // seconds bleibt stets die native Wiedergabezeit im aktuellen Sprachclip.
    function draw(view,beats,bpm,voice,seconds=0,cue={}){
      if(dead)return;
      const speed=Number.isFinite(bpm)&&bpm>0?bpm/60:1;
      const running=Number.isFinite(beats),active=running&&beats>=0;
      const number=voice>=154&&voice<=157;
      const intro=voice===141||voice===142||voice>=160;
      const count=running&&!intro&&beats>=-4&&beats<0;
      const speaking=intro||number||count,listen=!!cue.listen;
      const pattern=typeof cue.pattern==='string'&&cue.pattern?cue.pattern:notes;
      const hit=(active||count)&&!listen?locate(pattern,beats,speed,cue.once):
        {pos:-1,before:null,after:null,since:Infinity,until:Infinity,gap:Infinity};
      const {pos,before:previous,since}=hit;
      const clock=Number.isFinite(cue.motionTime)?cue.motionTime:
        running||speaking?performance.now()/1000:1.1;
      const face=speaking?mouth(voice,seconds):{};
      const stress=face.accent??face.jaw??0;
      const right=hand(hit,speed,clock,intro?stress:0,listen);
      // Die Projektion des Renderers berücksichtigt den mitbewegten Korpus.
      const duration=Math.min(.24,.44/speed);
      const mark=previous&&!reduce.matches&&since<duration;
      const detail=rings.length&&mark?{project(camera,screen){
        const points=targets[previous],wide=camera==='lehrer';
        for(let i=0;i<rings.length;i++){
          const style=rings[i].style;
          if(!points[i]){style.display='none';continue}
          const [x,y]=screen(...points[i]);
          style.left=x*100+'%';style.top=y*100+'%';
          style.width=wide?(previous==='K'?'2.25%':'1.06%'):(previous==='K'?'6%':'3.85%');
          style.color=previous==='K'?'#ffce81':'#ffa2c8';
          style.opacity=String(Math.min(1,1.65*(1-since/duration)));
          style.display='block';
        }
      }}:null;
      if(!detail)hide();
      const beat=count?4+beats:active?beats:0;
      const accent=previous?Math.exp(-12*since)*(pos%4===0?1:.55):0;
      const pullback=Number.isFinite(cue.pullback)?unit(cue.pullback):
        count?(reduce.matches?1:unit(beat/3.4)):0;
      const grip=Number.isFinite(cue.damp)?Links.pose('p0','R',unit(cue.damp)):left;
    scene.draw(view,right,grip,{
        time:intro?seconds:beat/speed,motionTime:clock,
        beat,accent,playing:true,impact:mark?previous:null,since,detail,
        talk:speaking,phrase:intro?voice:0,countIn:count,untilStart:count?-beats/speed:0,
        listen,listenDelay:cue.listenDelay,pullback,stress,...face
      });
    }
    function dispose(){
      if(dead)return;
      dead=true;
      for(const ring of rings)ring.remove();
      scene.dispose();
    }
    return {draw,dispose};
  }
  return Object.freeze({create});
})();
