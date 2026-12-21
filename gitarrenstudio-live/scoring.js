// Ein Durchlauf einer einstimmigen Melodie. Noten und songTime liegen auf
// derselben Zeitachse wie die Originaldatei. Bei einem Sprung, Neustart oder
// Tempowechsel eine neue Instanz verwenden. Auch stille Frames als null senden.
(() => {
  'use strict';

  const EPS = 1e-8;
  const median = values => {
    const sorted = values.slice().sort((a, b) => a - b);
    const mid = sorted.length >> 1;
    return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
  };
  const roundedMedian = values => values.length ? Math.round(median(values)) || 0 : null;

  class BeatScore {
    constructor(notes = [], rate = 1) {
      if (!Number.isFinite(rate) || rate < .5 || rate > 1.25) {
        throw new RangeError('Tempo muss zwischen 0,5 und 1,25 liegen.');
      }
      this.rate = rate;
      // Alle Toleranzen sind reale Sekunden, auch bei halbem Tempo.
      this.goals = notes.map(({time, duration, midi}, index) => {
        if (![time, duration, midi].every(Number.isFinite) || duration <= 0 ||
            time < 0 || midi < 0 || midi > 127) throw new RangeError('Ungültige Zielnote.');
        return {index, start: time / rate, duration: duration / rate, midi};
      }).sort((a, b) => a.start - b.start);
      this.goals.forEach((goal, i, goals) => {
        const previous = goals[i - 1]?.start ?? -Infinity;
        const next = goals[i + 1]?.start ?? Infinity;
        // Höchstens 80 ms Vorgriff. Bei schnellen Folgen die Zeitfenster
        // spätestens in der Mitte zwischen zwei benachbarten Starts trennen.
        goal.open = Math.max(goal.start - .080, (previous + goal.start) / 2);
        goal.close = Math.min(goal.start + Math.max(.16, Math.min(.45, goal.duration + .04)),
                              Math.max(next - .080, (goal.start + next) / 2));
        goal.simultaneous = goal.start === previous || goal.start === next;
      });
      this.cursor = -1;
      this.lastFrame = this.lastTone = -Infinity;
      this.active = null;
      this.candidate = [];
    }

    // Nur die Einsatzzeit entscheidet, welche Note geprüft wird. Ein falscher
    // Ton darf nicht nachträglich einer späteren passenden Note zugutekommen.
    _begin() {
      const onset = this.candidate[0].time;
      const pitches = this.candidate.map(f => f.pitch);
      this.candidate.length = 0;
      const center = median(pitches);
      this.active = {center};
      while (this.cursor + 1 < this.goals.length &&
             this.goals[this.cursor + 1].open <= onset + EPS) this.cursor++;
      const goal = this.goals[this.cursor];
      if (!goal || goal.simultaneous || goal.pitches || onset > goal.close + EPS) return;
      goal.onset = onset;
      goal.pitches = pitches;
      goal.center = center;
      this.active.goal = goal;
    }

    push(songTime, midi) {
      const time = songTime / this.rate;
      if (!Number.isFinite(songTime) || time <= this.lastFrame) return;
      this.lastFrame = time;
      if (!Number.isFinite(midi) || midi <= 0 || midi > 127) {
        this.candidate.length = 0;
        return;
      }
      const gap = time - this.lastTone;
      this.lastTone = time;
      if (gap > .055) this.candidate.length = 0;
      // Ein kurzer Aussetzer im Tonhöhen-Detektor ist kein neuer Anschlag.
      // Ohne mindestens 80 ms Lücke oder stabilen Tonhöhenwechsel lässt sich
      // eine Wiederholung anhand der Tonhöhe allein nicht belegen.
      if (gap >= .080 - EPS) this.active = null;
      if (this.active && Math.abs(midi - this.active.center) < .50) {
        this.candidate.length = 0;
        const goal = this.active.goal;
        // Der Median der ersten stabilen halben Sekunde begrenzt den Einfluss
        // von Einschwingvorgang, Ausklang und einzelnen Ausreißern.
        if (goal && time <= goal.onset + .5 && time <= goal.start + goal.duration &&
            goal.pitches.length < 32) {
          goal.pitches.push(midi);
          goal.center = median(goal.pitches);
        }
        return;
      }

      // Mindestens drei Messungen über 65 ms, höchstens 40 Cent Spannweite.
      // Nach einem Ausreißer kann der stabile Rest der Tonfolge weiterzählen.
      const frames = this.candidate;
      frames.push({time, pitch: midi});
      const outlier = frames.findLastIndex(f => Math.abs(midi - f.pitch) > .40 + EPS);
      if (outlier >= 0) frames.splice(0, outlier + 1);
      if (frames.length >= 3 && time - frames[0].time >= .065 - EPS) this._begin();
    }

    state(songTime, final = false) {
      const time = songTime / this.rate;
      const results = new Array(this.goals.length).fill('pending');
      const cents = [], offsets = [];
      let total = 0, attempts = 0;
      for (const goal of this.goals) {
        if (!final && goal.start > time + EPS) break;
        total++;
        if (!goal.pitches) {
          // Reserviere Zeit für die Bestätigung eines späten Einsatzes.
          if (final || time > goal.close + .12) results[goal.index] = 'unknown';
          continue;
        }
        attempts++;
        const error = Math.abs(goal.center - goal.midi) * 100;
        // Nächster Halbton, keine Oktavfaltung. Timing und Intonation werden
        // separat ausgewiesen und erzeugen keine zusätzlichen Versuche.
        if (error < 50 - EPS) {
          results[goal.index] = 'hit';
          cents.push(error);
          // Erstes stabiles Fenster, keine Korrektur der Geräte-/Mikrofonlatenz.
          offsets.push((goal.onset - goal.start) * 1000);
        } else results[goal.index] = 'wrong';
      }
      const hits = cents.length;
      return {hits, total, attempts, accuracy: attempts ? Math.round(100 * hits / attempts) : null,
              cent: roundedMedian(cents), ms: roundedMedian(offsets), results};
    }
  }

  globalThis.BeatScore = BeatScore;
})();
