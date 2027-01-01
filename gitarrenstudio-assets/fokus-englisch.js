// Englische Wünsche übersetzen, bevor die bestehende Unterrichtssteuerung entscheidet.
// Eine unbekannte Akkordqualität darf nicht als Dur-Griff durchrutschen.
window.FokusEnglisch=(()=>{
 'use strict';
 const normal=FokusPlan.normal;
 const befehle=new Map();
 function begriff(ziel,...texte){
   for(const text of texte)befehle.set(normal(text),ziel);
 }
 begriff('wiederholung','listen and play','listen then play','listen and repeat','repeat','repeat this','repeat this bar','repeat after me','play and repeat','loop on','start loop','on repeat','play along');
 begriff('schleife aus','loop off','stop looping','stop repeating','exit loop');
 begriff('nochmal','again','once more','play it again','one more time');
 begriff('weiter','go','continue','resume','start lesson','play');
 begriff('pause','stop','pause lesson','stop playing','take a break');
 begriff('hör mir zu','listen','listen to me','listen to my guitar','my turn','check my playing');
 begriff('nächste Übung','next','next lesson','next exercise','next bar','skip');
 begriff('von vorne','from the start','start over','from the beginning');
 begriff('vorspielen','play it for me','play for me','show me','play the whole song','full song','play it');
 begriff('langsamer','slow down','slower','a bit slower','play slower','play it slower');
 begriff('schneller','speed up','faster','play faster','play it faster');
 begriff('halbes Tempo','half speed','half tempo');
 begriff('normales Tempo','normal speed','original tempo','normal tempo');
 begriff('stimmen','tuner','tune','tune up','tune my guitar','tune the guitar');
 begriff('greifhand','left hand','fretting hand','show me the fretting hand','show left hand');
 begriff('schlaghand','right hand','strumming hand','picking hand','show me the picking hand','show right hand');
 begriff('zeig Daniel','show Daniel','teacher view');
 begriff('fortgeschritten','advanced','advanced exercises','advanced lessons');
 begriff('griffwechsel','chord changes','chord change','switch chords');
 begriff('fingerstyleprofi','advanced fingerstyle','advanced fingerpicking');
 begriff('prüfung','test','exam','test me');
 begriff('lieder','song list','exercises','lessons');
 begriff('einstellungen','settings','language','voice settings');
 begriff('kurs erklären','explain','explain this','explain this exercise','explain the exercise','explain this lesson','why');
 const begriffe=[
   ['Downstroke','Abschlag. Die Hand streicht von den tiefen zu den hohen Saiten. Auf dem Rückweg bleibt sie locker.'],
   ['Upstroke','Aufschlag. Die Hand streift auf dem Rückweg die dünnen Saiten. Das ergibt einen leichten Gegenakzent.'],
   ['Strumming','Schlagbegleitung. Die Hand pendelt gleichmässig. Du entscheidest, auf welchen Wegen sie die Saiten berührt.'],
   ['Fingerpicking','Zupftechnik. Der Daumen trägt den Bass, Zeige-, Mittel- und Ringfinger führen die hohen Stimmen.'],
   ['Fingerstyle','Beim Fingerstyle spielst du Bass, Begleitung und Melodie mit einzelnen Fingern. Die Melodie darf lauter sein als der Bass.'],
   ['Palm muting','Dämpfen mit dem Handballen. Er liegt leicht vor dem Steg. Je weiter er zur Halsseite rückt, desto kürzer klingt der Ton.'],
   ['Fret','Bund. Die Fingerspitze sitzt knapp hinter dem Bundstäbchen auf der Seite zur Kopfplatte. So bleibt der Ton mit wenig Druck klar.'],
   ['Chord','Akkord. Mehrere Töne klingen zusammen. Der Unterschied zwischen Dur und Moll liegt in der Terz.'],
   ['Bar','Takt. Im Viervierteltakt bilden vier Viertelschläge einen Takt. Nach der Vier beginnt die nächste Eins.'],
   ['Offbeat','Der Akzent liegt zwischen den Hauptschlägen. Der Fuss hält die Viertel, die Hand spielt auf «und».'],
   ['Backbeat','Betonung auf Zwei und Vier. Die Eins bleibt spürbar, auch wenn die Snare auf Zwei und Vier lauter klingt.'],
   ['Ghost note','Sehr leiser Zwischenton. Die Hand bleibt im selben Puls. Nur der Kontakt mit der Saite wird leichter.'],
   ['Hammer-on','Aufschlagbindung. Der erste Ton wird angezupft. Ein Greiffinger erzeugt den höheren Ton allein durch schnelles Aufsetzen.'],
   ['Pull-off','Abzugsbindung. Der tiefere Ton ist vorbereitet. Beim Lösen zupft der höhere Greiffinger die Saite ganz leicht an.'],
   ['Slide','Gleitton. Ein Finger gleitet mit leichtem Druck zum Zielbund. Der Zielton landet genau auf der gewünschten Zählzeit.'],
   ['E minor','E-Moll. Auf der A- und D-Saite liegt jeweils der zweite Bund. Die G-Saite bleibt offen.'],
   ['A minor','A-Moll. Der Zeigefinger liegt auf der H-Saite im ersten Bund. Die tiefe E-Saite bleibt stumm.']
 ];
 const lexikon=new Map(begriffe.map(p=>[normal(p[0]),p]));
 function lesen(raw){
   const text=raw.trim().replace(/[.!?]+$/,'').replace(/^(?:(?:please|can you|could you|bitte)\s+)+/i,'').replace(/,?\s+(please|bitte)$/i,'');
   const key=normal(text);
   const erkl=key.replace(/^(?:whatis|whats|howdoiplay|whatdoes|explain|wasist|wasbedeutet|erklare(?:mir)?|wiegeht)(?:ein(?:e[nr]?)?)?/,'').replace(/mean$/,'');
   if(erkl!==key){
     const eintrag=lexikon.get(erkl)||lexikon.get(erkl.replace(/^an?/,''));
     if(eintrag)return {wort:eintrag};
   }
   if(lexikon.has(key)&&!/^(downstroke|upstroke|strumming|fingerstyle|fingerpicking|offbeat|eminor|aminor)$/.test(key))return {wort:lexikon.get(key)};
   if(befehle.has(key))return {text:befehle.get(key)};
   const mal=key.match(/^(?:repeat|play)(once|twice|one|two|three|five|[1235])(?:times?)?$/);
   if(mal)return {text:({once:1,twice:2,one:1,two:2,three:3,five:5}[mal[1]]||mal[1])+'mal'};
   // Liedtitel haben Vorrang vor der Übersetzung einzelner Wörter.
   const lied=text.replace(/^(?:play|teach me|show me|i want to learn)\s+/i,'');
   if(FokusPlan.lieder.some(l=>[l.title,...l.aliases].some(t=>normal(t)===normal(lied))))return {text:lied};
   if(/\b[a-g](?:\s*[- ]?(?:sharp|flat)\b|\s*[#♯♭])|\b[a-g][ -]?(?:minor|major|min|maj|m)\s*(?:[679]|11|13|seven|nine|six|eleven|thirteen)\b|\b[a-g]\s*(?:sus|add|dim|aug)\d*/i.test(lied))return {fehlt:true};
   let unklar=false;
   const kurs=lied.replace(/^an? (?=[a-g]\s+(?:minor|major))/i,'').replace(/\b([a-g])[ -]?(minor|major|min|maj)\b/ig,(_,note,art)=>{
     const akkord=note.toUpperCase()+(/^min/i.test(art)?'m':'');
     if(!Object.hasOwn(FokusPlan.tab,akkord))unklar=true;
     return akkord;
   }).replace(/\b([a-g])\s*(seven|7)\b/ig,(_,note)=>{
     const akkord=note.toUpperCase()+'7';
     if(!Object.hasOwn(FokusPlan.tab,akkord))unklar=true;
     return akkord;
   }).replace(/\b(?:down ?strokes?|down ?strums?)\b/ig,'Abschläge')
    .replace(/\b(?:up ?strokes?|up ?strums?)\b/ig,'Offbeat')
    .replace(/\b(?:finger picking|finger style)\b/ig,'Fingerstyle')
    .replace(/\b(?:beats per minute|b p m)\b/ig,'BPM');
   if(unklar)return {fehlt:true};
   return {text:kurs};
 }
 return {lesen,begriffe};
})();
