import {anfrage,pakete} from '../v1/tresor.js?v=2727a301ef3d'

const sha=s=>crypto.subtle.digest('SHA-256',new TextEncoder().encode(s))
const hex=async s=>Array.from(new Uint8Array(await sha(s)),n=>n.toString(16).padStart(2,'0')).join('')
const gueltig=k=>typeof k==='string'&&/^[a-f0-9]{64}$/.test(k)
const fach=r=>'menschheit.dauer.'+r.slice(0,32)
function konto(r){
 try{
  const a=JSON.parse(localStorage.getItem(fach(r)))
  if(gueltig(a?.key)&&gueltig(a.id)&&Number.isSafeInteger(a.version)&&a.version>=0)return a
 }catch{}
}
async function tresor(r,id){
 const aes=await crypto.subtle.importKey('raw',await sha('Dauerwelt/'+r+'/'+id),'AES-GCM',false,['encrypt','decrypt'])
 return pakete(aes,'Menschheit/Welt/'+id+'/')
}
const fehler=e=>({
 404:'Diese Freigabe ist abgelaufen oder noch nicht überall erreichbar.',
 409:'Der Stand hat sich geändert. Öffne die Stadt erneut.',
 403:'Für diesen Auftrag fehlt die Freigabe.',
 413:'Diese Stadt ist für die Dauerwelt zu groß.',
 429:'Kurze Speicherpause. Versuche es später noch einmal.'
})[e.status]||'Die Dauerwelt ist gerade nicht erreichbar. Der lokale Spielstand bleibt erhalten.'

export function dauerwelt({unterstuetzt,gast,raum,hof,neu,spiel,offline,live,oeffne,update}){
 const id=new URLSearchParams(location.hash.slice(1)).get('welt')
 const eingeladen=unterstuetzt&&gast&&gueltig(id)
 let aktiv=false,zeit=0,weiter=false,post=0,letzter=0,meldung='',wartet=false,beleg='',laden=false
 const online=()=>!offline()&&navigator.onLine&&!document.hidden
 const abzeichen=async()=>hex('dienst:'+await hex('Schicht/'+hof))
 function merke(r,a){
  localStorage.setItem(fach(r),JSON.stringify(a))
  if(konto(r)?.key!==a.key)throw Error()
 }
 async function eingang(r,a){
  const g=spiel()?.state().world.gilde
  if(!g||!a?.version||!g.leute.some(p=>p.aktiv&&p.marke&&!p.dienst))return
  post=Date.now()
  const d=await anfrage({action:'weltPost',key:a.id})
  if(online()&&raum()===r&&konto(r)?.id===a.id&&d.dienste?.length)spiel()?.gildenpost(d.runde,d.dienste)
 }
 async function sichern(aktion){
  if(!unterstuetzt||gast||wartet||!spiel()?.freigabebereit)return
  if(!online()){meldung='Warte auf die Internetverbindung.';update();return}
  const r=raum(),g=spiel(),slot=g.id()
  let a=konto(r)
  if(!a&&aktion!=='start')return
  // Schnelle Ein- und Austritte dürfen keine unbeschränkten Uploads auslösen.
  if(aktion==='gilde'&&Date.now()-letzter<600000)return
  if(aktion!=='aus'&&!g.freigabebereit()){
   if(aktion==='start'){meldung='Warte, bis deine Stadt bereit ist.';update()}
   return
  }
  wartet=true;meldung='';letzter=Date.now();update()
  try{
   if(aktion==='aus'){
    try{
     const stand=await anfrage({action:'weltPost',key:a.id})
     await anfrage({action:'weltLoeschen',key:a.key,version:stand.version})
    }catch(e){if(e.status!==404)throw e}
    localStorage.removeItem(fach(r))
    meldung='Freigabe beendet. Der lokale Stand bleibt erhalten.'
    return
   }
   if(aktion==='start'&&!await g.save()){
    meldung='Die Stadt konnte nicht sicher gespeichert werden.'
    return
   }
   if(!online()||raum()!==r||g.id()!==slot)return
   if(a&&!a.version){
    // Ein abgebrochener erster Upload kann schon im Speicher liegen.
    try{
     const d=await anfrage({action:'weltPost',key:a.id})
     a={...a,version:d.version,seit:d.seit}
     merke(r,a)
    }catch(e){if(e.status!==404)throw e}
   }
   if(!a){
    const key=neu()
    a={key,id:await hex('welt:'+key),version:0,seit:0}
    merke(r,a)
   }
   if(a.version)await eingang(r,a)
   const box=await tresor(r,a.id)
   if(!online()||raum()!==r||slot!==g.id()||!g.freigabebereit()||konto(r)?.version!==a.version)return
   const {world,speed}=g.state(),bund=world.gilde
   const runde=bund?.runde??null,mit=bund?.leute.filter(p=>p.aktiv&&p.marke&&!p.dienst).map(p=>p.marke)||[]
   const mode=world.saga?'saga':world.cities[0].origin?'origin':'village'
   const data=await box.packen({world,mode,speed},a.version+1)
   if(!online()||raum()!==r||slot!==g.id()||!g.freigabebereit()||konto(r)?.version!==a.version)return
   const d=await anfrage({action:a.version?'weltSichern':'weltAnlegen',key:a.key,version:a.version||undefined,data,runde,mit})
   if(d.version!==a.version+1)throw Error()
   merke(r,{...a,version:d.version,seit:Date.now()})
   if(raum()===r)meldung='Dauerwelt gesichert.'
  }catch(e){if(raum()===r)meldung=fehler(e)}
  finally{wartet=false;update()}
 }
 // Nur die lokale Simulation darf speichern. Ein Besuch ist immer eine
 // Leseansicht und wird bei Rückkehr durch den Live-Stand ersetzt.
 async function besuchen(){
  if(!eingeladen||laden||live()||!online())return
  laden=true;meldung='';update()
  try{
   const d=await anfrage({action:'weltLesen',key:id})
   const daten=await (await tresor(raum(),id)).oeffnen(d.data,d.version)
   const heim=await hex(hof)
   if(live()||!online())return
   if(!daten?.world?.cities?.length||!['origin','village','saga'].includes(daten.mode)||!Number.isFinite(d.jetzt-d.seit))throw Error()
   const laeuft=!!daten.speed
   daten.speed=0
   if(d.dienste?.includes(await abzeichen()))beleg=d.runde
   if(live()||!online())return
   oeffne(daten,heim)
   weiter=laeuft;zeit=Date.now()-Math.max(0,d.jetzt-d.seit);aktiv=true
   takt()
  }catch(e){meldung=fehler(e)}
  finally{laden=false;update()}
 }
 function takt(){
  if(!unterstuetzt||!online())return
  if(gast){
   if(aktiv&&weiter&&spiel()&&!live()){
    const jetzt=Date.now()
    if(spiel().fern(jetzt-zeit))zeit=jetzt
   }
   return
  }
  const r=raum()
  if(!r||!spiel()||wartet)return
  const a=konto(r)
  if(!a?.version)return
  if(Date.now()-a.seit>=30*86400000){
   meldung='Freigabe abgelaufen. Beende sie und aktiviere sie neu.'
   return
  }
  if(Date.now()-Math.max(letzter,a.seit)>=900000)sichern('auto')
  else if(Date.now()-post>=120000)eingang(r,a).catch(()=>{})
 }
 if(unterstuetzt)setInterval(takt,10000)
 async function dienst(runde){
  if(!aktiv||live()||!online()||beleg===runde)return {error:'Prüfe die Verbindung und den Auftrag.'}
  try{
   await anfrage({action:'schicht',key:await hex('Schicht/'+hof),welt:id,runde})
   beleg=runde
   return {text:'Schicht hinterlegt. Die Leitung erhält sie beim nächsten Abgleich.'}
  }catch(e){return {error:fehler(e)}}
 }
 return {
  eingeladen,abzeichen,besuchen,dienst,sichern,takt,
  dauerhaft:r=>!!konto(r)?.version,
  wechsel(){post=letzter=0;meldung='';takt()},
  getrennt(){
   aktiv=true;weiter=!!spiel().state().speed;zeit=Date.now()
   spiel().fern(0)
  },
  verbunden(){aktiv=false;meldung=''},
  get fern(){return aktiv},get beleg(){return beleg},
  info(){
   const a=gast?null:konto(raum())
   return {meldung,wartet:wartet||laden,weiter,vorhanden:!!a,seit:a?.seit,
    url:a?.version?location.origin+'/menschheit#raum='+raum()+'&welt='+a.id:''}
  }
 }
}
