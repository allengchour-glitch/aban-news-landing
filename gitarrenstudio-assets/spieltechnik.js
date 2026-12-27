/* Aus erkannten Einsätzen eine spielbare Folge machen. Alle Zeiten sind
   Sekunden in der Quelle. Die konkrete Lage bleibt ein Vorschlag. */
window.Spieltechnik=(()=>{
  'use strict';
  const saite=['','hohe e','H','G','D','A','tiefe E'];
  const finger=['leer','Zeigefinger','Mittelfinger','Ringfinger','kleiner Finger'];
  const passt=(k,g)=>k.art==='ton'&&g?.tab[6-k.saite]===String(k.bund);
  const akkord=(name,tab)=>({art:'griff',name,tab});
  const formen=()=>Object.entries(AkkordOhr.griffe).map(([name,tab])=>akkord(name,tab));
  // Zerlegte Akkorde bleiben liegen. Bei mehreren möglichen Formen
  // keine zusätzlichen Finger setzen, die der Klang nicht nahelegt.
  function planen(liste){
    let form=null;
    for(let i=0;i<liste.length;i++){
      const {k,zeit}=liste[i],vor=liste[i-1];
      if(!k)continue;
      if(vor&&zeit-vor.zeit>1.15)form=null;
      if(k.art!=='ton'){form=k.art==='griff'?k:null;continue}
      k.wechsel=k.saite<=3&&vor?.k?.art==='ton'&&vor.k.saite===k.saite&&
        zeit-vor.zeit<=.44&&!vor.k.wechsel;
      if(!passt(k,form)){
        form=null;
        let moeglich=formen();
        const saiten=new Set(),fest=new Set();
        for(let j=i;j<Math.min(i+7,liste.length);j++){
          const n=liste[j];
          if(n.zeit-zeit>2.15||n.k?.art!=='ton'||j>i&&n.zeit-liste[j-1].zeit>.86)break;
          moeglich=moeglich.filter(g=>passt(n.k,g));
          if(!moeglich.length)break;
          saiten.add(n.k.saite);
          if(n.k.bund)fest.add(n.k.saite);
          if(saiten.size>=3&&fest.size>=2&&moeglich.length===1){form=moeglich[0];break}
        }
      }
      k.haltung=form;
    }
    return liste;
  }
  function lage(k){
    const griff=k?.haltung||k;
    const code=griff?.art==='griff'?window.GriffTrainer?.form?.(griff.name):
      griff?.art==='ton'?window.Links?.einzel?.(griff.saite,griff.bund):null;
    return window.Griffziele?.griffe[code]||[];
  }
  function zupfer(k){
    if(k.saite>=4)return 'Daumen';
    return finger[(k.wechsel?[0,2,1,2]:[0,3,2,1])[k.saite]];
  }
  function griff(k){
    if(k.art==='griff')return [...k.tab].flatMap((b,i)=>b==='x'?[]:[[6-i,+b]]);
    return k.art==='ton'?[[k.saite,k.bund]]:[];
  }
  function klang(k,zeit,bis,tempo=1){
    return {zeit,bis,griff:griff(k),schlag:k.code,auf:k.auf===true,pegel:k.pegel,tempo};
  }
  const strich=k=>k.auf===true?'Aufschlag':k.auf===false?'Abschlag':'';
  function ort(k){
    return 'Saite '+k.saite+(k.bund?' · Bund '+k.bund:' · leer');
  }
  function anweisung(k){
    if(k.art==='schlag')return ({K:'Ballen neben dem Steg',T:'Fingerkuppen aufs Schlagbrett',
      N:'Zwei Kuppen als Akzent',S:'Daumen auf die gedämpfte E-Saite',X:'Tiefe E-Saite kurz loslassen'})[k.code];
    if(k.art==='griff'){
      const bass=griff(k)[0][0];
      return (strich(k)||'Abschlag üben')+' · '+(k.auf?'1 → '+bass:bass+' → 1');
    }
    const f=k.bund&&lage(k).find(p=>p[1]===k.saite)?.[0];
    return ort(k)+(f?' · '+finger[f]:'')+' · rechts '+zupfer(k);
  }
  const wen=f=>f===4?'kleinen Finger':finger[f];
  function fingerweg(a,b){
    const von=lage(a),nach=lage(b);
    const bleibt=p=>von.some(q=>p[0]===q[0]&&p[1]===q[1]&&p[2]===q[2]);
    const fest=nach.filter(bleibt),neu=nach.filter(p=>!bleibt(p));
    const frei=von.filter(p=>!nach.some(q=>q[0]===p[0]));
    const basis=fest.length?fest.map(p=>finger[p[0]]).join(' und ')+(fest.length>1?' bleiben':' bleibt')+' liegen. ':'';
    const ab=frei.map(([f])=>'Hebe den '+wen(f)+' ab. ');
    const stellen=neu.map(([f,n,r])=>{
      const alt=von.find(q=>q[0]===f);
      return (alt?'Führe den '+wen(f)+' von Saite '+alt[1]+' zu':'Setze den '+wen(f)+' auf')+' Saite '+n+' im '+r+'. Bund.';
    });
    const kurz=!fest.length&&neu.length>1?'Löse den Druck. Bereite die neue Form knapp über den Saiten vor. ':'';
    return {kurz:(basis+kurz+(kurz?'':stellen[0]||ab[0]||'')).trim(),alles:basis+ab.join('')+stellen.join(' ')};
  }
  function ansage(a,b){
    if(b.art!=='griff')return tipp(a,b);
    const anfang=a?.art==='griff'?a:null;
    if(anfang?.name===b.name)return tipp(a,b);
    const weg=fingerweg(anfang,b).alles;
    const bass=griff(b)[0][0];
    const rechts=b.auf?'Von Saite 1 aufwärts bis Saite '+bass+'.':
      'Ab Saite '+bass+' abwärts bis zur hohen e-Saite.';
    return AkkordOhr.name(b.name)+'. '+weg+' '+rechts;
  }
  function tipp(a,b){
    if(b.art==='schlag')return anweisung(b)+'. Lass die Hand sofort zurückfedern.';
    if(a.art==='griff'&&b.art==='griff'){
      if(a.name===b.name)return 'Halte '+b.name+' liegen. '+(a.auf===true&&b.auf===false||a.auf===false&&b.auf===true?
        'Kehre nach dem Anschlag die Richtung um.':'Lass das Handgelenk nach jedem Anschlag locker zurückschwingen.');
      if(a.name==='Em'&&b.name==='Am')return 'Mittel- und Ringfinger eine Saite Richtung hohe e-Saite versetzen. Zeigefinger auf Saite 2, Bund 1.';
      if(a.name==='Am'&&b.name==='Em')return 'Zeigefinger lösen. Mittel- und Ringfinger zusammen eine Saite zur tiefen E-Saite versetzen.';
      return fingerweg(a,b).kurz;
    }
    if(b.art==='griff')return 'Bereite '+AkkordOhr.name(b.name)+' vor. Starte auf Saite '+(b.auf?1:griff(b)[0][0])+'.';
    if(b.haltung)return (a.haltung?.name===b.haltung.name||a.name===b.haltung.name?'Lass '+AkkordOhr.name(b.haltung.name)+' liegen. ':'Greife '+AkkordOhr.name(b.haltung.name)+'. ')+'Zupfe Saite '+b.saite+' mit dem '+zupfer(b)+'.';
    if(a.art==='ton'&&a.saite===b.saite){
      if(a.bund===b.bund&&b.saite<=3&&zupfer(a)===zupfer(b))return 'Bleib auf Saite '+b.saite+'. Zupfe beide Töne mit dem '+zupfer(b)+'.';
      if(a.bund===b.bund&&b.saite<=3)return 'Bleib auf Saite '+b.saite+'. Wechsle rechts zwischen '+zupfer(a)+' und '+zupfer(b)+'.';
      if(b.bund===0)return 'Löse die Kuppe gerade nach oben. Spiel die Saite leer.';
      if(a.bund===b.bund)return 'Bleib auf Saite '+b.saite+'. Rolle den Daumen nach jedem Ton locker zurück.';
      if(Math.abs(b.bund-a.bund)>=5&&a.bund)return 'Löse zuerst den Druck. Führe die ganze Hand bis zum '+b.bund+'. Bund.';
    }
    const f=lage(b).find(p=>p[1]===b.saite)?.[0];
    return (b.bund&&f?finger[f]+' auf Saite '+b.saite+', Bund '+b.bund+'. ':
      'Spiel die '+saite[b.saite]+'-Saite '+(b.bund?'im '+b.bund+'. Bund':'leer')+'. ')+'Zupfe mit dem '+zupfer(b)+'.';
  }
  function vorschlag(liste){
    let best=0,max=-Infinity;
    for(let i=0;i<liste.length-1;i++){
      const a=liste[i].k,b=liste[i+1].k,abstand=liste[i+1].zeit-liste[i].zeit;
      let arbeit=a.art!==b.art?2.2:a.name===b.name?.45:1.2;
      if(a.art==='griff'&&b.art==='griff'){
        const von=lage(a);
        arbeit+=lage(b).filter(p=>!von.some(q=>p[0]===q[0]&&p[1]===q[1]&&p[2]===q[2])).length;
      }
      if(a.art==='ton'&&b.art==='ton')arbeit+=Math.abs(b.saite-a.saite)*.3+(a.bund&&b.bund?Math.abs(b.bund-a.bund)*.24:0);
      const wert=arbeit/Math.max(.17,abstand)**.65;
      if(wert>max){best=i;max=wert}
    }
    return best;
  }
  return Object.freeze({planen,griff,klang,ort,anweisung,tipp,ansage,strich,vorschlag});
})();
