// Eine Runde pro Gruppe. Der Gruppenhost ordnet jede Aktion ihrem Sitz zu.
import {arena} from "./arena.mjs?v=8e8a7e5e56eb";
const wettkampf={wort:"wort-des-tages",bruecke:"wortbruecke",sprung:"neon-jump",racer:"neon-racer"};
function element(el,tag,text){
  const n=document.createElement(tag);
  if(text)n.textContent=text;
  el.append(n);
  return n;
}
export function gruppenrunde(w,ich,host,senden,verteilen,verlassen){
  const key=w.key,mini=window.MixCatalog.some(m=>m.s===key),lauf=Object.hasOwn(wettkampf,key);
  const wurzel=element(document.documentElement,"section");
  wurzel.id="gruppenrunde";
  const kopf=element(wurzel,"header");
  element(kopf,"button",host?"Spiel wechseln":"Zur Gruppe").onclick=verlassen;
  const titel=element(kopf,"strong",window.KoopRaum.titel(key));
  const leute=element(kopf,"button","Gruppe");
  const feld=element(wurzel,"main");
  const liste=element(wurzel,"aside");
  liste.hidden=true;
  const hinweis=element(feld,"output","Warte auf die Gruppe …");
  const aktiv=()=>w.paar.map((id,i)=>id?i:-1).filter(i=>i>=0);
  const bereit=new Set(),eingaben=[],anzahl=[],punkte=[],team=w.paar.map((_,i)=>i%2+1);
  let geladen=false;
  let los=false,aus=false,n=0,frame,spiel,takt,start,letzteListe="",empfang;
  function rang(){
    const ids=aktiv();
    const fertig=lauf&&ids.every(i=>punkte[i]?.ende);
    if(lauf)ids.sort((a,b)=>(punkte[b]?.wert??-2)-(punkte[a]?.wert??-2));
    if(mini)ids.sort((a,b)=>team[a]-team[b]);
    const zeilen=ids.map(i=>{
      const p=punkte[i];
      let zahl="";
      if(p)zahl=p.wert<0?"–":key==="racer"?p.zahl+" m":key==="sprung"&&p.ende?((100000000-p.wert)/100).toFixed(2)+" s":p.zahl+(p.ende?(p.wert?" ✓":" ×"):"");
      return [i,(mini?"Team "+team[i]+" · ":"")+(i===ich?"Du":w.namen[i]),zahl];
    });
    const sig=JSON.stringify([fertig,zeilen]);
    if(sig===letzteListe)return;
    letzteListe=sig;
    leute.textContent=mini?"Team "+team[ich]:lauf?"Rangliste":"Gruppe · "+ids.length;
    liste.replaceChildren();
    element(liste,"h3",fertig?"Ergebnis":mini?"Gemeinsame Steuerung":lauf?"Rangliste":"Mitspieler");
    for(const [i,name,zahl] of zeilen){
      const r=element(liste,"div");
      if(i===ich)r.className="eigen";
      element(r,"span",name);element(r,"b",zahl);
    }
    if(fertig){liste.hidden=false;titel.textContent="Runde beendet"}
    element(liste,"button","Schließen").onclick=()=>liste.hidden=true;
  }
  leute.onclick=()=>liste.hidden=!liste.hidden;
  function aktion(d){
    if(aus)return;
    if(d.t==="bereit")geladen=true;
    if(host)eingabe(ich,d);
    else senden(d);
  }
  // Nach einem vollen Sendepuffer nochmals beim Gruppenhost anmelden.
  const melden=setInterval(()=>{if(geladen&&!los&&!host)aktion({t:"bereit"})},1200);
  function lesen(d){
    if(aus||!d)return;
    if(d.t==="los"&&!los){
      los=true;clearInterval(melden);hinweis.remove();
      if(frame)frame.inert=false;
      start?.();
    }else if(d.t==="tick"&&mini)empfang?.(d);
    else if(d.t==="rang"&&lauf){punkte[d.i]=d.p;rang()}
    else if(d.t==="feld")spiel?.lesen(d.z);
    else if(d.t==="teams"&&mini){
      team.splice(0,team.length,...d.team);
      frame?.contentWindow?.DuoClock?.seite?.(team[ich]);
      rang();
    }
  }
  function alle(d){verteilen(d);lesen(d)}
  function pruefen(){
    if(!host||los||!aktiv().every(i=>bereit.has(i)))return;
    alle({t:"los"});
    if(mini)takt=setInterval(()=>{
      anzahl.length=0;
      alle({t:"tick",n:++n,a:eingaben.splice(0)});
    },1000/30);
  }
  function eingabe(i,d){
    if(!host||aus||!w.paar[i]||!d)return;
    if(d.t==="bereit"){bereit.add(i);pruefen();return}
    if(!los)return;
    if(mini&&d.t==="key"&&Array.isArray(d.a)&&d.a.length===4&&d.a.every(Number.isFinite)&&
      eingaben.length<64&&!(anzahl[i]>=10)){
      anzahl[i]=(anzahl[i]||0)+1;
      eingaben.push([team[i],...d.a]);
    }else if(lauf&&d.t==="wert"&&!punkte[i]?.ende&&Number.isSafeInteger(d.wert)&&Number.isSafeInteger(d.zahl)){
      alle({t:"rang",i,p:{wert:d.wert,zahl:d.zahl,ende:!!d.ende}});
    }else if(d.t==="aktion")spiel?.eingabe(i,d.a);
  }
  function format(){
    if(!mini)return;
    const k=Math.min(feld.clientWidth/390,feld.clientHeight/720);
    frame.style.transform="translate(-50%,-50%) scale("+k+")";
  }
  if(mini||lauf){
    frame=document.createElement("iframe");
    frame.title=window.KoopRaum.titel(key);
    frame.inert=true;
    if(mini)frame.className="klein";
    frame.onload=()=>{
      if(aus)return;
      const f=frame.contentWindow;
      try{
        f.document.addEventListener("click",e=>{
          const link=e.target.closest?.("a[href]");
          if(link && /^\/(mini)?spiele(\.html)?\/?$/.test(link.pathname)){
            e.preventDefault();e.stopImmediatePropagation();verlassen();
          }
        },true);
        if(mini){
          let status;
          f.KoopStart({team:true,role:team[ich]===1?"host":"join",send:d=>{if(d.t==="key")aktion(d)},
            onMessage:g=>empfang=g,onStatus:g=>status=g},w.id);
          start=()=>status("connected");
        }else{
          for(const p of f.document.querySelectorAll(".lead")){
            if(p.textContent.startsWith("Duell ·"))p.textContent=p.textContent.replace("Duell ·","Gruppe ·");
          }
          f.duellStand=p=>aktion({t:"wert",wert:p.wert,zahl:p.zahl||0,ende:p.ende});
          start=()=>{f.duellStart?.();f.duellStand({wert:0})};
        }
        format();aktion({t:"bereit"});
      }catch{hinweis.textContent="Spiel konnte nicht geladen werden. Bitte zurück zur Gruppe."}
    };
    frame.src=(mini?"/minispiele/"+key:"/"+wettkampf[key])+"?duo=1&seed="+(w.id>>>0);
    feld.prepend(frame);format();
    addEventListener("resize",format);
  }else{
    spiel=arena(feld,key,ich,host,aktiv,w.namen,a=>aktion({t:"aktion",a}),(z,nur)=>verteilen({t:"feld",z},nur));
    start=spiel.start;
    queueMicrotask(()=>aktion({t:"bereit"}));
  }
  rang();
  return {lesen,eingabe,abgleich(neu){
    w=neu;
    if(host&&mini){
      const ids=aktiv();
      if(ids.every(i=>team[i]===team[ids[0]])){
        team[ids.at(-1)]=3-team[ids[0]];
        alle({t:"teams",team:[...team]});
      }
    }
    pruefen();rang();
  },ende(){
    aus=true;clearInterval(melden);clearInterval(takt);spiel?.ende();removeEventListener("resize",format);wurzel.remove();
  }};
}
