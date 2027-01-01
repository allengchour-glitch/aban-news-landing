// Ein isoliertes Durable Object je Stadt. Ausschließlich Spielgeld.
// Zugang und Einmal-Einladungen werden nur als Prüfsummen gespeichert.
import {hash,lesen,gueltig} from './server.mjs'
const tick=300000
const frei=i=>Number.isInteger(i)&&i>=0&&i<18&&![0,6,9,12].includes(i)
const markt=[
 ['Markttag',100,100],['Stadtfest',110,165],['Bauboom',125,110],['Sturm',80,70],
 ['Touristenansturm',120,180],['Börsenflaute',75,90],['Messe',105,140],['Sommernacht',95,115]
]
function kurs(s,t){
 const tag=Math.floor(t/12)
 return markt[(tag*5+s.welt)%markt.length]
}
function einkommen(s,id,t){
 return 2+s.land.reduce((n,q)=>n+(q.id===id?[1,4,9,16][q.level]:0),0)+(s.bahn?4:0)
}
function nachholen(s,jetzt){
 const bis=Math.floor(jetzt/tick)
 if(bis<=s.zeit)return
 // Maximal ein Tag Ertrag für eine ruhende Stadt. Keine laufenden Server-Timer.
 for(const p of s.leute){
  const basis=einkommen(s,p.id)
  for(let t=Math.max(s.zeit,bis-288);t<bis;t++)p.geld+=Math.round(basis*kurs(s,t)[2]/100)
 }
 s.zeit=bis
}
const abbruch=msg=>{throw new Error(msg)}
const nameVon=n=>typeof n==='string'&&n.trim()?n.trim().replace(/[\u0000-\u001f\u202a-\u202e]/g,'').slice(0,18):'Gast'
function mitglied(s,n,schluessel){
 const id=s.leute.length
 s.leute.push({id,name:nameVon(n),pos:0,geld:1000,kredit:0,aktien:0})
 s.rechte.push(schluessel)
 return id
}
function notiz(s,p,t){
 s.log.unshift(p.name+' '+t);s.log.length=Math.min(s.log.length,16)
}
export function zug(alt,d,schluessel,ticket,jetzt){
 let s=alt?structuredClone(alt):null
 if(!s){
  if(d.art!=='neu'||!Number.isInteger(d.welt)||d.welt<0||d.welt>7)abbruch('Stadt nicht gefunden.')
  s={welt:d.welt,zeit:Math.floor(jetzt/tick),rev:0,leute:[],rechte:[],log:[],projekt:[],bahn:false,
    land:Array.from({length:18},(_,i)=>({i,id:-1,level:0,preis:0}))}
  mitglied(s,d.name,schluessel)
  notiz(s,s.leute[0],'hat die Stadt gegründet.')
 }
 nachholen(s,jetzt)
 let id=s.rechte.indexOf(schluessel)
 if(id<0){
  if(d.art!=='beitritt'||!ticket||s.einladung!==ticket||s.frist<=jetzt||s.leute.length>=6)abbruch('Einladung verbraucht oder abgelaufen.')
  id=mitglied(s,d.name,schluessel)
  delete s.einladung;delete s.frist
  notiz(s,s.leute[id],'ist eingezogen.')
 }
 let schreiben=!alt||alt.leute.length!==s.leute.length
 const p=s.leute[id],q=frei(d.i)?s.land[d.i]:null
 const [ereignis,index,faktor]=kurs(s,s.zeit)
 const wert=i=>Math.round((140+35*((i*7+s.welt*3)%6))*index/100)
 const zahlen=n=>{if(p.geld<n)abbruch('Zu wenig Spielgeld.');p.geld-=n}
 if(!['neu','lesen','beitritt'].includes(d.art)){
  if(d.rev!==s.rev||d.zeit!==s.zeit)abbruch('Stand geändert. Bitte erneut auswählen.')
  schreiben=true
  if(d.art==='einladen'&&id===0&&ticket&&s.leute.length<6){
   s.einladung=ticket;s.frist=jetzt+86400000
  }else if(d.art==='kaufen'&&q&&q.id!==id&&(q.id===-1||q.preis)){
   const preis=q.preis||wert(q.i)
   zahlen(preis)
   if(q.id!==-1)s.leute[q.id].geld+=preis
   q.id=id;q.preis=0;p.pos=q.i;notiz(s,p,'kauft Feld '+q.i+' für '+preis+'.')
  }else if(d.art==='bauen'&&q?.id===id&&q.level<3&&!q.preis){
   zahlen(95+70*q.level);q.level++;p.pos=q.i
   notiz(s,p,'baut auf Feld '+q.i+' aus.')
  }else if(d.art==='anbieten'&&q?.id===id&&Number.isInteger(d.preis)&&d.preis>=0&&d.preis<=9999999){
   q.preis=d.preis;notiz(s,p,q.preis?'bietet Feld '+q.i+' für '+q.preis+' an.':'zieht das Angebot zurück.')
  }else if(d.art==='bahn'&&!s.bahn&&!s.projekt.includes(id)){
   zahlen(200);s.projekt.push(id);s.bahn=s.projekt.length>=2
   notiz(s,p,s.bahn?'eröffnet den Express.':'finanziert den ersten Bahnhof.')
  }else if(d.art==='kredit'&&!p.kredit){
   p.geld+=300;p.kredit=330;notiz(s,p,'nimmt einen Kredit auf.')
  }else if(d.art==='tilgen'&&p.kredit){
   zahlen(p.kredit);p.kredit=0;notiz(s,p,'tilgt den Kredit.')
  }else if(d.art==='aktie'&&p.aktien<20){
   zahlen(index);p.aktien++
  }else if(d.art==='verkauf'&&p.aktien>0){
   p.geld+=index;p.aktien--
  }else abbruch('Aktion nicht möglich.')
 }
 if(schreiben)s.rev++
 const {rechte,einladung,frist,...sicht}=s
 return {speichern:schreiben||alt?.zeit!==s.zeit?s:null,daten:{...sicht,ich:id,ereignis,kurs:index,runde:Math.floor(s.zeit/12),preise:s.land.map(q=>wert(q.i)),ertrag:Math.round(einkommen(s,id)*faktor/100)}}
}
export async function empire(req,ctx,origin){
 const antwort=(d,status=200)=>Response.json(d,{status,headers:{'Cache-Control':'no-store','Access-Control-Allow-Origin':origin,'Vary':'Origin'}})
 let d
 try{d=JSON.parse(new TextDecoder().decode(await lesen(req.body,1400)))}catch{return antwort({error:'Ungültige Anfrage'},400)}
 if(!gueltig(d?.code)||((d.art==='neu')!==new URL(req.url).pathname.endsWith('/neu')))return antwort({error:'Zugang fehlt'},403)
 const schluessel=await hash('Profil/'+d.code),ticket=gueltig(d.ticket)?await hash('Gast/'+d.ticket):null
 return ctx.blockConcurrencyWhile(async()=>{
  try{
   const alt=await ctx.storage.get('stadt')
   if(alt&&d.art==='neu'&&alt.rechte[0]!==schluessel)return antwort({error:'Kennung belegt'},409)
   const {speichern,daten}=zug(alt,d,schluessel,ticket,Date.now())
   if(speichern)await ctx.storage.put('stadt',speichern)
   return antwort(daten)
  }catch(e){return antwort({error:e.message},409)}
 })
}
