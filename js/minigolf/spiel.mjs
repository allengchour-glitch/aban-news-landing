import {spielMusik} from '../spiel-musik.mjs?v=3839fb57698e';
import {bahnen as tour,gipfel,tropen,welten,lauf,limit,schlag,tick,schritt,ballkontakt,uebung} from './physik.mjs?v=9fabcab20f1f';
import {szene,farben} from './bild.mjs?v=97aafbee3945';
import {geraeusch} from './klang.mjs?v=3';
import {platz as golfplatz} from './platz.mjs?v=48b86f492b62';
export function spielen(){
const $=id=>document.getElementById(id),fenster=$('fenster');
const stadt=document.documentElement.classList.contains('inStadt');
let bild,klangbild,tasten=false,aufzug=0,treffer=false;
try{
 bild=golfplatz($('feld'));
 document.documentElement.classList.add('raum');
}catch(e){console.warn(e.stack);bild=szene($('feld'))}
function kameraMenue(offen){
 $('sicht').hidden=!offen;
 $('kamera').setAttribute('aria-expanded',String(offen));
}
if(bild.kamera){
 $('kamera').onclick=()=>kameraMenue($('sicht').hidden);
 document.addEventListener('pointerdown',e=>{
  if(!$('sicht').hidden&&!e.target.closest('#kamera,#sicht'))kameraMenue(false);
 },true);
 const tasten=[...$('sicht').querySelectorAll('button')];
 for(const taste of tasten)taste.onclick=()=>{
  if(finger)abbrechen();
  bild.kamera(taste.dataset.blick);kameraMenue(false);
  tasten.forEach(b=>b.setAttribute('aria-pressed',String(b===taste)));
  klang('klick');
 };
}
const eingebettet=stadt||parent!==window&&new URLSearchParams(location.search).has('eingang');
if(eingebettet){
 const back=document.querySelector('header a');
 back.setAttribute('aria-label','Zur Stadt');
 back.onclick=e=>{e.preventDefault();parent.postMessage('golf-ende',location.origin)};
}
let umgebung=()=>{};
if(!stadt&&bild.kamera){
 const hintergrund=document.createElement('iframe');
 hintergrund.title='Menschheit · Zukunftsstadt';hintergrund.id='kulisse';hintergrund.inert=true;
 hintergrund.src='/minigolf?panorama=1';
 addEventListener('message',e=>{
  if(e.origin!==location.origin||e.source!==hintergrund.contentWindow)return;
  if(e.data==='stadt-bereit'){hintergrund.classList.add('da');schalter.textContent='Stadtsimulation ausschalten'}
  if(e.data==='stadt-fehler')skyline(false);
 });
 const schalter=$('stadtblick');
 schalter.hidden=false;
 const skyline=an=>{
  schalter.setAttribute('aria-pressed',String(an));
  schalter.textContent=an?'Stadt lädt …':'Stadtsimulation einschalten';
  if(an&&!hintergrund.isConnected)document.body.prepend(hintergrund);
  if(!an){hintergrund.classList.remove('da');hintergrund.remove()}
 };
 // Die zweite 3D-Simulation auf kleinen Geräten erst auf Wunsch laden.
 if(!bild.klein&&!bild.software&&!navigator.connection?.saveData)setTimeout(()=>{if(!schalter.hasAttribute('aria-pressed'))skyline(true)},1200);
 else skyline(false);
 let fortsetzen=false;
 umgebung=insel=>{
  if(insel&&!schalter.hidden){
   fortsetzen=hintergrund.isConnected;
   skyline(false);schalter.hidden=true;
  }else if(!insel&&schalter.hidden){
   schalter.hidden=false;if(fortsetzen)skyline(true);
  }
 };
 schalter.onclick=()=>skyline(!hintergrund.isConnected);
}
const team=parent!==window&&new URLSearchParams(location.search).get('duo')==='1';
const spar=matchMedia('(prefers-reduced-motion: reduce)').matches;
const lies=key=>{try{return localStorage.getItem(key)}catch{return null}};
const merke=(key,value)=>{try{localStorage.setItem(key,value)}catch{}};
let profil;
try{const p=JSON.parse(lies('abanProfile'));profil=p.liste.find(q=>q.id===p.aktiv)}catch{}
const name=profil?.name?.slice(0,14)||'Spieler 1',best='alpengolf.18.best.'+(profil?.id||'gast');
let ton=lies('alpengolf.ton')!=='aus',audio;
spielMusik('/audio/arcade/aban-05.mp3', () => ton && $('start').hidden);
function klang(art){
 if(!ton||!audio)return;
 if(klangbild?.akzent(art,aim[1]/100))return;
 const noten={schlag:[176,450],bande:[290],pilz:[587,880],loch:[523,659,784,1047],wasser:[380,196,120],land:[146],tor:[392,622,988],sprung:[330,660],klick:[650]};
 (noten[art]||[]).forEach((hz,i)=>{
  const zeit=audio.currentTime+i*(art==='schlag'?.016:.081),o=audio.createOscillator(),g=audio.createGain();
  o.type=['schlag','bande','land'].includes(art)?'triangle':'sine';o.frequency.value=hz;
  const dauer=['loch','tor'].includes(art)?.47:.135;
  o.frequency.exponentialRampToValueAtTime(hz*(dauer>.3?1:.47),zeit+dauer);
  g.gain.setValueAtTime(0,zeit);g.gain.linearRampToValueAtTime(.095,zeit+.004);g.gain.exponentialRampToValueAtTime(.0001,zeit+dauer);
  o.connect(g);g.connect(audio.destination);o.start(zeit);o.stop(zeit+dauer);
 });
}
function freigeben(){
 try{if(ton){audio||=new AudioContext();klangbild||=geraeusch(audio);if(['suspended','interrupted'].includes(audio.state))audio.resume().catch(()=>{})}}catch{}
}
addEventListener('pointerdown',freigeben,{passive:true});
function tonbild(){$('ton').textContent=ton?'♫':'×';$('ton').setAttribute('aria-pressed',String(ton))}
$('ton').onclick=()=>{ton=!ton;tonbild();merke('alpengolf.ton',ton?'an':'aus');freigeben();klang('klick')};
tonbild();
let bahnen=tour;
const neu=(nr,n)=>({nr,wer:nr%n,balls:Array.from({length:n},()=>({pos:bahnen[nr].start,zahl:0,aus:false}))});
let stand=neu(0,1),namen=[name],punkte=[],aim=[0,55,0],pfad=[],ball=null,spur=[],funken=[];
let aktiv=false,raum,platz=-1,folge=0,wartet=false,verbunden=true,standzeit=0,letztes=0,sendezeit=0;
const bahn=()=>bahnen[stand.nr],dran=()=>stand.balls[stand.wer],ende=()=>stand.balls.every(p=>p.aus);
const meins=()=>aktiv&&!imPark&&!ende()&&!ball&&!wartet&&verbunden&&(!raum||platz===stand.wer)&&!dran().aus;
const summe=i=>punkte.reduce((n,row)=>n+row[i],0);
const tipps=['Mittig zielen, nach unten ziehen und loslassen.','Gerade in den Ring mit mindestens 50 % Kraft.','Über den Graben und durchs Burgtor.','Spiele die Hangneigung mit ein.','Über die äussere Bande um das Wasser.','Spiele schräg an der Sperre vorbei.','Plane zwei Bandenschläge ein.','Bergauf braucht der Ball mehr Schwung.','Erst durch den Ring, dann durchs Tor.','Nach unten ziehen und loslassen.','Spiele über die Bande am Hindernis vorbei.','Die goldene Schanze braucht ordentlich Kraft.','Grüne Pfeile geben Schub. Sand bremst.','Rote Pilze schleudern den Ball zurück.','Violette Tunnel erhalten deine Richtung.','Ums Wasser spielen oder mit Drall anschneiden.','Springe schräg nach links über das Wasser.','Ziele zuerst auf den linken Tunnel.'];
function text(t){const e=document.createElement('p');e.textContent=t;return e}
function knopf(t,fn,gold=false){
 const b=document.createElement('button');b.textContent=t;if(gold)b.className='gold';
 b.onclick=()=>{fenster.close();fn()};return b;
}
function zeige(t,...inhalt){
 $('titel2').textContent=t;$('inhalt').replaceChildren(...inhalt);
 if(!fenster.open)fenster.showModal();
}
function zurueck(){
 filmLoeschen();parkSchliessen();
 if(team){parent.postMessage('mini-back',location.origin);return}
 bahnen=tour;
 kameraMenue(false);$('kamera').hidden=true;klangbild?.roll(0);
 aktiv=false;stand=neu(0,1);ball=null;aim=[0,55,0];spur=[];funken=[];folge++;
 $('spiel').className='start';$('runde').hidden=$('bahn').hidden=true;$('start').hidden=$('logos').hidden=false;
 if(lies(best))$('rekord').textContent='Dein Rekord · '+lies(best)+' Schläge';
 bauen();
}
function hilfe(){
 zeige('Steuerung',text('↔ Wische seitwärts zum Zielen. Hebe den Finger, wenn die Linie stimmt.'),
 text('↓ Ziehe den Ball oder die Bahn nach unten. Je weiter du ziehst, desto stärker der Schlag. Loslassen schlägt. Zurück zum Startpunkt bricht ab.'),
 text(bahn().xxl?'Unter Kamera zeigt „Ganze Bahn“ den Weg zum Loch. „Ball“ folgt deinem Schlag.':'Die Übersicht zeigt die ganze Bahn. Person folgt deiner Figur. In der Ego-Sicht ziehst du für einen geraden Schlag genau nach unten.'),
 text('Die Farbe am Ball zeigt die Kraft. Drall krümmt den Lauf. Mit der Tastatur zielst und dosierst du mit den Pfeiltasten und schlägst mit der Leertaste.'),
 text('Ein zu schneller Ball rollt übers Loch. Im Wasser zählt der Schlag und du kehrst zum Abschlagspunkt zurück. Nach '+(bahn().xxl?'18':'acht')+' Schlägen endet die Bahn für dich.'),
 text(parallel()?'Ihr spielt gleichzeitig ohne Ballkontakt. Am Ende gewinnt die kleinste Summe.':'Spielt reihum. Ab dem ersten eigenen Schlag kann dein Ball angestoßen und sogar eingelocht werden. Am Ende gewinnt die kleinste Summe.'),
 knopf('Verstanden',()=>{},true));
}
$('los').onclick=()=>{if(!ball&&!finger){hilfe();$('los').blur()}};
$('hilfe').onclick=()=>{
 $('parkMenue').hidden=!!raum?.namen||platz===1||!aktiv;
 $('parkMenue').disabled=!!ball;
 $('optionen').showModal();
};
$('regeln').onclick=()=>{$('optionen').close();hilfe()};
const meister=welten[5],riesen=welten.slice(6),reisen=[...welten.slice(0,5),tropen,meister,...riesen];
const reiseziel=k=>k===tropen?'Tropen':k[0].titel;
// Die Bahnnummer im Park bleibt unabhängig vom Fortschritt einer Tour.
const bezirke=[tour,gipfel,...reisen],titelPark=['Stadttour','Gipfelcup',...reisen.map(reiseziel)];
const atlas=[...bezirke.flat(),uebung],einzel=atlas.map(b=>[b]);
let stunde=0,abendBild=0,zwischen=null;
let imPark=false,anlage,parkZeit=0,letztePost=0,parkNeu=true,sendNr=0,empfangNr=-1,wunsch=-1,postNeu=true,vorschlag=-1;
const ort=i=>({x:i%2?.85:-.85,z:15+i*.5,tx:i%2?.85:-.85,tz:15+i*.5,winkel:0,cart:false});
const orte=[0,1,2,3].map(i=>({...ort(i),look:i}));
function outfit(i,j,set=0){
 if(!Number.isInteger(set)||set<0||set>3)set=0;
 if(!Number.isInteger(j)||j<0||j>3)return;
 if(orte[i].look!==j||orte[i].set!==set)parkNeu=true;
 orte[i].set=set;
 orte[i].look=j;bild.trikot?.(i,j,set);
}
function anziehen(){
 const i=Math.max(0,platz),wahl=Number(lies(best+'.trikot')??i);
 const set=Number(lies(best+'.set')||0);
 outfit(i,wahl,set);
 if(raum&&verbunden)raum.send({art:'trikot',wahl,set});
}
anziehen();
$('garderobe').onclick=()=>zeige('Deine Figur',...['Jade','Mandarine','Azur','Beere'].map((c,i)=>{
 const b=knopf(c,()=>{merke(best+'.trikot',i);anziehen()});
 b.style.borderLeft='16px solid '+['#099e9a','#f26938','#3976cf','#ae5290'][i];
 return b;
}),knopf('Ball & Schläger',()=>zeige('Ausrüstung',...['Klassik','Sonnengold','Lagune','Amethyst'].map((t,i)=>
 knopf(t,()=>{merke(best+'.set',i);anziehen()},i===Number(lies(best+'.set')||0))),knopf('Zurück',()=>$('garderobe').click()))),knopf('Zurück',()=>{}));
const ich=()=>orte[Math.max(0,platz)];
function ortSenden(sicher=false){
 if(!imPark||!raum||!verbunden)return;
 const {x,z,cart,winkel}=ich();
 const m={art:'weg',serie,nr:++sendNr,x,z,cart,winkel};
 if(sicher)raum.send(m);else raum.sendFast(m);
}
function parkOeffnen(){
 if(ball||platz===1)return;
 serie++;folge++;parkAnzeigen();sync();
}
function parkAnzeigen(){
 filmLoeschen();
 unterbrechen();fenster.close();$('optionen').close();kameraMenue(false);
 if(!aktiv)namen=[name];
 aktiv=imPark=true;wartet=false;ball=null;vorschlag=wunsch=empfangNr=-1;parkNeu=postNeu=true;
 $('spiel').className='park';$('park').hidden=false;
 for(const id of ['start','runde','logos','bahn','kamera','hilfe'])$(id).hidden=true;
 $('parkEinladen').hidden=!!raum;
 $('parkAus').hidden=false;
 $('parkAus').textContent=raum?(platz===0?'Startbahn':'Vorschlagen'):'Zurück';
 $('parkTitel').hidden=false;parkUhr();
 $('cart').setAttribute('aria-pressed',ich().cart);
 umgebung(true);
 if(bild.park)anlage??=bild.park(titelPark,bezirke);
 parkZeit=performance.now();parkText();
 bild.groesse?.();
 $('cart').hidden=!anlage;
 if(!anlage)atlasWahl();
 if(platz===1)ortSenden(true);
}
function parkSchliessen(){
 imPark=false;$('park').hidden=$('parkTitel').hidden=true;$('hilfe').hidden=false;
}
$('parkMenue').onclick=()=>{
 $('optionen').close();
 if(ball||platz===1)return;
 zeige('In den Golfpark?',text('Die laufende Runde endet. Deine Rekorde bleiben erhalten.'),
  knopf('Zum Golfpark',parkOeffnen,true),knopf('Weiterspielen',()=>{}));
};
function parkStart(i){
 if(!einzel[i])return;
 if(platz===1){
  wunsch=i;
  if(verbunden)raum.send({art:'wunschBahn',serie,i});
  parkText();return;
 }
 serie++;start(namen,einzel[i]);sync();
}
function bahnWahl(i){
 const liste=document.createElement('div');liste.className='parkliste';
 for(const b of bezirke[i]){
  const nummer=atlas.indexOf(b),t=knopf((b.nr+1)+' · '+b.name,()=>parkStart(nummer));
  const bestwert=lies(best+'.park.'+nummer+'.'+b.nr);
  const klein=document.createElement('small');
  klein.textContent='Par '+b.par+(bestwert?' · ★ '+bestwert:'');
  t.append(klein);liste.append(t);
 }
 zeige(titelPark[i],liste,knopf('Alle Welten',atlasWahl),knopf('Zurück',()=>{}));
}
let letzteZufallsbahn=-1;
function zufallsbahn(){
 const auswahl=atlas.slice(0,-1).map((b,i)=>i).filter(i=>i!==letzteZufallsbahn&&i!==einzel.indexOf(bahnen));
 const id=auswahl[Math.floor(Math.random()*auswahl.length)];
 letzteZufallsbahn=id;parkStart(id);
}
function atlasWahl(){
 const liste=document.createElement('div');liste.className='parkliste';
 titelPark.forEach((titel,i)=>liste.append(knopf(titel,()=>bahnWahl(i))));
 zeige('111 Bahnen',knopf('Zufallsbahn',zufallsbahn,true),liste,knopf('Training · Mühlwerk',()=>parkStart(111)),knopf('Zurück',()=>{}));
}
function bezirk(){
 const {x,z}=ich();
 if(z>18)return 12;
 if(z<-17)return 13;
 return 2*Math.max(0,Math.min(5,Math.round((15-z)/6)))+Number(x>0);
}
function parkUhr(){
 $('parkTitel').textContent=['☀ Tag','◐ Abend','☾ Nacht'][stunde]+' · '+namen.length;
 parkNeu=true;
}
$('parkTitel').onclick=()=>{stunde=(stunde+1)%3;parkUhr()};
function amTee(){
 const id=bezirk();
 if(id>=12||Math.abs(ich().x)<3)return -1;
 const j=Math.min(bezirke[id].length-1,Math.max(0,Math.round((Math.abs(ich().x)-4.5)/3.5)));
 return atlas.indexOf(bezirke[id][j]);
}
function parkText(){
 const id=bezirk(),titel=id===12?'Training':id===13?'Clubhaus':titelPark[id];
 const nr=amTee();
 const ziel=vorschlag>=0?'Start · '+atlas[vorschlag].name:nr>=0?(platz===1?'Vorschlagen':'Spielen')+' · '+(nr+1)+' '+atlas[nr].name:titel;
 const info=!verbunden?'Verbinde erneut …':wunsch>=0?'Vorgeschlagen · '+atlas[wunsch].name:vorschlag>=0?'Dein Gast schlägt vor':!anlage?'Wähle eine Bahn':nr>=0?titel+' · Par '+atlas[nr].par:Math.abs(ich().z)<1?'Geheimweg · Zum Wasserfall tippen':platz===1?'Tippen zum Laufen · Bahn vorschlagen':'Weg antippen · Seitlich zu den Bahnen';
 const aus=Math.abs(ich().x)>2.2?'Allee':raum?(platz===0?'Startbahn':'Vorschlagen'):'Zurück';
 if($('parkAus').textContent!==aus)$('parkAus').textContent=aus;
 if($('station').textContent!==ziel)$('station').textContent=ziel;
 if($('parkInfo').textContent!==info)$('parkInfo').textContent=info;
}
$('station').onclick=()=>{
 if(vorschlag>=0){parkStart(vorschlag);return}
 const id=bezirk();
 if(amTee()>=0)return parkStart(amTee());
 if(id===12)return parkStart(111);
 if(id===13)return clubhaus();
 bahnWahl(id);
};
$('katalog').onclick=()=>{vorschlag=-1;parkText();atlasWahl()};
$('cart').onclick=()=>{ich().cart=!ich().cart;parkNeu=true;ortSenden(true);$('cart').setAttribute('aria-pressed',ich().cart)};
$('parkStart').onclick=$('zumPark').onclick=parkOeffnen;
$('parkEinladen').onclick=()=>{
 if(!eingebettet)try{sessionStorage.setItem('alpengolf.ziel',JSON.stringify([Date.now(),-1]))}catch{}
 $('online').click();
};
$('parkAus').onclick=()=>{if(Math.abs(ich().x)>2.2){zwischen=null;ich().tx=0;return}if(raum){if(platz!==1)parkStart(0);else atlasWahl()}else zurueck()};
function clubhaus(){
 const auswahl=[knopf('Umkleide',()=>$('garderobe').click())];
 if(platz!==1)auswahl.push(knopf('Gipfelcup · 3 Bahnen',()=>{
  serie++;start(namen,gipfel);sync();
 },true));
 auswahl.push(knopf('Alle Bahnen',atlasWahl),knopf('Zur Terrasse',()=>{}));
 zeige('Clubhaus',...auswahl);
}
function parkZiel(e){
 if(!anlage)return;
 const r=flaeche.getBoundingClientRect(),p=anlage.ziel(2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height);
 if(!p)return;
 const a=ich();zwischen=null;
 // Auf der Nebenstraße ist nur die Längsrichtung frei. Über die Allee geht es ins nächste Tal.
 if(Math.abs(a.x)>2.2){
  const d=Math.sign(a.x),n=bezirke[bezirk()]?.length||1;
  a.tx=d*Math.max(0,Math.min(4.5+3.5*(n-1),p.x*d));
  a.tz=a.z;return;
 }
 if(Math.abs(p.x)>2.55&&Math.abs(p.z)<=17.8){
  if(Math.abs(p.z)<.91&&Math.abs(a.z)<1.5){
   a.tx=-Math.sign(p.x)*2;a.tz=p.x>0?-15:15;
   a.x=a.tx;a.z=a.tz;parkNeu=postNeu=true;klang('tor');parkText();return;
  }
  const id=2*Math.min(5,Math.max(0,Math.round((15-p.z)/6)))+Number(p.x>0);
  a.tx=Math.sign(p.x)*1.78;a.tz=15-6*Math.floor(id/2);
  zwischen=Math.sign(p.x)*Math.max(4.5,Math.min(4.5+3.5*(bezirke[id].length-1),Math.abs(p.x)));
  return;
 }
 a.tx=Math.max(-2.12,Math.min(2.12,p.x));a.tz=Math.max(-17.6,Math.min(19,p.z));
 if(p.z>19.6)parkStart(111);
 else if(p.z<-18)clubhaus();
}
function parkBild(t){
 const a=ich(),dt=Math.min(.12,(t-parkZeit)/1000);
 if(dt<=0)return;
 if(zwischen!==null&&Math.hypot(a.tx-a.x,a.tz-a.z)<.015){
  a.tx=zwischen;zwischen=null;
 }
 parkZeit=t;
 for(const p of orte){
  const x=p.tx-p.x,z=p.tz-p.z,dist=Math.hypot(x,z);
  if(p.lauf||dist>.015)parkNeu=true;
  if(p===a&&p.lauf&&dist<=.015)ortSenden(true);
  p.lauf=dist>.015;
  if(!p.lauf)continue;
  const weg=Math.min(1,dt*(p===a?p.cart?10:4.5:17)/dist);
  p.x+=x*weg;p.z+=z*weg;
  if(p===a){p.winkel=Math.atan2(x,z);postNeu=true;parkText()}
 }
 if(raum&&verbunden&&((postNeu&&t-letztePost>80)||t-letztePost>1600)){
  letztePost=t;postNeu=false;ortSenden();
 }
 // Am See und Bahnhof langsamer animieren, sonst im Stillstand keine GPU-Arbeit.
 const belebt=Math.abs(a.z)>9&&Math.abs(a.x)<21;
 if(!anlage||!parkNeu&&(spar||bild.software||!belebt||t-abendBild<(bild.klein?125:66)))return;
 abendBild=t;
 parkNeu=false;anlage.male(spar?0:t,orte.slice(0,namen.length),Math.max(0,platz),stunde);
}

// Die Trainingsbahn hat eine eigene Wertung. Ein einzelnes Loch darf nie die Tourbestzeit ersetzen.
let training=null;
function rekordKey(k){
 if(einzel.includes(k))return best+'.park.'+einzel.indexOf(k);
 if(k===training)return best+'.training.'+training[0].welt+'.'+training[0].name;
 return k===tour?best:k===gipfel?best+'.cup':k===tropen?best+'.insel':best+'.welt.'+k[0].welt;
}
function ziel(k){
 const titel=reiseziel(k),rekord=lies(rekordKey(k));
 zeige(titel,text((k[0].tipp||'Korallen, Wasserfälle und Piratenschiffe')+' · Par '+k.reduce((n,b)=>n+b.par,0)),
  ...(rekord?[text('Bestleistung · '+rekord+' Schläge')]:[]),
  knopf('Allein starten',()=>start([name],k),true),
  knopf('Online einladen',()=>{
   if(!eingebettet)try{sessionStorage.setItem('alpengolf.ziel',JSON.stringify([Date.now(),reisen.indexOf(k)]))}catch{}
   $('online').click()
  }),knopf('2–4 am Gerät',()=>zeige(titel,...[2,3,4].map(n=>knopf(n+' Spieler',()=>start(Array.from({length:n},(_,i)=>i?'Spieler '+(i+1):name),k))),knopf('Zurück',()=>ziel(k)))),
  knopf('Andere Welt',weltwahl),knopf('Schließen',()=>{}));
}
function weltwahl(){
 const liste=document.createElement('div');liste.className='weltwahl';
 reisen.forEach((k,i)=>{
  const taste=knopf(reiseziel(k),()=>{
   if(!raum)return ziel(k);
   if(!parallel())return cupStart(k);
   if(platz===0&&ende()&&punkte.length===bahnen.length){
    serie++;start(namen,k);sync();
   }
  });
  taste.dataset.welt=i;
  if(k===tropen)taste.id='insel';
  const info=document.createElement('small');
  info.textContent=(k===meister?'Experte · ':k[0].xxl?'XXL · ':'')+'9 Bahnen · Par '+k.reduce((n,b)=>n+b.par,0);
  taste.append(info);liste.append(taste);
 });
 zeige('Welten',liste,knopf('Zurück',()=>{if(aktiv&&ende())ergebnis()}));
}
$('reise').onclick=weltwahl;
$('kurz').onclick=()=>zeige('Gipfelcup',text('Drei Bahnen, die wenigsten Schläge gewinnen. Online startet der Gastgeber den Cup vor dem ersten Schlag. Beide spielen gleichzeitig.'),
 knopf('Allein starten',()=>start([name],gipfel),true),knopf('Online einladen',()=>$('online').click()),
 ...[2,3,4].map(n=>knopf(n+' am Gerät',()=>start(Array.from({length:n},(_,i)=>i?'Spieler '+(i+1):name),gipfel))),knopf('Zurück',()=>{}));
$('solo').onclick=()=>start([name]);
$('online').onclick=()=>eingebettet?window.open('/spiele?einladen=minigolf','_blank','noopener'):location.assign('/spiele.html?einladen=minigolf');
$('lokal').onclick=()=>zeige('Am selben Gerät',text('Gebt das Gerät nach jedem Schlag weiter. Auf jeder Bahn beginnt jemand anderes.'),
 ...[2,3,4].map(n=>knopf(n+' Spieler',()=>start(Array.from({length:n},(_,i)=>i?'Spieler '+(i+1):name)),n===2)),knopf('Zurück',()=>{}));
function kurzname(n,i){
 if(namen.length>2)return 'S'+(i+1);
 return n.length>9?n.slice(0,8)+'…':n;
}
function zwischenstand(i){return summe(i)+(punkte[stand.nr]?0:stand.balls[i].zahl)}
function wertung(){
 const t=document.createElement('table');
 function row(gruppe,reihe){
  const tr=gruppe.insertRow();
  for(const v of reihe){const td=document.createElement(gruppe===t.tHead?'th':'td');td.textContent=v;tr.append(td)}
 }
 row(t.createTHead(),['Bahn','Par',...namen.map(kurzname)]);
 const tb=t.createTBody();
 bahnen.slice(0,stand.nr+1).forEach((b,i)=>row(tb,[i+1,b.par,...(punkte[i]||(stand.nr===i?stand.balls.map(p=>p.zahl||'–'):namen.map(()=>'–')))]));
 row(t.createTFoot(),['Σ',bahnen.slice(0,stand.nr+1).reduce((v,b)=>v+b.par,0),...namen.map((_,i)=>zwischenstand(i))]);
 return t;
}
$('karte').onclick=()=>zeige('Deine Runde',wertung(),knopf('Weiterspielen',()=>{},true),knopf(team?'Zum Spieleraum':'Runde verlassen',()=>zeige('Runde verlassen?',text('Der Zwischenstand geht verloren.'),knopf('Weiterspielen',()=>{},true),knopf('Verlassen',zurueck))));
function bahnpreis(){
 const b=bahn(),ich=raum?platz:0,p=stand.balls[ich];
 const anzahl=p.loch?1+Number(p.zahl<=b.par)+Number(p.zahl<b.par):0;
 if(anzahl)globalThis.Sternpass?.punkt(anzahl);
 const panel=document.createElement('div');
 panel.className='bahnpreis';
 if(namen.length>1){
  const min=Math.min(...stand.balls.map(k=>k.loch?k.zahl:Infinity));
  const sieger=namen.filter((_,i)=>stand.balls[i].loch&&stand.balls[i].zahl===min);
  panel.append(text(!sieger.length?'Schlaglimit erreicht':sieger.length===1?sieger[0]+' gewinnt die Bahn':'Bahn unentschieden'));
  if(!raum)return panel;
 }
 const sterne=document.createElement('div');
 sterne.setAttribute('aria-label',anzahl+' von 3 Sternen');
 for(let j=0;j<3;j++){
  const stern=document.createElement('span');
  stern.textContent=j<anzahl?'★':'☆';
  if(j<anzahl)stern.className='verdient';
  sterne.append(stern);
 }
 const key=rekordKey(bahnen)+(bahnen===tour?'.bahn.':'.')+b.nr,alt=Number(lies(key))||Infinity;
 if(p.loch&&p.zahl<alt)merke(key,String(p.zahl));
 const rekord=p.loch&&p.zahl<alt&&Number.isFinite(alt);
 const ziel=anzahl===3?(p.zahl===1?'Hole-in-one!':'Unter Par!'):anzahl===2?'Unter Par für 3 Sterne':anzahl===1?'Par für 2 Sterne':'Einlochen für 1 Stern';
 const wert=p.loch?Math.min(alt,p.zahl):alt;
 panel.append(sterne,text(rekord?'Neuer Bahnrekord!':ziel),text(p.zahl+' '+(p.zahl===1?'Schlag':'Schläge')+' · Par '+b.par+(Number.isFinite(wert)?' · Bestwert '+wert:'')));
 return panel;
}
function ergebnis(){
 const fertig=punkte.length===bahnen.length;
 let titel='Bahn '+(stand.nr+1)+' · '+bahn().name,teil=[bahnpreis()];
 if(fertig){
  const total=namen.map((_,i)=>summe(i)),min=Math.min(...total),sieger=namen.filter((_,i)=>total[i]===min);
  titel=namen.length===1?'Tour geschafft':sieger.length===1?sieger[0]+' gewinnt!':'Gleichstand!';
  const diff=min-bahnen.reduce((n,b)=>n+b.par,0);
  teil.push(text(min+' Schläge · '+(diff?Math.abs(diff)+(diff<0?' unter':' über')+' Par':'Genau Par')));
  const rekord=rekordKey(bahnen);
  if(total[raum?platz:0]<Number(lies(rekord)||Infinity))merke(rekord,String(total[raum?platz:0]));
 }
 if(fertig&&!raum&&!team&&namen.length===1&&bahnen.length>1){
  const schwer=bahnen.reduce((j,b,i)=>punkte[i][0]-b.par>punkte[j][0]-bahnen[j].par?i:j,0);
  const ueben=bahnen[schwer], wert=punkte[schwer][0];
  if(wert>ueben.par)teil.push(knopf("Trainieren · "+ueben.name+" (+"+(wert-ueben.par)+")",()=>{
    training=[ueben];start(namen,training);
  }));
 }
 if(!raum||platz===0&&!raum.namen){
  const id=einzel.indexOf(bahnen);
  if(id>=0&&id<111)teil.push(knopf('Nächste · '+atlas[(id+1)%111].name,()=>parkStart((id+1)%111),true));
  if(id>=0)teil.push(knopf('Zufallsbahn',zufallsbahn));
  teil.push(knopf('In den Golfpark',parkOeffnen));
 }
 if(fertig&&(!raum||platz===0)&&bahnen!==training&&!einzel.includes(bahnen)){
  const weiter=riesen[(riesen.indexOf(bahnen)+1)%riesen.length];
  teil.push(knopf('Weiter XXL · '+reiseziel(weiter),()=>{
   if(raum)serie++;
   start(namen,weiter);sync();
  },true));
 }
 if(fertig&&parallel()&&platz===0)teil.push(knopf('Andere Welt',weltwahl,true));
 if(!raum||platz===0)teil.push(knopf(fertig?'Noch eine Tour':'Weiter · '+bahnen[stand.nr+1].name,()=>{
  if(!ende())return;
  if(fertig){if(raum?.namen){serie++;start(namen,bahnen);sync()}else if(einzel.includes(bahnen))parkStart(einzel.indexOf(bahnen));else if(parallel()){serie++;start(namen,bahnen);sync()}else if(raum)parent.postMessage('nochmal',location.origin);else start(namen,bahnen)}
  else{naechste(stand.nr+1);sync()}
 },true));
 else teil.push(text('Der Gastgeber startet die nächste Runde.'));
 if(namen.length===1)teil.push(knopf('Bahn neu spielen · Ergebnis ersetzen',()=>{
  punkte.length=stand.nr;
  naechste(stand.nr);
 }));
 if(film?.bilder.length>1)teil.push(knopf('▶ Letzter Schlag in Zeitlupe',()=>{
  wiedergabe=performance.now();$('filmStop').hidden=false;
 }));
 zeige(titel,...teil,wertung(),knopf(team?'Zur Spielauswahl':'Zum Start',zurueck));
}
fenster.oncancel=e=>{if(aktiv&&ende())e.preventDefault()};
function start(liste,kurs=tour){
 parkSchliessen();
 bahnen=kurs;
 namen=liste;punkte=[];aktiv=true;folge++;fenster.close();
 kameraMenue(false);$('kamera').hidden=!bild.kamera;
 $('spiel').className='aktiv';$('runde').hidden=$('bahn').hidden=false;$('start').hidden=$('logos').hidden=true;
 naechste(0);
}
function naechste(nr){
 filmLoeschen();
 protokoll=[[],[]];gegner=null;abgespielt=0;
 stand=neu(nr,namen.length);if(parallel())stand.wer=platz;folge++;ball=null;wartet=false;spur=[];funken=[];fenster.close();$('info').hidden=true;aufzug=0;
 bauen();richten();hud();
}
function filmLoeschen(){film=wiedergabe=null;$('filmStop').hidden=true}
function bauen(){
 const gross=bahn().xxl;
 $('gesamt').hidden=!gross;
 $('folge').textContent=gross?'Ball':'Übersicht';
 if(!gross&&$('gesamt').getAttribute('aria-pressed')==='true')$('folge').click();
 umgebung(!!bahn().tropen||!!bahn().titel);bild.bauen(bahn());linie()}
function richten(){
 const [x,z]=dran().pos,[a,c]=bahn().ziel;
 aim=[Math.atan2(a-x,z-c),Math.max(9,Math.round(15*Math.sqrt(Math.hypot(a-x,c-z)))),0];linie();
}
let vorschauNeu=true;
function linie(){
 klangbild?.spannen(ton&&aufzug?aim[1]:0);
 $('los').textContent=ball?'Ball unterwegs …':aufzug||tasten?aim[1]+' % · '+(aufzug?'Loslassen':'Leertaste'):meins()?(finger?.modus==='ziel'?'Zielen · Finger heben':'↔ Zielen · ↓ Ziehen  ⓘ'):'Warten …';
 $('zugbild').style.setProperty('--grad',aim[1]*2.7+'deg');
 $('zugbild').lastElementChild.textContent=aim[1]+' %';
 $('spin').textContent=['↶ Links','Drall','Rechts ↷'][aim[2]+1];
 vorschauNeu=true;
}
function hud(){
 const b=bahn();
 const nr=einzel.indexOf(bahnen);
 $('bahn').firstElementChild.textContent=(nr===111?'Training':nr>=0?'PARK '+(nr+1)+'/111':(b.tropen?'INSEL ':b.cup?'CUP ':'BAHN ')+(b.nr+1)+'/'+bahnen.length)+' · PAR '+b.par;
 $('bahn').lastElementChild.textContent=b.name;
 $('punkte').replaceChildren(...namen.map((n,i)=>{
  const e=document.createElement('span'),f=document.createElement('i');f.textContent='●';f.style.color=['','#ffcf4e','#6dfff4','#eda5ff'][orte[i].set]||farben[i];
  if(i===stand.wer)e.className='dran';
  const p=stand.balls[i];e.title=n;
  e.append(f,kurzname(n,i)+' · '+p.zahl+(p.loch?' ✓':p.aus?' –':''));return e;
 }));
 const spieler=stand.wer;
 const gesamt=zwischenstand(spieler);
 $('karte').textContent=parallel()?gesamt+' : '+zwischenstand(1-platz)+' · Punkte':'Σ '+gesamt+' · Wertung';
 $('karte').setAttribute('aria-label','Wertung öffnen, '+namen[spieler]+' gesamt '+gesamt);
 const wahl=raum&&!raum.namen&&platz===0&&bahnen===tour&&!stand.nr&&!ball&&!dran().zahl;
 $('kurse').hidden=!wahl;$('duotropen').disabled=$('duocup').disabled=!verbunden;$('tipp').hidden=!!wahl;
 $('zug').textContent=parallel()&&dran().aus&&verbunden&&!ende()?(dran().loch?'Im Ziel':'Limit erreicht'):!verbunden?'Verbinde erneut …':ende()?'Bahn beendet':(raum&&stand.wer===platz||namen.length===1?'Du':namen[stand.wer])+' · Schlag '+(dran().zahl+(ball?0:1));
 $('tipp').textContent=parallel()&&dran().aus&&verbunden&&!ende()?kurzname(namen[1-platz],1-platz)+' spielt noch.':!verbunden?'Der Raum bleibt offen.':ball?'Ball unterwegs …':wartet?'Gleiche Spielstand ab …':!meins()?raum&&bild.zuschauen&&!parallel()&&!ende()?'Zum Mitlaufen am Rand tippen.':'Dein Gegenüber ist am Zug.':b.xxl?b.titel+' · '+Math.round(Math.hypot(b.ziel[0]-dran().pos[0],b.ziel[1]-dran().pos[1]))+' m zum Loch':b.titel?b.titel+' · '+(b.welt===4?'Leichte Schwerkraft':b.teile.some(o=>o[0]==='tor')?'Portal nutzen':b.teile.some(o=>o[0]==='rampe')?'Über die Rampe':b.teile.some(o=>o[0]==='loop')?'Looping':b.tipp.split(',')[0]):b.tropen?['Rechts außen um die Sperre.','Links vorbei, dann über die Bande.','Mit Schwung über die Lagune.','In Etappen durch die Kurven.','Der linke Tunnel kürzt ab.','Schwung für den Gipfel sparen.','Gerade durch den Looping.','Links springen, rechts vorbei.','Rechts liegt das erste Portal.'][b.nr]:b.cup?['Über die Schanze ans andere Ufer.','Auf Eis rollt der Ball weiter.','Links durch den Tunnel abkürzen.'][b.nr]:tipps[b.nr];
 $('steuerung').disabled=!meins();tasten=false;linie();
}
function effekt(x,z,art){
 const bunt=art==='loch',zahl=spar?0:bunt?40:art==='wasser'?24:art==='schlag'?6:9;
 if(funken.length+zahl>42)funken.splice(0,funken.length+zahl-42);
 for(let i=0;i<zahl;i++){
  const a=Math.random()*6.283,d=Math.random()*(bunt?3:1.3);
  funken.push({art,anfang:i===0,x,z,vx:Math.sin(a)*d,vz:Math.cos(a)*d,t:performance.now(),h:Math.random()*(bunt?15:5),
   c:art==='sand'?'#ffdc94':art==='eis'?'#b5faff':art==='schlag'?'#c2ed6d':art==='wasser'?'#a1ffff':bunt?['#ffe170','#fff','#ef5427','#9ef4ce'][i%4]:'#ffefb0'});
 }
}
let gruppe,simZeit;
let film=null,wiedergabe=null;
function aufnahme(){
 if(!film)return;
 const {bilder}=film;
 if(bilder.length&&simZeit-bilder.at(-1).t<.031)return;
 bilder.push({t:simZeit,x:ball.x,y:ball.y,z:ball.z,weitere:gruppe.map(k=>k&&[k.x,k.z,k.y])});
 if(bilder.length>125)bilder.shift();
}
function filmEnde(){
 if(!wiedergabe)return;
 wiedergabe=null;$('filmStop').hidden=true;
 if(!fenster.open)fenster.showModal();
}
$('filmStop').onclick=filmEnde;
function filmBild(t){
 const {bilder,zustand,richtung}=film;
 const zeit=bilder[0].t+(t-wiedergabe)*.00059;
 const i=bilder.findIndex(k=>k.t>=zeit);
 if(i<0){filmEnde();return}
 const a=bilder[Math.max(i-1,0)],b=bilder[i],mix=(x,y)=>x+(y-x)*Math.max(0,(zeit-a.t)/(b.t-a.t||1));
 const k={x:mix(a.x,b.x),y:mix(a.y,b.y),z:mix(a.z,b.z),t:zeit,film:true};
 for(const [j,pos] of a.weitere.entries())if(pos&&j!==zustand.wer){
  zustand.balls[j].pos=pos;zustand.balls[j].h=pos[2];
 }
 bild.male(t,zustand,k,[],[],bilder.slice(Math.max(0,i-7),i).map(f=>[f.x,f.z,f.y+.16]),richtung,0,zeit);
}
function rollen(a){
 aim=a;ball=schlag(bahn(),dran().pos,...aim);dran().zahl++;wartet=false;pfad=[];spur=[];standzeit=performance.now()+145;aufzug=0;treffer=false;
 simZeit=0;
 film=bild.kamera&&!spar?{bilder:[],zustand:structuredClone(stand),richtung:a.slice()}:null;
 gruppe=stand.balls.map((p,i)=>{
  if(i===stand.wer)return ball;
  if(parallel()||p.aus||!p.zahl)return null;
  return {...schlag(bahn(),p.pos,0,0),fertig:true};
 });
 $('info').hidden=true;klang('schwung');hud();
}
function endeSchlag(){
 const p=dran(),k=ball;
 gruppe.forEach((k,i)=>{
  if(!k)return;
  const ziel=stand.balls[i];ziel.h=0;abschliessen(ziel,k);
 });
 if(k.loch&&p.zahl===1&&!spar){
  const feld=$('feuerwerk');
  feld.replaceChildren();
  for(let j=0;j<3;j++){
   const stern=document.createElement('i');
   stern.style.left=[25,72,48][j]+'%';stern.style.top=[28,34,23][j]+'%';
   stern.style.animationDelay=j*.14+'s';
   feld.append(stern);
  }
 }
 const notiz=k.loch?(p.zahl===1?'Hole-in-one!':k.flug?'Flugtreffer!':k.banden?'Über Bande!':'Eingelocht!'):p.aus?'Schlaglimit':k.wasser?(bahn().welt===3?'In die Lava!':bahn().welt===4?'Ins All!':'Ins Wasser!'):'';
 ball=null;spur=[];if(!parallel())folge++;wartet=platz>0&&!parallel();
 if(notiz){
  $('info').hidden=false;$('info').textContent=notiz;
  const alt=stand,zahl=p.zahl;setTimeout(()=>{if(alt===stand&&zahl===p.zahl)$('info').hidden=true},1270);
 }
 if(parallel()){if(!p.aus)richten();hud();cupSenden();cupEnde();return}
 if(!ende()){
  do{stand.wer=(stand.wer+1)%namen.length}while(dran().aus);
  richten();
 }else{
  punkte[stand.nr]=stand.balls.map(p=>p.zahl);
  const alt=folge;setTimeout(()=>{if(aktiv&&alt===folge&&ende())ergebnis()},1200);
 }
 hud();sync();
}
function bildzeit(t){
 requestAnimationFrame(bildzeit);
 if(document.hidden)return;
 if(imPark){parkBild(t);return}
 if(wiedergabe!==null){if(!fenster.open&&!$('optionen').open)filmBild(t);return}
 if(parallel()){
  if(verbunden&&t-letzterAbgleich>2200){cupSenden();letzterAbgleich=t}
  mitspielen(t);
 }
 // Bei mehreren Touch-Ereignissen pro Bild nur das letzte Ziel simulieren.
 if(!ball&&!gegner&&!funken.length){
  if(fenster.open||$('optionen').open)return;
  if(!vorschauNeu&&t-letztes<(spar?160:aufzug?14:30))return;
 }
 if(ball&&!raum&&!spar&&ball.flug&&Math.hypot(ball.x-bahn().ziel[0],ball.z-bahn().ziel[1])<1.7)standzeit+=Math.min(45,(t-letztes)*.45);
 letztes=t;
 if(ball){
  if(t>=standzeit&&!treffer){treffer=true;if(!raum||stand.wer===platz)puls(5+Math.round(aim[1]*.09));klang('schlag');effekt(ball.x,ball.z,'schlag')}
  let rollt=true;
  while(rollt&&simZeit+schritt<=(t-standzeit)/1000){
   simZeit+=schritt;
   for(const k of gruppe)if(k&&!k.fertig){
    const {x,z,belag}=k;
    tick(bahn(),k);
    if(k.ton){klang(k.ton);effekt(k.wasser?x:k.x,k.wasser?z:k.z,k.ton)}
    else if(k.belag!==belag&&['sand','eis'].includes(k.belag))effekt(x,z,k.belag);
   }
   for(let i=0;i<gruppe.length;i++){
    const k=gruppe[i];if(!k)continue;
    for(let j=i+1;j<gruppe.length;j++)if(gruppe[j]&&ballkontakt(k,gruppe[j])){
     klang('bande');effekt(k.x,k.z,'bande');puls(9);
    }
    if(k!==ball){
     const p=stand.balls[i];p.pos=[k.x,k.z];p.h=k.y;
     if(k.loch)p.aus=p.loch=true;
    }
   }
   aufnahme();
   rollt=simZeit<24&&gruppe.some(k=>k&&!k.fertig);
  }
  if(!spar&&t>standzeit){spur.push([ball.x,ball.z,ball.y+.15]);if(spur.length>7)spur.shift()}
  if(!rollt)endeSchlag();
 }
 funken=funken.filter(p=>t-p.t<800);
 klangbild?.roll(!document.hidden&&ton&&ball&&treffer&&ball.y<.03?Math.hypot(ball.vx,ball.vz):0,ball?.belag);
 if(vorschauNeu){
  pfad=ball||dran().aus||ende()?[]:bild.vorschau(dran().pos,aim,parallel()?[]:stand.balls.filter(p=>p!==dran()&&p.zahl&&!p.aus).map(p=>p.pos));
  vorschauNeu=false;
 }
 const punkt=bild.male(spar?0:t,stand,ball,pfad,funken,spur,aim,aufzug,(t-standzeit)/1000);
 ballpunkt=punkt;
 const ring=$('zugbild');
 ring.hidden=!aufzug||!!ball||!aktiv;
 if(!ring.hidden){
  const r=$('feld').getBoundingClientRect();
  const x=punkt?r.left+r.width*(1+punkt.x)/2:r.left+r.width/2;
  const y=punkt?r.top+r.height*(1-punkt.y)/2:r.top+r.height/2;
  ring.style.left=Math.max(50,Math.min(r.right-50,x))+'px';
  ring.style.top=Math.max(54,Math.min(innerHeight-65,y))+'px';
 }
}
function puls(ms){
 if(!spar&&navigator.userActivation?.hasBeenActive)try{navigator.vibrate?.(ms)}catch{}
}
let finger=null,ballpunkt;
// Seitwärts wischen stellt die Richtung ein, Abwärtsziehen hält sie fest.
// Ein abgebrochener Zug übernimmt weder den Schlag noch eine Richtungsänderung.
function zielen(e){
 if(!finger||finger.id!==e.pointerId||!meins())return;
 const f=finger,dx=e.clientX-f.x,dy=e.clientY-f.y;
 if(!f.modus){
  if(Math.abs(dx)>6&&Math.abs(dx)>Math.abs(dy))f.modus='ziel';
  else if(dy>13)f.modus='kraft';
  else return;
 }
 if(f.modus==='ziel'){
  // Kleine Korrekturen bleiben präzise, eine lange Geste dreht bis über 180°.
  const s=dx/f.breite,w=f.alt[0]+s*(1.22+4.5*Math.abs(s));
  aim=[Math.atan2(Math.sin(w),Math.cos(w)),f.alt[1],f.alt[2]];
  anpassen();return;
 }
 aufzug=dy>13?1:0;
 if(!aufzug){aim=f.alt.slice();anpassen();return}
 const zug=Math.min(1,(dy-13)/f.laenge);
 aim=[f.alt[0],Math.max(1,Math.round(100*zug**1.28)),f.alt[2]];
 if(!f.aktiv){klang('zug');f.aktiv=true}
 const raster=Math.floor(aim[1]/25);
 if(raster>0&&raster!==f.raster&&e.pointerType==='touch')puls(raster===4?10:4);
 f.raster=raster;anpassen();
}
function abbrechen(){
 if(finger&&meins())aim=finger.alt;
 aufzug=0;finger=null;$('zugbild').hidden=true;anpassen(true);
}
const flaeche=$('feld');
flaeche.addEventListener('webglcontextrestored',()=>{parkNeu=true},true);
flaeche.onpointerdown=e=>{
 if(imPark){parkZiel(e);return}
 if(wiedergabe!==null){filmEnde();return}
 if(raum&&!raum.namen&&verbunden&&stand.wer!==platz&&!parallel()&&!ende()&&bild.zuschauen){
  const r=flaeche.getBoundingClientRect(),z=Math.max(-1,Math.min(1,2*(e.clientY-r.top)/r.height-1));
  bild.zuschauen(platz,z);raum.send({art:'rand',serie,folge,z});return;
 }
 bild.ueberspringen?.();
 if(!meins()||finger||e.button!==0)return;
 const rect=flaeche.getBoundingClientRect();
 const direkt=ballpunkt&&Math.hypot(e.clientX-rect.left-rect.width*(1+ballpunkt.x)/2,e.clientY-rect.top-rect.height*(1-ballpunkt.y)/2)<30;
 if(direkt){puls(7);klang('klick');$('los').textContent='↓ Ziehen · Loslassen'}
 tasten=false;flaeche.setPointerCapture(e.pointerId);
 finger={x:e.clientX,y:e.clientY,id:e.pointerId,alt:aim.slice(),breite:Math.min(470,flaeche.clientWidth),
  laenge:Math.max(48,Math.min(196,innerHeight*.25,innerHeight-e.clientY-30))};
};
flaeche.onpointermove=zielen;
flaeche.onpointerup=e=>{
 if(!finger||finger.id!==e.pointerId)return;
 zielen(e);
 if(finger.modus==='ziel'&&meins()){finger=null;anpassen(true);return}
 if(!aufzug||!meins())return abbrechen();
 finger=null;$('zugbild').hidden=true;aufzug=0;anpassen(true);abschlag();
};
flaeche.onpointercancel=flaeche.onlostpointercapture=e=>{if(finger?.id===e.pointerId)abbrechen()};
flaeche.oncontextmenu=e=>e.preventDefault();
function unterbrechen(){
 if(imPark){
  zwischen=null;const a=ich();a.tx=a.x;a.tz=a.z;
  if(a.lauf)ortSenden(true);
 }
 klangbild?.roll(0);
 if(finger)abbrechen();
 aufzug=0;$('zugbild').hidden=true;
}
function wach(){
 if(document.hidden)return;
 if(ton&&audio)freigeben();
 if(imPark){parkNeu=true;parkZeit=performance.now();bild.groesse?.()}
 else if(aktiv)linie();
}
addEventListener('blur',unterbrechen);
addEventListener('pagehide',unterbrechen);
addEventListener('pageshow',wach);
addEventListener('offline',()=>{if(raum)unterbrechen()});
document.addEventListener('freeze',unterbrechen);
document.addEventListener('resume',wach);
document.addEventListener('visibilitychange',()=>document.hidden?unterbrechen():wach());
function anpassen(sofort=false){
 if(!meins())return;
 linie();if(raum&&!parallel()&&(sofort||performance.now()-sendezeit>110)){sendezeit=performance.now();raum.sendFast({art:'ziel',folge,a:aim,zug:aufzug})}
}
function fein(dir){if(meins()){aim[0]+=dir*Math.PI/360;anpassen(true)}}

$('spin').onclick=()=>{if(meins()){aim[2]=aim[2]===1?-1:aim[2]+1;anpassen(true);klang('klick')}};
function abschlag(){
 if(!meins())return;
 finger=null;
 if(parallel()){protokoll[platz].push(aim.slice());rollen(aim);cupSenden();return}
 if(raum&&platz>0){wartet=true;hud();raum.send({art:'wunsch',folge,a:aim});return}
 starten(aim);
}
function starten(a){
 raum?.send({art:'los',folge,a});rollen(a);
}

addEventListener('keydown',e=>{
 if(finger||!meins()||fenster.open||$('optionen').open||e.target.matches('input,button,a'))return;
 if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown',' '].includes(e.key))return;
 e.preventDefault();freigeben();
 if(e.key===' ')abschlag();
 else if(e.key==='ArrowLeft'||e.key==='ArrowRight')fein(e.key==='ArrowLeft'?-1:1);
 else{tasten=true;aim[1]=Math.max(1,Math.min(100,aim[1]+(e.key==='ArrowUp'?1:-1)));anpassen(true)}
});
// Jeder spielt seinen eigenen Ball. Die kurze Schlagliste erlaubt nach
// Unterbrechungen eine deterministische Wiederholung ohne Positionsdaten.
let serie=0,protokoll=[[],[]],gegner=null,abgespielt=0,letzterAbgleich=0;
function parallel(){return !!raum&&!imPark&&!einzel.includes(bahnen)&&bahnen!==tour&&bahnen!==meister&&!bahn().xxl}
function cupStart(kurs){
 if(!raum||!verbunden||platz!==0||ball||stand.nr||dran().zahl||parallel())return;
 unterbrechen();start(namen,kurs);sync();
}
$('duocup').onclick=()=>cupStart(gipfel);
$('duotropen').onclick=weltwahl;
function cupSenden(){
 if(!parallel())return;
 const paket={art:'cup',serie,welt:bahn().welt,insel:bahnen===tropen,nr:stand.nr,zuege:protokoll[platz]};
 if(platz===0){
  paket.bisher=punkte.slice(0,stand.nr);
  paket.gast=protokoll[1];
 }
 raum.send(paket);
}
function gueltig(liste){return Array.isArray(liste)&&liste.length<=limit&&liste.every(passt)}
function cupEmpfang(m){
 const kurs=m.welt==null?(m.insel?tropen:gipfel):Number.isInteger(m.welt)&&welten[m.welt];
 const r=m.serie??0;
 if(kurs===meister||kurs?.[0]?.xxl||!kurs||!Number.isSafeInteger(r)||r<serie||(platz===0&&r!==serie))return;
 if(r===serie&&parallel()&&kurs!==bahnen)return;
 if(!kurs[m.nr]||!Number.isInteger(m.nr)||!gueltig(m.zuege))return;
 if(platz===1){
  if(!gueltig(m.gast)||!Array.isArray(m.bisher)||m.bisher.length!==m.nr||
    !m.bisher.every(row=>Array.isArray(row)&&row.length===2&&row.every(v=>Number.isInteger(v)&&v>=1&&v<=limit)))return;
  if(r>serie||!parallel()||m.nr>stand.nr){
   serie=r;
   if(imPark){
    parkSchliessen();$('spiel').className='aktiv';$('runde').hidden=$('bahn').hidden=false;$('kamera').hidden=!bild.kamera;
   }
   unterbrechen();bahnen=kurs;punkte=m.bisher;naechste(m.nr);
  }
  // Nach einem Neustart des Gastfensters eigene bereits gespielte Schläge nachholen.
  if(m.nr===stand.nr&&m.gast.length>protokoll[1].length&&!ball){
   for(const a of m.gast.slice(protokoll[1].length)){
    if(dran().aus)break;
    protokoll[1].push(a);
    const k=lauf(bahn(),dran().pos,...a);
    dran().zahl++;abschliessen(dran(),k);
   }
   richten();hud();cupEnde();
  }
 }
 if(!parallel()||m.nr!==stand.nr)return;
 const fremd=1-platz;
 if(m.zuege.length>protokoll[fremd].length)protokoll[fremd]=m.zuege;
}
function abschliessen(p,k){
 p.pos=[k.x,k.z];p.loch=!!k.loch;p.aus=p.loch||p.zahl>=(bahn().xxl?18:limit);
}
function cupEnde(){
 if(!ende()||punkte[stand.nr])return;
 punkte[stand.nr]=stand.balls.map(p=>p.zahl);
 const alt=stand;setTimeout(()=>{if(aktiv&&!imPark&&alt===stand)ergebnis()},900);
}
function mitspielen(t){
 const j=1-platz,p=stand.balls[j],liste=protokoll[j];
 if(!gegner&&abgespielt<liste.length&&!p.aus){
  gegner=schlag(bahn(),p.pos,...liste[abgespielt++]);
  gegner.startzeit=t;p.zahl++;hud();
 }
 if(!gegner)return;
 const k=gegner;
 while(!k.fertig&&(abgespielt<liste.length||k.t+schritt<=(t-k.startzeit)/1000))tick(bahn(),k);
 p.pos=[k.x,k.z];p.h=k.y;
 if(k.fertig){
  gegner=null;p.h=0;abschliessen(p,k);hud();cupEnde();
 }
}

// Der Gastgeber entscheidet die Reihenfolge. Nach dem Schuss gleicht der Gast seinen Stand ab.
function sync(){
 if(imPark){
  if(raum&&platz===0){raum.send({art:'park',namen,serie,folge});ortSenden(true)}
  return;
 }
 if(parallel()){cupSenden();return}
 if(raum&&platz===0&&!ball)raum.send({art:'stand',serie,lochId:einzel.indexOf(bahnen),xxl:riesen.indexOf(bahnen),meister:bahnen===meister,folge,stand,punkte,namen,aim});
}
function passt(a){return Array.isArray(a)&&a.length===3&&a.every(Number.isFinite)&&Math.abs(a[0])<100&&Number.isInteger(a[1])&&a[1]>0&&a[1]<=100&&[-1,0,1].includes(a[2])}
function uebernehmen(m){
 const kurs=Number.isInteger(m.lochId)&&einzel[m.lochId]||Number.isInteger(m.xxl)&&riesen[m.xxl]|| (m.meister===true?meister:tour);
 const r=m.serie??0;
 if(!Number.isSafeInteger(r)||r<serie||(r===serie&&(parallel()||m.folge<folge))||!m.stand||!kurs[m.stand.nr]||!Array.isArray(m.stand.balls)||m.stand.balls.length!==(raum?.namen?.length||2)||!passt(m.aim)||!Array.isArray(m.punkte)||!Array.isArray(m.namen))return;
 if(imPark){
  if(r<=serie)return;
  unterbrechen();kameraMenue(false);parkSchliessen();$('spiel').className='aktiv';$('runde').hidden=$('bahn').hidden=false;$('kamera').hidden=!bild.kamera;
 }
 const laden=r!==serie||kurs!==bahnen||!aktiv||stand.nr!==m.stand.nr,neu=m.folge!==folge||laden;
 serie=r;bahnen=kurs;namen=m.namen;folge=m.folge;stand=m.stand;punkte=m.punkte;wartet=false;ball=null;spur=[];
 if(laden){filmLoeschen();fenster.close();$('info').hidden=true;aufzug=0;bauen()}
 if(neu||stand.wer!==platz)aim=m.aim;
 linie();hud();
 if(ende()&&neu)ergebnis();
}
window.KoopStart=s=>{
 if(s.namen){
  raum=s;platz=s.platz;
  start(s.namen);anzeigen();
  const bereit=new Set([0]);
  window.TischZahl=()=>platz? (verbunden?stand.balls.length:0):bereit.size;
  function abgleich(){if(!platz)sync();else s.send({art:'holen'})}
  s.onMessage(m=>{
   if(platz&&m.art==='stand'){uebernehmen(m);return}
   if(!platz&&m.art==='holen'){bereit.add(m._von);sync();return}
   if(ende()||ball||m.folge!==folge||!passt(m.a))return;
   if(!platz&&m._von!==stand.wer)return;
   if(m.art==='ziel'&&stand.wer!==platz){
    aim=m.a;aufzug=m.zug===1?1:0;linie();
    if(!platz)s.sendFastAusser(m._von,m);
   }
   if(!platz&&m.art==='wunsch')starten(m.a);
   if(platz&&m.art==='los')rollen(m.a);
  });
  s.onStatus(st=>{verbunden=st==='connected';if(verbunden)abgleich();else unterbrechen();hud()});
  setInterval(()=>{if(verbunden&&wartet)abgleich()},3500);
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)abgleich()});
  return;
 }
 raum=s;platz=s.role==='host'?0:1;
 outfit(1-platz,1-platz);
 const partner=parent.KoopRaum?.partner||'Gast';
 start(platz?[partner,name]:[name,partner]);
 anzeigen();
 s.onMessage(m=>{
  if(!m||!aktiv)return;
  if(m.art==='rand'&&!imPark&&m.serie===serie&&m.folge===folge&&stand.wer===platz&&!parallel()&&Number.isFinite(m.z)&&Math.abs(m.z)<=1){
   bild.zuschauen?.(1-platz,m.z);return;
  }
  if(m.art==='trikot'){outfit(1-platz,m.wahl,m.set);if(!imPark&&!finger)hud();return}
  if(m.art==='holen'&&platz===0){anziehen();sync();return}
  if(m.art==='park'&&platz===1&&Number.isSafeInteger(m.serie)&&m.serie>serie&&Number.isSafeInteger(m.folge)&&Array.isArray(m.namen)&&m.namen.length===2){
   serie=m.serie;folge=m.folge;namen=m.namen;parkAnzeigen();return;
  }
  if(imPark&&m.art==='weg'&&m.serie===serie&&[m.x,m.z,m.winkel].every(Number.isFinite)&&Math.abs(m.x)<=65&&Math.abs(m.z)<=19){
   if(Number.isSafeInteger(m.nr)){
    if(m.nr<=empfangNr)return;
    empfangNr=m.nr;
   }
   const gast=orte[1-platz];
   if(gast.cart!==!!m.cart||gast.winkel!==m.winkel)parkNeu=true;
   Object.assign(orte[1-platz],{tx:m.x,tz:m.z,cart:!!m.cart,winkel:m.winkel});return;
  }
  if(imPark&&platz===0&&m.art==='wunschBahn'&&m.serie===serie&&Number.isInteger(m.i)&&einzel[m.i]){
   vorschlag=m.i;parkText();return;
  }
  if(m.art==='cup'&&(!imPark||platz===1&&m.serie>serie)){cupEmpfang(m);return}
  if(m.art==='stand'&&platz===1){uebernehmen(m);return}
  if(imPark||parallel())return;
  if(ende()||ball||m.folge!==folge||!passt(m.a))return;
  if(m.art==='ziel'&&stand.wer!==platz){aim=m.a;aufzug=m.zug===1?1:0;linie()}
  if(m.art==='wunsch'&&platz===0&&stand.wer===1)starten(m.a);
  if(m.art==='los'&&platz===1)rollen(m.a);
 });
 anziehen();
 if(platz===0)try{
  const [zeit,index]=JSON.parse(sessionStorage.getItem('alpengolf.ziel')||'[]');sessionStorage.removeItem('alpengolf.ziel');
  if(zeit>0&&Date.now()-zeit<600000&&Number.isInteger(index)){
   if(index===-1)parkOeffnen();else if(reisen[index])cupStart(reisen[index]);
  }
 }catch{}
 function auffrischen(){
  anziehen();
  if(parallel())cupSenden();
  else if(platz===0)sync();
  else{
   s.send({art:'holen'});
   if(imPark){
    ortSenden(true);
    if(wunsch>=0)s.send({art:'wunschBahn',serie,i:wunsch});
   }
  }
 }
 // Auch bei verlorener Bestätigung den autoritativen Stand nachfordern.
 setInterval(()=>{if(verbunden&&wartet)auffrischen()},3500);
 s.onStatus(st=>{if(st!=='connected')unterbrechen();verbunden=st==='connected';if(imPark)parkText();else hud();if(verbunden)auffrischen()});
 const abgleichen=()=>{if(aktiv&&verbunden&&!document.hidden)auffrischen()};
 // Android meldet den App-Wechsel am äußeren WebView-Fenster.
 const events=new AbortController(),optionen={signal:events.signal};
 const rahmen=window.parent;
 function zurueckImSpiel(){wach();abgleichen()}
 try{
  rahmen.addEventListener('abanPause',unterbrechen,optionen);
  rahmen.addEventListener('abanRueckkehr',zurueckImSpiel,optionen);
 }catch{}
 addEventListener('pagehide',e=>{if(!e.persisted)events.abort()});
 document.addEventListener('resume',abgleichen);
 document.addEventListener('visibilitychange',abgleichen);
 addEventListener('online',abgleichen);
 addEventListener('pageshow',abgleichen);
};
// Im Online-Raum baut erst KoopStart die Bahn. Vorher weder zeichnen noch den Raum verlassen.
function anzeigen(){
 addEventListener('resize',()=>{if(imPark){bild.groesse?.();parkNeu=true}else bauen()});
 requestAnimationFrame(bildzeit);
}
if(!team){zurueck();anzeigen()}

}
