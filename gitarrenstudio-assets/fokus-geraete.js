// Der Code steckt nur in der offenen Einladung. Der QR-Code entsteht im Browser.
window.DanielGeraete=api=>{
  'use strict';
  const platz=document.getElementById('profilAbgleich');
  const dialog=document.createElement('dialog');
  dialog.id='dgDialog';
  dialog.setAttribute('aria-labelledby','dgTitel');
  platz.innerHTML=`
    <button id="profilGeraete" type="button" aria-haspopup="dialog" aria-controls="dgDialog">
      <svg aria-hidden="true" viewBox="0 0 26 24"><path d="M12 17H3V4h20v4M1 20h11"/><rect x="15" y="10" width="9" height="12" rx="1.5"/><path d="M19 19h1"/></svg>
      <span><b id="dgKnopf"></b><small id="dgKurz"></small></span>
      <svg aria-hidden="true"><use href="#next"/></svg>
    </button>`;
  dialog.innerHTML=`
    <div class="dgKopf">
      <h2 id="dgTitel">Handy &amp; PC</h2>
      <button type="button" id="dgZu" aria-label="Schliessen" autofocus><svg aria-hidden="true"><use href="#close"/></svg></button>
    </div>
    <p id="dgMeldung" role="status"></p>
    <div id="dgStart">
      <div class="dgStand"><bdi id="dgName"></bdi><p id="dgStand" role="status"></p></div>
      <div id="dgNormal">
        <section id="dgGoogle" aria-label="Mit Google anmelden" hidden>
          <p id="dgGoogleText"></p>
          <div id="dgGoogleKnopf"></div>
          <p id="dgGoogleHinweis" role="status"></p>
          <p id="dgGoogleFehler" role="alert"></p>
          <span class="dgOder">Oder per Code</span>
        </section>
        <p id="dgText"></p>
        <button type="button" id="dgErstellen" class="dgGruen"></button>
        <form id="dgForm">
          <label for="dgEingabe">Code vom anderen Gerät eingeben</label>
          <input id="dgEingabe" placeholder="XXXX XXXX XXXX XXXX" aria-describedby="dgHinweis"
            spellcheck="false" autocapitalize="characters" maxlength="32" autocomplete="off" autocorrect="off">
          <p id="dgHinweis" hidden>Das Profil vom anderen Gerät wird hier geöffnet. Deine bisherigen Profile bleiben erhalten.</p>
          <button type="submit" id="dgVerbinden">Mit Code verbinden</button>
        </form>
        <button type="button" id="dgJetzt">Jetzt abgleichen</button>
        <p id="dgSchutz">Profilname, Favoriten, Übungsstände, Ergebnisse, Wochenziel und Einstellungen werden verschlüsselt bei Cloudflare gespeichert. Nach 180 Tagen ohne Speichern läuft die Kopie ab. Musik, Ton und Kamerabilder bleiben auf deinem Gerät.</p>
      </div>
      <div id="dgKonflikt" hidden>
        <h3>Wo möchtest du weitermachen?</h3>
        <p>Beide Geräte haben Änderungen. Der gewählte Stand ersetzt den anderen. Prüfe vor der Auswahl deine letzte Übung.</p>
        <button type="button" id="dgHier">Stand dieses Geräts behalten</button>
        <button type="button" id="dgDort">Stand aus der Cloud übernehmen</button>
      </div>
      <div id="dgVerwaltung" hidden>
        <button type="button" id="dgTrennen">Dieses Gerät trennen</button>
        <button type="button" id="dgLoeschen" class="dgRot">Cloud-Kopie löschen</button>
      </div>
    </div>
    <div id="dgEinladung" hidden>
      <p id="dgAnleitung"></p>
      <canvas id="dgQR" role="img" aria-label="QR-Code zum Verbinden"></canvas>
      <code id="dgCode"></code>
      <button type="button" id="dgKopieren">Code kopieren</button>
      <p id="dgZeit"></p>
      <p id="dgGeheim">Nur für deine Geräte. Wer den Code hat, kann dein Profil öffnen und ändern.</p>
      <button type="button" id="dgAbbrechen">Einladung beenden</button>
    </div>
    <div id="dgFrage" hidden>
      <h3 id="dgFrageTitel"></h3>
      <p id="dgFolge"></p>
      <button type="button" id="dgZurueck">Abbrechen</button>
      <button type="button" id="dgBestaetigen" class="dgRot"></button>
    </div>
    <p id="dgFehler" role="alert"></p>`;
  document.body.append(dialog);
  const el=id=>document.getElementById('dg'+id);
  const zeige=(id,sichtbar)=>{el(id).hidden=!sichtbar};
  const text=(id,t)=>{if(el(id).textContent!==t)el(id).textContent=t};
  const knopf=document.getElementById('profilGeraete');
  const phasen={
    lokal:'Auf diesem Gerät gespeichert',pruefen:'Wird abgeglichen …',offen:'Änderungen stehen noch aus',
    sicher:'Automatisch gespeichert',konflikt:'Zwei Stände · Auswahl nötig',
    getrennt:'Gerät getrennt',fehler:'Abgleich fehlgeschlagen'
  };
  let stand={},einladung=null,uhr=null,aktion='',beschaeftigt=false;
  function anzeigen(state){
    stand=state;
    const {aktiv,phase,zeit,info,google}=state;
    const konflikt=phase==='konflikt';
    const stamp=phase==='sicher'&&zeit?new Date(zeit).toLocaleString('de-CH',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'}):'';
    const kurz=(phasen[phase]||phasen.lokal)+(stamp?' · '+stamp:'');
    const warnung=konflikt||phase==='fehler';
    knopf.classList.toggle('dgAchtung',warnung);
    el('Stand').classList.toggle('dgAchtung',warnung);
    text('Knopf',google?'Mit Google verbunden':aktiv?'Handy & PC':'Handy & PC verbinden');
    text('Kurz',kurz);
    text('Stand',info&&info!==kurz?info+(stamp?' · '+stamp:''):kurz);
    text('Name',window.Schueler.name);
    text('GoogleText',aktiv?
      'Bei der ersten Anmeldung erstellt Daniel eine eigene Kopie für Google. Sonst öffnet er dein Google-Profil. Per Code verbundene Geräte behalten das bisherige Profil.':
      'Mit demselben Google-Konto übst du auf Handy und PC weiter. Beim ersten Mal übernimmt Daniel dein Profil. Jedes weitere Konto bleibt getrennt.');
    if(google)zeige('Google',false);
    text('Text',google?'Daniel gleicht deine Favoriten, Übungen und Ergebnisse automatisch ab.':aktiv?'Daniel speichert automatisch. Auf deinen verbundenen Geräten geht es an derselben Stelle weiter.':
      'Einmal verbinden, dann speichert Daniel automatisch auf Handy und PC.');
    text('Trennen',google?'Auf diesem Gerät abmelden':'Dieses Gerät trennen');
    text('Erstellen',aktiv?'Weiteres Gerät verbinden':'Dieses Profil verbinden');
    codeOptionen();
    zeige('Form',!aktiv&&!google);
    zeige('Jetzt',aktiv);
    zeige('Normal',!konflikt);
    zeige('Konflikt',konflikt);
    zeige('Verwaltung',aktiv);
    platz.hidden=false;
  }
  function seite(id){
    for(const s of ['Start','Einladung','Frage'])zeige(s,s===id);
    text('Fehler','');text('Meldung','');dialog.scrollTop=0;
  }
  function codeOptionen(){
    const tippt=!!el('Eingabe').value.trim();
    zeige('Hinweis',tippt);
    zeige('Erstellen',!stand.google&&(!tippt||stand.aktiv));
    zeige('Text',!tippt||stand.aktiv);
    el('Verbinden').classList.toggle('dgGruen',tippt);
  }
  function eingabe(){
    codeOptionen();
    el('Eingabe').removeAttribute('aria-invalid');
    text('Fehler','');
  }
  function oeffnen(code='',google=false){
    if(dialog.open||beschaeftigt)return;
    el('Eingabe').value=stand.aktiv?'':code;
    anzeigen(stand);
    seite('Start');el('Eingabe').removeAttribute('aria-invalid');
    if(code&&stand.aktiv)text('Meldung','Dieses Profil ist schon verbunden. Wähle «Weitere Person hinzufügen» und gib den Code im neuen Profil unter «Handy & PC verbinden» ein.');
    const direkt=google&&!stand.google&&!code;
    dialog.classList.toggle('dgAnmeldung',direkt);
    text('Titel',direkt?'Mit Google anmelden':'Handy & PC');
    dialog.showModal();
    if(!code&&!stand.google)api.google?.(google);
    if(code&&!stand.aktiv)el('Verbinden').focus({preventScroll:true});
  }
  async function ausfuehren(fn,hinweis=''){
    if(beschaeftigt)return;
    beschaeftigt=true;
    text('Fehler','');text('Meldung',hinweis);
    const felder=dialog.querySelectorAll('button:not(#dgZu,#dgGoogle *),#dgEingabe');
    el('GoogleKnopf').inert=true;
    for(const b of felder)b.disabled=true;
    try{await fn()}
    catch(e){
      text('Fehler',e?.message||'Das hat nicht geklappt. Versuche es erneut.');
      if(dialog.open)el('Fehler').scrollIntoView({block:'nearest'});
    }finally{
      if(el('Meldung').textContent===hinweis)text('Meldung','');
      for(const b of felder)b.disabled=false;
      el('GoogleKnopf').inert=false;
      beschaeftigt=false;
    }
  }
  function qrZeigen(link){
    const bild=el('QR');
    try{
      const qr=window.qrcode(0,'M');
      qr.addData(link);qr.make();
      const n=qr.getModuleCount();
      bild.width=bild.height=(n+8)*6;
      const c=bild.getContext('2d');
      c.fillStyle='#fff';c.fillRect(0,0,bild.width,bild.height);
      c.fillStyle='#000';
      for(let y=0;y<n;y++)for(let x=0;x<n;x++){
        if(qr.isDark(y,x))c.fillRect((x+4)*6,(y+4)*6,6,6);
      }
      bild.hidden=false;
    }catch{bild.hidden=true}
    text('Anleitung',(bild.hidden?'':'Scanne den QR-Code mit dem Handy. Oder ')+
      (bild.hidden?'Gib':'gib')+' den Code am anderen Gerät unter «Profil» → «Handy & PC verbinden» ein.');
  }
  function entfernen(){
    clearInterval(uhr);uhr=null;einladung=null;
    el('QR').width=0;
    el('Code').replaceChildren();
    seite('Start');
  }
  function verbunden(){
    entfernen();
    text('Meldung','Gerät verbunden.');
  }
  function tick(){
    if(!einladung)return;
    const sek=Math.ceil((einladung.ablauf-Date.now())/1000);
    if(sek<=0){
      entfernen();
      text('Meldung','Der Code ist abgelaufen. Du kannst einen neuen erstellen.');
      return;
    }
    text('Zeit','Noch '+Math.floor(sek/60)+':'+String(sek%60).padStart(2,'0')+' Minuten gültig');
  }
  function einladen(daten){
    einladung=daten;
    seite('Einladung');
    qrZeigen(daten.link);
    el('Code').replaceChildren(...daten.code.match(/.{1,4}/g).map(t=>{
      const teil=document.createElement('span');teil.textContent=t;return teil;
    }));
    text('Kopieren','Code kopieren');
    uhr=setInterval(tick,1000);tick();
  }
  function bestaetigung(art){
    if(beschaeftigt)return;
    aktion=art;
    const lokal=art==='trennen';
    const trennen=stand.google?'Auf diesem Gerät abmelden?':'Nur dieses Gerät trennen?';
    text('FrageTitel',lokal?trennen:'Cloud-Kopie für alle löschen?');
    text('Folge',lokal?'Dein Profil bleibt hier gespeichert. Änderungen werden auf diesem Gerät nicht mehr abgeglichen. Die anderen Geräte bleiben verbunden.':
      'Damit trennst du alle Geräte und löschst den verschlüsselten Lernstand aus der Cloud. Auf jedem Gerät bleibt der dort gespeicherte Stand erhalten. Das Löschen lässt sich nicht rückgängig machen.');
    text('Bestaetigen',lokal?(stand.google?'Abmelden':'Gerät trennen'):'Cloud-Kopie endgültig löschen');
    seite('Frage');el('Zurueck').focus();
  }
  el('Erstellen').onclick=()=>ausfuehren(async()=>{
    const daten=await api.einladen();
    if(dialog.open)einladen(daten);
    else await api.abbrechen();
  },'Code wird erstellt …');
  el('Kopieren').onclick=()=>ausfuehren(async()=>{
    if(!einladung)return;
    try{await navigator.clipboard.writeText(einladung.code);text('Kopieren','Kopiert ✓')}
    catch{throw Error('Halte den Code gedrückt und wähle «Kopieren».')}
  });
  el('Abbrechen').onclick=()=>ausfuehren(async()=>{
    if(!einladung)return;
    entfernen();
    await api.abbrechen();
  });
  el('Eingabe').oninput=eingabe;
  el('Form').onsubmit=e=>{
    e.preventDefault();
    if(stand.aktiv||beschaeftigt)return;
    const code=el('Eingabe').value.replace(/[\s-]/g,'').toUpperCase();
    if(!/^[A-HJ-NP-Z2-9]{16}$/.test(code)){
      el('Eingabe').setAttribute('aria-invalid','true');
      text('Fehler','Prüfe den Code. Er besteht aus 16 Buchstaben und Ziffern ohne I, O, 0 oder 1.');
      el('Eingabe').focus();
      return;
    }
    ausfuehren(()=>api.verbinden(code),'Profil wird geladen …');
  };
  el('Jetzt').onclick=()=>ausfuehren(()=>api.jetzt(),'Wird abgeglichen …');
  el('Trennen').onclick=()=>bestaetigung('trennen');
  el('Loeschen').onclick=()=>bestaetigung('loeschen');
  el('Zurueck').onclick=()=>seite('Start');
  el('Bestaetigen').onclick=()=>ausfuehren(async()=>{
    const abmelden=stand.google;
    if(aktion==='trennen')await api.trennen();
    else await api.loeschen();
    seite('Start');
    if(abmelden&&dialog.open)api.google?.(false);
  });
  el('Hier').onclick=()=>ausfuehren(()=>api.waehlen('hier'));
  el('Dort').onclick=()=>ausfuehren(()=>api.waehlen('dort'));
  el('Zu').onclick=()=>dialog.close();
  dialog.onclose=()=>{
    el('Eingabe').value='';
    zeige('Google',false);
    api.googleZu?.();
    if(!einladung)return;
    entfernen();
    Promise.resolve().then(()=>api.abbrechen()).catch(()=>text('Kurz','Verbindung prüfen'));
  };
  knopf.onclick=()=>oeffnen();
  anzeigen({phase:'lokal',aktiv:false});
  return {anzeigen,oeffnen,verbunden};
};
