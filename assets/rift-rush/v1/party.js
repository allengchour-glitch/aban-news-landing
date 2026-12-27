// Die Liste gehört diesem Browser. Im Raum teilen wir nur den gewählten Namen und Helden.
const Party=(()=>{
  let at=0,origin='',code='',editing='';
  const here=()=>Profiles.get(playerNames[at]);
  const available=()=>typeof Room!=='undefined';
  const avatar=(h)=>'<img alt="" src="'+img(h)+'">';
  const onlineSaves=()=>typeof CloudSave!=='undefined'&&CloudSave.available();
  const notice=()=>onlineSaves()?'Beim Speichern und nach dem Kampf sichern wir Spitzname, Held und Bilanz verschlüsselt auf dem Server.':Profiles.persistent?'Profile bleiben in diesem Browser. Nutze einen Spitznamen.':'Speicher blockiert. Die Profile bleiben nur bis zum Neuladen.';
  function use(name){
    // Der erste eigene Name darf das automatisch angelegte Profil übernehmen.
    // In „Neues Profil“ bleiben eigene und fremde Spielstände stets getrennt.
    if(currentModal!=='profileList'&&Profiles.provisional(playerNames[at])&&Profiles.clean(name)&&!Profiles.get(name)){
      Profiles.rename(playerNames[at],name);
      if(onlineSaves())CloudSave.enable(playerNames[at])
    }
    const p=Profiles.select(at,name,seat(at).hero);
    if(p)seat(at).hero=p.hero;
    if(at===selected)page=Math.floor(seat(at).hero/12);
    renderMenu()
  }
  const serverHint=info=>'<span data-cloud-status="'+info.id+'" role="status">'+escapeHTML(info.text)+'</span>';
  function saveTools(profile){
    if(!onlineSaves()&&!profile)return '';
    const info=onlineSaves()&&profile?CloudSave.info(profile.name):null;
    const rank=profile&&Progress.rank(profile.stats);
    return '<div class="saveTools">'+(profile?btn('showLevel',icon('trophy')+'Level '+rank.level,0,'mini'):'')+
      (info?.code?btn('myCode','Mein Code',0,'mini'):'')+
      (onlineSaves()?btn('restoreCloud','Profil laden',0,'mini'):'')+'</div>'
  }
  // Name von der Spieleseite als Vorschlag, solange hier noch keiner gewählt ist.
  function shared(){
    try{return String(JSON.parse(localStorage.getItem('abanArcade')).name||'').slice(0,14)}catch{return ''}
  }
  function field(i,name,rename=false){
    return '<div class="nickRow"><input id="nickname" type="text" maxlength="14" autocomplete="off" autocorrect="off" spellcheck="false" enterkeyhint="done" aria-label="Spielername" placeholder="Dein Spielername" value="'+escapeHTML(name||shared())+'">'+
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
    const info=onlineSaves()&&profile?CloudSave.info(profile.name):null;
    const hint=info?.code?serverHint(info)+' · '+profile.stats.wins+(profile.stats.wins===1?' Sieg':' Siege'):notice();
    const details=(profile?btn('showBalance',icon('swords')+'Bilanz',0,'mini'):'')+
      btn('showRanking',icon('trophy')+'Rangliste',0,'mini');
    const online=available()?'<div class="connectBox">'+
      '<div class="roomTitle"><b>Alle gegen alle</b><span>2–4 Handys</span></div>'+
      (invite?'<p class="inviteNote">Du hast eine Einladung. Gib deinen Namen ein und tippe auf Beitreten.</p>':btn('roomCreate',icon('swords')+'Raum erstellen',0,'primary'))+
      '<div class="joinRow"><input type="text" id="roomCode" placeholder="Raumcode" maxlength="6" autocapitalize="characters" autocorrect="off" autocomplete="off" spellcheck="false" enterkeyhint="go" aria-label="Raumcode" value="'+escapeHTML(code)+'">'+
      btn('roomJoin','Beitreten',0,invite?'invited':'secondary')+'</div><p id="roomError" role="status">'+escapeHTML(message)+'</p>'+
      '<p>Jeder spielt auf dem eigenen Handy. Der Gastgeber wählt Arena und Regeln vor dem Erstellen. PeerJS verbindet die Geräte. Im Raum teilt ihr Name, Level, Held, Gesamtsiege und Eingaben.</p></div>':
      '<a class="webLink" href="https://abannews.com/rift-rush#online">Auf eigenen Handys online spielen ↗</a>';
    panel('party',available()?'Online & Profile':'Spieler & Profile',
      '<div class="identity">'+avatar(hero.index)+'<div><small>Dein Held</small><b>'+hero.name+'</b></div>'+btn('profiles',icon('user')+'Profile',0,'mini')+'</div>'+
      '<label for="nickname" class="partyLabel">Dein Spielername</label>'+field(0,playerNames[0])+'<p class="saveHint">'+hint+'</p>'+saveTools(profile)+
      (profile&&Profiles.provisional(profile.name)?'<p class="saveHint">Dein erster eigener Name übernimmt diese Bilanz. Für eine andere Person wähle „Profile“.</p>':'')+
      '<div class="recordLinks">'+details+'</div>'+online);
    modal.classList.add('partyDialog');
    if(!playerNames[0]&&!invite)$('#nickname').setAttribute('placeholder','Spitznamen eingeben')
  }
  // Ein Raumlink verlangt immer eine ausdrückliche Profilwahl. Die Liste
  // verweist auf stabile lokale IDs, auch wenn sich die Reihenfolge ändert.
  let invitedId='',inviteRows=[];
  function invitation(pin,id='',message=''){
    if(!available()||!InviteQR.url(pin))return;
    at=0;origin='invite';code=pin;
    const chosen=id&&Profiles.byId(id);
    invitedId=chosen?id:'';
    const list=Profiles.list();
    inviteRows=list.map(p=>Profiles.idOf(p.name));
    const card=p=>avatar(p.hero)+'<span><bdi>'+escapeHTML(p.name)+'</bdi><small>'+roster[p.hero].name+
      ' · Level '+Progress.rank(p.stats).level+' · '+p.stats.wins+(p.stats.wins===1?' Sieg':' Siege')+'</small></span>';
    const ticket='<div class="inviteTicket">'+avatar(0)+avatar(1)+
      '<div><small>Raumcode</small><b id="invitePin">'+pin+'</b><span>Alle gegen alle · 2–4 Spieler</span></div></div>';
    const noticeText=message?'<p class="roomMessage" role="status">'+escapeHTML(message)+'</p>':'';
    let content='';
    if(chosen){
      content='<div class="inviteConfirm">'+title('Dein Profil')+
        '<div class="invPlayer invChosen">'+card(chosen)+icon('check')+'</div>'+
        '<p>Die anderen im Raum sehen deinen Namen, Helden, dein Level und deine Gesamtsiege.</p>'+
        btn('inviteJoin',icon('swords')+'Raum beitreten',0,'primary')+btn('inviteChange','Anderes Profil wählen')+'</div>'
    }else{
      const rows=list.map((p,i)=>btn('invitePick',card(p)+icon('next'),i,'invPlayer')).join('');
      content=(rows?'<div class="inviteExisting">'+title('Mit welchem Profil spielst du?')+
        '<div class="inviteList">'+rows+'</div></div>':'')+
        '<div class="inviteNew"><label for="nickname">'+(rows?'Neues Profil':'Wie möchtest du heißen?')+'</label>'+
        '<div class="nickRow"><input id="nickname" type="text" maxlength="14" autocomplete="off" autocorrect="off" spellcheck="false" enterkeyhint="done" placeholder="Dein Spitzname" value="'+(rows?'':escapeHTML(shared()))+'">'+
        btn('inviteCreate','Erstellen',0,'saveNick')+'</div><div id="nameError" role="status"></div>'+
        '<p class="saveHint">'+notice()+'</p>'+(onlineSaves()?btn('restoreCloud','Mit Spielercode laden'):'')+'</div>'
    }
    panel('invite',chosen?'Bereit für den Kampf?':'Deine Einladung',ticket+noticeText+content);
    modal.classList.add('partyDialog','inviteDialog');modal.scrollTop=0
  }
  function chooseInvite(a,n){
    if(currentModal!=='invite'||!InviteQR.url(code))return;
    if(a==='inviteChange'){invitation(code);return}
    if(a==='inviteCreate'){
      const field=$('#nickname'),error=$('#nameError');
      if(!field)return;
      const name=Profiles.clean(field.value);
      if(!name||Profiles.get(name)){
        error.textContent=name?'Diesen Namen gibt es schon. Wähle das Profil aus oder nutze einen anderen Namen.':'Gib zuerst deinen Spitznamen ein.';
        field.focus();return
      }
      // Beim Erstellen bleibt auch ein bisher namenloses Profil erhalten.
      const created=Profiles.select(0,name,seat(0).hero);
      if(!created)return;
      renderMenu();
      if(onlineSaves())CloudSave.enable(created.name);
      invitation(code,Profiles.idOf(created.name),Profiles.persistent?'Profil erstellt.':'Profil nur für diese Sitzung erstellt.');
      return
    }
    const id=a==='invitePick'?inviteRows[n]:invitedId;
    const p=id&&Profiles.byId(id);
    if(!p){invitation(code,'','Wähle bitte ein verfügbares Profil.');return}
    if(a==='invitePick'){invitation(code,id);return}
    use(p.name);
    if(onlineSaves())CloudSave.enable(p.name);
    clearInvite();
    Room.open(code)
  }
  function clearInvite(){
    if(/^#raum=/i.test(location.hash))history.replaceState(history.state,'',location.pathname+location.search);
    invitedId='';inviteRows=[]
  }
  function profiles(i,from){
    at=i;origin=from;editing='';
    const rows=Profiles.list().map((p,n)=>'<div class="person">'+
      '<button '+dataAct('loadName',n)+' aria-pressed="'+(p.name===playerNames[i])+'">'+avatar(p.hero)+
      '<span><b>'+escapeHTML(p.name)+'</b><small>'+roster[p.hero].name+' · Level '+Progress.rank(p.stats).level+' · '+p.stats.wins+(p.stats.wins===1?' Sieg':' Siege')+'</small></span>'+icon(p.name===playerNames[i]?'check':'next')+'</button>'+
      btn('manageName',icon('sliders'),n,'mini')+'</div>').join('');
    panel('profileList','Profile wechseln',title('Neues Profil')+field(i,'')+
      (onlineSaves()?'<p class="saveHint">'+notice()+'</p>'+btn('restoreCloud','Mit Spielercode laden'):'')+btn('showRanking',icon('trophy')+'Lokale Rangliste')+title('Gespeicherte Spieler')+
      (rows||'<p>Hier erscheinen deine gespeicherten Profile.</p>')+
      btn('profileBack','Zurück'));
    modal.classList.add('partyDialog');
    for(const [n,b] of modal.querySelectorAll('.person .mini').entries())b.setAttribute('aria-label','Profil '+(n+1)+' verwalten')
  }
  function manage(p){
    editing=p.name;
    const s=p.stats;
    panel('manage','Profil bearbeiten',
      '<div class="identity">'+avatar(p.hero)+'<div><small>Zuletzt gespielt</small><b>'+roster[p.hero].name+'</b></div></div>'+
      field(at,p.name,true)+'<div class="numbers">'+[['Kämpfe',s.played],['Siege',s.wins],['Kombo',s.combo],['K. o.',s.kos]].map(([k,v])=>'<div><b>'+v+'</b><small>'+k+'</small></div>').join('')+'</div>'+
      Progress.bar(s)+btn('showBalance','Kampfbilanz und Verlauf')+btn('showLevel','Titel und Erfolge')+
      (onlineSaves()?btn('myCode',CloudSave.info(p.name).code?'Mein Code':'Auf dem Server sichern'):'')+
      btn('profileList','Zurück zu den Profilen')+btn('removeName','Profil löschen',0,'secondary danger'));
    modal.classList.add('partyDialog')
  }
  function back(){
    if(origin==='invite')invitation(code);
    else if(origin==='party')open(code);
    else playerPanel(at)
  }
  let previous='',target='';
  function returnTo(){
    if(previous==='manage'&&Profiles.get(target))manage(Profiles.get(target));
    else if(previous==='profileList')profiles(at,origin);
    else back()
  }
  function tools(a){
    previous=currentModal;
    target=previous==='manage'?editing:playerNames[at];
    if(a==='showBalance'){Career.show(Profiles.get(target),'cloudBack');return}
    if(a==='showRanking'){Career.board('cloudBack');return}
    if(a==='showLevel'){Progress.show(Profiles.get(target),'cloudBack');return}
    if(!onlineSaves())return;
    if(a==='restoreCloud'){
      panel('cloudLoad','Profil laden','<label for="playerKey">Privater Spielercode</label>'+
        '<input type="text" id="playerKey" autocomplete="off" maxlength="42" autocorrect="off" autocapitalize="characters" spellcheck="false" placeholder="XXXX-XXXX-XXXX-XXXX-XXXX-XXXX" enterkeyhint="go">'+
        '<p>Deinen Code findest du auf dem bisherigen Handy unter „Mein Code“. Der sechsstellige Raumcode gilt nur für Einladungen.</p>'+
        '<p class="roomMessage" role="status"></p>'+btn('loadCloud','Spielstand laden',0,'primary')+btn('cloudBack','Zurück'));
      modal.classList.add('partyDialog');
      $('#playerKey').focus();return
    }
    if(!CloudSave.info(target).code)CloudSave.enable(target);
    const info=CloudSave.info(target);
    panel('cloudCode','Mein Code','<div class="secretCard">'+avatar(Profiles.get(target).hero)+
      '<div><b>'+escapeHTML(target)+'</b><small>'+serverHint(info)+'</small></div></div>'+
      '<p>Bewahre diesen privaten Spielercode sicher auf. Wer ihn kennt, kann deinen Spielstand laden, ändern und löschen.</p>'+
      '<code id="privateKey">'+info.code+'</code>'+btn('copyKey','Code kopieren',0,'primary')+
      '<p class="roomMessage" role="status"></p><p>Auf einem anderen Handy öffnest du „Profil laden“. Dein Profil bleibt auf diesem Gerät zugänglich. Für Freunde teilst du nur den Raumcode.</p>'+
      btn('cloudBack','Zurück'));
    modal.classList.add('partyDialog')
  }
  async function restore(){
    const input=$('#playerKey'),button=modal.querySelector('[data-act=loadCloud]'),msg=$('.roomMessage');
    if(!input||button.disabled)return;
    button.disabled=true;msg.textContent='Spielstand wird geladen …';
    try{
      const name=await CloudSave.recover(input.value);
      if(!input.isConnected)return;
      if(origin==='invite'){
        invitation(code,Profiles.idOf(name),'Spielstand geladen.');return
      }
      use(name);back();
      $('#nameError').textContent='Spielstand geladen.'
    }catch(e){
      msg.textContent=e.status===400?'Prüfe den Spielercode mit 24 Zeichen.':e.status===404?'Kein Spielstand gefunden. Prüfe den Code oder versuche es gleich erneut.':'Laden fehlgeschlagen. Prüfe deine Verbindung.';
      button.disabled=false
    }
  }
  async function removeRemote(){
    const msg=$('.roomMessage'),button=modal.querySelector('[data-act=deleteBoth]');
    if(!button||button.disabled)return;
    button.disabled=true;msg.textContent='Spielstand wird gelöscht …';
    const name=editing;
    try{
      await CloudSave.erase(Profiles.idOf(name));
      Profiles.remove(name);renderMenu();if(button.isConnected)profiles(at,origin)
    }catch{button.disabled=false;msg.textContent='Löschen fehlgeschlagen. Dein lokales Profil bleibt erhalten.'}
  }
  function action(a,n){
    if(currentModal==='party')code=$('#roomCode')?.value||'';
    switch(a){
      case 'party':open();break;
      case 'invitePick':case 'inviteCreate':case 'inviteJoin':case 'inviteChange':chooseInvite(a,n);break;
      case 'showBalance':case 'showRanking':case 'myCode':case 'showLevel':case 'restoreCloud':tools(a);break;
      case 'cloudBack':returnTo();break;
      case 'loadCloud':restore();break;
      case 'deleteBoth':removeRemote();break;
      case 'copyKey':{
        const el=$('#privateKey'),msg=$('.roomMessage');
        const manual=()=>{const range=document.createRange();range.selectNodeContents(el);const s=getSelection();s.removeAllRanges();s.addRange(range);msg.textContent='Code markiert. Kopiere ihn und bewahre ihn sicher auf.'};
        if(!navigator.clipboard)manual();
        else navigator.clipboard.writeText(el.textContent).then(()=>msg.textContent='Spielercode kopiert.',manual);
        break
      }
      case 'saveName':
        at=n;
        if(read()){
          if(onlineSaves())CloudSave.enable(playerNames[at]);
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
        if(onlineSaves()&&CloudSave.info(editing).code){
          panel('remove','Profil löschen?','<p>Wenn du <b>'+escapeHTML(editing)+'</b> nur auf diesem Gerät entfernst, brauchst du zum Laden den privaten Spielercode.</p>'+
            '<p class="roomMessage" role="status"></p>'+btn('confirmRemove','Nur auf diesem Gerät entfernen')+btn('deleteBoth','Auch auf dem Server endgültig löschen',0,'secondary danger')+btn('profileList','Abbrechen',0,'primary'));
          break
        }
        panel('remove','Profil löschen?','<p>Alle lokalen Ergebnisse von <b>'+escapeHTML(editing)+'</b> gehen verloren.</p>'+btn('confirmRemove','Endgültig löschen',0,'secondary danger')+btn('profileList','Abbrechen',0,'primary'));
        break;
      case 'confirmRemove':Profiles.remove(editing);renderMenu();profiles(at,origin);break;
      case 'roomCreate':case 'roomJoin':
        if(!read())return;
        code=code.toUpperCase().trim();
        if(a==='roomJoin'&&!/^[A-Z]{6}$/.test(code)){
          $('#roomError').textContent='Der Raumcode besteht aus sechs Buchstaben.';$('#roomCode').focus();return
        }
        if(onlineSaves())CloudSave.enable(playerNames[0]);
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
    if(currentModal==='invite'){clearInvite();return false}
    if(['cloudCode','cloudLoad','progress'].includes(currentModal)){returnTo();return true}
    if(currentModal==='profileList'){back();return true}
    if(currentModal==='manage'||currentModal==='remove'){profiles(at,origin);return true}
    if(currentModal==='player')acceptLocal();
    if(currentModal==='party'&&$('#nickname').value.trim())read();
    return false
  }
  return {open,invitation,action,field,acceptLocal,close}
})();
