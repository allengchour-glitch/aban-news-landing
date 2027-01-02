// Kurze Aufgaben mit Rückmeldung. Tonhöhe allein beweist keine bestimmte Saite.
window.FokusTraining=(()=>{
 'use strict';
 const P=FokusPlan;
 const offen=[0,64,59,55,50,45,40],saiten=['','hohes e','H','G','D','A','tiefes E'];
 const noten=['C','Cis','D','Dis','E','F','Fis','G','Gis','A','B','H'];
 const name=m=>noten[m%12],ort=([n,b])=>'Saite '+n+' · '+(b?'Bund '+b:'leer');
 const ton=([n,b])=>offen[n]+b;
 const position=m=>{
   const nr=offen.findIndex((o,n)=>n&&m>=o);
   return [nr,m-offen[nr]];
 };
 const abstand=['Prime','Kleine Sekunde','Grosse Sekunde','Kleine Terz','Grosse Terz','Quarte','Tritonus','Quinte','Kleine Sexte','Grosse Sexte','Kleine Septime','Grosse Septime','Oktave'];
 // Pro Runde genügt ein Startwert, um auf dem anderen Gerät dieselben
 // Tonpaare und dieselbe Reihenfolge wiederzugeben.
 let zufall=Math.random;
 function fortsetzen(e,start){
   let x=start;
   zufall=()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return (x>>>0)/4294967296};
   try{return e.erstellen()}finally{zufall=Math.random}
 }
 const aus=a=>a[Math.floor(zufall()*a.length)];
 function mischen(a){
   const b=a.slice();
   for(let i=b.length-1;i>0;i--){const j=Math.floor(zufall()*(i+1));[b[i],b[j]]=[b[j],b[i]]}
   return b;
 }
 const einzeln=(folge,step=.74)=>folge.map((g,i)=>({griff:[g],zeit:i*step,bis:i*step+step*.95,pegel:.88}));
 const akkorde=folge=>folge.map((g,i)=>({
   griff:[...P.tab[g]].flatMap((b,j)=>b==='x'?[]:[[6-j,Number(b)]]),zeit:i*1.16,bis:i*1.16+1.1,pegel:.92
 }));
 const liste=[];
 function spiel(id,gruppe,stufe,titel,ziel,erstellen,woerter=[]){
   liste.push({id:'lernen-'+id,gruppe,stufe,titel,ziel,erstellen,woerter});
 }
 function runde(werte,frage){
   const pool=[];
   while(pool.length<6)pool.push(...mischen(werte));
   return pool.slice(0,6).map(frage);
 }
 spiel('richtung','gehoer','einstieg','Steigt oder fällt der Ton?','Zwei Töne hören und ihre Richtung bestimmen',()=>runde([-7,-2,-1,0,2,5,7],d=>{
   const m=aus([48,50,52,55,57]);
   return {frage:'Wie klingt der zweite Ton?',wahl:['Tiefer','Gleich','Höher'],richtig:Math.sign(d)+1,
     klang:einzeln([position(m),position(m+d)]),tipp:name(m)+' → '+name(m+d)+' · '+(d?abstand[Math.abs(d)]:'zweimal derselbe Ton')};
 }));
 spiel('saiten','gehoer','einstieg','Welche Saite hörst du?','Alle sechs Leersaiten vom tiefen E bis zum hohen e',()=>runde([1,2,3,4,5,6],n=>({
   frage:'Welche leere Saite klingt?',wahl:saiten.slice(1).reverse(),richtig:6-n,klang:einzeln([[n,0]],1.6),
   tipp:'Saite '+n+' · '+saiten[n]+'. Vergleiche den Ton mit deiner Gitarre.'
 })));
 spiel('durmoll','gehoer','einstieg','Dur oder Moll?','Den Unterschied an der Terz erkennen',()=>runde(['Em','Am','E','A'],g=>({
   frage:'Klingt der Akkord nach Dur oder Moll?',wahl:['Dur','Moll'],richtig:g.endsWith('m')?1:0,klang:akkorde([g]),
   tipp:g+' · Die entscheidende Terz ist '+({Em:'G',E:'Gis',Am:'C',A:'Cis'})[g]+'.'
 })));
 for(const [id,titel,stufe,werte,richtung] of [
   ['sprung','Quarte, Quinte oder Oktave?','aufbau',[5,7,12],1],
   ['terzen','Terzen und Sekunden','aufbau',[1,2,3,4],1],
   ['abwaerts','Abwärts hören','profi',[3,4,5,6,7],-1],
   ['weit','Grosse Sprünge','profi',[8,9,10,11,12],1],
   ['zusammen','Zwei Töne auf einmal','profi',[3,4,5,6,7],0]
 ]){
   spiel(id,'gehoer',stufe,titel,richtung===0?'Gleichzeitig klingende Intervalle unterscheiden':'Intervalle '+(richtung===1?'aufwärts':'abwärts')+' erkennen',()=>runde(werte,d=>{
     const m=aus([45,47,48,50,52,53]);
     const folge=richtung===0?[[5,m-45],[3,m+d-55]]:[position(m),position(m+d)];
     if(richtung===0&&folge[1][1]<0){folge[0]=[6,m-40];folge[1]=[5,m+d-45]}
     if(richtung<0)folge.reverse();
     return {frage:'Wie gross ist der Tonabstand?',wahl:werte.map(x=>abstand[x]),richtig:werte.indexOf(d),
       klang:richtung?einzeln(folge):[{griff:folge,zeit:0,bis:1.6,pegel:.95}],
       tipp:folge.map(g=>name(ton(g))).join(verbindung(richtung))+' · '+d+(d===1?' Halbton':' Halbtöne')};
   }),['Intervalle','Gehörbildung',...werte.map(x=>abstand[x])]);
 }
 function verbindung(richtung){return richtung===0?' + ':' → '}
 spiel('harmonie','gehoer','aufbau','Wohin wechselt der Akkord?','Nach G den nächsten Griff heraushören',()=>runde(['C','D','Em','Am'],g=>({
   frage:'Nach G hörst du …',wahl:['C','D','Em','Am'],richtig:['C','D','Em','Am'].indexOf(g),klang:akkorde(['G',g]),
   tipp:'G → '+g+'. Hör zuerst auf den Basston '+g[0]+'.'
 })),['Akkordwechsel']);
 spiel('kadenz','gehoer','profi','Die Schlusswendung','Den Schluss einer Kadenz in C-Dur hören',()=>runde(['Am','C','F','Em'],g=>({
   frage:'Was folgt auf C, F und G7?',wahl:['C','Am','F','Em'],richtig:['C','Am','F','Em'].indexOf(g),klang:akkorde(['C','F','G7',g]),
   tipp:({C:'C ist die Tonika. Hier kommt die Folge zur Ruhe.',Am:'Am ist die sechste Stufe. Der erwartete Schluss auf C wird zum Trugschluss.',F:'F ist die vierte Stufe, die Subdominante.',Em:'Em liegt auf der dritten Stufe der Tonart.'})[g]
 })),['Harmonie','Akkorde','Stufen']);
 const bundname=b=>b?'Bund '+b:'Leer';
 for(const [id,stufe,titel,s,ab,bis] of [
   ['bass','einstieg','Basstöne finden',[6,5],0,4],
   ['melodie','einstieg','Melodietöne finden',[1,2],0,4],
   ['innen','aufbau','D und G im Blick',[4,3],0,5],
   ['lage','aufbau','Fünfte Lage',[6,5,4,3,2],5,8],
   ['hoch','profi','Bis zum zwölften Bund',[6,5,4,3,2],8,12]
 ]){
   spiel(id,'brett',stufe,titel,'Saiten '+s.join(', ')+' · Bünde '+ab+'–'+bis,()=>{
     const buende=Array.from({length:bis-ab+1},(_,j)=>ab+j);
     return runde(s.flatMap(n=>buende.map(b=>[n,b])),g=>{
       const [n,b]=g;
       return {frage:'Wo liegt '+name(ton(g))+' auf Saite '+n+'?',detail:saiten[n]+' · '+(ab?'Bund '+ab:'leer')+' bis '+bis,
         wahl:buende.map(bundname),richtig:b-ab,klang:einzeln([g],1.25),position:g,tipp:ort(g)+' · '+name(ton(g))+'. Jeder Bund ist ein Halbton.'};
     });
   },['Noten','Griffbrett','Bund','Saite','Einzelton']);
 }
 const weisse=[0,2,4,5,7,9,11];
 const stamm=m=>Math.floor(m/12)*7+weisse.indexOf(m%12);
 for(const [id,titel,stufe,von,bis] of [
   ['linien','Noten auf den Linien','einstieg',52,65],['raum','Noten in den Zwischenräumen','aufbau',53,64],
   ['hilf','Hilfslinien im Bass','profi',40,50]
 ]){
   const toene=Array.from({length:bis-von+1},(_,j)=>von+j).filter(m=>weisse.includes(m%12)&&(id==='hilf'||(stamm(m)-stamm(von))%2===0));
   spiel(id,'noten',stufe,titel,'Violinschlüssel für Gitarre · ohne Vorzeichen',()=>runde(toene,m=>{
     const g=position(m);
     return {frage:'Welche Note ist das?',wahl:weisse.map(name),richtig:weisse.indexOf(m%12),note:m,position:g,
       klang:einzeln([g],1.2),tipp:name(m)+' · '+ort(g)+'. Die Gitarre klingt eine Oktave tiefer als notiert.'};
   }),['Notenlesen','Blattspiel','Notenschrift']);
 }
 // Griffwege mit engen Lagen. Jede Zweiergruppe ist Saite/Bund.
 for(const [id,stufe,titel,folge,tipp] of [
   ['em','einstieg','E-Moll-Pentatonik','60 63 50 52 40 42','Fünf verschiedene Töne, dann das E eine Oktave höher.'],
   ['c','einstieg','C-Dur in der ersten Lage','53 40 42 43 30 32 20 21','Von E nach F und von H nach C liegt nur ein Halbton.'],
   ['g','aufbau','G-Dur ab der tiefen E-Saite','63 50 52 53 40 42 44 30','Das Fis liegt auf der D-Saite im vierten Bund.'],
   ['am','aufbau','A-Moll-Pentatonik','65 68 55 57 45 47 35 37 25 28 15','Achte beim Wechsel zur H-Saite darauf, im fünften Bund zu bleiben.'],
   ['blue','aufbau','Blues in A','65 68 55 56 57 45 47','Der sechste Bund auf der A-Saite ist die Blue Note zwischen D und E.'],
   ['dorian','profi','D-Dorisch','55 57 58 45 47 49 35 37','Das H macht die dorische Sexte hörbar.'],
   ['phryg','profi','Spanische Klangfarbe','60 61 64 50 52 53 40 42','E phrygisch dominant. Höre den Sprung von F nach Gis.'],
   ['harm','profi','Harmonisch Moll in A','50 52 53 40 42 43 31 32','Gis zieht als Leitton nach A.'],
   ['arpeggio','aufbau','C-Dur als Arpeggio','53 42 30 21 10 21 30 42 53','Spiele nur Grundton, Terz und Quinte.'],
   ['jazz','profi','G7 mit Leittonauflösung','63 52 40 43 30 20 21','Der Septakkord führt über H nach C.']
 ]){
   spiel(id,'skala',stufe,titel,tipp,()=>folge.split(' ').map(pair=>{
     const g=[Number(pair[0]),Number(pair[1])];
     return {frage:name(ton(g))+' · '+ort(g),detail:tipp,position:g,klang:einzeln([g],1.2)};
   }),['Tonleiter','Skala','Solo','Wechselschlag']);
 }
 return {liste,name,ton,ort,stamm,einzeln,fortsetzen};
})();
