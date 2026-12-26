// Suite 2: Generator-Fairness (Löser-Test) + Struktur-Regeln + Determinismus
// der Reihen-Folge. Der Löser spielt die Strecke abstrakt: Zustände sind
// (Spur, Haltung) pro Reihe, Übergänge sind die echten Bewegungs-Regeln
// (Spurwechsel ≤ 1 pro Reihe, Sprung hält max. 2 Reihen, Gleiten jederzeit,
// Gleitflug nur ab Rampe und nur über Lücken). Kollisions-Urteile kommen
// aus pruefeReihe() des Kerns – getestet wird also das echte Regelwerk.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { StreckenGenerator, pruefeReihe, REIHEN_ABSTAND } from '../../js/aether-run/kern.mjs';

const ZUSTAND = {
  stand: { y: 0, gleiten: false, gleitflug: false },
  sprung: { y: 1.3, gleiten: false, gleitflug: false },
  gleit: { y: 0, gleiten: true, gleitflug: false },
  flug: { y: 1.5, gleiten: false, gleitflug: true },
};

// Liefert true, wenn es von Reihe 0 bis bisReihe eine überlebende Linie gibt.
// Ein Zustand ist die Haltung BEIM Überqueren einer Reihe; die Übergänge
// beschreiben, welche Haltung an der nächsten Reihe möglich ist.
function loesbar(gen, bisReihe) {
  // Zustand: "spur|haltung|sprungAlter" (sprungAlter nur für 'sprung').
  // Reihe 0 ist immer 'leer', der Startzustand (Mitte, stehend) also gültig.
  let aktuell = new Set(['0|stand|0']);
  for (let r = 0; r < bisReihe; r++) {
    const hier = gen.reihe(r);
    const dort = gen.reihe(r + 1);
    const naechste = new Set();
    for (const k of aktuell) {
      const [spurS, haltung, alterS] = k.split('|');
      const spur = +spurS, alter = +alterS;
      for (let d = -1; d <= 1; d++) {
        const ns = spur + d;
        if (ns < -1 || ns > 1) continue;
        const kandidaten = [];
        if (haltung === 'flug') {
          // Gleitflug hält über Lücken und endet auf der ersten Boden-Reihe.
          kandidaten.push(dort.typ === 'luecke' ? ['flug', 0] : ['stand', 0]);
        } else if (hier.typ === 'rampe') {
          kandidaten.push(['flug', 0]); // Rampe startet den Gleitflug
        } else if (haltung === 'sprung') {
          kandidaten.push(['stand', 0], ['gleit', 0]);
          if (alter < 2) kandidaten.push(['sprung', alter + 1]);
        } else {
          kandidaten.push(['stand', 0], ['gleit', 0], ['sprung', 1]);
        }
        for (const [h, a] of kandidaten) {
          const erg = pruefeReihe(dort, ns, ZUSTAND[h]);
          if (erg === 'durch' || erg === 'nah' || erg === 'rampe') {
            naechste.add(ns + '|' + h + '|' + a);
          }
        }
      }
    }
    if (naechste.size === 0) return false;
    aktuell = naechste;
  }
  return true;
}

test('Jede Strecke (Seeds 1..500, Runner) hat bis 2000 m eine machbare Linie', () => {
  for (let seed = 1; seed <= 500; seed++) {
    const gen = new StreckenGenerator(seed, 'runner');
    assert.ok(loesbar(gen, 200), 'Seed ' + seed + ' unlösbar');
  }
});

test('Auch Gleiter- und Äthersturm-Strecken sind lösbar (Seeds 1..150)', () => {
  for (const stufe of ['gleiter', 'sturm']) {
    for (let seed = 1; seed <= 150; seed++) {
      const gen = new StreckenGenerator(seed, stufe);
      assert.ok(loesbar(gen, 200), stufe + ' Seed ' + seed + ' unlösbar');
    }
  }
});

test('Struktur: Wand/Stein blockieren nie die sichere Spur, max. 2 Spuren zu', () => {
  for (let seed = 1; seed <= 60; seed++) {
    const gen = new StreckenGenerator(seed, 'sturm');
    for (let r = 0; r <= 300; r++) {
      const reihe = gen.reihe(r);
      if (reihe.typ === 'wand' || reihe.typ === 'stein') {
        assert.ok(!reihe.spuren.includes(reihe.sicher), `Seed ${seed} Reihe ${r}`);
        assert.ok(reihe.spuren.length <= 2, 'nie alle 3 Spuren zu');
      }
      if (reihe.typ === 'barriere' || reihe.typ === 'balken') {
        assert.ok(reihe.spuren.length >= 1 && reihe.spuren.length <= 3);
      }
    }
  }
});

test('Struktur: Sichere Spur wandert höchstens 1 Spur und nicht sprunghaft', () => {
  const gen = new StreckenGenerator(99, 'runner');
  let vorher = gen.reihe(0).sicher;
  for (let r = 1; r <= 400; r++) {
    const s = gen.reihe(r).sicher;
    assert.ok(Math.abs(s - vorher) <= 1, 'Reihe ' + r);
    vorher = s;
  }
});

test('Struktur: Auf jede Rampe folgen genau 3 Lücken und 1 Leer-Reihe', () => {
  let gefunden = 0;
  for (let seed = 1; seed <= 80 && gefunden < 5; seed++) {
    const gen = new StreckenGenerator(seed, 'runner');
    for (let r = 0; r <= 400; r++) {
      if (gen.reihe(r).typ === 'rampe') {
        gefunden++;
        assert.equal(gen.reihe(r + 1).typ, 'luecke');
        assert.equal(gen.reihe(r + 2).typ, 'luecke');
        assert.equal(gen.reihe(r + 3).typ, 'luecke');
        assert.equal(gen.reihe(r + 4).typ, 'leer');
      }
    }
  }
  assert.ok(gefunden >= 1, 'mindestens eine Rampe in den Test-Seeds');
});

test('Struktur: Portal-Reihen exakt alle 500 m, Anlauf ist hindernisfrei', () => {
  const gen = new StreckenGenerator(5, 'sturm');
  assert.equal(gen.reihe(50).typ, 'portal');
  assert.equal(gen.reihe(100).typ, 'portal');
  for (const r of [0, 1, 2]) assert.equal(gen.reihe(r).typ, 'leer');
});

test('Determinismus: gleicher Seed = gleiche Strecke, anderer Seed = andere', () => {
  const a = new StreckenGenerator(42, 'runner');
  const b = new StreckenGenerator(42, 'runner');
  const c = new StreckenGenerator(43, 'runner');
  let gleichAB = true, gleichAC = true;
  for (let r = 0; r <= 300; r++) {
    const ra = JSON.stringify(a.reihe(r));
    if (ra !== JSON.stringify(b.reihe(r))) gleichAB = false;
    if (ra !== JSON.stringify(c.reihe(r))) gleichAC = false;
  }
  assert.ok(gleichAB);
  assert.ok(!gleichAC);
});

test('Kurven sind deterministisch und nur -1/0/1', () => {
  const gen = new StreckenGenerator(7, 'runner');
  for (let i = 0; i < 60; i++) {
    const k = gen.segmentKurve(i);
    assert.ok(k === -1 || k === 0 || k === 1);
    assert.equal(k, gen.segmentKurve(i));
  }
});

test('Reihen-Abstand und z passen zusammen', () => {
  const gen = new StreckenGenerator(3, 'gleiter');
  for (const r of [0, 7, 33, 120]) {
    assert.equal(gen.reihe(r).z, r * REIHEN_ABSTAND);
  }
});
