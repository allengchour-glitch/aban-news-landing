// Ganze Stücke für zwei Gitarren. Daniel zeigt die Begleitung, die zweite
// Gitarre spielt dazu die Melodie. Beide Stimmen zählen dieselben Achtel.
window.DanielLieder=(()=>{
 'use strict';
 const P=FokusPlan,liste=[],noten=new Map();
 // Saite und Bund in Standardstimmung. c ist das mittlere C, H liegt
 // einen Halbton darunter. Eine Ziffer gibt die Dauer in Achteln an.
 // Ohne Ziffer dauert ein Ton eine Viertel. Ein Strich ist eine Pause.
 const lage={
   D:[4,0],E:[4,2],Fis:[4,4],G:[3,0],A:[3,2],B:[3,3],H:[2,0],
   c:[2,1],cis:[2,2],d:[2,3],e:[1,0],f:[1,1],fis:[1,2],g:[1,3],a:[1,5]
 };
 function lied(id,title,section,tip,teile,eigen){
   const vorlage=eigen||P.lieder.find(l=>l.title===title);
   const chords=[],namen=[],stimme=[];
   for(const [name,...takte] of teile)for(const takt of takte){
     const [griff,...toene]=takt.split(' ');
     const anfang=8*chords.length;
     if(!P.fingerbild(griff))throw Error('Unbekannter Griff in '+title);
     let ab=0;
     for(const ton of toene){
       const [,note,dauer]=/^([A-Za-z-]+)([1-8]?)$/.exec(ton);
       const bis=ab+(Number(dauer)||2);
       if(note!=='-'){
         if(!lage[note])throw Error('Unbekannter Ton in '+title);
         const pegel=ab===0?1.05:ab===4?.98:ab%2?.79:.90;
         stimme.push({ab:anfang+ab,bis:anfang+bis,note,pegel});
       }
       ab=bis;
     }
     if(ab!==8)throw Error('Unvollständiger Takt '+(chords.length+1)+' in '+title);
     chords.push(griff);namen.push(name);
   }
   liste.push({id,title,aliases:vorlage.aliases.slice(),pattern:vorlage.pattern,chords,bpm:vorlage.bpm,tip,section});
   noten.set(id,{namen,stimme});
 }

 // Eigene Begleitungen zu gemeinfreien Melodien.
 const freude=['C e e f g','G7 g f e d','C c c d e'];
 const ende='C d3 c1 c4';
 lied('freude','Ode an die Freude','Beethoven · Thema in C',
   'Der erste Bogen endet offen auf G7. Beim zweiten bleibst du auf C. Im Mittelteil hörst du zwei schnelle Töne zwischen den Abschlägen. Lass die Hand im Viertelpuls.',
   [
     ['Frage',...freude,'G7 e3 d1 d4'],
     ['Antwort',...freude,ende],
     ['Mittelteil','G7 d d e c','C d e1 f1 e c','G7 d e1 f1 e d','G7 c d G4'],
     ['Rückkehr',...freude,ende]
   ]);
 lied('jakob','Bruder Jakob','Kanon in G',
   'Lass G liegen. Spiel den zweiten Ruf etwas leiser. Beim Glockenschlag hörst du das tiefe D auf der leeren vierten Saite.',
   [
     ['Erster Ruf','G G A H G','G G A H G'],
     ['Antwort','G H c d4','G H c d4'],
     ['Schnelle Achtel','G d1 e1 d1 c1 H G','G d1 e1 d1 c1 H G'],
     ['Glocken','G G D G4','G G D G4']
   ]);
 const london=['C g3 a1 g f','C e f g4'];
 lied('london','London Bridge','Englisches Volkslied in C',
   'Beim ersten Wechsel zu G7 springt der Bass von der A-Saite auf die tiefe E-Saite. Beim zweiten G7 hält die Melodie ihre Töne jeweils zwei Schläge.',
   [
     ['Frage',...london,'G7 d e f4','C e f g4'],
     ['Antwort',...london,'G7 d4 g4','C e c6']
   ]);

 const winter=['G D H A G','G D6 D1 D1','G D H A G','C E8'];
 const glocken=['G H H H4','G H H H4','G H d G A','G H8','C c c c c','G c H H H1 H1'];
 lied('jingle','Jingle Bells','Strophe und Refrain in G',
   'Spiel in der Strophe locker. Heb im Refrain die erste Zählzeit hervor. Am ersten Ende hörst du A und D, am zweiten D7 und G.',
   [
     ['Strophe',...winter,'C E c H A','D Fis8','D7 d d c A','G H8'],
     ['Anlauf','G D H A G','G D8','G D H A G','C E6 E','C E c H A','D d d d d','D7 e d c A','G G4 -4'],
     ['Refrain',...glocken,'A H A A H','D A4 d4'],
     ['Schlussrefrain',...glocken,'D7 d d c A','G G8']
   ]);
 lied('saints','When the Saints Go Marching In','Spiritual in C',
   'Die Melodie setzt auf der Zwei ein. Deine Aufschläge liegen jeweils auf «und». Lass die Hand auf den Zahlen ohne Saitenkontakt nach unten pendeln.',
   [
     ['Auftakt und Ruf','C - c e f','C g8','C - c e f','C g8'],
     ['Abstieg','C - c e f','C g4 e4','C c4 e4','G d8'],
     ['Wechsel nach F','G7 - e e d','C c8','C e4 g4','F g f6'],
     ['Schlussruf','F -4 e f','C g4 e4','G7 c4 d4','C c8']
   ]);
 const stern=['C c4 c4','C g4 g4','F a4 a4','C g8','F f4 f4','C e4 e4','G7 d4 d4','C c8'];
 const bogen=['G7 g4 g4','G7 f4 f4','C e4 e4','G7 d8'];
 lied('twinkle','Twinkle, Twinkle, Little Star','Französische Melodie in C',
   'Die Melodie wechselt meist auf Eins und Drei. Begleite sie mit vier ruhigen Abschlägen. Im Mittelteil kommt derselbe absteigende Bogen zweimal.',
   [
     ['Thema',...stern],
     ['Mittelteil',...bogen,...bogen],
     ['Wiederkehr',...stern]
   ]);
 lied('mary','Mary Had a Little Lamb','Volkslied in G',
   'Lass beim D7 die zwei tiefsten Saiten aus. Hör auf den letzten Takt. Die Melodie ruht auf G und deine Hand zählt weiter bis vier.',
   [
     ['Frage','G H A G A','G H H H4','D7 A A A4','G H d d4'],
     ['Antwort','G H A G A','G H H H H','D7 A A H A','G G8']
   ]);

 // Zwei eigene Duette. Die zweite Gitarre lässt an den Phrasenenden
 // bewusst Platz für die Zupfbewegung oder den nächsten vorgezogenen Schlag.
 const refrain=['G g4 d e','D fis3 e1 d4','Em e H d e','C g6 e',
                'G d H d g','D fis e d A','C c4 H G','Em E6 -'];
 lied('see','Lichter am See','Fingerstyle-Ballade in E-Moll',
   'Der Daumen holt den Bass auf der Eins. Der Ringfinger trifft die hohe E-Saite auf «zwei und». Lass im Refrain den Bass unter der hohen Melodie durchklingen.',
   [
     ['Intro','Em -4 G H','C c4 H G'],
     ['Strophe','Em E G H4','G d4 H A','D Fis A d4','C e6 -',
                'Em H G E G','G H3 A1 G4','D A d fis e','C c6 -'],
     ['Refrain',...refrain],
     ['Zwischenspiel','Am A c e4','C g4 e4','D fis4 e d','D A4 -4'],
     ['Refrain',...refrain],
     ['Ausklang','C e d c G','Em E8']
   ],{aliases:['Lichter','Gitarrenballade'],pattern:'ballade',bpm:64});

 const blues=['G7 - G1 B1 H d','G7 f3 d1 H G','G7 -1 G1 B1 H1 d f','G7 d4 -4',
              'C c e1 g1 e c','C - G1 B1 c4','G7 H1 d1 f d H','G7 G6 -'];
 lied('spaetzug','Spätzug-Blues','Blues in G · zwei Durchgänge',
   'Die ersten acht Takte kehren wieder. Im ersten Durchgang zieht D7 zurück zum Anfang. Beim zweiten Mal bleibst du zum Schluss auf G. Betone die Aufschläge nach Zwei und Drei.',
   [
     ['Erster Ruf',...blues.slice(0,4)],
     ['Antwort in C',...blues.slice(4)],
     ['Rückleitung','D7 d fis1 a1 fis d','C c e1 g1 e c','G7 H3 B1 G E','D7 D4 A c'],
     ['Zweiter Ruf',...blues.slice(0,4)],
     ['Antwort in C',...blues.slice(4)],
     ['Schluss','D7 d1 e1 fis1 a1 fis d','C e3 c1 G A','G7 B1 H1 d f d','G G8']
   ],{aliases:['Spätzug','Blues in G','Zwölftaktblues'],pattern:'funk',bpm:94});

 function plan(stueck,bpm){
   const l=liste.find(k=>k.id===stueck.id||k.title===stueck.title);
   if(!l)return null;
   const p=P.plan(l,0,bpm||l.bpm,l.chords.length);
   const {namen,stimme}=noten.get(l.id);
   p.teile=namen.slice();
   p.melodie=stimme.map(({ab,bis,note,pegel})=>({
     zeit:ab*p.step,bis:bis*p.step,griff:[lage[note].slice()],pegel
   }));
   return p;
 }
 return {liste,plan};
})();
