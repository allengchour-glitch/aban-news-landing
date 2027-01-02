// Eine persönliche Stunde besteht aus kurzen musikalischen Antworten.
// Auf dem Gerät bleiben nur Übezeit, Auswahl und Resultate, kein Audio.
window.DanielStunde=(()=>{
 'use strict';
 const P=FokusPlan;
 const teile=['Einspielen','Nachspielen','Feinschliff','Duett'];
 const stufen=['Einstieg','Aufbau','Profi'];
 const stil={auto:'Daniel wählt',finger:'Fingerstyle',wechsel:'Akkorde',plektrum:'Plektrum',beat:'Percussion',lied:'Aktuelles Stück',
   blues:'Blues',flamenco:'Flamenco',jazz:'Jazz',metal:'Metal',rock:'Rock',pop:'Pop',solo:'Improvisieren',
   bend:'Bending',vibrato:'Vibrato',hybrid:'Hybrid Picking',tap:'Tapping',ohr:'Gehörtraining'};
 const band={auto:'Automatisch',akustik:'Akustik',pop:'Pop',rock:'Rock',funk:'Funk',aus:'Ohne Band'};
 // Je ein Takt pro Griff. Die rechte Hand arbeitet mit denselben Saiten wie Daniel.
 const wege={
   finger:['Em Am C G','zupfen wechselbass canto taktteile tremolo','Der Daumen gibt den Puls. Lass die Melodie darüber singen.'],
   wechsel:['Em Am C G','easy folk pop vorziehen funk','Löse den Druck kurz vor dem Wechsel. Die Schlaghand pendelt weiter.'],
   plektrum:['Em C G D','bogenweg plektrumballade saitensprung melodielauf blaugras','Lass nur die Spitze überstehen. Bewege sie dicht über der nächsten Saite.'],
   beat:['Em','beat backbeat antwort leisetaps paradiddle','Tiefe Schläge mit dem Ballen am Steg, helle mit zwei Kuppen am Schlagbrett.'],
   blues:['A A A A D D A A E D A E','easy folk bassmelodie funk vorziehen','Zwölf Takte in A. In Takt neun geht es auf E, dann über D zurück nach A.'],
   flamenco:['Am G F E','easy spanisch spanisch zweidrei tremolo','Kadenz im Flamenco-Stil. Lass den Weg von F nach E besonders deutlich klingen.'],
   jazz:['Am D7 G G','easy off funk vorziehen umkehrpunkt','Zwei, fünf, eins in G-Dur. Im Wechsel von D sieben zu G löst sich die Spannung.'],
   metal:['Em C D Em','easy plektrum wechselbass saitensprung querlauf','Dämpfe am Steg nur leicht ab. Spiel die kurzen Töne gleichmässig und präzise.'],
   rock:['E A D A','easy folk pop funk zweidrei','Die Akzente auf zwei und vier tragen den Groove. Lass die Schulter tief.'],
   pop:['G D Em C','easy pop folk vorziehen taktteile','Spiel die Aufschläge locker über die drei dünnsten Saiten.'],
   solo:['Am C G Em','zupfen ballade wechselbass fingerspur canto','Antworte mit eigenen Tönen. Auf der hohen E-Saite passen leer, Bund drei und fünf.'],
   ohr:['Em E Am A','einmal easy folk pop off','Hör zuerst nur zu. Erkennst du Dur oder Moll, bevor du den Griff siehst?'],
   hybrid:['Em Am C G','zupfen','Plektrum zwischen Daumen und Zeigefinger. Bass mit der Spitze, H mit Mittel- und hohes E mit Ringfinger.'],
   bend:['D','zupfen','Auf der H-Saite im dritten Bund liegt D. Zieh den Ton mit zwei Stützfingern bis zum E der leeren hohen Saite.'],
   vibrato:['D','zupfen','H-Saite, dritter Bund. Lass das D erst stehen. Dann leicht ziehen und immer exakt zum D zurückkehren.'],
   tap:['Em','zupfen','Zupfe die D-Saite leer. Klopfe mit dem rechten Zeigefinger knapp hinter den zweiten Bund und ziehe seitlich zur leeren Saite ab.']
 };
 const spezial=k=>['tap','vibrato','bend','hybrid'].includes(k);
 const int=(x,a,b,d)=>Number.isInteger(x)&&x>=a&&x<=b?x:d;
 const wahl=(x,aus,d)=>typeof x==='string'&&Object.hasOwn(aus,x)?x:d;
 const at=(v,i)=>v[i%v.length];
 const begrenzen=(x,a,b)=>Math.min(b,Math.max(a,x));
 function ziel(text){
   const t=text.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
   const match=t.match(/\b(\d{1,2}|funf|zehn|zwanzig|dreissig|dreißig)\s*(?:min\b|minuten?\b|minutes?\b)/);
   const min=match&&(+match[1]||({funf:5,zehn:10,zwanzig:20,dreissig:30,dreißig:30})[match[1]]);
   const frei=/frei spielen|frei jammen|jam session|free play|nur (?:die )?band/.test(t);
   const stilwort=Object.entries({hybrid:/hybrid/,tap:/tapping/,vibrato:/vibrato/,bend:/bending|bend\b/,solo:/improvis/,ohr:/gehortraining|gehorbildung|ear training/,
     finger:/finger[ -]?(?:style|picking)|zupf/,plektrum:/ple[ck]tr|alternate picking/,beat:/per[ck]ussion|drum/,flamenco:/flamenco|spanisch/,
     blues:/blues/,jazz:/jazz/,metal:/metal/,rock:/rock/,pop:/\bpop\b/,wechsel:/griffe?|akkord|chord/,lied:/(?:dieses?|mein|das|aktuelles?) (?:lied|stuck)/}).find(([,re])=>re.test(t))?.[0];
   if(!frei&&!min&&!/meine (?:gitarren)?stunde|personliche (?:gitarren)?stunde|einzelunterricht|geisterhand|mit (?:der )?band|mitlaufende noten|personal lesson/.test(t)&&
     !(/(?:uben|lernen)/.test(t)&&stilwort==='ohr')&&!['hybrid','tap','vibrato','bend','solo'].includes(stilwort)&&
     !/^(?:(?:daniel|bitte|ich mochte|ich will|ich wurde gerne|zeig mir)[ ,]+)*(?:jazz|flamenco|metal|rock|blues)(?: (?:lernen|spielen|uben))?[.!?]*$/.test(t))return null;
   const d={frei};
   if(min)d.min=begrenzen(min,1,60);
   if(stilwort)d.stil=stilwort;
   if(/profi|advanced|schwer/.test(t))d.stufe=2;
   else if(/anfanger|beginner|einfach/.test(t))d.stufe=0;
   else if(/fortgeschritten|intermediate/.test(t))d.stufe=1;
   if(/ohne band/.test(t))d.band='aus';
   if(frei||/mit (?:der )?band/.test(t))d.band='auto';
   const bpm=Number(t.match(/(\d{2,3})\s*bpm/)?.[1]);
   if(bpm)d.bpm=begrenzen(bpm,40,156);
   return d;
 }
 function einstufen(kat,stand){
   const stufe=['einstieg','aufbau','profi'].indexOf(kat?.stufe);
   const gut=stand?.runden>=8&&stand.sauber/stand.runden>=.85;
   return Math.max(0,stufe,gut?1:0);
 }
 function lied(k){
   if(!k||!Object.hasOwn(P.muster,k.pattern)||!Array.isArray(k.chords)||!k.chords.length||k.chords.length>32||
     !k.chords.every(g=>typeof g==='string'&&Object.hasOwn(P.tab,g)))return null;
   const out={chords:k.chords.slice(),pattern:k.pattern,kapo:int(k.kapo,0,11,0),bpm:int(k.bpm,40,156,60)};
   if(typeof k.eigen==='string'&&/^(?=.*[UD])[.UD]{8}$/.test(k.eigen))out.eigen=k.eigen;
   return out;
 }
 function profil(roh){
   const d=roh||{},werte={};
   for(const k of Object.keys(stil)){
     const v=d.werte?.[k];
     if(v)werte[k]={gut:int(v.gut,0,1e6,0),n:int(v.n,0,1e6,0),folge:int(v.folge,0,100,0),
        schwach:int(v.schwach,-1,31,-1),tempo:int(v.tempo,40,156,60),zuletzt:int(v.zuletzt,0,1e14,0)};
   }
   const offen=d.offen;
   return {werte,stunden:int(d.stunden,0,1e6,0),wahl:{min:int(d.wahl?.min,1,60,5),stil:wahl(d.wahl?.stil,stil,'auto'),
     band:wahl(d.wahl?.band,band,'auto'),stufe:int(d.wahl?.stufe,-1,2,-1),frei:d.wahl?.frei===true},
     offen:offen&&Object.hasOwn(stil,offen.art)&&offen.art!=='auto'&&(offen.art!=='lied'||lied(offen.kurs))?{
       art:offen.art,aktiv:offen.aktiv===true,level:int(offen.level,0,2,0),tempo:int(offen.tempo,40,156,56),zeit:int(offen.zeit,0,3600000,0),
       nr:int(offen.nr,0,1e5,0),feld:int(offen.feld,0,31,0),teil:int(offen.teil,0,3,0),manuell:int(offen.manuell,0,3,-1),fehler:int(offen.fehler,0,3,0),
       n:int(offen.n,0,1e5,0),gut:int(offen.gut,0,1e5,0),serie:int(offen.serie,0,3,0),
       kurs:offen.art==='lied'?lied(offen.kurs):null}:null};
 }
 function empfehlung(d,kat,stand){
   const falsch=Object.keys(d.werte).filter(k=>wege[k]&&d.werte[k].schwach>=0)
      .sort((a,b)=>d.werte[b].zuletzt-d.werte[a].zuletzt);
   if(falsch.length)return falsch[0];
   const liebling=kat?.sterne?.find(k=>/zupfen|wechselbass|ballade|finger|plektrum|beat|backbeat|schlag/.test(k));
   if(liebling)return /plektrum/.test(liebling)?'plektrum':/beat/.test(liebling)?'beat':/schlag/.test(liebling)?'wechsel':'finger';
   return at(einstufen(kat,stand)?['finger','jazz','plektrum','blues','flamenco','beat']:['wechsel','finger','pop','plektrum','beat'],d.stunden);
 }
 function neu(d,kat,stand,kurs,wunsch={}){
   const w=profil({wahl:{...d.wahl,...wunsch}}).wahl;
   if(w.frei&&w.band==='aus')w.band='auto';
   const art=w.stil==='auto'?empfehlung(d,kat,stand):w.stil;
   const alt=d.werte[art];
   const basis=w.stufe<0?einstufen(kat,stand):w.stufe;
   const level=w.stufe<0&&alt?.folge>=4?Math.min(2,basis+1):basis;
   const tempo=int(wunsch.bpm,40,156,alt?.tempo??(art==='lied'?kurs.bpm:[56,72,92][level]));
   d.wahl=w;
   d.offen={art,aktiv:false,level,tempo,zeit:0,nr:0,feld:Math.max(0,alt?.schwach??0),teil:w.frei?3:0,manuell:-1,fehler:0,n:0,gut:0,serie:0,
     kurs:art==='lied'?lied(kurs):null};
   return d.offen;
 }
 // Verzierungen bleiben innerhalb der zugehörigen Griffposition.
 function solo(art,bpm,bars){
   const step=30/bpm,hits=[],pat=art==='tap'?'p.i.p.i.':art==='bend'?'m.a.m...':'m...m...';
   const werte=art==='tap'?[[4,0],[4,2],[4,0],[4,2]]:art==='bend'?[[2,3],[1,0],[2,3]]:[[2,3],[2,3]];
   bars.forEach((chord,i)=>{
     let k=0;
     [...pat].forEach((c,j)=>{
       if(c==='.')return;
       const [nr,b]=werte[k++],zeit=(8*i+j)*step,bis=zeit+(k===werte.length?8-j:art==='vibrato'?4:2)*step;
       hits.push({chord,c,zeit,bis,finger:c,griff:[[nr,b]],enden:{[nr]:bis},pegel:.9,
         farbton:art==='bend'&&j===4?'bend':art==='vibrato'&&j===4?'vibrato':null});
     });
   });
   return {step,hits,pat,bars,dauer:step*8*bars.length,typ:'zupfen',technik:art};
 }
 function bauen(d){
   const s=d.offen,w=d.wahl,art=s.art,teil=s.teil;
   const [griffe,formen,tipp]=wege[art]||['','','Übe die Akkordfolge deines Stücks mit derselben Anschlagart.'];
   const chords=s.kurs?.chords||griffe.split(' '),muster=formen.split(' ');
   const i=(s.feld%chords.length),warm=teil===0,fehler=s.fehler>0;
   const grad=begrenzen(s.level+(warm||fehler?0:1)+(teil===2&&!fehler?1:0),0,muster.length-1);
   const pattern=s.kurs?.pattern||muster[grad];
   const anzahl=w.frei?chords.length:fehler||warm&&art!=='wechsel'?1:teil===3?Math.min(art==='blues'?12:4,Math.max(2,chords.length)):2;
   const k=s.kurs||{pattern,chords};
   let plan=P.plan(k,i,s.tempo,anzahl);
   if(spezial(art)&&art!=='hybrid')plan=solo(art,s.tempo,plan.bars);
   if(art==='hybrid'){
     plan.technik=art;plan.pat='D.U.m.a.';
     for(const h of plan.hits){
       if(h.finger==='p'||h.finger==='i'){
         delete h.finger;h.plektrum=true;h.auf=h.c==='i';h.c=h.auf?'U':'D';
         h.strich={von:h.griff[0][0],bis:h.griff[0][0],auf:h.auf};
       }
     }
   }
   // Bei zu kurzen Klangfenstern lässt sich der Griff nicht verlässlich prüfen.
   const akkorde=!k.kapo&&plan.hits.every(h=>h.griff?.length>=3&&P.formen[h.chord])&&
      plan.bars.every((_,i)=>plan.hits.some((h,j)=>Math.floor(h.zeit/plan.step/8+1e-6)===i&&
        (plan.hits[j+1]?.zeit??plan.dauer)-h.zeit>=.24));
   const frei=w.frei||teil===3&&art==='solo'&&w.band!=='aus';
   const blind=!fehler&&art==='ohr'&&teil!==3;
   const text=fehler?'Nur ein Takt. Spiele die Stelle erst einmal langsam nach.':
      frei?(art==='solo'?tipp:'Spiel deine eigene Antwort. Die Band hält den Puls.'):
      teil===3?'Spiel mit Daniel vom ersten bis zum letzten Takt.':
      (window.FokusTechnik?.[pattern]?.tipp||tipp);
   return {plan,pattern,griff:chords[i],anzahl,laenge:chords.length,kapo:k.kapo||0,akkorde,blind,frei,text,
     kamera:P.istBeat(pattern)||P.istZupfen(pattern)||P.istPlektrum(pattern)?'rechts':'ich',
     stil:w.band!=='auto'?w.band:({rock:'rock',metal:'metal',pop:'pop',jazz:'jazz',flamenco:'flamenco',blues:'blues'})[art]||'auto'};
 }
 function bewerten(aufgabe,r){
   if(!r?.anzahl||r.abbruch)return null;
   let fehlgriff=null,erkannt=0,stelle=0,fehlt=null;
   const {plan}=aufgabe;
   // Gleiche Zeitfenster wie beim Mikrofontest, auch bei Pausen auf dem «und».
   const takte=new Set();
   plan.hits.forEach((h,i)=>{
     const vor=plan.hits[i-1]?.zeit??-1,nach=plan.hits[i+1]?.zeit??Infinity;
     const fenster=Math.min(.165,.46*(h.zeit-vor),.46*(nach-h.zeit));
     const j=r.zeiten.findIndex(t=>Math.abs(t-h.zeit)<=fenster);
     const takt=Math.floor(h.zeit/plan.step/8+1e-6);
     if(j<0){fehlt??=takt;return}
     if(!aufgabe.akkorde)return;
     const g=r.griffe?.[j];
     if(!g||g==='?')return;
     erkannt++;takte.add(takt);
     if(!fehlgriff&&g!==h.chord){fehlgriff={soll:h.chord,ist:g};stelle=takt}
   });
   const trifft=r.quote>=.8;
   if(!fehlgriff&&!trifft)stelle=fehlt??0;
   const unklar=trifft&&aufgabe.akkorde&&!fehlgriff&&takte.size<plan.bars.length;
   const hinweis=fehlgriff?AkkordOhr.tipp(fehlgriff.soll,fehlgriff.ist):
     !trifft?r.hinweis:unklar?'Dein Timing stimmt. Den Griff höre ich noch nicht sicher.':
     erkannt?'Die erkannten Griffe passen zum Puls.':'Deine Einsätze sitzen im Takt.';
   return {ok:trifft&&!fehlgriff&&!unklar,unklar,stelle,hinweis,erkannt,fehlgriff};
 }
 function notieren(d,a,urteil,automatik){
   const s=d.offen,alt=d.werte[s.art]||{gut:0,n:0,folge:0,schwach:-1};
   s.nr++;
   let weiter=true;
   if(urteil?.unklar)return;
   if(urteil){
     const ziel=(s.feld+urteil.stelle)%a.laenge;
     alt.n++;s.n++;
     if(urteil.ok){
       alt.folge=Math.min(100,alt.folge+1);s.serie++;s.gut++;alt.gut++;
       if(Array.from({length:a.anzahl},(_,j)=>(s.feld+j)%a.laenge).includes(alt.schwach))alt.schwach=-1;
       if(s.serie>=2){if(automatik)s.tempo=Math.min(156,s.tempo+3);s.serie=0}
     }else{
       s.serie=0;alt.folge=0;alt.schwach=ziel;s.feld=ziel;weiter=false;
       if(automatik)s.tempo=Math.max(40,s.tempo-6);
       s.fehler=s.fehler>=2?0:s.fehler+1;
     }
     alt.zuletzt=Date.now();alt.tempo=s.tempo;d.werte[s.art]=alt;
   }
   if(weiter){
     s.fehler=0;
     s.feld=(s.feld+(a.blind?[1,2,1,3,1,1,2,3][s.nr%8]:a.anzahl))%a.laenge;
   }
 }
 function abschnitt(d){
   const s=d.offen;
   if(!s)return;
   const p=s.zeit/(d.wahl.min*60000);
   const zeitTeil=p>=.75?3:p>=.48?2:p>=.18?1:0;
   if(s.manuell===zeitTeil)return;
   s.manuell=-1;
   if(s.teil!==3&&zeitTeil===3)s.feld=0;
   s.teil=Math.max(s.teil,zeitTeil);
   if(s.teil===3)s.fehler=0;
 }
 return {teile,stufen,stil,band,ziel,profil,neu,bauen,empfehlung,bewerten,notieren,abschnitt};
})();
