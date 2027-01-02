/* Ein Profil pro Lernverlauf. Die bisherige Person behält alle alten Schlüssel.
   Die aktive Kennung bleibt bis zum Neuladen für dieses Fenster konstant. */
window.Schueler=(()=>{
  'use strict';
  const speicher='aban.lernprofile.v1';
  const $=id=>document.getElementById(id);
  function lesen(){
    let daten;
    try{daten=JSON.parse(localStorage.getItem(speicher))}catch(_){}
    const namen=new Map([['ich','Mein Profil']]);
    if(Array.isArray(daten?.personen))for(const p of daten.personen){
      if(typeof p?.id==='string' && /^(ich|[a-z0-9]{8,32})$/.test(p.id) &&
        typeof p.name==='string' && p.name.trim())namen.set(p.id,p.name.trim().slice(0,25));
    }
    return {namen,id:namen.has(daten?.id)?daten.id:'ich'};
  }
  const {namen,id}=lesen();
  const key=name=>id==='ich'?name:'profil.'+id+'.'+name;
  const wahl=$('werLernt'),dialog=$('lernprofil'),edit=$('profilName'),status=$('profilStatus');
  const form=$('profilForm'),uebersicht=$('profilUebersicht');
  const normal=name=>name.trim().normalize('NFC').toLocaleLowerCase('de');
  const kuerzel=name=>Array.from(name)[0].toLocaleUpperCase('de');
  const ohneName=()=>id==='ich'&&namen.get(id)==='Mein Profil';
  // Wochenziel und eigene Häkchen sind unabhängig von Daniels Messungen.
  function uebungswoche(feld,tage){
    const ort=key('aban.daniel.einzel.v1.woche');
    const gemessen=new Set(Array.isArray(tage)?tage:[]);
    const datum=d=>[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
    let alt;
    try{alt=JSON.parse(localStorage.getItem(ort))}catch{}
    let ziel=Number.isInteger(alt?.ziel)&&alt.ziel>0&&alt.ziel<=7?alt.ziel:0;
    const manuell=new Set(Array.isArray(alt?.manuell)?alt.manuell.slice(-366).filter(s=>
      typeof s==='string'&&/^\d{4}-\d\d-\d\d$/.test(s)&&datum(new Date(s+'T12:00'))===s):[]);
    feld.innerHTML=`
      <div class="pwZeile">
        <strong>Diese Woche</strong>
        <select id="profilZiel" aria-label="Übungstage pro Woche"><option value="0">Ohne Ziel</option></select>
      </div>
      <ul id="profilTage" aria-label="Übungstage von Montag bis Sonntag"></ul>
      <div class="pwZeile">
        <span id="profilSumme" role="status"></span>
        <button type="button" id="profilHeute" aria-pressed="false">Heute geübt</button>
        <span id="profilGemessen" hidden>Heute gemessen</span>
      </div>
      <small id="profilLegende"></small>
      <small id="profilSpeicher" role="status" hidden>Dieser Browser konnte die Änderung nicht speichern.</small>`;
    const auswahl=feld.querySelector('#profilZiel'),heute=feld.querySelector('#profilHeute');
    const liste=feld.querySelector('#profilTage'),summe=feld.querySelector('#profilSumme');
    const warnung=feld.querySelector('#profilSpeicher');
    for(let n=1;n<=7;n++)auswahl.add(new Option('Ziel · '+n+(n===1?' Tag':' Tage'),String(n)));
    function anzeigen(){
      // Lokale Kalendertage statt 24-Stunden-Abstände über die Zeitumstellung.
      const jetzt=new Date(),tag=datum(jetzt),index=(jetzt.getDay()+6)%7;
      let automatisch=0,eigen=0;
      auswahl.value=String(ziel);
      liste.replaceChildren();
      for(let i=0;i<7;i++){
        const d=new Date(jetzt.getFullYear(),jetzt.getMonth(),jetzt.getDate()+i-index,12);
        const s=datum(d),eintrag=document.createElement('li');
        const messung=i<=index&&gemessen.has(s),selbst=i<=index&&!messung&&manuell.has(s);
        if(messung)automatisch++;
        if(selbst)eigen++;
        if(i===index)eintrag.setAttribute('aria-current','date');
        eintrag.className=messung?'pwMessung':selbst?'pwSelbst':'';
        eintrag.textContent=['Mo','Di','Mi','Do','Fr','Sa','So'][i];
        const kreis=document.createElement('span');
        kreis.textContent=messung?'✓':selbst?'●':d.getDate();
        eintrag.append(kreis);
        eintrag.title=d.toLocaleDateString('de-CH',{weekday:'long',day:'numeric',month:'long'})+
          (messung?' · gemessen':selbst?' · selbst markiert':'');
        eintrag.setAttribute('aria-label',eintrag.title);
        liste.append(eintrag);
      }
      const anzahl=automatisch+eigen;
      summe.textContent=ziel&&anzahl<ziel?anzahl+' von '+ziel+(ziel===1?' Tag':' Tagen'):
        anzahl+(anzahl===1?' Übungstag':' Übungstage');
      if(ziel&&anzahl>=ziel){
        const lob=document.createElement('small');
        lob.textContent='Ziel erreicht';summe.append(lob);
      }
      heute.hidden=gemessen.has(tag);
      heute.setAttribute('aria-pressed',String(!heute.hidden&&manuell.has(tag)));
      feld.querySelector('#profilGemessen').hidden=!heute.hidden;
      feld.querySelector('#profilLegende').textContent=[automatisch&&(!heute.hidden||eigen)?'✓ Gemessen':'',eigen?'● Selbst markiert':''].filter(Boolean).join('     ');
    }
    function speichern(){
      try{
        localStorage.setItem(ort,JSON.stringify({ziel,manuell:[...manuell].sort().slice(-366)}));
        window.DanielAbgleich?.merken();
        warnung.hidden=true;
      }catch{warnung.hidden=false}
      anzeigen();
    }
    auswahl.onchange=()=>{ziel=Number(auswahl.value);speichern()};
    heute.onclick=()=>{
      const tag=datum(new Date());
      if(gemessen.has(tag)){anzeigen();return}
      if(manuell.has(tag))manuell.delete(tag);else manuell.add(tag);
      speichern();
    };
    anzeigen();
  }

  function uebungen(verlauf){
    const liste=$('profilVerlauf');
    liste.hidden=!verlauf.length;
    liste.open=false;
    $('profilStuecke').replaceChildren(...verlauf.map(e=>{
      const b=document.createElement('button'),titel=document.createElement('span'),ort=document.createElement('small');
      b.type='button';
      titel.textContent=e.titel;
      ort.textContent=e.info;
      b.append(titel,ort);
      b.onclick=()=>{dialog.close();e.waehlen()};
      return b;
    }));
  }
  function zeigen(){
    const aktiv=namen.get(id);
    if(wahl)wahl.textContent=aktiv;
    $('profilAktiv').textContent=aktiv;
    $('profilBild').textContent=ohneName()?'♪':kuerzel(aktiv);
    $('profilUmbenennen').textContent=ohneName()?'Name wählen':'Name ändern';
    const weitere=[...namen].filter(([k])=>k!==id);
    $('profilWechsel').hidden=!weitere.length;
    $('profilListe').hidden=!weitere.length;
    $('profilListe').replaceChildren(...weitere.map(([k,name])=>{
      const b=document.createElement('button');
      b.type='button';
      const bild=document.createElement('span');
      bild.textContent=kuerzel(name);bild.setAttribute('aria-hidden','true');
      const titel=document.createElement('bdi');titel.textContent=name;
      b.append(bild,titel);
      b.setAttribute('aria-label','Zu '+name+' wechseln');
      b.onclick=()=>speichern(k);
      return b;
    }));
  }
  function zurueck(){
    const neu=form.dataset.modus==='neu';
    form.hidden=true;uebersicht.hidden=false;edit.value='';
    $('profilTitel').textContent='Dein Profil';
    status.textContent='';edit.removeAttribute('aria-invalid');
    zeigen();
    if(dialog.open)$(neu?'profilNeu':'profilUmbenennen').focus({preventScroll:true});
    dialog.scrollTop=0;
  }
  function speichern(k,name){
    const aktuell=lesen().namen;
    if(name)aktuell.set(k,name);
    const personen=[...aktuell].map(([id,name])=>({id,name}));
    try{localStorage.setItem(speicher,JSON.stringify({id:k,personen}))}
    catch(_){status.textContent='Der Browser lässt das Speichern gerade nicht zu.';return}
    if(k!==id){
      window.Sound?.stop();
      // Ein neuer Schüler bekommt seinen eigenen Unterricht ohne fremde Songlinks.
      if(!window.FokusPortabel){
        const ziel=document.documentElement.classList.contains('fokusAn')?'#daniel':'#gitarre';
        history.replaceState(null,'',location.pathname+ziel);
      }
      location.reload();
      return;
    }
    namen.clear();aktuell.forEach((wert,nr)=>namen.set(nr,wert));
    zurueck();
    window.DanielAbgleich?.merken();
    status.textContent='Name gespeichert. Dein Lernstand bleibt erhalten.';
  }
  function eingabe(neu){
    uebersicht.hidden=true;form.hidden=false;
    form.dataset.modus=neu?'neu':'name';
    $('profilTitel').textContent=neu?'Weitere Person':'Dein Name';
    $('profilLabel').textContent=neu?'Name der Person':'So soll dein Profil heissen';
    $('profilHilfe').textContent=neu?'Diese Person startet mit eigenen Übungen und Einstellungen. Danach wechselt Daniel zum neuen Profil.':'Du behältst deine Übungen, deinen Lernstand und deine Einstellungen.';
    form.querySelector('[type=submit]').textContent=neu?'Erstellen & wechseln':'Speichern';
    status.textContent='';edit.removeAttribute('aria-invalid');
    edit.value=neu||ohneName()?'':namen.get(id);
    dialog.scrollTop=0;edit.focus();edit.select();
  }
  zeigen();
  function oeffnen(neu=false,stand=null){
    const aktuell=lesen().namen;
    aktuell.forEach((wert,nr)=>namen.set(nr,wert));
    zurueck();$('profilStudio').open=false;
    $('profilStand').hidden=!stand;
    if(stand)uebungswoche($('profilWoche'),stand.tage);
    else $('profilWoche').replaceChildren();
    uebungen(stand?.verlauf||[]);
    $('profilStelle').textContent=stand?.stelle||'';
    $('profilMessung').textContent=stand?.messung||'';
    $('profilWeiter').textContent=stand?.aktion||'Zurück zu Daniel';
    $('profilWeiter').onclick=()=>{dialog.close();stand?.weiter?.()};
    $('profilSicherung').hidden=!stand?.sichern;
    $('profilSicherung').onclick=()=>{dialog.close();stand?.sichern?.()};
    dialog.showModal();dialog.scrollTop=0;
    if(neu)eingabe(true);
  }
  if(wahl)wahl.onclick=()=>oeffnen();
  dialog.oncancel=e=>{if(!form.hidden){e.preventDefault();zurueck()}};
  $('profilZu').onclick=()=>dialog.close();
  $('profilNeu').onclick=()=>eingabe(true);
  $('profilUmbenennen').onclick=()=>eingabe(false);
  $('profilAbbruch').onclick=zurueck;
  edit.oninput=()=>{status.textContent='';edit.removeAttribute('aria-invalid')};
  form.onsubmit=e=>{
    e.preventDefault();
    const neu=form.dataset.modus==='neu',name=edit.value.trim();
    function fehler(t){status.textContent=t;edit.setAttribute('aria-invalid','true');edit.focus()}
    if(!name)return fehler('Bitte gib einen Namen ein.');
    if([...lesen().namen].some(([k,n])=>(neu||k!==id)&&normal(n)===normal(name))){
      return fehler('Diesen Namen gibt es schon. Wähle einen anderen oder wechsle das Profil.');
    }
    const nr=neu?Array.from(crypto.getRandomValues(new Uint8Array(8)),n=>n.toString(16).padStart(2,'0')).join(''):id;
    speichern(nr,name);
  };
  return Object.freeze({key,oeffnen,id,lesen,get name(){return namen.get(id)},
    get erstes(){return namen.size===1&&ohneName()},get unbenannt(){return ohneName()}});
})();
