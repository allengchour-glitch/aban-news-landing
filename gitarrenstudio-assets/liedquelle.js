/* Ein eigener Worker lädt genau den vom Schüler bestätigten Link. Keine
   Anmeldung, Weiterleitung, Serverkopie oder Abfrage aus URL-Parametern. */
'use strict';
const grenze=80000000;
const endung=/\.(?:mp[34]|m4[av]|aac|aiff?|wav|flac|ogg|oga|opus|webm|mov)$/i;
function dateiname(url,header){
  const name=/(?:^|;)\s*filename\*=utf-8'[^']*'([^;]+)/i.exec(header)?.[1]||
    /(?:^|;)\s*filename="([^"]+)"/i.exec(header)?.[1]||
    /(?:^|;)\s*filename=([^;]+)/i.exec(header)?.[1];
  // Suchparameter und lange Download-Schlüssel gehören nicht in den Lernstand.
  const pfad=url.pathname.split('/').pop();
  for(let teil of [name,pfad,url.searchParams.get('filename'),url.searchParams.get('name')]){
    if(!teil)continue;
    try{teil=decodeURIComponent(teil)}catch{}
    teil=teil.split(/[\\/]/).pop().replace(/[\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/g,'').trim();
    if(endung.test(teil)&&!/[?#]/.test(teil))return teil.slice(-120);
  }
  return 'Mein Song';
}
// Manche Dateispeicher melden auch bei Audio nur application/octet-stream.
// Bei uneindeutiger Angabe die ersten Bytes prüfen, bevor der Browser dekodiert.
function format(kopf,art){
  const text=String.fromCharCode(...kopf);
  if(/^\s*(?:<|[{[]|#EXTM3U)/i.test(text))return null;
  if(text.startsWith('RIFF')&&text.slice(8,12)==='WAVE')return 'audio/wav';
  if(text.startsWith('fLaC'))return 'audio/flac';
  if(text.startsWith('OggS'))return 'audio/ogg';
  if(text.startsWith('ID3'))return 'audio/mpeg';
  if(kopf[0]===255&&(kopf[1]&224)===224)return kopf[1]&6?'audio/mpeg':'audio/aac';
  if(text.slice(4,8)==='ftyp')return art==='audio/mp4'||text.slice(8,11)==='M4A'?'audio/mp4':'video/mp4';
  if(text.startsWith('\x1aE\xdf\xa3'))return art==='audio/webm'?art:'video/webm';
  if(/^audio\/(?!.*(?:mpegurl|scpls))|^video\/(?:mp4|webm|ogg|quicktime|x-m4v)$|^application\/ogg$/.test(art))return art;
  return null;
}
self.onmessage=async ({data})=>{
  const fehler=code=>self.postMessage({fehler:code});
  try{
    const url=new URL(typeof data==='string'?data:data.url);
    const max=Number.isSafeInteger(data.max)&&data.max>0?Math.min(grenze,data.max):grenze;
    if(url.protocol!=='https:' || url.username || url.password || url.port ||
       !/^[a-z0-9.-]+\.[a-z]{2,63}$/.test(url.hostname) ||
       /\.(localhost|local|internal|home|test|invalid|lan)$/.test(url.hostname)) throw Error();
    url.hash='';
    const antwort=await fetch(url,{credentials:'omit',mode:'cors',referrerPolicy:'no-referrer',redirect:'error',cache:'no-store'});
    if([401,403].includes(antwort.status))return fehler('gesperrt');
    if([404,410].includes(antwort.status))return fehler('fehlt');
    if(!antwort.ok)throw Error();
    if(!antwort.body)return fehler('leer');
    const art=(antwort.headers.get('content-type')||'').split(';')[0].trim().toLowerCase();
    if(/^(?:text\/html|application\/(?:xhtml\+xml|json))$/.test(art))return fehler('seite');
    if(Number(antwort.headers.get('content-length'))>max)return fehler('gross');
    const stream=antwort.body.getReader(),teile=[],kopf=new Uint8Array(64);
    let bytes=0;
    while(true){
      const {value,done}=await stream.read();
      if(done)break;
      if(bytes<kopf.length)kopf.set(value.subarray(0,kopf.length-bytes),bytes);
      bytes+=value.byteLength;
      if(bytes>max){stream.cancel();return fehler('gross')}
      teile.push(value);
    }
    if(!bytes)return fehler('leer');
    const type=format(kopf,art);
    if(!type)return fehler('format');
    const name=dateiname(url,antwort.headers.get('content-disposition')||'');
    self.postMessage({file:new File(teile,name,{type})});
  } catch(_){fehler('zugriff')}
};
