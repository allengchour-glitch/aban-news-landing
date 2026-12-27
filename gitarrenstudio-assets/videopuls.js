/* Die gemeldete Medienzeit des eingebetteten Players interpolieren.
   Nie Ton aus der fremden Seite lesen. Fehlen Zeitmeldungen, bleibt nur
   die relative Zeit der separat vom Benutzer freigegebenen Tonspur. */
window.Videopuls=(()=>{
  'use strict';
  const origin='https://www.youtube-nocookie.com';
  function verbinden(rahmen){
    let t=null,stand=0,rate=1,zustand=-1,gueltig=false;
    let handshake=0;
    const id='slPlayer';
    function senden(obj){
      rahmen.contentWindow?.postMessage(JSON.stringify({...obj,id,channel:'widget'}),origin);
    }
    function befehl(func,...args){senden({event:'command',func,args})}
    function zeit(){
      if(t===null||!gueltig)return null;
      const alter=(performance.now()-stand)/1000;
      if(zustand===1&&alter>1.1)return null;
      return Math.max(0,t+(zustand===1?alter*rate:0));
    }
    function empfangen(event){
      if(event.origin!==origin||!rahmen.isConnected||event.source!==rahmen.contentWindow)return;
      let m=event.data;
      if(typeof m==='string'){
        if(m.length>150000)return;
        try{m=JSON.parse(m)}catch(_){return}
      }
      if(!m||typeof m!=='object'||(m.id!=null&&m.id!==id))return;
      if(m.event==='onReady'){clearTimeout(handshake);befehl('addEventListener','onStateChange');return}
      const info=m.event==='onStateChange'?{playerState:m.info}:
        ['initialDelivery','infoDelivery'].includes(m.event)?m.info:null;
      if(!info||typeof info!=='object')return;
      const hatZeit=Number.isFinite(info.currentTime)&&info.currentTime>=0;
      const hatRate=Number.isFinite(info.playbackRate)&&info.playbackRate>=.1&&info.playbackRate<=4;
      const hatStatus=[-1,0,1,2,3,5].includes(info.playerState);
      if(!hatZeit&&!hatRate&&!hatStatus)return;
      clearTimeout(handshake);
      if(hatZeit){
        t=info.currentTime;gueltig=true;
      }else{
        const alt=zeit();
        if(alt!==null)t=alt;else gueltig=false;
      }
      if(hatStatus)zustand=info.playerState;
      if(hatRate)rate=info.playbackRate;
      stand=performance.now();
    }
    function laden(){
      t=null;gueltig=false;zustand=-1;rate=1;
      clearTimeout(handshake);
      // Nicht jeder Player nimmt direkt beim Ladeereignis Nachrichten an.
      function anmelden(i){
        if(!rahmen.isConnected)return;
        senden({event:'listening'});
        if(i<4)handshake=setTimeout(()=>anmelden(i+1),250*2**i);
      }
      anmelden(0);
    }
    window.addEventListener('message',empfangen);
    rahmen.addEventListener('load',laden);
    return {
      befehl,zeit,get rate(){return rate},get status(){return zustand},
      schliessen(){
        clearTimeout(handshake);
        window.removeEventListener('message',empfangen);
        rahmen.removeEventListener('load',laden);
        gueltig=false;
      }
    };
  }
  return Object.freeze({verbinden});
})();
