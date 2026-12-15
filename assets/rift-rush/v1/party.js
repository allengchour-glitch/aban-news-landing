// Die Liste gehört diesem Browser. Im Raum teilen wir nur den gewählten Namen und Helden.
const Party=(()=>{
  let at=0,origin='',code='',editing='';
  const here=()=>Profiles.get(playerNames[at]);
  const available=()=>typeof Room!=='undefined';
  const avatar=(h)=>'<img alt="" src="'+img(h)+'">';
  const notice=()=>Profiles.persistent?'Profile bleiben in diesem Browser. Nutze einen Spitznamen.':'Speicher blockiert. Die Profile bleiben nur bis zum Neuladen.';
  function use(name){
    const p=Profiles.select(at,name,seat(at).hero);
    if(p)seat(at).hero=p.hero;
    if(at===selected)page=Math.floor(seat(at).hero/12);
    renderMenu()
  }
  function field(i,name,rename=false){
    return '<div class="nickRow"><input id="nickname" type="text" maxlength="14" autocomplete="off" autocorrect="off" spellcheck="false" enterkeyhint="done" aria-label="Spielername" placeholder="Dein Spielername" value="'+escapeHTML(name)+'">'+
      btn(rename?'renameConfirm':'saveName',rename?'Ändern':'Speichern',i,'saveNick')+'</div><div id="nameError" role="status"></div>'
  }
  function read(){
    const name=Profiles.clean($('#nickname').value);
    if(!name){$('#nameError').textContent='Gib zuerst einen Spielernamen ein.';$('#nickname').focus();return false}
    if(name!==playerNames[at]||!here())use(name);
    return true
  }
  function open(invite='',message=''){
    at=0;origin='party';code=invite;
    const profile=here(), hero=roster[seat(0).hero];
    const online=available()?'<div class="connectBox">'+
      '<div class="roomTitle"><b>Alle gegen alle</b><span>2–4 Handys</span></div>'+
      (invite?'<p class="inviteNote">Du hast eine Einladung. Gib deinen Namen ein und tippe auf Beitreten.</p>':btn('roomCreate',icon('swords')+'Raum erstellen',0,'primary'))+
      '<div class="joinRow"><input type="text" id="roomCode" placeholder="Raumcode" maxlength="6" autocapitalize="characters" autocorrect="off" autocomplete="off" spellcheck="false" enterkeyhint="go" aria-label="Raumcode" value="'+escapeHTML(code)+'">'+
      btn('roomJoin','Beitreten',0,invite?'invited':'secondary')+'</div><p id="roomError" role="status">'+escapeHTML(message)+'</p>'+
      '<p>Jeder spielt auf dem eigenen Handy. Der Gastgeber wählt Arena und Regeln vor dem Erstellen. PeerJS verbindet die Geräte. Name, Held und Eingaben werden im Raum geteilt.</p></div>':
      '<a class="webLink" href="https://abannews.com/rift-rush">Auf eigenen Handys online spielen ↗</a>';
    panel('party',available()?'Online & Profile':'Spieler & Profile',
      '<div class="identity">'+avatar(hero.index)+'<div><small>Dein Held</small><b>'+hero.name+'</b></div>'+btn('profiles',icon('user')+'Profile',0,'mini')+'</div>'+
      '<label for="nickname" class="partyLabel">Dein Spielername</label>'+field(0,playerNames[0])+'<p class="saveHint">'+(profile?profile.stats.wins+' Siege · Kombo '+profile.stats.combo+' · ':'')+notice()+'</p>'+online);
    modal.classList.add('partyDialog');
    if(!playerNames[0]&&!invite)$('#nickname').setAttribute('placeholder','Spitznamen eingeben')
  }
  function profiles(i,from){
    at=i;origin=from;editing='';
    const rows=Profiles.list().map((p,n)=>'<div class="person">'+
      '<button '+dataAct('loadName',n)+' aria-pressed="'+(p.name===playerNames[i])+'">'+avatar(p.hero)+
      '<span><b>'+escapeHTML(p.name)+'</b><small>'+roster[p.hero].name+' · '+p.stats.wins+' Siege</small></span>'+icon(p.name===playerNames[i]?'check':'next')+'</button>'+
      btn('manageName',icon('sliders'),n,'mini')+'</div>').join('');
    panel('profileList','Profile wechseln',title('Neues Profil')+field(i,'')+title('Gespeicherte Spieler')+
      (rows||'<p>Hier erscheinen deine gespeicherten Profile.</p>')+
      '<p>'+notice()+'</p>'+btn('profileBack','Zurück'));
    modal.classList.add('partyDialog');
    for(const [n,b] of modal.querySelectorAll('.person .mini').entries())b.setAttribute('aria-label','Profil '+(n+1)+' verwalten')
  }
  function manage(p){
    editing=p.name;
    const s=p.stats;
    panel('manage','Profil bearbeiten',
      '<div class="identity">'+avatar(p.hero)+'<div><small>Zuletzt gespielt</small><b>'+roster[p.hero].name+'</b></div></div>'+
      field(at,p.name,true)+'<div class="numbers">'+[['Kämpfe',s.played],['Siege',s.wins],['Kombo',s.combo],['K. o.',s.kos]].map(([k,v])=>'<div><b>'+v+'</b><small>'+k+'</small></div>').join('')+'</div>'+
      btn('profileList','Zurück zu den Profilen')+btn('removeName','Profil löschen',0,'secondary danger'));
    modal.classList.add('partyDialog')
  }
  function back(){
    if(origin==='party')open(code);
    else playerPanel(at)
  }
  function action(a,n){
    if(currentModal==='party')code=$('#roomCode')?.value||'';
    switch(a){
      case 'party':open();break;
      case 'saveName':
        at=n;
        if(read()){
          if(currentModal==='profileList')back();
          else if(currentModal==='party')open(code);
          else playerPanel(at);
          $('#nameError').textContent=Profiles.persistent?'Profil gespeichert.':'Nur für diese Sitzung gespeichert.'
        }
        break;
      case 'profiles':profiles(n,currentModal);break;
      case 'profileBack':back();break;
      case 'profileList':profiles(at,origin);break;
      case 'loadName':{const p=Profiles.list()[n];if(p)use(p.name);back();break}
      case 'manageName':{const p=Profiles.list()[n];if(p)manage(p);break}
      case 'renameConfirm':
        if(Profiles.rename(editing,$('#nickname').value)){renderMenu();profiles(at,origin)}
        else $('#nameError').textContent='Bitte wähle einen gültigen, freien Namen.';
        break;
      case 'removeName':
        panel('remove','Profil löschen?','<p>Alle lokalen Ergebnisse von <b>'+escapeHTML(editing)+'</b> gehen verloren.</p>'+btn('confirmRemove','Endgültig löschen',0,'secondary danger')+btn('profileList','Abbrechen',0,'primary'));
        break;
      case 'confirmRemove':Profiles.remove(editing);renderMenu();profiles(at,origin);break;
      case 'roomCreate':case 'roomJoin':
        if(!read())return;
        code=code.toUpperCase().trim();
        if(a==='roomJoin'&&!/^[A-Z]{6}$/.test(code)){
          $('#roomError').textContent='Der Raumcode besteht aus sechs Buchstaben.';$('#roomCode').focus();return
        }
        Room.open(a==='roomCreate'?'':code);break;
      default:if(available())Room.action(a,n)
    }
  }
  function acceptLocal(){
    const input=$('#nickname');
    if(currentModal==='player'&&input&&Profiles.clean(input.value)!==playerNames[selected]){
      at=selected;use(input.value);
    }
  }
  function close(){
    if(currentModal==='profileList'){back();return true}
    if(currentModal==='manage'||currentModal==='remove'){profiles(at,origin);return true}
    if(currentModal==='player')acceptLocal();
    if(currentModal==='party'&&$('#nickname').value.trim())read();
    return false
  }
  return {open,action,field,acceptLocal,close}
})();
