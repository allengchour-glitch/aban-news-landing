// Suite 5: Determinismus – gleicher Seed = gleiche Strecke, und das
// Lauf-Ergebnis hängt nicht davon ab, in welchen dt-Häppchen die
// Simulation gefüttert wird (Grundlage für faire Geist-Replays).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Lauf } from '../../js/aether-run/kern.mjs';
import { botEingaben } from './bot.mjs';

function referenzLauf(seed, stufe, zielDistanz) {
  const lauf = new Lauf({ seed, stufe });
  let schritte = 0;
  while (lauf.status === 'laeuft' && lauf.distanz < zielDistanz && schritte < 120 * 300) {
    botEingaben(lauf);
    lauf.schritt(1 / 120);
    schritte++;
  }
  return lauf;
}

test('Replay mit Eingabe-Log: 30-Hz- und 120-Hz-Fütterung = gleiches Ergebnis', () => {
  const ref = referenzLauf(21, 'runner', 1500);
  assert.ok(ref.eingabeLog.length > 5, 'Bot muss Eingaben gemacht haben');
  assert.ok(ref.distanz > 800, 'Referenz-Lauf zu kurz: ' + ref.distanz);

  for (const dt of [1 / 30, 1 / 60, 1 / 120, 0.017]) {
    const lauf = new Lauf({ seed: 21, stufe: 'runner' });
    for (const e of ref.eingabeLog) lauf.eingabe(e.aktion, e.schritt);
    let schritte = 0;
    while (lauf.status === 'laeuft' && lauf.schrittZaehler < ref.schrittZaehler && schritte < 20000) {
      // Grobe Häppchen unterwegs, exakte Einzelschritte auf den letzten Metern.
      const rest = ref.schrittZaehler - lauf.schrittZaehler;
      lauf.schritt(rest >= 8 ? dt : 1 / 120);
      schritte++;
    }
    assert.equal(lauf.schrittZaehler, ref.schrittZaehler, 'dt=' + dt);
    assert.equal(lauf.status, ref.status, 'dt=' + dt);
    assert.ok(Math.abs(lauf.distanz - ref.distanz) < 1e-9, 'dt=' + dt + ' Distanz');
    assert.ok(Math.abs(lauf.punkte - ref.punkte) < 1e-9, 'dt=' + dt + ' Punkte');
    assert.equal(lauf.ringe, ref.ringe, 'dt=' + dt);
    assert.equal(lauf.nahZahl, ref.nahZahl, 'dt=' + dt);
  }
});

test('Zwei Läufe mit gleichem Seed und gleichen Eingaben sind identisch', () => {
  const a = referenzLauf(8, 'sturm', 900);
  const b = new Lauf({ seed: 8, stufe: 'sturm' });
  for (const e of a.eingabeLog) b.eingabe(e.aktion, e.schritt);
  while (b.status === 'laeuft' && b.schrittZaehler < a.schrittZaehler) b.schritt(1 / 120);
  assert.equal(b.distanz, a.distanz);
  assert.equal(b.punkte, a.punkte);
  assert.equal(b.status, a.status);
});

test('Geist-Proben werden regelmässig und monoton aufgezeichnet', () => {
  const lauf = referenzLauf(4, 'runner', 700);
  const proben = lauf.geistProben;
  assert.ok(proben.length >= 8, 'zu wenige Proben: ' + proben.length);
  for (let i = 1; i < proben.length; i++) {
    assert.ok(proben[i][0] > proben[i - 1][0], 'Zeiten steigen');
    assert.ok(Math.abs(proben[i][0] - proben[i - 1][0]) <= 0.26, 'Abstand ~0,25 s');
  }
  for (const p of proben) {
    assert.ok(p[1] >= -1.01 && p[1] <= 1.01, 'Spur im Bereich');
    assert.ok(p[2] >= 0, 'Höhe nie negativ');
    assert.ok([0, 1, 2, 3].includes(p[3]), 'Haltungs-Code gültig');
  }
});
