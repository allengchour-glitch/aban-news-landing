import {spielrunde} from '../v19/spielrunde.js?v=d7f3fcce7e86'
import {dauerwelt} from '../v19/dauerwelt.js?v=3c88d674e32e'
import {gemeinschaft} from '../v19/gilde.js?v=7b6042dd1617'
import {stimmenraum} from '../v19/stimmenraum.js?v=6a46d960e56f'

// Privater PeerJS-Raum je Spielstand. Der Vermittler kennt nur die erste
// Hälfte der Einladung. Der zweite Teil wird im Datenkanal geprüft.
const gueltig=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s)
const neu=()=>Array.from(crypto.getRandomValues(new Uint8Array(32)),b=>b.toString(16).padStart(2,'0')).join('')
const el=(tag,text,fn)=>{
 const e=document.createElement(tag)
 if(text)e.textContent=text
 if(fn){e.type='button';e.onclick=fn}
 return e
}
function lese(k){try{return localStorage.getItem(k)}catch{return null}}
function merke(k,v){try{localStorage.setItem(k,v)}catch{}}
function name(gast){
 if(window.AbanOnline?.sichtbar){
  try{
   const a=JSON.parse(lese('abanProfile')),n=a.liste.find(p=>p.id===a.aktiv)?.name
   if(n)return String(n).slice(0,24)
  }catch{}
 }
 return gast?'Gast':'Gastgeber'
}
const MAX=4,block=3500,grenze=16000000
const moeglich=['origin','village','rundgang','nacht','saga']
export function freunde(kompass,serverkarte){
 const einladung=new URLSearchParams(location.hash.slice(1)).get('raum')
 const gast=gueltig(einladung)
 const figurKey=gast?'menschheit.figur.'+einladung.slice(0,32):null
 const rufname=()=>spiel?.figur?.()?.name||name(gast)
 const raeume=new Map(),liste=new Map(),verbindungen=new Map()
 let raum=gast?einladung:'',offline=!gast&&lese('menschheit.offline')==='1'
 let stadt,spiel,boot,start,peer,wieder,versuch=0,offen=false,server=0,geplant,letzte=0,version=0
 let empfangen=0,rechte=false,host,kanal,weg=false,naechster=0,zaehler,ladeprozent=null,team=false
 const bereit=()=>!!kanal?.open&&empfangen>0
 const status=()=>offline||!navigator.onLine?'Offline':(gast?bereit():offen)?'Verbunden':dauer.fern?'Dauerwelt':gast&&host?'Stadt wird geladen …':'Verbinde …'
 // Ein wechselnder Sitz ist kein Eigentumsnachweis. Der private Wert
 // bleibt bei diesem Gast und der Spielleitung, im Spielstand steht nur sein Hash.
 let sitz=0,folge=0,vergabe=0,anfrage,heimId,hof
 if(gast){
  const key='menschheit.hof.'+einladung.slice(0,32)
  hof=lese(key)
  if(!gueltig(hof)){hof=neu();merke(key,hof)}
 }
 function erledigt(result){
  const a=anfrage
  if(!a)return
  clearTimeout(a.uhr);anfrage=null;a.antwort(result)
 }
 function mithelfen(m){
  if(!bereit()||!rechte)return Promise.resolve({error:'Bitte um die Freigabe zum Mitbauen.'})
  if(anfrage)return Promise.resolve({error:'Die letzte Aktion wird noch bestätigt.'})
  return new Promise(antwort=>{
   const id=++folge
   anfrage={id,antwort,uhr:setTimeout(()=>erledigt({error:'Keine Bestätigung. Prüfe den Fortschritt.'}),16000)}
   if(!sende(kanal,{t:'arbeit',m,id,v:empfangen}))erledigt({error:'Keine Verbindung zur Stadt.'})
  })
 }
 // Den gleichen privaten Kanal nutzen. Positionsmeldungen haben weder
 // Schreibrechte auf die Stadt noch Einfluss auf die Spielstandsversion.
 const orte=kompass?.({gast,liste,spiel:()=>spiel,kanal:()=>kanal,sende,name:rufname,menue,
  mitbauen:()=>!gast||bereit()&&rechte})
 const feld=el('dialog')
 const runde=spielrunde({gast,liste,feld,sende,kanal:()=>kanal,name:rufname,el,hinweis:t=>spiel?.note?.(t)})
 // Die private Hofkennung bleibt beim Gast. Die Freigabe gilt nur in dieser Sitzung.
 const plaetze=new Map()
 feld.onclose=()=>clearInterval(zaehler)
 feld.oncancel=e=>{if(gast&&!spiel)e.preventDefault()}
 feld.id='mwRaum';feld.setAttribute('aria-label','Freunde')
 feld.addEventListener('keydown',e=>e.stopPropagation())
 function oeffne(daten,id){
  if(id)heimId=id
  if(spiel)spiel.load(daten)
  else{
   boot=daten
   if(start){const neu=start;start=null;feld.close();neu()}
  }
 }
 const live=()=>!!kanal?.open
 const ton=stimmenraum({gast,liste,kanal:()=>kanal,peer:()=>peer,sitz:()=>gast?sitz:0,name:rufname,
  bereit:()=>gast?bereit():!!liste.size,sende,neu,el,update:()=>bund.aktuell()})
 const dauer=dauerwelt({unterstuetzt:!!kompass,gast,raum:()=>raum,hof,neu,spiel:()=>spiel,offline:()=>offline,live,oeffne,update:()=>bund.aktuell()})
 const bund=gemeinschaft({feld,el,gast,spiel:()=>spiel,recht:()=>!gast||bereit()&&rechte,ton,dauer,live:bereit,
  async schritt(m){
   if(!gast){
    const r=spiel.gildenschritt(m,0,null,rufname())
    if(!r.error&&['entlassen','gruenden'].includes(m.was))dauer.sichern('gilde')
    return r
   }
   if(dauer.fern&&m.was==='dienst')return dauer.dienst(m.runde)
   if(m.was==='beitreten')m.marke=await dauer.abzeichen()
   return mithelfen(m)
  }})
 const link=()=>location.origin+'/menschheit#raum='+raum
 function raumFuer(id,alt){
  if(gast)return
  if(raeume.has(id))return raeume.get(id)
  const key='menschheit.raum.'+id,da=lese(key)
  const token=gueltig(alt)?alt:gueltig(da)?da:neu()
  raeume.set(id,token);merke(key,token)
  return token
 }
 function wechsel(id){
  if(gast||!spiel)return
  stadt=id
  const token=raumFuer(id)
  if(raum===token)return
  trennen();plaetze.clear();raum=token;bund.wechsel();dauer.wechsel();verbinde()
 }
 function aktualisiere(){
  orte?.abgleich()
  const zustand=status()
  document.documentElement.dataset.stadtnetz=offline?'aus':zustand==='Verbunden'?'an':'wartet'
  for(const t of document.querySelectorAll('#menuKey,[data-explore=menu],[data-fuss=menue]'))t.title='Menü · '+zustand
  if(feld.open)menue()
 }
 function zeigeFortschritt(){
  const balken=feld.open&&feld.querySelector('progress')
  if(!balken||ladeprozent==null)return
  balken.max=100;balken.value=ladeprozent
  feld.querySelector('header small').textContent='Stadt wird geladen · '+ladeprozent+' %'
 }
 function menue(){
  const ab=feld.open?feld.scrollTop:0
  const zu=el('button','×',()=>feld.close())
  zu.setAttribute('aria-label','Schließen')
  const kopf=el('header'),titel=el('div')
  clearInterval(zaehler)
  const anzeige=el('small',status())
  anzeige.setAttribute('role','status')
  titel.append(anzeige,el('h2','Freunde'))
  kopf.append(titel,zu);feld.replaceChildren(kopf)
  if(gast){
   if(!spiel)zu.hidden=true
   if(bereit()){
    feld.append(el('p',host+' · Gastgeber'),
     el('p',rechte?'Du darfst mitbauen. Der Gastgeber speichert die Stadt.':'Du schaust zu. Der Gastgeber kann dich mitbauen lassen.'))
    if(spiel&&orte){
     if(team)feld.append(orte.treffpunkt())
     feld.append(orte.liste(feld))
    }
   }else if(host){
    feld.append(el('p',host+' · Gastgeber'))
    const fortschritt=el('progress')
    fortschritt.setAttribute('aria-label','Spielstand empfangen')
    feld.append(fortschritt)
   }else{
    feld.append(el('p',navigator.onLine?dauer.eingeladen?(dauer.fern?'Du besuchst die Dauerwelt. Wir verbinden dich wieder, sobald die Spielleitung zurückkehrt.':'Du kannst die Dauerwelt auch ohne die Spielleitung besuchen.'):'Der Gastgeber muss die Stadt geöffnet haben. Wir verbinden dich automatisch.':'Sobald du wieder Internet hast, verbinden wir dich automatisch.'))
    if(navigator.onLine){
     const knopf=el('button','Jetzt verbinden',()=>{trennen();verbinde()})
     const sekunden=()=>{
      const rest=Math.ceil((naechster-Date.now())/1000)
      anzeige.textContent=rest>0?'Neuer Versuch in '+rest+' s':status()
      knopf.disabled=!wieder&&!!peer
     }
     sekunden();zaehler=setInterval(sekunden,500)
     feld.append(knopf)
    }
   }
  }else if(offline){
   feld.append(el('p','Du spielst offline. In den Einstellungen kannst du deine Stadt wieder verbinden.'))
  }else{
   runde.auswahl()
   if(liste.size&&orte)feld.append(orte.treffpunkt())
   const teile=el('section'),status=el('output')
   teile.className='mwTeilen'
   const qr=el('canvas')
   qr.setAttribute('aria-label','QR-Code für die private Einladung')
   if(window.qrcode){
    const q=window.qrcode(0,'M')
    q.addData(link());q.make()
    const n=q.getModuleCount(),ctx=qr.getContext('2d')
    qr.width=qr.height=(n+8)*6
    ctx.fillStyle='#fff';ctx.fillRect(0,0,qr.width,qr.height);ctx.fillStyle='#0b3531'
    for(let j=0;j<n;j++)for(let i=0;i<n;i++)if(q.isDark(j,i))ctx.fillRect(24+6*i,24+6*j,6,6)
    teile.append(qr)
   }
   const rechts=el('div')
   rechts.append(el('b','Privat einladen'),el('p','Nur mit deinem Link. Gäste schauen zuerst zu.'),el('button','Link kopieren',async()=>{
    try{await navigator.clipboard.writeText(link());status.textContent='Link kopiert'}
    catch{const input=el('input');input.value=link();input.readOnly=true;status.replaceChildren(input);input.select()}
   }),status)
   teile.append(rechts)
   feld.append(teile,el('h3','In der Stadt · '+(1+liste.size)),el('p',rufname()+' · Du'))
   if(liste.size&&orte)feld.append(orte.liste(feld))
   for(const [c,p] of liste){
    const row=el('div');row.className='mwPerson';row.dataset.sitz=p.nr
    row.append(el('b',p.name+' · '+p.nr),el('button',p.darf?'Recht entziehen':'Mitbauen erlauben',()=>{
     if(!liste.has(c))return
     p.darf=!p.darf
     if(p.besuch)plaetze.set(p.besuch,{nr:p.nr,darf:p.darf,bis:Date.now()+1200000})
     if(!p.darf)orte?.abmelden(p.nr)
     if(!sende(c,{t:'recht',darf:p.darf}))c.close()
     menue()
    }))
    feld.append(row)
   }
  }
  if(!gast&&!offline&&spiel&&serverkarte)feld.append(serverkarte(spiel))
  if(!offline)bund.zeichne()
  if(spiel?.zusammen&&(!gast||bereit()))feld.append(el('button','Gemeinsam spielen',()=>{feld.close();spiel.zusammen()}))
  if(gast){
   const ende=el('button','Besuch beenden',()=>location.assign('/menschheit'))
   ende.className='mwAbreise';feld.append(ende)
  }
  if(!feld.isConnected)document.body.append(feld)
  if(!feld.open)feld.showModal()
  feld.scrollTop=ab
  zeigeFortschritt()
 }
 rundgangFreunde(menue,()=>spiel)
 function sende(c,d){
  if(!c?.open)return false
  try{c.send(d);return true}catch{return false}
 }
 // Für jeden Gast eine eigene Warteschlange. Ein langsames Gerät bremst die anderen nicht.
 function schreibe(c,p){
  if(!liste.has(c)||!p.paket)return
  const {json,v}=p.paket
  let n=0
  while(p.i<json.length&&n++<40&&(c.bufferSize||0)<30&&(c.dataChannel?.bufferedAmount||0)<350000){
   const i=p.i,s=json.slice(i,i+block)
   p.i+=s.length
   if(!sende(c,{t:'state',v,i,s,n:json.length,end:p.i===json.length})){c.close();return}
  }
  if(p.i<json.length){p.timer=setTimeout(()=>schreibe(c,p),24);return}
  p.i=0;p.paket=p.danach;p.danach=null
  if(p.paket)p.timer=setTimeout(()=>schreibe(c,p),32)
 }
 function snapshot(){
  geplant=null
  if(!spiel||gast||!liste.size||stadt!==spiel.id())return
  const zustand=spiel.state()
  const json=JSON.stringify({...zustand,mode:zustand.world.saga?'saga':zustand.world.cities[0].origin?'origin':'village'})
  if(json.length>grenze){for(const c of liste.keys())sende(c,{t:'hinweis',s:'Die Stadt ist zu groß für die Übertragung.'});return}
  const paket={json,v:++version}
  letzte=Date.now()
  for(const [c,p] of liste){
   if(p.paket)p.danach=paket
   else{p.paket=paket;schreibe(c,p)}
  }
 }
 function publish(){
  if(!gast&&liste.size&&!geplant)geplant=setTimeout(snapshot,Math.max(50,letzte+800-Date.now()))
 }
 function empfang(c){
  // PeerJS sendet bei einem abgebrochenen Aufbau vor „open“ kein „close“.
  // Auch hier die Frist und den Puls beenden und die nächste Vermittlung starten.
  function beenden(){
   clearInterval(ping);clearTimeout(frist)
   if(!verbindungen.delete(c))return
   const p=liste.get(c)
   clearTimeout(p?.timer);liste.delete(c)
   if(p){
    if(p.besuch)plaetze.set(p.besuch,{nr:p.nr,darf:p.darf,bis:Date.now()+1200000})
    if(p.besuch)runde.pause(p.nr);else runde.ende()
    orte?.abmelden(p.nr);ton.entfernt(p)
   }
   if(gast){
    if(!begruesst)server=1-server
    getrennt();erneut()
   }
   aktualisiere()
  }
  function abbrechen(){beenden();c.close()}
  verbindungen.set(c,beenden)
  let text='',nr=0,begruesst=false,frist=setTimeout(abbrechen,18000),zuletzt=Date.now(),ab=0
  // Nach einer blockierten Renderphase zuerst wieder senden und der
  // Gegenstelle Zeit für eine Antwort geben, bevor wir den Kanal schließen.
  let puls=Date.now(),ausstehend=0
  const ping=setInterval(()=>{
   if(!c.open||!begruesst)return
   const jetzt=Date.now()
   if(jetzt-puls>10000||document.hidden)ausstehend=0
   else if(jetzt-zuletzt>30000&&++ausstehend>=4){abbrechen();return}
   puls=jetzt
   if(gast)sende(c,{t:'ping'})
   else{
    const {world,speed}=spiel.state()
    sende(c,{t:'clock',day:world.day,hour:world.hour,speed})
   }
  },4500)
  c.on('open',()=>{
   if(gast)sende(c,{t:'hello',token:raum.slice(32),name:rufname(),hof,runde:runde.id})
  })
  c.on('error',abbrechen)
  c.on('data',d=>{
   if(!verbindungen.has(c)||!d||typeof d!=='object')return
   zuletzt=Date.now();ausstehend=0
   if(!begruesst){
    if(d.t!=='hello'||typeof d.name!=='string'||(!gast&&d.token!==raum.slice(32))){c.close();return}
    clearTimeout(frist);begruesst=true
    if(gast){
     if(!Number.isInteger(d.nr)||d.nr<1||d.nr>MAX)return abbrechen()
     runde.zurueck(d.nr,d.runde)
     heimId=null;sitz=d.nr;orte?.anmelden(d.nr);team=d.team===true
     frist=setTimeout(abbrechen,22000)
     host=d.name.slice(0,24)||'Gastgeber';rechte=false;kanal=c;empfangen=0;versuch=0;clearTimeout(wieder)
    }else{
     const besuch=gueltig(d.hof)?d.hof:null
     for(const [k,v] of plaetze)if(v.bis<Date.now())plaetze.delete(k)
     if(besuch)for(const [alt,p] of liste)if(p.besuch===besuch){verbindungen.get(alt)?.();alt.close()}
     if(liste.size>=MAX)return abbrechen()
     const vorher=plaetze.get(besuch)
     const belegt=new Set(Array.from(liste.values(),p=>p.nr))
     const id=vorher&&!belegt.has(vorher.nr)?vorher.nr:[1,2,3,4].find(n=>!belegt.has(n))
     liste.set(c,{name:d.name.trim().slice(0,24)||'Gast',nr:id,spur:++vergabe,besuch,darf:!!vorher?.darf,i:0})
     runde.zurueck(id,vorher?.nr===id?d.runde:null)
     sende(c,{t:'hello',name:rufname(),nr:id,team:!!orte,runde:runde.id})
     if(vorher?.darf)sende(c,{t:'recht',darf:true})
     orte?.begruesse(c)
     if(gueltig(d.hof)&&crypto.subtle){
      crypto.subtle.digest('SHA-256',new TextEncoder().encode(d.hof)).then(bytes=>{
       const p=liste.get(c)
       if(!p)return
       p.heim=Array.from(new Uint8Array(bytes),b=>b.toString(16).padStart(2,'0')).join('')
       sende(c,{t:'hof',id:p.heim})
      }).catch(()=>{})
     }
     publish()
    }
    aktualisiere();return
   }
   if(!gast){
    const p=liste.get(c)
    if(!p||stadt!==spiel.id())return
    if(d.t==='stadtPost'||d.t==='stadtEnde')return runde.eingang(d,p.nr)
    if(d.t==='stimme'){ton.meldung(p,d);return}
    if(d.t==='ort'){
     const vorher=p.name
     orte?.gastort(p,d.ort,d.figur)
     if(feld.open&&p.name!==vorher){
      const zeile=feld.querySelector('[data-sitz="'+p.nr+'"] b')
      if(zeile)zeile.textContent=p.name+' · '+p.nr
     }
     return
    }
    if(d.t==='ruf'){
     const jetzt=Date.now()
     if(!p.rufzeit||jetzt-p.rufzeit>=2000){p.rufzeit=jetzt;p.rufe=0}
     if(++p.rufe<=5)orte?.anliegen(p,d)
     return
    }
    if(d.t==='refresh')publish()
    // Gemeinsame Schritte sind an den konkreten Auftrag und Teilstand
    // gebunden. Eine parallele Werkstatt blockiert keinen Sammelkorb.
    if(d.t==='arbeit'){
     if(!Number.isSafeInteger(d.id)||d.id<=0||!Number.isSafeInteger(d.v)||d.v<1||d.v>version||
       !d.m||typeof d.m!=='object'||JSON.stringify(d.m).length>512)return
     const antworte=(result,v=0)=>sende(c,{t:'quittung',id:d.id,result,v})
     if(!p.darf)return antworte({error:'Du schaust zurzeit zu.'})
     if(Date.now()-ab<150||d.id<=(p.letzteArbeit||0))return antworte({error:'Prüfe zuerst den aktuellen Fortschritt.'})
     ab=Date.now();p.letzteArbeit=d.id
     if(d.m.art==='heim'&&d.m.was==='liefern'&&(!p.ort||p.ort.city!==d.m.city||p.ort.pferd!==d.m.pferd||Date.now()-p.gesehen>10000))
      return antworte({error:'Dein Pferd ist noch nicht zu sehen. Setze den Ritt im Stall fort.'})
     if(d.m.art==='dienst'&&d.v!==version)return antworte({error:'Die Stadt hat sich verändert. Prüfe die Schicht erneut.'})
     let r
     try{r=d.m.art==='gilde'?spiel.gildenschritt(d.m,p.nr,p.heim,p.name):spiel.helfen?.(d.m,p.nr,p.heim,Date.now()-p.gesehen<5000?p.ort:null)}catch{}
     if(!r||r.error)return antworte({error:r?.error||'Der Auftrag ist gerade nicht möglich.'})
     if(d.m.art==='gilde'){
      bund.aktuell()
      if(['beitreten','austreten'].includes(d.m.was))dauer.sichern('gilde')
     }
     antworte(r,version+1);publish();return
    }
    if(d.t==='act'&&p.darf&&Date.now()-ab>150&&JSON.stringify(d.a||{}).length<=4096){
     if(d.v!==version){
      sende(c,{t:'hinweis',s:'Die Stadt hat sich verändert. Bitte prüfe deinen Auftrag und tippe erneut.'})
      return
     }
     ab=Date.now()
     try{spiel.act(d.a)}catch{sende(c,{t:'hinweis',s:'Auftrag nicht möglich.'})}
     publish()
    }
    return
   }
   if(kanal!==c)return
   if(d.t==='stadtPost'||d.t==='stadtStart'||d.t==='stadtEnde')return runde.eingang(d,sitz)
   if(d.t==='stimmen'){ton.besetzung(d.alle);return}
   if(d.t==='hof'&&gueltig(d.id)){heimId=d.id;spiel?.update();bund.aktuell();return}
   if(d.t==='treffpunkt'&&team){orte?.nachricht(d);return}
   if(d.t==='orte'){
    const neu=orte?.empfang(d.alle)
    if(neu&&host!==neu){
     host=neu
     if(feld.open&&feld.querySelector('p'))feld.querySelector('p').textContent=host+' · Gastgeber'
    }
    return
   }
   if(d.t==='quittung'&&anfrage&&anfrage.id===d.id&&d.result&&Number.isSafeInteger(d.v)){
    if(d.v<=empfangen)erledigt(d.result)
    else anfrage.wartet=d
    return
   }
   if(d.t==='recht'){rechte=d.darf===true;aktualisiere();spiel?.update();return}
   if(d.t==='clock'){if(bereit())spiel?.clock(d);return}
   if(d.t==='hinweis'){spiel?.note(String(d.s).slice(0,120));return}
   if(d.t!=='state'||typeof d.s!=='string'||d.s.length>block||!Number.isSafeInteger(d.v)||d.v<=empfangen)return
   if(d.i===0){text='';nr=d.v}
   if(nr!==d.v||text.length!==d.i||text.length+d.s.length>grenze)return c.close()
   text+=d.s
   if(!empfangen){
    if(Number.isSafeInteger(d.n)&&d.n>0&&d.n>=text.length&&d.n<=grenze){
     const prozent=Math.floor(100*text.length/d.n)
     if(prozent!==ladeprozent){ladeprozent=prozent;zeigeFortschritt()}
    }
    clearTimeout(frist)
    if(!d.end)frist=setTimeout(abbrechen,22000)
   }
   if(!d.end)return
   try{
    const daten=JSON.parse(text);text=''
    if(!moeglich.includes(daten.mode)||!daten.world?.cities?.length)throw Error()
    const alt=feld.open&&JSON.stringify(spiel?.state()?.world?.gilde)
    oeffne(daten)
    dauer.verbunden()
    if(feld.open&&alt!==JSON.stringify(daten.world.gilde))bund.aktuell()
    const erster=!empfangen
    empfangen=nr
    if(erster){
     ladeprozent=null;aktualisiere()
     if(spiel){spiel.update();spiel.note?.(rechte?'Wieder verbunden. Du darfst mitbauen.':'Wieder verbunden. Du schaust zu.')}
    }
    if(anfrage?.wartet?.v<=nr)erledigt(anfrage.wartet.result)
   }catch{c.close()}
  })
  c.on('close',beenden)
 }
 function getrennt(){
  if(gast&&!weg)runde.pause(sitz);else runde.ende(false)
  const warDa=empfangen>0
  ton.ende()
  kanal=null;host=null;rechte=false;team=false;empfangen=0;ladeprozent=null
  erledigt({error:'Verbindung getrennt.'})
  if(gast&&spiel&&warDa){
   spiel.update()
   if(dauer.eingeladen)dauer.getrennt()
   spiel.note?.(dauer.fern?'Die Dauerwelt läuft weiter. Wir verbinden dich automatisch.':'Verbindung unterbrochen. Wir versuchen es weiter.')
  }
 }
 function trennen(){
  clearTimeout(wieder);wieder=null;naechster=0;clearTimeout(geplant);geplant=null
  const alt=peer;peer=null;offen=false;getrennt()
  orte?.ende()
  for(const p of liste.values()){
   clearTimeout(p.timer)
   if(p.besuch)plaetze.set(p.besuch,{nr:p.nr,darf:p.darf,bis:Date.now()+1200000})
  }
  liste.clear()
  const altverbindungen=[...verbindungen];verbindungen.clear()
  for(const [c,beenden] of altverbindungen){beenden();c.close()}
  alt?.destroy()
  aktualisiere()
 }
 function erneut(){
  if(wieder||weg||offline||!raum)return
  const pause=Math.min(20000,1600*2**Math.min(versuch++,4))
  naechster=Date.now()+pause
  wieder=setTimeout(()=>{wieder=null;verbinde()},pause)
 }
 function verbinde(){
  if(offline||weg||!raum||!navigator.onLine||peer&&!peer.destroyed&&(!gast||kanal?.open))return
  trennen()
  if(!window.Peer||!window.AbanNet)return erneut()
  const ziel='aban-stadt-2-'+raum.slice(0,32)
  try{
   const optionen=AbanNet.options({host:AbanNet.servers[server],port:443,secure:true,debug:0})
   const p=peer=new Peer(gast?undefined:ziel,optionen)
   AbanNet.watch(p,{active:()=>p===peer})
   p.on('open',()=>{
    if(peer!==p)return
    offen=true
    if(gast){if(!kanal&&!verbindungen.size)empfang(p.connect(ziel,{reliable:true,serialization:'json'}))}
    else versuch=0
    aktualisiere()
   })
   p.on('call',ruf=>peer===p?ton.anruf(ruf):ruf.close())
   p.on('connection',c=>{
    if(peer!==p||gast||verbindungen.size>=MAX+2)c.close()
    else empfang(c)
   })
   p.on('disconnected',()=>{if(peer===p){offen=false;aktualisiere()}})
   p.on('error',e=>{
    if(peer!==p||kanal?.open||liste.size)return
    if(e.type!=='unavailable-id')server=1-server
    trennen();erneut()
   })
   p.on('close',()=>{if(p===peer){peer=null;offen=false;aktualisiere();erneut()}})
  }catch{trennen();erneut()}
 }
 function wach(){
  if(document.hidden)return
  if(gast&&kanal?.open)sende(kanal,{t:'refresh'})
  else if(gast&&!kanal&&!verbindungen.size){versuch=0;verbinde()}
  else if(peer?.disconnected&&!liste.size){trennen();verbinde()}
  else if(!peer)verbinde()
  else publish()
 }
 addEventListener('pageshow',e=>{if(e.persisted){weg=false;wach()}})
 addEventListener('online',wach)
 document.addEventListener('resume',wach)
 addEventListener('offline',trennen)
 addEventListener('pagehide',()=>{weg=true;trennen()})
 document.addEventListener('visibilitychange',wach)
 return {
  dauerSichern:()=>dauer.sichern('speichern'),
  dauerhaft:id=>!gast&&!offline&&dauer.dauerhaft(raumFuer(id)),
  gast,get boot(){return boot},get offline(){return offline},raumFuer,wechsel,publish,freunde:menue,
  offlineSpielen(){if(gast)return;offline=!offline;merke('menschheit.offline',offline?'1':'0');if(offline)trennen();else verbinde();aktualisiere()},
  get gastfigur(){try{return gast&&JSON.parse(lese(figurKey))}catch{return null}},
  merkeFigur(f){if(gast)merke(figurKey,JSON.stringify(f))},
  get heimplatz(){return heimId},
  get platz(){return gast?sitz:0},
  gastRaum:gast?{
   mithelfen,
   role:'guest',invited:false,publish(){},close:trennen,
   get editable(){return bereit()&&rechte},
   send(a){return this.editable&&sende(kanal,{t:'act',a,v:empfangen})}
  }:null,
  besuch(fn){start=fn;menue();verbinde();if(dauer.eingeladen)setTimeout(()=>{if(!spiel&&!boot)dauer.besuchen()},4500)},
  verbinden(g,id){
   spiel=g
   if(!gast)wechsel(id)
   else{if(boot&&boot.world!==g.state().world)g.load(boot);boot=null;dauer.takt();sende(kanal,{t:'refresh'})}
   aktualisiere()
  }
 }
}

export function rundgangFreunde(menue,da){
 // Der Rundgang erstellt sein Menü jedes Mal neu und fokussiert es beim Öffnen.
 document.addEventListener('focusin',e=>{
  if(!da()||!e.target.matches?.('#muehlbach .egoMenue'))return
  const blatt=e.target,leiste=blatt.querySelector('.mKacheln')
  if(!leiste||leiste.querySelector('[data-fuss=freunde]'))return
  const b=el('button','',()=>{blatt.querySelector('[data-fuss=menueZu]').click();menue()})
  b.dataset.fuss='freunde'
  const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg'),pfad=document.createElementNS(ns,'path')
  svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('aria-hidden','true');svg.classList.add('ico')
  pfad.setAttribute('d','M8 3a4 4 0 1 0 0 8 4 4 0 1 0 0-8M1 21v-2a5 5 0 0 1 5-5h4a5 5 0 0 1 5 5v2m0-18a4 4 0 0 1 0 8m2 3a6 6 0 0 1 5 6v1')
  pfad.setAttribute('fill','none');pfad.setAttribute('stroke','currentColor');pfad.setAttribute('stroke-width','2')
  svg.append(pfad);b.append(svg,el('span','Freunde'));leiste.append(b)
 })
}
