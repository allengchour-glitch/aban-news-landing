/* Vier Eigenkompositionen im 4/4-Takt. Je Zeichen ein Triolendrittel
   oder ein Sechzehntel. Ein Punkt lässt den letzten Anschlag ausklingen.
   Die Greifpositionen und Akkorde folgen SAITE und Sound.tab. */
window.PROFISTUECKE = Object.freeze([
  {id:'nachtfahrt', titel:'Nachtfahrt', art:'Percussive Groove', bpm:104, steps:16, profi:true, begleitung:false,
   hinweis:'Drei Kicks, eine Snare. Halte diesen Puls mit dem Fuss, auch wenn der dritte Kick auf die Zwischenzeiten wandert.',
   teile:[
    {name:'Motor', mal:1, tipp:'Lass den Ballen auf eins, zwei und drei direkt zurückfedern. Auf vier übernehmen die Finger die Snare.',
     takte:[
      'K...K...K...N...', 'K.g.K...K.g.N...',
      'K..gK.g.K...N.g.', 'K...K..gK.T.N...']},
    {name:'Lichter', mal:1, tipp:'Schlag den Akkord zwischen zwei Kicks kurz abwärts an. Greif den Wechsel schon während der Snare.',
     takte:[
      'K.E.K...K.E.N...', 'K.E.K..gK.0.N.2.',
      'K.A.K...K.A.N.g.', 'K.A.K.1.K.3.N...',
      'K.D.K..gK.D.N...', 'K.D.K.2.K.3.N.2.',
      'K.E.K...K.5.N.3.', 'K.0.K..gK.T.N...']},
    {name:'Gegenverkehr', mal:1, tipp:'Zähl die Drei mit dem Fuss. Am Anfang tippt dort nur die Fingerkuppe. Der Ballen kommt auf drei und.',
     takte:[
      'K.E.K..gg.K.N.E.', 'K.0.K.23..K.N.g.',
      'K.A.K..gg.K.N.A.', 'K.1.K.32.gK.N...',
      'K.D.K.2.g.K.N.D.', 'K.3.K.5...K.N.2.',
      'K.E.K..gg.K.N.3.', 'K.20K....K..N...']},
    {name:'Tunnel', mal:1, tipp:'Dämpfe die dicke Saite locker mit links. Für den Slap fällt der Daumen, für den Snap zieht der Zeigefinger kurz nach aussen.',
     takte:[
      'K...S..gK.X.N...', 'K.g.S.X.K..gN.g.',
      'K..gS....gK.N.X.', 'K.X.S..gK.T.N...',
      'K..T..S.K..T..X.', 'K..T..S.K.X.N...',
      'K.g.S.X...K.N.g.', 'K.......T.T.N...']},
    {name:'Überholspur', mal:1, tipp:'Spiel die kurzen Tonpaare erst allein mit Zeige- und Mittelfinger im Wechsel. Setz dann die Kicks wieder ein.',
     takte:[
      'K.E.K.02K.3.N.5.', 'K.32K..g..K.N.E.',
      'K.A.K.13K.5.N.3.', 'K.21K..g.gK.N.A.',
      'K.D.K.23K.5.N.6.', 'K.53K.2...K.N.D.',
      'K.E.K.02K.35N.3.', 'K.20K..gK.T.N...']},
    {name:'Ankunft', mal:1, tipp:'Nimm die Füllschläge nach und nach heraus. Lass das letzte Em über den ganzen Takt stehen.',
     takte:[
      'K.E.K.0.K.3.N...', 'K.E.K...K...N.g.',
      'K...K...K...N...', 'E...............']}]},

  {id:'kupferregen', titel:'Kupferregen', art:'Triolen-Shuffle', bpm:90, steps:12, profi:true, begleitung:false,
   hinweis:'Sprich «eins te le» für jedes Viertel. Die späten Töne auf «le» und die kurzen Dreierläufe lassen den Shuffle federn.',
   teile:[
    {name:'Tropfen', mal:1, tipp:'Spiel den Kick auf eins und den leisen Tap auf «le». Lass das mittlere Drittel frei.',
     takte:[
      'K.gN..K.gN..', 'K.gN.gK.gN..',
      'K.1N.3K.1N..', 'K.0N.2K..012']},
    {name:'Riff', mal:1, tipp:'Lass den Am-Griff bis zum ersten C stehen. Zupf dafür die H-Saite im ersten Bund.',
     takte:[
      'A.13.53..N.1', 'K.3N.1K.0123',
      'A.13.56.53..', 'K.gN.3K..321',
      'E.02.35..N.3', 'K.2N.3K.2010',
      'A.13.43.10..', 'K.1N.0K.gN..']},
    {name:'Antwort', mal:1, tipp:'Gib der offenen hohen E-Saite auf der Eins Platz. Spiel die drei Töne auf zwei gleich lang.',
     takte:[
      '3..3456.53..', '1..1234.31..',
      '0..0235.32.0', 'A....13.1N..',
      '3..5435.65.3', '4..4321.31..',
      '0.23.53.20..', 'K..T.gN..012']},
    {name:'Regenwand', mal:1, tipp:'Spiel die Dreiergruppe rechts abwechselnd mit Zeige- und Mittelfinger. Der nächste Kick bleibt auf drei.',
     takte:[
      'A.1345K.3N.1', 'K.3321K.0N..',
      'A.1356K.5N.3', 'K.4321K.gN.1',
      'E.0235K.3N.2', 'K.5532K.0123',
      'A.1343K.1N.0', 'K.1N.gK.gN..']},
    {name:'Nachklang', mal:1, tipp:'Lass die Lücken vor der letzten Antwort offen. Streich über Am ab der fünften Saite und lass ihn klingen.',
     takte:[
      'K.1N.3K.1N..', 'K.0N.2K..012',
      '3.54.31.0N..', 'A...........']}]},

  {id:'funkenflug', titel:'Funkenflug', art:'Solo auf zwei Saiten', bpm:120, steps:16, profi:true, begleitung:false,
   hinweis:'Spiele mit Wechselschlag auf H und hohem E. Die schnelle Linie wächst aus vier Tönen. Betone den ersten Ton jeder Gruppe.',
   teile:[
    {name:'Zündfunke', mal:1, tipp:'Spiel auf der H-Saite leer, dann Bund eins und drei. Wechsel für das vierte Sechzehntel auf die leere hohe E-Saite.',
     takte:[
      '01235...3.2.1...', '01234...3.1.0...',
      '01235.3.2.0.1.2.', '3.....2.1.0.....']},
    {name:'Kaskade', mal:1, tipp:'Bleib mit dem Plektrum dicht an den Saiten. Spiel die ersten vier Töne ab, auf, ab, auf und lande auf zwei mit Abschlag.',
     takte:[
      '12345.3.1.3.5...', '34565.3.4.3.2...',
      '01235.3.2.3.2.0.', '1.353.210.....0.',
      '12345.3.1.3.5.6.', '5.434.323.2.1...',
      '0.235.320.2.3.2.', '1.....0.1.2.3...']},
    {name:'Gegenstimme', mal:1, tipp:'Spiel die offene hohe E-Saite als leise Antwort. Die Melodietöne davor sollen lauter sein.',
     takte:[
      '5..3..2.1..3..2.', '4..3..1.0.1.2.3.',
      '6..3..5.4..3..2.', '1..3..0.2...3...',
      '5..3..2.1..3..5.', '6..3..5.4.3.2.1.',
      '0..3..2.5..3..2.', '0.....1.2.3.4.5.']},
    {name:'Wirbel', mal:1, tipp:'Übe zuerst nur vier Sechzehntel und den Zielton. Verbinde zwei Gruppen erst, wenn der Zielton pünktlich sitzt.',
     takte:[
      '654354323.1.3...', '432132101.2.3...',
      '012323532.0.2.3.', '123434565.......',
      '654345432.1.0.1.', '234312321.0.1.2.',
      '3532023565323.2.', '101232101.....0.']},
    {name:'Höhenflug', mal:1, tipp:'Greif den fünften Bund mit dem kleinen Finger und den dritten mit dem Mittelfinger. Beim leeren E kannst du die Hand zurücksetzen.',
     takte:[
      '12345...3.5.6...', '34565.3.4.3.2...',
      '012353532.3.2.0.', '1.356.534.....3.',
      '123454321.3.5.6.', '5.434.3232101...',
      '0.235.3202356.5.', '3.....2.1.0.....']},
    {name:'Landung', mal:1, tipp:'Nimm den letzten Lauf in einem Zug. Halte das C im ersten Bund der H-Saite bis zum Ende gedrückt.',
     takte:[
      '01235...3.2.1...', '01234...3.1.0...',
      '0123456543210...', '1...............']}]},

  {id:'lichtermeer', titel:'Lichtermeer', art:'Akkordmelodie', bpm:76, steps:16, profi:true, begleitung:false,
   hinweis:'Lass die Oberstimme über Em, Am und D singen. Die Eins bleibt ruhig, während sich die Melodie in Dreiergruppen über den Puls schiebt.',
   teile:[
    {name:'Horizont', mal:1, tipp:'Streich Em ab der D-Saite. Zupf das H und das hohe E einzeln mit Zeige- und Mittelfinger.',
     takte:[
      'E.....0.3..5..3.', 'A.....1.3..2..1.',
      'D.....2.6..5..2.', 'E.......0.2.3...']},
    {name:'Wellen', mal:1, tipp:'Zähle die ersten acht Felder als drei, drei, zwei. Der nächste Anschlag landet wieder genau auf der Drei.',
     takte:[
      'E..0..3.5..3..2.', 'A..1..3.5.....3.',
      'D..2..5.6..5..3.', 'E..0..2.3.......',
      'E..3..5.6..5..3.', 'A..1..3.5..3..1.',
      'D..2..3.5..2..0.', 'E.....0.2.3.5...']},
    {name:'Spiegelung', mal:1, tipp:'Spiel die hohen Töne mit etwas mehr Gewicht. Lass beim Wechsel von Bund fünf zu drei den Druck gleich wieder nach.',
     takte:[
      '6...5..3..1.3...', 'A.....3.1.0.1.3.',
      '5...3..2..0.2...', 'E.....0.2.3.5.3.',
      '6...5..3..2.5..6', 'D.....2.3.5.3.2.',
      'A..1..3.5..3..1.', '0.....2.3.....0.']},
    {name:'Brandung', mal:1, tipp:'Nimm den Akkord nach der Zwei vorweg. Zähl die Drei im Kopf weiter, auch wenn die Hand gerade wartet.',
     takte:[
      '3..5..E...0.2.3.', '5..3..A...1.3.5.',
      '6..5..D...2.5.6.', '5..3..E...0.2.3.',
      'E..3..5.6.535.3.', 'A..1..3.5.321.3.',
      'D..2..5.6.532.0.', 'E.......0.2.3...']},
    {name:'Heimweg', mal:1, tipp:'Spiel die letzte Melodie leiser. Lass nach dem letzten Em die Hand ruhig und hör dem Ausklang zu.',
     takte:[
      'E.....0.3..5..3.', 'A.....1.3..2..1.',
      'D.....2.6..5..2.', 'E...............']}]}
]);
