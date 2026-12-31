// Das erste Ergebnis je Minispiel zählt. Nur die Raumleitung führt die gemeinsame Wertung.
window.duoPokal=(s,lesen,sichern,name)=>{
  const box=document.getElementById("duoPokal");
  const stand=box.querySelector("summary"),info=box.querySelector("p"),los=box.querySelector("button");
  const gast=s.role!=="host",spiele=new Set(window.MixCatalog.map(g=>g.s));
  const tag=()=>Math.floor(Date.now()/86400000);
  const woche=t=>Math.floor((t+3)/7);
  let beendet=false,heute=tag();
  let liste=Array.isArray(lesen()?.pokal)?lesen().pokal:[];
  function malen(){
    const jetzt=woche(heute),bonus=["kopf","tempo","geschick"][((jetzt%3)+3)%3];
    liste=liste.filter(q=>q&&Number.isInteger(q.tag)&&woche(q.tag)===jetzt&&spiele.has(q.spiel)&&[0,1,2].includes(q.sieg)).slice(-35);
    const du= gast?2:1;
    const punkte=i=>liste.reduce((n,q)=>n+(q.sieg===0?1:q.sieg!==i?0:window.MixCatalog.find(g=>g.s===q.spiel)?.group===bonus?3:2),0);
    const treffer=liste.filter(q=>q.tag===heute).map(q=>q.spiel);
    const offen=[...spiele].filter(k=>!treffer.includes(k));
    stand.textContent=(treffer.length===5?"🏆 Tagesziel geschafft":"Tagesziel · "+treffer.length+"/5")+"  ·  "+punkte(du)+" zu "+punkte(3-du);
    info.textContent="Wochenpokal · Du gegen "+name()+". Schließt täglich fünf verschiedene Minispiele ab. Sieg 2, Unentschieden 1. "+({kopf:"Kopfspiele",tempo:"Tempospiele",geschick:"Geschicklichkeitsspiele"})[bonus]+" zählen bei Sieg 3.";
    los.hidden=treffer.length>=5;
    los.onclick=()=>window.KoopRaum.vorschlag(offen[Math.floor(Math.random()*offen.length)]);
    box.hidden=s.status!=="connected";
  }
  function abgleich(){
    if(beendet)return;
    heute=tag();malen();
    if(!gast&&s.status==="connected")s.send({type:"pokal1",liste,heute});
  }
  function ergebnis({detail:q}){
    if(gast||beendet||s.status!=="connected"||!spiele.has(q.spiel)||![0,1,2].includes(q.sieg))return;
    heute=tag();
    const heuteGespielt=liste.filter(v=>v.tag===heute);
    if(heuteGespielt.length>=5||heuteGespielt.some(v=>v.spiel===q.spiel))return;
    liste.push({spiel:q.spiel,sieg:q.sieg,tag:heute});
    abgleich();sichern(liste);
  }
  addEventListener("duoErgebnis",ergebnis);
  s.onMessage(m=>{
    if(beendet)return;
    if(m?.type==="hello"){abgleich();return}
    if(!gast||m?.type!=="pokal1"||!Array.isArray(m.liste)||m.liste.length>35||!Number.isSafeInteger(m.heute))return;
    heute=m.heute;
    liste=m.liste.map(q=>({spiel:q?.spiel,sieg:q?.sieg,tag:q?.tag}));
    malen();sichern(liste);
  });
  s.onStatus(abgleich);abgleich();
  return ()=>{beendet=true;box.hidden=true;box.open=false;removeEventListener("duoErgebnis",ergebnis)};
};
