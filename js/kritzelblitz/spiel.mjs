import {bilder,woerter} from './bilder.mjs?v=1';
const $=id=>document.getElementById(id),blatt=document.querySelector('canvas'),stift=blatt.getContext('2d');
const farben=['#21203e','#e53758','#ff962a','#159969','#1a84ed','#8944cf','#fffcf2'];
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
const send=(art,daten={})=>{if(online)kanal.send({art,nr,...daten})};
const text=s=>s.toLowerCase().replace(/ä/g,'ae').replace(/ü/g,'ue').replace(/ö/g,'oe').replace(/ß/g,'ss').replace(/[^a-z0-9]/g,'');
const regeln={
 normal:{name:'Klassisch',bonus:0,info:'Zeichne ohne Buchstaben.'},
 drei:{name:'Drei Striche',bonus:75,info:'Nur dreimal ansetzen. Jeder Strich zählt.'},
 blind:{name:'Geistertinte',bonus:100,info:'Beim Abheben verschwindet der Strich nur für dich.'},
 blitz:{name:'Blitz',bonus:150,info:'15 Sekunden. Keine Buchstabentipps.'}
};
let modus='normal',striche=0;
const sekunden=()=>kanal?(modus==='blitz'?15:45):12-nr%6;
function regel(){
 const wahl=phase==='wahl' && male(),drei=modus==='drei',aktiv=phase==='spiel';
 $('regel').hidden=!kanal;
 $('modus').hidden=!wahl;
 $('modus').value=modus;
 $('regeltext').hidden=wahl;
 $('regeltext').textContent=regeln[modus].name+(drei && aktiv?' · '+(3-striche)+' übrig':regeln[modus].bonus && phase!=='ende'?' · +'+regeln[modus].bonus+' P. möglich':'');
 $('undo').disabled=$('leer').disabled=drei;
 $('farben').lastElementChild.hidden=drei;
 if(drei && farbe===6)waehle(0);
 blatt.classList.toggle('blind',aktiv && male() && modus==='blind' && finger===null);
}
$('modus').onchange=()=>{
 if(!male()||phase!=='wahl')return;
 modus=$('modus').value;rest=sekunden()*1000;sicht();stand();
};
function zeigeZeit(){
 $('zeit').textContent=Math.ceil(rest/1000)+' s';
 $('balken').style.transform='scaleX('+rest/(sekunden()*1000)+')';
 $('balken').style.background=rest<5000?'#ff787c':'#56ebcf';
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
function strich(s,von=2){
 stift.strokeStyle=farben[s[0]];stift.lineWidth=s[1];stift.lineJoin=stift.lineCap='round';
 stift.beginPath();stift.moveTo(s[von],s[von+1]);stift.lineTo(s[von]+.01,s[von+1]);
 for(let j=von+2;j<s.length;j+=2)stift.lineTo(s[j],s[j+1]);
 stift.stroke();
}
function zeichnen(){
 stift.clearRect(0,0,900,675);
 if(modus==='blind'&&male()&&phase==='spiel')return;
 for(const s of liste)strich(s);
}
function waehle(i){
 farbe=i;[...$('farben').children].forEach((b,j)=>b.setAttribute('aria-pressed',j===i));
}
farben.forEach((f,i)=>{
 const b=taste($('farben'),'',()=>waehle(i));b.style.background=f;
 b.setAttribute('aria-label',['Tinte','Rot','Orange','Grün','Blau','Violett','Radierer'][i]);
});
waehle(0);
$('dicke').onclick=()=>{dick=dick===9?24:9;$('dicke').textContent=dick===9?'Dünn':'Dick'};
function korrektur(alles){
 if(!male()||phase!=='spiel'||modus==='drei')return;
 finger=null;if(alles)liste=[];else liste.pop();
 anzahl=liste.reduce((n,s)=>n+s.length/2-1,0);zeichnen();neu=true;
}
$('undo').onclick=()=>korrektur(false);$('leer').onclick=()=>korrektur(true);
function punkt(e){
 if(e.pointerId!==finger)return;
 const r=blatt.getBoundingClientRect(),s=liste.at(-1);
 const x=Math.round(900*Math.min(1,Math.max(0,(e.clientX-r.left)/r.width)));
 const y=Math.round(675*Math.min(1,Math.max(0,(e.clientY-r.top)/r.height)));
 if(s.length>2&&Math.hypot(x-s.at(-2),y-s.at(-1))<4)return;
 if(anzahl>=1600)return;
 const von=Math.max(2,s.length-2);s.push(x,y);anzahl++;strich(s,von);neu=true;
 if(anzahl===1600)$('meldung').textContent='Blatt voll. Nimm einen Strich zurück.';
}
blatt.onpointerdown=e=>{
 if(!frei()||!male()||phase!=='spiel'||finger!==null||e.button!==0||anzahl>=1600)return;
 if(modus==='drei' && striche>=3){$('meldung').textContent='Alle drei Striche verbraucht. Jetzt wird geraten!';return}
 if(modus==='drei')striche++;
 finger=e.pointerId;regel();blatt.setPointerCapture(finger);liste.push([farbe,farbe===6?48:dick]);punkt(e);
};
blatt.onpointermove=punkt;
function abheben(e){
 if(e.pointerId!==finger)return;
 finger=null;
 if(modus==='blind')stift.clearRect(0,0,900,675);
 regel();
}
blatt.onpointerup=e=>{punkt(e);abheben(e)};
blatt.onpointercancel=blatt.onlostpointercapture=abheben;
function leeren(){
 finger=null;liste=[];anzahl=0;tipp='';plus=0;wort='';maske='';version=0;neu=false;
 $('raten').reset();$('wahl').replaceChildren();zeichnen();
}
function beginn(r){
 nr=r;striche=0;
 modus=kanal?['normal','normal','drei','drei','blind','blitz'][nr%6]:'normal';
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
 const a=[...wort].map((c,i)=>c==='-'?'-':modus!=='blitz'&&(rest<20000&&i===0||rest<9000&&i===wort.length-1)?c:'_').join(' ');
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
function stand(){
 if(!online||!male()||nr<0)return;
 send('bild',{modus,striche,phase,punkte,plus,rest,maske,tipp,liste,version:++version,wort:phase==='ende'?wort:''});
 letzterStand=performance.now();neu=false;
}
function empfang(m){
 if(!m||!Number.isSafeInteger(m.nr))return;
 if(m.art==='da'){
  abwesend=!!m.weg;sicht();if(!abwesend&&male())stand();return;
 }
 if(m.art==='weiter'&&m.nr===nr&&phase==='ende'&&!male()){beginn(nr+1);return}
 if(m.art==='tipp'&&m.nr===nr&&phase==='spiel'&&male()&&typeof m.wert==='string'){
  tipp=m.wert.slice(0,32);if(text(tipp)===text(wort))ende(true);else{sicht();stand()}return;
 }
 if(m.art!=='bild'||m.nr%2===platz||m.nr<nr||m.nr>nr+1||!['wahl','spiel','ende'].includes(m.phase))return;
 if(m.nr===nr&&m.version<=version)return;
 if(![m.version,m.rest,m.punkte,m.plus].every(Number.isFinite)||![m.tipp,m.maske,m.wort].every(s=>typeof s==='string'&&s.length<=64))return;
 if(!Array.isArray(m.liste)||m.liste.length>1600)return;
 let summe=0;
 for(const s of m.liste){
  if(!Array.isArray(s)||s.length<4||s.length%2||(summe+=s.length)>6400||!s.every(Number.isFinite)||!farben[s[0]]||![9,24,48].includes(s[1]))return;
 }
 if(!Object.hasOwn(regeln,m.modus??'normal') || !Number.isInteger(m.striche??0) || m.striche<0 || m.striche>3)return;
 if(m.nr!==nr){nr=m.nr;leeren();if(nr%6===0)benutzt=[]}
 modus=m.modus??'normal';striche=m.striche??0;
 const wechsel=phase!==m.phase;
 version=m.version;phase=m.phase;punkte=m.punkte;plus=m.plus;rest=m.rest;tipp=m.tipp;maske=m.maske;wort=m.wort;liste=m.liste;
 if(wechsel&&phase==='ende'){serie=plus?(nr%6?serie+1:1):0;if(plus>0)globalThis.Sternpass?.punkt();benutzt.push(wort);document.activeElement.blur();klang(plus?740:170)}
 zeichnen();sicht();
}
function melden(){
 weg=document.hidden;finger=null;
 if(male() && modus==='blind' && phase==='spiel')stift.clearRect(0,0,900,675);
 letztes=performance.now();
 if(kanal){send('da',{weg});if(!weg&&male())stand();sicht()}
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
  if(phase==='solo')vorlage(Math.min(1,(1-rest/(sekunden()*1000))/.8));
  else if(male())hinweis();
  if(!rest&&male())ende(false);
 }
 if(online&&male()&&t-letzterStand>(neu?90:phase==='spiel'?1800:7000))stand();
}
requestAnimationFrame(takt);
