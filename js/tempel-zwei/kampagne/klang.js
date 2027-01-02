/* Tempel der Zwei · Kampagne: Klang. Aufgenommene Effekte (eine Datei, viele Ausschnitte) und eigene Orchestermusik je Welt.
   Beides baut spiele-dev/tempel-zwei/kampagne/ton-bauen.py; der Plan unten ist dessen Ausgabe. */
(function (root) {
  "use strict";
  var PLAN = {"wurf":[0.1,2.078],"land":[2.298,0.726],"five":[3.144,1.655],"vines":[4.919,1.332],"ice":[6.371,1.156],"crust":[7.647,1.558],"seed":[9.325,2.2],"altar0":[11.645,2.779],"altar1":[14.544,2.495],"kessel0":[17.159,1.686],"kessel1":[18.965,1.383],"dampf":[20.468,3.6],"lever":[24.188,0.888],"timer":[25.196,1.139],"mirror":[26.454,1.674],"gong":[28.249,3.187],"gongs":[31.556,3.942],"seal":[35.617,3.0],"lit":[38.737,1.902],"open":[40.759,2.2],"close":[43.079,2.125],"push":[45.325,1.809],"sink":[47.253,1.767],"hit":[49.14,2.2],"zurueck":[51.46,0.886],"timeout":[52.466,1.311],"shard0":[53.897,1.838],"shard1":[55.855,1.945],"shard2":[57.92,2.051],"win":[60.091,5.067],"nein":[65.279,0.484],"tick":[65.883,0.063],"klick":[66.066,0.408],"wechsel0":[66.594,1.693],"wechsel1":[68.407,1.681],"stern0":[70.208,1.929],"stern1":[72.257,1.831],"stern2":[74.208,2.055],"anfang":[76.383,3.0],"blick":[79.503,2.018],"besiegt":[81.641,4.5],"schritt00":[86.261,0.136],"schritt01":[86.518,0.165],"schritt02":[86.802,0.164],"schritt03":[87.087,0.157],"schritt10":[87.363,0.282],"schritt11":[87.766,0.27],"schritt12":[88.156,0.297],"schritt13":[88.573,0.284]};
  var DAUER = { thema: 101.05263, welt1: 60, welt2: 73.84615, welt3: 96, welt4: 55.38463, welt5: 76.8, waechter: 55.65218 }, V = "?v=1";
  var ac, summe, fx, mu, duck, tief, an = true, roh, spr, K = {}, will = null, laut = null, zahl = 0, schritt = [0, 0], zuletzt = {};
  /* leiser: die Musik weicht grossen Ereignissen aus */
  var WEICH = { win: 4.2, besiegt: 3, gongs: 2.4, dampf: 2.2, seal: 1.6, gong: 1.2, hit: 1.4 };
  var LAUT = { push: 0.8, tick: 0.7, wurf: 0.9, seal: 0.9, dampf: 0.85, blick: 0.75 };
  function hol(n) { return fetch(n === "thema" ? "/audio/arcade/aban-10-mix.mp3" : "/audio/tempel/" + n + ".mp3" + V).then(function (r) { if (!r.ok) throw Error(n); return r.arrayBuffer(); }); }
  function entpacke(b) { return new Promise(function (ja, nein) { var p = ac.decodeAudioData(b, ja, nein); if (p && p.catch) p.catch(nein); }); }
  function vorladen() { return roh = roh || hol("effekte").catch(function () { roh = null; return null; }); }
  function start() {
    if (ac) { if (ac.state !== "running" && !document.hidden) ac.resume(); return; }
    var C = root.AudioContext || root.webkitAudioContext; if (!C) return; ac = new C(); summe = ac.createGain(); summe.gain.value = an ? 1 : 0;
    var k = ac.createDynamicsCompressor(); k.threshold.value = -14; k.ratio.value = 3.5; k.attack.value = 0.004; k.release.value = 0.2; summe.connect(k); k.connect(ac.destination);
    fx = ac.createGain(); fx.gain.value = 0.8; fx.connect(summe); mu = ac.createGain(); mu.gain.value = 0.62; duck = ac.createGain(); tief = ac.createBiquadFilter(); tief.type = "lowpass"; tief.frequency.value = 20000; mu.connect(tief); tief.connect(duck); duck.connect(summe);
    vorladen().then(function (b) { if (b) return entpacke(b).then(function (x) { spr = x; }); }).catch(function () {});
  }
  function spiele(n, o) {
    var p = PLAN[n]; if (!p || !spr || !an || !ac || ac.state !== "running" || zahl > 22) return false; o = o || {};
    var t = ac.currentTime + (o.spaeter || 0), q = ac.createBufferSource(), g = ac.createGain(), aus = g; q.buffer = spr; q.playbackRate.value = (o.tempo || 1) * (1 + (Math.random() - 0.5) * (o.streu || 0)); g.gain.value = (LAUT[n] || 1) * (o.laut || 1); q.connect(g);
    if (ac.createStereoPanner && o.pan) { aus = ac.createStereoPanner(); aus.pan.value = Math.max(-0.75, Math.min(0.75, o.pan)); g.connect(aus); }
    aus.connect(fx); zahl++; q.onended = function () { zahl--; }; q.start(t, p[0], p[1]); K.gespielt = n; return true;
  }
  function weiche(d) { var t = ac.currentTime, g = duck.gain; g.cancelScheduledValues(t); g.setTargetAtTime(0.38, t, 0.05); g.setTargetAtTime(1, t + d * 0.6, d * 0.25); }
  K.spiel = function (n, e, pan) {
    e = e || {}; if (!ac) return; var o = { pan: pan || 0, streu: 0.05 };
    if (n === "altar" || n === "kessel") n += e.i ? 1 : 0; else if (n === "wechsel") { n += e.n ? 1 : 0; } else if (n === "stern") { n += e.n; o.streu = 0; } else if (n === "shard") { n += Math.max(0, Math.min(2, (e.n || 1) - 1)); o.streu = 0; }
    if (/^(gong|gongs|seal|lit|dampf|win|besiegt|anfang|altar)/.test(n)) o.streu = 0;
    var j = ac.currentTime; if (zuletzt[n] && j - zuletzt[n] < 0.06) return; zuletzt[n] = j; /* zwei Tore im selben Bild klingen einmal */
    if (spiele(n, o) && WEICH[n]) weiche(WEICH[n]);
  };
  K.schritt = function (i, pan, leise) { if (!ac) return; schritt[i] = (schritt[i] + 1 + (Math.random() * 2 | 0)) % 4; spiele("schritt" + i + schritt[i], { pan: pan, streu: 0.12, laut: leise ? 0.45 : 0.9 }); };
  function stoppe(x, d) { var t = ac.currentTime; x.g.gain.cancelScheduledValues(t); x.g.gain.setValueAtTime(x.g.gain.value, t); x.g.gain.linearRampToValueAtTime(0, t + d); x.q.stop(t + d + 0.05); }
  function wechsle() {
    if (!ac || !will || !an || laut && laut.n === will || K.laedt === will) return; var n = will; K.laedt = n;
    hol(n).then(entpacke).then(function (b) {
      if (K.laedt === n) K.laedt = null; if (will !== n || !an) { wechsle(); return; } if (laut) stoppe(laut, 1.4);
      var q = ac.createBufferSource(), g = ac.createGain(), t = ac.currentTime; q.buffer = b; q.loop = true; if (n !== "thema") { q.loopStart = 0.3; q.loopEnd = Math.min(b.duration, 0.3 + DAUER[n]); } g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(1, t + 1.2); q.connect(g); g.connect(mu); q.start(); laut = { n: n, q: q, g: g }; K.musikLaeuft = n;
    }).catch(function () { if (K.laedt === n) K.laedt = null; });
  }
  K.musik = function (n) { will = n; wechsle(); };
  /* Pause: die Musik klingt wie hinter einer Tür */
  K.dumpf = function (x) { if (ac) tief.frequency.setTargetAtTime(x ? 520 : 20000, ac.currentTime, 0.12); };
  K.wecken = function () { start(); wechsle(); };
  K.an = function (x) { an = x; if (!ac) return; summe.gain.setTargetAtTime(x ? 1 : 0, ac.currentTime, 0.05); if (x) wechsle(); else if (laut) { stoppe(laut, 0.3); laut = null; K.musikLaeuft = null; } };
  K.zustand = function () { return { an: an, ac: ac && ac.state, effekte: !!spr, musik: laut && laut.n, dauer: laut && laut.q.buffer.duration, plan: Object.keys(PLAN) }; };
  K.messen = function () { if (!K.mess) { K.mess = ac.createAnalyser(); K.mess.fftSize = 8192; summe.connect(K.mess); } var d = new Float32Array(8192), s = 0; K.mess.getFloatTimeDomainData(d); d.forEach(function (x) { s += x * x; }); return Math.sqrt(s / 8192); };
  document.addEventListener("visibilitychange", function () { if (ac) { if (document.hidden) ac.suspend(); else ac.resume(); } });
  if (document.readyState === "complete") vorladen(); else root.addEventListener("load", vorladen);
  root.TempelKlang = K;
})(window);
