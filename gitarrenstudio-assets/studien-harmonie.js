/* Standardstimmung E A D G H e. Pro Takt zählen die Positionen 0 bis 15.
   Die Dauer gehört zu allen Tönen eines Anschlags. Getrennte Anschläge
   lassen eine Stimme weiterklingen, während eine andere sich bewegt. */
(function(g){
  'use strict';
  g.StudienHarmonie=[
    {
      id:'harmonie-anker',titel:'Ein G bleibt stehen',tonart:'C-Dur',
      technik:'Pop · Bass und Oberstimme',bpm:82,
      ziel:'Hör unten C, H, A, F. Darüber bleibt das hohe G dreimal gleich und fällt erst am Schluss zum E.',
      tipp:'Lass den kleinen Finger für die ersten drei Griffe auf der hohen e-Saite im 3. Bund. Für Fmaj7 hebt er ab.',
      fehler:'Verschwindet das hohe G beim Basswechsel? Halte die Fingerkuppe rund und bewege zuerst nur den Bassfinger.',
      extra:'Spiele vier Durchgänge bei 90 BPM. Singe die vier Basstöne mit und lass die hohe Stimme leiser klingen.',
      takte:[
        {akkord:'C · G/H',noten:[
          [0,'53',1,4],[2,'42 21 13',.82,5],[4,'53',.69,3],[6,'30',.57,1],
          [8,'52',.98,4],[10,'40 20 13',.83,5],[12,'52',.68,3],[14,'30',.55,1]
        ]},
        {akkord:'Am7 · Fmaj7',noten:[
          [0,'50',1,4],[2,'42 21 13',.82,5],[4,'50',.69,3],[6,'30',.57,1],
          [8,'43',.98,7],[10,'32 21 10',.86,4],[14,'10',.72,2]
        ]}
      ]
    },
    {
      id:'harmonie-dreiklang',titel:'Drei Lagen für A',tonart:'A-Dur',
      technik:'Dreiklang · Umkehrungen',bpm:76,
      ziel:'Spiel nur die drei höchsten Saiten. Die tiefste Stimme wandert von A über Cis nach E und zurück nach Cis.',
      tipp:'Starte mit einem kleinen Barré auf G und H im 2. Bund. Greife für A/Cis H und e im 5. Bund mit dem Zeigefinger und G im 6. mit dem Mittelfinger.',
      fehler:'Klingt in jeder Lage ein tiefes A mit? Setz den Daumen auf der D-Saite ab und zupfe G, H und e mit drei Fingern.',
      extra:'Spiele die drei Lagen bei 84 BPM dreimal auf und ab. Nenne vor jedem Griff seinen tiefsten Ton.',
      takte:[
        {akkord:'A · A/Cis',noten:[
          [0,'32 22 10',.95,3],[4,'32',.92,3],[5,'22',.64,2],[6,'10',.73,1],
          [8,'36 25 15',.96,3],[12,'36',.93,3],[13,'25',.65,2],[14,'15',.74,1]
        ]},
        {akkord:'A/E · A/Cis',noten:[
          [0,'39 210 19',1,3],[4,'39',.94,3],[5,'210',.65,2],[6,'19',.76,1],
          [8,'36 25 15',.96,3],[12,'15',.71,3],[13,'25',.64,2],[14,'36',.91,1]
        ]}
      ]
    },
    {
      id:'harmonie-leittoene',titel:'Zwei kleine Schritte',tonart:'C-Dur',
      technik:'Jazz · Terz und Septime',bpm:88,
      ziel:'Bei Dm7 zu G7 fällt C nach H, während F bleibt. Bei G7 zu Cmaj7 bleibt H und F sinkt nach E.',
      tipp:'Für Dm7 greifst du A und G im 5. Bund. Lass den kleinen Finger auf H im 6. Bund liegen, während der Bass auf die tiefe E-Saite im 3. Bund wechselt.',
      fehler:'Geht der Halbtonschritt unter? Lass den Bass einmal weg und spiele nur die beiden Stimmen auf G und H.',
      extra:'Spiele vier Schleifen bei 96 BPM. Hebe zuerst die G-Saite hervor, ab der dritten Schleife die H-Saite.',
      takte:[
        {akkord:'Dm7 · G7',noten:[
          [0,'55 35 26',.96,4],[4,'35 26',.78,3],[6,'55',.65,1],
          [8,'63 34 26',.98,4],[12,'34 26',.77,3],[14,'63',.62,1]
        ]},
        {akkord:'Cmaj7 · C6',noten:[
          [0,'53 34 25',.96,4],[4,'34 25',.79,3],[6,'53',.63,1],
          [8,'53 32 25',.91,4],[12,'32 25',.73,3],[14,'53',.59,1]
        ]}
      ]
    },
    {
      id:'harmonie-innenstimme',titel:'Die fallende Linie',tonart:'A-Moll',
      technik:'Jazz · Chromatische Innenstimme',bpm:74,
      ziel:'Hör auf der D-Saite A, Gis, G und Fis. Die leere A-Saite und das hohe Paar C und E halten die Harmonie zusammen.',
      tipp:'Mittel- und Ringfinger bleiben auf G und H im 5. Bund. Spiele auf D die Bünde 7 und 6 mit dem kleinen Finger, dann 5 und 4 mit dem Zeigefinger.',
      fehler:'Schnarrt die D-Saite im 4. Bund? Hol den Daumen hinter den 5. Bund und setze den Zeigefinger dicht ans Bundstäbchen.',
      extra:'Spiele fünf Durchgänge bei 80 BPM. Betone nur die D-Saite und singe alle vier Töne mit.',
      takte:[
        {akkord:'Am · Am(maj7)',noten:[
          [0,'50 47',1,6],[2,'35 25',.59,5],[6,'47',.89,1],
          [8,'50 46',.98,6],[10,'35 25',.59,5],[14,'46',.89,1]
        ]},
        {akkord:'Am7 · Am6',noten:[
          [0,'50 45',1,6],[2,'35 25',.59,5],[6,'45',.89,1],
          [8,'50 44',1,6],[10,'35 25',.59,5],[14,'44',.89,1]
        ]}
      ]
    },
    {
      id:'harmonie-nachtzug',titel:'Nachtzug nach C',tonart:'C-Dur',
      technik:'Neo-Soul · ii–V–I und Rückleitung',bpm:72,
      ziel:'Das E auf der H-Saite verbindet Dm9 und G13. Hör das D über Cmaj9 und wie A7♭9 zurück nach Dm9 zieht.',
      tipp:'Für Dm9 greifst du D im 3. Bund und A, G, H im 5. Bund. Beim G13 bleiben die Finger auf D und H. Für A7♭9 bleibt die A-Saite leer.',
      fehler:'Kommt der zweite Griff zu spät? Er beginnt schon auf dem letzten Sechzehntel vor der Drei. Übe erst nur die Bässe auf Eins und Zwei-a.',
      extra:'Spiele sechs Schleifen bei 80 BPM. Lass den Klick nur auf zwei und vier laufen und ziehe beide zweiten Griffe um genau ein Sechzehntel vor.',
      takte:[
        {akkord:'Dm9 · G13',noten:[
          [0,'55 43 35 25',.97,3],[4,'43 35 25',.64,2],
          [7,'63 43 34 25',1,4],[12,'43 34 25',.74,2],[14,'25',.55,1]
        ]},
        {akkord:'Cmaj9 · A7♭9',noten:[
          [0,'53 42 34 23',.95,3],[4,'42 34 23',.65,2],
          [7,'50 45 36 16',1,4],[9,'25',.59,2],[12,'36 25 16',.75,3]
        ]}
      ]
    },
    {
      id:'harmonie-bossa',titel:'Bossa im Abendlicht',tonart:'A-Moll',
      technik:'Bossa · Mollkadenz',bpm:84,
      ziel:'Hör den Bass auf eins und drei. Die Akkorde antworten dazwischen. Bei der Auflösung von E7♭9 nach Am fällt das hohe F auf E.',
      tipp:'Für Hm7♭5 greifst du A und G im 2. Bund, D und H im 3. Bund. Für E7♭9 legst du den Zeigefinger im 1. Bund über G, H und e und greifst H im 3. Bund dazu.',
      fehler:'Schlägt der Daumen jede Synkope mit? Spiele erst nur die Bässe. Ergänze dann das erste Akkordpaar auf Eins-und und Zwei-und.',
      extra:'Halte bei 92 BPM acht Takte durch. Die acht Bassanschläge bleiben gleich laut, die Akkordantworten leiser.',
      takte:[
        {akkord:'Hm7♭5 · E7♭9',noten:[
          [0,'52',1,7],[2,'43 32 23',.73,2],[6,'43 32 23',.66,1],
          [8,'60',.96,7],[9,'31 23 11',.76,2],[12,'31 23 11',.69,3]
        ]},
        {akkord:'Am · Am6',noten:[
          [0,'50',1,7],[2,'32 21 10',.73,2],[6,'32 21 10',.66,1],
          [8,'50',.96,7],[9,'44 21 10',.76,2],[12,'44 21 10',.69,3]
        ]}
      ]
    }
  ];
})(globalThis);
