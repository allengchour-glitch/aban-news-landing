import {gueltig} from './server.mjs'
import {pruefeOrt,liesFigur} from './regeln.mjs'

export function sende(c,d){
 try{c.send(d instanceof ArrayBuffer?d:JSON.stringify(d))}catch{c.close(4010,'Verbindung verloren')}
}
export class Runde{
 constructor(spiel,alle){
  this.spiel=spiel;this.alle=alle;this.info=new Map()
 }
 neu(c,sitz,jetzt){
  const p={...sitz,name:sitz.nr?'Gast '+sitz.nr:'Leitung',gesehen:0,id:0}
  this.info.set(c,p)
  return p
 }
 liste(){
  const da=this.alle()
  for(const c of this.info.keys())if(!da.includes(c))this.info.delete(c)
  const liste=[]
  for(const c of da){
   const p=this.info.get(c)||this.neu(c,c.deserializeAttachment())
   if(p&&this.spiel.platz(p.code)===p.nr)liste.push([c,p])
   else try{c.close(4003,'Platz gesperrt')}catch{}
  }
  return liste
 }
 stand(c,jetzt){
  sende(c,this.spiel.kopf(jetzt));sende(c,this.spiel.paket)
 }
 alleAktuell(jetzt){
  for(const [c] of this.liste())this.stand(c,jetzt)
 }
 eintritt(c,sitz,jetzt){
  for(const [alt,p] of this.liste())if(alt!==c&&p.nr===sitz.nr)alt.close(4004,'Auf einem anderen Gerät geöffnet')
  this.neu(c,sitz,jetzt)
  sende(c,{t:'platz',nr:sitz.nr,heim:this.spiel.m.leute[sitz.nr].heim})
  this.stand(c,jetzt);this.orte(jetzt);this.stimmen();this.treff(jetzt)
 }
 orte(jetzt){
  const da=this.liste()
  const alle=da.map(([,p])=>({nr:p.nr,name:p.name,stil:p.stil,spur:p.spur,parzelle:jetzt-p.gesehen<10000?this.spiel.w.cities[p.ort?.city]?.heime?.find(h=>h.id===this.spiel.m.leute[p.nr].heim)?.nr:undefined,ort:jetzt-p.gesehen<10000?p.ort:null}))
  for(const [c] of da)sende(c,{t:'orte',alle})
 }
 stimmen(){
  const da=this.liste().filter(([,p])=>p.ton)
  const alle=da.map(([,p])=>({nr:p.nr,id:p.peer,key:p.ton,name:p.name}))
  for(const [c] of da)sende(c,{t:'stimmen',alle})
 }
 treff(jetzt){
  const da=this.liste(),ruf=this.ruf
  if(ruf&&(ruf.bis<=jetzt||!da.some(([,p])=>p.spur===ruf.spur)))this.ruf=null
  if(this.ruf)ruf.dabei=ruf.dabei.filter(n=>da.some(([,p])=>p.nr===n))
  for(const [c] of da)sende(c,this.ruf?{t:'treffpunkt',...ruf,rest:ruf.bis-jetzt}:{t:'treffpunkt',id:0})
 }
 ende(c,jetzt){
  this.info.delete(c);this.stimmen();this.orte(jetzt);this.treff(jetzt)
 }
 async nachricht(c,d,jetzt){
  const p=this.info.get(c)||this.neu(c,c.deserializeAttachment())
  const s=this.spiel
  if(!p||s.platz(p.code)!==p.nr)return c.close(4003,'Zugang beendet')
  if(!p.ab||jetzt-p.ab>=1000){p.ab=jetzt;p.anzahl=0}
  if(++p.anzahl>26)return c.close(4008,'Zu viele Nachrichten')
  if(d.t==='ort'){
   if(jetzt-p.gesehen<100)return
   const ort=pruefeOrt(d.ort)
   if(!ort||!s.w.cities[ort.city])return
   const h=s.w.cities[ort.city].heime?.find(q=>q.id===s.m.leute[p.nr].heim)
   if(ort.pferd!=null&&(h?.nr!==ort.hof||h?.pferd!==ort.pferd)){delete ort.pferd;delete ort.hof;delete ort.galopp}
   if(ort.boot&&(h?.nr!==ort.hof||h?.boot?.stufe!==ort.boot)){delete ort.boot;delete ort.hof}
   if(ort.auto!=null&&(h?.nr!==ort.hof||(ort.auto===0?![1,2].includes(h?.schein):h?.auto!==ort.auto))){
    delete ort.auto;delete ort.hof;delete ort.taxi
   }
   const f=liesFigur(d.figur)
   if(f){p.name=f.name;p.stil=f.stil}
   p.ort=ort;p.gesehen=jetzt;this.orte(jetzt)
   return
  }
  if(d.t==='stimme'){
   if(d.key!==''&&(!gueltig(d.key)||typeof d.peer!=='string'||!/^[\w-]{1,128}$/.test(d.peer)))return
   p.ton=d.key;p.peer=d.peer;this.stimmen();return
  }
  if(d.t==='ruf'){
   const a=this.ruf
   if(!d.id&&(!a||a.bis<=jetzt)&&['treffen','bauen','sammeln'].includes(d.was)&&p.ort?.x!=null&&jetzt-p.gesehen<5000){
    this.ruf={id:jetzt,art:d.was,von:p.nr,spur:p.spur,ort:p.ort,dabei:[],bis:jetzt+120000}
   }else if(a?.id===d.id&&a){
    if(d.was==='ende'&&(!p.nr||p.nr===a.von))this.ruf=null
    if(d.was==='komme'&&p.nr!==a.von&&!a.dabei.includes(p.nr))a.dabei.push(p.nr)
    if(d.was==='absage')a.dabei=a.dabei.filter(n=>n!==p.nr)
   }
   this.treff(jetzt);return
  }
  if(d.t==='ping'){sende(c,{t:'uhr',...this.uhr(jetzt)});return}
  if(d.t!=='auftrag'||!Number.isSafeInteger(d.id)||d.id<=0)return
  const quittung=result=>sende(c,{t:'antwort',id:d.id,result,v:s.m.v})
  if(d.id<=p.id||jetzt-p.letzter<250)return quittung({error:'Prüfe die letzte Aktion.'})
  p.id=d.id;p.letzter=jetzt
  let result
  try{
   if(await s.tick(jetzt))this.alleAktuell(jetzt)
   result=await s.auftrag(p,d,jetzt)
  }catch{return quittung({error:'Der Server konnte den Auftrag nicht sichern.'})}
  if(!result.error){
   this.alleAktuell(jetzt)
   if(d.art==='sitz'){this.orte(jetzt);this.stimmen();this.treff(jetzt)}
  }else if(d.v!==s.m.v)this.stand(c,jetzt)
  quittung(result)
 }
 uhr(jetzt){
  const {v,stunde,tag}=this.spiel.kopf(jetzt)
  return {v,stunde,tag}
 }
}
