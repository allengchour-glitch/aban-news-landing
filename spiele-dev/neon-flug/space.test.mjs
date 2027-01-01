import test from "node:test";
import assert from "node:assert/strict";
import {
  createState,
  dash,
  step,
  validSnapshot,
} from "../../js/neon-flug/core.mjs";
import { V, fly, field, obstruction, len } from "../../js/neon-flug/space.mjs";
function start(level = 0) {
  const s = createState(level, [], { mode: "orbit" });
  s.phase = "playing";
  return s;
}
test("Rollen, Sturzflug, Schub und Bremse", () => {
  const s = start(),
    [p, q] = s.players;
  dash(s, 0);
  for (let i = 0; i < 28; i++) {
    fly(p, { roll: 1 }, 1 / 60);
    fly(q, { vertical: -1, brake: true }, 1 / 60);
  }
  assert.ok(p.speed > 75 && q.speed < 10 && q.f.y < -0.5 && p.up.x > 0.9);
  for (let i = 0; i < 1200; i++)
    fly(p, { axis: 1, vertical: 1, roll: 1 }, 1 / 60);
  assert.ok(Math.abs(len(p.f) - 1) < 1e-6 && Math.abs(len(p.up) - 1) < 1e-6);
});
test("Asteroid und Kreuzer lenken den Jäger ab und beschädigen den Schild", () => {
  for (const block of [field(0).rocks.at(-1), field(0).boxes[0]]) {
    const s = start(),
      p = s.players[0];
    Object.assign(
      p,
      V(block.x, block.y, block.z + (block.r || block.d / 2) + 1),
      { inv: 0 },
    );
    step(s, [{}, {}], 1 / 60);
    assert.equal(p.hp, 2);
    assert.ok(p.f.z > 0);
  }
});
test("Treffer und Rettung in Reichweite", () => {
  const s = start(),
    [p, q] = s.players;
  p.inv = 0;
  p.hp = 1;
  p.shield = 12;
  s.space.bolts.push({
    ...V(p.x, p.y, p.z - 2),
    v: V(0, 0, 65),
    team: 2,
    life: 1,
  });
  step(s, [{}, {}], 1 / 60);
  assert.equal(p.hp, 0);
  for (let i = 0; i < 150 && !p.hp; i++)
    step(s, [{}, { rescue: true }], 1 / 60);
  assert.equal(s.rescues, 1);
  assert.equal(p.hp, 2);
});
test("Beschädigte Koordinaten und fehlerhafte Ausrichtung werden abgelehnt", () => {
  const s = start();
  assert.ok(validSnapshot(s));
  s.players[1].up = s.players[1].f;
  assert.ok(!validSnapshot(s));
  s.players[1].up = V(0, 1, 0);
  s.space.foes[0].z = Infinity;
  assert.ok(!validSnapshot(s));
});
for (let l = 0; l < 3; l++)
  test("Freie Reaktoren und gültige Netzwerkdaten in Sektor " + (l + 1), () => {
    const s = start(l);
    for (const c of field(l).cores) assert.equal(obstruction(c, l, 5), null);
    for (let i = 0; i < 6150 && s.phase === "playing"; i++) {
      step(s, [{}, { wingman: true }], 1 / 60);
      if (i % 3 === 0) assert.ok(validSnapshot(JSON.parse(JSON.stringify(s))));
    }
    assert.equal(s.phase, l === 2 ? "victory" : "result");
    assert.ok(s.kills > 0 && s.space.cores[0] === 0);
  });
