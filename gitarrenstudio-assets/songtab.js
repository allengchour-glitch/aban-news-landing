/* Eigene Gitarrensätze nach gemeinfreien Melodien. Je Feld ein Anschlag
   für dieselbe Hand. Der Tap lässt die Saite klingen, Kick und Slap dämpfen. */
window.SONGTAB = Object.freeze([
  {
    id:'jakobbeat', titel:'Bruder Jakob', art:'Melodie mit Kick, Tap & Slap · Volkslied',
    stil:'Groove', stufe:'Start', bpm:64, begleitung:false,
    hinweis:'Die Melodie liegt auf der H-Saite und der hohen e-Saite. Im Schlussruf erklingt das G eine Oktave höher. Mit «Nur Gitarre» hörst du das Lied ohne Schläge.',
    teile:[
      {name:'Bruder Jakob', mal:1, takte:['1K2.3T1S','1.2T3.1S'],
       tipp:'C und D liegen im ersten und dritten Bund der H-Saite. Beim E klingt die dünne Saite leer. Für den Slap lösen sich die Greiffinger und liegen locker quer über den Saiten.'},
      {name:'Schläfst du noch', mal:1, takte:['3.4T5.K.','3K4.5.TS'],
       tipp:'E, F und G liegen auf der dünnen Saite. Nach dem G im dritten Bund kommt auf vier der Handballen. Beim zweiten Mal antworten die Kuppen und der Daumen.'},
      {name:'Glocken', mal:1, takte:['56543T1.','56543.1S'],
       tipp:'Die Glocken beginnen mit vier Achteln. Der Ringfinger greift G im dritten Bund, der kleine Finger A im fünften. Zurück zum G und mit dem Zeigefinger zum F.'},
      {name:'Ding, dang, dong', mal:1, takte:['1T5.1.K.','1.5T1...'],
       tipp:'Beim Wechsel von C nach G geht es von der H-Saite auf die dünne e-Saite. Der letzte Ton ist wieder ein C. Er klingt zwei Schläge lang aus.'}
    ]
  },
  {
    id:'sternbeat', titel:'Morgen kommt der Weihnachtsmann', art:'Melodie mit Kick, Tap & Slap · Volksweise',
    stil:'Groove', stufe:'Aufbau', bpm:72, begleitung:false,
    hinweis:'Die französische Melodie ist auch als «Funkel, funkel, kleiner Stern» bekannt. Die Schlaghand wechselt zwischen Zupfen, Ballen, Kuppen und Daumen.',
    teile:[
      {name:'Erster Sprung', mal:1, takte:['1.1K5.5T','6T6.5.S.','4.4T3.3K','2.2.1.TS'],
       tipp:'Zwei C auf der H-Saite, dann zwei G auf der hohen e-Saite. Dazwischen liegt ein Kick. Während der Ballen die Decke berührt, kann die linke Hand schon zum G wechseln.'},
      {name:'Erste Antwort', mal:1, takte:['5K5.4T4.','3.3T2.S.'],
       tipp:'Nach dem F im ersten Bund ist die dünne Saite für das E frei. Beim D auf der H-Saite liegen die Finger für den folgenden Slap schon nahe an den Saiten.'},
      {name:'Zweite Antwort', mal:1, takte:['5T5K4.4T','3.3.2.KS'],
       tipp:'Dieselbe Melodie mit einer anderen Begleitung. Nach dem D auf drei liegen Kick und Slap auf vier und vier und. Vor dem Slap berührt die linke Hand die Saiten nur leicht.'},
      {name:'Wiederkehr', mal:1, takte:['1K1.5T5.','6.6T5.KS','4K4.3T3.','2.2T1...'],
       tipp:'Die Melodie vom Anfang kehrt zurück. Nach dem letzten Tap wechselt die linke Hand auf der H-Saite vom dritten zum ersten Bund. Das C bleibt bis zum Schluss stehen.'}
    ]
  },
  {
    id:'freudebeat', titel:'Ode an die Freude · Fingerstyle', art:'Melodie mit Kick, Tap & Slap · Beethoven',
    stil:'Groove', stufe:'Profi', bpm:68, steps:16, begleitung:false,
    hinweis:'Das Thema aus Beethovens neunter Sinfonie mit versetzten Schlägen auf der Gitarre. Die Zahlen über dem System markieren die Viertel. Dazwischen liegen jeweils drei Sechzehntel.',
    teile:[
      {name:'Aufstieg', mal:1, takte:['3.K.3..T4...5.S.','5...4.T.3..K2...'],
       tipp:'Der erste Tap fällt eine Sechzehntel vor das F. Bei halbem Tempo lässt sich der Weg vom Schlagbrett zur dünnen Saite gut mit zwei Fingern ausprobieren.'},
      {name:'Offener Schluss', mal:1, takte:['1.K.1...2..T3.S.','3...T.2.2...K.S.'],
       tipp:'Das letzte E bleibt über den Tap hinweg stehen. Das kurze D folgt auf zwei und, das längere auf drei. Erst auf vier bremst der Kick die Saite.'},
      {name:'Zweite Zeile', mal:1, takte:['3..T3.K.4...5.S.','5.K.4...3.T.2..T'],
       tipp:'Der erste Tap rückt vor das zweite E. Leichte Fingerkuppen lassen die Saite weiterklingen. Auf das zweite E folgt der deutlich kürzere Ballenschlag.'},
      {name:'Auflösung', mal:1, takte:['1...1.K.2.T.3.S.','2...T.1.1.......'],
       tipp:'Die letzten beiden C liegen im ersten Bund der H-Saite. Nach dem kurzen C auf zwei und folgt derselbe Ton auf drei, diesmal bis zum Taktende.'}
    ]
  }
]);
