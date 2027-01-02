// Jeder Takt hat acht gleich lange Felder. Punkte lassen Platz zum Ausklingen.
// Bei Einzeltönen ist 0 die tiefste klingende Saite und null eine Pause.
// Ohne Saitenliste spielen p, i, m, a auf Bass, G, H und hohem e.
window.FokusTechnik={
 // Zupfen. Erst zwei Stimmen trennen, dann Akzente und Saitenwechsel verbinden.
 basspaar:{
  gruppe:'finger',stufe:'einstieg',titel:'Daumen und Zeigefinger',griffe:['Em'],bpm:56,
  muster:'p.i.p.i.',saiten:[0,null,3,null,4,null,3,null],pegel:[1,0,.76,0,.9,0,.76,0],
  ziel:'Zwei Finger im Viertelpuls',
  tipp:'Spiel zuerst nur den Daumen auf Eins und Drei. Füge auf Zwei und Vier den Zeigefinger auf der G-Saite hinzu.',
  woerter:['Daumenpaar','thumb and index']
 },
 innenpaar:{
  gruppe:'finger',stufe:'einstieg',titel:'Zwei Nachbarsaiten',griffe:['Em','Am'],bpm:60,
  muster:'i.m.i.m.',pegel:[.89,0,.89,0,.89,0,.89,0],
  ziel:'Zwei gleich laute Saiten',
  tipp:'Der Zeigefinger spielt die G-Saite, der Mittelfinger die H-Saite. Hör beim Griffwechsel hin. Bleiben beide Töne gleich laut?',
  woerter:['Nachbarsaiten','adjacent strings']
 },
 fingerspur:{
  gruppe:'finger',stufe:'aufbau',titel:'Zwei kleine Antworten',griffe:['Am','C','G','Em'],bpm:62,
  muster:'pi.mpi.a',pegel:[.93,.7,0,.96,.89,.7,0,1.03],
  ziel:'Auf Zwei-und und Vier-und einsetzen',
  tipp:'Beginne jede Takthälfte mit Daumen und Zeigefinger. Antworte auf Zwei-und mit dem Mittelfinger und auf Vier-und mit dem Ringfinger.',
  woerter:['Fingerantwort','finger replies']
 },
 drehung:{
  gruppe:'finger',stufe:'aufbau',titel:'Später Bass',griffe:['Em','C','D','G'],bpm:66,
  muster:'p.maip.m',pegel:[1,0,.88,.8,.71,1,0,.84],
  ziel:'Den zweiten Bass verzögern',
  tipp:'Zähl die Drei beim Zupfen der G-Saite laut. Der Daumen kommt erst auf das nächste «und». Lass den Bass bis zum letzten Achtel klingen.',
  woerter:['verzögerter Bass','delayed bass']
 },
 canto:{
  gruppe:'finger',stufe:'aufbau',titel:'Singende Oberstimme',griffe:['C','G','Am','F'],bpm:70,
  muster:'piaimpma',pegel:[.84,.66,1.07,.68,.76,.8,.72,1.05],
  ziel:'Den Ringfinger hervorheben',
  tipp:'Spiel erst die hohe Saite auf Zwei und Vier-und. Sing diese beiden Töne mit und füge die anderen Finger leiser hinzu.',
  woerter:['Oberstimme','singing melody']
 },
 tremolo:{
  gruppe:'finger',stufe:'profi',titel:'Klassisches Tremolo',griffe:['Am','G','F','E'],bpm:78,
  muster:'pamipami',saiten:[0,1,1,1,4,1,1,1],pegel:[.78,.95,.95,.95,.73,.95,.95,.95],
  ziel:'Drei gleiche Töne je Bass',
  tipp:'Nach dem Daumen spielen Ringfinger, Mittelfinger und Zeigefinger nacheinander dieselbe hohe Saite. Hörst du einen Akzent? Gleiche ihn bei halbem Tempo aus.',
  woerter:['Tremolo','classical tremolo']
 },
 kreuzfinger:{
  gruppe:'finger',stufe:'profi',titel:'Finger über Kreuz',griffe:['G','D','Em','C'],bpm:80,
  muster:'mimimimi',saiten:[1,2,2,3,3,2,2,1],pegel:[1,.8,.8,.8,.94,.8,.8,.92],
  ziel:'Die Richtung ohne Stocken wechseln',
  tipp:'Starte mit dem Mittelfinger. Wechsel mit dem Zeigefinger durchgehend ab, auch wenn du dieselbe Saite zweimal spielst. Übe die Wende auf der G-Saite separat.',
  woerter:['Fingerkreuzung','finger crossing']
 },
 taktteile:{
  gruppe:'finger',stufe:'profi',titel:'Zupfen in drei Gruppen',griffe:['Am','F','C','G','Am','F','G','E'],bpm:86,
  muster:'pmipmaim',saiten:[0,2,3,4,2,1,3,2],pegel:[1,.76,.7,1,.76,.78,1,.74],
  ziel:'Drei plus drei plus zwei zupfen',
  tipp:'Zähl zweimal bis drei und einmal bis zwei. Betone jeden Gruppenanfang. Zweimal beginnt der Daumen, beim letzten Mal der Zeigefinger.',
  woerter:['Zupfgruppen','grouped fingerpicking']
 },

 // Plektrum. Die Hand pendelt im Achtelraster, auch über leeren Feldern.
 mittensaite:{
  gruppe:'plektrum',stufe:'einstieg',titel:'Eine Saite treffen',griffe:['Em','Am'],bpm:54,
  muster:'D.D.D.D.',saiten:[2,null,2,null,2,null,2,null],pegel:[.9,0,.9,0,.9,0,.9,0],
  ziel:'Vier klare Einzeltöne',
  tipp:'Streife nur die H-Saite abwärts. Lass die Spitze auf dem Rückweg knapp über die Saite gleiten. Hörst du eine Nachbarsaite mit?',
  woerter:['Zielsaite','single string picking']
 },
 bogenweg:{
  gruppe:'plektrum',stufe:'einstieg',titel:'Vier Saiten hinauf',griffe:['Am','C'],bpm:56,
  muster:'D.DUD...',saiten:[4,null,3,2,1,null,null,null],pegel:[.9,0,.8,.8,1,0,0,0],
  ziel:'Den hohen Zielton halten',
  tipp:'Beginne auf der D-Saite. Spiele ab Zwei die drei dünnsten Saiten ab, auf, ab. Lass den höchsten Ton zwei Schläge stehen.',
  woerter:['Vier Saiten aufwärts','ascending pick']
 },
 ersteachtel:{
  gruppe:'plektrum',stufe:'aufbau',titel:'Kleine Melodiebögen',griffe:['C','G7','Am','G7'],bpm:62,
  muster:'DUD.DUD.',saiten:[3,2,3,null,2,1,2,null],pegel:[.84,1,.74,0,.84,1,.74,0],
  ziel:'Die Mitte jedes Bogens betonen',
  tipp:'Spiele drei Töne ab, auf, ab. Betone den Aufschlag. Wiederhole den Bogen auf dem nächsten Saitenpaar und lass den letzten Ton stehen.',
  woerter:['Melodiebögen','melody arcs']
 },
 spaeteins:{
  gruppe:'plektrum',stufe:'aufbau',titel:'Auftakt mit Plektrum',griffe:['G','Em','C','D'],bpm:64,
  muster:'.UDU.UDU',saiten:[null,2,3,2,null,1,2,1],pegel:[0,.8,1,.76,0,.8,1,.76],
  ziel:'Nach einem leeren Abschlag beginnen',
  tipp:'Schwing auf Eins und Drei an den Saiten vorbei. Spiele danach jeweils auf, ab, auf. Die kräftigsten Töne liegen auf Zwei und Vier.',
  woerter:['Plektrumauftakt','upward pickup']
 },
 melodielauf:{
  gruppe:'plektrum',stufe:'aufbau',titel:'Abwärts und zurück',griffe:['Am','G','F','E'],bpm:68,
  muster:'DUDU..DU',saiten:[1,2,3,4,null,null,3,2],pegel:[1,.84,.78,.95,0,0,.84,.93],
  ziel:'Den Rückweg genau auf Vier beginnen',
  tipp:'Spiel von der hohen zur vierten Saite. Lass sie über die ganze Drei klingen. Auf Vier und Vier-und führen dich zwei Töne zurück.',
  woerter:['Melodielauf','descending pick']
 },
 blaugras:{
  gruppe:'plektrum',stufe:'profi',titel:'Bluegrass-Crosspicking',griffe:['G','C','G','D7','G','C','D7','G'],bpm:84,
  muster:'DUDUDU.U',saiten:[4,3,2,4,3,2,null,3],pegel:[1,.76,.72,1,.76,.72,0,.89],
  ziel:'Drei Saiten mit wechselnder Richtung',
  tipp:'Spiel zweimal die Saiten vier, drei, zwei. Die zweite Gruppe beginnt aufwärts. Lass die Vier frei und spiel auf Vier-und die G-Saite.',
  woerter:['Crosspicking','Bluegrass']
 },
 querlauf:{
  gruppe:'plektrum',stufe:'profi',titel:'Sprünge in drei Gruppen',griffe:['C','Am','F','G7','Em','Am','D7','G'],bpm:80,
  muster:'DUDUDUDU',saiten:[2,4,1,3,2,1,4,2],pegel:[1,.73,1,.75,.75,1,.74,.74],
  ziel:'Zwei plus drei plus drei akzentuieren',
  tipp:'Bilde eine Zweiergruppe und zwei Dreiergruppen. Betone die erste Note jeder Gruppe. Übe den weiten Sprung von der vierten zur ersten Saite einzeln.',
  woerter:['Sprunggruppen','grouped picking']
 },
 leisepick:{
  gruppe:'plektrum',stufe:'profi',titel:'Aufschläge im Vordergrund',griffe:['Em','D','C','G','Am','C','D','E'],bpm:88,
  muster:'DU.UDUD.',saiten:[1,3,null,2,4,3,2,null],pegel:[.69,1,0,1,.69,1,.69,0],
  ziel:'Die Akzente von der Richtung lösen',
  tipp:'Heb die drei Aufschläge hervor. Auf Zwei geht die Hand leer abwärts. Spiele die Töne auf Drei und Vier so leise, dass die Aufschläge klar herausklingen.',
  woerter:['Plektrumakzente','upward accents']
 },

 // Akkordschläge. Der Griff bleibt pro Takt stehen, die Pausen wechseln.
 doppelklang:{
  gruppe:'schlag',stufe:'einstieg',titel:'Drei Abschläge',griffe:['Em','Am'],bpm:56,
  muster:'D.D...D.',pegel:[1,0,.88,0,0,0,.76,0],
  ziel:'Den zweiten Schlag ausklingen lassen',
  tipp:'Spiel auf Eins und Zwei abwärts. Lass den zweiten Schlag über die Drei klingen. Streife die Saiten auf Vier nochmals leicht nach unten.',
  woerter:['Drei Abschlaege','three downward strokes']
 },
 fragebogen:{
  gruppe:'schlag',stufe:'einstieg',titel:'Zwei Schlagpaare',griffe:['Em'],bpm:58,
  muster:'DU..DU..',pegel:[1,.62,0,0,.92,.6,0,0],
  ziel:'Kurze, leichte Aufschläge',
  tipp:'Spiel auf Eins abwärts und auf «und» sanft zurück über die dünnen Saiten. Lass die Zwei frei und wiederhole das Paar ab Drei.',
  woerter:['Schlagpaare','strum pairs']
 },
 rueckweg:{
  gruppe:'schlag',stufe:'aufbau',titel:'Anlauf zur Eins',griffe:['G','C','Em','D'],bpm:66,
  muster:'D.D.D..U',pegel:[1,0,.82,0,.88,0,0,.7],
  ziel:'Vor dem Griffwechsel aufwärts spielen',
  tipp:'Nach drei Abschlägen geht die Hand auf Vier leer nach unten. Streife auf Vier-und den alten Griff aufwärts. Wechsle erst zum nächsten Abschlag.',
  woerter:['Letzter Aufschlag','pickup strum']
 },
 offauf:{
  gruppe:'schlag',stufe:'aufbau',titel:'Start auf Zwei',griffe:['Am','Em','C','G'],bpm:70,
  muster:'..DU.UD.',pegel:[0,0,1,.61,0,.76,.98,0],
  ziel:'Nach einer stillen Eins einsetzen',
  tipp:'Schwing auf Eins leer hin und zurück. Spiele auf Zwei abwärts und wieder aufwärts. Lass die Drei frei und antworte mit einem Aufschlag und einem Abschlag.',
  woerter:['Einsatz auf Zwei','start on two']
 },
 vorziehen:{
  gruppe:'schlag',stufe:'aufbau',titel:'Vorgezogene Drei',griffe:['C','Am','F','G7'],bpm:74,
  muster:'DU.U..DU',pegel:[.93,.58,0,.94,0,0,.86,.62],
  ziel:'Eine Synkope über die Drei halten',
  tipp:'Spiel auf Eins ab und wieder auf. Betone Zwei-und mit einem Aufschlag. Lass den Akkord über die Drei klingen und setz auf Vier wieder ein.',
  woerter:['Drei vorziehen','anticipated third beat']
 },
 zweidrei:{
  gruppe:'schlag',stufe:'profi',titel:'Versetzte Takthälften',griffe:['Am','G','F','E'],bpm:84,
  muster:'D.D..U.U',pegel:[1,0,.85,0,0,.85,0,.75],
  ziel:'Von Vierteln zu Offbeats wechseln',
  tipp:'Spiel auf Eins und Zwei abwärts. In der zweiten Hälfte klingen nur die Aufschläge auf Drei-und und Vier-und. Halte den Fusspuls unverändert.',
  woerter:['Versetzte Hälften','shifted strums']
 },
 umkehrpunkt:{
  gruppe:'schlag',stufe:'profi',titel:'Nur auf Zwei abwärts',griffe:['Em','A','D','G','C','Am','D7','G'],bpm:90,
  muster:'.UDU.U.U',pegel:[0,.72,1,.65,0,.85,0,.72],
  ziel:'Die Zwei zwischen Aufschlägen betonen',
  tipp:'Spiele zuerst alle vier «und» aufwärts. Füge genau einen kräftigen Abschlag auf Zwei ein. Hör, ob der folgende Aufschlag noch pünktlich kommt.',
  woerter:['Akzent auf Zwei','accent on two']
 },
 leertakt:{
  gruppe:'schlag',stufe:'profi',titel:'Lücke vor der Drei',griffe:['G','D','Am','C','G','Em','D7','G'],bpm:94,
  muster:'.U..DU.U',pegel:[0,.85,0,0,1,.59,0,.84],
  ziel:'Die Eins im Taktwechsel freilassen',
  tipp:'Spiel auf Eins-und aufwärts und lass die ganze Zwei frei. Betone die Drei. Verbinde Vier-und und das nächste Eins-und mit einem leeren Abschlag dazwischen.',
  woerter:['Lücke vor Drei','gap before three']
 },

 // Korpus. Die Akkordangabe ist nur Taktträger, es klingen keine Saiten.
 pulsfuss:{
  gruppe:'beat',stufe:'einstieg',titel:'Tiefe Kicks',griffe:['Em'],bpm:56,
  muster:'K...K.K.',pegel:[.98,0,0,0,.9,0,.85,0],
  ziel:'Den tiefen Puls stabil halten',
  tipp:'Leg die Greifhand locker auf die Saiten. Tippe auf Eins, Drei und Vier mit dem weichen Handballen neben den Steg. Lass die Hand sofort zurückfedern.',
  woerter:['Kick Puls','low kicks']
 },
 farben:{
  gruppe:'beat',stufe:'einstieg',titel:'Kick, Tap und Snare',griffe:['Em'],bpm:60,
  muster:'K.T.N.T.',pegel:[.98,0,.75,0,1,0,.75,0],
  ziel:'Kick, Tap und Snare unterscheiden',
  tipp:'Sprich erst Kick, Tap, Snare, Tap. Spiel dann zu jedem Wort einen leichten Schlag. Hörst du den tiefen Kick und die helle Snare klar auseinander?',
  woerter:['Klangfarben','three timbres']
 },
 vorlauf:{
  gruppe:'beat',stufe:'aufbau',titel:'Tap vor dem Kick',griffe:['Em'],bpm:66,
  muster:'K..TK..T',pegel:[1,0,0,.71,.98,0,0,.71],
  ziel:'Den Tap kurz vor dem Bass setzen',
  tipp:'Lass die Kicks auf Eins und Drei stehen. Setze einen leichten Tap auf Zwei-und und Vier-und. Übe vor allem den letzten Tap zum ersten Kick.',
  woerter:['Tap vor Kick','tap before kick']
 },
 leisetaps:{
  gruppe:'beat',stufe:'aufbau',titel:'Flüsternde Doppeltaps',griffe:['Em'],bpm:68,
  muster:'K.gTN.gT',pegel:[.99,0,.32,.85,.97,0,.32,.85],
  ziel:'Zwei Lautstärken am gleichen Ort',
  tipp:'Tippe auf Zwei und Vier ganz leise. Lass den folgenden Tap auf «und» deutlicher klingen. Verändere dafür nur die Höhe der Finger.',
  woerter:['Doppeltaps','double taps']
 },
 wirbel:{
  gruppe:'beat',stufe:'aufbau',titel:'Kurzer Trommelwirbel',griffe:['Em'],bpm:72,
  muster:'K.N.TgTN',pegel:[.97,0,.98,0,.78,.34,.81,1.04],
  ziel:'Vier Achtel vor der nächsten Eins',
  tipp:'Übe zuerst ab Drei. Spiel Tap, leise, Tap, Snare mit gleichen Abständen. Füge dann auf Eins den Kick und auf Zwei die Snare davor.',
  woerter:['Trommelwirbel','drum fill']
 },
 verschoben:{
  gruppe:'beat',stufe:'profi',titel:'Leiser Auftakt',griffe:['Em'],bpm:80,
  muster:'.gKNT.Ng',pegel:[0,.32,1,.86,.7,0,1,.33],
  ziel:'Die Eins ohne Schlag spüren',
  tipp:'Markiere die Eins nur mit dem Fuss. Beginne auf Eins-und fast unhörbar. Achte beim Wiederholen auf die beiden leisen Taps beidseits der stillen Eins.',
  woerter:['Stille Eins','ghost pickup']
 },
 paradiddle:{
  gruppe:'beat',stufe:'profi',titel:'Korpus-Paradiddle',griffe:['Em'],bpm:82,
  muster:'KTKKTKTT',pegel:[1,.71,.76,.74,1,.72,.76,.74],
  ziel:'Doppelschläge in zwei Klangfarben',
  tipp:'Sprich Kick, Tap, Kick, Kick und dann Tap, Kick, Tap, Tap. Betone jeweils den ersten Klang. Halte die Doppelschläge klein und locker.',
  woerter:['Paradiddle','single paradiddle']
 },
 gegenstimme:{
  gruppe:'beat',stufe:'profi',titel:'Korpus in drei Gruppen',griffe:['Em'],bpm:88,
  muster:'KgTNgTKN',pegel:[1,.33,.76,1.05,.34,.74,1,.82],
  ziel:'Drei plus drei plus zwei trommeln',
  tipp:'Übe nur die Akzente auf Eins, Zwei-und und Vier. Setze nach den ersten beiden Akzenten je einen sehr leisen und einen normalen Tap ein. Schliesse mit der Snare auf Vier-und.',
  woerter:['Korpusgruppen','grouped percussion']
 }
};
