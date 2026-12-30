import {sichtbar} from "./tribuene.mjs?v=1c1a1765ef5d";
const api="/api/versteck-gruppen";
const post=(d,ende=false)=>fetch(api,{
  method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(d),
  keepalive:ende,signal:ende?undefined:AbortSignal.timeout(10000)
});
export async function adresse(key){
  const hash=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(key));
  return "offen-"+Array.from(new Uint8Array(hash,0,16),x=>x.toString(16).padStart(2,"0")).join("");
}

// Nur der Gastgeber kennt den Schlüssel. Weder Chat noch Profil-IDs übertragen.
export function anzeigen(key,zustand,status){
  let letzter="",zeit=0,sendet=false,pausiert=false,abmeldung;
  async function melden(){
    if(sendet||pausiert)return;
    const s=zustand();
    const namen=s.spieler.filter(p=>p.dabei).map(p=>
      p.name.replace(/[<>&\p{Cc}\p{Cf}]/gu,"").trim().slice(0,16)||"Gast");
    const wartet=s.mix && s.spieler.some(p=>p.dabei&&!s.mix.paar.includes(p.id));
    const phase=s.mix?(wartet?"wartet":"paar"):s.phase;
    const daten={phase,live:sichtbar(s),gruppenname:s.gruppenname,logo:s.logo,spiel:s.mix?.key||s.gruppenspiel||"versteck",namen};
    const stand=JSON.stringify(daten);
    if(stand===letzter && Date.now()-zeit<24000)return;
    sendet=true;
    try{
      const res=await post({key,art:"melden",...daten});
      letzter=stand;
      status(res.ok);
    }catch{letzter=stand;status(false)}
    finally{zeit=Date.now();sendet=false}
  }
  const timer=setInterval(()=>{if(Date.now()-zeit>2000)melden()},2500);
  function abmelden(){
    pausiert=true;
    return abmeldung??=post({key,art:"ende"},true).catch(()=>{});
  }
  addEventListener("pagehide",e=>{
    if(!e.persisted)clearInterval(timer);
    if(!abmeldung){
      pausiert=true;
      const daten=new Blob([JSON.stringify({key,art:"ende"})],{type:"application/json"});
      if(!navigator.sendBeacon?.(api,daten))abmelden();
    }
  });
  addEventListener("pageshow",e=>{
    if(e.persisted){abmeldung=null;pausiert=false;zeit=0;melden()}
  });
  melden();
  return abmelden;
}

export async function raeume(){
  const res=await post({art:"liste"});
  if(!res.ok)throw Error("Gruppenliste nicht erreichbar");
  return (await res.json()).gruppen.filter(g=>/^[a-f0-9]{32}$/.test(g.id));
}
export function passend(liste,spiel){
  const rang=g=>g.phase==="wartet"?0:g.phase==="platz"?1:g.phase==="paar"?3:2;
  return liste.filter(g=>g.spiel===spiel && g.namen.length<12)
    .sort((a,b)=>rang(a)-rang(b) || a.id.localeCompare(b.id,"en"))[0];
}
export function beitreten(id){
  try{sessionStorage.setItem("versteckBeitritt",id)}catch{}
  location.assign("/versteck#offen-"+id);
}
export function gruppenliste(box){
  let stand="",aktiv=false;
  const el=(tag,t)=>{const e=document.createElement(tag);e.textContent=t;return e};
  async function laden(){
    if(document.hidden||aktiv)return;
    aktiv=true;
    try{
      const gruppen=await raeume();
      const neu=JSON.stringify(gruppen);
      if(stand===neu)return;
      const karten=[];
      for(const {namen,id,phase,spiel,gruppenname,logo,live} of gruppen){
        if(!/^[a-f0-9]{32}$/.test(id))continue;
        const voll=namen.length>=12;
        const karte=el("div",""),info=el("div","");
        const titel=window.AbanOnline?.SPIELE[spiel]?.n||"Versteck dich 3D";
        const hinweis={wartet:"Partner gesucht",paar:"Runde läuft · nächstes Paar bilden",platz:"Wartet auf euch",verstecken:"Versteckzeit",jagd:"Jagd · erst zuschauen",ende:"Rundenende"}[phase];
        info.append(el("b",gruppenname?["🏝️","🚀","🦊","🏆","🌙","🌊"][logo]+" "+gruppenname+" · "+titel:titel),el("small",namen.join(" · ")),el("small",namen.length+"/12 · "+(live&&phase==="paar"?"Live · nächste Runde mitspielen":hinweis)));
        const taste=el("button",voll?"Voll":phase==="jagd"||live&&phase==="paar"?"Zuschauen":"Beitreten");
        taste.type="button";
        taste.disabled=voll;
        taste.onclick=()=>beitreten(id);
        karte.append(info,taste);
        karten.push(karte);
      }
      box.replaceChildren(el("strong","Öffentliche Spielgruppen"),
        el("small","Beim Beitritt erscheint dein Spielname hier."),...karten);
      box.hidden=!karten.length;
      stand=neu;
      window.dispatchEvent(new CustomEvent("arcade-gruppen",{detail:gruppen}));
    }catch{box.hidden=true;stand="";window.dispatchEvent(new CustomEvent("arcade-gruppen",{detail:[]}))}
    finally{aktiv=false}
  }
  setInterval(laden,8000);
  document.addEventListener("visibilitychange",laden);
  addEventListener("pageshow",laden);
  laden();
}
