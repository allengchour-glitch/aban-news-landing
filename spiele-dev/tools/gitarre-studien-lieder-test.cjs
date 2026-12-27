// node --test spiele-dev/tools/gitarre-studien-lieder-test.cjs
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
globalThis.window = globalThis;
for (const name of ['links', 'rechts', 'studien-plan', 'studien-finger', 'studien-solo',
  'studien-harmonie', 'studien-percussion', 'fingersatz-finger', 'fingersatz-solo',
  'fingersatz-harmonie', 'fingersatz-schlag', 'studien-3d', 'studien-lieder',
  'studien-begleitung', 'studien-musik']) require('../../gitarrenstudio-assets/' + name + '.js');

const alle = [...StudienFinger, ...StudienSolo, ...StudienHarmonie, ...StudienPercussion];
const {ablauf, pruefung} = StudienPlan;
const {arrangieren} = StudienMusik;
const midi = ([nr, bund]) => [0, 64, 59, 55, 50, 45, 40][nr] + bund;
const takte = lied => lied.teile.flatMap(t => t.takte);
const musik = e => !['accent', 'click'].includes(e.schlag);
const mit = {bpm:87, klick:'aus', begleitung:true};

test('Sechs verschiedene Liedmelodien mit spielbaren Takten und passendem Bass', () => {
  assert.equal(new Set(StudienLieder.map(l => l.id)).size, 6);
  const melodien = new Set();
  for (const lied of StudienLieder) {
    assert.ok(lied.titel && lied.quelle && lied.tonart && lied.bpm >= 36 && lied.bpm <= 140, lied.id);
    assert.ok(lied.teile.every(t => t.name && t.takte.length), lied.id);
    const folge = takte(lied);
    assert.ok(folge.length >= 8, lied.id);
    melodien.add(JSON.stringify(folge.map(t => t.melodie)));
    for (const {akkord, melodie} of folge) {
      const grundton = {A:9, B:11, H:11, C:0, D:2, E:4, F:5, G:7}[akkord[0]];
      assert.equal(midi(StudienBegleitung.bass(akkord)) % 12, grundton, akkord);
      let ende = 0;
      for (const [i, ton, dauer] of melodie) {
        assert.ok([i, ton, dauer].every(Number.isInteger) && ton >= 40 && ton <= 76, lied.id);
        assert.ok(i >= ende && dauer > 0 && i + dauer <= 16, lied.id);
        ende = i + dauer;
      }
    }
  }
  assert.equal(melodien.size, 6);
});

function finger(felder, solo, ort) {
  const gehalten = [];
  for (const [i, feld] of felder.entries()) {
    const rechts = new Set();
    for (const n of feld) {
      assert.ok(Number.isInteger(n.d) && n.d >= 0 && n.d <= 4, ort);
      assert.equal(n.d === 0, n.bund === 0, ort);
      assert.match(n.finger, solo ? /^[du]$/ : /^[pima]$/, ort);
      assert.ok(!rechts.has(n.finger), ort + ' · doppelter Anschlagfinger');
      rechts.add(n.finger);
      if (!n.d) continue;
      // Barré ist möglich, aber kein Finger greift gleichzeitig zwei Bünde.
      const vor = gehalten[n.d];
      assert.ok(!vor || vor.bis <= i || vor.bund === n.bund, ort + ' · Greiffinger ' + n.d);
      if (!vor || n.bis >= vor.bis) gehalten[n.d] = n;
    }
  }
}

for (const lied of StudienLieder) test(lied.titel + ' · alle 24 Stimmen, Melodie, 3D und Timing', () => {
  assert.equal(alle.length, 24);
  const folge = takte(lied);
  for (const u of alle) {
    const a = arrangieren(u, lied);
    const solo = StudienSolo.includes(u), perc = StudienPercussion.includes(u);
    const plan = ablauf(a, mit);
    const film = StudienHand.planen(a, plan);
    const spiel = plan.ereignisse.filter(e => !e.begleitung);
    const band = plan.ereignisse.filter(e => e.begleitung);
    const ort = lied.id + ' · ' + u.id;
    assert.equal(a.takte.length, folge.length, ort);
    assert.equal(plan.dauer, 16 * folge.length * plan.step, ort);
    assert.equal(film.solo, solo, ort);
    assert.equal(film.perc, perc, ort);
    assert.ok(band.length && spiel.length, ort);
    assert.deepEqual(ablauf(a, {...mit, begleitung:false}).ereignisse, spiel, ort);
    const selber = ablauf(a, {...mit, ohneMich:true});
    assert.deepEqual(selber.ereignisse, band, ort);
    assert.deepEqual(StudienHand.planen(a, selber).noten, film.noten, ort);

    // Die Liedmelodie liegt beim Solo vorne, sonst auf der Begleitgitarre.
    const hoerbar = new Set();
    for (const e of solo ? spiel : band) {
      assert.ok(e.pegel > 0 && e.bis > e.zeit && e.bis <= plan.dauer + 1e-8, ort);
      for (const griff of e.griff) hoerbar.add(Math.round(e.zeit / plan.step) + '/' + midi(griff));
    }
    const raster = [];
    let j = 0;
    for (const [bar, t] of folge.entries()) {
      const pos = ort + ' · Takt ' + (bar + 1);
      const felder = StudienHand.takt(a, bar);
      for (const [i, ton] of t.melodie)
        assert.ok(hoerbar.has((16 * bar + i) + '/' + ton), pos + ' · Melodie auf ' + i);
      if (solo) {
        assert.deepEqual(felder.flat().map(n => [n.i, midi([n.nr, n.bund]), n.bis - n.i]), t.melodie, pos);
      }
      if (perc && bar < folge.length - 1) {
        assert.deepEqual(felder.flat().map(n => [n.i, n.schlag]),
          u.takte[bar % 2].noten.map(([i, k]) => [i, k]), pos);
      }
      if (!perc) finger(felder, solo, pos);
      for (const [i, feld] of felder.entries()) {
        raster.push(feld[0]?.schlag || (feld.length ? '0' : '.'));
        for (const n of feld) {
          const bild = film.noten[j], ton = spiel[j++];
          assert.equal(bild.bar, bar, pos);
          assert.equal(bild.zeit, (16 * bar + i) * plan.step, pos);
          assert.equal(ton.zeit, bild.zeit, pos);
          if (perc) {
            assert.equal(bild.schlag, n.schlag, pos);
            assert.equal(ton.schlag, n.schlag, pos);
          } else {
            assert.deepEqual([bild.nr, bild.bund, bild.d, bild.finger], [n.nr, n.bund, n.d, n.finger], pos);
            assert.deepEqual(ton.griff, [[n.nr, n.bund]], pos);
            assert.equal(ton.bis, bild.ende, pos);
            if(solo && n.d){
              const ziel=StudienHand.ziel(film,bild.zeit);
              const k=Links.etude(ziel).kuppen[n.d-1], z=ziel.ziele[n.d-1];
              assert.ok(Math.hypot(k.x-z.x,k.y-z.y,k.z-z.z)<=.01,pos+' · Finger '+n.d+' verfehlt die Saite');
            }
          }
        }
      }
    }
    assert.equal(j, spiel.length, ort);
    assert.equal(j, film.noten.length, ort);
    assert.equal(pruefung(a, -1).pattern, raster.join(''), ort);
  }
});

test('Takte und Teile starten bei null, der Timing-Test behält die Taktnummern des Lieds', () => {
  for (const lied of StudienLieder) {
    const a = arrangieren(StudienPercussion[0], lied);
    const ende = a.takte.length - 1;
    const ganz = ablauf(a, mit);
    const raster = pruefung(a, -1).pattern;
    for (const takt of [ende, [ende - 1, ende]]) {
      const bars = [takt].flat();
      const teil = ablauf(a, {...mit, takt});
      assert.deepEqual(teil.abschnitte.map(t => t.bar), bars);
      assert.equal(teil.dauer, bars.length * 16 * teil.step);
      const ab = bars[0] * 16;
      const auszug = (plan, start) => plan.ereignisse.map(e => [
        Math.round(e.zeit / plan.step) - start, e.schlag ?? e.griff, e.begleitung
      ]).filter(([i]) => i >= 0);
      assert.deepEqual(auszug(teil, 0), auszug(ganz, ab));
      const probe = pruefung(a, takt);
      assert.equal(probe.pattern, raster.slice(ab));
      assert.equal(probe.firstBar, bars[0] + 1);
      assert.equal(probe.anzeige.felder.length, 16 * bars.length);
    }
  }
});

test('Bei der Antwort begleitet nur die zweite Gitarre, die Hände bleiben still', () => {
  for (const gruppe of [StudienFinger, StudienSolo, StudienHarmonie, StudienPercussion]) {
    const a = arrangieren(gruppe[0], StudienLieder[0]);
    const plan = ablauf(a, {...mit, modus:'antwort', takt:[3, 4]});
    const film = StudienHand.planen(a, plan);
    const ab = 48 * plan.step;
    assert.deepEqual(plan.abschnitte.map(t => [t.bar, t.antwort]),
      [[3, false], [4, false], [3, true], [4, true]]);
    const antwort = plan.ereignisse.filter(e => musik(e) && e.zeit >= ab);
    assert.ok(antwort.length && antwort.every(e => e.begleitung), a.id);
    assert.ok(film.noten.every(n => n.ende <= ab), a.id);
    const pause = StudienHand.haende(film, ab, true);
    assert.equal(pause.aktiv.length + pause.aktuell.length + pause.options.klang.length, 0, a.id);
    const stumm = ablauf(a, {...mit, modus:'antwort', takt:[3, 4], begleitung:false});
    assert.ok(!stumm.ereignisse.some(e => musik(e) && e.zeit >= ab), a.id);
  }
});
