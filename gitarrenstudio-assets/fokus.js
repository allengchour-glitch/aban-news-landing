/* Der Unterricht besitzt jeweils genau eine Audiouhr und eine aktive Runde.
   Unterbrechen verwirft auch verspätete Erlaubnisse, Messungen und Antworten. */
window.FokusUnterricht=(()=>{
'use strict';
const el=id=>document.getElementById('f'+id),root=document.getElementById('fokus');
const Z=FokusZupfen;
const P=FokusPlan, schluessel='aban.daniel.einzel.v1';
const speicher=window.Schueler?.key(schluessel)||schluessel;
const fenster=el('Blatt'),eingabe=el('Wunsch');
const ausschnitt=FokusAusschnitt.create({blatt,wahl,kurz:k=>spielweiseStart(k,false,'kompakt'),meister,datei,fenster,zurueck:document.getElementById('fsZurueck')});
const zahl=(x,min,max)=>Number.isInteger(x)&&x>=min&&x<=max;
const text=(id,v)=>el(id).textContent=v;
const meldung=(id,v='')=>{text(id,v);el(id).hidden=!v};
const tempo=x=>Math.max(40,Math.min(156,x));
const abbruch=Symbol('Stundenwechsel');
const hinweis=t=>meldung('Hinweis',t);
const noten={D:'↓',U:'↑',K:'K',N:'N',T:'T',g:'t',p:'p',i:'i',m:'m',a:'a','.':'·'};
const technik={
 einmal:'Einmal abwärts. Lass den Akkord vier Schläge klingen.',
 folk:'Ab, ab und auf. Dann noch einmal. Der erste und der dritte Abschlag klingen länger.',
 backbeat:'Kick auf Eins und Drei, Snare auf Zwei und Vier. Nach der Drei folgt ein ganz leiser Tap.',
 antwort:'Kick, Tap, leise. Auf Drei beginnt die Antwort mit einem Tap, dann Kick und ein leiser Tap.',
 easy:'Vier Abschläge. Lass die Hand auf dem Rückweg locker über den Saiten schweben.',
 pop:'Ab, ab, auf. Auf der Drei schwingst du leer. Dann auf, ab, auf.',
 off:'Schwing abwärts durch die Luft. Die dünnen Saiten klingen nur auf «und».',
 funk:'Betone die Eins. Führe die Hand auch in den Lücken im selben Puls weiter.',
 beat:'Dreimal Kick mit dem Ballen am Steg. Auf Vier tippen zwei Finger aufs Schlagbrett.',
 holz:'Kick am Steg, Tap unterhalb der Saiten. Der kleine Tap ist besonders leise.',
 zupfen:'Daumen am Bass, Zeigefinger an G, Mittelfinger an H, Ringfinger an der hohen E-Saite.',
 spanisch:'Auf Zwei tippst du mit der Fingerkuppe aufs Schlagbrett. Danach locker aufwärts.'
};
const grifftext={
 Em:'Mittel- und Ringfinger auf A und D im zweiten Bund. Alle sechs Saiten klingen.',
 Am:'Zeigefinger auf H im ersten Bund. Mittel- und Ringfinger auf D und G im zweiten. Ab der A-Saite.',
 D:'Zeigefinger auf G, Mittelfinger auf dem hohen E im zweiten Bund. Ringfinger auf H im dritten. Ab D.',
 C:'Zeigefinger auf H im ersten, Mittelfinger auf D im zweiten und Ringfinger auf A im dritten Bund.',
 G:'Mittelfinger auf der tiefen E-Saite im dritten, Zeigefinger auf A im zweiten Bund. Das hohe E im dritten Bund.',
 E:'Zeigefinger auf G im ersten Bund. Mittel- und Ringfinger auf A und D im zweiten Bund.',
 A:'D, G und H im zweiten Bund. Lass das hohe E frei und spiele ab der A-Saite.',
 F:'Dein Zeigefinger hält die zwei dünnen Saiten im ersten Bund. G im zweiten, D im dritten. Ab D.',
 G7:'Tiefe E-Saite im dritten, A im zweiten, hohes E im ersten Bund. Alle sechs Saiten klingen.',
 D7:'Zeigefinger auf H im ersten Bund. G und hohes E im zweiten. Spiel ab der D-Saite.'
};
let kurs=P.lektion(),takt=0,bpm=kurs.bpm,stand={tage:[],runden:0,sauber:0},fortgesetzt=false;
let bild,ohr,stimme,aufnahme,kontext,ansage=true,mikro=true,kamera='auto',laeuft=false;
let rueckkehr=null;
let endlos=false,befehlssprache='de-DE',automatik=true;
const blickwinkel={auto:'Automatisch',lehrer:'Daniel',links:'Greifhand',rechts:'Schlaghand',ich:'Mein Blick'};
let startTempo=kurs.bpm,wiederholungen=3,emZeige=false,stimmId='',rundeninfo='';
function runde(){
 return rundeninfo?rundeninfo+' · '+stelle():stelle();
}
let nummer=0,wartend,rahmen,ansicht='start',quelle,lektionNr=0,sprachhinweis=false;
function pruefen(n){if(n!==nummer)throw abbruch}
function warten(n,ms){
 pruefen(n);
 return new Promise((ok,ab)=>{
   const zeit=setTimeout(()=>{wartend=null;ok()},Math.max(0,ms));
   wartend=()=>{clearTimeout(zeit);ab(abbruch)};
 });
}
// Die Audiouhr kann unter Last langsamer laufen als der Browser-Timer.
// Die letzte Note darf weder vom Einzählen noch vom nächsten Vorspiel abgeschnitten werden.
async function bisTon(n,bis){
 let zeit=Sound.audible(),fortschritt=performance.now();
 while(bis-zeit>.003){
   await warten(n,Math.min(500,Math.max(12,(bis-zeit)*1000)));
   pruefen(n);
   const neu=Sound.audible();
   // Mehrere Abfragen können im selben Audioblock landen.
   if(neu>zeit){zeit=neu;fortschritt=performance.now()}
   if(performance.now()-fortschritt>750||kontext.state==='closed')throw Error('Audiouhr steht');
 }
}
// Dieselbe Audiouhr steuert Hände, Tabulatur und Anzeige der Saiten.
let nummern=true, geist=true, saitenAn=false,saitenPlan=null,saitenBeginn,einzelRahmen;
let konzert=null,handWunsch=null,blickZuletzt='lehrer';
function blick(modus){
 const hand=saitenAn&&modus!=='rechts'?(P.istBeat(konzert?.lied.pattern||person?.pattern||kurs.pattern)?'rechts':'ich'):modus;
 blickZuletzt=modus;
 const wahl=el('HandWahl');
 wahl.hidden=!saitenAn||!(person||konzert)||!!person?.plan.technik&&['tap','vibrato','bend'].includes(person.plan.technik);
 const sichtbar=(!wahl.hidden&&handWunsch)||(kamera==='auto'?hand:kamera);
 wahl.textContent=sichtbar==='ich'||sichtbar==='links'?'Anschlag':'Greifhand';
 bild?.kamera(sichtbar);
}
el('HandWahl').onclick=()=>{
 handWunsch=el('HandWahl').textContent==='Greifhand'?'ich':'rechts';
 blick(blickZuletzt);
};
function saitenBild(){
 if(!saitenAn||!window.DanielSaiten||root.hidden)return;
 const ton=schritte?.folge[schritte.i]?.ton;
 const g=ton?(ton.schlag?'M':ton.chord):P.istBeat(kurs.pattern)?'M':kurs.chords[takt];
 let plan=saitenPlan||konzert?.plan||person?.plan;
 if(!plan&&ton){
   plan={einzeln:true,hits:[{...ton,zeit:0,bis:2.3,enden:null}],bars:[g],step:.65};
 }else if(!plan&&!laeuft){
   plan=kurs.et?meisterPlan():uebeplan();
 }
 const folge=schritte?.folge,index=schritte?.i;
 const daten={plan,griff:konzert?.lied.chords[konzert.takt]||person?.griff||g,kapo:konzert?0:person?.kapo??schritte?.kapo??kurs.kapo,emZeige,geist,folge,index,
   nachher:folge?.[index+1]?.ton};
 DanielSaiten.zeigen(daten);window.DanielLauf?.zeigen(daten);
 if(saitenPlan)saitenZeit(Sound.audible()-saitenBeginn);
}
function saitenZeit(t){
 DanielSaiten.zeit(t);window.DanielLauf?.zeit(t);
}
function saitenWahl(an,sichern=true){
 saitenAn=!!an&&!!window.DanielSaiten;
 el('Saiten').hidden=!saitenAn;
 if(!saitenAn)window.DanielLauf?.aus();
 root.classList.toggle('saitenAn',saitenAn);
 el('TabWahl').setAttribute('aria-pressed',String(saitenAn));
 el('TabWahl').querySelector('span').textContent=saitenAn?'Zurück zu Daniel':'Griffbrett & Tabs';
 if(sichern)speichernOptionen();
 if(schritte?.folge[schritte.i])blick(schritte.folge[schritte.i].ton.schlag?'rechts':'links');
 else if(!laeuft)blick('lehrer');
 saitenBild();
}
function saitenStop(){
 cancelAnimationFrame(einzelRahmen);saitenPlan=null;
}
function saitenStart(plan,start){
 saitenPlan=plan;saitenBeginn=start;saitenBild();
 if(plan.einzeln){
   function einzelbild(){
     if(saitenPlan!==plan)return;
     const zeit=Sound.audible()-start;
     if(saitenAn)saitenZeit(zeit);
     if(zeit<plan.dauer)einzelRahmen=requestAnimationFrame(einzelbild);
   }
   einzelbild();
 }
}
function stelle(){
 return (kurs.kapo?'Kapo '+kurs.kapo+' · ':'')+kurs.title+(!kurs.et&&!kurs.wechsel&&kurs.chords.length>1?' · Takt '+(takt+1)+'/'+kurs.chords.length:'')+' · '+bpm+' BPM';
}
function kopf(zustand,titel,detail=runde(),satz=''){
 text('Zustand',zustand);text('Lektion',detail);text('Titel',titel);text('Text',satz);
}
function knopf(label,extras=false){
 const start=ansicht==='start',aktuell=passendeStelle();
 const index=einzelEm()?startschritt():aktuell?.art==='einzeln'?aktuell.index:null;
 root.classList.toggle('fSofort',start);
 root.classList.toggle('fEinstieg',start&&!laeuft);
 if(start){wunschfeld(true);fuellung();angebot()}
 root.classList.toggle('anfang',start&&!endlos&&startwahl()==='einzeln');
 el('Einfach').hidden=laeuft||endlos&&!start;
 text('Einfach',index!=null&&(index>0||aktuell?.art==='einzeln')?'Weiter bei Schritt '+(index+1):'Schritt für Schritt');
 el('Langsam').hidden=!laeuft||!['lernen','wiederholen','wechsel','vertiefen','ganz'].includes(ansicht);
 el('Start').querySelector('span').textContent=label;
 el('Start').querySelector('use').setAttribute('href',laeuft?'#stop':'#play');
 el('Weiter').hidden=!extras;
 el('Nochmal').hidden=!extras||!!kurs.wechsel;
 el('Nochmal').setAttribute('aria-pressed',String(endlos));
 el('Nochmal').title=endlos?'Wiederholung beenden':'Im Wechsel hören und nachspielen';
 el('Nochmal').querySelector('span').textContent=endlos?'Schleife an':'Hören & nachspielen';
 root.classList.toggle('laeuft',laeuft);
 if(laeuft)wunschfeld(false);
 saitenBild();
}
function wunschfeld(offen,fokus=false){
 el('Form').hidden=!offen;
 el('WunschAuf').setAttribute('aria-expanded',String(offen));
 if(fokus&&offen)eingabe.focus();
}
function mikroText(){
 const an=ohr?.aktiv;
 el('Mikro').classList.toggle('aktiv',!!an);
 el('Mikro').setAttribute('aria-pressed',String(!!an||mikro));
 el('Mikro').querySelector('span').textContent=an?'Mikrofon an · ausschalten':
   !mikro?'Ohne Mikrofon · einschalten':laeuft?'Ohne Auswertung · Mikrofon wählen':'Mit Mikrofon · dein Ton bleibt hier';
}
function position(){return {kurs,takt,bpm,lektionNr}}
function kursdaten({kurs,takt,bpm,lektionNr}){
 const {title,chords,pattern,eigen,n,kapo,et,pruefung,bpm:ziel}=kurs;
 return {kurs:{title,chords,pattern,eigen,n,kapo,et,pruefung,bpm:ziel},takt,bpm,lektionNr};
}
function packen(){
 // Die kurze Nachübung verändert den Lernstand, aber nie das Lesezeichen.
 return {...stand,...kursdaten(rueckkehr||position())};
}
function merken(key,wert){
 let ok=false;
 try{localStorage.setItem(key,wert);ok=true;window.DanielAbgleich?.merken()}catch{}
 if(fenster.open&&fenster.classList.contains('fOptionen')){
   text('Gespeichert',ok?'Gespeichert':'Nur für diese Sitzung');
 }
 return ok;
}
function speichern(art,index){
 fortgesetzt=true;
 stelleMerken(art,index);
 if(!merken(speicher,JSON.stringify(packen())))hinweis('Dein Browser speichert diese Stunde nur bis zum Schliessen.')
}
function lesePosition(d){
 const k=d?.kurs;
 if(!k||typeof k.title!=='string'||k.title.length>84||!k.title.trim()||!Object.hasOwn(P.muster,k.pattern)||
   !Array.isArray(k.chords)||!zahl(k.chords.length,1,32)||!k.chords.every(a=>typeof a==='string'&&Object.hasOwn(P.tab,a))||
   (k.eigen!==undefined&&(typeof k.eigen!=='string'||!/^(?=.*[DU])[.DU]{8}$/.test(k.eigen)))||
   (k.kapo!==undefined&&!zahl(k.kapo,0,11))||!zahl(k.bpm,40,156)||!zahl(d.bpm,40,156)||!zahl(d.takt,0,k.chords.length-1)||
   !zahl(d.lektionNr,0,P.anzahl-1))return false;
 const et=FokusMeister.finde(k.et);
 if(k.et!==undefined&&(!et||k.chords.length!==2||d.takt!==0))return false;
 const neu=et?FokusMeister.lehrgang(et,k.chords,k.kapo,k.pruefung===true):zahl(k.n,0,P.anzahl-1)?P.lektion(k.n):
   window.DanielLieder?.liste.find(l=>l.title===k.title&&l.pattern===k.pattern&&l.chords.join()===k.chords.join())||P.lieder.find(l=>l.title===k.title)||
   {title:k.title,chords:k.chords.slice(),kapo:k.kapo,bpm:k.bpm,pattern:k.pattern,eigen:k.eigen};
 if(d.takt>=neu.chords.length)return false;
 return {kurs:neu,takt:d.takt,bpm:d.bpm,lektionNr:d.lektionNr};
}
function laden(d){
 const pos=lesePosition(d);
 if(!pos||!zahl(d.runden,0,1e7)||!zahl(d.sauber,0,d.runden)||
   !Array.isArray(d.tage)||d.tage.length>366||!d.tage.every(v=>typeof v==='string'&&/^\d{4}-\d\d-\d\d$/.test(v)))return false;
 ({kurs,takt,bpm,lektionNr}=pos);
 stand={tage:[...new Set(d.tage)],runden:d.runden,sauber:d.sauber};
 fortgesetzt=true;
 return true;
}
// Das Lesezeichen kennt die letzte Übeart und den genauen Anschlag.
// Ein früheres Stück bringt nie alte Messwerte ins aktive Profil zurück.
const verlaufKey=speicher+'.stellen';
const startarten={zuletzt:'Wie zuletzt',einzeln:'Schritt für Schritt',takt:'Im Takt',echo:'Hören & nachspielen'};
let stellen=[],startart='zuletzt';
function stueckId(k){
 return JSON.stringify([k.n,k.et,k.title,k.pattern,k.chords,k.kapo||0,k.eigen,!!k.pruefung]);
}
function einzelEm(k=kurs){
 return !k.kapo&&!k.wechsel&&k.pattern==='einmal'&&k.chords.length===1&&k.chords[0]==='Em';
}
function passendeStelle(){
 return stellen.find(s=>s.takt===takt&&stueckId(s.kurs)===stueckId(kurs));
}
function startwahl(){
 if(startart!=='zuletzt')return startart;
 return fortgesetzt?passendeStelle()?.art||'takt':'einzeln';
}
function gueltigeStelle(d){
 const p=lesePosition(d);
 if(!p)return null;
 const {kurs:k,takt:t,bpm:tempo}=p;
 if(d.art==='einzeln'){
   const anzahl=einzelEm(k)?4:k.et?FokusEtueden.plan(FokusMeister.finde(k.et),k.chords,tempo).hits.length:P.plan(k,t,tempo).hits.length;
   if(zahl(d.index,0,anzahl-1))return {...p,art:d.art,index:d.index};
 }
 return {...p,art:d.art==='echo'&&!k.pruefung?'echo':'takt'};
}
function stellenLaden(){
 try{
   const liste=JSON.parse(localStorage.getItem(verlaufKey));
   if(Array.isArray(liste))stellen=liste.slice(0,4).map(gueltigeStelle).filter(Boolean);
 }catch{}
}
function stelleMerken(art,index){
 if(rueckkehr||kurs.wechsel)return;
 const vorher=passendeStelle();
 const eintrag={...position(),art:art||vorher?.art||'takt',index:art?index:vorher?.index};
 const id=stueckId(kurs);
 stellen=[eintrag,...stellen.filter(s=>stueckId(s.kurs)!==id)].slice(0,4);
 const daten=stellen.map(s=>({...kursdaten(s),art:s.art,index:s.index}));
 if(!merken(verlaufKey,JSON.stringify(daten)))hinweis('Das Lesezeichen bleibt nur für diese Sitzung.');
}
function positionText(s){
 const teile=[];
 if(!s.kurs.et&&s.kurs.chords.length>1)teile.push('Takt '+(s.takt+1)+' von '+s.kurs.chords.length);
 if(s.art==='einzeln')teile.push('Schritt '+(s.index+1));
 if(s.art==='echo')teile.push('Hören & nachspielen');
 return teile.join(' · ');
}
function fruehereStellen(){
 return stellen.filter(s=>stueckId(s.kurs)!==stueckId(kurs)).slice(0,3).map(s=>({
   titel:s.kurs.title,
   info:[positionText(s),s.bpm+' BPM'].filter(Boolean).join(' · '),
   waehlen:()=>{
     if(schritte)schrittEnde();
     ende();filmZu();fenster.close();wunschfeld(false);
     ({kurs,takt,bpm,lektionNr}=s);
     speichern(s.art,s.index);
     startseite();
     if(s.art==='einzeln')schrittStart(einzelEm(),true,s.index);
   }
 }));
}
function messen(ok){
 const jetzt=new Date(),tag=new Date(jetzt-jetzt.getTimezoneOffset()*60000).toISOString().slice(0,10);
 stand.tage=[...new Set([...stand.tage,tag])].slice(-366);
 stand.runden++;if(ok)stand.sauber++;
 speichern();
}
function auswahl(k){
 kurs=k;takt=0;bpm=k.bpm;
 if(k.n!==undefined)lektionNr=k.n;
}
function weiter(){
 if(kurs.et){
   const naechste=FokusMeister.folge(FokusMeister.finde(kurs.et));
   auswahl(FokusMeister.lehrgang(naechste,kurs.chords,kurs.kapo,kurs.pruefung));
   if(!kurs.pruefung)bpm=naechste.start;
 }else if(takt+1<kurs.chords.length)takt++;
 else if(kurs.n!==undefined&&kurs.n+1<P.anzahl)auswahl(P.lektion(kurs.n+1));
 else takt=0;
 speichern();
}
function spracheAus(){
 const alt=aufnahme;aufnahme=null;
 el('Sprache').setAttribute('aria-pressed','false');
 try{alt?.abort()}catch{}
}
function ende(){
 handWunsch=null;
 if(konzert){
   const zurueck=konzert.vorher;
   konzert=null;
   root.classList.remove('fKonzertAn');el('Konzert').hidden=true;
   saitenWahl(zurueck,false);bild.griff(P.istBeat(kurs.pattern)?'M':kurs.chords[takt]);
 }
 if(person)persEnde();
 saitenStop();
 el('Bilanz').hidden=true;el('Ueben').onclick=null;
 if(rueckkehr){
   ({kurs,takt,bpm,lektionNr}=rueckkehr);rueckkehr=null;
   bild?.griff(P.istBeat(kurs.pattern)?'M':kurs.chords[takt]);
 }
 nummer++;rundeninfo='';laeuft=false;quelle?.terminate();quelle=null;
 wartend?.();wartend=null;cancelAnimationFrame(rahmen);spracheAus();
 stimme?.stopp();ohr?.stop();Sound.stop();
 bild?.zuhoeren(false);bild?.spielen(null);blick('lehrer');
 root.classList.remove('spielzeit','laeuft');
 el('Takt').hidden=el('ZupfHinweis').hidden=true;griffzeigen();meldung('Korrektur');hinweis();mikroText();
}
function kurzstand(){
 const teil=kurs.et?kurs.chords.join(' → '):kurs.chords.length>1?'Takt '+(takt+1)+'/'+kurs.chords.length:'';
 return (kurs.kapo?'Kapo '+kurs.kapo+' · ':'')+(teil?teil+' · ':'')+bpm+' BPM';
}
function pause(){
 if(konzert){liedPause();return}
 if(person){persPause();return}
 ende();ansicht='pause';
 kopf('Pause',kurs.title,kurzstand(),endlos?'Beim Fortsetzen spielt Daniel dieselbe Stelle wieder vor.':'');
 knopf('Weiterüben',true);
}
function startseite(){
 ende();ansicht='start';endlos=startwahl()==='echo'&&!kurs.pruefung;
 bild.griff(P.istBeat(kurs.pattern)?'M':kurs.chords[takt]);
 if(fortgesetzt)kopf('Gitarrenlehrer',kurs.title,kurs.kapo||kurs.et?kurzstand():'Weiter bei Takt '+(takt+1)+' · '+bpm+' BPM');
 else kopf('Gitarrenlehrer','Dein erster Griff','E-Moll · 4 Schritte','Ich zeige dir, wo deine Finger liegen. Du gibst das Tempo vor.');
 if(endlos)text('Text','Daniel spielt vor. Nach zwei Klicks bist du dran. Diese Stelle wiederholt sich bis zur Pause.');
 knopf(endlos?'Hören & nachspielen':fortgesetzt&&startwahl()!=='einzeln'?'Weiterüben':'Im Takt üben');
}
function bereit(){
 const p=Sound.unlock();
 if(kontext!==Sound.kontext()){
  kontext=Sound.kontext();ohr=FokusOhr.create(kontext);
  stimme=FokusStimme.create(kontext,(t,modus)=>{
    const anzeige=el('Sprachquelle');
    if(anzeige)anzeige.textContent=modus==='ElevenLabs'?'Daniel · ElevenLabs':modus==='Aufnahme'?'Lokale Aufnahme':modus;
    el('Stimme').dataset.quelle=modus;
    if(schritte||fenster.open)return;
    text('Text',t);
    if(modus==='Untertitel')text('Zustand','Zum Mitlesen');
  },stimmId);
 }
 bild.sprechen(stimme);
 return p;
}
async function sag(n,inhalt,stil='erklaeren',hinweis=''){
 pruefen(n);
 const s=FokusStimme.satz(inhalt)||inhalt;
 if(el('Zustand').textContent==='Zum Mitlesen')text('Zustand','Deine Stunde');
 text('Text',s);
 if(ansage)await stimme.sag(s,stil,hinweis);
 else await warten(n,Math.max(950,s.length*38));
 pruefen(n);
}
// Die Saiten stehen von tief nach hoch. Die gleichen Bünde nutzt die Wiedergabe.
function griffzeigen(griff,bleibt=[]){
 const box=el('Griff');
 box.hidden=!griff;
 if(!griff)return;
 if(saitenAn&&!saitenPlan){window.DanielLauf?.aus();DanielSaiten.zeigen({griff,kapo:kurs.kapo,emZeige,geist})}
 const finger=P.fingerbild(griff,emZeige);
 const kuppe=['','Zeige','Mittel','Ring','Klein'];
 box.replaceChildren(...[...P.tab[griff]].map((bund,i)=>{
   const saite=document.createElement('span'),name=document.createElement('b'),lage=document.createElement('small');
   name.textContent='EADGHe'[i];
   const frei=bund==='0'||bund==='x';
   if(!frei)saite.className='gedrueckt';
   lage.textContent=frei?(bund==='x'?'aus':'leer'):'Bund '+bund;
   if(bleibt[i])saite.classList.add('bleibt');
   const fingername=kuppe[finger[i]];
   saite.append(name,lage,fingername+(bleibt[i]?' ✓':''));
   saite.setAttribute('aria-label',name.textContent+' · '+lage.textContent+(fingername?' · '+fingername+'finger'+(bleibt[i]?' bleibt liegen':''):''));
   return saite;
 }));
}
function raster(plan,start,einzaehlen=false){
 saitenStart(plan,start);
 cancelAnimationFrame(rahmen);
 root.classList.add('spielzeit');
 const box=el('Takt');box.hidden=false;
 const lang=plan.pat.length===16;
 const einzeln=Z.passt(plan.typ)&&!lang&&plan.marke===undefined;
 const hinweis=el('ZupfHinweis');
 hinweis.hidden=!einzeln;hinweis.textContent='';
 box.classList.toggle('fzTakt',einzeln);
 const toene=new Map(plan.hits.map(h=>[Math.round(h.zeit/plan.step),h]));
 function tonfeld(span,h){
   if(!h?.griff)return;
   const [nr,bund]=h.griff[0];
   const ton=span.lastElementChild;
   ton.textContent=' eHGDAE'[nr]+bund;
   span.setAttribute('aria-label',Z.zeigeTon(h));
 }
 box.classList.toggle('fmTakte',lang);
 const felder=[...plan.pat].map((c,j)=>{
   const span=document.createElement('span'),label=document.createElement('small');
   const index=(j+(plan.von||0))%8;
   label.textContent=index%2?'&':String(index/2+1);
   span.className=c==='.'?'leer':'';
   span.append(label,noten[c]);
   if(plan.marke===j)span.classList.add('fmMarke');
   if(lang&&FokusMeister.finde(kurs.et)?.akzente.includes(j))span.classList.add('fmBetont');
   if(einzeln&&c!=='.'){
     span.append(document.createElement('small'));
     tonfeld(span,toene.get(j));
   }else if((lang||plan.marke!==undefined)&&'pima'.includes(c)){
     const h=plan.hits.find(h=>Math.round(h.zeit/plan.step)===j);
     if(h?.griff?.length){
       const [nr,bund]=h.griff[0],ton=document.createElement('small');
       ton.textContent=' eHGDAE'[nr]+bund;span.append(ton);
     }
   }
   return span;
 });
 if(lang){
   const [a,b]=plan.bars.map(k=>{const label=document.createElement('b');label.textContent=k;return label});
   box.replaceChildren(a,...felder.slice(0,8),b,...felder.slice(8));
 }else box.replaceChildren(...felder);
 let vorher=-10,bar=-1;
 function bildwechsel(){
   const zeit=Sound.audible()-start;
   if(saitenAn)saitenZeit(zeit);
   const pos=Math.floor(zeit/plan.step);
   if(pos!==vorher){
     vorher=pos;
     if(einzeln&&zeit<plan.dauer){
       if(pos>=0&&pos%8===0&&plan.bars.length>1){
         felder.forEach((f,j)=>tonfeld(f,toene.get(pos+j)));
       }
       const ton=toene.get(Math.max(0,pos));
       if(ton)hinweis.textContent=Z.zeigeTon(ton);
     }
     if(einzaehlen&&pos<0)text('Titel','Dein Einsatz in '+Math.min(2,-Math.floor(pos/2)));
     if(einzaehlen&&pos>=0&&bar===-1)text('Titel',P.istBeat(plan.typ)?'Du spielst':'Du spielst · '+plan.bars[0]);
     if(pos>=0&&bar!==Math.floor(pos/8)&&zeit<plan.dauer){
       bar=Math.floor(pos/8);
       if(plan.bars.length>1){
          text('Titel','Takt '+(bar+1)+' · '+plan.bars[bar]);
          if(!person&&ansicht!=='vertiefen'&&plan.bars.length===kurs.chords.length)text('Lektion',runde());
       }
     }
     if(pos>=0&&pos%8>=6&&plan.bars[bar+1]&&plan.bars[bar]!==plan.bars[bar+1]&&!P.istBeat(plan.typ)){
       text('Titel',plan.bars[bar]+' · gleich '+plan.bars[bar+1]);
     }
     felder.forEach((f,j)=>f.classList.toggle('jetzt',pos>=0&&pos%(lang?16:8)===j&&zeit<plan.dauer));
   }
   if(zeit<plan.dauer)rahmen=requestAnimationFrame(bildwechsel);
 }
 bildwechsel();
}
function rasterAus(){
 saitenStop();
 cancelAnimationFrame(rahmen);el('Takt').hidden=el('ZupfHinweis').hidden=true;root.classList.remove('spielzeit');
 bild.spielen(null);bild.zuhoeren(false);blick('lehrer');
}
async function spielen(n,plan,kameraWunsch='rechts',band=false){
 pruefen(n);
 // Das Griffbild zählt ab Kapo. Die Aufnahme erklingt in der Originaltonart.
 const klang=Z.klang(plan,person?.kapo??kurs.kapo);
 const start=await Sound.vorspiel(klang,plan.klicks||[],null,{etude:true});pruefen(n);
 if(start===null)throw Error('Kein Ton');
 if(band&&person&&person.stil!=='aus')DanielBand.spielen(plan,start,{stil:person.stil,kapo:person.kapo,pegel:.82});
 blick(kameraWunsch);bild.spielen(plan,start);raster(plan,start);
 await bisTon(n,start+plan.dauer+.085);pruefen(n);
 rasterAus();
}
async function schueler(n,plan,typ){
 window.DanielBand?.stop();
 const puls=plan.step*2;
 const meister=plan.pat.length===16;
 const mitGriffen=person?person.akkorde:meister&&FokusMeister.mitGriffen(kurs,plan);
 kopf(ohr.aktiv?'Ich höre zu':'Zum Nachspielen','Einzählen',person?persZeile():runde(),(P.istBeat(plan.typ)?'':plan.bars.join(' → ')+' · ')+(!ohr.aktiv?'Ohne Wertung':typ==='akkord'||mitGriffen?'Akkord und Timing':'Nur Timing'));
 const klick=await Sound.vorspiel([],[0,puls]);pruefen(n);
 if(klick===null)throw Error('Kein Puls');
 const eins=klick+2*puls;
 // Beim Nachspielen führt dieselbe stumme Hand durch den Griffwechsel.
 // Die Eingabe und der Zeiger der Tabulatur beziehen sich auf dieselbe Eins.
 if(saitenAn){blick(person?.kamera||'ich');bild.spielen(plan,eins)}
 raster(plan,eins,true);bild.zuhoeren(true);
 // Das Fenster wird vorab auf der Audiouhr positioniert. So bleibt auch
 // bei einem langsamen Kamerawechsel die Eins vollständig im Fenster.
 const versatz=Math.min(.21,puls*.41),dauer=plan.dauer+versatz;
 let wert=null;
 if(ohr.aktiv){
  wert=await ohr.hoere({dauer,typ,mitGriffen,ab:eins-versatz,akkord:plan.bars[0],zeiten:plan.hits.map(h=>h.zeit+versatz),
    onTon:t=>{
      if(n!==nummer)return;
      if(meister&&(!t.akkord||t.akkord==='?'))liveHinweis(plan,t.zeit-versatz);
      if((!kurs.pruefung||endlos)&&t.akkord&&t.akkord!=='?')meldung('Korrektur','Gehört · '+t.akkord)}});
  pruefen(n);
  if((meister||person)&&!wert.abbruch)wert={...wert,zeiten:wert.zeiten.map(t=>t-versatz)};
  if(wert.abbruch){wert=null;mikroText();hinweis('Mikrofon unterbrochen. Wir üben ohne Wertung weiter.')}
 }else await bisTon(n,eins+plan.dauer);
 pruefen(n);rasterAus();meldung('Korrektur');return wert;
}
async function stimmen(n,einzeln){
 kopf('Stimmen','Eine leere Saite','Toncheck');
 if(!ohr.aktiv){
  await sag(n,'Zum Stimmen brauche ich das Mikrofon.');return;
 }
 await sag(n,'stimmen');
 let still=0;
 for(let i=0;i<(einzeln?12:2);i++){
  text('Text','Spiel eine leere Saite und lass sie klingen.');
  bild.zuhoeren(true);
  const r=await ohr.hoere({dauer:3.8,typ:'stimmen',onTon:t=>{
    if(n===nummer&&t.saite)meldung('Korrektur',t.saite+' · '+(t.cents>0?'+':'')+t.cents+' Cent');
  }});pruefen(n);bild.zuhoeren(false);
  if(r.abbruch)break;
  if(!r.saite){if(!einzeln||++still===2)break;continue}
  still=0;await sag(n,r.hinweis,r.quote?'lob':'korrektur');meldung('Korrektur');
  if(!einzeln&&r.quote)break;
 }
 meldung('Korrektur');
}
function erklaerung(){
 return kurs.eigen?'Die Pfeile sind mein Vorschlag für den ersten Takt.':Z.ansage(kurs.pattern,kurs.chords[takt])||technik[kurs.pattern];
}
// Kurze Frage und Antwort. Bei einem einzelnen Griff reichen zwei Schläge
// zum Hören des Ausklangs. Takte in Liedern und das ganze Vorspiel bleiben intakt.
function uebeplan(){
 const plan=P.plan(kurs,takt,bpm);
 if(kurs.pattern!=='einmal'||kurs.chords.length!==1)return plan;
 plan.dauer=4*plan.step;
 plan.pat=plan.pat.slice(0,4);
 for(const hit of plan.hits){
  hit.bis=plan.dauer;
  for(const nr of Object.keys(hit.enden))hit.enden[nr]=plan.dauer;
 }
 return plan;
}
// Im eigenen Tempo. Das aktuelle Stück bleibt geladen, die Bewertung ruht.
let schritte=null;
const lernort=speicher+'.ersterGriff';
function startschritt(){
 try{
   const i=Number(localStorage.getItem(lernort));
   if(zahl(i,0,3))return i;
 }catch{}
 return 0;
}
function anfangsfolge(){
 const erst=emZeige?'Zeigefinger':'Mittelfinger',dann=emZeige?'Mittelfinger':'Ringfinger';
 const ton=(chord,nr,bund)=>({chord,griff:[[nr,bund]],finger:'p',c:'p'});
 return [
   {titel:'Die dickste Saite',satz:'Zupfe die dickste Saite einmal mit dem Daumen. Die andere Hand bleibt locker.',
    ton:ton('frei',6,0),clip:0},
   {titel:'Der erste Finger',satz:erst+' auf die zweite Saite von oben, zwischen den ersten beiden Metallstäben. Zupfe nur diese Saite.',
    ton:ton('A2',5,2),clip:emZeige?4:1},
   {titel:'Der zweite Finger',satz:erst+' liegen lassen. Setze den '+dann+' direkt daneben auf die dritte Saite. Zupfe diese Saite.',
    ton:ton('Em',4,2),clip:emZeige?5:2},
   {titel:'Dein erster E-Moll-Griff',satz:'Beide Finger liegen lassen. Streiche von der dicksten zur dünnsten Saite über alle sechs.',
    ton:P.plan(P.lektion(),0,56).hits[0],clip:3}
 ];
}
function einzelschlag(ton){
 const {schlag,finger,griff,auf,chord}=ton;
 if(schlag){
   const [titel,satz]=({
     K:['Tiefer Klopfton','Tippe mit dem weichen Handballen neben den Steg und lass die Hand zurückfedern.'],
     N:['Heller Klopfton','Tippe mit zwei Fingerspitzen sanft auf das Schlagbrett unter den Saiten.'],
     T:['Leichter Tap','Tippe mit der Fingerkuppe sachte auf das Holz unter den Saiten.'],
     g:['Leiser Zwischenton','Streife das Holz so leicht, dass du den Ton gerade noch hörst.']
   })[schlag]||['Kurzer Schlag','Lass die Hand gleich nach dem Kontakt zurückfedern.'];
   return {titel,satz,ton};
 }
 const [nr,bund]=griff[0];
 const saite=['','hohe E-Saite','H-Saite','G-Saite','D-Saite','A-Saite','tiefe E-Saite'][nr];
 const name={p:'Daumen',i:'Zeigefinger',m:'Mittelfinger',a:'Ringfinger'}[finger];
 if(ton.plektrum&&griff.length===1){
   const lage=bund?'Greife sie im '+bund+'. Bund.':'Sie bleibt offen.';
   return {titel:chord+' · '+saite,satz:'Spiele nur die '+saite+' mit dem Plektrum '+(auf?'aufwärts. ':'abwärts. ')+lage,ton};
 }
 const titel=chord+' · '+(finger?saite:auf?'Aufwärts':'Abwärts');
 const satz=finger?'Zupfe die '+saite+' mit dem '+name+'. '+(bund?'Greife sie im '+bund+'. Bund.':'Sie bleibt offen.'):
   auf?'Streiche von der dünnsten Saite aus über die drei dünnen Saiten nach oben.':
   'Beginne auf der '+['','','','','D-Saite','A-Saite','tiefen E-Saite'][nr]+'. Streiche von dort bis zur dünnsten Saite.';
 return {titel,satz,ton};
}
function schrittbild(ton){
 const feld=el('Lage'),griff=ton.griff;
 feld.replaceChildren();feld.hidden=!griff;
 if(!griff)return;
 // Die dicke Saite liegt bei normaler Spielhaltung oben. Der Sattel ist wie im Blick auf Daniel rechts.
 const tab=({frei:'000000',A2:'020000'})[ton.chord]||P.tab[ton.chord];
 const namen=['E','A','D','G','H','e'];
 const aktiv=griff.map(([nr])=>6-nr);
 const saiten=Array.from(tab,(bund,i)=>{
   const y=29+12*i,an=aktiv.includes(i),farbe=an?'#cefc89':'#819f96';
   const x=schritte.anfang&&bund==='2'?(i===1?196:164):306-Number(bund)*78+13;
   const punkt=Number(bund)>0?'<circle cx="'+x+'" cy="'+y+'" r="5.3" fill="'+(an?'#cefc89':'#86e9d3')+'" stroke="#10261f" stroke-width="1.4"/>':'';
   return '<text x="46" y="'+(y+4)+'" fill="'+farbe+'">'+(bund==='x'?'×':namen[i])+'</text>'+
     '<path d="M62 '+y+'H316" stroke="'+farbe+'" stroke-width="'+(an?3.2-i*.28:2.1-i*.23)+'"/>'+punkt;
 });
 feld.innerHTML='<svg viewBox="0 0 328 102" aria-hidden="true"><rect x="62" y="20" width="254" height="78" rx="5" fill="#243732"/>'+
   '<path d="M306 20V98" stroke="#d8cfba" stroke-width="5"/><path d="M72 20V98M150 20V98M228 20V98" stroke="#71887e" stroke-width="2"/>'+
   '<g fill="#c6dcd5"><text x="267" y="14">1. Bund</text><text x="189" y="14">2. Bund</text><text x="111" y="14">3. Bund</text>'+
   '<text x="20" y="33">Dick</text><text x="20" y="93">Dünn</text></g>'+saiten.join('')+'</svg>';
 feld.setAttribute('aria-label',Array.from(tab,(b,i)=>namen[i]+(b==='x'?' ausgelassen':b==='0'?' offen':' Bund '+b)+(aktiv.includes(i)?', jetzt spielen':'')).join('. '));
}
function einzelnStop(){
 saitenStop();
 nummer++;wartend?.();wartend=null;stimme?.stopp();Sound.stop();bild.spielen(null);
 if(!schritte)return;
 if(schritte.abgehoben){bild.griff(schritte.abgehoben);schritte.abgehoben=null}
 schritte.spielt=false;el('Tonprobe').disabled=false;
 text('Zeigen','Noch mal');text('Zustand','Jetzt du');
 root.classList.remove('vorspiel');
}
function schrittEnde(fertig=false){
 if(!schritte)return;
 const {start,anfang,merken}=schritte;
 einzelnStop();schritte=null;bild.markiere(null);
 root.classList.remove('einzeln','bereit');
 el('Beenden').hidden=el('Schritte').hidden=true;
 bild.griff(P.istBeat(kurs.pattern)?'M':kurs.chords[takt]);
 if(fertig&&anfang)try{localStorage.removeItem(lernort);window.DanielAbgleich?.merken()}catch{}
 if(fertig&&merken)stelleMerken('takt');
 if(start)startseite();else pause();
 if(fertig)text('Text',anfang?'Dein erster Griff ist E-Moll. Du kannst ihn noch einmal langsam oder im Takt üben.':'Jetzt kannst du die Stelle wieder im Takt üben.');
 el('Start').focus({preventScroll:true});
}
function schrittStart(anfang=false,still=false,index){
 const start=ansicht==='start';
 const wechsel=kurs.wechsel;
 const merken=fortgesetzt&&!rueckkehr&&!wechsel&&(!anfang||einzelEm());
 const alt=merken?passendeStelle():null;
 const taktweise=merken&&!anfang&&!kurs.et&&kurs.chords.length>1;
 const plan=anfang?null:kurs.et?meisterPlan():wechsel?P.plan(kurs,0,bpm,2):uebeplan();
 if(plan&&!plan.hits.length){hinweis('In diesem Takt gibt es keinen Anschlag.');return}
 const kapo=anfang?0:kurs.kapo||0;
 const folge=anfang?anfangsfolge():plan.hits.map(einzelschlag);
 ende();filmZu();fenster.close();wunschfeld(false);
 endlos=false;
 schritte={anfang,start,folge,kapo,spielt:false,merken,taktweise};
 ansicht='einzeln';root.classList.remove('fEinstieg');root.classList.add('einzeln');
 el('Beenden').hidden=el('Schritte').hidden=false;
 const von=index??(anfang?startschritt():alt?.art==='einzeln'?alt.index:0);
 schrittZeigen(zahl(von,0,folge.length-1)?von:0,still);
}
async function schrittZeigen(i,still=false,nurTon=false){
 if(!schritte)return;
 const s=schritte,{folge,anfang}=s;
 if(s.taktweise&&((i===folge.length&&takt+1<kurs.chords.length)||(i===-1&&takt>0))){
   const richtung=i<0?-1:1;
   takt+=richtung;
   const naechste=uebeplan().hits.map(einzelschlag);
   if(!naechste.length){takt-=richtung;hinweis('In diesem Takt gibt es keinen Anschlag.');return}
   s.folge=naechste;
   const j=richtung===1?0:naechste.length-1;
   speichern('einzeln',j);return schrittZeigen(j,still);
 }
 if(i===folge.length){schrittEnde(true);return}
 if(!folge[i])return;
 einzelnStop();
 const n=nummer,{titel,satz,ton,clip}=folge[i];
 const wiederholen=anfang&&(i===1||i===2)&&i===s.i&&!nurTon;
 s.i=i;
 if(anfang&&!still)merken(lernort,String(i));
 if(s.merken&&!still)speichern('einzeln',i);
 root.classList.toggle('bereit',still);
 const kamera=ton.chord==='A2'||anfang&&i===2?'links':'rechts';
 const hand=ton.schlag?'M':ton.chord;
 bild.markiere(ton,kamera==='links');
 if(wiederholen){
   s.abgehoben=hand;bild.griff(folge[i-1].ton.chord);
 }else bild.griff(hand);
 if(saitenAn)blick(ton.schlag?'rechts':'links');else bild.kamera(kamera);
 kopf(still?'In deinem Tempo':'Ich zeige es dir',titel,(s.kapo?'Kapo '+s.kapo+' · ':'')+(s.taktweise?'Takt '+(takt+1)+' · ':'')+'Schritt '+(i+1)+' von '+folge.length,s.kapo?satz.replace(' Bund.',' Bund nach dem Kapo.'):satz);
 el('Fortschritt').style.width=(i+1)/folge.length*100+'%';
 schrittbild(ton);saitenBild();
 el('Zurueck').disabled=i===0&&!(s.taktweise&&takt>0);
 text('Vor',i<folge.length-1?'Weiter':s.taktweise&&takt+1<kurs.chords.length?'Takt '+(takt+2):'Fertig');
 text('Zeigen',still?'Zeig es mir':'Stopp');
 el('Tonprobe').hidden=!ton.griff;
 el('Tonprobe').disabled=!still;
 if(still)return;
 s.spielt=true;root.classList.add('vorspiel');
 try{
   await bereit();pruefen(n);
   if(ansage&&!nurTon){
     await stimme.sag(anfang?FokusStimme.einstieg(clip):satz,'langsam');pruefen(n);
   }
   if(wiederholen){
     if(!ansage)await warten(n,380);
     pruefen(n);bild.griff(hand);s.abgehoben=null;
   }
   text('Zustand','Hör zu');
   const zeit=.40,dauer=ton.schlag?1.2:2.3;
   const griff=ton.griff?.map(([nr,bund])=>[nr,bund+s.kapo]);
   const hit={...ton,zeit,griff,pegel:1,bis:dauer,enden:Object.fromEntries((griff||[]).map(([nr])=>[nr,dauer])),
     tempo:ton.plektrum ? .3 : 1};
   const start=await Sound.vorspiel([hit],[],null,{etude:true});pruefen(n);
   if(start===null)throw Error('Ton fehlt');
   saitenStart({einzeln:true,bars:[hand],step:.65,hits:[{...hit,griff:ton.griff}],dauer},start);
   bild.spielen({einzeln:true,bars:[hand],step:.65,hits:[hit],typ:ton.finger?'zupfen':ton.schlag?'beat':'einmal'},start);
   await bisTon(n,start+dauer);pruefen(n);
 }catch(e){
   if(n!==nummer)return;
   hinweis('Der Ton ist unterbrochen. Mit «Noch mal» kannst du ihn erneut starten.');
 }
 if(n===nummer)einzelnStop();
}
function grifftipp(g){
 if(g!=='Em')return grifftext[g];
 return emZeige?'Zeigefinger auf A, Mittelfinger auf D. Beide im zweiten Bund. Die G-Saite bleibt frei.':
  'Mittelfinger auf A, Ringfinger auf D. Beide im zweiten Bund. Die G-Saite bleibt frei.';
}
function kurz(key,ersatz){return FokusStimme.satz(key)||ersatz}
async function vormachen(n,plan,erklaeren){
 const g=plan.bars[0],beat=P.istBeat(kurs.pattern),zupfen=Z.passt(kurs.pattern);
 bild.griff(beat?'M':g);
 if(erklaeren){
   if(!beat){
     const von=kurs.chords[takt-1],wechsel=von&&von!==g&&P.wechsel(von,g,emZeige);
     blick('links');griffzeigen(g,wechsel?.bleibt);
     kopf('Greifhand',P.formen[g]?AkkordOhr.name(g):g);
     if(wechsel)await sag(n,zupfen?wechsel.tipp.split(' Schlag ab der ')[0]:wechsel.tipp);
     else if(g==='Em'){
       meldung('Korrektur',emZeige?'Zeigefinger auf A · G bleibt frei':'Zeigefinger locker · G bleibt frei');
       await sag(n,kurz(emZeige?'emZeige':'emGriff',grifftipp(g)));
       meldung('Korrektur');
     }else await sag(n,FokusStimme.satz(g)||grifftipp(g));
     griffzeigen();
   }
   if(beat||zupfen||kurs.eigen||window.FokusTechnik?.[kurs.pattern]){
     blick('rechts');
     kopf('Schlaghand',kurs.title);
     await sag(n,kurs.eigen?kurs.tip||erklaerung():erklaerung()||'zupfen2');
   }
 }
 const ein=kurs.pattern==='einmal';
 const beschreibung=ein?'Ein Abschlag über alle sechs Saiten.':erklaerung();
 const tipp=ein&&g!=='Em'?grifftipp(g):beschreibung;
 kopf('Ich spiele vor',beat?kurs.title:g+' · '+bpm+' BPM',runde(),
   ein&&g==='Em'?(emZeige?'A · Zeigefinger   D · Mittelfinger':'A · Mittelfinger   D · Ringfinger')+' · Bund 2':
   beat?'K Kick · N Snare · T Tap · t leise':zupfen?(P.istPlektrum(kurs.pattern)?'↓ abwärts  ↑ aufwärts  ·  0 = leer':'p Daumen · i Zeige · m Mittel · a Ring'):tipp);
 await spielen(n,plan,!beat&&ein?'links':'rechts');
}
async function fehler(n,r,griff,typ){
 const falsch=typ==='akkord'&&r.akkord!==griff&&r.akkord!=='?';
 kopf('Mein Tipp',falsch?r.akkord+' gehört · Ziel '+griff:'Noch einmal',runde());
 if(falsch){
   blick('links');griffzeigen(griff);
   const [key,hinweis]=AkkordOhr.rat(griff,r.akkord);
   const tipp=griff==='Em'&&r.akkord==='E'?kurz('emFrei','Bei E-Moll bleibt die G-Saite frei.'):
    griff==='Em'?grifftipp(griff):FokusStimme.satz(key)||hinweis;
   await sag(n,tipp,'korrektur');
   griffzeigen();
   const p=P.plan({chords:[r.akkord,griff],pattern:'einmal'},0,150,2);
   text('Text','Hör den Unterschied. Erst '+r.akkord+', dann '+griff+'.');
   await spielen(n,p,'links');
 }else{
   await sag(n,!r.anzahl?'Spiel etwas näher am Mikrofon.':
     typ==='akkord'&&r.akkord==='?'?'Lass den Griff länger klingen.':r.hinweis,'korrektur');
 }
 if(automatik&&!rueckkehr&&r.anzahl&&bpm>40&&!(typ==='akkord'&&r.akkord==='?')){
   bpm=tempo(bpm-6);speichern();
   meldung('Korrektur','Etwas langsamer · '+bpm+' BPM');
 }
}
// Nur Messungen des aktuellen Durchgangs. Gleiche Stellen zusammenfassen,
// bei Gleichstand die zuletzt verfehlte Stelle anbieten.
function bilanz(){
 let anzahl=0,gut=0,ziel=null;
 const stellen=new Map();
 function notiere(ok,tipp,feld=null){
   messen(ok);anzahl++;
   if(ok){gut++;return}
   const key=[kurs.title,kurs.n,kurs.et,takt,feld].join('|');
   const fehler=(stellen.get(key)||0)+1;
   stellen.set(key,fehler);
   if(!ziel||fehler>=ziel.fehler)ziel={...position(),feld,fehler,tipp};
 }
 function zeige(){
   if(!anzahl)return;
   el('Bilanz').hidden=false;
   if(!kurs.et&&kurs.chords.length>1)text('Lektion','Weiter ab '+kurzstand());
   text('Ergebnis',gut+' von '+anzahl+' im Ziel');
   const b=el('Ueben');b.hidden=!ziel;
   if(!ziel)return;
   const {kurs:k,takt:i,feld}=ziel;
   if(k.wechsel){
     b.querySelector('span').textContent=k.title+' festigen';
     b.onclick=()=>wechselStart(k.chords,ziel.bpm,k.kapo);
     text('Text',ziel.tipp);return;
   }
   const ort=k.et?(feld===null?k.title:'Takt '+(1+Math.floor(feld/8))+' · '+(1+Math.floor(feld%8/2))+(feld%2?' und':'')):
     (k.chords.length>1?'Takt '+(i+1)+' · ':'')+(P.istBeat(k.pattern)?'Rhythmus':k.chords[i]);
   b.querySelector('span').textContent=ort+' festigen';
   b.title='Zweimal gezielt nachspielen';
   b.onclick=()=>starten('lernen',{ziel});
   text('Text',ziel.tipp);
 }
 return {notiere,zeige};
}
async function einstieg(n,ziel){
 const e=FokusMeister.finde(kurs.et);
 const griff=kurs.chords[takt];
 bild.griff(P.istBeat(kurs.pattern)?'M':griff);
 kopf('Gezielt üben',e?e.titel:P.istBeat(kurs.pattern)?'Dein Rhythmus':griff,'Zwei Durchgänge · '+bpm+' BPM',ziel.tipp);
 if(!e&&messart(griff)==='akkord'){blick('links');griffzeigen(griff)}
 await sag(n,ziel.tipp,'korrektur');
 griffzeigen();
 if(e&&ziel.feld!==null){
   const teil=FokusMeister.ausschnitt(e,kurs.chords,bpm,ziel.feld);
   if(teil){
     kopf('Hör genau hin','Zwei Schläge',kurs.title,ziel.tipp);
     await spielen(n,teil,e.gruppe==='technik'?'links':'rechts');
   }
 }
}
function messart(griff){
 return !kurs.kapo&&P.formen[griff]&&['einmal','easy','pop','funk'].includes(kurs.pattern)&&!kurs.eigen?'akkord':'rhythmus';
}
async function stunde(n,bericht,sofort=false){
 let treffer=0,durch=0;
 const geuebt=new Set();
 const ziel=kurs.n===undefined?kurs.chords.length-takt:6;
 while(durch<ziel){
   pruefen(n);
   const griff=kurs.chords[takt];
   const typ=messart(griff);
   // Wenn das Lied denselben Griff wiederholt, ist das schon eine Wiederholung.
   const motiv=kurs.pattern+'-'+griff;
   const bekannt=geuebt.has(motiv);
   const soll=rueckkehr?2:bekannt?1:wiederholungen;
   let serie=0,stille=0,versuch=0,fehlerzahl=0;
   do{
     const plan=uebeplan();
     versuch++;
     rundeninfo=versuch<=soll?'Runde '+versuch+'/'+soll:'Extra '+(versuch-soll)+'/2';
     await vormachen(n,plan,!bekannt&&versuch===1&&!sofort);
     meldung('Korrektur');
     kopf('Du bist dran',P.istBeat(kurs.pattern)?'Dein Rhythmus':griff+' · '+bpm+' BPM',runde());
     if(ansage&&(versuch===1&&!bekannt||versuch===soll&&!ohr.aktiv)){
       await sag(n,kurz((durch+versuch)%2?'einsatz':'jetztDu','Jetzt du.'));
     }
     const r=await schueler(n,plan,typ);
     if(!r)continue;
     const unklar=typ==='akkord'&&r.akkord==='?';
     const ok=!unklar&&r.quote>=.8&&r.anzahl>0;
     if(r.anzahl&&!unklar){
       const rat=typ==='akkord'&&r.akkord!==griff?AkkordOhr.tipp(griff,r.akkord):r.hinweis;
       bericht.notiere(ok,rat||erklaerung());
     }
     if(!ok){
       serie=0;fehlerzahl++;
       stille=r.anzahl&&!unklar?0:stille+1;
       if(stille>=2||fehlerzahl>=3||versuch>=soll+2){
         if(unklar&&r.anzahl)return 'Griff noch unklar. Lass die Saiten einzeln klingen. Diese Runde bleibt ohne Wertung.';
         kopf('Kurze Pause',stille>=2?'Ich warte auf dich':'Bleib bei dieser Stelle');
         await sag(n,stille>=2?'bereit':typ==='akkord'?'griff1':'rhythmus4','langsam');
         return stille>=2?'Weiterüben, sobald du bereit bist.':'Diese Stelle bleibt zum Weiterüben offen.';
       }
       if(rueckkehr&&versuch===soll)break;
       await fehler(n,r,griff,typ);
       continue;
     }
     treffer++;serie++;bild.freuen();
     kopf('Rückmeldung',r.treffer+' von '+plan.hits.length+' im Takt',
      typ==='akkord'?griff+' erkannt · '+bpm+' BPM':'Timing · '+bpm+' BPM');
     if(versuch>=soll||serie===1){
       const lob=versuch<soll?'passt':typ==='rhythmus'&&r.quote===1?'genau':treffer%2?'gut':'sitzt';
       await sag(n,kurz(lob,'Gut gespielt.'),'lob');
     }else await warten(n,410);
     if(automatik&&!rueckkehr&&bpm<kurs.bpm&&serie>=2)bpm=Math.min(kurs.bpm,bpm+3);
   }while(versuch<soll||!rueckkehr&&ohr.aktiv&&fehlerzahl&&serie<2&&versuch<soll+2);
   if(rueckkehr)return treffer===2?'Jetzt zurück ins Stück. Behalte das gleiche Spielgefühl.':
     !ohr.aktiv?'Ohne Bewertung mitgespielt.':'Weiter geht es an deiner letzten Stelle.';
   if(ohr.aktiv&&fehlerzahl&&serie<2)return 'Einmal hat es geklappt. Beim nächsten Mal festigen wir diesen Takt.';
   geuebt.add(motiv);durch++;rundeninfo='';sofort=false;
   const letzter=takt+1===kurs.chords.length;
   if(letzter&&kurs.chords.length>1){
     kopf('Zusammenspielen','Das ganze Stück',kurs.title);
     if(ansage)await sag(n,'ganz','freude');
     text('Text','Spiel mit mir. Wir bleiben bei '+bpm+' BPM.');
     await spielen(n,P.plan(kurs,0,bpm,kurs.chords.length),'lehrer');
   }
   const fertig=letzter&&(kurs.n===undefined||kurs.n===P.anzahl-1);
   const geschafft=kurs;
   weiter();
   if(fertig||durch===ziel)return treffer?naechsterTipp(geschafft):'Ohne Bewertung mitgespielt.';
 }
}
function naechsterTipp(kurs){
 if(P.istBeat(kurs.pattern))return 'Lass die leisen Schläge noch leiser werden. Bleibt der Puls gleich?';
 if(P.istPlektrum(kurs.pattern))return 'Bleib mit der Spitze dicht an der Saite. Klingen Auf- und Abschlag gleich laut?';
 if(kurs.pattern==='wechselschlag')return 'Achte auf den Saitenwechsel. Beginne jede neue Saite mit dem Zeigefinger.';
 if(kurs.pattern==='wechselbass')return 'Spiele eine Runde nur den Bass. Setze dann die hohen Töne dazwischen, ohne den Daumen zu beschleunigen.';
 if(P.istZupfen(kurs.pattern))return 'Lass den Daumen leise spielen und hör auf die Melodie darüber.';
 if(kurs.chords.length>1)return 'Hör beim Wechsel auf den letzten Ton. Klingt er bis kurz vor die nächste Eins?';
 return 'Löse die Greifhand kurz und greif den Akkord noch einmal, ohne hinzusehen.';
}
let kursstimme;
function stimmeLaden(){
 if(window.FokusKursstimme||window.FokusPortabel)return;
 if(!kursstimme)kursstimme=new Promise(fertig=>{
   const script=document.createElement('script');
   const url=document.querySelector('script[data-kursstimme]')?.dataset.kursstimme;
   if(!url){fertig();return}
   script.src=url;
   script.onload=script.onerror=()=>fertig();
   document.head.append(script);
 });
 return kursstimme;
}
async function erklaeren(n){
 const e=FokusMeister.finde(kurs.et);
 const langsam=FokusEtueden.plan(e,kurs.chords,Math.max(40,Math.round(bpm*.75)));
 const ansicht=e.gruppe==='technik'?'links':'rechts';
 bild.griff(kurs.chords[0]);
 kopf('Erklärung',e.titel,'Worauf es ankommt');
 await sag(n,e.warum);
 blick(ansicht);kopf('Technik',kurs.chords.join(' → '),e.titel);
 await sag(n,e.technik,'langsam');
 const tempoText='Langsam · '+Math.round(30/langsam.step)+' BPM';
 kopf('Ich spiele vor',tempoText,e.titel+' · '+tempoText,legende(e));
 await spielen(n,langsam,ansicht);
 kopf('Hörvergleich',e.titel,'Deine Selbstkontrolle');
 await sag(n,e.kontrolle);
 kopf('Ich spiele vor',kurs.chords.join(' → '),stelle(),legende(e));
 await spielen(n,meisterPlan(),ansicht);
 return e.kontrolle;
}
function meister(quelle=kurs,gruppe,vertiefen=false){
 stimmeLaden();
 blatt('Fortgeschritten');
 const punkt=FokusMeister.wiederaufnahme();
 if(punkt){
   const b=taste('Stelle festigen',()=>starten('lernen',{ziel:{...punkt,lektionNr}}));
   b.id='fmMerken';
   element('small',punkt.kurs.title+' · Takt '+(punkt.feld<8?1:2),b);
 }
 FokusMeister.auswahl(el('Inhalt'),quelle,quelle===kurs?takt:0,(k,tempo,erklaerung=false)=>{
   auswahl(k);bpm=tempo;starten(erklaerung?'vertiefen':'lernen');
 },gruppe,vertiefen);
}
function meisterPlan(){
 return FokusEtueden.plan(FokusMeister.finde(kurs.et),kurs.chords,bpm);
}
function liveHinweis(plan,t){
 if(!Number.isFinite(t)||kurs.pruefung&&!endlos)return;
 const i=Math.max(0,Math.min(15,Math.round(t/plan.step)));
 const zelle=el('Takt').querySelectorAll('span')[i];
 if(!zelle)return;
 const ms=Math.round((t-plan.step*i)*1000),pause=plan.pat[i]==='.';
 const drin=!pause&&Math.abs(ms)<=Math.min(60,plan.step*220);
 zelle.classList.add(drin?'fmGut':'fmFehlt');
 const ort='Takt '+(i<8?'1':'2')+' · Schlag '+(1+Math.floor(i%8/2))+(i%2?' und':'');
 meldung('Korrektur',pause?'Pause · '+ort:drin?'Im Puls · '+ort:ort+' · '+Math.abs(ms)+' ms '+(ms<0?'früh':'spät'));
}
function legende(e){
 return e.gruppe==='finger'?'p Daumen · i Zeige · m Mittel · a Ring':'↓ abwärts · ↑ aufwärts · Punkt = Pause';
}
async function meistern(n,bericht,sofort){
 const e=FokusMeister.finde(kurs.et),test=kurs.pruefung;
 const soll=rueckkehr?2:test?3:wiederholungen;
 if(test)bpm=e.bpm;
 const griff=e.gruppe==='technik';
 const blick=griff?'links':'rechts';
 let serie=0,erfolge=0,stille=0,messungen=0,letzter='',schwach=null;
 bild.griff(kurs.chords[0]);
 if(!sofort&&!test){
   kopf('Dein Ziel',e.titel,stelle());
   if(!FokusMeister.bestwert(kurs))await sag(n,e.warum);
   await sag(n,e.tipp);
 }
 for(let rundeNr=1;rundeNr<=soll;rundeNr++){
   pruefen(n);
   const plan=meisterPlan();
   rundeninfo=(test?'Prüfung ':'Runde ')+rundeNr+'/'+soll;
   if(!test||rundeNr===1){
     kopf('Ich spiele vor',kurs.chords.join(' → '),runde(),legende(e));
     await spielen(n,plan,blick);
   }
   if(rundeNr===1&&ansage)await sag(n,kurz('einsatz','Dein Einsatz.'));
   const r=await schueler(n,plan,'rhythmus');
   if(!r)continue;
   const wert=FokusMeister.ergebnis(kurs,plan,r);
   if(wert.art==='versatz'){
     kopf('Toncheck',wert.kurz,runde(),wert.rat);
     if(!test)await sag(n,wert.rat);
     return wert.kurz+' · '+wert.rat+' Diese Runde bleibt ohne Wertung.';
   }
   if(wert.art==='unklar'){
     serie=0;letzter=wert.kurz+' · Ohne Wertung.';
     if(!test){
       kopf('Ohne Wertung',wert.kurz,runde(),wert.rat);
       await sag(n,wert.rat);
     }
     continue;
   }
   if(!wert.anzahl){
     if(++stille===2)return 'Kein klarer Anschlag. Die Stelle bleibt für dich bereit.';
   }else{
     FokusMeister.merken(kurs,bpm,wert);
     stille=0;messungen++;bericht.notiere(wert.ok,wert.kurz+'. '+wert.rat,wert.fehlerIndex);
   }
   if(wert.ok){
     erfolge++;serie++;
     if(!test||erfolge===soll)FokusMeister.verbuchen(kurs,bpm);
     letzter=wert.kurz;
     if(test)continue;
     bild.freuen();kopf('Im Puls',wert.kurz,runde());
     if(automatik&&serie>=2&&bpm<e.bpm&&rundeNr<soll){
       bpm=Math.min(e.bpm,bpm+4);speichern();
       await sag(n,'Zweimal sauber. Jetzt bei '+bpm+' Schlägen pro Minute.','lob');
       serie=0;
     }else await sag(n,kurz(serie===1?'gut':'sitzt','Das passt.'),'lob');
   }else{
     serie=0;schwach=wert;letzter=wert.kurz;
     if(test)continue;
     kopf('Mein Tipp',wert.kurz,runde());
     await sag(n,wert.rat,'korrektur');
     if(wert.art==='stille'||wert.art==='versatz')continue;
     const teil=wert.fehlerIndex!==null&&FokusMeister.ausschnitt(e,kurs.chords,bpm,wert.fehlerIndex);
     if(automatik&&!rueckkehr){bpm=tempo(bpm-6);speichern()}
     if(teil){
       kopf('Zeitlupe',teil.hits.length?'Zwei Schläge mit Klick':'Nur der Klick',wert.kurz,wert.rat);
       await spielen(n,teil,blick);
     }
   }
 }
 rundeninfo='';
 if(!messungen)return 'Ohne Wertung. Übe beide Takte noch einmal oder wähle die nächste Aufgabe.';
 if(test){
   kopf('Prüfung',erfolge+' von '+soll+' Durchgängen',stelle());
   if(schwach)await sag(n,schwach.rat,'korrektur');
   else if(erfolge===soll){bild.freuen();await sag(n,kurz('sitzt','Das sitzt.'),'lob')}
   const detail=schwach?schwach.kurz+' · '+schwach.rat:messungen<soll?'Die Messung war unvollständig.':letzter;
   return 'Prüfung · '+erfolge+' von '+soll+' Runden im Ziel. '+detail;
 }
 return erfolge===messungen?e.kontrolle:letzter;
}
// Beim Nachspielen bleibt die Stelle im selben Tempo. Die zwei Klicks
// kommen nur vor der Antwort. Eine Prüfung wird dabei nie gewertet.
async function hoerenSpielen(n){
 const e=FokusMeister.finde(kurs.et),griff=kurs.chords[takt];
 const plan=e?meisterPlan():uebeplan();
 const typ=e?'rhythmus':messart(griff);
 const uebung={...kurs,pruefung:false};
 let zuletzt='';
 for(let nr=1;;nr++){
   pruefen(n);
   rundeninfo='Hören · '+nr;
   if(e){
     bild.griff(griff);
     kopf('Ich spiele vor',kurs.chords.join(' → '),runde(),legende(e));
     await spielen(n,plan,e.gruppe==='technik'?'links':'rechts');
   }else await vormachen(n,plan,false);
   rundeninfo='Nachspielen · '+nr;
   if(nr===1&&ansage)await sag(n,kurz('einsatz','Dein Einsatz.'));
   const r=await schueler(n,plan,typ);
   pruefen(n);
   if(!r)continue;
   if(!r.anzahl){
     kopf('Noch einmal','Kein klarer Anschlag',runde(),'Ohne Wertung');
     await warten(n,700);
     continue;
   }
   const wert=e?FokusMeister.ergebnis(uebung,plan,r):null;
   const gut=wert?wert.ok:r.quote>=.8;
   if(!['versatz','unklar'].includes(wert?.art)&&!(typ==='akkord'&&r.akkord==='?')){
     messen(gut);
     if(e)FokusMeister.merken(uebung,bpm,wert);
   }
   if(gut){
     zuletzt='';bild.freuen();
     kopf('Im Puls',wert?.kurz||r.treffer+' von '+plan.hits.length+' im Takt',runde());
     await warten(n,750);
   }else{
     const tipp=wert?.rat||r.hinweis||'Achte auf den ersten Schlag.';
     kopf('Mein Tipp',wert?.kurz||'Hör noch einmal hin',runde(),tipp);
     if(ansage&&zuletzt!==tipp)await sag(n,tipp,'korrektur');
     else await warten(n,1600);
     zuletzt=tipp;
   }
 }
}
// Eine Zwischenübung verändert weder den Song noch die gespeicherte Taktposition.
function wechselStart(chords=P.wechselPaar(kurs.chords,takt),tempo=bpm,kapo=kurs.kapo){
 return starten('wechsel',{chords,bpm:tempo,kapo});
}
async function wechselUeben(n,bericht){
 const [von,nach]=kurs.chords,hinweis=P.wechsel(von,nach,emZeige);
 const plan=P.plan(kurs,0,bpm,2);
 plan.pat=plan.pat.repeat(2);
 bild.griff(nach);blick('links');griffzeigen(nach,hinweis.bleibt);
 kopf('Greifhand',kurs.title,stelle());
 await sag(n,hinweis.tipp);
 griffzeigen();
 let fazit=kurs.title+' · Ohne Wertung. Lass jeden Griff vier Schläge klingen.';
 for(let nr=1;nr<=2;nr++){
   rundeninfo='Wechsel '+nr+'/2';
   bild.griff(von);
   kopf('Ich spiele vor',kurs.title,runde(),'Je ein Abschlag auf die Eins. Zähl bis vier und wechsle.');
   await spielen(n,plan,'links');
   const r=await schueler(n,plan,'rhythmus');
   if(!r)continue;
   const wert=FokusMeister.ergebnis(kurs,plan,r);
   const neutral=['versatz','stille','unklar'].includes(wert.art);
   if(!neutral)bericht.notiere(wert.ok,wert.kurz+'. '+wert.rat,wert.fehlerIndex);
   if(wert.ok)bild.freuen();
   fazit=wert.kurz+'. '+wert.rat+(neutral?' Ohne Wertung.':'');
   kopf(neutral?'Ohne Wertung':wert.ok?'Im Puls':'Mein Tipp',wert.kurz,runde(),wert.rat);
   if(ansage)await sag(n,wert.rat,wert.ok?'lob':'korrektur');
   else await warten(n,wert.ok?950:2400);
 }
 return fazit;
}
// Eine kurze Vorführung unabhängig von Mikrofon und automatischer Bewertung.
async function kompakt(n){
 const g=kurs.chords[takt],perkussion=P.istBeat(kurs.pattern);
 const teil=tempo(Math.round(bpm*.68));
 const langsam=P.plan(kurs,takt,teil),normal=P.plan(kurs,takt,bpm);
 const ziel=perkussion?kurs.title:g;
 bild.griff(perkussion?'M':g);
 kopf('1 / 3 · Hinhören',ziel,stelle(),erklaerung());
 await spielen(n,normal,'lehrer');
 kopf('2 / 3 · Bewegung',ziel,teil+' BPM',erklaerung());
 if(ansage)await sag(n,erklaerung(),'langsam');
 await spielen(n,langsam,'rechts');
 rundeninfo='3 / 3 · Jetzt du';
 if(ansage)await sag(n,kurz('einsatz','Nach zwei Klicks bist du dran.'));
 await schueler(n,normal,'rhythmus');
 return 'Noch einmal im Wechsel mit Daniel? Wähle «Hören & nachspielen».';
}
function fortsetzen(){
 return starten(endlos?'wiederholen':'lernen');
}
async function starten(modus='lernen',daten){

 ende();filmZu();fenster.close();
 const n=nummer,bericht=bilanz();
 if(modus==='wechsel'){
   rueckkehr=position();
   auswahl({...daten,title:daten.chords.join(' → '),pattern:'einmal',wechsel:true});
 }else if(daten?.ziel){
   const ziel=daten.ziel;
   rueckkehr=position();
   kurs={...ziel.kurs,pruefung:false};takt=ziel.takt;lektionNr=ziel.lektionNr;
   bpm=automatik?tempo(ziel.bpm-6):ziel.bpm;
 }
 endlos=modus==='wiederholen';
 // Auch beim sofortigen Wechsel zu „Zu schnell?“ die richtige Übung kennen.
 if(!rueckkehr&&['lernen','wiederholen','vertiefen'].includes(modus))speichern(endlos?'echo':'takt');
 ansicht=modus;laeuft=true;knopf('Pause',true);
 kopf('Deine Stunde',kurs.title);
 try{
   const ton=bereit();
   const mit=modus==='stimmen'||modus==='idee'||(modus==='lernen'||modus==='wechsel'||endlos)&&mikro;
   const verbindung=mit?ohr.start().catch(()=>false):false;
   if(mit)text('Text','Du kannst dein Mikrofon zum Nachspielen freigeben.');
   await ton;pruefen(n);
   if(mit){
     const ok=await verbindung;pruefen(n);
     if(!ok){mikro=false;hinweis('Kein Mikrofon. Du kannst ohne Bewertung mitspielen.')}
   }
   mikroText();
   if(kurs.et&&!endlos&&['lernen','vertiefen'].includes(modus)){
     await Promise.race([stimmeLaden(),new Promise(ok=>setTimeout(ok,1500))]);pruefen(n);
   }
   let fazit='';
   if(modus==='wechsel')fazit=await wechselUeben(n,bericht);
   else if(modus==='vertiefen'){
     fazit=await erklaeren(n);
   }else if(modus==='begriff'){
     kopf('Guitar English',daten[0],'Englisch hören');
     await sag(n,daten[0],'englisch');
     kopf('Daniel erklärt',daten[0],'Auf Deutsch');
     await sag(n,daten[1]);fazit=daten.join(' · ');
   }else if(endlos){
     await hoerenSpielen(n);
   }else if(modus==='idee'){
     if(ohr.aktiv){
       kopf('Deine Idee','Spiel mir einen Takt vor','Ein Griff · sechs Sekunden');
       await sag(n,'Spiel einen Rhythmus zweimal mit demselben Griff. Ich höre zu.');
       bild.zuhoeren(true);text('Zustand','Ich höre zu');text('Text','Jetzt spielen …');
       const r=await ohr.hoere({typ:'frei',dauer:6,onTon:t=>{
         if(n===nummer&&t.akkord!=='?')meldung('Korrektur','Gehört · '+t.akkord);
       }});
       pruefen(n);bild.zuhoeren(false);meldung('Korrektur');
       const k=!r.abbruch&&P.hoerprobe(r.zeiten,(_t,_bis,i)=>r.griffe?.[i]);
       if(k){
         auswahl({...k,title:'Dein Rhythmus'});speichern();
         fazit=await stunde(n,bericht);
       }else fazit='Ich brauche zwei deutliche Anschläge. Versuch es mit einem einzigen Griff.';
     }else fazit='Für deinen eigenen Rhythmus brauche ich das Mikrofon oder eine Tondatei.';
   }else if(modus==='stimmen')await stimmen(n,true);
   else if(modus==='antwort'){
     kopf('Daniel antwortet','Deine Frage',kurs.title);
     await sag(n,daten);fazit=daten;
   }else if(modus==='kompakt'){
     fazit=await kompakt(n);
   }else if(modus==='ganz'){
     await sag(n,kurs.chords.length>1?'ganz':'vormachen');
     text('Text',kurs.et?FokusMeister.finde(kurs.et).ziel:erklaerung());
     await spielen(n,kurs.et?meisterPlan():P.plan(kurs,0,bpm,kurs.chords.length),'lehrer');
   }else{
     if(daten?.ziel)await einstieg(n,daten.ziel);
     const sofort=!!(daten?.sofort||daten?.ziel);
     fazit=kurs.et?await meistern(n,bericht,sofort):await stunde(n,bericht,sofort);
   }
   pruefen(n);
   pause();
   if(fazit)text('Text',fazit);
   bericht.zeige();
 }catch(e){
   if(n!==nummer||e===abbruch)return;
   console.warn('Gitarrenstunde',e);pause();
   hinweis('Der Ton ist unterbrochen. Tippe auf Weiterüben, um die Stelle neu zu starten.');
 }
}
function wahl(k){
 auswahl(k);fortgesetzt=true;starten();
}
function filmZu(){
 el('Video').querySelector('iframe')?.remove();el('Video').hidden=true;el('Puls').hidden=true;
}
function video(q){
 filmZu();
 const frame=document.createElement('iframe');
 frame.referrerPolicy='strict-origin-when-cross-origin';
 frame.title='YouTube · Übeabschnitt';frame.allowFullscreen=true;
 frame.src='https://www.youtube-nocookie.com/embed/'+q.video+'?playsinline=1&start='+q.start;
 el('Video').append(frame);el('Video').hidden=false;
 const taps=[],knopf=el('Puls');
 knopf.hidden=false;knopf.textContent='Viermal im Puls tippen';
 knopf.onclick=()=>{
   const jetzt=performance.now();
   if(taps.length&&jetzt-taps.at(-1)>1650)taps.length=0;
   if(taps.length&&jetzt-taps.at(-1)<250)return;
   taps.push(jetzt);knopf.textContent=taps.length+' / 4 · im Puls tippen';
   if(taps.length<4)return;
   const abstand=taps.slice(1).map((x,i)=>x-taps[i]).sort((a,b)=>a-b);
   // Der Median lässt einen vorgezogenen oder verspäteten Tipp zu.
   const puls=tempo(Math.round(60000/abstand[1]));
   wahl({...P.lesen('Pop'),title:'Dein Videopuls',bpm:puls,tip:'Dein getipptes Tempo. Wir üben dazu ein eigenes Schlagmuster in E-Moll.'});
 };
}
function element(tag,t,ziel=el('Inhalt')){
 const a=document.createElement(tag);a.textContent=t;ziel.append(a);return a;
}
function taste(t,fn,klasse=''){
 const b=element('button',t);
 b.className=klasse;b.onclick=fn;return b;
}
let tikZu;
function tikEnde(){tikZu?.();tikZu=null}
fenster.addEventListener('close',()=>{if(!fenster.open)tikEnde()});
let menueZurueck,menueAufraeumen;
function menueEnde(){
 menueAufraeumen?.();menueAufraeumen=null;menueZurueck=null;
 fenster.classList.remove('fOptionen');
 el('MenueZurueck').hidden=true;text('Gespeichert','');
}
el('MenueZurueck').onclick=()=>menueZurueck?.();
fenster.addEventListener('cancel',e=>{
 if(menueZurueck){e.preventDefault();menueZurueck()}
});
function blatt(t){
 if(schritte?.spielt)einzelnStop();
 if(menueAufraeumen)stimme?.stopp();
 menueEnde();tikEnde();
 if(laeuft||aufnahme)pause();
 filmZu();text('FensterTitel',t);el('Inhalt').replaceChildren();
 if(!fenster.open)fenster.showModal();
 fenster.scrollTop=0;
}
let dateiStart=0;
function datei(ab=0){
 dateiStart=Number.isFinite(ab)?ab:0;
 fenster.close();el('Datei').click();
}
async function ladeLink(url,suno=false,start=0){
 fenster.close();ende();filmZu();
 laeuft=true;knopf('Abbrechen');
 kopf('Deine Aufnahme',suno?'Ich prüfe die Freigabe':'Ich lade die Tondatei',new URL(url).hostname);
 const n=nummer,ursprung=url;
 let titel='';
 const fehler=code=>{
   if(n!==nummer)return;
   pause();link(ursprung,typeof code==='string'?code:true);
 };
 try{
   await bereit();pruefen(n);
   if(suno){
     const abbruch=new AbortController();
     quelle={terminate:()=>abbruch.abort()};
     const timer=setTimeout(()=>abbruch.abort(),12000);
     let res;
     try{
       res=await fetch('/api/gitarre-suno',{method:'POST',headers:{'Content-Type':'application/json'},
         body:JSON.stringify({link:url}),signal:abbruch.signal});
     }finally{clearTimeout(timer)}
     if(!res.ok)throw Error();
     const data=await res.json();pruefen(n);
     if(typeof data.audio!=='string'||!/^https:\/\/cdn[12]\.suno\.ai\/[a-f0-9-]{36}\.(?:mp3|wav)$/.test(data.audio))throw Error();
     url=data.audio;titel=String(data.titel||'Suno').slice(0,80);
     kopf('Deine Aufnahme','Ich lade die Tondatei',titel);
   }
   const worker=quelle=new Worker(Songlink.worker);
   worker.onerror=fehler;
   worker.onmessage=({data})=>{
     if(worker!==quelle)return;
     if(data?.file)einlesen(data.file,titel,start,ursprung);else fehler(data?.fehler);
   };
   worker.postMessage({url,max:60*1024*1024});
   warten(n,45000).then(()=>fehler('zeit'),()=>{});
 }catch{fehler()}
}
function link(s,fehler=false,direkt=false){
 let q;
 try{q=Songlink.lesen(s)}catch{hinweis('Dieser Link ist unvollständig. Ein Songtitel geht auch.');return}
 if(q.dienst==='facebook.com'){
   blatt('Mit Facebook üben');
   const a=element('a','Original auf Facebook öffnen ↗');
   a.href=q.url;a.target='_blank';a.rel='noopener noreferrer';a.id='fFacebook';
   element('p','Für Tempo und Akkorde braucht Daniel den Ton. Wähle einen kurzen Clip mit Ton oder spiele ihn auf einem zweiten Gerät ab.');
   aufnahmeWahl();
   element('h3','Ohne Aufnahme');
   taste('Daniels eigene Kurzlektion',()=>kurzWahl(()=>link(q.url)),'fSekundaer');
   return;
 }
 if(q.dienst==='tiktok.com'){
   blatt('Mit TikTok üben');
   tikZu=FokusTikTok.zeigen(q,{
     box:el('Inhalt'),fenster,wahl,datei:()=>datei(),teilen:ausschnitt.teilen,
     lernen:f=>{fenster.close();einlesen(f,'TikTok · Ausschnitt')}
   });
   return;
 }
 const suno=q.dienst==='suno.com'&&/^\/(?:s|song)\//.test(new URL(q.url).pathname);
 const quelle=suno?'https://suno.com'+new URL(q.url).pathname:q.datei;
 // Nur eine ausdrückliche Eingabe startet den Download. Ein geteilter
 // Seitenaufruf allein darf keine beliebige Adresse aufrufen.
 if(quelle&&direkt&&!fehler&&!window.FokusPortabel){ladeLink(quelle,suno,q.start);return}
 const dienst=q.video?'YouTube':suno?'Suno':q.dienst||new URL(q.datei).hostname;
 blatt(dienst+' · Song lernen');
 if(fehler)element('p',typeof fehler==='string'?Songlink.fehler(fehler):'Die Tonspur ist hier nicht lesbar. Du kannst eine Aufnahme verwenden.');
 if(quelle&&!window.FokusPortabel&&!fehler){
   taste('Ton analysieren',()=>ladeLink(quelle,suno,q.start),'fHaupt').id=suno?'fSunoLaden':'fLinkLaden';
 }else if(!fehler)element('p',dienst+' gibt die Tonspur hier nicht direkt frei. Wähle eine Aufnahme für Tempo und Akkorde.');
 if(q.video){
   if(q.video==='uJJTvSQGmBQ'&&!q.start&&!/[?&#](?:t|start)=/.test(s))q.start=150;
   q.url='https://www.youtube.com/watch?v='+q.video+'&t='+q.start+'s';
 }
 aufnahmeWahl(q.start||0);
 if(q.video){
   const zeit=Math.floor(q.start/60)+':'+String(q.start%60).padStart(2,'0');
   taste('Video ab '+zeit+' ansehen',()=>{
     fenster.close();video(q);
     kopf('Dein Video','Finde den Puls','YouTube · '+zeit,'Tippe viermal im Takt. Dann üben wir dazu ein eigenes Schlagmuster.');
   });
 }
 const a=element('a','Original öffnen ↗');a.href=q.url||q.datei;a.target='_blank';a.rel='noreferrer noopener';
}
function aufnahmeWahl(start=0){
 taste('Audio oder Video wählen',()=>datei(start),'fHaupt').id='fDateiDirekt';
 const box=el('Inhalt');
 let tabZu;
 const mikroZu=FokusHoerprobe.zeige(box,file=>{fenster.close();einlesen(file,'Mikrofon · Ausschnitt')});
 tikZu=()=>{mikroZu();tabZu?.()};
 if(navigator.mediaDevices?.getDisplayMedia&&window.MediaRecorder){
   const b=taste('Ton aus anderem Tab',()=>{
     b.disabled=true;
     const mikro=el('hStart');
     if(mikro)mikro.disabled=true;
     tabZu=ausschnitt.teilen(file=>{fenster.close();einlesen(file,'Tab-Ton')},(msg,stop,wartet)=>{
       info.textContent=msg;
       b.disabled=!!wartet;
       if(!stop&&!wartet&&mikro)mikro.disabled=false;
       if(stop){b.textContent='Jetzt auswerten';b.onclick=()=>{b.disabled=true;stop()}}
     });
   });
   const info=element('p','');info.setAttribute('role','status');
 }
}
async function einlesen(f,titel='',start=0,ursprung=''){
 if(!f)return;
 ende();filmZu();const n=nummer;
 if(f.size>60*1024*1024){pause();hinweis('Wähle einen kurzen Ausschnitt bis 60 MB.');return}
 laeuft=true;knopf('Abbrechen');
 kopf('Lokale Analyse','Ich suche Puls und Akkorde','Die Aufnahme bleibt auf deinem Gerät');
 try{
   await bereit();pruefen(n);
   const daten=await f.arrayBuffer();pruefen(n);
   const ton=await kontext.decodeAudioData(daten);pruefen(n);
   if(!ton.duration||ton.duration<.35)throw Error();
   ausschnitt.neu(ton,f,titel||f.name.replace(/\.[a-z0-9]{2,5}$/i,'')||'Mein Lied',start);
 }catch(e){
   if(e===abbruch||n!==nummer)return;
   pause();if(ursprung){link(ursprung,'format');return}
   hinweis('Die Aufnahme konnte ich nicht lesen. Wähle eine MP3- oder WAV-Datei mit hörbarem Ton.');
 }
}
function spielweiseStart(k,einzeln,modus='lernen'){
 menueEnde();auswahl(k);fortgesetzt=true;
 if(einzeln){speichern('einzeln',0);schrittStart(false,false,0)}
 else{
   if(modus==='ganz'||modus==='kompakt')speichern('takt');
   starten(modus);
 }
}
function zupfen(pick=false,queen=false,zurueck){
 Z.auswahl({optionen,element,taste,zurueck,aufräumen:fn=>menueAufraeumen=fn,start:spielweiseStart},pick,queen);
}
function kurzWahl(zurueck){
 optionen('Kurzlektion',zurueck);
 element('p','Ein Takt in drei Schritten. Daniel spielt vor, zeigt die Schlaghand langsam und zählt für dich ein. Ohne Mikrofon.');
 for(const [name,art] of [['Zupfen','wechselbass'],['Plektrum','saitensprung'],['Folk','folk'],['Percussion','backbeat']]){
   const k=P.lesen(art);
   zeile('Kurz'+art,name,k.title+' · '+k.bpm+' BPM','note',()=>spielweiseStart(k,false,'kompakt'));
 }
}
let letzteUebung;
function bibliothek(zurueck,filter){
 FokusKatalog.oeffnen({optionen,element,zurueck,filter,
   bereit:async()=>{await bereit();return ohr},
   aufraeumen:fn=>menueAufraeumen=fn,
   extern:(e,zurListe)=>{
     const gross=e.id.startsWith('kurs-');
     fenster.close();
     verlassen(!gross,true);
     const rueckweg=()=>{if(root.hidden)oeffnen();zurListe()};
     if(!e.oeffnen(rueckweg))rueckweg();
   },
   anpassen:zurListe=>Z.anpassen({optionen,element,taste,zurueck:zurListe,start:spielweiseStart},kurs,bpm),
   start:(k,tempo,ort)=>{
     letzteUebung={kurs:k,ort};
     if(k.n===0){auswahl(k);speichern('einzeln',0);schrittStart(true,false,0)}
     else if(k.et){auswahl(k);bpm=tempo;starten('lernen')}
     else spielweiseStart(k,k.pattern==='zupfen'||k.title.startsWith('Bohemian Rhapsody'));
   }});
}
function anpassen(){
 Z.anpassen({optionen,element,taste,zurueck:menue,start:spielweiseStart},kurs,bpm);
}
function auswahlBlatt(gesucht=''){
 blatt('Was möchtest du spielen?');
 if(gesucht){
   const titel=gesucht.replace(/^(?:ich (?:will|möchte)|zeig mir|spiel mir|spiele?|lerne?)\s+/i,'').replace(/\s+(?:spielen lernen|lernen|üben|spielen)$/i,'');
   text('FensterTitel',titel.slice(0,52)||'Song lernen');
   element('p','Dazu kenne ich die Griffe noch nicht. Mit dem Ton kann ich Tempo und Akkorde schätzen.');
   taste('Link einfügen',()=>{fenster.close();wunschfeld(true,true);fuellung()});
   aufnahmeWahl();return;
 }
 taste('Ganze Songs vorspielen',()=>songWahl(true),'fHaupt');
 if(ausschnitt.vorhanden())taste('Zur Songstelle',ausschnitt.oeffnen);
 taste('Songlink einfügen',()=>{fenster.close();wunschfeld(true,true)});
 taste('Audio oder Video wählen',()=>datei(),'fHaupt');
 taste('Zupfen & Plektrum',()=>zupfen(false,false,()=>auswahlBlatt()),'fLied');
 element('h3','Vereinfachte Liedbegleitungen');
 taste('Bohemian Rhapsody · 4 Takte',()=>zupfen(false,true,()=>auswahlBlatt()),'fLied');
 for(const lied of P.lieder){
  const b=taste(lied.title,()=>wahl(lied),'fLied');
  const klein=document.createElement('small');klein.textContent=lied.chords.length+' Takte';b.append(klein);
 }
 element('h3','Schritt für Schritt');
 for(let i=0;i<P.anzahl;i++){
   const k=P.lektion(i);taste((i+1)+' · '+k.title,()=>wahl(k),'fLied');
 }
}
function paar(nurStand=false){
 fenster.close();
 // Der Einstieg hat noch kein Takt-Lesezeichen. Ein importierter Schritt
 // lässt den schon vorhandenen Song und seine Messungen unangetastet.
 const exportieren=()=>{
   if(!fortgesetzt)return {ersterGriff:startschritt()};
   const aktuell=passendeStelle();
   return aktuell&&aktuell.art!=='takt'?{...packen(),art:aktuell.art,index:aktuell.index}:packen();
 };
 FokusPaar.open({video:el('Spiegel'),nurStand,exportieren,importieren:d=>{
    if(zahl(d?.ersterGriff,0,3)&&!d.kurs){
      localStorage.setItem(lernort,String(d.ersterGriff));window.DanielAbgleich?.merken();
      if(schritte)schrittEnde();
      schrittStart(true,true);return true;
    }
    if(!laden(d))return false;
    if(schritte)schrittEnde();
    const punkt=gueltigeStelle(d);
    if(einzelEm()&&punkt.art==='einzeln')merken(lernort,String(punkt.index));
    speichern(punkt.art,punkt.index);startseite();return true;
 }});
 if(window.FokusPortabel)document.getElementById('fpZwei').hidden=true;
}
function profilknopf(){
 const profil=window.Schueler;
 const b=el('Profil');
 b.hidden=!profil;
 if(!profil)return;
 b.querySelector('span').textContent=profil.unbenannt?'Profil':profil.name;
 b.dataset.kuerzel=profil.unbenannt?'':Array.from(profil.name)[0].toLocaleUpperCase('de');
 b.title='Profil und Lernstand · '+profil.name;
 b.setAttribute('aria-label',b.title);
}
function zeigeProfil(neu=false){
 if(schritte?.spielt)einzelnStop();
 if(laeuft||aufnahme)pause();
 filmZu();FokusPaar.close();fenster.close();
 const einsteiger=schritte?.anfang||!fortgesetzt;
 const aktuell=passendeStelle();
 const schritt=schritte?.i??(einsteiger?startschritt():aktuell?.index);
 const stelle=einsteiger?'Erster Griff · Schritt '+(schritt+1)+' von 4':
   [kurs.title,positionText(aktuell||position())].filter(Boolean).join('\n');
 const tage=stand.tage.length;
 const messung=stand.runden?((tage?tage+(tage===1?' Übungstag':' Übungstage')+' mit Messung · ':'')+
   stand.sauber+' von '+stand.runden+' Runden im Ziel'):(einsteiger?'E-Moll in deinem Tempo':'Dein Tempo · '+bpm+' BPM');
 const fortfahren=!schritte&&(einsteiger||aktuell?.art==='einzeln');
 window.Schueler?.oeffnen(neu,{
   stelle,messung,tage:stand.tage,verlauf:fruehereStellen(),
   aktion:fortfahren?(einsteiger&&!schritt?'Ersten Griff lernen':'Weiter bei Schritt '+(schritt+1)):'Zurück zu Daniel',
   weiter:fortfahren?()=>schrittStart(einsteiger||einzelEm(),true,schritt):null,sichern:()=>paar(true)
 });
}
function speichernOptionen(){
 const daten={wiederholungen,emZeige,nummern,stimmId,befehlssprache,kamera,automatik,startTempo,startart,saitenAn:person?vorherBrett:konzert?.vorher??saitenAn,geist};
 if(!merken(speicher+'.unterricht',JSON.stringify(daten)))hinweis('Diese Einstellungen gelten bis zum Schliessen.');
}
function fingersatz(mitZeige){
 emZeige=mitZeige;bild?.emZeige?.(emZeige);speichernOptionen();saitenBild();
}
function spracheWaehlen(lang,sichern=true){
 befehlssprache=lang;
 const b=el('Sprache'),en=lang==='en-US';
 b.title=en?'Speak to Daniel · English':'Mit Daniel sprechen · Deutsch';
 b.setAttribute('aria-label',b.title);
 b.dataset.lang=en?'EN':'DE';
 if(sichern)speichernOptionen();
}
function begriffe(vonTon=false){
 if(vonTon===true)optionen('Guitar English',tonOptionen);else blatt('Guitar English');
 element('p','Tippe einen Begriff an. Daniel spricht ihn auf Englisch und erklärt die Technik auf Deutsch. Ohne passende Gerätestimme liest du mit.');
 for(const wort of FokusEnglisch.begriffe)taste(wort[0],()=>starten('begriff',wort));
}
// Ein Blatt pro Thema. Zurück und Escape kommen ohne neues Vorspiel zurück.
function optionen(titel,zurueck){
 blatt(titel);
 fenster.classList.add('fOptionen');
 menueZurueck=zurueck;
 el('MenueZurueck').hidden=!zurueck;
 el('FensterTitel').focus({preventScroll:true});
}
function zeile(id,titel,info,symbol,aktion){
 const b=taste('',aktion,'fEintrag');b.id='f'+id;
 const icon=element('span','',b);icon.className='fSymbol';icon.setAttribute('aria-hidden','true');
 if(symbol)icon.innerHTML='<svg><use href="#'+symbol+'"/></svg>';
 const label=element('span','',b);
 element('strong',titel,label);
 if(info)element('small',info,label);
 return b;
}
function auswahlreihe(titel,werte,wert,waehlen){
 element('h3',titel);
 const reihe=element('div','');reihe.className='fGruppe';
 reihe.setAttribute('role','group');reihe.setAttribute('aria-label',titel);
 for(const [neu,t,id] of werte){
   const b=taste(t,()=>{
     waehlen(neu);
     for(const f of reihe.children)f.setAttribute('aria-pressed',String(f===b));
   });
   if(id)b.id=id;
   b.setAttribute('aria-pressed',String(wert===neu));reihe.append(b);
 }
}
function schalter(id,titel,lesen,umschalten){
 const b=taste(titel,()=>{umschalten();anzeigen()},'fSchalter');
 b.id='f'+id;
 function anzeigen(){b.setAttribute('aria-pressed',String(lesen()))}
 anzeigen();
}
function griffwahl(){
 auswahlreihe('Finger für E-Moll',[[false,'Mittel + Ring','fEm23'],[true,'Zeige + Mittel','fEm12']],emZeige,v=>{
   fingersatz(v);text('SatzText',grifftipp('Em'));
   if(schritte?.anfang){
     schritte.folge=anfangsfolge();
     schrittZeigen(schritte.i,true);
   }
 });
 element('p',grifftipp('Em')).id='fSatzText';
}
function tonOptionen(){
 optionen('Stimme & Ton',()=>menue());
 schalter('Ansage','Daniel spricht',()=>ansage,()=>el('Stimme').click());
 const label=element('label','Stimme');label.htmlFor='fStimmwahl';
 const wahl=element('select','');wahl.id='fStimmwahl';
 function stimmliste(){
   if(!wahl.isConnected)return;
   wahl.replaceChildren(new Option('Daniel · ElevenLabs',''));
   for(const v of FokusStimme.stimmen?.()||[])wahl.add(new Option(v.name+' · '+v.lang,v.id));
   wahl.value=stimmId;
   if(wahl.selectedIndex===-1)wahl.selectedIndex=0;
 }
 stimmliste();
 window.speechSynthesis?.addEventListener?.('voiceschanged',stimmliste);
 menueAufraeumen=()=>window.speechSynthesis?.removeEventListener?.('voiceschanged',stimmliste);
 wahl.onchange=()=>{
   stimme?.stopp();stimmId=wahl.value;stimme?.waehlen?.(stimmId);speichernOptionen();
 };
 const probe=taste('Stimme anhören',async()=>{
   stimme?.stopp();
   const n=nummer;
   try{
     await bereit();
     if(n===nummer&&fenster.open&&probe.isConnected)await stimme.sag(FokusStimme.probe);
   }catch{if(probe.isConnected)probe.textContent='Ton nicht verfügbar'}
 },'fSekundaer');
 probe.id='fProbe';
 const quelle=element('p',el('Stimme').dataset.quelle||'');
 quelle.id='fSprachquelle';quelle.setAttribute('role','status');
 element('p','Daniel nutzt ElevenLabs für feste Ansagen. Fehlt eine Aufnahme, hörst du eine lokale Stimme oder liest den Text.');
 if(schritte){
   element('p','Beim langsamen Vormachen bleibt dein Mikrofon aus.');return;
 }
 schalter('Auswertung','Mein Spiel auswerten',()=>mikro,()=>el('Mikro').click());
 element('p','Das Mikrofon hört erst beim Üben zu. Dein Gitarrenton bleibt auf diesem Gerät.');
 auswahlreihe('Sprache für deine Wünsche',[['de-DE','Deutsch','fLangDE'],['en-US','English','fLangEN']],befehlssprache,spracheWaehlen);
 element('p','Daniel erklärt die Übungen auf Deutsch.');
 taste('Englische Begriffe anhören',()=>begriffe(true),'fSekundaer');
}
function tempoOptionen(){
 optionen('Tempo & Griffe',()=>menue());
 if(kurs.pruefung&&kurs.et){
   element('p','In der Prüfung gelten drei Runden bei '+FokusMeister.finde(kurs.et).bpm+' BPM. Du kannst die gleiche Stelle auch frei üben.');
   taste('Zum freien Üben',()=>{
     kurs={...kurs,pruefung:false};speichern();tempoOptionen();
   },'fHaupt');
   griffwahl();return;
 }
 const kopf=element('h3','Schläge pro Minute');kopf.id='fTempoKopf';
 const wert=element('output','',kopf);
 wert.setAttribute('for','fTempo');
 const leiste=element('div','');leiste.id='fTempoLeiste';
 const regler=element('input','',leiste);
 regler.type='range';regler.id='fTempo';regler.min='40';regler.max='156';regler.step='1';
 regler.setAttribute('aria-label','Tempo in Schlägen pro Minute');
 const minus=taste('−',()=>setzen(bpm-1)),plus=taste('+',()=>setzen(bpm+1));
 minus.setAttribute('aria-label','Ein BPM langsamer');plus.setAttribute('aria-label','Ein BPM schneller');
 leiste.prepend(minus);leiste.append(plus);
 function anzeigen(){
   wert.textContent=bpm+' BPM';
   regler.value=bpm;regler.setAttribute('aria-valuetext',bpm+' Schläge pro Minute');
   minus.disabled=bpm<=40;plus.disabled=bpm>=156;
 }
 function setzen(v){
   bpm=tempo(v);anzeigen();
   if(!fortgesetzt&&kurs.n===0){
     startTempo=bpm;speichernOptionen();
   }else speichern();
   if(!schritte&&(ansicht==='pause'||fortgesetzt))text('Lektion',kurzstand());
 }
 regler.oninput=()=>setzen(regler.valueAsNumber);
 anzeigen();
 taste('Zurück auf '+kurs.bpm+' BPM',()=>setzen(kurs.bpm),'fSekundaer');
 schalter('Automatik','Tempo automatisch anpassen',()=>automatik,()=>{automatik=!automatik;speichernOptionen()});
 auswahlreihe('Durchgänge pro Übung',[[1,'1×'],[2,'2×'],[3,'3×'],[5,'5×']],wiederholungen,v=>{
    wiederholungen=v;speichernOptionen();
 });
 griffwahl();
 const label=element('label','So möchte ich starten');label.htmlFor='fStartart';
 const art=element('select','');art.id='fStartart';
 for(const [k,t] of Object.entries(startarten))art.add(new Option(t,k));
 art.value=startart;
 art.onchange=()=>{
   startart=art.value;speichernOptionen();
   if(ansicht==='start')startseite();
 };
}
function kameraOptionen(){
 optionen('Ansicht & Kamera',()=>menue());
 schalter('Nummern','Fingernummern am Griff',()=>nummern,()=>{
   nummern=!nummern;el('Finger').classList.toggle('aus',!nummern);speichernOptionen();
 });
 if(window.DanielSaiten)schalter('GeistOption','Geisterhand voraus',()=>geist,geistWechsel);
 if(window.DanielSaiten)schalter('SaitenModus','Griffbrett & laufende Tabs',()=>saitenAn,()=>saitenWahl(!saitenAn));
 auswahlreihe('Blick auf die Gitarre',Object.entries(blickwinkel),kamera,k=>{
   kamera=k;handWunsch=null;speichernOptionen();blick('lehrer');
 });
 element('p','Bei „Automatisch“ zeigt Daniel die passende Hand zur Übung.');
 if(document.fullscreenEnabled)taste(document.fullscreenElement?'Vollbild beenden':'Vollbild',async()=>{
   try{
     if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();
     fenster.close();
   }catch{element('p','Vollbild ist hier nicht verfügbar.')}
 },'fSekundaer');
 zeile('Koppeln','Eigene Kamera',window.FokusPortabel?'Als Spiegel nutzen':'Als Spiegel nutzen oder Handy koppeln','person',()=>paar());
}
function stimmgeraet(){
 FokusStimmen.zeigen({element,optionen,
   bereit:async()=>{await bereit();return ohr},
   aufraeumen:fn=>menueAufraeumen=fn,
   ansage:()=>{menueEnde();starten('stimmen')}
 });
}
function werkzeuge(){
 optionen('Übungen',()=>menue());
 zeile('Katalog','Alle '+FokusKatalog.anzahl+' Übungen','Nach Technik und Stufe auswählen','note',()=>bibliothek(werkzeuge));
 zeile('Kurz','Kurzlektion','Vorspielen, Zeitlupe und dein Einsatz','play',()=>kurzWahl(werkzeuge));
 zeile('VonVorn','Mein erster Griff','E-Moll in vier Schritten','neck',()=>schrittStart(true));
 zeile('Zupfen','Zupfen & Plektrum','Einzeltöne, Wechselbass und Ballade','note',()=>zupfen(false,false,werkzeuge));
 zeile('AlleLieder','Lieder & Übungen','Übungen, eigene Datei oder Link','note',()=>auswahlBlatt());
 const griffe=P.wechselPaar(kurs.chords,takt);
 zeile('WechselTrainer','Griffwechsel üben',griffe.join(' → '),'loop',()=>wechselStart(griffe));
 element('h3','Aktuelle Übung');
 const leiste=element('div','');leiste.id='fHauptmenue';
 leiste.append(taste('Hören & nachspielen',()=>starten('wiederholen')),
   taste('Ganz vorspielen',()=>starten('ganz')),taste('Von vorne',()=>{takt=0;starten()}),taste('Weiterüben',fortsetzen));
 element('h3','Mit Mikrofon');
 const mikrofon=element('div','');mikrofon.className='fGruppe';
 mikrofon.append(taste('Gitarre stimmen',stimmgeraet),taste('Hör mir zu',()=>starten('idee')));
 if(!window.FokusPortabel)taste('Alle Kurse im Studio',verlassen,'fSekundaer');
}
function menue(){
 optionen('Einstellungen');
 const profil=window.Schueler;
 if(profil){
   const info=profil.unbenannt?'Name und Lernstand':'Lernstand und Profilwechsel';
   const konto=zeile('Konto',profil.name,info,profil.unbenannt?'person':'',()=>zeigeProfil());
   if(!profil.unbenannt)konto.firstChild.textContent=el('Profil').dataset.kuerzel;
 }
 if(schritte){
   if(schritte.anfang)griffwahl();
   element('p','Du bestimmst das Tempo mit „Weiter“. Das Mikrofon bleibt aus.');
 }else{
   zeile('Ablauf','Tempo & Griffe',kurs.pruefung?'Prüfung · 3 Durchgänge':bpm+' BPM · '+wiederholungen+(wiederholungen===1?' Durchgang':' Durchgänge'),'metro',tempoOptionen);
 }
 zeile('Ton','Stimme & Ton',(ansage?'Daniel spricht':'Nur Gitarrenton')+(schritte?'':mikro?' · Mit Auswertung':' · Ohne Auswertung'),'speaker',tonOptionen);
 if(schritte){taste('Zurück zur Übung',()=>fenster.close(),'fHaupt');return}
 zeile('Blick','Ansicht & Kamera',blickwinkel[kamera],'three',kameraOptionen);
 zeile('Stundenwahl','Meine Stunde','Zeit, Stil, Stufe und Band','wave',planen);
 element('h3','Unterricht');
 const auswahl=element('div','');auswahl.className='fGruppe';
 const profi=taste('Fortgeschritten',()=>meister());profi.id='fMeister';
 const alles=taste('Übungen',werkzeuge);alles.id='fWerkzeuge';
 const stil=taste('Anpassen',anpassen);stil.id='fStile';
 auswahl.append(alles,stil,profi);
}
// Das Konzert leiht sich die Anzeige. Erst „Hier üben“ setzt ein
// Lesezeichen. Pause und Tempowechsel setzen am aktuellen Takt wieder ein.
function liedStand(i){
 const k=konzert,{lied,plan}=k;
 k.takt=i;
 const zeit=t=>Math.floor(t/60)+':'+String(Math.floor(t)%60).padStart(2,'0');
 const sek=plan.step*8,anzahl=lied.chords.length;
 text('SongTeil',plan.teile[i]+' · '+k.bpm+' BPM');
 text('SongTakt','Takt '+(i+1)+' / '+anzahl+' · '+lied.chords[i]);
 text('SongZeit',zeit((k.fertig?anzahl:i)*sek)+' / '+zeit(anzahl*sek));
 el('SongPosition').value=i+1;
 el('SongPosition').setAttribute('aria-valuetext','Takt '+(i+1)+' von '+anzahl);
}
function liedBild(){
 const k=konzert;
 el('SongLos').querySelector('span').textContent=laeuft?'Pause':k.fertig?'Nochmal':k.gestartet?'Weiter':'Vorspielen';
 el('SongLos').querySelector('use').setAttribute('href',laeuft?'#stop':'#play');
 el('Melodie').setAttribute('aria-pressed',String(k.melodie));
 text('Melodie',k.melodie?'Mit Melodie':'Nur Begleitung');
 text('Zustand',laeuft?'Daniel spielt':k.fertig?'Gespielt':'Vorspiel');
 root.classList.toggle('laeuft',laeuft);
 liedStand(k.takt);
}
function liedPause(fertig=false){
 const k=konzert;
 nummer++;laeuft=false;wartend?.();wartend=null;
 Sound.stop();rasterAus();
 k.fertig=fertig;
 if(fertig)k.takt=k.lied.chords.length-1;
 bild.griff(k.lied.chords[k.takt]);blick('ich');
 liedBild();saitenBild();saitenZeit(k.plan.step*(8*k.takt+.01));
}
async function liedStart(){
 const k=konzert;
 if(k.fertig)k.takt=0;
 k.gestartet=true;k.fertig=false;
 const n=++nummer,plan=k.plan,ab=k.takt*8*plan.step;
 laeuft=true;hinweis();liedBild();
 bild.griff(k.lied.chords[k.takt]);blick('ich');
 try{
   await bereit();pruefen(n);
   const reihe=k.melodie?[...plan.hits.map(h=>({...h,pegel:h.pegel*.62})),...plan.melodie].sort((a,b)=>a.zeit-b.zeit):plan.hits;
   // Alles ab dem gesuchten Takt neu auf eine einzige Audiouhr legen.
   // Für Bild und Noten bleibt die Position im vollständigen Plan erhalten.
   const klang=reihe.filter(h=>h.zeit>=ab-.0001).map(h=>({...h,zeit:Math.max(0,h.zeit-ab),bis:h.bis-ab,
     enden:h.enden&&Object.fromEntries(Object.entries(h.enden).map(([nr,t])=>[nr,t-ab]))}));
   const los=await Sound.vorspiel(klang,[],null,{etude:true});pruefen(n);
   if(los===null)throw Error('Kein Ton');
   const start=los-ab;
   bild.spielen(plan,start);saitenStart(plan,start);
   function zeiger(){
     if(n!==nummer)return;
     const t=Math.max(ab,Sound.audible()-start);
     const i=Math.min(plan.bars.length-1,Math.floor(t/(plan.step*8)));
     if(i!==k.takt)liedStand(i);
     saitenZeit(t);
     if(t<plan.dauer)rahmen=requestAnimationFrame(zeiger);
   }
   zeiger();
   await bisTon(n,start+plan.dauer+.1);pruefen(n);
   liedPause(true);
 }catch(e){
   if(n!==nummer)return;
   console.warn('Gitarrenstück',e);liedPause();hinweis('Der Ton wurde unterbrochen. Tippe auf Weiter.');
 }
}
function liedOeffnen(lied,sofort=true){
 if(schritte)schrittEnde();
 ende();filmZu();fenster.close();wunschfeld(false);
 konzert={lied,vorher:saitenAn,bpm:lied.bpm,plan:DanielLieder.plan(lied),takt:0,melodie:true};
 ansicht='konzert';endlos=false;
 root.classList.remove('fEinstieg','fSofort','anfang');root.classList.add('fKonzertAn');
 el('Konzert').hidden=false;el('SongPosition').max=lied.chords.length;
 el('SongTempo').value='1';text('SongTitel',lied.title);el('SongMp3').hidden=lied.id!=='see';
 saitenWahl(true,false);el('TabWahl').querySelector('span').textContent='Zum Unterricht';
 el('Pult').scrollTop=0;
 if(sofort)liedStart();else liedPause();
}
function liedWechsel(machen){
 if(!konzert)return;
 const spielt=laeuft;
 machen(konzert);liedPause();
 if(spielt)liedStart();
}
el('SongTempo').onchange=()=>liedWechsel(k=>{
 k.bpm=tempo(Math.round(k.lied.bpm*Number(el('SongTempo').value)));
 k.plan=DanielLieder.plan(k.lied,k.bpm);
});
el('Melodie').onclick=()=>liedWechsel(k=>{k.melodie=!k.melodie});
el('SongLos').onclick=()=>laeuft?liedPause():liedStart();
el('SongListe').onclick=()=>songWahl(true);
el('SongPosition').oninput=()=>{
 const i=Number(el('SongPosition').value)-1;
 konzert.weiter??=laeuft;
 konzert.takt=i;liedPause();
};
el('SongPosition').onchange=()=>{
 const weiter=konzert.weiter;delete konzert.weiter;
 if(weiter)liedStart();
};
el('SongUeben').onclick=()=>{
 const k=konzert;ende();
 auswahl(k.lied);takt=k.takt;bpm=k.bpm;fortgesetzt=true;
 bild.griff(kurs.chords[takt]);saitenWahl(true,false);
 starten('lernen',{sofort:true});
};
function liedListe(){
 const gruppe=element('section','');gruppe.id='fLieder';
 element('h3','Ganze Songs',gruppe);
 element('p','Daniel spielt die Begleitung. Eine zweite Gitarre spielt die Melodie.',gruppe);
 for(const lied of [...DanielLieder.liste].sort((a,b)=>Number(b.id==='see')-Number(a.id==='see'))){
   const b=element('button','',gruppe);
   b.type='button';b.dataset.lied=lied.id;
   b.setAttribute('aria-label',lied.title+' ganz vorspielen');
   const icon=element('span','',b);icon.setAttribute('aria-hidden','true');
   element('strong',lied.title,b);element('small',lied.section,b);
   const s=Math.round(240*lied.chords.length/lied.bpm);
   element('time',Math.floor(s/60)+':'+String(s%60).padStart(2,'0'),b);
   b.onclick=()=>liedOeffnen(lied);
 }
}
function songWahl(nurListe=false){
 blatt(nurListe===true?'Daniel spielt für dich':'Song lernen');
 if(nurListe===true){liedListe();return}
 if(ausschnitt.vorhanden())taste('Meine Songstelle',ausschnitt.oeffnen,'fHaupt');
 const form=element('form','');form.id='fSongSuche';
 const input=document.createElement('input');
 input.type='text';input.maxLength=4096;input.autocomplete='off';input.placeholder='Song oder Link';
 input.setAttribute('aria-label','Songtitel oder Link');input.enterKeyHint='go';
 const weiter=document.createElement('button');weiter.textContent='Lernen';weiter.className='fHaupt';weiter.type='submit';
 form.append(input,weiter);
 form.onsubmit=e=>{e.preventDefault();if(input.value.trim()){fenster.close();wunsch(input.value)}};
 input.onpaste=e=>{
   const tik=tikLink(e.clipboardData?.getData('text/plain')||'');
   if(tik){e.preventDefault();wunsch(tik)}
 };
 element('p','YouTube, TikTok, Facebook, Suno oder eigene Aufnahme');
 taste('Audio oder Video wählen',()=>datei());
 liedListe();
 taste('Bohemian Rhapsody · 4 Takte',()=>zupfen(false,true,songWahl),'fLied');
 taste('Lieder entdecken',()=>auswahlBlatt());
}
function fuellung(){
 const voll=!!eingabe.value.trim();
 const direkt=root.classList.contains('fSofort');
 el('Los').hidden=!voll&&!direkt;el('Auswahl').hidden=voll||direkt;
}
// Auch mit Begleittext aus dem Teilen-Menü. Tracking-Parameter entfallen.
function tikLink(s){
 const fund=s.match(/(?:^|[\s(<„"'»])((?:https:\/\/)?(?:(?:www|m|vm|vt)\.)?tiktok\.com\/[^\s<>"'„“»]+)/i);
 if(!fund)return;
 try{return Songlink.lesen(fund[1].replace(/[).!?,;:…]+$/,'')).url}catch{}
}
function wunsch(s){
 let t=s.trim().replace(/^(hey )?daniel[ ,]+/i,'');
 if(!t)return;
 eingabe.blur();eingabe.value='';fuellung();wunschfeld(false);
 if(laeuft||aufnahme)pause();
 if(konzert){
   if(/^(?:weiter|noch ?mal|wiederholen|repeat|continue|von vorn[e]?)$/i.test(t)){
     if(!/weiter|continue/i.test(t))konzert.takt=0;
     liedStart();return;
   }
   if(/^(?:hier üben|üben|lernen)$/i.test(t)){el('SongUeben').click();return}
   if(/^(?:langsamer|zu schnell|slower)$/i.test(t)){
     el('SongTempo').selectedIndex=Math.min(2,el('SongTempo').selectedIndex+1);el('SongTempo').onchange();liedStart();return;
   }
   if(/^(?:pause|stopp?|halt)$/i.test(t))return;
 }
 if(person){
   if(/^(?:langsamer|zu schnell|slower)$/i.test(t)){el('PersLangsam').click();persStart();return}
   if(/^(?:weiter|noch ?mal|wiederholen|repeat|continue)$/i.test(t)){persStart();return}
   if(/^(?:duett|zusammen spielen|duet)$/i.test(t)){persTeil(3);return}
   startseite();
 }
 const tik=tikLink(t);
 if(tik){link(tik);return}
 const u=Songlink.finden(t);
 if(u){link(u,false,true);return}
 const liedName=P.normal(t.replace(/^(?:bitte |spiel(?:e)? (?:mir )?|lass mich |ich (?:will|möchte) |den |das |ein(?:en)? |song |lied |komplett(?:en?|er)? |ganz(?:en?|er)? )+/i,'')
   .replace(/(?: (?:ganz|komplett|spielen|vorspielen|vor|hören|bitte|durch))+[.!?]*$/i,''));
 const stueck=DanielLieder.liste.find(l=>[l.title,...l.aliases].some(v=>P.normal(v)===liedName||P.normal(v)===P.normal(t)));
 if(stueck){liedOeffnen(stueck);return}
 if(t.length<96&&/^(?:(?:bitte|du|mir|das|den|ein(?:en)?|ganz(?:e[nrs]?)?|komplett?(?:e[nrs]?)?|songs?|lied(?:er)?|stück|spiel(?:en?)?|vorspielen|vor|durch|hören|konzert)\s*)+[.!?]*$/i.test(t)&&
    /song|lied|konzert|ganz|komplett?/i.test(t)){
   const aktuell=konzert?.lied||DanielLieder.liste.find(l=>l.title===kurs.title);
   if(aktuell)liedOeffnen(aktuell);
   else if(kurs.chords.length>1&&!/songs|lieder/i.test(t)&&!/(?:ein(?:en)? |du$)/i.test(t))starten('ganz');
   else if(/(?:spiel|hör|du)/i.test(t)&&!/songs|lieder/i.test(t))liedOeffnen(DanielLieder.liste.find(l=>l.id==='see'));
   else songWahl(true);
   return;
 }
 if(konzert)startseite();
 const persoenlich=DanielStunde.ziel(t);
 if(persoenlich){persOeffnen(persoenlich,true);return}
 if(Z.lied(t)){zupfen(/ple[ck]tr|pick\b/i.test(t),true,songWahl);return}
 if(/^(?:alle )?(übungen|uebungen|auswahl|übungsbibliothek|übungen zeigen|übungen anzeigen)$/i.test(t)){bibliothek();return}
 if(/^(?:ghostfret|griffbrettansicht|griffbrettundtabs|saitenansicht|tabsanzeigen|zeigmirdiegriffe)$/.test(P.normal(t))){
   fenster.close();eingabe.value='';eingabe.blur();fuellung();saitenWahl(true);return;
 }
 const gebiet=FokusKatalog.wunsch(t);
 if(gebiet){bibliothek(null,gebiet);return}
 if(/^(kurzlektion|kurze übung|mini[- ]?lektion)$/i.test(t)){kurzWahl();return}
 if(/^back[- ]?beat$/i.test(t)){wahl(P.lesen(t));return}
 const w=FokusEnglisch.lesen(t);
 if(w.fehlt){hinweis('Für diesen Akkord habe ich noch kein passendes Griffbild.');return}
 if(w.wort){starten('begriff',w.wort);return}
 t=w.text;
 const a=P.normal(t);
 if(a==='ubungen'){bibliothek();return}
 if(/^(?:anfanger|ganzvonvorn[e]?|mein(erstergriff|ersterton)|erstergriff|binanfanger|ichbinanfanger|einfachanfangen)$/.test(a)){schrittStart(true);return}
 if(/^(?:einzeln|z[ui]schnell|schrittfurschritt|ichkomme?nicht(?:mit|nach)|inmeinemtempo|stepbystep|toofast)$/.test(a)){inRuhe();return}
 const nummeriert=a.match(/^(?:zeigmir|erklar(?:e)?(?:mir)?|spiel(?:e)?|ube|starte)?(fingerstyle|technik|griffwechsel|wechsel|timing)([1-8])(?:uben|spielen)?$/);
 const bereich={fingerstyle:'finger',timing:'timing',technik:'technik',griffwechsel:'technik',wechsel:'technik'};
 const et=nummeriert?FokusMeister.finde(bereich[nummeriert[1]]+nummeriert[2]):
   FokusEtueden.liste.find(e=>P.normal(e.titel)===a);
 if(et){
   const k=FokusMeister.lehrgang(et,et.chords,0,false);
   auswahl(k);bpm=Math.min(et.bpm,Math.max(et.start,FokusMeister.bestwert(k)+4));
   starten(a.startsWith('erklar')?'vertiefen':'lernen');return;
 }
 if(/^(zupftechniken|zupfenlernen|anderetechnik|anderetechnick|anschlagtechniken|plektron|plektrum|plectrum)$/.test(a)){
   zupfen(a.startsWith('ple'));return;
 }
 if(/wechsel.*(?:uben|trainieren)|^(?:ube|trainiere).*wechsel|practi[cs]e.*(?:change|switch|wechsel)/.test(a)){
   const k=P.lesen(t);
   if(Z.passt(k?.pattern)){wahl(k);return}
   if(k?.chords.length===2&&k.chords[0]!==k.chords[1])wechselStart(k.chords,/\d+\s*bpm/i.test(t)?k.bpm:bpm,0);
   else if(!k&&/^(?:(?:griff|akkord)?wechsel(?:uben|trainieren)|(?:ube|trainiere)(?:den)?(?:griff|akkord)?wechsel|practi[cs]e(?:the)?(?:chord)?(?:change|switch|wechsel)s?)$/.test(a))wechselStart();
   else hinweis('Nenne zwei verschiedene Griffe, zum Beispiel «Em Am Wechsel üben».');
   return;
 }
 if(!el('Bilanz').hidden&&!el('Ueben').hidden&&/^((?:die)?(?:schwierige)?stelle(?:festigen|uben)?|festigen|ubeschwachstelle|practicethatspot)$/.test(a)){
   el('Ueben').click();return;
 }
 if(/^(meinestelle|meineschwachstelle|stellefestigen|ubeschwachstelle|practicethatspot)$/.test(a)){
   const punkt=FokusMeister.wiederaufnahme();
   if(punkt)starten('lernen',{ziel:{...punkt,lektionNr}});
   else hinweis('Aus deinen Etüden ist gerade keine Stelle offen.');
   return;
 }
 if(/^(englischebegriffe|guitarenglish|englishterms|gitarrenenglisch)$/.test(a)){begriffe();return}
 if(/^(kurserklaren|erklarung|erklarmirdas|erklaremirdieubung|profierklarung)$/.test(a)){
   if(kurs.et)starten('vertiefen');
   else starten('antwort',kurs.pattern==='einmal'?grifftipp(kurs.chords[takt]):erklaerung());
   return;
 }
 if(/^(?:meisterklasse|masterclass)(?:timing|fingerstyle|wechsel)?$/.test(a)){
   meister(kurs,a.endsWith('timing')?'timing':a.endsWith('fingerstyle')?'finger':a.endsWith('wechsel')?'technik':undefined,true);return;
 }
 if(/^(fortgeschrittene?|profi|timing|wechsel|griffwechsel|fingerstyleprofi|prufung)$/.test(a)){
   meister(a==='prufung'?{...kurs,pruefung:true}:kurs,/wechsel/.test(a)?'technik':a==='timing'?'timing':a==='fingerstyleprofi'?'finger':undefined);return;
 }
 if(/^(profil|profilwechseln|profilerstellen|neuesprofil)$/.test(a)){
   zeigeProfil(/erstellen|neues/.test(a));return;
 }
 if(/^(stimmewahlen|stimmeandern|stimmeundton)$/.test(a)){tonOptionen();return}
 if(/^(anpassen|stil|style|spieltechnik|spielweise|technik|alle(s)?einstellen)$/.test(a)){anpassen();return}
 if(/^(fingersatz|wiederholungen|tempo)$/.test(a)){tempoOptionen();return}
 if(/^(einstellungen|menu|menue)$/.test(a)){menue();return}
 const wieoft=a.match(/^(?:bitte|wiederhole|spiel|mach)*(1|2|3|5|ein|zwei|drei|funf)(?:mal|x)(?:wiederholen|vorspielen|uben)?$/);
 if(wieoft){
   wiederholungen=({ein:1,zwei:2,drei:3,funf:5})[wieoft[1]]||Number(wieoft[1]);
   speichernOptionen();starten('lernen',{sofort:true});return;
 }
 if(/^((?:spiel|zeigmir|bitte)*em(?:oll)?mit|mit)(?:dem)?(?:zeigefinger|zeigfinger|mittelfinger|ringfinger)/.test(a)){
   fingersatz(/zeig/.test(a));wahl(P.lesen('Em'));return;
 }
 if(/^(pause|stopp?|aufhoren)$/.test(a)){pause();return}
 if(/^(hormirzu|horemirzu|horzu|ichspielediretwasvor|meinrhythmus|nachspielen)$/.test(a)){starten('idee');return}
 if(/^(stimmen|stimmer|stimmgerat|stimmgeraet|guitartuner|tuner|gitarrestimmen|toncheck|stimme?meinegitarre)$/.test(a)){stimmgeraet();return}
 if(ausschnitt.vorhanden()&&/^(songstelle|zuruckzumsong|ausschnitt)$/.test(a)){ausschnitt.oeffnen();return}
 if(/^(lied|lieder|songs|musik)$/.test(a)){auswahlBlatt();return}
 if(/^(eigenedatei|aufnahme|datei|hochladen)$/.test(a)){datei();return}
 if(/^(?:bitte)?(?:wiederholung)?(?:horen(?:und)?(?:nach|mit)?spielen|vorspielenundnachspielen|immerwiederholen|endlos(?:uben)?|schleife(?:an)?|loop|wiederholung)$/.test(a)){
   starten('wiederholen');return;
 }
 if(/^(schleifeaus|wiederholungaus|normalweiter)$/.test(a)){starten('lernen',{sofort:true});return}
 if(/^(nochmal|nocheinmal|wiederholen)$/.test(a)){starten('lernen',{sofort:true});return}
 if(/^(weiter|weiteruben|los|unterrichtstarten|start|fortsetzen)$/.test(a)){fortsetzen();return}
 if(/^(nachster?takt|nachsteubung|weiterzumnachsten|uberspringen)$/.test(a)){weiter();starten();return}
 if(/(vonvorn|vonanfang)/.test(a)){takt=0;starten();return}
 if(/^(bitte)?(spiel.*(ganz|vor)|vorspielen|ganzesstuck)$/.test(a)){starten('ganz');return}
 if(/(langsamer|schneller|halbestempo|normalestempo)/.test(a)||/^\d{2,3}bpm$/.test(a)){
   bpm=tempo(a.includes('langsamer')?bpm-8:a.includes('schneller')?bpm+8:a.includes('halbes')?Math.round(bpm/2):parseInt(a)||kurs.bpm);
   fortsetzen();return;
 }
 if(/(greifhand|griffhand|anschlaghand|schlaghand|kamera|meinblick|zeigdaniel)/.test(a)){
  kamera=/greifhand|griffhand/.test(a)?'links':/schlaghand/.test(a)?'rechts':/meinblick/.test(a)?'ich':/auto/.test(a)?'auto':'lehrer';
  speichernOptionen();fortsetzen();return;
 }
 if(/^(wieso|was|warum|wie|wo|welche|wer|wann)\b/i.test(t)){
   const gr=P.lesen(t)?.chords[0]||kurs.chords[takt];
   const antwort=/greif|griff|finger|saite/.test(a)?grifftipp(gr):
      /rhythm|anschlag|schlagmuster/.test(a)?erklaerung():window.FragDaniel?.lokal(t);
   if(antwort){starten('antwort',String(antwort).slice(0,360));return}
 }
 const k=P.lesen(t.replace(/\be[ -]?mol\b/gi,'Em'));
 if(k)wahl(k);else auswahlBlatt(t);
}
function befehl(){
 const Erkennung=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(aufnahme){spracheAus();hinweis();return}
 if(laeuft)pause();
 if(!Erkennung&&person)startseite();
 if(!Erkennung){hinweis('Hier versteht dein Browser nur getippte Wünsche.');wunschfeld(true,true);return}
 const an=()=>{
   fenster.close();
   try{
    bereit().catch(()=>{});
    const r=aufnahme=new Erkennung();
    r.lang=befehlssprache;r.continuous=false;r.interimResults=false;
    r.onresult=e=>{
      if(r!==aufnahme)return;
      const s=e.results[0]?.[0]?.transcript||'';
      spracheAus();hinweis();wunsch(s);
    };
    r.onerror=()=>{if(r===aufnahme){spracheAus();hinweis('Ich konnte dich nicht verstehen. Tippe deinen Wunsch ein.')}};
    r.onend=()=>{if(r===aufnahme){spracheAus();hinweis()}};
    r.start();el('Sprache').setAttribute('aria-pressed','true');hinweis(befehlssprache==='en-US'?'Listening …':'Ich höre deinen Wunsch …');
   }catch{spracheAus();hinweis('Die Spracherkennung ist hier nicht verfügbar.')}
 };
 if(sprachhinweis){an();return}
 blatt('Sag mir deinen Wunsch');
 element('p','Für diesen Wunsch kann dein Browser deine Stimme an seinen Spracherkennungsdienst senden. Beim Gitarrenspiel bleibt die Auswertung auf deinem Gerät.');
 for(const [lang,titel,id] of [['de-DE','Deutsch','fSpeakDE'],['en-US','English','fSpeakEN']]){
   taste(titel,()=>{spracheWaehlen(lang);sprachhinweis=true;an()},lang===befehlssprache?'fHaupt':'').id=id;
 }
 element('p','„Hören und nachspielen“ · “Listen and play”');
 taste('Englische Begriffe anhören',begriffe);
 taste('Lieber tippen',()=>{fenster.close();wunschfeld(true,true)});
}
let zurueck='';
function pfad(adresse){
 try{history.replaceState(history.state,'',adresse)}catch{}
}
function verlassen(wechsel,songBehalten=false){
 if(schritte)schrittEnde();
 ende();filmZu();if(!songBehalten)ausschnitt.weg();FokusPaar.close();fenster.close();
 bild.aus();bild=null;root.hidden=true;
 document.documentElement.classList.remove('fokusAn');
 if(wechsel!==true)pfad(zurueck||location.pathname+'#gitarre');
 window.dispatchEvent(new Event('resize'));
}
function oeffnen(){
 if(!root.hidden)return;
 window.Studio?.stop();window.Studio?.mikroAus();window.Livebegleiter?.stoppen();
 window.DanielCoach?.mikroAus();window.DanielCoach?.ruhe();
 document.documentElement.classList.add('fokusAn');
 root.hidden=false;bild=FokusBild.start();bild.emZeige?.(emZeige);startseite();
}
function unterbrechen(){
 if(root.hidden)return;
 if(schritte?.spielt)einzelnStop();
 if(laeuft||aufnahme)pause();
 filmZu();
 // Der Dateiwähler kann die Seite auf Android vorübergehend ausblenden.
 if(!document.querySelector('#fpDateien[open]')||!el('Spiegel').hidden)FokusPaar.close();
}
function inRuhe(still=false){
 if(person)startseite();
 schrittStart(einzelEm(),still===true);
}
el('Einfach').onclick=el('Langsam').onclick=inRuhe;
el('Beenden').onclick=()=>schrittEnde();
el('Zurueck').onclick=()=>{if(schritte)schrittZeigen(schritte.i-1)};
el('Vor').onclick=()=>{if(schritte)schrittZeigen(schritte.i+1)};
el('Zeigen').onclick=()=>{
 if(!schritte)return;
 if(schritte.spielt)einzelnStop();else schrittZeigen(schritte.i);
};
el('Tonprobe').onclick=()=>{if(schritte)schrittZeigen(schritte.i,false,true)};
el('Start').onclick=()=>{
 if(laeuft)pause();
 else if(!el('Form').hidden&&eingabe.value.trim())wunsch(eingabe.value);
 else fortsetzen();
};
el('Weiter').onclick=()=>{if(rueckkehr)pause();else weiter();starten()};
el('Nochmal').onclick=()=>{
 if(!endlos)starten('wiederholen');
 else if(laeuft)starten('lernen',{sofort:true});
 else{endlos=false;stelleMerken('takt');pause()}
};
function stimmschalter(){
 el('Stimme').setAttribute('aria-pressed',String(ansage));
 el('Stimme').title=ansage?'Stimme ausschalten':'Stimme einschalten';
 el('Stimme').setAttribute('aria-label',el('Stimme').title);
 if(!ansage)stimme?.stopp();
};
el('Stimme').onclick=()=>{
 ansage=!ansage;stimmschalter();
 merken(speicher+'.stimme',String(ansage));
};
try{
 ansage=localStorage.getItem(speicher+'.stimme')!=='false';
 mikro=localStorage.getItem(speicher+'.mikro')!=='false';
 const optionen=JSON.parse(localStorage.getItem(speicher+'.unterricht'));
 if(zahl(optionen?.startTempo,40,156))bpm=startTempo=optionen.startTempo;
 if(typeof optionen?.startart==='string'&&Object.hasOwn(startarten,optionen.startart))startart=optionen.startart;
 if([1,2,3,5].includes(optionen?.wiederholungen))wiederholungen=optionen.wiederholungen;
 emZeige=optionen?.emZeige===true;
 saitenAn=optionen?.saitenAn===true;geist=optionen?.geist!==false;
 nummern=optionen?.nummern!==false;el('Finger').classList.toggle('aus',!nummern);
 if(typeof optionen?.stimmId==='string'&&optionen.stimmId.length<=512)stimmId=optionen.stimmId;
 automatik=optionen?.automatik!==false;
 if(typeof optionen?.kamera==='string'&&Object.hasOwn(blickwinkel,optionen.kamera))kamera=optionen.kamera;
 if(optionen?.befehlssprache==='en-US')spracheWaehlen('en-US',false);
}catch{}
// Die eigene Stunde leiht sich die Bühne. Der ursprüngliche Song und sein
// Lesezeichen bleiben beim Wechsel, in Pausen und beim Schliessen erhalten.
const D=window.DanielStunde,stundenKey=speicher+'.stunde';
let ged=D.profil(),person=null,vorherBrett=false,abZeit=null,uhrTimer,antworten=null;
try{ged=D.profil(JSON.parse(localStorage.getItem(stundenKey)))}catch{}
function katalogstand(){
 try{return FokusKatalog.auslesen(localStorage.getItem(Schueler.key('aban.daniel.uebungen.v1')))}catch{return {}}
}
function angebot(){
 const s=ged.offen,art=s?.art||(ged.wahl.stil==='auto'?D.empfehlung(ged,katalogstand(),stand):ged.wahl.stil);
 el('Meine').querySelector('span').textContent=ged.wahl.frei?'Meine Stunde':s?'Stunde fortsetzen':'Meine Stunde';
 el('Meine').querySelector('small').textContent=D.stil[art]+' · '+Math.max(1,Math.ceil(ged.wahl.min-(s?.zeit||0)/60000))+' Min.';
}
function geistWechsel(){
 geist=!geist;el('Geist').setAttribute('aria-pressed',String(geist));DanielSaiten.geist(geist);speichernOptionen();
}
function planen(){
 optionen('Meine Stunde');
 const w={...ged.wahl};
 const form=element('form','');form.id='fPlanForm';
 function feld(titel,id,werte,v){
   const label=element('label',titel,form),f=element('select','',label);f.id='fPlan'+id;
   for(const [k,t] of Object.entries(werte))f.add(new Option(t,k));
   f.value=v;return f;
 }
 const minuten=[...new Set([3,5,10,15,20,30,45,60,w.min])].sort((a,b)=>a-b);
 const zeit=feld('Zeit','Min',Object.fromEntries(minuten.map(m=>[m,m+' Min.'])),w.min);
 const art=feld('Schwerpunkt','Art',D.stil,w.stil);
 const stufe=feld('Stufe','Stufe',{'-1':'Automatisch',...D.stufen},w.stufe);
 const band=feld('Begleitung','Band',D.band,w.band);
 const modus=feld('Spielweise','Modus',{stunde:'Vorspielen, antworten & Duett',frei:'Frei zur Band spielen'},w.frei?'frei':'stunde');
 const info=element('p','',form);info.setAttribute('role','status');
 const los=element('button','',form);los.type='submit';los.id='fPlanLos';los.className='fHaupt';
 function aktualisieren(){
   const frei=modus.value==='frei';
   if(frei&&band.value==='aus')band.value='auto';
   band.querySelector('option[value=aus]').disabled=frei;
   const aktuell=art.value==='lied'?'Akkordfolge aus „'+kurs.title+'“. ':'';
   info.textContent=aktuell+(frei?'Die Band spielt, du improvisierst. Das Mikrofon bleibt aus.':
     'Beim Nachspielen schweigt die Band. Mit Mikrofon prüfe ich das Timing, bei geeigneten Akkorden auch den Griff.');
   const anders=w.frei!==frei||w.stil!==art.value||w.stufe!==Number(stufe.value);
   los.textContent=ged.offen&&!anders?'Stunde fortsetzen':frei?'Band starten':'Neue Stunde starten';
 }
 form.onchange=aktualisieren;aktualisieren();
 form.onsubmit=e=>{
   e.preventDefault();
   persOeffnen({min:Number(zeit.value),stil:art.value,band:band.value,stufe:Number(stufe.value),frei:modus.value==='frei'},true);
 };
 const frei=taste('Frei spielen',()=>persOeffnen({min:Number(zeit.value),stil:art.value,stufe:Number(stufe.value),frei:true,band:band.value==='aus'?'auto':band.value},true));frei.id='fFrei';
 if(ged.offen)taste('Neu beginnen',()=>persOeffnen({min:Number(zeit.value),stil:art.value,band:band.value,stufe:Number(stufe.value),frei:modus.value==='frei'},true,true));
}
function persZeit(){
 const s=ged.offen;
 if(!s)return;
 if(abZeit!==null){const jetzt=performance.now();s.zeit=Math.min(ged.wahl.min*60000,s.zeit+Math.max(0,Math.round(jetzt-abZeit)));abZeit=jetzt}
 const sek=Math.max(0,Math.ceil(ged.wahl.min*60-s.zeit/1000));
 text('Uhr',Math.floor(sek/60)+':'+String(sek%60).padStart(2,'0'));
}
function persMerken(){
 persZeit();
 if(!merken(stundenKey,JSON.stringify(ged)))hinweis('Diese Stunde ist nur bis zum Schliessen gespeichert.');
}
function persZeile(){
 const s=ged.offen;
 return (ged.wahl.frei?'Frei spielen':D.teile[s.teil])+' · '+D.stil[s.art]+' · '+s.tempo+' BPM';
}
function persTasten(){
 const s=ged.offen;
 const an=!!person;
 root.classList.toggle('fPersAn',an);
 for(const id of ['Zeit','Stundentasten','PersZu','Geist'])el(id).hidden=!an;
 if(!an)return;
 el('Geist').setAttribute('aria-pressed',String(geist));
 el('PersLos').querySelector('span').textContent=laeuft?'Pause':s.zeit?'Fortsetzen':ged.wahl.frei?'Band starten':'Stunde starten';
 el('PersLos').querySelector('use').setAttribute('href',laeuft?'#stop':'#play');
 el('PersLangsam').disabled=s.tempo<=40;
 el('PersWeiter').hidden=s.teil===3;
 el('PersNochmal').hidden=!laeuft;
 el('Teile').replaceChildren(...D.teile.map((titel,i)=>{
   const b=document.createElement('button');b.type='button';b.title=titel;b.setAttribute('aria-label',titel);b.textContent=['Start','Antwort','Details','Duett'][i];
   b.setAttribute('aria-current',String(i===s.teil));b.className=i<s.teil?'vorher':'';
   b.onclick=()=>persTeil(i);return b;
 }));
 root.classList.toggle('fFrei',ged.wahl.frei);
 root.classList.toggle('fDuett',s.teil===3);
 el('Dauer').setAttribute('aria-label','Zeit, Stil und Stufe anpassen');
 root.classList.toggle('laeuft',laeuft);
 persZeit();
}
function persBild(){
 person=D.bauen(ged);
 bild.griff(P.istBeat(person.pattern)?'M':person.griff,person.plan.technik);
 blick(person.kamera);saitenBild();persTasten();
}
function persStopp(){
 clearInterval(uhrTimer);
 if(abZeit!==null)persMerken();
 abZeit=null;antworten?.();antworten=null;blind(false);
 nummer++;laeuft=false;wartend?.();wartend=null;spracheAus();
 stimme?.stopp();ohr?.stop();Sound.stop();rasterAus();
 root.classList.remove('laeuft');meldung('Korrektur');mikroText();
}
function persEnde(){
 persStopp();
 if(ged.offen?.aktiv){ged.offen.aktiv=false;persMerken()}
 person=null;persTasten();
 root.classList.remove('fFrei','fDuett');
 saitenWahl(vorherBrett,false);
 bild.griff(P.istBeat(kurs.pattern)?'M':kurs.chords[takt]);
}
function persPause(satz){
 if(!person)return;
 persStopp();persBild();
 kopf('Pause',D.stil[ged.offen.art],persZeile(),satz||'Die Stelle ist gespeichert. Wir setzen hier wieder ein.');
}
function persOeffnen(wunsch,sofort=false,neu=false){
 if(schritte)schrittEnde();
 ende();filmZu();fenster.close();wunschfeld(false);
 const w=ged.wahl;
 if(!ged.offen||neu||wunsch&&['frei','stil','stufe'].some(k=>wunsch[k]!==undefined&&wunsch[k]!==w[k])||
    wunsch?.stil==='lied'&&ged.offen?.kurs?.chords.join()!==kurs.chords.join()||
    wunsch?.min&&wunsch.min*60000<=ged.offen.zeit){
   D.neu(ged,katalogstand(),stand,kurs,wunsch||{});
 }else if(wunsch){
   ged.wahl=D.profil({wahl:{...w,...wunsch}}).wahl;
   if(wunsch.bpm)ged.offen.tempo=wunsch.bpm;
 }
 vorherBrett=saitenAn;ansicht='pers';endlos=false;
 root.classList.remove('fEinstieg','fSofort','anfang');
 person=D.bauen(ged);saitenWahl(true,false);persBild();
 const s=ged.offen;
 const name=window.Schueler&&!Schueler.unbenannt?', '+Schueler.name:'';
 const fokus=ged.werte[s.art]?.schwach>=0?'Wir holen zuerst die schwierige Stelle nach. ':
    s.zeit?'Hier geht es weiter. ':'Ich spiele vor, dann bist du dran. ';
 kopf('Persönlicher Unterricht',ged.wahl.frei?'Deine Bühne':s.zeit?'Willkommen zurück'+name:'Deine Stunde'+name,
    persZeile(),ged.wahl.frei?person.text:fokus+(geist?'Die Geisterhand zeigt den nächsten Einsatz.':'Folge den Zahlen in der Tabulatur.'));
 el('Pult').scrollTop=0;
 if(sofort)persStart();
}
function blind(an){
 el('Ohrschutz').hidden=!an;el('Ohren').hidden=true;
 root.classList.toggle('fBlind',an);
}
async function ohrFrage(n){
 pruefen(n);
 el('Ohren').hidden=false;text('Titel','Dur oder Moll?');text('Text','Wie klang der erste Akkord?');
 const antwort=await new Promise((resolve,reject)=>{
   const timer=setTimeout(()=>fertig(''),7000);
   function fertig(a){
     clearTimeout(timer);antworten=null;
     if(a==null)reject(abbruch);else resolve(a);
   }
   antworten=()=>fertig(null);
   el('Dur').onclick=()=>fertig('Dur');el('Moll').onclick=()=>fertig('Moll');el('Aufloesen').onclick=()=>fertig('');
 });
 pruefen(n);blind(false);
 const g=person.griff,ist=g.endsWith('m')?'Moll':'Dur';
 const satz=(antwort?antwort===ist?'Richtig. ':'Hör beim nächsten Mal auf die Terz. ':'')+'Das war '+g[0]+'-'+ist+'.';
 kopf('Auflösung',satz,persZeile());
 if(ansage)await sag(n,satz);else await warten(n,1600);
}
async function freiSpielen(n,a){
 const plan=a.plan;
 const ab=await Sound.vorspiel([],[0,2*plan.step]);pruefen(n);
 if(ab===null)throw Error();
 const start=ab+4*plan.step;
 // Durchgehende Begleitung, nur vor dem ersten Takt einzählen.
 const taktdauer=8*plan.step,rest=(ged.wahl.min*60000-ged.offen.zeit)/1000;
 const anzahl=Math.max(1,Math.round((rest-4*plan.step)/taktdauer));
 const bars=Array.from({length:anzahl},(_,i)=>plan.bars[i%plan.bars.length]);
 if(!DanielBand.spielen({...plan,bars,dauer:anzahl*taktdauer},start,{stil:a.stil,kapo:a.kapo}))throw Error();
 blick('ich');bild.zuhoeren(true);
 for(let i=0;i<anzahl;i+=plan.bars.length){
   const ab=start+i*taktdauer,takte=Math.min(plan.bars.length,anzahl-i);
   raster(plan,ab,i===0);
   await bisTon(n,ab+takte*taktdauer);pruefen(n);
   persMerken();
 }
 rasterAus();
}
async function persStart(){
 if(!person)return;
 persStopp();hinweis();laeuft=true;
 const n=nummer,s=ged.offen,w=ged.wahl;
 s.aktiv=true;D.abschnitt(ged);persBild();persMerken();
 el('Pult').scrollTop=0;
 try{
   kopf('Deine Stunde',D.stil[s.art],persZeile(),person.text);
   const ton=bereit();
   if(w.band!=='aus')DanielBand.vorbereiten();
   const mit=mikro&&!w.frei&&s.teil!==3;
   const verbindung=mit?ohr.start().catch(()=>false):false;
   await ton;pruefen(n);
   if(mit&&!(await verbindung)){
     pruefen(n);mikro=false;hinweis('Kein Mikrofon. Wir üben ohne Bewertung.');
   }
   pruefen(n);mikroText();abZeit=performance.now();uhrTimer=setInterval(persZeit,500);
   let zuletzt=-1,stumm=0;
   do{
     pruefen(n);
     D.abschnitt(ged);persBild();
     const a=person,neu=s.teil!==zuletzt,duett=s.teil===3;
     if(neu&&zuletzt>=0)persMerken();
     zuletzt=s.teil;
     if(duett&&ohr.aktiv){ohr.stop();mikroText()}
     if(a.blind)blind(true);
     const hin=a.blind?'Hör zuerst nur auf den Klang. Welcher Akkord kommt zuerst?':a.text;
     const titel=a.blind?'Hör genau hin':a.frei?'Dein Solo':duett?'Zusammen spielen':s.fehler?'Diese Stelle nochmal':'Ich spiele vor';
     kopf('Daniel',titel,persZeile(),hin);
     if(neu&&!a.frei&&ansage){
       const satz=duett?'Komm, jetzt spielen wir zusammen. Ich bleibe bei dir, bis zum letzten Takt.':
         !s.fehler&&s.art==='wechsel'&&!s.teil&&a.plan.bars.length>1?
           a.plan.bars.join()==='Em,Am'?FokusStimme.vergleich:FokusStimme.probe:hin;
       await sag(n,satz,'erklaeren','vor');
     }
     if(neu&&!a.frei&&!ansage)await warten(n,340);
     pruefen(n);
     if(a.frei)await freiSpielen(n,a);
     else await spielen(n,a.plan,a.kamera,duett);
     if(a.blind)await ohrFrage(n);
     let urteil=null;
     if(!duett){
       if(neu&&ansage)await sag(n,['Jetzt du.','Du bist dran. Ich zähle dich ein.','Dein Einsatz.'][s.teil]);
       const r=await schueler(n,a.plan,'rhythmus');
       pruefen(n);urteil=D.bewerten(a,r);
       if(urteil){
         stumm=0;
         if(!urteil.unklar){
         stand.runden++;if(urteil.ok){stand.sauber++;bild.freuen()}
         const heute=new Date(),tag=new Date(heute-heute.getTimezoneOffset()*60000).toISOString().slice(0,10);
         stand.tage=[...new Set([...stand.tage,tag])].slice(-366);
         merken(speicher,JSON.stringify(packen()));
         }
         const anzeige=r.treffer+' von '+a.plan.hits.length+' im Takt';
         kopf('Rückmeldung',anzeige,persZeile(),urteil.hinweis);
       }else if(r&&++stumm>=2){
         persPause('Ich höre keinen klaren Anschlag. Prüfe das Mikrofon oder übe ohne Bewertung weiter.');return;
       }
     }
     D.notieren(ged,a,urteil,automatik);persMerken();
     if(a.frei)break;
     if(urteil){
       if(ansage&&(!urteil.ok||s.serie===0)){
         const rat=urteil.fehlgriff?.soll==='Em'&&emZeige&&urteil.fehlgriff.ist!=='E'?FokusStimme.satz('emZeige'):
           urteil.hinweis.endsWith('Zähl die leisen Zwischenräume mit.')?'Zähl die leisen Zwischenräume mit.':urteil.hinweis;
         await sag(n,rat,urteil.ok?'lob':'korrektur',urteil.fehlgriff?'griff':'');
       }
       else await warten(n,1150);
     }
     persZeit();
   }while(s.zeit<w.min*60000);
   pruefen(n);persEnde();
   ged.offen=null;ged.stunden++;persMerken();startseite();
   const ergebnis=s.n?s.gut+' von '+s.n+' Runden im Ziel.':'Ohne Mikrofonwertung.';
   text('Titel','Stunde geschafft');text('Lektion',D.stil[s.art]+' · '+w.min+' Min.');
   text('Text',ergebnis+' Weiter geht es mit '+D.stil[w.stil==='auto'?D.empfehlung(ged,katalogstand(),stand):w.stil]+'.');
   hinweis(ergebnis);
 }catch(e){
   if(n!==nummer||e===abbruch)return;
   console.warn('Persönliche Stunde',e);
   persPause('Die Wiedergabe wurde unterbrochen. Starte die Stelle erneut.');
 }
}
function persTeil(i){
 if(!person)return;
 persStopp();ged.wahl.frei=false;
 const anteil=ged.offen.zeit/(ged.wahl.min*60000);
 ged.offen.manuell=anteil>=.75?3:anteil>=.48?2:anteil>=.18?1:0;
 ged.offen.teil=i;ged.offen.fehler=0;
 if(i===3)ged.offen.feld=0;
 persStart();
}
el('Planen').onclick=el('Dauer').onclick=planen;
el('BandFrei').onclick=()=>persOeffnen({frei:true,band:ged.wahl.band==='aus'?'auto':ged.wahl.band},true);
el('Meine').onclick=()=>persOeffnen({frei:false},true);
el('PersLos').onclick=()=>laeuft?persPause():persStart();
function persZurueck(){
 const adresse=new URL(location.href);
 if(['stunde','geisterhand','frei','band'].includes(adresse.searchParams.get('daniel'))){
   adresse.searchParams.delete('daniel');pfad(adresse.pathname+adresse.search+adresse.hash);
 }
 startseite();
}
el('PersZu').onclick=persZurueck;
el('Geist').onclick=geistWechsel;
el('PersWeiter').onclick=()=>persTeil(Math.min(3,ged.offen.teil+1));
el('PersLangsam').onclick=()=>{
 const an=laeuft;
 persStopp();ged.offen.tempo=tempo(ged.offen.tempo-6);ged.offen.aktiv=true;persMerken();
 if(an)persStart();else persPause('Wir nehmen uns etwas mehr Zeit für diese Stelle.');
};
el('PersNochmal').onclick=persStart;

if(window.DanielSaiten){
 el('TabWahl').hidden=false;el('TabWahl').onclick=()=>konzert?startseite():person?persZurueck():saitenWahl(!saitenAn);
 const wunsch=new URLSearchParams(location.search).get('daniel');
 saitenWahl(saitenAn||['saiten','ghostfret'].includes(wunsch),false);
}
stimmschalter();
el('Mikro').onclick=()=>{
 mikro=!(mikro||ohr?.aktiv);
 merken(speicher+'.mikro',String(mikro));
 if(person){if(!mikro)ohr?.stop();if(laeuft)persStart();else mikroText();return}
 if(!mikro){ohr?.stop();if(ansicht==='stimmen'||ansicht==='idee')pause()}
 else if(laeuft&&kurs.wechsel)wechselStart(kurs.chords,bpm,kurs.kapo);
 else if(laeuft&&(ansicht==='lernen'||endlos))fortsetzen();
 mikroText();
};
el('WunschAuf').onclick=()=>wunschfeld(el('Form').hidden||ansicht==='start',true);
el('Form').onsubmit=e=>{e.preventDefault();if(eingabe.value.trim())wunsch(eingabe.value);else songWahl()};
eingabe.oninput=fuellung;
eingabe.addEventListener('paste',e=>{
 const tik=tikLink(e.clipboardData?.getData('text/plain')||'');
 if(!tik)return;
 e.preventDefault();wunsch(tik);
});
eingabe.onfocus=()=>{if(laeuft)pause()};
profilknopf();
el('Profil').onclick=()=>zeigeProfil();
document.getElementById('lernprofil')?.addEventListener('close',profilknopf);
el('Menu').onclick=()=>menue();
el('Bibliothek').querySelector('span').textContent='Übungen';
el('Bibliothek').setAttribute('aria-label',FokusKatalog.anzahl+' Übungen');
el('Bibliothek').dataset.anzahl=FokusKatalog.anzahl;
el('Bibliothek').onclick=()=>bibliothek(null,letzteUebung?.kurs===kurs?letzteUebung.ort:null);
el('TabKurs').onclick=el('Bibliothek').onclick;
el('Heute').onclick=()=>bibliothek(null,{modus:'heute'});
el('Stimmen').onclick=stimmgeraet;
el('Profi').onclick=()=>meister();
el('SongLernen').onclick=songWahl;
el('ZupfWahl').onclick=()=>zupfen(P.istPlektrum(kurs.pattern));
el('Zu').onclick=()=>fenster.close();
fenster.addEventListener('close',()=>{
 if(!fenster.open)menueEnde();
 if(!laeuft&&!fenster.open&&!schritte?.spielt)stimme?.stopp();
 if(!root.hidden&&!laeuft&&ansicht==='pause')text('Lektion',kurzstand());
});
el('Auswahl').onclick=()=>auswahlBlatt();
el('Sprache').onclick=befehl;
el('Datei').onchange=e=>{const f=e.target.files[0];e.target.value='';einlesen(f,'',dateiStart);dateiStart=0};
el('VideoZu').onclick=()=>{filmZu();startseite()};
el('SpiegelZu').onclick=()=>FokusPaar.close();
if(!window.FokusPortabel)window.addEventListener('hashchange',event=>{
 const hash=new URL(event.newURL).hash;
 if(!hash||hash==='#daniel'){
   if(root.hidden){zurueck=event.oldURL;pfad(event.newURL);oeffnen()}
 }else if(!root.hidden)verlassen(true);
});
window.addEventListener('pagehide',unterbrechen);
document.addEventListener('visibilitychange',()=>{if(document.hidden)unterbrechen()});
window.addEventListener('keydown',e=>{
 if(root.hidden||document.querySelector('dialog[open]'))return;
 if(schritte){
   if(e.key==='Escape')schrittEnde();
   else if(e.key===' '&&e.target===document.body&&!e.repeat){e.preventDefault();el('Zeigen').click()}
   e.stopPropagation();return;
 }
 if(e.key==='Escape'&&!el('Form').hidden){wunschfeld(false);el('WunschAuf').focus()}
 else if(e.key==='Escape'&&(laeuft||aufnahme))pause();
 else if(e.key==='Escape'&&person)persZurueck();
 else if(e.key==='Escape'&&konzert)startseite();
 if(e.key===' '&&e.target===document.body&&!e.repeat){e.preventDefault();el(konzert?'SongLos':person?'PersLos':'Start').click()}
 if(e.target.closest('#fokus')||e.target===document.body)e.stopPropagation();
},true);
try{laden(JSON.parse(localStorage.getItem(speicher)))}catch{}
stellenLaden();
const nav=document.querySelector('.studioNav');
if(nav){
 const b=document.createElement('button');b.id='fZurStunde';b.innerHTML='<svg aria-hidden="true"><use href="#wave"/></svg>Mit Daniel';
 b.onclick=()=>{
   zurueck=location.pathname+location.search+location.hash;
   pfad(location.pathname+'#daniel');
   oeffnen();
 };
 nav.prepend(b);
}
if(document.documentElement.classList.contains('fokusAn')){
 oeffnen();
 // Geteilte Inhalte nur ins Feld einsetzen. Erst eine bewusste Aktion spielt etwas ab.
 const q=new URLSearchParams(location.search);
 const geteilt=q.get('songurl')||q.get('geteilt')||q.get('titel');
 if(!geteilt&&q.get('daniel')==='einfach')schrittStart(true,true);
 // Nur die zuletzt aktive Stunde automatisch öffnen. Eine bewusste Rückkehr
 // zur Übersicht lässt das Lesezeichen für den nächsten Start trotzdem stehen.
 if(!geteilt&&ged.offen?.aktiv&&(!q.has('daniel')||q.get('daniel')==='weiter'))persOeffnen(null);
 else if(!geteilt&&q.get('daniel')==='weiter'&&(startwahl()==='einzeln'||passendeStelle()?.art==='einzeln'))inRuhe(true);
 if(!geteilt&&q.get('daniel')==='song')songWahl();
 if(!geteilt&&q.get('daniel')==='konzert'){
   const l=DanielLieder.liste.find(s=>s.id===q.get('lied'));
   if(l)liedOeffnen(l,false);else songWahl(true);
 }
 if(!geteilt&&q.get('daniel')==='uebungen')bibliothek();
 if(!geteilt){
   const direkt=FokusKatalog.wunsch(q.get('daniel')||'');
   if(direkt)bibliothek(null,direkt);
 }
 if(!geteilt&&['stunde','geisterhand','band','frei'].includes(q.get('daniel')))persOeffnen(['frei','band'].includes(q.get('daniel'))?{frei:true,band:'auto'}:{frei:false});
 if(!geteilt&&q.get('daniel')==='kurz')kurzWahl();
 if(!geteilt&&['stimmen','tuner'].includes(q.get('daniel')))stimmgeraet();
 if(!geteilt&&q.get('daniel')==='anpassen')anpassen();
 if(!geteilt&&q.get('daniel')==='queen'){auswahl(Z.queen(false,3));fortgesetzt=true;schrittStart(false,true,passendeStelle()?.index||0)}
 if(!geteilt&&['zupfen','plektrum','bohemian'].includes(q.get('daniel')))zupfen(q.get('daniel')==='plektrum',q.get('daniel')==='bohemian');
 if(!geteilt&&q.get('daniel')==='profil')zeigeProfil();
 if(!geteilt&&q.get('daniel')==='einstellungen')menue();
 if(!geteilt&&q.get('daniel')==='stimme')tonOptionen();
 if(!geteilt&&/^nachspielen(?:-[a-f0-9]+)?$/.test(q.get('daniel'))){
   endlos=true;knopf('Hören & nachspielen');
   text('Text','Daniel spielt vor. Nach zwei Klicktönen bist du dran. Die Stelle wiederholt sich bis zur Pause.');
 }
 if(geteilt){
   eingabe.value=geteilt.slice(0,4096);fuellung();wunschfeld(true);
   const tik=tikLink(geteilt);
   if(tik)wunsch(tik);
   else if(q.has('songurl')&&Songlink.finden(geteilt))link(Songlink.finden(geteilt));
   try{history.replaceState(history.state,'',location.pathname)}catch{}
 }
}
return Object.freeze({oeffnen,pausieren:pause,
 fortfahren(){
   if(ansicht==='start'&&!root.hidden&&(passendeStelle()?.art==='einzeln'||!fortgesetzt&&startschritt()))inRuhe(true);
 },
 get wechselbar(){
   return document.getElementById('profilForm').hidden&&!root.hidden&&!laeuft&&!aufnahme&&!schritte?.spielt&&(el('Form').hidden||!eingabe.value&&document.activeElement!==eingabe)&&
     el('Video').hidden&&el('Spiegel').hidden&&!document.querySelector('dialog[open]:not(#lernprofil)');
 }
});
})();
