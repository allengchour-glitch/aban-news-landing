import test from "node:test";
import assert from "node:assert/strict";
import { aktion, dinge, karte, neu, person, start, tick, weg, welten } from "../../js/versteck/runde.mjs";

function gruppe(zahl = 2) {
  const s = neu();
  for (let i = 0; i < zahl; i++) s.spieler.push(person(String(i), "Figur " + i));
  return s;
}

for (const [n, [name]] of welten.entries()) {
  test(name + " · freie Startpunkte und Wege für zwölf Figuren", () => {
    const s = gruppe(12),
      f = karte(n);
    start(s, n, 3);
    const p = s.spieler[1];
    for (const q of s.spieler) {
      assert.ok(f.frei(q.x, q.z));
      assert.ok(dinge[q.form]);
      if (q !== p) assert.notDeepEqual(weg(f, p, q), [p.x, p.z]);
    }
    for (const t of f.teile) assert.ok(t.typ < 0 || dinge[t.typ]);
    const formen = new Set();
    for (let i = 0; i < 4; i++) {
      aktion(s, p, "wechsel", f);
      formen.add(p.form);
      assert.ok(f.teile.some((t) => t.typ === p.form));
      tick(s, f, new Map(), 2.1);
    }
    assert.equal(formen.size, 4);
    assert.equal(s.phase, "verstecken");
  });
}
test("Startschutz, Tarnung, Treffer und Rollenwechsel", () => {
  const s = gruppe(),
    f = karte(0),
    [j, p] = s.spieler;
  start(s, 0, 3);
  p.x = 1;
  p.z = 0;
  tick(s, f, new Map([[j.id, [1, 0]]]), 0.1);
  assert.equal(j.x, 0);
  aktion(s, j, "fang", f);
  assert.equal(p.aus, false);
  tick(s, f, new Map(), 15);
  assert.equal(s.phase, "jagd");
  aktion(s, p, "geist", f);
  aktion(s, j, "scan", f);
  assert.equal(j.scan, 3);
  aktion(s, j, "fang", f);
  assert.equal(p.aus, false);
  tick(s, f, new Map(), 3.1);
  aktion(s, j, "fang", f);
  tick(s, f, new Map(), 0.01);
  assert.equal(s.phase, "ende");
  assert.equal(j.punkte, 2);
  start(s, 1, 3, true);
  assert.equal(s.sucher, p.id);
  assert.equal(j.punkte, 2);
});
test("Geheimgang mit Wartezeit und Punkte für Überlebende", () => {
  const s = gruppe(),
    f = karte(2),
    p = s.spieler[1];
  start(s, 2, 1);
  p.x = -7;
  p.z = 0;
  aktion(s, p, "tunnel", f);
  aktion(s, p, "tunnel", f);
  assert.equal(p.x, 7);
  tick(s, f, new Map(), 15);
  tick(s, f, new Map(), 110);
  assert.equal(s.phase, "ende");
  assert.equal(p.punkte, 3);
});

test("Große Insel und zweiter Geheimgang", () => {
  const f = karte(3),
    s = gruppe(),
    p = s.spieler[1];
  assert.ok(f.frei(10, 0));
  assert.ok(!f.frei(11, 0));
  start(s, 3, 1);
  p.x = 0;
  p.z = 9;
  aktion(s, p, "tunnel", f);
  assert.equal(p.z, -9);
});
