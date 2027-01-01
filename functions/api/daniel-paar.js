// Cloudflare Pages. Nur der fest konfigurierte Vermittlungsdienst erhält die Anfrage.
const path='/api/daniel-paar';
const headers={'Content-Type':'application/json','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'};
const fail=status=>new Response('{}',{status,headers});
async function read(message){
  if(!message.body)return null;
  const reader=message.body.getReader(),bytes=new Uint8Array(40000);
  let offset=0;
  for(;;){
    const {done,value}=await reader.read();
    if(done)return bytes.slice(0,offset);
    if(value.length>bytes.length-offset){await reader.cancel();return null}
    bytes.set(value,offset);offset+=value.length;
  }
}
export async function onRequest({request,env}) {
  const url=new URL(request.url);
  if(request.method!=='POST'||url.pathname!==path||url.search)return fail(404);
  if(request.headers.get('Origin')!==url.origin)return fail(403);
  if(request.headers.get('Content-Type')!=='application/json')return fail(415);
  const origin=env.DANIEL_PAIR_ORIGIN,secret=env.DANIEL_PAIR_TOKEN;
  let upstream;
  try{upstream=new URL(origin)}catch{return fail(503)}
  if(upstream.origin!==origin||upstream.protocol!=='https:'||origin===url.origin||
     typeof secret!=='string'||!/^[-_A-Za-z0-9]{32,200}$/.test(secret))return fail(503);
  try{
    const body=await read(request);
    if(!body)return fail(413);
    const reply=await fetch(origin+path,{method:'POST',body,redirect:'error',signal:AbortSignal.timeout(7500),
      headers:{'Content-Type':'application/json','Origin':url.origin,'Authorization':'Bearer '+secret,
        'X-Daniel-Client':request.headers.get('CF-Connecting-IP')||''}});
    if(reply.status!==200)return fail([400,410,413,415,429,503].includes(reply.status)?reply.status:502);
    if(!reply.headers.get('Content-Type')?.startsWith('application/json'))return fail(502);
    const data=await read(reply);
    if(!data)return fail(502);
    return new Response(data,{headers});
  }catch{return fail(502)}
}
