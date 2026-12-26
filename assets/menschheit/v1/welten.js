// Eine Datenbank je Zugang. Der letzte aktive Spielstand im Hauptmenü ist
// unabhängig von den Zeitlinien, deren Schlüssel im Spiel Arrays sind.
import {zugang} from './tresor.js'

const basis='aban.menschheit.v1.'
export const id=()=>Array.from(crypto.getRandomValues(new Uint8Array(16)),n=>n.toString(16).padStart(2,'0')).join('')
export const gast=basis+'gast'
export function tab(k,v){
 try{
  if(v===null)sessionStorage.removeItem(basis+k)
  else if(v!==undefined)sessionStorage.setItem(basis+k,v)
  return sessionStorage.getItem(basis+k)
 }catch{return null}
}
function merke(k,v){
 try{
  if(v===null)localStorage.removeItem(k)
  else if(v!==undefined)localStorage.setItem(k,JSON.stringify(v))
  return JSON.parse(localStorage.getItem(k))
 }catch{return null}
}
function bankOeffnen(name){
 return new Promise((ok,nein)=>{
  const r=indexedDB.open(name,1)
  r.onupgradeneeded=()=>r.result.createObjectStore('welten')
  r.onsuccess=()=>ok(r.result)
  r.onblocked=r.onerror=()=>nein(Error('Der Gerätespeicher ist gerade nicht verfügbar.'))
 })
}
async function daten(bank,aktion,schreiben=false){
 const db=await bankOeffnen(bank)
 try{
  return await new Promise((ok,nein)=>{
   const tx=db.transaction('welten',schreiben?'readwrite':'readonly')
   const r=aktion(tx.objectStore('welten'))
   tx.oncomplete=()=>ok(r?.result)
   tx.onabort=()=>nein(Error('Zu wenig Speicher oder die Welt ist schon geöffnet.'))
  })
 }finally{db.close()}
}
const gueltig=r=>r&&typeof r.id==='string'&&r.id.length<=100&&Number.isSafeInteger(r.time)&&typeof r.world?.name==='string'&&Number.isFinite(r.world.day)&&Array.isArray(r.world.people)&&Array.isArray(r.world.cities)
const lese=(bank,k)=>daten(bank,t=>t.get(k))
export async function liste(bank){
 const alle=await daten(bank,t=>t.getAll(IDBKeyRange.bound('','\uffff')))
 return alle.filter(gueltig).sort((a,b)=>b.time-a.time)
}
export async function entfernen(bank,r){
 await daten(bank,t=>{
  const q=t.get(r.id)
  q.onsuccess=()=>{
   if(q.result?.revision!==r.revision){t.transaction.abort();return}
   t.delete(r.id)
  }
 },true)
}
function sitzung(konto){
 const {code,name,version,pin}=konto
 if(!tab('sitzung',JSON.stringify({code,name,version,pin})))throw Error('Für die Anmeldung muss der Browser Sitzungsspeicher erlauben.')
}
export function abmelden(){tab('sitzung',null)}
export async function anmelden(code,profil){
 if(!tab('test','ok'))throw Error('Erlaube Sitzungsspeicher für die Anmeldung.')
 tab('test',null)
 const api=await zugang(code),bank=basis+api.kennung
 const db=await bankOeffnen(bank);db.close()
 let version
 if(profil)version=await api.anlegen(profil)
 else ({profil,version}=await api.lesen())
 const {name,stand}=profil
 let pin=null
 if(stand){
  if(!gueltig(stand))throw Error('Der Online-Spielstand ist unvollständig.')
  // Nie eine lokale Welt durch eine ältere Online-Fassung ersetzen.
  const spur=merke(bank+'.stand')
  const da=spur?.id&&await lese(bank,spur.id)
  if(da&&spur.version===version&&spur.time===stand.time){
   pin=da.id
  }else{
   pin=id()
   await daten(bank,t=>t.add({...stand,id:pin,backup:false},pin),true)
  }
  merke(bank+'.stand',{id:pin,version,time:stand.time})
 }
 const konto={code,name,version,pin,bank,api}
 sitzung(konto)
 return konto
}
export async function wieder(){
 const s=tab('sitzung')
 if(s)try{
  const k=JSON.parse(s),api=await zugang(k.code)
  return {...k,api,bank:basis+api.kennung}
 }catch{abmelden()}
 return null
}
// Beim Speichern in mehreren Tabs bleibt die eigene Versionsnummer erhalten.
// Eine veraltete Anmeldung kann daher keine neuere Sicherung still ersetzen.
export async function sichern(konto,r){
 if(!gueltig(r))throw Error('Die gewünschte Welt ist lokal nicht verfügbar.')
 const {api,name,version,bank}=konto
 konto.version=await api.speichern({name,stand:r},version)
 konto.pin=r.id
 merke(bank+'.stand',{id:r.id,version:konto.version,time:r.time})
 sitzung(konto)
}
export function rueckmeldung(konto){
 const bank=konto?.bank||gast
 let kette=Promise.resolve(),letzte=Date.now(),zuletzt=null
 return (key,rev,direkt,konflikt)=>{
  if(!konto)return direkt?'Auf diesem Gerät gespeichert.':''
  if(konflikt||konto.pin&&konto.pin!==key)
   return direkt?'Lokal gespeichert. Im Hauptmenü kannst du diese Welt online sichern.':''
  if(!direkt&&(konto.pin||zuletzt)&&Date.now()-letzte<300000)return ''
  letzte=Date.now()
  kette=kette.then(async()=>{
   if(konto.pin&&konto.pin!==key)return ''
   if(!direkt&&zuletzt===key+':'+rev)return ''
   const r=await lese(bank,key)
   if(!r||r.revision!==rev||r.backup)return 'Nur auf diesem Gerät gespeichert.'
   await sichern(konto,r)
   zuletzt=key+':'+rev
   tab('hinweis',null)
   return direkt?'Auf dem Gerät und online gespeichert.':''
  }).catch(e=>{
   const meldung='Lokal gespeichert. '+e.message
   tab('hinweis',meldung)
   return meldung
  })
  return kette
 }
}
