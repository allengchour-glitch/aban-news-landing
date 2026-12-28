import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const source = readFileSync(new URL("../../assets/menschheit/v16/welt.js", import.meta.url), "utf8");
const plan = JSON.parse(source.match(/const inselPlan=(\[.*?\]);/)[1]);
const names = JSON.parse(source.match(/const ortsnamen=(\[.*?\]);/)[1]);

test("Jedes neue Dorf erreicht ab der Gründung das erste Dorf", () => {
  assert.equal(plan.length, 16);
  assert.equal(new Set(names).size, plan.length);
  const connected = new Set();
  function street([a,b], [x,z]) {
    const steps = Math.max(Math.abs(a-x), Math.abs(b-z)) / 36;
    assert.ok(Number.isInteger(steps) && steps > 0);
    for (let i=0; i<=steps; i++) connected.add([a+(x-a)*i/steps,b+(z-b)*i/steps].join());
  }
  for (const [x,z,path] of plan) {
    if (connected.size) assert.ok(connected.has(path[0].join()), "Fehlender Anschluss bei "+path[0]);
    assert.deepEqual(path.at(-1), [x,z]);
    for (let i=1; i<path.length; i++) street(path[i-1],path[i]);
    street([x-36,z],[x+36,z]);
    for (const dx of [-36,0,36]) assert.ok(connected.has([x+dx,z].join()));
  }
});
