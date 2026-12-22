/* Tempel der Zwei · Kampagne: Geräusche aus dem Synthesizer, Musik aus der vorhandenen Tempel-Spur. */
(function (root) {
  "use strict";
  var ac, aus, rausch, musik, an = true, K = {};
  function start() {
    if (ac) { if (ac.state === "suspended") ac.resume(); return; }
    var C = root.AudioContext || root.webkitAudioContext; if (!C) return; ac = new C(); aus = ac.createGain(); aus.gain.value = 0.5; var k = ac.createDynamicsCompressor(); aus.connect(k); k.connect(ac.destination);
    rausch = ac.createBuffer(1, ac.sampleRate, ac.sampleRate); var d = rausch.getChannelData(0); for (var i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  }
  function ton(f, dauer, v, art, f2, spaeter) { if (!ac || !an) return; var t = ac.currentTime + (spaeter || 0), o = ac.createOscillator(), g = ac.createGain(); o.type = art || "sine"; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + dauer); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v || 0.2, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0001, t + dauer); o.connect(g); g.connect(aus); o.start(t); o.stop(t + dauer + 0.02); }
  function wind(dauer, v, von, bis, art, spaeter) { if (!ac || !an) return; var t = ac.currentTime + (spaeter || 0), s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = rausch; s.loop = true; f.type = art || "bandpass"; f.Q.value = 1.1; f.frequency.setValueAtTime(von, t); f.frequency.exponentialRampToValueAtTime(bis, t + dauer); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + Math.min(0.05, dauer / 4)); g.gain.exponentialRampToValueAtTime(0.0001, t + dauer); s.connect(f); f.connect(g); g.connect(aus); s.start(t); s.stop(t + dauer); }
  function akkord(l, v, s) { l.forEach(function (f, i) { ton(f, 1.1, v || 0.11, "triangle", 0, i * (s === undefined ? 0.07 : s)); }); }
  var E = {
    wurf: function () { wind(0.8, 0.5, 300, 2600); ton(180, 0.7, 0.18, "sine", 720); },
    land: function () { ton(130, 0.3, 0.5, "sine", 42); wind(0.3, 0.35, 900, 160, "lowpass"); },
    five: function () { wind(0.09, 0.8, 1800, 900, "bandpass", 0.2); akkord([784, 988, 1319], 0.09, 0.04); },
    vines: function () { wind(0.7, 0.45, 500, 1800); }, ice: function () { wind(0.5, 0.35, 3800, 1200); ton(1900, 0.25, 0.08, "sine", 900); }, crust: function () { wind(0.9, 0.45, 5200, 1400, "highpass"); }, seed: function () { [330, 415, 494, 622].forEach(function (f, i) { ton(f, 0.35, 0.12, "triangle", f * 1.06, i * 0.1); }); },
    altar: function (e) { wind(0.8, 0.45, e.i ? 1200 : 400, e.i ? 3400 : 1500); akkord([220, 330, 440], 0.12, 0.05); }, kessel: function (e) { wind(0.6, 0.4, e.i ? 1500 : 350, e.i ? 700 : 1100); }, dampf: function () { wind(1.6, 0.6, 1200, 6500, "highpass"); akkord([262, 330, 392, 523, 659], 0.11, 0.12); },
    lever: function () { ton(210, 0.12, 0.25, "square", 120); ton(420, 0.2, 0.12, "triangle", 0, 0.1); }, timer: function () { ton(660, 0.12, 0.2, "square", 700); }, mirror: function () { ton(1250, 0.35, 0.09, "sine", 1700); ton(300, 0.1, 0.15, "triangle"); },
    gong: function () { [196, 293, 466, 702].forEach(function (f, i) { ton(f, 1.8 - i * 0.3, 0.17 / (i + 1), "sine", f * 0.985); }); }, gongs: function () { akkord([392, 494, 587, 784], 0.13, 0.09); },
    seal: function () { akkord([330, 440, 554, 659], 0.12, 0.08); }, lit: function () { akkord([659, 831, 988, 1319], 0.09, 0.06); }, open: function () { wind(0.5, 0.4, 260, 90, "lowpass"); ton(74, 0.45, 0.3, "sine", 50); }, close: function () { ton(90, 0.25, 0.35, "sine", 48); },
    push: function () { wind(0.28, 0.4, 260, 150, "lowpass"); }, sink: function () { ton(110, 0.6, 0.4, "sine", 40); wind(0.7, 0.4, 900, 250, "lowpass", 0.15); }, hit: function () { ton(420, 0.5, 0.2, "sawtooth", 80); wind(0.35, 0.3, 1400, 200); }, zurueck: function () { ton(300, 0.25, 0.14, "triangle", 180); }, timeout: function () { ton(240, 0.2, 0.16, "square", 180); },
    shard: function () { [988, 1319, 1760].forEach(function (f, i) { ton(f, 0.4, 0.1, "sine", 0, i * 0.06); }); }, win: function () { [262, 330, 392, 523, 659, 784, 1047].forEach(function (f, i) { ton(f, 1.4, 0.12, "triangle", 0, i * 0.11); }); }, nein: function () { ton(160, 0.14, 0.18, "square", 130); }, tick: function () { ton(900, 0.04, 0.09, "square"); }, wechsel: function () { ton(520, 0.1, 0.1, "triangle", 760); }, klick: function () { ton(440, 0.06, 0.08, "triangle", 560); }, stern: function (e) { ton([784, 988, 1175][e.n], 0.5, 0.15, "triangle"); }
  };
  K.spiel = function (n, e) { if (E[n]) E[n](e || {}); };
  function versuch() { if (musik && an && !document.hidden) musik.play().catch(function () {}); }
  K.wecken = function () { start(); if (!musik) { musik = new Audio("/audio/neon-zusammen.mp3"); musik.loop = true; musik.volume = 0.2; musik.preload = "none"; } versuch(); };
  K.an = function (x) { an = x; if (musik) { if (x) versuch(); else musik.pause(); } };
  document.addEventListener("visibilitychange", function () { if (musik) { if (document.hidden) musik.pause(); else versuch(); } if (ac) { if (document.hidden) ac.suspend(); else ac.resume(); } });
  root.TempelKlang = K;
})(window);
