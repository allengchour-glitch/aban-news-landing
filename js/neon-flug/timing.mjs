import { clamp, movePilot } from "./core.mjs?v=804ee8b3473c";

// Begrenzte Nachholung statt Zeitverlust bei Frames unter 20 FPS.
export function frameTime(elapsed) {
  if (!Number.isFinite(elapsed) || elapsed < 0)
    return { seconds: 0, stalled: true };
  return elapsed > 1
    ? { seconds: 0, stalled: true }
    : { seconds: elapsed, stalled: false };
}

// Darstellung läuft zwischen Snapshots weiter, ohne bei Paket-Jitter rückwärts zu springen.
export class PresentationClock {
  constructor() {
    this.reset();
  }
  reset() {
    this.key = "";
    this.time = 0;
    this.now = 0;
  }
  sample(state, receivedAt, now) {
    const key = (state.runId || "") + ":" + state.level + ":" + state.phase,
      age = clamp((now - receivedAt) / 1000, 0, 0.2),
      target = state.t + age;
    if (this.key !== key) {
      this.key = key;
      this.time = state.t;
      this.now = now;
    }
    const dt = clamp((now - this.now) / 1000, 0, 0.25);
    this.now = now;
    const proposed = this.time + dt,
      correction = clamp((target - proposed) * dt * 6, -dt * 0.3, dt * 0.3);
    this.time = Math.max(this.time, Math.min(target, proposed + correction));
    return this.time;
  }
}

export function predictPilot(p, input, age) {
  if (p.hp <= 0) return p;
  const predicted = { ...p };
  movePilot(predicted, input, clamp(Number.isFinite(age) ? age : 0, 0, 0.15));
  return predicted;
}

// Auf schwächeren Geräten nur die Renderauflösung anpassen, nicht die Spielregeln.
export class AdaptiveScale {
  constructor() {
    this.reset();
  }
  reset() {
    this.scale = 1;
    this.slow = 0;
    this.fast = 0;
    this.settle = 0;
  }
  sample(dt) {
    if (!Number.isFinite(dt) || dt <= 0 || dt > 1) return null;
    this.settle += dt;
    if (this.settle < 1) return null;
    this.slow =
      dt > 1 / 38
        ? this.slow + Math.min(dt, 0.12)
        : Math.max(0, this.slow - dt * 0.55);
    this.fast = dt < 1 / 55 ? this.fast + dt : 0;
    if (this.slow >= 0.8 && this.scale > 0.6) {
      this.scale = Math.max(0.6, this.scale - 0.15);
      this.slow = 0;
      this.fast = 0;
      this.settle = 0;
      return this.scale;
    }
    if (this.fast >= 12 && this.scale < 1) {
      this.scale = Math.min(1, this.scale + 0.1);
      this.fast = 0;
      this.slow = 0;
      this.settle = 0;
      return this.scale;
    }
    return null;
  }
}

export class SnapshotGate {
  constructor() {
    this.reset();
  }
  reset() {
    this.last = -1;
  }
  accept(seq) {
    if (seq === undefined) return this.last < 0;
    if (!Number.isSafeInteger(seq) || seq <= this.last) return false;
    this.last = seq;
    return true;
  }
}

// Nur für die Gastansicht. Bei Paketverlust nach höchstens 70 ms anhalten.
// Die Simulation und alle Treffer bleiben beim Host.
export function orbitFrame(state, local, pilot, time) {
  const dt = clamp(time - state.t, 0, 0.07);
  if (state.duel?.restart > 0) return { ...state, t: time };
  const advance = (p, v, t) => ({
    ...p,
    x: p.x + v.x * t,
    y: p.y + v.y * t,
    z: p.z + v.z * t,
  });
  const players = state.players.map((p, i) =>
    i === local ? pilot : p.hp ? advance(p, p.vel, dt) : p,
  );
  const space = state.space;
  return {
    ...state,
    t: time,
    players,
    space: {
      ...space,
      bolts: space.bolts.map((b) => advance(b, b.v, Math.min(dt, b.life))),
      foes: space.foes.map((e, i) =>
        e.hp ? advance(e, e.f, dt * (19 + i * 1.3)) : e,
      ),
    },
  };
}

// Exakte Dämpfung für ein zwischen zwei Bildern gleichmäßig bewegtes Kameraziel.
// So bleibt der Abstand bei einem Wechsel zwischen 30, 60 und 120 Hz konstant.
export function followCamera(position, previous, next, dt) {
  if (!(dt > 0)) return;
  const k = 14 * dt,
    decay = Math.exp(-k),
    lag = -Math.expm1(-k) / k;
  for (const axis of ["x", "y", "z"]) {
    position[axis] =
      next[axis] +
      (position[axis] - previous[axis]) * decay -
      (next[axis] - previous[axis]) * lag;
  }
}
