// Freiwillige Verbindung eines einzigen Profils. Der Kurzcode öffnet nur
// die befristete Einladung. Bei Google stellt der Server den Geräteschlüssel
// nach Überprüfung des Kontos bei jeder Anmeldung erneut bereit.
(()=>{
  'use strict';
  if(!window.Schueler||!window.DanielGeraete||window.FokusPortabel)return;
  const personen='aban.lernprofile.v1',bindung='aban.daniel.abgleich.v1';
  const prefix=Schueler.key(''),ort=prefix+bindung,profil=Schueler.id;
  const ziel=id=>id==='ich'?'':'profil.'+id+'.';
  const kurs='aban.daniel.einzel.v1';
  const felder=new Set([kurs,...['stellen','ersterGriff','stimme','unterricht','woche','stunde'].map(n=>kurs+'.'+n),'aban.daniel.uebepunkt.v1']);
  const bestwert=/^aban\.daniel\.meister\.v1\.(?:technik|timing|finger)\d+\.(?:[A-G][m7]?\.){2}\d+\.(?:lernen|test)$/;
  const katalog='aban.daniel.uebungen.v1',kurse=window.DanielKursdaten;
  const erlaubt=k=>felder.has(k)||bestwert.test(k)||k===katalog||kurse?.erlaubt(k);
  function stundenwert(roh){
    return JSON.stringify(DanielStunde.profil(JSON.parse(roh)));
  }
  function katalogwert(s){
    return JSON.stringify(FokusKatalog.auslesen(s));
  }
  const verbindenCode=window.danielEinladung||'';
  delete window.danielEinladung;
  const encoder=new TextEncoder(),decoder=new TextDecoder('utf-8',{fatal:true});
  const hex=bytes=>Array.from(bytes,b=>b.toString(16).padStart(2,'0')).join('');
  const zufall=n=>crypto.getRandomValues(new Uint8Array(n));
  const pause=ms=>new Promise(r=>setTimeout(r,ms));
  const ablauf=600000,wartezeit=1300;
  const offline='Lokal gespeichert. Daniel versucht den Abgleich später erneut.';
  const platz='Dein Browser konnte die Verbindung nicht speichern. Prüfe den freien Speicher und die Website-Einstellungen.';
  const fehler=text=>{throw Error(text)};
  const istId=s=>typeof s==='string'&&/^[a-f0-9]{64}(?:[a-f0-9]{64})?$/.test(s);
  const gueltig=d=>Number.isSafeInteger(d?.version)&&d.version>0&&/^[a-f0-9]{32}$/.test(d.tag);
  function lesen(k=ort){
    const roh=localStorage.getItem(k);
    if(!roh)return null;
    const d=JSON.parse(roh);
    if(!istId(d?.seed)||!gueltig(d)||!d.basis?.werte)fehler('Verbindungsdaten unvollständig. Bitte neu verbinden.');
    return d;
  }
  // Weder fremde Profile noch Mikrofonfreigaben, Musik, Links oder Zugangsdaten übertragen.
  function werte(von){
    const daten={};
    for(const k of Object.keys(localStorage).sort()){
      if(!k.startsWith(von))continue;
      const id=k.slice(von.length);
      if(!erlaubt(id))continue;
      const roh=localStorage.getItem(k);
      const wert=kurse?.erlaubt(id)?kurse.lesen(id,roh):id===katalog?katalogwert(roh):id===kurs+'.stunde'?stundenwert(roh):roh;
      if(wert!==undefined)daten[id]=wert;
    }
    return daten;
  }
  function stand(d){
    const name=Schueler.lesen().namen.get(profil);
    if(!name)fehler('Dieses Profil ist hier nicht mehr vorhanden.');
    return {name:d?.alias===name?d.basis.name:name,werte:werte(prefix)};
  }
  function pruefen(s){
    if(typeof s?.name!=='string'||!s.name.trim()||s.name.length>25||!s.werte||typeof s.werte!=='object'||Array.isArray(s.werte))throw Error();
    const daten={};
    for(const k of Object.keys(s.werte).sort()){
      const v=s.werte[k];
      if(!erlaubt(k)||typeof v!=='string')throw Error();
      const wert=JSON.parse(v);
      if(bestwert.test(k)&&(!Number.isInteger(wert)||wert<40||wert>156))throw Error();
      if(k===kurs+'.stellen'&&(!Array.isArray(wert)||wert.length>4))throw Error();
      if(kurse?.erlaubt(k)&&!kurse.pruefen(k,wert))throw Error();
      daten[k]=k===katalog?katalogwert(v):k===kurs+'.stunde'?stundenwert(v):v;
    }
    return {name:s.name,werte:daten};
  }
  const gleich=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  // Ein Name ist kein Zugang. Auch bei Namensgleichheit auf dem zweiten Gerät
  // bleibt die bisherige Person mit ihren lokalen Daten erhalten.
  function uebernehmen(id,d,wechsel=false){
    const alt=Schueler.lesen(),von=ziel(id),vorher=werte(von);
    const {name,werte:daten}=d.basis;
    const belegt=n=>[...alt.namen].some(([i,t])=>i!==id&&t.toLowerCase()===n.toLowerCase());
    let lokal=name;
    for(let n=2;belegt(lokal);n++)lokal=name.slice(0,19)+' ('+n+')';
    alt.namen.set(id,lokal);
    d.alias=lokal;
    const personenliste=[...alt.namen].map(([id,name])=>({id,name}));
    const aenderungen=new Map();
    for(const k of new Set([...Object.keys(vorher),...Object.keys(daten)])){
      if(vorher[k]===daten[k])continue;
      const wert=kurse?.erlaubt(k)?kurse.schreiben(k,daten[k],localStorage.getItem(von+k)):daten[k];
      aenderungen.set(von+k,wert);
    }
    aenderungen.set(von+bindung,JSON.stringify(d));
    aenderungen.set(von+bindung+'.abgemeldet',undefined);
    aenderungen.set(personen,JSON.stringify({id:wechsel?id:alt.id,personen:personenliste}));
    const backup=[];
    try{
      for(const [k,v] of aenderungen){
        const alt=localStorage.getItem(k);
        if(alt===v)continue;
        if(v===undefined)localStorage.removeItem(k);else localStorage.setItem(k,v);
        backup.push([k,alt]);
      }
    }catch{
      for(const [k,v] of backup.reverse())try{
        if(v===null)localStorage.removeItem(k);else localStorage.setItem(k,v);
      }catch{}
      fehler(platz);
    }
  }

  // Verschiedene Verwendungszwecke für die Zugangsadresse und den AES-Schlüssel.
  async function schluessel(seed,art){
    if(!crypto.subtle)fehler('Die sichere Verbindung benötigt HTTPS und einen aktuellen Browser.');
    const ableiten=zweck=>crypto.subtle.digest('SHA-256',encoder.encode('Daniel-v1/'+art+'/'+zweck+'/'+seed));
    const key=hex(new Uint8Array(await ableiten('adresse')));
    const aes=await crypto.subtle.importKey('raw',await ableiten('inhalt'),'AES-GCM',false,['encrypt','decrypt']);
    return {key:art==='profil'&&seed.length===128?seed.slice(0,64)+key:key,aes};
  }
  // Grosse Sammlungen vor der Verschlüsselung verdichten. Kleine und bisher
  // gespeicherte Profile behalten ihr JSON-Format. Der Server sieht nur das
  // bestehende Datenpaket, auch bei mehr als hundert geübten Stücken.
  const grenze=1024*1024;
  async function wandeln(bytes,stream){
    const leser=new Blob([bytes]).stream().pipeThrough(stream).getReader();
    const teile=[];
    let n=0;
    for(;;){
      const {done,value}=await leser.read();
      if(done)break;
      n+=value.length;
      if(n>grenze){await leser.cancel();throw Error('Lernstand zu gross')}
      teile.push(value);
    }
    const ausgabe=new Uint8Array(n);let offset=0;
    for(const teil of teile){ausgabe.set(teil,offset);offset+=teil.length}
    return ausgabe;
  }
  async function verpacken(s,inhalt,kennung){
    const iv=zufall(12);
    let bytes=encoder.encode(JSON.stringify(inhalt));
    if(bytes.length>18000&&bytes.length<=grenze&&window.CompressionStream&&window.DecompressionStream){
      const kurz=await wandeln(bytes,new CompressionStream('gzip'));
      if(kurz.length<bytes.length)bytes=kurz;
    }
    const max=s.key.length===128?147428:36836;
    if(bytes.length>max)throw Object.assign(Error('Der Lernstand ist zu gross für den Abgleich. Er bleibt hier gespeichert.'),{status:413});
    const data=await crypto.subtle.encrypt({name:'AES-GCM',iv,additionalData:encoder.encode(kennung)},s.aes,bytes);
    const block=new Uint8Array(data);
    let bin=String.fromCharCode(...iv);
    for(let i=0;i<block.length;i+=16384)bin+=String.fromCharCode(...block.subarray(i,i+16384));
    return btoa(bin);
  }
  async function auspacken(s,data,kennung){
    try{
      const bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0));
      const klar=await crypto.subtle.decrypt({name:'AES-GCM',iv:bytes.slice(0,12),additionalData:encoder.encode(kennung)},s.aes,bytes.slice(12));
      let roh=new Uint8Array(klar);
      if(roh[0]===31&&roh[1]===139)roh=await wandeln(roh,new DecompressionStream('gzip'));
      return JSON.parse(decoder.decode(roh));
    }catch{fehler('Der verschlüsselte Stand ist nicht lesbar. Deine lokalen Daten bleiben erhalten.')}
  }
  async function api(action,key,parameter={},nochmal=true){
    let r;
    try{
      const headers={'Content-Type':'application/json'},gross=key.length===128&&parameter.data?.length>49152;
      if(gross)headers['X-Daniel-Profil']='gross';
      // keepalive ist im Browser auf 64 KiB für alle ausstehenden Anfragen begrenzt.
      r=await fetch('/api/gitarre-profil',{method:'POST',headers,
        body:JSON.stringify({action,key,...parameter}),cache:'no-store',credentials:'omit',redirect:'error',
        referrerPolicy:'no-referrer',keepalive:!gross&&['save','cancel'].includes(action),signal:AbortSignal.timeout(9500)});
    }catch{fehler('Keine Verbindung zum Speicher. Bitte prüfe das Internet.')}
    if(r.status===429&&nochmal&&r.headers.get('Retry-After')==='1'){
      await pause(wartezeit);return api(action,key,parameter,false);
    }
    if(!r.ok)throw Object.assign(Error(({
      404:'Kein Stand gefunden. Prüfe den Code oder erstelle einen neuen.',
      409:'Ein anderes Gerät hat das Profil geändert.',
      413:'Dieses Profil ist zu gross für den Abgleich.',
      429:'Bitte warte kurz und versuche es erneut.'
    })[r.status]||'Der Speicher ist gerade nicht erreichbar.'),{status:r.status});
    const daten=await r.json().catch(()=>null);
    if(daten?.ok!==true)fehler('Der Speicher hat die Anfrage nicht bestätigt.');
    return daten;
  }
  async function holen(seed){
    const s=await schluessel(seed,'profil'),d=await api('read',s.key);
    if(!gueltig(d))fehler('Keine gültige Profilversion erhalten.');
    const paket=await auspacken(s,d.data,d.version+':'+d.tag);
    let basis;
    try{basis=pruefen(paket.stand)}catch{fehler('Dieser Lernstand ist unvollständig. Die lokalen Daten bleiben erhalten.')}
    return {seed,version:d.version,tag:d.tag,basis,zeit:paket.zeit};
  }
  async function vorbereiten(d,basis,seed=d?.seed||hex(zufall(32))){
    const s=await schluessel(seed,'profil');
    const version=(d?.version||0)+1,tag=hex(zufall(16)),zeit=Date.now();
    const data=await verpacken(s,{stand:basis,zeit},version+':'+tag);
    const parameter=d?{version:d.version,previous:d.tag,tag,data}:{tag,data};
    // Ein lokaler Namenszusatz gehört nur zum ursprünglich importierten Namen.
    const alias=d?.basis.name===basis.name?d.alias:undefined;
    return {key:s.key,parameter,neu:{seed,version,tag,basis,zeit,alias}};
  }
  function abschicken(paket){
    if(paket.lauf)return paket.lauf;
    const {key,parameter,neu}=paket;
    paket.lauf=api(parameter.previous?'save':'create',key,parameter).then(ack=>{
      if(ack.version!==neu.version||ack.tag!==neu.tag)fehler('Speicherung nicht bestätigt.');
      return neu;
    }).catch(e=>{paket.lauf=null;throw e});
    return paket.lauf;
  }
  // Schon während des Übens verschlüsseln. Beim Tabwechsel kann der
  // Browser das fertige Paket sofort mit keepalive versenden.
  let bereitZumSenden=null,aenderung=0;
  function passt(paket,d,basis){
    return paket&&d&&paket.parameter.previous===d.tag&&gleich(paket.neu.basis,basis);
  }
  async function senden(d,basis){
    const paket=passt(bereitZumSenden,d,basis)?bereitZumSenden:await vorbereiten(d,basis);
    return abschicken(paket);
  }
  async function vormerken(n){
    if(n!==aenderung||!aktiv||gestoppt)return;
    const d=lesen();
    if(!d)return;
    const basis=stand(d);
    if(gleich(basis,d.basis))return;
    const paket=await vorbereiten(d,basis);
    if(n===aenderung&&gleichesProfil(d))bereitZumSenden=paket;
  }

  let ui,aktiv=false,gestoppt=false,konflikt=null,einladung=null;
  let timer,erster=0,zuletzt=0,beschaeftigt=false,folge=Promise.resolve(),neuLaden=false;
  function status(phase,info='',d=null){
    let mitGoogle=false;
    try{mitGoogle=aktiv&&lesen()?.seed.length===128}catch{}
    ui.anzeigen({aktiv,phase,info,zeit:d?.zeit||null,google:mitGoogle});
    const login=document.getElementById('profilGoogle');
    if(login){
      login.hidden=mitGoogle||!googleBereit;
      login.onclick=()=>ui.oeffnen('',true);
    }
  }
  // Alle Schreiber dieses Browsers arbeiten der Reihe nach. Direkt vor
  // einer lokalen Übernahme werden Profil und Versionsmarke erneut geprüft.
  function exklusiv(fn){
    const lauf=folge.then(()=>navigator.locks?navigator.locks.request('daniel:'+ort,fn):fn());
    folge=lauf.catch(()=>{});
    return lauf;
  }
  function gleichesProfil(d){
    const jetzt=lesen();
    return !gestoppt&&jetzt?.seed===d.seed&&jetzt.tag===d.tag&&Schueler.lesen().namen.has(profil);
  }
  function speichern(d){
    try{localStorage.setItem(ort,JSON.stringify(d));localStorage.removeItem(ort+'.abgemeldet')}catch{fehler(platz)}
    aktiv=true;
    zuletzt=Date.now();
    status('sicher','',d);
  }
  function wechseln(weiter=true){
    neuLaden=true;
    const q=new URLSearchParams(location.search);
    const ansicht=!weiter&&document.getElementById('lernprofil').open?'profil':'weiter';
    if(weiter||!['titel','geteilt','songurl'].some(k=>q.has(k))){
      location.replace(location.pathname+'?daniel='+ansicht);
    }else location.reload();
  }
  function planen(ms){
    clearTimeout(timer);
    if(aktiv&&!gestoppt&&!neuLaden&&!konflikt)timer=setTimeout(()=>automatisch(true),ms);
  }
  function merken(){
    if(!aktiv||gestoppt||neuLaden||konflikt)return;
    const nr=++aenderung;
    queueMicrotask(()=>vormerken(nr).catch(()=>{}));
    status('offen',navigator.onLine?'':offline);
    erster||=Date.now();
    // Kurze Folgen von Anschlägen bündeln, auch bei dauerndem Üben senden.
    planen(Math.max(0,zuletzt+wartezeit-Date.now(),Math.min(550,erster+2500-Date.now())));
  }
  function bereit(){
    return !document.hidden&&Schueler.lesen().id===profil&&window.FokusUnterricht?.wechselbar;
  }
  function ortText(d){
    try{
      const s=JSON.parse(d.werte[kurs+'.stellen']||'[]')[0]||JSON.parse(d.werte[kurs]||'null');
      if(s)return [s.kurs.title,!s.kurs.et?'Takt '+(s.takt+1):'',s.art==='einzeln'?'Schritt '+(s.index+1):''].filter(Boolean).join(' · ');
    }catch{}
    return 'E-Moll · Schritt '+(Number(d.werte[kurs+'.ersterGriff']||0)+1);
  }
  function auswahl(hier,dort){
    konflikt=dort;
    status('konflikt','Hier · '+ortText(hier)+'  /  Online · '+ortText(dort.basis));
    if(bereit()&&!document.querySelector('dialog[open]'))ui.oeffnen();
  }
  // Nur voneinander unabhängige Änderungen kombinieren. Ein Lernstand
  // mit Zählern und die zugehörigen Lesezeichen gehören immer zusammen.
  function kombinieren(alt,hier,dort){
    const name=hier.name===alt.name?dort.name:hier.name;
    if(dort.name!==alt.name&&name!==dort.name)return null;
    const werte={};
    const namen=[...new Set([alt,hier,dort].flatMap(s=>Object.keys(s.werte)))].sort();
    const getrennt=new Set([kurs+'.stimme',kurs+'.unterricht',kurs+'.woche',kurs+'.stunde']);
    let vonHier=false,vonDort=false;
    for(const k of namen){
      const a=alt.werte[k],h=hier.werte[k],d=dort.werte[k];
      if(k===katalog||kurse?.erlaubt(k)){
        let wert=h===a?d:h;
        if(h!==d&&h!==a&&d!==a){
          wert=k===katalog?FokusKatalog.mischen(a,h,d):kurse.mischen(k,a,h,d);
          if(wert===null)return null;
        }
        if(wert!==undefined)werte[k]=wert;
        continue;
      }
      if(bestwert.test(k)){
        if(h||d)werte[k]=String(Math.max(Number(h)||0,Number(d)||0));
        continue;
      }
      if(h!==a&&d!==a&&h!==d)return null;
      if(!getrennt.has(k)&&h!==d){
        vonHier||=h!==a;vonDort||=d!==a;
        if(vonHier&&vonDort)return null;
      }
      const wert=h!==a?h:d;
      if(wert!==undefined)werte[k]=wert;
    }
    return {name,werte};
  }
  async function sync(nurSenden=false,erzwungen=false){
    if(!aktiv||gestoppt||konflikt||neuLaden)return;
    const d=lesen();
    if(!d){aktiv=false;status('getrennt');return}
    erster=0;
    let hier=stand(d);
    if(nurSenden&&gleich(hier,d.basis)){status('sicher','',d);return}
    if(!navigator.onLine){status('offen',offline);return}
    if(!gleich(hier,d.basis)){
      status('offen');
      try{
        const neu=await senden(d,hier);
        if(!gleichesProfil(d))return;
        speichern(neu);
        if(!gleich(stand(neu),hier))merken();
        return;
      }catch(e){if(e.status!==409)throw e}
    }else if(erzwungen)status('pruefen');
    const dort=await holen(d.seed);
    if(!gleichesProfil(d))return;
    hier=stand(d);
    if(dort.version<d.version){status('offen','Der Speicher wird aktualisiert.');planenLesen();return}
    if(dort.tag===d.tag){
      if(gleich(d.basis,hier))status('sicher','',d);else merken();
      return;
    }
    if(gleich(hier,dort.basis)){speichern(dort);return}
    const zusammen=dort.version===d.version?null:kombinieren(d.basis,hier,dort.basis);
    if(!zusammen){auswahl(hier,dort);return}
    // Bei reinen Änderungen der Bibliothek bleiben Suchwort, Ton und Ansicht erhalten.
    const nurListe=hier.name===zusammen.name&&[...new Set([...Object.keys(hier.werte),...Object.keys(zusammen.werte)])]
      .every(k=>k===katalog||hier.werte[k]===zusammen.werte[k]);
    const listeOffen=()=>!document.hidden&&Schueler.lesen().id===profil&&document.querySelector('#fBlatt[open] #fkListe');
    if(!gleich(zusammen,hier)&&!erzwungen&&!bereit()&&!(nurListe&&listeOffen())){
      status('offen','Neuer Stand verfügbar. Daniel wartet auf eine Pause.');
      planenLesen();return;
    }
    let neu=dort;
    if(!gleich(zusammen,dort.basis))neu=await senden(dort,zusammen);
    if(!gleichesProfil(d)||!gleich(stand(d),hier)){planenLesen();return}
    if(gleich(zusammen,hier)){speichern(neu);return}
    // Während der Übertragung kann der Schüler schon die nächste Aufgabe geöffnet haben.
    if(!erzwungen&&!bereit()&&!(nurListe&&listeOffen())){planenLesen();return}
    uebernehmen(profil,neu);
    if(nurListe){
      status('sicher','',neu);
      listeOffen()?.dispatchEvent?.(new Event('lernstand'));
    }else wechseln(false);
  }
  function planenLesen(){
    clearTimeout(timer);
    if(!document.hidden)timer=setTimeout(()=>automatisch(),5000);
  }
  function problem(e){
    if(!aktiv||gestoppt)return;
    if(e.status===404){
      status('fehler','Online-Kopie nicht gefunden. Dein Stand bleibt lokal. Prüfe die Verbindung oder trenne dieses Gerät.');
      return;
    }
    status('offen',e.status===413?e.message:offline);
    if(!document.hidden&&navigator.onLine)planenLesen();
  }
  function automatisch(nurSenden=false){
    if(gestoppt||!aktiv||konflikt||neuLaden||(!nurSenden&&beschaeftigt))return;
    beschaeftigt=true;
    exklusiv(()=>sync(nurSenden)).catch(problem).finally(()=>{beschaeftigt=false});
  }
  function abbrechen(){
    const alt=einladung;
    einladung=null;
    if(!alt)return;
    clearInterval(alt.timer);
    return api('cancel',alt.key);
  }
  async function einladen(){
    if(lesen()?.seed.length===128)fehler('Melde dich auf deinem anderen Gerät ebenfalls mit Google an.');
    if(!navigator.onLine)fehler('Für die erste Verbindung brauchst du Internet.');
    try{localStorage.setItem(ort+'.probe','1');localStorage.removeItem(ort+'.probe')}catch{fehler(platz)}
    const d=lesen();
    if(!d){
      const basis=stand(null),neu=await senden(null,basis);
      if(gestoppt||lesen())fehler('Das Profil wurde inzwischen geändert. Öffne es erneut.');
      speichern(neu);
      if(!gleich(stand(neu),basis))merken();
    }else{
      await sync(false,true);
      if(konflikt||neuLaden)fehler('Bitte prüfe den aktuellen Stand.');
    }
    const zeichen='ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
    const code=Array.from(zufall(16),n=>zeichen[n%32]).join('');
    const s=await schluessel(code,'einladung'),bis=Date.now()+ablauf;
    const data=await verpacken(s,{seed:lesen().seed,bis},'einladung');
    await api('invite',s.key,{data});
    const link=new URL(location.pathname,location.origin);
    link.searchParams.set('daniel','geraete');
    link.hash='dg='+code;
    // Nach erfolgreicher Übernahme entfernt das zweite Gerät die Einladung.
    const aktuell=einladung={key:s.key};
    aktuell.timer=setInterval(async()=>{
      if(Date.now()>=bis){clearInterval(aktuell.timer);return}
      if(document.hidden||!navigator.onLine)return;
      try{await api('join',s.key)}catch(e){
        if(e.status===404&&einladung===aktuell){
          clearInterval(aktuell.timer);einladung=null;ui.verbunden();
        }
      }
    },6000);
    return {code,link:String(link),ablauf:bis};
  }
  async function verbinden(code){
    if(!/^[A-HJ-NP-Z2-9]{16}$/.test(code)||aktiv)fehler('Bitte prüfe den Code und dein Profil.');
    const s=await schluessel(code,'einladung'),antwort=await api('join',s.key);
    const {seed,bis}=await auspacken(s,antwort.data,'einladung');
    if(!istId(seed)||seed.length!==64||!Number.isSafeInteger(bis)||bis<Date.now())fehler('Dieser Code ist abgelaufen.');
    const daten=await holen(seed);
    await oeffneStand(daten);
    await api('cancel',s.key).catch(()=>{});
    wechseln();
  }
  // Nach einer Abmeldung bleibt kein Zugang zurück. Ein Fingerabdruck des
  // letzten synchronisierten Stands schützt anschliessende lokale Änderungen.
  function abgemeldet(id){
    try{return JSON.parse(localStorage.getItem(ziel(id)+bindung+'.abgemeldet'))}catch{return null}
  }
  async function abdruck(name,daten){
    const bytes=encoder.encode(JSON.stringify([name,daten]));
    return hex(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)));
  }
  async function oeffneStand(daten,neu=false){
    const {seed}=daten;
    const ids=[...Schueler.lesen().namen.keys()];
    // Beim erneuten Scannen den vorhandenen Stand zuerst normal abgleichen.
    const bekannt=ids.find(id=>lesen(ziel(id)+bindung)?.seed===seed);
    if(bekannt){
      const p=Schueler.lesen();
      localStorage.setItem(personen,JSON.stringify({id:bekannt,personen:[...p.namen].map(([id,name])=>({id,name}))}));
    }else{
      if(seed.length===128&&!neu){
        for(const id of ids){
          const merk=abgemeldet(id),von=ziel(id);
          if(merk?.konto!==seed.slice(0,64)||!merk.stand||lesen(von+bindung))continue;
          const name=Schueler.lesen().namen.get(id),hier=werte(von);
          if(await abdruck(name,hier)===merk.stand&&!lesen(von+bindung)&&
             Schueler.lesen().namen.get(id)===name&&gleich(werte(von),hier)){
            uebernehmen(id,daten,true);gestoppt=true;return;
          }
        }
      }
      const leer=!neu&&!abgemeldet(profil)&&profil==='ich'&&Schueler.erstes&&!Object.keys(werte('')).length&&!lesen();
      uebernehmen(leer?'ich':hex(zufall(12)),daten,true);
    }
    gestoppt=true;
  }
  async function anmelden({seed,neu}){
    if(!istId(seed)||seed.length!==128||typeof neu!=='boolean')fehler('Google-Anmeldung konnte nicht bestätigt werden.');
    const alt=lesen();
    if(alt?.seed.length===128)fehler('Du bist schon mit Google angemeldet.');
    if(alt){
      await sync(false,true);
      if(neuLaden||konflikt)fehler('Bitte prüfe den aktuellen Stand.');
    }
    if(Schueler.lesen().id!==profil)fehler('Das aktive Profil hat sich inzwischen geändert.');
    if(neu){
      // Der erste Anmeldevorgang übernimmt nur die aktive Person. Bestehende
      // Codeverbindungen behalten ihren bisherigen Schlüssel auf anderen Geräten.
      const merk=abgemeldet(profil);
      const anderesKonto=merk&&merk.konto!==seed.slice(0,64);
      const hier=anderesKonto?{name:'Mein Profil',werte:{}}:stand(alt);
      const paket=await vorbereiten(null,hier,seed);
      try{
        const konto=await abschicken(paket);
        if(lesen()?.seed!==alt?.seed||Schueler.lesen().id!==profil)fehler('Das aktive Profil hat sich inzwischen geändert.');
        if(anderesKonto)await oeffneStand(konto,true);else speichern(konto);
        wechseln();return;
      }catch(e){if(e.status!==409)throw e}
    }
    // Ein schon vorhandenes Konto hat Vorrang. Andere lokale Lernstände
    // bleiben als eigene Profile erhalten, auch wenn der Name gleich ist.
    const daten=await holen(seed);
    await oeffneStand(daten);
    wechseln();
  }
  async function waehlen(wahl){
    if(!konflikt)return;
    const d=lesen(),dort=await holen(d.seed);
    if(!gleichesProfil(d))return;
    const hier=stand(d);
    if(dort.tag!==konflikt.tag){
      auswahl(hier,dort);
      fehler('Der Stand hat sich erneut geändert. Prüfe die Auswahl.');
    }
    if(wahl==='dort'){
      uebernehmen(profil,dort);
      wechseln();
    }else{
      const neu=await senden(dort,hier);
      if(gleichesProfil(d)){
        konflikt=null;speichern(neu);
        if(!gleich(stand(neu),hier))merken();
      }
    }
  }
  async function trennen(){
    clearTimeout(timer);
    const d=lesen();
    if(d?.seed.length===128){
      const merk={konto:d.seed.slice(0,64)};
      try{
        if(gleich(stand(d),d.basis)){
          merk.stand=await abdruck(Schueler.lesen().namen.get(profil),d.basis.werte);
        }
      }catch{}
      if(!gleichesProfil(d))return;
      localStorage.removeItem(ort);
      try{localStorage.setItem(ort+'.abgemeldet',JSON.stringify(merk))}catch{}
      googleBereit=true;
    }else localStorage.removeItem(ort);
    bereitZumSenden=null;aenderung++;
    aktiv=false;konflikt=null;status('getrennt','Dein Stand bleibt auf diesem Gerät.');
  }
  async function loeschen(){
    const d=lesen();
    const s=await schluessel(d.seed,'profil');
    const version=konflikt||d;
    try{await api('delete',s.key,{version:version.version,previous:version.tag})}
    catch(e){if(e.status!==404)throw e}
    if(gleichesProfil(d))await trennen();
  }
  function alleTrennen(){
    gestoppt=true;
    clearTimeout(timer);
    if(einladung)abbrechen().catch(()=>{});
    for(const id of Schueler.lesen().namen.keys()){
      localStorage.removeItem(ziel(id)+bindung);
      localStorage.removeItem(ziel(id)+bindung+'.abgemeldet');
    }
  }

  let googleBereit=false;
  const anmeldung=window.DanielGoogle?.(daten=>exklusiv(()=>anmelden(daten)));
  ui=DanielGeraete({
    google:anmeldung?.zeigen,googleZu:anmeldung?.zu,
    einladen:()=>exklusiv(einladen),abbrechen,verbinden:code=>exklusiv(()=>verbinden(code)),
    jetzt:()=>exklusiv(()=>sync(false,true)),waehlen:w=>exklusiv(()=>waehlen(w)),
    trennen:()=>exklusiv(trennen),loeschen:()=>exklusiv(loeschen)
  });
  window.DanielAbgleich=Object.freeze({merken,alleTrennen});
  try{
    aktiv=!!lesen();
    if(aktiv){
      status('pruefen');
      if(!location.search&&(!location.hash||location.hash==='#daniel'))window.FokusUnterricht?.fortfahren();
    }
  }catch{status('fehler',platz)}
  const q=new URLSearchParams(location.search);
  const googleLink=q.get('daniel')==='google';
  if(googleLink&&aktiv&&lesen()?.seed.length===128)wechseln();
  else if(verbindenCode||googleLink||q.get('daniel')==='geraete')ui.oeffnen(verbindenCode,googleLink);
  const profilKarte=document.getElementById('lernprofil');
  async function googleAnbieten(){
    const taste=document.getElementById('profilGoogle');
    if(!taste||!anmeldung)return;
    try{
      if(lesen()?.seed.length===128){taste.hidden=true;return}
      if(!googleBereit)googleBereit=await anmeldung.verfuegbar();
      taste.hidden=!googleBereit;
      taste.onclick=()=>ui.oeffnen('',true);
    }catch{taste.hidden=true}
  }
  if(profilKarte.open)googleAnbieten();
  new MutationObserver(()=>{if(profilKarte.open)googleAnbieten()}).observe(profilKarte,{attributes:true,attributeFilter:['open']});
  function beimStart(){
    if(!document.hidden&&aktiv&&!gestoppt&&!neuLaden)automatisch();
  }
  function verlassen(){
    if(!aktiv||gestoppt||neuLaden||konflikt)return;
    clearTimeout(timer);
    try{
      const d=lesen(),paket=bereitZumSenden;
      if(d&&navigator.onLine&&passt(paket,d,stand(d))){
        abschicken(paket).then(neu=>{if(gleichesProfil(d))speichern(neu)}).catch(()=>planenLesen());
        return;
      }
    }catch{}
    automatisch(true);
  }
  window.addEventListener('online',beimStart);
  window.addEventListener('focus',beimStart);
  window.addEventListener('pageshow',beimStart);
  window.addEventListener('pagehide',verlassen);
  window.addEventListener('offline',()=>{if(aktiv&&!konflikt)status('offen',offline)});
  document.addEventListener('visibilitychange',()=>document.hidden?verlassen():beimStart());
  document.addEventListener('close',e=>{
    if(aktiv&&e.target.id==='dgDialog')beimStart();
  },true);
  window.addEventListener('storage',e=>{
    if(e.key===ort||!e.key){
      try{
        aktiv=!!lesen();
        if(!aktiv){konflikt=null;status('getrennt')}
        else if(bereit()&&!document.querySelector('dialog[open]'))wechseln(false);
      }catch{status('fehler',platz)}
    }
  });
  // Die älteren Studio-Spieler schreiben direkt in den lokalen Speicher.
  // Nur bei aktiver Verbindung ihre eigenen Lernfelder beobachten. Keine
  // laufenden Aufnahmen, Eingaben oder fremden Profile auslesen.
  function kursspur(){
    const spur=[];
    for(const k of Object.keys(localStorage).sort()){
      if(k.startsWith(prefix)&&kurse?.erlaubt(k.slice(prefix.length)))spur.push(k,localStorage.getItem(k));
    }
    return spur;
  }
  let spur;
  function kurswechsel(){
    if(!aktiv||gestoppt||neuLaden||konflikt||document.hidden||!kurse)return;
    try{
      const aktuell=kursspur(),alt=spur;
      spur=aktuell;
      if(!alt||alt.length!==aktuell.length||alt.some((v,i)=>v!==aktuell[i])){
        const d=lesen();
        if(d&&!gleich(d.basis,stand(d)))merken();
      }
    }catch{status('fehler',platz)}
  }
  setInterval(kurswechsel,1500);
  setInterval(beimStart,20000);
  beimStart();
})();
