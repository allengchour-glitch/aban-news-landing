// Einstimmige Gitarrenmelodien aus lokal dekodierten Mono-Samples.
// Mehrere Stimmen oder ein fehlender Grundton können die Schätzung verhindern.
(() => {
  'use strict';
  const TAU = Math.PI * 2;
  const MAX_SECONDS = 180;
  const WINDOW = .084, HOP = .020;
  const validRate = sr => Number.isFinite(sr) && sr >= 8000 && sr <= 384000;

  function analyzer(sr, length) {
    const stride = Math.max(1, Math.floor(sr / 8200));
    const rate = sr / stride;
    const size = 2 * Math.floor((length - stride + 1) / (2 * stride));
    if (size < rate * .016) return () => null;
    const samples = new Float64Array(size);
    const half = size / 2;
    const win = Float64Array.from({length: half}, (_, i) => .5 - .5 * Math.cos(TAU * i / half));
    const maxLag = Math.min(Math.ceil(rate / 78) + 1, half - 1);
    const minLag = Math.floor(rate / 1080);
    const diff = new Float64Array(maxLag + 1);
    const norm = new Float64Array(maxLag + 1);

    function prepare(input, start) {
      // Zwei gleitende Mittelwerte vor der Abtastratenreduktion.
      let mean = 0;
      for (let i = 0, base = start; i < size; i++, base += stride) {
        let v = input[base + stride - 1] * stride;
        for (let j = 1; j < stride; j++) {
          v += j * (input[base + j - 1] + input[base + 2 * stride - j - 1]);
        }
        samples[i] = v / (stride * stride);
        mean += samples[i];
      }
      mean /= size;
      let early = 0, late = 0;
      for (let i = 0; i < half; i++) {
        samples[i] -= mean;
        samples[i + half] -= mean;
        early += samples[i] ** 2;
        late += samples[i + half] ** 2;
      }
      // Der kurze, tonale Nachklang eines Kicks ist kein gehaltener Ton.
      if (late < early * Math.min(.65, Math.exp(-20 * half / rate))) return 0;
      return Math.sqrt((early + late) / size);
    }

    function period() {
      // YIN, alle Verzögerungen über dieselbe Zahl von Samples.
      const width = size - maxLag;
      let total = 0;
      norm[0] = 1;
      for (let lag = 1; lag <= maxLag; lag++) {
        let sum = 0;
        for (let j = 0; j < width; j++) {
          const d = samples[j] - samples[j + lag];
          sum += d * d;
        }
        total += sum;
        diff[lag] = sum;
        norm[lag] = total ? lag * sum / total : 1;
      }
      let k = minLag;
      while (k < maxLag && !(norm[k] < .17 && norm[k] <= norm[k-1] && norm[k] < norm[k+1])) k++;
      if (k >= maxLag) return null;
      // Bei starker Oktave auch die doppelte Periodenlänge prüfen.
      for (let i = 2 * k - 1; i <= Math.min(2 * k + 1, maxLag - 1); i++) {
        if (k >= 15 && norm[k] > .06 && norm[i] < .18 * norm[k] && norm[i] <= norm[i-1] && norm[i] < norm[i+1]) {
          k = i;
          break;
        }
      }
      const curvature = diff[k-1] - 2 * diff[k] + diff[k+1];
      const delta = curvature > 0 ? .5 * (diff[k-1] - diff[k+1]) / curvature : 0;
      return {hz: rate / (k + delta), quality: 1 - norm[k]};
    }

    function partial(hz) {
      // Amplitude und Phasenfortschritt in zwei Hann-Fenstern. Ein bloßer
      // gemeinsamer Frequenzteiler ist noch kein hörbarer Gitarrenton.
      const angle = TAU * hz / rate;
      const c = Math.cos(angle), s = Math.sin(angle);
      let x = 1, y = 0, ax = 0, ay = 0, bx = 0, by = 0;
      for (let j = 0; j < half; j++) {
        const a = samples[j] * win[j], b = samples[j + half] * win[j];
        ax += x * a; ay += y * a;
        bx += x * b; by += y * b;
        const next = x * c - y * s;
        y = x * s + y * c;
        x = next;
      }
      const advance = Math.atan2(ay * bx - ax * by, ax * bx + ay * by) - angle * half;
      const offset = Math.atan2(Math.sin(advance), Math.cos(advance)) * rate / (TAU * half);
      return {power: ax * ax + ay * ay + bx * bx + by * by, offset};
    }

    return function measure(input, start) {
      const level = prepare(input, start);
      if (!(level > .001)) return null;
      const candidate = period();
      if (!candidate || candidate.hz * size / rate < 3.2) return null;
      const fundamental = partial(candidate.hz);
      let power = 0;
      for (let i = 0; i < half; i++) {
        power += win[i] * (samples[i] ** 2 + samples[i + half] ** 2);
      }
      const scale = 4 / (half * power);
      if (fundamental.power * scale < .065 ||
          Math.abs(fundamental.offset) > Math.max(1.8, .018 * candidate.hz)) return null;
      const hz = candidate.hz + fundamental.offset;
      const midi = 69 + 12 * Math.log2(hz / 440);
      if (!(midi >= 39.5 && midi < 84.5)) return null;
      let tonal = partial(hz).power * scale;
      for (let h = 2; h <= 6 && h * hz < rate * .48 && tonal < .9; h++) {
        tonal += partial(h * hz).power * scale;
      }
      if (tonal < .82) return null;
      return {midi, level, confidence: Math.min(candidate.quality, tonal)};
    };
  }

  function pitch(frame, sr) {
    if (!validRate(sr) || !frame || !frame.length) return null;
    const length = Math.min(frame.length, Math.round(sr * WINDOW));
    const hit = analyzer(sr, length)(frame, frame.length - length);
    return hit ? hit.midi : null;
  }

  function events(frames, duration, step) {
    const notes = [];
    let group = null;
    function flush() {
      if (!group || group.count < 3) return;
      const start = Math.max(0, group.first * step + WINDOW * .2);
      const end = Math.min(duration, group.last * step + WINDOW * .8);
      const previous = notes[notes.length - 1];
      if (previous && previous.time + previous.duration > start) {
        previous.duration = start - previous.time;
      }
      notes.push({time: start, duration: end - start, midi: group.note,
        confidence: group.total / group.count});
    }
    for (let i = 0; i < frames.length; i++) {
      const f = frames[i];
      if (!f || Math.abs(Math.round(f.midi) - f.midi) > .45) continue;
      const note = Math.round(f.midi);
      // Eine einzelne unsichere Messung unterbricht keinen gehaltenen Ton.
      if (!group || i - group.last > 2 || group.note !== note ||
          (group.count >= 4 && f.level > group.level * 2.4)) {
        flush();
        group = {first: i, count: 0, note, total: 0};
      }
      group.last = i;
      group.level = f.level;
      group.total += f.confidence;
      group.count++;
    }
    flush();
    return notes;
  }

  function check(signal) {
    if (signal && signal.aborted) {
      const error = new Error('Analyse abgebrochen.');
      error.name = 'AbortError';
      throw error;
    }
  }

  async function analyze(mono, sampleRate, onProgress, signal) {
    check(signal);
    if (!mono || !Number.isSafeInteger(mono.length) || !validRate(sampleRate)) {
      throw new TypeError('Mono-Audiodaten und gültige Abtastrate erforderlich.');
    }
    const progress = typeof onProgress === 'function' ? onProgress : () => {};
    const length = Math.min(mono.length, Math.floor(sampleRate * MAX_SECONDS));
    const width = Math.round(sampleRate * WINDOW);
    const hop = Math.round(sampleRate * HOP);
    const measure = analyzer(sampleRate, width);
    const frames = [];
    progress(0);
    check(signal);
    let last = Date.now();
    for (let i = 0; i + width <= length; i += hop) {
      frames.push(measure(mono, i));
      if (Date.now() - last >= 10) {
        progress((i + hop) / length);
        await new Promise(resolve => setTimeout(resolve, 0));
        check(signal);
        last = Date.now();
      }
    }
    check(signal);
    const result = events(frames, length / sampleRate, hop / sampleRate);
    progress(1);
    return result;
  }

  globalThis.BeatNotes = Object.freeze({analyze, pitch});
})();
