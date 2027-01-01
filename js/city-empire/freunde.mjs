// Die klassische Partie bleibt getrennt. Pro Profil und Stadt gibt es einen eigenen Zugang.
export function freunde({szene,key,name,welt:wahl,dialog,fenster,taste,text,el,tonfolge,welten,titel,farben,bau,stufen,frei}){
 const $=id=>document.getElementById(id)
 const basis='https://menschheit-inseln.allengchour.workers.dev/empire/'
 const zufall=()=>Array.from(crypto.getRandomValues(new Uint8Array(32)),b=>b.toString(16).padStart(2,'0')).join('')
 const ort=key+'.freunde1'
 const liste=()=>JSON.parse(localStorage.getItem(ort)||'[]')
 const nummer=i=>String(i).padStart(2,'0')
 let stand,zugang,aktiv=false,besetzt=false,waehle=1,fehlt=false,danach=null
 function speichern(e){
  const alle=liste().filter(a=>a.id!==e.id)
  localStorage.setItem(ort,JSON.stringify([e,...alle]))
 }
 function start(){
  const welt=wahl()
  let alle
  try{alle=liste()}catch{return dialog('Speicher blockiert',text('Erlaube den lokalen Speicher, damit dein Zugang erhalten bleibt.'))}
  dialog('Freundesstadt',text('Baut zusammen ohne feste Züge. Bis zu sechs Personen können jederzeit weiterspielen.'),
   ...alle.map(e=>taste((e.offen?'Erneut verbinden':'Weiter')+' · '+(welten[e.welt]?.[0]||'Einladung')+' · '+e.id.slice(0,4),()=>verbinden(e),!e.offen)),
   taste(welten[welt][0]+' gründen',()=>verbinden({id:zufall().slice(0,32),welt,code:zufall(),offen:'neu'}),!alle.length),
   text('Dein Zugang bleibt in diesem Profil auf diesem Gerät. Der Spielstand liegt auf dem Server.'))
 }
 function verbinden(e){
  if(besetzt)return
  try{speichern(e)}catch{return dialog('Speicher voll',text('Dein Zugang konnte nicht gespeichert werden.'))}
  zugang=e
  dialog('Freundesstadt',text('Verbinde …'))
  senden(e.offen||'lesen',{name,welt:e.welt,ticket:e.ticket},true)
 }
 function einladung(){
  const treffer=location.hash.match(/^#stadt=([a-f0-9]{32})\.([a-f0-9]{64})$/)
  if(!treffer)return
  const [,id,ticket]=treffer
  dialog('Einladung zur Stadt',text('Du spielst als '+name+'. Dein Spielname ist für die Gruppe sichtbar.'),
   taste('Beitreten',()=>{
    let e
    try{e=liste().find(a=>a.id===id)}catch{return start()}
    verbinden(e&&!e.offen?e:{id,code:e?.code||zufall(),ticket,offen:'beitritt'})
   },true))
 }
 async function senden(art,werte={},einstieg=false){
  if(besetzt||(!aktiv&&!einstieg))return
  besetzt=art
  const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),12000)
  let erneut=false
  try{
   const res=await fetch(basis+zugang.id+(art==='neu'?'/neu':''),{
    method:'POST',headers:{'Content-Type':'application/json'},credentials:'omit',referrerPolicy:'no-referrer',
    body:JSON.stringify({code:zugang.code,rev:stand?.rev,zeit:stand?.zeit,art,...werte}),signal:controller.signal})
   const neu=await res.json()
   if(!res.ok){
    const msg=neu.error||neu.msg||'Versuche es erneut.'
    if(einstieg){
     if(zugang.offen==='beitritt'&&res.status===409)localStorage.setItem(ort,JSON.stringify(liste().filter(a=>a.id!==zugang.id)))
     dialog('Verbindung',text(msg),taste('Zurück',start))
    }
    else if(art!=='lesen'){dialog('Hinweis',text(msg));erneut=res.status===409}
    else{fehlt=true;$('daten').textContent=msg}
    return
   }
   if(einstieg){
    zugang={id:zugang.id,code:zugang.code,welt:neu.welt}
    speichern(zugang)
    history.replaceState(null,'',location.pathname+location.search)
    aktiv=true
    $('start').hidden=true;$('spiel').hidden=false;document.body.classList.add('spielt')
    $('marke').textContent=welten[neu.welt][0]+' · '+zugang.id.slice(0,4)
    $('besitz').onclick=besitz;$('journal').onclick=markt
    $('wechsel').onclick=menue;$('hilfe').onclick=hilfe
    $('weg').onclick=e=>{e.preventDefault();menue()}
   }
   const aenderung=!stand||stand.rev!==neu.rev||stand.zeit!==neu.zeit
   stand=neu
   if(art!=='lesen'||einstieg)fenster.close()
   if(werte.i!==undefined)waehle=werte.i
   if(aenderung||fehlt)zeichnen()
   fehlt=false
   if(art==='einladen')teilen(werte.ticket)
   else if(art!=='lesen')tonfolge(392,523,659)
  }catch{
   fehlt=true
   if(einstieg)dialog('Server nicht erreichbar',taste('Erneut versuchen',()=>verbinden(zugang),true))
   else{
    $('daten').textContent='Offline · Verbinde erneut …'
    if(art!=='lesen')dialog('Noch nicht bestätigt',text('Prüfe nach der Rückkehr deinen Besitz.'))
   }
  }finally{
   clearTimeout(timer);besetzt=false
   const weiter=danach;danach=null
   if(weiter)weiter()
   else if(erneut)aktualisieren()
  }
 }
 // Jede Bestätigung gehört genau zum angezeigten Preis.
 function aktion(t,art,daten={},gold=true){
  const rev=stand.rev,zeit=stand.zeit
  function ausloesen(){
   if(besetzt==='lesen'){danach=ausloesen;return}
   if(stand.rev!==rev||stand.zeit!==zeit)return dialog('Markt aktualisiert',text('Bitte prüfe den neuen Stand.'))
   const werte=typeof daten==='function'?daten():daten
   if(art==='anbieten'&&typeof daten==='function'&&(!Number.isInteger(werte.preis)||werte.preis<1||werte.preis>9999999))
    return dialog('Preis prüfen',text('Wähle eine ganze Zahl von 1 bis 9.999.999.'))
   senden(art,werte)
  }
  return taste(t,ausloesen,gold)
 }
 function teilen(ticket){
  const url='https://abannews.com/city-empire#stadt='+zugang.id+'.'+ticket
  const feld=el('input','');feld.value=url;feld.readOnly=true;feld.onclick=()=>feld.select()
  const kopie=taste('Link kopieren',async()=>{
   try{await navigator.clipboard.writeText(url);kopie.textContent='Kopiert'}catch{feld.select()}
  })
  dialog('Freund einladen',text('Gilt einmal, 24 Stunden. Ein neuer Link ersetzt den alten.'),
   navigator.share&&taste('Link teilen',()=>navigator.share({title:'City Empire',url}).catch(()=>{}),true),kopie,feld)
 }
 function menue(){
  dialog('Freundesstadt',text('Automatisch gespeichert · '+stand.leute.length+' von 6 Plätzen'),
   stand.ich===0&&stand.leute.length<6&&aktion('Freund einladen','einladen',()=>({ticket:zufall()})),
   taste('Stadtchronik',()=>dialog('Stadtchronik',...stand.log.map(text))),
   taste('Spielregeln',hilfe),taste('Zurück zu City Empire',()=>location.reload()),taste('Alle Spiele',()=>location.assign('/spiele')))
 }
 function hilfe(){
  dialog('Eure Stadt',text('Tippe Grundstücke an. Kaufen, bauen und handeln geht jederzeit. Nur Spielgeld.'),
   text('Je fünf Minuten erhältst du 2 plus 1, 4, 9 oder 16 pro Grundstück je nach Ausbau. Ereignisse verändern die Erträge. Bis zu 24 Stunden Ruhezeit werden nachgeholt.'),
   text('Der Markt wechselt stündlich. Zwei verschiedene Mitglieder können gemeinsam den Express bauen. Dann verdienen alle 4 zusätzlich pro Auszahlung.'))
 }
 function besitz(){
  const meins=stand.land.filter(q=>q.id===stand.ich)
  dialog('Mein Besitz',text(meins.length+' Grundstücke · '+stand.ertrag+' je 5 Min.'),
   ...meins.map(q=>taste(titel(stand,q.i)+' · '+stufen[q.level],()=>details(q.i))),
   taste('Grundstücke suchen',markt,true))
 }
 function markt(){
  const a=stand,p=a.leute[a.ich]
  const offen=a.land.filter(q=>frei(q.i)&&(q.id<0||q.preis&&q.id!==a.ich)).sort((x,y)=>y.preis-x.preis)
  dialog('Markt · '+a.kurs+' %',text(a.ereignis+' · '+a.ertrag+' je 5 Min.'),
   taste('Bank und Aktien · '+p.aktien,bank),taste(a.bahn?'Express in Betrieb':'Express · '+a.projekt.length+'/2',bahn),
   ...offen.map(q=>taste(nummer(q.i)+' · '+titel(a,q.i)+' · '+(q.preis?'Angebot '+q.preis:a.preise[q.i]),()=>details(q.i))))
 }
 function bank(){
  const p=stand.leute[stand.ich]
  dialog('Bank',text('Geld '+p.geld+' · Kredit '+p.kredit+' · Aktien '+p.aktien+'/20'),
   p.aktien<20&&aktion('Aktie kaufen · '+stand.kurs,'aktie'),p.aktien>0&&aktion('Aktie verkaufen · '+stand.kurs,'verkauf'),
   p.kredit?aktion('330 zurückzahlen','tilgen'):aktion('300 leihen · 330 zurückzahlen','kredit',{},false))
 }
 function bahn(){
  dialog('Stadtexpress',text('Zwei Mitglieder zahlen je 200. Dann bekommt jeder dauerhaft 4 mehr je 5 Min.'),
   text(stand.bahn?'Eröffnet':stand.projekt.length+' von 2 Beiträgen'),
   !stand.bahn&&!stand.projekt.includes(stand.ich)&&aktion('Bahnhof bauen · 200','bahn'))
 }
 function details(i){
  if(!frei(i)){if(i===9)bahn();else markt();return}
  waehle=i;leiste()
  const q=stand.land[i],mein=q.id===stand.ich
  const preis=el('input','');preis.type='number';preis.min='1';preis.max='9999999';preis.value=stand.preise[i]+[0,95,260,495][q.level]
  preis.setAttribute('aria-label','Verkaufspreis')
  dialog(titel(stand,i),text((q.id<0?'Frei':stand.leute[q.id].name)+' · '+stufen[q.level]+' · '+[1,4,9,16][q.level]+' je 5 Min. vor Ereignissen'),
   !mein&&(q.id<0||q.preis>0)&&aktion('Kaufen · '+(q.preis||stand.preise[i]),'kaufen',{i}),
   mein&&!q.preis&&q.level<3&&aktion('Ausbauen · '+bau(q),'bauen',{i}),
   mein&&!q.preis&&text('Verkaufspreis für deine Gruppe'),mein&&!q.preis&&preis,
   mein&&!q.preis&&aktion('Zum Verkauf anbieten','anbieten',()=>({i,preis:preis.valueAsNumber}),false),
   mein&&q.preis>0&&aktion('Angebot zurückziehen · '+q.preis,'anbieten',{i,preis:0}))
 }
 function leiste(){
  const q=stand.land[waehle],p=stand.leute[stand.ich]
  $('daten').textContent=stand.ereignis+' · +'+stand.ertrag+' je 5 Min.'
  $('titel').textContent=titel(stand,waehle)
  $('info').textContent=(q.id<0?'Frei · '+stand.preise[q.i]:stand.leute[q.id].name+' · '+stufen[q.level])+'  /  Guthaben '+p.geld
  $('aktionen').replaceChildren(taste('Grundstück',()=>details(waehle),true),
   !stand.ich&&stand.leute.length<6?aktion('Einladen','einladen',()=>({ticket:zufall()}),false):taste('Express',bahn))
 }
 function zeichnen(){
  szene.anzeigen({...stand,zug:stand.ich},false)
  $('leiste').replaceChildren(...stand.leute.map(p=>{
   const b=taste((p.id===stand.ich?'Du':p.name)+' · '+p.geld,()=>dialog(p.name,text('Geld '+p.geld+' · Kredit '+p.kredit+' · Aktien '+p.aktien),
    ...stand.land.filter(q=>q.id===p.id).map(q=>taste(titel(stand,q.i),()=>details(q.i)))))
   b.style.setProperty('--c',farben[p.id]);return b
  }))
  leiste()
 }
 function aktualisieren(){if(aktiv&&!document.hidden)senden('lesen')}
 addEventListener('online',aktualisieren);addEventListener('pageshow',aktualisieren)
 document.addEventListener('visibilitychange',aktualisieren)
 setInterval(aktualisieren,12000)
 $('freunde').onclick=start
 einladung()
 return i=>{if(aktiv)details(i)}
}
