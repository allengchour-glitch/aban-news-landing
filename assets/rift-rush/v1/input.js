// Poll gamepads once per rendered frame. Keyboard and touch edges are latched until a simulation tick.
const down=new Set(),pending=new Set(),touches=new Map(),taps=new Set();
let pads=[],oldPads=[],tick=0,lag=0,loopId=0;
const dt=1/120;
const touchArea=$('#touch');
const chords=new Map();
let meters=[],specialKey='';
// Der Stick behält einen Finger, auch wenn dieser über den Rand hinauszieht.
// Der zweite Daumen bleibt unabhängig für die Kampftasten frei.
const thumbstick=(()=>{
  let pointer=null,base,knob,x0,y0,radius,side=0,speed=0,up=false,downward=false,jumpTap=false;
  function reset(cancel=true){
    if(base){
      base.classList.remove('active');
      knob.style.removeProperty('transform')
    }
    pointer=null;base=knob=null;
    side=speed=0;up=downward=false;
    if(cancel)jumpTap=false
  }
  function move(e){
    if(pointer!==e.pointerId)return false;
    const dx=(e.clientX-x0)/radius,dy=(e.clientY-y0)/radius;
    const length=Math.hypot(dx,dy);
    const x=dx/Math.max(1,length),y=dy/Math.max(1,length);
    const scale=.56*radius/Math.max(.56,length);
    knob.style.transform='translate3d('+dx*scale+'px,'+dy*scale+'px,0)';
    // Getrennte Ein- und Ausschaltschwellen verhindern Richtungsflattern.
    const horizontal=Math.abs(x);
    side=horizontal>(side ? .15 : .23)?Math.sign(x):0;
    speed=side?clamp(Math.round(horizontal*11),2,8):0;
    const jump=y<-(up ? .30 : .53);
    if(jump&&!up)jumpTap=true;
    up=jump;
    downward=y>(downward ? .30 : .53);
    return true
  }
  function start(e){
    if(pointer!==null)return;
    const area=e.target.closest('.joyBase'),r=area.getBoundingClientRect();
    if(!r.width||!r.height)return;
    pointer=e.pointerId;base=area;knob=base.querySelector('.joyKnob');
    x0=r.left+r.width/2;y0=r.top+r.height/2;radius=Math.min(r.width,r.height)/2;
    base.classList.add('active');move(e)
  }
  function apply(state){
    if(side&&!state.left&&!state.right){
      state[side<0?'left':'right']=true;
      if(speed<8)state.pace=speed
    }
    if(up||jumpTap)state.jump=true;
    if(game.phase==='play')jumpTap=false;
    if(downward&&!state.jump)state.down=true
  }
  function end(e){
    if(pointer===e.pointerId)reset(e.type!=='pointerup')
  }
  return {start,move,end,reset,apply}
})();
window.addEventListener('resize',()=>thumbstick.reset());
function clearKeys(){
  thumbstick.reset();
  down.clear();pending.clear();touches.clear();taps.clear();chords.clear();specialKey='';
  touchArea.querySelectorAll('.held').forEach(el=>el.classList.remove('held'));
  if(game&&!game.options.online)for(const f of game.units){f.inputs={};f.queue={}}
}
// Die Hilfe erzeugt nur normale Eingaben. Online wird auch bei gemischten
// Belegungen dieselbe Bitmaske wie bei der klassischen Steuerung übertragen.
function followCombo(state,f){
  if(!state.light||state.left||state.right||state.jump||state.down||state.dash||
    state.heavy||state.skill||state.range||state.ult||state.guard||!f.hp)return;
  const target=game.target(f);
  if(!target)return;
  const dx=target.x-f.x,dy=target.y-f.y;
  const far=Math.abs(dx)>72+f.hero.reach;
  if(far)state[dx<0?'left':'right']=true;
  // Auf eine höhere Ebene springen oder eine Plattform verlassen.
  if(dy<-80&&f.ground&&target.ground&&Math.abs(dx)<174)state.jump=true;
  if(dy>80&&f.ground&&f.platform)state.down=true;
  if(far||Math.abs(dy)>80)state.light=false
}
function chooseSpecial(f,guard){
  if(guard||f.riposte)return 'skill';
  const target=game.target(f);
  const near=target&&Math.abs(target.x-f.x)<175+f.hero.reach;
  if(!f.cd.skill&&(near||f.cd.range))return 'skill';
  return f.cd.range&&f.cd.skill<f.cd.range?'skill':'range'
}
function readInput(d){
  const state={};
  const localTouch=game.options.touch&&d===seat(0).device;
  actions.forEach((k,i)=>{
    if(d<4){
      const key=bindings[d][i];
      state[k]=down.has(key)||pending.has(key)
    }else state[k]=!!pads[d-4]?.[padIndices[i]];
    if(localTouch&&taps.has(k))state[k]=true
  });
  const pad=d>=4?pads[d-4]:null;
  if(pad?.pace)state.pace=pad.pace;
  const f=game.options.online?game.units[game.options.localSeat]:game.units.find(u=>u.device===d);
  if(localTouch){
    let nova=taps.has('nova'),special=taps.has('special');
    for(const key of touches.values()){
      if(key==='nova')nova=true;
      else if(key==='special')special=true;
      else if(key)state[key]=true
    }
    thumbstick.apply(state);
    if(nova)state.skill=state.range=true;
    if(prefs.simple&&f&&special&&!nova){
      // Eine Berührung bleibt bei einer Technik, auch wenn der Gegner
      // die Distanz wechselt oder die Abklingzeit gerade begonnen hat.
      if(!specialKey||taps.has('special'))specialKey=chooseSpecial(f,state.guard);
      state[specialKey]=true;
      if(state.light&&f.ground&&!state.guard)state.down=true;
      chords.delete(d);
      return state
    }
    specialKey=''
  }
  if(prefs.simple&&f)followCombo(state,f);
  // Give two fingers a short overlap window. Release a tap immediately,
  // and never delay a guard, directional move, held beam or basic attack.
  const solo=state.skill!==state.range;
  const previous=chords.get(d);
  if(!f||state.guard||state.down||f.riposte||f.cd.nova||!solo){
    chords.delete(d)
  }else if(!f.inputs.skill&&!f.inputs.range){
    const key=state.skill?'skill':'range';
    const chord=previous||{key,remaining:5};
    if(chord.key!==key){
      state[chord.key]=true;chords.delete(d)
    }else if(chord.remaining-->0){
      state[key]=false;chords.set(d,chord)
    }else chords.delete(d)
  }
  if(previous&&!state.skill&&!state.range&&!chords.has(d))state[previous.key]=true;
  return state
}
function pollPads(){
  oldPads=pads;
  pads=gamepads().map(p=>{
    if(!p)return null;
    const a=p.buttons.map(b=>b.pressed||b.value>.42);
    // Das Steuerkreuz bleibt digital, der linke Stick dosiert das Lauftempo.
    if(!a[14]&&!a[15]&&Math.abs(p.axes[0])>.39&&Math.abs(p.axes[0])<.94)
      a.pace=clamp(Math.round(Math.abs(p.axes[0])*8),3,7);
    a[14]||=p.axes[0]<-.39;a[15]||=p.axes[0]>.39;a[13]||=p.axes[1]>.55;a[12]||=p.axes[1]<-.55;
    return a
  });
  pads.forEach((a,i)=>{
    if(!a)return;
    const pressed=k=>a[k]&&!oldPads[i]?.[k];
    if(Replay.active){
      if(pressed(1)||pressed(9))Replay.close();
      else if(pressed(0))Replay.toggle();
      else if(pressed(2))Replay.cycleSpeed();
      return
    }
    if(game?.options.online&&!modal.open){
      if(pressed(9)&&seat(0).device===i+4)pause();
      return
    }
    if(game&&!paused&&!modal.open){
      if(pressed(9)&&(Benchmark.active||game.units.some(f=>f.device===i+4)))pause();
      return
    }
    if(!a.some((_,k)=>pressed(k)))return;
    AudioFX.unlock();
    if(modal.open){
      if(pressed(1)||pressed(9)){
        if(currentModal==='result'&&!game?.options.online){
          if(pressed(9))modal.querySelector('.primary').click();
          else modal.querySelector('[data-act=leave]').click()
        }else closePanel();
        return
      }
      const buttons=[...modal.querySelectorAll('button')],idx=buttons.indexOf(document.activeElement);
      if(pressed(0)){
        if(currentModal==='pause'&&idx===0)resume();else document.activeElement?.click();
        return
      }
      const dir=pressed(14)||pressed(12)?-1:pressed(13)||pressed(15)?1:0;
      if(dir)buttons[(idx+dir+buttons.length)%buttons.length]?.focus();
    }else{
      if(!cfg.slots.slice(0,numPlayers()).some(s=>s.device===i+4)){
        if(pressed(0)||pressed(9)){
          // Let extra pads join an empty CPU seat without displacing the first controller.
          const seats=cfg.slots.slice(0,numPlayers());
          const joined=seats.some(s=>s.device>=4);
          const free=cfg.tab?-1:seats.findIndex(s=>s.device===-1);
          if(joined&&free===-1){toast('Wähle ein Spielerfeld, um ein Pad zu wechseln.');return}
          const which=joined?free:0;
          const n=cfg.slots.findIndex(s=>s.device===i+4);
          if(n>=0)seat(n).device=seat(which).device;
          seat(which).device=i+4;selected=which;page=Math.floor(seat(which).hero/12);renderMenu();
          toast('Pad '+(i+1)+' · Spieler '+(which+1)+' · ↑ Modus · ↓ Arena · Start Kampf');
        }
        return;
      }
      if(pressed(9))startFight();
      else if(pressed(1))playerPanel(selected);
      else if(pressed(8))controlsPanel(4);
      else if(pressed(6)||pressed(7))changeTab((cfg.tab+(pressed(6)?2:1))%3);
      else if(pressed(12)){if(!cfg.tab)showMode();else if(cfg.tab===1)showArcade();else dummyPanel()}
      else if(pressed(13)){if(cfg.tab===1)showArcade();else showMaps()}
      else if(pressed(10)&&!cfg.tab)showRules();
      else if(pressed(11))settingsPanel();
      else if(pressed(0)||pressed(5))switchSlot(cfg.tab===1?0:(selected+1)%numPlayers());
      else if(pressed(4))switchSlot(cfg.tab===1?0:(selected+numPlayers()-1)%numPlayers());
      else if(pressed(14)||pressed(15))changeHero((seat(selected).hero+(pressed(14)?-1:1)+roster.length)%roster.length);
      else if(pressed(3))movesPanel(selected);
      else if(pressed(2))changeHero(pick(roster).index);
    }
  })
}
function configureTouch(){
  const active=useTouch();
  game.options.touch=active;touchArea.hidden=!active;
  meters=[];thumbstick.reset();
  if(active){
    const stick=prefs.simple&&prefs.joystick;
    touchArea.classList.toggle('joystick',stick);
    touchArea.classList.toggle('simple',prefs.simple);
    const layout=stick?{guard:'Block',light:'Kombo',special:'Spezial',nova:'Nova',ult:'Ult'}:prefs.simple?
      {left:'←',right:'→',jump:'↑',guard:'Block',light:'Kombo',special:'Spezial',nova:'Nova',ult:'Ult'}:
      {left:'←',right:'→',down:'↓',jump:'↑',guard:'Block',dash:'Dash',light:'Hit',heavy:'Stark',skill:'S1',range:'S2',ult:'Ult',nova:'Nova'};
    const names={left:'Links',right:'Rechts',jump:'Springen',down:'Abwärts',ult:'Ultimate',light:prefs.simple?'Kombo halten':'Hit',special:'Spezial',skill:'Technik 1',range:'Technik 2'};
    const pad=stick?'<div class="joyBase" id="joyBase" role="group" aria-label="Joystick · zum Laufen seitlich ziehen, zum Springen nach oben"><i></i><i></i><i></i><i></i><span class="joyKnob"></span></div>':'';
    touchArea.innerHTML=pad+Object.entries(layout).map(([k,v])=>'<button data-touch="'+k+'" aria-label="'+(names[k]||v)+'">'+v+'</button>').join('');
    meters=(prefs.simple?['special','ult','nova']:['skill','range','ult','dash','nova']).map(key=>({key,el:touchArea.querySelector('[data-touch='+key+']')}));
    drawTouchMeters();
  }
  BattleHUD.install(game);
}
function drawTouchMeters(){
  BattleHUD.tick(game);
  const f=game.units[game.options.localSeat??0];
  for(const m of meters){
    const key=m.key==='special'?chooseSpecial(f,false):m.key;
    const percent=key==='ult'?Math.floor(f.energy):Math.floor(100*(1-f.cd[key]/cooldowns[key]));
    if(m.last===percent)continue;
    m.last=percent;
    m.el.style.setProperty('--charge',clamp(percent,0,100)+'%');
    m.el.classList.toggle('charging',percent<100);
    if(m.key==='ult'||m.key==='nova')m.el.classList.toggle('ready',percent>=100)
  }
}
function updateTouch(e){
  const k=document.elementFromPoint(e.clientX,e.clientY)?.dataset.touch;
  if(!k){touches.set(e.pointerId,'')}
  else if(k!==touches.get(e.pointerId)){touches.set(e.pointerId,k);taps.add(k)}
  lightTouch()
}
function lightTouch(){
  for(const b of touchArea.children)b.classList.toggle('held',[...touches.values()].includes(b.dataset.touch))
}
touchArea.onpointerdown=e=>{
  e.preventDefault();
  touchArea.setPointerCapture(e.pointerId);
  if(e.target.closest('.joyBase'))thumbstick.start(e);
  else updateTouch(e)
};
touchArea.onpointermove=e=>{
  if(!thumbstick.move(e)&&touches.has(e.pointerId))updateTouch(e)
};
touchArea.onpointerup=touchArea.onpointercancel=touchArea.onlostpointercapture=e=>{
  thumbstick.end(e);
  if(touches.delete(e.pointerId))lightTouch()
};
// Öffnet sich die Pause unter einem noch aufgelegten Finger, darf das
// Loslassen keinen zusätzlichen Klick auf einen Menüpunkt auslösen.
touchArea.addEventListener('touchstart',e=>{if(e.cancelable)e.preventDefault()},{passive:false});
touchArea.oncontextmenu=e=>e.preventDefault();
window.addEventListener('keydown',e=>{
  if(!e.repeat)AudioFX.unlock();
  if(Replay.active){
    if(e.code==='Escape'){Replay.close();e.preventDefault()}
    if(e.code==='Space'){Replay.toggle();e.preventDefault()}
    return
  }
  if(modal.open){
    if(editKey>=0){
      e.preventDefault();
      if(!e.repeat)setBinding(e.code);
    }
    if(!e.isComposing&&e.key==='Enter'&&e.target.id==='playerKey'){
      e.preventDefault();modal.querySelector('[data-act=loadCloud]')?.click();return
    }
    if(!e.isComposing&&e.key==='Enter'&&e.target.id==='roomNickname'){
      e.preventDefault();modal.querySelector('[data-act=roomNameSave]')?.click();return
    }
    if(!e.isComposing&&e.key==='Enter'&&['nickname','roomCode'].includes(e.target.id)){
      e.preventDefault();
      const action=e.target.id==='roomCode'?'roomJoin':currentModal==='manage'?'renameConfirm':currentModal==='invite'?'inviteCreate':'saveName';
      modal.querySelector('[data-act='+action+']')?.click()
    }
    return
  }
  if(e.altKey||e.metaKey||e.ctrlKey&&e.code!=='ControlLeft'&&e.code!=='ControlRight')return;
  if(game){
    e.preventDefault();
    if(e.code==='Escape'){if(!e.repeat)pause();return}
    if(e.code==='F3'&&!game.units.some(f=>f.seat.keys?.includes(e.code))){
      if(!e.repeat){prefs.fps=!prefs.fps;saveData('prefs',prefs);$('#fps').hidden=true}
      return
    }
    if(!e.repeat){pending.add(e.code);down.add(e.code)}
  }else if(!e.repeat){
    if(e.code==='Enter'&&e.target===document.body){e.preventDefault();startFight()}
    if(e.code==='ArrowRight'||e.code==='ArrowLeft'){e.preventDefault();changeHero((seat(selected).hero+(e.code==='ArrowRight'?1:35))%36)}
    if(e.code==='KeyM')movesPanel(selected);
    if(e.code==='KeyR')changeHero(pick(roster).index);
    if(['Digit1','Digit2','Digit3','Digit4'].includes(e.code)&&!cfg.tab&&Number(e.key)<=numPlayers())switchSlot(Number(e.key)-1)
  }
});
window.addEventListener('keyup',e=>down.delete(e.code));
window.addEventListener('blur',()=>{clearKeys();if(game&&!paused&&game.phase!=='done')pause()});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&game&&!paused)pause()});
window.addEventListener('gamepadconnected',e=>{
  if(currentModal==='player'){Party.acceptLocal();playerPanel(selected)}
  if(!game)toast('Gamepad '+(e.gamepad.index+1)+' · Mit A beitreten')
});
window.addEventListener('gamepaddisconnected',e=>{
  if(game?.units.some(f=>f.device===e.gamepad.index+4))pause()
});
function startFight(){
  Replay.reset();FramePacer.reset();
  for(let i=0;i<numPlayers();i++){
    const d=seat(i).device;
    if(d>=4&&!gamepads()[d-4]){
      if(game)leaveFight();
      selected=i;playerPanel(i);
      modal.querySelector('.mbody').insertAdjacentHTML('afterbegin','<p class="warn">Pad '+(d-3)+' fehlt. Drücke eine Taste auf dem Controller oder wähle ein Tastatur-Set.</p>');
      return
    }
  }
  const options={
    tab:cfg.tab,mode:cfg.mode,arc,dummy:cfg.dummy,stage:cfg.stage<0?Math.floor(Math.random()*stages.length):cfg.stage,
    time:cfg.tab===2?0:cfg.tab===1?180:cfg.time,hp:cfg.tab?850:cfg.hp,rounds:cfg.tab?1:cfg.rounds,
    power:cfg.tab?0:cfg.power,breakable:cfg.tab?true:cfg.breakable,speed:cfg.tab?1:cfg.speed,smooth:prefs.smooth,chaos:prefs.chaos,low:prefs.low,blood:prefs.blood,fractures:prefs.fractures,numbers:prefs.numbers,
    slots:cfg.slots.slice(0,numPlayers()).map((s,i)=>({
      ...s,keys:getKeys(s.device),tag:tag(i),tint:seatColor(i),profile:human(i)?playerNames[i]:'',
      display:tag(i)+' · '+(human(i)&&playerNames[i]||roster[s.hero].name)
    }))
  };
  enterBattle(options)
}
function enterBattle(options){
  modal.close();currentModal='';clearKeys();paused=false;
  game=new Fight(options);
  // Nur die eigenen menschlichen Plätze verknüpfen. Die ID bleibt auf diesem
  // Gerät, selbst wenn zwei Teilnehmer online denselben Spitznamen wählen.
  if(!game.practice)for(const f of game.roster){
    if(f.device<0||options.online&&f.i!==options.localSeat)continue;
    const i=options.online?0:f.i;
    f.profileId=Profiles.prepare(i,f.hero.index);
    f.profile=playerNames[i];
    f.display=f.tag+' · '+f.profile
  }
  lobby.hidden=true;battle.hidden=false;
  window.scrollTo(0,0);configureTouch();
  scoreBattle();AudioFX.scene('fight');
  tick=0;lag=0;View.draw(game);
}
function pause(){
  if(Benchmark.active){Benchmark.cancel();return}
  if(!game||paused||game.phase==='done')return;
  if(game.options.online){Room.pause();return}
  clearKeys();paused=true;AudioFX.scene('pause');pausePanel();
}
function resume(){
  if(!game)return;
  modal.close();currentModal='';paused=false;tick=0;lag=0;clearKeys();AudioFX.scene('fight')
}
function leaveFight(){
  BattleHUD.clear();
  delete battle.dataset.you;delete battle.dataset.status;
  battle.style.removeProperty('--who');
  Replay.reset();FramePacer.reset();
  modal.close();currentModal='';clearKeys();game=null;paused=false;
  battle.hidden=true;lobby.hidden=false;
  AudioFX.scene('menu');renderMenu();
}
function scoreBattle(){
  const peak=game.units.some(f=>f.hp>0&&(f.boss||f.awakened))||game.phase==='end';
  const rush=game.callout||game.units.some(f=>f.boost>0||f.chain>0&&f.combo>=4||f.cd.nova>5);
  AudioFX.score(game.stage,peak?2:rush?1:0)
}
function frame(ms){
  loopId=requestAnimationFrame(frame);
  pollPads();
  if(Replay.active){FramePacer.rest(ms);Replay.loop(ms);return}
  if(game?.options.online){Room.frame(ms);return}
  if(!game||paused||game.phase==='done'){FramePacer.rest(ms);return}
  const before=performance.now();
  FramePacer.begin(ms);
  const speed=game.options.speed*(!game.options.smooth&&game.callout?.life>.48?.56:1);
  lag+=tick?Math.min((ms-tick)*.001,.085)*speed:0;
  tick=ms;
  while(lag+1e-9>=dt){
    Motion.remember(game);
    game.step(dt,readInput);
    Replay.record(game);
    if(game.phase==='play'){pending.clear();taps.clear()}
    lag-=dt
  }
  View.draw(Motion.sample(game,lag/dt));
  FramePacer.end(performance.now()-before);
  scoreBattle();
  if(game.options.touch)drawTouchMeters();
  if(Benchmark.active){Benchmark.sample(ms);return}
  if(game.phase==='done'){clearKeys();result()}
}
loopId=requestAnimationFrame(frame);
