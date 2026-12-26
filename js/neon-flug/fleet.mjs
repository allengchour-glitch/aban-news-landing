// The orbital sky is static. Hull plates, interceptors and fire have independent trajectories.
import { duration } from "./core.mjs?v=fa2f351e1ba1";
const panorama = new Image();
panorama.src = "/assets/neon-flug/perihelion-v1.webp";
export const sectors = ["Sonnenwache", "Eisenhafen", "Kernbruch"];
function poly(g, c, ...pts) {
  g.fillStyle = c;
  g.beginPath();
  for (const p of pts) g.lineTo(p.x, p.y);
  g.closePath();
  g.fill();
}
function jet(g, x, y, r, c) {
  const light = g.createRadialGradient(x, y, 0, x, y, r);
  light.addColorStop(0, "#fff");
  light.addColorStop(0.2, c);
  light.addColorStop(1, c + "00");
  g.fillStyle = light;
  g.fillRect(x - r, y - r, r * 2, r * 2);
}
function salvo(v, s) {
  const g = v.ctx,
    t = s.t;
  if (v.reduced) return;
  g.save();
  g.globalCompositeOperation = "lighter";
  for (let i = 0; i < 14; i++) {
    const side = i % 2 ? 1 : -1,
      u = (t * (0.5 + 0.11 * (i % 4)) + i * 0.713) % 1;
    const z = -100 + u * 98;
    const y = i % 3 === 0 ? -8 : 9 + ((i * 7) % 19);
    const a = v.project(side * (52 - 104 * u), y, z);
    const b = v.project(side * (55 - 104 * u), y, z - 4);
    if (a.x < 0 || a.x > v.w) continue;
    const tint = side === 1 ? "#ff3b13" : "#18eab7";
    g.beginPath();
    g.moveTo(a.x, a.y);
    g.lineTo(b.x, b.y);
    g.strokeStyle = tint + "55";
    g.lineWidth = 6;
    g.stroke();
    g.strokeStyle = tint;
    g.lineWidth = 2;
    g.stroke();
    g.strokeStyle = "#ffecd4";
    g.lineWidth = 0.7;
    g.stroke();
    if (u > 0.43 && u < 0.53 && i % 3 === 2)
      jet(g, a.x, a.y, 24 * Math.sin((u - 0.43) * 31.4), "#ff7730");
  }
  g.restore();
  // Escort wing peels away on both sides, outside the playable lanes.
  for (let i = 0; i < 3; i++) {
    const u = (t + i * 0.34) % 8;
    if (u > 4.5) continue;
    const side = Math.floor((t + i * 0.34) / 8) % 2 ? 1 : -1;
    const x = side * (12 + i * 2 + u * u * 1.9),
      y = 6 + u * 2 + i * 1.8,
      z = 3 - u * 27;
    const p = v.project(x, y, z);
    if (p.x < -110 || p.x > v.w + 110) continue;
    g.save();
    g.translate(p.x, p.y);
    g.rotate(side * (u * 0.21 - 0.5));
    g.scale(p.k, p.k);
    g.globalAlpha = Math.min(1, 4.5 - u);
    for (const dir of [-1, 1]) {
      g.save();
      g.scale(dir, 1);
      poly(
        g,
        "#0b1627",
        { x: 0, y: -1.45 },
        { x: 0.45, y: -0.2 },
        { x: 2.6, y: 0.9 },
        { x: 0.35, y: 0.5 },
        { x: 0, y: 0.85 },
      );
      poly(
        g,
        "#90acc1",
        { x: 0, y: -1.45 },
        { x: 0.16, y: 0 },
        { x: 2.6, y: 0.9 },
        { x: 0.35, y: -0.15 },
      );
      jet(g, 0.33, 0.47, 0.57, "#65dcff");
      g.restore();
    }
    g.restore();
  }
}
// Reusable aft sections with inset turbines, cooling vanes and docking clamps.
const plates = new Map();
function aft(index) {
  const key = index % 4;
  if (plates.has(key)) return plates.get(key);
  const plate = document.createElement("canvas");
  plate.width = 320;
  plate.height = 416;
  const g = plate.getContext("2d");
  g.beginPath();
  g.moveTo(0, 37);
  g.lineTo(42, 0);
  g.lineTo(244, 0);
  g.lineTo(320, 92);
  g.lineTo(320, 330);
  g.lineTo(232, 416);
  g.lineTo(36, 416);
  g.lineTo(0, 366);
  g.closePath();
  g.clip();
  g.fillStyle = "#070d19";
  g.fillRect(0, 0, 320, 416);
  for (let j = 0; j < 260; j++) {
    const x = ((j * 17 + key * 4) % 21) * 16,
      y = ((j * 3 + Math.floor(j / 21)) % 27) * 16;
    g.fillStyle = ["#344152", "#232c40", "#191f32", "#101a2a"][j % 4];
    g.fillRect(x, y, 29, 14);
    g.fillStyle = "#5a6271";
    g.fillRect(x, y, 29, 1);
  }
  for (const x of [10, 22, 264, 279]) {
    g.fillStyle = "#060c17";
    g.fillRect(x, 0, 13, 404);
    g.fillStyle = "#47586a";
    g.fillRect(x, 0, 5, 404);
    for (let i = 0; i < 16; i++) {
      g.fillStyle = i % 3 ? "#445670" : "#ffb678";
      g.fillRect(x, i * 24, 10, 4);
    }
  }
  for (let j = 0; j < 3; j++) {
    const y = 42 + j * 159;
    g.fillStyle = "#060e1d";
    g.fillRect(45, y, 195, 40);
    for (let i = 0; i < 19; i++) {
      g.fillStyle = i % 4 === key ? "#ffbe68" : "#667681";
      g.fillRect(49 + 10 * i, y + 6, 6, 17);
    }
  }
  const blue = key % 2 === 0;
  for (const y of [134, 295]) {
    g.save();
    g.translate(145, y);
    for (const [r, c] of [
      [83, "#1c2538"],
      [74, "#070d17"],
      [66, "#697685"],
      [62, "#171f2d"],
      [42, "#060912"],
    ]) {
      g.fillStyle = c;
      g.beginPath();
      g.arc(0, 0, r, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 24; i++) {
      g.rotate(Math.PI / 12);
      g.fillStyle = i % 4 ? "#394353" : "#a88a6c";
      g.fillRect(-4, 49, 8, 22);
    }
    g.strokeStyle = blue ? "#90faff" : "#ffa36d";
    g.lineWidth = 5;
    g.beginPath();
    g.arc(0, 0, 39, 0, Math.PI * 2);
    g.stroke();
    jet(g, 0, 0, 95, blue ? "#229fff" : "#ee420d");
    jet(g, 0, 0, 48, blue ? "#72faff" : "#ffb658");
    g.restore();
  }
  plates.set(key, plate);
  return plate;
}

function hull(v, s) {
  const g = v.ctx,
    travel = s.t * 32,
    step = 13;
  const approach = ((duration(s) - 20) * 32) / step;
  const first = Math.floor(travel / step);
  for (let i = first + 14; i >= first; i--) {
    const near = Math.min(9, travel - i * step),
      far = travel - (i + 1) * step;
    const trench = i >= approach || (i + 8 * s.level) % 54 >= 32;
    const half = trench ? 13 : 19;
    const P = (x, y, u) => v.project(x, y, far + (near - far) * u);
    const plate = (c, x, X, y, Y) =>
      poly(g, c, P(x, y, 0), P(X, Y, 0), P(X, Y, 1), P(x, y, 1));
    const strip = (c, x, y, Y, a, b) =>
      poly(g, c, P(x, y, a), P(x, Y, a), P(x, Y, b), P(x, y, b));
    g.globalAlpha = Math.min(1, (first + 15 - i) / 6);
    if (trench) {
      plate("#131c2d", -22, 22, -6, -6);
      for (const x of [-10, -7, -1, 1, 7, 10])
        plate("#354057", x, x + 0.15, -5.98, -5.98);
      for (const x of [-8, 8])
        plate(i % 4 ? "#4387a3" : "#bcfaff", x, x + 0.21, -5.9, -5.9);
      poly(
        g,
        "#080f1a",
        P(-14, -6, 0.93),
        P(14, -6, 0.93),
        P(14, -6, 1),
        P(-14, -6, 1),
      );
    }
    for (const d of [-1, 1]) {
      if (!trench && (i + (d > 0 ? 5 : 0)) % 14 < 9) continue;
      const x = d * half,
        h = trench
          ? 9 + (i % 4 === 1 ? 4 : 0)
          : 1 + ((Math.floor((i + (d > 0 ? 5 : 0)) / 14) * 7) % 5);
      const floor = trench ? -6 : -13;
      const edge = x + d * 1.3;
      // Armour ribs cast their own silhouette against the planet.
      plate(i % 2 ? "#172335" : "#202e43", x, x, floor, h);
      plate("#425165", x, edge, h, h + 0.8);
      plate(d > 0 ? "#3a4658" : "#756559", edge, x + d * 14, h + 0.8, h + 0.8);
      for (let row = floor + 1; row < h - 1; row += 3) {
        strip("#080f1b", x, row, row + 2.3, 0.05, 0.97);
        strip("#293647", x, row + 0.15, row + 2.2, 0.09, 0.65);
        strip("#536476", x, row + 2, row + 2.2, 0.09, 0.65);
        if (!v.low)
          for (let k = 0; k < 4; k++)
            strip(
              k === i % 4 ? "#ffc88a" : "#42526a",
              x,
              row + 0.65,
              row + 1.7,
              0.7 + 0.066 * k,
              0.73 + 0.066 * k,
            );
      }
      strip("#050d19", x, h - 1, h - 0.24, 0, 1);
      strip(
        i % 3 === 0 ? "#ff7435" : "#8bdeff",
        x,
        h - 0.86,
        h - 0.61,
        0.12,
        0.88,
      );
      if (!trench && (i + (d > 0 ? 5 : 0)) % 14 === 9) {
        const p = P(x, h + 0.8, 1);
        g.save();
        g.translate(p.x, p.y);
        g.scale(d, 1);
        g.drawImage(aft(i), 0, 0, 14 * p.k, (h + 0.8 - floor) * p.k);
        g.restore();
      } else if (trench) {
        poly(
          g,
          "#0f1929",
          P(x, floor, 1),
          P(x, h, 1),
          P(edge, h + 0.8, 1),
          P(x + d * 14, h + 0.8, 1),
          P(x + d * 14, floor, 1),
        );
      }
      poly(
        g,
        "#293346",
        P(x, floor, 1),
        P(x, h, 1),
        P(edge, h + 0.8, 1),
        P(edge, floor, 1),
      );
      if (i % 3 === 0) {
        const lamp = P(edge, h + 0.8, 1);
        jet(g, lamp.x, lamp.y, lamp.k * 1.25, "#ff6318");
      }
    }
  }
  g.globalAlpha = 1;
}
export function fleet(v, s) {
  const g = v.ctx,
    { w, h } = v;
  g.save();
  g.fillStyle = "#030815";
  g.fillRect(0, 0, w, h);
  if (panorama.naturalWidth) {
    const scale = Math.max(w / panorama.width, h / panorama.height);
    const W = scale * panorama.width,
      H = scale * panorama.height;
    g.drawImage(
      panorama,
      (w - W) * (w < h ? 0.655 : 0.54),
      (h - H) * 0.34,
      W,
      H,
    );
  }
  if (s.level) {
    g.fillStyle = s.level === 1 ? "#0054b72b" : "#95123238";
    g.fillRect(0, 0, w, h);
  }
  salvo(v, s);
  hull(v, s);
  if (!v.reduced) {
    const f = s.feedback.findLast(
      (f) => f.kind === "destroy" && f.t > duration(s) - 5 && s.t - f.t < 1.7,
    );
    if (f) {
      const u = (s.t - f.t) / 1.7;
      g.globalCompositeOperation = "lighter";
      g.globalAlpha = (1 - u) ** 2;
      jet(g, w * 0.5, h * 0.46, h * (0.28 + u), "#ff6116");
      const wave = g.createLinearGradient(0, h * 0.4, 0, h * 0.52);
      wave.addColorStop(0, "#ff762000");
      wave.addColorStop(0.5, "#ffc071");
      wave.addColorStop(1, "#ff762000");
      g.fillStyle = wave;
      g.fillRect(0, h * 0.4, w, h * 0.12);
    }
  }
  g.restore();
}
export function reactor(v, e, z, s) {
  const p = v.project(0, 0.7, z);
  if (!p || z > 2 || z < -255) return;
  const g = v.ctx;
  g.save();
  g.translate(p.x, p.y);
  g.scale(p.k, p.k);
  g.globalAlpha = Math.min(1, Math.max(0, (255 + z) / 64));
  if (!v.reduced) g.rotate(s.t * 0.32);
  for (let j = 0; j < e.hp; j++) {
    g.rotate((Math.PI * 2) / e.hp);
    g.fillStyle = "#25374d";
    g.fillRect(-1.25, -6, 2.5, 3);
    g.fillStyle = "#6f8393";
    g.fillRect(-1, -5.9, 2, 0.25);
    g.fillStyle = j < e.hp - (s.droneHits[e.id] || 0) ? "#ff6126" : "#0b1420";
    g.fillRect(-0.85, -5, 1.7, 1.55);
  }
  g.strokeStyle = "#ffbc76";
  g.lineWidth = 0.22;
  g.beginPath();
  g.arc(0, 0, 3, 0, Math.PI * 2);
  g.stroke();
  jet(g, 0, 0, 3.8, "#ff570f");
  jet(g, 0, 0, 1.9, "#ffe4ae");
  g.restore();
}
