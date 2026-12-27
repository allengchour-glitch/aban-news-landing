import {neuerCode} from '../v1/tresor.js'
import {gast,id,tab,liste,entfernen,anmelden,wieder,abmelden,sichern,rueckmeldung} from '../v1/welten.js'
const $=id=>document.getElementById(id),dialog=$('fenster'),feld=$('formen')
const pfade={
 kompass:'M12 2a10 10 0 1 0 0 20 10 10 0 1 0 0-20 M16.5 7.5l-3 6-6 3 3-6z',
 team:'M2 20v-1a6 6 0 0 1 12 0v1M8 4a3.5 3.5 0 1 1 0 7 3.5 3.5 0 0 1 0-7M16 4a3.5 3.5 0 0 1 0 7m1 2a6 6 0 0 1 5 6v1',
 links:'M20 12H4m7-7-7 7 7 7',rechts:'m9 5 7 7-7 7',ende:'M6 6l12 12M6 18 18 6',
 sonne:'M2 19h20M5 22h14M6 16a6 6 0 0 1 12 0M12 2v5M4 6l2.7 2.7M20 6l-2.7 2.7M1 12l2 .5m18 0 2-.5',
 person:'M16 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21a8 7 0 0 1 16 0',
 welt:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2c-5.8 5-5.8 15 0 20 5.8-5 5.8-15 0-20Z',
 ordner:'M3 7V5a2 2 0 0 1 2-2h4l3 3h7a2 2 0 0 1 2 2v1M3 7v11l2.7-7a2 2 0 0 1 2-1.3H22l-2.8 8.9A2 2 0 0 1 17.3 20H5a2 2 0 0 1-2-2',
 buch:'M12 6C9 4 5 4 2 5v14c4-1 7-1 10 1 3-2 6-2 10-1V5c-3-1-7-1-10 1v14',
 play:'M6 4v16l14-8Z',stumm:'M10 18V6l-5 4H2v4h3l5 4Zm6-8 5 5m-5 0 5-5',ton:'M10 18V6l-5 4H2v4h3l5 4Zm5-9c2 2 2 4 0 6m3-9c4 3 4 9 0 12',
 pc:'M4 4h16a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2ZM12 17v4m-4 0h8',
 wolke:'M6 18h13a4 4 0 1 0-1.5-7.8A6.5 6.5 0 0 0 5 9.4 4.4 4.4 0 0 0 6 18Z',
 kompass:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM16.5 7.5l-3 6-6 3 3-6z',
 dorf:'M2 11 12 3l10 8M5 9v12h14V9m-9 12v-8h4v8',
 nacht:'M20.5 14.5A9 9 0 1 1 9.5 3.3a8.5 8.5 0 0 0 11 11.2ZM17 2v6m-3-3h6',
 feuer:'M12 2c2 7-6 7-3 12-2-1-3-3-3-5-6 10 4 15 10 12 5-2 6-10 1-14 0 2 0 3-1 4C16 7 15 4 12 2Z',
 weg:'M4 6h16M10 3h4l1 3M6 6l1 15h10l1-15m-8 4v7m4-7v7',
 kopie:'M9 8h11v13H9zM15 5V3H4v13h2'
}
const icon=n=>'<i aria-hidden="true"><svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="'+pfade[n]+'"/></svg></i>'
for(const e of document.querySelectorAll('[data-icon]'))e.outerHTML=icon(e.dataset.icon)
const esc=s=>String(s).replace(/[&<>"']/g,k=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[k]))
const datum=t=>new Date(t).toLocaleString('de-CH',{day:'numeric',month:'short',year:'numeric',hour:'2-digit',minute:'2-digit'})
const epochen=['Altsteinzeit','Jungsteinzeit','Bronzezeit','Eisenzeit','Antike','Mittelalter','Frühe Neuzeit','Industriezeit','Moderne','Gegenwart']
const zeiten=[...epochen.slice(0,8),'Gegenwart','Vegane Zukunft']
function detail({world:w}){
 if(w.feuerhain){
  const s=w.feuerhain
  return s.phase==='ende'?'Kampagne · Abgeschlossen':'Kampagne · Kapitel '+(s.kap+1)+' von 10 · '+epochen[s.kap]
 }
 const ort=w.cities[0],zeit=zeiten[ort?.origin?.era===8&&ort.tech>=3?9:ort?.origin?.era]||ort?.name||'Freies Spiel'
 return zeit+' · Tag '+(w.day+1).toLocaleString('de-CH')+' · '+w.people.length+' Menschen'
}
const zeile=(r)=>'<span><b>'+esc(r.world.name)+'</b><small>'+esc(detail(r))+'</small><small>'+datum(r.time)+'</small></span>'
let konto=null,welten=[],sperre=false,gestartet=false
const bank=()=>konto?.bank||gast
function info(text,zeichen='pc'){$('status').innerHTML=icon(zeichen)+esc(text)}
function hinweis(text){
 $('fehler').hidden=!text
 $('fehler').textContent=text
 if(text)$('fehler').scrollIntoView({block:'nearest'})
}
async function mache(arbeit){
 if(sperre)return
 sperre=true;hinweis('')
 const tasten=[...dialog.querySelectorAll('button:not(:disabled)')]
 for(const t of tasten)t.disabled=true
 try{await arbeit()}catch(e){
  if(dialog.open)hinweis(e.message)
  else info(e.message)
 }finally{for(const t of tasten)t.disabled=false;sperre=false}
}
function zeige(titel,html){
 hinweis('')
 $('dialogtitel').textContent=titel
 feld.innerHTML=html
 if(!dialog.open)dialog.showModal()
 dialog.scrollTop=0
}
dialog.oncancel=e=>{if(sperre)e.preventDefault()}
$('zu').onclick=()=>dialog.close()
// Das Ereignis kann nach einem schnellen Start aus dem Cache eintreffen.
dialog.onclose=()=>{
 if(gestartet||dialog.open)return
 feld.replaceChildren()
 hinweis('')
}
async function aktualisieren(text){
 $('konto').querySelector('span').textContent=konto?.name||'Anmelden'
 welten=await liste(bank())
 if(gestartet)return
 const r=welten[0]
 $('weiter').hidden=!r
 $('bach').classList.toggle('gold',!r)
 if(r)$('weiter').querySelector('small').textContent=r.world.feuerhain?detail(r):r.world.name+' · Tag '+(r.world.day+1).toLocaleString('de-CH')
 const z=$('staende').querySelector('.anzahl')
 z.hidden=!r;z.textContent=welten.length
 info(text||(konto?(konto.pin?'Angemeldet · Eine Welt online gesichert':'Angemeldet · Online-Speicher bereit'):'Als Gast spielst du auf diesem Gerät.'),konto?'wolke':'pc')
}
const modi=[
 ['village','dorf','Dorf am See','Lass die Bewohner die Insel erschließen und bau mit.','Dorf am See'],
 ['origin','feuer','Das erste Feuer','9 Stadtaufträge und 30 Bauaufträge in 10 Epochen.','Feuerhain'],
 ['saga','buch','Chronik','Führe Generationen durch zehn Epochen.','Meine Chronik'],
 ['nacht','nacht','Nachtwache','Begleite Kaspar mit der Laterne durch die Gassen.','Nachtwache'],
 ['rundgang','kompass','Inselrundgang','Hilf den Bautrupps auf der ganzen Insel in zehn Epochen.','Inselrundgang']
]
// Erst nach einer Spielabsicht laden, bei Datensparmodus erst nach Bestätigung.
function vorbereiten(){
 if(gestartet||$('vorbereitet')||navigator.connection?.saveData||['slow-2g','2g'].includes(navigator.connection?.effectiveType))return
 const link=document.createElement('link')
 link.id='vorbereitet'
 link.rel='preload';link.as='script';link.href=new URL('./welt.js',import.meta.url).href
 document.head.append(link)
}
function neueWelt(){
 vorbereiten()
 zeige('Neue Welt','<form><div class="liste">'+modi.map(([,i,n,t],j)=>'<button type="button" class="option" data-wahl="'+j+'" aria-pressed="'+(!j)+'">'+icon(i)+'<span><b>'+n+'</b><small>'+t+'</small></span></button>').join('')+
  '</div><label id="epocheWahl" hidden>Epoche für den Rundgang<select id="inselzeit">'+zeiten.map((name,i)=>'<option value="'+i+'"'+(i===5?' selected':'')+'>'+name+'</option>').join('')+'</select></label><label>Name deiner Welt<input type="text" maxlength="26" id="titel" autocomplete="off" placeholder="Dorf am See"></label><button class="aktion">'+icon('play')+'Welt starten</button></form>')
 let index=0
 const platzhalter=()=>$('titel').placeholder=modi[index][0]==='rundgang'?'Reise · '+zeiten[+$('inselzeit').value]:modi[index][4]
 $('inselzeit').onchange=platzhalter
 for(const b of feld.querySelectorAll('[data-wahl]'))b.onclick=()=>{
  index=+b.dataset.wahl
  for(const v of feld.querySelectorAll('[data-wahl]'))v.setAttribute('aria-pressed',String(v===b))
  $('epocheWahl').hidden=modi[index][0]!=='rundgang'
  platzhalter()
  if(!$('epocheWahl').hidden)feld.querySelector('form .aktion').scrollIntoView({block:'nearest'})
 }
 feld.querySelector('form').onsubmit=e=>{
  e.preventDefault()
  const name=$('titel').value.trim()||$('titel').placeholder
  if(/[<>&"\x00-\x1f]/.test(name))return hinweis('Verwende für den Namen Buchstaben, Leerzeichen oder Zahlen.')
  spielen(id(),modi[index][0],name,false,+$('inselzeit').value)
 }
}
function bestaetige(titel,text,knopf,aktion,warn=false){
 zeige(titel,'<p>'+esc(text)+'</p><button class="aktion '+(warn?'warn':'')+'" id="ja">'+knopf+'</button><button class="textknopf" id="nein">Abbrechen</button>')
 $('ja').onclick=()=>mache(aktion)
 $('nein').onclick=()=>dialog.close()
}
function staende(){
 const k=!!konto
 zeige('Spielstände','<p>'+(k?'Eine Welt ist mit deinem Spielercode verknüpft. Weitere Welten bleiben auf diesem Gerät.':'Gastwelten bleiben in diesem Browser. Mit einem neuen Profil kannst du eine davon online sichern.')+'</p>'+
 (welten.length?'<div class="liste">'+welten.map((r,i)=>{
  const aktiv=konto?.pin===r.id
  return '<div class="speicher"><button class="laden" data-lade="'+i+'">'+icon(aktiv?'wolke':'pc')+zeile(r)+icon('play')+'</button><div class="reihe"><button class="textknopf" data-sichern="'+i+'">'+(aktiv?'Online aktualisieren':'Online sichern')+'</button><button class="textknopf" data-datei="'+i+'">Exportieren</button>'+
  (aktiv?'':'<button class="klein" aria-label="Lokale Welt löschen" data-weg="'+i+'">'+icon('weg')+'</button>')+'</div></div>'
 }).join('')+'</div>':'<p>Hier erscheinen deine Welten, sobald du spielst.</p>')+
 '<button id="noch" class="aktion">Neue Welt</button>'+(k?'<button class="textknopf" id="abruf">Online-Stand neu laden</button>':'<button class="textknopf" id="abruf">Mit Spielercode anmelden</button>'))
 $('noch').onclick=neueWelt
 $('abruf').onclick=()=>k?mache(()=>eintritt(konto.code)):login()
 for(const b of feld.querySelectorAll('[data-lade]'))b.onclick=()=>spielen(welten[b.dataset.lade].id)
 for(const b of feld.querySelectorAll('[data-sichern]'))b.onclick=()=>{
  const r=welten[b.dataset.sichern]
  if(!konto)return registrieren(r)
  const speichern=async()=>{await sichern(konto,r);await aktualisieren('Online gesichert · '+r.world.name);dialog.close()}
  if(konto.pin&&konto.pin!==r.id)bestaetige('Online-Welt wechseln','„'+r.world.name+'“ ersetzt den Online-Stand. Die bisherige Welt bleibt auf diesem Gerät.','Online ersetzen',speichern)
  else mache(speichern)
 }
 for(const b of feld.querySelectorAll('[data-datei]'))b.onclick=()=>{
  const r=welten[b.dataset.datei],a=document.createElement('a')
  a.href=URL.createObjectURL(new Blob([JSON.stringify(r.world)],{type:'application/json'}))
  a.download='Menschheit-'+r.world.name.replace(/[^\p{L}\p{N} -]/gu,'')+'.json'
  a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
 }
 for(const b of feld.querySelectorAll('[data-weg]'))b.onclick=()=>{
  const r=welten[b.dataset.weg]
  bestaetige('Welt löschen','„'+r.world.name+'“ wird auf diesem Gerät gelöscht. Das lässt sich nicht rückgängig machen.','Lokal löschen',async()=>{
   await entfernen(bank(),r);await aktualisieren();staende()
  },true)
 }
}
async function eintritt(code,profil){
 konto=await anmelden(code,profil)
 await aktualisieren('Angemeldet als '+konto.name)
 dialog.close()
}
function login(){
 zeige('Anmelden','<form><p>Mit deinem persönlichen Spielercode von Menschheit lädst du deine gesicherte Welt auf diesem Gerät.</p><label>Spielercode<input id="geheim" type="password" autocomplete="current-password" placeholder="6 Gruppen mit je 4 Zeichen" required maxlength="60" spellcheck="false"></label><button class="aktion">Anmelden</button></form><button class="textknopf" id="anlegen">Neues Profil erstellen</button><p><small>Du bleibst in diesem Tab angemeldet. Gastwelten bleiben getrennt erhalten.</small></p>')
 $('anlegen').onclick=()=>registrieren(welten[0])
 feld.querySelector('form').onsubmit=e=>{e.preventDefault();mache(()=>eintritt($('geheim').value.trim()))}
}
function registrieren(r){
 const code=neuerCode()
 zeige('Profil erstellen','<form><label>Spielername<input type="text" id="name" maxlength="24" required placeholder="Dein Rufname" autocomplete="nickname"></label>'+
 '<p>Speichere deinen geheimen Spielercode. Er ist dein Schlüssel zum Profil und kann nicht zurückgesetzt werden.</p><output id="kopie">'+code+'</output>'+
 '<button type="button" class="aktion hell" id="kopieren">'+icon('kopie')+'Code kopieren</button>'+
 (r?'<label class="hand"><input type="checkbox" id="mit" checked>„'+esc(r.world.name)+'“ mitnehmen</label>':'')+
 '<label class="hand"><input type="checkbox" required id="bestaetigt">Ich habe meinen Code gespeichert.</label>'+
 '<button class="aktion">Profil erstellen</button></form><p><small>Spielername und eine Welt werden verschlüsselt gespeichert. Wer deinen Code kennt, hat Zugriff. Deine Gastwelt bleibt erhalten.</small></p>')
 $('kopieren').onclick=async()=>{
  try{await navigator.clipboard.writeText(code);$('kopieren').textContent='Code kopiert'}
  catch{hinweis('Markiere den Code und kopiere ihn von Hand.')}
 }
 feld.querySelector('form').onsubmit=e=>{
  e.preventDefault()
  const name=$('name').value.trim()
  if(!name)return hinweis('Gib einen Spielernamen ein.')
  mache(()=>eintritt(code,{name,stand:$('mit')?.checked?r:null}))
 }
}
function profil(){
 if(!konto)return login()
 const r=welten.find(w=>w.id===konto.pin)
 zeige(konto.name,'<p>'+(r?'Online verknüpft mit „'+esc(r.world.name)+'“.':'Dein Online-Speicher ist bereit.')+' Die verknüpfte Welt wird bei Änderungen etwa alle fünf Minuten und bei „Speichern“ online gesichert.</p><button class="aktion" id="eigen">Spielstände ansehen</button><button class="aktion hell" id="aus">Abmelden</button><button class="textknopf" id="loeschen">Online-Profil löschen</button>')
 $('eigen').onclick=staende
 $('aus').onclick=()=>mache(async()=>{abmelden();konto=null;await aktualisieren('Abgemeldet · Gastmodus');dialog.close()})
 $('loeschen').onclick=()=>bestaetige('Profil löschen','Dein Code und die Online-Sicherung werden dauerhaft gelöscht. Lokale Kopien bleiben im Browser. Exportiere deine Welten, bevor du den Zugang löschst.','Online-Profil löschen',async()=>{
  await konto.api.loeschen(konto.version);abmelden();konto=null;await aktualisieren('Online-Profil gelöscht');dialog.close()
 },true)
}
function hilfe(){
 zeige('Spielhilfe','<section><h3>Das Feuer von Feuerhain</h3><p>Starte die Kampagne und leite den Hüter durch zehn Kapitel. Jeder Zug wird auf diesem Gerät gespeichert. Das Reisebuch zeigt deine Entscheidungen und öffnet auf Wunsch eine Kopie deiner Siedlung in 3D.</p></section><section><h3>Inselrundgang</h3><p>Unter „Neue Welt“ kannst du eine Epoche wählen. In einer bestehenden Welt wählst du „Zu Fuß“. Links gehen, rechts umsehen. Über die Karte oder M springst du zu einem anderen Ort. Mit ✕ kehrst du zur Übersicht zurück.</p></section><section><h3>Bauen auf der Insel</h3><p>Deine Bauleute suchen selbstständig Plätze für Straßen, Brücken und Bewässerung. Sie brauchen freie Hände und Material. Im Dorf am See öffnest du mit J die Stadtaufträge und wählst „Bauen auf der Insel“. Im Inselrundgang findest du „Inselbau“ unter „Aufträge“.</p><p>Öffne zu Fuß die Karte mit M oder dem Kartensymbol. Wähle eine Baustelle und „Hier mithelfen“. Tippe auf das Aktionsfeld oder drücke F, um Material zu holen, zum Stern zu gehen und es einzubauen. Der Wagen zieht mit dem Trupp weiter.</p></section><section><h3>Bauen am Westfluss</h3><p>Im freien Spiel öffnet J die Stadtaufträge. Wähle „Bauen am Westfluss“. Im Inselrundgang gehe über „Aufträge“ direkt dorthin. Starte die Straße, die Brücke oder die Bewässerung einzeln oder gemeinsam. Mit „In Ego-Sicht mithelfen“ kommst du zum Lager. Tippe auf die Aktion am Stern oder drücke F, um Material zu holen, zur Baustelle zu gehen und es einzubauen.</p></section><section><h3>Die Welt erkunden</h3><p>Ziehe die Karte mit Maus oder Finger. Nutze das Mausrad oder die Tasten + und − zum Zoomen. Tippe auf die Personengruppe rechts. „Gerade jetzt“ zeigt dir eine laufende Szene. Tippe darauf, um dabei zu sein, oder gehe mit dem Pfeil zur nächsten Szene. Unter „Gespräche“ kannst du den beiden zuhören oder frühere Unterhaltungen nachlesen. Im Dorf treffen sich ab 18:15 Uhr die ersten Gäste im Feierabendhof. Beim nächsten Wiedersehen erinnern sie sich aneinander. Suche nach Namen, Tätigkeit oder Ort und tippe auf eine Zeile, um jemanden zu besuchen. Wähle „Ego-Sicht“ und dann eine Person im Freien. Ziehe zum Umsehen. Mit den Pfeilen wechselst du die Person, mit „Außenansicht“ die Kamera.</p></section><section><h3>Selbstständig bauen</h3><p>Öffne im Spiel das Menü und wähle „KI-Bau“. Dort siehst du, was die Siedler brauchen. Mit „Platz finden“ schlägt dir das Spiel einen freien Hofplatz vor. Erst „Hier bauen“ gibt den Bau in Auftrag.</p></section><section><h3>Himmelskräfte</h3><p>Über „Leben“ und „Gaben“ kannst du bei Bedarf eingreifen. Die Bewohner gehen von selbst ihren Aufgaben nach.</p></section><section><h3>Gemeinsam spielen</h3><p>Über „Koop“ rettest du die Mühle am selben Gerät, per Raumcode oder mit einer KI. Im Reisebuch der Kampagne oder unter „KI-Bau“ in der freien Welt bekommt deine Siedlung für den Sieg eine Lieferung.</p></section><section><h3>Die Zeit steuern</h3><p>„Schnell“ schaltet direkt auf 100×. Mit „Zurück“ kehrst du zum bisherigen Tempo zurück. Über die Zahl oben rechts kannst du das Tempo stufenweise ändern.</p><p>Tippe auf „Baustelle“ und dann auf „Zeitraffer“. Die ganze Welt läuft bis zum Bauende mit, maximal 90 Spieltage. Du kannst jederzeit stoppen. In der Chronik wartet das Spiel zu Beginn auf deinen ersten Auftrag.</p></section><section><h3>Speichern und zurück</h3><p>Deine Welt speichert etwa alle 30 Sekunden lokal. Öffne im Spiel „Menü“ und tippe unter „System“ auf „Hauptmenü“, um zu speichern und hierher zurückzukehren. In den Einstellungen kannst du auch eine Welt aus einer Datei laden.</p></section><section><h3>Auf einem anderen Gerät</h3><p>Über „Anmelden“ kannst du ein Profil mit Spielercode anlegen. Unter „Spielstände“ wählst du die Welt für die Online-Sicherung. Nutze jeweils nur ein Gerät zum Spielen.</p></section><button id="verstanden" class="aktion">Verstanden</button>')
 $('verstanden').onclick=()=>dialog.close()
}

const lied=new Audio()
lied.loop=true;lied.volume=.4
$('ton').onclick=async()=>{
 if(!lied.paused){lied.pause();$('ton').innerHTML=icon('stumm')+'Musik an';return}
 if(!lied.src)lied.src=new URL('../v1/keim.mp3',import.meta.url)
 try{await lied.play();if(!gestartet)$('ton').innerHTML=icon('ton')+'Musik aus'}catch{if(!gestartet)info('Die Musik konnte nicht starten.')}
}
async function koop(optionen={}){
 const {mission}=await import('../v4/koop.js')
 return mission(optionen)
}
function team(code=''){
 if(sperre||gestartet)return
 lied.pause()
 $('ton').innerHTML=icon('stumm')+'Musik an'
 mache(()=>koop({code}))
}
$('koop').onclick=()=>team()
function spielen(key,modus='',titel='',bach=false,zeit=5){
 if(gestartet)return
 gestartet=true
 lied.pause();dialog.close()
 const l=$('laden'),text=l.querySelector('p'),knopf=l.querySelector('button')
 l.hidden=false
 for(const el of document.querySelectorAll('#eingang > :not(#laden)'))el.inert=true
 const zurueck=()=>location.reload()
 knopf.onclick=zurueck
 const hilfe=setTimeout(()=>{knopf.hidden=false},12000)
 const fehler=msg=>{
  knopf.hidden=false
  l.querySelector('h2').textContent='Spielstart unterbrochen'
  text.textContent=msg||'Prüfe deine Verbindung und starte die Welt erneut.'
  l.querySelector('.spur').hidden=true
  if(!l.isConnected){
   const p=document.querySelector('#splash p')
   if(p){p.parentNode.hidden=false;p.parentNode.append(knopf);p.textContent=text.textContent}
  }
 }
 if(modus&&modus!=='nacht')document.documentElement.setAttribute('data-'+modus,'')
 const gesichert=rueckmeldung(konto)
 window.abSpiel={
  koop, datei:name=>new URL(name==='zeitreise.js'?'./zeitreise.js':'../v2/'+name,import.meta.url).href,
  enden:welten.map(r=>r.world.feuerhain).filter(s=>s?.phase==='ende'&&Array.isArray(s.wahl)&&Array.isArray(s.speicher)),
  neueId:id,freispiel(key){tab('besuch',key);location.reload()},
  id:key,modus,titel,bach,bank:bank(),laden:!modus,zurueck,gesichert,fehler,
  inselstart:modus==='rundgang'?async()=>{
   if(!Number.isInteger(zeit)||!zeiten[zeit])throw Error('Unbekannte Epoche.')
   const antwort=await fetch(new URL('../v9/zeit-'+zeit+'.json',import.meta.url))
   if(!antwort.ok)throw Error('Diese Epoche konnte nicht geladen werden. Versuche es erneut.')
   return antwort.json()
  }:null,
  einrichten(inhalt,stil){
   const s=document.createElement('style')
   s.textContent=stil
   document.head.appendChild(s)
   $('startstil').remove()
   document.body.innerHTML=inhalt
   document.querySelector('#splash p').textContent='Der Spielstand wird vorbereitet …'
   document.querySelector('#splash').append(knopf)
  },
  bereit(){clearTimeout(hilfe);knopf.remove();welten=[]}
 }
 const script=document.createElement('script')
 const kampagne=modus==='feuerhain'||!!welten.find(r=>r.id===key)?.world.feuerhain
 script.src=new URL(kampagne?'../v4/feuer.js':'./welt.js',import.meta.url)
 script.onerror=()=>fehler('Das Spiel konnte nicht geladen werden. Prüfe die Verbindung und versuche es erneut.')
 document.head.appendChild(script)
}

$('konto').onclick=profil
$('kampagne').onclick=()=>{
 const r=welten.find(v=>v.world.feuerhain)
 const neu=()=>spielen(id(),'feuerhain','Das Feuer von Feuerhain')
 if(!r)return neu()
 zeige('Das Feuer von Feuerhain','<p>'+esc(detail(r))+'</p><button class="aktion" id="fort">'+icon('play')+(r.world.feuerhain.phase==='ende'?'Ende ansehen':'Kampagne fortsetzen')+'</button><button class="aktion hell" id="anfang">'+icon('feuer')+'Neue Kampagne</button><p>Jede Reise hat ihren eigenen Spielstand.</p>')
 $('fort').onclick=()=>spielen(r.id)
 $('anfang').onclick=neu
}
$('bach').onclick=()=>{
 const r=welten.find(r=>r.world.cities?.[r.city||0]?.muehlbach)
 if(r)return spielen(r.id,'','',true)
 spielen(id(),'village','Am Mühlbach',true)
}
$('neu').onclick=neueWelt
$('staende').onclick=staende
$('hilfe').onclick=hilfe
$('weiter').onclick=()=>{if(welten[0])spielen(welten[0].id)}
window.addEventListener('pageshow',e=>{if(e.persisted)location.reload()})
async function start(){
 const notiz=tab('hinweis')
 tab('hinweis',null)
 konto=await wieder()
 await aktualisieren(notiz)
 const besuch=tab('besuch')
 tab('besuch',null)
 if(besuch&&welten.some(r=>r.id===besuch&&!r.world.feuerhain))spielen(besuch)
}
mache(start).then(()=>{
 const code=/^#koop=([A-HJ-NP-Z]{4})$/i.exec(location.hash)?.[1]
 if(code&&!gestartet){
  history.replaceState(null,'',location.pathname+location.search)
  team(code.toUpperCase())
 }
})
