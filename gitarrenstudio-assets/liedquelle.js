/* Ein eigener Worker lädt genau den vom Schüler bestätigten Link. Keine
   Anmeldung, Weiterleitung, Serverkopie oder Abfrage aus URL-Parametern. */
'use strict';
const max=80000000;
self.onmessage=async ({data})=>{
  try{
    const url=new URL(data);
    if(url.protocol!=='https:' || url.username || url.password || url.port ||
       !/^[a-z0-9.-]+\.[a-z]{2,63}$/.test(url.hostname) ||
       /\.(localhost|local|internal|home|test|invalid|lan)$/.test(url.hostname)) throw Error();
    const antwort=await fetch(url,{credentials:'omit',mode:'cors',referrerPolicy:'no-referrer',redirect:'error',cache:'no-store'});
    if(!antwort.ok || !antwort.body) throw Error();
    const art=(antwort.headers.get('content-type')||'').split(';')[0].trim().toLowerCase();
    if(art && !/^(audio\/|application\/(?:octet-stream|ogg)$|video\/(?:mp4|webm)$)/.test(art)) {
      self.postMessage({fehler:'seite'});return;
    }
    if(Number(antwort.headers.get('content-length'))>max){self.postMessage({fehler:'gross'});return}
    const stream=antwort.body.getReader(), teile=[];
    let bytes=0;
    while(true){
      const {value,done}=await stream.read();
      if(done)break;
      bytes+=value.byteLength;
      if(bytes>max){stream.cancel();self.postMessage({fehler:'gross'});return}
      teile.push(value);
    }
    if(!bytes)throw Error();
    let name=url.pathname.split('/').pop();
    try{name=decodeURIComponent(name)}catch(_){}
    name=name.replace(/[\u0000-\u001f\u007f/\\]/g,'').slice(-120)||'Mein Song';
    self.postMessage({file:new File(teile,name,{type:art})});
  } catch(_){ self.postMessage({fehler:'zugriff'}); }
};
