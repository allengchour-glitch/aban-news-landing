/* Eigene Sätze von vier gemeinfreien Melodien und 16 Eigenkompositionen.
   Die Ziffern sind Toncodes H C D E F G A. Jede Zeichenfolge ist ein 4/4-Takt. */
window.SPIELBUCH = Object.freeze([
  {id:'entchen', titel:'Alle meine Entchen', art:'Volkslied · C-Dur', stil:'Melodie', stufe:'Start', bpm:92, begleitung:false,
   hinweis:'Spiel C und D auf der H-Saite. Für das E wechselst du auf die leere hohe E-Saite. Zupf jedes der vier A neu an.',
   teile:[
    {name:'Aufwärts', mal:1, takte:['1.2.3.4.', '5...5...']},
    {name:'Echo', mal:2, takte:['6.6.6.6.', '5.......']},
    {name:'Abwärts', mal:1, takte:['4.4.4.4.', '3...3...', '2.2.2.2.', '1.......']}]},

  {id:'haenschen', titel:'Hänschen klein', art:'Volkslied · C-Dur', stil:'Melodie', stufe:'Start', bpm:96, begleitung:false,
   hinweis:'Zupf die beiden E gleich laut, auch wenn das zweite länger klingt. Versuch, die Luft zwischen den Zeilen mitzuzählen.',
   teile:[
    {name:'Hänschen klein', mal:1, takte:['5.3.3...', '4.2.2...', '1.2.3.4.', '5.5.5...']},
    {name:'Stock und Hut', mal:1, takte:['5.3.3...', '4.2.2...', '1.3.5.5.', '1.......']},
    {name:'Mutter weinet', mal:1, takte:['2.2.2.2.', '2.3.4...', '3.3.3.3.', '3.4.5...']},
    {name:'Heimweg', mal:1, takte:['5.3.3...', '4.2.2...', '1.3.5.5.', '1.......']}]},

  {id:'funkel', titel:'Funkel, funkel, kleiner Stern', art:'Französische Volksweise', stil:'Melodie', stufe:'Start', bpm:108, begleitung:false,
   hinweis:'Diese Melodie kennst du vielleicht auch als «Morgen kommt der Weihnachtsmann». Zähle beim letzten Ton jeder Zeile zwei Schläge.',
   teile:[
    {name:'Der erste Sprung', mal:1, takte:['1.1.5.5.', '6.6.5...', '4.4.3.3.', '2.2.1...']},
    {name:'Zwei Antworten', mal:2, takte:['5.5.4.4.', '3.3.2...']},
    {name:'Zurück zum Anfang', mal:1, takte:['1.1.5.5.', '6.6.5...', '4.4.3.3.', '2.2.1...']}]},

  {id:'glocken', titel:'Jingle Bells', art:'J. L. Pierpont · Refrain', stil:'Melodie', stufe:'Aufbau', bpm:116, begleitung:false,
   hinweis:'Nimm für die wiederholten Töne abwechselnd Zeige- und Mittelfinger. Vergleiche die zwei Schlüsse. Nur der zweite landet auf C.',
   teile:[
    {name:'Glockenruf', mal:1, takte:['3.3.3...', '3.3.3...', '3.5.1.2.', '3.......']},
    {name:'Erste Antwort', mal:1, takte:['4.4.4.4.', '4.3.3.33', '3.2.2.3.', '2...5...']},
    {name:'Wiederkehr', mal:1, takte:['3.3.3...', '3.3.3...', '3.5.1.2.', '3.......']},
    {name:'Zweite Antwort', mal:1, takte:['4.4.4.4.', '4.3.3.33', '5.5.4.2.', '1.......']}]},

  {id:'limone', titel:'Limone', art:'Tarantella im Viererpuls', stil:'Melodie', stufe:'Aufbau', bpm:80, steps:12, begleitung:false,
   hinweis:'Jedes Viertel hat drei Plätze. Sing «da-da-da, lang» und zupf die Antwort auf der dünnsten Saite leichter als den Ruf.',
   teile:[
    {name:'Platz am Brunnen', mal:2, takte:['1356..5353..', '4245..3212..', '1356..5353..', '4320121.....']},
    {name:'Drehung', mal:1, takte:['6536..5356..', '5425..4245..', '4314..3213..', '2102..5.....']},
    {name:'Heimweg', mal:1, takte:['1356..5353..', '4245..3212..', '1356534212..', '1..5..1.....']}]},

  {id:'dreimal', titel:'Drei Schritte, ein Klatscher', art:'Drumming · 3 Kicks, 1 Snare', stil:'Groove', stufe:'Start', bpm:68, begleitung:true,
   hinweis:'Eins, zwei, drei mit dem Handballen. Auf vier tippen zwei Finger die Snare. Lass die drei Kicks auch bei den leisen Zwischentönen gleichmässig.',
   teile:[
    {name:'Drei und eins', mal:4, takte:['K.K.K.N.']},
    {name:'Leise Antwort', mal:2, takte:['K.K.K.Ng', 'K.KgK.N.']},
    {name:'Vor der Vier', mal:1, takte:['K.K.KgN.', 'K.KgKgN.', 'KgK.KgN.', 'K.K.K.N.']},
    {name:'Schlussrunde', mal:1, takte:['K.K.K.Ng', 'KgK.K.N.', 'K.K.KgN.', 'K.K.K.N.']}]},

  {id:'garage', titel:'Garagentor', art:'Rock · Snare auf zwei und vier', stil:'Groove', stufe:'Start', bpm:84, begleitung:true,
   hinweis:'Spiel nur die Snare auf zwei und vier mit. Füge dann den Kick auf eins und drei hinzu. Der zweite Kick im Refrain kommt kurz vor der Drei.',
   teile:[
    {name:'Backbeat', mal:2, takte:['K.N.K.N.', 'K.N.K.NT']},
    {name:'Refrain', mal:2, takte:['K.NKK.N.', 'K.N.KKNT', 'K.NKK.NT', 'K.N.TTN.']},
    {name:'Trommelwirbel', mal:1, takte:['K.N.K.N.', 'K.N.TTNT', 'K.NKK.N.', 'K...N...']}]},

  {id:'holzsaiten', titel:'Holz und Saiten', art:'Hip-Hop · Slap und Snap', stil:'Groove', stufe:'Aufbau', bpm:74, begleitung:true,
   hinweis:'Dämpfe die tiefe E-Saite locker. Beim Slap fällt der Daumen auf die Saite. Beim Snap ziehst du sie mit dem Zeigefinger ein kleines Stück nach aussen.',
   teile:[
    {name:'Daumen', mal:2, takte:['K.S.K.S.', 'K.SgK.S.']},
    {name:'Zeigefinger', mal:2, takte:['K.X.K.X.', 'K.X.KgX.']},
    {name:'Frage und Antwort', mal:2, takte:['K.S.K.X.', 'K.SgK.Xg', 'K.X.K.S.', 'K.X.TgN.']},
    {name:'Ohne Ballen', mal:1, takte:['S.g.X.g.', 'S.g.X.T.', 'S.X.S.X.', 'K...N...']}]},

  {id:'pflaesterli', titel:'Kopfsteinpflaster', art:'Shuffle · leise Taps', stil:'Groove', stufe:'Aufbau', bpm:86, steps:12, begleitung:true,
   hinweis:'Sprich «eins te le». Der leise Tap auf «le» fällt dicht vor die Zwei. Lass die Snare wie einen deutlichen Schritt aus dem Muster herausragen.',
   teile:[
    {name:'Federnde Achtel', mal:2, takte:['K.gN..K.gN..', 'K.gN.gK.gN..']},
    {name:'Doppelkick', mal:2, takte:['K.gN.KK.gN..', 'K.gN..K.KN.g', 'K.gN.KK.gN.T', 'K..N..TgTN..']},
    {name:'Treppenabsatz', mal:1, takte:['K..N.gT.gN.g', 'K.gN..K..TgT', 'K.gN.KK.gN.g', 'K..N..K.....']}]},

  {id:'achtkanten', titel:'Acht Kanten', art:'Funk · 3 + 3 + 2', stil:'Groove', stufe:'Profi', bpm:98, steps:16, begleitung:true,
   hinweis:'Der Ballen markiert drei, drei, zwei Achtel. Zähl die Achtel mit und lande auf der Eins, dem «und» nach zwei und auf der Vier. Setz erst dann die leisen Taps dazwischen.',
   teile:[
    {name:'Drei Schwerpunkte', mal:1, takte:[
      'K.....K.....K...', 'K..g..K..g..K...', 'K..g..K..g..K.g.', 'K.g.T.K.g.T.K.N.']},
    {name:'Synkopen', mal:2, takte:[
      'K..gN.K..gS.K.g.', 'K.T.N.K.g.X.K.N.', 'K.g.N.K..gS.K..g', 'K.TgN.K.T.g.K.N.']},
    {name:'Zwei Stimmen', mal:1, takte:[
      'K.X.g.K.S.g.K.T.', 'K.g.X.K.g.S.K.Tg', 'K..gN.K..gX.K..g', 'K.T.N.K.T.N.K.gg']},
    {name:'Ausklang', mal:1, takte:[
      'K.g.N.K..gS.K.Tg', 'K..gN.K..gX.K.N.', 'K..g..K..g..K.g.', 'K.....K.....K...']}]},

  {id:'ufer', titel:'Am Ufer', art:'Ballade · Em und Am', stil:'Akkorde', stufe:'Start', bpm:64, begleitung:true,
   hinweis:'Für Am rücken Mittel- und Ringfinger zusammen je eine Saite in Richtung der dünnen Saiten. Setz den Zeigefinger auf die H-Saite im ersten Bund.',
   teile:[
    {name:'Lange Bögen', mal:1, takte:['E.......', 'A.......', 'E.......', 'A.......']},
    {name:'Wellen', mal:2, takte:['E...E...', 'A...A...', 'A...A.A.', 'E...E...']},
    {name:'Abendlicht', mal:1, takte:['A...A...', 'E...E...', 'A...A.A.', 'E.......']}]},

  {id:'insel', titel:'Inselbus', art:'Reggae · Zwischenzeiten', stil:'Akkorde', stufe:'Aufbau', bpm:72, begleitung:true,
   hinweis:'Tippe die Zahlen mit dem Fuss. Die Akkorde im Refrain kommen auf jedes «und». Berühre die Saiten danach leicht mit der Schlaghand, damit der Klang kurz bleibt.',
   teile:[
    {name:'Abfahrt', mal:1, takte:['E..E...E', 'A..A...A', 'D..D...D', 'E..E...E']},
    {name:'Refrain', mal:2, takte:['.E.E.E.E', '.A.A.A.A', '.D.D.D.D', '.E.E.E.E']},
    {name:'Haltestelle', mal:1, takte:['K..A.K.A', 'K..D.K.D', 'K..E.K.E', 'K...T.N.']},
    {name:'Letzte Runde', mal:1, takte:['.E.E.E.E', '.A.A.A.A', '.D.D.D.D', 'E.......']}]},

  {id:'weidenweg', titel:'Weidenweg', art:'Folk · drei Griffe', stil:'Akkorde', stufe:'Start', bpm:76, begleitung:true,
   hinweis:'Schlag in der Strophe auf eins, drei und vier an. Beim D beginnst du auf der vierten Saite. Übe den Wechsel von D nach Em zuerst ohne Begleitung.',
   teile:[
    {name:'Strophe', mal:2, takte:['E...E.E.', 'A...A.A.', 'D...D.D.', 'E...E...']},
    {name:'Refrain', mal:1, takte:['A...A.A.', 'D...D.D.', 'E...E.E.', 'E.......']},
    {name:'Heimkehr', mal:1, takte:['A...A...', 'D...D...', 'E...E.E.', 'E.......']}]},

  {id:'rauch', titel:'Rauch über der Stadt', art:'Soul · Akkord und Antwort', stil:'Akkorde', stufe:'Aufbau', bpm:82, begleitung:true,
   hinweis:'Lass beim Em die hohen Saiten leer klingen. Zupf für die Antwort H und E. Beim Am greift der Zeigefinger das C auf der H-Saite im ersten Bund.',
   teile:[
    {name:'Gespräch', mal:2, takte:['E...0.3.', 'A...1.3.', 'D...2.5.', 'E...3.0.']},
    {name:'Echo', mal:1, takte:['A.13A.3.', 'E.03E.0.', 'A.13A.3.', 'D.25D.2.']},
    {name:'Zurück', mal:1, takte:['E...0.3.', 'A.13A.3.', 'D.25D.2.', 'E.......']}]},

  {id:'tintenblau', titel:'Tintenblau', art:'Akustikpop · perkussives Picking', stil:'Akkorde', stufe:'Profi', bpm:96, steps:16, begleitung:true,
   hinweis:'Übe mit «Nur Gitarre» und «Nur Percussion» getrennt. Beim Zusammenfügen geben dir die Kicks auf eins und die kurzen Läufe nach der Snare Orientierung.',
   teile:[
    {name:'Auftakt', mal:1, takte:[
      'K.E...0.N...3.2.', 'K.A...1.N...3.1.', 'K.D...2.N...5.2.', 'K.E...0.N...E...']},
    {name:'Strophe', mal:2, takte:[
      'K.E.0..gN.320.3.', 'K.A.1..gN.531.3.', 'K.D.2..gN.652.5.', 'K.E.0..gN.320.T.']},
    {name:'Brücke', mal:1, takte:[
      'A..g1.3.K.A.N.31', 'D..g2.5.K.D.N.52', 'E..g0.3.K.E.N.30', 'E...T.g.K...N...']},
    {name:'Refrain', mal:1, takte:[
      'K.A.1.3.N.531.A.', 'K.D.2.5.N.652.D.', 'K.E.0.3.N.532.0.', 'K.E...0.N...E...']}]},

  {id:'bahnsteig', titel:'Bahnsteig sieben', art:'Pop · fünf Töne', stil:'Solo', stufe:'Start', bpm:80, begleitung:false,
   hinweis:'Hier reichen C, D, E, G und A. Greife zuerst nur die Töne auf der H-Saite. Wechsle dann auf die leere hohe E-Saite und rücke für G und A Richtung Korpus.',
   teile:[
    {name:'Ruf', mal:2, takte:['1.2.3...', '5...3.2.', '1.2.3.5.', '6...5...']},
    {name:'Antwort', mal:1, takte:['6.5.3.5.', '3...2...', '1.3.5.3.', '2.......']},
    {name:'Abfahrt', mal:1, takte:['1.2.3...', '5...3.2.', '1.3.5.2.', '1.......']}]},

  {id:'hinterhof', titel:'Hinterhof', art:'Swing · Triolen', stil:'Solo', stufe:'Aufbau', bpm:88, steps:12, begleitung:false,
   hinweis:'Beim Swing-Paar bekommt die erste Note zwei Drittel des Schlags, die zweite das letzte Drittel. Vergleich im Mittelteil dieses Paar mit drei gleich langen Tönen.',
   teile:[
    {name:'Lang und kurz', mal:2, takte:[
      '1.23.53..1.2', '3.54.32.....', '0.12.42..0.2', '1.32.31.....']},
    {name:'Dreierläufe', mal:1, takte:[
      '1235..3256..', '6543..2345..', '5432..0124..', '3.21.02.....']},
    {name:'Wieder am Tor', mal:1, takte:[
      '1.23.53..1.2', '3.54.32.....', '0.12.4543210', '1..3..1.....']}]},

  {id:'feuerfalter', titel:'Feuerfalter', art:'Flamenco-Farbe · E und F', stil:'Solo', stufe:'Aufbau', bpm:76, steps:16, begleitung:false,
   hinweis:'Halte den Zeigefinger über dem ersten Bund der hohen E-Saite. Heb ihn für den Wechsel von F nach E nur so weit, dass die leere Saite klar klingt.',
   teile:[
    {name:'Halbton', mal:2, takte:[
      '3...434.3...2...', '3.4.5...4.3.2.3.', '4...543.2...1...', '2.3.4...3.......']},
    {name:'Spiegel', mal:1, takte:[
      '565.4...343.2...', '454.3...232.1...', '012.3...454.3...', '2...1.0.2.......']},
    {name:'Rückflug', mal:1, takte:[
      '3...434.3...2...', '3.4.565.4.3.2.3.', '4...543.2.1.2.4.', '3...............']}]},

  {id:'prisma', titel:'Prisma', art:'Fusion · versetzte Akzente', stil:'Solo', stufe:'Profi', bpm:104, steps:16, begleitung:false,
   hinweis:'Gruppiere die ersten acht Töne in drei, drei und zwei. Betone nur den Beginn jeder Gruppe und halte die Sechzehntel im Innern gleich lang.',
   teile:[
    {name:'Drei Farben', mal:2, takte:[
      '135135653...2.3.', '246246543...1.2.', '024024532...0.2.', '135653213.......']},
    {name:'Verschiebung', mal:1, takte:[
      '..13513565..3.2.', '..24624654..3.1.', '..02402453..2.0.', '..135653213.....']},
    {name:'Gegenlauf', mal:1, takte:[
      '653653235.3.2.1.', '542542124.2.1.0.', '431431023.2.1.0.', '2356532.0.......']},
    {name:'Weisses Licht', mal:1, takte:[
      '135135653...2.3.', '246246543...1.2.', '024024532.3.2.0.', '1...............']}]},

  {id:'segelflug', titel:'Segelflug', art:'Instrumentalrock · schnelle Läufe', stil:'Solo', stufe:'Profi', bpm:112, steps:16, begleitung:false,
   hinweis:'Spiel zuerst bei halbem Tempo. Nutze die leere E-Saite für die Vorbereitung des nächsten Griffs. Erst nach drei sauberen Durchgängen um vier BPM steigern.',
   teile:[
    {name:'Anlauf', mal:1, takte:[
      '0.2.3.5.3.2.0...', '1.3.4.6.4.3.1...', '2.4.5.6.5.4.2...', '3.2.0.2.3.......']},
    {name:'Aufwind', mal:2, takte:[
      '0235235323536532', '1346346434645431', '2456456545654321', '023532035...3...']},
    {name:'Gleiten', mal:1, takte:[
      '6...565.3...235.', '5...454.2...124.', '4...343.1...013.', '2.1.0.1.2.......']},
    {name:'Sturzflug', mal:1, takte:[
      '6543543243213210', '1234234534565.3.', '6543532432132102', '3...5...6.......']},
    {name:'Landung', mal:1, takte:[
      '0235235323536532', '1346346434645431', '245654323.2.0.2.', '3...............']}]}
]);
