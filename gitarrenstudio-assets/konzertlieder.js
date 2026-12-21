/* Eigene Duette. Die Harmonie und die Melodie darunter gehören immer
   zum selben Takt. Nur die zweite Stimme braucht die ausgeschriebene Folge. */
window.KONZERT = (() => {
  'use strict';

  function duett(stueck, stil, abschnitte) {
    const folge = [];
    const teile = abschnitte.map(({name, mal, tipp, saetze}) => {
      const takte = saetze.map(([, melodie]) => melodie);
      for (let runde = 0; runde < mal; runde++) {
        for (const [akkord] of saetze) folge.push(akkord);
      }
      return {name, mal, tipp, takte};
    });
    return {...stueck, begleitung:true, teile, konzert:{stil, folge}};
  }

  const blau = duett({
    id:'blauestunde', titel:'Blaue Stunde', art:'Fingerstyle-Ballade · Gitarrenduett',
    stil:'Melodie', stufe:'Start', steps:8, bpm:72,
    hinweis:'Die zweite Gitarre spielt die gebrochenen Akkorde. Du zupfst die Melodie abwechselnd mit Zeige- und Mittelfinger auf den beiden dünnsten Saiten.'
  }, 'ballade', [
    {name:'Abendlicht', mal:2, saetze:[
      ['C',  '3..53.1.'],
      ['G',  '2...0...'],
      ['Am', '1..23.5.'],
      ['F',  '4...3.1.']
    ], tipp:'Lass das erste E auf der leeren Saite stehen. Das kurze G im dritten Bund fällt genau zwischen die zweite und die dritte Zählzeit.'},
    {name:'Die Antwort', mal:1, saetze:[
      ['Dm', '2..34.2.'],
      ['Am', '3...1...'],
      ['F',  '4.3.1.4.'],
      ['G',  '5...2...']
    ], tipp:'Die Antwort beginnt einen Ton tiefer. Greife das D im dritten Bund der H-Saite und wechsle für E auf die leere hohe e-Saite.'},
    {name:'Über den Dächern', mal:1, saetze:[
      ['C',  '5..35.6.'],
      ['G',  '5...2.0.'],
      ['Am', '1..35.6.'],
      ['Em', '5...3...'],
      ['F',  '4..56.4.'],
      ['C',  '3...1.3.'],
      ['Dm', '4.3.2.1.'],
      ['G',  '0...2...']
    ], tipp:'Rücke für den hohen Bogen mit der ganzen Hand kurz nach vorn. Das G liegt im dritten und das A im fünften Bund der hohen e-Saite.'},
    {name:'Letztes Licht', mal:1, saetze:[
      ['C', '3..53.1.'],
      ['F', '4...3.1.'],
      ['G', '2..10.2.'],
      ['C', '1.......']
    ], tipp:'Der erste Takt kehrt zurück. Spiele die letzten vier Töne vor dem Schluss auf der H-Saite und lass das C einen ganzen Takt ausklingen.'}
  ]);

  const salz = duett({
    id:'salzluft', titel:'Salzluft', art:'Latin-Pop · Gitarrenduett',
    stil:'Groove', stufe:'Aufbau', steps:8, bpm:96,
    hinweis:'Die Melodie schaukelt in Gruppen von drei, drei und zwei Achteln. Lass die Töne über die leichten Taps hinweg klingen. Beim Kick dämpfst du die Saiten mit dem Handballen.'
  }, 'latin', [
    {name:'Drei, drei, zwei', mal:2, saetze:[
      ['Am', '3.T6..5.'],
      ['Dm', '4..2T.4.'],
      ['E',  '3.T0..2.'],
      ['Am', '1..3.K.2']
    ], tipp:'Zähle „eins zwei drei, eins zwei drei, eins zwei“. Spiele das E, das A und das G jeweils am Gruppenanfang. Der erste Tap fällt direkt vor das A.'},
    {name:'Am Kai', mal:1, saetze:[
      ['F',  '1..4T.6.'],
      ['G',  '5.T2..0.'],
      ['C',  '1..3.5T3'],
      ['Am', '6..5K.3.'],
      ['Dm', '4.T6..4.'],
      ['Am', '3..1T.3.'],
      ['B7', '6..0K.6.'],
      ['E',  '3..2T.0.']
    ], tipp:'Bei den beiden kurzen E im dritten Takt bleibt die hohe Saite leer. Spiele den Tap dazwischen leicht mit dem Ringfinger der Schlaghand.'},
    {name:'Rückfahrt', mal:1, saetze:[
      ['Am', '3.T6..5.'],
      ['Dm', '4..2T.4.'],
      ['E',  '3.T0..2.'],
      ['Am', '1..3.K.5']
    ], tipp:'Diesmal führt der Auftakt nach dem Kick nach oben. Bereite das G mit dem Zeigefinger im dritten Bund vor.'},
    {name:'Anlegen', mal:1, saetze:[
      ['F',  '6..4T.1.'],
      ['Dm', '2.T4..6.'],
      ['E',  '3..0.K.3'],
      ['Am', '6.......']
    ], tipp:'Nutze das letzte leere E für den Lagenwechsel. Lande mit dem hohen A auf der Eins und halte den fünften Bund bis zum Schluss.'}
  ]);

  const asphalt = duett({
    id:'asphalt', titel:'Asphalt', art:'Percussive Funk · Gitarrenduett',
    stil:'Groove', stufe:'Profi', steps:16, bpm:104,
    hinweis:'Halte die Schlaghand in kleinen Sechzehntelbewegungen. Der Slap auf zwei und vier kürzt das Riff. Spiele die leisen Taps dicht an der Decke, damit die nächste Saite in Reichweite bleibt.'
  }, 'funk', [
    {name:'Neonriff', mal:2, saetze:[
      ['Em', 'K.3.S..53.g.S.2.'],
      ['Em', '0..3S.K.5..3S...'],
      ['C',  'K.1.S..53.g.S.1.'],
      ['D',  '2..6S.K.2...S..2']
    ], tipp:'Das G auf der letzten Sechzehntel der Zwei führt direkt zur offenen e-Saite auf drei. Zupfe G mit dem Zeigefinger und E mit dem Mittelfinger.'},
    {name:'Halbzeit', mal:1, saetze:[
      ['Am', '6...T.5.S..31...'],
      ['Em', 'K..35...S...3.2.'],
      ['C',  '1...T.3.S..56.5.'],
      ['B7', '0...K...S.....0.']
    ], tipp:'Der Slap wandert jetzt auf die Drei. Lass im vierten Takt nach dem Slap Platz bis zum H auf vier und.'},
    {name:'Gegenverkehr', mal:1, saetze:[
      ['Em', 'K.3.S..53.g.S.2.'],
      ['G',  '0..2S.K.5..2S.0.'],
      ['Am', 'K.1.S..63.g.S.1.'],
      ['B7', '0..6S.K.0...S...'],
      ['Em', 'K.3.S..53.g.S.2.'],
      ['C',  '1..3S.K.5..3S.1.'],
      ['D',  'K.2.S..62.g.S.1.'],
      ['B7', '0...S.K.0..6S...']
    ], tipp:'Zurück zum Slap auf zwei und vier. Der hohe Ton vor der Drei wechselt zwischen G und A. Greife ihn schon während des Slaps locker vor.'},
    {name:'Letzte Ampel', mal:1, saetze:[
      ['Em', 'K.3.S..53.g.S.2.'],
      ['C',  'K.1.S..53.g.S.1.'],
      ['B7', '0..6S.K.0...S...'],
      ['Em', '3.......K.......']
    ], tipp:'Spiele das letzte E offen und schneide es auf der Drei mit dem Handballen ab. Bleib bis zum Ende des Takts im Puls.'}
  ]);

  // Eine eigene Zeile pro Takt, auch bei der Wiederkehr des Themas.
  // Bei einem Akkordpaar wechselt die zweite Gitarre auf der Drei.
  const mond = duett({
    id:'mondbucht', titel:'Mondbucht', art:'Bossa nova in a-Moll · Gitarrenduett',
    stil:'Melodie', stufe:'Profi', steps:16, bpm:88,
    hinweis:'Die Bossa lebt vom Abstand zwischen Bass und Melodie. Höre erst die zweite Gitarre allein. Halte den Fuss auf eins und drei und singe die ersten fünf Töne über den Bass. Spiele die Sechzehntel gerade.'
  }, 'bossa', [
    {name:'Mondsichel', mal:1, saetze:[
      ['Am7',   '..3..65...3..1..'],
      ['Dm7',   '4.....32..1...2.'],
      ['G7',    '..2..54...2..0..'],
      ['Cmaj7', '3.....2.1....23.'],
      ['Fmaj7', '6..56...3.4..3..'],
      ['Hm7b5', '2...4..3..2...0.'],
      ['E7b9',  '..0..24...32.0..'],
      ['Am7/A7','1..23....3....5.']
    ], tipp:'Die Eins gehört dem Bass. Setze auf „eins und“ mit der leeren e-Saite ein. Das hohe A und das G liegen direkt nebeneinander auf „zwei e“ und „zwei und“.'},
    {name:'Gegenlicht', mal:1, saetze:[
      ['Dm7',   '6...5.4..32...1.'],
      ['G7',    '0..12....4...2..'],
      ['Cmaj7', '..3..53..21..0..'],
      ['Fmaj7', '1.....346...5.3.'],
      ['Hm7b5', '4..32.....0..24.'],
      ['E7b9',  '3.....0.2....43.'],
      ['Am7',   '1..03..1....5...'],
      ['E7',    '..3..20.....2.0.']
    ], tipp:'Spiele in Takt 12 erst nur E, F und A. Nutze das leere E zum Umsetzen. Lass das F sofort wieder los, damit die Hand frei zum fünften Bund gleitet.'},
    {name:'In Dur', mal:1, saetze:[
      ['Cmaj7', '1...0.1..35..3..'],
      ['C7',    '1.....2.3....5..'],
      ['Fmaj7', '6...5.4..31..3..'],
      ['Fm6',   '4....32...1...2.'],
      ['Em7',   '3..20....35..3..'],
      ['A7',    '..3..56...5..3..'],
      ['Dm7',   '4..32...1...2.3.'],
      ['G7',    '4.3..21.0.....2.']
    ], tipp:'Hör in Takt 19 und 20 auf den Farbwechsel von F-Dur nach f-Moll. Setze auf dem neuen Akkord mit F ein und lass E, D und C immer leiser werden.'},
    {name:'Vor der Eins', mal:1, saetze:[
      ['Cmaj7', '3...5..3..21.0..'],
      ['Hm7b5/E7','2..34...3..20..1'],
      ['Am7',   '....3.5..65..3..'],
      ['A7',    '5..35.....3..4.6'],
      ['Dm7',   '....4..32...1.2.'],
      ['Dm6',   '0...2.4..32..0..'],
      ['E7',    '3..20...2..30...'],
      ['E7b9',  '4..32..0........']
    ], tipp:'Verbinde Takt 26 und 27. Das C kommt eine Sechzehntel vor dem Bass. Halte es über die Eins und spiele das offene E erst auf zwei. Dasselbe passiert zwei Takte später mit A und F.'},
    {name:'Rückkehr', mal:1, saetze:[
      ['Am7',   '..3..65...3..12.'],
      ['Dm7',   '4....632..1...2.'],
      ['G7',    '..2..54...2..01.'],
      ['Cmaj7', '3.....2.1....35.'],
      ['Fmaj7', '6..56..3..43.1..'],
      ['Hm7b5', '2..34...6..54...'],
      ['E7b9',  '4..32..0..2..34.'],
      ['Am6',   '6...............']
    ], tipp:'Vergleiche Takt 33 mit dem Anfang. Das kurze D am Ende führt zum F. Im letzten Lauf geht es von der H-Saite über E und F bis zum A. Lass den Schlusston vier Schläge stehen.'}
  ]);

  const strom = duett({
    id:'stromschnellen', titel:'Stromschnellen', art:'Fingerstyle in Triolen · Gitarrenduett',
    stil:'Solo', stufe:'Profi', steps:12, bpm:114,
    hinweis:'Zähle jedes Viertel als „eins te le“. Die zweite Gitarre hält den Puls, während du Melodie und Korpusschläge verbindest. Übe die Saiten und den Beat getrennt, dann setze beide Stimmen zusammen.'
  }, 'strom', [
    {name:'Quelle', mal:1, saetze:[
      ['Em',   '3.50.23.50..'],
      ['G6',   '2.53.02..3.5'],
      ['Cadd9','6.53.12.31..'],
      ['Hm7',  '0.20..2.30..'],
      ['Em',   '3.50.23530..'],
      ['G6',   '2.53.02..356'],
      ['Am7',  '5.31.03.51..'],
      ['H7#9', '2.30..2..0..']
    ], tipp:'Zupfe im ersten Takt E und G mit dem Mittelfinger, die offene H-Saite mit dem Zeigefinger. Wechsle im schnellen Lauf in Takt 5 auf der hohen Saite zwischen beiden Fingern.'},
    {name:'Unterströmung', mal:1, saetze:[
      ['Em',   'K.5S.23.g0.2'],
      ['Dadd9','K.6S.53.2g..'],
      ['Cadd9','K.5S.31.g2.3'],
      ['Hm7',  'K.2S.02.3S.0'],
      ['Em',   'K.5S.2353g.0'],
      ['Dadd9','2.6S.53.2g.3'],
      ['Cadd9','1.5S.31.20.1'],
      ['H7#9', '0.gK..2..S..']
    ], tipp:'In Takt 9 kommt der Slap direkt nach dem G. Spiel erst nur Kick, Slap und den leisen Tap auf „drei le“. Die Hand bleibt so dicht an der Decke, dass du auf vier sofort das H erreichst.'},
    {name:'Drei gegen vier', mal:1, saetze:[
      ['Am7',  'K.13K.35K.65'],
      ['G6',   'K.53K.20K.23'],
      ['Fmaj7','K.13K.43K.13'],
      ['Em',   'K.53K.20K.35'],
      ['Am7',  'K.16K.53K.10'],
      ['Cadd9','K.12K.35K.65'],
      ['Hm7',  'K.03K.20K.23'],
      ['H7#9', 'K.20K.30K...']
    ], tipp:'Lass den Fuss vier Viertel gehen. Die drei Kicks teilen denselben Takt in drei gleich grosse Teile. Sie sitzen auf eins, „zwei te“ und „drei le“. Lass beim Üben zuerst die Töne dazwischen weg.'},
    {name:'Stillwasser', mal:1, saetze:[
      ['Em',   '3....50...2.'],
      ['Hm7',  '0....23..2..'],
      ['Cmaj7','1....35...3.'],
      ['G6',   '2....03..5..'],
      ['Am7',  '6...53..10.1'],
      ['Em',   '3...20..23.5'],
      ['Fmaj7','6..543..1.2.'],
      ['Hm7',  '0..230......']
    ], tipp:'Nimm die Lautstärke zurück. In Takt 25 erklingt G erst auf „zwei le“. Lass das offene E bis dahin stehen. Folge dem Bass und halte die letzten zwei Viertel von Takt 32 ruhig aus.'},
    {name:'Kaskade', mal:1, saetze:[
      ['Em',   '3.50.2353230'],
      ['Dadd9','2.63.2532023'],
      ['Cadd9','1.53.1235312'],
      ['G6',   '0.23.52..S..'],
      ['Am7',  '1.36.5353101'],
      ['Em',   '0.23.5235320'],
      ['Cadd9','1.23.5653532'],
      ['H7#9', '0.23.02..S.0']
    ], tipp:'Beginne mit der zweiten Takthälfte von Takt 33. Die sechs Töne E, G, E, D, E und H wechseln zwischen zwei Saiten. Spiele sie mit Mittel- und Zeigefinger im Wechsel und füge erst danach die erste Hälfte an.'},
    {name:'Mündung', mal:1, saetze:[
      ['Em',   'K.5S.23.50.2'],
      ['G6',   'K.5S.02..356'],
      ['Cadd9','K.5S.12.31.2'],
      ['H7#9', '0.20..2.3S.0'],
      ['Am7',  'K.13K.56K.53'],
      ['H7#9', 'K.23K.20K.23'],
      ['Em',   '5.32.035320.'],
      ['Em',   '3...........']
    ], tipp:'In Takt 45 und 46 kehren die drei Kicks gegen vier Viertel zurück. Bleibe mit dem Fuss bei den Vierteln. Der letzte Lauf landet auf dem leeren H, dann antwortet die offene e-Saite.'}
  ]);

  return Object.freeze([blau, salz, asphalt, mond, strom]);
})();
