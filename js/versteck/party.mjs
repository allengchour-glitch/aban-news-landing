// Nur die Spielleitung wertet aus. Eine Nachricht gilt nur für ihren Tisch und ihre Runde.
export function auswahl(pool,gespielt){
  const frei=pool.filter(k=>!gespielt.includes(k));
  for(let i=frei.length-1;i>0;i--){
    const j=Math.floor(Math.random()*(i+1));
    [frei[i],frei[j]]=[frei[j],frei[i]];
  }
  return frei.slice(0,3);
}
export function wertung(f,ids,von,sieg){
  const i=ids.indexOf(von);
  if(i<0||i%2||!ids[i+1]||![0,1,2].includes(sieg)||f.fertig.includes(von))return false;
  f.fertig.push(von);
  for(let j=0;j<2;j++){
    const p=f.rang.find(p=>p.id===ids[i+j]);
    if(!p)continue;
    const gewonnen=j+1===sieg;
    const zusatz=(f.extra===1&&sieg===0)||(f.extra===2&&gewonnen&&p.pech)||(f.extra===3&&gewonnen&&p.serie>0);
    const plus=(sieg===0?1:gewonnen?3:0)+Number(zusatz);
    const wert=plus*(f.bonus&&f.spiel.length===f.max?2:1);
    p.punkte+=wert;
    p.plus=wert;
    p.siege=(p.siege||0)+Number(gewonnen);
    if(gewonnen&&p.pech)p.comeback++;
    p.pech=!!sieg&&!gewonnen;
    p.serie=gewonnen?p.serie+1:0;
    p.rekord=Math.max(p.rekord,p.serie);
  }
  return true;
}
export function party({stand,ich,host,netz,start,stop,zeigen,verbinden,merker=()=>[],dialog,knopf,text,reihe,fenster}){
  const katalog=window.MixCatalog||[],pool=katalog.map(m=>m.s);
  const da=()=>stand().spieler.filter(p=>p.dabei);
  const titel=k=>katalog.find(m=>m.s===k)?.n||k;
  let zeit=0, zuletzt='',auto='',wahlEnde=0;
  const posten=m=>host()?lesen(ich(),m):netz()?.senden({party:m});
  const leiste=knopf("Party",()=>tafel());
  leiste.id="partywahl";leiste.hidden=true;document.body.append(leiste);
  function neu(max,bonus=false,chaos=false,pokal=false){
    if(!host()||stand().mix)return;
    stand().fest={max,bonus,chaos,pokal,spiel:[],rang:[],phase:"platz",stimmen:[],fertig:[],wahl:[],nr:Date.now()};
    auto='';aktuell();tafel();
  }
  function stimmen(){
    const f=stand().fest;
    f.phase="wahl";f.nr++;f.wahl=auswahl(pool,f.spiel);f.stimmen=[];f.rest=15;
    f.extra=f.chaos&&!(f.bonus&&f.spiel.length===f.max-1)?1+Math.floor(Math.random()*3):0;
    wahlEnde=Date.now()+15000;
    aktuell();
  }
  function zaehle(f,k){return f.stimmen.filter(v=>v.k===k&&da().some(p=>p.id===v.id)).length}
  function los(){
    const s=stand(),f=s.fest;
    if(f.phase!=="wahl"||da().length<2)return;
    const k=[...f.wahl].sort((a,b)=>zaehle(f,b)-zaehle(f,a))[0];
    const leute=da();
    // Der Host hält den ersten Tisch. Weitere Gäste wechseln ihre Plätze.
    leute.push(...leute.splice(1,f.spiel.length%(leute.length-1)));
    for(const p of f.rang)delete p.plus;
    f.phase="spiel";f.spiel.push(k);f.fertig=[];zeit=0;
    start(k,leute);
  }
  function lesen(von,m){
    const s=stand(),f=s.fest;
    if(!host()||!f||!m||m.nr!==f.nr||!da().some(p=>p.id===von))return;
    if([1,2,3,4].includes(m.emote)&&!s.mix){
      const p=f.rang.find(p=>p.id===von);
      if(p&&Date.now()-(p.wann||0)>1800){p.wann=Date.now();p.emote=m.emote}
      return;
    }
    if(f.phase==="wahl"&&f.wahl.includes(m.k)){
      f.stimmen=f.stimmen.filter(v=>v.id!==von);f.stimmen.push({id:von,k:m.k});
      if(f.stimmen.length===da().length)wahlEnde=Math.min(wahlEnde,Date.now()+2300);
    }else if(f.phase==="spiel"&&s.mix&&m.runde===s.mix.id&&wertung(f,s.mix.paar,von,m.sieg)){
      if(f.fertig.length>=s.mix.paar.filter(Boolean).length/2)zeit=Date.now()+2300;
    }
  }
  function ende(){
    const f=stand().fest;
    if(!host()||!f||f.phase!=="spiel")return;
    if(!f.fertig.length)f.spiel.pop();
    if(f.spiel.length>=f.max){f.phase="ende";f.nr++}
    else if(da().length<2){f.phase="platz";f.nr++}
    else stimmen();
    aktuell();
  }
  function tafel(){
    const s=stand(),f=s.fest;
    if(!f||s.mix)return;
    const teile=[],final=f.phase==="ende",wahl=f.phase==="wahl";
    const liste=[...f.rang].sort((a,b)=>b.punkte-a.punkte);
    if(f.extra&&wahl)teile.push(text(["","Remis bringt zwei Punkte","Comeback bringt einen Extrapunkt","Ein Extrapunkt für eine Siegesserie"][f.extra]));
    if(f.bonus&&f.spiel.length===f.max-1)teile.push(text("Goldfinale · doppelte Punkte"));
    if(wahl){
      const clock=text("");clock.id="partyzeit";teile.push(clock);
      for(const k of f.wahl){
        const mini=katalog.find(m=>m.s===k);
        if(!mini)continue;
        const b=knopf(mini.e+" "+mini.n+" · "+zaehle(f,k),()=>posten({nr:f.nr,k}),f.stimmen.some(v=>v.id===ich()&&v.k===k));
        b.dataset.wahl=k;const ziel=document.createElement("small");
        ziel.textContent=mini.d;b.append(ziel);teile.push(b);
      }
      if(host())teile.push(knopf("Jetzt starten",los));
    }else{
      if(final){
        const sieger=text("🏆 "+liste.filter(p=>p.punkte===liste[0].punkte).map(p=>p.name).join(" & "));
        if(f.pokal&&liste.some(p=>p.id===ich())){
          try{
            const profil=JSON.parse(localStorage.getItem("abanProfile"))?.aktiv||"gast";
            const key="arcadePokale1."+profil;
            const alt=JSON.parse(localStorage.getItem(key))||[];
            const meins=liste.find(p=>p.id===ich());
            if(!alt.some(a=>a.id===f.nr)){
              const erfolg={id:f.nr,um:Date.now(),punkte:meins.punkte,platz:1+liste.filter(p=>p.punkte>meins.punkte).length,max:f.max};
              localStorage.setItem(key,JSON.stringify([erfolg,...alt].slice(0,20)));
            }
          }catch{}
        }
        sieger.className="podium";teile.push(sieger);
        const regen=document.createElement("div");
        regen.className="konfetti";regen.setAttribute("aria-hidden","true");
        for(let i=0;i<36;i++){
          const k=document.createElement("i");
          k.style.cssText="left:"+i*2.8+"%;animation-delay:"+(i*13%23)/20+"s;background:hsl("+i*47+"deg 94% 68%)";
          regen.append(k);
        }
        teile.push(regen);
      }
      if(host()){
        const {feld,kopie,senden}=verbinden();
        feld.hidden=true;
        const b=knopf(final?"Revanche":"Abstimmen",()=>final?neu(f.max,f.bonus,f.chaos,f.pokal):stimmen(),true);
        b.disabled=da().length<2;
        teile.push(b,feld,senden?reihe(kopie,senden):kopie);
        if(!final)teile.push(knopf("Überraschungsregeln · "+(f.chaos?"An":"Aus"),()=>{f.chaos=!f.chaos;tafel()}));
        if(!final)teile.push(knopf("Goldfinale · "+(f.bonus?"An":"Aus"),()=>{f.bonus=!f.bonus;tafel()}));
        if(!final)teile.push(reihe(...[3,5,10].map(n=>knopf(n+" Runden",()=>neu(n,f.bonus,f.chaos,f.pokal),f.max===n))));
      }else teile.push(text("Die Spielleitung startet die nächste Abstimmung."));
    }
    if(!wahl)teile.push(...merker());
    const reaktionen=["👏","😂","🔥","❤️"];
    teile.push(reihe(...reaktionen.map((e,i)=>knopf(e,()=>posten({nr:f.nr,emote:i+1})))));
    teile.push(text("Sieg +3 · Remis +1 · "+da().length+" online"));
    for(const p of liste){
      const preis=final?(p.rekord>=2?" 🔥 Serie ×"+p.rekord:p.comeback?" ⚡ Comeback":p.siege?" 🎯 Volltreffer":p.pech?" 🍀 Pechvogel":""):"";
      const zeile=text((p.id===ich()?"Du":p.name)+" · "+p.punkte+" P."+(p.plus?" (+"+p.plus+")":"")+preis+(reaktionen[p.emote-1]||""));
      const farbe=["#44dcd0","#ff907d","#b599ff","#ffbd4e","#a8d868","#ff69ac"][p.farbe]||"#44dcd0";
      const figur=document.createElement("span");
      figur.innerHTML='<svg aria-hidden="true" viewBox="0 0 40 40"><circle cx="20" cy="20" r="19" fill="'+farbe+'"/><rect x="5" y="11" width="30" height="19" rx="9" fill="#132337"/><path d="M11 22q3-9 6 0m6 0q3-9 6 0" fill="none" stroke="white" stroke-width="2.5" stroke-linecap="round"/></svg>';
      zeile.prepend(figur);zeile.className="partyplatz";teile.push(zeile);
    }
    teile.push(knopf("Stadt erkunden",()=>dialog.close()));
    if(host())teile.push(knopf("Freies Spiel",()=>{delete s.fest;dialog.close();zeigen()}));
    fenster(final?"Siegerehrung":wahl?"Runde "+(f.spiel.length+1)+" von "+f.max:(f.pokal?"🏆 Turnier · ":"Party · ")+f.max+" Runden",...teile);
    auto=f.nr;zuletzt=signatur(f);
  }
  const signatur=f=>JSON.stringify([f.nr,f.bonus,f.chaos,f.stimmen,f.rang,da().map(p=>p.id)]);
  function aktuell(){
    const s=stand(),f=s?.fest;
    leiste.hidden=!f||!!s.mix;
    if(!f)return;
    if(host()){
      for(const p of da())if(!f.rang.some(q=>q.id===p.id))f.rang.push({id:p.id,name:p.name,farbe:p.farbe,punkte:0,serie:0,rekord:0,comeback:0});
      if(f.phase==="wahl"){
        f.rest=Math.max(0,Math.ceil((wahlEnde-Date.now())/1000));
        if(!f.rest&&da().length>1)return los();
      }
      if(f.phase==="spiel"&&zeit&&Date.now()>=zeit){zeit=0;stop();return}
    }
    if(s.mix){
      if(host()&&f.fertig.length&&!zeit&&s.mix.paar.every((v,i)=>!v||i%2||f.fertig.includes(v)))zeit=Date.now()+2300;
      return;
    }
    if(auto!==f.nr||dialog.open&&signatur(f)!==zuletzt)tafel();
    const uhr=document.getElementById("partyzeit");
    if(uhr)uhr.textContent=da().length<2?"Warte auf Mitspieler …":"Wählt euer Spiel · "+f.rest+" s";
    leiste.textContent=f.phase==="wahl"?"Wählen · "+f.rest+" s":"Party · "+f.spiel.length+"/"+f.max;
  }
  addEventListener("partyresultat",e=>{
    const {fest:f,mix:m}=stand();
    if(f&&m&&e.detail.key===m.key&&m.paar.indexOf(ich())%2===0)
      posten({nr:f.nr,runde:m.id,sieg:e.detail.sieg});
  });
  setInterval(aktuell,250);
  return {neu,lesen,ende,tafel};
}
