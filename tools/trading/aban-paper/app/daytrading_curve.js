// Reine Diagrammgeometrie: Null-Linie als Vergleich, unbekannte oder ausgelassene Minuten ohne Verbindung.
export function curveModel(samples) {
  if (!Array.isArray(samples) || samples.length > 720) throw Error('Ungültiger Diagrammverlauf.');
  let previous = -1;
  for (const p of samples) {
    if (!p || !Number.isFinite(p.time) || p.time < 0 || !Number.isFinite(new Date(p.time).getTime()) ||
        p.time <= previous || (p.net !== null && !Number.isFinite(p.net))) throw Error('Ungültiger Diagrammpunkt.');
    previous = p.time;
  }
  const known = samples.filter(p => p.net !== null);
  if (!known.length) return {segments: [], low: 0, high: 0, zeroY: 100, from: null, to: null};
  const low = Math.min(0, ...known.map(p => p.net)), high = Math.max(0, ...known.map(p => p.net));
  // Vor dem Subtrahieren skalieren: auch entgegengesetzte endliche Extremwerte dürfen nicht überlaufen.
  const scale = Math.max(1, Math.abs(low), Math.abs(high)), span = high / scale - low / scale || 1;
  const from = samples[0].time, to = samples.at(-1).time;
  const x = t => to === from ? 300 : 20 + (t - from) / (to - from) * 560;
  const y = n => 170 - (n / scale - low / scale) / span * 140;
  const segments = []; let segment = null, lastTime = null;
  for (const p of samples) {
    if (p.net === null) {segment = null; lastTime = null; continue;}
    if (!segment || p.time - lastTime > 90000) {segment = []; segments.push(segment);}
    segment.push({x: x(p.time), y: y(p.net), time: p.time, net: p.net}); lastTime = p.time;
  }
  return {segments, low, high, zeroY: y(0), from, to};
}
