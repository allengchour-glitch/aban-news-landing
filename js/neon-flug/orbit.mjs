// Static sky and sea light, with independently projected outcrops and wakes.
function surface(w, h) {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  return c.getContext("2d");
}
function random(seed) {
  return () =>
    (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
}
function face(g, color, ...xy) {
  g.beginPath();
  for (let j = 0; j < xy.length; j += 2) g.lineTo(xy[j], xy[j + 1]);
  g.closePath();
  g.fillStyle = color;
  g.fill();
}
function island(seed) {
  const g = surface(512, 680),
    r = random(seed * 1234 + 34);
  // Basalt needles descending from the forest canopy.
  for (let j = 0; j < 82; j++) {
    const x = 22 + r() * 458,
      w = 7 + r() * 27,
      height = Math.sin((x / 510) * Math.PI),
      y = 295 - height * (30 + 90 * r()),
      end = 300 + height * (65 + 260 * r());
    face(
      g,
      "#0c152b",
      x - w,
      y,
      x + w,
      y + 4,
      x + w,
      end - 72,
      x - 7,
      end,
      x - w,
      end - 80,
    );
    face(
      g,
      r() > 0.6 ? "#483851" : "#28304a",
      x - w,
      y,
      x + 3,
      y + 2,
      x - 7,
      end - 14,
      x - w,
      end - 80,
    );
    face(g, "#ff966948", x - w, y, x - w + 4, y, x - w + 1, y + 100);
    for (let k = 0; k < 18; k++) {
      g.fillStyle = r() < 0.4 ? "#ffffff0c" : "#040e2355";
      g.fillRect(
        x - w + r() * w * 1.5,
        y + r() * (end - y - 96),
        r() * 4,
        r() * 72,
      );
    }
    for (let k = 0; k < 6; k++) {
      const a = x + (r() - 0.5) * w * 2,
        b = y + r() * 18,
        h = 6 + 44 * r();
      face(g, "#0a2230", a - h * 0.19, b, a, b - h, a + h * 0.19, b);
      face(g, "#da8349", a - h * 0.19, b, a, b - h, a - h * 0.1, b);
    }
  }
  if (seed % 2 === 0) {
    for (let j = 0; j < 12; j++) {
      const x = 120 + r() * 250,
        w = 4 + 18 * r(),
        y = 65 + r() * 145;
      g.fillStyle = "#12192c";
      g.fillRect(x, y, w, 240 - y);
      g.fillRect(x + w / 2, y - r() * 54, 2, 62);
      g.fillStyle = "#ffa96a";
      g.fillRect(x, y, 2, 234 - y);
      for (let k = y + 7; k < 225; k += 7) {
        g.fillStyle = r() > 0.7 ? "#92fffd" : "#ad7264";
        g.fillRect(x + 2, k, w * 0.6, 2);
      }
    }
  }
  for (let j = 0; j < 110; j++) {
    const x = 40 + r() * 430,
      y = 282 - 45 * Math.sin((x / 510) * Math.PI) + r() * 13;
    g.fillStyle = "#101f30";
    g.fillRect(x, y, 12, 8);
    g.fillStyle = r() > 0.2 ? "#ffb26d" : "#94fdff";
    g.fillRect(x, y, 3 + r() * 4, 2);
  }
  for (let j = 0; j < 20; j++) {
    const x = 145 + r() * 215,
      y = 430 + r() * 218,
      w = 1 + r() * 10;
    face(g, "#20223a", x - w, y, x, y - w, x + w, y, x, y + 2 * w);
  }
  // Light from the suspended city, spilling over its rim.
  const x = seed % 2 ? 180 : 330;
  const mist = g.createLinearGradient(0, 250, 0, 680);
  mist.addColorStop(0, "#bdffff");
  mist.addColorStop(0.23, "#32cefa88");
  mist.addColorStop(1, "#388cff00");
  g.fillStyle = mist;
  for (let j = 0; j < 46; j++) {
    g.globalAlpha = 0.15 + r() * 0.5;
    g.fillRect(x + r() * 40, 245 + r() * 10, 1 + r() * 3, 300 + r() * 130);
  }
  g.globalAlpha = 1;
  const light = g.createRadialGradient(x + 20, 250, 0, x + 20, 250, 145);
  light.addColorStop(0, "#83ffffcd");
  light.addColorStop(1, "#1088ee00");
  g.fillStyle = light;
  g.fillRect(x - 125, 105, 290, 290);
  return g.canvas;
}
function landscape(view, sky) {
  const { w, h, level } = view,
    g = surface(w, h),
    line = Math.ceil(h * 0.425);
  const sw = Math.max(w, line * 1.9),
    sh = sw * 0.5625;
  const gradient = g.createLinearGradient(0, 0, 0, line);
  gradient.addColorStop(0, "#152057");
  gradient.addColorStop(1, "#ffa576");
  g.fillStyle = gradient;
  g.fillRect(0, 0, w, line);
  if (sky.naturalWidth) {
    g.filter =
      [
        "none",
        "hue-rotate(165deg) brightness(.75)",
        "hue-rotate(292deg) brightness(.82)",
      ][level] || "none";
    g.drawImage(sky, (w - sw) / 2, line - sh * 0.936, sw, sh);
    g.filter = "none";
  }
  const r = random(45),
    sea = g.createLinearGradient(0, line, 0, h);
  ["#ff935d", "#ae5370", "#483561", "#152953", "#07142e"].forEach((c, i) =>
    sea.addColorStop(
      [0, 0.055, 0.24, 0.56, 1][i],
      level ? ["#87bddd", "#555298", "#303268", "#152953", "#07142e"][i] : c,
    ),
  );
  g.fillStyle = sea;
  g.fillRect(0, line, w, h - line);
  // Spiegelbild in versetzten Wasserstreifen einmal je Hintergrund backen.
  if (sky.naturalWidth) {
    g.save();
    for (let y = 0; y < Math.min(line, h-line);) {
      const d = y / line;
      const band = 1 + Math.floor(d * 6);
      const dx = (r() - .5) * w * (.008 + .10*d);
      g.globalAlpha = .45 * (1-d)**2;
      g.drawImage(g.canvas, 0, line-y-band, w, band, dx, line+y, w, band);
      y += band;
    }
    g.restore();
  }
  const sun = w * 0.5 - sw * 0.11;
  for (let i = 0; i < Math.min(35000, Math.ceil(w * h / 18)); i++) {
    const u = r() ** 1.6,
      x = r() * w,
      y = line + u * (h - line);
    const bright =
      Math.abs(x - sun) < sw * (0.009 + r() ** 3 * (0.06 + u * 0.22));
    g.globalAlpha = r() * (bright ? 0.92 * (1 - u) ** 3 : 0.17);
    g.fillStyle = bright
      ? level
        ? "#c9ffff"
        : "#fff89a"
      : r() > 0.6
        ? "#ffb3ac"
        : "#041338";
    g.fillRect(x, y, 1 + r() * (3 + u * 40), 0.5 + r() * u * 3);
  }
  return g.canvas;
}
export class Orbit {
  constructor(view) {
    this.sky = new Image();
    this.sky.onload = () => (view.background = null);
    this.sky.src = "/assets/neon-flug/orbit-v1.webp";
    this.rocks = Array.from({ length: 5 }, (_, i) => island(i));
  }
  draw(view, travel) {
    const { ctx: g, w, h } = view;
    view.background ??= landscape(view, this.sky);
    g.drawImage(view.background, 0, 0);
    const first = Math.floor(travel / 24);
    for (let j = first + 10; j >= first - 1; j--) {
      const n = j + 32,
        side = n % 2 ? 1 : -1,
        z = travel - j * 24;
      const p = view.project(
        side * (23 + 5 * Math.sin(n * 7)),
        5 + 6 * Math.cos(n * 3.68),
        z,
      );
      if (!p) continue;
      const size = p.k * (14 + 7 * Math.sin(n * 5.6) ** 2);
      if (p.x + size / 2 < 0 || p.x - size / 2 > w) continue;
      g.globalAlpha = Math.min(1, Math.max(0, (235 + z) / 155));
      g.drawImage(
        this.rocks[n % 5],
        p.x - size / 2,
        p.y - size * 0.64,
        size,
        size * 1.33,
      );
    }
    g.globalAlpha = 1;
    for (let i = 1; i <= 240; i++) {
      const z = ((i * 37.47 + travel) % 124) - 114,
        x = Math.sin(i * 137) * 40;
      const p = view.project(x, -4, z),
        q = view.project(x, -4, z + 0.68);
      if (!q || p.y > h) continue;
      g.strokeStyle = i % 4 ? "#b5dfff29" : "#ffbe9a50";
      g.lineWidth = 0.3 + p.k * 0.018;
      g.beginPath();
      g.moveTo(p.x, p.y);
      g.lineTo(q.x, q.y);
      g.stroke();
    }
  }
}
// Twin nacelles, swept ceramic armour and recessed navigation lights.
export function interceptor(accent) {
  const g = surface(600, 400);
  g.translate(300, 183);
  const chrome = g.createLinearGradient(0, -135, 0, 100);
  ["#fff5ce", "#f4b78d", "#7988ac", "#333757", "#0a1328"].forEach((c, i) =>
    chrome.addColorStop(i / 4, c),
  );
  for (const side of [1, -1]) {
    g.save();
    g.scale(side, 1);
    face(
      g,
      "#080f27",
      0,
      -153,
      47,
      -37,
      261,
      53,
      296,
      15,
      279,
      90,
      90,
      65,
      64,
      114,
      0,
      78,
    );
    face(g, chrome, 44, -52, 267, 52, 268, 81, 53, 38);
    face(g, "#ffe1ae", 46, -52, 267, 52, 161, 11);
    face(g, "#101930", 72, -24, 248, 60, 84, 27);
    face(g, accent, 84, -9, 225, 55, 94, 20);
    face(g, "#ecddca", 88, 30, 247, 71, 135, 54);
    face(g, chrome, 247, 51, 294, 2, 275, 76);
    face(g, accent, 263, 57, 294, 2, 272, 66);
    for (let i = 0; i < 4; i++)
      face(
        g,
        "#121630",
        111 + i * 13,
        42 + i * 3,
        120 + i * 13,
        44 + i * 3,
        114 + i * 13,
        55 + i * 3,
        104 + i * 13,
        52 + i * 3,
      );
    face(g, "#0b132b", 27, 95, 26, -14, 121, -123, 89, 87);
    face(g, chrome, 82, 55, 121, -123, 94, 64);
    face(g, accent, 52, 0, 116, -115, 83, -29);
    face(g, chrome, 20, 76, 34, -4, 72, -38, 92, 77);
    face(g, "#10172b", 30, 61, 56, 1, 89, 58, 89, 101, 31, 101);
    g.fillStyle = accent;
    g.fillRect(33, 78, 52, 20);
    g.fillStyle = "white";
    g.fillRect(36, 81, 46, 10);
    face(g, chrome, 0, -154, 37, -55, 23, 82, 0, 108);
    face(g, "#071730", 0, -113, 23, -48, 18, 12, 0, 32);
    face(g, "#4b7092", 0, -109, 22, -46, 12, -34);
    face(g, accent, 0, 47, 18, 30, 0, 79);
    g.restore();
  }
  return g.canvas;
}

// A closed mine has a different silhouette and colour from a fly-through gate.
export function mine() {
  const g = surface(240, 300);
  g.translate(120, 150);
  for (let i = 0; i < 4; i++) {
    g.save();
    g.scale(i % 2 ? -1 : 1, i < 2 ? 1 : -1);
    face(g, "#130e29", -1, -1, 112, -1, 112, 85, 68, 142, -1, 142);
    face(g, "#703454", 54, 4, 108, 4, 108, 82, 57, 133, 35, 133, 79, 78);
    face(g, "#ff6244", 13, 132, 95, 44, 95, 65, 36, 132);
    face(g, "#ffd8a2", 13, 132, 95, 44, 95, 50);
    face(g, "#ff3448", 5, 94, 52, 43, 45, 66);
    g.restore();
  }
  const pulse = g.createRadialGradient(0, 0, 0, 0, 0, 103);
  pulse.addColorStop(0, "#fffaca");
  pulse.addColorStop(0.18, "#ff4930");
  pulse.addColorStop(1, "#ff113300");
  g.fillStyle = pulse;
  g.fillRect(-110, -110, 220, 220);
  face(g, "#fffdd8", 0, -39, 19, 0, 0, 39, -19, 0);
  return g.canvas;
}
