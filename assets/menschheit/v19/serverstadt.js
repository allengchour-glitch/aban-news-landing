import {gemeinschaft} from './gilde.js?v=7b6042dd1617'
import {stimmenraum} from './stimmenraum.js?v=6a46d960e56f'
import {rundgangFreunde} from '../v18/duo.js?v=17e7248ec6e3'

const basis='https://menschheit-inseln.allengchour.workers.dev'
const gueltig=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s)
const hex=bytes=>Array.from(bytes,n=>n.toString(16).padStart(2,'0')).join('')
const neu=()=>hex(crypto.getRandomValues(new Uint8Array(32)))
const hash=async s=>hex(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s))))
const el=(tag,text,aktion)=>{
 const e=document.createElement(tag)
 if(text)e.textContent=text
 if(aktion){e.type='button';e.onclick=aktion}
 return e
}
const fach='menschheit.serverstadt.'
const karte=(id,nr)=>fach+id+'.'+nr
function lesen(k){try{return JSON.parse(localStorage.getItem(k))}catch{return null}}
function merken(k,d){try{localStorage.setItem(k,JSON.stringify(d));return true}catch{return false}}
function link(id,key){return location.origin+'/menschheit#server='+id+'&zugang='+key}
function oeffnen(id,nr){
 location.hash='server='+id+'&sitz='+nr
 location.reload()
}
function ablegen(d){
 return merken(karte(d.id,d.nr),{...d,zeit:Date.now()})
}
export function serverliste(feld){
 const alle=[]
 try{
  for(const k of Object.keys(localStorage))if(k.startsWith(fach)){
   const d=lesen(k)
   if(gueltig(d?.id)&&gueltig(d.key)&&Number.isInteger(d.nr))alle.push(d)
  }
 }catch{}
 if(!alle.length)return
 const s=el('section');s.className='liste mwServerliste';s.append(el('h3','Serverstädte'))
 for(const d of alle.sort((a,b)=>b.zeit-a.zeit)){
  const row=el('div'),start=el('button','',()=>oeffnen(d.id,d.nr))
  start.className='laden'
  start.append(el('b',d.name),el('small',d.nr?'Platz '+d.nr:'Leitung'),el('span','→'))
  const weg=el('button','Auf Gerät vergessen',()=>{
   if(!confirm('Nur diesen Zugang vom Gerät entfernen? Für die Rückkehr brauchst du deinen persönlichen Link.'))return
   localStorage.removeItem(karte(d.id,d.nr));row.remove()
  })
  weg.className='textknopf';row.className='speicher'
  row.append(start,weg);s.append(row)
 }
 feld.prepend(s)
}
const reihe=(titel,wert)=>{
 const d=el('details'),s=el('summary',titel),box=el('div')
 d.className='mwBund mwServer';s.append(el('small',wert));d.append(s,box)
 return {d,box}
}
async function kopiere(url,feld){
 try{await navigator.clipboard.writeText(url);feld.textContent='Link kopiert.'}
 catch{
  const i=el('input')
  i.readOnly=true;i.value=url;feld.replaceChildren(i);i.select()
 }
}
const tempo=[5,15,30,60]
function auswahl(min,pause=false){
 const s=el('select')
 s.setAttribute('aria-label','Dauer eines Spieltags')
 for(const n of pause?[0,...tempo]:tempo)s.add(new Option(n?n+' Minuten pro Tag':'Uhr anhalten',n,false,n===min))
 return s
}

let erstellt=false
export function serverkarte(g){
 const {d,box}=reihe('Eigener Spielserver','Koop')
 d.dataset.bundServer='neu'
 const aus=el('output'),wahl=auswahl(15)
 aus.setAttribute('role','status')
 const knopf=el('button','Serverstadt eröffnen',async()=>{
  if(erstellt||knopf.disabled)return
  if(!g.freigabebereit()){aus.textContent='Beende zuerst deine aktuelle Aktion und speichere die Stadt.';return}
  const slot=g.id()
  erstellt=knopf.disabled=true;aus.textContent='Stadt wird gesichert …'
  try{
   if(!await g.save()||slot!==g.id()||!g.freigabebereit())throw Error('Bitte speichere die Stadt zuerst.')
   const key=neu(),code=await hash('Zugang/'+key),id=await hash('Stadt/'+code)
   const {world}=g.state()
   const paket=new Blob([JSON.stringify({world,code,min:Number(wahl.value)})])
   if(paket.size>14*1024*1024)throw Error('Diese Stadt ist für den Server zu groß.')
   const body=await new Response(paket.stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer()
   if(body.byteLength>3*1024*1024)throw Error('Diese Stadt ist für den Server zu groß.')
   if(!ablegen({id,key,name:world.name,nr:0}))throw Error('Erlaube zuerst das Speichern im Browser.')
   aus.textContent='Serverstadt wird eingerichtet …'
   const r=await fetch(basis+'/'+id,{method:'POST',body,headers:{'Content-Type':'application/octet-stream'},
    credentials:'omit',redirect:'error',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(30000)})
   if(!r.ok){
    if([400,403,413,422,429].includes(r.status))localStorage.removeItem(karte(id,0))
    throw Error(r.status===429?'Bitte warte eine Minute.':r.status===422?'Beende zuerst das laufende Abenteuer.':'Der Server ist gerade nicht bereit.')
   }
   oeffnen(id,0)
  }catch(e){
   aus.textContent=e.name==='Error'?e.message:'Keine Serverantwort. Prüfe die Spielstände vor einem erneuten Versuch.'
   erstellt=knopf.disabled=false
  }
 })
 // Erst beim Aufklappen prüfen. Ohne Antwort weder kopieren noch übertragen.
 let prueft=false
 const nochmal=el('button','Verbindung prüfen',pruefen)
 knopf.disabled=nochmal.hidden=true
 const start=el('div')
 start.hidden=true
 async function pruefen(){
  if(prueft||erstellt)return
  prueft=start.hidden=knopf.disabled=nochmal.hidden=true
  aus.textContent='Verbindung wird geprüft …'
  try{
   const r=await fetch(basis+'/status',{credentials:'omit',referrerPolicy:'no-referrer',cache:'no-store',redirect:'error',signal:AbortSignal.timeout(6500)})
   const status=r.ok&&await r.json()
   if(!status.ok||status.msg!=='Menschheit 1')throw Error()
   start.hidden=knopf.disabled=false
   aus.textContent=''
  }catch{
   aus.textContent='Der Spielserver ist gerade nicht erreichbar. Du kannst hier weiterbauen und Freunde direkt einladen.'
   nochmal.hidden=false
  }finally{prueft=false}
 }
 d.ontoggle=()=>{if(d.open)pruefen()}
 box.append(el('p','Für bis zu fünf Personen. Die gemeinsame Kopie läuft auch weiter, wenn alle das Spiel schließen. Dein lokaler Stand bleibt erhalten.'),start,aus,nochmal)
 start.append(el('p','Bei einer offenen Kapitelwahl wartet die Stadt auf die Entscheidung der Leitung.'),
  el('p','Cloudflare verarbeitet und speichert dafür die Stadt mit den Namen der Figuren und der Gilde. Jeder persönliche Baulink erlaubt das Mitspielen, bis du ihn sperrst.'),
  wahl,knopf)
 return d
}
async function welt(paket){
 if(!(paket instanceof ArrayBuffer)||paket.byteLength>3145728)throw Error()
 const reader=new Blob([paket]).stream().pipeThrough(new DecompressionStream('gzip')).getReader()
 const teile=[]
 let n=0
 try{
  for(;;){
   const {done,value}=await reader.read()
   if(done)break
   n+=value.length
   if(n>14*1024*1024){await reader.cancel();throw Error()}
   teile.push(value)
  }
 }finally{reader.releaseLock()}
 return JSON.parse(await new Blob(teile).text())
}

// Auch die Leitung ist ein Client. Der Browser kann nur Spielbefehle
// übermitteln. Die vollständige Welt kommt ausschließlich vom Server.
export function servergast(kompass){
 const hashwerte=new URLSearchParams(location.hash.slice(1)),id=hashwerte.get('server')
 if(!gueltig(id))return
 const key=hashwerte.get('zugang')||lesen(karte(id,Number(hashwerte.get('sitz'))))?.key
 const feld=el('dialog'),kanal={get open(){return bereit()}}
 feld.id='mwRaum';feld.setAttribute('aria-label','Serverstadt')
 feld.oncancel=e=>{if(!spiel)e.preventDefault()}
 feld.addEventListener('keydown',e=>e.stopPropagation())
 let ws,peer,spiel,boot,start,stand,kopf,nr,heim,bund,folge=0,offen=false,wartet,anzahl=0,ende=false,zaehler=0,fehler='',text='',anfrage,team=[],verwaltung=false
 const bereit=()=>offen&&ws?.readyState===1
 const sende=(_,d)=>{
  if(!bereit())return false
  try{
   ws.send(JSON.stringify(d.t==='stimme'?{...d,peer:peer?.id}:d))
   return true
  }catch{return false}
 }
 const name=()=>spiel?.figur?.()?.name||(nr?'Gast':'Leitung')
 const ort=kompass({server:true,gast:true,liste:new Map(),spiel:()=>spiel,kanal:()=>kanal,sende,name,menue,mitbauen:bereit})
 const ton=stimmenraum({gast:true,liste:new Map(),kanal:()=>kanal,peer:()=>peer,sitz:()=>nr,name,
  bereit:()=>bereit()&&!!peer?.open&&team.length>1,sende,neu,el,update:()=>bund?.aktuell()})
 const links=ziel=>'menschheit.baulink.'+id+'.'+ziel
 function antworte(r){
  if(!anfrage)return
  const a=anfrage;anfrage=null;clearTimeout(a.timer);a.ok(r)
 }
 function befehl(d){
  if(!bereit())return Promise.resolve({error:'Verbindung zur Stadt fehlt.'})
  if(anfrage)return Promise.resolve({error:'Warte auf die Bestätigung des Servers.'})
  return new Promise(ok=>{
   const n=++folge
   anfrage={n,ok,timer:setTimeout(()=>{antworte({error:'Antwort fehlt. Prüfe den Stadtstand.'});ws?.close()},18000)}
   if(!sende(null,{...d,t:'auftrag',v:stand.v,id:n}))antworte({error:'Verbindung unterbrochen.'})
  })
 }
 async function verwalte(d){
  const r=await befehl(d)
  text=r.error||r.text
  if(feld.open)menue()
  return !r.error
 }
 function verwaltungZeigen(){
  const {d,box}=reihe('Stadt verwalten','Leitung')
  d.open=verwaltung;d.ontoggle=()=>{if(d.isConnected)verwaltung=d.open}
  d.dataset.verwaltung=''
  const wahl=auswahl(stand.min,true)
  box.append(wahl,el('button','Tempo übernehmen',()=>verwalte({art:'tempo',min:Number(wahl.value)})),
   el('p','Ein persönlicher Link pro Mitspieler. Sperren trennt die Verbindung sofort. Ein neuer Link vergibt einen neuen persönlichen Hof.'))
  for(let ziel=1;ziel<=4;ziel++){
   const p=team.find(a=>a.nr===ziel),da=stand.belegt[ziel],wert=lesen(links(ziel))
   const row=el('div'),s=el('output')
   row.dataset.platz=ziel
   row.append(el('b','Platz '+ziel+' · '+(p?.name||(da?'Vergeben':'Frei'))))
   if(da){
    if(gueltig(wert))row.append(el('button','Baulink kopieren',()=>kopiere(link(id,wert),s)))
    row.append(el('button','Sperren',async()=>{
     if(!confirm('Platz '+ziel+' sperren? Der bisherige Baulink verliert seinen Zugang.'))return
     if(await verwalte({art:'sitz',ziel,code:null}))localStorage.removeItem(links(ziel))
    }))
   }else row.append(el('button','Baulink erstellen',async()=>{
    if(anfrage)return
    const wert=neu(),code=await hash('Zugang/'+wert)
    if(!merken(links(ziel),wert)){s.textContent='Der Gerätespeicher ist gesperrt.';return}
    await verwalte({art:'sitz',ziel,code})
   }))
   row.append(s);box.append(row)
  }
  const ausgabe=el('output')
  box.append(el('p','Bewahre deinen Leitungslink privat auf. Er gibt volle Kontrolle über die Serverstadt.'),
   el('button','Eigenen Leitungslink kopieren',()=>kopiere(link(id,key),ausgabe)),ausgabe,
   el('button','Serverstadt auflösen',()=>{
    if(!confirm('Die gemeinsame Stadt mit allen Fortschritten endgültig löschen? Dein lokales Original bleibt erhalten.'))return
    if(prompt('Gib zur Bestätigung LÖSCHEN ein.')==='LÖSCHEN')sende(null,{t:'aufloesen',bestaetigt:true,v:stand.v})
   }))
  feld.append(d)
 }
 function menue(){
  const ab=feld.open?feld.scrollTop:0
  const h=el('header'),titel=el('div'),zu=el('button','×',()=>feld.close())
  zu.setAttribute('aria-label','Schließen');zu.hidden=!spiel
  titel.append(el('small',bereit()?'Serverstadt · Online':fehler?'Serverstadt · Getrennt':'Serverstadt · Verbinde …'),
   el('h2',stand?.name||'Gemeinsam spielen'))
  h.append(titel,zu);feld.replaceChildren(h)
  if(bereit()&&spiel){
   const info=el('section')
   info.className='mwBauen'
   const tag=el('b','Tag '+(stand.tag+1)+' · '+(stand.pause?'Uhr angehalten':stand.min+' min pro Tag'))
   info.append(tag,el('p',(nr?'Platz '+nr:'Leitung')+' · '+team.length+' von 5 online'),
    el('button','Koop auf der Insel',()=>{feld.close();spiel.koopinsel()}),
    el('button','Inselhof planen',()=>{feld.close();spiel.serverBau(true)}),
    el('button','Bauen',()=>{feld.close();spiel.serverBau(false)}))
   feld.append(info)
   const aus=el('output',text);aus.setAttribute('role','status');feld.append(aus)
   if(!nr)verwaltungZeigen()
   if(team.length>1)feld.append(ort.treffpunkt(),ort.liste(feld))
   bund.zeichne()
   feld.append(el('button','Gemeinsam spielen',()=>{feld.close();spiel.zusammen()}))
  }else{
   feld.append(el('p',fehler||'Der Server lädt den aktuellen Stadtstand.'))
   if(fehler&&!ende)feld.append(el('button','Erneut verbinden',verbinde))
  }
  const aus=el('button','Zurück zum Hauptmenü',()=>location.assign(location.pathname))
  aus.className='mwAbreise';feld.append(aus)
  if(!feld.isConnected)document.body.append(feld)
  if(!feld.open)feld.showModal()
  feld.scrollTop=ab
 }
 function sprachverbindung(){
  if(peer||!window.Peer||!window.AbanNet)return
  try{
   const p=peer=new Peer(undefined,AbanNet.options({host:AbanNet.servers[0],port:443,secure:true,debug:0}))
   AbanNet.watch(p,{active:()=>p===peer})
   p.on('open',()=>bund?.aktuell())
   p.on('connection',c=>c.close())
   p.on('call',ruf=>peer===p?ton.anruf(ruf):ruf.close())
   p.on('error',()=>{})
   p.on('close',()=>{if(peer===p){peer=null;ton.ende()}})
  }catch{peer=null}
 }
 async function empfange(s,raw){
  if(s!==ws)return
  if(typeof raw==='string'){
   const d=JSON.parse(raw)
   if(d.t==='platz'){
    if(!Number.isInteger(d.nr)||d.nr<0||d.nr>4)throw Error()
    nr=d.nr;heim=d.heim;ort.anmelden(nr)
    if(!bund)bund=gemeinschaft({feld,el,gast:!!nr,server:true,spiel:()=>spiel,recht:bereit,ton,
     live:bereit,dauer:{info:()=>({})},schritt:m=>befehl({art:'arbeit',m})})
   }
   if(d.t==='stand')kopf=d
   if(d.t==='antwort'&&anfrage?.n===d.id)antworte(d.result)
   if(d.t==='uhr'&&stand?.v===d.v)spiel?.clock({day:d.tag,hour:d.stunde})
   if(d.t==='treffpunkt')ort.nachricht(d)
   if(d.t==='stimmen')ton.besetzung(d.alle)
   if(d.t==='orte'){
    const anders=team.map(p=>p.spur).join()!==d.alle.map(p=>p.spur).join()
    team=d.alle;ort.empfang(team)
    if(anders&&feld.open&&spiel)menue()
   }
   return
  }
  if(!kopf||nr==null)throw Error()
  const world=await welt(raw)
  if(s!==ws)return
  world.hour=kopf.stunde
  const d={mode:kopf.mode,world,speed:kopf.pause?0:1}
  const erster=!offen
  stand=kopf;kopf=null;offen=true;anzahl=0;fehler=''
  if(spiel)spiel.load(d)
  else boot=d
  if(erster){
   if(ablegen({id,nr,key,name:world.name}))history.replaceState(null,'',location.pathname+'#server='+id+'&sitz='+nr)
   sprachverbindung()
   if(start){const fn=start;start=null;feld.close();fn()}
   else if(spiel)spiel.note('Wieder mit der Serverstadt verbunden.')
   if(spiel)ort.abgleich()
  }
  document.documentElement.dataset.stadtnetz='an'
  if(feld.open&&spiel)menue()
 }
 function verbinde(){
  if(ende||ws&&ws.readyState<2)return
  clearTimeout(wartet)
  if(!gueltig(key)){ende=true;fehler='Für diese Stadt fehlt der persönliche Link.';menue();return}
  if(!navigator.onLine){fehler='Kein Internet. Wir verbinden dich automatisch.';if(feld.open)menue();return}
  const s=ws=new WebSocket(basis.replace(/^http/,'ws')+'/'+id,['stadt1',key])
  s.binaryType='arraybuffer'
  let aufnahme=Promise.resolve(),letzte=Date.now()
  const uhr=setInterval(()=>{
   if(s!==ws||s.readyState>1)return clearInterval(uhr)
   if(Date.now()-letzte>32000&&!document.hidden)s.close()
   else sende(null,{t:'ping'})
  },10000)
  s.onmessage=e=>{
   letzte=Date.now()
   aufnahme=aufnahme.then(()=>empfange(s,e.data)).catch(()=>s.close(4010,'Neuer Stand nötig'))
  }
  s.onclose=e=>{
   clearInterval(uhr)
   if(s!==ws)return
   ws=null;offen=false;team=[];kopf=null
   antworte({error:'Verbindung verloren. Prüfe den letzten Auftrag.'})
   ton.ende();peer?.destroy();peer=null;ort.ende()
   ende=[4003,4004,4005].includes(e.code)
   if(e.code===4003||e.code===4005)localStorage.removeItem(karte(id,nr))
   if(e.code===4005){
    for(let i=1;i<=4;i++)localStorage.removeItem(links(i))
   }
   fehler=e.code===4004?'Dieser Platz ist schon auf einem anderen Gerät geöffnet.':
    e.code===4005?'Die Serverstadt wurde aufgelöst.':ende?'Dieser Baulink ist gesperrt.':
    'Keine Verbindung. Prüfe deinen persönlichen Link. Wir versuchen es automatisch erneut.'
   document.documentElement.dataset.stadtnetz='wartet'
   spiel?.clock({day:stand?.tag,hour:spiel.state().world.hour,speed:0})
   spiel?.update()
   if(!spiel||feld.open||ende)menue()
   else spiel.note(fehler)
   if(!ende)wartet=setTimeout(verbinde,Math.min(30000,2000*2**Math.min(anzahl++,4)))
  }
 }
 addEventListener('online',verbinde)
 addEventListener('pagehide',()=>{ende=true;clearTimeout(wartet);ws?.close();ton.ende();peer?.destroy()})
 document.addEventListener('visibilitychange',()=>{
  if(!document.hidden){if(bereit())sende(null,{t:'ping'});else verbinde()}
 })
 rundgangFreunde(menue,()=>spiel)
 return {
  gast:true,server:true,get boot(){return boot},get platz(){return nr},get heimplatz(){return heim},
  get minuten(){return stand?.min||15},
  get gastfigur(){return lesen('menschheit.serverfigur.'+id+'.'+nr)},
  merkeFigur(f){merken('menschheit.serverfigur.'+id+'.'+nr,f)},
  besuch(fn){start=fn;menue();verbinde()},freunde:menue,publish(){},wechsel(){},
  verbinden(g){
   spiel=g
   if(boot&&boot.world!==g.state().world)g.load(boot)
   boot=null;ort.abgleich()
  },
  gastRaum:{
   role:'guest',invited:false,publish(){},close(){ws?.close()},
   get editable(){return bereit()},
   get hinweis(){return 'Warte auf die Verbindung zur Serverstadt.'},
   mithelfen:m=>befehl({art:'arbeit',m}),
   send(m){
    if(!bereit())return false
    if(m.a==='speed'){menue();return true}
    befehl({art:'stadt',m}).then(r=>spiel.note(r.error||r.text||'Auftrag gespeichert.'))
    return true
   }
  }
 }
}
