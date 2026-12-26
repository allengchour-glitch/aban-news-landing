(function(g){
  'use strict';
  g.StudienFinger = [
    {
      id:'finger-blaue-stunde', titel:'Blaue Stunde', tonart:'E-Moll',
      technik:'Synkopierte Oberstimme', bpm:76,
      ziel:'Hör die vier Melodietöne Fis, G, Fis und E über den gleichmässigen Bassvierteln.',
      tipp:'Greif das erste Fis mit dem Ringfinger. Beim G übernimmt der kleine Finger, damit der Ringfinger das D auf der H-Saite erreicht.',
      fehler:'Wenn der Bass der Melodie folgt, spiel zuerst nur den Daumen und sing die Oberstimme dazu.',
      extra:'Spiel vier Runden bei 88 BPM. Betone in jedem Takt nur die Sechzehntel 1, 6, 11 und 14.',
      takte:[
        {akkord:'Em9', noten:[
          [0,'60',.72,3],[0,'12',1,5],[2,'30',.48,2],[3,'20',.56,3],
          [4,'42',.7,3],[5,'13',1,5],[6,'23',.58,4],[7,'30',.48,3],
          [8,'52',.72,3],[10,'12',1,3],[11,'20',.56,4],
          [12,'42',.7,3],[13,'10',1,3],[14,'30',.48,2],[15,'20',.56,1]
        ]},
        {akkord:'Cmaj9', noten:[
          [0,'53',.72,3],[0,'13',1,5],[2,'30',.48,2],[3,'20',.56,3],
          [4,'42',.7,3],[5,'10',1,5],[6,'20',.56,3],[7,'30',.48,3],
          [8,'53',.72,3],[10,'23',1,3],[11,'30',.48,2],
          [12,'42',.7,3],[13,'20',1,3],[15,'30',.48,1]
        ]}
      ]
    },
    {
      id:'finger-suedbahnhof', titel:'Südbahnhof', tonart:'F-Dur',
      technik:'Wechselbass im Chet-Stil', bpm:92,
      ziel:'Der Bass klingt kurz und trocken. Die Zweiklänge darüber dürfen über den nächsten Bassschlag hinaus singen.',
      tipp:'Dämpf die Basssaiten mit dem rechten Handballen am Steg. Beim C7 wechselt der linke Ringfinger von der A-Saite auf die tiefe E-Saite.',
      fehler:'Klingt auch die Melodie stumpf, dreh den Handballen etwas zu den dicken Saiten.',
      extra:'Spiel acht Takte bei 104 BPM. Jeder Basston endet nach einer Achtel, auch unter den langen Zweiklängen.',
      takte:[
        {akkord:'C7', noten:[
          [0,'53',.82,2],[0,'33',.7,3],[2,'21 10',.98,5],
          [4,'42',.76,2],[5,'33',.56,2],[7,'21',.9,3],
          [8,'63',.82,2],[10,'33 10',.94,4],
          [12,'42',.76,2],[13,'21',.78,3],[15,'33',.7,1]
        ]},
        {akkord:'F/C', noten:[
          [0,'53',.82,2],[0,'32 11',.96,4],[3,'21',.76,3],
          [4,'43',.76,2],[6,'21 11',.98,4],
          [8,'53',.82,2],[9,'32',.63,2],[11,'21',.92,4],
          [12,'43',.76,2],[14,'32 11',.96,2]
        ]}
      ]
    },
    {
      id:'finger-zwei-ufer', titel:'Zwei Ufer', tonart:'D-Moll',
      technik:'Gegenbewegung', bpm:72,
      ziel:'Unten steigt D über E, F und G zum A. Oben fällt F über E, D und C, bevor beide Stimmen die Richtung wechseln.',
      tipp:'Führ den Daumen im ersten Takt von der D-Saite zur G-Saite. Greif zu Beginn des zweiten Takts A und Cis mit zwei Fingern nebeneinander im 2. Bund.',
      fehler:'Verschluckt der Saitenwechsel die Basslinie, lass die leisen Zwischentöne weg und spiel nur die beiden Aussenstimmen.',
      extra:'Spiel zweimal bei 80 BPM. Heb zuerst alle acht Daumentöne hervor und danach nur die acht Melodietöne.',
      takte:[
        {akkord:'Dm → C/G', noten:[
          [0,'40',.82,4],[0,'11',1,4],[2,'32',.48,2],[3,'23',.5,1],
          [4,'42',.82,4],[5,'10',1,3],[7,'32',.48,1],
          [8,'43',.82,4],[8,'23',1,4],[10,'32',.48,2],
          [12,'30',.82,4],[13,'21',1,3]
        ]},
        {akkord:'A → A7/E', noten:[
          [0,'32',.82,4],[0,'22',1,4],
          [4,'30',.82,4],[5,'23',1,3],
          [8,'43',.82,4],[8,'11',1,4],[10,'32',.48,2],[11,'23',.5,1],
          [12,'42',.82,4],[13,'13',1,3],[15,'22',.54,1]
        ]}
      ]
    },
    {
      id:'finger-nordlicht', titel:'Nordlicht', tonart:'A-Moll',
      technik:'Halteton über Basswechseln', bpm:82,
      ziel:'Das hohe E schwebt einen ganzen Takt lang über dem Wechsel von Am nach C/G und dann von Fmaj7 nach Em7.',
      tipp:'Zupf die hohe e-Saite nur auf der Eins mit dem Ringfinger. Wölbe den linken Zeigefinger über der H-Saite, damit er das E frei lässt.',
      fehler:'Verstummt das E auf der Drei, greif den Wechsel einmal ohne Anschlag und hör auf das Ausklingen.',
      extra:'Spiel vier Durchgänge bei 90 BPM. Die hohe e-Saite erhält dabei genau acht Anschläge.',
      takte:[
        {akkord:'Am → C/G', noten:[
          [0,'50',.84,7],[0,'10',1,16],[2,'32',.67,4],[3,'21',.7,4],
          [4,'42',.74,4],[6,'32',.63,2],[7,'21',.64,7],
          [8,'63',.84,7],[9,'42',.66,5],[11,'30',.6,4],
          [12,'53',.76,4],[14,'21',.7,2],[15,'30',.6,1]
        ]},
        {akkord:'Fmaj7 → Em7', noten:[
          [0,'43',.84,7],[0,'10',1,16],[2,'32',.65,3],[3,'21',.7,4],
          [4,'53',.74,4],[5,'32',.6,3],[7,'21',.64,1],
          [8,'60',.84,8],[9,'30',.65,6],[11,'20',.6,3],
          [12,'42',.76,4],[14,'23',.7,2],[15,'30',.6,1]
        ]}
      ]
    },
    {
      id:'finger-glasperlen', titel:'Glasperlen', tonart:'E-Moll',
      technik:'Campanella in der VII. Lage', bpm:86,
      ziel:'Das offene E klingt in das Fis auf der H-Saite hinein. Hör, wie sich die Nachbartöne kurz überlagern.',
      tipp:'Greif D auf der G-Saite mit dem Zeigefinger und Fis auf der H-Saite mit dem Mittelfinger im 7. Bund. Der Ringfinger spielt G im 8. Bund.',
      fehler:'Klingt das E abgehackt, zupf die H-Saite frei in die Hand. Lass die hohe e-Saite dabei unberührt.',
      extra:'Spiel sechs Durchgänge bei 96 BPM. Halte den Zeigefinger auf der G-Saite und lass jedes hohe E bis zum nächsten Anschlag nachklingen.',
      takte:[
        {akkord:'Em9', noten:[
          [0,'60',.76],[0,'20',.88],[2,'37',.81],[3,'10',.91],
          [4,'27',.88],[6,'28',.96],[7,'10',.84],
          [8,'40',.7],[8,'37',.9],[10,'20',.84],[11,'37',.78],
          [12,'10',.93],[14,'27',.85],[15,'28',.9]
        ]},
        {akkord:'Dadd9', noten:[
          [0,'40',.78],[0,'27',.94],[2,'10',.86],[3,'37',.8],
          [4,'50',.68,4],[5,'10',.92],[6,'27',.84],[7,'37',.78],
          [8,'40',.78],[8,'10',.94],[10,'27',.86],[11,'37',.76],
          [12,'50',.68,4],[13,'10',.9],[15,'27',.82]
        ]}
      ]
    },
    {
      id:'finger-schattentanz', titel:'Schattentanz', tonart:'A-Moll',
      technik:'3 + 3 + 2 gegen Viertel', bpm:84,
      ziel:'Die Melodie setzt pro halbem Takt drei Akzente. Der Daumen hält darunter die vier geraden Viertel.',
      tipp:'Zähl die Sechzehntel in zwei Gruppen von je acht. Beton die Plätze 1, 4 und 7 mit Mittel- oder Ringfinger, während der Daumen auf 1 und 5 spielt.',
      fehler:'Rutscht der zweite Basston auf Platz 4, übe den Melodieton und den folgenden Daumenschlag als zwei getrennte Bewegungen.',
      extra:'Spiel bei 100 BPM vier Runden mit Metronom nur auf zwei und vier. Beide Klicks treffen jeweils den Daumen.',
      takte:[
        {akkord:'Am7', noten:[
          [0,'50',.75,3],[0,'21',1,3],[2,'32',.45,1],[3,'10',1,3],
          [4,'42',.75,3],[5,'32',.45,1],[6,'13',1,2],
          [8,'50',.75,3],[8,'10',1,3],[10,'32',.45,1],[11,'21',1,3],
          [12,'42',.75,3],[13,'32',.45,1],[14,'20',1,2],[15,'32',.45,1]
        ]},
        {akkord:'E7', noten:[
          [0,'60',.75,3],[0,'20',1,3],[2,'31',.45,1],[3,'23',1,3],
          [4,'40',.75,3],[5,'31',.45,1],[6,'10',1,2],
          [8,'60',.75,3],[8,'23',1,3],[10,'31',.45,1],[11,'20',1,3],
          [12,'40',.75,3],[13,'31',.45,1],[14,'10',1,2]
        ]}
      ]
    }
  ];
})(globalThis);
