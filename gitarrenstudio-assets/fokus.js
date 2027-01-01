/* Der Unterricht besitzt jeweils genau eine Audiouhr und eine aktive Runde.
   Unterbrechen verwirft auch verspätete Erlaubnisse, Messungen und Antworten. */
window.FokusUnterricht=(()=>{
'use strict';
const el=id=>document.getElementById('f'+id),root=document.getElementById('fokus');
const P=FokusPlan, schluessel='aban.daniel.einzel.v1';
const speicher=window.Schueler?.key(schluessel)||schluessel;
const fenster=el('Blatt'),eingabe=el('Wunsch');
const zahl=(x,min,max)=>Number.isInteger(x)&&x>=min&&x<=max;
const text=(id,v)=>el(id).textContent=v;
const meldung=(id,v='')=>{text(id,v);el(id).hidden=!v};
const tempo=x=>Math.max(40,Math.min(156,x));
const abbruch=Symbol('Stundenwechsel');
const hinweis=t=>meldung('Hinweis',t);
const noten={D:'↓',U:'↑',K:'K',N:'N',T:'T',g:'t',p:'p',i:'i',m:'m',a:'a','.':'·'};
const technik={
 einmal:'Einmal abwärts. Lass den Akkord vier Schläge klingen.',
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
let nummer=0,wartend,rahmen,ansicht='start',quelle,lektionNr=0,sprachhinweis=false;
function pruefen(n){if(n!==nummer)throw abbruch}
function warten(n,ms){
 pruefen(n);
 return new Promise((ok,ab)=>{
   const zeit=setTimeout(()=>{wartend=null;ok()},Math.max(0,ms));
   wartend=()=>{clearTimeout(zeit);ab(abbruch)};
 });
}
function blick(modus){bild?.kamera(kamera==='auto'?modus:kamera)}
function stelle(){
 return kurs.title+(kurs.chords.length>1?' · Takt '+(takt+1)+'/'+kurs.chords.length:'')+' · '+bpm+' BPM';
}
function kopf(zustand,titel,detail=stelle(),satz=''){
 text('Zustand',zustand);text('Lektion',detail);text('Titel',titel);text('Text',satz);
}
function knopf(label,extras=false){
 el('Start').querySelector('span').textContent=label;
 el('Start').querySelector('use').setAttribute('href',laeuft?'#stop':'#play');
 el('Nochmal').hidden=el('Weiter').hidden=!extras;
 root.classList.toggle('laeuft',laeuft);
}
function mikroText(){
 const an=ohr?.aktiv;
 el('Mikro').classList.toggle('aktiv',!!an);
 el('Mikro').setAttribute('aria-pressed',String(mikro));
 el('Mikro').querySelector('span').textContent=an?'Mikrofon an · ausschalten':
   !mikro?'Ohne Mikrofon · einschalten':laeuft?'Ohne Auswertung · Mikrofon wählen':'Mit Mikrofon · dein Ton bleibt hier';
}
function packen(){
 const {title,chords,pattern,eigen,n,bpm:ziel}=kurs;
 return {...stand,kurs:{title,chords,pattern,eigen,n,bpm:ziel},takt,bpm,lektionNr};
}
function speichern(){
 fortgesetzt=true;
 try{localStorage.setItem(speicher,JSON.stringify(packen()))}catch{hinweis('Dein Browser speichert diese Stunde nur bis zum Schliessen.')}
}
function laden(d){
 const k=d?.kurs;
 if(!k||typeof k.title!=='string'||k.title.length>84||!k.title.trim()||!Object.hasOwn(P.muster,k.pattern)||
   !Array.isArray(k.chords)||!zahl(k.chords.length,1,32)||!k.chords.every(a=>typeof a==='string'&&Object.hasOwn(P.tab,a))||
   (k.eigen!==undefined&&(typeof k.eigen!=='string'||!/^(?=.*[DU])[.DU]{8}$/.test(k.eigen)))||
   !zahl(k.bpm,40,156)||!zahl(d.bpm,40,156)||!zahl(d.takt,0,k.chords.length-1)||
   !zahl(d.runden,0,1e7)||!zahl(d.sauber,0,d.runden)||!zahl(d.lektionNr,0,P.anzahl-1)||
   !Array.isArray(d.tage)||d.tage.length>366||!d.tage.every(v=>typeof v==='string'&&/^\d{4}-\d\d-\d\d$/.test(v)))return false;
 const neu=zahl(k.n,0,P.anzahl-1)?P.lektion(k.n):P.lieder.find(l=>l.title===k.title)||
   {title:k.title,chords:k.chords.slice(),bpm:k.bpm,pattern:k.pattern,eigen:k.eigen};
 if(d.takt>=neu.chords.length)return false;
 kurs=neu;
 stand={tage:[...new Set(d.tage)],runden:d.runden,sauber:d.sauber};
 takt=d.takt;bpm=d.bpm;lektionNr=d.lektionNr;fortgesetzt=true;
 return true;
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
 if(takt+1<kurs.chords.length)takt++;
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
 nummer++;laeuft=false;quelle?.terminate();quelle=null;
 wartend?.();wartend=null;cancelAnimationFrame(rahmen);spracheAus();
 stimme?.stopp();ohr?.stop();Sound.stop();
 bild?.zuhoeren(false);bild?.spielen(null);blick('lehrer');
 root.classList.remove('spielzeit','laeuft');
 el('Takt').hidden=true;griffzeigen();meldung('Korrektur');hinweis();mikroText();
}
function pause(){
 ende();ansicht='pause';
 kopf('Pause',kurs.title,'Takt '+(takt+1)+' · '+bpm+' BPM');
 knopf('Weiterüben',true);
}
function startseite(){
 ende();ansicht='start';
 bild.griff(P.istBeat(kurs.pattern)?'M':kurs.chords[takt]);
 if(fortgesetzt)kopf('Gitarrenlehrer',kurs.title,'Weiter bei Takt '+(takt+1)+' · '+bpm+' BPM');
 else kopf('Gitarrenlehrer','Was möchtest du spielen?','Deine erste Stunde');
 knopf(fortgesetzt?'Weiterüben':'Unterricht starten');
}
function bereit(){
 const p=Sound.unlock();
 if(kontext!==Sound.kontext()){
  kontext=Sound.kontext();ohr=FokusOhr.create(kontext);
  stimme=FokusStimme.create(kontext,(t,modus)=>{
    text('Text',t);
    if(modus==='Untertitel')text('Zustand','Zum Mitlesen');
  });
 }
 bild.sprechen(stimme);
 return p;
}
async function sag(n,inhalt,stil='erklaeren'){
 pruefen(n);
 const s=FokusStimme.satz(inhalt)||inhalt;
 if(el('Zustand').textContent==='Zum Mitlesen')text('Zustand','Deine Stunde');
 text('Text',s);
 if(ansage)await stimme.sag(s,stil);
 else await warten(n,Math.max(1250,s.length*51));
 pruefen(n);
}
// Die Saiten stehen von tief nach hoch. Die gleichen Bünde nutzt die Wiedergabe.
function griffzeigen(griff){
 const box=el('Griff');
 box.hidden=!griff;
 if(!griff)return;
 const finger={Em:'023000',Am:'002310',D:'000132',C:'032010',G:'210004',E:'023100',
  A:'001230',F:'003211',G7:'320001',D7:'000213'};
 const kuppe=['','Zeige','Mittel','Ring','Klein'];
 box.replaceChildren(...[...P.tab[griff]].map((bund,i)=>{
   const saite=document.createElement('span'),name=document.createElement('b'),lage=document.createElement('small');
   name.textContent='EADGHe'[i];
   const frei=bund==='0'||bund==='x';
   if(!frei)saite.className='gedrueckt';
   lage.textContent=frei?(bund==='x'?'aus':'leer'):'Bund '+bund;
   const fingername=kuppe[finger[griff][i]];
   saite.append(name,lage,fingername);
   saite.setAttribute('aria-label',name.textContent+' · '+lage.textContent+(fingername?' · '+fingername+'finger':''));
   return saite;
 }));
}
function raster(plan,start,einzaehlen=false){
 cancelAnimationFrame(rahmen);
 root.classList.add('spielzeit');
 const box=el('Takt');box.hidden=false;
 const felder=[...plan.pat].map((c,j)=>{
   const span=document.createElement('span'),label=document.createElement('small');
   label.textContent=j%2?'&':String(j/2+1);
   span.className=c==='.'?'leer':'';
   span.append(label,noten[c]);return span;
 });
 box.replaceChildren(...felder);
 let vorher=-10,bar=-1;
 function bildwechsel(){
   const zeit=Sound.audible()-start;
   const pos=Math.floor(zeit/plan.step);
   if(pos!==vorher){
     vorher=pos;
     if(einzaehlen&&pos<0)text('Titel','Einzählen · '+Math.max(1,5+Math.floor(pos/2)));
     if(einzaehlen&&pos>=0&&bar===-1)text('Titel',P.istBeat(plan.typ)?'Du spielst':'Du spielst · '+plan.bars[0]);
     if(pos>=0&&bar!==Math.floor(pos/8)&&zeit<plan.dauer){
       bar=Math.floor(pos/8);
       if(plan.bars.length>1){
          text('Titel','Takt '+(bar+1)+' · '+plan.bars[bar]);
          if(plan.bars.length===kurs.chords.length)text('Lektion',kurs.title+' · '+bpm+' BPM');
       }
     }
     felder.forEach((f,j)=>f.classList.toggle('jetzt',pos>=0&&pos%8===j&&zeit<plan.dauer));
   }
   if(zeit<plan.dauer)rahmen=requestAnimationFrame(bildwechsel);
 }
 bildwechsel();
}
function rasterAus(){
 cancelAnimationFrame(rahmen);el('Takt').hidden=true;root.classList.remove('spielzeit');
 bild.spielen(null);bild.zuhoeren(false);blick('lehrer');
}
async function spielen(n,plan,kameraWunsch='rechts'){
 pruefen(n);
 const start=await Sound.vorspiel(plan.hits,[],null,{etude:true});pruefen(n);
 if(start===null)throw Error('Kein Ton');
 blick(kameraWunsch);bild.spielen(plan,start);raster(plan,start);
 await warten(n,(start+plan.dauer-Sound.audible())*1000+85);pruefen(n);
 rasterAus();
}
async function schueler(n,plan,typ){
 const puls=plan.step*2;
 kopf(ohr.aktiv?'Ich höre zu':'Zum Nachspielen','Einzählen',stelle(),(P.istBeat(plan.typ)?'':plan.bars[0]+' · ')+(!ohr.aktiv?'Ohne Wertung':typ==='akkord'?'Akkord und Timing':'Nur Timing'));
 const klick=await Sound.vorspiel([],[0,puls,2*puls,3*puls]);pruefen(n);
 if(klick===null)throw Error('Kein Puls');
 const eins=klick+4*puls;
 raster(plan,eins,true);bild.zuhoeren(true);
 // Das Fenster wird vorab auf der Audiouhr positioniert. So bleibt auch
 // bei einem langsamen Kamerawechsel die Eins vollständig im Fenster.
 const versatz=Math.min(.21,puls*.41),dauer=plan.dauer+versatz;
 let wert=null;
 if(ohr.aktiv){
  wert=await ohr.hoere({dauer,typ,ab:eins-versatz,akkord:plan.bars[0],zeiten:plan.hits.map(h=>h.zeit+versatz),
    onTon:t=>{if(n===nummer&&t.akkord&&t.akkord!=='?')meldung('Korrektur','Gehört · '+t.akkord)}});
  pruefen(n);
  if(wert.abbruch){wert=null;mikroText();hinweis('Mikrofon unterbrochen. Wir üben ohne Wertung weiter.')}
 }else await warten(n,1000*(eins+plan.dauer-Sound.audible()));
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
 return kurs.eigen?'Die Pfeile sind mein Vorschlag für den ersten Takt.':technik[kurs.pattern];
}
async function vormachen(n,plan,neu,verbinden){
 const g=plan.bars[0],beat=P.istBeat(kurs.pattern),zupfen=kurs.pattern==='zupfen';
 bild.griff(beat?'M':g);
 const name=P.formen[g]?AkkordOhr.name(g):g;
 kopf(beat||verbinden?'Ich zeige den Anschlag':'Ich zeige dir den Griff',beat?'Die Schlaghand':name);
 if(verbinden){
   blick('rechts');
   await sag(n,['kurs3','stueck3','griff2','stueck1','griff4','stueck5','kurs5'][takt%7]);
 }else if(neu){
  if(!beat){
   blick('links');griffzeigen(g);
   await sag(n,FokusStimme.satz(g)||grifftext[g]);
   if(P.formen[g]&&(kurs.n===0||kurs.pattern==='einmal'))await sag(n,grifftext[g]);
  }
  griffzeigen();blick('rechts');
  text('Zustand','Schlaghand');
  await sag(n,beat?'vorspielBeat':zupfen?'vorspielMelodie':'vormachen');
  if(!kurs.eigen&&takt===0)await sag(n,technik[kurs.pattern]);
 }else{
   text('Zustand','Wiederholung');
   await sag(n,'nochmal','langsam');
 }
 kopf('Ich spiele vor',beat?'Kick und '+(kurs.pattern==='beat'?'Snare':'Tap'):g+' · '+bpm+' BPM',stelle(),
   beat?'K Kick · N Snare · T Tap':zupfen?'p Daumen · i Zeige- · m Mittel- · a Ringfinger':'↓ Abschlag · ↑ Aufschlag · Punkt = Pause');
 await spielen(n,plan,!beat&&kurs.pattern==='einmal'?'links':'rechts');
}
async function fehler(n,r,griff,typ){
 const falsch=typ==='akkord'&&r.akkord!==griff&&r.akkord!=='?';
 kopf('Mein Tipp',falsch?r.akkord+' gehört · Ziel '+griff:'Wir nehmen uns Zeit');
 if(falsch){
   blick('links');griffzeigen(griff);
   const [key,hinweis]=AkkordOhr.rat(griff,r.akkord);
   await sag(n,FokusStimme.satz(key)||hinweis,'korrektur');
   griffzeigen();
   // Nur die beiden erkannten Akkordsymbole nachspielen, nie eine Aufnahme des Schülers.
   const p=P.plan({chords:[r.akkord,griff],pattern:'einmal'},0,120,2);
   text('Text','Hör den Unterschied. Erst '+r.akkord+', dann '+griff+'.');
   await spielen(n,p,'links');
 }else{
   await sag(n,typ==='akkord'&&r.akkord==='?'&&r.anzahl?'unklar':r.hinweis,'korrektur');
 }
 if(r.anzahl&&bpm>40){
   bpm=tempo(bpm-6);speichern();text('Lektion',stelle());
   await sag(n,'langsamer','langsam');
 }
}
async function stunde(n,erst){
 let fehlschlag=0,stille=0,durch=0,treffer=0,wiederholung=false;
 if(erst&&ohr.aktiv)await stimmen(n,false);
 kopf('Deine Stunde',kurs.title);
 await sag(n,kurs.chords.length>1?'startStueck':'tonAn');
 if(kurs.tip)await sag(n,kurs.tip);
 // Ein Lied bis zum Schluss führen. Im offenen Kurs nach sechs Takten pausieren.
 const ziel=kurs.n===undefined?kurs.chords.length-takt:6;
 while(durch<ziel){
   pruefen(n);
   const plan=P.plan(kurs,takt,bpm);
   const griff=plan.bars[0],typ=P.formen[griff]&&['einmal','easy','pop','funk'].includes(kurs.pattern)&&!kurs.eigen?'akkord':'rhythmus';
   const neu=!fehlschlag&&!wiederholung;
   await vormachen(n,plan,neu,neu&&durch>0&&takt>0&&griff===kurs.chords[takt-1]);
   kopf('Du bist dran',P.istBeat(kurs.pattern)?'Dein Rhythmus':griff+' · '+bpm+' BPM');
   await sag(n,['anschlag','du','nachspiel'][(durch+fehlschlag)%3]);
   const r=await schueler(n,plan,typ);
   if(r){
    const ok=r.quote>=.8&&r.anzahl>0;
    if(r.anzahl)messen(ok);
    if(!ok){
      if(!r.anzahl)stille++;
      else stille=0;
      fehlschlag++;
      if(stille>=2||fehlschlag>=3){
        kopf('Kurze Pause',stille>=2?'Ich warte auf dich':'Jetzt einzeln üben');
        await sag(n,stille>=2?'bereit':typ==='akkord'?'langsam':'rhythmus4','langsam');
        return stille>=2?'Bei deinem nächsten Einsatz bin ich wieder da.':'Dieser Takt bleibt zum Weiterüben offen.';
      }
      await fehler(n,r,griff,typ);
      continue;
    }
    treffer++;stille=0;bild.freuen();
    kopf('Rückmeldung',r.treffer+' von '+plan.hits.length+' im Takt',
     typ==='akkord'?griff+' erkannt · '+bpm+' BPM':'Timing · '+bpm+' BPM');
    const festigen=fehlschlag>0||kurs.chords.length===1&&!wiederholung;
    const lob=festigen?'lob':typ==='akkord'?'ok':r.hinweis;
    await sag(n,lob,'lob');
    if(festigen){
      wiederholung=true;fehlschlag=0;
      await sag(n,P.istBeat(kurs.pattern)?'rhythmus2':kurs.pattern==='zupfen'?'zupfen2':'griff4');
      continue;
    }
    if(bpm<kurs.bpm)bpm=Math.min(kurs.bpm,bpm+3);
   }
   durch++;fehlschlag=0;wiederholung=false;
   const letzter=takt+1===kurs.chords.length;
   if(letzter&&kurs.chords.length>1){
     kopf('Zusammenspielen','Das ganze Stück',kurs.title);
     await sag(n,'ganz','freude');
     text('Text','Spiel mit mir. Wir bleiben bei '+bpm+' BPM.');
     await spielen(n,P.plan(kurs,0,bpm,kurs.chords.length),'lehrer');
   }
   const fertig=letzter&&(kurs.n===undefined||kurs.n===P.anzahl-1);
   weiter();
   if(fertig||durch===ziel)break;
   kopf('Es geht weiter',kurs.title);
   await sag(n,letzter?'weiterKurs':'weiter');
   if(kurs.n!==undefined&&durch%2===0)await sag(n,durch===2?'kurs3':'kurs5');
 }
 await sag(n,kurs.n===undefined&&kurs.chords.length>1?'ende':'fertig');
 return treffer?treffer+(treffer===1?' Takt':' Takte')+' im Ziel.':'Die Runde war ohne Bewertung.';
}
async function starten(modus='lernen',daten){
 const erst=!fortgesetzt;
 ende();filmZu();fenster.close();
 const n=nummer;
 ansicht=modus;laeuft=true;knopf('Pause',true);
 kopf('Deine Stunde',kurs.title);
 try{
   const ton=bereit();
   const mit=modus==='stimmen'||modus==='idee'||modus==='lernen'&&mikro;
   const verbindung=mit?ohr.start().catch(()=>false):false;
   if(mit)text('Text','Du kannst dein Mikrofon zum Nachspielen freigeben.');
   await ton;pruefen(n);
   if(mit){
     const ok=await verbindung;pruefen(n);
     if(!ok){mikro=false;hinweis('Kein Mikrofon. Du kannst ohne Bewertung mitspielen.')}
   }
   mikroText();
   let fazit='';
   if(modus==='idee'){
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
         fazit=await stunde(n,false);
       }else fazit='Ich brauche zwei deutliche Anschläge. Versuch es mit einem einzigen Griff.';
     }else fazit='Für deinen eigenen Rhythmus brauche ich das Mikrofon oder eine Tondatei.';
   }else if(modus==='stimmen')await stimmen(n,true);
   else if(modus==='antwort'){
     kopf('Daniel antwortet','Deine Frage',kurs.title);
     await sag(n,daten);fazit=daten;
   }else if(modus==='ganz'){
     await sag(n,kurs.chords.length>1?'ganz':'vormachen');
     text('Text',erklaerung());await spielen(n,P.plan(kurs,0,bpm,kurs.chords.length),'lehrer');
   }else{
     speichern();fazit=await stunde(n,erst);
   }
   pruefen(n);
   pause();
   if(fazit)text('Text',fazit);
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
function element(tag,t){
 const a=document.createElement(tag);a.textContent=t;el('Inhalt').append(a);return a;
}
function taste(t,fn,klasse=''){
 const b=element('button',t);
 b.className=klasse;b.onclick=fn;return b;
}
function blatt(t){
 if(laeuft||aufnahme)pause();
 filmZu();text('FensterTitel',t);el('Inhalt').replaceChildren();
 if(!fenster.open)fenster.showModal();
 fenster.scrollTop=0;
}
function datei(){fenster.close();el('Datei').click()}
function ladeLink(url){
 fenster.close();ende();filmZu();
 laeuft=true;knopf('Abbrechen');
 kopf('Deine Aufnahme','Ich lade die Tondatei',new URL(url).hostname);
 const n=nummer;
 const fehler=()=>{
   if(n!==nummer)return;
   pause();hinweis('Dieser Link ist nicht direkt lesbar. Du kannst die Tondatei vom Gerät wählen.');
 };
 try{
   bereit().catch(fehler);
   const worker=quelle=new Worker('gitarrenstudio-assets/liedquelle.js?v=1');
   worker.onerror=fehler;
   worker.onmessage=({data})=>{
     if(worker!==quelle)return;
     if(data?.file)einlesen(data.file);else fehler();
   };
   worker.postMessage(url);
   warten(n,45000).then(fehler,()=>{});
 }catch{fehler()}
}
function link(s){
 let q;
 try{q=Songlink.lesen(s)}catch{hinweis('Dieser Link ist unvollständig. Ein Songtitel geht auch.');return}
 blatt('Mit einem Link üben');
 if(q.video){
   if(q.video==='uJJTvSQGmBQ'&&!q.start&&!/[?&#](?:t|start)=/.test(s))q.start=150;
   const zeit=Math.floor(q.start/60)+':'+String(q.start%60).padStart(2,'0');
   taste('YouTube ab '+zeit+' anzeigen',()=>{
     fenster.close();video(q);
     kopf('Dein Video','Finde den Puls','YouTube · '+zeit,'Nach vier Tipps üben wir ein eigenes Schlagmuster in deinem Tempo.');
   },'fHaupt');
   q.url='https://www.youtube.com/watch?v='+q.video+'&t='+q.start+'s';
 }
 if(q.datei&&!window.FokusPortabel){
   element('p','Ist das eine direkte Audiodatei? Ich kann sie von '+new URL(q.datei).hostname+' laden, wenn der Anbieter das erlaubt.');
   taste('Tondatei analysieren',()=>ladeLink(q.datei),'fHaupt');
 }
 const a=element('a','Original öffnen ↗');a.href=q.url||q.datei;a.target='_blank';a.rel='noreferrer noopener';
 element('p','Ich kann den Ton eines Players hier nicht auslesen. Eine eigene Datei gibt mir den Rhythmus für einen Übetakt. Oder wir starten mit einem Pop-Beispiel in E-Moll.');
 taste('Eigene Datei wählen',datei);
 taste('Pop-Strumming üben',()=>wahl(P.lesen('Pop')));
}
async function einlesen(f){
 if(!f)return;
 ende();filmZu();const n=nummer;
 if(f.size>60*1024*1024){pause();hinweis('Wähle einen kurzen Ausschnitt bis 60 MB.');return}
 laeuft=true;knopf('Abbrechen');
 kopf('Lokale Analyse','Ich suche die Einsätze','Die ersten 30 Sekunden');
 let k;
 try{
   await bereit();pruefen(n);
   const daten=await f.arrayBuffer();pruefen(n);
   const ton=await kontext.decodeAudioData(daten);pruefen(n);k=P.clip(ton);
 }catch{}
 if(n!==nummer)return;
 if(k)wahl(k);
 else{pause();hinweis('Kein klarer Puls oder unbekanntes Format. Probiere einen kurzen MP3- oder WAV-Ausschnitt.')}
}
function auswahlBlatt(gesucht=''){
 blatt('Was möchtest du spielen?');
 if(gesucht)element('p','«'+gesucht.slice(0,64)+'» habe ich noch nicht als Lied. Mit einer eigenen Aufnahme kann ich einen Übetakt vorschlagen.');
 taste('Audio oder Video wählen',datei,'fHaupt');
 element('h3','Vereinfachte Liedbegleitungen');
 for(const lied of P.lieder){
  const b=taste(lied.title,()=>wahl(lied),'fLied');
  const klein=document.createElement('small');klein.textContent=lied.chords.length+' Takte';b.append(klein);
 }
 element('h3','Schritt für Schritt');
 for(let i=0;i<P.anzahl;i++){
   const k=P.lektion(i);taste((i+1)+' · '+k.title,()=>wahl(k),'fLied');
 }
}
function paar(){
 fenster.close();
 FokusPaar.open({video:el('Spiegel'),exportieren:packen,importieren:d=>{
    if(!laden(d))return false;
    speichern();startseite();return true;
 }});
 if(window.FokusPortabel)document.getElementById('fpZwei').hidden=true;
}
function menue(){
 blatt('Deine Stunde');
 taste('Lieder & Übungen',()=>auswahlBlatt(),'fHaupt');
 taste('Hör mir zu',()=>{mikro=true;starten('idee')});
 taste('Stimmen',()=>{mikro=true;starten('stimmen')});
 taste('Ganz vorspielen',()=>starten('ganz'));
 taste('Eigene Datei',datei);
 element('h3',stelle());
 taste('− 6 BPM',()=>{bpm=tempo(bpm-6);speichern();menue()});
 taste('+ 6 BPM',()=>{bpm=tempo(bpm+6);speichern();menue()});
 taste('Von vorne',()=>{takt=0;starten()});
 taste('Weiterüben',()=>starten());
 element('h3','Kamera');
 for(const [k,t] of Object.entries({auto:'Automatisch',lehrer:'Daniel',links:'Greifhand',rechts:'Schlaghand',ich:'Mein Blick'})){
   taste(t,()=>{kamera=k;blick('lehrer');fenster.close()}).setAttribute('aria-pressed',String(kamera===k));
 }
 if(document.fullscreenEnabled) taste(document.fullscreenElement?'Vollbild beenden':'Vollbild',async()=>{
   try{
     if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();
     fenster.close();
   }catch{element('p','Vollbild ist hier nicht verfügbar.')}
 });
 element('h3',window.Schueler?.name||'Lernstand');
 element('p',stand.tage.length+' Übungstage · '+stand.sauber+' von '+stand.runden+' gemessenen Takten im Ziel. Nur hörbare Versuche zählen.');
 taste('Kamera & Lernstand',paar);
 if(!window.FokusPortabel){
  taste('Profil wechseln',()=>{fenster.close();document.getElementById('werLernt')?.click()});
  taste('Alle Kurse im Studio',verlassen);
 }
}
function fuellung(){
 const voll=!!eingabe.value.trim();
 el('Los').hidden=!voll;el('Auswahl').hidden=voll;
}
function wunsch(s){
 const t=s.trim().replace(/^(hey )?daniel[ ,]+/i,'');
 if(!t)return;
 eingabe.blur();eingabe.value='';fuellung();
 if(laeuft||aufnahme)pause();
 const u=t.match(/(?:https?:\/\/|www\.|youtu\.be\/|youtube\.com\/)\S+/i);
 if(u){link(u[0]);return}
 const a=P.normal(t);
 if(/^(pause|stopp?|aufhoren)$/.test(a)){pause();return}
 if(/^(hormirzu|horemirzu|horzu|ichspielediretwasvor|meinrhythmus|nachspielen)$/.test(a)){mikro=true;starten('idee');return}
 if(/^(stimmen|stimmer|gitarrestimmen|toncheck|stimme?meinegitarre)$/.test(a)){mikro=true;starten('stimmen');return}
 if(/^(lied|lieder|songs|ubungen|auswahl|musik)$/.test(a)){auswahlBlatt();return}
 if(/^(eigenedatei|aufnahme|datei|hochladen)$/.test(a)){datei();return}
 if(/^(weiter|weiteruben|los|unterrichtstarten|start|nochmal|nocheinmal|wiederholen|fortsetzen)$/.test(a)){starten();return}
 if(/^(nachster?takt|nachsteubung|weiterzumnachsten|uberspringen)$/.test(a)){weiter();starten();return}
 if(/(vonvorn|vonanfang)/.test(a)){takt=0;starten();return}
 if(/^(bitte)?(spiel.*(ganz|vor)|vorspielen|ganzesstuck)$/.test(a)){starten('ganz');return}
 if(/(langsamer|schneller|halbestempo|normalestempo)/.test(a)||/^\d{2,3}bpm$/.test(a)){
   bpm=tempo(a.includes('langsamer')?bpm-8:a.includes('schneller')?bpm+8:a.includes('halbes')?Math.round(bpm/2):parseInt(a)||kurs.bpm);
   starten();return;
 }
 if(/(greifhand|griffhand|anschlaghand|schlaghand|kamera|meinblick|zeigdaniel)/.test(a)){
  kamera=/greifhand|griffhand/.test(a)?'links':/schlaghand/.test(a)?'rechts':/meinblick/.test(a)?'ich':/auto/.test(a)?'auto':'lehrer';
  starten();return;
 }
 if(/^(wieso|was|warum|wie|wo|welche|wer|wann)\b/i.test(t)){
   const gr=P.lesen(t)?.chords[0]||kurs.chords[takt];
   const antwort=/greif|griff|finger|saite/.test(a)?grifftext[gr]:
      /rhythm|anschlag|schlagmuster/.test(a)?erklaerung():window.FragDaniel?.lokal(t);
   if(antwort){starten('antwort',String(antwort).slice(0,360));return}
 }
 const k=P.lesen(t);
 if(k)wahl(k);else auswahlBlatt(t);
}
function befehl(){
 const Erkennung=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(aufnahme){spracheAus();hinweis();return}
 if(laeuft)pause();
 if(!Erkennung){hinweis('Hier versteht dein Browser nur getippte Wünsche.');eingabe.focus();return}
 const an=()=>{
   fenster.close();
   try{
    bereit().catch(()=>{});
    const r=aufnahme=new Erkennung();
    r.lang='de-DE';r.continuous=false;r.interimResults=false;
    r.onresult=e=>{
      if(r!==aufnahme)return;
      const s=e.results[0]?.[0]?.transcript||'';
      spracheAus();hinweis();wunsch(s);
    };
    r.onerror=()=>{if(r===aufnahme){spracheAus();hinweis('Ich konnte dich nicht verstehen. Tippe deinen Wunsch ein.')}};
    r.onend=()=>{if(r===aufnahme){spracheAus();hinweis()}};
    r.start();el('Sprache').setAttribute('aria-pressed','true');hinweis('Ich höre deinen Wunsch …');
   }catch{spracheAus();hinweis('Die Spracherkennung ist hier nicht verfügbar.')}
 };
 if(sprachhinweis){an();return}
 blatt('Sag mir deinen Wunsch');
 element('p','Für diesen Wunsch kann dein Browser deine Stimme an seinen Spracherkennungsdienst senden. Beim Gitarrenspiel bleibt die Auswertung auf deinem Gerät.');
 taste('Jetzt sprechen',()=>{sprachhinweis=true;an()},'fHaupt');
 taste('Lieber tippen',()=>{fenster.close();eingabe.focus()});
}
let zurueck='';
function pfad(adresse){
 try{history.replaceState(history.state,'',adresse)}catch{}
}
function verlassen(wechsel){
 ende();filmZu();FokusPaar.close();fenster.close();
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
 root.hidden=false;bild=FokusBild.start();startseite();
}
function unterbrechen(){
 if(root.hidden)return;
 if(laeuft||aufnahme)pause();
 filmZu();
 // Der Dateiwähler kann die Seite auf Android vorübergehend ausblenden.
 if(!document.querySelector('#fpDateien[open]')||!el('Spiegel').hidden)FokusPaar.close();
}
el('Start').onclick=()=>{
 if(laeuft)pause();
 else if(eingabe.value.trim())wunsch(eingabe.value);
 else starten();
};
el('Weiter').onclick=()=>{weiter();starten()};
el('Nochmal').onclick=()=>starten();
function stimmschalter(){
 el('Stimme').setAttribute('aria-pressed',String(ansage));
 el('Stimme').title=ansage?'Stimme ausschalten':'Stimme einschalten';
 el('Stimme').setAttribute('aria-label',el('Stimme').title);
 if(!ansage)stimme?.stopp();
};
el('Stimme').onclick=()=>{
 ansage=!ansage;stimmschalter();
 try{localStorage.setItem(speicher+'.stimme',String(ansage))}catch{}
};
try{
 ansage=localStorage.getItem(speicher+'.stimme')!=='false';
 mikro=localStorage.getItem(speicher+'.mikro')!=='false';
}catch{}
stimmschalter();
el('Mikro').onclick=()=>{
 mikro=!mikro;
 try{localStorage.setItem(speicher+'.mikro',String(mikro))}catch{}
 if(!mikro){ohr?.stop();if(ansicht==='stimmen'||ansicht==='idee')pause()}
 else if(laeuft&&ansicht==='lernen')starten();
 mikroText();
};
el('Form').onsubmit=e=>{e.preventDefault();wunsch(eingabe.value)};
eingabe.oninput=fuellung;
eingabe.onfocus=()=>{if(laeuft)pause()};
el('Menu').onclick=menue;
el('Zu').onclick=()=>fenster.close();
fenster.addEventListener('close',()=>{
 if(!root.hidden&&!laeuft&&ansicht==='pause')text('Lektion','Takt '+(takt+1)+' · '+bpm+' BPM');
});
el('Auswahl').onclick=()=>auswahlBlatt();
el('Sprache').onclick=befehl;
el('Datei').onchange=e=>{const f=e.target.files[0];e.target.value='';einlesen(f)};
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
 if(e.key==='Escape'&&(laeuft||aufnahme))pause();
 if(e.key===' '&&e.target===document.body&&!e.repeat){e.preventDefault();el('Start').click()}
 if(e.target.closest('#fokus')||e.target===document.body)e.stopPropagation();
},true);
try{laden(JSON.parse(localStorage.getItem(speicher)))}catch{}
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
 if(geteilt){
   eingabe.value=geteilt.slice(0,1024);fuellung();
   try{history.replaceState(history.state,'',location.pathname)}catch{}
 }
}
return Object.freeze({oeffnen,pausieren:pause});
})();
