window.Griffziele=(()=>{
  // Finger, Saite, Bund, Kontaktpunkt der Haut. In der Dämpfhaltung
  // liegen die Kontakte auf Kanten zwischen zwei Modellpunkten.
  const griffe={
    E:[[2,5,2,468],[3,4,2,1627]],
    A:[[1,2,1,779],[2,4,2,468],[3,3,2,1627]],
    G:[[1,5,2,779],[2,6,3,468],[4,1,3,1206]],
    C:[[1,2,1,779],[2,4,2,468],[3,5,3,1627]],
    EDur:[[1,3,1,779],[2,5,2,468],[3,4,2,1627]],
    ADur:[[1,4,2,779],[2,3,2,468],[3,2,2,1627]],
    D:[[1,3,2,779],[2,1,2,2632],[3,2,3,1627]],
    M:[[1,6,0,803,3637,.181203],[1,4,0,823,3683,.322847],[1,1,0,839,3746,.338829],
       [2,5,0,535,2798,.760833],[2,2,0,561,2886,.899532],[3,3,0,266,2018,.076967]],
    R:[[2,6,0,468]]
  };
  const kuppe=[null,779,468,1627,1206];
  const solo=ton=>{
    if(!ton?.fret)return [];
    const start=ton.fret>=9?9:ton.fret>=6?6:1;
    const finger=Math.min(ton.fret-start+1,ton.string<=2?4:3);
    return [[finger,ton.string,ton.fret,kuppe[finger]]];
  };
  // Die Anzeige wird vor dem 3D-Modul geladen. Alle Einzelpositionen
  // sind dadurch schon beim ersten Bild und in der Zeitlupe verfügbar.
  for(let saite=1;saite<=6;saite++)for(let bund=0;bund<=12;bund++){
    const code=saite===1&&[0,1,3,5].includes(bund)?'p'+bund:
      saite===2&&[0,1,3].includes(bund)?'h'+bund:'s'+saite+'b'+bund;
    griffe[code]=bund?solo({string:saite,fret:bund}):[[0,saite,0]];
  }
  function punkt(mesh,[,saite,,i,j=i,u=0]){
    // Die leere Saite am Sattel markieren, unabhängig von der Kuppe.
    if(i===undefined)return [64.7,(saite-3.5)*(1.1-.4*64.7/64.8),1.1];
    return [0,1,2].map(k=>mesh[3*i+k]*(1-u)+mesh[3*j+k]*u);
  }
  return {griffe,punkt,solo};
})();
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
      let note=window.SAITE.find(n=>n.pose===code);
      if(!note&&/^s[1-6]b/.test(code)&&Griffziele.griffe[code]){
        const [,string,fret]=Griffziele.griffe[code][0];
        const tonklasse=([0,4,11,7,2,9,4][string]+fret)%12;
        note={string,fret,name:['C','Cis','D','Dis','E','F','Fis','G','Gis','A','B','H'][tonklasse]};
      }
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
  // Die Zeitlupe und der laufende Unterricht benutzen dieselben Hautpunkte.
  // Zielpositionen aus der fertigen Pose holen. Ein Ziel vor dem Anschlag
  // bleibt am Griffbrett, auch wenn die Kuppe noch zu ihm unterwegs ist.
  const finger=['Leersaite','Zeigefinger','Mittelfinger','Ringfinger','Kleiner Finger'];
  const ebene=document.createElement('div');
  ebene.id='griffOrte';
  const marken=[],ziele=new Map();
  let zustand='',auswahl=null,spielen=null;
  function kontakte(view,code){
    const rechts=view==='rechts';
    const key=(rechts?'r':'l')+code;
    if(ziele.has(key))return ziele.get(key);
    const solo=window.SAITE.find(n=>n.pose===code);
    let list=[];
    if(rechts){
      if(code==='X')list=[{pos:[15,2.75-15/32.4,1.1],label:'Snap'}];
      else if(/^[KTgNS]$/.test(code)||solo){
        const hand=Rechts.pose(code,null,0,10,1);
        const ids=solo?[solo.string===1?2634:3565]:code==='K'?[3901]:code==='S'?[1121]:[3565,2694];
        list=ids.map(i=>({pos:Griffziele.punkt(hand,[0,0,0,i]),label:schlag[code]?.[0]||solo?.name}));
      }
    }else if(code!=='R'){
      const hand=Links.pose(code,code,1);
      const daten=Griffziele.griffe[code]||Griffziele.solo(solo);
      list=daten.map(e=>({pos:Griffziele.punkt(hand,e),nr:e[0],saite:e[1],bund:e[2]}));
    }
    ziele.set(key,list);
    return list;
  }
  function verbergen(){
    ebene.hidden=true;
    if(auswahl){vorher='';auswahl=null}
    zustand='';
  }
  function beschriften(pos,w,h) {
    // Höchstens drei Zahlen. In der Ich-Sicht kehrt sich die Reihenfolge
    // der Finger um. Kurze Wege nach aussen halten Zahl und Kuppe zusammen.
    const x=pos.map(([u])=>u*w), y=pos.map(([,v])=>v*h);
    let beste=[],kosten=Infinity;
    function pruefe(ab,k){
      const i=ab.length;
      if(k>=kosten)return;
      if(i===pos.length){beste=ab;kosten=k;return}
      for(const dx of [0,-18,18]){
        const a=x[i]+dx;
        let wert=k+Math.abs(dx)+Math.max(0,14-a,14+a-w)*100;
        for(let j=0;j<i;j++){
          const b=x[j]+ab[j];
          wert+=Math.max(0,30-Math.hypot(a-b,y[i]-y[j]))*12;
          if((a-b)*(x[i]-x[j])<0&&Math.abs(y[i]-y[j])<26)wert+=90;
        }
        pruefe([...ab,dx],wert);
      }
    }
    pruefe([],0);
    return beste;
  }
  function zeigePunkte(view,hit,still,stumm,wechsel,tippen=null,fokus=0){
    spielen=tippen;
    if(stumm||view==='lehrer'||view==='bild'){verbergen();return}
    const rechts=view==='rechts';
    const vorschau=rechts&&!still&&hit.after&&hit.until<=.135&&hit.since>.105;
    const code=rechts?(still|| (vorschau?hit.after:hit.since<.42?hit.before:null)):
      (hit.from!==hit.to&&hit.mix>0?hit.to:hit.from);
    const naechster=rechts?vorschau:wechsel||hit.mix>0&&hit.mix<1;
    const punkte=code&&kontakte(view,code);
    if(!punkte?.length){verbergen();return}
    const einzeln=!rechts&&!!still&&code!=='M';
    const neu=view+code+(einzeln?'wahl':'');
    if(neu!==zustand){
      if(auswahl){vorher='';auswahl=null}
      zustand=neu;
    }
    return projekt=>{
      if(ebene.parentNode!==canvas.parentNode)canvas.parentNode.append(ebene);
      const w=canvas.offsetWidth,h=canvas.offsetHeight;
      const pos=punkte.map(({pos})=>projekt(...pos));
      const abstand=!rechts&&pos.length<=3?beschriften(pos,w,h):[];
      const rahmen=[canvas.offsetLeft,canvas.offsetTop,w,h].join(' ');
      if(ebene.dataset.rahmen!==rahmen){
        ebene.dataset.rahmen=rahmen;
        ebene.style.cssText='left:'+canvas.offsetLeft+'px;top:'+canvas.offsetTop+'px;width:'+w+'px;height:'+h+'px';
      }
      ebene.hidden=false;
      ebene.classList.toggle('anflug',!!naechster);
      ebene.classList.toggle('anschlag',!!rechts);
      ebene.classList.toggle('locker',code==='M');
      for(let i=0;i<Math.max(punkte.length,marken.length);i++){
        if(i>=punkte.length){marken[i].hidden=true;continue}
        const p=punkte[i],[u,v]=pos[i];
        let btn=marken[i];
        if(!btn){
          btn=document.createElement('button');btn.type='button';
          btn.innerHTML='<i></i><b></b>';
          ebene.append(btn);marken.push(btn);
        }
        const weg=!(u>=0&&v>=0&&u<=1&&v<=1);
        if(btn.hidden!==weg)btn.hidden=weg;
        if(weg)continue;
        const text=p.label||finger[p.nr]+' · Saite '+p.saite+' · '+(code==='M'?'dämpfen':p.bund?p.bund+'. Bund':'leer');
        if(btn.title!==text||btn.disabled===einzeln){
          btn.dataset.finger=String(p.nr||0);
          btn.disabled=!einzeln;
          btn.title=text;btn.setAttribute('aria-label',text+(einzeln?' anhören':''));
          btn.lastElementChild.textContent=code==='M'||rechts?'':String(p.nr);
          btn.onclick=einzeln?()=>{
            if(spielen){spielen(p.saite);return}
            auswahl=p;
            ton.textContent=p.nr?finger[p.nr]:'Leer';
            ort.textContent='Saite '+p.saite+' · '+namen[p.saite];
            bund.textContent=p.bund?p.bund+'. Bund':'leer';
            linien.hidden=true;box.hidden=false;
            for(const b of marken)b.classList.toggle('gewaehlt',b===btn);
            Sound.tone('n'+p.saite,p.bund).catch(()=>{ort.textContent='Ton nicht verfügbar'});
          }:null;
        }
        btn.classList.toggle('gewaehlt',fokus?p.saite===fokus:auswahl===p);
        // Zahlen an eng benachbarten Saiten auseinanderziehen, ohne
        // den projizierten Kontaktpunkt unter den Fingern zu versetzen.
        const versatz=abstand[i]||0;
        const css='left:'+(u*100).toFixed(3)+'%;top:'+(v*100).toFixed(3)+'%;--ab:'+versatz+'px;';
        if(btn.dataset.ort!==css){btn.dataset.ort=css;btn.style.cssText=css}
      }
    };
  }
  return {zeige,aus,kamera,zeigePunkte,verbergen};
};
