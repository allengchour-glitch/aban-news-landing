import {advance,ausfuehren,validWorld,prepareWorld,waiting} from './regeln.mjs'

export const gueltig=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s)
export const dauer=[0,5,15,30,60]
const utf=new TextEncoder()
export async function hash(s){
 const d=await crypto.subtle.digest('SHA-256',utf.encode(s))
 return Array.from(new Uint8Array(d),n=>n.toString(16).padStart(2,'0')).join('')
}
const max=14*1024*1024
export const limit=3*1024*1024
export async function lesen(strom,grenze){
 const reader=strom.getReader(),teile=[]
 let n=0
 try{
  for(;;){
   const {done,value}=await reader.read()
   if(done)break
   n+=value.byteLength
   if(n>grenze){reader.cancel().catch(()=>{});throw Error('Größe')}
   teile.push(value)
  }
  return await new Blob(teile).arrayBuffer()
 }finally{reader.releaseLock()}
}
export async function packe(obj){
 const b=new Blob([JSON.stringify(obj)])
 if(b.size>max)throw Error('Größe')
 return lesen(b.stream().pipeThrough(new CompressionStream('gzip')),limit)
}
export async function oeffne(buf){
 if(!buf?.byteLength||buf.byteLength>limit)throw Error('Größe')
 const b=await lesen(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip')),max)
 return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(b))
}
const fehler=error=>({error})
const haelt=(w,m)=>!m.min||waiting(w)||w.cities[0].muehlbach?.aktiv
const stunde=(w,m,jetzt)=>w.hour+(haelt(w,m)?0:Math.max(0,jetzt-m.seit)/(m.min*2500))
const termin=(w,m)=>haelt(w,m)?null:m.seit+Math.ceil((24-w.hour)*m.min*2500)
const stimmt=(w,m)=>validWorld(w)&&m.leute.length===5&&gueltig(m.leute[0]?.code)&&dauer.includes(m.min)

// Alle Aufrufe pro Insel werden durch den jeweiligen Laufzeitadapter serialisiert.
// Erst nach der dauerhaften Transaktion darf ein neuer Stand an Spieler gehen.
export class Spiel{
 constructor(speicher){this.speicher=speicher}
 async laden(){
  if(this.m)return true
  const daten=await this.speicher.lesen()
  if(!daten)return false
  const w=await oeffne(daten.paket)
  if(!stimmt(w,daten.m))throw Error('Spielstand beschädigt')
  this.w=w;this.m=daten.m;this.paket=daten.paket
  return true
 }
 async sichern(w,m){
  if(!stimmt(w,m))throw Error('Stand abgewiesen')
  const paket=await packe(w)
  await this.speicher.schreiben({m,paket},termin(w,m))
  this.w=w;this.m=m;this.paket=paket
 }
 async gruenden(w,code,min,jetzt){
  if(!gueltig(code)||!dauer.includes(min)||!min||await this.laden()||!validWorld(w)||w.cities[0].muehlbach?.aktiv)return false
  prepareWorld(w)
  await this.sichern(w,{v:1,min,seit:jetzt,leute:[{code,heim:'daheim'},null,null,null,null]})
  return true
 }
 platz(code){
  return gueltig(code)?this.m.leute.findIndex(p=>p?.code===code):-1
 }
 kopf(jetzt){
  const {w,m}=this
  return {t:'stand',v:m.v,min:m.min,pause:haelt(w,m),tag:w.day,stunde:Math.min(23.999,stunde(w,m,jetzt)),
   belegt:m.leute.map(Boolean),name:w.name,mode:w.saga?'saga':w.cities[0].origin?'origin':'village'}
 }
 async tick(jetzt){
  const h=stunde(this.w,this.m,jetzt)
  if(h<24)return false
  // Nach einem Ausfall in kleinen Schritten nachholen. Offene Kapitel
  // bleiben stehen. Das nächste Fälligkeitsdatum enthält die Restzeit.
  const w=structuredClone(this.w),m=structuredClone(this.m)
  const vorher=w.day
  advance(w,Math.min(4,Math.floor(h/24)))
  if(w.day===vorher)throw Error('Kein Fortschritt')
  m.seit+=Math.ceil(((w.day-vorher)*24-this.w.hour)*m.min*2500)
  w.hour=0;m.v++
  await this.sichern(w,m)
  return true
 }
 async auftrag(p,d,jetzt){
  if(!this.m.leute[p.nr]||this.m.leute[p.nr].code!==p.code)return fehler('Dein Platz ist gesperrt.')
  if(d.v!==this.m.v||stunde(this.w,this.m,jetzt)>=24)return fehler('Die Stadt hat sich verändert. Prüfe den neuen Stand.')
  const m=structuredClone(this.m),w=structuredClone(this.w)
  w.hour=stunde(w,m,jetzt);m.seit=jetzt
  let r
  if(d.art==='sitz'){
   if(p.nr||!Number.isInteger(d.ziel)||d.ziel<1||d.ziel>4||
      d.code!==null&&(!gueltig(d.code)||this.platz(d.code)!==-1))return fehler('Platz nicht verfügbar.')
   m.leute[d.ziel]=d.code?{code:d.code,heim:await hash('Hof/'+d.code)}:null
   r={text:d.code?'Persönlicher Baulink bereit.':'Platz gesperrt.'}
  }else if(d.art==='tempo'){
   if(p.nr||!dauer.includes(d.min))return fehler('Nur die Leitung stellt die Uhr.')
   m.min=d.min;r={text:d.min?'Ein Spieltag dauert '+d.min+' Minuten.':'Stadt pausiert.'}
  }else{
   if(!d.m||Array.isArray(d.m)||typeof d.m!=='object')return fehler('Auftrag fehlt.')
   r=ausfuehren(w,{...p,heim:m.leute[p.nr].heim},d.art,d.m,jetzt)
  }
  if(!r||r.error)return fehler(r?.error||'Dieser Auftrag ist hier nicht möglich.')
  m.v++
  await this.sichern(w,m)
  return r
 }
}
