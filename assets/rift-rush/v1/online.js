// Ein Gastgeber ordnet alle Eingaben. Jeder Browser zeichnet den Kampf selbst.
// Als Profilwerte teilen wir im Raum nur Spitzname, Held, Level und Siege.
const Room=(()=>{
  let renaming='',nextLobby=null,link=null,code='',id=-1,phase='',players=[],rules,watch,epoch=0;
  let message='',choosing=false,chosenPage=0,me=0;
  const seen=new Map(),late=new Set();
  let signalOnline=true,lastBeat=0;
  function connectionHint(){
    if(late.size){
      const names=players.filter(p=>late.has(p.id)).map(p=>p.name);
      return 'Warte auf '+(names.join(', ')||'den Gastgeber')+' … Der Platz bleibt kurz reserviert.'
    }
    return signalOnline?'':'Raumcode wird neu verbunden. Bereits verbundene Spieler können weiterspielen.'
  }
  function updateConnection(){
    if(phase==='lobby')refresh();
    if(phase==='match'&&host()&&paused)showPause()
  }
  const host=()=>id===0;
  const mine=()=>players.find(p=>p.id===id);
  const validHero=h=>Number.isInteger(h)&&h>=0&&h<roster.length;
  const validId=k=>Number.isInteger(k)&&k>=0&&k<4;
  const send=(m,to=0)=>link?.send(to,m);
  const level=()=>Progress.rank(Profiles.get(playerNames[0])?.stats).level;
  const wins=()=>Profiles.get(playerNames[0])?.stats.wins||0;
  const safeWins=n=>Number.isSafeInteger(n)&&n>=0?n:null;
  const safeLevel=n=>Number.isInteger(n)&&n>0&&n<=999999?n:1;
  const player=k=>({id:k,rift:true,hero:seat(0).hero,name:playerNames[0],ready:k===0,level:level(),total:wins(),wins:0});
  const validPerson=p=>p&&validId(p.id)&&validHero(p.hero)&&typeof p.name==='string'&&p.name.length<=14&&!!Profiles.clean(p.name);
  const validRoster=ps=>Array.isArray(ps)&&ps.length<=4&&ps.every(validPerson)&&
    ps[0]?.id===0&&ps.some(p=>p.id===id)&&new Set(ps.map(p=>p.id)).size===ps.length;
  function validRules(r){
    return r&&hpValues.includes(r.hp)&&times.includes(r.time)&&speeds.includes(r.speed)&&
      [1,2,3].includes(r.rounds)&&[0,1,2].includes(r.power)&&Number.isInteger(r.stage)&&
      r.stage>=0&&r.stage<stages.length&&['breakable','chaos','smooth'].every(k=>typeof r[k]==='boolean')
  }
  function announce(){
    if(!host()||phase!=='lobby')return;
    players.sort((a,b)=>a.id-b.id);
    send({t:'lobby',players,rules,message});
    refresh()
  }
  function refresh(){
    if(phase!=='lobby'||choosing||game?.phase==='done')return;
    const p=mine();if(!p)return;
    const four=players.length===4&&players.every(p=>p.rift);
    const ready=!late.size&&players.length>=2&&players.every(x=>x.ready);
    const label=host()?(players.length<2?'Auf Mitspieler warten':ready?'Kampf starten':'Noch nicht alle bereit'):p.ready?'Bereit ✓ · Ändern':'Bereit';
    const list=Array.from({length:4},(_,i)=>{
      const u=players[i];
      if(!u)return '<div class="member vacant"><span>Platz '+(i+1)+' frei</span></div>';
      const you=u.id===id;
      return '<div class="member'+(you?' mine':'')+'" style="--who:'+slotColors[i]+'"><img alt="" src="'+img(u.hero)+'">'+
        '<div><b>'+escapeHTML(u.name)+(you?' · Du':'')+'</b><small>P'+(i+1)+' · Lv. '+u.level+' · '+roster[u.hero].name+'</small>'+
        '<div class="memberScore">'+(players.some(x=>x.wins)?'<span class="roomWins">'+icon('trophy')+u.wins+(u.wins===1?' Sieg':' Siege')+'</span>':'')+
        (u.total===null?'':'<span class="roomTotal">'+u.total+(players.some(x=>x.wins)?' gesamt':u.total===1?' Sieg gesamt':' Siege gesamt')+'</span>')+'</div></div>'+
        (you?btn('roomHero','Held ändern',0,'mini'):host()?btn('roomKick','Entfernen',u.id,'mini'):'')+
        '<span class="'+(u.ready?'yes':'')+'">'+(i===0?'Host':u.ready?'Bereit':'Wählt')+'</span></div>'
    }).join('');
    const total=wins();
    panel('room','Alle gegen alle',
      '<div class="roomHeading"><div><small>Raumcode</small><b id="roomPin">'+code+'</b></div>'+
      btn('roomQR','QR-Code',0,'mini')+'</div>'+InviteQR.sharing(code)+
      '<p class="roomMessage" role="status">'+escapeHTML(connectionHint()||message)+'</p>'+
      '<div class="roomCount">'+icon('user')+players.length+' / 4 · '+stages[rules.stage]+' · '+rules.hp+' HP · '+(rules.time?rules.time+' s':'∞')+'</div>'+
      '<div class="members">'+list+'</div>'+
      (four?'<p class="roomSession">Schnapp dir den goldenen Kern für Ultimate und Nova. Im Finalduell bekommen beide volle Energie.</p>':'')+
      (players.some(p=>p.wins)?'<p class="roomSession">Pokale zählen Siege in diesem Raum.</p>':'')+
      '<button class="primary" data-act="'+(host()?'roomStart':'roomReady')+'" '+(host()&&!ready?'disabled':'')+'>'+label+'</button>'+
      '<div class="roomTools">'+btn('roomName','Name ändern')+btn('roomLevel','Level '+level())+btn('roomExit',host()?'Raum schließen':'Raum verlassen')+'</div>'+
      btn('roomBalance',icon('trophy')+'Meine Bilanz · '+total+(total===1?' Sieg gesamt':' Siege gesamt')),false,true);
    modal.classList.add('partyDialog')
  }
  function editName(){
    choosing=true;
    if(!host()&&mine().ready)send({t:'ready',ready:false});
    panel('roomName','Dein Spielername','<label for="roomNickname">Name im Raum und im Profil</label>'+
      '<input type="text" id="roomNickname" autocomplete="off" maxlength="14" spellcheck="false" enterkeyhint="done" value="'+escapeHTML(playerNames[0])+'">'+
      '<p class="roomMessage" role="status"></p><p>Deine Siege und dein Held bleiben erhalten. Für einen anderen Spieler wechselst du vor dem Beitritt das Profil.</p>'+
      btn('roomNameSave','Namen speichern',0,'primary')+btn('close','Abbrechen'));
    modal.classList.add('partyDialog');
    $('#roomNickname').focus();$('#roomNickname').select()
  }
  function saveName(){
    const name=Profiles.clean($('#roomNickname').value);
    if(!name||!Profiles.rename(playerNames[0],name)){
      $('.roomMessage').textContent=name?'Dieser Name ist auf dem Gerät schon belegt.':'Bitte gib einen Namen ein.';return
    }
    mine().name=name;choosing=false;renderMenu();
    if(host())announce();
    else{renaming=name;send({t:'rename',name});refresh()}
  }
  function qr(){
    choosing=true;
    panel('roomQR','Raum teilen',
      '<div class="roomTicket"><canvas id="inviteQR" aria-label="Einladung zur Gruppe"></canvas>'+
      '<div><small>Raumcode</small><b>'+code+'</b><p>Scanne den QR-Code. Wähle dein Profil oder erstelle eins und tritt dem Raum bei.</p>'+
      InviteQR.sharing(code)+'</div></div>'+foot('Zurück zum Raum'));
    modal.classList.add('partyDialog');
    if(!InviteQR.draw($('#inviteQR'),code))$('#inviteQR').hidden=true
  }
  function heroes(){
    choosing=true;
    panel('roomHeroes','Dein Held',options('roomPage',['Originale','Legenden','Japan'],chosenPage)+
      '<div class="roomHeroes">'+roster.slice(chosenPage*12,chosenPage*12+12).map(h=>
        '<button '+dataAct('roomPick',h.index)+' aria-pressed="'+(mine().hero===h.index)+'"><img alt="" src="'+img(h.index)+'"><b>'+h.name+'</b></button>').join('')+
      '</div>'+foot('Zurück'));
    modal.classList.add('partyDialog')
  }
  function waiting(text){
    panel('room','Online spielen','<p role="status">'+text+'</p>'+btn('roomExit','Abbrechen'),false,true)
  }
  function shutdown(reason=''){
    const old=link,invite=!host()?code:'';
    link=null;clearInterval(watch);seen.clear();late.clear();signalOnline=true;old?.close();
    phase='';id=-1;players=[];choosing=false;renaming='';
    if(game?.options.online)leaveFight();
    if(!game){modal.close();currentModal=''}
    if(reason){
      if(InviteQR.url(invite))Party.invitation(invite,Profiles.idOf(playerNames[0]),reason);
      else Party.open('',reason)
    }
  }
  function onLeave(k){
    seen.delete(k);late.delete(k);
    if(!host())return;
    const p=players.find(p=>p.id===k);
    if(!p)return;
    players=players.filter(p=>p.id!==k);
    message=p.name+' hat den Raum verlassen.';
    if(phase==='match'){
      message+=' Spiel abgebrochen.';
      send({t:'abort',epoch});
      endMatch()
    }
    announce()
  }
  function heartbeat(){
    if(!link||id<0)return;
    const now=performance.now();
    // Nach einem eingefrorenen Browser zuerst Pakete und Pings nachholen.
    if(now-lastBeat>3500)for(const k of seen.keys())seen.set(k,now);
    lastBeat=now;
    send({t:'ping'});
    if(document.hidden)return;
    for(const [k,t] of seen){
      // Nur bestätigte Plätze über einen kurzen App-Wechsel hinweg reservieren.
      const joined=players.some(p=>p.id===k);
      if(now-t>(joined?60000:12500)){
        if(!host())return shutdown('Verbindung verloren. Du kannst mit dem Code erneut beitreten.');
        link.kick(k)
      }else if(joined&&now-t>3000&&!late.has(k)){
        late.add(k);
        // Den geordneten Eingabepuffer der Gäste nicht überlaufen lassen.
        if(phase==='match'&&!paused)pause();
        else updateConnection()
      }
    }
  }
  function open(invite){
    if(link||game||!playerNames[0])return;
    if(seat(0).device>=4&&!gamepads()[seat(0).device-4])seat(0).device=0;
    phase='connecting';message='';code=invite;id=-1;epoch=0;
    waiting(invite?'Raum wird gesucht …':'Raum wird erstellt …');
    link=RoomLink.connect(invite,{
      open(pin,k){
        id=k;code=pin;
        if(host()){
          phase='lobby';players=[player(0)];
          const {hp,time,speed,rounds,power,breakable,stage}=cfg;
          rules={hp,time,speed,rounds,power,breakable,stage:stage<0?Math.floor(Math.random()*stages.length):stage,chaos:prefs.chaos,smooth:prefs.smooth};
          refresh()
        }else{
          seen.set(0,performance.now());
          send({t:'hello',analog:true,rift:true,level:level(),total:wins(),name:playerNames[0],hero:seat(0).hero});
          waiting('Platz wird reserviert …')
        }
        lastBeat=performance.now();watch=setInterval(heartbeat,1000)
      },
      join(k){
        if(phase!=='lobby'){link.kick(k);return}
        seen.set(k,performance.now())
      },
      retry(){waiting('Gastgeber noch nicht erreichbar. Neuer Versuch …')},
      signal(online){signalOnline=online;if(phase==='lobby')refresh()},
      leave:onLeave,message:receive,error:reason=>shutdown(reason||'Der Raum konnte nicht verbunden werden.')
    })
  }
  function receive(k,m){
    if(!link||!m||typeof m!=='object'||!seen.has(k))return;
    seen.set(k,performance.now());
    if(late.delete(k))updateConnection();
    if(m.t==='ping')return;
    if(host()){
      const p=players.find(u=>u.id===k);
      if(phase==='lobby'){
        if(m.t==='hello'&&!p&&players.length<4&&validPerson({id:k,hero:m.hero,name:m.name})){
          players.push({id:k,rift:m.rift===true,analog:m.analog===true,hero:m.hero,name:Profiles.clean(m.name),ready:false,level:safeLevel(m.level),total:safeWins(m.total),wins:0});
          message='';announce()
        }else if(p&&m.t==='level'&&(safeLevel(m.level)!==p.level||safeWins(m.total)!==p.total)){
          p.level=safeLevel(m.level);p.total=safeWins(m.total);announce()
        }else if(p&&m.t==='rename'&&typeof m.name==='string'&&m.name.length<=14&&Profiles.clean(m.name)){
          p.name=Profiles.clean(m.name);p.ready=false;announce()
        }else if(p&&m.t==='pick'&&validHero(m.hero)){
          p.hero=m.hero;p.ready=false;announce()
        }else if(p&&m.t==='ready'&&typeof m.ready==='boolean'&&p.ready!==m.ready){
          p.ready=m.ready;announce()
        }
      }else if(p&&phase==='match'&&m.epoch===epoch){
        if(m.t==='keys'&&!paused&&validMask(m.keys)){
          const i=players.indexOf(p);
          // Ein sehr kurzer Tap darf nicht zwischen zwei Bildern verschwinden.
          edges[i]|=m.keys&~held[i]&buttonMask;held[i]=m.keys;lastInput[i]=performance.now()
        }else if(m.t==='pause')pause();
        else if(m.t==='desync')abortMatch()
      }
      return
    }
    if(k!==0)return;
    if(m.t==='lobby'&&validRoster(m.players)&&validRules(m.rules)){
      // Ein langsameres Handy kann den letzten Treffer noch zeichnen.
      if(phase==='match'){nextLobby=m;return}
      if(renaming&&m.players.find(p=>p.id===id).name!==renaming)return;
      renaming='';
      players=m.players.map(p=>({id:p.id,rift:p.rift===true,name:Profiles.clean(p.name),hero:p.hero,ready:!!p.ready,level:safeLevel(p.level),total:safeWins(p.total),
        wins:Number.isSafeInteger(p.wins)&&p.wins>0?p.wins:0}));
      if(mine().name!==playerNames[0])return shutdown('Spielername stimmt nicht überein. Bitte erneut beitreten.');
      rules=m.rules;phase='lobby';
      message=typeof m.message==='string'?m.message.slice(0,96):'';
      refresh()
    }else if(m.t==='start'&&phase==='lobby'&&mine()?.ready&&players.length>1&&
      Number.isSafeInteger(m.epoch)&&m.epoch>epoch&&Number.isInteger(m.seed)){
      epoch=m.epoch;begin(m.seed,m.analog===true,m.rift===true)
    }else if(phase==='match'&&m.epoch===epoch){
      if(m.t==='frame')receiveFrame(m);
      if(m.t==='paused')setPaused(true);
      if(m.t==='resume')setPaused(false);
      if(m.t==='abort')endMatch()
    }
  }
  function endMatch(){
    players.forEach(p=>p.ready=p.id===0);
    phase='lobby';choosing=false;
    if(game?.options.online)leaveFight()
  }
  function abortMatch(){
    if(!host()||phase!=='match')return;
    send({t:'abort',epoch});
    message='Verbindung nicht mehr synchron. Bitte noch einmal starten.';
    endMatch();announce()
  }
  function start(){
    if(!host()||phase!=='lobby'||late.size||players.length<2||!players.every(p=>p.ready))return;
    const seed=crypto.getRandomValues(new Uint32Array(1))[0];
    epoch++;message='';
    // Ältere Spielseiten verstehen nur die elf Tasten. Bei gemischten
    // Versionen bleiben die Richtungen für die ganze Runde digital.
    const analog=players.every(p=>p.id===0||p.analog);
    // Ein noch geöffneter älterer Tab spielt mit den bisherigen Regeln.
    const rift=players.length===4&&players.every(p=>p.rift);
    send({t:'start',epoch,seed,analog,rift});
    begin(seed,analog,rift)
  }
  function begin(seed,analog,rift){
    usePace=analog;
    phase='match';choosing=false;nextLobby=null;
    me=players.findIndex(p=>p.id===id);
    resetInputs();frameNo=0;buffer=[];received=0;
    Replay.reset();FramePacer.reset();
    enterBattle({...rules,tab:0,mode:players.length-2,arc:0,seed,rift,online:true,localSeat:me,
      low:prefs.low,numbers:prefs.numbers,blood:prefs.blood,fractures:prefs.fractures,
      slots:players.map((p,i)=>({
        profile:p.name,hero:p.hero,device:i,level:1,tag:'P'+(i+1),tint:slotColors[i],
        display:'P'+(i+1)+' · '+p.name,keys:getKeys(seat(0).device)
      }))});
    battle.dataset.you='P'+(me+1)+' · '+players[me].name+' · '+roster[players[me].hero].name;
    battle.style.setProperty('--who',slotColors[me])
  }
  // Pro Schritt eine Bitmaske je Platz. Wiederholte Tasten brauchen kein zweites Ereignis.
  // Drei weitere Bits kodieren die Laufgeschwindigkeit in Achteln.
  // Null entspricht dem normalen Tempo der digitalen Richtungstasten.
  let usePace=false;
  const buttonMask=(1<<actions.length)-1;
  const validMask=x=>Number.isInteger(x)&&x>=0&&x<(1<<(actions.length+(usePace?3:0)));
  const masks=new Map();
  function decode(mask){
    if(!masks.has(mask)){
      const input=Object.fromEntries(actions.map((a,i)=>[a,!!(mask&(1<<i))]));
      const pace=mask>>actions.length;
      if(pace)input.pace=pace;
      masks.set(mask,input)
    }
    return masks.get(mask)
  }
  let frameNo=0,received=0,buffer=[],previous=-1,sent=0;
  const held=[0,0,0,0],edges=[0,0,0,0],lastInput=[0,0,0,0];
  function resetInputs(){
    held.fill(0);edges.fill(0);lastInput.fill(0);
    tick=lag=sent=0;previous=-1;clearKeys()
  }
  function sample(){
    const keys=readInput(seat(0).device);
    let mask=0;
    for(let i=0;i<actions.length;i++)if(keys[actions[i]])mask|=1<<i;
    if(game.phase==='play'){pending.clear();taps.clear()}
    if(usePace&&keys.pace)mask|=keys.pace<<actions.length;
    return mask
  }
  function step(row){
    Motion.remember(game);
    game.step(dt,d=>decode(row[d]));
    frameNo++
  }
  function signature(){
    let sum=(game.round*31+game.winner)|0;
    for(const f of game.units){
      for(const x of [f.hp,f.x,f.y,f.energy])sum=(Math.imul(sum,31)+Math.round(x*10))|0
    }
    return sum
  }
  function receiveFrame(m){
    if(!Array.isArray(m.rows)||m.rows.length<1||m.rows.length>16||
       m.rows.some(row=>!Array.isArray(row)||row.length!==players.length||!row.every(validMask)))return;
    if(m.at!==received||received-frameNo>720)return shutdown('Zu viel Verzögerung. Bitte erneut beitreten.');
    received+=m.rows.length;
    buffer.push(m)
  }
  function hostStep(ms){
    const speed=rules.speed*(!rules.smooth&&game.callout?.life>.48?.56:1);
    lag+=tick?Math.min((ms-tick)*.001,.085)*speed:0;
    const packet={t:'frame',epoch,at:frameNo,rows:[]};
    while(lag+1e-9>=dt&&game.phase!=='done'){
      const row=[sample()];
      for(let i=1;i<players.length;i++){
        row.push(ms-lastInput[i]<500?held[i]|edges[i]:0);
        edges[i]=0
      }
      packet.rows.push(row);step(row);lag-=dt
    }
    if(packet.rows.length){
      if(game.phase==='done'||frameNo%120<packet.rows.length)packet.check=signature();
      send(packet)
    }
  }
  function guestStep(ms){
    const keys=sample();
    if(keys!==previous||ms-sent>130){
      send({t:'keys',keys,epoch});sent=ms;previous=keys
    }
    const start=frameNo;
    while(buffer.length&&frameNo-start<40){
      const m=buffer.shift();
      for(const row of m.rows)step(row);
      if(m.check!==undefined&&signature()!==m.check){
        send({t:'desync',epoch});shutdown('Der Kampf ist nicht mehr synchron. Bitte erneut beitreten.');return
      }
    }
  }
  function frame(ms){
    if(phase!=='match'||paused){FramePacer.rest(ms);return}
    const before=performance.now();
    FramePacer.begin(ms);
    if(host())hostStep(ms);else guestStep(ms);
    if(!game)return;
    tick=ms;
    View.draw(host()?Motion.sample(game,lag/dt):game);
    FramePacer.end(performance.now()-before);scoreBattle();
    if(game.options.touch){
      drawTouchMeters();
      const f=game.units[me];
      const hp=f.hp?f.hp+' / '+f.maxHP+' HP · '+Math.floor(f.energy)+' % Energie':'K. o. · Du schaust jetzt zu';
      if(battle.dataset.status!==hp)battle.dataset.status=hp
    }
    if(game.phase==='done'){
      if(players[game.winner])players[game.winner].wins++;
      clearKeys();result();phase='lobby';
      mine().level=level();mine().total=wins();
      if(!host())send({t:'level',level:level(),total:wins()});
      players.forEach(p=>p.ready=p.id===0);
      if(host())announce();
      else if(nextLobby){receive(0,nextLobby);nextLobby=null}
    }
  }
  function setPaused(value){
    if(phase!=='match'||paused===value)return;
    paused=value;resetInputs();
    if(value){
      AudioFX.scene('pause');
      showPause()
    }else{modal.close();currentModal='';AudioFX.scene('fight')}
  }
  function showPause(){
    if(phase!=='match'||!paused)return;
    panel('roomPause','Online-Pause',
      (host()&&late.size?'<p role="status">'+escapeHTML(connectionHint())+'</p>':host()?btn('roomResume','Weiterkämpfen',0,'primary'):'<p>Der Gastgeber kann den Kampf fortsetzen.</p>')+
      assistOptions()+btn('roomExit',host()?'Raum schließen':'Raum verlassen'),false,true)
  }
  function pause(){
    if(paused||phase!=='match')return;
    if(host()){send({t:'paused',epoch});setPaused(true)}
    else{clearKeys();send({t:'pause',epoch})}
  }
  function action(a,n){
    if(!link)return;
    if(a==='roomExit'){shutdown();return}
    if(a==='roomResume'&&host()&&paused&&!late.size){send({t:'resume',epoch});setPaused(false);return}
    if(phase!=='lobby')return;
    const p=mine();
    switch(a){
      case 'roomCopy':InviteQR.copy(code);break;
      case 'roomQR':qr();break;
      case 'roomBalance':
        choosing=true;
        if(!host()&&p.ready)send({t:'ready',ready:false});
        Career.show(Profiles.get(playerNames[0]),'close');break;
      case 'roomLevel':
        choosing=true;
        if(!host()&&p.ready)send({t:'ready',ready:false});
        Progress.show(Profiles.get(playerNames[0]),'close');break;
      case 'roomName':editName();break;
      case 'roomNameSave':saveName();break;
      case 'roomReturn':leaveFight();if(!host())send({t:'level',level:level(),total:wins()});refresh();break;
      case 'roomStart':start();break;
      case 'roomReady':if(!host())send({t:'ready',ready:!p.ready});break;
      case 'roomKick':if(host()&&n)link.kick(n);break;
      case 'roomHero':
        if(!host()&&p.ready)send({t:'ready',ready:false});
        chosenPage=Math.floor(p.hero/12);heroes();break;
      case 'roomPage':chosenPage=n;heroes();break;
      case 'roomPick':
        if(!validHero(n))return;
        choosing=false;seat(0).hero=p.hero=n;Profiles.hero(playerNames[0],n);
        selected=0;page=Math.floor(n/12);renderMenu();
        if(host())announce();else{send({t:'pick',hero:n});refresh()}
        break
    }
  }
  function closePanel(){
    if(choosing){choosing=false;refresh();return}
    // Den offenen Raum nur über die Schaltfläche verlassen.
    if(phase==='lobby'&&currentModal==='room')return;
    if(phase==='connecting'||phase==='lobby')shutdown();
    else if(host()&&paused)action('roomResume')
  }
  function invite(){
    const m=/^#raum=([a-z]{6})$/i.exec(location.hash);
    if(link||game)return;
    const raum=/[?&]gastgeber=([A-HJ-NP-Z]{6})(?:&|$)/.test(location.search);
    if(raum){
      history.replaceState(history.state,'',location.pathname);
      if(playerNames[0]&&navigator.onLine!==false){open('');return}
      Party.open('','Gib deinen Namen ein und erstelle den Raum. Deine Einladung ist schon unterwegs.');return
    }
    if(m&&/[?&]sofort=1/.test(location.search)&&playerNames[0]){
      history.replaceState(history.state,'',location.pathname);
      open(m[1].toUpperCase());return
    }
    if(m){Party.invitation(m[1].toUpperCase());return}
    if(location.hash!=='#online'&&!/^#raum=/i.test(location.hash))return;
    const invalid=location.hash!=='#online';
    history.replaceState(history.state,'',location.pathname+location.search);
    Party.open('',invalid?'Ungültiger Link. Bitte gib den Raumcode mit sechs Buchstaben ein.':'')
  }
  addEventListener('hashchange',invite);
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)heartbeat()});
  addEventListener('pageshow',e=>{if(e.persisted)heartbeat()});
  addEventListener('pagehide',e=>{if(link&&!e.persisted)shutdown()});
  queueMicrotask(invite);
  return {open,frame,pause,showPause,action,closePanel,get active(){return !!link}}
})();
