/* Neon Jump · Kampagne: Klang. Eine Datei mit allen Geräuschen (Plan in klangplan.js), Musik in zwei Schichten je Gebiet:
   a = Melodie, Harmonie, Bass, b = Schlagzeug und Antrieb. Die Musik läuft im Takt der Levelzeit. Gebaut von spiele-dev/neon-jump/ton-bauen.py */
(function (root) {
  "use strict";
  var P = root.JumpKlangplan || { plan: {}, dauer: {} }, PLAN = P.plan, DAUER = P.dauer, V = "?v=1", ORT = "/audio/neon-jump/", K = {}, d = document;
  var ac, summe, fx, st, mu, duck, tief, um, spr, roh = {}, zahl = 0, zuletzt = {}, an = true, laut = { musik: 0.8, effekte: 0.9, stimmen: 0.9 }, schleifen = {}, will = null, jetzt = null, alt = [], umw = null, umwill = 0, schicht = 1, protokoll = [];
  var SCHICHTEN = /^(welt\d|boss|truhe)$/, EINMAL = /^(konzert\d|tunnel|hoffnung)$/;
  /* so lange weicht die Musik grossen Ereignissen aus */
  var WEICH = { sieg: 2, bosstot: 3, bosstreffer: 1.1, zusammen: 1, auftritt: 2.2, erfolg: 1.4, aufstieg: 2, truheauf: 2, rekord: 1.8, titel: 1.4, kern3: 1.2, lachen5: 2.4 };
  var STREU = /^(schritt|land|sprung|doppel|dash|wand|gegner|hopp|stampf|glas|luke|seil|los|wusch|einschlag|segel|runter|wackelt|bricht)/;

  var TITEL = "karte", TITEL_URL = "/audio/arcade/aban-09-mix.mp3";
  function hol(n) { return roh[n] = roh[n] || fetch(n === TITEL ? TITEL_URL : ORT + n + ".mp3" + V).then(function (r) { if (!r.ok) throw Error(n); return r.arrayBuffer(); }).catch(function (e) { delete roh[n]; throw e; }); }
  function entpacke(b) { return new Promise(function (ja, nein) { var p = ac.decodeAudioData(b.slice(0), ja, nein); if (p && p.catch) p.catch(nein); }); }
  /* im Voraus holen, ohne zu entpacken */
  K.vorladen = function (n) { if (/\?|&/.test(n)) return; try { (SCHICHTEN.test(n) ? [n + "-a", n + "-b"] : [n]).forEach(function (x) { hol(x).catch(function () {}); }); } catch (e) {} };
  function regler(v, ziel) { var g = ac.createGain(); g.gain.value = v; g.connect(ziel); return g; }
  function start() {
    if (ac) { if (ac.state !== "running" && !d.hidden) ac.resume(); return; }
    var C = root.AudioContext || root.webkitAudioContext; if (!C) return; try { ac = new C({ latencyHint: "interactive" }); } catch (e) { ac = new C(); }
    var k = ac.createDynamicsCompressor(); k.threshold.value = -11; k.knee.value = 8; k.ratio.value = 5; k.attack.value = 0.003; k.release.value = 0.16; k.connect(ac.destination); summe = regler(an ? 1 : 0, k);
    fx = regler(laut.effekte, summe); st = regler(laut.stimmen, summe); duck = regler(1, summe); tief = ac.createBiquadFilter(); tief.type = "lowpass"; tief.frequency.value = 20000; tief.connect(duck); mu = regler(laut.musik * 0.72, tief); um = regler(0.5 * laut.effekte, duck);
    hol("effekte").then(entpacke).then(function (x) { spr = x; delete roh.effekte; }).catch(function () {});
    if (will) musikStart(will.n, will.o); if (umwill) { var u = umwill; umwill = 0; K.umwelt(u); }
  }
  K.wecken = start;
  /* Zeit bis der Ton wirklich am Ohr ist (Kopfhörer über Funk brauchen länger) */
  K.latenz = function () { if (!ac) return 0; var l = ac.outputLatency || ac.baseLatency || 0; return l > 0 && l < 0.4 ? l : 0.02; };

  /* ---------- Geräusche ---------- */
  function spiele(n, o) {
    var p = PLAN[n]; if (!p || !spr || !an || !ac || ac.state !== "running" || zahl > 30) return null; o = o || {}; var j = ac.currentTime; if (zuletzt[n] && j - zuletzt[n] < (o.dicht || 0.045)) return null; zuletzt[n] = j;
    var q = ac.createBufferSource(), g = ac.createGain(), aus = g; q.buffer = spr; q.playbackRate.value = (o.tempo || 1) * Math.pow(2, (o.halb || 0) / 12) * (1 + (Math.random() - 0.5) * (o.streu === undefined ? (STREU.test(n) ? 0.09 : 0) : o.streu)); g.gain.value = o.laut === undefined ? 1 : o.laut; q.connect(g);
    if (ac.createStereoPanner && o.pan) { aus = ac.createStereoPanner(); aus.pan.value = Math.max(-0.7, Math.min(0.7, o.pan)); g.connect(aus); }
    aus.connect(o.stimme ? st : fx); zahl++; q.onended = function () { zahl--; }; q.start(j + (o.spaeter || 0), p[0], p[1]); if (WEICH[n]) weiche(WEICH[n]); if (protokoll.length > 400) protokoll.shift(); protokoll.push(n); return q;
  }
  K.spiel = spiele;
  function weiche(z) { var t = ac.currentTime, g = duck.gain; g.cancelScheduledValues(t); g.setTargetAtTime(0.42, t, 0.04); g.setTargetAtTime(1, t + z * 0.6, z * 0.22); }
  /* Funke auf einer Tonhöhe (MIDI): der nächste der drei aufgenommenen Töne wird dorthin gezogen */
  K.funke = function (m, doppel, pan, v) { while (m < 66) m += 12; while (m > 103) m -= 12; var b = m < 78 ? 0 : m < 90 ? 1 : 2; spiele("funke" + b, { halb: m - [72, 84, 96][b], pan: pan, laut: v === undefined ? 1 : v, dicht: 0.02 }); if (doppel) spiele("funkedoppel", { halb: ((m - 84) % 12 + 18) % 12 - 6, pan: pan, laut: 0.6 }); };
  /* w: 0 bis 3 = Figur, N = die Nacht, X = der Schatten, G = Glimmer */
  K.silbe = function (w, r, v) { spiele("silbe" + w + Math.min(11, Math.floor((r === undefined ? Math.random() : r) * 12)), { stimme: 1, laut: v === undefined ? 0.8 : v, streu: 0.05, dicht: 0.03 }); };
  K.ruf = function (n, art, pan, v) { return spiele(n + art, { stimme: 1, pan: pan, laut: v === undefined ? 0.9 : v, streu: 0.05, dicht: 0.25 }); };
  K.schritt = function (boden, pan, v) { spiele("schritt" + boden + (Math.random() * 3 | 0), { pan: pan, laut: v, streu: 0.16, dicht: 0.05 }); };
  /* Dauerton: Schiene, Gleitwind, Endgegner. v = 0 beendet ihn weich */
  K.schleife = function (n, v, tempo, pan) {
    if (!ac || !spr || !an) return; var s = schleifen[n], t = ac.currentTime, p = PLAN[n]; if (!s && !(v > 0)) return;
    if (!s) { s = schleifen[n] = { q: ac.createBufferSource(), g: ac.createGain(), p: ac.createStereoPanner ? ac.createStereoPanner() : null }; s.q.buffer = spr; s.q.loop = true; s.q.loopStart = p[0]; s.q.loopEnd = p[0] + p[1]; s.g.gain.value = 0; s.q.connect(s.g); if (s.p) { s.g.connect(s.p); s.p.connect(fx); } else s.g.connect(fx); s.q.start(t, p[0] + Math.random() * p[1] * 0.5); }
    s.g.gain.setTargetAtTime(v || 0, t, v > 0 ? 0.05 : 0.07); if (tempo) s.q.playbackRate.setTargetAtTime(tempo, t, 0.06); if (s.p) s.p.pan.setTargetAtTime(Math.max(-0.7, Math.min(0.7, pan || 0)), t, 0.06);
    if (!(v > 0)) { try { s.q.stop(t + 0.5); } catch (e) {} delete schleifen[n]; }
  };
  K.stillSchleifen = function () { for (var n in schleifen) K.schleife(n, 0); };

  /* ---------- Musik ---------- */
  function weg(m, z) { if (!m || m.aus) return; m.aus = 1; var t = ac.currentTime; m.g.gain.cancelScheduledValues(t); m.g.gain.setValueAtTime(m.g.gain.value, t); m.g.gain.linearRampToValueAtTime(0, t + z); m.q.forEach(function (q) { try { q.stop(t + z + 0.05); } catch (e) {} }); }
  function quelle(m, buf, i, wann, ab) {
    var q = ac.createBufferSource(), g = ac.createGain(); q.buffer = buf; g.gain.value = i ? schicht : 1; q.connect(g); g.connect(m.g); q.playbackRate.value = m.tempo; m.q.push(q); m.r[i] = g;
    if (m.n === TITEL) { q.loop = true; q.start(wann, ab % buf.duration); }
    else if (m.einmal) q.start(wann, Math.min(ab, buf.duration - 0.01)); else { q.loop = true; q.loopStart = 0.3; q.loopEnd = Math.min(buf.duration, 0.3 + m.dauer); var x = ab % m.dauer; q.start(wann, x < 0.3 && ab >= m.dauer ? x + m.dauer : x); }
  }
  function ort(m) { var t = ac.currentTime; m.pos += Math.max(0, t - m.zuletzt) * m.tempo; m.zuletzt = Math.max(t, m.zuletzt); return m.pos; }
  function musikStart(n, o) {
    o = o || {}; var doppelt = SCHICHTEN.test(n), marke = will;
    var A = hol(doppelt ? n + "-a" : n).then(entpacke), Z = doppelt ? hol(n + "-b").then(entpacke).catch(function () { return null; }) : null; if (Z) Z.catch(function () {});
    A.then(function (a) {
      if (will !== marke) return; var bl = o.blende === undefined ? 1 : o.blende, t = ac.currentTime + 0.06; if (jetzt) weg(jetzt, bl); var ab = Math.max(0, (typeof o.ab === "function" ? o.ab() : o.ab || 0)) + (o.ab !== undefined ? K.latenz() + 0.06 : 0);
      var m = jetzt = { n: n, g: regler(0, mu), q: [], r: [], dauer: n === TITEL ? a.duration : DAUER[n] || a.duration, einmal: EINMAL.test(n), tempo: 1, pos: ab, zuletzt: t, buf: [a, null] }; m.g.gain.setValueAtTime(o.blende === 0 ? 1 : 0, t); if (o.blende !== 0) m.g.gain.linearRampToValueAtTime(1, t + Math.max(0.03, bl)); quelle(m, a, 0, t, ab); K.laeuft = n;
      if (Z) Z.then(function (b) { if (!b || jetzt !== m || m.aus) return; m.buf[1] = b; var w = Math.max(ac.currentTime + 0.05, m.zuletzt); quelle(m, b, 1, w, ort(m) + (w - m.zuletzt) * m.tempo); });
    }).catch(function () { if (will === marke) K.laeuft = null; });
  }
  /* n = Stück oder "" für Stille. o.ab: Startstelle in Sekunden (Zahl oder Funktion), o.blende: Überblendung */
  K.musik = function (n, o) { o = o || {}; if (will && will.n === n && !o.neu) return; will = n ? { n: n, o: o } : null; if (!ac) return; if (!n) { if (jetzt) weg(jetzt, o.blende === undefined ? 1.2 : o.blende); jetzt = null; K.laeuft = null; return; } musikStart(n, o); };
  /* Stärke des Antriebs: 0 = nur Melodie, 1 = volles Schlagzeug */
  K.antrieb = function (v, z) { if (Math.abs(v - schicht) < 0.01) return; schicht = v; if (jetzt && jetzt.r[1]) jetzt.r[1].gain.setTargetAtTime(v, ac.currentTime, z || 0.35); };
  K.musikzeit = function () { return jetzt && ac ? ort(jetzt) - K.latenz() : null; };
  function springe(m, t) { var w = ac.currentTime + 0.03, neu = { n: m.n, g: regler(0, mu), q: [], r: [], dauer: m.dauer, einmal: m.einmal, tempo: 1, pos: t, zuletzt: w, buf: m.buf }; neu.g.gain.setValueAtTime(0, w); neu.g.gain.linearRampToValueAtTime(1, w + 0.09); weg(m, 0.1); quelle(neu, m.buf[0], 0, w, t); if (m.buf[1]) quelle(neu, m.buf[1], 1, w, t); jetzt = neu; }
  /* hält die Musik auf der Levelzeit t: kleine Abweichungen über das Tempo (höchstens 1,2 %), grosse mit einem Sprung */
  K.gleich = function (t) {
    if (!jetzt || !ac || ac.state !== "running" || jetzt.aus) return 0; var m = jetzt, p = ort(m), z = t + K.latenz(), a = z - p; if (!m.einmal) a -= Math.round(a / m.dauer) * m.dauer; if (m.einmal && p > m.dauer + 0.2) return 0;
    if (Math.abs(a) > (m.einmal ? 0.12 : 0.3)) { springe(m, m.einmal ? Math.max(0, z + 0.03) : ((z + 0.03) % m.dauer + m.dauer) % m.dauer); return a; }
    var f = Math.abs(a) < 0.006 ? 1 : 1 + Math.max(-0.012, Math.min(0.012, a * 0.25)); if (Math.abs(f - m.tempo) > 0.0008) { m.tempo = f; m.q.forEach(function (q) { q.playbackRate.setValueAtTime(f, ac.currentTime); }); } return a;
  };
  /* Pause, Zeitlupe, Lichtblase: die Musik klingt wie hinter einer Tür */
  K.dumpf = function (x) { if (ac) tief.frequency.setTargetAtTime(x === true ? 480 : x > 0 ? 20000 * Math.pow(0.024, x) : 20000, ac.currentTime, 0.1); };
  K.umwelt = function (nr) {
    if (umwill === nr) return; umwill = nr; if (!ac) return; var t = ac.currentTime; if (umw) { var u = umw; umw = null; u.g.gain.setTargetAtTime(0, t, 0.4); u.q.stop(t + 2); } if (!nr) return;
    hol("umwelt" + nr).then(entpacke).then(function (b) { if (umwill !== nr) return; var q = ac.createBufferSource(), g = regler(0, um), t = ac.currentTime; q.buffer = b; q.loop = true; q.loopStart = 0.3; q.loopEnd = Math.min(b.duration, 0.3 + DAUER.umwelt); q.connect(g); g.gain.setTargetAtTime(1, t, 0.8); q.start(t, 0.3 + Math.random() * 5); umw = { q: q, g: g }; }).catch(function () {});
  };

  /* ---------- Einstellungen und Messung ---------- */
  K.lauter = function (o) { for (var k in o) if (laut[k] !== undefined) laut[k] = o[k]; if (!ac) return laut; var t = ac.currentTime; mu.gain.setTargetAtTime(laut.musik * 0.72, t, 0.05); fx.gain.setTargetAtTime(laut.effekte, t, 0.05); st.gain.setTargetAtTime(laut.stimmen, t, 0.05); um.gain.setTargetAtTime(0.5 * laut.effekte, t, 0.05); return laut; };
  K.an = function (x) { an = x; if (!ac) return; summe.gain.setTargetAtTime(x ? 1 : 0, ac.currentTime, 0.04); };
  K.istAn = function () { return an; };
  K.zustand = function () { return { an: an, ac: ac && ac.state, effekte: !!spr, musik: jetzt && jetzt.n, schichten: jetzt ? jetzt.q.length : 0, tempo: jetzt && jetzt.tempo, umwelt: umw ? umwill : 0, schleifen: Object.keys(schleifen), zuletzt: protokoll.slice(-40), will: will && will.n }; };
  K.protokoll = protokoll;
  K.messen = function () { if (!K.mess) { K.mess = ac.createAnalyser(); K.mess.fftSize = 8192; summe.connect(K.mess); } var a = new Float32Array(8192), s = 0; K.mess.getFloatTimeDomainData(a); a.forEach(function (x) { s += x * x; }); return Math.sqrt(s / 8192); };
  d.addEventListener("visibilitychange", function () { if (ac) { if (d.hidden) ac.suspend(); else if (an) ac.resume(); } });
  root.JumpKlang = K;
})(window);
