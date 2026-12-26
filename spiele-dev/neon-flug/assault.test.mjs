import test from "node:test";
import assert from "node:assert/strict";
import {
  createState,
  eventsFor,
  start,
  step,
  dash,
  snapshot,
  validSnapshot,
} from "../../js/neon-flug/core.mjs";

function launch(level = 0) {
  const s = createState(level, [], { mode: "assault" });
  start(s);
  return s;
}
test("Beide Piloten feuern automatisch und der Gast sieht beide Abschüsse", () => {
  for (const hz of [30, 60, 120]) {
    const s = launch();
    for (let i = 0; i < 2.3 * hz; i++) step(s, [{}, {}], 1 / hz);
    assert.equal(s.kills, 2);
    assert.equal(s.score, 500);
    assert(validSnapshot(JSON.parse(JSON.stringify(snapshot(s)))));
  }
});
test("Laser trifft nur die besetzte Spur und Dash schützt", () => {
  for (const boost of [true, false]) {
    const s = launch();
    s.t = 7.29;
    s.players[1].x = 0;
    if (boost) dash(s, 0);
    step(s, [{}, {}], 0.02);
    assert.deepEqual(
      s.players.map((p) => p.hp),
      [boost ? 3 : 2, 3],
    );
  }
});
test("Rammen zerstört einen Kreuzer genau einmal", () => {
  const s = launch();
  const boss = eventsFor(s).find((e) => e.boss);
  s.t = boss.t - 0.01;
  for (const i of [0, 1]) {
    s.players[i].x = 0;
    dash(s, i);
  }
  step(s, [{}, {}], 0.02);
  assert.equal(s.kills, 1);
  assert.equal(s.score, 1500);
  assert.deepEqual(s.destroyed, [boss.id]);
});
test("Drei vollständige Angriffsflug-Routen passen ins Netzwerkprotokoll", () => {
  for (let level = 0; level < 3; level++) {
    const s = launch(level),
      route = eventsFor(s);
    const ids = route.map((e) => e.id);
    assert.equal(new Set(ids).size, ids.length);
    assert(route.some((e) => e.boss));
    assert(validSnapshot({ ...snapshot(s), events: ids }));
    assert(!validSnapshot({ ...snapshot(s), events: [128] }));
  }
});
test("Reaktoranflug ist frei und wird in allen drei Sektoren genau einmal gewertet", () => {
  for (let level = 0; level < 3; level++) {
    const s = launch(level);
    const core = eventsFor(s).find((e) => e.core);
    s.t = core.t - 4;
    for (const pilot of s.players) pilot.x = 0;
    for (let i = 0; i < 360; i++) step(s, [{}, {}], 1 / 60);
    assert.equal(s.droneHits[core.id], core.hp);
    assert.equal(
      s.feedback.filter((e) => e.kind === "destroy" && e.points === 1500)
        .length,
      1,
    );
    assert.equal(s.kills, 1);
    assert.equal(s.phase, level === 2 ? "victory" : "result");
    assert(validSnapshot(snapshot(s)));
  }
});
