import {empire} from './empire.mjs'
import {Spiel,hash,gueltig,lesen,oeffne,limit} from './server.mjs'
import {Runde} from './raum.mjs'

const erlaubte=['https://abannews.com','https://www.abannews.com']
const antwort=(status,msg,origin='',version)=>Response.json({ok:status===200,msg,version},{status,headers:{
 'Cache-Control':'no-store','Access-Control-Allow-Origin':origin,'Vary':'Origin',
 'Access-Control-Allow-Headers':'Content-Type','Access-Control-Allow-Methods':'GET, POST, OPTIONS'
}})
export default {
 async fetch(req,env){
  const url=new URL(req.url)
  const app=url.pathname.startsWith('/app-v1/')
  if(app&&req.method!=='OPTIONS'&&req.headers.get('Upgrade')?.toLowerCase()!=='websocket'&&
    !/ AbanSpiele\/1$/.test(req.headers.get('User-Agent')||''))return antwort(403,'App-Zugang')
  if(app)url.pathname=url.pathname.slice(7)
  const pfad=url.pathname
  const o=req.headers.get('origin')
  if(pfad==='/status'&&req.method==='GET')return antwort(200,'Menschheit 1',erlaubte.includes(o)?o:'','bb072b5c85dc')
  if(!erlaubte.includes(o))return antwort(403,'Herkunft')
  if(req.method==='OPTIONS')return antwort(200,'',o)
  const stadt=pfad.match(/^\/empire\/([a-f0-9]{32})(\/neu)?$/)
  if(stadt){
   if(req.method!=='POST'||req.headers.get('Content-Type')!=='application/json')return antwort(400,'Format',o)
   const budget=stadt[2]?env.NEUE:env.LOGIN
   if(!(await budget.limit({key:'empire/'+(req.headers.get('CF-Connecting-IP')||'lokal')})).success)return antwort(429,'Bitte kurz warten.',o)
   const ziel=env.STAEDTE.get(env.STAEDTE.idFromName('empire/'+stadt[1]))
   return ziel.fetch(app?new Request(url,req):req)
  }
  const id=pfad.slice(1)
  if(!gueltig(id))return antwort(404,'Unbekannte Stadt',o)
  const anlegen=req.method==='POST'
  if(!anlegen&&(req.method!=='GET'||req.headers.get('Upgrade')?.toLowerCase()!=='websocket'))return antwort(405,'Methode',o)
  if(anlegen&&(req.headers.get('Content-Type')!=='application/octet-stream'||Number(req.headers.get('Content-Length'))>limit))return antwort(413,'Größe',o)
  const k=req.headers.get('CF-Connecting-IP')||'lokal'
  if(!(await (anlegen?env.NEUE:env.LOGIN).limit({key:k})).success)return antwort(429,'Warte eine Minute.',o)
  const obj=env.STAEDTE.get(env.STAEDTE.idFromName(app?'app-v1/'+id:id))
  try{return await obj.fetch(app?new Request(url,req):req)}catch{return antwort(503,'Server nicht erreichbar',o)}
 }
}

// Kleine Blöcke passen auch in die KV-Schnittstelle der SQLite-Instanz.
// Welt, Berechtigungen und der nächste Weckruf bilden eine Transaktion.
export function lager(storage){
 const block=96000
 return {
  async lesen(){
   const kopf=await storage.get('kopf')
   if(!kopf)return null
   const keys=Array.from({length:kopf.n},(_,i)=>'p'+i)
   const teile=await storage.get(keys)
   if(teile.size!==keys.length)throw Error('Unvollständig')
   return {m:kopf.m,paket:await new Blob(keys.map(k=>teile.get(k))).arrayBuffer()}
  },
  async schreiben({m,paket},termin){
   const n=Math.ceil(paket.byteLength/block)
   const daten={kopf:{m,n}}
   for(let i=0;i<n;i++)daten['p'+i]=paket.slice(i*block,(i+1)*block)
   await storage.transaction(async tx=>{
    const alt=await tx.get('kopf')
    if((alt?.m.v||0)+1!==m.v)throw Error('Versionskonflikt')
    await tx.put(daten)
    if(alt?.n>n)await tx.delete(Array.from({length:alt.n-n},(_,i)=>'p'+(n+i)))
    if(termin==null)await tx.deleteAlarm()
    else await tx.setAlarm(Math.max(Date.now()+1000,termin))
   })
  }
 }
}
export class Insel{
 constructor(ctx){
  this.ctx=ctx
  this.spiel=new Spiel(lager(ctx.storage))
  this.runde=new Runde(this.spiel,()=>ctx.getWebSockets().filter(c=>c.readyState===1))
 }
 async fetch(req){
  const o=req.headers.get('Origin'),s=this.spiel
  const id=new URL(req.url).pathname.slice(1)
  if(id.startsWith('empire/'))return empire(req,this.ctx,o)
  if(req.method==='POST'){
   let d
   try{d=await oeffne(await lesen(req.body,limit))}catch{return antwort(400,'Paket nicht lesbar',o)}
   if(!gueltig(d?.code)||await hash('Stadt/'+d.code)!==id)return antwort(403,'Falsche Kennung',o)
   return this.ctx.blockConcurrencyWhile(async()=>{
    try{
     if(await s.laden())return antwort(409,'Stadt existiert bereits',o)
     if(await s.gruenden(d.world,d.code,d.min,Date.now()))return antwort(200,'Serverstadt eingerichtet.',o)
    }catch{return antwort(503,'Speichern fehlgeschlagen',o)}
    return antwort(422,'Der Stand ist für den Server ungeeignet.',o)
   })
  }
  const protokoll=req.headers.get('Sec-WebSocket-Protocol')?.split(',').map(s=>s.trim())
  if(protokoll?.[0]!=='stadt1'||!gueltig(protokoll[1]))return antwort(403,'Einladung fehlt',o)
  const code=await hash('Zugang/'+protokoll[1])
  return this.ctx.blockConcurrencyWhile(async()=>{
   const kopf=await this.ctx.storage.get('kopf')
   if(!kopf?.m.leute.some(p=>p?.code===code)||!await s.laden()||s.platz(code)<0)return antwort(403,'Einladung gesperrt',o)
   const jetzt=Date.now()
   if(await s.tick(jetzt))this.runde.alleAktuell(jetzt)
   const [client,c]=Object.values(new WebSocketPair())
   const sitz={nr:s.platz(code),code,spur:Math.floor(Math.random()*1e12)+1}
   this.ctx.acceptWebSocket(c)
   c.serializeAttachment(sitz)
   this.runde.eintritt(c,sitz,jetzt)
   return new Response(null,{status:101,webSocket:client,headers:{'Sec-WebSocket-Protocol':'stadt1'}})
  })
 }
 async alarm(){
  return this.ctx.blockConcurrencyWhile(async()=>{
   const s=this.spiel
   if(!await s.laden())return
   try{
    if(await s.tick(Date.now()))this.runde.alleAktuell(Date.now())
    else if(s.m.min&&!s.kopf(Date.now()).pause)await this.ctx.storage.setAlarm(Date.now()+1000)
   }catch{
    // Auch nach einem vorübergehenden Speicherausfall weiter aufwecken.
    await this.ctx.storage.setAlarm(Date.now()+60000)
   }
  })
 }
 async webSocketMessage(c,text){
  if(typeof text!=='string'||text.length>4096)return c.close(4002,'Paket zu groß')
  let d
  try{d=JSON.parse(text)}catch{return c.close(4002,'Ungültige Nachricht')}
  if(!d||typeof d!=='object')return
  return this.ctx.blockConcurrencyWhile(async()=>{
   try{
    if(!await this.spiel.laden())return c.close(4003,'Stadt geschlossen')
    if(d.t==='aufloesen'){
     const p=c.deserializeAttachment()
     if(this.spiel.platz(p.code)!==0||d.v!==this.spiel.m.v||d.bestaetigt!==true)return
     await this.ctx.storage.deleteAlarm()
     await this.ctx.storage.deleteAll()
     this.spiel.m=this.spiel.w=this.spiel.paket=null
     for(const gast of this.ctx.getWebSockets())gast.close(4005,'Serverstadt aufgelöst')
     return
    }
    await this.runde.nachricht(c,d,Date.now())
   }catch{c.close(4010,'Bitte neu verbinden')}
  })
 }
 async webSocketClose(c){
  try{c.close(1000,'Ende')}catch{}
  await this.ctx.blockConcurrencyWhile(async()=>{
   if(await this.spiel.laden())this.runde.ende(c,Date.now())
  })
 }
 webSocketError(c){return this.webSocketClose(c)}
}
