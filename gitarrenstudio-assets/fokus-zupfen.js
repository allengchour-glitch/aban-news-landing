// Unterricht und Hörproben spielen dieselben Noten mit derselben Audiouhr.
window.FokusZupfen=(()=>{
 'use strict';
 const P=FokusPlan;
 const finger={p:'Daumen',i:'Zeigefinger',m:'Mittelfinger',a:'Ringfinger'};
 const saiten=['','hohes e','H','G','D','A','tiefes E'];
 const muster={
  zupfen:['Die ersten vier Töne','E-Moll · Schritt für Schritt'],
  wechselschlag:['Finger wechseln','G, H und hohes e · 50 BPM'],
  wechselbass:['Wechselbass','Em und Am · 52 BPM'],
  ballade:['Zupfballade','C, G, Am und Em · 58 BPM'],
  pedalton:['Pedalton','Hohes e auf «und» · 52 BPM'],
  ruecklauf:['Rückwärts zupfen','Zwei Basssaiten · 54 BPM'],
  saitensprung:['Saitensprünge','Eine Saite auslassen · 48 BPM'],
  bassmelodie:['Bass und Melodie','C, G, Am und Em · 54 BPM'],
  plektrum:['Wechselschlag','G, H und hohes e · 50 BPM'],
  plektrumballade:['Einzelne Akkordtöne','C, G, Am und Em · 58 BPM']
 };
 const passt=typ=>P.istZupfen(typ)||P.istPlektrum(typ);
 const rhythmus=h=>h.finger?finger[h.finger]:h.auf?'Aufschlag':'Abschlag';
 function ansage(typ,griff){
   if(window.FokusTechnik?.[typ])return FokusTechnik[typ].tipp;
   switch(typ){
     case 'wechselschlag':return 'Zeigefinger und Mittelfinger wechseln sich ab. Zweimal G, zweimal H, zweimal die hohe E-Saite und zurück auf H.';
     case 'wechselbass':{
       const bass=P.tab[griff].search(/[^x]/);
       return (bass===2?'Der Daumen bleibt auf der D-Saite.':'Der Daumen wechselt zwischen der '+(bass?'A':'tiefen E')+'- und der D-Saite.')+
         ' Dazwischen zupfen die Finger G, H, G und das hohe E.';
     }
     case 'pedalton':return 'Auf jedem «und» zupft der Ringfinger die hohe E-Saite. Dazwischen hörst du Bass, G, H und wieder G.';
     case 'ruecklauf':return 'Erst der Bass, dann Ringfinger, Mittel- und Zeigefinger von der hohen E-Saite bis G. In der zweiten Hälfte beginnt der Daumen auf D.';
     case 'saitensprung':return 'Überspringe die H-Saite zwischen G und dem hohen E. Auf der Drei wechselt das Paar. Jetzt spielst du D und H und lässt G aus.';
     case 'bassmelodie':return 'Spiel den Bass auf der Eins und die D-Saite auf der Drei. Auf Zwei und Vier hörst du je zwei kurze Töne.';
     case 'plektrum':return 'Lass nur die Spitze überstehen. Spiele auf jeder Saite einmal abwärts und einmal aufwärts. Der Weg kommt locker aus dem Handgelenk.';
     case 'plektrumballade':return 'Schlag den Bass abwärts und die G-Saite aufwärts an. Behalte den Wechsel bei, auch wenn du die Saite wechselst.';
     case 'ballade':return 'Der Daumen beginnt im Bass. Zupfe G, H und das hohe E. Geh über H zu G zurück und spiele noch einmal H und G.';
   }
 }
 function zeigeTon(h){
   if(!h?.griff)return '';
   const [nr,bund]=h.griff[0];
   return rhythmus(h)+' · '+saiten[nr]+' · '+(bund?'Bund '+bund:'leer');
 }
 function liedKurs(pick,kapo){
   return {title:'Bohemian Rhapsody · '+(pick?'Plektrum':'Zupfen'),chords:['G','Em','Am','D7'],
     pattern:pick?'plektrumballade':'ballade',bpm:56,kapo};
 }
 function lied(t){
   // Auch die häufige Schreibweise «Rapsody» aus der Spracheingabe.
   return /boh?emianrh?apso(?:dy|die?)/.test(P.normal(t));
 }
 const stile={
   'Finger':{zupfen:'Vier ruhige Töne',wechselschlag:'Wechselschlag',wechselbass:'Wechselbass',ballade:'Zupfballade',pedalton:'Pedalton',ruecklauf:'Rückwärts zupfen'},
   'Plektrum':{plektrum:'Einzeltöne im Wechsel',plektrumballade:'Gebrochene Akkorde',saitensprung:'Saitensprünge',bassmelodie:'Bass und Melodie'},
   'Schlagmuster':{einmal:'Ein Abschlag',easy:'Grundpuls',pop:'Pop',folk:'Folk',off:'Offbeat',funk:'Synkopen',spanisch:'Spanisch'},
   'Percussion':{beat:'Drei Kicks, eine Snare',holz:'Leise Zwischenschläge',backbeat:'Backbeat',antwort:'Frage und Antwort'}
 };
 for(const [id,z] of Object.entries(window.FokusTechnik||{})){
   const gruppe={finger:'Finger',plektrum:'Plektrum',schlag:'Schlagmuster',beat:'Percussion'}[z.gruppe];
   stile[gruppe][id]=z.titel;
 }
 function anpassen({optionen,element,taste,zurueck,start},k,bpm){
   optionen('Spielweise anpassen',zurueck);
   const box=element('form','');box.id='fzEinstellen';
   const feld=(name,id,typ='select')=>{
     const label=element('label',name,box),eingabe=element(typ,'',label);
     eingabe.id='fz'+id;
     return eingabe;
   };
   const art=feld('Technik & Stil','Stil');
   for(const [name,gruppe] of Object.entries(stile)){
     const opt=element('optgroup','',art);opt.label=name;
     for(const [wert,t] of Object.entries(gruppe))opt.append(new Option(t,wert));
   }
   art.value=k.pattern;
   const griffe=feld('Akkorde · ein Griff pro Takt','Griffe','input');
   griffe.type='text';griffe.value=k.chords.join(' ');griffe.maxLength=192;griffe.spellcheck=false;griffe.autocomplete='off';
   const vorschlag=element('small','Em, Am, C, G, D, E, A, F, G7, D7',box);
   const kapo=feld('Kapo','Kapo');
   for(let i=0;i<=11;i++)kapo.add(new Option(i?'Bund '+i:'Ohne Kapo',i));
   kapo.value=k.kapo||0;
   function percussion(){
     const beat=P.istBeat(art.value);
     kapo.parentElement.hidden=griffe.parentElement.hidden=vorschlag.hidden=beat;
   }
   art.onchange=percussion;percussion();
   const tempo=feld('Tempo','Tempo','input');
   tempo.type='range';tempo.min=40;tempo.max=156;tempo.value=bpm;
   const wert=element('output','',tempo.parentElement);
   tempo.oninput=()=>{wert.value=tempo.value+' BPM';tempo.setAttribute('aria-valuetext',wert.value)};tempo.oninput();
   const modus=feld('So übst du','Modus');
   for(const [v,t] of Object.entries({lernen:'Vorspielen und nachspielen',einzeln:'Ton für Ton',kompakt:'Kurzlektion · ein Takt',wiederholen:'In der Schleife',ganz:'Nur vorspielen'}))modus.add(new Option(t,v));
   const info=element('p','',box);info.setAttribute('role','status');
   const los=element('button','Übung starten',box);los.type='submit';los.className='fHaupt';
   box.onsubmit=e=>{
     e.preventDefault();
     const liste=griffe.value.trim().split(/[\s,|;→–-]+/).map(s=>Object.keys(P.tab).find(n=>n.toLowerCase()===s.toLowerCase()));
     const beat=P.istBeat(art.value);
     if(!beat&&(liste.some(g=>!g)||liste.length>32)){
       info.textContent='Wähle bis zu 32 Akkorde aus der Liste unter dem Feld.';
       griffe.focus();return;
     }
     const titel=art.selectedOptions[0].textContent;
     const name=k.title.split(' · ')[0];
     const title=beat||name===titel||k.chords.join()!==liste.join()?titel:name.slice(0,50)+' · '+titel;
     start({title,pattern:art.value,chords:beat?['Em']:liste,kapo:beat?0:Number(kapo.value),bpm:Number(tempo.value)},modus.value==='einzeln',modus.value);
   };
 }
 function stueck(art){
   return P.lesen(art==='plektrumballade'?'Plektrum Ballade':art);
 }
 function auswahl({optionen,element,taste,zurueck,start,aufräumen},pick=false,queen=false){
   let probe=null,kapo=3;
   function stopp(){
     if(!probe)return;
     cancelAnimationFrame(probe.raf);
     probe.b.setAttribute('aria-pressed','false');
     probe.b.setAttribute('aria-label',probe.b.title);
     probe.linie?.classList.remove('spielt');
     probe=null;Sound.stop();
   }
   function verlassen(){stopp();document.removeEventListener('visibilitychange',stopp)}
   function oeffnen(){
     optionen(queen?'Bohemian Rhapsody':'Zupfen lernen',zurueck);
     aufräumen(verlassen);
     document.addEventListener('visibilitychange',stopp);
     const feld=element('div','');feld.id='fZupfListe';
     const umschalter=element('div','',feld);umschalter.className='fzArten';
     const ziel=element('div','',feld);
     function render(){
       stopp();ziel.replaceChildren();
       [...umschalter.children].forEach((b,i)=>b.setAttribute('aria-pressed',String(!!i===pick)));
       const hand=pick?'Plektrum locker zwischen Daumen und Zeigefinger halten. Nur die Spitze berührt die Saite.':
          'Der Daumen spielt den Bass. Die anderen Finger ziehen die Saite sanft zur Handfläche.';
       const info=element('p',queen?'Queen · Einstieg in den Balladenteil nach dem Intro. Vereinfachte Begleitung mit eigenem Zupfmuster.':hand,ziel);
       info.className='fzTipp';

       if(queen){
         const griffe=element('div','',ziel);griffe.className='fzAkkorde';
         for(const g of ['G','Em','Am','D7'])element('b',g,griffe);
         const wahl=element('label','',ziel);wahl.className='fzKapo';
         const cb=element('input','',wahl);cb.type='checkbox';cb.checked=!!kapo;
         const beschriftung=element('span','Kapo im 3. Bund · Originaltonart',wahl);
         if(!kapo)beschriftung.textContent='Ohne Kapo · drei Halbtöne tiefer';
         cb.onchange=()=>{
           stopp();kapo=cb.checked?3:0;
           beschriftung.textContent=kapo?'Kapo im 3. Bund · Originaltonart':'Ohne Kapo · drei Halbtöne tiefer';
         };
       }
       const liste=queen?[pick?'plektrumballade':'ballade']:pick?['plektrum','plektrumballade','saitensprung','bassmelodie']:['zupfen','wechselschlag','wechselbass','ballade','pedalton','ruecklauf'];
       for(const art of liste){
         const kurs=queen?liedKurs(pick,kapo):stueck(art);
         const [titel,sub]=queen?['Vier Takte üben','Ein Takt pro Griff · 56 BPM']:muster[art];
         const zeile=element('div','',ziel);zeile.className='fzZeile';
         const daten=()=>queen?{...kurs,kapo}:kurs;
         const b=taste('',()=>{stopp();start(daten(),art==='zupfen')});b.dataset.zupf=art;
         const label=element('span','',b);
         element('strong',titel,label);element('small',sub,label);
         const plan=P.plan(kurs,0,kurs.bpm,queen?4:1);
         const spur=element('span','',b);spur.className='fzSaiten';spur.setAttribute('aria-hidden','true');
         const punkte=plan.hits.slice(0,8).map(h=>{
           const punkt=element('i','',spur),nr=h.griff[0][0];
           punkt.style.left=(3+h.zeit/(8*plan.step)*100)+'%';punkt.style.top=(6-nr)*20+'%';
           if(nr>=4)punkt.className='bass';
           return punkt;
         });
         const hoeren=taste('',async()=>{
           const aktiv=probe?.b===hoeren;
           stopp();if(aktiv)return;
           const token=probe={b:hoeren};
           hoeren.setAttribute('aria-pressed','true');hoeren.setAttribute('aria-label','Hörprobe stoppen');
           try{
             const k=daten();
             const ab=await Sound.vorspiel(klang(plan,k.kapo),[],null,{etude:true});
             if(probe!==token)return;
             if(ab===null)throw Error();
             function bild(){
               if(probe!==token)return;
               const t=Sound.audible()-ab;
               if(t>=plan.dauer){stopp();return}
               const i=plan.hits.findIndex(h=>h.zeit>t);
               const ton=i<0?plan.hits.length-1:i-1;
               const linie=punkte[ton%punkte.length];
               if(token.linie!==linie){
                 token.linie?.classList.remove('spielt');linie?.classList.add('spielt');token.linie=linie;
               }
               token.raf=requestAnimationFrame(bild);
             }
             bild();
           }catch{
             if(probe===token){stopp();info.textContent='Die Hörprobe konnte nicht geladen werden. Versuche es noch einmal.'}
           }
         },'fzProbe');
         hoeren.title=titel+' anhören';hoeren.setAttribute('aria-label',hoeren.title);
         hoeren.setAttribute('aria-pressed','false');
         hoeren.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M7 4 20 12 7 20Z"/><rect x="6" y="6" width="12" height="12" rx="2"/></svg>';
         zeile.append(b,hoeren);
       }
       if(queen){
         const einzeln=taste('Ton für Ton lernen',()=>{stopp();start(liedKurs(pick,kapo),true)},'fSekundaer');
         ziel.append(einzeln);
       }else{
         const song=taste('Bohemian Rhapsody · 4 Takte',()=>auswahl({optionen,element,taste,zurueck:oeffnen,start,aufräumen},pick,true),'fSekundaer');
         ziel.append(song);
       }
       const frei=taste('Anpassen',()=>anpassen({optionen,element,taste,zurueck:oeffnen,start},queen?liedKurs(pick,kapo):P.lesen(pick?'Plektrum':'Zupfen'),queen?56:pick?50:56),'fzAnpassen');
       ziel.append(frei);
     }
     for(const name of ['Finger','Plektrum']){
       const knopf=taste(name,()=>{pick=name==='Plektrum';render()});
       umschalter.append(knopf);
     }
     render();
   }
   oeffnen();
 }
 function klang(plan,kapo){
   return kapo?plan.hits.map(h=>h.griff?{...h,griff:h.griff.map(([nr,bund])=>[nr,bund+kapo])}:h):plan.hits;
 }
 return {muster,stueck,auswahl,anpassen,passt,ansage,zeigeTon,lied,klang,queen:liedKurs};
})();
