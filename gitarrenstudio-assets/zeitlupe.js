/* Einzelschläge in Vierteltempo. Die Originalzeit 0 ist der Tonbeginn. */
window.Zeitlupe=(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const panel=$('detail'),stage=document.querySelector('.stage'),targets=$('targets');
  const replay=$('detailReplay'),range=$('detailSeek'),tip=$('detailTip'),picks=$('detailPicks');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const advice=$('detailSpeak'),zoom=$('detailZoom');
  // Das Ziel liegt in Gitarrenkoordinaten. Die Kamera bleibt beim Kontakt
  // stehen, während der Finger sich nähert und wieder entfernt.
  function zoomziel(view){
    if(zoom.getAttribute('aria-pressed')!=='true')return null;
    if(view==='lehrer')return [30,0,1.1];
    if(view==='rechts'&&akkord[symbol])return [13.5,-.6,1.1];
    const seite=view==='links'?links:rechts;
    const punkte=wahl&&view===lastView?seite.filter(p=>p.nr===wahl):seite;
    if(!punkte.length)return null;
    const mitte=[0,1,2].map(i=>punkte.reduce((v,p)=>v+p.ziel[i],0)/punkte.length);
    if(view==='links'){
      // Bei Leersaiten den Sattel am Rand lassen. Der erste Bund ist
      // eine bessere Orientierung als die Mechanik an der Kopfplatte.
      mitte[0]=Math.min(61.1,mitte[0]);
      mitte[1]-=.68;
    }else mitte[1]+=1.12;
    return mitte;
  }
  zoom.onclick=()=>{
    if(!active)return;
    const on=zoom.getAttribute('aria-pressed')!=='true';
    zoom.setAttribute('aria-pressed',String(on));
    if(!speaking)Handbild.wake();
  };
  let active=null,frame=0,version=0,playing=false,speaking=false,symbol='',limit=400,lastView;
  const label=$('treffer'),folge=$('tapFolge'),schritte=[...folge.querySelectorAll('b')];
  const tapsymbol=k=>k==='g'||k==='T'||k==='N';
  let vergleich=false,ursprung,vergleichGriff,zeigePhase;
  const hints={
    K:'Den weichen Handballen neben dem Steg kurz aufsetzen.',
    T:'Mit zwei Kuppen locker aufs Schlagbrett tippen.',
    g:'Zeige- und Mittelfinger zusammen aufs Schlagbrett tippen. Nur wenige Millimeter ausholen.',
    N:'Beide Kuppen kurz aufs Schlagbrett federn lassen.',
    S:'Den Daumen auf die gedämpfte tiefe E-Saite fallen lassen.',
    X:'Mit dem Zeigefinger die gedämpfte tiefe E-Saite leicht anheben und loslassen.',
    E:'Mit dem Daumen ab Saite 4 abwärts streichen. Tippe auf eine Saite, um sie einzeln zu hören.',
    D:'Mit dem Daumen ab Saite 4 abwärts streichen. Tippe auf eine Saite, um sie einzeln zu hören.',
    A:'Mit dem Daumen ab Saite 5 abwärts streichen. Tippe auf eine Saite, um sie einzeln zu hören.'
  };
  const grips={
    E:'Mittelfinger auf A, Ringfinger auf D. Beide im zweiten Bund.',
    A:'Zeigefinger auf H im ersten Bund. Mittel- und Ringfinger auf D und G im zweiten.',
    D:'Zeigefinger auf G, Mittelfinger auf die hohe e im zweiten Bund. Ringfinger auf H im dritten.'
  };
  const strip=$('fingerWahl');
  const finger=['','Zeigefinger','Mittelfinger','Ringfinger','Kleiner Finger'];
  const saiten=['','e','H','G','D','A','E'];
  const akkord={E:'Em',A:'Am',D:'D'};
  const lupe=$('saitenLupe'),welle=$('wellenStart'),regler=$('wellenRegler');
  let einzeln=null,wellenlauf=false;
  // In der Lupe bleiben wir zeitlich vor dem Kontakt mit der nächsten
  // Saite. So zeigt die Hand nur den gewählten Einzelton.
  function einzelnWaehlen(nr){
    const note=SAITE[symbol],tab=active.tab[symbol]?.trimEnd();
    if(!note&&!tab){einzeln=null;lupe.hidden=true;return}
    if(note)nr=note.string;
    else if(!nr)nr=tab.length;
    const bund=note?.fret??Number(tab[nr-1]),hz=Nah.frequenz(nr,bund);
    const ton=['C','Cis','D','Dis','E','F','Fis','G','Gis','A','B','H'][([0,4,11,7,2,9,4][nr]+bund)%12];
    einzeln={nr,bund,hz,ton,solo:!!note,ms:note?0:(tab.length-nr)*15,
      dauer:Math.max(1,Math.floor(.011*hz))/hz};
    $('wellenTon').textContent='Saite '+nr+' · '+ton+' · '+Math.round(hz)+' Hz';
    $('wellenBund').textContent=bund?bund+'. Bund':'Sattel';
    lupe.hidden=false;
  }
  function wellenPhase(u){
    const {nr,bund,solo,ms,dauer}=einzeln;
    const alter=u*dauer;
    const {ort,wert}=Nah.wellenform(nr,bund,alter,solo);
    // Längenmassstab horizontal, Ausschlag in Zentimetern vergrössert.
    const x=t=>(6+308*t).toFixed(2),y=t=>(28-115*wert(t)).toFixed(2);
    let pfad='M6 28';
    for(let i=1;i<=90;i++)pfad+='L'+x(i/90)+' '+y(i/90);
    $('wellenDraht').setAttribute('d',pfad);
    $('wellenOrt').setAttribute('d','M'+x(ort)+' 3V53');
    $('wellenPunkt').setAttribute('cx',x(ort));
    $('wellenPunkt').setAttribute('cy',y(ort));
    const zeit=(alter*1000).toFixed(2).replace('.',',')+' ms';
    $('wellenZeit').textContent='Nach dem Anschlag · '+zeit;
    regler.value=Math.round(u*1000);regler.setAttribute('aria-valuetext',zeit);
    display(ms+alter*1000,null,{nr,welle:true,alter});
  }
  function wellenTaste(text,laeuft=false){
    wellenlauf=laeuft;
    welle.querySelector('use').setAttribute('href',laeuft?'#stop':$('wellensicht').hidden?'#wave':'#play');
    welle.lastElementChild.textContent=text;
  }
  function welleHalt(){
    cancelAnimationFrame(frame);
    wellenTaste('Erneut');
  }
  function aufklappen(still=false){
    if(!einzeln||!active)return;
    interrupt();Sound.stop();
    const id=version,{nr,bund}=einzeln;
    $('wellensicht').hidden=$('wellenZu').hidden=false;
    welle.setAttribute('aria-expanded','true');
    if(lastView!=='rechts')document.querySelector('[data-cam="rechts"]').click();
    if(!active||id!==version)return;
    targets.hidden=true;
    const manuell=still||reduced.matches;
    wellenTaste(manuell?(reduced.matches?'Anhören':'Abspielen'):'Stopp',!manuell);
    wellenPhase(manuell ? .2 : 0);
    if(still)return;
    Sound.tone('n'+nr,bund,start=>{
      if(id!==version||manuell)return;
      function lauf(){
        if(id!==version||!wellenlauf)return;
        const u=Math.min(1,Math.max(0,(Sound.audible()-start)/3.1));
        wellenPhase(u);
        if(u<1&&id===version)frame=requestAnimationFrame(lauf);
        else if(id===version)welleHalt();
      }
      frame=requestAnimationFrame(lauf);
    }).catch(()=>{if(id===version){welleHalt();tip.textContent='Ton nicht verfügbar. Ziehe den Regler von Hand.'}});
  }
  welle.onclick=()=>{
    if(wellenlauf){welleHalt();Sound.stop();return}
    aufklappen();
  };
  regler.oninput=()=>{welleHalt();Sound.stop();wellenPhase(regler.valueAsNumber/1000)};
  $('wellenZu').onclick=()=>{interrupt();display(einzeln.ms);welle.focus({preventScroll:true})};
  function einzelton(nr){
    interrupt();Sound.stop();einzelnWaehlen(nr);
    const id=version,{ms,bund,ton}=einzeln;
    display(ms,null,{nr,alter:0});
    tip.textContent='Saite '+nr+' · '+(bund?bund+'. Bund':'leer')+' · Ton '+ton+'.';
    Sound.tone('n'+nr,bund,begin=>{
      if(id!==version||reduced.matches)return;
      function ring(){
        if(id!==version)return;
        const alter=Math.max(0,Sound.audible()-begin);
        display(ms,null,{nr,alter});
        if(alter<.6&&id===version)frame=requestAnimationFrame(ring);
      }
      frame=requestAnimationFrame(ring);
    }).catch(()=>{if(id===version)tip.textContent='Einzelton nicht verfügbar.'});
  }
  // Finger, Saite, Bund, Kontaktpunkt der Haut. In der Dämpfhaltung
  // liegen die Kontakte auf Kanten zwischen zwei Modellpunkten.
  const griffe={
    E:[[2,5,2,468],[3,4,2,1627]],
    A:[[1,2,1,779],[2,4,2,468],[3,3,2,1627]],
    D:[[1,3,2,779],[2,1,2,2632],[3,2,3,1627]],
    M:[[1,6,0,803,3637,.181203],[1,4,0,823,3683,.322847],[1,1,0,839,3746,.338829],
       [2,5,0,535,2798,.760833],[2,2,0,561,2886,.899532],[3,3,0,266,2018,.076967]],
    R:[[2,6,0,468]]
  };
  const taps=[[1,0,0,3565],[2,0,0,2694]];
  const string=(x,n,z)=>[x,(n-3.5)*(1.1-.4*x/64.8),z];
  const punkt=(mesh,[,,,i,j=i,u=0])=>[0,1,2].map(k=>mesh[3*i+k]*(1-u)+mesh[3*j+k]*u);
  let griff,links,rechts,wahl=0,reihe=[],saitenfolge=false;
  function aufbauen(schritt){
    const index=active.mark(symbol,schritt);
    griff=vergleich?vergleichGriff:Handbild.griffAn(active.pattern,index);
    const note=SAITE[symbol];
    const ton=note||SAITE.find(s=>s.pose===griff.ziel);
    const solo=ton?.fret?[[({1:1,3:3,5:4})[ton.fret],ton.string,ton.fret,({1:779,3:1627,5:1206})[ton.fret]]]:[];
    const l=Links.pose(griff.ziel,griff.ziel,1);
    const r=Rechts.pose(note?.pose||symbol,null,0,10,1);
    const ziele=(liste,hand)=>liste.map(e=>({nr:e[0],saite:e[1],bund:e[2],daten:e,ziel:punkt(hand,e)}));
    links=ziele(griffe[griff.ziel]||solo,l);
    if(!links.length&&ton)links=[{nr:0,ziel:string(64.7,ton.string,1.1)}];
    rechts=ziele(tapsymbol(symbol)?taps:note?[note.string===1?[2,1,0,2634]:[1,2,0,3565]]:
      symbol==='K'?[[0,0,0,3901]]:symbol==='X'?[]:[['D',6,0,1121]],r);
    if(symbol==='X')rechts=[{nr:1,ziel:string(15,6,1.1)}];
    wahl=0;
  }
  function reihenfolge(view){
    const left=view==='links';
    saitenfolge=view==='rechts'&&!!akkord[symbol];
    reihe=[];
    if(saitenfolge){
      const tab=active.tab[symbol].trimEnd();
      for(let i=tab.length;i;i--)reihe.push({nr:i,text:'Saite '+i,sub:saiten[i],bund:Number(tab[i-1])});
    }else if(left||view==='rechts'&&tapsymbol(symbol)&&!vergleich){
      const punkte=left?links:rechts;
      for(const nr of new Set(punkte.map(p=>p.nr))){
        if(!nr)continue;
        const gruppe=punkte.filter(p=>p.nr===nr);
        const {saite,bund}=gruppe[0];
        const text=bund?saiten[saite]+' · '+bund+'. Bund':gruppe.map(p=>saiten[p.saite]).join(' · ');
        reihe.push({nr,text:finger[nr],sub:text});
      }
    }
    strip.hidden=reihe.length<2;
    strip.classList.toggle('anschlag',saitenfolge);
    if(!strip.hidden)strip.setAttribute('aria-label',saitenfolge?'Saite im Abschlag anhören':'Finger einzeln hervorheben');
    strip.replaceChildren();
    wahl=0;
    if(strip.hidden)return;
    for(const {nr,text,sub,bund} of reihe){
      const btn=document.createElement('button'),zahl=document.createElement('b'),name=document.createElement('span');
      zahl.textContent=saitenfolge?sub:nr;
      name.textContent=saitenfolge?nr:text.replace('finger','');
      btn.dataset.finger=saitenfolge?'D':nr;
      btn.setAttribute('aria-label',saitenfolge?text+' · '+sub+' anhören':text+(sub?' · '+sub:''));
      btn.append(zahl,name);
      if(!saitenfolge){
        const ort=document.createElement('small');
        ort.textContent=sub;
        btn.append(ort);
      }
      btn.onclick=()=>{
        if(speaking)return;
        if(saitenfolge){
          einzelton(nr);
        }else{
          wahl=wahl===nr?0:nr;
          zeigePhase=null;
          if(!playing)display(range.valueAsNumber);
        }
      };
      strip.append(btn);
    }
  }
  function hinweis(left,phase){
    if(wahl&&left){
      const gruppe=links.filter(p=>p.nr===wahl);
      if(griff.ziel==='M')return finger[wahl]+' locker an Saite '+gruppe.map(p=>p.saite).join(', ')+' anlegen. Keinen Bund drücken.';
      const {saite,bund}=gruppe[0];
      return finger[wahl]+' auf Saite '+saite+' ('+saiten[saite]+') im '+bund+'. Bund. Lass die Nachbarsaiten frei.';
    }
    if(wahl)return finger[wahl]+' im Blick behalten. Beide Kuppen landen zusammen und federn gleich wieder ab.';
    if(left&&akkord[griff.ziel]){
      const halten=griff.von===griff.ziel||tapsymbol(symbol)||symbol==='K';
      return (halten?akkord[griff.ziel]+' halten. ':'')+grips[griff.ziel];
    }
    if(left&&SAITE[symbol]==null&&/^[ph]/.test(griff.ziel))return 'Halte die Griffhand in der letzten Lage.';
    if(left&&griff.ziel==='M')return 'Mit drei Fingern alle sechs Saiten locker berühren. Kein Bund wird gedrückt.';
    if(!left&&!saitenfolge&&akkord[symbol])return 'Mit dem Daumen ab Saite '+(symbol==='A'?5:4)+' abwärts streichen.';
    return explain(left,phase);
  }
  function explain(left,phase){
    if(tapsymbol(symbol)){
      if(vergleich&&!left)return 'Mit denselben zwei Kuppen tippen. Einmal betont, zweimal ganz leise.';
      if(left){
        if(phase<0&&!vergleich)return 'Links den Mittelfinger zur dicken E-Saite führen. Der Daumen stützt den Hals.';
        return 'Links Saite 6 mit dem Mittelfinger nur berühren. Rechts tippst du.';
      }
      if(phase>0)return 'Beide Finger gleich wieder abfedern lassen. Das Handgelenk bleibt locker.';
      if(symbol==='g')return phase<0?'Zeige- und Mittelfinger nur wenige Millimeter über dem Schlagbrett halten.':'Mit den Kuppen von Zeige- und Mittelfinger ganz leise aufs Schlagbrett tippen.';
      if(symbol==='T')return phase<0?'Rechts Zeige- und Mittelfinger locker anheben. Für den Akzent etwas weiter ausholen.':'Mit Zeige- und Mittelfinger zusammen aufs Schlagbrett tippen. Das T ist der Akzent.';
      return 'Die Kuppen von Zeige- und Mittelfinger kurz aufs Schlagbrett federn lassen.';
    }
    const note=SAITE[symbol];
    if(note){
      if(phase>0){
        if(!left)return 'Nach dem Zupfen den Finger locker einrollen. Bleib nah an den Saiten.';
        const weiter=SAITE.find(s=>s.pose===griff.weiter);
        if(weiter&&griff.weiter!==griff.ziel)return 'Lass '+note.name+' kurz klingen. Bereite dann '+weiter.name+' auf Saite '+weiter.string+' vor.';
        if(weiter)return 'Bleib in dieser Lage für den nächsten Anschlag.';
        return note.fret?'Lass den Ton kurz klingen. Löse den Druck und bleib nah an der Saite.':'Lass die leere Saite ausklingen.';
      }
      if(!left)return note.string===1?'Mit dem Mittelfinger die hohe e-Saite zupfen.':'Mit dem Zeigefinger die H-Saite zupfen.';
      const f=({1:'Zeigefinger',3:'Ringfinger',5:'Kleiner Finger'})[note.fret];
      return 'Saite '+note.string+' · '+(f?f+' im '+note.fret+'. Bund.':'Leer spielen. Die Saite bleibt frei.');
    }
    return left?(grips[symbol]||'Die tiefe E-Saite sanft berühren. Keinen Bund drücken.'):hints[symbol];
  }
  function project(view,screen,hand,greifhand,snap){
    const ms=range.valueAsNumber;
    const left=view==='links',wechsel=view!==lastView;
    if(wechsel)reihenfolge(view);
    const ende=akkord[symbol]?(symbol==='A'?60:45):0;
    const phase=ms<0?-1:ms>ende?1:0;
    if(wechsel||phase!==zeigePhase){
      tip.textContent=hinweis(left,phase);lastView=view;zeigePhase=phase;
      for(const [i,el] of [...$('phasen').children].entries())
        el.setAttribute('aria-pressed',String(i-1===phase));
      label.hidden=!(tapsymbol(symbol)&&(view==='rechts'||left&&griff.ziel==='R'))||speaking;
      label.dataset.seite=view;
      $('zielName').textContent=left?'6 · Tiefe E-Saite':'Schlagbrett';
      targets.classList.toggle('daempfen',left&&['M','R'].includes(griff.ziel));
      targets.classList.toggle('beruehrt',phase===0);
    }
    const hoehe=p=>Math.max(0,10*(hand[3*p.daten[3]+2]-.089));
    const abstand=mm=>mm<.1?'Kontakt':mm<1?'< 1 mm':'≈ '+Math.round(mm)+' mm';
    if(!label.hidden){
      const xy=([x,y])=>(x*100).toFixed(2)+' '+(y*100).toFixed(2);
      if(left){
        const ziel=xy(screen(...links[0].ziel));
        $('saiteSechs').setAttribute('d','M'+xy(screen(...string(44,6,1.1)))+' L'+xy(screen(...string(64.8,6,1.1))));
        $('zeiger').setAttribute('d','M19 16 L19 25 L'+ziel);
      }else{
        if(hand){
          // Erst melden, wenn auch die zweite Kuppe angekommen ist.
          const mm=Math.max(...rechts.map(hoehe));
          const h=$('tapHoehe');
          h.style.setProperty('--weg',Math.min(19,mm*1.5).toFixed(2)+'px');
          if(h.lastElementChild.textContent!==abstand(mm))h.lastElementChild.textContent=abstand(mm);
        }
        const [a,b]=rechts.map(p=>xy(screen(...p.ziel)));
        $('zeiger').setAttribute('d','M82 81 L72 81 L'+a+' M72 81 L'+b);
      }
    }
    if(!strip.hidden)for(const [i,btn] of [...strip.children].entries()){
      const an=saitenfolge?phase===0&&i===Math.round(ms/15):wahl===reihe[i].nr;
      if(btn.ariaPressed!==String(an))btn.setAttribute('aria-pressed',String(an));
      if(!left&&!saitenfolge&&hand){
        const text=abstand(hoehe(rechts[i]));
        if(btn.lastElementChild.textContent!==text)btn.lastElementChild.textContent=text;
      }
    }
    const spots=left?links:rechts;
    const strength=Math.max(0,1-Math.max(-ms,ms-ende)/100);
    targets.classList.toggle('wide',view==='lehrer');
    targets.classList.toggle('pair',spots.length>1);
    targets.style.setProperty('--power',strength.toFixed(3));
    for(let j=0;j<targets.children.length;j++){
      const ring=targets.children[j],p=spots[j];
      ring.hidden=!p||!!wahl&&p.nr!==wahl;
      if(ring.hidden)continue;
      let ziel=p.ziel;
      if(!left&&symbol==='X'&&snap)ziel=[snap.x,snap.y,snap.z];
      if(!left&&ende&&ms>0&&hand){
        // Daumenkuppe während des Abstrichs direkt aus der Animation.
        // Der letzte Kontakt bleibt anschliessend auf der hohen e-Saite.
        ziel=ms<=ende?punkt(hand,p.daten):string(13.2228,1,1.1503);
      }
      const [x,y]=screen(...ziel);
      const nummer=view!=='lehrer'&&Number.isInteger(p.nr)&&p.nr>0;
      ring.firstElementChild.style.left=x*100+'%';ring.firstElementChild.style.top=y*100+'%';
      const mesh=left?greifhand:hand;
      const marke=ring.lastElementChild;
      marke.hidden=!nummer;
      if(!nummer)delete ring.dataset.finger;
      if(nummer){
        const [a,b]=mesh&&p.daten?screen(...punkt(mesh,p.daten)):[x,y];
        if(ring.dataset.finger!==String(p.nr)){
          marke.textContent=p.nr;
          ring.dataset.finger=p.nr;
        }
        marke.style.left=a*100+'%';marke.style.top=b*100+'%';
      }
    }
  }
  function interrupt(){
    ++version;
    if(!$('wellensicht').hidden){
      Sound.stop();
      $('wellensicht').hidden=$('wellenZu').hidden=true;
      welle.setAttribute('aria-expanded','false');
      wellenTaste('Saitenlupe');
      targets.hidden=false;
      zeigePhase=null;
    }
    if(vergleich){
      vergleich=false;folge.setAttribute('aria-pressed','false');
      folge.querySelector('use').setAttribute('href','#play');
      folge.querySelector('span').textContent='Mitspielen';
      $('tapHilfe').textContent='Betont · leise · leise';
      schritte.forEach(b=>b.classList.remove('jetzt'));
      if(active)auswahl(ursprung);
    }
    if(playing||speaking)Sound.stop();
    if(speaking){
      speaking=false;
      Handbild.stop(true);
      stage.classList.remove('explaining');
      advice.setAttribute('aria-pressed','false');
      advice.setAttribute('aria-label','Tipp zur Bewegung anhören');
      advice.lastElementChild.textContent='Tipp';
      advice.querySelector('use').setAttribute('href','#speaker');
      targets.hidden=false;
    }
    cancelAnimationFrame(frame);
    playing=false;
    replay.querySelector('use').setAttribute('href','#play');
    replay.setAttribute('aria-label','In Vierteltempo abspielen');
  }
  function close(){
    if(!active)return;
    if(einzeln)Sound.stop();
    active=null;
    interrupt();
    stage.classList.remove('studying');
    panel.hidden=targets.hidden=label.hidden=advice.hidden=true;
    Handbild.leave();
  }
  function failed(){
    if(!active)return;
    active.exit();
    $('status').textContent='3D fehlt · Ton & Tabs aktiv';
  }
  function display(ms,paar=null,auszug=null){
    range.value=Math.round(ms);
    const value=range.valueAsNumber;
    range.setAttribute('aria-valuetext',value===0?'Kontakt':Math.abs(value)+' Millisekunden '+(value<0?'vor':'nach')+' dem Anschlag');
    // Die Eingabe zeigt ganze Millisekunden, die Animation folgt auch
    // bei hohen Tönen dem ungerundeten Zeitpunkt der Audiouhr.
    const zeit=auszug?ms:value;
    Handbild.inspect(symbol,zeit/1000,project,failed,paar||vergleich,griff,active.links,zoomziel,auszug);
  }
  function contact(){
    interrupt();
    display(0);
    if(!active)return;
    const id=version;
    Sound.pad(symbol).catch(()=>{if(id===version)tip.textContent='Ton nicht verfügbar.'});
  }
  function play(){
    interrupt();
    const id=version;
    playing=true;
    replay.querySelector('use').setAttribute('href','#stop');
    replay.setAttribute('aria-label','Zeitlupe stoppen');
    display(-limit);
    if(!active)return;
    Sound.strike(symbol,limit/250,at=>{
      let contactSeen=false;
      function tick(){
        if(id!==version)return;
        const ms=(Sound.audible()-at)*250;
        // Auch langsame Geräte zeigen mindestens ein Bild am Anschlag.
        const contact=!contactSeen&&ms>=0;
        if(contact)contactSeen=true;
        display(contact?0:Math.min(limit,Math.max(-limit,ms)),null,{viertel:true});
        if(id!==version)return;
        if(ms<limit||contact)frame=requestAnimationFrame(tick);
        else interrupt();
      }
      tick();
    }).catch(()=>{
      if(id!==version)return;
      interrupt();display(0);tip.textContent='Ton nicht verfügbar. Ziehe den Regler von Hand.';
    });
  }
  function auswahl(k,schritt){
    symbol=k;lastView='';
    limit=SAITE[k]?670:400;
    range.min=-limit;range.max=limit;
    targets.dataset.note=panel.dataset.note=k;
    $('detailName').textContent=SAITE[k]?.name||active.names[k];
    for(const el of picks.children)el.setAttribute('aria-pressed',String(el.dataset.note===k));
    aufbauen(schritt);einzelnWaehlen();
  }
  function choose(k,auto,still=false){
    interrupt();auswahl(k);
    if(still)display(0);
    else if(auto&&!reduced.matches)play();else contact();
  }
  // Spielt zwei Gruppen aus dem Anfang von Lektion U im gleichen Puls.
  // Ton und Kuppen folgen derselben Uhr, auch wenn ein Bild ausfällt.
  folge.onclick=()=>{
    const halt=vergleich;
    interrupt();
    if(halt){display(0);return}
    const id=version;
    ursprung=symbol;vergleichGriff={von:griff.ziel,ziel:griff.ziel};vergleich=playing=true;
    folge.setAttribute('aria-pressed','true');
    folge.querySelector('use').setAttribute('href','#stop');
    folge.querySelector('span').textContent='Stopp';
    const pattern='.TggTgg.';
    if(document.querySelector('[data-cam=links][aria-pressed=true]'))document.querySelector('[data-cam=rechts]').click();
    let gezeigt=-1,getroffen=-1;
    Sound.start({pattern,steps:8,bpm:40,onReady:({start,interval})=>{
      function tick(){
        if(id!==version)return;
        const t=(Sound.audible()-start)/interval;
        if(t>=7){interrupt();if(active)display(0);return}
        const i=Math.max(1,Math.min(6,Math.round(t))),schritt=(i-1)%3;
        if(gezeigt!==i){
          gezeigt=i;auswahl(pattern[i],schritt);
          schritte.forEach((b,j)=>b.classList.toggle('jetzt',j===schritt));
          $('tapHilfe').textContent=(i<4?'Hör zu':'Spiel mit')+' · '+(schritt?'leise':'betont');
        }
        const kontakt=t>=i&&getroffen!==i;
        if(kontakt)getroffen=i;
        // Benachbarte Schläge teilen sich einen durchgehenden Handbogen.
        // Bei einem ausgelassenen Bild den echten Kontakt einmal zeigen.
        const zeit=kontakt||reduced.matches?i:t,vor=Math.floor(zeit);
        const paar=vor>=1&&vor<6?{von:pattern[vor],zu:pattern[vor+1],u:zeit-vor}:null;
        display(Math.max(-400,Math.min(400,(zeit-i)*interval*500)),paar);
        if(id===version)frame=requestAnimationFrame(tick);
      }
      tick();
    }}).catch(()=>{
      if(id!==version)return;
      interrupt();display(0);tip.textContent='Ton nicht verfügbar. Versuche es erneut.';
    });
  };
  // Kurze, bereits vorhandene Erklärungen. Anschliessend dieselbe
  // Bewegung aus dem zuvor gewählten Blickwinkel zeigen.
  function adviceClip(){
    if(SAITE[symbol])return symbol==='6'?75:74;
    const pro=document.body.classList.contains('profi');
    const perc=!pro&&document.body.classList.contains('percussion')&&!!window.PERCSTIMME;
    return {K:145,N:147,T:perc?108:1,E:7,A:30,D:31,
      S:pro?168:perc?85:29,g:pro?176:perc?88:28,X:pro?167:138}[symbol];
  }
  advice.onclick=()=>{
    const halt=speaking;
    interrupt();
    if(halt){lastView='';display(range.valueAsNumber);return}
    const id=version;
    speaking=true;
    stage.classList.add('explaining');
    advice.setAttribute('aria-pressed','true');
    advice.setAttribute('aria-label','Tipp stoppen');
    advice.lastElementChild.textContent='Stopp';
    advice.querySelector('use').setAttribute('href','#stop');
    lastView='';targets.hidden=label.hidden=true;
    Sound.voice(adviceClip(),()=>{
      if(id!==version)return;
      if(reduced.matches)contact();else play();
    },Handbild.speak).catch(()=>{
      if(id!==version)return;
      interrupt();display(0);tip.textContent='Tipp nicht verfügbar. Versuche es erneut.';
    });
  };
  function open(options){
    active=options;
    zoom.setAttribute('aria-pressed','false');
    picks.replaceChildren();
    for(const k of new Set(options.pattern)){
      if(k==='.')continue;
      const btn=document.createElement('button');
      btn.dataset.note=k;
      btn.textContent=options.sign(k);
      btn.setAttribute('aria-label',options.names[k]);
      btn.onclick=()=>choose(k,true);
      picks.append(btn);
    }
    panel.hidden=targets.hidden=advice.hidden=false;
    stage.classList.add('studying');
    $('tapVergleich').hidden=!(options.pattern.includes('T')&&options.pattern.includes('g'));
    choose(options.symbol,options.auto,options.still);
    if(!active)return;
    stage.scrollIntoView({block:'start',behavior:'instant'});
    replay.focus({preventScroll:true});
  }
  function exit(){
    const returnTo=active.trigger;
    active.exit();
    returnTo.focus({preventScroll:true});
  }
  $('detailClose').onclick=exit;
  replay.onclick=()=>{if(playing&&!vergleich)interrupt();else play()};
  function phase(dir){interrupt();Sound.stop();display(dir*limit)}
  $('vorbereiten').onclick=()=>phase(-1);
  $('loesen').onclick=()=>phase(1);
  $('detailHit').onclick=contact;
  range.oninput=()=>{interrupt();Sound.stop();display(range.valueAsNumber)};
  document.addEventListener('keydown',e=>{
    if(active&&e.key==='Escape'){e.preventDefault();exit()}
  });
  return {open,close,schwingung:()=>aufklappen(true)};
})();
