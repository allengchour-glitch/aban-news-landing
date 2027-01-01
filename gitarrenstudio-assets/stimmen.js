/* Lokale, einstimmige Tonhöhenmessung. Erst start() fragt nach dem Mikrofon.
   Keine Aufnahme, kein Abspielen, kein Netzwerk. Die App darf stream() mitbenutzen. */
(function (root) {
  'use strict';

  const midi = [40, 45, 50, 55, 59, 64];
  const notes = ['E', 'A', 'D', 'G', 'H', 'e'];
  let active = null;

  function detector(rate, size, obergrenze=510) {
    // Etwa 85 ms, auch bei 44,1/48/96 kHz. Dreiecksfilter vor der Dezimation.
    const step = Math.max(1, Math.floor(rate / 10000));
    const sr = rate / step;
    const n = Math.min(Math.floor(size / step) - 1, Math.round(.090 * sr));
    const x = new Float32Array(n);
    const limit = Math.ceil(sr / 64) + 1;
    const corr = new Float64Array(limit + 1);
    let prev = 0, before = 0, smooth = 0, misses = 0;

    function pitch(buf) {
      let mean = 0, power = 0, recent = 0;
      for (let i = 0, k = size - n * step; i < n; ++i, k += step) {
        let sum = step * buf[k];
        for (let j = 1; j < step; ++j) sum += (step - j) * (buf[k-j] + buf[k+j]);
        x[i] = sum / (step * step);
        mean += x[i];
      }
      mean /= n;
      for (let i = 0; i < n; ++i) {
        const v = x[i] -= mean;
        power += v*v;
        if (i >= n*.70) recent += v*v;
      }
      // Ruhige Umgebungen und ausgeklungene Töne ausblenden.
      if (power < n * .0018**2 || recent < power * .014) return 0;

      // Normalisierte Autokorrelation (NSDF). Bei einem sauberen Periodentreffer
      // nähert sich die Korrelation 1, auch bei langsam abklingender Amplitude.
      let energy = 2*power, best = 0;
      corr[0] = 1;
      for (let lag = 1; lag <= limit; ++lag) {
        energy -= x[lag-1]**2 + x[n-lag]**2;
        let dot = 0;
        for (let j = lag; j < n; ++j) dot += x[j]*x[j-lag];
        corr[lag] = 2*dot/energy;
        if (lag > 2 && corr[lag-2] < corr[lag-1] && corr[lag-1] >= corr[lag])
          best = Math.max(best, corr[lag-1]);
      }
      if (best < .76) return 0;
      // Frühesten plausiblen Gipfel wählen. Eine deutlich bessere doppelte
      // oder dreifache Periode korrigiert dominante Obertöne (Handymikrofon).
      let p = 0, quality = 0;
      for (let k = 2; k < limit; ++k) {
        if (corr[k] <= corr[k-1] || corr[k] < corr[k+1]) continue;
        const score = corr[k] + .25*(corr[k+1]-corr[k-1])*(apex(k)-k);
        if (score < best*.91) continue;
        if (!p || (score > quality + .035 && Math.abs(k/p - Math.round(k/p)) < .09)) {
          p = k;
          quality = score;
        }
      }
      if (!p) return 0;
      function apex(k) {
        const curve = 2*corr[k] - corr[k-1] - corr[k+1];
        return k + (curve > 0 ? .5*(corr[k+1]-corr[k-1])/curve : 0);
      }
      // Subsample-Schätzung über mehrere Perioden, auch auf den hohen Saiten.
      const initial = apex(p);
      let sum = initial, weights = 1;
      for (let m = 2; m <= 5; ++m) {
        const k = Math.round(initial*m);
        if (k >= limit) break;
        if (corr[k] > .80 && corr[k] >= corr[k-1] && corr[k] >= corr[k+1]) {
          sum += apex(k);
          weights += m;
        }
      }
      let hz = sr*weights/sum;
      if (hz < 64 || hz > obergrenze+5) return 0;
      // Phasendifferenz des Grundtons zwischen zwei Hann-Fenstern.
      // Ein ganzzahliges Vielfaches der Periode dämpft benachbarte Teiltöne.
      const period = sr/hz;
      const length = Math.round(Math.floor(.68*n/period)*period);
      const shift = n - length;
      let ar=0, ai=0, br=0, bi=0;
      for(let j=0; j<length; ++j) {
        const weight = .5 - .5*Math.cos(2*Math.PI*j/length);
        const angle = 2*Math.PI*j/period;
        const c = weight*Math.cos(angle), d = weight*Math.sin(angle);
        ar += x[j]*c; ai -= x[j]*d;
        br += x[j+shift]*c; bi -= x[j+shift]*d;
      }
      const threshold = .00055 * length*length * power/n;
      if (Math.min(ar*ar+ai*ai,br*br+bi*bi) > threshold) {
        const ph = Math.atan2(bi*ar-br*ai, br*ar+bi*ai) - 2*Math.PI*shift/period;
        const correction = (ph/(2*Math.PI)-Math.round(ph/(2*Math.PI))) * sr/shift;
        if (Math.abs(correction) < .008*hz) hz += correction;
      }
      return hz >= 65 && hz <= obergrenze ? hz : 0;
    }

    return function read(buf) {
      const hz = pitch(buf);
      if (!hz) {
        if (++misses >= 2) prev = before = smooth = 0;
        return null;
      }
      misses = 0;
      // Reelle MIDI-Koordinate, ohne Rundung auf chromatische Töne. Zwei
      // aufeinanderfolgende Messungen bestätigen einen neuen Ton.
      const v = 69 + 12*Math.log2(hz / 440);
      const old = prev, older = before;
      before = old;
      prev = v;
      if (!old || Math.abs(v-old) > .65) return null;
      const middle = older ? Math.max(Math.min(old,v), Math.min(Math.max(old,v),older)) : v;
      smooth = !smooth || Math.abs(smooth-middle) > .42 ? middle : .56*smooth + .44*middle;
      let idx = 0;
      for (let k = 1; k < midi.length; ++k)
        if (Math.abs(smooth-midi[k]) < Math.abs(smooth-midi[idx])) idx = k;
      return {key:'n'+(6-idx), note:notes[idx], hz:440*2**((smooth-69)/12), cents:(smooth-midi[idx])*100};
    };
  }

  // Dieselbe Messung wie für die Tonhöhe, auch wenn noch kein Ton feststeht.
  // Nur den Wechselanteil der letzten 70 ms und die Aussteuerung weitergeben.
  function pegel(buf,rate) {
    const n=Math.min(buf.length,Math.round(.070*rate));
    let summe=0,energie=0,grenze=0;
    for(let i=buf.length-n;i<buf.length;i++){
      const v=buf[i];
      summe+=v;
      energie+=v*v;
      if(Math.abs(v)>=.99)grenze++;
    }
    return {rms:Math.sqrt(Math.max(0,energie/n-(summe/n)**2)),amLimit:grenze>=3};
  }

  function stopTracks(stream) {
    if (stream) for (const track of stream.getTracks()) {
      try { track.stop(); } catch (_) {}
    }
  }

  function stop() {
    const s = active;
    if (!s) return;
    active = null;
    clearTimeout(s.timer);
    document.removeEventListener('visibilitychange', s.hide);
    root.removeEventListener('pagehide', s.hide);
    for (const node of [s.source, s.analyser]) if (node) {
      try { node.disconnect(); } catch (_) {}
    }
    if (s.track && s.ended) s.track.removeEventListener('ended', s.ended);
    stopTracks(s.mic);
    if (s.ctx) {
      try { Promise.resolve(s.ctx.close()).catch(function () {}); } catch (_) {}
    }
    s.resolve(false);
  }

  function message(error) {
    switch (error && error.name) {
      case 'NotAllowedError': case 'SecurityError':
        return 'Mikrofonzugriff blockiert. Erlaube das Mikrofon für diese Seite im Browser und starte erneut.';
      case 'NotFoundError': case 'DevicesNotFoundError':
        return 'Kein Mikrofon gefunden. Verbinde ein Mikrofon und versuche es erneut.';
      case 'NotReadableError': case 'TrackStartError': case 'AbortError':
        return 'Das Mikrofon ist nicht verfügbar. Schließe andere Audio-Apps und versuche es erneut.';
      default:
        return 'Mikrofon konnte nicht gestartet werden. Öffne die Seite direkt in Safari, Chrome oder Firefox und versuche es erneut.';
    }
  }

  function start(onPitch, onError, optionen) {
    stop();
    return new Promise(function (resolve) {
      const s = active = {resolve};
      function fail(text) {
        if (active !== s) return;
        stop();
        if (typeof onError === 'function') onError(text);
      }
      s.hide = function (e) {
        if (e.type === 'pagehide' || document.hidden)
          fail('Mikrofon beim Verlassen der Seite ausgeschaltet. Zum Fortsetzen erneut starten.');
      };
      document.addEventListener('visibilitychange', s.hide);
      root.addEventListener('pagehide', s.hide);
      try {
        if (root.isSecureContext === false)
          return fail('Für das Mikrofon ist eine sichere Verbindung nötig. Öffne die Seite über HTTPS oder localhost.');
        const Audio = root.AudioContext || root.webkitAudioContext;
        const devices = root.navigator.mediaDevices;
        if (!Audio || !devices || !devices.getUserMedia)
          return fail('Dieser Browser unterstützt das Mikrofon hier nicht. Öffne die Seite direkt in Safari, Chrome oder Firefox.');
        // Beides im Klick-Handler beginnen. Keine Verarbeitung vor der Freigabe.
        const ctx = s.ctx = new Audio();
        const resume = ctx.resume ? Promise.resolve(ctx.resume()) : Promise.resolve();
        resume.catch(function (e) { fail(message(e)); });
        const request = devices.getUserMedia({video:false, audio:{
          channelCount:1, echoCancellation:false, autoGainControl:false, noiseSuppression:false
        }});
        Promise.resolve(request).then(function (mic) {
          if (active !== s) { stopTracks(mic); return; }
          s.mic = mic;
          const track = mic.getAudioTracks()[0];
          if (!track || track.readyState === 'ended') return fail(message({name:'NotFoundError'}));
          s.track = track;
          s.ended = function () {
            fail('Die Mikrofonverbindung wurde getrennt. Bitte erneut starten.');
          };
          track.addEventListener('ended', s.ended, {once:true});
          const analyser = s.analyser = ctx.createAnalyser();
          const rate = ctx.sampleRate;
          analyser.fftSize = Math.min(32768, 2**Math.ceil(Math.log2(rate*.076)));
          const values = new Float32Array(analyser.fftSize);
          // Die Etüden reichen über den siebten Bund der hohen e-Saite hinaus.
          const detect = detector(rate, values.length, optionen?.hoheToene===true ? 700 : 510);
          s.source = ctx.createMediaStreamSource(mic);
          s.source.connect(analyser); // Kein Anschluss an Lautsprecher.
          function tick() {
            if (active !== s) return;
            try {
              analyser.getFloatTimeDomainData(values);
            } catch (error) { fail(message(error)); return; }
            if (active === s) s.timer = setTimeout(tick, 40);
            if (typeof onPitch !== 'function') return;
            const ton=detect(values);
            if (optionen?.pegel===true) onPitch(ton,pegel(values,rate));
            else onPitch(ton);
          }
          if (ctx.state === 'suspended' && ctx.resume) return ctx.resume().then(ready);
          return resume.then(ready);
          function ready() {
            if (active !== s) return;
            resolve(true);
            s.timer = setTimeout(tick, 40);
          }
        }).catch(function (e) { fail(message(e)); });
      } catch (e) { fail(message(e)); }
    });
  }

  root.Tuner = Object.freeze({start, stop, detector, stream:function () { return active && active.mic || null; }});
})(window);
