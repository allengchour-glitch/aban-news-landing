/* Drei eigene Duette. Ein Akkord und die Melodie darunter gehören immer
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

  return Object.freeze([blau, salz, asphalt]);
})();
