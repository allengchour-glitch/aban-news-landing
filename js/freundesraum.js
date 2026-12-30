// Ein gespeicherter Platz pro Arcade-Profil und Gerät. Der Schlüssel steht nie in einer URL.
window.Freundesraum=(()=>{
  const el=id=>document.getElementById(id);
  const key=()=>{
    try{return "duoPlatz1."+(JSON.parse(localStorage.getItem("abanProfile"))?.aktiv||"gast")}
    catch{return "duoPlatz1.gast"}
  };
  const valid=id=>typeof id==="string"&&/^[a-f0-9]{32}$/.test(id);
  function lesen(){
    try{
      const d=JSON.parse(localStorage.getItem(key()));
      if(valid(d?.raum)&&typeof d.gast==="boolean"&&typeof d.name==="string")return d;
    }catch{}
  }
  function aktiv(an){
    try{
      if(an)sessionStorage.setItem("duoAktiv",key());
      else sessionStorage.removeItem("duoAktiv");
    }catch{}
  }
  function zurueck(){
    try{return sessionStorage.getItem("duoAktiv")===key()&&performance.getEntriesByType("navigation")[0]?.type==="reload"}
    catch{return false}
  }
  function karte(){
    const d=lesen(),link=el("duoZurueck");
    if(!link)return;
    link.hidden=!d;
    if(d)link.textContent="Freundesraum · "+d.name;
    if(el("duoLoeschen"))el("duoLoeschen").hidden=!d;
  }
  if(el("duoLoeschen"))el("duoLoeschen").onclick=()=>{
    if(!confirm("Raum und privaten Verlauf auf diesem Gerät löschen?"))return;
    try{localStorage.removeItem(key());aktiv(false);karte()}catch{}
  };
  karte();
  addEventListener("pageshow",karte);
  addEventListener("storage",karte);
  if(el("duoChat"))document.documentElement.append(el("duoChat"));
  function binden(s,d,name,wieder){
    const profil=key(),gast=s.role!=="host";
    let platz=d?.fest?d:null,bereit=false,partner=false,angebot="",weg=false;
    const taste=el("duoMerken"),info=el("duoInfo"),chat=el("duoChat"),log=el("duoLog");
    let zeilen=Array.isArray(platz?.verlauf)?platz.verlauf.slice(-40):[],neu=0;
    const senden=m=>s.send({type:"duo1",...m});
    // Ein Handy kann den Tab beenden, während der alte Datenkanal noch offen aussieht.
    let zuletzt=Date.now(),taktUm=zuletzt,probeAb=0,tipptBis=0,wegBis=0,letzteTaste=0;
    const anzeige=()=>{
      const text=Date.now()<wegBis?name()+" ist kurz weg":Date.now()<tipptBis?name()+" schreibt …":"";
      el("duoStand").textContent=el("duoHinweis").textContent=text;
    };
    function puls(frage=false){
      if(weg||s.status!=="connected")return;
      senden({pause:document.hidden,frage});
    }
    function sichtbar(){
      zuletzt=taktUm=Date.now();probeAb=0;puls(!document.hidden);if(!document.hidden)zeichnen();
    }
    document.addEventListener("visibilitychange",sichtbar);
    const takt=setInterval(()=>{
      if(document.hidden||s.status!=="connected")return;
      const jetzt=Date.now();
      // Auf dem Handy können Timer vor dem Aufwach-Ereignis nachlaufen.
      // Erst eine Antwort anfordern, bevor wir den laufenden Raum verlassen.
      if(jetzt-taktUm>8000){zuletzt=jetzt;probeAb=0}
      taktUm=jetzt;
      if(platz&&jetzt-zuletzt>24000&&jetzt>wegBis){
        if(!probeAb)probeAb=jetzt;
        if(jetzt-probeAb>=16000){
          zuletzt=jetzt;probeAb=0;wieder();
        }else puls(true);
      }else puls();
    },4000);
    const tippen=()=>{
      if(Date.now()-letzteTaste>1500&&s.status==="connected"){
        letzteTaste=Date.now();senden({tippt:true});
      }
    };
    el("duoInput").oninput=el("message").oninput=tippen;
    let warten;
    function signal(m){
      zuletzt=Date.now();probeAb=0;
      if(m.frage===true)puls();
      if(m.pause!==undefined)wegBis=m.pause?Date.now()+120000:0;
      if(m.tippt)tipptBis=Date.now()+3600;
      clearTimeout(warten);
      anzeige();warten=setTimeout(anzeige,3800);
    }
    function sichern(){
      if(!platz||profil!==key())return;
      try{
        if(lesen()?.raum!==platz.raum)return;
        localStorage.setItem(profil,JSON.stringify({...platz,verlauf:zeilen}));
      }catch{info.textContent="Verlauf nur für diese Runde."}
    }
    // Nur tatsächlich angezeigte Nachrichten bestätigen, auch nach einem App-Wechsel.
    const sichtbarGelesen=new IntersectionObserver(einträge=>{
      if(weg||document.hidden||s.status!=="connected")return;
      for(const e of einträge){
        const id=e.target.dataset.brief;
        if(!e.isIntersecting||!e.target.isConnected||!id)continue;
        if(chat.open!==chat.contains(e.target)||(!chat.open&&document.querySelector("dialog[open]")))continue;
        const z=zeilen.find(q=>q.id===id&&!q.eigen);
        if(z&&!z.bestaetigt){z.bestaetigt=true;senden({gesehen:id})}
      }
    });
    function zeichnen(){
      sichtbarGelesen.disconnect();
      log.replaceChildren();
      const lobby=el("log");lobby.replaceChildren();
      for(const z of zeilen){
        const line=document.createElement("div");
        line.textContent=new Date(z.um).toLocaleTimeString("de-DE",{hour:"2-digit",minute:"2-digit"})+" · "+z.name+" · "+z.text;
        if(z.eigen&&z.bestaetigt)line.append(" ✓✓");
        lobby.append(line);
        const p=document.createElement("p"),b=document.createElement("strong");
        b.textContent=z.name+" · "+new Date(z.um).toLocaleTimeString("de-DE",{hour:"2-digit",minute:"2-digit"});
        if(z.eigen&&z.bestaetigt)b.append(" · Gesehen");
        p.append(b,document.createTextNode(z.text));log.append(p);
        if(z.id&&!z.eigen&&!z.bestaetigt){
          for(const n of [p,line]){n.dataset.brief=z.id;sichtbarGelesen.observe(n)}
        }
      }
      lobby.scrollTop=lobby.scrollHeight;log.scrollTop=log.scrollHeight;
      el("privatAuf").textContent=neu?"Privater Chat · "+neu:"Privater Chat";
      el("duoText").textContent=neu?"Chat · "+neu:"Chat";
    }
    function schreiben(text){
      if(s.status!=="connected")return;
      const id=crypto.randomUUID();
      s.send({type:"chat",text,id});zeile("Du",text,true,id);
    }
    function zeile(von,text,eigen,id){
      if(typeof id!=="string"||!/^[a-f0-9-]{36}$/.test(id))id=undefined;
      tipptBis=0;anzeige();
      zeilen.push({name:von,text,um:Date.now(),id,eigen});
      if(zeilen.length>40)zeilen.shift();
      if(!eigen&&!chat.open&&window.KoopRaum.spiel)neu++;
      zeichnen();sichern();
    }
    function malen(){
      el("privatAuf").hidden=s.status!=="connected";
      taste.hidden=!!platz||s.status!=="connected";
      taste.textContent=bereit?"Anfrage zurückziehen":partner?"Raum ebenfalls speichern":"Raum speichern";
      info.textContent=platz?"Gespeichert · 40 Nachrichten auf diesem Gerät":bereit?"Warte auf Zustimmung …":
        partner?name()+" möchte diesen Raum speichern.":s.status==="connected"?"Ihr beide bestätigt. Bis zu 40 Nachrichten bleiben auf diesem Gerät.":"";
      el("duoSenden").disabled=s.status!=="connected";
    }
    function speichern(){
      if(platz||!bereit||!partner||!valid(angebot)||profil!==key())return;
      zuletzt=Date.now();
      const daten={raum:angebot,gast,name:name(),verlauf:zeilen};
      try{localStorage.setItem(profil,JSON.stringify(daten))}
      catch{info.textContent="Raum konnte nicht gespeichert werden.";return}
      platz=daten;aktiv(true);karte();malen();
    }
    taste.onclick=()=>{
      if(platz||s.status!=="connected")return;
      if(!bereit&&lesen()&&!confirm("Bisherigen Freundesraum und lokalen Verlauf ersetzen?"))return;
      bereit=!bereit;
      if(!gast&&bereit&&!angebot)angebot=crypto.randomUUID().replaceAll("-","");
      senden({bereit,angebot:gast?"":angebot});
      malen();speichern();
    };
    s.onMessage(m=>{
      if(weg)return;
      if(m?.type!=="duo1"){zuletzt=Date.now();probeAb=0;return}
      signal(m);
      if(typeof m.gesehen==="string"){
        const z=zeilen.find(q=>q.eigen&&q.id===m.gesehen);
        if(z&&!z.bestaetigt){z.bestaetigt=true;zeichnen();sichern()}
      }
      if(platz&&m.neu===true)wieder();
      if(platz||typeof m.bereit!=="boolean")return;
      partner=m.bereit;
      if(gast&&valid(m.angebot))angebot=m.angebot;
      malen();speichern();
    });
    s.onStatus(st=>{
      if(weg)return;
      zuletzt=Date.now();
      if(st!=="connected"){bereit=partner=false;angebot=""}
      malen();
    });
    // Die beiden Extras können bei einem Netzwechsel einzeln fehlen.
    // Der private Raum muss auch dann vollständig verbunden bleiben.
    const mitPokal=typeof window.duoPokal==="function"&&el("duoPokal");
    const mitTon=typeof window.duoAudio==="function"&&el("notizStart");
    if(!mitTon&&el("notizStart"))el("notizStart").hidden=true;
    const pokalAus=mitPokal&&window.duoPokal(s,()=>platz,liste=>{
      if(platz){platz.pokal=liste;sichern()}
    },name);
    const tonAus=mitTon&&window.duoAudio(s,()=>{
      if(!chat.open)neu++;
      zeichnen();
    });
    el("privatAuf").onclick=el("duoText").onclick=()=>{
      neu=0;chat.showModal();zeichnen();
    };
    el("duoZu").onclick=()=>chat.close();
    for(const b of el("duoEmoji").children)b.onclick=()=>{
      if(s.status!=="connected")return;
      const text=b.textContent;
      schreiben(text);
    };
    el("duoForm").onsubmit=e=>{
      e.preventDefault();
      const text=el("duoInput").value.trim();
      if(!text||s.status!=="connected")return;
      schreiben(text);el("duoInput").value="";
    };
    el("duoWechsel").onclick=()=>window.KoopRaum.auswahl();
    if(platz)aktiv(true);
    malen();zeichnen();
    return {zeile,schreiben,platz:()=>platz,stop(){
      sichtbarGelesen.disconnect();if(pokalAus)pokalAus();if(tonAus)tonAus();clearInterval(takt);clearTimeout(warten);
      document.removeEventListener("visibilitychange",sichtbar);
      tipptBis=wegBis=0;anzeige();
      weg=true;chat.close();log.replaceChildren();el("duoInput").value="";
    }};
  }
  return {lesen,aktiv,zurueck,binden,karte};
})();
