// Eigene einstimmige Übefassungen nach gemeinfreien Melodien.
// Die letzten beiden Riffs sind für BeatStudio neu komponiert.
(() => {
  'use strict';

  // Klingende Tonhöhe in deutscher Schreibweise. Die Zahl nach dem
  // Doppelpunkt zählt Viertel, ohne Angabe gilt eine Viertel. "-" pausiert.
  const pitch = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, H: 11 };
  function piece(id, title, author, level, bpm, score) {
    const notes = [];
    let beat = 0;
    for (const event of score.trim().split(/[\s|]+/)) {
      const [name, value = '1'] = event.split(':');
      const length = Number(value);
      if (name !== '-') {
        const [, key, sharp, octave] = name.match(/^([CDEFGAH])(#?)([2-5])$/);
        const midi = 12 * (1 + Number(octave)) + pitch[key] + sharp.length;
        const time = beat * 60 / bpm;
        const end = (beat + length) * 60 / bpm;
        notes.push({time, duration: end - time, midi});
      }
      beat += length;
    }
    return {id, title, author, level, bpm, notes};
  }

  const joy = 'E3 E3 F3 G3 | G3 F3 E3 D3 | C3 C3 D3 E3';
  const star = 'C3 C3 G3 G3 | A3 A3 G3:2 | F3 F3 E3 E3 | D3 D3 C3:2';
  const bells = 'E3 E3 E3:2 | E3 E3 E3:2 | E3 G3 C3 D3 | E3:4 | F3 F3 F3 F3';
  // Sechzehntel in Bachs gebrochenen Akkorden, oktaviert für die Gitarre.
  const prelude = [
    'C3 E3 G3 C4 E4 G3 C4 E4',
    'C3 D3 A3 D4 F4 A3 D4 F4',
    'H2 D3 G3 D4 F4 G3 D4 F4',
    'C3 E3 G3 C4 E4 G3 C4 E4'
  ].map(line => (line + ' ' + line).replace(/[2-4]/g, '$&:0.25')).join(' | ');

  // 3/8 mit Auftakt. Die Pausen lassen Platz für die Lagenwechsel.
  const elise = `
    E4:0.25 D#4:0.25 |
    E4:0.25 D#4:0.25 E4:0.25 H3:0.25 D4:0.25 C4:0.25 |
    A3:0.5 -:0.25 C3:0.25 E3:0.25 A3:0.25 |
    H3:0.5 -:0.25 E3:0.25 G#3:0.25 H3:0.25 |
    C4:0.5 -:0.25 E3:0.25 E4:0.25 D#4:0.25 |
    E4:0.25 D#4:0.25 E4:0.25 H3:0.25 D4:0.25 C4:0.25 |
    A3:0.5 -:0.25 C3:0.25 E3:0.25 A3:0.25 |
    H3:0.5 -:0.25 E3:0.25 C4:0.25 H3:0.25 | A3`;

  globalThis.BeatSongs = [
    piece('enten', 'Alle meine Entchen', 'Deutsches Volkslied', 'Einstieg', 84, `
      C3 D3 E3 F3 | G3:2 G3:2 | A3 A3 A3 A3 | G3:4 |
      A3 A3 A3 A3 | G3:4 | F3 F3 F3 F3 | E3:2 E3:2 | D3 D3 D3 D3 | C3:4`),
    piece('freude', 'Ode an die Freude', 'Ludwig van Beethoven', 'Einstieg', 76, `
      ${joy} | E3:1.5 D3:0.5 D3:2 | ${joy} | D3:1.5 C3:0.5 C3:2`),
    piece('stern', 'Morgen kommt der Weihnachtsmann', 'Französische Volksweise', 'Einstieg', 80, `
      ${star} | G3 G3 F3 F3 | E3 E3 D3:2 | G3 G3 F3 F3 | E3 E3 D3:2 | ${star}`),
    piece('jakob', 'Bruder Jakob', 'Französischer Kanon', 'Einstieg', 76, `
      C3 D3 E3 C3 | C3 D3 E3 C3 | E3 F3 G3:2 | E3 F3 G3:2 |
      G3:0.5 A3:0.5 G3:0.5 F3:0.5 E3 C3 | G3:0.5 A3:0.5 G3:0.5 F3:0.5 E3 C3 |
      C3 G2 C3:2 | C3 G2 C3:2`),
    piece('bells', 'Jingle Bells · Refrain', 'James Lord Pierpont', 'Aufbau', 100, `
      ${bells} | F3 E3 E3 E3 | E3 D3 D3 E3 | D3:2 G3:2 |
      ${bells} | F3 E3 E3 E3:0.5 E3:0.5 | G3 G3 F3 D3 | C3:4`),
    piece('elise', 'Für Elise · Thema', 'Ludwig van Beethoven', 'Aufbau', 52,
      elise + ' | ' + elise),
    piece('bach', 'Präludium in C · BWV 846, Takte 1–4', 'Johann Sebastian Bach',
      'Aufbau', 48, prelude),
    piece('kiesel', 'Kieselregen', 'BeatStudio', 'Profi', 96, `
      E2:0.75 G2:0.25 H2:0.5 D3 E3:0.5 G3:0.5 E3:0.5 |
      A2:0.5 E3:0.5 G3:0.75 A3:0.25 G3:0.5 E3:0.5 D3 |
      E2:0.75 G2:0.25 H2:0.5 D3 E3:0.5 G3:0.5 A3:0.5 |
      H3:0.5 A3:0.25 G3:0.25 -:0.5 E3 D3:0.5 H2:0.5 G2:0.5 |
      E2:0.75 G2:0.25 H2:0.5 D3 E3:0.5 G3:0.5 E3:0.5 |
      A2:0.5 E3:0.5 G3:0.75 A3:0.25 H3:0.5 D4:0.5 E4 |
      D4:0.5 H3:0.5 G3:0.5 E3 D3:0.25 E3:0.25 G3:0.5 E3:0.5 |
      H2:0.5 D3:0.25 E3:0.25 -:0.5 G2:0.5 E2:2`),
    piece('licht', 'Lichtkanten', 'BeatStudio', 'Profi', 104, `
      A2:0.5 E3:0.25 G3:0.25 A3:0.75 C4:0.25 H3:0.5 G3 E3:0.5 |
      H2:0.5 F#3:0.25 A3:0.25 H3:0.75 D4:0.25 C4:0.5 A3 F#3:0.5 |
      C3:0.5 G3:0.25 H3:0.25 C4:0.75 E4:0.25 D4:0.5 H3 G3:0.5 |
      D3:0.75 F#3:0.25 A3:0.5 C4:0.5 -:0.25 H3:0.25 A3:0.5 E3 |
      E3:0.5 H3:0.25 D4:0.25 E4:0.75 G4:0.25 F#4:0.5 D4 H3:0.5 |
      D3:0.5 A3:0.25 C4:0.25 D4:0.75 F#4:0.25 E4:0.5 C4 A3:0.5 |
      C4:0.5 H3:0.25 A3:0.25 G3:0.5 E3:0.75 F#3:0.25 G3:0.5 H3:0.5 D4:0.5 |
      C4:0.75 H3:0.25 G3:0.5 E3:0.25 G3:0.25 A3:2`)
  ];

  // Hörversuche für weitere Durchgänge, bezogen auf die Fassungen oben.
  globalThis.BeatPhrasing = {
    enten: [
      'Beim Aufstieg von C über D und E zum F wechselt die Hand schon beim zweiten Ton die Saite. Wie gleichmäßig wächst die Lautstärke, wenn du die leere D-Saite etwas sanfter anschlägst?',
      'Vier kurze A führen zweimal zum langen G. Beim ersten Mal kann der dritte Anschlag einen kleinen Akzent bekommen, beim zweiten der vierte. Welche Variante zieht dich stärker zum G?',
      'Am Schluss wechselt die Melodie von der leeren D-Saite zum C auf der A-Saite. Wenn ein Finger der Anschlaghand beim C die D-Saite berührt, hörst du den Schlusston allein ausklingen.'
    ],
    freude: [
      'Das erste G steht am Ende des Takts, das zweite gleich auf der nächsten Eins. Ein leiseres zweites G verbindet den Aufstieg mit dem Abstieg. Wie klingt die Stelle mit dem Akzent auf der Eins?',
      'Vor dem ersten langen D teilen sich E und D zwei Schläge. Das E dauert drei Achtel, das kurze D nur eines. Wenn du den Achtelpuls leise mitsingst, hörst du genau, wo das zweite D einsetzt.',
      'Die erste Hälfte endet auf der leeren D-Saite, die zweite auf dem gegriffenen C. Ein feines Vibrato in der zweiten Hälfte des langen C gibt dem Schluss eine andere Farbe als dem offenen D.'
    ],
    stern: [
      'Am Anfang springt die Melodie vom zweiten C eine Quinte aufwärts zum G. Bei einem weicheren Anschlag der leeren G-Saite bleibt der Sprung deutlich, auch wenn beide Töne gleich laut klingen.',
      'Die absteigenden Paare von G über F und E bis zum langen D kommen zweimal. Für ein Echo kann die Anschlaghand beim zweiten Durchgang näher zum Griffbrett wandern. Wie verändert sich der Klang bei gleicher Lautstärke?',
      'Vom zweiten A geht es zurück zum langen G auf derselben Saite. Wie klingt das G, wenn du es einmal anschlägst und einmal durch Abziehen im zweiten Bund erzeugst? Besonders der Tonanfang verrät den Unterschied.'
    ],
    jakob: [
      'Am Ende der ersten beiden Takte geht es vom E zurück zum C. Ein knapp abgedämpftes erstes C am Taktende lässt vor der Wiederholung etwas Luft. Wie deutlich hörst du dann die beiden C als getrennte Einsätze?',
      'In der schnellen Figur folgen auf die vier Achtel G, A, G und F zwei Viertel. Wenn du auf dem E den Achtelpuls innerlich weiterzählst, behält das folgende C seinen Platz, auch bei sehr leisen Achteln.',
      'Die Schlussfigur springt zwischen C und dem tieferen G hin und her. Beide liegen im dritten Bund auf benachbarten Saiten. Zwei getrennte Greiffinger erlauben dir, jede Saite genau beim Einsatz der anderen stumm zu schalten.'
    ],
    bells: [
      'Die ersten drei E teilen sich in zwei Viertel und eine Halbe. Wie verändert sich der Schwung, wenn du die Viertel früher abdämpfst und die Halbe voll ausklingen lässt? Die drei Anschläge bleiben dabei an derselben Stelle.',
      'Auf den Sprung vom E zum G folgt sofort das tiefere C. Wenn der Anschlagfinger beim C auf die leere G-Saite zurückkehrt, endet das G genau dort. Im Aufstieg von C über D zum langen E bleibt so jeder Ton einzeln hörbar.',
      'Kurz vor Schluss stehen zwei schnelle E vor den beiden G. Ein leiser Aufschlag auf dem zweiten E kann den Akzent für das erste G freihalten. Wie deutlich bleibt das kurze E dabei hörbar?'
    ],
    elise: [
      'Am Anfang wechseln sich die leere hohe E-Saite und das Dis im vierten Bund der H-Saite ab. Wenn ein Finger beim Dis die hohe Saite berührt, verschwindet die Reibung der beiden nahen Töne.',
      'Nach dem ersten A liegt eine Sechzehntelpause vor dem tiefen C. Wie wirkt der folgende Aufstieg von C über E zum A, wenn du die Pause einmal ganz still lässt und einmal das erste A hineinklingen lässt?',
      'Beim Aufstieg von E über Gis zum H führt der letzte Saitenwechsel auf die leere H-Saite. Wie verändert sich die Betonung, wenn du das Gis im ersten Bund der G-Saite hervorhebst und das H sehr weich anschlägst?'
    ],
    bach: [
      'Die tiefsten Töne der vier Takte ergeben die Folge C, C, H und C. Wenn du diese Töne mit dem Daumen etwas hervorhebst, kannst du die Bewegung im Bass auch unter den schnellen Sechzehnteln verfolgen.',
      'Im ersten Takt kommt die Gruppe G, C und E zweimal direkt hintereinander. Eine etwas leisere zweite Dreiergruppe klingt wie eine Antwort. Wie deutlich bleibt die Wiederholung, wenn alle sechs Anschläge gleich weit auseinanderliegen?',
      'Ganz oben hörst du im Verlauf der vier Takte E, F, F und E. Das F liegt im ersten Bund der hohen E-Saite. Wie ähnlich klingen die Spitzentöne, wenn du das offene E etwas weiter über dem Griffbrett anschlägst?'
    ],
    kiesel: [
      'Gleich am Anfang teilen sich das tiefe E und das G den ersten Schlag im Verhältnis drei zu eins. Wenn das G nur einen kurzen Impuls bekommt, hörst du das H auf der Zwei besonders deutlich.',
      'Das erste D setzt zwischen der Zwei und der Drei ein und klingt einen ganzen Schlag. Wenn dein Fuß die Drei markiert, hörst du sie mitten im gehaltenen D. Wie wirkt danach der Einsatz des E auf der nächsten Achtel?',
      'Im vierten Takt führt der Abstieg von H über A und G in eine Achtelpause. Ein Finger der Anschlaghand kann die leere G-Saite dort stoppen. Wie klar hebt sich das folgende E aus der Stille ab?'
    ],
    licht: [
      'Die ersten drei Takte beginnen auf A, H und C und haben denselben Rhythmus. Wenn du nur die drei Anfangstöne etwas kräftiger spielst, hörst du den Aufstieg im Bass unter den schnellen Saitenwechseln.',
      'Im vierten Takt trennt eine Sechzehntelpause das C vom H. Beide liegen auf der H-Saite. Ein Finger der Anschlaghand kann sie vor dem Lösen des Griffs berühren, damit das offene H erst nach der Pause erklingt.',
      'Im fünften Takt führt das hohe E über ein kurzes G zum Fis. Wie klingt die Wendung mit einem Abziehen vom dritten zum zweiten Bund? Bei gleich lautem Fis lässt sich der weichere Tonanfang gut mit einem neuen Anschlag vergleichen.'
    ],
    own: [
      'Welche Note deiner Melodie würdest du beim Singen am stärksten betonen? Wenn du diesen Akzent beim zweiten Durchgang um einen Ton verschiebst, hörst du, ob dieselbe Folge plötzlich in andere Gruppen zerfällt.',
      'Bei zwei aufeinanderfolgenden Tönen kannst du die Länge des ersten variieren. Wie kurz darf er werden, bevor du zwischen den beiden Anschlägen eine Pause hörst? Der zweite Einsatz bleibt dabei an seinem Platz.',
      'Eine kurze Stelle lässt sich einmal nah am Steg und einmal über dem Griffbrett spielen. Wenn du die Lautstärke beider Fassungen angleichst, hörst du besonders am Anfang jedes Tons, wie sich der Anteil der hellen Obertöne verändert.'
    ]
  };

  // Additive Saitensynthese. Je höher der Teilton, desto kürzer klingt er aus.
  // Zweipolige Rekursion spart trigonometrische Funktionen pro Sample.
  const banks = new WeakMap();
  function stringBuffer(ctx, midi, seconds) {
    if (!banks.has(ctx)) banks.set(ctx, new Map());
    const bank = banks.get(ctx);
    const cached = bank.get(midi);
    if (cached && cached.duration >= seconds) return cached;
    const rate = ctx.sampleRate;
    const size = Math.ceil(rate * Math.max(1.5, Math.ceil(seconds * 2) / 2));
    const buffer = ctx.createBuffer(1, size, rate);
    const data = buffer.getChannelData(0);
    const f = 440 * 2 ** ((midi - 69) / 12);
    const pick = Math.PI * (0.176 + 0.003 * (midi % 6));
    for (let k = 1; k <= 20; k++) {
      const hz = f * k * Math.sqrt(1 + 0.000022 * (k*k - 1));
      if (hz >= rate * 0.44) break;
      const omega = 2 * Math.PI * hz / rate;
      const decay = 0.95 + 0.26 * (k - 1) + hz * 0.00045;
      const loss = Math.exp(-decay / rate);
      const coeff = 2 * loss * Math.cos(omega);
      const body = 1 + 0.22 * Math.exp(-(((hz - 250) / 140) ** 2));
      const a = body * Math.sin(k * pick) / Math.sin(pick) / k ** 1.48;
      const phase = 0.42 * Math.log(k) + Math.atan((hz - 205) / 95);
      let prev = a * Math.cos(phase - omega) / loss;
      let now = a * Math.cos(phase);
      const limit = Math.min(size, Math.ceil(rate * 8 / decay));
      for (let i = 0; i < limit; i++) {
        data[i] += now;
        const next = coeff * now - loss * loss * prev;
        prev = now;
        now = next;
      }
    }

    // Kurzes, gefiltertes Anschlagsgeräusch mit deterministischer Anregung.
    let seed = 13891 + midi, noise = 0, peak = 0;
    for (let i = 0; i < size; i++) {
      if (i < 0.026 * rate) {
        seed = Math.imul(seed, 1664525) + 1013904223 | 0;
        noise = 0.52 * noise + 0.48 * seed / 2147483648;
        data[i] += 0.36 * noise * Math.exp(-i * 210 / rate);
      }
      data[i] *= Math.min(1, i / (rate * 0.002));
      peak = Math.max(peak, Math.abs(data[i]));
    }
    const scale = 0.63 / Math.max(peak, 0.01);
    for (let i = 0; i < size; i++) data[i] *= scale;
    bank.set(midi, buffer);
    return buffer;
  }

  function play(ctx, outputNode, midi, startTime, duration) {
    if (!Number.isFinite(midi) || midi < 0 || midi > 127 ||
        !Number.isFinite(startTime) || !Number.isFinite(duration) || duration <= 0) {
      throw new RangeError('Ungültiger Ton oder ungültige Spielzeit');
    }
    const start = Math.max(ctx.currentTime, startTime);
    const length = Math.min(duration, 8);
    const source = ctx.createBufferSource();
    source.buffer = stringBuffer(ctx, midi, length);
    const gate = ctx.createGain();
    const end = start + length;
    gate.gain.setValueAtTime(1, end - Math.min(0.055, length * 0.35));
    gate.gain.linearRampToValueAtTime(0, end);
    source.connect(gate);
    gate.connect(outputNode);
    source.start(start);
    source.stop(end);
    return source;
  }
  globalThis.BeatGuitar = {play};
})();
