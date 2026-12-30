// Die Sprachverbindung gehört der Lobby. Nur der wechselnde Spielrahmen wird ersetzt.
window.raumStimme = function (wire) {
  const box=document.getElementById("stimme");
  const hint=document.getElementById("sprachStatus");
  const mic=document.getElementById("mikro");
  const sound=document.getElementById("hoeren");
  const end=document.getElementById("auflegen");
  const audio=new Audio();
  audio.autoplay=true;
  audio.setAttribute("playsinline","");
  const host=wire.role==="host";
  let local,pc,id,partner=false,otherMuted=false,pending=false,blocked=false,closed=false;
  let versuche=0,stabil;
  let fortsetzen=false,ruhe=false,zeit=0;
  function pause(){
    if(closed||!local||fortsetzen)return;
    const aktiv=local.enabled;
    stop();
    ruhe=!aktiv;
    fortsetzen=aktiv;
    zeit=Date.now();
    paint(ruhe?"Du bist stumm":"Sprachchat pausiert");
  }
  function weiter(){
    if(closed||document.hidden||local||pending||!fortsetzen||wire.status!=="connected")return;
    fortsetzen=false;
    if(Date.now()-zeit<180000)mic.onclick();
    else paint();
  }
  let revision=0,queue=Promise.resolve(),retry,early=[];
  const send=data=>{ if(!closed && wire.status==="connected")wire.send({type:"stimme",...data}) };
  function paint(info){
    box.hidden=closed || wire.status!=="connected";
    const muted=local && !local.enabled;
    mic.textContent=pending?"Warte …":!local?(ruhe?"Mikro an":"Sprachchat starten"):muted?"Mikro an":"Stummschalten";
    mic.disabled=pending;
    sound.hidden=end.hidden=!local;
    sound.textContent=blocked?"Ton starten":audio.muted?"Ton an":"Ton aus";
    box.classList.toggle("an",!!local && !muted);
    hint.textContent=info || (!local?(ruhe?"Du bist stumm":partner?"Dein Gegenüber ist im Sprachchat.":"Mikrofon aus"):
      muted?"Du bist stumm":!partner?"Mikro an · Warte auf dein Gegenüber":
      blocked?"Zum Hören auf Ton starten tippen":pc?.connectionState==="connected"?
      (otherMuted?"Gegenüber stumm":"Sprachchat aktiv"):"Ton verbindet …");
  }
  function reset(){
    clearTimeout(retry);clearTimeout(stabil);
    const old=pc; pc=null; id=null; early=[];
    old?.close();
    audio.srcObject=null;
    blocked=false;
  }
  function stop(note){
    ++revision;versuche=0;
    pending=false;
    local?.stop();local=null;
    reset();
    send({op:"aus"});paint(note);
  }
  function ready(){
    if(local)send({op:"bereit",muted:!local.enabled});
  }
  async function listen(){
    if(!audio.srcObject)return;
    try{await audio.play();blocked=false}catch{blocked=true}
    paint();
  }
  // Nur den Audiokanal erneuern. Das Mikro bleibt in seinem bisherigen
  // Zustand und ausschließlich der Host sendet ein neues Angebot.
  function erneuern(conn){
    if(closed||!conn||conn!==pc||!local||!partner||wire.status!=="connected")return;
    if(++versuche>2)return stop("Ton getrennt. Bitte neu starten.");
    const alt=id;
    reset();
    paint("Ton verbindet erneut …");
    if(host)run(offer);
    else{
      send({op:"erneuern",id:alt});
      retry=setTimeout(()=>{if(!pc)stop("Ton getrennt. Bitte neu starten.")},30000);
    }
  }
  function zurueck(){
    if(document.hidden){pause();return}
    weiter();
    if(closed||!local||wire.status!=="connected")return;
    if(pc?.connectionState==="failed"||pc?.connectionState==="disconnected")erneuern(pc);
    else if(audio.srcObject&&audio.paused)listen();
  }
  function link(round){
    const before=early.filter(x=>x.id===round);
    reset();
    early=before;
    id=round;
    const conn=pc=new RTCPeerConnection(MP.audioConfig());
    retry=setTimeout(()=>{if(pc===conn && conn.connectionState!=="connected")erneuern(conn)},30000);
    conn.addTrack(local,new MediaStream([local]));
    conn.ontrack=e=>{
      if(pc!==conn)return;
      audio.srcObject=new MediaStream([e.track]);
      listen();
    };
    conn.onicecandidate=e=>{
      if(conn===pc && e.candidate)send({op:"ice",id,c:e.candidate.toJSON()});
    };
    conn.onconnectionstatechange=()=>{
      if(conn!==pc)return;
      paint();
      if(conn.connectionState==="connected"){
        clearTimeout(retry);clearTimeout(stabil);
        stabil=setTimeout(()=>{if(pc===conn&&conn.connectionState==="connected")versuche=0},15000);
      }
      if(conn.connectionState==="failed")erneuern(conn);
      else if(conn.connectionState==="disconnected"){
        clearTimeout(retry);
        retry=setTimeout(()=>{if(pc===conn&&conn.connectionState==="disconnected")erneuern(conn)},10000);
      }
    };
    return conn;
  }
  async function offer(){
    if(!host||pc||!partner||!local)return;
    const conn=link(crypto.randomUUID());
    const sdp=await conn.createOffer();
    if(pc!==conn)return;
    await conn.setLocalDescription(sdp);
    if(pc===conn)send({op:"angebot",id,sdp:sdp.sdp});
  }
  async function incoming(m){
    if(closed || wire.status!=="connected")return;
    if(m.op==="aus"){partner=false;reset();paint();return}
    if(m.op==="frage"){ready();return}
    if(m.op==="bereit"){
      partner=true;otherMuted=!!m.muted;paint();
      return offer();
    }
    if(!local||!partner||typeof m.id!=="string"||m.id.length>50)return;
    if(m.op==="erneuern"){
      if(host&&m.id===id)erneuern(pc);
      return;
    }
    if(m.op==="ice"){
      if(!m.c||typeof m.c.candidate!=="string")return;
      if(m.id===id && pc?.remoteDescription)await pc.addIceCandidate(m.c).catch(()=>{});
      else if(early.length<80)early.push(m);
      return;
    }
    if(typeof m.sdp!=="string"||m.sdp.length>32000)return;
    const answering=!host&&m.op==="angebot";
    if(!answering&&!(host&&m.op==="antwort"&&m.id===id&&pc?.signalingState==="have-local-offer"))return;
    const conn=answering?link(m.id):pc;
    await conn.setRemoteDescription({type:answering?"offer":"answer",sdp:m.sdp});
    if(conn!==pc)return;
    for(const item of early.splice(0))if(item.id===id)await conn.addIceCandidate(item.c).catch(()=>{});
    if(!answering||conn!==pc)return;
    const sdp=await conn.createAnswer();
    await conn.setLocalDescription(sdp);
    if(pc===conn)send({op:"antwort",id,sdp:sdp.sdp});
  }
  function run(fn){
    const rev=revision;
    queue=queue.then(()=>{if(!closed&&rev===revision)return fn()}).catch(()=>{
      if(!closed&&rev===revision)stop("Kein Ton. Bitte noch einmal starten.");
    });
  }
  wire.onMessage(m=>{if(m?.type==="stimme")run(()=>incoming(m))});
  wire.onStatus(status=>{
    if(closed)return;
    if(status!=="connected"){partner=false;if(local)pause();else stop()}
    else{paint();send({op:"frage"});weiter()}
  });
  mic.onclick=async()=>{
    fortsetzen=ruhe=false;
    if(local){local.enabled=!local.enabled;ready();paint();return}
    if(!navigator.mediaDevices?.getUserMedia||!window.RTCPeerConnection)return paint("Dieser Browser unterstützt keinen Sprachchat.");
    const rev=++revision;
    pending=true;paint();
    try{
      const stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true}});
      if(rev!==revision||closed||wire.status!=="connected"){stream.getTracks().forEach(t=>t.stop());return}
      local=stream.getAudioTracks()[0];
      local.onended=()=>{if(rev===revision){if(document.hidden)pause();else stop("Mikrofon getrennt.")}};
      pending=false;
      ready();send({op:"frage"});paint();run(offer);
    }catch(e){
      if(rev===revision)stop(e.name==="NotAllowedError"?"Mikrofon im Browser erlauben.":"Mikrofon nicht verfügbar.");
    }
  };
  sound.onclick=()=>{audio.muted=blocked?false:!audio.muted;listen();paint()};
  end.onclick=()=>{fortsetzen=ruhe=false;stop()};
  document.documentElement.append(box);
  paint();
  window.addEventListener("abanPause",pause);
  window.addEventListener("abanRueckkehr",weiter);
  document.addEventListener("visibilitychange",zurueck);
  window.addEventListener("pageshow",zurueck);
  window.addEventListener("online",zurueck);
  return ()=>{
    window.removeEventListener("abanPause",pause);
    window.removeEventListener("abanRueckkehr",weiter);
    document.removeEventListener("visibilitychange",zurueck);
    window.removeEventListener("pageshow",zurueck);
    window.removeEventListener("online",zurueck);
    stop();closed=true;box.hidden=true;mic.onclick=sound.onclick=end.onclick=null};
};
