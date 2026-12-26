// node --test gitarre-studien-3d-test.cjs
// Echte Handmodelle ohne WebGL, Mikrofon oder Wiedergabe. Maße in Zentimetern.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
globalThis.window = globalThis;
for (const name of ['links', 'rechts', 'studien-plan', 'studien-finger', 'studien-solo',
  'studien-harmonie', 'studien-percussion', 'fingersatz-finger', 'fingersatz-solo',
  'fingersatz-harmonie', 'fingersatz-schlag', 'studien-3d']) require('../../gitarrenstudio-assets/' + name + '.js');
const alle = [...StudienFinger, ...StudienSolo, ...StudienHarmonie, ...StudienPercussion];
const saetze = {...SatzFinger, ...SatzSolo, ...SatzHarmonie};
const {takt, planen, ziel, haende} = StudienHand;
const draht = bund => 64.8 * 2 ** (-bund / 12);
const saite = (nr, x) => (nr - 3.5) * (1.10 - .40 * x / 64.8);
const radius = [0, .05, .056, .065, .072, .08, .085];
const nah = (a, b, toleranz, ort) =>
  assert.ok(Math.abs(a - b) <= toleranz, ort + ' · ' + a + ' statt ' + b);

test('Alle 48 Takte haben für jeden TAB-Ton genau ein passendes Fingerpaar', () => {
  assert.equal(new Set(alle.map(u => u.id)).size, 24);
  for (const u of alle) {
    const solo = StudienSolo.includes(u), perc = StudienPercussion.includes(u);
    let richtung = 'd';
    if (!perc) assert.equal(saetze[u.id].length, 2, u.id);
    for (const [bar, {noten}] of u.takte.entries()) {
      const felder = takt(u, bar);
      const soll = Array.from({length:16}, () => []);
      if (!perc) assert.equal(saetze[u.id][bar].length, noten.length, u.id);
      for (const [j, [i, tab, pegel = .83]] of noten.entries()) {
        const ort = u.id + ' · Takt ' + (bar + 1) + ' · ' + i;
        if (perc) {
          soll[i].push([tab, pegel]);
          continue;
        }
        const paar = saetze[u.id][bar][j], toene = tab.split(/\s+/);
        assert.equal(paar.length, 2 * toene.length, ort);
        for (const [k, ton] of toene.entries()) {
          const d = +paar[2 * k], finger = paar[2 * k + 1];
          assert.ok(d >= 0 && d <= 4, ort);
          assert.equal(d === 0, Number(ton.slice(1)) === 0, ort);
          if (solo) {
            assert.equal(finger, richtung, ort);
            richtung = richtung === 'd' ? 'u' : 'd';
          } else {
            assert.match(finger, /^[pima]$/, ort);
            assert.ok(!soll[i].some(n => n[3] === finger), ort + ' · doppelter Zupffinger');
          }
          soll[i].push([ton, pegel, d, finger]);
        }
      }
      assert.deepEqual(felder.map(f => f.map(n => perc ? [n.schlag, n.pegel] :
        [String(n.nr) + n.bund, n.pegel, n.d, n.finger])), soll, u.id);
    }
  }
});

function abgleich(u, bpm, takt = -1, spur = 'alle', modus = 'beispiel') {
  const ton = StudienPlan.ablauf(u, {bpm, takt, spur, modus});
  const film = planen(u, ton, spur);
  const ort = [u.id, bpm, takt, spur, modus].join(' · ');
  const audio = ton.ereignisse.filter(e => !['click', 'accent'].includes(e.schlag));
  const tab = [StudienHand.takt(u, 0), StudienHand.takt(u, 1)];
  assert.equal(film.step, 15 / bpm, ort);
  assert.equal(film.noten.length, audio.length, ort);
  assert.equal(film.perc, StudienPercussion.includes(u), ort);
  assert.equal(film.solo, StudienSolo.includes(u), ort);
  for (const [j, n] of film.noten.entries()) {
    const e = audio[j];
    assert.equal(n.zeit, e.zeit, ort);
    assert.equal(n.pegel, e.anschlag ?? e.pegel, ort);
    if (takt !== -1) assert.equal(n.bar, takt, ort);
    if (film.perc) {
      assert.equal(n.schlag, e.schlag, ort);
      nah(n.ende - n.zeit, film.step, 1e-9, ort);
    } else {
      assert.deepEqual([[n.nr, n.bund]], e.griff, ort);
      assert.equal(n.ende, e.bis, ort);
      assert.equal(film.solo, e.plektrum, ort);
      const feld = Math.round(e.zeit / film.step) % 16;
      const vorgeschrieben = tab[n.bar][feld].find(a => a.nr === n.nr);
      assert.ok(vorgeschrieben, ort);
      assert.equal(n.d, vorgeschrieben.d, ort);
      assert.equal(n.finger, vorgeschrieben.finger, ort);
    }
  }
  return film;
}

test('Bild und Ton stimmen bei Einzel- und Gesamttakten, Stimmen und vier Runden überein', () => {
  for (const u of alle) {
    const spuren = StudienFinger.includes(u) ? ['alle', 'bass', 'hoch'] :
      StudienPercussion.includes(u) ? ['alle', 'kern'] : ['alle'];
    for (const bpm of [36, u.bpm, 140]) {
      for (const spur of spuren) {
        for (const bar of [-1, 0, 1]) abgleich(u, bpm, bar, spur);
      }
      abgleich(u, bpm, -1, 'alle', 'schleife');
    }
  }
});

function greifhand(film, t, aktiv, links, ort) {
  const {ziele} = ziel(film, t);
  for (const n of aktiv) {
    if (!n.d) continue;
    const z = ziele[n.d - 1], k = links.kuppen[n.d - 1];
    // Das Feld liegt zwischen zwei Bunddrähten. Ein Barré zielt auf die Mitte.
    assert.ok(z.x > draht(n.bund) && z.x < draht(n.bund - 1), ort);
    // Ein arpeggierter Barré deckt auch die später gezupfte Nachbarsaite ab.
    const gruppe = film.noten.filter(a => a.d === n.d && a.bund === n.bund &&
      a.zeit < n.ende && n.zeit < a.ende);
    const lo = Math.min(...gruppe.map(a => a.nr)), hi = Math.max(...gruppe.map(a => a.nr));
    assert.equal(z.breite, hi - lo, ort);
    nah(z.y, saite((lo + hi) / 2, z.x), 1e-6, ort);
    nah(z.z, 1.075 + radius[hi], 1e-6, ort);
    assert.ok(!aktiv.some(a => a.nr >= lo && a.nr <= hi && a.bund < n.bund), ort);
    nah(Math.hypot(k.x - z.x, k.y - z.y, k.z - z.z), 0, .01, ort + ' · Finger ' + n.d);
  }
}

function anschlag(film, t, {rechts, aktuell, options}, ort) {
  if (film.perc) {
    assert.equal(options.impact, aktuell[0].schlag, ort);
    assert.equal(options.since, 0, ort);
    if (options.impact === 'X') {
      const s = options.snap;
      nah(s.y, saite(6, s.x), .001, ort);
      assert.ok(s.dz > 0, ort);
    }
  } else if (film.solo) {
    const [{nr, finger}] = aktuell, [x, y, z] = rechts.plektrum.spitze;
    nah(y, saite(nr, x), .002, ort);
    nah(z, .97, .01, ort);
    // Auf- und Abschlag müssen im tatsächlichen Weg der Spitze erkennbar sein.
    const d = finger === 'u' ? 1 : -1;
    const position = zeit => haende(film, zeit).rechts.plektrum.spitze[1];
    assert.ok(d * (y - position(t - .01)) > .05, ort);
    assert.ok(d * (position(t + .01) - y) > .05, ort);
  } else {
    const paare = a => a.map(n => n.finger + n.nr).sort();
    assert.deepEqual(paare(rechts.kontakte), paare(aktuell), ort);
    for (const k of rechts.kontakte) {
      assert.ok(k.x > 0 && k.x < draht(12), ort);
      nah(k.y, saite(k.nr, k.x), .001, ort);
      nah(k.z, 1.10 + radius[k.nr], .001, ort);
    }
  }
}

for (const u of alle) test(u.id + ' · Kontakt, gehaltene Töne und Saitenanzeige', () => {
  const film = abgleich(u, u.bpm);
  for (const t of new Set(film.noten.map(n => n.zeit))) {
    const ort = u.id + ' · Sechzehntel ' + Math.round(t / film.step);
    const f = haende(film, t), {klang, tonspur} = f.options;
    for (const feld of ['ort','gewicht','gruppe','atmen','anlauf','spannung','impuls']) {
      assert.ok(Number.isFinite(f.options.bewegung[feld]), ort + ' · Körper ' + feld);
    }
    const jetzt = film.noten.filter(n => n.zeit === t);
    const aktiv = film.noten.filter(n => n.zeit <= t && n.ende > t);
    assert.deepEqual(f.aktuell, jetzt, ort);
    assert.deepEqual(f.aktiv, aktiv, ort);
    for (const mesh of [f.links, f.rechts]) {
      assert.ok(mesh.length && mesh.length % 3 === 0, ort);
      for (let i = 0; i < mesh.length; i++) if (!Number.isFinite(mesh[i])) assert.fail(ort + ' · 3D-Punkt ' + i);
    }
    assert.deepEqual(klang.map(n => [n.nr, n.bund, n.alter, n.kraft]),
      aktiv.filter(n => n.nr).map(n => [n.nr, n.bund, t - n.zeit, n.pegel]), ort);
    for (const n of aktiv.filter(n => n.nr)) {
      assert.equal(tonspur.bund[n.nr - 1], n.bund, ort);
      assert.equal(tonspur.saiten[n.nr - 1], n.zeit === t ? 1 : .32, ort);
    }
    greifhand(film, t, aktiv, f.links, ort);
    anschlag(film, t, f, ort);
  }
});

test('Antwort bleibt bei allen 24 Etüden ohne Ton, Anschlag oder Kontaktmarkierung', () => {
  for (const u of alle) {
    const film = abgleich(u, 140, -1, 'alle', 'antwort');
    const beginn = 48 * film.step; // Einzählen und zwei Takte Vorspiel
    assert.ok(film.noten.every(n => n.ende <= beginn), u.id);
    for (const t of [beginn, beginn + 16 * film.step]) {
      const {aktiv, aktuell, options, rechts} = haende(film, t, true);
      assert.equal(aktiv.length + aktuell.length + options.klang.length, 0, u.id);
      assert.equal(options.tonspur.saiten.length + options.tonspur.bund.length, 0, u.id);
      assert.equal(options.playing, false, u.id);
      assert.equal(options.accent, 0, u.id);
      assert.ok(!options.impact && !options.snap && !rechts.kontakte?.length && !rechts.plektrum, u.id);
    }
  }
});

// Zusätzlich zur Inverskinematik das gezeichnete Netz unabhängig abtasten.
// Beim Barré müssen beide Randdrähte unter demselben Finger liegen.
test('Fingerhaut im richtigen Bund, Zeitlupe und getrennte Stimmen', () => {
  const src = require('node:fs').readFileSync(require.resolve('../../gitarrenstudio-assets/links.js'), 'utf8');
  const modell = JSON.parse(src.match(/^const data=(.*);$/m)[1]);
  const spitzen = [0,1,2,3].map(d => {
    const buf = Buffer.from(modell.coefficients[3*d+2][0],'base64');
    return new Uint16Array(buf.buffer,buf.byteOffset,buf.byteLength/2);
  });
  for (const u of alle.filter(u => !StudienPercussion.includes(u))) {
    for (const spur of StudienFinger.includes(u)?['alle','bass','hoch']:['alle']) {
      for (const bpm of [36, u.bpm, 140]) {
        const film = abgleich(u, bpm, -1, spur);
        for (const zeit of new Set(film.noten.filter(n=>n.d).map(n=>n.zeit))) {
          const v=Links.etude(ziel(film,zeit));
          for (const n of film.noten.filter(n=>n.d && n.zeit===zeit)) {
            let min=Infinity;
            for(const k of spitzen[n.d-1]){
              const x=v[3*k];
              if(x<=draht(n.bund)||x>=draht(n.bund-1))continue;
              min=Math.min(min,Math.hypot(v[3*k+1]-saite(n.nr,x),v[3*k+2]-1.1)-radius[n.nr]);
            }
            assert.ok(min<.08,u.id+' · Saite '+n.nr+', Bund '+n.bund+', Abstand '+min);
          }
        }
      }
    }
  }
});
