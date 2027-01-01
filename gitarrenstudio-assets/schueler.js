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
  function zeigen(){
    if(wahl)wahl.textContent=namen.get(id);
    $('profilListe').replaceChildren(...[...namen].map(([k,name])=>{
      const b=document.createElement('button');
      b.type='button';b.textContent=name;
      b.setAttribute('aria-pressed',String(k===id));
      b.onclick=()=>{if(k===id)dialog.close();else speichern(k)};
      return b;
    }));
  }
  function speichern(k,name){
    const aktuell=lesen().namen;
    if(name)aktuell.set(k,name);
    const personen=[...aktuell].map(([id,name])=>({id,name}));
    try{localStorage.setItem(speicher,JSON.stringify({id:k,personen}))}
    catch(_){status.textContent='Der Browser lässt das Speichern gerade nicht zu.';return}
    if(k!==id){
      window.Sound?.stop();
      // Beim Profilwechsel denselben Einstieg behalten. Geteilte Texte und
      // fremde Songlinks gehören nicht in das nächste Profil.
      if(!window.FokusPortabel){
        const ziel=document.documentElement.classList.contains('fokusAn')?'#daniel':'#gitarre';
        history.replaceState(null,'',location.pathname+ziel);
      }
      location.reload();
      return;
    }
    if(name)namen.set(k,name);
    zeigen();dialog.close();
  }
  function eingabe(neu){
    $('profilForm').hidden=false;
    $('profilForm').dataset.modus=neu?'neu':'name';
    $('profilLabel').textContent=neu?'Neuer Vorname oder Spitzname':'Profil umbenennen';
    status.textContent='';
    edit.value=neu?'':namen.get(id);
    edit.focus();edit.select();
  }
  zeigen();
  function oeffnen(neu=false){
    $('profilForm').hidden=true;
    status.textContent='';
    dialog.showModal();
    if(neu)eingabe(true);
  }
  if(wahl)wahl.onclick=()=>oeffnen();
  $('profilZu').onclick=()=>dialog.close();
  $('profilNeu').onclick=()=>eingabe(true);
  $('profilUmbenennen').onclick=()=>eingabe(false);
  $('profilForm').onsubmit=e=>{
    e.preventDefault();
    const neu=e.target.dataset.modus==='neu',name=edit.value.trim();
    if(!name){status.textContent='Bitte einen kurzen Namen wählen.';return}
    if([...lesen().namen].some(([k,n])=>(neu||k!==id)&&n.toLowerCase()===name.toLowerCase())){
      status.textContent='Diesen Namen gibt es schon.';return
    }
    const nr=neu?Array.from(crypto.getRandomValues(new Uint8Array(8)),n=>n.toString(16).padStart(2,'0')).join(''):id;
    speichern(nr,name);
  };
  return Object.freeze({key,oeffnen,get name(){return namen.get(id)},
    get erstes(){return namen.size===1&&namen.get(id)==='Mein Profil'}});
})();
