// Nach Bestätigung nur die öffentliche Songseite lesen. Die Tondatei
// selbst lädt der Browser bei Suno, sofern Suno den Zugriff erlaubt.
const uuid='[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}';
const seite=new RegExp('^https://suno\\.com/(?:s/[A-Za-z0-9_-]{10,40}|song/('+uuid+'))/?$');
const datei=new RegExp('^https://cdn[12]\\.suno\\.ai/('+uuid+')\\.(?:mp3|wav)$');
const headers={'Content-Type':'application/json','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'};
const antwort=(status,daten={})=>new Response(JSON.stringify(daten),{status,headers});

async function lesen(nachricht,max){
  if(!nachricht.body||Number(nachricht.headers.get('Content-Length'))>max)throw Error();
  const reader=nachricht.body.getReader(),bytes=new Uint8Array(max);
  let n=0;
  for(;;){
    const {done,value}=await reader.read();
    if(done)return bytes.subarray(0,n);
    if(n+value.length>max){await reader.cancel();throw Error()}
    bytes.set(value,n);n+=value.length;
  }
}
function titel(text){
  const zeichen={amp:'&',lt:'<',gt:'>',quot:'"',apos:"'"};
  return text.replace(/&(amp|lt|gt|quot|apos|#\d{1,7}|#x[\da-f]{1,6});/gi,(ganz,name)=>{
    if(zeichen[name])return zeichen[name];
    const n=Number(name.slice(1).replace(/^x/i,'0x'));
    return n>0&&n<=0x10ffff?String.fromCodePoint(n):ganz;
  }).replace(/[\x00-\x1f\x7f]/g,' ').trim().slice(0,84)||'Dein Suno-Song';
}
async function metadaten(html,id){
  const og=new Set(),aufnahmen=new Set();
  let name='',ld='';
  function merken(set,url){
    const treffer=typeof url==='string'&&datei.exec(url);
    if(treffer&&(!id||treffer[1]===id))set.add(url);
  }
  // Nur explizite Audioangaben des Songs, keine Links aus Empfehlungen.
  const parser=new HTMLRewriter().on('meta',{element(tag){
    const art=tag.getAttribute('property')||tag.getAttribute('name');
    const wert=tag.getAttribute('content')||'';
    if(art==='og:title')name=wert;
    if(['og:audio','og:audio:url','og:audio:secure_url'].includes(art))merken(og,wert);
  }}).on('script[type="application/ld+json"]',{
    element(){ld=''},
    text(teil){
      if(ld.length<=131072)ld+=teil.text;
      if(!teil.lastInTextNode||ld.length>131072)return;
      let eintrag;
      try{eintrag=JSON.parse(ld)}catch{return}
      if(!['MusicRecording','AudioObject'].includes(eintrag?.['@type']))return;
      if(!name&&typeof eintrag.name==='string')name=eintrag.name;
      for(const ton of [eintrag,eintrag.audio,eintrag.encoding]){
        merken(aufnahmen,typeof ton==='string'?ton:ton?.contentUrl);
      }
    }
  });
  await parser.transform(new Response(html)).arrayBuffer();
  const urls=og.size?og:aufnahmen;
  return urls.size===1?{audio:[...urls][0],titel:titel(name)}:null;
}
export async function onRequest({request}){
  if(request.method!=='POST')return antwort(405);
  if(request.headers.get('Origin')!==new URL(request.url).origin)return antwort(403);
  if(!/^application\/json(?:\s*;\s*charset=utf-8)?$/i.test(request.headers.get('Content-Type')))return antwort(415);
  let link;
  try{({link}=JSON.parse(new TextDecoder().decode(await lesen(request,1024))))}
  catch{return antwort(400)}
  if(typeof link!=='string'||!seite.test(link))return antwort(400);
  const signal=AbortSignal.timeout(8000);
  try{
    for(let i=0;i<=2;i++){
      const id=seite.exec(link)[1];
      const res=await fetch(link,{redirect:'manual',headers:{Accept:'text/html'},signal});
      if([301,302,303,307,308].includes(res.status)){
        const ort=res.headers.get('Location');
        await res.body?.cancel();
        if(!ort)break;
        const ziel=new URL(ort,link);
        ziel.search='';ziel.hash='';
        const pfad=seite.exec(ziel.href);
        if(!pfad||ziel.href===link||(id&&pfad[1]!==id))break;
        link=ziel.href;
        continue;
      }
      if(res.status===429)return antwort(429);
      if(!res.ok||!/^text\/html(?:;|$)/i.test(res.headers.get('Content-Type')))break;
      const daten=await metadaten(await lesen(res,2*1024*1024),id);
      return daten?antwort(200,daten):antwort(422);
    }
  }catch{}
  return antwort(502);
}
