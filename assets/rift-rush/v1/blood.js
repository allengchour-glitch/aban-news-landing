// FX only. A separate random stream keeps visual quality settings from changing the battle.
const InkFX = (() => {
  const {abs,max,min,cos,sin,PI} = Math;
  const tau=2*PI, dark='#390516', red='#ba061d', scarlet='#ff112c', light='#ff6660';
  function state(game) {
    return game.ink??={spray:[], jets:[], parts:[], stains:[], low:game.options.low,
      seed:(8273+game.round*1931)|0};
  }
  function random(s) {
    s.seed=(Math.imul(s.seed,1664525)+1013904223)>>>0;
    return s.seed/4294967296;
  }
  function cap(list,n) {
    if(list.length>n)list.splice(0,list.length-n);
  }
  function drop(s,x,y,vx,vy,r,front,life=1.55) {
    s.spray.push({x,y,vx,vy,r,front,life});
  }
  function stain(s,x,y,r,ledge) {
    if(x<0||x>1280)return;
    const w=min(58,r*(3.5+random(s)*4));
    const h=2+min(6,r*.9);
    s.stains.push({x,y:y+(ledge?0:1.5),ledge,w,h,age:0,
      leak:w>12?(ledge?23:36)*random(s)+4:0,seed:random(s)});
  }
  function addPart(s,g,kind,x,y,vx,vy,angle,r,spin) {
    s.parts.push({hero:g.hero,dir:g.dir,kind,x:g.x+x,y:g.y+y,
      vx,vy,angle,r,spin,age:0,trail:0,bounces:0,ground:null,
      life:kind==='shard'?.79:s.practice?.97:kind==='chunk'?1.34:2.7});
  }
  function hit(game,f,g,damage,dir,hard,ultimate,ko) {
    const s=state(game),rand=()=>random(s);
    s.practice=game.practice;
    s.low=game.options.low;
    const big=hard||ultimate;
    // A heavy launcher draws a steep arc, projectiles tear a horizontal wake.
    const vy=g.vy||0, angle=max(-1.02,min(.37,vy*.00074-.24));
    const val=ko?1.79:big?1.28:.79;
    const strength=val*min(1.2,.86+damage*.014);
    const x=g.x-dir*6, y=g.y-53;
    const count=s.low?(ko?31:big?14:7):(ko?107:big?47:20);
    for(let i=0;i<count;i++) {
      const power=(230+rand()*640)*strength;
      const a=angle+(rand()-.5)*(i%4?1.15:3.3);
      const sign=i%6?dir:-dir, offset=rand()*24;
      drop(s,x+offset*cos(a)*sign,y+offset*sin(a)+rand()*13-6,
        power*cos(a)*sign,power*sin(a)-55-rand()*90,
        (.85+rand()**2*3.5)*val,i%3===0);
    }
    const tails=(ko?18:big?11:5)*(s.low?.52:1);
    for(let i=0;i<tails;i++) {
      const a=angle+(rand()-.5)*(i%3?1.25:3);
      const side=dir*(i%5?1:-1),len=(91+rand()*173)*strength;
      s.jets.push({x,y:y+rand()*14-7,dx:cos(a)*len*side,dy:sin(a)*len,
        bend:(rand()-.58)*len*.52,r:(1.8+rand()*8.2)*strength,
        age:0,life:(.18+rand()*.18)*(ko?1.3:1),front:i%4===1});
    }
    // A new impact shakes nearby fragments loose, even in a four-way brawl.
    if(big&&!s.low)for(const p of s.parts) {
      const force=1-Math.hypot(p.x-x,p.y-y)/200;
      if(force<=0||p.life-p.age<.3)continue;
      p.ground=null;p.bounces=0;
      p.vy=min(0,p.vy)-330*force;
      p.vx+=dir*260*force;
      p.spin+=dir*8*force;
    }
    if(big)for(let i=0;i<(s.low?2:6);i++) {
      addPart(s,g,'shard',(rand()-.5)*33,-55+rand()*25,
        dir*(rand()-.36)*973,-118-rand()*487,rand()*6,2+rand()*3,(rand()-.5)*40);
    }
    if(ko) {
      g.dismembered=true;
      // Keep each piece legible even when the finishing hit lands against a wall.
      const d=g.x>1050?-1:g.x<230?1:dir;
      addPart(s,g,'head',0,-80,d*(285+rand()*240),-775,0,15,10*d);
      addPart(s,g,'body',0,-52,d*224,-402,.22,10,-12*d);
      for(const k of [-1,1]) {
        addPart(s,g,'arm',k*19,-52,d*134+k*673,-544+k*94,k*.83,6,k*18);
        addPart(s,g,'leg',k*12,-23,d*123+k*411,-348+k*105,k*1.25,6,k*13);
      }
      if(g.y>FLOOR-25)stain(s,g.x,FLOOR,12,null);
    }
    trim(s);
  }
  // A second fan crosses the first one on a critical impact. Reuse the
  // existing fragment and spray fields so recorded frames stay self-contained.
  function crush(game,g,dir,ko) {
    if(!game.options.blood)return;
    const s=state(game), rand=()=>random(s), x=g.x,y=g.y-53;
    const side=x>1070?-1:x<210?1:dir;
    s.low=game.options.low;s.practice=game.practice;
    const n=s.low?(ko?4:2):(ko?9:4);
    for(let i=0;i<n;i++) {
      const d=i%3?side:-side, a=-(.15+rand()*1.27);
      const len=(176+rand()*165)*(ko?1.27:1);
      const dx=d*cos(a)*len,dy=sin(a)*len;
      s.jets.push({x,y,dx,dy,bend:d*len*(i%2?.28:-.37),r:(ko?13:9)+rand()*8,
        age:0,life:.26+rand()*.17,front:false});
      for(let j=0;j<(s.low?2:5);j++) {
        const q=.085+rand()*.29;
        drop(s,x+dx*q,y+dy*q,dx*1.79+rand()*91,dy*1.81+rand()*91,2+rand()*5.7,j===0,.96);
      }
      const speed=392+rand()*(ko?636:378);
      addPart(s,g,'chunk',dx*.065,-53+dy*.065,cos(a)*speed*d,sin(a)*speed-75,
        rand()*tau,4+rand()*(ko?6:3.5),d*(8+rand()*18));
    }
    // A wide ink-blot at the strike point blooms during the hit freeze.
    const bloom={hero:g.hero,dir:side,kind:'burst',x,y,vx:0,vy:0,r:ko?165:107,
      angle:rand()*.74-.57,age:0,life:ko?.315:.21};
    s.parts.push(bloom);
    trim(s);
  }
  function trim(s) {
    cap(s.jets,s.low?13:50);
    cap(s.spray,s.low?75:335);
    const maxParts=s.low?24:48;
    if(s.parts.length>maxParts) {
      let remove=s.parts.length-maxParts, keep=0;
      for(const p of s.parts) {
        if(remove&&(p.kind==='shard'||p.kind==='chunk'))remove--;
        else s.parts[keep++]=p;
      }
      s.parts.length=keep;
      cap(s.parts,maxParts);
    }
    cap(s.stains,s.low?28:92);
  }
  // Rebound spray follows the outgoing impulse. A wall leaves tall streaks,
  // a floor leaves low pools. Both use the same seven recorded stain fields.
  function splat(game,g,dir,ground=false) {
    if(!game.options.blood)return;
    const s=state(game), rand=()=>random(s);
    s.practice=game.practice;s.low=game.options.low;
    const x=g.x-(ground?0:dir*32), y=g.y-(ground?4:49);
    if(ground) {
      const ledge=game.platforms.find(p=>p.hp>0&&abs(p.y-g.y)<4&&x>=p.x-5&&x<p.x+p.w+5);
      for(let i=-1;i<=1;i++)stain(s,x+i*37,g.y,8+rand()*4,ledge);
    } else {
      for(let i=0;i<(s.low?5:11);i++) {
        const spread=i===0?0:rand()-.5;
        s.stains.push({x:x+dir*(rand()*17-4),y:y+spread*166,
          w:3+rand()*8,h:14+(1-abs(spread)*2)*(rand()*44+17),age:0,
          leak:26+rand()*79,seed:rand()});
      }
    }
    for(let i=0;i<(s.low?16:56);i++) {
      const a=ground?-.17-rand()*1.19:-1.25+rand()*1.9;
      const d=ground&&i%2?-dir:dir, speed=321+rand()*706;
      drop(s,x+d*rand()*17,y-rand()*(ground?7:28),d*cos(a)*speed,
        sin(a)*speed-81,1.1+rand()**2*4.6,i%3===0,1.17);
    }
    for(let i=0;i<(s.low?6:13);i++) {
      const a=ground?-.16-rand()*1.09:-1.35+rand()*2.07;
      const d=ground&&i%2?-dir:dir, len=101+rand()*205;
      s.jets.push({x,y:y-(ground?0:rand()*24),dx:d*len*cos(a),dy:len*sin(a),
        bend:(rand()-.5)*len*.39,r:4+rand()*10,age:0,life:.18+rand()*.16,front:i%4===1});
    }
    for(let i=0;i<(s.low?3:7);i++) {
      const d=ground&&i%2?-dir:dir;
      addPart(s,g,'shard',x-g.x+dir*7,y-g.y-rand()*13,d*(141+rand()*543),
        -175-rand()*395,rand()*tau,3+rand()*3,d*(5+rand()*22));
    }
    trim(s);
  }
  // Intersect motion with the top of a platform. The flag handles a platform
  // breaking after drops have landed, including fragments which need to fall.
  function crossed(game,x,prev,y) {
    if(y<prev)return null;
    for(const p of game.platforms) {
      if(p.hp>0&&prev<=p.y&&p.y<=y&&x>=p.x&&x<=p.x+p.w)return p;
    }
    return null;
  }
  function step(game,dt) {
    const s=game.ink;
    if(!s)return;
    let keep=0;
    for(const j of s.jets) {
      j.age+=dt;
      if(j.age<j.life)s.jets[keep++]=j;
    }
    s.jets.length=keep;
    keep=0;
    for(const b of s.stains) {
      b.age+=dt;
      if(b.age<8&&(!b.ledge||b.ledge.hp>0))s.stains[keep++]=b;
    }
    s.stains.length=keep;
    keep=0;
    for(const p of s.parts) {
      p.age+=dt;
      if(p.age>=p.life)continue;
      s.parts[keep++]=p;
      if(p.kind==='burst')continue;
      if(p.ground) {
        if(p.ground.hp<=0){p.ground=null;p.bounces=0}
        else continue;
      }
      const prev=p.y+p.r;
      p.vy+=1650*dt;
      p.x+=dt*p.vx;p.y+=dt*p.vy;
      p.angle+=dt*p.spin;
      if(p.x<p.r||p.x>1280-p.r) {
        p.vx*=-.62;p.x=max(p.r,min(1280-p.r,p.x));p.spin*=-.72;
      }
      const ledge=crossed(game,p.x,prev,p.y+p.r);
      if(ledge||p.y+p.r>=FLOOR) {
        const y=ledge?ledge.y:FLOOR;
        p.y=y-p.r;
        if(p.kind!=='shard'&&p.bounces<(s.low?1:2)) {
          const scale=p.bounces?.54:1;
          stain(s,p.x,y,p.r*.94*scale,ledge);
          for(let n=0;n<(s.low?2:6);n++)
            drop(s,p.x,y-3,(random(s)-.5)*584*scale,(-65-random(s)*228)*scale,1.5+random(s)*3,true,.55);
          if(!s.low&&!p.bounces&&p.vy>240)for(const d of [-1,1]) {
            s.jets.push({x:p.x,y:y-1,dx:d*(30+random(s)*62),dy:-19-random(s)*47,
              bend:d*23,r:p.r*.78,age:0,life:.19,front:false});
          }
        }
        p.bounces++;
        if(p.bounces>=3||p.vy<108) {
          p.ground=ledge||{hp:1};
          if(p.kind!=='head')p.angle=Math.round(p.angle/PI)*PI;
        }else{
          p.vy*=p.kind==='chunk'?-.51:-.41;p.vx*=.61;p.spin*=-.67;
        }
      }
      if(p.kind!=='shard'&&p.age<.53&&p.trail<=p.age) {
        drop(s,p.x,p.y,.23*p.vx,.27*p.vy,2.4+random(s)*2.7,false);
        p.trail+=s.low?.105:p.kind==='chunk'?.065:.037;
      }
    }
    s.parts.length=keep;
    keep=0;
    for(const b of s.spray) {
      b.life-=dt;
      if(b.life<=0||b.x<-18||b.x>1298)continue;
      const prev=b.y;
      b.x+=b.vx*dt;b.vx*=1-dt*1.68;b.vy+=1690*dt;b.y+=b.vy*dt;
      const ledge=crossed(game,b.x,prev,b.y);
      if(ledge||b.y>=FLOOR) {
        if(b.r>1.58)stain(s,b.x,ledge?ledge.y:FLOOR,b.r,ledge);
      } else s.spray[keep++]=b;
    }
    s.spray.length=keep;
    trim(s);
  }
  function oval(c,x,y,w,h,color) {
    c.fillStyle=color;c.beginPath();c.ellipse(x,y,w,h,0,0,tau);c.fill();
  }
  function line(c,x,y,u,v,width,color) {
    c.beginPath();c.moveTo(x,y);c.lineTo(u,v);
    c.lineWidth=width;c.strokeStyle=color;c.stroke();
  }
  function puddle(c,b,low) {
    const grow=1-(1-min(1,b.age*5))**3;
    const {x,y,seed}=b, w=b.w*grow,h=b.h;
    c.globalAlpha=min(1,(8-b.age)*.7);
    const dx=x+w*seed*.34;
    if(b.h>b.w) {
      const hh=h*grow;
      oval(c,x,y,w+1,hh,dark);
      oval(c,x,y,w,hh*.96,red);
      const end=min(FLOOR,y+hh*.65+b.leak*min(1,b.age*.95));
      line(c,dx,y,dx,end,3.7,dark);
      line(c,dx,y,dx,end,2.25,scarlet);
      oval(c,dx,end,2.4,4,red);
      oval(c,x-w*.27,y,w*.24,hh*.75,scarlet);
      return;
    }
    oval(c,x,y,w+1,h*.87,dark);
    if(b.leak>0&&!low) {
      const end=y+b.leak*min(1,b.age*1.47);
      line(c,dx,y,dx,end,4.4,dark);
      line(c,dx,y,dx,end,2.7,red);
      oval(c,dx,end,2.4,3.3,scarlet);
    }
    oval(c,x,y-.9,w,h*.67,red);
    oval(c,x-w*.49,y-1,w*.42,h*.33,scarlet);
    if(!low) {
      oval(c,x+w*.28,y-1.2,w*.16,.8,light);
      oval(c,x+w*1.21,y-h*.28,2.7*seed,1.6,red);
    }
  }
  function pools(c,stains,detail) {
    if(!stains.length)return;
    // Draw overlapping pools as one silhouette, then paint thin reflections.
    for(let pass=0;pass<(detail===3?1:2);pass++) {
      c.beginPath();
      for(const b of stains) {
        const wall=b.h>b.w;
        if(!wall&&b.w<detail*4.5)continue;
        const grow=min(1,b.age*11,8-b.age);
        const x=b.x,y=b.y;
        let w=b.w*grow,h=b.h*.71*grow;
        if(pass) {
          if(wall)w*=.32;
          else {h*=.46;w*=.7}
        }
        c.moveTo(x-w,y);
        if(detail===3) {
          c.lineTo(x,y-h);c.lineTo(x+w,y);c.lineTo(x,y+h);
        } else {
          c.quadraticCurveTo(x,y-2*h,x+w,y);
          c.quadraticCurveTo(x,y+2*h,x-w,y);
        }
        c.closePath();
        if(!pass&&b.leak&&(wall||detail===1&&b.w>17)) {
          const dx=x+w*b.seed*.34;
          const end=min(FLOOR+24,y+(wall?h*.8:0)+b.leak*min(1,b.age*1.5)*grow);
          c.moveTo(dx-2,y);c.lineTo(dx+2,y);c.lineTo(dx,end);c.closePath();
        }
      }
      if(!pass&&detail===1){c.strokeStyle=dark;c.lineWidth=1.6;c.stroke()}
      c.fillStyle=pass?scarlet:red;c.fill();
    }
  }
  function jet(c,j,detail) {
    const t=j.age/j.life,k=.34+.66*(1-(1-t)**3);
    const tail=t**1.6, x=j.x+tail*j.dx, y=j.y+tail*j.dy+29*t*t;
    const dx=(k-tail)*j.dx,dy=(k-tail)*j.dy;
    const w=j.r*(1-t)**1.4;
    c.globalAlpha=min(1,(1-t)*3);
    const len=max(.01,Math.hypot(dx,dy));
    const nx=-dy/len,ny=dx/len;
    const bx=x+.55*dx+j.bend*nx*(1-t),by=y+.55*dy+j.bend*ny*(1-t);
    const ex=x+dx,ey=y+dy;
    c.beginPath();
    c.moveTo(x-w*nx,y-w*ny);
    c.quadraticCurveTo(bx-w*.5*nx,by-w*.5*ny,ex,ey);
    c.quadraticCurveTo(bx+w*nx,by+w*ny,x+w*nx,y+w*ny);
    c.fillStyle=red;c.fill();
    if(detail<3){c.strokeStyle=dark;c.lineWidth=1.15;c.stroke()}
    if(detail>=2&&w<3)return;
    c.beginPath();c.moveTo(x+w*.7*nx,y+w*.7*ny);
    c.quadraticCurveTo(bx+w*.62*nx,by+w*.62*ny,ex,ey);
    c.strokeStyle=scarlet;c.lineWidth=max(1,w*.4);c.stroke();
    if(detail>=1)return;
    // Flying secondary flecks continue the ragged edge of the brushstroke.
    oval(c,ex+dx*.046,ey+dy*.046,.8+w*.26,.7+w*.2,red);
    oval(c,ex+dx*.09+3,ey+dy*.09-2,1.3,.95,red);
    if(w>3) {
      c.beginPath();
      c.moveTo(x+nx*w*1.6,y+ny*w*1.6);
      c.quadraticCurveTo(bx+nx*w*2.1,by+ny*w*2.1,ex+nx*w*.7,ey+ny*w*.7);
      c.strokeStyle=red;c.lineWidth=1.7;c.stroke();
    }
  }
  function segment(c,p,t) {
    const col=p.hero.color;
    c.save();c.translate(p.x,p.y);c.rotate(p.angle);
    c.globalAlpha=min(1,(p.life-p.age)*2.3);
    if(p.kind==='head') {
      c.scale(p.dir,1);
      drawFighterHead(c,p.hero,t);
      oval(c,0,14,6,2.7,red);
    } else if(p.kind==='chunk') {
      const r=p.r;
      c.beginPath();c.moveTo(-1.32*r,-.47*r);c.lineTo(-.26*r,-r);
      c.lineTo(.1*r,-.56*r);c.lineTo(r,-.35*r);c.lineTo(.8*r,.58*r);
      c.lineTo(.13*r,r);c.lineTo(-.84*r,.59*r);c.closePath();
      c.fillStyle=dark;c.fill();c.strokeStyle='#150318';c.lineWidth=1.5;c.stroke();
      c.beginPath();c.moveTo(-1.25*r,-.4*r);c.lineTo(-.31*r,-.85*r);c.lineTo(.1*r,-.31*r);
      c.lineTo(.94*r,-.26*r);c.lineTo(-.43*r,.35*r);c.closePath();c.fillStyle=scarlet;c.fill();
      line(c,-.4*r,.69*r,.32*r,.51*r,1.45,col);
    } else if(p.kind==='shard') {
      c.fillStyle='#101122';c.strokeStyle=col;c.lineWidth=1.4;
      c.beginPath();c.moveTo(-p.r*2,1);c.lineTo(-1,-p.r);
      c.lineTo(p.r*2.5,0);c.lineTo(2,p.r*.7);c.closePath();c.fill();c.stroke();
    } else {
      const leg=p.kind==='leg',torso=p.kind==='body';
      const len=torso?14:leg?18:15,r=torso?8:leg?5:4.1;
      const mid=torso?0:leg?-4:5;
      for(const [w,paint] of [[r*2+3,col],[r*2,'#070817']]) {
        line(c,-len,0,-1,mid,w,paint);
        line(c,-1,mid,len,0,w,paint);
      }
      if(torso) {
        line(c,-9,-8,-9,7,4,col);line(c,6,-8,8,7,3,col);
        line(c,-6,-3,3,3,1.6,'#696582');
        oval(c,len,0,3,7,red);
      } else {
        line(c,len,0,len+1,leg?-9:0,r*2+1,'#090817');
        line(c,8,mid*.66-r,10,mid*.66+r,2,col);
        line(c,11,mid*.38-r,13,mid*.38+r,1.2,'#bbbcd4');
      }
      oval(c,-len-2,0,3,r+.7,red);oval(c,-len-3,-1,1.6,r*.48,scarlet);
    }
    c.restore();
  }
  function bloom(c,p,detail) {
    const t=p.age/p.life, r=p.r*(.72+.54*(1-(1-t)**3));
    c.save();c.translate(p.x,p.y);c.rotate(p.angle);c.scale(p.dir,.69);
    c.globalAlpha=(1-t*t)*.94;
    const n=detail>=2?12:23;
    const core=r*(1-t)*.35;
    oval(c,0,0,core,core*.92,red);
    for(let layer=0;layer<(detail>=2?1:2);layer++) {
      c.beginPath();
      for(let i=0;i<n;i++) {
        const a=tau*i/n;
        const base=(.34+.1*sin(17*i))*r*(1-t);
        const edge=r*(.65+.33*sin(i*13.75+p.angle))*(layer?.71:1);
        const cut=layer?.25:.54;
        c.moveTo(cos(a-cut)*base,sin(a-cut)*base);
        c.lineTo(cos(a)*edge,sin(a)*edge);
        c.lineTo(cos(a+cut*.67)*base,sin(a+cut*.67)*base);c.closePath();
      }
      c.fillStyle=layer?scarlet:red;c.fill();
      if(!layer&&detail<2){c.strokeStyle=dark;c.lineWidth=1.25;c.stroke()}
    }
    if(t<.54) {
      const flash=core*(1-t/.54);
      c.fillStyle=light;
      c.beginPath();c.moveTo(-flash*1.2,0);c.lineTo(-flash*.18,-flash*.16);
      c.lineTo(0,-flash*.84);c.lineTo(flash*.18,-flash*.16);
      c.lineTo(flash*1.46,0);c.lineTo(flash*.18,flash*.16);
      c.lineTo(0,flash*.71);c.lineTo(-flash*.18,flash*.16);c.closePath();c.fill();
    }
    c.restore();
  }
  function spray(c,list,front,detail) {
    if(!list.length)return;
    c.beginPath();
    // All teardrops in a layer share one stroke and fill. The direction
    // comes directly from velocity, including at the apex of a throw.
    const cut=[0,1.2,1.94,2.7][detail];
    for(const b of list) {
      if(b.front!==front||b.r<cut)continue;
      const k=min(.036,.014+b.r*.003);
      const r=b.r*(detail>=2?1.13:.85),x=b.x,y=b.y;
      const s=r/Math.sqrt(b.vx*b.vx+b.vy*b.vy+1);
      const u=b.vx*s,v=b.vy*s;
      c.moveTo(x-b.vx*k,y-b.vy*k);
      c.lineTo(x+v,y-u);
      if(!detail&&r>1.25) {
        c.bezierCurveTo(x+v+u*1.33,y-u+v*1.33,x-v+u*1.33,y+u+v*1.33,x-v,y+u);
      } else if(detail<2) {
        c.quadraticCurveTo(x+u*1.7,y+v*1.7,x-v,y+u);
      } else c.lineTo(x-v,y+u);
      c.closePath();
    }
    if(detail<2) {
      c.lineWidth=1.65;c.strokeStyle=dark;c.stroke();
    }
    c.fillStyle=detail===3?'#d10a24':red;c.fill();
    if(detail===3)return;
    c.beginPath();
    for(const b of list)if(b.front===front&&b.r>1.5+detail*.76) {
      const r=b.r*.64;
      c.moveTo(b.x+r,b.y);c.arc(b.x,b.y,r,0,tau);
    }
    c.fillStyle=scarlet;c.fill();
    if(detail===0) {
      c.beginPath();
      for(const b of list)if(b.front===front&&b.r>3.3) {
        c.moveTo(b.x+.3,b.y-1.2);c.arc(b.x-.7,b.y-1.2,1,0,tau);
      }
      c.fillStyle=light;c.fill();
    }
  }
  function draw(ctx,game,front,detail=0) {
    const s=game.ink;
    if(!s)return;
    detail=min(3,max(s.low?2:0,detail|0));
    ctx.save();ctx.lineCap='round';ctx.lineJoin='round';
    if(!front) {
      if(detail)pools(ctx,s.stains,detail);
      else for(const b of s.stains)puddle(ctx,b,false);
    }
    if(s.jets.length||!front&&s.parts.length) {
      ctx.save();ctx.beginPath();ctx.rect(-25,-25,1330,FLOOR+30);ctx.clip();
      if(!front)for(const p of s.parts)if(p.kind==='burst')bloom(ctx,p,detail);
      for(const j of s.jets)if(j.front===front&&j.r>=detail*1.4)jet(ctx,j,detail);
      ctx.restore();
    }
    ctx.globalAlpha=1;
    spray(ctx,s.spray,front,detail);
    if(front)for(const p of s.parts) {
      if(p.kind==='burst'||p.kind==='shard'&&p.r<detail*1.5)continue;
      if(p.kind==='chunk'&&p.r<detail*2.3)continue;
      segment(ctx,p,game.t);
    }
    ctx.restore();
  }
  return {hit,splat,crush,step,draw};
})();
