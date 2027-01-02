// Nur Lernstände des aktiven Profils. Die Namen der Stücke und Übungen
// kommen aus dem eingebauten Katalog. Aufnahmen, Links und Gespräch bleiben lokal.
window.DanielKursdaten=(()=>{
 'use strict';
 const pfad='aban.studio.path',zuletzt='aban.stueck.zuletzt',favoriten='aban.stuecke.favoriten.1';
 const stueck='aban.stueck.1.',stunde='aban.stunde.v2.',studien='beatstudio.studien.1';
 const tag='beatstudio.tag.1',pro='aban.profi.v1',gitarre='aban.gitarrenstudio.v1',live='aban.livebegleiter.v1';
 const privat='aban.einzelstunde.v1',buehne='aban.buehne.v1',wechsel='aban.wechsel.v1',griffe='aban.griffe.v1';
 const noten='guitarpercussion.noten.1',trommel='aban.drumming.schritte.v1',toncheck='aban.toncheck.v1';
 const kurse={gitarre:window.KURS,perc:window.PERCUSSION,pro:window.MEISTER,reise:window.REISE};
 const titel=new Set((window.STUECKE||[]).map(s=>s.id));
 const etueden=new Set([window.StudienFinger,window.StudienHarmonie,window.StudienSolo,window.StudienPercussion]
   .flatMap(liste=>liste?.map(x=>x.id)||[]));
 const lieder=new Set((window.StudienLieder||[]).map(l=>l.id));
 const angebote=new Set([...etueden].flatMap(id=>[id,...Array.from(lieder,l=>id+'--'+l)]));
 const bool=x=>typeof x==='boolean',ganz=(a,b)=>x=>Number.isSafeInteger(x)&&x>=a&&x<=b;
 const datum=ganz(0,1e6),zeit=ganz(0,Number.MAX_SAFE_INTEGER),tempo=ganz(30,160),quote=ganz(0,100);
 const muster=re=>x=>typeof x==='string'&&re.test(x),wahl=(...werte)=>x=>werte.includes(x);
 const liste=(test,n)=>x=>Array.isArray(x)&&x.length<=n&&x.every(v=>test(v));
 const objekt=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
 const karte=(schluessel,test)=>x=>objekt(x)&&Object.keys(x).every(k=>schluessel(k)&&test(x[k],k));
 const satz=(felder,pflicht=[])=>x=>objekt(x)&&pflicht.every(k=>Object.hasOwn(x,k))&&
   Object.keys(x).every(k=>Object.hasOwn(felder,k)&&felder[k](x[k]));
 const zahl=muster(/^(?:0|[1-9]\d?)$/),griff=wahl('A','Am','C','D','E','Em','G');
 const bin=wahl(0,1),puls=wahl('back','all','gap','off'),abweichung=x=>x===null||Number.isFinite(x);
 const proTest=muster(/^[0-7]-(?:a|b|ab)-(?:pad|mic)$/);
 // Die nächste Profi-Runde nutzt diese drei Messwerte für ihren Vergleich.
 const vergleich=satz({n:ganz(0,64),streu:abweichung,fehler:liste(ganz(0,63),64)},['n','streu','fehler']);
 const versuch=satz({at:zeit,bpm:tempo,score:quote,pair:bool,median:abweichung,puls,pc:vergleich},['at','bpm','score','pair']);
 function kurs(art){
   const index=ganz(0,kurse[art].length-1),id=k=>zahl(k)&&index(+k);
   const felder={
     nr:index,done:liste(index,kurse[art].length),tempo:karte(art==='pro'?muster(/^[0-7](?:-a|-b|-ab)?$/):id,tempo),
     best:karte(id,quote),click:bool,loop:bool,lastAZ:ganz(0,25),drumClick:bool
   };
   if(art==='pro')Object.assign(felder,{range:karte(id,wahl('a','b','ab')),pulse:puls,
     tests:karte(proTest,liste(versuch,32)),highs:karte(proTest,tempo)});
   if(art==='reise')Object.assign(felder,{quiz:karte(id,ganz(0,3)),proben:karte(id,satz({mask:ganz(0,14),count:zeit},['mask','count']))});
   return satz(felder,['nr']);
 }
 const taktnr=ganz(1,128),takt=ganz(0,127),bereich=muster(/^\d{1,3}-\d{1,3}$/);
 const liedstand=satz({nr:taktnr,bpm:tempo,best:liste(x=>x===null||ganz(0,160)(x),128),
   phrase:satz({von:taktnr,bis:taktnr,start:tempo,ziel:tempo,plus:wahl(0,1,2,4,6,8)}),
   unterricht:satz({von:taktnr,phase:wahl('vor','du','ganz')})},['best']);
 const stellenwert={von:takt,bis:takt,bpm:tempo,termin:datum,am:datum,stufe:ganz(-1,4),best:ganz(0,160)};
 const pflicht=['von','bis','bpm','termin'];
 const stelle=satz({...stellenwert,vorher:satz(stellenwert,pflicht),
   fokus:satz({bar:takt,i:ganz(0,15),grund:wahl('extra','fehlt','frueh','spaet'),delta:abweichung})},pflicht);
 const studie=satz({bpm:tempo,tempo,quote,best:tempo,takt:ganz(-1,127),treffer:karte(zahl,tempo),
   probe:muster(/^Takt \d{1,3}(?:–\d{1,3})?$/),stellen:karte(bereich,stelle),zuletzt:bereich,
   tonprobe:satz({bereich,anzahl:ganz(0,4096),fehl:liste(ganz(0,4095),4096)},['bereich','anzahl','fehl'])});
 const station=satz({id:id=>angebote.has(id),von:takt,bis:takt,art:wahl('Einspielen','Technik','Wiederholen','Im Lied'),fertig:bool},
   ['id','von','bis','art','fertig']);
 const ziel=id=>id==='griffe'||/^(?:lektion|check)-\d{1,2}$|^stelle-\d{1,2}-[ab]$/.test(id)||
   id.startsWith('lied-')&&titel.has(id.slice(5));
 const aufgabe=satz({tag:muster(/^\d{4}-\d{2}-\d{2}$/),erledigt:liste(x=>typeof x==='string'&&ziel(x),220)},['tag','erledigt']);
 const folge=k=>k==='mix'||(/^(?:Am?|C|D|Em?|G)(?:-(?:Am?|C|D|Em?|G)){1,3}$/.test(k));
 const schlag=ganz(0,63),art=wahl('early','late','miss','griff');
 const ergebnis={at:zeit,bpm:tempo,hits:schlag,total:schlag,extra:ganz(0,1024),sauber:bool,paar:bool};
 const test=satz({...ergebnis,puls,ohne:bool,fehler:liste(satz({index:schlag,kind:art,ms:abweichung,ist:griff}),64),
   griffe:liste(satz({index:schlag,soll:griff,ist:griff}),64)},['at']);
 const lektion=satz({tempo,takt:ganz(-1,1),bestaetigt:bool,liste:liste(test,5),
   pattern:muster(/^[EADK.NXSTFg0-6]{1,64}$/),
   messung:satz({...ergebnis,focus:x=>x===null||schlag(x),griffe:schlag,richtig:schlag,kind:art,
     anzahl:ganz(0,5),versuche:ganz(0,5),tempo},['at'])});
 const lang=satz({nr:ganz(0,7),quelle:wahl('mic','pad'),laenge:wahl(8,16,32),grenze:wahl(20,30,50),
   puls:wahl('voll','back','pause','eins','frei'),blind:bool,bpm:tempo,zeit,quote,streuung:abweichung,drift:abweichung,sicher:bool},
   ['nr','quelle','laenge','grenze','puls','blind','bpm','zeit','quote','streuung','sicher']);
 const regeln=new Map([
   [pfad,wahl('guitar','perc','pro','reise')],[zuletzt,id=>titel.has(id)],[favoriten,liste(id=>titel.has(id),titel.size)],
   [studien,karte(k=>k==='aktuell'||k==='lied'||angebote.has(k),(x,k)=>k==='aktuell'?etueden.has(x):k==='lied'?x===''||lieder.has(x):studie(x))],
   [tag,satz({plan:satz({tag:datum,aufgaben:liste(station,3)},['tag','aufgaben']),
     woche:karte(muster(/^\d{1,6}$/),ganz(0,3))},['plan','woche'])],
   [live,satz({werte:liste(quote,40),stufe:ganz(-1,3)},['werte','stufe'])],
   [privat,karte(muster(/^(?:gitarre|perc|reise|pro)-\d{1,2}-(?:a|b|ab)$/),lektion)],
   [buehne,liste(lang,256)],[griffe,karte(griff,liste(bin,12))],
   ['aban.griffplan.v1',karte(griff,satz({tag:datum,faellig:datum,stufe:ganz(0,4),gut:ganz(0,9),falsch:ganz(0,9)}))],
   [wechsel,karte(k=>k==='reihe'||k==='tempo'||folge(k),(x,k)=>k==='tempo'?wahl('40','60','76','84','96','112')(x):
     k==='reihe'?typeof x==='string'&&folge(x):satz({runden:zeit,best:quote},['runden','best'])(x))],
   [noten,satz({index:ganz(0,17),record:liste(ganz(0,5),3),level:ganz(0,2)},['record'])],
   [trommel,satz({step:ganz(0,5),played:ganz(0,63),pads:ganz(0,63),adjust:ganz(-42,52)})],
   ['aban.fortgeschritten.v1',bin],[toncheck,liste(ganz(1,32),32)]
 ]);
 for(const [key,art] of [[gitarre,'gitarre'],['aban.percussion.v1','perc'],[pro,'pro'],['aban.uebungsreise.v1','reise']]){
   if(kurse[art])regeln.set(key,kurs(art));
   regeln.set(stunde+art,aufgabe);
   for(const l of kurse[art]||[])if(l.solo)regeln.set('aban.toncheck.solo.v1.'+l.a+'-'+l.b,wahl(1));
 }
 for(const id of titel)regeln.set(stueck+id,liedstand);
 const erlaubt=k=>regeln.has(k);
 const pruefen=(k,x)=>erlaubt(k)&&regeln.get(k)(x);
 const roh=k=>k===pfad||k===zuletzt;
 const gleich=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const leer=x=>!x||!Object.keys(x).length;
 function lesen(k,s){
   if(!erlaubt(k)||typeof s!=='string')return;
   try{
     const x=roh(k)?s:JSON.parse(s);
     // Schon beim ersten Öffnen erzeugt das Studio diese drei Standardwerte.
     if(k===pfad&&x==='guitar')return;
     if(k===gitarre&&x.nr===0&&leer(x.done)&&leer(x.tempo)&&leer(x.best)&&x.click===true&&x.loop===false)return;
     // Der Kurs ergänzt das optionale Feld beim nächsten Seitenaufruf.
     if([pro,'aban.percussion.v1','aban.uebungsreise.v1'].includes(k)&&x.drumClick===false)delete x.drumClick;
     if(k===live){
       delete x.an;
       if(!x.werte?.length&&x.stufe===-1)return;
     }
     // Nur Messwerte übertragen. Vorhandene Lehrertexte auf dem Gerät behalten.
     if(k===pro)for(const reihe of Object.values(x.tests||{}))for(const v of reihe){
       const {n,streu,fehler}=v.pc||{};
       const daten={n,streu,fehler};
       if(vergleich(daten))v.pc=daten;else delete v.pc;
     }
     if(k===buehne)for(const r of x)delete r.grund;
     if(k===privat)for(const v of Object.values(x))if(v.messung){delete v.messung.grund;delete v.messung.tip}
     if(pruefen(k,x))return JSON.stringify(x);
   }catch{}
 }
 function schreiben(k,s,alt){
   if(!erlaubt(k))return;
   let lokal;
   try{lokal=JSON.parse(alt)}catch{}
   if(k===live){
     if(s===undefined&&!lokal?.an)return;
     const x=s===undefined?{werte:[],stufe:-1}:JSON.parse(s);
     return JSON.stringify({...x,an:lokal?.an===true});
   }
   if(s===undefined)return;
   const x=JSON.parse(s);
   if(roh(k))return x;
   if(k===pro)for(const [id,reihe] of Object.entries(x.tests||{})){
     const alt=lokal?.tests?.[id];
     if(Array.isArray(alt))for(const v of reihe){
       const pc=alt.find(r=>r?.at===v.at)?.pc;
       if(pc)v.pc={...pc,...v.pc};
     }
   }
   if(k===buehne)for(const r of x){
     const alt=Array.isArray(lokal)&&lokal.find(e=>e?.zeit===r.zeit);
     r.grund=alt?.grund||(r.sicher?'Sicher gespielt':'Noch einmal üben');
   }
   if(k===privat)for(const [id,v] of Object.entries(x)){
     const m=v.messung;
     if(m?.focus==null)continue;
     const vorher=lokal?.[id]?.messung,alt=vorher?.at===m.at?vorher:null;
     m.grund=alt?.grund||'Einsatz '+(m.focus+1);
     m.tip=alt?.tip||'Übe diese Stelle noch einmal langsam.';
   }
   return JSON.stringify(x);
 }

 // Ein früherer Haken, der auf einem Gerät entfernt wurde, bleibt entfernt.
 // Gleichzeitig neu gesetzte Haken gehen von beiden Geräten in die Liste ein.
 function menge(a,h,d){
   const vor=new Set(a);
   return [...new Set([...h,...d])].filter(n=>!vor.has(n)||h.includes(n)&&d.includes(n));
 }
 function chronik(h,d,feld,limit){
   const werte=new Map([...d,...h].map(x=>[x[feld],x]));
   return [...werte.values()].sort((a,b)=>a[feld]-b[feld]).slice(-limit);
 }
 function ergaenzen(alt,neu){
   // Ein abgeschnittener Trainingsverlauf kann bereits erste Einträge verloren haben.
   let n=Math.min(alt.length,neu.length);
   while(n&&!gleich(alt.slice(-n),neu.slice(0,n)))n--;
   return neu.slice(n);
 }
 function mischen(k,basis,hier,dort){
   if(!erlaubt(k))return null;
   if(hier===dort||dort===basis)return hier;
   if(hier===basis)return dort;
   if(hier===undefined||dort===undefined)return null;
   try{
     const alt=basis===undefined?undefined:JSON.parse(basis),lokal=JSON.parse(hier),online=JSON.parse(dort);
     if(!pruefen(k,lokal)||!pruefen(k,online)||alt!==undefined&&!pruefen(k,alt))return null;
     function zusammen(a,h,d,feld='',gruppe=''){
       if(gleich(h,d)||gleich(a,d))return h;
       if(gleich(a,h))return d;
       if(h===undefined||d===undefined)return h??d;
       if(k.startsWith(stunde)&&feld===''&&h.tag!==d.tag)return h.tag>d.tag?h:d;
       if(k===tag&&feld==='plan'){
         if(h.tag!==d.tag)return h.tag>d.tag?h:d;
         const aufgaben=h.aufgaben.map(x=>({...x,fertig:x.fertig||d.aufgaben.some(y=>y.fertig&&
           y.id===x.id&&y.von===x.von&&y.bis===x.bis)}));
         return {tag:h.tag,aufgaben};
       }
       if(Array.isArray(h)&&Array.isArray(d)){
         if(k===favoriten||k===toncheck||feld==='done'||feld==='erledigt')return menge(a,h,d);
         if(k===buehne)return chronik(h,d,'zeit',256);
         if(gruppe==='tests'||feld==='liste')return chronik(h,d,'at',feld==='liste'?5:32);
         if(feld==='record'||feld==='best')return Array.from({length:Math.max(h.length,d.length)},
           (_,i)=>h[i]==null?d[i]:d[i]==null?h[i]:Math.max(h[i],d[i]));
         if(k===griffe||k===live)return [...(a||[]),...ergaenzen(a||[],d),...ergaenzen(a||[],h)].slice(k===live?-40:-12);
         return h;
       }
       if(objekt(h)&&objekt(d)){
         // Zusammengehörige Messungen, Griffpläne und Taktgrenzen nicht vermischen.
         if(feld==='messung')return d.at>h.at?d:h;
         if(k==='aban.griffplan.v1'&&feld)return d.tag>h.tag?d:h;
         if(gruppe==='stellen'){
           const neu=(d.am??d.termin)>(h.am??h.termin)?d:h;
           return h.best||d.best?{...neu,best:Math.max(h.best||0,d.best||0)}:neu;
         }
         if(['phrase','unterricht','tonprobe'].includes(feld))return h;
         if(gruppe==='proben'){
           if(h.count!==d.count)return h.count>d.count?h:d;
           // Der letzte Teil schliesst die Bandprobe erst nach echter Wiedergabe ab.
           const mask=h.mask|d.mask;
           return {mask:mask===15?7:mask,count:h.count};
         }
         const ergebnis={};
         for(const name of new Set([...Object.keys(h),...Object.keys(d)])){
           const wert=zusammen(a?.[name],h[name],d[name],name,feld);
           if(wert!==undefined)ergebnis[name]=wert;
         }
         return ergebnis;
       }
       if(k===trommel&&(feld==='played'||feld==='pads'))return h|d;
       if(['best','highs','treffer','woche','quiz'].includes(gruppe)||feld==='best'||feld==='runden')return Math.max(h,d);
       // Bei zwei Änderungen derselben Einstellung bleibt die gerade benutzte Auswahl.
       return h;
     }
     const x=zusammen(alt,lokal,online);
     if(k===tag){
       x.woche[x.plan.tag]=Math.max(x.woche[x.plan.tag]||0,x.plan.aufgaben.filter(r=>r.fertig).length);
       for(const n of Object.keys(x.woche))if(+n<x.plan.tag-6||+n>x.plan.tag)delete x.woche[n];
     }
     if(k===studien){
       const zuletzt=gleich(lokal.aktuell,alt?.aktuell)&&gleich(lokal.lied,alt?.lied)?online:lokal;
       if(zuletzt.aktuell){x.aktuell=zuletzt.aktuell;x.lied=zuletzt.lied||''}
     }
     return pruefen(k,x)?JSON.stringify(x):null;
   }catch{return null}
 }
 return Object.freeze({erlaubt,pruefen,lesen,schreiben,mischen});
})();
