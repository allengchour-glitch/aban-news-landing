// Fixed-step simulation. The browser, canvas and hardware input are kept out of this file.
const FLOOR=622, WALL=41;
const cooldowns={skill:2.35,range:2.75,dash:.57,nova:6};
const coreDelay=1.1,coreDuration=8;
// Bedenkzeit in Sekunden und Wahrscheinlichkeiten pro Entscheidung.
// Alle Stufen verwenden dieselben Treffer, Lebenspunkte und Abklingzeiten.
const botLevels=[
  {delay:.255,pause:.14},
  {delay:.31,pause:.23,ult:.17,nova:.03,close:.13,approach:.26,range:.16,dash:.12},
  {delay:.125,pause:.08,ult:.58,nova:.123,close:.20,approach:.42,range:.34,dash:.22},
  {delay:.082,pause:.02,ult:.58,nova:.157,close:.20,approach:.42,range:.43,dash:.22},
  {delay:.055,pause:.01,ult:.62,nova:.19,close:.24,approach:.5,range:.5,dash:.3}
];
// Im Kampf zählen nur die Eingaben und der Startwert des Raums. Audio,
// Partikel und andere lokale Effekte dürfen unabhängig Math.random nutzen.
function matchRandom(seed){
  if(!Number.isInteger(seed))return Math.random;
  let state=seed>>>0;
  return ()=>{
    state=(Math.imul(state,1664525)+1013904223)>>>0;
    return state/4294967296
  }
}
// Normierte Vektoren vermeiden die Umrechnung über atan2 und zurück.
// Die wenigen festen Winkel und Dämpfungen runden wir einheitlich auf
// Float32, da die letzten Bits der Math-Funktionen je Browser abweichen.
const CombatMath={
  hypot:(x,y)=>Math.sqrt(x*x+y*y),
  sin:a=>Math.fround(Math.sin(a)),
  cos:a=>Math.fround(Math.cos(a)),
  damping:(base,dt)=>Math.fround(Math.pow(base,dt)),
  direction(dx,dy){
    const length=CombatMath.hypot(dx,dy);
    return length?[dx/length,dy/length,length]:[1,0,0]
  }
};
class Fight{
  constructor(options){
    this.options=options;
    this.random=matchRandom(options.seed);
    this.practice=options.tab===2;
    this.arcade=options.tab===1;
    this.raid=options.tab===0&&options.mode===4;
    this.float=options.power===2;
    this.turbo=options.power===1;
    this.team=this.raid||options.tab===0&&options.mode===3;
    this.roster=options.slots.map((s,i)=>({
      ...s, i, hero:roster[s.hero],team:this.raid?Number(i===3):this.team?Math.floor(i/2):i,
      damage:0,hits:0,kos:0,parries:0,best:0,ults:0
    }));
    this.goal=options.rounds;
    this.wins=[0,0,0,0];
    this.stage=options.stage;
    this.round=0;
    this.t=0;
    this.winner=null;this.zoom=1;this.cameraX=640;this.cameraY=360;
    this.roundStart();
  }
  roundStart(){
    this.round++;
    this.phase=this.practice?'play':'intro';
    this.count=2.4;
    this.time=this.options.time||Infinity;
    this.elapsed=this.stop=this.shake=this.light=this.dark=this.slowmo=0;
    const four=this.options.tab===0&&this.options.mode===2&&this.roster.length===4;
    this.rift=four&&(!this.options.online||this.options.rift===true)
      ?{opened:0,next:4.5,core:null,duel:false,notice:null,hits:[[],[],[],[]]}:null;
    this.links=[null,null];this.attempts=new Set();this.ink=null;this.fractures=[];this.fx=[];this.shots=[];this.events=[];this.ghosts=[];this.callout=null;
    this.platforms=Stage.layout(this.stage);
    this.units=this.roster.map((seat,i)=>{
      const n=this.roster.length,x=this.raid?[160,320,480,1000][i]:([[],[],[325,955],[190,640,1090],[154,424,856,1126]])[n][i];
      const boss=this.raid&&i===3||this.arcade&&i===1&&this.options.arc===4;
      const maxHP=(this.options.hp||850)*(boss?this.raid?3:1.5:1);
      return {
        i,seat,device:seat.device,hero:seat.hero,team:seat.team,level:seat.level,boss,
        color:seat.hero.color,x,y:FLOOR,vx:0,vy:0,dir:x>640?-1:1,ground:true,
        pose:'idle',progress:0,platform:null,air:this.float?3:1,airDash:this.float?2:1,
        hp:maxHP,red:maxHP,maxHP,awakened:false,energy:this.practice||this.turbo?100:boss?60:25,
        combo:0,chain:0,action:null,cd:{dash:0,skill:0,range:0,nova:0},guard:0,block:false,riposte:null,
        inv:0,flash:0,stun:0,frozen:0,armor:0,raidPhase:0,boost:0,step:0,stepTime:0,drop:0,coyote:0,
        inputs:{},queue:{},bot:{},think:seat.device<0&&seat.level===0 ? .78 : 0,ghost:0,clones:0,death:0,quiet:0,
        rebound:null,bowling:null,bounceCD:0,lastHit:null,parry:0,guardLock:0,escape:0,pressure:0,chase:0
      }
    });
    if(!this.practice)AudioFX.play('tick');
  }
  target(f,front=false){
    let best,d=Infinity;
    for(const g of this.units)if(g.team!==f.team&&g.hp>0){
      const distance=CombatMath.hypot(g.x-f.x,(g.y-f.y)*1.3)+(front&&(g.x-f.x)*f.dir<0?160:0);
      if(distance<d){d=distance;best=g}
    }
    return best
  }
  effect(type,x,y,color,duration=.3,more={}){
    this.fx.push({type,x,y,color,duration,life:duration,...more});
  }
  word(f,text,c=f.color){this.effect('text',f.x,f.y-145,c,.68,{text})}
  impact(x,y,color,dir,size=1,second=null){
    if(!this.options.low)this.effect('fracture',x,y,color,second?.52:.33,{size,dir,second});
  }
  nova(f,g,kind){
    f.queue.skill=f.queue.range=0;
    if(f.cd.nova>0||!g?.hp||f.team===g.team)return;
    f.cd.nova=cooldowns.nova;f.parry=0;f.block=false;
    f.dir=Math.sign(g.x-f.x)||f.dir;
    const move=Nova.list(f.hero)[kind];
    if(this.practice&&f.i===0){
      this.lastTechnique={index:7+kind,t:this.t};
      this.attempts.add(7+kind)
    }
    this.effect('signature',f.x,f.y-182,f.color,.91,{move:move.name,kind});
    this.effect('sigil',f.x,f.y-54,f.color,.38,{size:92});
    this.dark=Math.max(this.dark,kind?.23:.31);
    this.rumble(5,.037);
    if(kind)this.word(f,'KONTER!','#ffde28');
    AudioFX.play(kind?'counter':'nova');
    Nova.cast(this,f,g,kind)
  }
  burst(x,y,color,strength=1){
    this.effect('spark',x,y,color,.18,{size:strength,angle:Math.random()*3});
    this.effect('ring',x,y,color,.27,{size:strength*64});
    for(let i=0;i<(this.options.low?5:14)*strength;i++){
      const a=Math.random()*Math.PI*2,s=(100+Math.random()*560)*strength;
      this.effect('chip',x,y,i%4?color:'#fff',.14+Math.random()*.31,{vx:s*Math.cos(a),vy:s*Math.sin(a),size:Math.random()*3+1})
    }
  }
  rumble(intensity,stop=0,light=0){
    this.shake=Math.max(this.shake,intensity);
    this.stop=Math.max(this.stop,this.options.smooth&&stop<.11?Math.min(.019,stop*.42):stop);
    this.light=Math.max(this.light,light);
  }
  later(delay,fn){this.events.push({delay,fn})}
  chip(x,y,w,h,damage=1){
    if(!this.options.breakable)return;
    for(const p of this.platforms)if(p.hp>0&&x+w>p.x&&x-w<p.x+p.w&&Math.abs(y-p.y)<h){
      p.hp-=damage;
      const broken=p.hp<=0;
      if(broken){AudioFX.play('break');this.rumble(7)}
      for(let i=0;i<(broken?30:6);i++){
        this.effect('debris',p.x+Math.random()*p.w,p.y,'#383849',.5+Math.random()*.4,
          {vx:Math.random()*300-150,vy:Math.random()*-270,size:4+Math.random()*10});
      }
    }
  }
  // Rein lokale Trefferbilder. Weder die Zufallsfolge des Raums noch die
  // Trefferpausen, Bewegungen oder Lebenspunkte hängen von dieser Option ab.
  fracture(g,part,dir,kind,priority){
    if(!this.options.blood||this.options.fractures===false)return;
    const previous=this.fractures.findIndex(e=>e.i===g.i);
    const ko=kind==='shatter';
    if(previous>=0){
      const old=this.fractures[previous];
      if(!ko&&(old.ko||old.age<(kind==='crunch'?.12:priority>old.priority?.21:.49)))return;
      this.fractures.splice(previous,1)
    }
    // Maximal eine Nahaufnahme zur selben Zeit. Die anderen Treffer bleiben
    // am jeweiligen Kämpfer sichtbar, auch bei vier gleichzeitigen Novas.
    const focus=this.fractures.find(e=>e.focus);
    const show=!focus||priority>focus.priority||focus.age>.42;
    if(focus&&show)focus.focus=false;
    // Die freie Seite einmal beim Einschlag wählen. So bleibt die Tafel
    // beim Hochwerfen und selbst bei einem Kamerawechsel an ihrem Platz.
    let panelX=640,best=Infinity;
    if(show)for(const x of [303,640,977]){
      let cost=0;
      for(const unit of this.units){
        if(!unit.hp&&unit!==g)continue;
        const dx=Math.abs(640+(unit.x-this.cameraX)*this.zoom-x);
        const dy=Math.abs(360+(unit.y-58-this.cameraY)*this.zoom-270);
        const gap=Math.max(0,1-dx/435);
        cost+=gap*(unit===g?4:1)*(1+Math.max(0,2-dy/125))
      }
      if(cost<best){best=cost;panelX=x}
    }
    this.fractures.push({i:g.i,part,dir,ko,priority,focus:show,age:0,panelX,
      size:(this.units.length>2?.84:1)*(ko?1.19:1),
      duration:ko?.79:kind==='crunch'?.45:.55,
      tint:g.seat.tint||g.color,seed:g.i*67+Math.floor(this.t*120)});
    AudioFX.play(kind)
  }
  hit(f,g,dmg,kx,ky,opts={}){
    if(g.hp<=0||g.inv>0||f.team===g.team)return false;
    const dir=opts.dir||Math.sign(g.x-f.x)||f.dir;
    const x=g.x-dir*16,y=g.y-53,ultimate=!!opts.ult;
    let hard=opts.hard||dmg>=15;
    if(g.block&&!ultimate){
      const parried=g.parry>0;
      this.effect('ring',x,y,'#fff',.18,{size:62});
      AudioFX.play('block');
      if(parried){
        this.word(g,'PARADE!','#ffde28');
        g.inv=.16;g.energy=Math.min(100,g.energy+17);g.seat.parries++;
        this.rumble(4.5,.085);
        if(f.hp&&!g.cd.nova)g.riposte={source:f,deadline:this.t+.12,armed:!!g.inputs.skill||g.queue.skill>0||g.counterIntent>this.t};
        this.impact(x,y,g.color,-dir,.77,f.color);
        if(!opts.ranged && f.hp>0){
          f.stun=.39;f.action=null;f.vx=-dir*310;f.block=false;
        }
        return false
      }
      g.guard+=hard?.53:.26;
      if(g.guard<1){
        g.vx=dir*kx*.32;g.energy=Math.min(100,g.energy+4);
        this.rumble(2,.014);return false
      }
      this.word(g,'GEBROCHEN!','#ffbb54');g.guardLock=1.2;g.guard=0;g.block=false;
    }
    const damage=Math.max(1,Math.round(dmg*f.hero.power*(f.boost>0&&!ultimate?1.2:1)));
    const real=Math.min(g.hp,damage);
    g.pressure=g.quiet>.77?1:g.pressure+1;
    g.hp-=real;g.lastHit=f;g.quiet=0;
    const ko=!g.hp;
    const crush=this.options.chaos&&(ko||opts.crusher||hard&&(damage>=29||ultimate&&damage>=20||f.combo>=5&&f.chain>0));
    if(this.options.blood){
      InkFX.hit(this,f,g,damage,dir,hard,ultimate,ko);
      if(crush)InkFX.crush(this,g,dir,ko);
      if(ko||hard&&!g.armor&&!g.action?.super&&!opts.freeze){
        const part=ko&&ultimate?'skull':opts.crusher||ultimate?'ribs':
          ky>=700?'leg':opts.launch||ky<-620?'skull':kx>=450?'arm':'ribs';
        this.fracture(g,part,dir,ko?'shatter':'fracture',ko?4:crush||ultimate?2:1)
      }
    }
    if(crush){
      this.effect('recoil',g.x,g.y-49,f.color,ko?.79:.42,{dir,ko});
      if(ko||opts.crusher){
        this.dark=Math.max(this.dark,ko?.65:.36);
        this.effect('shock',g.x,g.y-49,f.color,ko?.72:.46,{dir,ko});
        this.chip(g.x,g.y-16,ko?158:91,ko?121:62,ko?3:1)
      }
      if(!ko){this.rumble(11,.09,.13);AudioFX.play('crusher')}
    }
    f.seat.damage+=real;f.seat.hits++;
    g.energy=Math.min(100,g.energy+damage*(this.turbo?.81:.53));
    if(this.raid&&g.boss&&g.hp){
      if(g.hp<=g.maxHP*(.75-.25*g.raidPhase)){
        g.raidPhase++;g.energy=100;g.boost=5;
        g.cd.skill=g.cd.range=0;
        this.raidBurst(g);
      }
      if(g.pressure>=6&&!g.armor){
        g.armor=.61;g.pressure=0;
        this.effect('ring',g.x,g.y-62,g.color,.45,{size:167});
      }
    }
    if(g.hp>0&&g.hp<=g.maxHP*.25&&!g.awakened){
      g.awakened=true;g.energy=100;g.boost=9;g.cd.nova=g.cd.skill=g.cd.range=g.cd.dash=0;
      this.effect('pillar',g.x,g.y,g.color,.84,{size:106,height:600});
      this.effect('sigil',g.x,g.y-52,g.color,.89,{size:169});
      this.word(g,'ENTFESSELT!','#ffe339');this.rumble(12,.09,.13);AudioFX.play('ascend');
    }
    if(!ultimate&&(!f.boost||this.turbo))f.energy=Math.min(100,f.energy+damage*(this.turbo?1.05:.68)+2);
    if(f.chain<=0)f.combo=0;
    f.chain=.83;f.combo++;
    f.seat.best=Math.max(f.seat.best,f.combo);
    if(opts.launch){f.chase=.37;f.juggle=g}
    if(!g.action?.super&&!g.armor){
      g.action=null;g.block=false;g.vx=dir*kx;g.vy=ky;
      if(ky<0)g.ground=false;
      g.stun=opts.stun??(hard?.3:.205);
      if(opts.freeze){g.frozen=.46;g.stun=.46;g.vx=0}
      g.rebound=g.bowling=null;
      if(this.options.chaos&&g.hp&&hard&&!opts.freeze&&!opts.bowling&&!g.bounceCD){
        // Only finishers with real knockback prime a bounce. A new hit replaces it.
        const ground=ky>=700;
        if(ground||kx>=450){
          g.rebound={source:f,ground,dir,until:this.t+.5};
          if(!ground)g.vx*=1.27;
          else g.ground=false
        }
      }
      g.step=0;g.stepTime=0;
      g.dir=-dir;g.pose='hurt';g.progress=0;
    }
    g.flash=.095;
    this.burst(x,y,f.color,hard?1.42:.8);
    if(!g.hp||hard||f.combo===5||f.combo===10)this.impact(x,y,f.color,dir,!g.hp?1.85:ultimate?1.17:.84);
    if(this.options.numbers)this.effect('number',x+dir*24,y-40,hard?'#ffe358':'#fff',.55,{text:damage,dir,hard});
    this.rumble(hard?8.5:4.2,opts.fast?.024:hard?.082:.048,hard?.1:0);
    if(!crush)AudioFX.play(hard?'smash':'hit');
    if(g.hp<=0){
      if(this.options.chaos){
        AudioFX.play('overkill');
        this.effect('comic',g.x,g.y-144,'#ff423d',.79,{text:ultimate?'KABOOM!':f.combo>=8?'MEGA-KOMBO!':f.combo>4?'ZACK!':'BÄM!',dir,finisher:true});
        this.effect('rifts',g.x,g.y-58,f.color,.46,{dir,finisher:true});
      }
      g.rebound=g.bowling=null;
      g.action=null;g.stun=0;g.boost=0;g.frozen=0;g.pose='ko';g.block=false;
      g.vx=dir*520;g.vy=-440;g.ground=false;g.death=.001;
      f.seat.kos++;this.rumble(15,.11,.28);this.burst(x,y,'#fff',2);AudioFX.play('ko');
      // Kurzer Zeitlupen-Moment am K. o. Die Dauer läuft über die feste
      // Schrittzahl ab, bleibt also im Online-Lockstep synchron.
      this.slowmo=Math.max(this.slowmo,.34);
      if(this.rift){
        g.outAt=this.elapsed;
        f.multi=this.elapsed-f.lastKO<=2?f.multi+1:1;
        f.lastKO=this.elapsed;
        this.rift.notice={kind:'ko',at:this.t,who:f.i,out:g.i,multi:f.multi}
      }
    }else if(this.rift&&!this.rift.duel&&!g.escape){
      // Erst nach mehreren Treffern verschiedener Gegner aus der Zange befreien.
      const hits=this.rift.hits[g.i];
      while(hits.length&&this.t-hits[0].at>1.1)hits.shift();
      hits.push({at:this.t,from:f.i});
      if(hits.length>=3&&g.stun&&hits.some(h=>h.from!==f.i)){
        hits.length=0;
        g.stun=g.frozen=g.pressure=g.vx=g.vy=0;
        g.rebound=g.bowling=null;
        g.escape=9;g.inv=.48;g.pose='guard';
        this.riftWave(g,true)
      }
    }
    return true
  }
  riftWave(f,escape){
    const radius=escape?235:175;
    for(const g of this.units){
      if(g===f||!g.hp||g.inv||g.armor||g.block||g.action?.super)continue;
      const dx=g.x-f.x,dy=g.y-f.y;
      if(dx*dx+dy*dy>radius*radius)continue;
      // Die Welle schafft Platz, ohne Treffer, Schaden oder K. o. gutzuschreiben.
      g.vx=(Math.sign(dx)||-g.dir)*(escape?890:660);
      g.vy=-265;g.ground=false;g.stun=Math.max(g.stun,.21);
      g.action=g.rebound=g.bowling=null;g.pose='hurt'
    }
    const c=escape?f.seat.tint||f.color:'#ffe331';
    this.effect('riftWave',f.x,f.y-53,c,.53,{size:radius});
    this.burst(f.x,f.y-53,c,1.18);
    this.rumble(7,.04,.06);
    if(!this.rift.notice||this.rift.notice.kind!=='ko'||this.t-this.rift.notice.at>.75)
      this.rift.notice={kind:escape?'escape':'take',at:this.t,who:f.i};
    AudioFX.play(escape?'breakout':'riftTake')
  }
  riftStep(dt,alive){
    const r=this.rift;
    if(r.duel)return;
    if(alive===2){
      r.core=null;r.duel=true;
      const [a,b]=this.units.filter(f=>f.hp);
      for(const f of [a,b]){
        f.energy=100;
        this.effect('sigil',f.x,f.y-52,f.color,.79,{size:112})
      }
      const multi=r.notice?.kind==='ko'?r.notice.multi:0;
      r.notice={kind:'duel',at:this.t,who:a.x<b.x?a.i:b.i,other:a.x<b.x?b.i:a.i,multi};
      this.rumble(9,.17,.08);AudioFX.play('showdown');
      return
    }
    if(!r.core){
      if(this.elapsed<r.next)return;
      // Die erste Position liegt in der Mitte. Danach wechseln die Seiten.
      const side=this.round%2?1:-1;
      const x=r.opened===0?640:640+(r.opened%2?side:-side)*320;
      r.opened++;
      r.core={x,y:FLOOR-59,age:0};
      AudioFX.play('riftOpen');
      return
    }
    const core=r.core;
    core.age+=dt;
    if(core.age<coreDelay)return;
    if(core.age>=coreDuration){r.core=null;r.next=this.elapsed+6;return}
    // Erst alle Abstände vergleichen. Bei Gleichstand gewinnt kein Platz automatisch.
    let closest=null,best=76*76+1;
    for(const f of this.units){
      if(!f.hp||f.stun||f.frozen)continue;
      const dx=f.x-core.x,dy=f.y-59-core.y,d=dx*dx+dy*dy;
      if(d<best){best=d;closest=f}
      else if(d===best)closest=null
    }
    if(!closest)return;
    r.core=null;r.next=this.elapsed+12;
    closest.energy=100;
    closest.cd.skill=closest.cd.range=closest.cd.nova=0;
    this.riftWave(closest,false)
  }
  area(f,x,y,w,h,dmg,kx,ky,opts={}){
    for(const g of this.units){
      if(Math.abs(g.x-x)<=w+20&&Math.abs(g.y-52-y)<=h+39)this.hit(f,g,dmg,kx,ky,opts)
    }
    if(opts.chip)this.chip(x,y,w,h+12,opts.chip)
  }
  ai(f,dt){
    if(this.practice&&this.options.dummy!==2)return {guard:this.options.dummy===1};
    const lv=f.level??0,plan=botLevels[lv];
    f.think-=dt;
    // Auf Leicht ist ein Schlag ein kurzer Tastendruck. Gedrückthalten
    // würde bei der längeren Bedenkzeit eine ganze Kombo auslösen.
    if(lv===0&&(f.bot.light||f.bot.heavy))f.bot={};
    if(f.think>0)return f.bot;
    const target=this.target(f);
    const a=f.bot={};
    if(!target)return a;
    const dx=target.x-f.x,dy=target.y-f.y,dist=Math.abs(dx),near=dist<83+f.hero.reach&&Math.abs(dy)<80;
    const rand=this.random;
    f.think=(.8+rand()*.5)*plan.delay;
    if(lv===0){
      // Erst den Abstand schließen, dann ein einzelner Nahkampftreffer.
      // Spezialattacken und Kombos bleiben den höheren Stufen vorbehalten.
      if(f.stun||f.action||rand()<plan.pause)return a;
      if(!near){
        if(dist>37)a[dx<0?'left':'right']=true;
        if(dy>=80&&f.platform)a.down=true;
        if(dy<=-80&&f.ground)a.jump=true;
      }else if(f.ground&&!target.stun&&target.quiet>.72){
        // Auch nach dem Treffer eines anderen Bots Zeit zum Reagieren lassen.
        a[rand()<.09?'heavy':'light']=true;
        // Die Pause gilt auch nach einem Fehlschlag oder einem Block.
        f.think=1.37+rand()*.64
      }
      return a
    }
    if(lv===1&&(f.action||f.chain>.36))return a;
    if(f.action?.pose==='charge'&&f.action.t<(dist<425?.19:.3+lv*.08)){a.range=true;return a}
    if(f.stun>0){
      if(!f.escape&&f.pressure>=3&&rand()<.19*lv){a.guard=true;a.dash=true}
      return a
    }
    if(f.chase>0&&f.juggle?.hp&&rand()<lv*.3){a.jump=true;return a}
    if(this.raid&&!f.boss&&!f.cd.dash&&this.fx.some(e=>e.type==='danger'&&e.life<.46&&Math.abs(f.x-e.x)<110)&&rand()<.4*lv){
      a[f.x>640?'left':'right']=true;a.dash=true;return a
    }
    if(lv>=3&&near&&!f.cd.dash&&target.action?.melee&&rand()<(lv===3?.38:.55)){a.dash=true;return a}
    if(f.guard<.7&&!f.action&&rand()<.14*lv&&((near&&target.action)||this.shots.some(s=>s.owner.team!==f.team&&Math.abs(s.x-f.x)<175&&Math.abs(s.y-f.y+50)<80))){
      a.guard=true;if(!f.cd.nova&&rand()<lv*.23)a.skill=true;
      return a
    }
    if(rand()<plan.pause)return a;
    const link=this.links[f.team];
    if(link&&link.ally!==f&&f.energy>=100){a.ult=true;return a}
    if(f.energy>=100&&rand()<plan.ult&&dist<({athena:335,akari:585,medusa:510}[f.hero.id]||670)){a.ult=true;return a}
    if(!f.action&&!f.cd.nova&&dist<330&&Math.abs(dy)<116&&rand()<plan.nova){
      a.skill=a.range=true;return a
    }
    if(dy>90&&f.y<FLOOR-5)a.down=true;
    if(dy<-75&&(f.ground||f.air&&f.vy>-180))a.jump=true;
    if(!f.ground&&dy>0&&dist<345&&rand()<.4+.1*lv){
      if(!f.cd.range&&dist>110)a.range=true;
      else if(!f.cd.skill)a.skill=true;
      if(a.skill||a.range)return a
    }
    if(this.options.chaos&&!f.cd.dash&&f.ground&&dist>125&&dist<286&&Math.abs(dy)<50&&rand()<.075){
      a.down=a.heavy=true;return a
    }
    if(!near&&dist>37)a[dx<0?'left':'right']=true;
    if(near){
      if(!f.cd.skill&&rand()<plan.close)a.skill=true;
      else if(rand()<.17+.012*lv)a.heavy=true;
      else a.light=true;
    }else if(Math.abs(dy)<85){
      if(dist<(f.hero.id==='amaterasu'?171:320)&&!f.cd.skill&&rand()<plan.approach)a.skill=true;
      else if(!f.cd.range&&(f.hero.id!=='sora'||dist<170)&&rand()<plan.range)a.range=true;
      else if(dist>255&&!f.cd.dash&&rand()<plan.dash)a.dash=true;
      else if(rand()<.025&&f.ground)a.jump=true;
    }
    if(f.ground&&(a.skill||a.range)&&rand()<.33)a.down=true;
    return a;
  }
  // Store edges while recovering or during hitstop. Held light attacks chain automatically.
  collect(f,input,dt){
    for(const k of actions){
      if(input[k]&&!f.inputs[k])f.queue[k]=.145;
      else if(f.queue[k]>0)f.queue[k]-=dt;
    }
    f.inputs=input;
  }
  act(f,pose,duration,hitAt,trigger,opts={}){
    f.action={pose,t:0,duration,hitAt,trigger,...opts};f.block=false;
    f.pose=pose;f.progress=0;
  }
  // Die Titanenfaust teilt sich die Abklingzeit mit dem Dash.
  titan(f){
    f.queue.heavy=0;f.step=f.stepTime=0;f.cd.dash=cooldowns.dash;
    f.vx=f.vy=0;
    this.effect('pull',f.x,f.y-57,f.color,.115,{size:101});
    this.act(f,'heavy',.51,.105,()=>{
      f.vx=f.dir*1530;
      this.effect('trail',f.x-104*f.dir,f.y-53,f.color,.18,{x2:f.x+197*f.dir,y2:f.y-53,size:29});
      AudioFX.play('heavy')
    },{titan:true,lock:true,melee:true});
  }
  titanStep(f,a){
    const d=f.dir;
    if(a.t<.105||a.spent)return;
    if(a.t>.258){
      f.vx*=.12;a.spent=true;return
    }
    let target=null,dist=96;
    for(const g of this.units){
      const dx=(g.x-f.x)*d;
      if(g.team!==f.team&&g.hp&&!g.inv&&dx>-8&&dx<dist&&Math.abs(g.y-f.y)<78){
        target=g;dist=dx
      }
    }
    if(!target)return;
    a.spent=true;f.vx=-d*72;
    if(this.hit(f,target,36,1390,-402,{dir:d,hard:true,crusher:true,stun:.43})&&target.hp){
      this.effect('comic',target.x,target.y-168,f.color,.48,{dir:d,text:'WUMM!'})
    }
  }
  attack(f,heavy){
    const i=!heavy&&f.stepTime?f.step:0,finisher=i===2;
    const pose=heavy?'heavy':['jab','kick','punch'][i];
    const duration=(heavy?.49:[.215,.24,.36][i])/(f.boost?1.17:1);
    f.step=heavy?0:(i+1)%3;f.stepTime=duration+.3;
    f.vx=f.dir*(heavy?152:208);
    AudioFX.play(heavy?'heavy':'swing');
    this.act(f,pose,duration,duration*.375,()=>{
      const r=(heavy?87:i?98:84)+f.hero.reach;
      const air=!f.ground;
      const y=f.y-(heavy?air?29:74:52);
      const dmg=heavy?20:[7,8,13][i];
      this.area(f,f.x+f.dir*r*.46,y,r*.54,heavy?62:34,dmg,
        heavy?240:finisher?640:112,heavy?air?900:-910:finisher?-350:air?-110:0,
        {dir:f.dir,launch:heavy&&!air,hard:heavy||finisher,stun:heavy?.42:finisher?.29:.225,chip:heavy?1:0});
      if(f.clones>0){
        for(const d of [-1,1]){
          this.effect('slash',f.x+d*89,y,f.color,.18,{size:67,dir:d});
          this.area(f,f.x+d*112,y,69,42,5,80,-50,{fast:true})
        }
      }
    },{melee:true})
  }
  clash(f){
    const g=this.units.find(o=>o.team!==f.team&&o.hp&&o.action?.melee&&o.action.trigger&&
      o.action.hitAt-o.action.t<.028&&Math.abs(f.y-o.y)<61&&Math.abs(f.x-o.x)<117&&
      (o.x-f.x)*f.dir>0&&o.dir===-f.dir);
    if(!g)return false;
    const x=(f.x+g.x)*.5,y=(f.y+g.y)*.5-52;
    for(const o of [f,g]){
      o.action=null;o.stun=.175;o.vx=-o.dir*620;o.vy=-219;o.ground=false;
      o.step=o.stepTime=0;o.energy=Math.min(100,o.energy+9);o.pose='hurt'
    }
    this.effect('text',x,y-75,'#ffe339',.66,{text:'CLASH!'});
    this.impact(x,y,f.color,f.dir,1.45,g.color);
    this.burst(x,y,'#ffde33',1.75);this.rumble(9,.075,.14);AudioFX.play('clash');
    return true;
  }
  control(f,dt){
    const a=f.inputs,q=f.queue;
    const dir=Number(!!a.right)-Number(!!a.left);
    const enemy=this.target(f);
    if(f.riposte){
      const r=f.riposte;
      r.armed||=a.skill||q.skill>0;
      if(r.armed)q.skill=0;
      if(this.t>=r.deadline){
        f.riposte=null;
        if(r.armed&&!f.stun&&!f.action&&!f.cd.nova&&r.source.hp){
          this.nova(f,r.source,1);return
        }
      }else if(r.armed&&!f.stun&&!f.action){
        f.pose='guard';return
      }
    }
    if(f.stun>0&&q.dash>0&&a.guard&&!f.escape&&!f.frozen&&f.pressure>=2){
      // A limited defensive burst keeps long multi-hit strings escapable.
      f.escape=9;f.stun=f.pressure=q.dash=0;f.inv=.41;f.cd.dash=.45;
      f.vx=-f.dir*725;f.vy=-320;f.ground=false;
      this.effect('ring',f.x,f.y-53,f.color,.41,{size:190});
      this.burst(f.x,f.y-56,f.color,1.37);this.word(f,'BEFREIUNG!','#ffe528');
      this.act(f,'dash',.14,2,null,{lock:true});
      this.rumble(8,.046);AudioFX.play('clash');return
    }
    if(f.stun>0){
      f.vx*=CombatMath.damping(.045,dt);
      f.pose='hurt';f.progress=1-Math.min(1,f.stun/.3);return
    }
    if(f.chase&&f.juggle?.hp&&q.jump>0){
      // Jump after a launcher to follow the opponent into the air.
      const g=f.juggle;
      f.action=null;q.jump=0;f.chase=0;f.ground=false;f.coyote=0;
      f.vy=-875;f.vx=clamp((g.x-f.x)*6,-540,540);
      f.dir=Math.sign(g.x-f.x)||f.dir;f.inv=.087;
      this.effect('puff',f.x,f.y,f.color,.32,{size:75});
      this.act(f,'rush',.122,1,null,{lock:true});
      AudioFX.play('dash');return
    }
    if(!f.action){
      if(dir)f.dir=dir;
      else if(enemy&&Math.abs(enemy.x-f.x)>5)f.dir=Math.sign(enemy.x-f.x)
    }
    if(q.dash>0&&!f.cd.dash&&(f.ground||f.airDash)&&!f.action?.super){
      q.dash=0;
      const v=Number(!!a.down)-Number(!!a.jump);
      const dx=dir||(!v||f.ground&&v>0?f.dir:0);
      const k=1430/CombatMath.hypot(dx,v);
      if(dx)f.dir=dx;
      f.vx=dx*k;f.vy=v*k;f.inv=.135;f.cd.dash=cooldowns.dash;
      if(!f.ground||v<0){f.airDash=Math.max(0,f.airDash-1);f.ground=false}
      this.act(f,'dash',.155,1,null,{lock:true});
      this.effect('ring',f.x,f.y-47,f.color,.2,{size:70});
      AudioFX.play('dash');
    }
    if(f.action){this.updateAction(f,dt);return}
    if(a.guard&&f.guardLock<=0&&f.ground){
      if(this.practice&&!this.options.dummy&&f.i===0&&q.skill>0&&!f.cd.nova&&enemy){
        this.nova(f,enemy,1);return
      }
      if(q.skill>0){f.counterIntent=this.t+.14;q.skill=0}
      if(!f.block)f.parry=.092;
      f.block=true;f.pose='guard';f.vx*=CombatMath.damping(.00001,dt);
      f.guard+=dt*.25;
      if(f.guard>=1){f.guardLock=1;f.guard=0;f.block=false;this.word(f,'PAUSE','#ffa048')}
      return
    }
    f.block=false;f.parry=0;
    const wall=f.x<WALL+5||f.x>1280-WALL-5;
    if(q.jump>0&&(f.ground||f.coyote||f.air||wall)){
      q.jump=0;
      if(!f.ground&&!f.coyote){
        if(wall){
          f.vx=f.x<640?580:-580;f.dir=Math.sign(f.vx);f.airDash=this.float?2:1;f.air=this.float?3:1;
        }else f.air=Math.max(0,f.air-1);
      }
      this.effect('puff',f.x,f.y,'#fff',.28,{size:56});
      f.ground=false;f.coyote=0;f.vy=-931;
      AudioFX.play('jump');
    }
    if(this.options.chaos&&f.ground&&a.down&&q.heavy>0&&!f.cd.dash&&!(q.ult>0||q.range>0||q.skill>0)){
      this.titan(f);return
    }
    f.downHeld=a.down?(f.downHeld||0)+dt:0;
    if(f.downHeld>.105&&!a.skill&&!a.range&&f.platform&&f.ground){f.drop=.18;f.ground=false;f.y+=4}
    if(a.down&&!a.skill&&!a.range&&!f.ground)f.vy=Math.max(880,f.vy);
    // Sticktempo wirkt nur auf die Laufbewegung. Digitale Tasten laufen
    // mit vollem Tempo. Sprünge und Angriffe behalten ihre Stärke.
    const speed=dir*424*f.hero.speed*(f.boost?1.23:1)*(a.pace?a.pace/8:1);
    f.vx+=(speed-f.vx)*Math.min(1,dt*(f.ground?22:11));
    f.pose=f.ground?Math.abs(f.vx)>58?'run':'idle':f.vy<0?'jump':'fall';
    if(enemy&&q.skill>0&&q.range>0&&!(q.ult>0&&f.energy>=100)){
      if(!f.cd.nova)this.nova(f,enemy,0);
      else{
        q.skill=q.range=0;
        if(f.device>=0)this.word(f,'NOVA · '+Math.ceil(f.cd.nova/(this.turbo?2:1))+' s','#ffdf24')
      }
      return
    }
    if(this.practice&&f.i===0){
      const n=q.ult>0&&f.energy>=100?6:q.skill>0&&!f.cd.skill?0:q.range>0&&!f.cd.range?1:-1;
      if(n>=0){
        const index=n===6?n:n+(!f.ground?4:a.down?2:0);
        this.lastTechnique={index,t:this.t};
        this.attempts.add(index)
      }
    }
    if(q.ult>0){
      q.ult=0;
      if(f.energy>=100&&enemy){this.ultimate(f,enemy);return}
      if(f.device>=0)this.word(f,'ULT '+Math.floor(f.energy)+' %','#fff')
    }
    if((!f.ground||a.down)&&enemy){
      for(const [key,n] of [["skill",0],["range",1]])if(q[key]>0&&!f.cd[key]){
        q[key]=0;f.cd[key]=cooldowns[key];Techniques.use(this,f,enemy,n+(f.ground?0:2));return;
      }
    }
    if(q.skill>0&&!f.cd.skill&&enemy){q.skill=0;this.skill(f,enemy);return}
    if(q.range>0&&!f.cd.range&&enemy){q.range=0;this.ranged(f,enemy);return}
    if(q.heavy>0){q.heavy=0;this.attack(f,true);return}
    if(q.light>0||a.light){q.light=0;this.attack(f,false)}
  }
  updateAction(f,dt){
    const a=f.action;a.t+=dt;
    if(a.pose==='charge'&&(!f.inputs.range||a.t>=.92)){
      const power=clamp(a.t/.92,.14,1);
      this.act(f,'cast',.31,.06,()=>this.beam(f,power));
      return
    }
    f.pose=a.pose;f.progress=Math.min(1,a.t/a.duration);
    if(!a.lock)f.vx*=CombatMath.damping(.002,dt);
    if(a.hover)f.vy=0;
    if(a.t>=a.hitAt&&a.trigger&&a.melee&&this.clash(f))return;
    if(a.t>=a.hitAt&&a.trigger){
      const fn=a.trigger;a.trigger=null;fn();
    }
    if(a.titan&&f.action===a)this.titanStep(f,a);
    if(a.rush&&f.action===a){
      a.next=(a.next||0)-dt;
      if(a.next<=0){
        for(const g of this.units){
          if(g.team!==f.team&&g.hp>0&&!g.inv&&!a.hit.has(g)&&Math.abs(g.x-f.x)<a.radius&&Math.abs(g.y-f.y)<86){
            a.hit.add(g);
            this.hit(f,g,a.damage,a.kx,a.ky,{hard:a.damage>=16,dir:f.dir,fast:a.repeat});
            if(f.action!==a)break;
          }
        }
        if(a.repeat){a.hit.clear();a.next=.103}
      }
    }
    if(a.t>=a.duration&&f.action===a){
      if(a.lock){f.vx*=.27;f.vy*=.46}
      f.action=null
    }
  }
  bounce(f,ground){
    const {source,dir}=f.rebound;
    f.rebound=null;f.bounceCD=.85;
    const d=ground?dir:-dir,y=f.y-(ground?3:54);
    const escape=f.queue.guard>0;
    const color=escape?f.color:source.color;
    f.ground=false;f.platform=null;f.flash=.077;
    f.vx=d*(escape?847:ground?248:764);
    f.vy=escape?-505:ground?-657:-452;
    f.dir=d;
    this.impact(f.x,y,color,d,1.21);
    this.effect('ring',f.x,y,color,.29,{size:142});
    if(escape){
      // Buffered just before impact. Holding guard since the attack won't work.
      f.queue.guard=0;f.stun=0;f.inv=.23;f.pressure=0;
      f.energy=Math.min(100,f.energy+14);
      this.act(f,'dash',.14,1,null,{lock:true});
      this.effect('comic',f.x,f.y-110,'#56fff5',.55,{dir:d,text:'NOPE!'});
      this.rumble(4,.023);AudioFX.play('counter');return
    }
    this.fracture(f,ground?'leg':'arm',d,'crunch',3);
    f.stun=.31;
    f.bowling={source,dir:d,until:this.t+.3};
    this.effect('comic',f.x,f.y-121,'#ffda26',.59,{dir:d,text:ground?'KRACH!':'BOING!'});
    this.effect('rifts',f.x,y,color,.48,{dir:d,ground});
    this.effect('shock',f.x,y,color,.54,{dir:d,ground});
    if(ground){
      // Der Aufprall trifft weitere Gegner nur einmal und löst keine Kettenreaktion aus.
      this.chip(f.x,f.y,117,42,3);
      this.effect('fault',f.x,f.y,color,1.27,{dir:d});
      if(source.hp)for(const o of this.units){
        if(o===f||o.team===source.team||Math.abs(o.x-f.x)>149||Math.abs(o.y-f.y)>65)continue;
        this.hit(source,o,13,392,-552,{dir:Math.sign(o.x-f.x)||d,ranged:true,bowling:true,hard:true});
        f.bowling=null
      }
      AudioFX.play('rupture')
    }
    if(this.options.blood)InkFX.splat(this,f,d,ground);
    this.rumble(10,.048,.11);if(!ground)AudioFX.play('ricochet')
  }
  rollIntoRival(f){
    const {source,dir,until}=f.bowling;
    if(!f.stun||!source.hp||this.t>until||!this.options.chaos){f.bowling=null;return}
    for(const o of this.units){
      if(o===f||o.team===source.team||!o.hp||o.inv||Math.abs(o.x-f.x)>62||Math.abs(o.y-f.y)>88)continue;
      f.bowling=null;
      if(this.hit(source,o,12,485,-438,{hard:true,dir,bowling:true})){
        this.effect('comic',o.x,o.y-180,'#fff247',.63,{dir,text:'STRIKE!'});
        AudioFX.play('slam')
      }
      break
    }
  }
  physics(f,dt){
    const floating=f.action?.hover||f.action?.pose==='dash';
    if(!floating)f.vy=Math.min(1350,f.vy+dt*(this.float?1440:2300));
    const prev=f.y,wasGround=f.ground;
    f.x=clamp(f.x+f.vx*dt,WALL,1280-WALL);
    f.y=Math.max(139,f.y+f.vy*dt);
    if(f.rebound&&(!this.options.chaos||!f.stun||!f.hp||this.t>f.rebound.until))f.rebound=null;
    if(f.rebound&&!f.rebound.ground&&(f.x===WALL&&f.vx<0||f.x===1280-WALL&&f.vx>0))this.bounce(f,false);
    if(f.y<=139)f.vy=Math.max(0,f.vy);
    f.ground=false;f.platform=null;
    let floor=FLOOR;
    if(f.vy>=0&&!f.drop&&f.hp>0)for(const p of this.platforms){
      if(p.hp>0&&f.x>=p.x-4&&f.x<=p.x+p.w+4&&prev<=p.y+.1&&f.y>=p.y&&p.y<floor){
        f.platform=p;floor=p.y;
      }
    }
    if(f.y>=floor){
      if(!wasGround&&f.vy>480){
        this.effect('puff',f.x,floor,'#fff',.25,{size:f.vy*.067});
        if(!this.options.low&&f.vy>860&&(f.stun||f.action?.melee||f.boost||f.death)){
          this.effect('crater',f.x,floor,f.lastHit?.color||f.color,.86,{size:Math.min(1.3,f.vy/1120)});
        }
        if(f.stun>0&&f.vy>1090){this.rumble(6);this.chip(f.x,f.y,40,30)}
        AudioFX.play('land')
      }
      f.y=floor;f.vy=0;f.ground=true;f.air=this.float?3:1;f.airDash=this.float?2:1;
      if(f.rebound?.ground)this.bounce(f,true);
    }else if(wasGround&&f.vy>=0)f.coyote=.09;
    if(f.bowling&&this.phase==='play')this.rollIntoRival(f);
    if((f.action?.rush||f.pose==='dash'||Math.abs(f.vx)>780)&&!f.ghost&&f.hp){
      this.ghosts.push({life:.16,f:{...f,action:null,inputs:null,queue:null}});
      f.ghost=.027;
    }
  }
  skill(f,g){
    if(f.hero.index>=24)return Japan.skill(this,f,g);
    const id=f.hero.moves[0].id,d=f.dir,c=f.color;
    f.cd.skill=cooldowns.skill;
    AudioFX.play('dash');
    const rush=(pose,vx,vy,duration,damage,kx,ky,radius,repeat=false)=>{
      f.vx=vx*d;f.vy=vy;
      if(vy<0)f.ground=false;
      f.inv=.1;
      this.act(f,pose,duration,1,null,{rush:true,hit:new Set(),radius,damage,kx,ky,repeat,lock:true,hover:vy===0});
    };
    switch(id){
      case 'blink':case 'phase':{
        f.inv=.23;f.vx=0;
        this.act(f,'rush',.36,.088,()=>{
          const x=f.x,y=f.y,reach=id==='blink'?535:410;
          const aim=CombatMath.hypot(g.x-x,g.y-y)<reach;
          f.x=clamp(aim?g.x+d*61:x+d*reach,WALL,1280-WALL);
          if(aim){f.y=g.y;f.dir=Math.sign(g.x-f.x)||-d}
          this.effect('bolt',x,y-53,c,.24,{x2:f.x,y2:f.y-53,straight:id==='phase'});
          if(id==='phase')this.area(f,(x+f.x)/2,f.y-52,Math.abs(f.x-x)/2+36,38,19,455,-220,{dir:d});
          else this.area(f,f.x+f.dir*53,f.y-52,60,47,17,430,-248,{dir:f.dir});
          this.effect('slash',f.x+f.dir*40,f.y-55,c,.22,{size:110,dir:f.dir});
        },{hover:true});break
      }
      case 'shield':rush('rush',820,0,.36,18,780,-220,92);f.inv=.23;this.effect('ring',f.x,f.y-42,c,.38,{size:100});break;
      case 'lunge':rush('punch',1350,0,.23,20,620,-210,103);break;
      case 'rod':case 'coil':{
        const rod=id==='rod',r=rod?380:195;
        this.act(f,'punch',.42,.14,()=>{
          this.effect('trail',f.x,f.y-49,c,.24,{x2:f.x+d*r,y2:f.y-55,size:rod?13:26});
          this.area(f,f.x+d*r/2,f.y-50,r/2,35,rod?19:15,rod?580:0,-130,{freeze:!rod});
        });break;
      }
      case 'swap':{
        const x=f.x,y=f.y;
        this.act(f,'cast',.33,.075,()=>{
          if(!g.inv&&!g.action?.super&&!g.block){f.x=g.x;f.y=g.y;g.x=x;g.y=y}
          this.effect('bolt',x,y-55,c,.23,{x2:f.x,y2:f.y-55});
          this.later(.22,()=>this.explode(f,x,y-50,122,19))
        });break;
      }
      case 'flare':{f.inv=.145;this.act(f,'cast',.34,.115,()=>this.explode(f,f.x,f.y-56,212,18));break}
      case 'cross':rush('rush',1260,0,.26,19,470,-250,84);break;
      case 'spin':rush('spin',672,0,.42,7,305,-108,104,true);break;
      case 'wheel':rush('spin',420,-810,.46,7,342,-445,102,true);break;
      case 'vault':rush('kick',980,-690,.31,18,633,-370,91);break;
      case 'tackle':rush('rush',870,0,.39,20,770,-190,88);break;
      case 'tide':rush('rush',966,0,.36,18,1020,-189,100);this.effect('ring',f.x,f.y-44,c,.33,{size:120});break;
      case 'rise':rush('heavy',270,-985,.32,18,170,-1070,91);break;
      case 'pull':{
        this.act(f,'cast',.34,.09,()=>{
          this.effect('pull',f.x,f.y-48,c,.34,{size:383});
          for(const o of this.units)if(o.team!==f.team&&o.hp>0&&CombatMath.hypot(f.x-o.x,f.y-o.y)<384){
            if(this.hit(f,o,10,0,0,{stun:.48})){
              o.vx=(f.x+Math.sign(o.x-f.x)*46-o.x)*4.1;
              o.vy=Math.min(-120,(f.y-o.y)*3-190);
            }
          }
        });break
      }
      case 'warp':case 'frost':{
        const x=f.x,y=f.y-55;
        f.inv=.2;f.vx=(id==='warp'?1:-1)*d*940;
        this.act(f,'dash',.21,1,null,{lock:true});
        this.effect('ring',x,y,c,.25,{size:125});
        this.later(id==='warp'?.32:.1,()=>this.explode(f,x,y,134,16,{freeze:id==='frost'}));
      }
    }
  }
  projectile(f,kind,vx,vy,r,damage,props={}){
    const shot={kind,x:f.x+f.dir*42,y:f.y-50,owner:f,color:f.color,vx,vy,r,damage,life:1.8,t:0,hit:new Set(),...props};
    this.shots.push(shot);
    return shot
  }
  explode(f,x,y,radius,dmg,opts={}){
    this.burst(x,y,f.color,1.4);
    this.effect('ring',x,y,f.color,.42,{size:radius});
    this.area(f,x,y,radius,radius*.8,dmg,opts.kx??620,opts.ky??-340,{hard:true,chip:1,ranged:true,...opts});
    this.rumble(9);
  }
  beam(f,power,ult=false,y=f.y-55){
    this.projectile(f,'beam',f.dir*4400,0,9+22*power,12+power*17,
      {x:f.x+f.dir*38,y,life:.31,pierce:true,ult,start:f.x+f.dir*38});
    AudioFX.play('beam');this.rumble(4+power*3);
  }
  ranged(f,g){
    if(f.hero.index>=24)return Japan.ranged(this,f,g);
    const id=f.hero.moves[1].id,d=f.dir;
    f.cd.range=cooldowns.range;f.vx=0;
    if(id==='burst')f.inv=.16;
    if(id==='beam'){
      this.act(f,'charge',1,2,null);
      AudioFX.play('charge');return
    }
    this.act(f,'cast',.39,.132,()=>{
      AudioFX.play('shot');
      const fire=(kind,vx,vy,r,damage,props)=>this.projectile(f,kind,vx*d,vy,r,damage,props);
      switch(id){
        case 'wave':fire('wave',960,0,48,20,{pierce:true});break;
        case 'burst':this.explode(f,f.x,f.y-50,176,21);break;
        case 'orb':fire('orb',445,0,37,21,{home:1200,life:2.2});break;
        case 'fan':case 'poison':for(const vy of [-295,0,295])fire('bolt',945,vy,15,10,{poison:id==='poison'});break;
        case 'ice':fire('ice',930,0,18,14,{freeze:true});break;
        case 'quake':for(const sign of [-1,1])fire('wave',sign*785,0,54,18,{x:f.x,y:f.y-25,pierce:true,ky:-675});break;
        case 'return':fire('ring',964,0,34,13,{turn:.48,pierce:true});break;
        case 'rapid':case 'double':case 'stars':{
          const count=id==='double'?2:3;
          for(let i=0;i<count;i++)this.later(i*.122,()=>{
            if(f.hp)fire(id==='double'?'wave':id==='stars'?'star':'bolt',id==='stars'?594:1060,0,id==='double'?40:17,count===2?12:id==='stars'?6:8,{home:id==='stars'?1500:0,kx:240,ky:-83})
          });break;
        }
        case 'geyser':case 'strike':{
          const x=g.x,y=g.y;
          this.effect('sigil',x,y,f.color,.33,{size:87});
          this.later(.31,()=>{
            if(id==='strike')this.effect('bolt',x-48,0,f.color,.27,{x2:x,y2:y});
            this.effect('pillar',x,y,f.color,.35,{size:72,height:id==='strike'?y:258});
            this.area(f,x,y-122,66,138,22,236,-734,{ranged:true,chip:1})
          });break
        }
        case 'fox':for(const vy of [-223,105])fire('flame',634,vy,21,11,{home:2400});break;
        case 'drain':fire('orb',627,0,25,14,{home:1200,drain:true});break;
        case 'rain':for(const dx of [-82,0,82])fire('flame',0,930,28,12,{x:g.x+dx,y:g.y-420});break;
        case 'sun':fire('ring',807,0,49,19,{pierce:true});break;
      }
    })
  }
  advanceShots(dt){
    for(const s of this.shots){
      if(s.life<=0)continue;
      const f=s.owner;
      s.life-=dt;s.t+=dt;
      if(s.turn&&(s.t>s.turn||s.x<8||s.x>1272)){
        s.turn=0;s.hit.clear();s.back=true
      }
      if(s.home||s.back){
        const g=s.back?f:this.target(f);
        if(g){
          const dx=g.x-s.x,dy=g.y-51-s.y,distance=CombatMath.hypot(dx,dy);
          const speed=s.back?1110:CombatMath.hypot(s.vx,s.vy);
          const turn=s.back?1:Math.min(1,s.home*dt/Math.max(100,speed));
          s.vx+=((distance?dx/distance:1)*speed-s.vx)*turn;
          s.vy+=((distance?dy/distance:0)*speed-s.vy)*turn;
          if(s.back&&distance<30)s.life=0;
        }
      }
      s.x+=s.vx*dt;s.y+=s.vy*dt;
      const beam=s.kind==='beam';
      if(beam)s.x=clamp(s.x,-18,1298);
      else if(s.x<-150||s.x>1430||s.y>820||s.y< -720)s.life=0;
      if(s.life<=0)continue;
      for(const other of this.shots){
        if(other.owner.team===f.team||other.life<=0)continue;
        const cx=other.kind==='beam'?clamp(s.x,Math.min(other.start,other.x),Math.max(other.start,other.x)):other.x;
        if(CombatMath.hypot(cx-s.x,other.y-s.y)>s.r+other.r+8)continue;
        this.burst(cx,s.y,'#fff',2);this.rumble(13,.091,.16);AudioFX.play('clash');
        this.effect('text',cx,s.y-64,'#ffdf24',.62,{text:'CLASH!'});
        this.impact(cx,s.y,f.color,Math.sign(s.vx)||1,1.62,other.owner.color);
        if(!s.ult||other.ult)s.life=0;
        if(!other.ult||s.ult)other.life=0;
        if(!s.life)break
      }
      if(s.life<=0)continue;
      for(const g of this.units){
        if(g.team===f.team||g.hp<=0||g.inv>0||s.hit.has(g))continue;
        const x=beam?clamp(g.x,Math.min(s.start,s.x),Math.max(s.start,s.x)):s.x;
        if(Math.abs(x-g.x)<s.r+22&&Math.abs(s.y-g.y+51)<s.r+39){
          s.hit.add(g);
          if(this.hit(f,g,s.damage,s.kx??510,s.ky??-190,{dir:Math.sign(s.vx)||f.dir,freeze:s.freeze,ult:s.ult,ranged:true})){
            if(s.drain&&f.hp)f.hp=Math.min(f.maxHP,f.hp+9);
            if(s.poison)this.later(.42,()=>this.hit(f,g,6,20,0,{ranged:true,stun:.04}))
          }
          if(!s.pierce){s.life=0;break}
        }
      }
      if(!s.chipped&&this.platforms.some(p=>p.hp>0&&s.x>=p.x&&s.x<=p.x+p.w&&Math.abs(p.y-s.y)<s.r)){
        this.chip(s.x,s.y,s.r,s.r+1,s.ult?3:1);s.chipped=true
      }
    }
    this.shots=this.shots.filter(s=>s.life>0)
  }
  teamFinale(f,ally,g){
    const colors=[ally.color,f.color];
    // A team-up remains dodgeable during the target marker.
    const x=g.x,y=g.y-55;
    this.effect('union',x,y,colors[0],1.08,{second:colors[1],ax:ally.x,ay:ally.y-52,bx:f.x,by:f.y-52});
    this.later(.74,()=>{
      if(!f.hp&&!ally.hp)return;
      for(let i=0;i<2;i++){
        this.effect('bolt',x+(i?-310:310),-22,colors[i],.39,{x2:x,y2:y});
        this.effect('ring',x,y,colors[i],.55,{size:i?298:255})
      }
      this.explode(f.hp?f:ally,x,y,234,33,{ult:true,kx:730,ky:-712,chip:2});
      AudioFX.play('beam')
    });
  }
  ultimate(f,g){
    const move=f.hero.moves[2],id=move.id,c=f.color,d=f.dir;
    f.energy=0;f.seat.ults++;f.boost=Math.max(f.boost,6);f.inv=1;f.vx=f.vy=0;f.cd.skill=f.cd.range=0;
    this.callout={f,life:.86,move};this.dark=1;
    if(this.team){
      // Each team keeps its own 1.2 s window, even if the enemy counters with an ultimate.
      const ally=this.links[f.team]?.ally;
      if(ally&&ally!==f&&ally.hp>0){
        this.callout.ally=ally;
        this.teamFinale(f,ally,g);
        this.links[f.team]=null
      }else{
        this.links[f.team]={ally:f,until:this.t+1.2}
      }
    }
    if(!this.options.low)this.effect('spectacle',f.x,f.y-53,c,1.75,{
      hero:f.hero,dir:d,tx:g.x,ty:g.y-53,ally:this.callout.ally?.color||null
    });
    this.rumble(8,.095,.13);AudioFX.play('ult');
    this.effect('sigil',f.x,f.y-50,c,.82,{size:167});
    this.effect('pull',f.x,f.y-50,c,.42,{size:380});
    this.act(f,'ult',.93,.4,()=>{
      const blast=(x,y,r,damage,opts)=>this.explode(f,x,y,r,damage,{ult:true,chip:3,...opts});
      const enemies=this.units.filter(o=>o.team!==f.team&&o.hp);
      const series=(n,gap,cb)=>{for(let i=0;i<n;i++)this.later(i*gap,()=>{if(f.hp)cb(i)})};
      const pillar=(x,y,r,h,damage)=>{
        this.effect('pillar',x,y,c,.5,{size:r,height:h});
        this.area(f,x,y-h/2,r*.8,h/2,damage,224,-525,{ult:true,chip:3});
        this.burst(x,y,c,1.2);this.rumble(7)
      };
      this.burst(f.x,f.y-50,c,1.7);
      if(f.hero.index>=24)return Japan.ultimate(this,f,g);
      switch(id){
        case 'storm':case 'tempest':{
          const multi=id==='tempest',n=multi?3:6;
          series(n,.137,i=>{
            for(const o of multi?enemies:[g]){
              this.effect('bolt',o.x+(i%2?111:-111),-20,c,.24,{x2:o.x,y2:o.y});
              this.effect('ring',o.x,o.y-46,c,.27,{size:100});
              this.hit(f,o,multi?17:10, i===n-1?780:60,-193,{ult:true,hard:true,fast:true})
            }
          });break
        }
        case 'fury':case 'dance':case 'trick':{
          const n=id==='fury'?10:6;
          f.inv=1.17;
          if(id==='trick')f.clones=4;
          this.act(f,'spin',1.07,2,null,{super:true,hover:true});
          series(n,.91/n,i=>{
            const o=id==='dance'?enemies[i%enemies.length]:g;
            if(!o?.hp)return;
            const side=i%2?1:-1,x=clamp(o.x+side*71,WALL,1280-WALL);
            this.effect('trail',f.x,f.y-48,c,.19,{x2:x,y2:o.y-56,size:17});
            f.x=x;f.y=o.y;f.dir=-side;
            this.effect('slash',o.x,o.y-56,c,.2,{size:138,dir:side});
            this.hit(f,o,n===10?6:9,i===n-1?810:0,i===n-1?-330:-225,{ult:true,fast:true,dir:-side})
          });break
        }
        case 'meteor':{
          this.act(f,'rush',.62,2,null,{super:true,hover:true});
          this.effect('trail',f.x,f.y-50,c,.31,{x2:g.x,y2:115,size:23});
          f.x=g.x;f.y=160;
          this.later(.28,()=>{
            this.effect('trail',f.x,f.y-50,c,.26,{x2:g.x,y2:g.y,size:65});
            f.x=g.x;f.y=g.y;blast(g.x,g.y-47,232,56)
          });break
        }
        case 'void':case 'typhoon':case 'dawn':{
          const x=f.x,y=f.y-57;
          this.effect('pull',x,y,c,.56,{size:672});
          series(28,.017,i=>{
            for(const o of enemies)if(!o.inv&&o.hp){
              o.x+=(x-o.x)*.11;o.y+=(y+(id==='dawn'?-114:46)-o.y)*.14;
              o.stun=.08;o.vy=o.vx=0;o.action=null;o.block=false
            }
          });
          this.later(.52,()=>{blast(x,y,302,51,{ky:id==='typhoon'?-1100:-468});if(id==='dawn')pillar(x,y+52,87,594,6)});
          break
        }
        case 'twins':case 'army':{
          f.clones=6;
          for(const sign of [-1,1])this.projectile(f,'wave',sign*1110,0,100,34,{x:f.x,pierce:true,ult:true});
          if(id==='army')this.later(.37,()=>pillar(g.x,g.y,63,276,12));
          break
        }
        case 'hail':case 'comet':{
          const ice=id==='hail';
          series(ice?25:14,.047,i=>{
            const x=i%3===0?g.x:this.random()*1280;
            this.projectile(f,ice?'ice':'star',-180,1080,ice?27:46,ice?7:10,{x:x+85,y:8,freeze:ice,ult:true,kx:60,ky:140});
          });break
        }
        case 'volcano':case 'hell':{
          if(id==='hell')for(const o of enemies)this.later(.25,()=>pillar(o.x,o.y,110,586,33));
          series(9,.073,i=>pillar(640+(i%2?1:-1)*Math.ceil(i/2)*147,FLOOR,124,365,id==='hell'?17:33));break
        }
        case 'laser':case 'eclipse':{
          f.dir=Math.sign(g.x-f.x)||d;
          series(3,.193,i=>this.beam(f,.69,true,id==='laser'?f.y-52:g.y-50-i*47));break
        }
        case 'ocean':{
          for(const dir of [-1,1])this.projectile(f,'wave',dir*930,0,158,29,{x:640-dir*700,y:483,ult:true,pierce:true});break
        }
        case 'aegis':case 'phoenix':{
          f.hp=Math.min(f.maxHP,f.hp+32);f.inv=id==='aegis'?1.48:1;
          this.word(f,'+32','#65ff99');
          blast(f.x,f.y-55,id==='aegis'?345:610,id==='aegis'?31:41);
          break
        }
        case 'nova':series(3,.235,i=>blast(f.x,f.y-52,320+i*205,19));break;
        case 'stone':case 'tomb':{
          for(const o of enemies)if(id==='tomb'||(o.x-f.x)*d>=-50){
            this.hit(f,o,17,0,0,{ult:true,freeze:true});
            this.effect('sigil',o.x,o.y-49,c,.59,{size:111});
            this.later(.56,()=>blast(o.x,o.y-47,98,32))
          }break
        }
        case 'crown':this.effect('sigil',g.x,g.y-65,c,.35,{size:134});
          this.later(.31,()=>pillar(g.x,g.y,184,687,54));break
      }
    },{super:true,hover:true})
  }
  raidBurst(f){
    this.word(f,'BOSS · PHASE '+(f.raidPhase+1),'#ff594e');
    f.armor=.93;f.inv=.35;
    AudioFX.play('charge');
    const points=this.units.filter(o=>o.team!==f.team&&o.hp).map(o=>o.x);
    for(const x of points)this.effect('danger',x,FLOOR,'#ff2719',1.2,{size:98});
    this.later(1.2,()=>{
      if(!f.hp)return;
      const hit=new Set();
      for(const x of points){
        this.effect('pillar',x,FLOOR,'#ff4036',.58,{size:98,height:605});
        for(const o of this.units){
          if(Math.abs(o.x-x)<97&&!hit.has(o)){
            this.hit(f,o,33,460,-640,{ranged:true,hard:true});hit.add(o)
          }
        }
      }
      this.rumble(12,.065,.1);
      AudioFX.play('smash')
    })
  }
  camera(dt){
    const live=this.units.filter(f=>f.hp);
    if(!live.length)return;
    const xs=live.map(f=>f.x),ys=live.map(f=>f.y);
    const x1=Math.min(...xs),x2=Math.max(...xs),y1=Math.min(...ys),y2=Math.max(...ys);
    // Enger Bildausschnitt nur im Hochformat. Alle lebenden Figuren im Bild halten.
    const hoch=typeof window!=="undefined" && window.innerHeight>window.innerWidth;
    const peak=hoch?1.48:this.phase==="end"?1.32:this.dark>.4?1.26:1.14;
    const zoom=clamp(Math.min(1280/(x2-x1+(hoch?260:330)),720/(y2-y1+(hoch?420:440))),1,peak);
    const folge=1-Math.exp(-6.32*dt);
    this.zoom+=(zoom-this.zoom)*folge;
    const w=640/this.zoom,h=360/this.zoom;
    this.cameraX=clamp(this.cameraX+((x1+x2)/2-this.cameraX)*folge,w,1280-w);
    this.cameraY=clamp(this.cameraY+((y1+y2)/2-164-this.cameraY)*folge,h,720-h);
  }
  standings(){
    // Rundensiege zählen zuerst, dann die HP und zuletzt die Überlebenszeit.
    const compare=(a,b)=>this.wins[b.team]-this.wins[a.team]||b.hp-a.hp||(b.outAt||0)-(a.outAt||0);
    const sorted=this.units.slice().sort(compare);
    let rank=1;
    return sorted.map((f,i)=>{
      if(i&&compare(sorted[i-1],f))rank=i+1;
      return {rank,seat:f.seat}
    })
  }
  finishRound(){
    const points=[0,0,0,0];
    for(const f of this.units)points[f.team]+=f.hp;
    const max=Math.max(...points);
    this.winner=points.filter(s=>s===max).length===1?points.indexOf(max):-1;
    if(this.winner>=0)this.wins[this.winner]++;
    this.phase='end';this.count=1.74;
    this.callout=null;this.dark=0;
    for(const f of this.units)if(f.hp>0){f.pose=f.team===this.winner?'win':'idle';f.action=null;f.block=false;f.vx=0}
  }
  step(dt,read){
    if(this.phase==='done')return;
    if(this.phase==='play')for(const f of this.units)if(f.device>=0)this.collect(f,read(f.device),dt);
    // Die Nahaufnahme läuft auch während des kurzen Trefferstopps.
    for(let i=this.fractures.length-1;i>=0;i--){
      const e=this.fractures[i];
      if(!this.options.blood||this.options.fractures===false||(e.age+=dt)>=e.duration)this.fractures.splice(i,1)
    }
    if(this.stop>0){this.stop-=dt;return}
    if(this.slowmo>0){this.slowmo-=dt;dt*=.42}
    this.t+=dt;
    if(this.options.blood)InkFX.step(this,dt);
    this.camera(dt);
    if(this.team)for(let i=0;i<2;i++){
      const link=this.links[i];
      if(link&&(this.t>link.until+1e-9||!link.ally.hp))this.links[i]=null;
    }
    this.shake=Math.max(0,this.shake-43*dt);
    this.light=Math.max(0,this.light-1.8*dt);this.dark=Math.max(0,this.dark-1.08*dt);
    if(this.callout&&(this.callout.life-=dt)<=0)this.callout=null;
    this.fx=this.fx.filter(e=>(e.life-=dt)>0);
    this.ghosts=this.ghosts.filter(e=>(e.life-=dt)>0);
    if(this.phase==='intro'){
      const prev=Math.ceil(this.count/.8);
      this.count-=dt;
      if(this.count<=0){this.phase='play';AudioFX.play('go')}
      else if(Math.ceil(this.count/.8)!==prev)AudioFX.play('tick');
      return
    }
    if(this.phase==='end'){
      this.count-=dt;
      for(const f of this.units){
        f.flash=0;
        if(!f.hp)f.death+=dt;
        this.physics(f,dt*.53);
      }
      if(this.count<=0){
        if(this.wins.includes(this.goal)||this.goal===1&&this.winner===-1)this.phase='done';
        else this.roundStart()
      }
      return
    }
    this.time-=dt;this.elapsed+=dt;
    const pending=this.events;this.events=[];
    for(const e of pending)if((e.delay-=dt)<=0)e.fn();else this.events.push(e);
    for(const f of this.units){
      for(const k of ['inv','flash','stun','frozen','boost','stepTime','drop','coyote','chain','ghost','parry','guardLock','clones','chase','escape','armor','bounceCD'])f[k]=Math.max(0,f[k]-dt);
      for(const k in f.cd)f.cd[k]=Math.max(0,f.cd[k]-dt*(this.turbo?2:1));
      if(!f.block)f.guard=Math.max(0,f.guard-dt*.47);
      f.quiet+=dt;
      if(f.quiet>.4)f.red=Math.max(f.hp,f.red-76*dt);
      if(this.practice){
        if(f.quiet>1.58||f.death>.91){
          f.hp=f.maxHP;f.red=f.hp;f.awakened=false;
          if(f.death){f.dismembered=false;f.death=0;f.x=f.i?819:461;f.y=FLOOR;f.vx=f.vy=0;f.inv=.26;f.pose='idle'}
        }
        if(f.i===0)f.energy=Math.min(100,f.energy+dt*50);
      }
      if(f.hp>0){
        if(f.device<0)this.collect(f,this.ai(f,dt),dt);
        this.control(f,dt);
      }else{f.death+=dt;f.vx*=CombatMath.damping(.065,dt)}
      this.physics(f,dt);
    }
    for(const f of this.units)for(const g of this.units)if(g.i>f.i&&f.hp&&g.hp&&!f.inv&&!g.inv&&Math.abs(f.y-g.y)<68){
      const overlap=43-Math.abs(g.x-f.x);
      if(overlap>0){
        const push=Math.min(4,overlap*.5)*(Math.sign(g.x-f.x)||1);
        f.x=clamp(f.x-push,WALL,1280-WALL);g.x=clamp(g.x+push,WALL,1280-WALL)
      }
    }
    this.advanceShots(dt);
    for(const f of this.units)if(typeof stepFighterPose==='function')stepFighterPose(f,this.t,dt);
    if(!this.practice){
      const alive=new Set(this.units.filter(f=>f.hp).map(f=>f.team)).size;
      if(this.time<=0||alive<=1)this.finishRound();
      else if(this.rift)this.riftStep(dt,alive)
    }
  }
}
