// Japan: entry order matches the portraits in the third character panel.
const Japan=(()=>{
  const fighters=[
    ['Hayate','#34ffdd','Raben-Ninja','wind',1.16,.92,16,
      ['Rabenflug','Kreuze die Bahn des Gegners mit beiden Klingen.'],
      ['Federwurf','Drei scharfe Federn laufen vor dir zusammen.'],
      ['Mitternachtsschwarm','Der Schwarm durchkreuzt dein Ziel mit acht Flügelschlägen.']],
    ['Hikari','#ffc527','Hüterin des Lichts','sun',1.03,.96,4,
      ['Schreintor','Reise durch zwei Lichttore. Beide Tore stoßen Gegner weg.'],
      ['Himmelslicht','Ein Lichtpfeiler fällt auf das markierte Ziel.'],
      ['Goldener Pilgerweg','Eine Reihe goldener Tore öffnet sich entlang der Arena.']],
    ['Shin','#ff2855','Oni-Samurai','blade',.98,1.04,25,
      ['Narbenmal','Der Schnitt deiner Klinge bricht nach kurzer Zeit erneut auf.'],
      ['Oni-Zahn','Eine rote Welle stiehlt deinem Ziel Lebenskraft.'],
      ['Riss im Siegel','Versiegele das Ziel mit vier Schnitten und sprenge das Siegel.']],
    ['Hotaru','#b08aff','Falterhexe','flower',1.04,.95,7,
      ['Flügelstaub','Wirble lähmenden Staub auf und springe rückwärts.'],
      ['Zwillingsfalter','Zwei Falter verfolgen dein Ziel in geschwungenen Bahnen.'],
      ['Traumkokon','Fange deine Gegner in einem leuchtenden Kokon und öffne seine Flügel.']],
    ['Rei','#81dfff','Eisfüchsin','ice',1.08,.95,22,
      ['Fuchsspur','Gleite durch den Gegner und friere ihn mit deiner Klinge ein.'],
      ['Kristallschweif','Schieße drei Eissplitter ab. Der letzte friert das Ziel ein.'],
      ['Neun Schweife','Neun Frostschweife treffen aus wechselnden Richtungen.']],
    ['Daichi','#fd8130','Sumo-Meister','mountain',.88,1.17,8,
      ['Ringstoß','Ein wuchtiger Stoß beider Hände schleudert Gegner weit zurück.'],
      ['Lavakern','Eine schwere Magmakugel hebt dein Ziel aus dem Stand.'],
      ['Feuerring','Springe vor und erzeuge bei der Landung zwei Feuerwellen.']],
    ['Tsubaki','#ff569f','Kamelien-Kunoichi','flower',1.09,.95,15,
      ['Gegenwind','Ziehe Gegner mit dem Sog deines Fächers in Schlagdistanz.'],
      ['Stahlblüte','Dein Fächer kann auf dem Hinweg und beim Rückflug treffen.'],
      ['Kamelienkrone','Ein Kranz aus scharfen Blütenblättern schließt sich um das Ziel.']],
    ['Riku','#508bff','Drachenfaust','wave',1,1.07,4,
      ['Blaue Hörner','Stoße dein Ziel mit einem doppelten Aufwärtshaken in die Luft.'],
      ['Drachenatem','Halte die Taste, um den blauen Energiestrahl aufzuladen.'],
      ['Wolkendrache','Ein Donnerdrache jagt durch die Reihen der Gegner.']],
    ['Kaede','#fc4931','Ahornläuferin','wind',1.15,.92,16,
      ['Herbstwind','Sprinte mit zwei Klingen vor und schlage im Sprung nach.'],
      ['Ahornregen','Lass glühende Blätter schräg auf dein Ziel herabfallen.'],
      ['Rotgoldener Tanz','Trage das Ziel in einer Spirale empor und wirf es zu Boden.']],
    ['Shiro','#d4e2ff','Sturmmönch','orbit',1,.99,7,
      ['Stille Mitte','Schütze dich kurz, löse nahe Geschosse auf und stoße Gegner weg.'],
      ['Perlenkette','Schicke drei versetzte Gebetsperlen auf dein Ziel.'],
      ['Weißer Sturm','Blitze durchziehen die Arena und entladen sich über allen Gegnern.']],
    ['Aoi','#1ce997','Bambus-Ronin','blade',1.03,.97,25,
      ['Grüner Hieb','Ein weiter Schwerthieb treibt Bambus aus dem Boden.'],
      ['Blattspitzen','Zwei versetzte Blätter durchdringen die gegnerischen Reihen.'],
      ['Smaragdwald','Ein Bambushain wächst unter deinen Feinden und bricht durch Plattformen.']],
    ['Yoru','#ae55ff','Seelensammler','flame',1,.98,10,
      ['Dämmerschritt','Springe in den Rücken des Gegners und greife mit einer Schattenklinge an.'],
      ['Geisterlicht','Ein violettes Irrlicht verfolgt dein Ziel und raubt Lebenskraft.'],
      ['Nachtmahl','Sammle die Lebenskraft getroffener Gegner unter einem dunklen Mond.']],
    ['Rin','#a3e635','Kettenvirtuosin','blade',1.15,1.08,18,
      ['Kettenpeitsche','Die Kette schießt nach vorn und trifft noch auf Distanz.'],
      ['Kettenring','Ein schwerer Kettenring fliegt los und kehrt zu dir zurück.'],
      ['Kettengewitter','Blitzketten springen achtmal von Gegner zu Gegner.']]
  ];
  for(const [name,color,title,icon,speed,power,reach,...list] of fighters){
    const id=name.toLowerCase(),index=roster.length;
    const moves=list.map(([name,info],n)=>({name,info,id:id+'-'+n}));
    roster.push({id,index,name,color,title,icon,speed,power,reach,moves,flip:index%2});
  }
  // Helpers for the glowing brush strokes. Hits always go through the core engine.
  function line(game,f,x,y,x2,y2,size=10,life=.23){
    game.effect('trail',x,y,f.color,life,{x2,y2,size});
  }
  function motif(game,f,style,x,y,size,life,props={}){
    if(game.options.low)return;
    game.effect('tech',x,y,f.color,life,{hero:f.hero,dir:f.dir,style,size,...props});
  }
  function gate(game,f,x,y,k){
    for(const s of [-1,1])line(game,f,x+s*60*k,y,x+s*52*k,y-147*k,10*k,.4);
    line(game,f,x-92*k,y-143*k,x+92*k,y-143*k,14*k,.4);
    line(game,f,x-72*k,y-115*k,x+72*k,y-115*k,8*k,.4);
    game.effect('sigil',x,y-64*k,f.color,.32,{size:46*k});
  }
  function wings(game,f,x,y,k){
    motif(game,f,'wake',x,y,121*k,.48);
    for(const s of [-1,1]){
      const outline=[[0,0],[61,-93],[126,-109],[110,-41],[65,-7],[85,39],[57,74],[29,60],[0,0]];
      for(let i=1;i<outline.length;i++){
        const [x1,y1]=outline[i-1],[x2,y2]=outline[i];
        line(game,f,x+s*k*x1,y+k*y1,x+s*k*x2,y+k*y2,6*k,.35);
        if(i===2||i===4||i===6)line(game,f,x,y,x+s*k*x2,y+k*y2,8*k,.3);
      }
      game.effect('ring',x+s*k*78,y-k*55,f.color,.35,{size:21*k});
      game.effect('ring',x+s*k*51,y+k*31,f.color,.35,{size:13*k});
    }
  }
  function dragon(game,f,x,y,d){
    if(game.options.low)return;
    const brush=(x1,y1,x2,y2,r)=>line(game,f,x+d*x1,y+y1,x+d*x2,y+y2,r,.37);
    for(let i=0;i<12;i++){
      const bend=j=>Math.sin(j*.84)*57;
      brush(-i*34,bend(i),-i*34-34,bend(i+1),22-i*1.55);
    }
    brush(0,0,46,33,26);brush(41,34,89,37,15);brush(31,42,65,71,10);
    brush(9,9,-58,-55,10);brush(-34,-32,-32,-61,7);brush(26,6,-2,-71,8);
    brush(70,34,118,-18,3);brush(118,-18,165,-6,3);
    game.effect('ring',x+42*d,y+21,'#fff',.33,{size:8});
  }
  function echo(game,f){
    if(!game.options.low)game.ghosts.push({life:.16,f:{...f,action:null,inputs:null,queue:null}});
  }
  function shoot(game,f,kind,vx,vy,r,damage,props={}){
    return game.projectile(f,kind,vx*f.dir,vy,r,damage,props);
  }
  function skill(game,f,g){
    const c=f.color,d=f.dir,id=f.hero.id;
    f.cd.skill=cooldowns.skill;
    AudioFX.play('dash');
    const slash=(x,y,r)=>game.effect('slash',x,y,c,.26,{size:r,dir:d});
    const rush=(pose,vx,time,damage,kx,ky,radius,hitAt=1,hit=null)=>{
      f.vx=d*vx;f.vy=0;f.inv=.1;
      game.act(f,pose,time,hitAt,hit,{lock:true,hover:true,rush:true,hit:new Set(),damage,kx,ky,radius});
    };
    switch(id){
      case 'hayate':{
        const x=f.x,y=f.y-54;
        rush('rush',1470,.24,18,290,-318,78,.16,()=>{
          for(const s of [-1,1])line(game,f,x,y+s*41,f.x+d*95,y-s*41,11);
          motif(game,f,'line',x,y,12,.29,{x2:f.x+d*95,y2:y-41});
          slash(f.x+d*77,y,92);
        });
        break
      }
      case 'hikari':{
        f.inv=.29;f.vx=0;
        game.act(f,'cast',.37,.113,()=>{
          const x=f.x,y=f.y;
          const dest=clamp(x+d*clamp((g.x-x)*d-58,168,370),WALL,1280-WALL);
          gate(game,f,x,y,1);gate(game,f,dest,y,1);
          line(game,f,x,y-53,dest,y-53,23);
          f.x=dest;
          for(const o of game.units)if(Math.abs(y-o.y)<105&&Math.min(Math.abs(x-o.x),Math.abs(dest-o.x))<139){
            game.hit(f,o,19,490,-295,{ranged:true});
          }
        });
        break
      }
      case 'shin':{
        f.vx=d*430;
        game.act(f,'punch',.4,.14,()=>{
          const x=f.x+d*112,y=f.y-52;
          slash(x,y,154);
          for(const o of game.units)if(Math.abs(x-o.x)<132&&Math.abs(y-o.y+53)<95){
            if(!game.hit(f,o,10,163,-160,{dir:d,stun:.25}))continue;
            game.effect('sigil',o.x,o.y-53,c,.26,{size:59});
            game.later(.235,()=>{
              if(!o.hp)return;
              slash(o.x,o.y-53,90);
              game.hit(f,o,10,517,-317,{dir:d,ranged:true,hard:true});
            });
          }
        });break
      }
      case 'hotaru':{
        game.act(f,'cast',.38,.07,()=>{
          const x=f.x+d*84,y=f.y-52;
          wings(game,f,x,y,.9);
          game.area(f,x,y,150,76,15,50,-130,{dir:d,ranged:true,stun:.63});
          f.vx=-d*970;f.vy=-610;f.ground=false;
        });break
      }
      case 'rei':{
        const x=f.x;
        f.inv=.14;f.vx=d*1160;
        game.act(f,'dash',.25,.22,()=>{
          const delta=f.x-x;
          line(game,f,x,f.y-34,f.x+d*77,f.y-67,16);
          for(let i=0;i<5;i++)game.effect('pillar',x+delta*i/4+d*34,f.y,c,.26,{size:19,height:83+i*11});
          for(const o of game.units){
            if(Math.abs(o.x-(x+f.x)/2-d*32)>Math.abs(delta)/2+74||Math.abs(o.y-f.y)>90)continue;
            if(game.hit(f,o,15,0,-155,{freeze:true,dir:d})&&o.hp)o.frozen=o.stun=.41;
          }
        },{lock:true,hover:true});break
      }
      case 'daichi':{
        rush('punch',906,.285,20,1080,-248,90,.13,()=>{
          game.effect('puff',f.x,f.y,c,.42,{size:134});
          game.effect('ring',f.x+d*84,f.y-53,c,.28,{size:132});
        });break
      }
      case 'tsubaki':{
        game.act(f,'spin',.39,.14,()=>{
          const x=f.x,y=f.y-53;
          game.effect('pull',x,y,c,.3,{size:338});
          motif(game,f,'cut',x,y,167,.32,{angle:0});
          slash(x+d*115,y,148);
          for(const o of game.units){
            const gap=(o.x-x)*d;
            if(gap<0||gap>363||Math.abs(o.y-f.y)>113)continue;
            if(game.hit(f,o,14,0,-197,{dir:d,stun:.51,ranged:true})){
              line(game,f,o.x,o.y-54,x,y,9);
              o.vx=-d*(gap-54)*4;
            }
          }
        });break
      }
      case 'riku':{
        f.inv=.13;f.vx=d*874;
        game.effect('puff',f.x,f.y,c,.25,{size:59});
        game.act(f,'jab',.2,.074,()=>{
          game.area(f,f.x+d*77,f.y-48,106,50,7,143,-246,{fast:true,dir:d});
          if(f.stun)return;
          game.act(f,'heavy',.335,.104,()=>{
            game.area(f,f.x+d*75,f.y-88,103,80,13,210,-1010,{dir:d,hard:true});
            if(f.stun)return;
            f.vy=-851;f.ground=false;
            for(const s of [-1,1])game.effect('bolt',f.x+d*(57+s*28),f.y,c,.28,{x2:f.x+d*(101+s*38),y2:f.y-228});
          });
        });break
      }
      case 'kaede':{
        rush('rush',928,.32,9,362,-101,79,.225,()=>{
          slash(f.x+d*53,f.y-49,121);
          f.vy=-641;f.ground=false;f.vx=d*475;
          game.act(f,'spin',.26,.07,()=>{
            slash(f.x+d*17,f.y-47,119);
            game.area(f,f.x,f.y-45,133,83,12,446,-700,{dir:d,hard:true});
          });
        });break
      }
      case 'shiro':{
        f.inv=.21;
        game.act(f,'cast',.385,.099,()=>{
          const x=f.x,y=f.y-53;
          for(const shot of game.shots)if(!shot.ult&&shot.owner.team!==f.team&&CombatMath.hypot(shot.x-x,shot.y-y)<269){
            shot.life=0;game.burst(shot.x,shot.y,c,.72);
          }
          motif(game,f,'shield',x,y,239,.42);
          game.explode(f,x,y,239,19,{kx:740,ky:-350});
        });break
      }
      case 'aoi':{
        f.vx=d*218;
        game.act(f,'heavy',.43,.146,()=>{
          slash(f.x+d*87,f.y-64,157);
          for(let i=0;i<5;i++)game.effect('pillar',f.x+d*(32+i*61),f.y,c,.34,{size:16,height:155+i*16});
          game.area(f,f.x+d*131,f.y-100,149,108,19,212,-723,{dir:d,chip:1});
        });break
      }
      case 'yoru':{
        f.inv=.24;f.vx=0;
        game.act(f,'rush',.395,.106,()=>{
          const x=f.x,y=f.y;
          const reach=CombatMath.hypot(x-g.x,y-g.y)<477;
          f.x=clamp(reach?g.x+d*71:x+d*460,WALL,1280-WALL);
          if(reach){f.y=g.y;f.dir=-d}
          game.effect('pull',x,y-54,c,.19,{size:108});
          line(game,f,x,y-52,f.x,f.y-52,17);
          game.effect('slash',f.x+f.dir*59,f.y-53,c,.25,{size:125,dir:f.dir});
          game.area(f,f.x+f.dir*67,f.y-56,88,67,19,242,-354,{dir:f.dir,stun:.392});
        },{hover:true});break
      }
      case 'rin':{
        f.vx=d*430;f.inv=.12;
        game.act(f,'punch',.44,.13,()=>{
          const x=f.x+d*128,y=f.y-54;
          line(game,f,f.x,f.y-54,x,y,13);
          line(game,f,f.x,f.y-40,x,y+16,7);
          slash(x,y,118);
          game.area(f,x,y,104,64,14,388,-246,{dir:d});
          game.later(.13,()=>{
            if(!f.hp)return;
            line(game,f,f.x,f.y-54,x,y,11);
            slash(x,y,96);
            game.area(f,x,y,104,64,14,300,-196,{dir:d});
          });
        });break
      }
    }
  }
  function ranged(game,f,g){
    const c=f.color,d=f.dir,id=f.hero.id;
    f.cd.range=cooldowns.range;f.vx=0;
    if(id==='riku'){
      game.act(f,'charge',1,2,null);
      AudioFX.play('charge');return
    }
    game.act(f,'cast',.405,.131,()=>{
      AudioFX.play('shot');
      const x=f.x+d*42,y=f.y-51;
      switch(id){
        case 'hayate':{
          const distance=clamp((g.x-x)*d,114,930);
          for(const s of [-1,0,1])shoot(game,f,'bolt',1110,-s*1110*62/distance,15,8,{x,y:y+s*62,kx:235,ky:-133});
          break
        }
        case 'hikari':{
          const ex=g.x,ey=g.y;
          gate(game,f,ex,ey,1.15);
          game.later(.298,()=>{
            game.effect('pillar',ex,ey,c,.38,{size:95,height:ey});
            game.area(f,ex,ey/2,112,ey/2,21,306,-521,{chip:1,ranged:true});
          });break
        }
        case 'shin':shoot(game,f,'wave',1060,0,47,15,{drain:true});break;
        case 'hotaru':
          for(const s of [-1,1])shoot(game,f,'star',593,s*330,21,11,{y:y-40+s*32,home:2000,kx:207,ky:-72});
          break;
        case 'rei':
          for(let i=0;i<3;i++)game.later(i*.095,()=>{
            game.projectile(f,'ice',d*(1010+i*67),0,18,6,{x,y:y-24+i*23,kx:141,ky:-139,freeze:i===2});
          });
          break;
        case 'daichi':shoot(game,f,'flame',680,0,58,18,{y:y-3,kx:182,ky:-816,pierce:true});break;
        case 'tsubaki':{
          const edge=d>0?1280-x:x;
          shoot(game,f,'ring',1170,0,35,12,{turn:clamp(edge/1170,.075,.58),pierce:true,kx:298,ky:-273});
          break
        }
        case 'kaede':{
          const ex=g.x,ey=g.y;
          motif(game,f,'wake',ex-d*138,ey-357,99,.39);
          for(let i=0;i<5;i++){
            const h=257+i*62;
            game.projectile(f,'star',d*414,952,23,7,{x:ex+d*((i-2)*58-414*h/952),y:ey-51-h,kx:129,ky:191});
          }
          break
        }
        case 'shiro':
          for(const s of [-1,0,1])shoot(game,f,'orb',852,0,20,7,{x:x-d*Math.abs(s*48),y:y+s*47,home:1820,kx:240,ky:-86});
          break;
        case 'aoi':
          for(const s of [-1,1])shoot(game,f,'bolt',1180,0,17,10,{x:x-d*(1+s)*26,y:y+s*20,pierce:true,kx:435,ky:-176});
          break;
        case 'rin':{
          const edge=d>0?1280-x:x;
          shoot(game,f,'ring',1120,0,36,13,{turn:clamp(edge/1120,.075,.58),pierce:true,kx:296,ky:-258});
          break
        }
        case 'yoru':shoot(game,f,'flame',690,0,35,16,{drain:true,home:1780,life:2.3});break;
      }
    })
  }
  function ultimate(game,f,g){
    const c=f.color,d=f.dir;
    const enemies=game.units.filter(o=>o.team!==f.team&&o.hp);
    if(!enemies.length)return;
    if(!g.hp)g=game.target(f);
    motif(game,f,'wake',f.x,f.y-52,168,.59);
    const pulse=(n,delay,fn)=>{
      for(let i=0;i<n;i++)game.later(i*delay,()=>{if(f.hp)fn(i)});
    };
    const blast=(x,y,r,damage,props={})=>game.explode(f,x,y,r,damage,{ult:true,chip:3,...props});
    const hit=(o,dmg,kx,ky,props={})=>game.hit(f,o,dmg,kx,ky,{ult:true,fast:true,...props});
    switch(f.hero.id){
      case 'hayate':{
        game.act(f,'rush',.85,2,null,{super:true,hover:true});
        f.inv=.87;
        pulse(8,.104,i=>{
          if(!g.hp)return;
          const a=i*Math.PI*.75,x=g.x,y=g.y-52,dx=Math.cos(a)*193,dy=Math.sin(a)*161;
          const startX=f.x,startY=f.y;
          const nextX=clamp(x+(i%2?-1:1)*93,WALL,1280-WALL);
          const nextY=Math.max(139,g.y-(i===7?0:68+65*CombatMath.sin(i*1.45)));
          f.dir=Math.sign(nextX-startX)||d;
          f.action.pose=i%2?'spin':'rush';
          for(let j=1;j<=6;j++)game.later(j*.012,()=>{
            if(!f.hp||!f.action?.super)return;
            f.x=startX+(nextX-startX)*j/6;
            f.y=startY+(nextY-startY)*j/6;
            if(j===2||j===4)echo(game,f);
            if(j===6)f.dir=Math.sign(g.x-f.x)||d;
          });
          line(game,f,x+dx,y+dy,x-dx,y-dy,18);
          game.effect('slash',x,y,c,.225,{size:133,dir:i%2?1:-1});
          hit(g,i===7?12:7,i===7?734:0,i===7?-360:-167,{dir:i%2?1:-1});
        });break
      }
      case 'hikari':{
        const hitCount=new Map();
        pulse(9,.066,i=>{
          const x=d>0?i*144+64:1216-i*144;
          gate(game,f,x,FLOOR,1.9);
          game.effect('pillar',x,FLOOR,c,.24,{size:74,height:505});
          game.chip(x,FLOOR-275,97,275,3);
          for(const o of enemies)if(Math.abs(o.x-x)<161){
            const k=hitCount.get(o)||0;
            if(k<2&&hit(o,25,182,-371,{dir:d}))hitCount.set(o,k+1);
          }
        });break
      }
      case 'shin':{
        motif(game,f,'seal',g.x,g.y-51,125,.64);
        pulse(4,.109,i=>{
          if(!g.hp)return;
          const a=(i+.5)*Math.PI/4,dx=Math.cos(a)*249,dy=Math.sin(a)*234;
          line(game,f,g.x-dx,g.y-52-dy,g.x+dx,g.y-52+dy,16,.38);
          hit(g,6,0,-116);
        });
        game.later(.498,()=>blast(g.x,g.y-52,210,30));
        break
      }
      case 'hotaru':{
        f.action.hover=false;f.vy=-716;f.ground=false;
        wings(game,f,f.x,f.y-56,.64);
        game.later(.257,()=>{if(f.hp)wings(game,f,f.x,f.y-56,.87)});
        for(const o of enemies){
          game.effect('pull',o.x,o.y-52,c,.58,{size:305});
          game.effect('sigil',o.x,o.y-52,c,.58,{size:117});
          hit(o,15,0,0,{stun:.6});
        }
        game.later(.534,()=>{
          for(const o of enemies)if(o.hp){
            wings(game,f,o.x,o.y-52,1.47);
            hit(o,34,681,-590,{hard:true});
          }
        });break
      }
      case 'rei':{
        motif(game,f,'seal',g.x,g.y-51,146,.61);
        pulse(9,.079,i=>{
          if(!g.hp)return;
          const x=g.x,y=g.y-52,a=i*Math.PI*2/9;
          const dx=Math.cos(a)*199,dy=Math.sin(a)*159;
          line(game,f,x+dx,y+dy,x+dx*.54,y+dy*.54,29);
          line(game,f,x+dx*.54,y+dy*.54,x,y,13);
          hit(g,i===8?8:5,i===8?741:0,i===8?-380:0,{hard:i===8});
        });break
      }
      case 'daichi':{
        const tx=g.x,ty=g.y,ox=f.x,oy=f.y;
        motif(game,f,'seal',tx,ty,204,.51,{flat:true});
        game.act(f,'heavy',.65,2,null,{super:true,hover:true});
        f.inv=.72;
        pulse(29,.013,i=>{
          const t=i/28;
          f.x=ox+(tx-ox)*t;f.y=Math.max(139,oy+(ty-oy)*t-268*4*t*(1-t));
          if(i%3===0){echo(game,f);game.effect('puff',f.x,f.y,c,.21,{size:55})}
          if(i===28){
            blast(tx,ty-48,188,24,{kx:175,ky:-257});
            game.later(.197,()=>blast(tx,ty-48,399,22,{kx:872,ky:-528}));
          }
        });break
      }
      case 'tsubaki':{
        const x=g.x,y=g.y-51;
        motif(game,f,'seal',x,y,226,.54);
        game.effect('pull',x,y,c,.59,{size:329});
        for(let i=0;i<10;i++){
          const a=i*Math.PI/5;
          const dx=CombatMath.cos(a),dy=CombatMath.sin(a);
          game.effect('slash',x+214*dx,y+214*dy,c,.4,{size:109,dir:dx>0?1:-1});
          game.projectile(f,'star',-dx*696,-dy*696,22,5,{x:x+dx*258,y:y+dy*258,ult:true,home:1370,kx:89,ky:0});
        }
        game.later(.47,()=>game.burst(x,y,c,1.93));
        break
      }
      case 'riku':{
        let x=f.x,y=f.y-71;
        pulse(6,.131,i=>{
          const o=enemies[i%enemies.length].hp?enemies[i%enemies.length]:game.target(f);
          if(!o)return;
          const x2=o.x+(i%2?-1:1)*110,y2=o.y-154;
          game.effect('bolt',x,y,c,.26,{x2,y2});
          game.effect('bolt',x2,y2,c,.26,{x2:o.x,y2:o.y-53});
          game.effect('ring',x2,y2,c,.31,{size:85});
          if(i===4){
            const facing=o.x>640?1:-1;
            dragon(game,f,o.x-facing*139,o.y-148,facing);
          }
          x=x2;y=y2;
          hit(o,9,i===5?743:174,i===5?-730:-347,{hard:true});
        });break
      }
      case 'kaede':{
        game.act(f,'spin',.82,2,null,{super:true,hover:true});
        f.inv=.88;
        pulse(7,.106,i=>{
          if(!g.hp)return;
          const x=f.x,y=f.y-56,dir=i%2?1:-1;
          f.x=clamp(g.x-dir*69,WALL,1280-WALL);
          f.y=g.y;f.dir=dir;
          line(game,f,x,y,f.x,f.y-56,12);
          if(i%2===0)motif(game,f,'cut',f.x,f.y-51,121,.21,{angle:i===6?.8:-.46,full:true});
          game.effect('slash',g.x,g.y-58,c,.23,{size:125,dir});
          hit(g,i===6?16:7,i===6?411:0,i===6?1256:-508,{dir,hard:i===6});
        });break
      }
      case 'shiro':{
        for(const o of enemies){
          game.effect('sigil',o.x,o.y-52,c,.48,{size:142});
          hit(o,13,0,0,{stun:.44});
        }
        pulse(3,.123,i=>{
          for(const o of enemies)if(o.hp){
            const x=o.x,y=o.y-52;
            game.effect('bolt',i===0?0:i===1?1280:x,78,c,.28,{x2:x,y2:y});
            game.effect('ring',x,y,c,.28,{size:148});
            hit(o,12,i===2?652:0,i===2?-464:0);
          }
        });break
      }
      case 'aoi':{
        for(const o of enemies){
          const x=o.x;
          motif(game,f,'seal',x,o.y,175,.34,{flat:true});
          pulse(9,.037,i=>{
            const dx=(i-4)*38,h=414+CombatMath.sin(i*2)*90;
            if(i%3===1)game.effect('pillar',x+dx,FLOOR,c,.36,{size:25,height:h});
            line(game,f,x+dx,FLOOR,x+dx*1.3,FLOOR-h,7,.36);
            for(const s of [-1,1])line(game,f,x+dx*1.18,FLOOR-h*.7,x+dx*1.3+s*39,FLOOR-h*.7-44,5,.35);
            game.chip(x+dx,FLOOR-h/2,24,h/2,1);
          });
          game.later(.192,()=>{
            if(Math.abs(o.x-x)<201)hit(o,53,318,-1149,{hard:true});
          });
        }break
      }
      case 'yoru':{
        let stolen=0;
        for(const o of enemies){
          game.effect('pull',o.x,o.y-56,c,.33,{size:244});
          game.effect('sigil',o.x,o.y-51,c,.42,{size:110});
          motif(game,f,'cut',o.x,o.y-55,156,.43,{angle:-.39,full:true});
        }
        game.later(.313,()=>{
          for(const o of enemies){
            if(!hit(o,41,164,-284,{hard:true}))continue;
            game.effect('slash',o.x,o.y-51,c,.31,{size:194,dir:d});
            line(game,f,o.x,o.y-51,f.x,f.y-51,23,.44);
            stolen+=16;
          }
          if(!f.hp)return;
          const gain=Math.min(f.maxHP-f.hp,stolen,32);
          f.hp+=gain;
          if(gain)game.word(f,'+'+gain,'#65ff99');
        });break
      }
      case 'rin':{
        game.act(f,'cast',.8,2,null,{super:true,hover:true});
        f.inv=.82;
        let px=f.x,py=f.y-52,last=null;
        const treffer=new Map();
        pulse(8,.08,i=>{
          // Bevorzugt neue Ziele; bleibt nur das letzte Ziel übrig (z. B. im
          // Duell), springt der Blitz mit verringertem Schaden zu ihm zurück,
          // statt wirkungslos zu verpuffen.
          let foes=enemies.filter(o=>o.hp&&o!==last);
          if(!foes.length)foes=enemies.filter(o=>o.hp);
          if(!foes.length)return;
          const o=foes.reduce((a,b)=>CombatMath.hypot(b.x-px,b.y-py)<CombatMath.hypot(a.x-px,a.y-py)?b:a);
          const n=treffer.get(o)||0;treffer.set(o,n+1);
          const dmg=n?(i===7?9:5):(i===7?18:10);
          line(game,f,px,py,o.x,o.y-52,15);
          game.effect('slash',o.x,o.y-52,'#fff',.2,{size:96,dir:Math.sign(o.x-px)||d});
          hit(o,dmg,220,-240,{dir:Math.sign(o.x-px)||d});
          px=o.x;py=o.y-52;last=o;
        });break
      }
    }
  }
  return {skill,ranged,ultimate};
})();
