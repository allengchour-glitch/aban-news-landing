/* Eigene Gitarrensätze zu gemeinfreien Melodien. Pro Takt ein Akkord.
   G bis H liegen unter dem mittleren c. Ein Ton allein ist eine Viertel,
   [Ton, Dauer] zählt Sechzehntel und null lässt eine Pause. */
(function(){
  'use strict';
  const E=52, G=55, A=57, H=59, c=60, d=62, e=64, f=65, g=67, a=69;
  function takt(akkord,...folge){
    const melodie=[];
    let i=0;
    for(const eintrag of folge){
      const [ton,dauer]=Array.isArray(eintrag)?eintrag:[eintrag,4];
      if(ton!==null)melodie.push([i,ton,dauer]);
      i+=dauer;
    }
    if(i!==16)throw Error('Unvollständiger 4/4-Takt bei '+akkord);
    return {akkord,melodie};
  }
  const teil=(name,...takte)=>({name,takte});

  const freudeZeile=offen=>[
    takt('C',e,e,f,g), takt('G7',g,f,e,d),
    takt('C',c,c,d,e), offen?takt('G',[e,6],[d,2],[d,8]):takt('C',[d,6],[c,2],[c,8])
  ];
  const glockenruf=()=>[
    takt('C',e,e,[e,8]), takt('C',e,e,[e,8]),
    takt('C',e,g,c,d), takt('C',[e,16]),
    takt('F',f,f,f,f), takt('C',f,e,e,[e,2],[e,2])
  ];
  const auraZeile=()=>[
    takt('C',G,c,H,c), takt('D7',d,A,[d,8]),
    takt('G7',c,H,A,H), takt('C',[c,16])
  ];
  const auldAntwort=()=>[
    takt('C',[g,6],[e,2],e,c), takt('G7',[d,6],[c,2],d,[e,2],[d,2]),
    takt('Am',[c,6],[A,2],A,G)
  ];

  globalThis.StudienLieder=[
    {
      id:'freude',titel:'Ode an die Freude',quelle:'Ludwig van Beethoven · 9. Sinfonie',
      tonart:'C-Dur',bpm:88,
      teile:[
        teil('Thema · offener Schluss',...freudeZeile(true)),
        teil('Antwort in C',...freudeZeile(false)),
        teil('Mittelteil',
          takt('Dm',d,d,e,c), takt('C',d,[e,2],[f,2],e,c),
          takt('Dm',d,[e,2],[f,2],e,d), takt('G7',c,d,[G,8])),
        teil('Rückkehr',...freudeZeile(false))
      ]
    },
    {
      id:'saints',titel:'When the Saints Go Marching In',quelle:'Traditional · USA',
      tonart:'C-Dur',bpm:104,
      teile:[
        teil('Auftakt und Ruf',
          takt('C',null,c,e,f), takt('C',[g,16]),
          takt('C',null,c,e,f), takt('C',[g,16])),
        teil('Ruf und Abstieg',
          takt('C',null,c,e,f), takt('C',[g,8],[e,8]),
          takt('C',[c,8],[e,8]), takt('G',[d,16])),
        teil('Wechsel nach F',
          takt('G7',null,e,e,d), takt('C',[c,16]),
          takt('C',[e,8],[g,8]), takt('F',g,[f,12])),
        teil('Schlussruf',
          takt('Dm',[null,8],e,f), takt('C',[g,8],[e,8]),
          takt('G7',[c,8],[d,8]), takt('C',[c,16]))
      ]
    },
    {
      id:'wellerman',titel:'Wellerman',quelle:'Traditionelles Seemannslied · Neuseeland',
      tonart:'A-Moll',bpm:108,
      teile:[
        teil('Auftakt und Strophe',
          takt('Am',[null,12],E),
          takt('Am',A,[A,2],[A,2],A,c), takt('Am',e,e,[e,6],[e,2]),
          takt('Dm',f,d,[d,2],[e,2],f), takt('Am',a,e,[e,6],[e,2])),
        teil('Strophe · Abstieg',
          takt('Am',A,[A,2],[A,2],A,c), takt('Am',e,e,[e,6],[f,2]),
          takt('E7',e,d,c,H), takt('Am',[A,16])),
        teil('Refrain · hoher Einsatz',
          takt('F',[a,8],[a,6],[f,2]), takt('C',[g,2],[g,2],e,[e,6],[e,2]),
          takt('Dm',f,d,[d,2],[e,2],f), takt('Am',a,e,[e,8])),
        teil('Refrain · Schluss',
          takt('F',[a,8],a,[f,2],[f,2]), takt('C',[g,2],[g,2],e,[e,6],[f,2]),
          takt('E7',e,d,c,H), takt('Am',[A,16]))
      ]
    },
    {
      id:'jingle',titel:'Jingle Bells',quelle:'James Lord Pierpont · Strophe und Refrain',
      tonart:'C-Dur',bpm:116,
      teile:[
        teil('Strophe · erster Bogen',
          takt('C',G,e,d,c), takt('C',[G,12],[G,2],[G,2]),
          takt('C',G,e,d,c), takt('F',[A,16]),
          takt('Dm',A,f,e,d), takt('G',[H,16]),
          takt('G7',g,g,f,d), takt('C',[e,16])),
        teil('Strophe · Anlauf',
          takt('C',G,e,d,c), takt('C',[G,16]),
          takt('C',G,e,d,c), takt('F',[A,12],A),
          takt('Dm',A,f,e,d), takt('G',g,g,g,g),
          takt('G7',a,g,f,d), takt('C',[c,8],[null,8])),
        teil('Refrain · Frage',
          ...glockenruf(), takt('G',e,d,d,e), takt('G7',[d,8],[g,8])),
        teil('Refrain · Antwort',
          ...glockenruf(), takt('G7',g,g,f,d), takt('C',[c,16]))
      ]
    },
    {
      id:'aura',titel:'Aura Lee',quelle:'George R. Poulton · 1861',
      tonart:'C-Dur',bpm:76,
      teile:[
        teil('Strophe · erster Bogen',...auraZeile()),
        teil('Strophe · Wiederholung',...auraZeile()),
        teil('Refrain · punktierter Ruf',
          takt('C',[e,6],[e,2],[e,8]), takt('Em',[e,6],[e,2],[e,8]),
          takt('Dm',e,d,c,d), takt('C',[e,16])),
        teil('Refrain · Schluss',
          takt('F',e,e,f,e), takt('Dm',d,A,[d,6],[c,2]),
          takt('G7',c,H,[e,6],[d,2]), takt('C',[c,16]))
      ]
    },
    {
      id:'auld',titel:'Auld Lang Syne',quelle:'Traditionelle Melodie · Schottland',
      tonart:'C-Dur',bpm:84,
      teile:[
        teil('Auftakt und Strophe',
          takt('C',[null,12],G),
          takt('C',[c,6],[c,2],c,e), takt('G7',[d,6],[c,2],d,[e,2],[d,2]),
          takt('C',[c,6],[c,2],e,g), takt('F',[a,12],a)),
        teil('Strophe · tiefe Antwort',
          ...auldAntwort(), takt('C',[c,12],a)),
        teil('Refrain · hoher Bogen',
          takt('C',[g,6],[e,2],e,c), takt('G7',[d,6],[c,2],d,a),
          takt('C',[g,6],[e,2],e,g), takt('F',[a,12],a)),
        teil('Refrain · Ausklang',
          ...auldAntwort(), takt('C',[c,16]))
      ]
    }
  ];
})();
