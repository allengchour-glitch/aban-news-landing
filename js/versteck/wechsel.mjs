import {gruppenrunde} from "./gruppenrunde.mjs?v=fe415895b68a";
// Der Gruppenkanal bleibt offen. Pro Paar bekommt der vorhandene
// Arcade-Spielwechsel nur die Nachrichten der beiden zugehörigen Plätze.
export function wechsel(istHost, ich, netz, stop, fehler) {
  let feld, aktiv, stand, kanal, empfang, verlassen, mehr;
  function schliessen(){
    aktiv=null;
    feld?.ende();feld=null;
    mehr?.stop();mehr=null;
    kanal?.dispose();
    kanal=empfang=stand=null;
  }
  function ende(){
    if(!aktiv)return;
    const id=verlassen=aktiv;
    schliessen();
    if(istHost())stop();
    else netz()?.senden({ende:id});
  }
  function lesen(m){
    if(!aktiv||m.spiel!==aktiv)return;
    if(feld)feld.lesen(m.d);
    else if(mehr)mehr.lesen(m);
    else empfang?.(m.d);
  }
  function weiter(von,m){
    const i=stand?.paar.indexOf(von)??-1;
    if(i<0 || m?.spiel!==aktiv)return;
    if(feld)return feld.eingabe(i,m.d);
    if(stand.tische){
      const tisch=stand.tische.find(t=>t.ids.includes(von));
      if(!tisch)return;
      // Absender und Empfänger werden vom Raum vorgegeben.
      const platz=tisch.ids.indexOf(von);
      const an=tisch.ids[platz?0:m.ziel];
      if(!an || an===von || !tisch.ids.includes(an))return;
      const paket={spiel:aktiv,von:platz,d:m.d};
      if(an==="host")lesen(paket);
      else netz()?.an(an,paket);
      return;
    }
    const an=stand.paar[i^1];
    if(an==="host")lesen(m);
    else if(an)netz()?.an(an,{spiel:aktiv,d:m.d});
  }
  function senden(d){
    if(!aktiv||stand.tische)return;
    const m={spiel:aktiv,d};
    if(istHost())weiter("host",m);
    else netz()?.senden(m);
  }
  function anzeigen(w){
    const i=Array.isArray(w?.paar)?w.paar.indexOf(ich()):-1;
    // Alte Zustände unterwegs dürfen eine beendete Runde nicht erneut öffnen.
    if(i<0)verlassen=null;
    if(w && verlassen===w.id)return;
    if(i>=0 && w.alle && Number.isSafeInteger(w.id) && window.KoopRaum.titel(w.key) &&
       Array.isArray(w.namen) && w.namen.length===w.paar.length && w.paar.length<=12){
      if(aktiv===w.id){stand=w;feld?.abgleich(w);return}
      schliessen();stand=w;aktiv=w.id;
      feld=gruppenrunde(w,i,istHost(),d=>netz()?.senden({spiel:w.id,d}),
        (d,nur)=>{for(const id of stand.paar)if(id&&id!=="host"&&(nur==null||stand.paar[nur]===id))netz()?.an(id,{spiel:w.id,d})},ende);
      return;
    }
    const tisch=Array.isArray(w?.tische)?w.tische.find(t=>Array.isArray(t?.ids)&&t.ids.includes(ich())):null;
    const muster=w?.key==="rift"?/^[A-HJ-NP-Z]{6}$/:/^[A-HJ-NP-Z]{4}$/;
    const bereit=i>=0 && Number.isSafeInteger(w.id) && window.KoopRaum?.titel(w.key) &&
      w.key!=="versteck" && (w.tische ? tisch && window.KoopRaum.vierer(w.key) &&
        muster.test(tisch.code) : w.paar[i^1]);
    if(!bereit){
      if(aktiv)schliessen();
      return;
    }
    if(w.id===aktiv){stand=w;mehr?.abgleich(tisch);return}
    schliessen();
    stand=w;
    aktiv=w.id;
    const gast=tisch?tisch.ids[0]!==ich():i%2===1;
    const verbinden=()=>{
      if(!mehr)mehr=mehrkanal(tisch,ich(),(ziel,d)=>{
        const paket={spiel:aktiv,ziel,d:structuredClone(d)};
        if(istHost())weiter("host",paket);
        else netz()?.senden(paket);
      },ende);
      return mehr.sitzung;
    };
    const draht={
      mehr:verbinden,
      tisch:tisch?.code,
      gruppe:w.key, wechseln:istHost(), role:gast?"join":"host", status:"connected", code:"TEAM",
      send:senden,sendFast:senden,onMessage:f=>{empfang=f},onStatus:()=>{},
      zurGruppe:ende,fehler
    };
    kanal=window.KoopAnbinden(draht);
    if(!gast && !tisch)kanal.vorschlag(w.key);
  }
  return {anzeigen,weiter,lesen,get aktiv(){return aktiv}};
}

// Dieselbe Sitzplatz-Schnittstelle wie MP.mehrHost und MP.joinMehr.
// Gäste melden sich erst nach dem Laden an. Ein langsames Gerät hält
// bereits verbundene Geräte nicht auf.
function mehrkanal(tisch,id,sende,ende){
  const platz=tisch.ids.indexOf(id), gast=platz!==0, da=new Set();
  const eingang=[],status=[];
  let geschlossen=false;
  let fertig,timer;
  const post=m=>eingang.forEach(f=>f(m));
  const an=(k,d)=>sende(k,{daten:d});
  const alle=(d,ausser)=>da.forEach(k=>{if(k!==ausser)an(k,d)});
  const sitzung={
    code:tisch.code,platz,role:gast?"join":"host",multi:true,max:4,
    status:gast?"connecting":"waiting",ready:new Promise(r=>fertig=r),
    onMessage:f=>eingang.push(f),onStatus:f=>status.push(f),
    gaeste:()=>[...da],
    send:d=>gast?an(0,d):alle(d),sendAn:an,sendAusser:(k,d)=>alle(d,k),
    close:()=>queueMicrotask(()=>{if(!geschlossen)ende()})
  };
  sitzung.sendFast=sitzung.send;
  sitzung.sendFastAn=an;
  sitzung.sendFastAusser=sitzung.sendAusser;
  function verbunden(){
    if(sitzung.status==="connected")return;
    sitzung.status="connected";
    status.forEach(f=>f("connected"));
    fertig(sitzung);
  }
  if(gast){
    timer=setInterval(()=>sende(0,{bereit:true}),750);
    sende(0,{bereit:true});
  }
  return {
    sitzung,stop:()=>{geschlossen=true;clearInterval(timer)},
    abgleich(t){
      if(!gast)for(const k of da)if(!t.ids[k]){
        da.delete(k);
        post({t:"__weg",_von:k});
      }
    },
    lesen({von,d}){
      if(gast && von===0 && d?.ok){
        clearInterval(timer);
        verbunden();
      }else if(!gast && von>0 && d?.bereit){
        sende(von,{ok:true});
        if(!da.has(von)){
          da.add(von);
          post({t:"__da",_von:von});
          verbunden();
        }
      }else if(d?.daten && typeof d.daten==="object"){
        if(gast && von===0)post(d.daten);
        else if(!gast&&da.has(von))post({...d.daten,_von:von});
      }
    }
  };
}
