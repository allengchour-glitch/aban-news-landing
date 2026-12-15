// Poll gamepads once per rendered frame. Keyboard and touch edges are latched until a simulation tick.
const down=new Set(),pending=new Set(),touches=new Map(),taps=new Set();
let pads=[],oldPads=[],tick=0,lag=0,loopId=0;
const dt=1/120;
const touchArea=$('#touch');
const chords=new Map();
let meters=[];
function clearKeys(){
  down.clear();pending.clear();touches.clear();taps.clear();chords.clear();
  touchArea.querySelectorAll('.held').forEach(el=>el.classList.remove('held'));
  if(game&&!game.options.online)for(const f of game.units){f.inputs={};f.queue={}}
}
function readInput(d){
  const state={};
  actions.forEach((k,i)=>{
    if(d<4){
      const key=bindings[d][i];
      state[k]=down.has(key)||pending.has(key)
    }else state[k]=!!pads[d-4]?.[padIndices[i]];
    if(d===seat(0).device&&game.options.touch&&(taps.has(k)||[...touches.values()].includes(k)))state[k]=true
  });
  if(game.options.touch&&d===seat(0).device&&(taps.has('nova')||[...touches.values()].includes('nova'))){
    state.skill=state.range=true;
  }
  // Give two fingers a short overlap window. Release a tap immediately,
  // and never delay a guard, directional move, held beam or basic attack.
  const f=game.options.online?game.units[game.options.localSeat]:game.units.find(u=>u.device===d);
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
  meters=[];
  if(active){
    const layout={left:'←',right:'→',down:'↓',jump:'↑',guard:'Block',dash:'Dash',light:'Hit',heavy:'Stark',skill:'S1',range:'S2',ult:'Ult',nova:'Nova'};
    touchArea.innerHTML=Object.entries(layout).map(([k,v])=>'<button data-touch="'+k+'">'+v+'</button>').join('');
    meters=['skill','range','ult','dash','nova'].map(key=>({key,el:touchArea.querySelector('[data-touch='+key+']')}));
    drawTouchMeters();
  }
  BattleHUD.install(game);
}
function drawTouchMeters(){
  BattleHUD.tick(game);
  const f=game.units[game.options.localSeat??0];
  for(const m of meters){
    const percent=m.key==='ult'?Math.floor(f.energy):Math.floor(100*(1-f.cd[m.key]/cooldowns[m.key]));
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
touchArea.onpointerdown=e=>{e.preventDefault();touchArea.setPointerCapture(e.pointerId);updateTouch(e)};
touchArea.onpointermove=e=>{if(touches.has(e.pointerId))updateTouch(e)};
touchArea.onpointerup=touchArea.onpointercancel=touchArea.onlostpointercapture=e=>{touches.delete(e.pointerId);lightTouch()};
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
