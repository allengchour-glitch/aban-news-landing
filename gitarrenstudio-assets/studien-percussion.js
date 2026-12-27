/* Zwei Takte im Sechzehntelraster. Gleiche Spielzeichen wie im Percussion-Kurs. */
(function(g){
  'use strict';
  const takt=(akkord,raster)=>({
    akkord,
    noten:Array.from(raster.replaceAll(' ',''),(k,i)=>[i,k,k==='g'?.49:k==='T'?.68:k==='X'?.78:.94]).filter(x=>x[1]!=='.')
  });
  g.StudienPercussion=[
    {
      id:'perc-drei',titel:'Drei Kicks, eine Snare',tonart:'4/4',technik:'Kick und leise Zwischenschläge',bpm:92,
      ziel:'Die vier Hauptschläge bleiben gleich weit auseinander. Im zweiten Takt kommen vier leise Antworten dazu.',
      tipp:'Dämpfe links alle Saiten. Lass den Handballen nach jedem Kick zurückfedern. Auf Vier tippen zwei Kuppen aufs Schlagbrett.',
      fehler:'Kommt die nächste Eins zu früh? Zähl nach der Snare noch «e und a» und halte die Hand nah an der Gitarre.',
      extra:'Spiele vier Durchläufe mit Klick nur auf Zwei und Vier. Lass die Zwischenschläge in jeder zweiten Runde weg.',
      takte:[takt('Grundpuls','K... K... K... N...'),takt('Mit Ghost Notes','K..g K.g. K..g N.g.')]
    },
    {
      id:'perc-snap',titel:'Die vorgezogene Eins',tonart:'4/4',technik:'Snap und Snare',bpm:84,
      ziel:'Der letzte Kick im ersten Takt nimmt die nächste Eins vorweg. Auf dieser Eins bleibt die Hand still.',
      tipp:'Leg links zwei Finger locker auf die Saiten. Zieh die gedämpfte tiefe E-Saite mit der rechten Zeigefingerkuppe wenige Millimeter vom Korpus weg und lass sie los.',
      fehler:'Klingt nach dem Snap ein Ton nach? Dämpfe an zwei Stellen und reduziere den Zug.',
      extra:'Zähle die ausgelassene Eins nur innerlich. Setze viermal hintereinander den folgenden Tap auf Eins-und.',
      takte:[takt('Vorziehen','K.T. N.X. K.g. N.K.'),takt('Eins frei','..T. N..g K.X. N...')]
    },
    {
      id:'perc-sechs',titel:'Achtel in drei Gruppen',tonart:'4/4',technik:'Akzente in 3 + 3 + 2',bpm:78,
      ziel:'Die Taps markieren Achtel eins, vier und sieben. Der Fuss hält vier Viertel. Hör die kurze letzte Gruppe.',
      tipp:'Sprich «TA ka ka TA ka ka TA ka». Der leise Schlag vor der Zwei bleibt zwischen den Silben. Übe zunächst nur die Taps.',
      fehler:'Werden die letzten zwei Achtel zur Triole? Zähle alle acht Plätze gleich lang und atme auf der nächsten Eins ein.',
      extra:'Runde zwei mit umgekehrter Dynamik spielen. Lass die drei Taps leise und die vier Viertel im Fuss deutlich werden.',
      takte:[takt('3 + 3 + 2','T..g ..T. .g.. T.g.'),takt('Mit Bass','T..g K.T. K..g T.g.')]
    },
    {
      id:'perc-slap',titel:'Slap im Rückspiegel',tonart:'4/4',technik:'Daumenschlag und Tap',bpm:76,
      ziel:'Der zweite Takt spiegelt die Platzierung von Slap und Tap. Die beiden Kicks bleiben auf Eins und Drei.',
      tipp:'Dreh den Unterarm für den Slap nur wenig. Der seitliche Daumen trifft die gedämpfte tiefe E-Saite und federt sofort zurück.',
      fehler:'Wenn Tap und Slap gleich klingen, übe den Kontrast einzeln. Der Tap sitzt auf dem Schlagbrett, der Slap auf den Saiten.',
      extra:'Wiederhole acht Takte. Halbiere die Lautstärke der Taps, ohne die Eins zu verschieben.',
      takte:[takt('Slap zuerst','K.S. T..g K.S. T...'),takt('Tap zuerst','K.T. S..g K.T. S...')]
    },
    {
      id:'perc-verschoben',titel:'Wandernder Backbeat',tonart:'4/4',technik:'Sechzehntel-Versatz',bpm:82,
      ziel:'Takt eins hat Snares auf Zwei und Vier. In Takt zwei liegt jede Snare genau ein Sechzehntel später.',
      tipp:'Zähl «zwei e und a». Auf der Zahl federt die Hand lautlos, auf dem e treffen die Kuppen. Lass den Fuss auf der Zahl.',
      fehler:'Rutscht der Kick auf Drei mit? Spiele zuerst nur den zweiten Takt und sprich die Viertel mit.',
      extra:'Acht Takte mit nur einem Klick pro Takt. Wechsle den Versatz ohne hörbare Tempoänderung.',
      takte:[takt('Auf dem Puls','K.g. N.T. K.g. N.T.'),takt('Ein Feld später','K.g. .N.T K.g. .N.T')]
    },
    {
      id:'perc-finale',titel:'Der letzte freie Schlag',tonart:'4/4',technik:'Fill und bewusste Pause',bpm:88,
      ziel:'Das Fill verdichtet sich bis zur letzten Sechzehntel der Drei. Die ganze Vier bleibt leer.',
      tipp:'Übe zuerst Takt zwei. Auf Drei wechseln die Kontaktpunkte der rechten Hand zwischen Korpus und Saiten. Zieh für den letzten Snap nur ganz leicht.',
      fehler:'Wird die Pause kürzer? Lass den Fuss auf Vier weiterlaufen und hole erst auf Vier-a zum nächsten Kick aus.',
      extra:'Spiele drei Runden. Lass im zweiten Durchlauf den letzten Snap aus und triff danach die Eins.',
      takte:[takt('Groove','K..g N.X. K.T. N..g'),takt('Fill und Stille','K.T. N.gT KTSX ....')]
    }
  ];
})(globalThis);
