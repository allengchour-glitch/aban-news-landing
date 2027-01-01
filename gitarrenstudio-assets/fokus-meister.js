// Die gleiche Etüde lässt sich mit eigenen Griffen oder der Übefolge spielen.
// Ein Bestwert gehört zur konkreten Aufgabe, Grifffolge, Kapo und Messstufe.
window.FokusMeister=(()=>{
 'use strict';
 const E=FokusEtueden,gruppen={technik:'Wechsel',timing:'Timing',finger:'Fingerstyle'};
 const finde=id=>E.liste.find(e=>e.id===id);
 const folge=e=>E.liste[(E.liste.indexOf(e)+1)%E.liste.length];
 const lehrgang=(e,griffe,kapo,pruefung)=>({
   title:e.titel,chords:griffe.slice(),kapo:kapo||0,bpm:e.bpm,et:e.id,pruefung,
   pattern:e.gruppe==='finger'?'zupfen':'pop'
 });
 function schluessel(k){
   const name='aban.daniel.meister.v1';
   return (window.Schueler?.key(name)||name)+'.'+[k.et,...k.chords,k.kapo||0,k.pruefung?'test':'lernen'].join('.');
 }
 function bestwert(k){
   try{
     const n=Number(localStorage.getItem(schluessel(k)));
     if(Number.isInteger(n)&&n>=40&&n<=156)return n;
   }catch{}
   return 0;
 }
 function verbuchen(k,bpm){
   if(bpm<=bestwert(k))return;
   try{localStorage.setItem(schluessel(k),String(bpm))}catch{}
 }
 function auswahl(box,quelle,takt,beginnen,gruppe){
   const layout=document.createElement('section');layout.id='fmKurs';
   box.append(layout);
   layout.innerHTML=`
     <div id="fmGruppe" class="fmZeile"></div>
     <label id="fmHerkunft">Deine Griffe<select id="fmWechsel"></select></label>
     <div id="fmListe"></div>
     <div id="fmAufgabe">
       <div id="fmZiel"></div><p id="fmText"></p>
       <div id="fmVorschau" aria-label="Schlagfolge beider Takte"></div>
       <p id="fmStand"></p>
     </div>
     <details id="fmDetail"><summary>Profi-Erklärung</summary>
       <button id="fmHoeren">Erklären &amp; langsam vorspielen</button>
       <p id="fmWarum"></p><p id="fmTechnik"></p><p id="fmKontrolle"></p>
     </details>
     <div id="fmStil" class="fmZeile">
       <button id="fmCoach">Mit Tipps</button><button id="fmTest">Prüfung</button>
     </div>
     <p id="fmModus"></p>
     <button id="fmStart" class="fHaupt"></button>`;
   const el=id=>layout.querySelector('#fm'+id);
   const wechsel=el('Wechsel'),liste=el('Liste');
   let e=gruppe?E.liste.find(a=>a.gruppe===gruppe):finde(quelle.et);
   if(!e)e=E.liste[0];
   let pruefung=!!quelle.pruefung;
   const paare=[];
   wechsel.add(new Option('Griffe der jeweiligen Etüde',''));
   for(let i=0;i<quelle.chords.length-1;i++){
     const teil=quelle.chords.slice(i,i+2);
     if(teil[0]===teil[1]||paare.some(p=>p.teil.join()===teil.join()))continue;
     paare.push({teil,i});
     wechsel.add(new Option('Takt '+(i+1)+'–'+(i+2)+' · '+teil.join(' → ')+(quelle.kapo?' · Kapo '+quelle.kapo:''),String(paare.length)));
   }
   if(paare.length){
     const index=paare.findLastIndex(p=>p.i<=takt);
     wechsel.selectedIndex=Math.max(0,index)+1;
   }else el('Herkunft').hidden=true;
   function kurs(a){
     const p=paare[wechsel.selectedIndex-1];
     return lehrgang(a,p?.teil||a.chords,p&&quelle.kapo,pruefung);
   }
   function tempo(a){
     const best=bestwert(kurs(a));
     return pruefung?a.bpm:Math.min(a.bpm,Math.max(a.start,best?best+4:0));
   }
   function option(t,fn){
     const b=document.createElement('button');
     b.textContent=t;b.onclick=fn;return b;
   }
   function zeigen(){
     for(const b of el('Gruppe').children)b.setAttribute('aria-pressed',String(b.dataset.gruppe===e.gruppe));
     const k=kurs(e),best=bestwert(k);
     liste.replaceChildren(...E.liste.filter(a=>a.gruppe===e.gruppe).map((a,i)=>{
       const b=option((i+1)+' · '+a.titel,()=>{e=a;zeigen()});
       b.setAttribute('aria-pressed',String(a===e));
       const klein=document.createElement('small'),rekord=bestwert(kurs(a));
       klein.textContent=rekord>=a.bpm?'Ziel erreicht':a.bpm+' BPM';
       b.append(klein);return b;
     }));
     el('Ziel').textContent=k.chords.join(' → ')+'  ·  '+e.titel;
     el('Text').textContent=e.ziel;
     el('Warum').textContent=e.warum;
     el('Technik').textContent=e.technik;
     el('Kontrolle').textContent=e.kontrolle;
     const zeichen={D:'↓',U:'↑','.':'·'};
     el('Vorschau').replaceChildren(...e.muster.map((p,i)=>{
       const takt=document.createElement('div');
       const name=document.createElement('strong');name.textContent=k.chords[i];takt.append(name);
       [...p].forEach((c,j)=>{
         const s=document.createElement('span');s.textContent=zeichen[c]||c;
         if(e.akzente?.includes(i*8+j))s.className='fmBetont';
         takt.append(s);
       });
       return takt;
     }));
     const legende=e.gruppe==='finger'?'p Daumen · i Zeige · m Mittel · a Ring':'↓ Abschlag · ↑ Aufschlag · Punkt = Pause';
     el('Stand').textContent=legende+' · Gold = Akzent'+(best?' · Bestwert '+best+' BPM':'');
     el('Coach').setAttribute('aria-pressed',String(!pruefung));
     el('Test').setAttribute('aria-pressed',String(pruefung));
     el('Modus').textContent=pruefung?
       'Daniel spielt einmal vor. Spiele drei Runden im Zieltempo. Danach hörst du, wie es lief.':
       'Daniel zeigt dir schwierige Stellen langsamer. Nach zwei sauberen Runden steigt das Tempo.';
     el('Start').textContent=(pruefung?'Prüfung':'Üben')+' · '+tempo(e)+' BPM';
   }
   for(const [g,label] of Object.entries(gruppen)){
     const b=option(label,()=>{e=E.liste.find(a=>a.gruppe===g);zeigen()});
     b.dataset.gruppe=g;el('Gruppe').append(b);
   }
   wechsel.onchange=zeigen;
   el('Coach').onclick=()=>{pruefung=false;zeigen()};
   el('Test').onclick=()=>{pruefung=true;zeigen()};
   el('Hoeren').onclick=()=>beginnen(kurs(e),tempo(e),true);
   el('Start').onclick=()=>beginnen(kurs(e),tempo(e));
   zeigen();
 }
 // Nur die beiden benachbarten Schläge um die Problemstelle vormachen.
 // Die Auswertung bleibt auf zwei ganzen Takten, damit der Übergang zählt.
 function ausschnitt(e,chords,bpm,feld){
   const p=E.plan(e,chords,Math.max(40,bpm-10));
   const von=Math.min(12,Math.max(0,Math.floor(feld/2)*2-2));
   const ab=von*p.step,dauer=4*p.step;
   const hits=p.hits.filter(h=>h.zeit>=ab-.0001&&h.zeit<ab+dauer-.0001).map(h=>{
     const enden={};
     for(const [nr,bis] of Object.entries(h.enden||{}))enden[nr]=Math.min(dauer,bis-ab);
     return {...h,zeit:Math.max(0,h.zeit-ab),bis:Math.min(dauer,h.bis-ab),enden};
   });
   if(!hits.length)return null;
   return {...p,hits,pat:p.pat.slice(von,von+4),bars:[hits[0].chord],dauer,von};
 }
 function ergebnis(k,plan,r){
   const wert=FokusFeedback.auswerten(plan,r.zeiten,k.pruefung);
   if(!wert.anzahl||wert.art==='versatz')return wert;
   const pruefeBeide=k.wechsel&&!k.kapo&&plan.bars.every(g=>FokusPlan.formen[g]);
   if(k.wechsel&&wert.ok){
     const abstand=Math.round(1000*(r.zeiten[1]-r.zeiten[0]-8*plan.step));
     wert.kurz=abstand===0?'Wechsel im Puls':'Abstand · '+Math.abs(abstand)+' ms '+(abstand>0?'länger':'kürzer');
     wert.rat=pruefeBeide?'Beide Akkorde im Takt. Lass die Hand beim Wechsel locker.':
       'Beide Einsätze im Puls. Hier prüfe ich nur das Timing.';
   }
   if(!r.griffe&&!pruefeBeide)return wert;
   let erkannt=0;
   for(let i=0;i<2;i++){
     const ziel=plan.bars[i],zeit=i*8*plan.step;
     const j=r.zeiten.findIndex(t=>Math.abs(t-zeit)<Math.min(.16,.45*plan.step));
     const klang=r.griffe?.[j];
     if(!klang||klang==='?')continue;
     if(klang!==ziel){
       return {...wert,ok:false,art:'griff',fehlerIndex:i*8,kurz:'Takt '+(i+1)+' · '+klang+' statt '+ziel,
         rat:AkkordOhr.tipp(ziel,klang)};
     }
     erkannt++;
   }
   if(wert.ok&&pruefeBeide&&erkannt<2)return {...wert,ok:false,art:'unklar',
     kurz:'Im Puls · '+erkannt+'/2 Griffe erkannt',rat:'Lass beide Akkorde klar ausklingen. Ich konnte den Klang nicht sicher zuordnen.'};
   if(wert.ok)wert.kurz+=' · '+erkannt+'/2 Griffe erkannt';
   return wert;
 }
 return {auswahl,finde,folge,lehrgang,bestwert,verbuchen,ausschnitt,ergebnis};
})();
