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
  return Object.freeze({key,oeffnen,get name(){return namen.get(id)},
    get erstes(){return namen.size===1&&ohneName()},get unbenannt(){return ohneName()}});
})();
