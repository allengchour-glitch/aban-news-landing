// Die Raumkennung enthält keinen Spielernamen. Nur der Gastgeber vergibt Plätze.
// Ein zuverlässiger, geordneter WebRTC-Kanal je Gast überträgt die Eingaben.
const RoomLink=(()=>{
  const label='rift-rush-1',prefix='aban-rift-';
  const letters='ABCDEFGHJKLMNPQRSTUVWXYZ';
  function randomId(length){
    return Array.from(crypto.getRandomValues(new Uint16Array(length)),x=>letters[x%letters.length]).join('')
  }
  function iceConfig(){
    // Die vorhandenen PeerJS-Relays auch über TCP anfragen, wenn UDP gesperrt ist.
    const config=window.peerjs.util.defaultConfig;
    const iceServers=config.iceServers.map(server=>({
      ...server,urls:[].concat(server.urls).flatMap(url=>
        url.startsWith('turn:')&&!url.includes('?')?[url,url+'?transport=tcp']:[url])
    }));
    const extended={...config,iceServers};
    // Einzelne WebKit-Versionen lehnen den Transportparameter beim Anlegen
    // der Verbindung ab. Vor dem Beitritt prüfen, ohne Daten zu übertragen.
    try{
      const probe=new RTCPeerConnection(extended);
      probe.close();
      return extended
    }catch{return config}
  }
  // Einladung von der Spieleseite: ?gastgeber=CODE öffnet einmal genau diesen Raum.
  let vorgabe=(/[?&]gastgeber=([A-HJ-NP-Z]{6})(?:&|$)/.exec(location.search)||[])[1]||'';
  function connect(code,handlers){
    const hosting=code==='';
    const local=['localhost','127.0.0.1'].includes(location.hostname)&&new URLSearchParams(location.search).get('mp')==='local';
    const servers=local?[{host:'127.0.0.1',port:9012,secure:false,config:{iceServers:[]}}]:
      ['0.peerjs.com','peerjs.92k.de'].map(host=>({host,port:443,secure:true}));
    const channels=new Map();
    let peer,unwatch,server=0,timer,retry,opened=false,closed=false,collisions=0,miss=false;

    function dispose(){
      clearTimeout(timer);clearTimeout(retry);
      unwatch?.();unwatch=null;
      const old=peer;peer=null;
      channels.clear();
      if(old)old.destroy()
    }
    function close(){
      if(closed)return;
      closed=true;dispose()
    }
    function fail(text){
      if(closed)return;
      close();handlers.error(text)
    }
    function tryNext(){
      dispose();
      if(++server<servers.length)start();
      else fail(miss?'Raum nicht gefunden. Prüfe den Code.':'Verbindung fehlgeschlagen. Prüfe dein Netz und versuche es erneut.')
    }
    // Bei einem kurz unterbrochenen Beitritt einmal neu verbinden.
    // Nach der Platzvergabe und beim Verlassen nie automatisch neu beitreten.
    // Ist der Raum noch nicht da, verschickt der Gastgeber meist gerade den Link: eine Minute weitersuchen.
    let retried=false;
    const bis=Date.now()+60000;
    function joinFailed(delay=450){
      if(hosting||retried&&!(miss&&Date.now()<bis)){tryNext();return}
      if(retried)server=(server+1)%servers.length;
      retried=true;
      dispose();
      retry=setTimeout(start,delay)
    }
    function send(id,obj){
      if(closed||!opened||!obj||typeof obj!=='object')return;
      const text=JSON.stringify(obj);
      for(const [slot,channel] of channels){
        if(channel.open&&(slot===id||hosting&&id===0))channel.send(text)
      }
    }
    function reject(channel,reason){
      // Der Empfänger schließt nach der Absage selbst. Bei langsamem Netz
      // erst nach einer kurzen Frist die Verbindung auf unserer Seite beenden.
      if(channel.open)channel.send(reason);
      setTimeout(()=>channel.close(),3000)
    }
    function kick(id){
      const channel=channels.get(id);
      if(!hosting||!channel)return;
      channels.delete(id);reject(channel,'!kick');handlers.leave(id)
    }
    function wire(source,channel){
      let id=hosting?-1:0;
      const active=()=>source===peer&&channels.get(id)===channel;
      const timeout=setTimeout(()=>channel.close(),14000);
      function gone(){
        clearTimeout(timeout);
        if(!active())return;
        channels.delete(id);
        if(hosting)handlers.leave(id);
        else fail('Die Verbindung zum Gastgeber wurde beendet.')
      }
      channel.on('error',gone);
      channel.on('close',gone);
      channel.on('open',()=>{
        clearTimeout(timeout);
        if(source!==peer){channel.close();return}
        if(hosting){
          if(channel.label!==label||channel.serialization!=='raw'||!channel.dataChannel.ordered){
            channel.close();return
          }
          id=[1,2,3].find(k=>!channels.has(k));
          if(!id){reject(channel,'!full');return}
          channels.set(id,channel);
          channel.send('!'+id);
          handlers.join(id)
        }else channels.set(0,channel)
      });
      channel.on('data',text=>{
        if(!active()||typeof text!=='string'||text.length>16384)return;
        if(!hosting){
          if(text==='!full'){fail('Der Raum ist voll. Alle vier Plätze sind belegt.');return}
          if(text==='!kick'){fail('Der Gastgeber hat den Platz geschlossen.');return}
          if(!opened){
            if(!/^![123]$/.test(text))return;
            clearTimeout(timer);opened=true;
            handlers.open(code,Number(text[1]));return
          }
        }
        // Weder Absender noch Steuernachrichten aus fremden Nutzdaten ableiten.
        let obj;
        try{obj=JSON.parse(text)}catch{return}
        if(obj&&typeof obj==='object')handlers.message(id,obj)
      })
    }
    function start(){
      if(closed)return;
      if(!window.Peer||!window.RTCPeerConnection){
        fail('Online spielen erfordert einen Browser mit WebRTC.');return
      }
      if(hosting){code=vorgabe||randomId(6);vorgabe=''}
      if(!/^[A-Z]{6}$/.test(code)){fail('Der Raumcode hat sechs Buchstaben.');return}
      let source;
      try{
        const options=local?servers[server]:window.AbanNet?AbanNet.options(servers[server]):{...servers[server],config:iceConfig()};
        source=peer=new Peer(prefix+(hosting?code:randomId(18)),options)
      }
      catch{fail('Der Browser konnte die Online-Verbindung nicht starten.');return}
      timer=setTimeout(joinFailed,hosting?9000:12000);
      source.on('open',()=>{
        if(source!==peer||opened)return;
        if(hosting){opened=true;clearTimeout(timer);handlers.open(code,0)}
        else{
          const channel=source.connect(prefix+code,{label,serialization:'raw',reliable:true});
          if(channel)wire(source,channel);else tryNext()
        }
      });
      source.on('connection',channel=>{
        if(source!==peer||!hosting||channel.label!==label){channel.close();return}
        wire(source,channel)
      });
      source.on('error',err=>{
        if(source!==peer||opened)return;
        if(err.type==='unavailable-id'&&collisions++<2){dispose();start();return}
        if(err.type==='network'||err.type==='webrtc'){joinFailed();return}
        // Der Gastgeber kann nach dem Teilen gerade denselben Code neu anmelden.
        if(err.type==='peer-unavailable'&&!hosting){
          miss=true;
          if(!retried)handlers.retry?.();
          joinFailed(1800);return
        }
        tryNext()
      });
      // Ein Ausfall der Vermittlung beendet laufende Direktverbindungen nicht.
      if(window.AbanNet){
        unwatch=AbanNet.watch(source,{
          active:()=>source===peer&&!closed,
          status:online=>{if(hosting&&opened)handlers.signal?.(online)}
        })
      }else source.on('disconnected',()=>{
        if(source!==peer||!opened)return;
        clearTimeout(retry);
        retry=setTimeout(()=>{
          if(source===peer&&source.disconnected&&!source.destroyed)source.reconnect()
        },2000)
      });
      source.on('close',()=>{
        if(source===peer)fail('Die Verbindung wurde geschlossen. Öffne den Raum erneut.')
      })
    }
    queueMicrotask(start);
    return {send,kick,close}
  }
  return {connect}
})();
