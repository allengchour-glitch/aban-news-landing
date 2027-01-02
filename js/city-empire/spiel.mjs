import {spielMusik} from '../spiel-musik.mjs?v=780824a19a5c';
import {freunde} from './freunde.mjs?v=64f446502a74'
import {neu,welten,modi,farben,namen,titel,stufen,ziele,frei,eigen,wert,bau,aktion,bot,dran,vermoegen,rang} from './markt.mjs?v=0cc5ded2af13'
import {stadt} from './stadt.mjs?v=51ddf92d5bd8'
const $=id=>document.getElementById(id),fenster=document.querySelector('dialog')
const rahmen=parent!==window&&new URLSearchParams(location.search).has('duo')
const lesen=k=>{try{return JSON.parse(localStorage.getItem(k))}catch{return null}}
const merke=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch{}}
const profil=lesen('abanProfile'),ich=profil?.liste?.find(q=>q.id===profil.aktiv)
const name=String(ich?.name||lesen('abanArcade')?.name||'Du').slice(0,18)
const key='city1.'+(ich?.id||name),währung=n=>n.toLocaleString('de-CH')
let s,platz=0,netz,online=false,gruppe=false,ab=0,gesperrt=0,timer,botZeit,ton=true,audio,botID='',stumm=false
const firma=()=>lesen(key+'.firma')||{logo:0,farbe:0}
const symbole=['◆','★','♛','♥','☀','✦'],firmen=new Map()
function gestalten(){
 const marke=firma(),logo=auswahl('Firmenzeichen',symbole,marke.logo)
 const farbe=auswahl('Fassade',['Spielerfarbe','Elfenbein','Kupfer','Petrol','Lavendel'],marke.farbe)
 dialog('Meine Firma',logo,farbe,text('Gilt ab der nächsten Partie auf diesem Profil.'),taste('Speichern',()=>{
  merke(key+'.firma',{logo:nummer(logo),farbe:nummer(farbe)});fenster.close()
 },true))
}
const gaeste=new Map(),abwesend=new Map()
const szene=stadt(document.querySelector('canvas'),feld)
const dialog=(titel,...liste)=>{
 $('thema').textContent=titel;$('blatt').replaceChildren(...liste.filter(Boolean))
 if(gruppe&&!s)fenster.oncancel=e=>{if(!s)e.preventDefault()}
 if(!fenster.open)fenster.showModal()
 fenster.scrollTop=0
}
const el=(tag,t,klasse='')=>{const k=document.createElement(tag);k.textContent=t;k.className=klasse;return k}
const text=t=>el('p',t)
function taste(t,fn,gold=false){
 const b=el('button',t,gold?'gold':'');b.onclick=fn;return b
}
function auswahl(titel,liste,j=0){
 const l=el('label',titel),v=el('select','')
 liste.forEach((n,i)=>v.add(new Option(n,i)));v.selectedIndex=j;l.append(v);return l
}
const nummer=l=>l.lastChild.selectedIndex
function tonfolge(...liste){
 if(!ton||!audio||document.hidden)return
 liste.forEach((hz,i)=>{
  const o=audio.createOscillator(),g=audio.createGain(),t=audio.currentTime+i*.077
  o.type='triangle';o.frequency.value=hz;g.gain.setValueAtTime(.085,t);g.gain.exponentialRampToValueAtTime(.001,t+.21)
  o.connect(g).connect(audio.destination);o.start(t);o.stop(t+.23)
 })
}
addEventListener('pointerdown',()=>{try{if(ton){audio??=new AudioContext();if(audio.state==='suspended')audio.resume()}}catch{}},{passive:true})
$('ton').onclick=()=>{ton=!ton;$('ton').textContent=ton?'♫':'×';$('ton').setAttribute('aria-pressed',ton);tonfolge(440,660)}
$('hilfe').onclick=()=>dialog('So spielst du',text('Würfle und kaufe freie Grundstücke. Verzichtest du, dürfen die anderen bieten. Wer auf fremdem Land landet, zahlt Miete. Benachbarte Grundstücke bringen 40 extra.'),
 text('Unter Besitz kannst du einmal pro Zug bauen oder ein Grundstück anbieten. Zwei Investoren eröffnen den Express. Die Kurse ändern sich jede Runde.'),
 text('Am Hafen erhältst du 240. Die Bank zieht dann offene Kredite ein. Bei Schulden verkaufe Grundstücke oder nimm einen Kredit auf.'),
 text('Es gewinnt das höchste Vermögen aus Geld und Immobilien abzüglich Krediten. Endlos läuft bis nur eine Seite übrig ist. Alles ist Spielgeld.'),
 text('Die Figur am Zug bleibt vorne. Nach dem Wischen folgt ihr die Kamera wieder. Ziehe mit zwei Fingern zum Zoomen. Tippe auf ein Feld für Details.'))
$('zu').onclick=()=>{if(gruppe&&!s){if(netz&&!platz&&$('thema').textContent==='Neue Partie')tisch();else location.replace('/city-empire')}else fenster.close()}
$('zentrieren').onclick=()=>szene.reset()
$('zoom').onclick=()=>szene.zoom()
let welt=lesen(key+'.stadt')||0
function vorschau(){
 const t=neu(welt,0,['A','B'])
 for(const i of [2,4,5,10,13,16])Object.assign(t.land[i],{id:i%2,level:1+i%3})
 $('stadt').textContent=welten[welt][0];szene.anzeigen(t,true)
}
function drehen(d){welt=(welt+d+welten.length)%welten.length;merke(key+'.stadt',welt);vorschau();tonfolge(420)}
$('links').onclick=()=>drehen(-1);$('rechts').onclick=()=>drehen(1)
function laden(){const alt=lesen(key+'.save');return alt&&alt.phase!=='ende'?alt:null}
$('laden').hidden=!laden()
$('laden').onclick=()=>{s=laden();if(s)zeigen()}
$('neu').onclick=()=>einrichten()
function einrichten(){
 const ziel=auswahl('Stadt',welten.map(w=>w[0]),welt)
 const karte=auswahl('Karte',['Kompakt · 18 Felder','Metropole · 24 Felder'],lesen(key+'.felder')===24?1:0)
 const modus=auswahl('Partie',modi.map((m,i)=>m+[' · 6 Runden',' · 12 Runden',' · 30 Runden',' · 15 Runden',' · 16 Runden',''][i]),2)
 const teil=auswahl('Personen am Gerät',Array.from({length:6},(_,i)=>String(i+1)))
 const anzahl=auswahl('Plätze inkl. KI',[2,3,4,5,6].map(String))
 const beschreibung=text(''),los=taste('Stadt eröffnen',()=>{
  const n=nummer(anzahl)+2,modusId=nummer(modus)
  const ids=netz?[0,...Array.from(gaeste.keys()).sort((a,b)=>a-b)]:Array.from({length:nummer(teil)+1},(_,i)=>i)
  if(n<ids.length||netz&&ids.length<2)return
  const liste=Array.from({length:n},(_,i)=>i===0?name:i>=ids.length?('KI '+namen[i]):netz?gaeste.get(ids[i]):'Gast '+(i+1))
  const felder=nummer(karte)?24:18
  merke(key+'.felder',felder)
  welt=nummer(ziel);s=neu(welt,modusId,liste,felder)
  s.leute.forEach((p,i)=>{p.firma=i===0?firma():firmen.get(ids[i])})
  s.id=crypto.randomUUID();s.sitze=ids;s.lokal=!netz
  if(modusId===4&&ids.length===2){
   // Zwei Freunde spielen jeweils mit einem KI-Partner.
   s.leute[2].name='KI Nova';s.leute[3].name='KI Milo'
  }
  s.zeit=Date.now();abwesend.clear();fenster.close();zeigen();verteilen()
 },true)
 function regeln(){
  const m=nummer(modus),anz=netz?gaeste.size+1:nummer(teil)+1
  anzahl.disabled=m===4||m===0
  if(anzahl.disabled)anzahl.lastChild.selectedIndex=m===4?2:0
  else if(nummer(anzahl)+2<anz)anzahl.lastChild.selectedIndex=anz-2
  anzahl.lastChild.disabled=anzahl.disabled
  los.disabled=anz>nummer(anzahl)+2||!!netz&&anz<2||m===3&&anz<2
  beschreibung.textContent=los.disabled?'Wähle eine passende Spielerzahl.':m===3?'Rangpunkte werden auf diesem Gerät gespeichert.':m===4?'Platz 1 & 3 gegen 2 & 4.':netz?[name,...gaeste.values()].join(' · '):'Freie Plätze übernimmt die KI.'
 }
 for(const l of [modus,teil,anzahl])l.onchange=regeln
 regeln()
 dialog('Neue Partie',ziel,karte,modus,!netz&&teil,anzahl,beschreibung,los)
}
function meldung(t){
 clearTimeout(timer);$('meldung').textContent=t
 if(t)timer=setTimeout(()=>$('meldung').textContent='',2450)
}
function lokal(){return !netz&&dran(s)<s.sitze.length}
function meins(){return !ausflug&&(lokal()||netz&&dran(s)===platz)&&Date.now()>=gesperrt&&s.phase!=='ende'&&(!netz||online||platz===0)}
function handeln(...args){
 if(!meins())return
 fenster.close()
 if(netz&&platz!==0){netz.send({art:'zug',rev:s.rev,id:s.id,args});return}
 ausfuehren(dran(s),args)
}
function ausfuehren(id,args){
 if(!s||!Array.isArray(args)||args.length>4||Date.now()<gesperrt)return
 const pos=s.leute[s.zug].pos
 if(!aktion(s,id,...args))return
 s.zeit=Date.now();zeigen(args[0]==='wurf'?{pos,id}:null);verteilen()
}
function senden(k){
 if(!s||!netz||platz!==0)return
 const n=s.sitze.indexOf(k)
 const stand={...s,leute:s.leute.map(p=>p.id===n?p:{...p,ziel:-1})}
 if(n<1)return
 const m={art:'stadt',stand,platz:n,ausflug:ausflug?.bereit?ausflug.id:null}
 if(gruppe)netz.sendAn(k,m);else netz.send(m)
}
function verteilen(){if(netz&&platz===0)for(const k of gaeste.keys())senden(k)}
function zeigen(animation){
 $('start').hidden=true;$('spiel').hidden=false;document.body.classList.add('spielt')
 $('marke').textContent=welten[s.welt][0]+' · '+modi[s.modus]
 if(!netz)merke(key+'.save',s)
 else if(!platz&&!gruppe&&rahmen)parent.cityPartie={s,code:netz.code,key,partner:parent.KoopRaum.partner}
 if(animation){
  gesperrt=Date.now()+(matchMedia('(prefers-reduced-motion:reduce)').matches?100:2660)
  tonfolge(205,163,221,177,231)
 }else if(s.rev)tonfolge(466,622)
 szene.anzeigen(s,false,animation);panorama();hud()
 if(s.phase==='ende'){ergebnis();return}
 if(animation)setTimeout(()=>{if(s){hud();meldung(s.log[0])}},Math.max(1,gesperrt-Date.now()+15))
}
function hud(){
 const p=s.leute[dran(s)],q=s.land[s.leute[s.zug].pos],i=q.i
 const erst=Date.now()<gesperrt
 $('leiste').replaceChildren(...s.leute.map(j=>{
  const b=taste((j.firma?symbole[j.firma.logo]+' ':'')+(j.id===platz&&netz?'Du':j.name)+' · '+(j.aus?'aus':währung(j.geld)),()=>statistik())
  b.style.setProperty('--c',farben[j.id]);b.className=j===p?'aktiv':'';return b
 }))
 $('leiste').querySelector('.aktiv')?.scrollIntoView({block:'nearest',inline:'nearest'})
 $('daten').textContent='Runde '+s.runde+(s.limit?' / '+s.limit:'')+'　·　Markt '+s.kurs+' %　·　'+(s.wuerfel?'⚄ '+s.wuerfel:'Start')
 const b=$('aktionen');b.replaceChildren()
 $('pult').classList.toggle('auktion',!!s.gebot)
 $('pult').classList.toggle('wurf',s.phase==='wurf'&&!s.gebot&&!s.deal&&!erst&&meins())
 const mach=(label,...a)=>{const k=taste(label,()=>handeln(...a),!b.children.length);b.append(k)}
 $('titel').style.color=farben[p.id]
 $('titel').textContent=(netz&&platz===p.id?'Du':p.name)+' · '+(erst?'unterwegs':s.gebot?'Auktion':s.deal?'Angebot':s.phase==='wurf'?'am Zug':titel(s,i))
 $('info').textContent=s.log[0]
 if(s.phase==='ende'){b.append(taste('Ergebnis',ergebnis,true));return}
 if(erst){b.append(taste('Würfel · '+s.wuerfel,()=>{}));return}
 if(!meins()){
  $('info').textContent=!online&&netz?'Verbindung wird erneuert …':s.log[0]
  b.append(taste('Wertung ansehen',statistik));return
 }
 if(s.gebot){
  const a=s.gebot
  $('info').textContent=titel(s,i)+' · '+(a.hoch<0?'Start bei 50':s.leute[a.hoch].name+' bietet '+a.preis)
  if(p.geld>=a.preis+25)mach('Biete '+(a.preis+25),'bieten')
  mach('Passen','pass')
 }else if(s.deal){
  const d=s.deal;$('info').textContent=titel(s,d.i)+' · '+stufen[s.land[d.i].level]
  if(p.geld>=d.preis)mach('Kaufen · '+d.preis,'ja')
  mach('Ablehnen','nein')
 }else if(s.phase==='wurf')mach('Würfeln','wurf')
 else if(s.phase==='kauf'){
  const preis=wert(s,i)
  $('info').textContent='Miete ab '+Math.round(preis*.22)+' · Frei'
  if(p.geld>=preis)mach('Kaufen · '+preis,'kaufen')
  else if(!p.kredit&&!s.leih)mach('Kredit +300','kredit')
  mach('Auktion','auktion')
 }else{
  if(!s.gebaut&&q.id===p.id&&q.level<3&&p.geld>=bau(q))mach(stufen[q.level+1]+' · '+bau(q),'bau',i)
  if(p.geld<0&&(eigen(s,p.id).length||!p.kredit&&!s.leih))b.append(taste('Schulden ausgleichen',besitz,true))
  else mach(p.geld<0?'Ausscheiden':'Zug beenden','weiter')
 }
}
function karte(t,info,id){
 const k=el('div','','karte')
 if(id>=0)k.style.setProperty('--c',farben[id])
 k.append(el('strong',t),text(info));return k
}
function panorama(){
 const alt=lesen(key+'.panorama')
 const land=eigen(s,platz),punkte=land.reduce((n,q)=>n+q.level+1,0)
 if(punkte&&(!alt||alt.punkte<punkte)){
  merke(key+'.panorama',{punkte,ort:welten[s.welt][0],form:land.map(q=>q.level),farbe:farben[platz]})
 }
}
function skyline(){
 const rekord=lesen(key+'.panorama')
 if(!rekord?.form?.length)return null
 const k=karte('Meine Skyline',rekord.ort+' · '+rekord.form.length+' Grundstücke',platz)
 const bild=el('div','','skyline')
 bild.style.setProperty('--firma',rekord.farbe)
 for(const h of rekord.form){
  const turm=el('span','')
  turm.style.height=(18+h*15)+'px';bild.append(turm)
 }
 k.prepend(bild);return k
}
function statistik(){
 dialog('Vermögen',skyline(),taste('Meine Firma',gestalten),...rang(s).map(r=>karte(r.name,währung(r.wert)+' · '+r.ids.reduce((sum,i)=>sum+eigen(s,i).length,0)+' Grundstücke',r.ids[0])))
}
function feld(i){
 if(!s)return stadtfeld?.(i)
 if(!s||!s.land[i])return
 const q=s.land[i]
 dialog(titel(s,i),text(!frei(i)?['Hafen · 240 pro Umrundung','Börse · Markt und Ereignisse','Bahnhof · Expressbonus','Börse · Markt und Ereignisse'][[0,6,9,12].indexOf(i)]:q.id<0?'Frei · '+wert(s,i):s.leute[q.id].name+' · '+stufen[q.level]+' · Grundwert '+wert(s,i)),szene.ansehen&&taste('Aus der Nähe',()=>{fenster.close();szene.ansehen(i)},true),taste('Zum Besitz',besitz))
}
function besitz(){
 const id=netz?platz:dran(s),p=s.leute[id]
 if(!p)return statistik()
 const kann=meins()&&!s.gebot&&!s.deal
 const liste=[text(p.name+' · '+währung(p.geld)+' verfügbar'+(p.kredit?' · '+p.kredit+' Kredit':'')),text(p.bonus?'Auftrag geschafft ✓':'Auftrag +300 · '+ziele[p.ziel])]
 if(kann){
  if(!p.kredit&&!s.leih)liste.push(taste('Kredit +300 · zurück 345',()=>handeln('kredit')))
  if(!p.schutz&&p.geld>=45)liste.push(taste('Sturmversicherung · 45',()=>handeln('schutz')))
  if(!s.bahn&&!s.projekt.includes(id)&&p.geld>=100)liste.push(taste('Express finanzieren · 100 ('+s.projekt.length+'/2)',()=>handeln('zug')))
 }
 for(const q of eigen(s,id)){
  const k=karte(titel(s,q.i),stufen[q.level]+' · Bodenwert '+wert(s,q.i),id)
  if(kann){
   if(q.level<3&&!s.gebaut&&p.geld>=bau(q))k.append(taste(stufen[q.level+1]+' bauen · '+bau(q),()=>handeln('bau',q.i),true))
   const partner=s.leute.filter(x=>!x.aus&&x.id!==id&&(s.modus!==4||x.id%2!==id%2))
   if(!s.handelt&&partner.length)k.append(taste('Handeln',()=>{
    const wer=auswahl('Käufer',partner.map(x=>x.name)),preis=el('input','')
    preis.type='number';preis.min=25;preis.max=5000;preis.value=wert(s,q.i);preis.setAttribute('aria-label','Verkaufspreis')
    dialog('Verkauf anbieten',wer,preis,taste('Angebot senden',()=>{
     if(preis.value&&preis.reportValidity())handeln('handel',q.i,partner[nummer(wer)].id,Number(preis.value))
    },true))
   }))
   const erloes=Math.floor((wert(s,q.i)+[0,95,260,495][q.level])*.7)
   k.append(taste('Stadtverkauf · '+erloes,()=>handeln('verkauf',q.i)))
  }
  liste.push(k)
 }
 dialog('Besitz & Bank',...liste)
}
$('besitz').onclick=besitz
$('journal').onclick=()=>dialog('Stadtchronik',taste('Vermögen vergleichen',statistik),...s.log.map(text))
function ergebnis(){
 const r=rang(s),sieger=r.filter(x=>x.wert===r[0].wert)
 if(s.modus===3&&platz>=0&&lesen(key+'.gewertet')!==s.id){
  const alt=lesen(key+'.rang')||1200
  merke(key+'.rang',alt+(sieger.length>1?0:sieger[0].ids.includes(platz)?18:-12));merke(key+'.gewertet',s.id)
 }
 szene.feiern?.()
 dialog(sieger.length===1?r[0].name+' gewinnt':'Gleichstand',...r.map(x=>karte(x.name,währung(x.wert),x.ids[0])),
 szene.feiern&&taste('Stadtrundflug',()=>{fenster.close();szene.feiern()}),s.modus===3&&text('Dein Rangwert · '+lesen(key+'.rang')),platz===0&&taste('Revanche',einrichten,true),taste('Weitere Spiele',wechsel))
}
// Der private Tisch behält seine Verbindung und die Stadt während der Gastpartie.
let ausflug=null
const zieleTisch={
 jump:['Neon Jump','neon-jump-kampagne','NeonJump'],
 rallye:['Prisma Rallye','prisma-rallye','PrismaRallye'],
 wacht:['Nexus-Wacht','nexus-wacht','NexusWacht'],
 rift:['Rift Rush','rift-rush'],
 versteck:['Versteck dich 3D','versteck'],
 lebenspfad:['Lebenspfad','lebenspfad'],
 traumhaus:['Traumhaus','traumhaus'],
 golf:['Alpengolf','minigolf']
}
function auswahlTisch(vorschlag){
 const anzahl=s.sitze.filter(Number.isInteger).length
 if(anzahl>4)return dialog('Spiel wechseln',text('Ein gemeinsamer Wechsel ist für zwei bis vier Personen möglich.'),taste('Weiter',()=>fenster.close(),true))
 const liste=el('div','','tischwahl')
 for(const [key,[titel]] of Object.entries(zieleTisch)){
  const b=taste(titel,()=>{
   fenster.close()
   if(platz){netz.send({art:'vorschlag',id:s.id,key});meldung('Vorschlag gesendet')}
   else if(s.sitze.some(k=>k&&(!netz.gaeste().includes(k)||abwesend.has(k))))meldung('Warte, bis alle wieder da sind.')
   else gastspiel(key+':'+crypto.randomUUID())
  },key===vorschlag)
  b.dataset.ziel=key;liste.append(b)
 }
 dialog(platz?'Spiel vorschlagen':'Spiel wechseln',text(vorschlag?'Vorschlag · '+zieleTisch[vorschlag][0]:'Eure Stadt pausiert für alle.'),liste,taste('Weiterspielen',()=>fenster.close()))
}
function zurStadt(){
 if(!ausflug)return
 const alt=ausflug
 ausflug=null
 clearTimeout(alt.frist);clearInterval(alt.pruefen)
 alt.dialog.close();alt.dialog.remove()
 $('welt').hidden=false
 hud()
 if(!platz)verteilen()
}
function gastspiel(id){
 if(ausflug?.id===id||typeof id!=='string')return
 const key=id.split(':')[0]
 if(!Object.hasOwn(zieleTisch,key))return
 if(ausflug)zurStadt()
 fenster.close()
 const [titel,pfad,global]=zieleTisch[key]
 const sitze=s.sitze.filter(Number.isInteger),namen=sitze.map((_,i)=>s.leute[i].name)
 const d=el('dialog','','gastspiel'),frame=el('iframe','')
 const r=ausflug={id,dialog:d,bereit:false}
 const zurueck=taste('Zurück zur Stadt',()=>{
  if(!platz)return zurStadt()
  netz.send({art:'zurueck',id})
  zurueck.textContent='Angefragt'
 })
 const leiste=el('div','','zeile'),info=text(titel+' lädt …')
 leiste.append(info,zurueck);d.append(leiste,frame)
 d.oncancel=e=>{e.preventDefault();zurueck.click()}
 frame.title=titel
 frame.style.visibility='hidden'
 function fehler(){
  if(ausflug!==r)return
  if(platz)netz.send({art:'zurueck',id})
  zurStadt();meldung(titel+' konnte nicht starten. Eure Partie bleibt erhalten.')
 }
 // Bei einem echten Fortschritt beginnt die Wartefrist für die nächste Phase.
 function frist(){
  clearTimeout(r.frist)
  r.frist=setTimeout(fehler,110000)
 }
 function laden(fertig){
  if(ausflug!==r||r.bereit)return
  const w=frame.contentWindow,N=w[global]
  if(global?(!N?.netz||!w.MP):!w.KoopStart){
   if(fertig)fehler()
   return
  }
  clearInterval(r.pruefen)
  const empfang=[],status=[]
  // Die Spielplätze sind fortlaufend, die Verbindungsnummern können Lücken haben.
  const kanal={code:netz.code,role:netz.role,ready:Promise.resolve(),status:'connected',
   namen,platz,gaeste:()=>netz.gaeste().map(k=>sitze.indexOf(k)).filter(i=>i>0),
   onMessage:fn=>empfang.push(fn),onStatus:fn=>status.push(fn),close:()=>{}}
  r.status=st=>{kanal.status=st;for(const fn of status)fn(st)}
  for(const methode of ['send','sendFast','sendAn','sendFastAn','sendAusser','sendFastAusser']){
   kanal[methode]=(...args)=>{
    if(ausflug!==r)return
    const daten=structuredClone(args.pop())
    if(args.length)args[0]=sitze[args[0]]
    netz[methode](...args,{art:'sprung',id,daten})
   }
  }
  let anzahl=0
  function abgleich(){
   if(ausflug!==r||!r.bereit||r.aktiv)return
   if(N&&N.netz.leute.length>anzahl){anzahl=N.netz.leute.length;frist()}
   if(N&&!platz&&N.netz.phase==='lobby'&&N.netz.leute.length===namen.length)N.netz.los()
   const zahl=N?N.netz.aktiv()?namen.length:0:w.TischZahl?.()||0
   if(zahl===namen.length){
    r.aktiv=true
    if(N)N.steht=false
    frame.style.visibility='visible'
    info.textContent=titel+' · '+zahl
    d.dataset.aktiv=key
    clearInterval(r.pruefen);clearTimeout(r.frist)
   }
  }
  r.post=m=>{
   for(const fn of empfang)fn(m)
   if(!r.aktiv)queueMicrotask(abgleich)
  }
  r.empfang=m=>{
   const i=sitze.indexOf(m._von)
   if(i>0)r.post({...m,_von:i})
  }
  w.document.addEventListener('click',e=>{
   if(e.target.closest?.('a[href]')){e.preventDefault();e.stopImmediatePropagation();zurueck.click()}
  },true)
  if(N)w.MP.host=w.MP.mehrHost=w.MP.joinMehr=()=>kanal
  if(N){
   // Die Sprungkarte wird erst sichtbar, wenn das Team feststeht.
   N.steht=key==='jump'
   if(!N.P.aktiv())(N.P.neu||N.P.anlegen).call(N.P,name.slice(0,14),platz%4)
   if(platz)N.netz.betrete(netz.code)
   else N.netz.oeffne()
  }else w.KoopStart(kanal)
  r.bereit=true
  frist()
  r.status('connected')
  r.pruefen=setInterval(abgleich,180)
  if(!platz)verteilen()
 }
 function pruefen(fertig){
  try{laden(fertig)}catch(e){console.error(e);fehler()}
 }
 frame.onload=()=>pruefen(true)
 r.pruefen=setInterval(()=>pruefen(false),150)
 frame.src='/'+pfad+'?duo=1'
 $('welt').hidden=true
 document.body.append(d);d.showModal()
 frist()
}
window.addEventListener('message',e=>{
 if(ausflug&&e.source===ausflug.dialog.querySelector('iframe').contentWindow&&['mini-back','nochmal'].includes(e.data))ausflug.dialog.querySelector('button').click()
})
function wechsel(){
 if(gruppe&&s)return auswahlTisch()
 if(rahmen)parent.KoopRaum.auswahl()
 else location.href='/spiele.html'
}
$('wechsel').onclick=()=>dialog('City Empire',taste('Weiterspielen',()=>fenster.close(),true),taste('Spiel wechseln',wechsel),taste('Meine Firma',gestalten),platz===0&&taste('Neue Partie',einrichten),gruppe&&platz===0&&taste('Einladen',teilen),taste('Regeln',$('hilfe').onclick))
$('weg').onclick=e=>{if(rahmen){e.preventDefault();wechsel()}else if(gruppe&&s){e.preventDefault();dialog('Tisch verlassen?',text(platz?'Du verlässt die Partie.':'Damit endet die Partie für alle.'),taste('Weiterspielen',()=>fenster.close(),true),taste('Verlassen',()=>location.assign('/spiele.html')))}}
function takte(){
 if(ausflug||!s||platz!==0||s.phase==='ende'||Date.now()<gesperrt)return
 const j=dran(s),k=s.sitze[j],auto=k===undefined||netz&&k&&abwesend.has(k)&&Date.now()-abwesend.get(k)>35000
 if(!auto)return
 if(botID===s.id+s.rev)return
 botID=s.id+s.rev
 botZeit=setTimeout(()=>{
  if(!ausflug&&s&&s.id+s.rev===botID&&(k===undefined||abwesend.has(k)))ausfuehren(j,bot(s))
  botID=''
 },1050)
}
setInterval(takte,250)
function tisch(){
 if(!gruppe||platz!==0||s)return
 const anwesend=[name,...gaeste.values()].join(' · ')
 dialog('Privater Tisch',text(anwesend),taste('Einladungslink teilen',teilen,true),gaeste.size>0&&taste('Spiel einstellen',einrichten),text('Bis zu sechs Personen. Freie Plätze können mit KI besetzt werden.'))
}
function teilen(){
 const url='https://abannews.com/city-empire#tisch='+raumID+'.'+netz.code+'.'+(netz._broker||0)
 if(navigator.share)navigator.share({title:'City Empire',url}).catch(()=>{})
 else navigator.clipboard.writeText(url).then(()=>dialog('Link kopiert',text(url),taste('Zurück',s?()=>fenster.close():tisch))).catch(()=>dialog('Einladungslink',text(url)))
}
function netzStart(w){
 netz=w;platz=w.role==='host'?0:1
 if(!platz&&!gruppe){
  const partner=String(parent.KoopRaum?.partner||'Gast').slice(0,18)
  gaeste.set(1,partner)
  const alt=rahmen&&parent.cityPartie
  if(alt&&alt.key===key&&alt.code===w.code&&alt.partner===parent.KoopRaum.partner&&alt.s.phase!=='ende')s=structuredClone(alt.s)
  else{s=neu(welt,2,[name,partner],lesen(key+'.felder'));s.leute[0].firma=firma();s.id=crypto.randomUUID();s.sitze=[0,1];s.zeit=Date.now()}
  zeigen()
 }else if(platz!==0)dialog('City Empire',text('Der Gastgeber öffnet die Stadt …'))
 function status(st){
  online=st==='connected'
  if(gruppe&&platz&&ausflug)ausflug.status?.(st)
  if(platz===0){
   if(!gruppe){
    if(online)abwesend.delete(1)
    else if(!abwesend.has(1))abwesend.set(1,Date.now())
   }
   if(online)verteilen()
   if(gruppe&&st==='waiting')tisch()
  }else if(online)w.send({art:'hallo',name,firma:firma()})
  if(s)hud()
  if(st==='closed')dialog('Verbindung beendet',text('Bitte öffne den Einladungslink erneut.'),taste('Spielauswahl',wechsel))
 }
 w.onMessage(m=>{
  if(!m||typeof m!=='object')return
  if(gruppe&&m.art==='sprung'){
   if(!ausflug?.bereit||m.id!==ausflug.id||!m.daten||typeof m.daten!=='object')return
   if(platz)ausflug.post?.(m.daten)
   else if(s.sitze.includes(m._von)&&m._von>0)ausflug.empfang({...m.daten,_von:m._von})
   return
  }
  if(w.role==='join'){
   if(m.art!=='stadt'||!m.stand||!Array.isArray(m.stand.leute)||!Array.isArray(m.stand.land)||!Number.isInteger(m.platz)||m.platz===0)return
   const alt=s
   if(alt?.id===m.stand.id&&alt.rev>m.stand.rev)return
   if(gruppe&&!m.ausflug&&ausflug)zurStadt()
   if(alt?.id===m.stand.id&&alt.rev===m.stand.rev){
    if(gruppe&&m.ausflug)gastspiel(m.ausflug)
    return
   }
   const a=alt&&alt.id===m.stand.id&&m.stand.schritt===alt.schritt+1&&m.stand.rev===alt.rev+1?{id:alt.zug,pos:alt.leute[alt.zug].pos}:null
   platz=m.platz;s=m.stand;fenster.close();zeigen(a)
   if(gruppe&&m.ausflug)gastspiel(m.ausflug)
   return
  }
  const k=gruppe?m._von:1
  if(!Number.isInteger(k)||k<1||k>5)return
  if(gruppe&&s?.sitze.includes(k)){
   if(m.art==='zurueck'&&ausflug&&m.id===ausflug.id){zurStadt();return}
   if(m.art==='vorschlag'&&!ausflug&&m.id===s.id&&!fenster.open&&Object.hasOwn(zieleTisch,m.key)){auswahlTisch(m.key);return}
   if(m.t==='__weg')ausflug?.empfang?.({t:'__weg',_von:k})
  }
  if(m.t==='__weg'||m.art==='pause'){
   if(!abwesend.has(k))abwesend.set(k,Date.now())
   if(gruppe&&!s){gaeste.delete(k);tisch()}
   return
  }
  if(m.art==='hallo'){
   abwesend.delete(k)
   const gast=String(m.name||'Gast').slice(0,18)
   gaeste.set(k,gast)
   if(Number.isInteger(m.firma?.logo)&&symbole[m.firma.logo]&&Number.isInteger(m.firma.farbe)&&m.firma.farbe>=0&&m.firma.farbe<=4){
    firmen.set(k,{logo:m.firma.logo,farbe:m.firma.farbe})
   }
   if(!s)tisch()
   else{
    const j=s.sitze.indexOf(k)
    if(j>0&&(s.leute[j].name!==gast||(!s.leute[j].firma&&firmen.has(k)))){
     s.leute[j].name=gast;s.leute[j].firma??=firmen.get(k);s.rev++;hud();verteilen()
    }
    else senden(k)
   }
   return
  }
  if(!ausflug&&m.art==='zug'&&s&&m.id===s.id&&m.rev===s.rev&&s.sitze[dran(s)]===k)ausfuehren(dran(s),m.args)
 })
 w.onStatus(status);status(w.status)
}
window.KoopStart=netzStart
function wach(){
 if(!netz)return
 if(!platz){if(!document.hidden)verteilen();return}
 netz.send(document.hidden?{art:'pause'}:{art:'hallo',name,firma:firma()})
}
document.addEventListener('visibilitychange',wach)
window.addEventListener('online',wach)
window.addEventListener('pageshow',wach)
const events=new AbortController()
if(rahmen)parent.addEventListener('abanRueckkehr',wach,{signal:events.signal})
addEventListener('pagehide',()=>{events.abort();if(gruppe)netz?.close()})
let raumID=''
async function grosserTisch(code,broker){
 if(netz)return
 gruppe=true;$('start').hidden=true;dialog('Freundestisch',text('Verbinde …'))
 try{
  for(const url of ['/js/vendor/peerjs.min.js','/js/arcade-net.js?v=3','/js/mp.js?v=0ede58b316d2']){
   await new Promise((ok,fehler)=>{const tag=document.createElement('script');tag.onload=ok;tag.onerror=fehler;tag.src=url;document.head.append(tag)})
  }
  const id='city-'+raumID
  const w=code?MP.joinMehr(id,code,6,broker):MP.mehrHost(MP.host(id),id,6)
  w.ready.catch(()=>{});netzStart(w)
 }catch{dialog('Tisch nicht erreichbar',taste('Erneut versuchen',()=>location.reload()))}
}
$('gruppe').onclick=()=>{raumID=crypto.randomUUID().replaceAll('-','');grosserTisch()}
const link=location.hash.match(/^#tisch=([a-f0-9]{32})\.([A-Z]{4})\.([0-9])$/)
if(rahmen){$('start').hidden=true;$('marke').textContent='CITY EMPIRE'}
else if(link){raumID=link[1];grosserTisch(link[2],Number(link[3]))}
else vorschau()
const stadtfeld=rahmen||link?null:freunde({szene,key,name,welt:()=>welt,dialog,fenster,taste,text,el,tonfolge,welten,titel,farben,bau,stufen,frei})

spielMusik('/audio/arcade/aban-02.mp3', () => ton && !ausflug && !$('spiel').hidden);
