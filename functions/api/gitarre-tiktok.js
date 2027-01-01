// Nur die Weiterleitung eines bestätigten Kurzlinks lesen. Die Video-ID
// verwendet der Browser für den offiziellen Player. Keine Medien abrufen.
const kurz=/^https:\/\/(?:(?:vm|vt)\.tiktok\.com\/|(?:www\.)?tiktok\.com\/t\/)[A-Za-z0-9_-]{5,32}\/?$/;
const video=/^https:\/\/(?:(?:www|m)\.)?tiktok\.com\/(?:@[\w.]{1,32}|share)\/video\/(\d{15,22})\/?$/;
const mobil=/^https:\/\/m\.tiktok\.com\/v\/(\d{15,22})\.html$/;
const headers={'Content-Type':'application/json','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'};
const antwort=(status,daten={})=>new Response(JSON.stringify(daten),{status,headers});

async function kurzlink(request){
  const reader=request.body.getReader(),bytes=new Uint8Array(512);
  let n=0;
  for(;;){
    const {done,value}=await reader.read();
    if(done)break;
    if(n+value.length>bytes.length){await reader.cancel();throw Error()}
    bytes.set(value,n);n+=value.length;
  }
  return JSON.parse(new TextDecoder().decode(bytes.subarray(0,n))).link;
}
export async function onRequest({request}){
  if(request.method!=='POST')return antwort(405);
  if(request.headers.get('Origin')!==new URL(request.url).origin)return antwort(403);
  if(!/^application\/json(?:\s*;\s*charset=utf-8)?$/i.test(request.headers.get('Content-Type')))return antwort(415);
  let link;
  try{link=await kurzlink(request)}catch{return antwort(400)}
  if(typeof link!=='string'||!kurz.test(link))return antwort(400);
  const besucht=new Set(),signal=AbortSignal.timeout(6500);
  try{
    while(besucht.size<3&&!besucht.has(link)){
      besucht.add(link);
      const res=await fetch(link,{redirect:'manual',headers:{Accept:'text/html'},signal});
      await res.body?.cancel();
      if(res.status===429)return antwort(429);
      const ort=res.headers.get('Location');
      if(!ort||ort.length>4096||![301,302,303,307,308].includes(res.status))break;
      const ziel=new URL(ort,link);
      ziel.search='';ziel.hash='';
      const treffer=video.exec(ziel.href)||mobil.exec(ziel.href);
      if(treffer)return antwort(200,{id:treffer[1]});
      if(!kurz.test(ziel.href))break;
      link=ziel.href;
    }
  }catch{return antwort(502)}
  return antwort(422);
}
