// Der Host rechnet in Metern, unabhängig von Kamera und Auflösung.
const clamp = (x, l, h) => Math.max(l, Math.min(h, x));
export const V = (x = 0, y = 0, z = 0) => ({ x, y, z });
export const diff = (a, b) => V(a.x - b.x, a.y - b.y, a.z - b.z);
const dot = (a, b) => a.x * b.x + a.y * b.y + a.z * b.z;
const cross = (a, b) =>
  V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x);
export const len = (a) => Math.hypot(a.x, a.y, a.z);
const plus = (a, b, k = 1) => V(a.x + b.x * k, a.y + b.y * k, a.z + b.z * k);
const unit = (a) => plus(V(), a, 1 / (len(a) || 1));
const mix = (a, b, t) => plus(a, diff(b, a), t);
const place = (a, b) => Object.assign(a, b);
const origin = V(0, 0, -180);
export const right = (p) => unit(cross(p.f, p.up));
const turn = (a, b, t) => plus(plus(V(), a, Math.cos(t)), b, Math.sin(t));
export const missions = ["Sonnenwache", "Eisenhafen", "Kernbruch"];
const sectors = missions.map((_, level) => {
  let seed = 347 + level * 93;
  const rnd = () =>
    (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296;
  const rocks = [];
  for (let i = 0; i < 96; i++) {
    const a = V((rnd() - 0.5) * 960, (rnd() - 0.5) * 400, rnd() * 930 - 650);
    if (Math.abs(a.x) < 122 && Math.abs(a.y) < 75 && a.z < 80 && a.z > -435)
      continue;
    rocks.push({ ...a, r: 3 + rnd() * 13 });
  }
  rocks.push(
    { ...V(-34, 6, -58), r: 10 },
    { ...V(29, -8, -93), r: 13 },
    { ...V(8, 21, -153), r: 9 },
  );
  const boxes = [];
  const add = (x, y, z, w, h, d) => boxes.push({ x, y, z, w, h, d });
  for (const side of [-1, 1]) {
    add(54 * side, 0, -265, 70, 30, 182);
    add(48 * side, 2, -353, 54, 32, 102);
    add(55 * side, 0, -158, 50, 24, 60);
    add(79 * side, 14, -257, 15, 26, 53);
  }
  add(0, -23, -276, 128, 13, 146);
  add(0, 24, -305, 113, 14, 64);
  // Zweiter Kreuzer am Start.
  add(-103, 28, -21, 47, 32, 156);
  add(-95, 26, -101, 31, 21, 54);
  const cores = [
    V(0, 0, -218),
    V(-50, 24, -193),
    V(48, -39, -245),
    V(0, 0, -372),
  ].slice(0, level + 2);
  const gates = [
    V(0, 0, -63),
    V(-10, 4, -111),
    V(5, -3, -153),
    V(-15, 26, -205),
    V(0, 0, -325),
    V(32, 30, -293),
  ];
  return { rocks, boxes, cores, gates };
});
export const field = (level) => sectors[level];
function hunter(i, level) {
  const p = [
    V(-5, 0, -54),
    V(7, 3, -83),
    V(41, 15, -124),
    V(-51, -12, -110),
    V(66, 39, -78),
    V(-105, -35, -242),
  ][i];
  return {
    ...p,
    f: V(0, 0, 1),
    hp: 2 + level,
    fire: 1.6 + i * 0.85,
    spawn: 0,
    mark: i % 2,
  };
}
export function initSpace(s) {
  s.players.forEach((p, i) =>
    Object.assign(p, {
      z: i ? -4 : 0,
      f: V(0, 0, -1),
      up: V(0, 1, 0),
      vel: V(0, 0, -20),
      steer: 0,
      pitch: 0,
      roll: 0,
      speed: 20,
      shield: 0,
    }),
  );
  s.space = {
    foes: Array.from({ length: 4 + s.level }, (_, i) => hunter(i, s.level)),
    cores: field(s.level).cores.map(() => 10 + 2 * s.level),
    bolts: [],
    fx: [],
    serial: 0,
  };
  return s;
}
export function validSpace(s) {
  const b = s.space;
  const vec = (v) =>
    v && [v.x, v.y, v.z].every((x) => Number.isFinite(x) && Math.abs(x) < 2000);
  const axis = (v) => vec(v) && Math.abs(len(v) - 1) < 0.02;
  const list = (l, max, fn) =>
    Array.isArray(l) && l.length <= max && l.every(fn);
  return (
    !!b &&
    Number.isInteger(b.serial) &&
    b.serial >= 0 &&
    s.level >= 0 &&
    s.level <= 2 &&
    Number.isInteger(s.level) &&
    list(
      s.players,
      2,
      (p) =>
        vec(p) &&
        axis(p.f) &&
        axis(p.up) &&
        Math.abs(dot(p.f, p.up)) < 0.02 &&
        vec(p.vel) &&
        [p.steer, p.pitch, p.speed, p.roll].every(Number.isFinite),
    ) &&
    list(b.cores, 4, (x) => Number.isInteger(x) && x >= 0 && x <= 14) &&
    b.cores.length === s.level + 2 &&
    list(
      b.foes,
      6,
      (p) =>
        vec(p) && axis(p.f) && Number.isInteger(p.hp) && p.hp >= 0 && p.hp <= 4,
    ) &&
    b.foes.length === 4 + s.level &&
    list(
      b.bolts,
      36,
      (q) =>
        vec(q) &&
        vec(q.v) &&
        Number.isFinite(q.life) &&
        [0, 1, 2].includes(q.team),
    ) &&
    list(
      b.fx,
      16,
      (q) =>
        vec(q) &&
        Number.isFinite(q.t) &&
        Number.isInteger(q.id) &&
        ["spark", "kill", "core", "impact", "gate"].includes(q.kind),
    )
  );
}
export function obstruction(p, level, r = 1.2) {
  for (const a of field(level).rocks) {
    const d = diff(p, a),
      depth = a.r + r - len(d);
    if (depth > 0) return { n: len(d) ? unit(d) : V(0, 1, 0), depth };
  }
  for (const b of field(level).boxes) {
    const d = diff(p, b),
      g = [
        b.w / 2 + r - Math.abs(d.x),
        b.h / 2 + r - Math.abs(d.y),
        b.d / 2 + r - Math.abs(d.z),
      ];
    const depth = Math.min(...g);
    if (depth <= 0) continue;
    const k = ["x", "y", "z"][g.indexOf(depth)],
      n = V();
    n[k] = Math.sign(d[k]) || 1;
    return { n, depth };
  }
  return null;
}
function orient(p, f) {
  p.f = unit(f);
  const r = cross(p.f, p.up);
  p.up = unit(
    cross(
      len(r) > 0.001
        ? r
        : cross(p.f, Math.abs(p.f.y) < 0.95 ? V(0, 1, 0) : V(1, 0, 0)),
      p.f,
    ),
  );
}
export function fly(p, input, dt) {
  const ease = 1 - Math.exp(-dt * 8);
  p.steer += ((input.axis || 0) - p.steer) * ease;
  p.pitch += ((input.vertical || 0) - p.pitch) * ease;
  p.roll += ((input.roll || 0) - p.roll) * ease;
  const r = right(p);
  p.f = turn(p.f, r, p.steer * dt * 1.74);
  orient(p, turn(p.f, p.up, p.pitch * dt * 1.65));
  p.up = turn(p.up, right(p), p.roll * dt * 3.9);
  const goal =
    p.dash > 0 ? 91 : input.brake ? 5 : p.role === "navigator" ? 32 : 29;
  p.speed += (goal - p.speed) * (1 - Math.exp(-dt * (p.dash > 0 ? 9 : 3)));
  p.vel = mix(p.vel, plus(V(), p.f, p.speed), 1 - Math.exp(-dt * 5));
  place(p, plus(p, p.vel, dt));
}
// Nur bei frontalem Einschlag die Flugrichtung spiegeln.
function bounce(p, n, depth) {
  place(p, plus(p, n, depth + 0.05));
  const impact = dot(p.f, n);
  if (impact < 0) orient(p, plus(p.f, n, -2 * impact));
  p.vel = plus(V(), p.f, 10);
  p.speed = 10;
}
export function target(s, p) {
  const a = s.space,
    items = [];
  field(s.level).cores.forEach((c, i) => {
    if (a.cores[i]) items.push({ pos: c, index: i, core: true });
  });
  a.foes.forEach((c, i) => {
    if (c.hp) items.push({ pos: c, index: i, core: false });
  });
  let best,
    metric = Infinity;
  for (const o of items) {
    const d = diff(o.pos, p),
      dist = len(d),
      ahead = dot(p.f, unit(d));
    const penalty = dist * (o.core ? 0.75 : 1) + 100 * (1 - ahead);
    if (
      ahead >
        Math.cos((o.core ? 0.17 : 0.21) + Math.min(0.4, 2 / (dist || 1))) &&
      dist < 165 &&
      penalty < metric
    ) {
      best = o;
      metric = penalty;
    }
  }
  return best;
}
function sweep(b, d, c, r) {
  const rel = diff(c, b);
  return (
    len(diff(rel, plus(V(), d, clamp(dot(rel, d) / (dot(d, d) || 1), 0, 1)))) <
    r
  );
}
function emit(s, pos, kind) {
  const a = s.space;
  a.fx.push({ ...V(pos.x, pos.y, pos.z), kind, t: s.t, id: ++a.serial });
  if (a.fx.length > 16) a.fx.shift();
}
function reward(s, n, msg) {
  s.combo++;
  s.bestCombo = Math.max(s.bestCombo, s.combo);
  s.score += n;
  s.notice = msg + " +" + n;
  s.feedbackSerial++;
}
function destroy(s, i) {
  const f = s.space.foes[i];
  f.hp = 0;
  f.spawn = s.t + 4;
  s.kills++;
  reward(s, 250, "JÄGER");
  emit(s, f, "kill");
}
function shoot(s, p, dir, team) {
  const a = s.space;
  if (a.bolts.length >= 36) return;
  const v = plus(V(), dir, team === 2 ? 65 : 168);
  a.bolts.push({ ...plus(p, dir, 2), v, team, life: team === 2 ? 2.3 : 1.1 });
  if (team !== 2) s.shotSerial++;
}
function enemies(s, dt) {
  s.space.foes.forEach((e, i) => {
    if (!e.hp) {
      if (s.t < e.spawn) return;
      const lead = s.players[i % 2],
        start = plus(plus(lead, lead.f, 85), right(lead), i % 2 ? 24 : -24);
      if (obstruction(start, s.level, 3)) return;
      Object.assign(e, hunter(i, s.level), start, {
        f: unit(diff(lead, start)),
      });
      return;
    }
    const a = s.players[0],
      b = s.players[1];
    if (
      !s.players[e.mark].hp ||
      len(diff(e, s.players[1 - e.mark])) + 48 < len(diff(e, s.players[e.mark]))
    )
      e.mark = 1 - e.mark;
    const p = s.players[e.mark].hp ? s.players[e.mark] : s.players[1 - e.mark];
    const d = diff(p, e),
      dist = len(d);
    const chase = plus(p, p.vel, Math.min(0.85, dist / 86));
    const flank = plus(
      chase,
      right(p),
      Math.sin(i * 4 + s.t * 1.3) * (i < 2 && s.t < 2 ? 2 : 11),
    );
    flank.y += Math.cos(s.t * 1.85 + i) * 5;
    let goal = unit(diff(flank, e));
    if (dist < 18) goal = unit(plus(e.f, right(p), i % 2 ? 1 : -1));
    const avoid = obstruction(plus(e, e.f, 12), s.level, 3);
    if (avoid) goal = unit(plus(goal, avoid.n, 2.4));
    e.f = unit(mix(e.f, goal, Math.min(0.3, dt * 2.9)));
    place(e, plus(e, e.f, dt * (dist > 145 ? 47 : 19 + i * 1.3)));
    if (obstruction(e, s.level, 0.8) || dist > 460) {
      e.hp = 0;
      e.spawn = s.t + 1;
      return;
    }
    e.fire -= dt;
    if (e.fire <= 0 && dist < 123 && dot(e.f, unit(d)) > 0.78) {
      shoot(s, e, unit(diff(flank, e)), 2);
      e.fire = 3.6 + i * 0.33 - s.level * 0.35;
    }
  });
}
export function stepSpace(s, inputs, dt, api) {
  const a = s.space,
    world = field(s.level);
  s.t = Math.min(api.duration(s), s.t + dt);
  s.overdrive = Math.max(0, s.overdrive - dt);
  a.fx = a.fx.filter((e) => s.t - e.t < 1.35);
  function damage(i) {
    const p = s.players[i];
    if (api.hit(s, i)) {
      emit(s, p, "impact");
      p.shield = s.t + 12;
      s.notice = p.hp ? "SCHILD GETROFFEN" : "RETTUNG NÖTIG";
      s.feedbackSerial++;
    }
  }
  for (let i = 0; i < 2; i++) {
    const p = s.players[i],
      q = s.players[1 - i],
      v = inputs[i] || {};
    for (const k of ["cooldown", "inv", "dash", "shotCooldown"])
      p[k] = Math.max(0, p[k] - dt);
    if (!p.hp) continue;
    if (s.t > p.shield && p.hp < 3) {
      p.hp++;
      p.shield = s.t + 12;
    }
    if (v.wingman || (v.rescue && !q.hp)) {
      const dest = !q.hp ? q : plus(plus(q, q.f, -4), right(q), 7);
      const d = diff(dest, p);
      const avoid = obstruction(plus(p, p.f, 8), s.level);
      orient(
        p,
        mix(
          p.f,
          avoid ? avoid.n : len(d) < 7 ? q.f : unit(d),
          Math.min(0.24, dt * 5),
        ),
      );
      if (len(d) > 55) p.speed += dt * 60;
      fly(p, { brake: !q.hp && len(d) < 22 }, dt);
    } else fly(p, v, dt);
    const wall = obstruction(p, s.level);
    if (wall) {
      bounce(p, wall.n, wall.depth);
      damage(i);
    }
    const back = diff(origin, p);
    if (len(back) > 555) bounce(p, unit(back), len(back) - 555);
    world.gates.forEach((g, j) => {
      if (!s.collected.includes(j) && len(diff(p, g)) < 5) {
        s.collected.push(j);
        p.rings++;
        reward(s, 160, "ENERGIE");
        api.charge(s, 22);
        emit(s, g, "gate");
      }
    });
    const lock = target(s, p);
    if (!p.shotCooldown && (lock || v.fire)) {
      let aim = p.f;
      if (lock) {
        const d = diff(lock.pos, p);
        aim = unit(lock.core ? d : plus(d, lock.pos.f, len(d) * 0.115));
      }
      shoot(s, p, aim, i);
      p.shotCooldown = s.overdrive ? 0.085 : 0.155;
    }
    a.foes.forEach((e, j) => {
      if (e.hp && len(diff(e, p)) < 3) {
        if (!p.dash) damage(i);
        destroy(s, j);
      }
    });
  }
  enemies(s, dt);
  a.bolts = a.bolts.filter((b) => {
    b.life -= dt;
    if (b.life < 0) return false;
    const d = plus(V(), b.v, dt);
    if (b.team === 2) {
      for (let i = 0; i < 2; i++)
        if (s.players[i].hp && sweep(b, d, s.players[i], 1.85)) {
          damage(i);
          return false;
        }
    } else {
      for (const [j, e] of a.foes.entries())
        if (e.hp && sweep(b, d, e, 2.7)) {
          if (--e.hp === 0) {
            destroy(s, j);
            api.charge(s, 9);
          } else emit(s, e, "spark");
          return false;
        }
      for (const [j, c] of world.cores.entries())
        if (a.cores[j] && sweep(b, d, c, 6)) {
          if (--a.cores[j] === 0) {
            reward(s, 1500, "REAKTOR");
            emit(s, c, "core");
            api.charge(s, 35);
          } else emit(s, c, "spark");
          return false;
        }
    }
    place(b, plus(b, d));
    return !obstruction(b, s.level, 0);
  });
  for (const [i, p] of s.players.entries()) {
    if (p.hp) continue;
    const q = s.players[1 - i];
    p.down -= dt;
    if (!q.hp || p.down <= 0) {
      s.phase = "failed";
      return;
    }
    if (
      len(diff(p, q)) < 22 &&
      (inputs[1 - i]?.rescue || inputs[1 - i]?.wingman)
    )
      p.rescue += dt;
    else p.rescue = Math.max(0, p.rescue - dt * 0.5);
    if (p.rescue >= api.roles[q.role].rescue) {
      p.hp = 2;
      p.inv = 5;
      p.down = 0;
      p.rescue = 0;
      p.shield = s.t + 10;
      s.rescues++;
      api.charge(s, 25);
      s.notice = "RETTUNG ERFOLGREICH";
    }
  }
  if (
    s.players.every((p) => p.hp) &&
    (s.t >= api.duration(s) || a.cores.every((x) => !x))
  ) {
    s.phase = s.level === 2 ? "victory" : "result";
    s.medal = a.cores.every((x) => !x) ? 3 : a.cores.some((x) => !x) ? 2 : 1;
  }
}
