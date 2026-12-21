// Die Audiouhr führt. Die Bühne liest den tatsächlichen Spielstand aus derselben Uhr.
(() => {
'use strict';

const styles = {
  akustik: {
    name:'Akustik', key:'G-Dur', scale:[55,57,59,62,64,67], chords:['G','D','Em','C'],
    calls:[[0,2,3,4,3],[3,4,3,2,1],[2,0,2,3,4],[4,3,1,2,0]],
    bass:[31,38,40,36], kicks:[0,4], snares:[2,6], low:[0,4,7], piano:[0,2,3,5,6,7],
    feel:'Die Klaviernoten wandern durch den Akkord. Zwischen den Basstönen bleibt Platz für eine kurze Melodie.'
  },
  blues: {
    name:'Blues', key:'A-Moll', scale:[57,60,62,64,67,69], chords:['A7','D7','A7','E7'],
    calls:[[0,1,2,1,0],[2,3,4,3,2],[3,4,5,4,3],[4,3,2,0,3]],
    bass:[33,38,33,40], kicks:[0,3,4], snares:[2,6], low:[0,2,4,6], piano:[0,3,5,6],
    feel:'Im Shuffle dauert die erste Achtel doppelt so lang wie die zweite. Auf A sieben reibt sich das C der Gitarre mit dem Cis im Klavier.'
  },
  rock: {
    name:'Rock', key:'E-Moll', scale:[52,55,57,59,62,64], chords:['Em','C','G','D'],
    calls:[[0,0,1,2,0],[1,2,3,1,0],[4,4,3,2,1],[2,3,4,3,2]],
    bass:[28,36,31,38], kicks:[0,3,4,5], snares:[2,6], low:[0,1,3,4,5,7], piano:[0,3,4,7],
    feel:'Die Snare betont die Zwei und die Vier. Wie klingt dein Motiv, wenn es eine Achtel vor der Snare beginnt?'
  },
  latin: {
    name:'Latin', key:'D-Moll', scale:[50,53,55,57,60,62], chords:['Dm7','Gm7','Am7','Dm7'],
    calls:[[0,1,3,2,0],[2,3,4,1,2],[3,4,5,4,3],[5,4,3,1,0]],
    bass:[38,31,33,38], kicks:[0,5], snares:[3,6], low:[0,3,6], piano:[0,3,6],
    feel:'Die Klavierakzente teilen acht Achtel in drei, drei und zwei. Eine lange Note über dem zweiten Akzent lässt den Rhythmus der Band durchscheinen.'
  }
};
const voicings = {
  G:[55,59,62,67],D:[54,57,62,66],Em:[55,59,64,67],C:[55,60,64,67],
  A7:[55,57,61,64],D7:[54,57,60,62],E7:[56,59,62,64],
  Dm7:[53,57,60,62],Gm7:[53,55,58,62],Am7:[55,57,60,64]
};
const levels = {
  start:{name:'Einstieg', hits:[0,2,4], tones:[0,1,4], tip:'Die drei Töne passen auf eins, zwei und drei. Auf der Vier bleibt Zeit zum Atmen.'},
  plus:{name:'Aufbau', hits:[0,2,3,5], tones:[0,1,2,4], tip:'Für eine eigene Antwort kann der Rhythmus gleich bleiben und nur der letzte Ton wechseln.'},
  pro:{name:'Profi', hits:[0,1,3,4,7], tones:[0,1,2,3,4], tip:'Der letzte Ton liegt auf der Achtel vor der Eins. Wie verändert sich die Spannung, wenn du ihn über den Taktwechsel hältst?'}
};
const modes = {
  echo:{name:'Wechselspiel', text:'Die Gitarre spielt einen Takt vor, im nächsten antwortest du auf demselben Akkord.'},
  jam:{name:'Freier Jam', text:'Die acht Takte laufen in Schleife. Du kannst frei spielen oder die Sologitarre dazuholen.'},
  concert:{name:'Konzert', text:'Zwei Runden vor virtuellem Publikum. Nach acht Takten übernimmst du das Solo für die zweite Runde.'}
};
const tracks = {bass:'Bass', drums:'Schlagzeug', keys:'Klavier', lead:'Sologitarre'};
const names = ['C','Cis','D','Dis','E','F','Fis','G','Gis','A','Ais','H'];
const pitch = m => names[m%12];
const openStrings=[64,59,55,50,45,40];
function fret(m) {
  const i=openStrings.findIndex(o=>o<=m);
  return ['e','H','G','D','A','E'][i]+' · '+(m-openStrings[i]);
}
function solo(mode,bar) {
  return mode === 'jam' || (mode === 'concert' ? bar < 8 : bar % 2 === 0);
}

function instruments(ctx,enabled) {
  const out = ctx.createDynamicsCompressor();
  out.threshold.value = -12;
  out.ratio.value = 4;
  // Spitzen von Anschlag und Kick überlagern sich gelegentlich vor der Kompression.
  const master=ctx.createGain();
  master.gain.value=.5;
  out.connect(master);
  master.connect(ctx.destination);
  const buses = {};
  for (const k of Object.keys(tracks)) {
    const bus = ctx.createGain();
    bus.gain.value = enabled[k] ? 1 : 0;
    bus.connect(out);
    buses[k] = bus;
  }
  const noise = ctx.createBuffer(1, Math.ceil(ctx.sampleRate*.3),ctx.sampleRate);
  const data = noise.getChannelData(0);
  for (let i=0;i<data.length;i++) data[i]=Math.random()*2-1;
  function play(source,dest,t,d,v,attack=.004) {
    const gate = ctx.createGain();
    gate.gain.setValueAtTime(0,t);
    gate.gain.linearRampToValueAtTime(v,t+attack);
    gate.gain.exponentialRampToValueAtTime(.00001,t+d);
    source.connect(gate);
    gate.connect(dest);
    source.start(t);
    source.stop(t+d);
  }
  function tone(dest,freq,t,d,v,wave='sine',bend=0) {
    const src=ctx.createOscillator();
    src.type=wave;
    src.frequency.setValueAtTime(freq,t);
    if (bend) src.frequency.exponentialRampToValueAtTime(bend,t+.065);
    play(src,dest,t,d,v);
  }
  function air(dest,t,d,v,cut) {
    const src=ctx.createBufferSource(), high=ctx.createBiquadFilter();
    src.buffer=noise;
    high.type='highpass';
    high.frequency.value=cut;
    high.connect(dest);
    play(src,high,t,d,v,.001);
  }
  function guitar(m,t,d,dest=out) {
    if (globalThis.BeatGuitar) globalThis.BeatGuitar.play(ctx,dest,m,t,d);
    else tone(dest,440*2**((m-69)/12),t,d,.3,'triangle');
  }
  function step(style,level,mode,i,t,q) {
    if (i < 0) {
      if (i%2===0) tone(out,i===-8?1250:880,t,.095,.19);
      return;
    }
    const s=styles[style], part=levels[level], bar=Math.floor(i/8), slot=i%8, pair=Math.floor(bar/2)%4;
    const chord=voicings[s.chords[pair]];
    const hz=m=>440*2**((m-69)/12);
    if (s.kicks.includes(slot)) tone(buses.drums,148,t,.38,.54,'sine',48);
    if (s.snares.includes(slot)) {
      air(buses.drums,t,.245,style==='rock'?.32:.19,1150);
      tone(buses.drums,181,t,.18,.155,'sine',137);
    }
    air(buses.drums,t,slot===7?.19:.088,slot%2?.082:.122,6500);
    const b=s.low.indexOf(slot);
    if (b>=0) {
      const jump=style==='blues'?[0,4,7,bar%2?10:9][b]:b===0?0:slot===7?12:slot===4||slot===3?7:0;
      const f=hz(s.bass[pair]+jump);
      const dur=Math.min(1.45, ((s.low[b+1]??8)-slot)*q*.7);
      tone(buses.bass,f,t,dur,.31,'triangle');
      tone(buses.bass,2*f,t,dur*.6,.087);
    }
    const j=s.piano.indexOf(slot);
    if (j>=0) {
      const arp=style==='akustik';
      const notes=arp?[chord[[0,2,3,1,2,3][j]]]:chord;
      notes.forEach((m,n)=>{
        const f=hz(m), at=t+.006*n, v=(slot===0?1:.8)*(arp?.22:.11);
        const dur=q*(arp?2.8:style==='latin'?1.12:1.7);
        tone(buses.keys,f,at,dur,v);
        tone(buses.keys,2.002*f,at,dur*.63,v*.47);
        tone(buses.keys,3.006*f,at,dur*.28,v*.28);
      });
    }
    const hit=part.hits.indexOf(slot);
    if (enabled.lead && hit>=0 && solo(mode,bar)) {
      const next=part.hits[hit+1]??(level==='start'?6:8);
      const swing=n=>n/2+(style==='blues' && n%2?1/6:0);
      guitar(s.scale[s.calls[pair][part.tones[hit]]],t,(swing(next)-swing(slot))*q*.84,buses.lead);
    }
  }
  function applause(t,energy) {
    for(let i=0;i<energy*32;i++) {
      const at=t+Math.random()*.8;
      air(out,at,.11,.08,850);
      air(out,at+.014,.13,.06,1400);
    }
  }
  return {step,guitar,applause, mute(key,on){
    buses[key].gain.setTargetAtTime(on?1:0,ctx.currentTime,.009);
  }};
}
function drawBandStage(canvas,beat,energy,on,playing) {
  const ctx=canvas.getContext('2d'), w=canvas.clientWidth, h=canvas.clientHeight;
  if(!ctx||!w||!h)return;
  const dpr=Math.min(2,globalThis.devicePixelRatio||1);
  if(canvas.width!==Math.round(w*dpr))canvas.width=Math.round(w*dpr);
  if(canvas.height!==Math.round(h*dpr))canvas.height=Math.round(h*dpr);
  const scale=Math.min(canvas.height/240,canvas.width/480), W=canvas.width/scale, H=canvas.height/scale;
  const floor=H-51, ink='#0a1319', dark='#132329', mint='#71efd4', amber='#ffc580', lime='#cdf882';
  const t=playing?beat*Math.PI:0, sin=Math.sin, glow=(x,y,r,col)=>{
    const g=ctx.createRadialGradient(x,y,0,x,y,r);
    g.addColorStop(0,col);g.addColorStop(1,col.slice(0,7)+'00');box(x-r,y-r,2*r,2*r,g);
  };
  function box(x,y,a,b,c){ctx.fillStyle=c;ctx.fillRect(x,y,a,b);}
  function dot(x,y,r,c,ry=r){ctx.beginPath();ctx.ellipse(x,y,r,ry,0,0,2*Math.PI);ctx.fillStyle=c;ctx.fill();}
  function line(c,r,...p){
    ctx.strokeStyle=c;ctx.lineWidth=r;ctx.beginPath();ctx.moveTo(p[0],p[1]);
    for(let i=2;i<p.length;i+=2)ctx.lineTo(p[i],p[i+1]);
    ctx.stroke();
  }
  ctx.save();ctx.setTransform(scale,0,0,scale,W*scale/2,0);ctx.lineCap='round';ctx.lineJoin='round';
  box(-W/2,0,W,H,ink);
  glow(0,floor-42,W*.7,'#376a6477');
  for(let x=-W/2;x<W/2;x+=22){
    const y=floor-58-27*sin(x*.073)-20*sin(x*.114+t*.5);
    box(x,y,4,floor-y,'#77ead628');box(x,y,4,2,'#99ffed77');
  }
  const colors=[mint,amber,lime,mint], voices=['bass','drums','lead','keys'];
  for(let i=0;i<4;i++){
    const x=W*(i-1.5)*.24, lamp=x*1.16+sin(t*.25+i)*20, c=colors[i];
    ctx.globalAlpha=on[voices[i]]?1:.18;
    const g=ctx.createLinearGradient(lamp,0,x,floor);
    g.addColorStop(0,c+'85');g.addColorStop(.45,c+'3c');g.addColorStop(1,c+'11');
    ctx.beginPath();ctx.moveTo(lamp-6,13);ctx.lineTo(lamp+6,13);ctx.lineTo(x+W*.14,floor);
    ctx.lineTo(x-W*.14,floor);ctx.closePath();ctx.fillStyle=g;ctx.fill();
    glow(x,floor-72,114,c+'4b');glow(lamp,14,48,c+'88');
    dot(lamp,12,11,ink,7);dot(lamp,16,8,c,3);dot(lamp,16,5,'#fffbed',2);
  }
  ctx.globalAlpha=1;
  for(let i=1;i<=54;i++)dot(W*(sin(i*167.67)*.49),floor*(.5+.42*sin(i*24.3+t*.04)),.85,'#e8ffed76');
  box(-W/2,floor,W,51,'#162a2c');box(-W/2,floor+10,W,41,ink);
  for(let i=0;i<4;i++){
    const role=voices[i], active=on[role], c=active?colors[i]:'#728582', m=active&&playing?1:0;
    const sway=m*sin(t+i*.52), nod=m*sin(2*t+i), x=W*(i-1.5)*.24;
    ctx.save();ctx.translate(x,floor);
    dot(0,2,50,active?c+'33':'#192c2d',6);dot(0,2,38,ink,3);
    if(role==='lead')ctx.scale(-1,1);
    const drummer=role==='drums', keys=role==='keys', y=drummer?-66:-100;
    const a=3*sway,b=y+2*nod;
    line(ink,11,-18,0,-13,-33,0,y+26,15,-32,20,0);
    line(dark,6,-25,0,-17,0);line(dark,6,19,0,26,0);
    line(ink,29,0,y+36,a,b+11);
    line(c,2,a-12,b+5,a-9,b+29);line(c,2,a+7,b+2,a,b+12,a-6,b+3);
    line('#9f6553',8,a,b+3,a,b-6);
    dot(a,b-12,10,'#e0a177',12);dot(a-2,b-19,12,ink,8);
    dot(a-9,b-14,5,ink,8);line(c,2,a-11,b-22,a-3,b-26,a+7,b-24);
    if(role==='lead')dot(a-11,b-9,6,ink,12);
    if(drummer){
      for(const s of [-1,1]){
        const hit=nod*s*8;
        line(ink,8,s*12,b+8,s*24,b+23,s*27,b+12+hit);
        line(amber,2,s*27,b+12+hit,s*12,b+2+hit);
        line(ink,3,s*42,-2,s*42,-55);dot(s*42,-55+hit*.14,16,amber,2.5);
        box(s*24-11,-40,22,14,dark);box(s*24-11,-40,22,3,c);
      }
      dot(0,-22,25,ink);dot(0,-22,22,c);dot(0,-22,20,dark);dot(0,-22,7,ink);
    }else if(keys){
      for(const s of [-1,1]){
        line(ink,5,s*28,0,-s*27,-50);line(ink,9,s*12,b+9,s*26,b+29,s*15+5*sway,-56);
        dot(s*15+5*sway,-56+nod*s*2,5,'#dfa579');
      }
      box(-40,-56,80,14,ink);box(-39,-46,78,2,c);
      for(let k=-37;k<38;k+=5)box(k,-55,4,5,'#e8f4df');
    }else{
      line(ink,9,a+12,b+9,19,b+26,27,b+20);line(c,3,a+10,b+4,-12,b+42);
      ctx.save();ctx.translate(-5,y+40);ctx.rotate(-.42+.04*sway);
      const len=role==='bass'?65:55;
      line(ink,7,-2,0,len,0);line(amber,3,len-6,-1,len+2,-1);
      dot(-8,0,14,c,17);dot(6,0,12,c,12);dot(0,0,6,dark);
      line('#fdf5cd',1,-10,1,len,1);dot(35+sway*5,0,5,'#dfa579');
      ctx.restore();line(ink,9,a-12,b+9,-27,b+26,-8,y+39+nod*5);dot(-8,y+39+nod*5,5,'#dfa579');
    }
    ctx.restore();
  }
  if(energy)for(let row=0;row<2;row++)for(let i=0;i<W/21+2;i++){
    const x=-W/2+21*i+7*sin(i*67+row), y=floor+19+row*18+6*sin(i*44)+energy*2*sin(t+i);
    const c=row?'#060d11':'#102024';
    if(energy===2&&i%3!==0)for(const s of [-1,1]){
      const v=x+17*s+4*sin(t+i), u=y-27+5*sin(t*2+i);
      line(c,5,x,y+11,x+14*s,y-5,v,u);dot(v,u,3,c);
      line(c,1.7,v,u,v-2,u-5);line(c,1.7,v,u,v+2,u-5);
    }
    dot(x,y-1,8,'#72b6a988',9);dot(x,y,8,c,9);dot(x,y+22,17,c,16);
  }
  ctx.restore();
}

globalThis.mountBeatBand=function(root,api) {
  const options=obj=>Object.entries(obj).map(([id,o])=>'<option value="'+id+'">'+o.name+'</option>').join('');
  const picker=(id,name,obj)=>'<label>'+name+'<select class="band-'+id+'">'+options(obj)+'</select></label>';
  root.innerHTML=`
    <section class="band-room" aria-label="Begleitband">
      <div class="band-top">
        <h2>Deine Band</h2>
        <div class="band-picks">
          ${picker('mode','Spielweise',modes)}
          ${picker('style','Stil',styles)}
          ${picker('level','Solostimme',levels)}
        </div>
      </div>
      <div class="band-grid">
        <div class="band-deck">
          <canvas class="band-stage" aria-hidden="true"></canvas>
          <div class="band-view">
            <div><small class="band-where"></small><strong class="band-cue"></strong></div>
            <div class="band-pulse" aria-hidden="true"><i>1</i><i>2</i><i>3</i><i>4</i></div>
          </div>
          <div class="band-chart" aria-label="Akkorde in acht Takten"></div>
          <div class="band-actions">
            <button type="button" class="band-go">Band starten</button>
            <label class="band-speed"><input class="band-bpm" type="range" min="45" max="180" step="1" aria-label="Tempo in Schlägen pro Minute"><output class="band-speedval"></output></label>
          </div>
          <div class="band-mix" role="group" aria-label="Aktive Spuren">
            ${Object.entries(tracks).map(([id,name])=>'<button type="button" data-band-track="'+id+'">'+name+'</button>').join('')}
          </div>
          <div class="band-audience">
            <label>Publikum <select class="band-energy"><option value="0">Leerer Saal</option><option value="1">Jazzclub</option><option value="2">Festival</option></select></label>
            <button type="button" class="band-cheer">Applaus</button>
          </div>
        </div>
        <section class="band-study" aria-label="Improvisation">
          <div class="band-caption">Improvisieren</div>
          <h3 class="band-key"></h3>
          <p class="band-task"></p>
          <div class="band-scale"></div>
          <small>Töne zum Anspielen · Saite und Bund in Standardstimmung. Die Null steht für eine leere Saite.</small>
          <div class="band-exercise">
            <strong class="band-motif"></strong>
            <div class="band-pattern" aria-label="Achtel im Takt"></div>
            <p class="band-hint"></p>
          </div>
          <p class="band-feel"></p>
          <button type="button" class="band-say">Übung vorlesen</button>
        </section>
      </div>
      <p class="band-result" role="status"></p>
      <small>Vier Schläge zählen ein. Die markierten Spuren spielen mit. Der Verlauf hält vollständige Durchgänge fest. Die Band hört dabei nicht mit.</small>
    </section>`;
  const el=id=>root.querySelector('.band-'+id);
  const mode=el('mode'),style=el('style'),level=el('level'),energy=el('energy'),speed=el('bpm');
  const stage=el('stage'),start=el('go'),chart=el('chart'),scale=el('scale'),result=el('result');
  const mix=[...root.querySelectorAll('[data-band-track]')], pulse=[...el('pulse').children];
  const initial=(obj,value,fallback)=>Object.hasOwn(obj,value)?value:fallback;
  mode.value=initial(modes,api.target,'echo');
  style.value=initial(styles,api.style,'akustik');
  level.value=initial(levels,api.level,'start');
  speed.value=Number(api.bpm)||88;
  const enabled={bass:true,drums:true,keys:true,lead:true};
  const motion=matchMedia('(prefers-reduced-motion: reduce)');
  const events=new AbortController();
  const listen=(target,type,handler)=>target.addEventListener(type,handler,{signal:events.signal});
  let ctx=null,band=null,live=false,closed=false,round=null,timer=null,cheerTimer=null;
  let current=-9,cheering=false;
  function paint(beat=0) {
    const lead=enabled.lead && (current<0 || solo(mode.value,Math.floor(current/8)));
    drawBandStage(stage,beat,cheering?2:+energy.value,{...enabled,lead},live && !motion.matches);
  }
  function tickLabel() {
    el('speedval').textContent=speed.value+' BPM';
  }
  function markup(index) {
    const s=styles[style.value], part=levels[level.value], active=index>=0;
    const bar=active?Math.floor(index/8):0, pair=Math.floor(bar/2)%4, slot=active?index%8:0;
    const count=mode.value==='concert'?16:8;
    const lead=enabled.lead && solo(mode.value,bar);
    const when=active?'Takt '+(bar%count+1)+' / '+count:'Einzählen';
    el('where').textContent=live?when+' · '+s.chords[pair]:modes[mode.value].name+' · '+count+' Takte';
    el('cue').textContent=!live?'Start auf '+s.chords[0]:!active?(index>=-2?'Noch ein Schlag':'Noch '+Math.ceil(-index/2)+' Schläge'):
      lead?(mode.value==='jam'?'Mit der Gitarre':'Gitarre spielt vor'):
      mode.value==='echo' && bar%2?'Deine Antwort':'Dein Solo';
    pulse.forEach((p,i)=>p.classList.toggle('band-now',live && i===Math.floor((index+8)%8/2)));
    [...chart.children].forEach((c,i)=>{
      if(active && i===bar%8) c.setAttribute('aria-current','step');
      else c.removeAttribute('aria-current');
    });
    const noteAt=i=>s.scale[s.calls[pair][part.tones[i]]];
    const hit=part.hits.indexOf(slot);
    [...scale.children].forEach((b,i)=>b.classList.toggle('band-mark',active && hit>=0 && s.scale[i]===noteAt(hit)));
    el('motif').textContent=(active && !lead?'Dein Motiv auf ':'Beispiel für ')+s.chords[pair];
    [...el('pattern').children].forEach((b,i)=>{
      const k=part.hits.indexOf(i);
      b.textContent=k<0?'·':pitch(noteAt(k));
      b.classList.toggle('band-now',active && i===slot);
    });
  }
  function refreshMix() {
    mix.forEach(b=>b.setAttribute('aria-pressed',String(enabled[b.dataset.bandTrack])));
    el('cheer').disabled=energy.value==='0';
    markup(current);
    paint();
  }
  function setup() {
    const s=styles[style.value];
    result.textContent='';
    tickLabel();
    el('task').textContent=modes[mode.value].text;
    el('key').textContent=s.key+'-Pentatonik';
    el('hint').textContent=levels[level.value].tip;
    el('feel').textContent=s.feel;
    scale.innerHTML=s.scale.map(m=>'<button type="button" aria-label="'+pitch(m)+' auf Saite '+fret(m).replace(' · ',', Bund ')+'"><b>'+pitch(m)+'</b><small>'+fret(m)+'</small></button>').join('');
    chart.innerHTML=s.chords.flatMap((c,i)=>[0,1].map(j=>'<div><small>'+(i*2+j+1)+'</small><b>'+c+'</b></div>')).join('');
    el('pattern').innerHTML='<b></b>'.repeat(8);
    refreshMix();
  }
  function changeMode() {
    enabled.lead=mode.value!=='jam';
    energy.value=mode.value==='concert'?'2':'1';
    setup();
  }
  function busy(state) {
    live=state;
    for(const picker of [style,level,mode,el('say')]) picker.disabled=state;
    start.textContent=state?'Stopp':'Band starten';
    start.classList.toggle('band-stop',state);
  }
  function stop(message='') {
    clearInterval(timer);
    clearTimeout(cheerTimer);
    cheering=false;
    round=null;
    if(ctx && ctx.state!=='closed') ctx.close().catch(()=>{});
    ctx=band=null;
    if(closed) return;
    current=-9;
    busy(false);
    result.textContent=message;
    markup(current);
    paint();
  }
  async function withAudio(run) {
    let local=ctx;
    try {
      if(!ctx) {
        local=ctx=new AudioContext();
        band=instruments(ctx,enabled);
      }
      if(ctx.state!=='running') await ctx.resume();
      if(ctx===local && !closed) run();
    } catch {
      if(!closed && ctx===local) stop('Kein Ton verfügbar. Bitte die Audioausgabe des Browsers prüfen.');
    }
  }
  function clap() {
    cheering=true;
    band.applause(ctx.currentTime,+energy.value);
    paint();
    clearTimeout(cheerTimer);
    cheerTimer=setTimeout(()=>{cheering=false;paint();},1100);
  }
  function report(r) {
    if(r.reported) return;
    r.reported=true;
    const count=mode.value==='concert'?16:8;
    const label=modes[mode.value].name+' · '+styles[style.value].name;
    const tempo=r.min===r.max?r.max+' BPM':r.min+' bis '+r.max+' BPM';
    const detail=count+' Takte · '+levels[level.value].name+' · '+tempo;
    api.record({skill:'band',label,bpm:+speed.value,detail});
  }
  function advance() {
    const r=round, now=ctx.currentTime;
    if(r.done) {
      if(now>=r.done) stop('Konzert beendet. Zwei Runden mit je acht Takten sind gespielt.');
      return;
    }
    if(now-r.at>.2) {
      stop('Die Wiedergabe wurde unterbrochen. Ein Neustart zählt wieder vier Schläge ein.');
      return;
    }
    // Kurzer Vorlauf schützt vor Verzögerungen der Oberfläche. Tempoänderungen
    // wirken ab der nächsten noch nicht geplanten Achtel auch im Shuffle.
    while(r.next<r.limit && r.at<now+.135) {
      const i=r.next++, bpm=+speed.value, q=60/bpm;
      const length=q*(style.value==='blues' && i>=0?(i%2?1/3:2/3):.5);
      if(i>=0) {r.min=Math.min(r.min,bpm);r.max=Math.max(r.max,bpm);}
      band.step(style.value,level.value,mode.value,i,r.at,q);
      r.queue.push({i,t:r.at,length});
      r.at+=length;
    }
    while(r.queue.length && r.queue[0].t<=now) r.visible=r.queue.shift();
    if(r.visible) {
      const {i,t,length}=r.visible;
      if(i!==current) {
        current=i;
        markup(i);
        if(i===64 && mode.value==='jam') {
          report(r);
          result.textContent='Acht Takte geschafft. Der Jam läuft bis zum Stopp weiter.';
        }
      }
      if(!motion.matches || r.painted!==i) {
        paint((i+(now-t)/length)/2);
        r.painted=i;
      }
    }
    if(r.next===r.limit && now>=r.at) {
      report(r);
      if(mode.value==='concert' && +energy.value) {
        r.done=now+1.12;
        el('cue').textContent='Finale';
        clap();
      } else stop(mode.value==='concert'?'Konzert beendet. Sechzehn Takte gespielt.':'Vier Runden gespielt. Wie klang deine letzte Antwort?');
    }
  }
  function play() {
    if(live) {stop('Band gestoppt.'); return;}
    api.say('');
    busy(true);
    result.textContent='';
    current=-8;
    markup(-8);
    withAudio(()=>{
      const limit=mode.value==='jam'?Infinity:mode.value==='concert'?128:64;
      round={next:-8,limit,at:ctx.currentTime+.08,queue:[],min:Infinity,max:0};
      timer=setInterval(advance,32);
      advance();
    });
  }
  listen(start,'click',play);
  listen(speed,'input',tickLabel);
  listen(mode,'change',changeMode);
  listen(style,'change',setup);
  listen(level,'change',setup);
  listen(energy,'change',()=>{cheering=false;refreshMix();});
  listen(el('cheer'),'click',()=>withAudio(clap));
  listen(el('say'),'click',()=>api.say([el('task'),el('hint'),el('feel')].map(e=>e.textContent).join(' ')));
  listen(scale,'click',e=>{
    const i=[...scale.children].indexOf(e.target.closest('button'));
    if(i>=0) {
      const m=styles[style.value].scale[i];
      withAudio(()=>band.guitar(m,ctx.currentTime,.78));
    }
  });
  for(const button of mix) listen(button,'click',()=>{
    const k=button.dataset.bandTrack;
    enabled[k]=!enabled[k];
    if(band) band.mute(k,enabled[k]);
    refreshMix();
  });
  listen(document,'visibilitychange',()=>{
    if(document.hidden && ctx) stop('Band beim Verlassen der Bühne gestoppt.');
  });
  const observer=new ResizeObserver(()=>{if(!closed)paint();});
  observer.observe(stage);
  changeMode();
  return {close(){
    if(closed)return;
    closed=true;
    events.abort();
    observer.disconnect();
    stop();
    root.replaceChildren();
  }};
};
})();
