// Wegenetz für Computergegner: ein Raster aus begehbaren Stellen, daraus Wege, Deckung und Sicht. Ohne Grafik.
import {MASS} from './gang.js';
const W8 = [[1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1], [1, -1]];
export const GEHT = 0, SPRINGT = 1, FAELLT = 2, DUCKT = 3;

// F: Fest, kasten: [[x0, y0, z0], [x1, y1, z1]], start: begehbare Startpunkte [x, y, z]
export function bauen(F, kasten, start, z = .4) {
  const [lo, hi] = kasten, nx = Math.ceil((hi[0] - lo[0]) / z), nz = Math.ceil((hi[2] - lo[2]) / z), X = [], Y = [], Z = [], D = [], spalte = Array.from({length: nx * nz}, () => []), r = MASS.r;
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const x = lo[0] + (i + .5) * z, q = lo[2] + (j + .5) * z; let y = hi[1];
    for (let k = 0; k < 12; k++) { const t = F.strahl(x, y, q, 0, -1, 0, y - lo[1] + .01); if (!t) break; const b = y - t.t; y = b - .06; if (t.ny < .7 || t.hinten) continue;   // hinten = Gewölbe von oben, also im Berg
       const h = b + r * (1 / t.ny - 1) + .02; let duck = 0; if (F.kapsel(x, h, q, r, MASS.steh)) { if (F.kapsel(x, h, q, r, MASS.duck)) continue; duck = 1; } spalte[j * nx + i].push(X.length); X.push(x); Y.push(b); Z.push(q); D.push(duck); } }
  const n = X.length, K = Array.from({length: n}, () => []), frei = (x, y, q, h) => !F.kapsel(x, y, q, r, h);
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) for (const a of spalte[j * nx + i]) W8.forEach(([dx, dz]) => { const u = i + dx, v = j + dz; if (u < 0 || v < 0 || u >= nx || v >= nz) return; for (const b of spalte[v * nx + u]) { const d = Y[b] - Y[a], mx = (X[a] + X[b]) / 2, mz = (Z[a] + Z[b]) / 2, hh = D[a] || D[b] ? MASS.duck : MASS.steh; if (Math.abs(d) <= z * Math.hypot(dx, dz) * .9 + .06) { const y = Math.max(Y[a], Y[b]); if (frei(mx, (Y[a] + Y[b]) / 2 + .06, mz, hh) || frei(mx, y + .05, mz, hh)) K[a].push([b, D[b] ? DUCKT : GEHT]); }
      else if (dx && dz) continue; else if (d < 0 && d > -4.2) { if (frei(mx, Y[a] + .05, mz, MASS.steh) && frei(X[b], Y[a] + .05, Z[b], MASS.steh) && F.frei(X[b], Y[a] + .4, Z[b], X[b], Y[b] + .3, Z[b], false)) K[a].push([b, FAELLT]); } else if (d > .4 && d < 1.5 && !D[b] && frei(X[a], Y[b] + .03, Z[a], MASS.duck)) K[a].push([b, SPRINGT]); } });
  // zwei Zellen weit hinaufspringen (Kanten stehen selten genau auf dem Raster)
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) for (const a of spalte[j * nx + i]) for (const [dx, dz] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) { const u = i + dx, v = j + dz; if (u < 0 || v < 0 || u >= nx || v >= nz) continue; if (spalte[(j + dz / 2) * nx + i + dx / 2].some(m => Math.abs(Y[m] - Y[a]) < 1.6)) continue; for (const b of spalte[v * nx + u]) { const d = Y[b] - Y[a]; if (d > .4 && d < 1.5 && !D[b] && frei(X[a], Y[b] + .03, Z[a], MASS.duck) && frei((X[a] + X[b]) / 2, Y[b] + .05, (Z[a] + Z[b]) / 2, MASS.duck)) K[a].push([b, SPRINGT]); else if (d < 0 && d > -4.2 && frei((X[a] + X[b]) / 2, Y[a] + .05, (Z[a] + Z[b]) / 2, MASS.steh) && frei(X[b], Y[a] + .05, Z[b], MASS.steh) && F.frei(X[b], Y[a] + .4, Z[b], X[b], Y[b] + .3, Z[b], false)) K[a].push([b, FAELLT]); } }
  // nur was vom Start aus erreichbar ist
  const da = new Int32Array(n).fill(-1), liste = []; const naechst = p => { let b = -1, w = 1e9; for (let i = 0; i < n; i++) { const d = (X[i] - p[0]) ** 2 + (Z[i] - p[2]) ** 2 + 4 * (Y[i] - p[1]) ** 2; if (d < w) { w = d; b = i; } } return b; };
  for (const p of start) { const a = naechst(p); if (a >= 0 && da[a] < 0) { da[a] = liste.length; liste.push(a); } } for (let q = 0; q < liste.length; q++) for (const [b] of K[liste[q]]) if (da[b] < 0) { da[b] = liste.length; liste.push(b); }
  const m = liste.length, ort = new Float32Array(m * 3), nb = new Uint16Array(m * 8).fill(65535), art = new Uint8Array(m * 8), duck = new Uint8Array(m), sicht = new Uint8Array(m * 16);
  liste.forEach((a, i) => { ort.set([X[a], Y[a], Z[a]], i * 3); duck[i] = D[a]; K[a].slice().sort((p, q) => p[1] - q[1]).slice(0, 8).forEach(([b, t], k) => { nb[i * 8 + k] = da[b]; art[i * 8 + k] = t; }); for (let w = 0; w < 8; w++) { const c = Math.cos(w * Math.PI / 4), s = Math.sin(w * Math.PI / 4); [.95, 1.55].forEach((h, e) => { const t = F.strahl(X[a], Y[a] + h, Z[a], c, 0, s, 25, true); sicht[i * 16 + w * 2 + e] = Math.min(255, Math.round((t ? t.t : 25) * 10)); }); } });
  return {z, lo: [lo[0], lo[2]], nx, nz, n: m, alle: n, ort, nb, art, duck, sicht};
}

export class Wege {
  constructor(d) {
    Object.assign(this, d); const {nx, nz, n, ort, z, lo} = d; const c = new Int32Array(nx * nz + 1), zelle = new Int32Array(n); for (let i = 0; i < n; i++) { const s = Math.min(nz - 1, Math.floor((ort[i * 3 + 2] - lo[1]) / z)) * nx + Math.min(nx - 1, Math.floor((ort[i * 3] - lo[0]) / z)); zelle[i] = s; c[s + 1]++; } for (let i = 0; i < nx * nz; i++) c[i + 1] += c[i]; this.ab = c.slice(); this.in = new Int32Array(n); const f = c.slice(); for (let i = 0; i < n; i++) this.in[f[zelle[i]]++] = i;
    this.g = new Float32Array(n); this.von = new Int32Array(n); this.st = new Uint32Array(n); this.zu = new Uint8Array(n); this.lauf = 0; this.hp = new Int32Array(n * 4 + 16); this.hf = new Float32Array(n * 4 + 16); this.last = new Float32Array(n); // last: Zuschlag (Gefahr, Gedränge)
  }
  // nächste begehbare Stelle
  nah(x, y, z, weit = 3) { const s = this.z, i0 = Math.floor((x - this.lo[0]) / s), j0 = Math.floor((z - this.lo[1]) / s), R = Math.ceil(weit / s); let b = -1, w = 1e9; for (let r = 0; r <= R; r++) { for (let j = j0 - r; j <= j0 + r; j++) for (let i = i0 - r; i <= i0 + r; i++) { if (Math.max(Math.abs(i - i0), Math.abs(j - j0)) !== r || i < 0 || j < 0 || i >= this.nx || j >= this.nz) continue; const c = j * this.nx + i; for (let k = this.ab[c]; k < this.ab[c + 1]; k++) { const q = this.in[k], dx = this.ort[q * 3] - x, dy = this.ort[q * 3 + 1] - y, dz = this.ort[q * 3 + 2] - z, d = dx * dx + dz * dz + dy * dy * 5; if (d < w) { w = d; b = q; } } } if (b >= 0 && r * s > Math.sqrt(w)) break; } return b; }
  // A*: Liste der Stellen von a nach b (b zuerst am Ende), leer = kein Weg
  weg(a, b, mal = 1, extra = null) {   // extra: eigener Zuschlag je Stelle
    if (a < 0 || b < 0) return []; const {ort, nb, art, g, von, st, zu, hp, hf, last} = this, lauf = ++this.lauf, bx = ort[b * 3], by = ort[b * 3 + 1], bz = ort[b * 3 + 2], H = i => Math.hypot(ort[i * 3] - bx, (ort[i * 3 + 1] - by) * 1.2, ort[i * 3 + 2] - bz); let n = 0;
    const rein = (i, f) => { let k = n++; while (k) { const p = (k - 1) >> 1; if (hf[p] <= f) break; hf[k] = hf[p]; hp[k] = hp[p]; k = p; } hf[k] = f; hp[k] = i; }, raus = () => { const t = hp[0], f = hf[--n], i = hp[n]; let k = 0; for (;;) { let c = k * 2 + 1; if (c >= n) break; if (c + 1 < n && hf[c + 1] < hf[c]) c++; if (hf[c] >= f) break; hf[k] = hf[c]; hp[k] = hp[c]; k = c; } hf[k] = f; hp[k] = i; return t; };
    st[a] = lauf; zu[a] = 0; g[a] = 0; von[a] = -1; rein(a, H(a)); while (n) { const i = raus(); if (zu[i] && st[i] === lauf) continue; if (i === b) break; zu[i] = 1; for (let k = 0; k < 8; k++) { const j = nb[i * 8 + k]; if (j === 65535) break; if (st[j] === lauf && zu[j]) continue; const t = art[i * 8 + k], d = Math.hypot(ort[j * 3] - ort[i * 3], ort[j * 3 + 1] - ort[i * 3 + 1], ort[j * 3 + 2] - ort[i * 3 + 2]), q = g[i] + d * (t === DUCKT ? 2 : 1) + (t === SPRINGT ? 3.2 : t === FAELLT ? 1.2 : 0) + last[j] * mal + (extra ? extra[j] : 0); if (st[j] === lauf && g[j] <= q) continue; st[j] = lauf; zu[j] = 0; g[j] = q; von[j] = i; if (n < hp.length - 1) rein(j, q + H(j)); } }
    if (st[b] !== lauf || a !== b && von[b] < 0) return []; const w = []; for (let i = b; i >= 0; i = von[i]) { w.push(i); if (i === a) break; } return w.reverse();
  }
  // Ist die gerade Linie zwischen zwei Stellen begehbar (ohne Sprung)?
  gerade(a, b) { const o = this.ort, dx = o[b * 3] - o[a * 3], dz = o[b * 3 + 2] - o[a * 3 + 2], l = Math.hypot(dx, dz), n = Math.ceil(l / (this.z * .5)); let y = o[a * 3 + 1]; for (let i = 1; i < n; i++) { const t = i / n, x = o[a * 3] + dx * t, z = o[a * 3 + 2] + dz * t, c = Math.floor((z - this.lo[1]) / this.z) * this.nx + Math.floor((x - this.lo[0]) / this.z); let g = -1; for (let k = this.ab[c]; k < this.ab[c + 1]; k++) { const q = this.in[k]; if (Math.abs(o[q * 3 + 1] - y) < .42 && !this.duck[q]) { g = q; break; } } if (g < 0) return false; y = o[g * 3 + 1]; } return Math.abs(o[b * 3 + 1] - y) < .42; }
  laenge(w) { let s = 0; for (let i = 1; i < w.length; i++) s += Math.hypot(this.ort[w[i] * 3] - this.ort[w[i - 1] * 3], this.ort[w[i] * 3 + 1] - this.ort[w[i - 1] * 3 + 1], this.ort[w[i] * 3 + 2] - this.ort[w[i - 1] * 3 + 2]); return s; }
  artVon(a, b) { for (let k = 0; k < 8; k++) if (this.nb[a * 8 + k] === b) return this.art[a * 8 + k]; return GEHT; }
  // Deckung gegen eine Richtung (Winkel): 2 = ganz, 1 = geduckt, 0 = keine
  deckung(i, w) { const k = ((Math.round(w / (Math.PI / 4)) % 8) + 8) % 8; return this.sicht[i * 16 + k * 2 + 1] < 11 ? 2 : this.sicht[i * 16 + k * 2] < 11 ? 1 : 0; }
}
