// Standard-MIDI-Dateien mit gemeinsamem Viertelpuls (Format 0 und 1).
(() => {
  'use strict';

  const MAX_BYTES = 4 * 1024 * 1024, MAX_EVENTS = 250000;
  const MAX_SECONDS = 180, MAX_NOTES = 5000;

  function invalid() {
    throw new Error('Die MIDI-Datei ist beschädigt oder unvollständig.');
  }

  function read(buffer) {
    if (!(buffer instanceof ArrayBuffer) || buffer.byteLength < 14) invalid();
    if (buffer.byteLength > MAX_BYTES) throw new Error('MIDI-Dateien dürfen höchstens 4 MiB groß sein.');
    const bytes = new Uint8Array(buffer);
    let pos = 0, end = bytes.length;
    const events = [];
    let total = 0, count = 0;

    function byte() {
      if (pos >= end) invalid();
      return bytes[pos++];
    }
    function data() {
      const value = byte();
      if (value >= 128) invalid();
      return value;
    }
    function number(size) {
      let value = 0;
      for (let i = 0; i < size; i++) value = value * 256 + byte();
      return value;
    }
    function variable() {
      let value = 0;
      for (let i = 0; i < 4; i++) {
        const b = byte();
        value = value * 128 + (b & 127);
        if (b < 128) return value;
      }
      invalid();
    }
    function chunk(name) {
      end = bytes.length;
      if (String.fromCharCode(byte(), byte(), byte(), byte()) !== name) invalid();
      const length = number(4);
      end = pos + length;
      if (end > bytes.length) invalid();
    }

    function track(index) {
      chunk('MTrk');
      let tick = 0, running = 0;
      while (pos < end) {
        if (++count > MAX_EVENTS) throw new Error('Die MIDI-Datei enthält zu viele Ereignisse.');
        tick += variable();
        if (bytes[pos] >= 128) running = byte();
        if (!running) invalid();
        const status = running;
        if (status >= 0xf0) {
          running = 0;
          if (status !== 0xff && status !== 0xf0 && status !== 0xf7) invalid();
          const type = status === 0xff ? data() : null;
          const size = variable();
          if (pos + size > end) invalid();
          if (type === 0x2f) {
            if (size || pos !== end) invalid();
            return;
          }
          if (type === 0x51) {
            if (size !== 3) invalid();
            const tempo = number(3);
            if (!tempo) invalid();
            events.push({tick, tempo});
          } else pos += size;
          continue;
        }

        const kind = status >> 4, channel = status & 15;
        const midi = data();
        if (kind === 12 || kind === 13) continue;
        const velocity = data();
        if (kind !== 8 && kind !== 9) continue;
        const on = kind === 9 && velocity > 0;
        if (on) total++;
        if (channel === 9 || midi < 40 || midi > 84) continue;
        const key = (index * 16 + channel) * 128 + midi;
        events.push({tick, key, midi, on});
      }
      invalid(); // Fehlendes Spurende
    }

    chunk('MThd');
    const format = number(2), tracks = number(2), ppq = number(2);
    if (format > 1) throw new Error('Bitte eine MIDI-Datei im Format 0 oder 1 wählen.');
    if (!tracks || (format === 0 && tracks !== 1) || !ppq) invalid();
    if (tracks > 128) throw new Error('Die MIDI-Datei darf höchstens 128 Spuren enthalten.');
    if (ppq & 0x8000) throw new Error('Bitte MIDI mit Viertelpuls (PPQ) statt SMPTE exportieren.');
    pos = end;
    for (let i = 0; i < tracks; i++) track(i);
    if (pos !== bytes.length) invalid();
    return melody(events, ppq, total);
  }

  function melody(events, ppq, total) {
    const active = new Map(), candidates = [];
    let tempo = 500000, bpm = 120, tick = 0, elapsed = 0;
    // Erst alle Spuren zusammenführen. Auch innerhalb einer gehaltenen Note
    // kann sich das Tempo ändern. Bis zur Umrechnung ganzzahlig rechnen.
    events.sort((a, b) => a.tick - b.tick);
    for (const event of events) {
      elapsed += (event.tick - tick) * tempo;
      tick = event.tick;
      if (event.tempo) {
        tempo = event.tempo;
        if (!tick) bpm = Math.round(60000000 / tempo);
        continue;
      }
      const time = Math.min(MAX_SECONDS, elapsed / (ppq * 1000000));
      const {key, midi, on} = event;
      const held = active.get(key);
      // Überlappende Anschläge gleicher Tonhöhe in Anschlagsfolge beenden.
      if (on) {
        if (time >= MAX_SECONDS) continue;
        if (held) held.starts.push(time);
        else active.set(key, {starts: [time], next: 0});
      } else if (held) {
        const start = held.starts[held.next++];
        if (held.next === held.starts.length) active.delete(key);
        if (time > start) candidates.push({time: start, end: time, midi});
      }
    }

    const notes = [];
    let previousEnd = 0;
    candidates.sort((a, b) => a.time - b.time || b.midi - a.midi || b.end - a.end);
    for (const {time, end, midi} of candidates) {
      if (time < previousEnd) {
        const prev = notes[notes.length - 1];
        // Leicht versetzte Akkordtöne zusammenfassen. Ein kurzer Überhang
        // beim Legato soll den nächsten absteigenden Melodieton nicht löschen.
        if (time - prev.time < .03) {
          if (prev.midi >= midi) continue;
          notes.pop();
        } else {
          if (prev.midi > midi && previousEnd - time > .03) continue;
          prev.duration = time - prev.time;
        }
      }
      notes.push({time, duration: end - time, midi});
      previousEnd = end;
      if (notes.length > MAX_NOTES) throw new Error('Die Melodie enthält mehr als 5000 Übenoten.');
    }
    if (!notes.length) throw new Error('Keine spielbaren Gitarrentöne (E2 bis C6) in den ersten 3 Minuten.');
    return {notes, bpm, removed: total - notes.length};
  }

  globalThis.BeatMidi = Object.freeze({read});
})();
