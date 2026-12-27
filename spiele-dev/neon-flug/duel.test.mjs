import test from "node:test";
import assert from "node:assert/strict";
import {
  createState,
  start,
  step,
  validSnapshot,
  dash,
  snapshot,
} from "../../js/neon-flug/core.mjs";
import { V } from "../../js/neon-flug/space.mjs";

function match() {
  const s = createState(
    2,
    [{ role: "pulse", mod: "coil" }, { role: "medic" }],
    { mode: "duel" },
  );
  start(s);
  return s;
}
test("Gleiche Schiffe, kein Koop-Bonus und getrennte Spielstände", () => {
  const s = match();
  assert.equal(s.level, 0);
  assert.equal(s.players[0].role, s.players[1].role);
  assert.equal(s.players[0].mod, s.players[1].mod);
  assert.equal(s.space.foes.length, 0);
  dash(s, 0);
  dash(s, 1);
  assert.equal(s.resonance, 0);
  const copy = snapshot(s);
  assert.ok(validSnapshot(copy));
  copy.duel.points[0] = 4;
  assert.ok(!validSnapshot(copy));
  assert.equal(s.duel.points[0], 0);
});
test("Impuls durchbricht zwei Schildstufen und überträgt Schwung", () => {
  const s = match(),
    p = s.players[1];
  p.inv = 0;
  s.space.bolts.push({
    ...V(p.x, p.y, p.z + 2),
    v: V(0, 0, -236),
    team: 0,
    pulse: true,
    life: 1,
  });
  step(s, [{}, {}], 1 / 60);
  assert.equal(p.hp, 1);
  assert.ok(p.vel.z < 0);
  assert.equal(s.players[0].hp, 3);
});
test("Impuls hat eine eigene Abklingzeit und Dash schützt", () => {
  const s = match(),
    p = s.players[0];
  p.inv = 0;
  dash(s, 0);
  s.space.bolts.push({
    ...V(p.x, p.y, p.z - 2),
    v: V(0, 0, 236),
    team: 1,
    pulse: true,
    life: 1,
  });
  for (let i = 0; i < 8; i++) step(s, [{ fire: true }, {}], 1 / 60);
  assert.equal(p.hp, 3);
  assert.equal(s.shotSerial, 1);
  assert.ok(p.pulse > 4);
});
test("Duell endet mit drei Punkten und lässt sich neu starten", () => {
  const s = match();
  for (let i = 0; i < 5401 && s.phase === "playing"; i++) {
    step(s, [{}, { rescue: true }], 1 / 60);
    if (i % 20 === 0) assert.ok(validSnapshot(JSON.parse(JSON.stringify(s))));
  }
  assert.equal(s.phase, "result");
  assert.deepEqual(s.duel.points, [0, 3]);
  assert.deepEqual(match().duel.points, [0, 0]);
});
test("Auch bei Gleichstand endet das Duell nach 90 Sekunden", () => {
  const s = match();
  s.t = 89.99;
  s.duel.restart = 1;
  step(s, [{}, {}], 1 / 60);
  assert.equal(s.phase, "result");
  assert.equal(s.t, 90);
  assert.deepEqual(s.duel.points, [0, 0]);
});
