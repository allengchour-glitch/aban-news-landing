// Feste Welt als Dreiecke in einem Kastenbaum: Strahlen und Kapseln. Keine Grafik, läuft auch in Node.
// Achsen: x Ost, y oben, z Süden, Meter.

export class Fest {
  // ort: xyz je Ecke, index: drei Ecken je Dreieck, sorte: Material je Dreieck (Nummer in sorten)
  constructor(ort, index, sorte, sorten) {
    this.sorten = sorten; this.GRENZE = sorten.indexOf('grenze'); this.GITTER = sorten.indexOf('gitter'); const n = this.n = index.length / 3, T = this.T = new Float32Array(n * 12), S = this.S = new Uint8Array(n), m = new Float32Array(n * 3), ord = new Uint32Array(n);
    const lo = new Float32Array(n * 3), hi = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { ord[i] = i; for (let k = 0; k < 3; k++) { const a = ort[index[i * 3] * 3 + k], b = ort[index[i * 3 + 1] * 3 + k], c = ort[index[i * 3 + 2] * 3 + k]; lo[i * 3 + k] = Math.min(a, b, c); hi[i * 3 + k] = Math.max(a, b, c); m[i * 3 + k] = (a + b + c) / 3; } }
    const max = Math.max(1, n * 2), K = this.K = new Float32Array(max * 6), L = this.L = new Int32Array(max * 2); let knoten = 0;
    const bau = (a, e) => { // Ordnung ord[a..e)
      const k = knoten++, o = k * 6; let x0 = 1e9, y0 = 1e9, z0 = 1e9, x1 = -1e9, y1 = -1e9, z1 = -1e9, u0 = 1e9, v0 = 1e9, w0 = 1e9, u1 = -1e9, v1 = -1e9, w1 = -1e9;
      for (let i = a; i < e; i++) { const t = ord[i] * 3; x0 = Math.min(x0, lo[t]); y0 = Math.min(y0, lo[t + 1]); z0 = Math.min(z0, lo[t + 2]); x1 = Math.max(x1, hi[t]); y1 = Math.max(y1, hi[t + 1]); z1 = Math.max(z1, hi[t + 2]); u0 = Math.min(u0, m[t]); v0 = Math.min(v0, m[t + 1]); w0 = Math.min(w0, m[t + 2]); u1 = Math.max(u1, m[t]); v1 = Math.max(v1, m[t + 1]); w1 = Math.max(w1, m[t + 2]); }
      K[o] = x0; K[o + 1] = y0; K[o + 2] = z0; K[o + 3] = x1; K[o + 4] = y1; K[o + 5] = z1;
      if (e - a <= 4) { L[k * 2] = -a - 1; L[k * 2 + 1] = e - a; return k; }
      const du = u1 - u0, dv = v1 - v0, dw = w1 - w0, ax = du >= dv && du >= dw ? 0 : dv >= dw ? 1 : 2, mi = [(u0 + u1) / 2, (v0 + v1) / 2, (w0 + w1) / 2][ax]; let i = a, j = e - 1;
      while (i <= j) { if (m[ord[i] * 3 + ax] < mi) i++; else { const t = ord[i]; ord[i] = ord[j]; ord[j] = t; j--; } } if (i === a || i === e) { i = (a + e) >> 1; ord.subarray(a, e).sort((p, q) => m[p * 3 + ax] - m[q * 3 + ax]); }
      const l = bau(a, i), r = bau(i, e); L[k * 2] = l; L[k * 2 + 1] = r; return k; };
    if (n) bau(0, n);
    for (let i = 0; i < n; i++) { const t = ord[i], o = i * 12; S[i] = sorte[t]; for (let e = 0; e < 3; e++) for (let k = 0; k < 3; k++) T[o + e * 3 + k] = ort[index[t * 3 + e] * 3 + k]; const ax = T[o + 3] - T[o], ay = T[o + 4] - T[o + 1], az = T[o + 5] - T[o + 2], bx = T[o + 6] - T[o], by = T[o + 7] - T[o + 1], bz = T[o + 8] - T[o + 2]; let nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx; const l = Math.hypot(nx, ny, nz) || 1; T[o + 9] = nx / l; T[o + 10] = ny / l; T[o + 11] = nz / l; }
    this.stapel = new Int32Array(128); this.tr = {t: 0, nx: 0, ny: 0, nz: 0, s: 0, i: -1, hinten: false}; this.ko = {tief: 0, nx: 0, ny: 0, nz: 0, s: 0};
  }

  // Nächster Treffer oder null. gitter: Schüsse gehen durch Geländer und Grenzen (durch = true)
  strahl(ox, oy, oz, dx, dy, dz, max, durch = false) {
    const {K, L, T, S, stapel} = this, ix = 1 / (dx || 1e-12), iy = 1 / (dy || 1e-12), iz = 1 / (dz || 1e-12); let p = 0, best = max, bi = -1; if (!this.n) return null; stapel[p++] = 0;
    while (p) { const k = stapel[--p], o = k * 6; let a = (K[o] - ox) * ix, b = (K[o + 3] - ox) * ix, c = (K[o + 1] - oy) * iy, d = (K[o + 4] - oy) * iy, e = (K[o + 2] - oz) * iz, f = (K[o + 5] - oz) * iz; const t0 = Math.max(Math.min(a, b), Math.min(c, d), Math.min(e, f), 0), t1 = Math.min(Math.max(a, b), Math.max(c, d), Math.max(e, f), best); if (t0 > t1) continue;
      const l = L[k * 2]; if (l >= 0) { stapel[p++] = l; stapel[p++] = L[k * 2 + 1]; continue; }
      for (let i = -l - 1, z = i + L[k * 2 + 1]; i < z; i++) { const s = S[i]; if (s === this.GRENZE || durch && s === this.GITTER) continue; const q = i * 12, e1x = T[q + 3] - T[q], e1y = T[q + 4] - T[q + 1], e1z = T[q + 5] - T[q + 2], e2x = T[q + 6] - T[q], e2y = T[q + 7] - T[q + 1], e2z = T[q + 8] - T[q + 2], px = dy * e2z - dz * e2y, py = dz * e2x - dx * e2z, pz = dx * e2y - dy * e2x, det = e1x * px + e1y * py + e1z * pz; if (det > -1e-9 && det < 1e-9) continue; const inv = 1 / det, tx = ox - T[q], ty = oy - T[q + 1], tz = oz - T[q + 2], u = (tx * px + ty * py + tz * pz) * inv; if (u < -1e-6 || u > 1.000001) continue; const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x, v = (dx * qx + dy * qy + dz * qz) * inv; if (v < -1e-6 || u + v > 1.000001) continue; const t = (e2x * qx + e2y * qy + e2z * qz) * inv; if (t > 1e-5 && t < best) { best = t; bi = i; } } }
    if (bi < 0) return null; const q = bi * 12, r = this.tr; let nx = T[q + 9], ny = T[q + 10], nz = T[q + 11]; r.hinten = nx * dx + ny * dy + nz * dz > 0; if (r.hinten) { nx = -nx; ny = -ny; nz = -nz; } r.t = best; r.nx = nx; r.ny = ny; r.nz = nz; r.s = S[bi]; r.i = bi; return r;
  }
  frei(ax, ay, az, bx, by, bz, durch = true) { const dx = bx - ax, dy = by - ay, dz = bz - az, l = Math.hypot(dx, dy, dz); return l < 1e-6 || !this.strahl(ax, ay, az, dx / l, dy / l, dz / l, l - 1e-3, durch); }

  // Tiefste Berührung einer stehenden Kapsel (Füsse x, y, z); null = frei
  kapsel(x, y, z, r, h) {
    const {K, L, T, S, stapel} = this, ya = y + r, yb = Math.max(ya, y + h - r), x0 = x - r, x1 = x + r, y0 = y, y1 = y + h, z0 = z - r, z1 = z + r; let p = 0, tief = 1e-5, gx = 0, gy = 0, gz = 0, gs = -1; if (!this.n) return null; stapel[p++] = 0;
    while (p) { const k = stapel[--p], o = k * 6; if (K[o] > x1 || K[o + 3] < x0 || K[o + 1] > y1 || K[o + 4] < y0 || K[o + 2] > z1 || K[o + 5] < z0) continue; const l = L[k * 2]; if (l >= 0) { stapel[p++] = l; stapel[p++] = L[k * 2 + 1]; continue; }
      for (let i = -l - 1, e = i + L[k * 2 + 1]; i < e; i++) { const q = i * 12; segdrei(x, ya, yb, z, T, q); const d2 = N.d2; if (d2 >= r * r) continue; const d = Math.sqrt(d2), t = r - d; if (t <= tief) continue; let nx, ny, nz; if (d > 1e-5) { nx = N.x / d; ny = N.y / d; nz = N.z / d; } else { nx = T[q + 9]; ny = T[q + 10]; nz = T[q + 11]; } tief = t; gx = nx; gy = ny; gz = nz; gs = S[i]; } }
    if (gs < 0) return null; const c = this.ko; c.tief = tief; c.nx = gx; c.ny = gy; c.nz = gz; c.s = gs; return c;
  }
}

// Kürzester Abstand senkrechte Strecke (x, ya..yb, z) gegen Dreieck; Ergebnis als Vektor vom Dreieck zur Strecke
const N = {d2: 0, x: 0, y: 0, z: 0};
function punkt(px, py, pz, T, o) { // nächster Punkt auf dem Dreieck (Ericson)
  const ax = T[o], ay = T[o + 1], az = T[o + 2], abx = T[o + 3] - ax, aby = T[o + 4] - ay, abz = T[o + 5] - az, acx = T[o + 6] - ax, acy = T[o + 7] - ay, acz = T[o + 8] - az, apx = px - ax, apy = py - ay, apz = pz - az, d1 = abx * apx + aby * apy + abz * apz, d2 = acx * apx + acy * apy + acz * apz; let v, w;
  if (d1 <= 0 && d2 <= 0) { v = 0; w = 0; } else { const bpx = apx - abx, bpy = apy - aby, bpz = apz - abz, d3 = abx * bpx + aby * bpy + abz * bpz, d4 = acx * bpx + acy * bpy + acz * bpz; if (d3 >= 0 && d4 <= d3) { v = 1; w = 0; } else { const vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) { v = d1 / (d1 - d3); w = 0; } else { const cpx = apx - acx, cpy = apy - acy, cpz = apz - acz, d5 = abx * cpx + aby * cpy + abz * cpz, d6 = acx * cpx + acy * cpy + acz * cpz; if (d6 >= 0 && d5 <= d6) { v = 0; w = 1; } else { const vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) { v = 0; w = d2 / (d2 - d6); } else { const va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { w = (d4 - d3) / (d4 - d3 + d5 - d6); v = 1 - w; } else { const n = 1 / (va + vb + vc); v = vb * n; w = vc * n; } } } } } }
  const x = px - ax - abx * v - acx * w, y = py - ay - aby * v - acy * w, z = pz - az - abz * v - acz * w, d = x * x + y * y + z * z; if (d < N.d2) { N.d2 = d; N.x = x; N.y = y; N.z = z; }
}
function segdrei(x, ya, yb, z, T, o) {
  N.d2 = 1e9; punkt(x, ya, z, T, o); if (yb > ya) { punkt(x, yb, z, T, o);
    // Kanten gegen die Strecke
    for (let e = 0; e < 3; e++) { const i = o + e * 3, j = o + ((e + 1) % 3) * 3, ex = T[j] - T[i], ey = T[j + 1] - T[i + 1], ez = T[j + 2] - T[i + 2], hx = x - T[i], hz = z - T[i + 2], g = ex * ex + ez * ez; let s = g > 1e-9 ? (hx * ex + hz * ez) / g : 0; s = s < 0 ? 0 : s > 1 ? 1 : s; const y = T[i + 1] + ey * s, yy = y < ya ? ya : y > yb ? yb : y; if (yy !== y) { const q = ex * ex + ey * ey + ez * ez; s = q > 1e-9 ? (hx * ex + (yy - T[i + 1]) * ey + hz * ez) / q : 0; s = s < 0 ? 0 : s > 1 ? 1 : s; } const dx = hx - ex * s, dy = yy - T[i + 1] - ey * s, dz = hz - ez * s, d = dx * dx + dy * dy + dz * dz; if (d < N.d2) { N.d2 = d; N.x = dx; N.y = dy; N.z = dz; } }
    // Strecke durchstösst die Fläche
    const ny = T[o + 10]; if (ny > 1e-4 || ny < -1e-4) { const y = T[o + 1] - ((x - T[o]) * T[o + 9] + (z - T[o + 2]) * T[o + 11]) / ny; if (y > ya && y < yb) punkt(x, y, z, T, o); } }
}
