// Suite 4: Punkte, Resonanz, Overdrive, Dash, zweites Leben (Gleiter).
// Ein einfacher Bot spielt den echten Lauf: Er folgt der sicheren Spur des
// Generators und springt/rutscht rechtzeitig – so werden die Regeln im
// Zusammenspiel geprüft, nicht nur einzeln.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Lauf, REGELN, DASH_KOSTEN } from '../../js/aether-run/kern.mjs';
import { fahre } from './bot.mjs';

test('Bot-Lauf: Punkte-Buchhaltung geht exakt auf', () => {
  const lauf = new Lauf({ seed: 7, stufe: 'runner' });
  const ev = fahre(lauf, 1200);
  assert.ok(lauf.distanz > 600, 'Bot sollte weit kommen, war: ' + lauf.distanz);
  const ringEv = ev.filter(e => e.art === 'ring');
  const nahEv = ev.filter(e => e.art === 'nah');
  assert.equal(ringEv.length, lauf.ringe);
  assert.equal(nahEv.length, lauf.nahZahl);
  const bonus = ev.reduce((s, e) => s + (e.punkte || 0), 0);
  assert.ok(Math.abs(lauf.punkte - lauf.punkteDistanz - bonus) < 0.6,
    `punkte=${lauf.punkte} distanz=${lauf.punkteDistanz} bonus=${bonus}`);
  for (const e of ringEv) assert.ok(e.punkte === REGELN.ringPunkte || e.punkte === REGELN.ringPunkte * 2);
});

test('Distanz-Punkte wachsen mit dem Tempo (Rampe spürbar)', () => {
  const lauf = new Lauf({ seed: 3, stufe: 'runner' });
  fahre(lauf, 100);
  const p1 = lauf.punkteDistanz;
  const lauf2 = new Lauf({ seed: 3, stufe: 'runner' });
  fahre(lauf2, 1100);
  const spaet = lauf2.punkteDistanz;
  assert.ok(p1 > 0 && spaet > p1 * 5, 'spätere Meter sind mehr wert');
});

test('Overdrive wird im Bot-Spiel erreicht und verdoppelt Ring-Punkte', () => {
  // Der Ring, der den Overdrive AUSLÖST, zählt noch normal (der Overdrive
  // beginnt mit ihm) – alle Ringe danach müssen doppelt zählen.
  let doppelt = null;
  for (let seed = 1; seed <= 40 && !doppelt; seed++) {
    const lauf = new Lauf({ seed, stufe: 'gleiter' });
    const ev = fahre(lauf, 2500);
    const an = ev.findIndex(e => e.art === 'overdrive-an');
    if (an < 0) continue;
    const aus = ev.findIndex((e, i) => i > an && e.art === 'overdrive-aus');
    assert.ok(aus > an, 'Overdrive endet auch wieder');
    // ev[an + 1] ist das auslösende Ereignis selbst – überspringen.
    const ring = ev.find((e, i) => i > an + 1 && i < aus && e.art === 'ring');
    if (ring) doppelt = ring;
  }
  assert.ok(doppelt, 'kein Ring während eines Overdrives in 40 Seeds gefunden');
  assert.equal(doppelt.punkte, REGELN.ringPunkte * 2);
});

test('Dash kostet Resonanz und ist ohne Guthaben unmöglich', () => {
  const lauf = new Lauf({ seed: 1, stufe: 'runner' });
  lauf.resonanz = DASH_KOSTEN - 1;
  lauf.eingabe('dash');
  assert.equal(lauf.dashT, 0);
  assert.equal(lauf.resonanz, DASH_KOSTEN - 1);
  lauf.resonanz = 5;
  lauf.eingabe('dash');
  assert.ok(lauf.dashT > 0);
  assert.equal(lauf.resonanz, 5 - DASH_KOSTEN);
  assert.ok(lauf.tempoEff > lauf.tempo, 'Dash gibt echten Schub');
});

test('Gleiter: Erster Sturz kostet ein Leben, Lauf geht an der Stufen-Grenze weiter', () => {
  const lauf = new Lauf({ seed: 11, stufe: 'gleiter' });
  let ev = [];
  let schritte = 0;
  // Ganz ohne Eingaben fährt man früher oder später in ein Hindernis.
  while (lauf.status === 'laeuft' && lauf.leben === 2 && schritte < 120 * 300) {
    ev = ev.concat(lauf.schritt(1 / 120));
    schritte++;
  }
  const verloren = ev.find(e => e.art === 'leben-verloren');
  assert.ok(verloren, 'kein Leben verloren – Hindernisse in Spur 0 fehlen?');
  assert.equal(lauf.leben, 1);
  assert.equal(lauf.status, 'laeuft');
  assert.ok(lauf.unverwundbarT > 0, 'kurze Schutzzeit nach dem Sturz');
  assert.ok(lauf.distanz <= verloren.distanz, 'Neustart an der 250-m-Grenze oder davor');
});

test('Runner: Ein Fehler ist das Ende, Ergebnis ist ehrlich', () => {
  const lauf = new Lauf({ seed: 11, stufe: 'runner' });
  let schritte = 0;
  while (lauf.status === 'laeuft' && schritte < 120 * 300) {
    lauf.schritt(1 / 120);
    schritte++;
  }
  assert.equal(lauf.status, 'sturz');
  const erg = lauf.ergebnis();
  assert.equal(erg.distanz, Math.floor(lauf.distanz));
  assert.ok(['wand', 'barriere', 'balken', 'luecke', 'stein', 'fall'].includes(erg.grund),
    'Sturzgrund: ' + erg.grund);
});
