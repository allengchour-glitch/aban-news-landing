/* Lokale Pulssuche für vier Viertel. Die Phase markiert einen starken Schlag.
   Ob das musikalisch die Eins ist, lässt sich erst beim Mitspielen entscheiden. */
window.SongPuls = (() => {
  'use strict';
  const hz = 200, minute = hz * 60, slow = 45, fast = 180;
  const clamp = v => Math.max(0, Math.min(1, v));

  // Getrennte Hüllkurven für Bass, Gesamtpegel und helle Anschläge.
  function attacks(buffer, start, frames) {
    const rate = buffer.sampleRate, hop = rate / hz;
    const stride = Math.max(1, Math.floor(rate / 48000));
    const k = 1 - Math.exp(-2 * Math.PI * 165 * stride / rate);
    const bass = new Float32Array(frames), full = new Float32Array(frames), edge = new Float32Array(frames);
    for (let ch = 0; ch < Math.min(2, buffer.numberOfChannels || 1); ch++) {
      const audio = buffer.getChannelData(ch);
      let a = 0, b = 0, prev = 0, j = Math.floor(start * rate);
      for (let i = 0; i < frames; i++) {
        const end = Math.min(audio.length, Math.floor(start * rate + (i + 1) * hop));
        let lo = 0, all = 0, hi = 0;
        for (; j < end; j += stride) {
          const x = audio[j], diff = x - prev;
          prev = x;
          a += k * (x - a);
          b += k * (a - b);
          lo += b*b;
          all += x*x;
          hi += diff*diff;
        }
        bass[i] = Math.max(bass[i], Math.sqrt(lo));
        full[i] = Math.max(full[i], Math.sqrt(all));
        edge[i] = Math.max(edge[i], Math.sqrt(hi));
      }
    }
    // Vergleich mit dem Pegel vor dem Anschlag. So zählen auch leisere Passagen.
    const strength = new Float32Array(frames), lowRise = new Float32Array(frames);
    for (const band of [bass, full, edge]) {
      let top = 0;
      for (let i = 0; i < frames; i++) top = Math.max(top, band[i]);
      if (!(top > .0002)) continue;
      const w = band === bass ? 1.15 : band === edge ? .55 : 1;
      let prior = 0;
      for (let i = 0; i < frames - 2; i++) {
        const peak = (band[i] + band[i+1] + band[i+2]) / 3;
        const impact = Math.max(0, peak - 1.13*prior) / (top*.58 + peak*.42);
        strength[i] += w * impact;
        if (band === bass) lowRise[i] = impact;
        prior += (band[i] - prior) * .15;
      }
    }
    let top = 0;
    for (let i = 0; i < frames; i++) top = Math.max(top, strength[i]);
    if (!(top > .03)) return [];
    const hits = [];
    for (let i = 0; i < frames; i++) {
      if (strength[i] < .095*top) continue;
      let peak = true;
      for (let j = Math.max(0,i-12); j <= Math.min(frames-1,i+12); j++) {
        if (strength[j] > strength[i] || (j < i && strength[j] === strength[i])) {peak = false; break;}
      }
      if (!peak) continue;
      // Zurück zum Anfang des Anschlags, nicht auf die Spitze der Basswelle.
      let t = i;
      while (t > 0 && i-t < 4 && full[t-1] > .22*full[i] && strength[t-1] > .43*strength[i]) t--;
      const floor = .09 * Math.max(full[i], full[i+1], full[i+2]);
      while (t < i+2 && full[t] < floor) t++;
      const low = Math.max(lowRise[i], lowRise[i+1], lowRise[i+2]);
      hits.push({t, w: strength[i] / top, low});
    }
    return hits;
  }

  function detect(buffer, start, span) {
    const frames = Math.floor(span * hz), hits = attacks(buffer,start,frames);
    if (hits.length < 5) return null;
    const hist = new Float32Array(Math.ceil(minute*8/slow)+25);
    let mass = 0;
    for (let i = 0; i < hits.length; i++) {
      const a = hits[i];
      mass += a.w*a.w + .7*a.low*a.low;
      for (let j = i+1; j < hits.length; j++) {
        const b = hits[j], d = b.t - a.t;
        if (d >= hist.length) break;
        hist[d] += a.w*b.w + .7*a.low*b.low;
      }
    }
    function comb(t, width) {
      let v = 0;
      for (let i = Math.ceil(t-width); i <= t+width; i++) {
        const x = (i-t)/width, u = 1-x*x;
        v += hist[i] * u*u*u;
      }
      return v;
    }
    const scores = [];
    function test(b) {
      const p = minute / b;
      if (4*p > frames*1.02) return 0;
      const pulse = .36*comb(p,8) + .22*comb(2*p,9) + .12*comb(3*p,10)
                  + .22*comb(4*p,11) + .08*comb(8*p,15) - .067*comb(p*.5,7);
      return pulse * (1-.000022*(b-116)**2) / mass;
    }
    let best = 0, bpm = 0;
    for (let b = slow; b <= fast; b++) {
      const s = test(b);
      scores[b] = s;
      if (s > best) { best = s; bpm = b; }
    }
    if (best < .165) return null;
    const coarse = bpm;
    let second = 0;
    for (let b = slow; b <= fast; b++) if (Math.abs(b-coarse)>4) second = Math.max(second,scores[b]);
    for (let j=-9; j<=9; j++) {
      const b = coarse + j/10;
      if (b < slow || b > fast) continue;
      const s = test(b);
      if (s > best) { best = s; bpm = b; }
    }
    if (Math.abs(bpm-coarse) < .16) bpm = coarse;

    // Lokale Folge suchen, die früh im Stück liegt und konstant trägt.
    const pulse = new Float32Array(frames+1);
    let max = 0;
    for (const h of hits) {
      const weight = h.w + .7*h.low;
      max = Math.max(max,weight);
      for (let i = Math.max(0,h.t-10); i <= Math.min(frames,h.t+10); i++) {
        const u = 1 - ((i-h.t)/11)**2;
        pulse[i] = Math.max(pulse[i], weight*u*u);
      }
    }
    const period = minute/bpm;
    let strong = 0, first = 0, coverage = 0;
    for (const h of hits) {
      const available = Math.min(12, Math.floor((frames-h.t+3)/period + 1));
      if (available < 5) break;
      let q = 0, found = 0;
      for (let j = 0; j < available; j++) {
        const level = (pulse[Math.round(h.t + j*period)] || 0)/max;
        q += level * (j === 0 ? 1.5 : j%4 === 0 ? 1.18 : .75);
        if (level > .115) found++;
      }
      if (found < Math.max(4, available*.55)) continue;
      q /= Math.pow(available,.74);
      q *= 1 / (1 + h.t/(hz*90));
      if (q > strong * 1.025) { strong = q; first = h.t; coverage = found/available; }
    }
    const clarity = (best-second)/best;
    if (!strong || (clarity < .09 && best < .34)) return null;
    const confidence = clamp(.49*clamp((best-.14)/.55) + .23*clamp(clarity/.43) + .28*coverage);
    return confidence >= .43 ? {bpm, offset: start + first/hz, confidence} : null;
  }

  function analyse(buffer) {
    if (!buffer || typeof buffer.getChannelData !== 'function' || !(buffer.sampleRate >= 2000)) return null;
    const duration = buffer.length/buffer.sampleRate || buffer.duration;
    if (!Number.isFinite(duration) || duration < 2) return null;
    const result = detect(buffer, 0, Math.min(duration, 40));
    if (duration <= 42 || (result && result.confidence > .67)) return result;
    const t = Math.floor(Math.min(duration-16, Math.max(32,duration*.4)));
    const middle = detect(buffer, t, Math.min(duration-t, 28));
    return middle && (!result || middle.confidence > result.confidence+.05) ? middle : result;
  }
  // Auch ohne erkennbares Taktraster bleiben einzelne Einsätze messbar.
  function anschlaege(buffer,von,bis){
    if(!Number.isFinite(von)||!Number.isFinite(bis)||von<0||bis<=von||!buffer?.duration)return [];
    const frames=Math.floor((Math.min(bis,buffer.duration)-von)*hz);
    return frames>2?attacks(buffer,von,frames).map(h=>von+h.t/hz):[];
  }
  return {analyse,anschlaege};
})();
