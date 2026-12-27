// Each row links a hero's two signature moves to a choreography and a combat trait.
// Both moves use the same contact, team, armor, parry and damage rules as ordinary attacks.
const Nova=(()=>{
  const book={
    kuro:['Blitzlabyrinth','Springe im Zickzack durch dein Ziel.','zip','Voltreflex','Ein Stromstoß wirft den Angreifer zurück.','ray','spark'],
    ryujin:['Scherben des Mondes','Drei brennende Schnitte kreuzen sich am Ziel.','cross','Zorn der Klinge','Wechsle die Seite mit einem Gegenhieb.','step','fire'],
    sora:['Sonnensturz','Reiße dein Ziel hoch und ramme es zu Boden.','slam','Goldene Faust','Kontere mit einem Sprungschlag.','upper','sun'],
    vex:['Schwarzer Horizont','Ziehe Gegner in ein Portal, das sich schlagartig schließt.','gate','Dunkeltausch','Ein Riss im Raum versetzt dich hinter den Gegner.','step','void'],
    ren:['Tausend Blätter','Doppelgänger werfen Windklingen aus der Luft.','mirror','Jadewirbel','Zwei Klingen umkreisen den Angreifer.','spin','leaf'],
    yuki:['Kristallpalast','Sperre dein Ziel zwischen wachsenden Eistürmen ein.','cage','Frostspiegel','Friere dein Gegenüber mit Splittern ein.','shard','ice'],
    onyx:['Bergsturz','Brich durch die Plattformen bis zum Arenaboden.','quake','Steinpanzer','Stoße den Gegner weg und erhalte kurz Rüstung.','ward','earth'],
    mika:['Blütenrausch','Verteile fünf Kicks im Kreis um dein Ziel.','orbit','Dornensprung','Tritt zu und federe nach hinten ab.','spring','petal'],
    raiko:['Plasmanetz','Spanne ein Gitter aus elektrischen Strahlen auf.','grid','Stoßladung','Ein Blitz wirft den Angreifer hoch.','upper','spark'],
    nami:['Meeresstrudel','Drehe dich mit deiner Beute in die Höhe.','helix','Stille Flut','Drücke Gegner mit einer Welle von dir fort.','gust','water'],
    akari:['Irrlichterkreis','Feuergeister stürzen aus allen Richtungen ins Zentrum.','swarm','Fuchsseele','Ein Funkenregen gibt dir Leben zurück.','drain','fire'],
    zero:['Nullpunkt','Zerschneide den Raum mit sich kreuzenden Lichtspuren.','cross','Datenfehler','Erscheine über dem Ziel und tritt nach unten.','drop','prism'],
    wukong:['Himmelsleiter','Schwinge dich mit dem Stab auf und stürze herab.','pole','Stabfeder','Stoße dich auf deinem Gegner nach oben ab.','spring','sun'],
    anubis:['Tor der Seelen','Versiegle den Gegner und raube ihm Leben.','cage','Grabwächter','Stiehl deinem Angreifer Lebensenergie.','drain','soul'],
    thor:['Donnerbrücke','Lass eine Kette von Blitzen zur Zielposition wandern.','march','Gewitterwall','Donner schützt dich mit einer kurzen Rüstung.','ward','spark'],
    medusa:['Blick der Tiefe','Sende drei lähmende Wellen durch deine Gegner.','fan','Schlangenkuss','Halte den Angreifer mit einem Biss fest.','bind','stone'],
    hades:['Schlund der Erde','Öffne ein Tor unter deinem Ziel und entfessle Schattenfeuer.','gate','Grabesstille','Ziehe die Beute in deine Reichweite.','hook','fire'],
    athena:['Sternenschild','Lenke einen goldenen Schild durch deine Gegner und zurück.','disc','Palladium','Stoße Angreifer weg und bleibe kurz geschützt.','ward','sun'],
    susanoo:['Windschneider','Reite auf einem Sturm über die Arena.','ride','Sturmwende','Wirble mit deiner Klinge um das Ziel.','spin','water'],
    amaterasu:['Doppelsonne','Zwei Sonnen richten ihre Strahlen auf denselben Punkt.','binary','Sonnenfleck','Ein Lichtblitz durchdringt die gegnerische Reihe.','ray','sun'],
    merlin:['Sternenkarte','Verbinde Sternbilder mit einem Netz aus Licht.','grid','Zeitfessel','Dein Bannsiegel hält das Ziel kurz fest.','bind','prism'],
    arthur:['Ritterbund','Rufe zwei Geisterritter für einen gemeinsamen Hieb.','mirror','Löwenherz','Die Klinge hebt den Angreifer in die Luft.','upper','blade'],
    loki:['Rabenfinte','Wechsle dreimal die Seite und lasse Federn regnen.','zip','Rabenflucht','Tritt den Feind zurück und weiche aus.','spring','shadow'],
    ra:['Sonnenwagen','Fliege auf feurigen Schwingen durch die Arena.','ride','Glutwind','Ein Flügelschlag schleudert Gegner fort.','gust','sun'],
    hayate:['Schwarzer Federsturm','Stürze dich mit einem Rabenschwarm ins Ziel.','swarm','Krähenhieb','Schlage mit beiden Klingen von hinten zu.','step','shadow'],
    hikari:['Weg des Lichts','Errichte eine Kette aus leuchtenden Toren.','march','Schreinsegen','Dein Lichtkreis schenkt dir bei einem Treffer Leben.','drain','sun'],
    shin:['Oni-Sichel','Wirf eine Klinge, die beim Rückflug Leben stiehlt.','disc','Narbenriss','Wirble mit dem Schwert durch den Gegner.','spin','soul'],
    hotaru:['Falterspirale','Steige in einer Spirale aus Flügeln mit dem Gegner auf.','helix','Traumstaub','Ein Schwarm hält dein Gegenüber fest.','bind','petal'],
    rei:['Polarlicht','Schicke Frostwellen durch die Arena.','fan','Eisfall','Ein Frosttritt presst dein Ziel zu Boden.','drop','ice'],
    daichi:['Schwergewicht','Springe hoch und erzeuge beim Aufprall ein Erdbeben.','quake','Gipfelwurf','Wirf den Angreifer mit einem Griff nach oben.','upper','earth'],
    tsubaki:['Stahlrosette','Umkreise das Ziel mit fünf Fächerschnitten.','orbit','Blütenfessel','Ziehe den Gegner am Blütenband heran.','hook','petal'],
    riku:['Drachenfall','Springe mit deiner Beute auf und schmettere sie hinab.','slam','Flussdrache','Feuere einen kurzen Wasserstrahl durch die Reihe.','ray','water'],
    kaede:['Purpurlaub','Schleudere Blätter in drei gekreuzten Bögen.','cross','Funkenwirbel','Eine Wolke aus Glut stößt Gegner zurück.','gust','leaf'],
    shiro:['Mondgezeiten','Bündele zwei Mondstrahlen über dem Ziel.','binary','Perlenbruch','Gebetsperlen schießen auseinander.','shard','prism'],
    aoi:['Himmelsbambus','Schwinge dich auf einen Halm und stürze mit der Klinge voran.','pole','Bambushagel','Feine Splitter jagen den Angreifer davon.','shard','leaf'],
    yoru:['Seelenprisma','Lege ein Sogfeld aus violetten Lichtgittern.','grid','Seelenband','Reiße dein Ziel mit einer Schattenkette heran.','hook','soul'],
    rin:['Kettenkarussell','Fünf Kettenglieder umkreisen dein Ziel und ziehen sich zu.','orbit','Ankerwurf','Reiße den Angreifer mit der Kette zu dir heran.','hook','leaf']
  };
  const list=hero=>{
    const [name,info,,reply,description]=book[hero.id];
    return [{name,info},{name:reply,info:description}];
  };
  const TAU=Math.PI*2;
  const {cos,sin,hypot,atan2,PI}=Math;
  const shades={
    spark:'#ffed78',fire:'#ffd482',sun:'#ff7b28',ice:'#567dff',earth:'#ffcc47',
    petal:'#fff2d2',water:'#26ffef',prism:'#ff81ec',leaf:'#dbff4c',stone:'#ffd686',
    soul:'#bdf8ff',shadow:'#b496ff',void:'#ff57d8',blade:'#eaf8ff'
  };
  function cast(game,f,g,n){
    const {sin,cos,hypot}=CombatMath;
    if(!f.hp||!g?.hp||f.team===g.team)return;
    const [,,offense,,,counter,trait]=book[f.hero.id];
    const type=n?counter:offense,c=f.color,tint=shades[trait];
    const d=Math.sign(g.x-f.x)||f.dir,low=!!game.options.low;
    const x=f.x,y=f.y-52,X=g.x,Y=g.y-52;
    const icy=trait==='ice'||trait==='stone',soul=trait==='soul';
    const foes=()=>game.units.filter(o=>o.hp&&f.team!==o.team);
    const onX=x=>clamp(x,WALL,1280-WALL),onY=y=>clamp(y,87,FLOOR-52);
    const motion=(pose,x,y,dir=d)=>{
      f.x=onX(x);f.y=onY(y)+52;f.dir=dir;
      f.action.pose=pose;f.action.t=0;f.action.duration=duration-(game.t-start);
      f.ground=f.y>=FLOOR;f.vx=f.vy=0;
    };
    const fx=(style,x,y,size,life,props={})=>game.effect('nova',x,y,c,life,{style,size,tint,low,trait,dir:d,...props});
    const sigil=(x,y,size,life)=>game.effect('tech',x,y,c,life,{style:'seal',size,dir:d,hero:f.hero});
    const ribbon=(x,y,x2,y2,w=29,life=.258)=>fx('ray',x,y,w,life,{x2,y2});
    const crescent=(x,y,r,angle,dir=d)=>game.effect('tech',x,y,c,.265,{style:'cut',size:r,angle,dir,hero:f.hero});
    const pulse=(x,y,r)=>{fx('star',x,y,r,.32);game.effect('ring',x,y,c,.28,{size:r*1.19})};
    const start=game.t,duration=n?.35:.718;
    f.vx=f.vy=0;
    f.inv=Math.max(f.inv,n?.16:.105);
    f.dir=d;f.parry=0;f.chase=0;
    game.act(f,n?'guard':'cast',duration,Infinity,null,{hover:true,lock:true});
    const action=f.action;
    const at=(delay,fn)=>game.later(delay,()=>{
      if(f.hp&&f.action===action)fn();
    });
    // All hits remain escapable. Aborting a pose by dash or stun also cancels its scheduled strikes.
    let healed=false;
    const hit=(o,damage,kx,ky,opts={})=>{
      if(!game.hit(f,o,damage,kx,ky,{fast:damage<14,...opts}))return;
      const drain=soul&&(type==='cage'||type==='disc'&&damage===23);
      if(!healed&&(drain||type==='drain')&&f.hp<f.maxHP){
        const amount=Math.min(n?9:12,f.maxHP-f.hp);
        f.hp+=amount;healed=true;
        game.word(f,'+'+amount,'#72ffb5');
        ribbon(o.x,o.y-52,f.x,f.y-52,9,.34);
      }
    };
    const zone=(x,y,r,damage,kx=45,ky=-104,opts={})=>{
      for(const o of foes())if(hypot(o.x-x,(o.y-52-y)*.93)<r+24)hit(o,damage,kx,ky,opts);
    };
    const line=(x,y,x2,y2,width,damage,kx,ky,opts={})=>{
      const dx=x2-x,dy=y2-y;
      for(const o of foes()){
        const ox=o.x-x,oy=o.y-52-y;
        const fraction=clamp((ox*dx+oy*dy)/(dx*dx+dy*dy||1),0,1);
        if(hypot(ox-fraction*dx,oy-fraction*dy)<width+27)hit(o,damage,kx,ky,{ranged:true,...opts});
      }
    };
    fx('halo',x,y,n?85:128,n?.245:.389);
    if(!low)game.effect('tech',x,y,c,.36,{style:'wake',hero:f.hero,size:n?106:162,dir:d});
    if(n){
      at(.074,()=>{
        const tx=g.x,ty=g.y-52;
        switch(type){
          case 'ray':{
            const k=1300/Math.max(1,hypot(tx-x,ty-y)),u=x+(tx-x)*k,v=y+(ty-y)*k;
            motion('cast',x,y);
            ribbon(x,y,u,v,33);line(x,y,u,v,46,29,950,-241,{dir:d});break
          }
          case 'step':case 'drop':{
            const step=type==='step';
            motion(step?'rush':'kick',tx+(step?65:-28)*d,ty-(step?0:95),step?-d:d);
            ribbon(x,y,f.x,f.y-52);
            crescent(tx,ty,111,step?.65:1.33,-d);
            zone(tx,ty,104,29,step?660:201,step?-316:1176,{dir:step?-d:d});
            if(!step)game.chip(tx,ty+52,79,37);
            break
          }
          case 'spring':case 'upper':{
            const rise=type==='upper';
            motion(rise?'heavy':'kick',tx-73*d,ty);
            crescent(tx,ty,121,rise?-.86:.21);
            zone(tx,ty,110,29,rise?143:623,rise?-882:-180,{launch:rise});
            if(!rise&&f.action===action){action.hover=false;f.vy=-597;f.vx=-589*d;f.ground=false;f.airDash=Math.max(f.airDash,1)}
            break
          }
          case 'bind':case 'drain':case 'hook':{
            motion('cast',x,y);ribbon(x,y,tx,ty,15,.29);
            fx('halo',tx,ty,81,.33);
            const grab=type==='hook';
            hit(g,grab?27:28,grab?clamp((Math.abs(tx-x)-60)*-4.97,-2120,0):60,grab?-142:-35,
              {dir:d,freeze:type==='bind',ranged:true,stun:.365});
            break
          }
          case 'spin':case 'gust':case 'ward':case 'shard':{
            const armor=type==='ward',spin=type==='spin',shard=type==='shard';
            motion(spin?'spin':armor?'guard':'cast',x,y);
            if(armor){f.armor=Math.max(f.armor,.68);game.effect('tech',x,y,c,.6,{style:'shield',size:97,dir:d,hero:f.hero})}
            if(spin){crescent(tx,ty,133,.68);crescent(tx,ty,133,-.68,-d)}
            else if(shard)for(const j of [-1,0,1])ribbon(x,y,tx+104*d,ty+j*91,17);
            else fx('halo',tx,ty,134,.28);
            zone(tx,ty,spin?130:153,29,spin?330:862,spin?-600:-228,{dir:d,freeze:icy,ranged:!spin});
            break
          }
        }
        pulse(tx,ty,94);
      });
      return;
    }

    switch(type){
      case 'zip':case 'orbit':{
        const zip=type==='zip',n=zip?3:5;
        let prevX=x,prevY=y;
        for(let i=0;i<n;i++)at(.125+i*(zip?.176:.102),()=>{
          const a=.42+TAU*i/n,end=i===n-1;
          const tx=g.x,ty=g.y-52;
          const xx=onX(tx+d*(zip?(i%2?-114:114):cos(a)*93));
          const yy=onY(ty-(zip?(i===1?118:8):55+55*sin(a)));
          const dir=Math.sign(tx-xx)||d;
          motion(zip?'rush':f.hero.id==='tsubaki'?'spin':'kick',xx,yy,dir);
          ribbon(prevX,prevY,xx,yy,zip?28:15);
          if(!zip)crescent(tx,ty,115,a,dir);
          else if(trait==='spark')game.effect('bolt',xx,yy,c,.167,{x2:tx,y2:ty});
          else game.effect('tech',tx,ty-57,c,.41,{style:'wake',hero:f.hero,size:121,dir});
          prevX=xx;prevY=yy;
          if(end)pulse(tx,ty,146);
          const finish=f.hero.id==='mika'?-738:-342;
          // Rin (v2.1): Ihre Orbit-Treffer zählen etwas mehr, damit sie im
          // Bot-Feld nicht abfällt – gleiche Art von Ausnahme wie Mikas Finish.
          const schaden=f.hero.id==='rin'&&!zip?(end?16:9):(zip?(end?20:11):(end?14:7));
          zone(tx,ty,106,schaden,end?904:15,end?finish:-92,{dir,hard:end});
        });
        break
      }
      case 'cross':case 'grid':{
        const grid=type==='grid';
        sigil(X,Y,135,.34);
        for(let i=0;i<3;i++)at(.155+.135*i,()=>{
          const a=grid?i*PI/3+PI/6:(i-1)*.864;
          const u=cos(a)*350,v=sin(a)*350;
          if(grid){
            for(const j of [-1,1])ribbon(X-u-v*j*.24,Y-v+u*j*.24,X+u-v*j*.24,Y+v+u*j*.24,8,.28);
            if(soul&&i<2)for(const o of foes()){
              if(!o.inv&&!o.armor&&!o.block&&!o.action?.super&&hypot(o.x-X,o.y-52-Y)<255){
                o.vx=(X-o.x)*4.35;
              }
            }
          }else{
            motion(i===1?'spin':'rush',x+i*d*31,y);
            crescent(X,Y,158,a*d,i===1?-d:d);
          }
          ribbon(X-u,Y-v,X+u,Y+v,i===2?38:20,.31);
          if(i===2){pulse(X,Y,149);game.chip(X,Y,144,143,2)}
          line(X-u,Y-v,X+u,Y+v,grid?92:57,i===2?24:9,i===2?625:37,i===2?-487:-122,{dir:d});
        });
        break
      }
      case 'slam':case 'pole':case 'quake':{
        const pole=type==='pole',quake=type==='quake';
        const floor=quake?FLOOR-52:Y;
        const top=onY(Math.min(y,Y)-238);
        const xx=onX(X-d*66);
        sigil(X,floor,124,.403);
        at(.104,()=>{
          motion('heavy',xx,Y);
          ribbon(x,y,xx,Y,18);
          if(!quake)zone(X,Y,139,12,16,pole?-115:-712,{stun:.35});
        });
        at(.196,()=>{
          motion('jump',xx,top);
          if(pole)ribbon(xx,Y+44,xx,top-34,24,.288);
          else if(trait==='water')game.effect('tech',X,Y-112,c,.318,{style:'cyclone',hero:f.hero,size:144,dir:d,inward:true});
          else ribbon(xx,Y,xx,top,12);
          game.effect('puff',X,Y+47,c,.36,{size:113});
        });
        at(.365,()=>{
          motion('heavy',xx,top);
          ribbon(xx,top,X,floor,pole?23:53);
          if(quake)game.chip(X,(top+floor)/2,103,(floor-top)/2+50,3);
        });
        at(.435,()=>{
          motion('heavy',xx,floor);
          pulse(X,floor,quake?253:157);
          game.effect('tech',X,floor+45,c,.44,{style:'fracture',size:239,dir:d,hero:f.hero});
          if(quake){
            for(const h of [-1,1])game.effect('tech',X+h*123,floor+43,c,.336,{style:'spires',size:112,height:152,dir:h,hero:f.hero});
            line(X,top,X,floor,154,42,463,-803);
            game.rumble(9);
          }else{
            zone(X,Y-74,193,30,pole?371:514,pole?-815:1125,{hard:true});
            game.chip(X,Y+48,150,89,2);
          }
        });
        break
      }
      case 'gate':case 'cage':{
        const gate=type==='gate';
        fx('vortex',X,Y,gate?227:152,.605);
        if(!gate)for(let i=0;i<2;i++)at(.08+i*.162,()=>{
          for(const side of [-1,1]){
            const xx=X+side*(146-65*i);
            game.effect('tech',xx,Y+52,c,.411,{style:'spires',size:63,height:212+i*90,dir:-side,hero:f.hero,kind:icy?'ice':'void'});
            ribbon(xx,Y+42,xx,Y-249,15);
          }
        });
        at(.174,()=>{
          const radius=gate?297:167;
          for(const o of foes()){
            if(hypot(o.x-X,o.y-52-Y)>radius)continue;
            hit(o,13,Math.min(1220,Math.abs(o.x-X)*4.45),-310,{dir:Math.sign(X-o.x)||d,stun:.405,ranged:true});
          }
        });
        at(.493,()=>{
          ribbon(X,60,X,Y+35,42);pulse(X,Y,188);
          zone(X,Y,157,29,681,-496,{ranged:true,freeze:icy});
          game.chip(X,Y+42,145,186,2);
        });
        break
      }
      case 'mirror':case 'swarm':{
        const mirror=type==='mirror',n=mirror?2:6;
        for(let i=0;i<n;i++){
          const a=mirror?i*PI:PI+i*PI/n;
          const xx=X+211*cos(a),yy=Y+(mirror?-48:221*sin(a));
          if(mirror)game.effect('tech',xx,yy+51,c,.55,{style:'double',hero:f.hero,pose:'heavy',size:121,dir:Math.sign(X-xx)});
          else sigil(xx,yy,37,.234+i*.029);
          at(.189+i*(mirror?.139:.049),()=>{
            ribbon(xx,yy,X,Y,mirror?24:16);
            if(mirror)crescent(X,Y,150,.3,Math.sign(X-xx));
            zone(X,Y,113,mirror?12:4,50,-99,{ranged:true,fast:true});
          });
        }
        at(.532,()=>{
          if(mirror)ribbon(x,y,X,Y,33);
          else{motion('rush',X-d*61,Y);ribbon(x,y,f.x,Y,26)}
          pulse(X,Y,151);zone(X,Y,149,18,613,-633,{ranged:true,hard:true});
        });
        break
      }
      case 'helix':{
        const top=onY(Y-194);
        game.effect('tech',X,Y-64,c,.594,{style:'cyclone',hero:f.hero,size:179,dir:d});
        ribbon(x,y,X,Y,31);
        for(let i=0;i<4;i++)at(.101+.122*i,()=>{
          const yy=Y+(top-Y)*i/3,dir=i%2?d:-d;
          motion('spin',X-dir*90,yy,dir);
          crescent(X,yy,144,.1,dir);
          zone(X,yy,143,i===3?18:8,i===3?679:38,i===3?-216:-637,{dir});
          if(i===3)pulse(X,yy,141);
        });
        break
      }
      case 'march':{
        const touched=new Set();
        const steps=6;
        for(let i=0;i<steps;i++){
          const xx=x+(X-x)*(i+1)/steps;
          at(.033+.069*i,()=>sigil(xx,Y,57,.116));
          at(.149+.069*i,()=>{
            const bolt=trait==='spark';
            if(bolt)game.effect('bolt',xx-71,0,c,.287,{x2:xx,y2:FLOOR});
            else{
              for(const sign of [-1,1])ribbon(xx+sign*59,Y+63,xx+sign*59,Y-176,17);
              ribbon(xx-98,Y-143,xx+98,Y-143,25);
            }
            game.effect('pillar',xx,FLOOR,c,.285,{size:49,height:bolt?FLOOR:281});
            game.chip(xx,Y,53,250);
            for(const o of foes())if(!touched.has(o)&&Math.abs(o.x-xx)<92){
              touched.add(o);hit(o,42,534,-712,{dir:d,ranged:true});
            }
          });
        }
        break
      }
      case 'fan':case 'disc':case 'ride':{
        const fan=type==='fan',rider=type==='ride';
        // Shorten the overshoot for steep angles so the weapon path still
        // intersects a ground target directly below a jumping fighter.
        const slope=Math.abs(X-x)/(hypot(X-x,Y-y)||1);
        const ux=onX(X+177*d*slope*slope),uy=onY(Y-(rider?86*slope:0));
        const side=Math.sign(ux-x)||d;
        if(rider)fx('wings',x,y,197,.32);
        if(fan){
          for(let i=0;i<3;i++)at(.135+i*.154,()=>{
            const end=i===2;
            const v=(i-1)*68;
            fx('wheel',x,y,103,.3,{x2:ux,y2:uy+v});
            ribbon(x,y,ux,uy+v,15);
            line(x,y,ux,uy+v,111,14,end?605:29,-162,{dir:d,freeze:icy&&end});
          });
        }else{
          at(.14,()=>{
            fx('wheel',x,y,94,.236,{x2:ux,y2:uy});
            ribbon(x,y,ux,uy,19);
            if(rider)motion('dash',X-d*68,Y);
          });
          at(.279,()=>{
            line(x,y,ux,uy,124,19,13,-186,{dir:d});
            if(rider){motion('rush',ux,uy,side);fx('wings',ux,uy,152,.316)}
          });
          at(.381,()=>{
            if(rider)ribbon(ux,uy,X,Y,44);
            else fx('wheel',ux,uy,117,.316,{x2:x,y2:y});
          });
          at(.492,()=>{
            if(rider){pulse(X,Y,177);zone(X,Y,186,23,944,-487,{dir:d})}
            else{ribbon(ux,uy,x,y,22);line(ux,uy,x,y,124,23,552,-395,{dir:-d})}
          });
        }
        break
      }
      case 'binary':{
        const high=onY(Y-242);
        for(const side of [-1,1]){
          const xx=X+side*179;
          fx('sun',xx,high,88,.604);
          at(side<0?.214:.359,()=>{
            ribbon(xx,high,X,Y+26,49,.3);
            line(xx,high,X,Y+26,76,11,50,-132);
          });
        }
        at(.501,()=>{
          pulse(X,Y,201);zone(X,Y,180,20,577,-652,{ranged:true,hard:true});
          game.chip(X,Y,133,206,2);
        });
        break
      }
    }
  }
  // No random numbers, live unit references, DOM lookups or absolute time in
  // these effects. A replay's snapshots are sufficient to redraw every frame.
  function draw(ctx,e,t){
    const {x,y,color:c,tint:b,low,style,size:r,dir:d}=e;
    const p=clamp(1-e.life/e.duration,0,1),q=1-p,k=1-q*q;
    const theta=d*(p*TAU*.56+t*.9);
    const begin=()=>ctx.beginPath();
    const fill=color=>{ctx.fillStyle=color;ctx.fill()};
    const stroke=(color,w)=>{ctx.strokeStyle=color;ctx.lineWidth=w;ctx.stroke()};
    const arc=(R,a,z,col,w)=>{
      begin();ctx.arc(0,0,R,a,z);stroke(col,w);
    };
    const dot=(R,col)=>{
      begin();ctx.arc(0,0,R,0,TAU);fill(col);
    };
    const glow=(R,col)=>{
      if(low||R<1)return;
      const grad=ctx.createRadialGradient(0,0,0,0,0,R);
      grad.addColorStop(0,col+'ca');grad.addColorStop(.48,col+'59');grad.addColorStop(1,col+'00');
      dot(R,grad);
    };
    const petal=(base,end,w,col)=>{
      begin();ctx.moveTo(base,0);ctx.lineTo(base+(end-base)*.36,-w);ctx.lineTo(end,0);
      ctx.lineTo(base+(end-base)*.36,w);ctx.closePath();fill(col);
    };
    ctx.save();ctx.translate(x,y);ctx.globalAlpha*=Math.min(1,q*4);
    ctx.lineJoin='round';
    switch(style){
      case 'ray':{
        const len=hypot(e.x2-x,e.y2-y),w=r*(.18+q*.82);
        ctx.rotate(atan2(e.y2-y,e.x2-x));
        ctx.scale(1,d);
        if(!low)petal(-15,len+64,w*2.15,c+'51');
        petal(-7,len+42,w*1.18,'#0b1024a6');
        petal(-11,len+48,w,c);
        petal(-12,len+38,w*.67,b);
        petal(-15,len+35,w*.47,'white');
        for(let i=0;i<(low?2:8);i++){
          const sign=i%2?1:-1;
          const a=len*((i*.618+.24*k)%1),h=(.57+.78*sin(i*125+p)+.6)*sign*w;
          ctx.save();ctx.translate(a,h);
          petal(-len*.18,11+k*45,1.3+i%3,i%3?'white':c);
          ctx.restore();
        }
        if(e.trait==='spark'||e.trait==='prism'){
          begin();ctx.moveTo(0,0);
          for(let i=1;i<18;i++)ctx.lineTo(len*i/18,w*1.17*sin(i*917+Math.floor(q*10)));
          ctx.lineTo(len,0);stroke(c,7*q+1);stroke('#fff',2*q+1);
        }
        break
      }
      case 'star':{
        const radius=r*(.41+k*.72);
        glow(radius,c);
        ctx.rotate(theta*.12);
        for(let i=0;i<12;i++){
          ctx.rotate(TAU/12);
          const len=radius*(i%3?.55+.21*cos(i*71):1.07);
          petal(.28*r*k,len,10*q+2,i%2?c:b);
          petal(.2*r*k,len*.9,4*q+.5,'#fff');
        }
        break
      }
      case 'halo':{
        const radius=r*(.51+.49*k);
        ctx.rotate(theta);
        arc(radius*.88,0,TAU,'#070819a6',7);
        arc(radius*.88,0,TAU,c,3);
        for(let i=0;i<8;i++){
          ctx.rotate(PI/4);
          arc(radius,0,.58,i%2?c:b,5*q+2);
          if(!low)arc(radius*1.09,.14,.51,'white',1.6);
          petal(radius*.74,radius*1.23,7,c);
          petal(radius*.86,radius*1.17,3,'white');
        }
        break
      }
      case 'sun':{
        const radius=r*(.36+.64*Math.min(1,k*1.9));
        glow(radius*1.75,c);
        ctx.rotate(theta);
        for(let i=0;i<16;i++){
          ctx.rotate(TAU/16);
          petal(radius*.68,radius*(i%2?1.02:1.33),10,c);
          if(!low)petal(radius*.65,radius*(i%2?1:1.2),5,'white');
        }
        dot(radius*.69,b);dot(radius*.57,c);dot(radius*.41,'white');
        for(let i=0;i<3;i++){
          ctx.rotate(PI/3);
          begin();ctx.ellipse(0,0,radius*.88,radius*.221,0,0,TAU);stroke('#fff',2);
        }
        break
      }
      case 'vortex':{
        const radius=r*(.64+.36*sin(p*PI));
        ctx.rotate(theta*1.51);
        glow(radius*1.3,c);
        if(e.trait==='void'||e.trait==='fire'){
          dot(radius*.46,'#0503119c');
          arc(radius*.46,0,TAU,c,7);
          arc(radius*.48,0,TAU,'#fff',2);
        }
        const n=low?4:8;
        for(let i=0;i<n;i++){
          ctx.rotate(TAU/n);
          begin();ctx.moveTo(radius*1.18,0);
          ctx.bezierCurveTo(.65*radius,-.21*radius,.22*radius,-.42*radius,-radius*.23,-.11*radius);
          ctx.quadraticCurveTo(radius*.28,-.63*radius,.82*radius,-.1*radius);fill(i%2?c:b);
          begin();ctx.arc(0,0,radius*.69,0,.47);stroke('white',3);
          petal(.85*radius,radius*1.19,4,'#fff');
        }
        break
      }
      case 'wheel':{
        ctx.translate((e.x2-x)*p,(e.y2-y)*p);
        ctx.rotate(theta*4);
        glow(r*1.36,c);
        for(let i=0;i<5;i++){
          ctx.rotate(TAU/5);
          begin();ctx.moveTo(0,-r);
          ctx.quadraticCurveTo(r*.1,-r*.48,r*.8,-r*.12);
          ctx.lineTo(0,0);ctx.lineTo(-r*.28,-r*.54);ctx.closePath();
          fill(c);stroke('#111324',2.6);
          begin();ctx.moveTo(0,-r*.88);ctx.lineTo(-r*.06,-r*.38);ctx.lineTo(r*.56,-r*.16);fill('#fff');
        }
        arc(r*.83,0,TAU,b,3.3);dot(r*.27,'#0d1124');dot(r*.18,'white');
        break
      }
      case 'wings':{
        glow(r,c);
        for(const sign of [-1,1]){
          ctx.save();ctx.scale(sign,1);ctx.translate(29,0);
          for(let i=0;i<7;i++){
            const v=r*(1-.075*i),h=r*(-.94+.229*i+.3*p);
            begin();ctx.moveTo(0,6);
            ctx.quadraticCurveTo(v*.58,h*.28-43,v,h);
            ctx.quadraticCurveTo(v*.7,h*.8+64,0,7);
            fill(i%2?b:c);stroke('#0e0b1e',2);
            begin();ctx.moveTo(0,7);ctx.quadraticCurveTo(v*.65,h*.36-19,v*.89,h*.8);stroke('#fff',3.1);
          }
          ctx.restore();
        }
      }
    }
    ctx.restore();
  }
  return {list,cast,draw};
})();
