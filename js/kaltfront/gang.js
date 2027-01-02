// Bewegung einer Figur: gehen, rennen, ducken, rutschen, springen, hochziehen. Für Menschen und Computergegner gleich.
export const MASS = {r: .31, steh: 1.78, duck: 1.16, augeSteh: 1.63, augeDuck: 1.02};
export const TEMPO = {geh: 4.5, renn: 6.5, duck: 2.3, zielen: 2.7, rutsch: 8.4, sprung: 4.75, schwer: 14.5};
const H = (f) => MASS.steh + (MASS.duck - MASS.steh) * f;

export function neuerGang(x = 0, y = 0, z = 0) { return {x, y, z, vx: 0, vy: 0, vz: 0, boden: true, bny: 1, bnx: 0, bnz: 0, bs: 0, duck: 0, rutsch: 0, rutschPause: 0, luft: 0, kletter: 0, kx: 0, ky: 0, kz: 0, k0x: 0, k0y: 0, k0z: 0, fall: 0, schritt: 0, renn: false, landung: 0}; }
export const hoehe = g => H(g.duck);
export const auge = g => MASS.augeSteh + (MASS.augeDuck - MASS.augeSteh) * g.duck;

// e: {vx, vz: gewünschte Richtung (Länge 0..1, Weltachsen), renn, duck, sprung (gerade gedrückt), zielen, mal (Tempo der Waffe)}
export function gehen(g, e, dt, W) {
  const r = MASS.r; g.landung = 0;
  if (g.kletter > 0) { // Hochziehen: fester Ablauf, danach wieder frei
    g.kletter = Math.max(0, g.kletter - dt / .42); const t = 1 - g.kletter, a = Math.min(1, t / .62), b = Math.max(0, (t - .45) / .55), s = a * a * (3 - 2 * a), q = b * b * (3 - 2 * b); g.y = g.k0y + (g.ky - g.k0y) * s; g.x = g.k0x + (g.kx - g.k0x) * q; g.z = g.k0z + (g.kz - g.k0z) * q; g.vx = g.vz = g.vy = 0; if (!g.kletter) { g.boden = true; } return; }
  const l = Math.hypot(e.vx, e.vz), wx = l > 1 ? e.vx / l : e.vx, wz = l > 1 ? e.vz / l : e.vz, geht = Math.min(1, l); g.rutschPause = Math.max(0, g.rutschPause - dt);
  // Rutschen: aus vollem Lauf ducken
  const tempo = Math.hypot(g.vx, g.vz); if (e.duck && g.renn && g.boden && !g.rutsch && !g.rutschPause && tempo > 5.4) { g.rutsch = .78; const q = TEMPO.rutsch / tempo; g.vx *= q; g.vz *= q; }
  if (g.rutsch > 0) { g.rutsch = Math.max(0, g.rutsch - dt); if (!e.duck || tempo < 2.6) g.rutsch = 0; if (!g.rutsch) g.rutschPause = .5; }
  // Höhe
  const will = e.duck || g.rutsch > 0 ? 1 : 0; if (will > g.duck) g.duck = Math.min(1, g.duck + dt * 7.5); else if (will < g.duck) { const d = Math.max(0, g.duck - dt * 6.2); if (!W.kapsel(g.x, g.y + .04, g.z, r * .92, H(d))) g.duck = d; }
  g.renn = e.renn && geht > .6 && !e.zielen && g.duck < .4 && !g.rutsch; const mal = e.mal || 1, soll = (g.duck > .5 ? TEMPO.duck : g.renn ? TEMPO.renn : e.zielen ? TEMPO.zielen : TEMPO.geh) * mal * geht;
  if (g.rutsch > 0) { const q = Math.exp(-dt * 1.35); g.vx = g.vx * q + wx * dt * 3; g.vz = g.vz * q + wz * dt * 3; }
  else { const k = geht > .01 ? (wx * g.vx + wz * g.vz < 0 ? 62 : 44) : 38, b = g.boden ? 1 : .24, zx = (geht > .01 ? wx / geht : 0) * soll, zz = (geht > .01 ? wz / geht : 0) * soll; if (g.boden || geht > .01) { const dx = zx - g.vx, dz = zz - g.vz, d = Math.hypot(dx, dz), m = k * b * dt; if (d <= m || d < 1e-6) { g.vx = zx; g.vz = zz; } else { g.vx += dx / d * m; g.vz += dz / d * m; } } }
  if (e.sprung) { if (!hochziehen(g, wx, wz, W) && (g.boden || g.luft < .1) && g.vy < 1) { g.vy = TEMPO.sprung; g.boden = false; g.luft = 1; g.rutsch = 0; } }
  const stand = g.boden; if (!g.boden) g.vy -= TEMPO.schwer * dt; else g.vy = 0;
  // Bewegen in kleinen Stücken, nach jedem aus der Wand schieben
  const h = H(g.duck), n = Math.max(1, Math.ceil(Math.hypot(g.vx, g.vy, g.vz) * dt / .12)), q = dt / n; let boden = false; const y0 = g.y;
  for (let i = 0; i < n; i++) {
    const ax = g.x, ay = g.y, az = g.z; if (g.boden) { const d = -(g.vx * g.bnx + g.vz * g.bnz) / Math.max(.5, g.bny); g.y += d * q; } g.x += g.vx * q; g.y += g.vy * q; g.z += g.vz * q; let wand = false, wnx = 0, wnz = 0;
    for (let k = 0; k < 5; k++) { const c = W.kapsel(g.x, g.y, g.z, r, h); if (!c) break; if (c.ny > .64) { boden = true; g.bnx = c.nx; g.bny = c.ny; g.bnz = c.nz; g.bs = c.s; g.y += c.tief / c.ny + 1e-4; if (g.vy < 0) { if (!stand && !g.landung) g.landung = -g.vy; g.vy = 0; } } else { const m = c.tief + 1e-4; g.x += c.nx * m; g.y += c.ny * m; g.z += c.nz * m; const v = g.vx * c.nx + g.vy * c.ny + g.vz * c.nz; if (v < 0) { g.vx -= c.nx * v; if (c.ny < -.3) g.vy = Math.min(0, g.vy); g.vz -= c.nz * v; } if (Math.abs(c.ny) < .5) { wand = true; wnx = c.nx; wnz = c.nz; } } }
    if (wand && (g.boden || boden) && geht > .1 && (wx * wnx + wz * wnz) < -.25) { // kleine Stufe hinauf
      const st = .40, bx = g.x + (wx / geht) * .09, bz = g.z + (wz / geht) * .09; if (!W.kapsel(g.x, g.y + st, g.z, r * .96, h) && !W.kapsel(bx, ay + st + .01, bz, r * .96, h)) { const t = W.strahl(bx + wx / geht * (r + .05), ay + st + .3, bz + wz / geht * (r + .05), 0, -1, 0, st + .28); if (t && t.ny > .7) { const neu = ay + st + .3 - t.t; if (neu > ay + .03 && neu <= ay + st && !W.kapsel(bx, neu + .02, bz, r * .96, h)) { g.x = bx; g.y = neu + .005; g.z = bz; boden = true; g.bny = 1; g.bnx = g.bnz = 0; } } } }
  }
  if (!boden && stand && g.vy <= 0) { // am Boden bleiben (Rampe hinunter)
    const t = W.strahl(g.x, g.y + .35, g.z, 0, -1, 0, .35 + .34); if (t && t.ny > .64) { const auf = g.y + .35 - t.t + r * (1 / t.ny - 1), neu = Math.min(auf, g.y); if (auf < g.y + .1 && !W.kapsel(g.x, neu + .012, g.z, r * .97, h)) { g.y = neu; boden = true; g.bnx = t.nx; g.bny = t.ny; g.bnz = t.nz; g.bs = t.s; } } }
  if (boden) { g.boden = true; g.luft = 0; } else { g.boden = false; g.luft += dt; } const t2 = Math.hypot(g.vx, g.vz); g.schritt = g.boden && !g.rutsch ? g.schritt + t2 * dt : g.schritt; g.steig = (g.y - y0) / dt;
}

// Kante vor der Figur? Dann hinauf (bis 1,55 m)
function hochziehen(g, wx, wz, W) {
  const l = Math.hypot(wx, wz); if (l < .3) return false; const dx = wx / l, dz = wz / l, r = MASS.r; for (const weit of [.42, .6]) { const x = g.x + dx * weit, z = g.z + dz * weit, t = W.strahl(x + dx * .12, g.y + 2.0, z + dz * .12, 0, -1, 0, 1.75); if (!t || t.ny < .8) continue; const y = g.y + 2.0 - t.t, d = y - g.y; if (d < .62 || d > 1.55) continue; const ex = x + dx * .16, ez = z + dz * .16; if (W.kapsel(ex, y + .02, ez, r * .9, H(1)) || W.kapsel(g.x, y + .02, g.z, r * .8, H(1))) continue; const steh = !W.kapsel(ex, y + .02, ez, r * .9, H(0)); if (!steh) g.duck = 1; g.kletter = 1; g.k0x = g.x; g.k0y = g.y; g.k0z = g.z; g.kx = ex; g.ky = y + .01; g.kz = ez; return true; } return false;
}
