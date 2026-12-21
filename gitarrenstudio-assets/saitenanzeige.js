/* Die Mini-Tabulatur und das Licht auf der 3D-Gitarre lesen denselben
   Fingersatz. Reihenfolge wie bei den Tabs, Saite 1 (hohes e) oben. */
window.Saitenanzeige = canvas => {
  'use strict';
  const namen=['','hohes e','H','G','D','A','tiefes E'];
  const schlag={
    M:['Dämpfen','Locker auflegen','ohne Druck'],
    R:['Pause','Hand locker','lassen'],
    K:['Kick','Handballen','neben dem Steg'],
    g:['Leiser Tap','Kuppen','Schlagbrett'],
    T:['Tap','Kuppen','Schlagbrett'],
    N:['Snare','Kuppen','Schlagbrett'],
    F:['Schnipsen','Finger','in der Luft'],
    S:['Slap','Saite 6 · tiefes E','gedämpft'],
    X:['Snap','Saite 6 · tiefes E','gedämpft']
  };
  const akkorde={A:'Am',D:'D',E:'Em'};
  const box=document.createElement('div');
  box.id='saitenanzeige';
  box.hidden=true;
  box.innerHTML='<b></b><span aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i></span><span></span><strong></strong>';
  const [ton,linien,ort,bund]=box.children;
  const spur={saiten:Array(6).fill(0),bund:Array(6).fill(0)};
  let vorher='',einzeln=0;
  function aus(){
    if(!box.hidden)box.hidden=true;
    return null;
  }
  function zeige(code,seit,wahl=0){
    if(!code)return aus();
    const griff=window.Sound?.tab?.[code]?.trimEnd();
    const start=griff?.length||0;
    if(code!==vorher||wahl!==einzeln){
      const note=window.SAITE.find(n=>n.pose===code);
      const nr=wahl||note?.string;
      let text;
      spur.saiten.fill(0);
      spur.bund.fill(0);
      if(nr){
        const f=note?.fret??Number(griff[nr-1]);
        text=[note?.name||akkorde[code],'Saite '+nr+' · '+namen[nr],f?f+'. Bund':'leer'];
        spur.saiten[nr-1]=1;
        spur.bund[nr-1]=f;
      }else if(griff){
        text=[akkorde[code],'Saiten '+start+'→1','Bünde '+[...griff].reverse().join(' ')];
        for(let i=0;i<start;i++)spur.bund[i]=Number(griff[i]);
      }else{
        text=schlag[code];
        if(!text)return aus();
        if(code==='S'||code==='X')spur.saiten[5]=1;
      }
      [ton.textContent,ort.textContent,bund.textContent]=text;
      box.dataset.ton=code;
      const saiten=!!griff||spur.saiten.includes(1);
      linien.hidden=!saiten;
      if(saiten)for(let i=0;i<6;i++){
        linien.children[i].classList.toggle('an',!!spur.saiten[i]||(!nr&&i<start));
      }
      vorher=code;
      einzeln=wahl;
    }
    // Beim Abschlag wandert das Licht mit den einzeln angeschlagenen
    // Saiten vom Bass bis zum hohen e. Die Beschriftung bleibt ruhig.
    if(griff&&!wahl)for(let i=0;i<start;i++){
      spur.saiten[i]=seit+1e-7>=(start-i-1)*.015?1:.24;
    }
    if(canvas.parentNode!==box.parentNode)canvas.parentNode.append(box);
    if(box.hidden)box.hidden=false;
    return linien.hidden?null:spur;
  }
  // Ein Schalter wandert mit der 3D-Ansicht. Die Zeitlupe hat ihre eigene Lupe.
  let nah=/(?:^|[?&])nah=1(?:&|$)/.test(window.location?.search||'');
  let knopf;
  function kamera(hand) {
    if(!hand){
      if(knopf&&!knopf.hidden)knopf.hidden=true;
      return false;
    }
    if(!knopf){
      knopf=document.createElement('button');
      knopf.type='button';knopf.id='handnah';
      knopf.setAttribute('aria-label','Hand vergrössern');
      knopf.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="M15 15l6 6M7 10h6M10 7v6"/></svg><span>Detail</span>';
      knopf.setAttribute('aria-pressed',String(nah));
      knopf.onclick=()=>{
        nah=!nah;
        knopf.setAttribute('aria-pressed',String(nah));
        window.Handbild?.wake();
      };
    }
    if(knopf.parentNode!==canvas.parentNode)canvas.parentNode.append(knopf);
    if(knopf.hidden)knopf.hidden=false;
    return nah;
  }
  return {zeige,aus,kamera};
};
