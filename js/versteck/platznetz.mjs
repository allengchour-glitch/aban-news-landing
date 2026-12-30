import {sprache} from "./netz.mjs?v=916f9efd790f";

// Jeder Gast ist für die eigene Figur zuständig. Niemand muss den Platz offen halten.
export function platznetz(online,stand,empfang,weg,status,hinweis,fehlstart){
  const id="aban-city-"+online.stadt;
  const peer=new Peer(id,AbanNet.options({debug:0}));
  const stimme=sprache(peer,status);
  const verbindungen=new Map(),fristen=new Map();
  let aus=false,bereit=false,letzteSuche=0,letzteDaten="",zuletzt=0;
  const endeWache=AbanNet.watch(peer,{status:ok=>hinweis(ok?"":"Verbindung wird erneuert …")});
  const adressen=new Map();
  function senden(c,d){
    if(c.open&&(c.dataChannel?.bufferedAmount||0)<32768){try{c.send(d)}catch{c.close()}}
  }
  function trennen(k){
    const v=verbindungen.get(k);
    if(!v)return;
    verbindungen.delete(k);
    weg(k);
    v.c.close();
    ton();
  }
  function ton(){
    stimme.sprechen([...verbindungen].filter(([,v])=>v.mikro&&v.c.open).map(([k])=>k));
  }
  function anschliessen(c){
    const k=c.peer;
    if(aus||verbindungen.has(k)||!adressen.has(k)){c.close();return}
    const v={c,seit:Date.now(),mikro:false};
    verbindungen.set(k,v);
    const aktuell=()=>verbindungen.get(k)===v;
    const schluss=()=>{if(aktuell())trennen(k)};
    c.on("error",schluss);
    c.on("close",schluss);
    c.on("open",()=>{if(aktuell())senden(c,stand())});
    c.on("data",m=>{
      if(!aktuell()||!m||!adressen.has(k))return;
      if(m.ende===true)return schluss();
      const jetzt=Date.now();
      if(jetzt-(v.vorher||0)<32)return;
      v.vorher=jetzt;
      if(!empfang(k,adressen.get(k),m))return;
      if(!v.angekommen)senden(c,stand());
      v.angekommen=true;
      v.seit=jetzt;
      v.mikro=m.mikro===true;
      ton();
    });
    if(c.open)senden(c,stand());
  }
  peer.on("connection",c=>{
    if(!/^aban-city-[a-f0-9]{32}$/.test(c.peer)||c.peer>=id||aus){c.close();return}
    if(adressen.has(c.peer))anschliessen(c);
    else{
      // Die erste Anfrage kann vor dem nächsten Abruf der Online-Liste ankommen.
      c.close();
      if(Date.now()-letzteSuche>6000){letzteSuche=Date.now();online.auffrischen()}
    }
  });
  function abgleich(){
    adressen.clear();
    for(const p of online.leute||[]){
      if(!p.self&&p.stadt!==online.stadt&&/^[a-f0-9]{32}$/.test(p.stadt))
        adressen.set("aban-city-"+p.stadt,p);
    }
    for(const k of verbindungen.keys())if(!adressen.has(k))trennen(k);
    for(const k of fristen.keys())if(!adressen.has(k))fristen.delete(k);
    verbinden();
  }
  function verbinden(){
    if(aus||!peer.open||document.hidden)return;
    const jetzt=Date.now();
    for(const [k,v] of verbindungen)if(jetzt-v.seit>16000)trennen(k);
    let offen=0;
    for(const k of adressen.keys()){
      if(k<=id||verbindungen.has(k)||fristen.get(k)>jetzt)continue;
      fristen.set(k,jetzt+6000);
      anschliessen(peer.connect(k,{reliable:true}));
      if(++offen===4)break;
    }
    ton();
  }
  const startfrist=setTimeout(()=>{if(!bereit&&!aus)fehlstart()},15000);
  peer.on("open",()=>{clearTimeout(startfrist);bereit=true;hinweis("");abgleich()});
  peer.on("error",e=>{
    if(!bereit&&!aus)fehlstart();
    if(e.type==="peer-unavailable"){
      for(const [k,v] of verbindungen)if(!v.c.open&&e.message?.includes(k)){
        fristen.set(k,Date.now()+24000);trennen(k);
      }
    }
  });
  const kontrolle=setInterval(verbinden,1600);
  const takt=setInterval(()=>{
    if(document.hidden||!verbindungen.size)return;
    const d=stand(),daten=JSON.stringify(d);
    if(daten===letzteDaten&&Date.now()-zuletzt<3200)return;
    zuletzt=Date.now();letzteDaten=daten;
    for(const {c} of verbindungen.values())senden(c,d);
  },100);
  abgleich();
  return {stimme,abgleich,ende(){
    aus=true;
    clearTimeout(startfrist);clearInterval(kontrolle);clearInterval(takt);
    stimme.ende();endeWache();
    for(const [k,v] of verbindungen){senden(v.c,{ende:true});trennen(k)}
    peer.destroy();
  }};
}
