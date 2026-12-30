// Ein befristetes Ziel je Runde. Nur der Gastgeber setzt Ort, Nummer,
// Rückmeldungen und Laufzeit. Die Spielstände bleiben davon unabhängig.
const dauer=120000
const arten={
 treffen:['Treffen','M5 21V4m0 1c5-4 10 4 15 0v10c-5 4-10-4-15 0'],
 bauen:['Bauen','M9 4h7l5 5-4 4-3-3L5 21l-3-3L12 8z'],
 sammeln:['Sammeln','M2 10h20l-3 10H5zM6 10l4-7m8 7-4-7m-4 11v2m4-2v2']
}
const platz=n=>Number.isInteger(n)&&n>=0&&n<=4
const bekannt=art=>typeof art==='string'&&Object.hasOwn(arten,art)
const element=(tag,text)=>{
 const e=document.createElement(tag)
 if(text)e.textContent=text
 return e
}
function symbol(art){
 const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg'),pfad=document.createElementNS(ns,'path')
 svg.setAttribute('viewBox','0 0 24 24')
 svg.setAttribute('aria-hidden','true')
 pfad.setAttribute('d',arten[art][1])
 svg.append(pfad)
 return svg
}

export function teamruf({gast,liste,spiel,kanal,sende,menue,mitbauen,ich,gruppe,pruefeOrt,knopf,meter}){
 let ruf,id=0,feld,ablauf,schild,frist
 function setze(neu){
  clearTimeout(frist)
  ruf=neu
  if(ruf)frist=setTimeout(()=>{setze(null);if(!gast)verteile()},Math.max(0,ruf.bis-Date.now()))
  else{schild?.b.remove();schild=null}
  if(feld?.isConnected)zeichne()
 }
 function begruesse(c){
  const rest=ruf&&ruf.bis-Date.now()
  if(!(rest>0))return sende(c,{t:'treffpunkt',id:0})
  const {id,art,von,ort,dabei}=ruf
  sende(c,{t:'treffpunkt',id,art,von,ort,dabei,rest})
 }
 function verteile(){
  for(const c of liste.keys())begruesse(c)
 }
 function nachricht(d){
  if(!gast)return
  if(d.id===0)return setze(null)
  const {id,art,von,dabei,rest}=d,ort=pruefeOrt(d.ort)
  if(!Number.isSafeInteger(id)||id<1||!bekannt(art)||!platz(von)||ort?.x==null||
    !Number.isInteger(rest)||rest<1||rest>dauer||!Array.isArray(dabei)||dabei.length>4||
    !dabei.every(n=>platz(n)&&n!==von)||new Set(dabei).size!==dabei.length)return
  setze({id,art,von,ort,dabei,bis:Date.now()+rest})
 }
 function abmelden(nr){
  if(!ruf||gast)return
  if(ruf.von===nr)setze(null)
  else if(ruf.dabei.includes(nr))setze({...ruf,dabei:ruf.dabei.filter(n=>n!==nr)})
  else return
  verteile()
 }
 function anliegen(p,d){
  if(gast)return
  const nr=p?.nr??0
  if(!ruf&&d.id===0&&bekannt(d.was)){
   // Bei Gästen zählt nur die zuletzt bestätigte Position im Raum.
   if(p&&(!p.darf||!(Date.now()-p.gesehen<5000)))return
   const ort=pruefeOrt(p?p.ort:spiel()?.ort())
   if(ort?.x==null||!spiel()?.stadtname(ort.city))return
   const {city,art,x,y,z,raum}=ort
   setze({id:++id,art:d.was,von:nr,ort:{city,art,x,y,z,raum},dabei:[],bis:Date.now()+dauer})
  }else if(ruf&&ruf.id===d.id&&ruf.bis>Date.now()){
   if(d.was==='ende'&&(nr===0||ruf.von===nr))setze(null)
   else if(nr!==ruf.von&&d.was==='komme'&&!ruf.dabei.includes(nr))setze({...ruf,dabei:[...ruf.dabei,nr]})
   else if(d.was==='absage'&&ruf.dabei.includes(nr))setze({...ruf,dabei:ruf.dabei.filter(i=>i!==nr)})
   else return
  }else return
  verteile()
 }
 function aktion(was){
  const d={t:'ruf',was,id:ruf?.id||0}
  if(gast)sende(kanal(),d)
  else anliegen(null,d)
 }
 function person(nr){
  if(ich()===nr)return 'Du'
  const name=gruppe().find(p=>p.nr===nr)?.name
  return nr?(name||'Gast')+' · '+nr:name||'Gastgeber'
 }
 function zeit(){
  if(!ruf||!ablauf?.isConnected)return
  const s=Math.max(0,Math.ceil((ruf.bis-Date.now())/1000))
  const t=Math.floor(s/60)+':'+String(s%60).padStart(2,'0')
  if(ablauf.textContent!==t)ablauf.textContent=t
 }
 function zeichne(){
  const titel=element('h3'),aktionen=element('div')
  titel.append(symbol('treffen'),ruf?arten[ruf.art][0]:'Team rufen')
  feld.replaceChildren(titel)
  if(!ruf){
   if(!mitbauen()){
    feld.append(element('p','Du kannst auf einen Ruf antworten. Für eigene Treffpunkte brauchst du die Baufreigabe.'))
    return
   }
   const da=pruefeOrt(spiel()?.ort())?.x!=null
   feld.append(element('p',da?(spiel()?.ort()?.art==='karte'?'Markiere die Kartenmitte für zwei Minuten.':'Markiere deinen Standort für zwei Minuten.'):'Wechsle zuerst auf die Karte oder zu deiner Figur.'))
   if(!da)return
   for(const [art,[text]] of Object.entries(arten)){
    const b=knopf(text,()=>aktion(art))
    b.dataset.ruf=art;b.prepend(symbol(art));aktionen.append(b)
   }
  }else{
   ablauf=element('small');titel.append(ablauf);zeit()
   const {ort,von,dabei}=ruf,zugesagt=dabei.includes(ich())
   const stadt=spiel()?.stadtname(ort.city)||'Stadt'
   feld.append(element('p',person(von)+' · '+stadt+(ort.raum?' · Im Haus':'')))
   const antwort=element('p',dabei.length?'Unterwegs · '+dabei.map(person).join(', '):'Noch keine Zusage')
   antwort.setAttribute('role','status');feld.append(antwort)
   if(von!==ich())aktionen.append(knopf(zugesagt?'Absagen':'Ich komme',()=>aktion(zugesagt?'absage':'komme')))
   aktionen.append(knopf('Ort zeigen',()=>{
    document.getElementById('mwRaum')?.close()
    spiel()?.zeigeOrt?.(ort)
   }))
   if(spiel()?.laufen&&!ort.raum&&spiel().ort()?.city===ort.city)aktionen.append(knopf('Hingehen',()=>{
    document.getElementById('mwRaum')?.close()
    spiel()?.laufen('punkt',{...ort,name:arten[ruf.art][0]})
   }))
   if(!gast||von===ich())aktionen.append(knopf('Beenden',()=>aktion('ende')))
  }
  feld.append(aktionen)
 }
 function treffpunkt(){
  feld=element('section');feld.className='mwRuf'
  zeichne()
  return feld
 }
 function marke(raum,belegt,bord,anordnung){
  if(!ruf)return
  if(ruf.bis<=Date.now()){setze(null);if(!gast)verteile();return}
  if(!schild){
   const b=knopf('',()=>{menue();document.getElementById('mwRaum').scrollTop=0})
   b.className='mwZiel'
   const pfeil=element('i'),wer=element('strong'),info=element('small')
   pfeil.setAttribute('aria-hidden','true')
   b.append(pfeil,wer,info);raum.append(b)
   schild={b,pfeil,wer,info}
  }
  const {b,pfeil,wer,info}=schild,{ort,von,dabei}=ruf
  const g=spiel(),q=g.peilung(ort),a=anordnung(q,innerWidth,innerHeight,belegt,bord)
  const titel=arten[ruf.art][0]+' · '+dabei.length
  const text=(q?meter(q.meter):g.stadtname(ort.city)||'Stadt')+' · '+(ich()===von?'Dein Ruf':dabei.includes(ich())?'Dabei':'Zum Ruf')
  if(wer.textContent!==titel)wer.textContent=titel
  if(info.textContent!==text)info.textContent=text
  b.setAttribute('aria-label',person(von)+' · '+titel+' Zusagen · '+text)
  b.style.transform='translate('+Math.round(a.x)+'px,'+Math.round(a.y)+'px) translate(-50%,-50%)'
  b.classList.toggle('mwImBild',a.innen);pfeil.hidden=!q
  pfeil.style.transform='rotate('+a.gedreht+'rad)'
  zeit()
 }
 return {treffpunkt,anliegen,abmelden,begruesse,nachricht,marke,ende:()=>setze(null)}
}
