// Ton: spielt fertige Geräusche ab, mit Ort im Raum, Entfernung und Nachhall. Welche Datei zu welchem Namen gehört, steht in tonplan.js.
import {PLAN, LAUT} from './tonplan.js';
import {stand} from './stand.js';
const klemm = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;

export class Klang {
  constructor(laut = .8) { this.laut = laut; this.c = null; this.puffer = new Map; this.ohr = {x: 0, y: 0, z: 0, d: 0}; this.raum = .3; this.zuletzt = new Map; this.stimmen = 0; }
  // erst nach einer Berührung: Browser erlauben Ton nicht früher
  async an() {
    if (this.c) { if (this.c.state === 'suspended') this.c.resume().catch(() => 0); return; } const C = window.AudioContext || window.webkitAudioContext; if (!C) return; const c = this.c = new C({latencyHint: 'interactive'}); this.aus = c.createGain(); this.aus.gain.value = this.laut; const k = c.createDynamicsCompressor(); k.threshold.value = -14; k.ratio.value = 5; k.attack.value = .002; k.release.value = .16; this.dumpf = c.createBiquadFilter(); this.dumpf.type = 'lowpass'; this.dumpf.frequency.value = 20000; this.dumpf.connect(k); k.connect(this.aus); this.aus.connect(c.destination);
    this.hall = c.createConvolver(); this.hall.buffer = nachhall(c, 1.9, 2.6); this.hallein = c.createGain(); this.hallein.gain.value = this.raum; this.hallein.connect(this.hall); this.hall.connect(this.dumpf); const D = new Set; for (const n in PLAN) for (const p of PLAN[n].datei ? [PLAN[n]] : PLAN[n].liste || []) D.add(p.datei); await Promise.all([...D].map(async u => { try { const a = await fetch(stand(u)); if (!a.ok) return; this.puffer.set(u, await c.decodeAudioData(await a.arrayBuffer())); } catch { /* ohne diese Datei */ } }));
  }
  stell(l) { this.laut = l; if (this.aus) this.aus.gain.setTargetAtTime(l, this.c.currentTime, .05); }
  // nach einer Explosion: dumpf
  betaeubt(n) { if (!this.c) return; const f = this.dumpf.frequency, t = this.c.currentTime; f.cancelScheduledValues(t); f.setValueAtTime(420, t); f.exponentialRampToValueAtTime(20000, t + .6 + n * 1.1); }
  hoerer(x, y, z, d, raum) { this.ohr = {x, y, z, d}; if (this.hallein && Math.abs(raum - this.raum) > .02) { this.raum = raum; this.hallein.gain.setTargetAtTime(raum, this.c.currentTime, .25); } }
  spiel(name, {ort = null, laut = 1, weit = 30, hoch = 1, verdeckt = false, nach = 0, pause = 0} = {}) {
    const c = this.c; if (!c || c.state !== 'running' || this.laut <= 0) return null; const q = PLAN[name]; if (!q) return null; if (pause) { const t = this.zuletzt.get(name) || -9; if (c.currentTime - t < pause) return null; this.zuletzt.set(name, c.currentTime); } if (q.dazu) for (const [m, l, h] of q.dazu) this.spiel(m, {ort, laut: laut * l, weit, hoch: hoch * h, verdeckt, nach}); const p = q.liste ? q.liste[Math.random() * q.liste.length | 0] : q, b = this.puffer.get(p.datei); if (!b || this.stimmen > 36) return null;
    let g = laut * (LAUT[name] ?? 1), pan = 0, d = 0; if (ort) { const x = ort.x - this.ohr.x, y = ort.y - this.ohr.y, z = ort.z - this.ohr.z; d = Math.hypot(x, y, z); if (d > weit * 1.6) return null; g *= 1 / (1 + (d / (weit * .28)) ** 1.45) * klemm((weit * 1.6 - d) / (weit * .5)); pan = d > .4 ? klemm((x * Math.cos(this.ohr.d) - z * Math.sin(this.ohr.d)) / d, -1, 1) * .85 : 0; } if (g < .004) return null; if (verdeckt) g *= .62;
    const s = c.createBufferSource(), v = c.createGain(); s.buffer = b; s.playbackRate.value = hoch * (p.tempo || 1) * (1 + (Math.random() - .5) * .06); v.gain.value = g; let e = s; const tief = (verdeckt ? 900 : 1e5) / (1 + d / 60); if (d > 7 || verdeckt) { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = Math.min(tief, 21000 / (1 + d / 22)); s.connect(f); e = f; } e.connect(v); let o = v; if (pan && c.createStereoPanner) { o = c.createStereoPanner(); o.pan.value = pan; v.connect(o); } o.connect(this.dumpf); const h = c.createGain(); h.gain.value = ort ? .5 + Math.min(1, d / 25) : .35; o.connect(h); h.connect(this.hallein);
    const t = c.currentTime + nach; if (p.von !== undefined) s.start(t, p.von, p.lang); else s.start(t); this.stimmen++; s.onended = () => { this.stimmen--; v.disconnect(); h.disconnect(); }; return {stop: () => { try { v.gain.setTargetAtTime(0, c.currentTime, .03); s.stop(c.currentTime + .15); } catch { /* schon aus */ } }};
  }
  // Schleife (Wind, Halle); gibt einen Griff zurück, dessen Lautstärke sich ändern lässt
  schleife(name, laut = 0) { const c = this.c, q = PLAN[name]; if (!c || !q) return null; const b = this.puffer.get(q.datei); if (!b) return null; const s = c.createBufferSource(), v = c.createGain(); s.buffer = b; s.loop = true; if (q.von !== undefined) { s.loopStart = q.von; s.loopEnd = q.von + q.lang; } v.gain.value = laut; s.connect(v); v.connect(this.dumpf); s.start(0, q.von || 0); return {laut: l => v.gain.setTargetAtTime(l * (LAUT[name] ?? 1), c.currentTime, .4), stop: () => s.stop()}; }
}
// Nachhall der Halle als Rechnung (kein Geräusch, nur der Raum)
function nachhall(c, dauer, ab) { const n = c.sampleRate * dauer | 0, b = c.createBuffer(2, n, c.sampleRate); for (let k = 0; k < 2; k++) { const d = b.getChannelData(k); let l = 0; for (let i = 0; i < n; i++) { const t = i / n; l += ((Math.random() * 2 - 1) - l) * (.75 - t * .55); d[i] = l * (1 - t) ** ab * (i < 400 ? i / 400 : 1); } } return b; }
