import { eventX, locked } from "./core.mjs?v=52234ce1467d";

// Projected armour panels, recessed engines and a glowing reactor.
function panel(g, c, ...xy) {
  g.beginPath();
  for (let i = 0; i < xy.length; i += 2) g.lineTo(xy[i], xy[i + 1]);
  g.closePath();
  g.fillStyle = c;
  g.fill();
}
function flare(g, x, y, r, tint) {
  const halo = g.createRadialGradient(x, y, 0, x, y, r);
  halo.addColorStop(0, "#fffde8");
  halo.addColorStop(0.14, "#ffdd83");
  halo.addColorStop(0.36, tint);
  halo.addColorStop(1, "#ff263000");
  g.fillStyle = halo;
  g.fillRect(x - r, y - r, r * 2, r * 2);
}
export function enemy(view, s, e, z, pilot) {
  const g = view.ctx,
    eta = e.t - s.t;
  if (eta > 4.5) return;
  const p = view.project(eventX(e, s.t), 0.7 + e.y, z);
  if (!p) return;
  const k = p.k * (e.boss ? 1.88 : 1),
    hp = e.hp || 2;
  const aim = locked(pilot, e, eta);
  g.save();
  g.translate(p.x, p.y);
  g.globalAlpha = Math.min(1, (4.5 - eta) * 2);
  g.save();
  g.scale(k, k);
  if (!view.reduced)
    g.rotate(
      0.09 * Math.sin(s.t * 5 + e.id) +
        Math.sign(e.flank || 0) * Math.max(0, eta - 2) * 0.22,
    );
  for (const sign of [-1, 1]) {
    g.save();
    g.scale(sign, 1);
    const n = e.boss ? 3 : 2.25;
    panel(g, "#151429", 0.18, -0.44, n, -1.12, 1.67, 0.32, 0.45, 0.7);
    panel(g, "#a92c41", 0.27, -0.34, n, -1.12, 1.36, -0.23, 0.62, 0.16);
    panel(g, "#ffd4ab", 0.45, -0.48, n, -1.12, n - 0.35, -0.85);
    panel(g, "#fe4750", n, -1.12, 1.66, 0.27, 1.52, 0.04);
    panel(g, "#48344a", 0.5, 0.16, 1.63, 0.29, 1.91, 1.05, 0.45, 0.57);
    panel(g, "#ff613b", 0.54, 0.38, 1.58, 0.47, 1.91, 1.05, 1.49, 0.62);
    if (e.boss) {
      panel(
        g,
        "#1d1c33",
        1,
        -0.5,
        1.72,
        -1.74,
        2.12,
        -1.6,
        1.84,
        0.43,
        1,
        0.57,
      );
      panel(g, "#bd3c40", 1.18, -0.43, 1.72, -1.74, 1.63, -0.51);
      flare(g, 1.6, -0.38, 0.64, "#ff4932");
    }
    flare(g, 1.34, 0.08, 0.49, "#ff2434");
    g.restore();
  }
  panel(g, "#251c32", -0.8, -0.12, -0.38, -0.74, 0.38, -0.74, 0.8, -0.12, 0, 1);
  panel(g, "#cd4341", -0.75, -0.16, 0, 0.2, 0.75, -0.16, 0, 0.82);
  flare(g, 0, 0, 0.91, "#ff1b24");
  g.restore();
  const r = Math.max(13, k * 1.5);
  if (eta > 0 && (aim || eta < 2.6 || e.boss)) {
    g.strokeStyle = aim ? "#9effeb" : "#ff6249";
    g.lineWidth = 2;
    g.beginPath();
    for (let i = 0; i < 4; i++) {
      g.moveTo(-r, -r * 0.58);
      g.lineTo(-r, -r);
      g.lineTo(-r * 0.58, -r);
      g.rotate(Math.PI / 2);
    }
    g.stroke();
    g.fillStyle = "#210e21";
    g.fillRect(-r, -r - 8, 2 * r, 5);
    g.fillStyle = aim ? "#76ffcb" : "#ff6648";
    g.fillRect(-r, -r - 7, 2 * r * (1 - (s.droneHits[e.id] || 0) / hp), 3);
  }
  g.restore();
}
export function rush(view, s) {
  const g = view.ctx,
    boost = s.overdrive > 0 || s.players.some((p) => p.dash > 0);
  g.save();
  // Navigationsbaken außerhalb der Flugbahn, im selben Raum wie die Gleiter.
  for (let j = view.reduced ? -1 : 4; j >= 0; j--) {
    const z = ((s.t * 22) % 32) - j * 32 - 24;
    for (const side of [-1, 1]) {
      const p = view.project(side * 12, -4, z),
        k = p.k;
      if (p.x < -2 * k || p.x > view.w + 2 * k) continue;
      g.save();
      g.translate(p.x, p.y);
      g.scale(-side * k, k);
      const wake = g.createLinearGradient(0, 0, 0, 6);
      wake.addColorStop(0, "#75def183");
      wake.addColorStop(1, "#193c6700");
      g.fillStyle = wake;
      g.fillRect(-0.82, 0, 1.6, 6);
      for (let r = 0; r < 6; r++) {
        g.beginPath();
        g.ellipse(0, r * 0.21, 1 + r * 0.28, 0.14, 0, 0, Math.PI * 2);
        g.strokeStyle = "#bbf5fc73";
        g.lineWidth = 0.045;
        g.stroke();
      }
      panel(g, "#101b30", -0.9, 0, -0.52, -10, 0.45, -10, 0.7, 0);
      panel(g, "#36465a", -0.5, -10, 0.45, -10, 0.82, -6, 0.48, -5.6);
      panel(g, "#111525", -0.5, -10, 1.8, -11.5, 1.3, -10, 0.4, -9);
      panel(g, "#71eaf4", 0.36, -9, 1.8, -11.5, 1.45, -10.3, 0.48, -8.6);
      g.fillStyle = side < 0 ? "#65ffed" : "#ffc076";
      for (let y = 0; y < 4; y++) g.fillRect(-0.2, -6 + y * 0.5, 0.78, 0.16);
      g.restore();
    }
  }
  if (view.reduced) {
    g.restore();
    return;
  }
  g.translate(view.w * 0.5, view.h * 0.425);
  for (let i = 0; i < (boost ? 95 : 40); i++) {
    const a = i * 2.4,
      v = (i * 0.618 + s.t * (boost ? 2.5 : 1.1)) % 1;
    const x = Math.cos(a) * view.w,
      y = Math.sin(a) * view.h;
    const r = 0.13 + v * v * 0.69;
    g.globalAlpha = v * (boost ? 0.85 : 0.42);
    g.strokeStyle = i % 3 ? "#abf9ff" : "#ffbf73";
    g.beginPath();
    g.moveTo(x * r, y * r);
    g.lineTo(x * r * (boost ? 1.45 : 1.13), y * r * (boost ? 1.45 : 1.13));
    g.stroke();
  }
  g.restore();
}
export function shockwaves(view, s) {
  if (view.reduced) return;
  const g = view.ctx;
  for (const f of s.feedback) {
    const age = s.t - f.t;
    if (age < 0 || age > 0.65 || f.kind !== "destroy") continue;
    const p = view.project(f.x, 0.7 + f.y, Math.min(3, f.z + age * 19));
    if (!p) continue;
    const u = age / 0.65,
      r = p.k * (f.points === 1500 ? 8 : 4) * Math.sqrt(u);
    g.save();
    g.translate(p.x, p.y);
    g.globalAlpha = 1 - u;
    g.strokeStyle = "#ffdf94";
    g.lineWidth = 3 * (1 - u) + 0.4;
    g.beginPath();
    g.ellipse(0, 0, r * 1.45, r * 0.58, -0.12, 0, Math.PI * 2);
    g.stroke();
    for (let i = 0; i < 17; i++) {
      const a = 2.4 * i + f.id,
        d = r * (0.37 + (i % 5) * 0.2);
      flare(
        g,
        Math.cos(a) * d,
        Math.sin(a) * d - age * 14,
        Math.max(1, r * 0.43 * (1 - u)),
        i % 3 ? "#fe671c" : "#ec2428",
      );
    }
    flare(g, 0, 0, p.k * 5 * (1 - u), "#ff7839");
    g.restore();
  }
}
export function barrier(view, e, z) {
  if (z < -68 || z > 2) return;
  const g = view.ctx,
    p = view.project(e.x, 0.7, z);
  g.save();
  g.translate(p.x, p.y);
  g.scale(p.k, p.k);
  g.globalAlpha = Math.min(1, (68 + z) / 22);
  const beam = g.createLinearGradient(-2, 0, 2, 0);
  for (const [pos, c] of [
    [0, "#ff193d00"],
    [0.37, "#ff193da8"],
    [0.5, "#fff3db"],
    [0.63, "#ff193da8"],
    [1, "#ff193d00"],
  ])
    beam.addColorStop(pos, c);
  g.fillStyle = beam;
  g.fillRect(-2, -5, 4, 10);
  for (const sign of [-1, 1]) {
    g.save();
    g.scale(1, sign);
    panel(g, "#141527", -2, 5.6, -1.45, 4.35, 1.45, 4.35, 2, 5.6);
    panel(g, "#ff5050", -1.4, 4.5, 1.4, 4.5, 1.1, 4.84, -1.1, 4.84);
    flare(g, 0, 4.32, 0.88, "#ff3950");
    g.restore();
  }
  g.restore();
}
