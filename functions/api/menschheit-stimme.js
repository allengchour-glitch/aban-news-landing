// Keine freie Vorleseschnittstelle. Nur Satzkennungen, Rollen und Vornamen
// aus dem ausgelieferten Spiel. Weder Namen aus Freitext noch Zugänge loggen.
import {namen,texte} from '../_menschheit-dialoge.mjs'

const stimmen=[
 'Xb7hH8MSUJpSbSDYk0k2','FGY2WhTYpPnrIDTdsKH5','pFZP5JQG7iQjIQuC4Bku','XB0fDUnXU5powFXDhCwa',
 'XrExE9yKIg1WjnnlVkGX','EXAVITQu4vr4xnSDxMaL','cgSgspJ2msm6clMCkdW9','SAz9YHcvj6GT2YYXdXww',
 'JBFqnCBsd6RMkjVDRZzb','onwK4e9ZLuTAKqWW03F9','TX3LPaxmHKxFdv7VOQHJ','bIHbv24MWmeRgasZH58o',
 'nPczCjzI2devNBz1zQrb','iP95p4xoKVk53GoZ742B','cjVigY5qzO86Huf0OWal','IKne3meq5aSn9XLyUdCD',
 '9BWtsMINqrJLrRacOk9x','FGY2WhTYpPnrIDTdsKH5','cgSgspJ2msm6clMCkdW9'
]
const basis='menschheit:de:1:',api='https://api.elevenlabs.io/v1/'
const laufend=new Map()
const antwort=(code,n)=>new Response(null,{status:code,headers:{'Cache-Control':'no-store',...(n?{'Retry-After':String(n)}:{})}})
const ton=bytes=>new Response(bytes,{headers:{'Content-Type':'audio/mpeg','X-Content-Type-Options':'nosniff','Cache-Control':'private, max-age=86400'}})
const kennung=async text=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text))),v=>v.toString(16).padStart(2,'0')).join('')

export function auftrag(b){
 if(!b||typeof b.id!=='string'||!Object.hasOwn(texte,b.id)||Object.keys(b).length!==3||
   !Number.isInteger(b.stimme)||b.stimme<0||b.stimme>=stimmen.length||
   !Array.isArray(b.stellen)||b.stellen.length>4||
   b.stellen.some(i=>!Number.isInteger(i)||i<0||i>=namen.length))return
 let n=0
 const text=texte[b.id].replaceAll('@',()=>namen[b.stellen[n++]])
 if(n!==b.stellen.length||text.length>360)return
 return {text,stimme:stimmen[b.stimme],jung:b.stimme>=16}
}
async function eingabe(request){
 if(!request.body||Number(request.headers.get('Content-Length'))>256)return
 const reader=request.body.getReader(),decoder=new TextDecoder()
 let s='',n=0
 try{
  while(true){
   const {value,done}=await reader.read()
   if(done)break
   if((n+=value.byteLength)>256){await reader.cancel();return}
   s+=decoder.decode(value,{stream:true})
  }
  return auftrag(JSON.parse(s+decoder.decode()))
 }catch{return}
 finally{reader.releaseLock()}
}

// Nur fehlende Aufnahmen zählen. KV-Zähler begrenzen die Nutzung nach
// bestem Wissen, sie sind über mehrere Cloudflare-Standorte nicht atomar.
async function budget(kv,ip,n){
 const tag=new Date().toISOString().slice(0,10)
 const fuer=basis+'tag:'+tag+':'
 const adressen=[fuer+'gesamt',fuer+await kennung(tag+':'+ip)]
 const [alle,einzeln]=await Promise.all(adressen.map(async k=>Number(await kv.get(k)||0)))
 if(!(alle+n<=30000&&einzeln+n<=12000))return false
 await Promise.all(adressen.map((k,i)=>kv.put(k,String((i?einzeln:alle)+n),{expirationTtl:90000})))
 return true
}
async function erstellen(kv,key,ip,adresse,auftrag,holen){
 const {text,stimme,jung}=auftrag
 if(!key||await kv.get(basis+'pause'))return
 const headers={'xi-api-key':key}
 const option={headers,redirect:'error',signal:AbortSignal.timeout(7000)}
 const pause=()=>kv.put(basis+'pause','1',{expirationTtl:300})
 // Auch bei aktivierter Nachzahlung vor dem Inklusivlimit aufhören.
 const konto=await holen(api+'user/subscription',option)
 if(!konto.ok){await pause();return}
 const q=await konto.json()
 if(!Number.isFinite(q.character_limit)||!Number.isFinite(q.character_count)||
   q.character_limit-q.character_count<Math.max(1000,q.character_limit*.1)+text.length){await pause();return}
 if(!await budget(kv,ip,text.length))return false
 const res=await holen(api+'text-to-speech/'+stimme+'?output_format=mp3_44100_96',{
  ...option,method:'POST',headers:{...headers,'Content-Type':'application/json',Accept:'audio/mpeg'},
  body:JSON.stringify({text,model_id:'eleven_flash_v2_5',language_code:'de',
   voice_settings:{stability:jung?.41:.5,similarity_boost:.76,speed:jung?1.04:1}})
 })
 if(!res.ok){
  if([401,403,429].includes(res.status))await pause()
  return
 }
 if(!res.headers.get('content-type')?.startsWith('audio/mpeg'))return
 const bytes=await res.arrayBuffer(),a=new Uint8Array(bytes)
 if(a.length<128||a.length>512000||!(a[0]===73&&a[1]===68&&a[2]===51||a[0]===255&&(a[1]&224)===224))return
 await kv.put(adresse,bytes,{expirationTtl:60*86400})
 return bytes
}
export async function sprechen({request,env},holen=fetch){
 if(request.method!=='POST')return antwort(405)
 if(request.headers.get('Origin')!==new URL(request.url).origin||
  !request.headers.get('Content-Type')?.toLowerCase().startsWith('application/json'))return antwort(403)
 const s=await eingabe(request)
 if(!s)return antwort(400)
 const kv=env.RIFT_KV
 if(!kv)return antwort(503,300)
 try{
  const adresse=basis+'clip:'+await kennung(JSON.stringify(s))
  const alt=await kv.get(adresse,'arrayBuffer')
  if(alt)return ton(alt)
  let job=laufend.get(adresse)
  if(!job){
   if(laufend.size>=2)return antwort(429,8)
   job=erstellen(kv,env.ELEVENLABS_API_KEY,request.headers.get('CF-Connecting-IP')||'ohne',adresse,s,holen)
    .finally(()=>laufend.delete(adresse))
   laufend.set(adresse,job)
  }
  const bytes=await job
  return bytes?ton(bytes.slice(0)):bytes===false?antwort(429,600):antwort(503,300)
 }catch{return antwort(503,60)}
}
export const onRequest=ctx=>sprechen(ctx)
