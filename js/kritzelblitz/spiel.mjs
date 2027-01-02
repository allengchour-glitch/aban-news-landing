import {spielMusik} from '../spiel-musik.mjs?v=3839fb57698e';
import {bilder,woerter} from './bilder.mjs?v=1';
const $=id=>document.getElementById(id),blatt=document.querySelector('canvas'),stift=blatt.getContext('2d');
// Die ersten sieben Nummern bleiben für frühere App-Versionen reserviert.
const palette=[
 ['Tinte','#21203e'],['Rot','#e53758'],['Orange','#ff962a'],['Grün','#159969'],['Blau','#1a84ed'],['Violett','#8944cf'],['Radierer','#fffcf2'],
 ['Rosa','#ffacc7',1],['Pfirsich','#ffc594',2],['Vanille','#ffec99',2],['Mint','#93edbd',3],['Himmelblau','#94deff',4],['Flieder','#d4b0ff',5],
 ['Pink','#fc3898',1],['Koralle','#ff634d',1],['Gelb','#ffd51e',2],['Limette','#95cd26',3],['Türkis','#02c5bc',3],['Magenta','#c123ab',5],
 ['Weinrot','#922044',1],['Rost','#bd4f1a',2],['Ocker','#c18912',2],['Tannengrün','#075136',3],['Marineblau','#16377e',4],['Pflaume','#572471',5],
 ['Weiß','#ffffff',0],['Silber','#bdc4d1',0],['Grau','#67728a',0],['Sand','#e5b37d',2],['Braun','#915130',0],['Schokolade','#512d21',0]
];
const farben=palette.map(f=>f[1]);
const mischen=liste=>{
 const a=[...liste];
 for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}
 return a;
};
function taste(el,text,aktion){
 const b=document.createElement('button');b.textContent=text;b.onclick=aktion;el.append(b);return b;
}
function profil(){
 try{
  const p=JSON.parse(localStorage.getItem('abanProfile'));
  return p?.aktiv||'gast';
 }catch{return 'gast'}
}
const schluessel='kritzelblitz.'+profil()+'.';
function rekord(art,wert=0){
 try{
  const alt=Number(localStorage.getItem(schluessel+art))||0;
  if(wert>alt)localStorage.setItem(schluessel+art,String(wert));
  return Math.max(alt,wert);
 }catch{return wert}
}
$('rekord').textContent=['Solo','Team'].filter(k=>rekord(k)).map(k=>k+' · '+rekord(k)+' P.').join('   /   ');
let partner='Dein Gegenüber';
let ton=true,audio;
function klang(hz=590){
 if(!ton||!window.AudioContext)return;
 audio??=new AudioContext();
 if(audio.state==='suspended')audio.resume().catch(()=>{});
 const o=audio.createOscillator(),g=audio.createGain(),t=audio.currentTime;
 o.frequency.value=hz;o.frequency.exponentialRampToValueAtTime(hz*1.38,t+.1);
 g.gain.setValueAtTime(.055,t);g.gain.exponentialRampToValueAtTime(.0001,t+.22);
 o.connect(g).connect(audio.destination);o.start();o.stop(t+.23);
}
$('ton').onclick=()=>{ton=!ton;$('ton').setAttribute('aria-pressed',ton);$('ton').textContent=ton?'Ton an':'Ton aus';klang()};
let kanal,platz=0,online=false,weg=false,abwesend=false,letztes=0,letzterTakt=0;
let serie=0,nr=-1,phase='',punkte=0,plus=0,wort='',rest=0,maske='',tipp='',liste=[],auswahl=[],benutzt=[];
let finger=null,farbe=0,dick=9,anzahl=0,neu=false,version=0,letzterStand=0;
const male=()=>!kanal||nr%2===platz;
const frei=()=>online&&!weg&&!abwesend;
const send=(art,daten={})=>{if(online)kanal.send({art,nr,palette:farben.length,...daten})};
const text=s=>s.toLowerCase().replace(/ä/g,'ae').replace(/ü/g,'ue').replace(/ö/g,'oe').replace(/ß/g,'ss').replace(/[^a-z0-9]/g,'');
const regeln={
 normal:{name:'Klassisch',bonus:0,info:'Zeichne ohne Buchstaben.'},
 blind:{name:'Geistertinte',bonus:100,info:'Deine Linien verschwinden nur für dich.'},
 blitz:{name:'Ohne Tipps',bonus:150,info:'Keine Buchstabenhilfe.'}
};
let modus='normal',schnell=false,gesendet=0,laengeAlt=0;
const sekunden=()=>60;
const MAX=12000;
let verlauf=[],zurueck=[];
function werkzeug(){
 $('undo').disabled=!verlauf.length;
 $('leer').disabled=!liste.length;
 $('redo').disabled=!zurueck.length;
}
function regel(){
 const wahl=phase==='wahl' && male(),aktiv=phase==='spiel';
 $('regel').hidden=!kanal||(!wahl&&modus==='normal')||phase==='ende';
 $('modus').hidden=!wahl;
 $('modus').value=modus;
 $('regeltext').hidden=wahl;
 $('regeltext').textContent=regeln[modus].name+(regeln[modus].bonus?' · +'+regeln[modus].bonus+' P.':'');
 werkzeug();
 blatt.classList.toggle('blind',aktiv && male() && modus==='blind' && finger===null);
}
$('modus').onchange=()=>{
 if(!male()||phase!=='wahl')return;
 modus=$('modus').value;rest=sekunden()*1000;sicht();stand();
};
function zeigeZeit(){
 const zeit=Math.ceil(rest/1000)+' s';
 if($('zeit').textContent!==zeit){
  $('zeit').textContent=zeit;
  $('zeit').classList.toggle('knapp',rest<=10000);
 }
 $('balken').style.transform='scaleX('+rest/(sekunden()*1000)+')';
 $('balken').style.background=rest<=10000?'#ff787c':'#56ebcf';
}
function sicht(){
 regel();
 $('start').hidden=true;$('spiel').hidden=false;
 $('runde').textContent='Runde '+(nr%6+1)+'/6';$('stand').textContent=punkte+' P.';
 $('pause').hidden=!kanal||frei();
 $('pause').textContent=abwesend?'Dein Gegenüber ist kurz weg. Die Uhr pausiert.':'Verbindung wird aufgebaut …';
 const ende=phase==='ende',wahl=phase==='wahl',zeichne=male()&&!!kanal;
 $('zeit').hidden=ende||wahl;$('wahl').hidden=!wahl||!zeichne;
 $('antworten').hidden=phase!=='solo';$('werkzeuge').hidden=!zeichne||phase!=='spiel';
 if($('werkzeuge').hidden&&$('palette').open)$('palette').close();
 $('raten').hidden=zeichne||phase!=='spiel';
 $('weiter').hidden=!ende;
 $('weiter').textContent=nr%6===5?'Noch eine Partie':'Weiter';
 $('auftrag').classList.toggle('lang',maske.length>18&&!zeichne&&!ende);
 $('auftrag').textContent=ende?wort:wahl?(zeichne?'Was malst du?':'Gleich geht’s los …'):phase==='solo'?'Was wird das?':zeichne?wort:maske;
 $('meldung').textContent=ende?(plus?(serie>1?serie+' in Folge!':'Erkannt!')+'  +'+plus+' Punkte':'Zeit vorbei oder daneben!')+(nr%6===5?'  ·  Gesamt '+punkte+' Punkte':''):
 wahl?zeichne?regeln[modus].info:partner+' wählt einen Begriff.':phase==='solo'?'Tippe auf die richtige Lösung.':zeichne?(tipp?partner+' tippt „'+tipp+'“':regeln[modus].info):(tipp?'„'+tipp+'“ passt noch nicht.':partner+' zeichnet. Was ist es?');
 if(ende&&nr%6===5){
  const best=rekord(kanal?'Team':'Solo',punkte);
  $('meldung').textContent=(kanal?'Team':'Solo')+' · '+punkte+' Punkte · Rekord '+best;
 }
 zeigeZeit();
}
// Je zwei Mittelpunkte über den gemessenen Fingerpunkt verbinden.
function strich(s,von=2){
 const radieren=s[0]===6;
 stift.globalCompositeOperation=radieren?'destination-out':'source-over';
 stift.strokeStyle=farben[s[0]];stift.lineWidth=s[1];stift.lineJoin=stift.lineCap='round';
 stift.beginPath();
 if(von===2){
  stift.moveTo(s[2],s[3]);stift.lineTo(s[2]+.01,s[3]);
  von=4;
 }else if(von===4)stift.moveTo(s[2],s[3]);
 else stift.moveTo((s[von-4]+s[von-2])/2,(s[von-3]+s[von-1])/2);
 for(let j=von;j<s.length;j+=2){
  const x=s[j-2],y=s[j-1];
  stift.quadraticCurveTo(x,y,(x+s[j])/2,(y+s[j+1])/2);
 }
 stift.stroke();
 stift.globalCompositeOperation='source-over';
}
function zeichnen(){
 stift.clearRect(0,0,900,675);
 if(modus==='blind'&&male()&&phase==='spiel')return;
 for(const s of liste)strich(s);
}
const farbwahl=$('palette');
function waehle(i){
 farbe=i;
 for(const b of document.querySelectorAll('[data-farbe]'))b.setAttribute('aria-pressed',Number(b.dataset.farbe)===i);
 mehr.setAttribute('aria-label','Mehr Farben · '+palette[i][0]);
 mehr.style.setProperty('--auswahl',farben[i]);
 mehr.classList.toggle('extra',i>6);
 if(farbwahl.open)farbwahl.close();
}
function farbknopf(el,i){
 const b=taste(el,'',()=>waehle(i));
 b.dataset.farbe=i;b.style.background=farben[i];
 b.title=palette[i][0];b.setAttribute('aria-label',b.title);
 if(i===6)b.innerHTML='<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#211c42" stroke-width="2" aria-hidden="true"><path d="M3 14 14 3l7 7-10 10H8zM8 9l7 7M9 20h13"/></svg>';
}
for(let i=0;i<6;i++)farbknopf($('farben'),i);
const mehr=taste($('farben'),'+',()=>{
 if(finger!==null)return;
 farbwahl.showModal();
 (farbwahl.querySelector('[aria-pressed=true]')||$('toene').firstElementChild).focus();
});
mehr.id='mehrfarben';mehr.setAttribute('aria-haspopup','dialog');
farbknopf($('farben'),6);
for(const i of [7,8,9,10,11,12,13,14,15,16,17,18,1,2,21,3,4,5,19,20,28,22,23,24,25,26,27,30,29,0])farbknopf($('toene'),i);
$('schliessen').onclick=()=>farbwahl.close();
farbwahl.onclick=e=>{if(e.target===farbwahl)farbwahl.close()};
waehle(0);
$('dicke').onclick=()=>{dick=dick===9?24:9;$('dicke').textContent=dick===9?'Dünn':'Dick'};
function korrektur(aktion){
 if(!male()||phase!=='spiel'||finger!==null)return;
 if(aktion==='leer'){
  if(!liste.length)return;
  verlauf.push({blatt:liste});
  liste=[];zurueck=[];
 }else if(aktion==='undo'){
  const schritt=verlauf.pop();
  if(!schritt)return;
  if(schritt.blatt)liste=schritt.blatt;
  else liste.pop();
  zurueck.push(schritt);
 }else{
  const schritt=zurueck.pop();
  if(!schritt)return;
  if(schritt.blatt)liste=[];
  else liste.push(schritt.linie);
  verlauf.push(schritt);
 }
 anzahl=liste.reduce((n,s)=>n+s.length/2-1,0);
 zeichnen();werkzeug();stand();
}
for(const id of ['undo','redo','leer'])$(id).onclick=()=>korrektur(id);
let rect;
function punkt(e,ende=false){
 const s=liste.at(-1);
 const x=Math.round(900*Math.min(1,Math.max(0,(e.clientX-rect.left)/rect.width)));
 const y=Math.round(675*Math.min(1,Math.max(0,(e.clientY-rect.top)/rect.height)));
 if(s.length>2&&(!ende||s.length===4)&&Math.hypot(x-s.at(-2),y-s.at(-1))<2)return;
 if(anzahl>=MAX){$('meldung').textContent='Blatt voll. Nimm eine Linie zurück.';return}
 const von=s.length;
 s.push(x,y);anzahl++;
 // Den Endpunkt wiederholen, damit die Kurve bis zur Fingerspitze reicht.
 if(ende&&anzahl<MAX){s.push(x,y);anzahl++}
 strich(s,von);neu=true;
}
blatt.onpointerdown=e=>{
 if(!frei()||!male()||phase!=='spiel'||finger!==null||e.button!==0||anzahl>=MAX)return;
 rect=blatt.getBoundingClientRect();
 finger=e.pointerId;blatt.setPointerCapture(finger);
 zurueck=[];liste.push([farbe,farbe===6?48:dick]);
 verlauf.push({linie:liste.at(-1)});punkt(e);regel();
};
blatt.onpointermove=e=>{
 if(e.pointerId!==finger)return;
 const gruppe=e.getCoalescedEvents?.();
 if(gruppe?.length)for(const p of gruppe)punkt(p);
 else punkt(e);
};
function abheben(e){
 if(e.pointerId!==finger)return;
 if(e.type==='pointerup')punkt(e,true);
 finger=null;
 if(modus==='blind')stift.clearRect(0,0,900,675);
 regel();
}
blatt.onpointerup=blatt.onpointercancel=blatt.onlostpointercapture=abheben;
function leeren(){
 finger=null;liste=[];verlauf=[];zurueck=[];gesendet=laengeAlt=anzahl=0;tipp='';plus=0;wort='';maske='';version=0;neu=false;
 $('raten').reset();$('wahl').replaceChildren();zeichnen();
}
function beginn(r){
 nr=r;
 modus='normal';
 leeren();if(nr%6===0){punkte=0;serie=0;benutzt=[]}
 rest=sekunden()*1000;phase='wahl';
 if(!kanal)return solo();
 if(male()){
  auswahl=mischen(woerter.filter(w=>!benutzt.includes(w))).slice(0,3);
  for(const w of auswahl)taste($('wahl'),w,()=>{
   if(phase!=='wahl')return;
   wort=w;phase='spiel';hinweis();letztes=performance.now();sicht();stand();klang();
  });
  stand();
 }
 sicht();
}
function hinweis(){
 const a=[...wort].map((c,i)=>c==='-'?'-':modus!=='blitz'&&(rest<30000&&i===0||rest<12000&&i===wort.length-1)?c:'_').join(' ');
 if(maske!==a){maske=a;neu=true;if(!male())$('auftrag').textContent=a}
}
function ende(richtig){
 if(!['solo','spiel'].includes(phase))return;
 serie=richtig?serie+1:0;
 finger=null;phase='ende';plus=richtig?Math.min(serie-1,4)*10+50+Math.ceil(rest/1000*(kanal?45:12)/sekunden())*5+regeln[modus].bonus:0;punkte+=plus;if(richtig)globalThis.Sternpass?.punkt();
 benutzt.push(wort);if(!kanal)vorlage(1);else zeichnen();sicht();stand();klang(richtig?740:170);
 if(richtig)setTimeout(()=>klang(940),105);
}
$('weiter').onclick=()=>{
 if(phase!=='ende')return;
 if(!kanal||!male())beginn(nr+1);
 else send('weiter');
};
$('raten').onsubmit=e=>{
 e.preventDefault();const wert=e.target.elements[0].value.trim();
 if(!male()&&phase==='spiel'&&wert){send('tipp',{wert});e.target.reset();klang(360)}
};
let pfade=[],laenge=0;
function solo(){
 phase='solo';const namen=Object.keys(bilder);
 wort=mischen(namen.filter(w=>!benutzt.includes(w)))[0];
 laenge=0;pfade=bilder[wort].split('M').slice(1).map(s=>{
  const p=document.createElementNS('http://www.w3.org/2000/svg','path');p.setAttribute('d','M'+s);
  const l=p.getTotalLength();laenge+=l;return [new Path2D('M'+s),l];
 });
 $('antworten').replaceChildren();
 for(const w of mischen([wort,...mischen(namen.filter(n=>n!==wort)).slice(0,3)]))taste($('antworten'),w,()=>ende(w===wort));
 letztes=performance.now();sicht();vorlage(0);
}
function vorlage(f){
 stift.clearRect(0,0,900,675);stift.save();stift.scale(7.5,7.5);stift.lineWidth=3;stift.lineCap=stift.lineJoin='round';
 let u=laenge*f;
 for(const [i,[p,l]] of pfade.entries()){
  if(u<=0)break;stift.strokeStyle=farben[[0,4,1,3,5][i%5]];
  stift.setLineDash([Math.min(u,l),laenge+1]);stift.stroke(p);u-=l;
 }
 stift.restore();
}
$('solo').onclick=()=>{klang();beginn(0)};

// Der Zeichner führt die Runde. Erst bei der Auflösung geht das Wort über den Kanal.
function stand(teil=false){
 if(!online||!male()||nr<0)return;
 const daten={linien:true,modus,phase,punkte,plus,rest,maske,tipp,version:++version,wort:phase==='ende'?wort:''};
 if(teil&&schnell&&phase==='spiel'){
  const anhang=gesendet?liste[gesendet-1].slice(laengeAlt):[];
  send('linie',{...daten,ab:gesendet,offset:laengeAlt,anhang,liste:sendenListe(liste.slice(gesendet))});
 }else send('bild',{...daten,liste:sendenListe(liste)});
 gesendet=liste.length;laengeAlt=liste.at(-1)?.length||0;
 letzterStand=performance.now();neu=false;
}
let letzteBitte=-Infinity;
function nachladen(){
 if(performance.now()-letzteBitte<350)return;
 letzteBitte=performance.now();send('abgleich');
}
let partnerFarben=7;
function sendenListe(striche){
 if(partnerFarben>=farben.length)return striche;
 return striche.map(s=>s[0]<7?s:[palette[s[0]][2],...s.slice(1)]);
}
function empfang(m){
 if(!m||!Number.isSafeInteger(m.nr))return;
 if(m.palette===farben.length)partnerFarben=farben.length;
 else if(m.art==='da')partnerFarben=7;
 if(m.art==='da'){
  schnell=m.linien===true;
  abwesend=!!m.weg;sicht();if(!abwesend&&male())stand();return;
 }
 if(m.art==='bereit'){schnell=true;return}
 if(m.art==='abgleich'&&m.nr===nr&&male()){stand();return}
 if(m.art==='weiter'&&m.nr===nr&&phase==='ende'&&!male()){beginn(nr+1);return}
 if(m.art==='tipp'&&m.nr===nr&&phase==='spiel'&&male()&&typeof m.wert==='string'){
  tipp=m.wert.slice(0,32);if(text(tipp)===text(wort))ende(true);else{sicht();stand()}return;
 }
 const teil=m.art==='linie';
 if((!teil&&m.art!=='bild')||m.nr%2===platz||m.nr<nr||m.nr>nr+1||!['wahl','spiel','ende'].includes(m.phase))return;
 if(m.nr===nr&&m.version<=version)return;
 if(![m.version,m.rest,m.punkte,m.plus].every(Number.isFinite)||![m.tipp,m.maske,m.wort].every(s=>typeof s==='string'&&s.length<=64))return;
 if(!Array.isArray(m.liste)||m.liste.length>MAX||!Object.hasOwn(regeln,m.modus??'normal')&&m.modus!=='drei')return;
 let summe=0;
 if(teil){
  if(m.nr!==nr||phase!=='spiel'||m.phase!=='spiel'||m.version!==version+1||m.ab!==liste.length||m.offset!==(liste.at(-1)?.length||0)){nachladen();return}
  if(!Array.isArray(m.anhang)||m.anhang.length%2||(!m.ab&&m.anhang.length)||m.anhang.length>MAX*2||!m.anhang.every(Number.isFinite))return;
  summe=anzahl+m.anhang.length/2;
 }
 for(const s of m.liste){
  if(!Array.isArray(s)||s.length<4||s.length%2||(summe+=s.length/2-1)>MAX||!s.every(Number.isFinite)||!farben[s[0]]||![9,24,48].includes(s[1]))return;
 }
 if(summe>MAX)return;
 if(m.linien&&!schnell){schnell=true;send('bereit')}
 if(m.nr!==nr){nr=m.nr;leeren();if(nr%6===0)benutzt=[]}
 modus=m.modus==='drei'?'normal':m.modus??'normal';
 if(teil){
  if(m.anhang.length){
   const s=liste.at(-1);s.push(...m.anhang);strich(s,m.offset);
  }
  for(const s of m.liste){liste.push(s);strich(s)}
  anzahl=summe;version=m.version;rest=m.rest;
  if(maske!==m.maske){maske=m.maske;$('auftrag').textContent=maske}
  return;
 }
 anzahl=summe;
 const wechsel=phase!==m.phase;
 version=m.version;phase=m.phase;punkte=m.punkte;plus=m.plus;rest=m.rest;tipp=m.tipp;maske=m.maske;wort=m.wort;liste=m.liste;
 if(wechsel&&phase==='ende'){serie=plus?(nr%6?serie+1:1):0;if(plus>0)globalThis.Sternpass?.punkt();benutzt.push(wort);document.activeElement.blur();klang(plus?740:170)}
 zeichnen();sicht();
}
function melden(){
 weg=document.hidden;finger=null;
 if(male() && modus==='blind' && phase==='spiel')stift.clearRect(0,0,900,675);
 letztes=performance.now();
 if(kanal){send('da',{weg,linien:true});if(!weg&&male())stand();sicht()}
}
window.KoopStart=s=>{
 document.body.classList.add('team');
 partner=String(parent.KoopRaum?.partner||'Dein Gegenüber').slice(0,20);
 kanal=s;platz=s.role==='host'?0:1;
 s.onMessage(empfang);
 s.onStatus(status=>{
  online=status==='connected';abwesend=false;melden();
 });
 online=s.status==='connected';beginn(0);melden();
};
document.addEventListener('visibilitychange',melden);
addEventListener('pageshow',melden);addEventListener('online',melden);
addEventListener('pagehide',()=>{weg=true;send('da',{weg:true})});
if(parent!==window&&new URLSearchParams(location.search).get('duo')==='1'){
 regel();
 $('start').hidden=true;$('pause').hidden=false;
}
function takt(t){
 requestAnimationFrame(takt);
 const dt=Math.max(0,t-letztes);letztes=t;
 if(weg||document.hidden||kanal&&!frei())return;
 if(phase==='solo'||phase==='spiel'){
  rest=Math.max(0,rest-dt);zeigeZeit();
  if(phase==='solo')vorlage(Math.min(1,(60000-rest)/12000));
  else if(male())hinweis();
  if(!rest&&male())ende(false);
 }
 if(online&&male()&&t-letzterStand>(neu?(schnell?30:90):phase==='spiel'?1800:7000))stand(true);
}
requestAnimationFrame(takt);

spielMusik('/audio/arcade/aban-03.mp3', () => ton && !$('spiel').hidden);
