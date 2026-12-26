import { fleet, reactor } from "./fleet.mjs?v=4d8b2dca8f4b";
import {
  enemy,
  rush,
  shockwaves,
  barrier,
} from "./intercept.mjs?v=ded1de96feff";
import { FlightMotion, EFFECT_LIMIT, cameraOffset } from "./motion.mjs";
import { Orbit, interceptor, mine } from "./orbit.mjs?v=94b7801d50a4";
import {
  eventsFor,
  duration,
  eventX,
  clamp,
  LANE_WIDTH,
} from "./core.mjs?v=fa2f351e1ba1";

// Perspektivischer Canvas-Renderer: vorberechnete Motive statt teurer Echtzeit-Shader.
function canvas(w, h) {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  return c;
}
export class FastFlightView {
  constructor(container) {
    this.canvas = canvas(innerWidth, innerHeight);
    this.ctx = this.canvas.getContext("2d", { alpha: false });
    if (!this.ctx) throw Error("Canvas-Darstellung ist nicht verfügbar.");
    container.append(this.canvas);
    this.backend = "Canvas2D · perspektivischer Schnellmodus";
    this.ratio = 1;
    this.reduced = false;
    this.low = false;
    this.clock = 0;
    this.level = -1;
    this.cameraX = 0;
    this.positions = [-3.2, 3.2];
    this.banks = [0, 0];
    this.effects = [];
    this.motion = new FlightMotion();
    this.mine = mine();
    this.orbit = new Orbit(this);
    this.sprite = [interceptor("#16faff"), interceptor("#ff9036")];
    this.renderer = {
      domElement: this.canvas,
      info: { render: { calls: null, triangles: null } },
      getPixelRatio: () => this.ratio,
    };
    this.resize = () => {
      this.w = innerWidth;
      this.h = innerHeight;
      this.canvas.width = Math.round(this.w * this.ratio);
      this.canvas.height = Math.round(this.h * this.ratio);
      this.background = null;
    };
    addEventListener("resize", this.resize);
    this.resize();
  }
  quality(mode) {
    const ratio = mode === "low" ? 0.8 : Math.min(devicePixelRatio, 1.25);
    this.low = mode === "low";
    if (this.ratio !== ratio) {
      this.ratio = ratio;
      this.resize();
    }
  }
  setLevel(level) {
    if (this.level !== level) {
      this.level = level;
      this.background = null;
    }
  }
  project(x, y, z) {
    const d = 13 - z;
    if (d < 2) return null;
    const f = Math.min(this.h * 0.88, this.w * 0.54);
    return {
      x: this.w * 0.5 + ((x - this.cameraX) * f) / d,
      y: this.h * 0.425 + ((0.7 + (this.h * 2.75) / f - y) * f) / d,
      k: f / d,
    };
  }
  burst(x, color, y = 0, z = 0) {
    if (this.reduced) return;
    for (let i = 0; i < 10 && this.effects.length < EFFECT_LIMIT; i++)
      this.effects.push({
        x,
        y: 0.7 + y,
        z,
        vx: (Math.random() - 0.5) * 8,
        vy: Math.random() * 5,
        vz: Math.random() * 7,
        life: 1,
        color: "#" + color.toString(16).padStart(6, "0"),
      });
  }
  ring(x, z, color, y = 0) {
    const p = this.project(x, 0.7 + y, z);
    if (!p || p.k < 0.4) return;
    const r = 2 * p.k;
    if (p.x + r < 0 || p.x - r > this.w || p.y + r < 0 || p.y - r > this.h)
      return;
    const g = this.ctx;
    g.save();
    g.translate(p.x, p.y);
    g.rotate(this.reduced ? 0 : this.clock * 0.62);
    g.globalAlpha = Math.min(1, r / 9);
    const halo = g.createRadialGradient(0, 0, r * 0.57, 0, 0, r * 1.48);
    halo.addColorStop(0, color + "00");
    halo.addColorStop(0.51, color + "aa");
    halo.addColorStop(1, color + "00");
    g.fillStyle = halo;
    g.fillRect(-r * 1.5, -r * 1.5, r * 3, r * 3);
    function arc(radius, width, ink, end = 2 * Math.PI) {
      g.beginPath();
      g.arc(0, 0, r * radius, 0, end);
      g.lineWidth = Math.max(1, width * r);
      g.strokeStyle = ink;
      g.stroke();
    }
    arc(1, 0.24, "#132140");
    arc(1, 0.13, color);
    arc(0.99, 0.046, "white");
    for (let i = 0; i < 4; i++) {
      arc(1.16, 0.1, "#19223a", 0.81);
      arc(1.18, 0.05, color, 0.66);
      g.rotate(Math.PI / 2);
    }
    g.restore();
  }
  update(s, local, mode, dt) {
    dt = clamp(dt, 0, 0.15);
    if (s?.phase === "paused") dt = 0;
    this.clock += dt;
    if (this.motion.run !== s?.runId || this.reduced) this.effects.length = 0;
    this.motion.update(s, dt, this.reduced, (...args) => this.burst(...args));
    this.setLevel(s?.level || 0);
    const g = this.ctx;
    g.setTransform(this.ratio, 0, 0, this.ratio, 0, 0);
    this.w = innerWidth;
    this.h = innerHeight;
    const playing =
        s &&
        ["playing", "paused", "result", "victory", "failed"].includes(s.phase),
      t = playing ? s.t : this.clock * 0.15,
      travel = t * 22;
    const target = s?.players[local]?.x || 0;
    this.cameraX +=
      (cameraOffset(target, this.w, this.h) - this.cameraX) *
      Math.min(1, dt * 4);
    if (playing && s.mode === "assault") fleet(this, s);
    else this.orbit.draw(this, travel);
    if (playing) {
      if (s.mode === "assault") rush(this, s);
      const route = eventsFor(s);
      for (let idx = route.length - 1; idx >= 0; idx--) {
        const e = route[idx];
        const z = -(e.t - t) * 22;
        if (
          z > 8 ||
          z < -340 ||
          s.collected.includes(e.id) ||
          s.destroyed.includes(e.id)
        )
          continue;
        if (e.type === "beam") barrier(this, e, z);
        else if (e.type === "duet") {
          this.ring(-LANE_WIDTH, z, "#9aeee0", e.y);
          this.ring(LANE_WIDTH, z, "#ffb77e", e.y);
        } else if (e.type === "ring")
          this.ring(eventX(e, t), z, e.bonus ? "#ffd786" : "#b8f2dd", e.y);
        else if (e.type === "drone") {
          if (e.core) reactor(this, e, z, s);
          else enemy(this, s, e, z, s.players[local]);
        } else {
          const x = eventX(e, t),
            a = this.project(x - 1.35, e.y + 0.7 - 1.7, z),
            b = this.project(x + 1.35, e.y + 0.7 + 1.7, z);
          if (!a || !b) continue;
          g.drawImage(this.mine, a.x, b.y, b.x - a.x, a.y - b.y);
        }
      }
      const goalZ = -Math.max(-12, (duration(s) - t) * 22);
      if (goalZ > -340 && s.mode !== "assault") {
        const goal = this.project(0, 8, goalZ);
        if (goal) {
          g.strokeStyle = "#f8d6a4";
          g.globalAlpha = 0.6;
          g.lineWidth = Math.max(2, goal.k * 0.4);
          g.beginPath();
          g.moveTo(goal.x, Math.max(0, goal.y - goal.k * 80));
          g.lineTo(goal.x, goal.y + goal.k * 10);
          g.stroke();
          g.globalAlpha = 1;
        }
      }
    }
    const points = [];
    for (let i = 0; i < 2; i++) {
      const p = s?.players[i],
        x = p?.x ?? (i ? 3.2 : -3.2),
        prev = this.positions[i];
      this.positions[i] = x;
      this.banks[i] +=
        (clamp(
          ((this.positions[i] - prev) / Math.max(dt, 0.001)) * 0.025,
          -0.2,
          0.2,
        ) -
          this.banks[i]) *
        (1 - Math.exp(-dt * 8));
      points[i] = this.project(this.positions[i], 0.7 + (p?.y || 0), 0);
    }
    if (playing && points.every(Boolean)) {
      g.strokeStyle = s.overdrive > 0 ? "#ffe2a8" : "#98e5dd";
      g.globalAlpha = 0.25 + (s.resonance || 0) * 0.005;
      g.lineWidth = s.overdrive > 0 ? 2 : 1;
      g.beginPath();
      g.moveTo(points[0].x, points[0].y);
      g.quadraticCurveTo(
        (points[0].x + points[1].x) * 0.5,
        Math.min(points[0].y, points[1].y) - 12,
        points[1].x,
        points[1].y,
      );
      g.stroke();
      g.globalAlpha = 1;
    }
    // Projektile und Trails benutzen dieselbe Weltachse wie Ringe und Kollisionen.
    if (playing) shockwaves(this, s);
    for (const shot of s?.shots || []) {
      const a = this.project(shot.x, 0.7 + shot.y, shot.z),
        b = this.project(shot.x, 0.7 + shot.y, Math.min(0, shot.z + 8));
      if (!a || !b) continue;
      g.save();
      g.lineCap = "round";
      for (const sign of [-1, 1]) {
        g.beginPath();
        g.moveTo(a.x + sign * a.k * 0.58, a.y);
        g.lineTo(b.x + sign * b.k * 0.58, b.y);
        g.strokeStyle = shot.owner ? "#ff882d" : "#24ffed";
        g.globalAlpha = 0.32;
        g.lineWidth = 7;
        g.stroke();
        g.globalAlpha = 1;
        g.lineWidth = 3.5;
        g.stroke();
        g.strokeStyle = "#fff";
        g.lineWidth = 1.5;
        g.stroke();
      }
      g.restore();
    }
    if (!this.reduced && playing)
      this.motion.trails.forEach((trail, i) => {
        if (s.players[i].hp <= 0) return;
        g.strokeStyle = i ? "#ffc789" : "#92eee2";
        g.lineWidth = 1.5;
        for (let j = 1; j < trail.length; j++) {
          const a = trail[j - 1],
            b = trail[j];
          const pa = this.project(
            a.x,
            a.y + 0.7,
            1 + (this.motion.time - a.t) * 18,
          );
          const pb = this.project(
            b.x,
            b.y + 0.7,
            1 + (this.motion.time - b.t) * 18,
          );
          if (!pa || !pb) continue;
          g.globalAlpha =
            0.24 * Math.max(0, 1 - (this.motion.time - b.t) / 0.65);
          g.beginPath();
          g.moveTo(pa.x, pa.y);
          g.lineTo(pb.x, pb.y);
          g.stroke();
        }
        g.globalAlpha = 1;
      });
    // Perspektivische Strömungslinien am Rand, freie Sicht in der Mitte.
    if (
      playing &&
      !this.reduced &&
      (s.players[local].dash > 0 || s.overdrive > 0)
    ) {
      g.save();
      g.translate(this.w * 0.5, this.h * 0.43);
      g.scale(this.w * 0.55, this.h * 0.65);
      for (let k = 0; k < 32; k++) {
        const angle = k * 2.39996,
          dist = (k * 0.38197 + t * 2.3) % 1;
        g.rotate(angle);
        g.globalAlpha = 0.48 * Math.sin(Math.PI * dist);
        g.fillStyle = k % 4 ? "#abfff6" : "#fff0b7";
        g.fillRect(0.52 + dist * 0.62, 0, 0.05 + 0.24 * dist, 0.0035);
        g.rotate(-angle);
      }
      g.restore();
    }
    // Eigener Gleiter zuletzt und stets sichtbar.
    for (const i of [1 - local, local]) {
      const p = s?.players[i],
        pos = points[i];
      if (!pos) continue;
      const size = pos.k * (this.w < this.h ? 5.65 : 4.8),
        boost = p?.dash > 0 || s?.overdrive > 0;
      g.save();
      g.translate(pos.x, pos.y);
      g.rotate(this.reduced ? 0 : p?.hp === 0 ? 0.6 : this.banks[i]);
      if (playing && p?.hp > 0) {
        const len =
          (boost ? size * 1.28 : size * 0.86) *
          (this.reduced ? 1 : 1 + Math.sin(this.clock * 24 + i) * 0.12);
        for (const side of [-1, 1]) {
          const nozzle = side * size * 0.1;
          const glow = g.createRadialGradient(
            nozzle,
            size * 0.18,
            0,
            nozzle,
            size * 0.18,
            size * 0.21,
          );
          glow.addColorStop(0, "#fffde6");
          glow.addColorStop(0.29, i ? "#ff986bcd" : "#33eaffbd");
          glow.addColorStop(1, "#57caff00");
          g.fillStyle = glow;
          g.fillRect(
            nozzle - size * 0.21,
            -size * 0.03,
            size * 0.42,
            size * 0.42,
          );
          const flame = g.createLinearGradient(
            0,
            size * 0.145,
            0,
            size * 0.145 + len,
          );
          flame.addColorStop(0, i ? "#ffd6a7" : "#d1fff5");
          flame.addColorStop(0.2, i ? "#eeb177aa" : "#86dddb88");
          flame.addColorStop(1, "#8abacb00");
          g.fillStyle = flame;
          g.beginPath();
          g.moveTo(side * size * 0.1 - size * 0.025, size * 0.145);
          g.lineTo(side * size * 0.1 + size * 0.025, size * 0.145);
          g.lineTo(side * size * 0.1, size * 0.145 + len);
          g.closePath();
          g.fill();
        }
      }
      g.drawImage(
        this.sprite[i],
        -size * 0.5,
        -size * 0.305,
        size,
        (size * 2) / 3,
      );
      if (p?.inv > 0 && p.hp > 0) {
        g.strokeStyle = i ? "#f7c797" : "#a5eee2";
        g.globalAlpha = 0.35;
        g.lineWidth = 1;
        g.beginPath();
        g.ellipse(0, 0, size * 0.47, size * 0.23, 0, 0, Math.PI * 2);
        g.stroke();
        g.globalAlpha = 1;
      }
      g.restore();
    }
    for (let i = this.effects.length - 1; i >= 0; i--) {
      const e = this.effects[i];
      e.life -= dt;
      e.x += e.vx * dt;
      e.y += e.vy * dt;
      e.z += e.vz * dt;
      const p = this.project(e.x, e.y, e.z);
      if (p) {
        g.globalAlpha = Math.max(0, e.life);
        g.fillStyle = e.color;
        g.save();
        g.translate(p.x, p.y);
        g.rotate(Math.atan2(-e.vy, e.vx));
        g.globalAlpha = Math.min(1, e.life * 2.2);
        g.fillRect(0, 0, Math.max(3, p.k * 0.3), Math.max(1.3, p.k * 0.06));
        g.restore();
        g.globalAlpha = 1;
      }
      if (e.life <= 0) this.effects.splice(i, 1);
    }
    if (this.level === 1 && !this.reduced && !this.low) {
      g.strokeStyle = "#a5d4df44";
      g.lineWidth = 1;
      g.beginPath();
      for (let i = 0; i < 28; i++) {
        const x = (i * 97 + this.clock * 80) % this.w,
          y = (i * 61 + this.clock * 380) % this.h;
        g.moveTo(x, y);
        g.lineTo(x - 4, y + 17);
      }
      g.stroke();
    }
  }
}
