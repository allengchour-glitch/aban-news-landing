// Der vorhandene, bestätigte Datenkanal verteilt pro Beitritt neue
// Gesprächskennungen. Anrufe von außerhalb erhalten nie eine Audiospur.
export function stimmenraum({gast,liste,kanal,peer,sitz,name,bereit,sende,neu,el,update}){
 const gespraeche=new Map(),stumm=new Set()
 let strom,schluessel='',gruppe=[],aus=false,anfrage=0,wartet=false,hinweis='',timer,blockiert=false
 const mic=el('button','',umschalten)
 mic.id='mwMikro'
 function anzeige(){
  if(strom){
   mic.textContent=aus?'Mikro aus':'Mikro an'
   mic.setAttribute('aria-label',aus?'Mikrofon einschalten':'Mikrofon stummschalten')
   mic.setAttribute('aria-pressed',String(!aus))
   if(!mic.isConnected)document.body.append(mic)
  }else mic.remove()
  update()
 }
 function umschalten(){
  if(!strom)return
  aus=!aus
  for(const t of strom.getAudioTracks())t.enabled=!aus
  anzeige()
 }
 function stoppen(id){
  const a=gespraeche.get(id)
  if(!a)return
  gespraeche.delete(id)
  a.ton.pause();a.ton.srcObject=null;a.ton.remove()
  a.ruf.close()
 }
 function abspielen(a){
  a.ton.play().catch(()=>{
   if(a.ton.srcObject){blockiert=true;anzeige()}
  })
 }
 function verbinde(p,ruf){
  const ton=new Audio()
  ton.autoplay=true;ton.muted=stumm.has(p.key)
  const a={ruf,ton,key:p.key,beginn:Date.now()}
  gespraeche.set(p.id,a)
  const ende=()=>{
   if(gespraeche.get(p.id)!==a)return
   stoppen(p.id);anzeige()
  }
  ruf.on('close',ende);ruf.on('error',ende)
  ruf.on('stream',s=>{
   if(gespraeche.get(p.id)!==a||!strom||ton.srcObject)return
   ton.srcObject=s
   for(const t of s.getAudioTracks())t.onended=ende
   abspielen(a);anzeige()
  })
 }
 function pruefe(){
  const netz=peer()
  if(!strom||!netz?.open||!bereit())return
  for(const p of gruppe){
   const a=gespraeche.get(p.id)
   if(a&&(!a.ton.srcObject&&Date.now()-a.beginn>15000))stoppen(p.id)
   if(p.nr>=sitz()||gespraeche.has(p.id))continue
   try{
    const ruf=netz.call(p.id,strom,{metadata:{art:'stimme',von:schluessel,an:p.key}})
    if(ruf)verbinde(p,ruf)
   }catch{hinweis='Sprachverbindung wird erneut versucht.'}
  }
 }
 function anruf(ruf){
  const p=gruppe.find(q=>q.id===ruf.peer)
  const m=ruf.metadata
  if(!strom||!bereit()||document.hidden||!p||p.nr<=sitz()||m?.art!=='stimme'||m.von!==p.key||m.an!==schluessel||gespraeche.has(p.id))return ruf.close()
  try{verbinde(p,ruf);ruf.answer(strom)}catch{stoppen(p.id)}
 }
 const schloss=k=>typeof k==='string'&&/^[0-9a-f]{64}$/.test(k)
 function besetzung(alle){
  if(!strom||!Array.isArray(alle)||alle.length>5)return
  gruppe=alle.filter(p=>p&&schloss(p.key)&&typeof p.id==='string'&&/^[\w-]{1,128}$/.test(p.id)&&
   typeof p.name==='string'&&p.name.length<=24&&Number.isInteger(p.nr)&&p.nr>=0&&p.nr<=4&&p.nr!==sitz())
  for(const [id,a] of gespraeche)if(!gruppe.some(p=>p.id===id&&a.key===p.key))stoppen(id)
  for(const key of stumm)if(!gruppe.some(p=>p.key===key))stumm.delete(key)
  clearTimeout(timer);timer=setTimeout(pruefe,400)
  anzeige()
 }
 function verteile(){
  const alle=[]
  if(strom&&peer())alle.push({nr:0,id:peer().id,name:name(),key:schluessel})
  for(const [c,p] of liste)if(p.ton)alle.push({nr:p.nr,id:c.peer,name:p.name,key:p.ton})
  for(const [c,p] of liste)if(p.ton)sende(c,{t:'stimmen',alle})
  besetzung(alle)
 }
 function melde(){
  if(gast)sende(kanal(),{t:'stimme',key:schluessel})
  else verteile()
 }
 function ende(text=''){
  anfrage++;wartet=false;hinweis=text
  if(!strom){update();return}
  const alt=strom
  strom=null;schluessel='';aus=blockiert=false;gruppe=[];stumm.clear();clearTimeout(timer)
  for(const t of alt.getTracks()){t.onended=null;t.stop()}
  for(const id of gespraeche.keys())stoppen(id)
  melde();anzeige()
 }
 async function starten(){
  if(!bereit()||wartet||strom||document.hidden)return
  const n=++anfrage
  wartet=true;hinweis='';anzeige()
  try{
   const s=await navigator.mediaDevices.getUserMedia({video:false,audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true}})
   if(n!==anfrage||document.hidden||!bereit()||!s.getAudioTracks().length){
    for(const t of s.getTracks())t.stop()
    if(n===anfrage)ende('Der Sprachchat konnte nicht starten.')
    return
   }
   strom=s;schluessel=neu()
   for(const t of s.getAudioTracks())t.onended=()=>ende('Mikrofon getrennt.')
   melde()
  }catch(e){if(n===anfrage)ende(e.name==='NotAllowedError'?'Mikrofon gesperrt. Prüfe die Browserfreigabe.':'Kein Mikrofon verfügbar.')}
  finally{if(n===anfrage){wartet=false;anzeige()}}
 }
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&(strom||wartet))ende('Sprachchat im Hintergrund beendet.')})
 setInterval(pruefe,5000)
 return {
  ende,anruf,besetzung,
  entfernt(p){if(p?.ton)verteile();if(!liste.size&&(strom||wartet))ende()},
  meldung(p,d){
   if(!p||d.key!==''&&!schloss(d.key)||d.key===p.ton)return
   const jetzt=Date.now()
   if(!p.tonAb||jetzt-p.tonAb>5000){p.tonAb=jetzt;p.tonAnzahl=0}
   if(d.key&&++p.tonAnzahl>6)return
   p.ton=d.key;verteile()
  },
  status:()=>strom?(aus?'Stumm':'Mikro an')+' · '+(1+gruppe.length):'Aus',
  zeichne(box){
   if(hinweis)box.append(el('p',hinweis))
   if(!strom){
    box.append(el('p','Nur wer hier beitritt, hört dich. Live per WebRTC, ohne Aufnahme durch das Spiel. Beim Tabwechsel endet der Chat.'))
    if(!bereit())box.append(el('p','Warte auf mindestens einen verbundenen Mitspieler.'))
    else if(!navigator.mediaDevices?.getUserMedia)box.append(el('p','Dieser Browser bietet keinen Mikrofonzugriff.'))
    else box.append(wartet?el('button','Abbrechen',()=>ende()):el('button','Mit Mikrofon beitreten',starten))
    return
   }
   box.append(el('button',aus?'Mikrofon an':'Stummschalten',umschalten),el('button','Chat verlassen',()=>ende()))
   if(!gruppe.length)box.append(el('p','Du bist allein im Sprachchat.'))
   if(blockiert)box.append(el('button','Ton freigeben',()=>{
    blockiert=false
    for(const a of gespraeche.values())if(a.ton.srcObject)abspielen(a)
    anzeige()
   }))
   for(const p of gruppe){
    const a=gespraeche.get(p.id)
    const b=el('button',p.name+' · '+(!a?.ton.srcObject?'Verbindet …':a.ton.muted?'Wieder hören':'Leise stellen'),()=>{
     if(!a)return
     a.ton.muted=!a.ton.muted
     if(a.ton.muted)stumm.add(p.key);else stumm.delete(p.key)
     anzeige()
    })
    b.disabled=!a?.ton.srcObject;box.append(b)
   }
  }
 }
}
