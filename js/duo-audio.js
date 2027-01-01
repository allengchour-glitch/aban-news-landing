// Kurze Sprachnachrichten über den privaten Datenkanal. Kein Upload und kein Autoplay.
window.duoAudio=(wire,melden)=>{
  const el=id=>document.getElementById(id);
  const start=el("notizStart"),ab=el("notizAbbruch"),los=el("notizSenden");
  const status=el("notizStatus"),player=el("notizProbe"),liste=el("notizListe");
  let aufnahme,timer,nr=0,daten,zu=false,wartet=false;
  const mime=["audio/webm","audio/mp4","audio/ogg"];
  const max=145000;
  function ui(){
    const aktiv=aufnahme?.state==="recording";
    start.textContent=aktiv?"Stopp":wartet?"Warte …":"Sprachnachricht";
    start.disabled=wartet||wire.status!=="connected";
    start.hidden=!!daten;
    ab.hidden=!(aktiv||wartet||daten);
    los.hidden=player.hidden=!daten;
  }
  function leeren(){
    nr++;clearTimeout(timer);
    if(aufnahme?.state==="recording")aufnahme.stop();
    aufnahme?.stream.getTracks().forEach(t=>t.stop());
    aufnahme=null;wartet=false;daten=null;player.pause();
    player.removeAttribute("src");player.load();
    status.textContent="";ui();
  }
  function eintrag(autor,src){
    const zeile=document.createElement("div"),ton=document.createElement("audio");
    ton.controls=true;ton.preload="none";ton.src=src;
    zeile.append(autor+" · "+new Date().toLocaleTimeString("de-DE",{hour:"2-digit",minute:"2-digit"}),ton);
    liste.prepend(zeile);
    while(liste.childElementCount>4)liste.lastChild.remove();
  }
  start.onclick=async()=>{
    if(aufnahme?.state==="recording"){aufnahme.stop();return}
    if(zu||wartet||wire.status!=="connected")return;
    leeren();
    const id=nr;
    wartet=true;ui();
    try{
      const stream=await navigator.mediaDevices.getUserMedia({audio:true});
      if(id!==nr||zu){stream.getTracks().forEach(t=>t.stop());return}
      try{
        const format=mime.find(t=>MediaRecorder.isTypeSupported(t)&&player.canPlayType(t));
        if(!format)throw Error();
        const recorder=aufnahme=new MediaRecorder(stream,{mimeType:format,audioBitsPerSecond:32000});
        const teile=[];
        recorder.ondataavailable=e=>teile.push(e.data);
        recorder.onstop=async()=>{
          stream.getTracks().forEach(t=>t.stop());
          if(id!==nr||zu)return;
          clearTimeout(timer);
          const blob=new Blob(teile,{type:format});
          if(!blob.size||blob.size>max){leeren();status.textContent="Bitte kürzer aufnehmen.";return}
          const f=new FileReader();
          f.onload=()=>{
            if(id!==nr||zu)return;
            daten=f.result;player.src=daten;status.textContent="Anhören oder senden";ui();
          };
          f.onerror=()=>{if(id===nr)leeren()};
          f.readAsDataURL(blob);
        };
        recorder.start();wartet=false;ui();
        status.textContent="Aufnahme · maximal 8 Sekunden";
        timer=setTimeout(()=>{if(recorder.state==="recording")recorder.stop()},8000);
      }catch(e){stream.getTracks().forEach(t=>t.stop());throw e}
    }catch{
      if(id!==nr)return;
      leeren();status.textContent="Aufnahme nicht möglich. Prüfe die Mikrofonfreigabe.";
    }
  };
  ab.onclick=leeren;
  los.onclick=()=>{
    if(!daten||zu||wire.status!=="connected")return;
    wire.send({type:"notiz1",src:daten});
    eintrag("Du",daten);leeren();
  };
  wire.onMessage(m=>{
    if(zu||m?.type!=="notiz1"||typeof m.src!=="string"||m.src.length>194000||
      !/^data:audio\/(?:webm|mp4|ogg);base64,[a-zA-Z0-9+/]+=*$/.test(m.src))return;
    eintrag("Empfangen",m.src);melden();
  });
  const schliessen=()=>{leeren();for(const ton of liste.querySelectorAll("audio"))ton.pause()};
  function hintergrund(){if(document.hidden)schliessen()}
  document.addEventListener("visibilitychange",hintergrund);
  el("duoChat").addEventListener("close",schliessen);
  wire.onStatus(st=>{if(!zu){if(st!=="connected")schliessen();ui()}});
  ui();
  return ()=>{
    zu=true;schliessen();liste.replaceChildren();
    document.removeEventListener("visibilitychange",hintergrund);
    el("duoChat").removeEventListener("close",schliessen);
  };
};
