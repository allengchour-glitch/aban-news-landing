const $=s=>document.querySelector(s);
const icons={
  pad:'<path d="M7 5h10c3 0 4 4 5 11 .4 3-2 5-4 3l-3-3H9l-3 3c-2 2-5 0-4-3C3 9 4 5 7 5Z M6 11h4 M8 9v4 M15 12h.2 M18 10h.2"/>',
  swords:'<path d="m3 3 4 1 12 12-3 3L4 7zM14 20l6-6m-2 4 3 3M14 8l4-4 3-1-1 4-4 4M9 15l-4 4m-1-5 6 6m-4-2-3 3"/>',
  target:'<circle cx="12" cy="12" r="8"/><path d="M12 1v5m0 12v5M1 12h5m12 0h5"/><circle cx="12" cy="12" r="2"/>',
  trophy:'<path d="M6 3h12v5a6 6 0 0 1-12 0zM6 5H2q0 6 5 6m11-6h4q0 6-5 6m-5 3v6m-5 1h10"/>',
  settings:'<path d="m10 2-.8 2.3-2 .9L5 4.5 2.6 8 4 10v3l-1.4 2 2.2 4 2.5-.5 2 1L10 22h4l.8-2.5 2-1 2.4.5 2.2-4-1.4-2v-3l1.4-2L19 4.5l-2.2.7-2-.9L14 2z"/><circle cx="12" cy="12" r="3.4"/>',
  full:'<path d="M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5"/>',
  audio:'<path d="M3 9h4l5-5v16l-5-5H3zM16 9q3 3 0 6m3-9q6 6 0 12"/>',
  muted:'<path d="M3 9h4l5-5v16l-5-5H3zM16 9l6 6m0-6-6 6"/>',
  pause:'<path d="M8 5v14M16 5v14" stroke-width="4"/>',
  down:'<path d="m6 9 6 6 6-6"/>',
  next:'<path d="m9 6 6 6-6 6"/>',
  shuffle:'<path d="M3 6h2q3 0 5 4l4 6q1 2 4 2h3m-3-3 3 3-3 3M3 18h2q2 0 4-3M14 8q1-2 4-2h3m-3-3 3 3-3 3"/>',
  book:'<path d="M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14"/>',
  sliders:'<path d="M3 5h10m4 0h4M3 12h3m4 0h11M3 19h11m4 0h3"/><circle cx="15" cy="5" r="2"/><circle cx="8" cy="12" r="2"/><circle cx="16" cy="19" r="2"/>',
  cpu:'<rect x="5" y="5" width="14" height="14" rx="2"/><path d="M9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3M9 9h6v6H9z"/>',
  user:'<circle cx="12" cy="7" r="4"/><path d="M4 21v-2q0-5 8-5t8 5v2z"/>',
  close:'<path d="m5 5 14 14M19 5 5 19"/>',
  check:'<path d="m4 12 5 5L20 6"/>',
  bolt:'<path fill="currentColor" d="M15 1 3 14h7l-1 9L21 9h-8z"/>',
  flame:'<path fill="currentColor" stroke="none" d="M9 1q2 5-3 10-1-1-1-4C-4 26 25 28 21 12q-1-4-4-6 1 4-1 5Q15 4 9 1Zm2 11q6 7 1 9-5-1-1-9"/>',
  sun:'<circle cx="12" cy="12" r="5"/><path d="M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2"/>',
  orbit:'<circle cx="12" cy="12" r="8"/><ellipse cx="12" cy="12" rx="12" ry="3" transform="rotate(-35 12 12)"/>',
  wind:'<path d="M2 8h9a3 3 0 1 0-3-3M3 12h16a2 2 0 1 0-2-2M6 16h8a3 3 0 1 1-3 3"/>',
  ice:'<path d="M12 1v22M2.5 6.5l19 11m-19 0 19-11M9 3l3 3 3-3M9 21l3-3 3 3M4 10 7 9 6 5m12 14-1-4 3-1M4 14l3 1-1 4M18 5l-1 4 3 1"/>',
  mountain:'<path d="m1 21 9-18 5 10 3-5 5 13zM6 11l4 2 4-2"/>',
  flower:'<path d="M8 8c-3-8 11-8 8 0 8-3 8 11 0 8 3 8-11 8-8 0-8 3-8-11 0-8Z"/><circle cx="12" cy="12" r="2"/>',
  wave:'<path d="M2 19C5 3 19 0 22 11 13 5 9 21 22 18Q13 24 2 19Z"/>',
  blade:'<path d="m7 14 10-10 5-2-2 5-10 10zM5 12l7 7m-4-3-5 5"/>',
  clock:'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  play:'<path fill="currentColor" d="m6 3 14 9L6 21z"/>'
};
const icon=(key)=>'<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" fill="none">'+icons[key]+'</svg>';
document.querySelectorAll('[data-icon]').forEach(el=>el.outerHTML=icon(el.dataset.icon));
const lobby=$('#lobby'), battle=$('#battle'), modal=$('#modal');
const savedBots=loadData('botLevels',[]);
const savedLevel=i=>Number.isInteger(savedBots?.[i])&&diffs[savedBots[i]]?savedBots[i]:0;
const cpu=(hero,level=0)=>({hero,device:-1,level});
const playerNames=Profiles.names;
const escapeHTML=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const playerName=i=>playerNames[i]||'Spieler '+(i+1);
const hpValues=[400,850,1500,3000,5000];
const times=[60,90,120,180,0],speeds=[.75,1,1.15,1.3];
const lastRules=loadData('duration',{});
const cfg={tab:0,mode:0,stage:0,rounds:1,
  time:times.includes(lastRules.time)?lastRules.time:180,
  hp:hpValues.includes(lastRules.hp)?lastRules.hp:850,power:0,breakable:true,speed:1,
  slots:[{hero:0,device:0,level:0},...[1,2,3].map(i=>cpu(i,savedLevel(i)))],dummy:0};
let page=0,selected=0, tabKey=0, editKey=-1, toastTimer, arc=0, ladder=[], game=null, paused=false, currentModal='';
for(const [i,name] of playerNames.entries()){
  const saved=Profiles.get(name);
  if(saved)cfg.slots[i].hero=saved.hero
}
page=Math.floor(cfg.slots[0].hero/12);
const numPlayers=()=>cfg.tab?2:sizes[cfg.mode];
const teamMode=()=>!cfg.tab && cfg.mode===3;
const raid=()=>!cfg.tab&&cfg.mode===4;
const seatColor=i=>slotColors[raid()?Number(i===3):teamMode()?Math.floor(i/2):i];
const seat=i=>cfg.slots[i];
const human=i=>seat(i).device>=0;
const tag=i=>raid()&&i===3?'BOSS':human(i)?'P'+(i+1):cfg.tab===2?'BOT':cfg.tab===1&&i===1&&arc===4?'BOSS':'CPU';
const modeTitle=()=>['1 vs. 1','3 Spieler','Alle gg. alle','2 vs. 2','3 vs. Boss'][cfg.mode];
const dataAct=(a,i)=>'data-act="'+a+'" data-n="'+i+'"';
const img=(hero)=>heroImage(hero).src;
const isTraining=()=>cfg.tab===2;
const deviceName=d=>d<0?'CPU':(d<4?'Tastatur '+(d+1):'Gamepad '+(d-3));
function toast(text){
  clearTimeout(toastTimer);
  $('#toast').textContent=text;
  $('#toast').classList.add('show');
  toastTimer=setTimeout(()=>$('#toast').classList.remove('show'),2300);
}
function audioUpdate(){
  AudioFX.track(prefs.track);
  AudioFX.set(prefs.mute?0:prefs.sfx/100,prefs.mute?0:prefs.music/100);
  lobby.classList.toggle('quiet',prefs.mute||!prefs.music);
  const b=$('[data-act=sound]');
  b.innerHTML=icon(prefs.mute?'muted':'audio');
  b.title=prefs.mute?'Ton einschalten':'Ton ausschalten';
  saveData('prefs',prefs);
}
function profile(i,count){
  const h=roster[seat(i).hero],right=raid()?i===3:i>=count/2;
  return `<div class="slot ${right?'rightside':''} ${selected===i?'active':''}" style="--tint:${seatColor(i)};--element:${h.color};--i:${i}">
    <button class="art" ${dataAct('seat',i)} aria-label="${tag(i)} · ${h.name} auswählen"><img alt="" draggable="false" style="--eyes:${50+(eyeX[h.index]-50)*1.64}%;--flip:${Number(right)!==h.flip?-1:1}" src="${img(h.index)}"></button>
    <div class="profile">
      <button class="player" ${dataAct('player',i)}><b>${tag(i)}</b><span>${icon(human(i)?'pad':'cpu')}${human(i)?escapeHTML(playerName(i)):cfg.tab===2?['Passiv','Blocken','Aktiv'][cfg.dummy]:diffs[seat(i).level]}${icon('down')}</span></button>
      <button class="name ${h.name.length>7?"long":""}" ${dataAct('seat',i)}>${h.name}</button>
      <button class="element" ${dataAct('moves',i)}>${icon(h.icon)}${h.title}</button>
    </div></div>`;
}
function paintSelection(){
  const n=numPlayers();
  document.querySelectorAll('.slot').forEach((s,i)=>s.classList.toggle('active',i===selected));
  $('#players').innerHTML=cfg.tab===1?'':cfg.slots.slice(0,n).map((s,i)=>`<button ${dataAct('seat',i)} aria-pressed="${selected===i}" style="--tint:${seatColor(i)}" title="Kämpfer ${i+1} auswählen">${tag(i)}${!human(i)&&n>2&&tag(i)!=='BOSS'?' '+(i+1):''}</button>`).join('');
  $('#pages').innerHTML=['Originale','Legenden','Japan','Extra'].map((v,i)=>'<button '+dataAct('page',i)+' aria-pressed="'+(page===i)+'">'+v+'</button>').join('');
  $('#tiles').innerHTML=roster.slice(page*12,page*12+12).map(h=>{
    const ids=Array.from({length:n},(_,k)=>k).filter(k=>seat(k).hero===h.index);
    const i=ids.includes(selected)?selected:ids[0];
    return `<button ${dataAct('hero',h.index)} aria-label="${h.name}" title="${h.name}" class="tile ${i!=null?'picked':''} ${selected===i?'active':''}" style="--tint:${seatColor(i)||'#383942'}">
      <div><img draggable="false" alt="" src="${img(h.index)}"></div>
      <span>${ids.map(k=>'<b style="background:'+seatColor(k)+'">'+(ids.length>1?k+1:tag(k))+'</b>').join('')}</span></button>`
  }).join('');
}
function renderMenu(){
  $('#nav').innerHTML=['Versus','Arcade','Training'].map((text,i)=>`<button ${dataAct('tab',i)} aria-pressed="${cfg.tab===i}">${icon(['swords','trophy','target'][i])}${text}</button>`).join('');
  const n=numPlayers();
  $('#slots').className='size'+n+(raid()?' raid':'');
  $('#slots').innerHTML=Array.from({length:n},(_,i)=>profile(i,n)).join('');
  $('#split').hidden=n===3;
  $('#banner').innerHTML=cfg.tab===1?'<span>Arcade &nbsp; / &nbsp; Kampf '+(arc+1)+' von 5</span>':raid()?'<span>Team Blau &nbsp; / &nbsp; Boss</span>':teamMode()?'<span>Team Blau &nbsp; / &nbsp; Team Rot</span>':'';
  paintSelection();
  const cell=(a,ic,title,value)=>`<button class="cell" data-act="${a}">${ic.startsWith('<')?ic:icon(ic)}<span><small>${title}</small><b>${value}</b></span>${icon('down')}</button>`;
  const map=cfg.stage<0?icon('shuffle'):'<img alt="" src="'+stageImage(cfg.stage).src+'">';
  $('#bottom').innerHTML=(cfg.tab===0?cell('mode','swords',cfg.mode===2?'4 Spieler':'Spielmodus',modeTitle()):cfg.tab===1?cell('stats','trophy','Arcade','Bestleistungen'):cell('dummy','target','Training',['Passiv','Blocken','Aktiv'][cfg.dummy]))+
    cell(cfg.tab===1?'arcade':'map',map,'Arena',stages[cfg.stage]||'Zufällig')+
    cell(cfg.tab===1?'arcade':cfg.tab===2?'controls':'rules',cfg.tab===1?'cpu':cfg.tab===2?'pad':'sliders',cfg.tab===1?'Kampf '+(arc+1)+'/5':cfg.tab===2?'Tasten':'Regeln',cfg.tab===1?roster[seat(1).hero].name:cfg.tab===2?'Steuerung':cfg.hp+' HP <strong>·</strong> '+(cfg.time?cfg.time+' Sek.':'∞'))+
    (cfg.tab?'':'<button type="button" data-act="party" class="party">'+icon('user')+'<span>'+(typeof RoomLink==='undefined'?'Spieler':'Online')+' &amp; Profile</span></button>')+
    '<button class="start" data-act="start"><span>'+(cfg.tab===2?'Training starten':'Kampf starten')+'</span><svg viewBox="0 0 40 28"><path fill="currentColor" d="M1 0h10l10 14-10 14H1l10-14zM17 0h10l10 14-10 14H17l10-14z"/></svg></button>';
}
let selectionPulse=-1000;
function changeHero(h){
  page=Math.floor(h/12);seat(selected).hero=h;
  if(human(selected))Profiles.hero(playerNames[selected],h);
  selectionPulse=performance.now();
  if(cfg.tab===1 && ladder.includes(h)){
    const ix=ladder.indexOf(h);
    if(ix>=arc){ladder[ix]=pick(roster.filter(o=>!ladder.includes(o.index))).index;applyStage()}
  }
  const slots=$('#slots');
  if(cfg.tab===1)renderMenu();
  else{
    slots.children[selected].outerHTML=profile(selected,numPlayers());
    slots.children[selected].querySelector('.art').classList.add('enter');
    paintSelection();
  }
}
let beforeTab;
function changeTab(i){
  if(cfg.tab===i)return;
  if(cfg.tab){
    cfg.slots[1]=beforeTab.slot;cfg.stage=beforeTab.stage;
    if(human(1)&&cfg.slots.some((s,j)=>j!==1&&s.device===seat(1).device))
      seat(1).device=[0,1,2,3].find(d=>!cfg.slots.some(s=>s.device===d));
  }
  if(i){beforeTab={slot:seat(1),stage:cfg.stage};cfg.slots[1]=cpu(seat(1).hero)}
  cfg.tab=i;selected=arc=0;page=Math.floor(seat(0).hero/12);
  if(i===1)buildLadder();
  renderMenu();
}
function buildLadder(){
  const pool=roster.map(h=>h.index).filter(h=>h!==seat(0).hero);
  ladder=Array.from({length:5},()=>pool.splice(Math.floor(Math.random()*pool.length),1)[0]);
  arc=0;applyStage();
}
const arcadeLevels=()=>prefs.hardArcade?[0,1,2,3,4]:[0,0,1,1,2];
function applyStage(){cfg.stage=[0,5,1,6,7][arc];cfg.slots[1]=cpu(ladder[arc],arcadeLevels()[arc])}
// Rasterize the dry-brush VS emblem once, at 3× resolution.
function inkLogo(){
  const canvas=$('#ink'),c=canvas.getContext('2d');
  canvas.width=canvas.height=1200;
  c.scale(3,3);c.translate(200,200);c.rotate(-.1);
  let seed=2123;
  const rand=()=>((seed=seed*16807%2147483647)/2147483647);
  function streak(x,y,w,h,color){
    c.fillStyle=color;c.beginPath();c.moveTo(x,y);c.lineTo(x+w,y-h*.25);c.lineTo(x+w*.28,y+h);c.fill();
  }
  for(let j=0;j<2;j++){
    c.save(); c.rotate(j?-.7:-.17);
    for(let i=0;i<200;i++){
      const y=(rand()-.5)*153,x=(rand()-.5)*50,r=(rand()-.42)*80+100-Math.abs(y)*.65;
      streak(x-r,y,2*r,rand()*19+2,'#07080c');
      if(i%2)streak(x-r-20,y+3,r*2.8,rand()*4,'#07080c');
    }
    c.restore();
  }
  for(let i=0;i<430;i++){
    const a=rand()*Math.PI*2,r=rand()*88+56,x=r*1.18*Math.cos(a),y=r*.8*Math.sin(a);
    c.fillStyle='#06070b';c.beginPath();c.arc(x,y,rand()**4*6+.4,0,Math.PI*2);c.fill();
  }
  c.rotate(-.035);
  const vs=new Path2D('M-95 -46 L-68 -54 -65 -47 -61 -51 -60 -19 -53 -25 -58 -9 -56 11 Q-37 -19 6 -65 L-1 -51 19 -68 13 -55 26 -63 Q-21 -2 -44 52 L-48 45 -54 61 -75 52 -86 -6 -82 0 -88 -27 -90 -20 Z M89 -25 Q60 -37 27 -11 Q67 -5 72 9 C84 35 31 54 -23 55 L-10 49 -20 49 -10 41 -17 39 Q28 35 41 18 C27 11 -7 14 -6 -4 C-12 -28 41 -54 80 -56 L75 -53 97 -52 91 -47 103 -44Z');
  c.lineWidth=6;c.strokeStyle='#06070b';c.stroke(vs);c.fillStyle='#ffdf24';c.fill(vs);
  c.save();c.clip(vs);
  for(let i=0;i<340;i++)streak(rand()*205-100,rand()*125-66,rand()**3*35+1,rand()*1.9,'#0b0b0ed9');
  c.restore();
  for(let i=0;i<60;i++){
    const x=(rand()-.5)*235,y=(rand()-.5)*140;
    if(!c.isPointInPath(vs,600+x*3,600+y*3))streak(x,y,rand()*9,rand()*2.8,'#ffdf24');
  }
}
function sparks(){
  const canvas=$('#embers'),c=canvas.getContext('2d');
  let last=0;
  function run(ms){
    requestAnimationFrame(run);
    if(game || ms-last<32)return;
    last=ms;
    const w=canvas.clientWidth,h=canvas.clientHeight;
    if(w!==canvas.width||h!==canvas.height){canvas.width=w;canvas.height=h}
    c.clearRect(0,0,w,h);
    if(prefs.low||modal.open||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
    // Trace the seam on both sides of the VS emblem. The points move on a
    // slower clock than the particles so that the two arcs read as drawn lines.
    const n=numPlayers(),pulse=clamp(1-(ms-selectionPulse)/570,0,1);
    const phase=ms*.0034,breath=(.5+.5*Math.sin(phase))**4;
    c.save();c.globalCompositeOperation='lighter';
    if(n===2){
      const spread=Math.min(w*.09,h*.26);
      for(const sign of [-1,1]){
        const color=roster[seat(sign<0?0:1).hero].color;
        c.save();c.translate(w*.5,h*.5);c.scale(sign,sign);c.lineJoin='bevel';
        const power=.12+breath*.61+(selected===(sign<0?0:1)?pulse*.55:0);
        const bolt=new Path2D();
        for(let i=0;i<=30;i++){
          const u=i/30,a=i*87.2+Math.floor(ms/94)*.84;
          const x=w*.5*u*.195+spread*(.4*Math.sin(u*3.14)+.17*Math.sin(a)*Math.sin(3.14*u));
          const y=h*(-.52*u+.066*Math.sin(a*3.17)*Math.sin(3.14*u));
          bolt.lineTo(x,y);
          if(i%6===4){bolt.lineTo(x+spread*.36,y-h*.061);bolt.lineTo(x+spread*.22,y-h*.057);bolt.lineTo(x+spread*.59,y-h*.167);bolt.moveTo(x,y)}
        }
        for(const [line,alpha] of [[.12,.10],[.05,.32],[.016,.71]]){
          c.strokeStyle=line<.02?'#fff':color;c.lineWidth=Math.max(.55,line*spread);
          c.globalAlpha=clamp(alpha*power,0,1);c.stroke(bolt);
        }
        c.restore()
      }
    }
    if(pulse>0){
      const r=$('#slots').children[selected].getBoundingClientRect();
      const center=r.x+r.width/2,cy=h*.46,color=roster[seat(selected).hero].color;
      c.save();c.translate(center,cy);
      for(let i=0;i<55;i++){
        c.rotate(2.39996);
        const dist=(.19+(1-pulse)*.63+.075*Math.sin(i*172))*Math.min(h*1.4,r.width);
        c.globalAlpha=pulse*.62;c.fillStyle=i%4?color:'#fff';
        c.beginPath();c.moveTo(dist,0);c.lineTo(dist*1.29,1.6);c.lineTo(dist*1.73,0);c.closePath();c.fill()
      }
      c.restore();
    }
    c.restore();
    for(let i=0;i<75;i++){
      const s=i*31.9,p=(ms*.00024*(.6+i%5*.21)+s)%1,x=(.5+.5*Math.sin(s))*w+Math.sin(s*3)*p*120,y=(1-p)*h;
      const color=roster[seat(clamp(Math.floor(x/w*numPlayers()),0,numPlayers()-1)).hero].color;
      c.globalAlpha=Math.sin(p*Math.PI)*.85;c.fillStyle=i%3?color:'#fff';
      c.beginPath();c.ellipse(x,y,.6+i%3*.47,2+(i%6),x<w/2?.93:-.93,0,Math.PI*2);c.fill();
    }
  }
  requestAnimationFrame(run)
}
audioUpdate();AudioFX.scene('menu');renderMenu();inkLogo();sparks();

const btn=(action,text,n=0,cls='secondary')=>`<button class="${cls}" ${dataAct(action,n)}>${text}</button>`;
const options=(act,list,value)=>'<div class="opts">'+list.map((v,i)=>`<button class="option" ${dataAct(act,i)} aria-pressed="${i===value}">${v}</button>`).join('')+'</div>';
const title=s=>'<h3>'+s+'</h3>';
const foot=(text='Fertig')=>btn('close',text,0,'primary');
function panel(id,heading,content,wide=false,lock=false){
  const updating=modal.open&&currentModal===id;
  const scroll=updating?modal.scrollTop:0;
  const focus=updating&&modal.contains(document.activeElement)?document.activeElement.dataset:null;
  currentModal=id;
  modal.className=wide?'wide':'';
  modal.innerHTML='<div class="mhead"><h2 id="heading"><em></em>'+heading+'</h2>'+(lock?'':btn('close',icon('close'),0,'square'))+'</div><div class="mbody">'+content+'</div>';
  if(!modal.open)modal.showModal();
  const close=modal.querySelector('.mhead button');
  if(close)close.setAttribute('aria-label','Schließen');
  const match=focus?.act&&Array.from(modal.querySelectorAll('button')).find(b=>
    b.dataset.act===focus.act&&b.dataset.n===focus.n&&b.dataset.key===focus.key);
  (match||close)?.focus({preventScroll:true});
  modal.scrollTop=scroll;
}
function closePanel(){
  editKey=-1;
  if(currentModal==='result')return;
  if(currentModal==='career'||currentModal==='ranking'){
    const a=Career.back();
    if(!a)return;
    if(a!=='close'){clickAction(a,0);return}
  }
  if(typeof Room!=='undefined'&&Room.active){Room.closePanel();return}
  if(Party.close())return;
  if(currentModal==='music'&&paused)AudioFX.scene('pause');
  if(game&&paused){
    if(currentModal==='pause')resume();
    else pausePanel();
  }else{currentModal='';modal.close()}
}
function showMode(){
  const descriptions=['Zwei Kämpfer treten gegeneinander an.','Dreikampf. Nur einer bleibt stehen.','Hol dir den goldenen Kern für Ultimate und Nova. Im Finalduell starten beide mit voller Energie.','Kein Teamschaden. Startet beide Ultimates innerhalb von 1,2 Sekunden für ein Team-Finale.','Drei Helden gegen einen riesigen Boss mit dreifachen HP. Auch der Boss ist spielbar.'];
  panel('mode','Spielmodus',(typeof RoomLink==='undefined'?'':btn('party',icon('swords')+'Online · Alle gegen alle',0,'primary')+title('An diesem Gerät'))+modes.map((m,i)=>`<button class="choice" aria-pressed="${cfg.mode===i}" ${dataAct('chooseMode',i)}>
    <b>${['1 vs. 1','1 vs. 1 vs. 1','4 Spieler','2 vs. 2','3 vs. 1'][i]}</b><div>${m}<p>${descriptions[i]}</p></div>${icon(cfg.mode===i?'check':'next')}</button>`).join('')+
    '<p>Über die Spielerfelder am Porträt kannst du Freunde hinzufügen oder die CPU einstellen.</p>');
}
function showMaps(){
  panel('map','Arena wählen','<div class="maps">'+stages.map((name,i)=>`<button class="map" ${dataAct('chooseStage',i)} aria-pressed="${i===cfg.stage}"><img src="${stageImage(i).src}" alt=""><b>${name}</b></button>`).join('')+'</div>'+btn('chooseStage',icon('shuffle')+'Zufällige Arena',-1),true)
}
function botOptions(){
  if(cfg.tab||game?.options.online)return '';
  const bots=cfg.slots.slice(0,numPlayers()).filter(s=>s.device<0);
  if(!bots.length)return '';
  const level=bots.every(s=>s.level===bots[0].level)?bots[0].level:-1;
  return title(bots.length===1?'Bot-Stärke':'Alle Bots'+(level<0?' · einzeln eingestellt':''))+
    options('botGroup',diffs,level)
}
function setBotLevel(i,level){
  const s=seat(i);
  if(!s||s.device>=0||cfg.tab||game?.options.online||!diffs[level])return;
  s.level=level;
  saveData('botLevels',cfg.slots.map(s=>s.level));
  if(game){
    const f=game.units[i];
    f.level=f.seat.level=level;
    f.think=level===0 ? .78 : 0;f.bot={};f.inputs={};f.queue={}
  }
}
function showRules(){
  panel('rules','Kampfregeln',botOptions()+title('Erforderliche Siege')+options('rounds',['1 Sieg','2 Siege','3 Siege'],cfg.rounds-1)+
    title('Lebenspunkte pro Held<button type="button" class="marathon" data-act="marathon" title="5000 HP ohne Zeitlimit">'+icon('bolt')+'Marathon</button>')+options('hp',hpValues.map(h=>h+' HP'),hpValues.indexOf(cfg.hp))+
    title('Zeit pro Runde')+options('time',times.map(t=>t?t+' s':'∞'),times.indexOf(cfg.time))+
    title('Spieltempo')+options('speed',['75 %','100 %','115 %','130 %'],speeds.indexOf(cfg.speed))+
    title('Kräfte')+options('power',['Normal','Entfesselt','Schwerelos'],cfg.power)+
    '<p>'+['Fülle deine Ultimate, indem du Treffer landest oder einsteckst.','Techniken laden doppelt so schnell nach. Alle starten mit voller Energie und füllen sie schneller auf.','Weniger Schwerkraft, drei Luftsprünge und zwei Luftdashes für alle.'][cfg.power]+'</p>'+
    title('Plattformen')+options('breakable',['Stabil','Zerstörbar'],+cfg.breakable)+
    '<p>'+(cfg.time?'Bei Zeitablauf gewinnt die Seite mit den meisten verbleibenden Lebenspunkten.':'Ohne Zeitlimit. Die letzte verbleibende Seite gewinnt.')+(raid()?' Der Boss hat '+(cfg.hp*3)+' HP.':'')+'</p>'+foot(),true);modal.classList.add('rulesModal')
}
function gamepads(){
  try{return Array.from(navigator.getGamepads?.()||[])}catch{return []}
}
function playerPanel(i){
  if(i&&cfg.tab===1){showArcade();return}
  if(i&&isTraining()){dummyPanel();return}
  const d=seat(i).device;
  panel('player','Spieler '+(i+1)+' · '+roster[seat(i).hero].name,
    (i?options('controller',['Lokal','CPU'],+(d===-1)):'')+
    (d===-1?title('Schwierigkeit')+options('level',diffs,seat(i).level):`
      <label for="nickname">Spielername</label>
      ${Party.field(i,playerNames[i])}
      ${typeof CloudSave!=='undefined'&&CloudSave.available()?'<p class="saveHint">Beim Speichern und nach dem Kampf sichern wir dein Profil verschlüsselt auf dem Server.</p>':''}
      ${btn('profiles',icon('user')+'Profile wechseln',i)}
      <p>${useTouch()?i?'Weitere Spieler am selben Gerät brauchen ein Gamepad oder eine Tastatur. Für eigene Handys wählt „Online & Profile“.':'Du steuerst mit den Bildschirmtasten.':''}</p>
      ${title('Steuerung · Tastatur')}${options('device',[1,2,3,4].map(k=>'Set '+k),d)}
      ${title('Gamepads')}${options('pad',[0,1,2,3].map(k=>(gamepads()[k]?'● ':'')+'Pad '+(k+1)),d>=4?d-4:-1)}
      <p>Drücke eine Taste am Gamepad, damit der Browser es erkennt. Ein belegtes Gerät wird mit dem anderen Spieler getauscht.</p>`)+
    foot());modal.classList.add('partyDialog')
}
function dummyPanel(){
  panel('dummy','Trainingspartner',title('Verhalten')+options('dummy',['Passiv','Blocken','Aktiv'],cfg.dummy)+
    (cfg.dummy===2?title('Schwierigkeit')+options('botlevel',diffs,seat(1).level):'')+
    '<p>Ohne Zeitlimit. Gesundheit und Ultimate laden sich automatisch auf. Im Pausenmenü kannst du die Positionen zurücksetzen.</p>'+foot())
}
function showArcade(){
  panel('arcade','Arcade-Leiter',options('arcadeStrength',['Entspannt','Fordernd'],prefs.hardArcade?1:0)+'<p>Fünf Duelle mit steigender Schwierigkeit. Im letzten Kampf erwartet dich ein Boss mit mehr Leben. Du kannst verlorene Kämpfe wiederholen.</p>'+
    ladder.map((h,i)=>`<div class="ladder ${i===arc?'now':''}"><img src="${img(h)}" alt=""><b>${i+1}. ${roster[h].name}</b><span>${stages[[0,5,1,6,7][i]]}</span>${i<arc?icon('check'):i===4?'Boss':diffs[arcadeLevels()[i]]}</div>`).join('')+
    btn('newArcade',icon('shuffle')+'Neue Leiter')+foot())
}
const useTouch=()=>prefs.touch==='on'||prefs.touch==='auto'&&matchMedia('(pointer:coarse)').matches;
const touchKeys=['←','→','↑','↓','Dash','Hit','Stark','S1','S2','Ult','Block'];
function moveCommands(keys){
  if(keys===touchKeys&&prefs.simple)return ['Spezial · nah','Spezial · fern','Kombo + Spezial · nah','Kombo + Spezial · fern',
    'Luft · Spezial nah','Luft · Spezial fern','Ult','Nova','Block + Spezial'];
  return [keys[7],keys[8],keys[3]+' + '+keys[7],keys[3]+' + '+keys[8],'Luft · '+keys[7],'Luft · '+keys[8],keys[9],
    keys===touchKeys?'Nova':keys[7]+' + '+keys[8],keys[10]+' + '+keys[7]];
}
function getKeys(d){return d>=4?padLabels:bindings[d<0?seat(0).device>=0&&seat(0).device<4?seat(0).device:0:d].map(keyLabel)}
let previewMove=0, previewLoop=0;
function allMoves(hero){
  return [...hero.moves.slice(0,2),...Techniques.list(hero),hero.moves[2],...Nova.list(hero)]
}
function movesPanel(i){
  tabKey=i;
  const h=roster[seat(i).hero],keys=useTouch()&&(!i||!human(i))?touchKeys:getKeys(human(i)?seat(i).device:seat(0).device);
  const moves=allMoves(h);
  const commands=moveCommands(keys);
  panel('moves','Moveset · '+h.name,
    options('moves',cfg.slots.slice(0,numPlayers()).map((s,i)=>tag(i)+' · '+roster[s.hero].name),i)+
    '<div class="moveGrid"><div class="movelist">'+moves.map((m,j)=>`<button class="move" ${dataAct('preview',j)}><kbd>${commands[j]}</kbd><b>${m.name}</b></button>`).join('')+'</div>'+
    '<div class="demobox"><canvas id="demo" width="720" height="405" aria-label="Vorschau der Technik"></canvas><div id="demoInfo"></div></div></div>'+
    (keys===touchKeys&&prefs.simple?
      '<p>„Spezial“ wählt nach Abstand und Verfügbarkeit. Halte am Boden „Kombo“ für die zweite Variante. Blocke kurz vor einem Treffer und tippe für den Konter auf „Spezial“.</p>':
    '<p>Drücke beide Techniktasten für Nova. Für den Konter blockst du kurz vor einem Treffer und drückst Technik 1. Beide laden gemeinsam in sechs Sekunden nach. Im passiven Training kannst du den Konter direkt auslösen.</p>')+
    (!game?btn('testMove',icon('target')+'Mit '+h.name+' trainieren',i,'primary'):foot('Zurück zur Pause')),true);
  modal.classList.add('movesModal');
  demoTechnique(previewMove)
}
function demoTechnique(n){
  previewMove=n;
  const i=tabKey,h=roster[seat(i).hero],move=allMoves(h)[n];
  cancelAnimationFrame(previewLoop);
  modal.querySelectorAll('.move').forEach((b,k)=>b.setAttribute('aria-pressed',k===n));
  const kind=['Boden','Boden','Unten + Technik','Unten + Technik','Luft','Luft','Ultimate · Volle Energie','Nova · Beide Techniken','Konter · Perfekte Parade'][n];
  $('#demoInfo').innerHTML='<small>'+kind+'</small><b>'+move.name+'</b><p>'+move.info+'</p>';
  const canvas=$('#demo');
  let demo,prev=0,debt=0;
  function reset(){
    demo=new Fight({tab:2,dummy:0,rounds:1,stage:cfg.stage<0?0:cfg.stage,breakable:false,low:prefs.low,
      slots:[{...seat(i),device:0},{...seat(i===0?1:0),device:-1}]});
    const [a,b]=demo.units;
    demo.platforms=[];
    a.x=525;b.x=n===8?591:n===6?754:n===4?655:n%2?781:641;
    if(n===8){b.device=1;demo.options.dummy=2}
    a.energy=n===6?100:0;
    demo.elapsed=0;
  }
  function read(device){
    const t=demo.elapsed,air=n===4||n===5;
    if(n===8)return device?{light:t>.16&&t<.21}:{guard:t>.21&&t<.38,skill:t>.21&&t<.38};
    if(n===7)return {skill:t>.19&&t<.31,range:t>.19&&t<.31};
    if(air&&t>.1&&t<.18)return {jump:true};
    if(t<(air?.29:.22))return {};
    return n===6?{ult:true}:{down:n===2||n===3,skill:n%2===0,range:n%2===1&&t<.84}
  }
  function loop(ms){
    if(!modal.open||currentModal!=='moves'||!canvas.isConnected)return;
    if(!demo||demo.elapsed>(n>=6?2.5:1.85))reset();
    debt+=prev?Math.min(.08,(ms-prev)/1000)*.78:0;prev=ms;
    AudioFX.silent(()=>{
      while(debt>=dt){demo.step(dt,read);debt-=dt}
    });
    View.demo(demo,canvas);
    previewLoop=requestAnimationFrame(loop);
  }
  previewLoop=requestAnimationFrame(loop)
}
function assistOptions(){
  const key=useTouch()?'Kombo':escapeHTML(getKeys(seat(0).device)[5]);
  const touch=useTouch(),stick=touch&&prefs.simple&&prefs.joystick;
  const modes=touch?['Joystick','Pfeile','Klassisch']:['Einfach','Klassisch'];
  const mode=touch?(prefs.simple?(stick?0:1):2):(prefs.simple?0:1);
  return '<div class="assistBox">'+title('Steuerung')+options('assist',modes,mode)+
    (stick?'<p><b>Stick seitlich ziehen</b> zum Laufen, nach oben zum Springen. Halte rechts <b>Kombo</b>, um automatisch zum Gegner zu laufen und zuzuschlagen.</p>':
      prefs.simple?'<p><b>'+key+' halten</b> · Dein Held läuft zum nächsten Gegner und schlägt zu. Mit den Richtungstasten lenkst du selbst.</p>':
      '<p>Du steuerst jede Bewegung selbst.'+(useTouch()?' Die zwölf Tasten geben dir direkten Zugriff auf beide Techniken, Dash und schwere Schläge.':'')+'</p>')+
    '</div>'
}
function touchGuide(){
  const list=prefs.simple?[
    ...(prefs.joystick?[
      ['← →','Je weiter du ziehst, desto schneller läufst du.'],
      ['↑','Springen. Zurück zur Mitte und erneut hoch für den Doppelsprung.'],
      ['↓','Schneller fallen oder durch eine Plattform gleiten.']
    ]:[['← →','Laufen'],['↑','Springen, erneut für Doppelsprung']]),
    ['Block','Zum Schützen gedrückt halten'],
    ['Spezial','Wählt eine bereite Nah- oder Ferntechnik'],['Nova','Antippen, wenn die Taste blau leuchtet'],['Ult','Bei voller Energie antippen']
  ]:[['← → ↑ ↓','Laufen, springen und fallen'],['Hit','Für eine Kombo halten'],['Stark','Schwerer Schlag'],['Dash','Ausweichen'],['Block','Zum Schützen halten'],['S1 / S2','Technik 1 und 2'],['Nova','Nova-Angriff'],['Ult','Ultimate bei voller Energie']];
  return '<div class="touchGuide">'+list.map(([key,help])=>'<div><b>'+key+'</b><span>'+help+'</span></div>').join('')+'</div>'+
    (prefs.simple?'<p>Für einen Konter kurz vor dem Treffer blocken und <b>Spezial</b> antippen. Für die zweite Variante am Boden <b>Kombo</b> halten und <b>Spezial</b> antippen.</p>':'')
}
function controlsPanel(k=0,keyboard=false){
  tabKey=k;
  const keys=k===4?padLabels:bindings[k].map(keyLabel);
  if(useTouch()&&!keyboard){
    panel('controls','Steuerung',assistOptions()+touchGuide()+btn('keys',icon('pad')+'Tastatur & Gamepad',k)+foot());
    modal.classList.add('helperDialog');return
  }
  panel('controls','Steuerung',(useTouch()?btn('controls','Bildschirmtasten'):assistOptions())+options('keys',['Set 1','Set 2','Set 3','Set 4','Gamepad'],k)+
    '<p>'+(k===4?'Bewegen mit dem linken Stick. In der Auswahl mit A beitreten, mit ← und → die Figur wechseln. LB und RB wechseln den Spieler, LT und RT den Reiter. ↑ öffnet den Modus, ↓ die Arena, B das Spielerfeld. Y zeigt Techniken, X wählt zufällig. Start startet oder pausiert.':'Deutsche Tastatur. Klicke zum Ändern auf eine Taste. Im Menü wechseln 1–4 den Spieler, ← und → die Figur. M zeigt die Techniken, R wählt zufällig. Esc pausiert das Spiel.')+'</p>'+
    '<div class="keys">'+labels.map((s,i)=>`<div><span>${s}</span>${k===4?'<kbd>'+keys[i]+'</kbd>':btn('bind',editKey===i?'Taste …':keys[i],i,'binding '+(editKey===i?'armed':''))}</div>`).join('')+'</div>'+
    '<p class="extraMoves"><b>Nova</b> &nbsp; '+moveCommands(keys)[7]+' &nbsp; · &nbsp; <b>Konter bei Parade</b> &nbsp; '+moveCommands(keys)[8]+'</p>'+
    '<p>Halte Kombo für drei Treffer. Springe an einer Wand erneut. Springe nach einem schweren Treffer direkt hinterher. Blocke kurz vor einem Treffer für eine Parade. Block + Dash befreit dich nach zwei Kombotreffern (9 s Abklingzeit). Ein Dash bricht Angriffe ab. Probiere Techniken auch in der Luft und mit gedrückter Abwärtsrichtung.</p>'+
    '<p><b>Titanenfaust</b> · '+keys[3]+' + '+keys[6]+' am Boden, wenn dein Dash bereit ist. Die Faust schleudert einen Gegner durch die Arena. Ein schwerer Lufttreffer zerbricht instabile Plattformen und trifft Gegner im Umkreis.</p>'+
    '<p><b>Viererduell</b> · Lauf zum goldenen Kern für volle Energie und alle Spezialtechniken. Treffen dich mehrere Gegner dreimal in kurzer Folge, stößt du sie automatisch zurück. Im Finale bekommen beide ihre Ultimate.</p>'+
    '<p><b>Chaos</b> · Triff an der Wand mit dem dritten Komboschlag oder in der Luft mit Schwer. Abprallende Gegner können andere Gegner umwerfen. Drücke direkt vor dem Aufprall Block für einen Ausbruch mit „NOPE!“. F3 zeigt die Bildrate.</p>'+
    (k===1?'<p>Ohne Ziffernblock tauscht Set 2 die belegten Tasten mit den anderen Sets.</p>'+btn('laptop','Set 2 ohne Ziffernblock'):'')+
    (k!==4?btn('defaults','Alle Tasten zurücksetzen'):'')+foot(),true);
}
function setBinding(code){
  if(editKey<0)return;
  if(code!=='Escape'&&!/^(Key[A-Z]|Digit[0-9]|Numpad.+|ShiftLeft|ShiftRight|Space|Arrow(Left|Right|Up|Down)|Comma|Backslash|Backquote|BracketLeft|BracketRight|Minus|Equal|Period|Quote|Semicolon|IntlBackslash|Slash)$/.test(code)){
    modal.querySelector('.mbody p').textContent='Taste nicht verfügbar. Wähle eine Buchstaben-, Ziffern- oder Richtungstaste.';return;
  }
  if(code!=='Escape'){
    const old=bindings[tabKey][editKey];
    for(const row of bindings){const i=row.indexOf(code);if(i>=0)row[i]=old}
    bindings[tabKey][editKey]=code;saveData('keys',bindings);
    if(game)for(const s of game.roster)s.keys=getKeys(s.device);
  }
  editKey=-1;controlsPanel(tabKey,true);
}
// One line per two bars. Read the playback clock to stay in sync across loops.
function singAlong(){
  const panel=$('#lyric');
  if(!panel)return;
  const refrain=[['Hashire, kaze o kitte','Lauf mit dem Wind im Gesicht,'],['Hikari no saki e','dem Licht entgegen.'],['Hibike, mune no oku de','Sing laut, du Sehnsucht,'],['Moeru omoi','die tief in mir brennt.']];
  const verse=[['Yoru o koe','Durch die Nacht'],['Kimi no koe ga','dringt deine Stimme.'],['Boku no naka de','Sie wird in mir'],['Tsubasa ni naru','zu Flügeln.']];
  const bridge=[['Kimi ni','Möge mein Lied'],['Todoke','dich erreichen.'],['Tobe, motto','Flieg, immer'],['Takaku','höher!']];
  const lines=[refrain,null,verse,refrain,bridge,null,refrain];
  let last=-1;
  function update(){
    if(!panel.isConnected||!modal.open)return;
    const line=AudioFX.playing===5?Math.floor(AudioFX.position*175/480)%28:-2;
    if(last!==line){
      last=line;
      const [lyrics,caption]=lines[line>>2]?.[line%4]||['Hikari no Saki e',line<0?'Dem Licht entgegen':line<8?'Zwischenspiel':'Gitarrensolo'];
      panel.children[0].textContent=lyrics;
      panel.children[1].textContent=caption;
    }
    setTimeout(update,85)
  }
  update()
}
function musicPanel(){
  if(paused)AudioFX.scene('menu');
  const covers=[0,6,1,7,2,4,3];
  const genres=['Wechselt je nach Arena','J-Rock · 175 BPM','Drum & Bass · 175 BPM','Orchester & Taiko · 150 BPM','Koto & Klavier · 120 BPM','Opening · Japanischer Synth-Gesang · 175 BPM','Geige & Breaks · 150 BPM'];
  panel('music','Soundtrack','<div class="songs">'+[0,6,5,1,2,3,4].map(i=>
    '<button class="song" '+dataAct('track',i)+' aria-pressed="'+(i===prefs.track)+'">'+
    '<img src="'+stageImage(covers[i]).src+'" alt=""><span><b>'+AudioFX.tracks[i]+'</b><small>'+genres[i]+'</small></span>'+
    icon(i===prefs.track&&!prefs.mute&&prefs.music?'check':'play')+'</button>').join('')+'</div>'+
    '<label>Musik<output id="musicVal">'+prefs.music+' %</output><input type="range" min="0" max="100" data-volume="music" value="'+prefs.music+'"></label>'+
    (prefs.track===5?'<div id="lyric"><b></b><span></span></div>':'<p>Hör dir die Titel an. Die Musik reagiert auf Kombos, Ultimates und die letzte Lebensphase.</p>')+foot());
  singAlong();
}
function settingsPanel(){
  const slider=(key,label)=>`<label>${label}<output id="${key}Val">${prefs[key]} %</output><input type="range" min="0" max="100" data-volume="${key}" value="${prefs[key]}"></label>`;
  const toggle=(key,label)=>`<button class="toggle" data-act="pref" data-key="${key}" aria-pressed="${prefs[key]}">${label}<span></span></button>`;
  panel('settings','Einstellungen',assistOptions()+
    slider('sfx','Soundeffekte')+slider('music','Musik')+
    btn('music',icon('play')+'Soundtrack · '+AudioFX.tracks[prefs.track])+
    title('Grafik')+options('graphics',['Auto · 120 FPS','Details','Leicht'],prefs.low?2:prefs.full?1:0)+
    '<p>Auto passt Details und Auflösung an die Last an. Für 120 FPS brauchst du ein schnelles Gerät und einen Bildschirm mit mindestens 120 Hz.</p>'+
    (!game?btn('benchmark',icon('bolt')+'FPS-Test · 4 CPU · 10 s'):'')+
    toggle('fps','FPS anzeigen · F3')+toggle('smooth','Kurze Trefferpausen')+toggle('chaos','Chaos · Titanenfaust & Abpraller')+
    toggle('shake','Kamerawackeln')+toggle('numbers','Schadenszahlen')+toggle('blood','Blut & Körperteile')+
    (prefs.blood?toggle('fractures','Knochenbrüche · Röntgen & Ton'):'')+
    title('Touch-Steuerung')+options('touch',['Automatisch','An','Aus'],['auto','on','off'].indexOf(prefs.touch))+
    (!game?btn('stats',icon('trophy')+'Statistik & Erfolge'):'')+foot())
}
function statsPanel(){
  const record=Profiles.get(playerNames[0])?.stats??stats;
  const goals=[['Erster Sieg',record.wins,1],['Combo-Meister',record.combo,10],['Parade-Profi',record.parries,10],['Volle Kraft',record.ults,20],['Legende',record.clears,1],['Meister der 36',record.heroes.length,36]];
  panel('stats','Statistik & Erfolge',(playerNames[0]?Progress.bar(record):'')+'<p>Ergebnisse · '+escapeHTML(playerNames[0]||'Gerätebilanz')+'. Training zählt nicht.</p><div class="numbers">'+
    [['Kämpfe',record.played],['Siege',record.wins],['K. o.',record.kos],['Arcade',record.arcade+'/5']].map(([k,v])=>'<div><b>'+v+'</b><small>'+k+'</small></div>').join('')+'</div>'+
    (playerNames[0]?btn('statsSelf','Meine Kampfbilanz'):'')+btn('statsList',icon('trophy')+'Lokale Rangliste')+
    goals.map(([name,n,goal])=>`<div class="achievement ${n>=goal?'unlocked':''}">${icon('trophy')}<b>${name}</b><span>${n} / ${goal}</span></div>`).join('')+
    '<p>Schließe für „Legende“ alle fünf Arcade-Kämpfe ab. Gewinne für „Meister der 36“ mit allen Helden.</p>'+foot())
}
function pausePanel(){
  panel('pause','Pause',btn('resume',icon('play')+'Weiterkämpfen',0,'primary')+assistOptions()+botOptions()+btn('moves',icon('book')+'Moveset',0)+btn('controls',icon('pad')+'Tasten anzeigen')+
    (isTraining()?btn('dummy',icon('target')+'Trainingspartner'):'')+
    btn('settings',icon('settings')+'Einstellungen')+btn('restart',isTraining()?'Training zurücksetzen':'Kampf neu starten')+btn('leave','Zur Auswahl'));
}
// Genau eine Abrechnung pro abgeschlossenem Kampf. Wiederholung und
// Profilansicht können den Ergebnisbildschirm danach beliebig oft öffnen.
function settleMatch(me,cleared){
  const id=Profiles.matchId(),time=Math.floor(Date.now()/1000);
  const mode=game.options.online?'online':game.arcade?'arcade':game.raid?'raid':game.team?'team':'versus';
  const results=[];
  function award(record,f,personal){
    const victory=game.winner===f.team,draw=game.winner<0;
    record.played++;record.wins+=+victory;record.kos+=f.kos;record.combo=Math.max(record.combo,f.best);
    record.ults+=f.ults;record.parries+=f.parries;record.clears+=+(cleared&&victory);
    if(victory&&!record.heroes.includes(f.hero.id))record.heroes.push(f.hero.id);
    if(game.arcade&&victory)record.arcade=Math.max(record.arcade,game.options.arc+1);
    if(!personal)return;
    record.losses+=+(!victory&&!draw);record.draws+=+draw;
    if(!victory){record.lastBreak=time;record.streakStart=0}
    else if(!record.streak)record.streakStart=time;
    record.streak=victory?record.streak+1:0;
    record.bestStreak=Math.max(record.streak,record.bestStreak);
    record.damage+=f.damage;record.hits+=f.hits;
    record.bestDamage=Math.max(record.bestDamage,f.damage);
    record.rounds+=game.round;record.roundWins+=game.wins[f.team];
    if(game.options.online){record.onlinePlayed++;record.onlineWins+=+victory}
    const hero=f.hero.index;
    record.byHero[hero][0]++;record.byHero[hero][1]+=+victory;
    record.history.unshift({id,time,hero,stage:game.stage,mode,result:victory?'win':draw?'draw':'loss',
      damage:f.damage,kos:f.kos,combo:f.best})
  }
  award(stats,game.roster[me],false);
  globalThis.Sternpass?.punkt(game.roster[me].best);
  saveData('stats',stats);
  for(const f of game.roster){
    if(f.device<0||!f.profileId||game.options.online&&f.i!==me)continue;
    const was=Profiles.byId(f.profileId);
    if(!was)continue;
    const now=Profiles.recordId(f.profileId,f.hero.index,record=>award(record,f,true));
    if(!now)continue;
    results[f.i]={before:was.stats,after:now.stats};
    if(typeof CloudSave!=='undefined')CloudSave.enable(now.name)
  }
  return results
}
function scoreCards(){
  return '<div class="matchRecords">'+game.roster.map(f=>{
    const row=game.results[f.i],p=row&&Profiles.byId(f.profileId);
    if(!p)return '';
    const level=Progress.rank(row.after),xp=level.xp-Progress.rank(row.before).xp;
    const s=p.stats,quote=s.played?Math.round(s.wins*100/s.played):0;
    const info=typeof CloudSave!=='undefined'&&CloudSave.available()?CloudSave.info(p.name):null;
    const status=info?'<small data-cloud-status="'+f.profileId+'">'+escapeHTML(info.text)+'</small>':
      '<small>'+(Profiles.persistent?'Auf diesem Gerät gespeichert':'Nur für diese Sitzung')+'</small>';
    return '<button class="matchRecord" '+dataAct('matchStats',f.i)+'><img src="'+img(f.hero.index)+'" alt="">'+
      '<span><b>'+escapeHTML(p.name)+'</b><strong>'+s.wins+(s.wins===1?' Sieg':' Siege')+' · '+quote+' %</strong>'+
      '<small>Level '+level.level+' · +'+xp+' XP'+(s.streak>1?' · '+s.streak+' Siege in Folge':'')+'</small>'+status+'</span>'+icon('next')+'</button>'
  }).join('')+'</div>'
}
function result(){
  if(!game||game.practice||game.phase!=='done')return;
  const me=game.options.localSeat??0,s=game.roster[me];
  const won=game.winner===s.team,draw=game.winner<0;
  const champ=game.units.find(f=>f.team===game.winner);
  const next=game.arcade&&won&&arc<4,cleared=game.arcade&&won&&arc===4;
  if(!game.results){
    game.results=settleMatch(me,cleared);
    AudioFX.scene('result');AudioFX.play(won?'win':'lose')
  }
  const own=game.results[me];
  const board=game.rift?game.standings():game.roster.map(seat=>({seat}));
  const line=draw?'Unentschieden':game.team?(won?'Team Blau':game.raid?'Der Boss':'Team Rot')+' gewinnt':escapeHTML(champ.seat.profile||champ.hero.name)+' gewinnt';
  panel('result',cleared?'Arcade geschafft!':line,
    (champ?`<div class="victor"><img src="${img(champ.hero.index)}" alt=""><b>${escapeHTML(game.team?line:champ.seat.display)}</b></div>`:'')+
    '<div class="score"><small>Kämpfer</small><small>Runden</small><small>Schaden</small><small>Kombo</small><small>K. o.</small>'+
    board.map(({seat:f,rank})=>`<b style="color:${f.tint}">${rank?rank+'. ':''}${escapeHTML(f.display)}</b><span>${game.wins[f.team]}</span><span>${f.damage}</span><span>${f.best}</span><span>${f.kos}</span>`).join('')+'</div>'+
    (own?Progress.summary(own.before,own.after):'')+
    (game.options.online?btn('roomReturn','Zurück in den Raum',0,'primary'):
    btn(next?'nextArcade':cleared?'againArcade':'restart',next?'Nächster Kampf':cleared?'Neue Arcade-Leiter':game.arcade?'Nochmal versuchen':'Revanche',0,'primary'))+
    title('Gesamtbilanz')+scoreCards()+
    (game.options.online?btn('roomExit','Raum verlassen'):
    (Replay.length?btn('replay',icon('play')+'Letzte Sekunden ansehen'):'')+
    btn('leave','Zur Auswahl')),true,true)
}

function switchSlot(i){
  if(i===1&&cfg.tab===1){showArcade();return false}
  selected=i;page=Math.floor(seat(i).hero/12);
  paintSelection();return true
}
function assignDevice(d){
  const previous=seat(selected).device;
  const other=cfg.slots.find((s,i)=>s.device===d&&i!==selected);
  if(other)other.device=previous>=0?previous:[0,1,2,3].find(v=>!cfg.slots.some(s=>s.device===v));
  seat(selected).device=d;
  renderMenu();playerPanel(selected)
}
function clickAction(a,n,el){
  if(a.startsWith('career')&&Career.action(a,n,el))return;
  if(currentModal==='player'&&['controller','device','pad'].includes(a))Party.acceptLocal();
  const refresh=()=>{if(!game)renderMenu()};
  switch(a){
    case 'matchStats':Career.show(Profiles.byId(game.roster[n].profileId),'toResult');break;
    case 'toResult':result();break;
    case 'statsList':Career.board('stats');break;
    case 'statsSelf':Career.show(Profiles.get(playerNames[0]),'stats');break;
    case 'replay':Replay.open();break;
    case 'playback':Replay.toggle();break;
    case 'replaySpeed':Replay.cycleSpeed();break;
    case 'endReplay':Replay.close();break;
    case 'tab':changeTab(n);break;
    case 'page':page=n;paintSelection();break;
    case 'hero':changeHero(n);break;
    case 'seat':switchSlot(n);break;
    case 'player':if(switchSlot(n))playerPanel(n);break;
    case 'controller':
      if(n)seat(selected).device=-1;
      else if(!human(selected))seat(selected).device=[selected,0,1,2,3].find(d=>!cfg.slots.some(s=>s.device===d));
      renderMenu();playerPanel(selected);break;
    case 'level':setBotLevel(selected,n);renderMenu();closePanel();break;
    case 'botGroup':
      for(let i=1;i<numPlayers();i++)if(!human(i))setBotLevel(i,n);
      if(game)pausePanel();else{renderMenu();showRules()}
      break;
    case 'arcadeStrength':
      prefs.hardArcade=!!n;saveData('prefs',prefs);
      applyStage();renderMenu();showArcade();break;
    case 'device':case 'pad':assignDevice((a==='pad'?4:0)+n);break;
    case 'random':changeHero(pick(roster.filter(h=>h.index!==seat(selected).hero)).index);break;
    case 'mode':showMode();break;
    case 'chooseMode':cfg.mode=n;selected=0;page=Math.floor(seat(0).hero/12);renderMenu();closePanel();break;
    case 'map':showMaps();break;
    case 'chooseStage':cfg.stage=n;renderMenu();closePanel();break;
    case 'rules':showRules();break;
    case 'marathon':case 'time':case 'power':case 'speed':case 'rounds':case 'breakable':case 'hp':
      if(a==='marathon'){cfg.hp=5000;cfg.time=0}
      else cfg[a]=({time:times,power:[0,1,2],speed:speeds,rounds:[1,2,3],breakable:[false,true],hp:hpValues})[a][n];
      saveData('duration',{time:cfg.time,hp:cfg.hp});showRules();renderMenu();break;
    case 'dummy':case 'botlevel':
      if(currentModal==='dummy'){
        if(a==='botlevel')seat(1).level=n;else cfg.dummy=n;
        if(game){
          const bot=game.units[1];
          game.options.dummy=cfg.dummy;
          bot.level=bot.seat.level=seat(1).level;
          bot.think=bot.level===0 ? .78 : 0;bot.bot={};bot.inputs={};bot.queue={}
        }
        refresh()
      }
      dummyPanel();break;
    case 'stats':statsPanel();break;
    case 'arcade':showArcade();break;
    case 'newArcade':buildLadder();renderMenu();showArcade();break;
    case 'controls':editKey=-1;controlsPanel(Math.min(4,seat(0).device));break;
    case 'assist':
      if(useTouch()){
        prefs.simple=n!==2;
        if(prefs.simple)prefs.joystick=n===0
      }else prefs.simple=n===0;
      saveData('prefs',prefs);editKey=-1;
      if(game){clearKeys();configureTouch()}
      if(currentModal==='roomPause')Room.showPause();
      else if(currentModal==='pause')pausePanel();
      else if(currentModal==='settings')settingsPanel();
      else controlsPanel(tabKey);
      break;
    case 'keys':editKey=-1;controlsPanel(n,true);break;
    case 'bind':editKey=n;controlsPanel(tabKey,true);break;
    case 'laptop':{
      // Keep every binding unique, swapping any key already assigned elsewhere.
      const compact='ArrowLeft ArrowRight ArrowUp ArrowDown ShiftRight KeyM Comma KeyP BracketLeft BracketRight Period'.split(' ');
      compact.forEach((code,i)=>{
        const old=bindings[1][i];
        for(const row of bindings){const j=row.indexOf(code);if(j>=0)row[j]=old}
        bindings[1][i]=code;
      });
      editKey=-1;saveData('keys',bindings);
      if(game)for(const s of game.roster)s.keys=getKeys(s.device);
      controlsPanel(1,true);break
    }
    case 'defaults':bindings=defaults.map(r=>r.slice());saveData('keys',bindings);editKey=-1;
      if(game)for(const s of game.roster)s.keys=getKeys(s.device);
      controlsPanel(tabKey,true);break;
    case 'preview':demoTechnique(n);break;
    case 'moves':movesPanel(el.dataset.n==null?selected:n);break;
    case 'testMove':{
      const hero=seat(n).hero,opponent=seat(n?0:1).hero;
      changeTab(2);selected=0;seat(1).hero=opponent;changeHero(hero);
      renderMenu();closePanel();startFight();break
    }
    case 'music':musicPanel();break;
    case 'track':prefs.track=n;prefs.mute=false;if(!prefs.music)prefs.music=68;audioUpdate();musicPanel();break;
    case 'sound':prefs.mute=!prefs.mute;audioUpdate();break;
    case 'settings':settingsPanel();break;
    case 'benchmark':Benchmark.run();break;
    case 'graphics':case 'touch':case 'pref':{
      const key=el.dataset.key;
      if(a==='graphics'){prefs.full=n===1;prefs.low=n===2;FramePacer.reset()}
      else if(a==='touch')prefs.touch=['auto','on','off'][n];else prefs[key]=!prefs[key];
      if(game){
        game.options.smooth=prefs.smooth;game.options.chaos=prefs.chaos;game.options.numbers=prefs.numbers;game.options.low=prefs.low;game.options.blood=prefs.blood;
        game.options.fractures=prefs.fractures;
        if(!prefs.blood)game.ink=null;
        if(!prefs.blood||!prefs.fractures)game.fractures.length=0;
        configureTouch()
      }
      saveData('prefs',prefs);settingsPanel();break
    }
    case 'full':
      if(document.fullscreenElement)document.exitFullscreen();
      else if(document.documentElement.requestFullscreen)document.documentElement.requestFullscreen().catch(()=>toast('Vollbild ist in diesem Browser gesperrt.'));
      else toast('Vollbild wird hier nicht unterstützt.');
      break;
    case 'start':case 'restart':startFight();break;
    case 'nextArcade':arc++;applyStage();startFight();break;
    case 'againArcade':buildLadder();startFight();break;
    case 'pause':pause();break;
    case 'resume':resume();break;
    case 'leave':if(game.arcade&&arc===4&&game.winner===0&&game.phase==='done')buildLadder();leaveFight();break;
    case 'close':closePanel();break;
    default:Party.action(a,n);
  }
}
document.addEventListener('pointerdown',()=>AudioFX.unlock());
document.addEventListener('click',e=>{
  const b=e.target.closest('[data-act]');
  if(!b)return;
  AudioFX.play(b.dataset.act==='close'?'back':b.dataset.act==='start'?'ready':'select');
  clickAction(b.dataset.act,Number(b.dataset.n)||0,b)
});
document.addEventListener('pointerover',e=>{
  if(e.pointerType==='mouse'&&e.target.closest('.tile,nav button,.start')&&!e.target.closest('button').contains(e.relatedTarget))AudioFX.play('hover')
});
modal.addEventListener('cancel',e=>{e.preventDefault();closePanel()});
modal.addEventListener('click',e=>{
  if(e.target===modal){
    const r=modal.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)closePanel()
  }
});
modal.addEventListener('input',e=>{
  if(e.target.id==='roomCode')e.target.value=e.target.value.toUpperCase().replace(/[^A-Z]/g,'');
  if(e.target.id==='nickname')$('#nameError').textContent='';
  const key=e.target.dataset.volume;
  if(key){
    prefs[key]=Number(e.target.value);prefs.mute=false;
    $('#'+key+'Val').textContent=prefs[key]+' %';audioUpdate()
  }
});
