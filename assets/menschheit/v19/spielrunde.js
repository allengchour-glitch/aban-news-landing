// Private Stadt bleibt Eigentümerin der Datenkanäle. Kein Einladungsschlüssel im Kindfenster.
const spiele={
 jump:['Neon Jump','neon-jump-kampagne','NeonJump'],
 rallye:['Prisma Rallye','prisma-rallye','PrismaRallye'],
 wacht:['Nexus-Wacht','nexus-wacht','NexusWacht']
}
export function spielrunde({gast,liste,feld,sende,kanal,name,el,hinweis}){
 let aktiv
 function senden(d,ziel,ausser){
  if(gast)return sende(kanal(),d)
  for(const [c,p] of liste)if((ziel==null||ziel===p.nr)&&p.nr!==ausser)sende(c,d)
 }
 function ende(melden=true){
  const r=aktiv
  if(!r)return
  aktiv=null
  for(const timer of r.pausen.values())clearTimeout(timer)
  clearTimeout(r.frist);clearInterval(r.test)
  r.dialog.close();r.dialog.remove()
  delete document.documentElement.dataset.stadtspiel
  if(melden)senden({t:'stadtEnde',id:r.id})
 }
 function start({id,key,sitze,namen},platz){
  if(aktiv||!Object.hasOwn(spiele,key)||typeof id!=='string'||id.length>64||
    !Array.isArray(sitze)||sitze.length<2||sitze.length>4||sitze[0]!==0||
    new Set(sitze).size!==sitze.length||!sitze.every(x=>Number.isInteger(x)&&x>=0&&x<=4)||
    !Array.isArray(namen)||namen.length!==sitze.length||!namen.every(n=>typeof n==='string'&&n.length<=40))return
  const ich=sitze.indexOf(platz)
  if(ich<0)return
  const [titel,pfad,global]=spiele[key]
  feld.close()
  const dialog=el('dialog'),frame=el('iframe'),leiste=el('div'),info=el('span',titel+' lädt …')
  const r=aktiv={id,dialog,sitze,post:[],puffer:[],pausen:new Map(),key,namen}
  const heim=el('button','Zurück zur Stadt',()=>ende())
  dialog.id='stadtspiel'
  dialog.style.cssText='position:fixed;inset:0;padding:0;margin:auto;width:100%;height:100dvh;max-width:100%;max-height:100%;border:0;border-radius:0;background:#0b2528;color:white;display:flex;flex-direction:column'
  leiste.style.cssText='display:flex;align-items:center;justify-content:space-between;gap:5px;padding:calc(5px + env(safe-area-inset-top)) 10px 5px;font:600 14px system-ui'
  heim.style.cssText='background:#ffda80;color:#122f31;font:700 14px system-ui;border-radius:14px;border:0;min-height:44px;padding:6px 12px'
  frame.style.cssText='flex:1;width:100%;min-height:0;border:none;visibility:hidden'
  frame.title=titel;frame.referrerPolicy='no-referrer'
  dialog.oncancel=e=>{e.preventDefault();ende()}
  leiste.append(info,heim);dialog.append(leiste,frame)
  function fehler(){
   if(aktiv!==r)return
   ende();hinweis('Spielstart unterbrochen. Eure Stadt ist noch da.')
  }
  function laden(){
   if(aktiv!==r)return
   const w=frame.contentWindow,N=w[global]
   if(!N?.netz||!w.MP)return
   clearInterval(r.test)
   const status=[]
   const netz={code:'TEAM',role:gast?'join':'host',ready:Promise.resolve(),status:'connected',namen,platz:ich,
    gaeste:()=>sitze.slice(1).map((_,i)=>i+1),onMessage:f=>r.post.push(f),onStatus:f=>status.push(f),close:()=>{}}
   for(const art of ['send','sendFast','sendAn','sendFastAn','sendAusser','sendFastAusser']){
    netz[art]=(...args)=>{
     if(aktiv!==r)return
     const daten=args.pop(),nr=sitze[args[0]]
     if(args.length&&nr==null)return
     senden({t:'stadtPost',id,daten},art.endsWith('An')?nr:null,art.endsWith('Ausser')?nr:null)
    }
   }
   w.document.addEventListener('click',e=>{
    if(e.target.closest?.('a[href]')){e.preventDefault();e.stopImmediatePropagation();ende()}
   },true)
   w.MP.host=w.MP.mehrHost=w.MP.joinMehr=()=>netz
   N.steht=false
   if(!N.P.aktiv())(N.P.neu||N.P.anlegen).call(N.P,namen[ich].slice(0,14),ich)
   if(gast)N.netz.betrete(netz.code)
   else N.netz.oeffne()
   for(const f of status)f('connected')
   r.test=setInterval(()=>{
    if(r.post.length)for(const m of r.puffer.splice(0))for(const f of r.post)f(m)
    if(!gast&&N.netz.phase==='lobby'&&N.netz.leute.length===namen.length)N.netz.los()
    if(N.netz.aktiv()){
     clearTimeout(r.frist);clearInterval(r.test)
     N.steht=false;frame.style.visibility='visible';info.textContent=titel+' · '+namen.length
     dialog.dataset.aktiv=key
    }
   },180)
  }
  if(!gast)senden({t:'stadtStart',id,key,sitze,namen})
  document.documentElement.dataset.stadtspiel=key
  frame.src='/'+pfad+'?duo=1'
  document.body.append(dialog);dialog.showModal()
  r.frist=setTimeout(fehler,135000)
  r.test=setInterval(()=>{try{laden()}catch{fehler()}},180)
 }
 function eingang(d,nr){
  if(gast&&d.t==='stadtStart'){
   if(aktiv&&aktiv.id!==d.id)ende(false)
   start(d,nr);return
  }
  if(!aktiv||aktiv.id!==d.id)return
  const von=aktiv.sitze.indexOf(nr)
  if(von<1)return
  if(d.t==='stadtEnde'){ende(!gast);return}
  if(d.t!=='stadtPost'||!d.daten||typeof d.daten!=='object')return
  const m=gast?d.daten:{...d.daten,_von:von}
  if(!aktiv.post.length){if(aktiv.puffer.length<120)aktiv.puffer.push(m);return}
  for(const fn of aktiv.post)fn(m)
 }
 function auswahl(){
  if(gast||!liste.size||liste.size>3)return
  const box=el('details')
  box.append(el('summary','Spiel wechseln · '+(liste.size+1)))
  for(const [key,[titel]] of Object.entries(spiele))box.append(el('button',titel,()=>{
   if(!liste.size||liste.size>3||[...liste.keys()].some(c=>!c.open))return
   const p=[...liste.values()]
   start({id:crypto.randomUUID(),key,sitze:[0,...p.map(x=>x.nr)],namen:[name(),...p.map(x=>x.name)]},0)
  }))
  feld.append(box)
 }
 // Bei einer Netzpause bleibt die laufende Runde erhalten. Nur auf demselben
 // privaten Platz fortsetzen. Neu geladene Fenster haben keinen Spielzustand.
 function pause(nr){
  if(!aktiv||!aktiv.sitze.includes(nr)||aktiv.pausen.has(nr))return
  aktiv.pausen.set(nr,setTimeout(()=>ende(),45000))
 }
 function zurueck(nr,id){
  if(!aktiv)return
  if(aktiv.id!==id||!aktiv.sitze.includes(nr)){ende(!gast);return}
  clearTimeout(aktiv.pausen.get(nr));aktiv.pausen.delete(nr)
 }
 return {eingang,auswahl,ende,pause,zurueck,get id(){return aktiv?.id}}
}
