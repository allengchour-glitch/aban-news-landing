/* Zwei aufeinanderfolgende Einsätze aus dem aktuellen Stück. Der Schüler
   behält das Originalintervall und bekommt nach jedem Vorbild Zeit zum Antworten. */
window.Wechseltraining=(()=>{
  'use strict';
  function plan(a,b){
    const abstand=b.zeit-a.zeit;
    if(!Number.isFinite(abstand)||abstand<=0)return null;
    const noten=[],klicks=[],phasen=[];
    let t=0;
    for(const tempo of [.5,.75,1]){
      const weg=abstand/tempo;
      const dauer=weg+Math.min(1.4,Math.max(.86,weg));
      for(const dran of [false,true]){
        const start=t+.55;
        phasen.push({t,start,tempo,dran,weg});
        if(dran)klicks.push(start,start+weg);
        else noten.push(Spieltechnik.klang(a.k,start,start+weg,tempo),
          Spieltechnik.klang(b.k,start+weg,start+dauer-.09,tempo));
        t=start+dauer;
      }
    }
    return {noten,klicks,phasen,dauer:t};
  }
  function neu(box,{vorher,zeichnen,wechsel,beendet}){
    box.classList.add('weTraining');
    box.innerHTML=`
      <button type="button" class="weStart" data-we="start"><span>Wechsel üben</span><b></b></button>
      <div class="weLek" hidden>
        <div class="weReihe">
          <button type="button" data-we="vor" aria-label="Voriger Wechsel">‹</button>
          <div class="wePaar"><b></b><span>→</span><b></b></div>
          <button type="button" data-we="nach" aria-label="Nächster Wechsel">›</button>
          <button type="button" data-we="zu" aria-label="Wechseltraining beenden">×</button>
        </div>
        <div class="wePhase" role="status"></div>
        <div class="weBalken"><i></i></div>
        <div class="weWeg">
          <input type="range" min="0" max="1000" step="1" aria-label="Bewegung zum zweiten Anschlag in Zeitlupe">
          <div>
            <button type="button" data-we="bereit">Ansatz</button>
            <button type="button" data-we="kontakt">Kontakt</button>
            <button type="button" data-we="danach">Ausklang</button>
          </div>
        </div>
        <p class="weRat"></p>
        <div class="weReihe">
          <button type="button" data-we="los">Drei Runden</button>
          <button type="button" data-we="tipp">Tipp anhören</button>
        </div>
      </div>`;
    const $=s=>box.querySelector(s),taste=s=>$('[data-we="'+s+'"]');
    const karte=$('.weLek'),start=taste('start'),paar=$('.wePaar'),phase=$('.wePhase'),rat=$('.weRat'),strich=$('.weBalken i');
    const titel=n=>(n.k.art==='griff'&&n.k.auf!=null?(n.k.auf?'↑ ':'↓ '):'')+n.k.name;
    const weg=$('.weWeg input');
    let noten=[],index=0,id=null,bild=0;
    function setzen(folge,i){
      noten=folge;
      box.hidden=folge.length<2;
      if(box.hidden)return;
      index=i==null?Spieltechnik.vorschlag(noten):Math.max(0,Math.min(noten.length-2,i));
      start.lastElementChild.textContent=titel(noten[index])+' → '+titel(noten[index+1]);
    }
    function halt(){
      cancelAnimationFrame(bild);
      if(id)Sound.stop();
      id=null;
      taste('los').textContent='Drei Runden';
    }
    function zu(){
      if(karte.hidden)return;
      halt();karte.hidden=true;start.hidden=false;
      window.DanielCoach?.ruhe();
    }
    function oeffnen(){
      if(!karte.hidden||box.hidden)return;
      vorher();
      start.hidden=true;karte.hidden=false;
      requestAnimationFrame(()=>{if(!karte.hidden)box.scrollIntoView({block:'nearest'})});
    }
    function vorbereiten(){
      const a=noten[index],b=noten[index+1];
      taste('vor').disabled=index===0;taste('nach').disabled=index===noten.length-2;
      paar.firstElementChild.textContent=titel(a);
      paar.lastElementChild.textContent=titel(b);
      rat.textContent=Spieltechnik.tipp(a.k,b.k);
      phase.textContent='Bereit · 50 % → 75 % → 100 %';
      strich.style.transform='scaleX(0)';
      paar.dataset.ton='0';
      wechsel?.(a);
    }
    // Die kurze Bewegung um den zweiten Einsatz lässt sich bildweise
    // verfolgen. Der Kontakt liegt auch bei sehr kurzen Abständen in der Mitte.
    function bildzeit(delta,intervall){
      const v=Math.round(500+500*delta/(delta<0?Math.min(.33,intervall):.22));
      weg.value=Math.min(1000,Math.max(0,v));
      weg.setAttribute('aria-valuetext',abstandText(versatz(intervall)));
    }
    function versatz(intervall){
      const x=Number(weg.value)/500-1;
      return x*(x<0?Math.min(.33,intervall):.22);
    }
    function abstandText(delta){
      if(!delta)return 'Kontakt';
      return Math.round(Math.abs(delta)*1000)+' ms '+(delta<0?'vor':'nach')+' dem Anschlag';
    }
    function standbild(wert){
      if(karte.hidden)return;
      if(id)halt();
      window.DanielCoach?.ruhe();
      if(wert!=null)weg.value=wert;
      const a=noten[index],b=noten[index+1],intervall=b.zeit-a.zeit;
      const delta=versatz(intervall);
      const label=abstandText(delta);
      weg.setAttribute('aria-valuetext',label);
      phase.textContent='Standbild · '+label;
      strich.style.transform='scaleX('+(Number(weg.value)/1000)+')';
      const schritt=delta<0?'0':'1';
      if(paar.dataset.ton!==schritt){
        paar.dataset.ton=schritt;
        wechsel?.(delta<0?a:b);
      }
      if(delta<0)zeichnen(a.k,0,intervall+delta,{danach:b.k,wechsel:intervall});
      else zeichnen(b.k,intervall,intervall+delta,{vorher:a.k});
    }
    weg.oninput=()=>standbild();
    taste('bereit').onclick=()=>standbild(0);
    taste('kontakt').onclick=()=>standbild(500);
    taste('danach').onclick=()=>standbild(1000);
    async function spielen(){
      if(id){halt();phase.textContent='Gestoppt';return}
      if(box.hidden||noten.length<2)return;
      oeffnen();
      window.DanielCoach?.ruhe();
      vorbereiten();
      const a=noten[index],b=noten[index+1],ablauf=plan(a,b);
      if(!ablauf){phase.textContent='Diese Einsätze liegen übereinander.';return}
      const test=id={};
      taste('los').textContent='Stopp';
      try{
        const beginn=await Sound.vorspiel(ablauf.noten,ablauf.klicks);
        if(id!==test)return;
        if(beginn==null){halt();return}
        let p=-1,schritt=-1;
        function weiter(){
          if(id!==test)return;
          if(document.hidden||box.closest('[hidden]')||!box.isConnected){zu();return}
          const zeit=Math.max(0,Sound.audible()-beginn);
          if(zeit>=ablauf.dauer){
            halt();phase.textContent='Drei Runden vorbei · Jetzt im Stück probieren';
            strich.style.transform='scaleX(1)';return;
          }
          while(ablauf.phasen[p+1]?.t<=zeit)p++;
          const {start,dran,tempo,weg}=ablauf.phasen[p];
          const t=(zeit-start)*tempo,intervall=weg*tempo;
          const zweite=zeit>=start+weg;
          bildzeit(t-intervall,intervall);
          const aktuell=2*p+Number(zweite);
          if(schritt!==aktuell){
            schritt=aktuell;
            paar.dataset.ton=zweite?'1':'0';
            phase.textContent=(dran?'Du spielst zum Klick':'Daniel spielt vor')+' · '+tempo*100+' %';
            if(aktuell)wechsel?.(zweite?b:a);
          }
          strich.style.transform='scaleX('+zeit/ablauf.dauer+')';
          if(zweite)zeichnen(b.k,intervall,t,{vorher:a.k});
          else zeichnen(a.k,0,t,{vorher:p>0?b.k:null,danach:b.k,wechsel:intervall});
          bild=requestAnimationFrame(weiter);
        }
        weiter();
      }catch(_){if(id===test){halt();phase.textContent='Ton nicht verfügbar. Tippe auf „Drei Runden“.'}}
    }
    function verschieben(d){
      halt();setzen(noten,index+d);spielen();
    }
    start.onclick=taste('los').onclick=spielen;
    taste('vor').onclick=()=>verschieben(-1);
    taste('nach').onclick=()=>verschieben(1);
    taste('zu').onclick=()=>{zu();beendet?.()};
    taste('tipp').onclick=()=>{
      halt();phase.textContent='Daniel erklärt den Wechsel';
      const a=noten[index].k,b=noten[index+1].k;
      const tipp=Spieltechnik.ansage(a,b);
      rat.textContent=tipp;
      window.DanielCoach?.sage(tipp);
    };
    return {setzen,zu,get offen(){return !karte.hidden}};
  }
  return Object.freeze({plan,neu});
})();
